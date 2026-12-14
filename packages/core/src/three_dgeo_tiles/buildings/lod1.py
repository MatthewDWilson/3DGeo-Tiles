# SPDX-License-Identifier: AGPL-3.0-or-later
"""LOD1 baseline (plan §6.5): ground and roof heights per footprint, and extrusion.

- Ground: P10 of the DEM cells within the footprint buffered by 1 m, minus 0.1 m.
- Roof: P70 of class-6 LiDAR points inside the footprint (roofer's LoD1.2 convention)
  when there are at least 10; else P70 of the DSM cells inside; else Overture
  ``height`` (or ``num_floors`` x 3 m) above ground; else 6 m with confidence 0.2.
- Outliers: class-6 points more than ``DSM_OUTLIER_M`` above the highest DSM cell
  around the footprint are dropped first. Survey noise (birds, aircraft) is sometimes
  classified as building: 22 such points at 239 m made a 234 m tower on bare ground
  in Christchurch (issue #31). The DSM does not contain them.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass
from typing import Any

import mapbox_earcut
import numpy as np
import numpy.typing as npt
import pdal
import shapely
from rasterio.features import geometry_mask
from rasterio.windows import Window
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings.cityjson import ROOF, WALL, TriMesh

FloatArray = npt.NDArray[np.float64]

MIN_LIDAR_POINTS = 10
#: Class-6 points this far above the DSM maximum around the footprint are noise (m).
DSM_OUTLIER_M = 3.0
FLOOR_HEIGHT_M = 3.0
DEFAULT_HEIGHT_M = 6.0
#: height_source -> confidence (plan §6.5 fixes only "default": 0.2).
CONFIDENCE = {"lidar_percentile": 0.8, "dsm": 0.6, "overture": 0.4, "default": 0.2}


@dataclass(frozen=True)
class Heights:
    ground: float
    roof: float  # absolute (the region's vertical datum)
    source: str  # lidar_percentile | dsm | overture | default
    confidence: float
    n_points: int


def geom_window(ds: Any, geom: BaseGeometry) -> tuple[Any, Any]:
    """Pixel-aligned window covering ``geom``'s bounds, and its affine transform."""
    x0, y0, x1, y1 = geom.bounds
    inv = ~ds.transform
    c0, r0 = inv @ (x0, y1)
    c1, r1 = inv @ (x1, y0)
    col, row = math.floor(c0), math.floor(r0)
    win = Window(col, row, max(1, math.ceil(c1) - col), max(1, math.ceil(r1) - row))
    return win, ds.window_transform(win)


def raster_cells(ds: Any, geom: BaseGeometry) -> FloatArray:
    """(x, y, value) of the cells of band 1 whose centres fall inside ``geom``
    (nodata dropped)."""
    win, t = geom_window(ds, geom)
    nod = ds.nodata if ds.nodata is not None else -9999
    data = ds.read(1, window=win, boundless=True, fill_value=nod)
    mask = ~geometry_mask([geom], out_shape=data.shape, transform=t)
    mask &= (data != nod) & np.isfinite(data)
    rows, cols = np.nonzero(mask)
    x = t.c + (cols + 0.5) * t.a
    y = t.f + (rows + 0.5) * t.e
    out: FloatArray = np.column_stack([x, y, data[rows, cols].astype(np.float64)])
    return out


def raster_values(ds: Any, geom: BaseGeometry) -> FloatArray:
    """Values of the band-1 cells whose centres fall inside ``geom``."""
    out: FloatArray = raster_cells(ds, geom)[:, 2]
    return out


def class6_points(job: dict[str, Any]) -> dict[str, Any]:
    """Class-6 point heights per footprint for one LAZ tile (runs in a worker).

    ``job``: ``laz`` path and ``footprints`` as {index: WKB hex}. Returns
    ``{"z": {index: [heights...]}}``.
    """
    pipe = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": job["laz"]},
                {"type": "filters.range", "limits": "Classification[6:6]"},
            ]
        )
    )
    pipe.execute()
    a = pipe.arrays[0]
    if not len(a):
        return {"z": {}}
    keys = list(job["footprints"])
    polys = shapely.from_wkb([bytes.fromhex(job["footprints"][k]) for k in keys])
    tree = shapely.STRtree(polys)
    pts = shapely.points(a["X"], a["Y"])
    pi, fi = tree.query(pts, predicate="within")
    z = a["Z"].astype(np.float64)
    out: dict[str, list[float]] = {}
    order = np.argsort(fi, kind="stable")
    pi, fi = pi[order], fi[order]
    for f in np.unique(fi):
        sel = pi[fi == f]
        out[keys[int(f)]] = [round(float(v), 3) for v in z[sel]]
    return {"z": out}


