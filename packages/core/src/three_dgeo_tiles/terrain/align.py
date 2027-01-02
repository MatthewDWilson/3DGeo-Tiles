# SPDX-License-Identifier: AGPL-3.0-or-later
"""Ortho-on-terrain alignment check (plan §7 M5): do roads in the terrain texture line
up with Overture centrelines?

Everything is read back from the written L3 GLBs, so the check covers the whole chain:
GLB positions are taken back to the processing CRS (glTF -> ENU -> ECEF -> geodetic ->
projected) and an affine projected -> UV map is fitted to them. The fit's residual shows
the UVs agree with the geometry; the map then samples the GLB's own texture.

At each sampled road point, cross-road colour profiles are combined (median) along a
12 m stretch of road. The road surface is the run of samples around the centreline
whose colour stays near the centreline's colour; its midpoint is the road centre in
the texture, and its offset from the Overture centreline is the alignment error at
that point (positive = the texture's road lies to the right of travel).
"""

from __future__ import annotations

import io
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import shapely
from PIL import Image
from scipy import ndimage

from three_dgeo_tiles.crs import Anchor, ecef_to_geodetic, enu_to_ecef, gltf_to_enu, to_projected
from three_dgeo_tiles.gltf.reader import read_glb
from three_dgeo_tiles.tiles.grid import Grid

FloatArray = npt.NDArray[np.float64]
ROAD_CLASSES = ("primary", "secondary", "tertiary", "residential")
#: Profile geometry (metres).
ALONG = np.arange(-6.0, 6.01, 1.0)
ACROSS = np.arange(-12.0, 12.001, 0.125)


@dataclass
class RoadPoint:
    feature_id: str
    road_class: str
    x: float
    y: float
    tx: float  # unit tangent
    ty: float


def road_points(
    transport: Path,
    aoi: shapely.Polygon,
    n: int = 20,
    *,
    min_length: float = 60.0,
    inset: float = 30.0,
) -> list[RoadPoint]:
    """``n`` road centreline points spread over the AOI, deterministically: roads of
    ``ROAD_CLASSES`` (not bridges or tunnels) clipped to the AOI shrunk by ``inset``,
    whose longest piece is at least ``min_length`` long; sorted by ``feature_id`` and
    evenly sampled. The point is the midpoint of that piece."""
    gdf = gpd.read_parquet(transport)
    inner = aoi.buffer(-inset)
    rows = gdf[
        gdf["class"].isin(ROAD_CLASSES)
        & ~gdf["is_bridge"].fillna(False).astype(bool)
        & ~gdf["is_tunnel"].fillna(False).astype(bool)
    ]
    cands = []
    for _, r in rows.sort_values("feature_id").iterrows():
        pieces = [
            q
            for q in getattr(
                r.geometry.intersection(inner), "geoms", [r.geometry.intersection(inner)]
            )
            if q.geom_type == "LineString" and q.length >= min_length
        ]
        if not pieces:
            continue
        g = max(pieces, key=lambda q: (q.length, q.wkb))
        mid = g.length / 2
        p, a, b = g.interpolate(mid), g.interpolate(mid - 2), g.interpolate(mid + 2)
        d = np.array([b.x - a.x, b.y - a.y])
        d /= np.linalg.norm(d)
        cands.append(RoadPoint(r["feature_id"], r["class"], p.x, p.y, float(d[0]), float(d[1])))
    if len(cands) <= n:
        return cands
    idx = np.linspace(0, len(cands) - 1, n).round().astype(int)
    return [cands[i] for i in idx]


class TileTexture:
    """One terrain GLB: its texture and a fitted projected -> UV map."""

    def __init__(self, glb: Path, anchor: Anchor) -> None:
        (prim,) = read_glb(glb)
        if prim.texcoords is None or prim.image is None:
            raise ValueError(f"{glb.name}: not a textured terrain tile")
        img = np.asarray(Image.open(io.BytesIO(prim.image)).convert("RGB"), dtype=np.float64)
        self.image = img
        geo = ecef_to_geodetic(enu_to_ecef(gltf_to_enu(prim.positions), anchor))
        x, y = to_projected("EPSG:4326").transform(geo[:, 0], geo[:, 1])
        a = np.column_stack([x - x.mean(), y - y.mean(), np.ones(len(x))])
        coef, *_ = np.linalg.lstsq(a, prim.texcoords.astype(np.float64), rcond=None)
        self._mean = (float(x.mean()), float(y.mean()))
        self._coef = coef  # (3, 2)
        fit = a @ coef
        size = np.array([img.shape[1], img.shape[0]], dtype=np.float64)
        #: Largest disagreement between the fitted map and the GLB's UVs, in texels.
        self.uv_fit_max_px = float((np.abs(fit - prim.texcoords) * size).max())
        #: Metres per texel along x and y, from the fit.
        self.texel_m = (1 / (coef[0, 0] * size[0]), -1 / (coef[1, 1] * size[1]))

    def uv(self, x: FloatArray, y: FloatArray) -> FloatArray:
        a = np.column_stack([x - self._mean[0], y - self._mean[1], np.ones(len(x))])
        out: FloatArray = a @ self._coef
        return out

    def rgb(self, x: FloatArray, y: FloatArray) -> FloatArray:
        """Bilinear RGB of the texture at processing-CRS points."""
        uv = self.uv(np.ravel(x), np.ravel(y))
        h, w = self.image.shape[:2]
        cols, rows = uv[:, 0] * w - 0.5, uv[:, 1] * h - 0.5
        out = np.stack(
            [
                ndimage.map_coordinates(self.image[..., k], [rows, cols], order=1, mode="nearest")
                for k in range(3)
            ],
            axis=-1,
        )
        return out.reshape(*np.shape(x), 3)


