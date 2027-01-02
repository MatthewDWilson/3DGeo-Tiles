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
- Points on a small part (issue #335): the points can lie on a small tall part of the
  footprint only, or on something taller beside it, and the whole block then got that
  height. Each square metre now has one height, the points' median where there are
  points and the DSM elsewhere. When less than ``MIN_REACH`` of them come up to the
  points' P70, the roof is the P70 of those heights instead. The DSM is not used alone:
  it leaves out glass canopies, and falls to the ground in dark roofs that return few
  points.
"""

from __future__ import annotations

import json
import math
from dataclasses import dataclass, replace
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
#: Least share of the footprint that must come up to the points' P70 (issue #335). A P70
#: over the whole footprint is reached by 30% of it.
MIN_REACH = 0.3
REACH_TOLERANCE_M = 2.0
#: The combined heights are not used below this height above ground (m), which is too low
#: for a building: the footprint is empty, or its building is newer than the LiDAR.
MIN_COMBINED_M = 2.0
#: What the DSM must show over a hidden roof to limit its height, above the ground.
MIN_COVER_M = 1.5
FLOOR_HEIGHT_M = 3.0
DEFAULT_HEIGHT_M = 6.0
#: height_source -> confidence (plan §6.5 fixes only "default": 0.2).
CONFIDENCE = {"lidar_percentile": 0.8, "dsm": 0.6, "overture": 0.4, "model": 0.4, "default": 0.2}
#: Datasets whose building heights are estimated by a model from imagery, not mapped or
#: measured: such a record height says ``model`` (ADR 0108), so its evidence is modelled.
MODELLED_HEIGHT_DATASETS = frozenset({"Microsoft ML Buildings", "Google Open Buildings"})


@dataclass(frozen=True)
class Heights:
    ground: float
    roof: float  # absolute (the region's vertical datum)
    source: str  # lidar_percentile | dsm | overture | default
    confidence: float
    n_points: int
    #: How the points' P70 was checked against the whole footprint (issue #335): None
    #: when it holds, ``replaced`` when the combined heights gave the roof, and ``kept``
    #: when they are under ``MIN_COMBINED_M``.
    reach: str | None = None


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


def combined_heights(cells: FloatArray, points: FloatArray, cell_m: float) -> FloatArray:
    """One height per cell of ``cells`` (x, y, value of the DSM): the median of the
    ``points`` (x, y, z) in it, or its own value where there are none."""
    out = cells[:, 2].copy()
    if not len(points) or not len(cells):
        return out
    corner = cells[:, :2].min(axis=0)
    at_cell = np.rint((cells[:, :2] - corner) / cell_m).astype(np.int64)
    size = at_cell.max(axis=0) + 1
    index = np.full(size, -1, dtype=np.int64)
    index[at_cell[:, 0], at_cell[:, 1]] = np.arange(len(cells))
    at = np.floor((points[:, :2] - corner) / cell_m + 0.5).astype(np.int64)
    inside = np.all((at >= 0) & (at < size), axis=1)
    cell, z = index[at[inside, 0], at[inside, 1]], points[inside, 2]
    cell, z = cell[cell >= 0], z[cell >= 0]
    order = np.lexsort((z, cell))
    cell, z = cell[order], z[order]
    ids, first, count = np.unique(cell, return_index=True, return_counts=True)
    # the median of each cell's sorted run
    out[ids] = (z[first + (count - 1) // 2] + z[first + count // 2]) / 2
    return out


def lod1_heights(
    footprint: BaseGeometry,
    dem: Any,
    dsm: Any,
    lidar_z: FloatArray,
    overture_height: float | None,
    num_floors: int | None,
    lidar_xy: FloatArray | None = None,
    record_height_modelled: bool = False,
) -> Heights:
    """The block's heights (module docstring). ``lidar_xy`` places the class-6 points
    ``lidar_z``; without it their P70 is not checked against the footprint.
    ``record_height_modelled``: the record's height is a model's estimate
    (:data:`MODELLED_HEIGHT_DATASETS`), so it says ``model``, not ``overture``."""
    g = raster_values(dem, footprint.buffer(1.0))
    if not len(g):
        raise ValueError("no DEM cells around the footprint")
    ground = float(np.percentile(g, 10)) - 0.1
    lidar_z = np.asarray(lidar_z, dtype=np.float64)
    if dsm is not None and len(lidar_z):
        top = raster_values(dsm, footprint.buffer(1.0))
        top = top[np.isfinite(top)]
        if len(top):
            keep = lidar_z <= float(top.max()) + DSM_OUTLIER_M
            lidar_z = lidar_z[keep]
            lidar_xy = None if lidar_xy is None else lidar_xy[keep]
    n = len(lidar_z)
    if n >= MIN_LIDAR_POINTS:
        roof, source, reach = float(np.percentile(lidar_z, 70)), "lidar_percentile", None
        if dsm is not None and lidar_xy is not None:
            cells = raster_cells(dsm, footprint)
            points = np.column_stack([lidar_xy, lidar_z])
            z = combined_heights(cells, points, abs(dsm.transform.a))
            if len(z) and float(np.mean(z >= roof - REACH_TOLERANCE_M)) < MIN_REACH:
                combined = float(np.percentile(z, 70))
                reach = "kept"
                if combined - ground >= MIN_COMBINED_M:
                    roof, source, reach = combined, "dsm", "replaced"
        return Heights(ground, roof, source, CONFIDENCE[source], n, reach)
    if dsm is not None:
        d = raster_values(dsm, footprint)
        if len(d):
            return Heights(ground, float(np.percentile(d, 70)), "dsm", CONFIDENCE["dsm"], n)
    if overture_height is not None and np.isfinite(overture_height) and overture_height > 0:
        src = "model" if record_height_modelled else "overture"
        return Heights(ground, ground + float(overture_height), src, CONFIDENCE[src], n)
    if num_floors:
        return Heights(
            ground, ground + FLOOR_HEIGHT_M * num_floors, "overture", CONFIDENCE["overture"], n
        )
    return Heights(ground, ground + DEFAULT_HEIGHT_M, "default", CONFIDENCE["default"], n)


def below_cover(h: Heights, footprint: BaseGeometry, dsm: Any) -> Heights:
    """``h`` (a mapped or default height), lowered to what the DSM shows over a building
    whose own roof can't be seen: it can't stand higher than the trees that hide it. A DSM
    that shows next to nothing there (under ``MIN_COVER_M``) doesn't count."""
    top = raster_values(dsm, footprint)
    if not len(top):
        return h
    cover = float(np.percentile(top, 70))
    return replace(h, roof=min(h.roof, cover)) if cover - h.ground > MIN_COVER_M else h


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


def record_height_modelled(source_properties: str | None) -> bool:
    """Whether an Overture record's ``height`` comes from a dataset that estimates it
    (:data:`MODELLED_HEIGHT_DATASETS`), by the record's ``sources`` entry for
    ``/properties/height``."""
    import json

    if not source_properties:
        return False
    try:
        sources = json.loads(source_properties).get("sources") or []
    except (ValueError, AttributeError):
        return False
    return any(
        isinstance(x, dict)
        and x.get("property") == "/properties/height"
        and x.get("dataset") in MODELLED_HEIGHT_DATASETS
        for x in sources
    )