def lod1_heights(
    footprint: BaseGeometry,
    dem: Any,
    dsm: Any,
    lidar_z: FloatArray,
    overture_height: float | None,
    num_floors: int | None,
) -> Heights:
    g = raster_values(dem, footprint.buffer(1.0))
    if not len(g):
        raise ValueError("no DEM cells around the footprint")
    ground = float(np.percentile(g, 10)) - 0.1
    lidar_z = np.asarray(lidar_z, dtype=np.float64)
    if dsm is not None and len(lidar_z):
        top = raster_values(dsm, footprint.buffer(1.0))
        top = top[np.isfinite(top)]
        if len(top):
            lidar_z = lidar_z[lidar_z <= float(top.max()) + DSM_OUTLIER_M]
    n = len(lidar_z)
    if n >= MIN_LIDAR_POINTS:
        return Heights(
            ground,
            float(np.percentile(lidar_z, 70)),
            "lidar_percentile",
            CONFIDENCE["lidar_percentile"],
            n,
        )
    if dsm is not None:
        d = raster_values(dsm, footprint)
        if len(d):
            return Heights(ground, float(np.percentile(d, 70)), "dsm", CONFIDENCE["dsm"], n)
    if overture_height is not None and np.isfinite(overture_height) and overture_height > 0:
        return Heights(
            ground, ground + float(overture_height), "overture", CONFIDENCE["overture"], n
        )
    if num_floors:
        return Heights(
            ground, ground + FLOOR_HEIGHT_M * num_floors, "overture", CONFIDENCE["overture"], n
        )
    return Heights(ground, ground + DEFAULT_HEIGHT_M, "default", CONFIDENCE["default"], n)


def _polygons(g: BaseGeometry) -> list[shapely.Polygon]:
    if g.geom_type == "Polygon":
        return [g]
    return [p for p in getattr(g, "geoms", []) if p.geom_type == "Polygon"]


def extrude(footprint: BaseGeometry, ground: float, roof: float) -> TriMesh:
    """Flat-roofed prism (roof cap and walls; no floor), outward-facing, CCW."""
    if roof <= ground:
        roof = ground + 0.5
    xyz: list[FloatArray] = []
    tris: list[npt.NDArray[np.int64]] = []
    kinds: list[str] = []
    base = 0
    for poly in _polygons(shapely.orient_polygons(footprint)):  # exterior CCW, holes CW
        rings = [np.asarray(poly.exterior.coords)[:-1, :2]]
        rings += [np.asarray(r.coords)[:-1, :2] for r in poly.interiors]
        flat = np.concatenate(rings)
        ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
        cap = mapbox_earcut.triangulate_float64(flat, ends).astype(np.int64).reshape(-1, 3)
        p = flat[cap]
        cross = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (
            p[:, 1, 1] - p[:, 0, 1]
        ) * (p[:, 2, 0] - p[:, 0, 0])
        cap[cross < 0] = cap[cross < 0][:, [0, 2, 1]]  # roof faces up
        xyz.append(np.column_stack([flat, np.full(len(flat), roof)]))
        tris.append(cap + base)
        kinds += [ROOF] * len(cap)
        base += len(flat)
        for ring in rings:  # walls: ring direction makes them face outward
            nxt = np.roll(ring, -1, axis=0)
            m = len(ring)
            quad = np.concatenate(
                [
                    np.column_stack([ring, np.full(m, ground)]),
                    np.column_stack([nxt, np.full(m, ground)]),
                    np.column_stack([nxt, np.full(m, roof)]),
                    np.column_stack([ring, np.full(m, roof)]),
                ]
            )
            i = np.arange(m)
            a, b, c, d = i, i + m, i + 2 * m, i + 3 * m
            walls = np.concatenate([np.column_stack([a, b, c]), np.column_stack([a, c, d])])
            xyz.append(quad)
            tris.append(walls + base)
            kinds += [WALL] * len(walls)
            base += len(quad)
    return TriMesh(np.concatenate(xyz), np.concatenate(tris), np.asarray(kinds))