#: RGB distance from the centre colour that counts as leaving the road surface, and
#: how far (m) it must persist: painted lines (0.1-0.15 m) do not end the road.
EDGE_RGB_DIST = 28.0
EDGE_RUN_M = 0.5
STEP_M = float(ACROSS[1] - ACROSS[0])


def road_extent(profile: FloatArray) -> tuple[float, float] | None:
    """Left and right edges (m, along ``ACROSS``) of the road surface around t = 0:
    the run of samples whose colour stays near the median colour within 1 m of the
    centreline. ``profile`` is (len(ACROSS), 3). None if no edge within the profile."""
    ref = np.median(profile[np.abs(ACROSS) <= 1.0], axis=0)
    off = np.linalg.norm(profile - ref, axis=1) > EDGE_RGB_DIST
    run = max(1, round(EDGE_RUN_M / STEP_M))
    centre = int(np.argmin(np.abs(ACROSS)))
    edges = []
    for direction in (-1, 1):
        i, count, edge = centre, 0, None
        while 0 <= i < len(ACROSS):
            count = count + 1 if off[i] else 0
            if count >= run:
                edge = ACROSS[i - direction * (run - 1)] - direction * STEP_M / 2
                break
            i += direction
        if edge is None:
            return None
        edges.append(float(edge))
    return edges[0], edges[1]


def measure_point(tex: TileTexture, p: RoadPoint) -> dict[str, Any]:
    nx, ny = -p.ty, p.tx  # left normal: positive offsets are to the left of travel
    a, t = np.meshgrid(ALONG, ACROSS, indexing="ij")
    xs = p.x + a * p.tx - t * nx
    ys = p.y + a * p.ty - t * ny
    profile = np.median(tex.rgb(xs, ys), axis=0)  # (len(ACROSS), 3), t > 0 to the right
    ext = road_extent(profile)
    if ext is None:
        offset, width = None, None
    else:
        offset, width = (ext[0] + ext[1]) / 2, ext[1] - ext[0]
    return {
        "feature_id": p.feature_id,
        "class": p.road_class,
        "x": round(p.x, 2),
        "y": round(p.y, 2),
        "offset_m": None if offset is None else round(offset, 3),
        "surface_width_m": None if width is None else round(width, 3),
    }


def alignment_report(
    tiles_dir: Path,
    transport: Path,
    aoi: shapely.Polygon,
    anchor: Anchor,
    grid: Grid,
    n: int = 20,
    **select: float,
) -> dict[str, Any]:
    """Measure ``n`` road points against the L3 terrain tiles under ``tiles_dir``."""
    leaf = grid.max_level
    cache: dict[str, TileTexture] = {}
    points = []
    fit_px = 0.0
    for p in road_points(transport, aoi, n, **select):
        cell = grid.cell_at(leaf, p.x, p.y)
        key = cell.path
        if key not in cache:
            cache[key] = TileTexture(tiles_dir / f"{cell.path}.glb", anchor)
            fit_px = max(fit_px, cache[key].uv_fit_max_px)
        points.append({"tile": grid.tile_id(cell), **measure_point(cache[key], p)})
    measured = [q["offset_m"] for q in points if q["offset_m"] is not None]
    offs = np.abs(np.asarray(measured, dtype=np.float64))
    return {
        "points": points,
        "n": len(points),
        "measured": len(measured),
        "uv_fit_max_px": round(fit_px, 4),
        "median_abs_offset_m": float(np.median(offs)) if len(offs) else None,
        "max_abs_offset_m": float(offs.max()) if len(offs) else None,
        "within_1m": int((offs <= 1.0).sum()),
        "within_2m": int((offs <= 2.0).sum()),
    }
