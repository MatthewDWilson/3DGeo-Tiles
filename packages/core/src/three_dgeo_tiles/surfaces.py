# SPDX-License-Identifier: AGPL-3.0-or-later
"""Shared helpers for the polygon surface layers, transport and water (plan §6.7).

- :func:`non_overlapping`: deterministic non-overlap (each polygon minus the union of
  the polygons placed before it).
- :func:`split_by_cells`: clip a geometry exactly to grid cells.
- :func:`triangulate`: constrained Delaunay triangulation of a polygon, optionally
  refined with interior Steiner points on a fixed grid, with shared vertices merged.
- :class:`DemSampler`: bilinear DEM heights at arbitrary points.
- :class:`TerrainSampler`: heights on the rendered L3 terrain meshes.
- :func:`surface_glb`: a smooth-shaded, vertex-coloured GLB with one feature per row.
"""

from __future__ import annotations

from collections import OrderedDict
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import rasterio
import shapely
from rasterio.windows import Window, from_bounds
from scipy import ndimage
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.crs import Anchor, enu_to_gltf, nztm_to_enu
from three_dgeo_tiles.detail import east_tangents
from three_dgeo_tiles.gltf.metadata import PropertyTable, build_property_table
from three_dgeo_tiles.gltf.writer import GltfEncoding, MaterialSpec, PrimitiveSpec, write_glb
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.terrain.mesh import MeshSampler, fill_nodata
from three_dgeo_tiles.terrain.stage import load_cell_mesh
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.grid import Cell, Grid

log = get_logger(__name__)
#: Snapping grid (m) for the GEOS fallbacks.
SNAP_GRID_M = 1e-3

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

#: Pieces smaller than this (m²) after differencing or clipping are slivers.
MIN_PIECE_AREA_M2 = 0.01
#: Vertices closer than this (m) are merged when re-indexing.
MERGE_TOL_M = 0.001


def polygons_of(geom: BaseGeometry | None) -> list[shapely.Polygon]:
    """The non-empty polygons in ``geom`` (any geometry type)."""
    if geom is None or geom.is_empty:
        return []
    parts = shapely.get_parts(geom)
    out: list[shapely.Polygon] = []
    for p in parts:
        if isinstance(p, shapely.Polygon):
            if not p.is_empty:
                out.append(p)
        elif isinstance(p, shapely.MultiPolygon | shapely.GeometryCollection):
            out.extend(polygons_of(p))
    return out


def robust_intersection(a: BaseGeometry, b: BaseGeometry) -> BaseGeometry:
    """``a ∩ b``; when GEOS raises a TopologyException (nearly coincident edges), both
    are repaired and snapped to a 1 mm grid and the intersection is retried. Inputs
    GEOS handles give exactly the old result."""
    try:
        return shapely.intersection(a, b)
    except shapely.errors.GEOSException:
        log.warning("intersection: GEOS failed; retrying on a 1 mm grid")
        return shapely.intersection(
            shapely.make_valid(a), shapely.make_valid(b), grid_size=SNAP_GRID_M
        )


def polygonal(geom: BaseGeometry | None, min_area: float = MIN_PIECE_AREA_M2) -> BaseGeometry:
    """``geom`` reduced to its polygons of at least ``min_area`` (possibly empty)."""
    polys = [p for p in polygons_of(geom) if p.area >= min_area]
    if not polys:
        return shapely.MultiPolygon()
    return polys[0] if len(polys) == 1 else shapely.MultiPolygon(polys)


def non_overlapping(items: Sequence[tuple[str, BaseGeometry]]) -> list[tuple[str, BaseGeometry]]:
    """Make ``items`` (key, polygon), **already in priority order**, non-overlapping.

    Each polygon loses the union of every polygon placed before it, so the result
    depends only on the order. Items that end up empty are dropped.
    """
    placed: list[BaseGeometry] = []
    bounds = np.zeros((0, 4))
    out: list[tuple[str, BaseGeometry]] = []
    for key, geom in items:
        g = shapely.make_valid(geom)
        if len(placed):
            b = np.asarray(g.bounds)
            hit = np.nonzero(
                (bounds[:, 0] <= b[2])
                & (bounds[:, 2] >= b[0])
                & (bounds[:, 1] <= b[3])
                & (bounds[:, 3] >= b[1])
            )[0]
            if len(hit):
                g = shapely.difference(g, shapely.union_all([placed[i] for i in hit]))
        g = polygonal(g)
        if g.is_empty:
            continue
        out.append((key, g))
        placed.append(g)
        bounds = np.vstack([bounds, np.asarray(g.bounds)])
    return out


def split_by_cells(
    geom: BaseGeometry, grid: Grid, level: int, within: BaseGeometry | None = None
) -> dict[Cell, BaseGeometry]:
    """``geom`` (clipped to ``within`` first) cut exactly along the cells of ``level``."""
    g = polygonal(shapely.intersection(geom, within) if within is not None else geom)
    out: dict[Cell, BaseGeometry] = {}
    if g.is_empty:
        return out
    for cell in grid.cells_intersecting(level, g):
        piece = polygonal(shapely.intersection(g, grid.polygon(cell)))
        if not piece.is_empty:
            out[cell] = piece
    return out


@dataclass(frozen=True)
class Surface:
    """A 2D triangulation: ``xy`` (n, 2) vertices and CCW ``tris`` (m, 3)."""

    xy: FloatArray
    tris: IndexArray

    @property
    def area(self) -> float:
        p = self.xy[self.tris]
        return float(np.abs(_cross(p)).sum() / 2)


def _cross(p: FloatArray) -> FloatArray:
    return (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (
        p[:, 2, 0] - p[:, 0, 0]
    )


def _grid_pieces(poly: shapely.Polygon, step: float) -> list[shapely.Polygon]:
    x0, y0, x1, y1 = poly.bounds
    ix = np.arange(np.floor(x0 / step), np.ceil(x1 / step))
    iy = np.arange(np.floor(y0 / step), np.ceil(y1 / step))
    gx, gy = np.meshgrid(ix * step, iy * step)
    boxes = shapely.box(gx.ravel(), gy.ravel(), gx.ravel() + step, gy.ravel() + step)
    shapely.prepare(poly)
    hit = shapely.intersects(poly, boxes)
    cut = shapely.intersection(poly, boxes[hit])
    return [p for g in cut for p in polygons_of(g) if p.area > 1e-6]


def _cdt_one_by_one(pieces: npt.NDArray[np.object_]) -> npt.NDArray[np.object_]:
    """GEOS can fail on a nearly degenerate piece ("Unable to find a convex corner",
    an Auckland road, ADR 0028). Triangulate piece by piece; a piece that fails is
    snapped to a 1 mm grid and repaired, then tried again (or dropped if it still
    fails: such a sliver has no visible area)."""
    out = []
    for piece in pieces:
        try:
            out.append(shapely.get_parts(shapely.constrained_delaunay_triangles(piece)))
            continue
        except shapely.errors.GEOSException:
            pass
        fixed = shapely.make_valid(shapely.set_precision(piece, SNAP_GRID_M))
        for part in polygons_of(fixed):
            try:
                out.append(shapely.get_parts(shapely.constrained_delaunay_triangles(part)))
            except shapely.errors.GEOSException:
                log.warning("triangulation dropped a piece", area_m2=round(part.area, 4))
    return np.concatenate(out) if out else np.zeros(0, dtype=object)


def triangulate(
    geom: BaseGeometry, *, segment_m: float | None = None, steiner_m: float | None = None
) -> Surface:
    """Constrained Delaunay triangulation of ``geom`` (plan §6.7 steps 4-5).

    ``segment_m`` densifies the boundary (``shapely.segmentize``). ``steiner_m`` adds
    interior vertices on a fixed ``steiner_m`` grid aligned to the CRS origin: the
    polygon is cut along the grid lines and each piece is triangulated, so every grid
    node inside becomes a vertex and no triangle spans more than one grid square.
    Coincident vertices are merged (1 mm) and all triangles are counter-clockwise.
    """
    pieces: list[shapely.Polygon] = []
    for poly in polygons_of(geom):
        pieces.extend(_grid_pieces(poly, steiner_m) if steiner_m else [poly])
    if not pieces:
        return Surface(np.zeros((0, 2)), np.zeros((0, 3), dtype=np.int64))
    arr = np.asarray(pieces, dtype=object)
    if segment_m:
        arr = shapely.segmentize(arr, segment_m)
    try:
        tris_geom = shapely.get_parts(shapely.constrained_delaunay_triangles(arr))
    except shapely.errors.GEOSException:
        tris_geom = _cdt_one_by_one(arr)
    tris_geom = tris_geom[shapely.get_type_id(tris_geom) == 3]
    if not len(tris_geom):
        return Surface(np.zeros((0, 2)), np.zeros((0, 3), dtype=np.int64))
    ring = shapely.get_coordinates(shapely.get_exterior_ring(tris_geom)).reshape(-1, 4, 2)
    p = ring[:, :3, :]
    c = _cross(p)
    keep = np.abs(c) > 1e-9
    p, c = p[keep], c[keep]
    p[c < 0] = p[c < 0][:, ::-1]
    flat = p.reshape(-1, 2)
    key = np.round(flat / MERGE_TOL_M).astype(np.int64)
    _, first, inverse = np.unique(key, axis=0, return_index=True, return_inverse=True)
    xy = flat[first]
    tris = inverse.reshape(-1, 3).astype(np.int64)
    ok = (tris[:, 0] != tris[:, 1]) & (tris[:, 1] != tris[:, 2]) & (tris[:, 0] != tris[:, 2])
    return Surface(xy, tris[ok])


def clamped_window(ds: Any, bounds: tuple[float, float, float, float], pad: float) -> Window:
    """The window of ``ds`` covering ``bounds`` plus ``pad``, clamped into the raster and
    never empty: features may run far outside a prepared raster (a road leaving the AOI
    plus pad, ADR 0097), and a window wholly outside then reads the nearest edge."""
    w = (
        from_bounds(
            bounds[0] - pad, bounds[1] - pad, bounds[2] + pad, bounds[3] + pad, ds.transform
        )
        .round_lengths()
        .round_offsets()
    )
    c0 = min(max(int(w.col_off), 0), ds.width - 1)
    r0 = min(max(int(w.row_off), 0), ds.height - 1)
    c1 = max(min(int(w.col_off + w.width), ds.width), c0 + 1)
    r1 = max(min(int(w.row_off + w.height), ds.height), r0 + 1)
    return Window(c0, r0, c1 - c0, r1 - r0)


class DemSampler:
    """Bilinear heights from a north-up DEM GeoTIFF, held in memory, gaps filled.

    ``bounds`` (x0, y0, x1, y1) limits the read to a window (plus a 2-pixel margin).
    """

    def __init__(
        self, path: Path | str, bounds: tuple[float, float, float, float] | None = None
    ) -> None:
        with rasterio.open(path) as ds:
            self.res = float(ds.transform.a)
            window = None
            if bounds is not None:
                window = clamped_window(ds, bounds, 2 * self.res)
            z = ds.read(1, masked=True, window=window)
            if window is not None and np.ma.count(z) == 0:
                # Outside the data (the nodata pad of a prepared raster): fill from the
                # whole raster, so the nearest valid heights carry out (ADR 0097).
                window = None
                z = ds.read(1, masked=True)
            t = ds.window_transform(window) if window is not None else ds.transform
            self.left = float(t.c)
            self.top = float(t.f)
        arr = np.ma.filled(z.astype(np.float32), np.nan)
        self.z = fill_nodata(arr, np.isfinite(arr))

    def __call__(self, x: npt.ArrayLike, y: npt.ArrayLike) -> FloatArray:
        xa, ya = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
        cols = (xa - self.left) / self.res - 0.5
        rows = (self.top - ya) / self.res - 0.5
        out = ndimage.map_coordinates(self.z, [rows, cols], order=1, mode="nearest")
        return np.asarray(out, dtype=np.float64)


#: Leaf meshes a :class:`TerrainSampler` keeps loaded. Each costs about 20 MB with its
#: triangle finder (Franz Josef, 0.82.0), so the cache is bounded: unbounded, a
#: whole-AOI stage over a 100 km² block held most of 1,640 meshes (ADR 0080's 14 GB
#: peak in ``water``). Heights do not depend on it, only the time spent reloading.
MAX_CACHED_MESHES = 64


class TerrainSampler:
    """Heights on the rendered leaf-level terrain meshes (NaN where there is none).

    Loaded meshes are kept in a least-recently-used cache of ``max_cached`` entries."""

    def __init__(
        self, meshes: Mapping[str, str], cell_size: float, max_cached: int = MAX_CACHED_MESHES
    ) -> None:
        self.meshes = dict(meshes)
        self.size = cell_size
        self.max_cached = max(1, int(max_cached))
        self._cache: OrderedDict[str, MeshSampler] = OrderedDict()
        self.loads = 0  # meshes read, for tests and logs

    def _sampler(self, path: str) -> MeshSampler:
        s = self._cache.get(path)
        if s is not None:
            self._cache.move_to_end(path)
            return s
        s = MeshSampler(load_cell_mesh(Path(path)))
        self.loads += 1
        self._cache[path] = s
        if len(self._cache) > self.max_cached:
            self._cache.popitem(last=False)
        return s

    def __call__(self, x: npt.ArrayLike, y: npt.ArrayLike) -> FloatArray:
        xa, ya = np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64)
        out = np.full(len(xa), np.nan)
        cx = np.floor(xa / self.size).astype(np.int64)
        cy = np.floor(ya / self.size).astype(np.int64)
        for key in sorted(set(zip(cx.tolist(), cy.tolist(), strict=True))):
            path = self.meshes.get(f"{key[0]}_{key[1]}")
            if path is None:
                continue
            sel = (cx == key[0]) & (cy == key[1])
            out[sel] = self._sampler(path)(xa[sel], ya[sel])
        return out


#: Grid points tested per band in :func:`interior_samples` (about 16 MB of coordinates).
_SAMPLE_BAND = 1_000_000


def interior_samples(geom: BaseGeometry, step: float) -> FloatArray:
    """Points of a ``step`` grid (offset by half a step) inside ``geom``, as (n, 2)."""
    x0, y0, x1, y1 = geom.bounds
    xs = np.arange(np.floor(x0 / step) * step + step / 2, x1, step)
    ys = np.arange(np.floor(y0 / step) * step + step / 2, y1, step)
    if not len(xs) or not len(ys):
        return np.zeros((0, 2))
    # Rows in bands, tested as coordinates (``contains_xy``): no Point objects and no
    # whole-bbox grid. On Franz Josef's braided riverbed the old full grid of Points
    # held about 10 GB (ADR 0080's water peak). Same points, same (row-major) order.
    shapely.prepare(geom)
    rows = max(1, _SAMPLE_BAND // len(xs))
    parts = []
    for i in range(0, len(ys), rows):
        mx, my = np.meshgrid(xs, ys[i : i + rows])
        bx, by = mx.ravel(), my.ravel()
        inside = shapely.contains_xy(geom, bx, by)
        parts.append(np.column_stack([bx[inside], by[inside]]))
    return np.concatenate(parts)


def surface_height_at(
    xyz: FloatArray, tris: IndexArray, x: FloatArray, y: FloatArray
) -> FloatArray:
    """Linear interpolation on a draped triangulation at (x, y); NaN outside it.

    matplotlib's TriFinder rejects a triangulation with overlapping or degenerate
    triangles ("Triangulation is invalid"; a Christchurch road, ADR 0028). Then each
    point takes the lowest-numbered non-degenerate triangle that contains it."""
    from matplotlib.tri import LinearTriInterpolator, Triangulation

    try:
        tri = Triangulation(xyz[:, 0], xyz[:, 1], tris)
        z = LinearTriInterpolator(tri, xyz[:, 2])(x, y)
    except RuntimeError:
        return _height_by_search(xyz, tris, np.asarray(x, float), np.asarray(y, float))
    return np.ma.filled(np.asarray(z, dtype=np.float64), np.nan)


def _height_by_search(
    xyz: FloatArray, tris: IndexArray, x: FloatArray, y: FloatArray
) -> FloatArray:
    out = np.full(x.shape, np.nan)
    p = xyz[tris]  # (n, 3, 3)
    a, b, c = p[:, 0], p[:, 1], p[:, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    ok = np.flatnonzero(np.abs(det) > 1e-12)
    if not len(ok) or not x.size:
        return out
    tree = shapely.STRtree(shapely.polygons(p[ok][:, :, :2]))
    qi, ti = tree.query(shapely.points(x.ravel(), y.ravel()), predicate="intersects")
    if not len(qi):
        return out
    order = np.lexsort((ok[ti], qi))  # per point, the lowest triangle index first
    qi, ti = qi[order], ti[order]
    first = np.r_[True, qi[1:] != qi[:-1]]
    qi, t = qi[first], ok[ti[first]]
    px, py = x.ravel()[qi], y.ravel()[qi]
    a, b, c, d = a[t], b[t], c[t], det[t]
    l1 = ((b[:, 1] - c[:, 1]) * (px - c[:, 0]) + (c[:, 0] - b[:, 0]) * (py - c[:, 1])) / d
    l2 = ((c[:, 1] - a[:, 1]) * (px - c[:, 0]) + (a[:, 0] - c[:, 0]) * (py - c[:, 1])) / d
    flat = out.reshape(-1)
    flat[qi] = l1 * a[:, 2] + l2 * b[:, 2] + (1 - l1 - l2) * c[:, 2]
    return out


@dataclass(frozen=True)
class FeatureMesh:
    """One feature's piece in one tile: ``xyz`` as (x, y, H) in the processing CRS and
    CCW ``tris``, with a colour (or, if ``vertex_rgba`` is given, one per vertex)."""

    row: Mapping[str, Any]
    xyz: FloatArray
    tris: IndexArray
    rgba: tuple[int, int, int, int]
    vertex_rgba: npt.NDArray[np.uint8] | None = None
    uv: FloatArray | None = None  # TEXCOORD_0, for a textured material
    #: This piece's material; None means the ``material`` given to :func:`surface_glb`.
    material: MaterialSpec | None = None
    #: Per-vertex season codes (ADR 0092, 0095), written when :func:`surface_glb` gets
    #: ``extra_label``; None writes zeros (never changes).
    season_codes: npt.NDArray[np.integer[Any]] | None = None


def _vertex_normals(p: FloatArray, tris: IndexArray) -> FloatArray:
    f = np.cross(p[tris[:, 1]] - p[tris[:, 0]], p[tris[:, 2]] - p[tris[:, 0]])
    n = np.zeros_like(p)
    for k in range(3):
        np.add.at(n, tris[:, k], f)
    length = np.linalg.norm(n, axis=1, keepdims=True)
    return np.where(length > 0, n / np.where(length > 0, length, 1.0), [0.0, 0.0, 1.0])


def surface_glb(
    path: Path,
    items: Iterable[FeatureMesh],
    anchor: Anchor,
    transformer: Any,
    material: MaterialSpec,
    label: str,
    property_keys: Sequence[str],
    *,
    level_normals: bool = False,
    encoding: GltfEncoding | None = None,
    extra_label: str | None = None,
    extra_table: Callable[[int], PropertyTable] | None = None,
    schema: dict[str, Any] | None = None,
) -> tuple[Box, int]:
    """Smooth-shaded GLB of ``items``, one property-table row per ``feature_id``.

    ``extra_label`` gives every primitive a second feature-ID set with that label: the
    pieces' ``season_codes``, or zeros (ADR 0095). ``None`` writes no second set.
    ``extra_table(max value)`` builds the property table that set points to, declared
    in ``schema``.

    ``level_normals`` points every normal straight up (the local ENU +Z), so a surface
    that is level in reality (water) shades as level even where its mesh follows the
    terrain.

    Pieces of the same feature share one row (and one feature index). Rows are sorted
    by ``feature_id``; geometry follows the same order.
    """
    by_fid: dict[str, list[FeatureMesh]] = {}
    for it in items:
        by_fid.setdefault(str(it.row["feature_id"]), []).append(it)
    fids = sorted(by_fid)
    # One primitive per material (issue 5): ``material`` first, then the others by
    # name. Every primitive indexes the same property table.
    groups: dict[str, dict[str, Any]] = {}
    for i, fid in enumerate(fids):
        for it in by_fid[fid]:
            mat = it.material or material
            g = groups.setdefault(
                mat.name,
                {"material": mat, "pos": [], "nrm": [], "col": [], "ids": [], "idx": [],
                 "uvs": [], "codes": [], "offset": 0},
            )  # fmt: skip
            if g["material"] != mat:
                raise ValueError(f"{label}: two materials named {mat.name!r}")
            enu = nztm_to_enu(it.xyz, anchor, transformer)
            g["pos"].append(enu)
            g["nrm"].append(
                np.tile([0.0, 0.0, 1.0], (len(enu), 1))
                if level_normals
                else _vertex_normals(enu, it.tris)
            )
            g["col"].append(
                it.vertex_rgba.astype(np.uint8)
                if it.vertex_rgba is not None
                else np.tile(np.asarray(it.rgba, dtype=np.uint8), (len(enu), 1))
            )
            g["ids"].append(np.full(len(enu), i, dtype=np.int64))
            g["codes"].append(
                np.zeros(len(enu), dtype=np.int64)
                if it.season_codes is None
                else np.asarray(it.season_codes, dtype=np.int64)
            )
            if it.uv is not None:
                g["uvs"].append(np.asarray(it.uv, dtype=np.float64))
            g["idx"].append(it.tris + g["offset"])
            g["offset"] += len(enu)
    order = sorted(groups, key=lambda n: (n != material.name, n))
    specs = []
    for name in order:
        g = groups[name]
        if g["uvs"] and len(g["uvs"]) != len(g["pos"]):
            raise ValueError(f"{label}: some pieces have texture coordinates and some do not")
        enu_g = np.concatenate(g["pos"])
        normals_g = enu_to_gltf(np.concatenate(g["nrm"]))
        specs.append(
            PrimitiveSpec(
                positions=enu_to_gltf(enu_g),
                normals=normals_g,
                # a normal map needs a tangent space (ADR 0110); other materials: none
                tangents=(
                    east_tangents(len(enu_g)) if g["material"].normal_texture is not None else None
                ),
                indices=np.concatenate(g["idx"]),
                feature_ids=np.concatenate(g["ids"]),
                colors=np.concatenate(g["col"]),
                texcoords=np.concatenate(g["uvs"]) if g["uvs"] else None,
                material=g["material"],
                label=label,  # the layer's feature-ID label, as in buildings
                extra_feature_ids=(
                    (extra_label, np.concatenate(g["codes"])) if extra_label else None
                ),
            )
        )
    enu_all = np.concatenate([p for n in order for p in groups[n]["pos"]])
    rows = [
        {k: by_fid[f][0].row[k] for k in property_keys if by_fid[f][0].row.get(k) is not None}
        for f in fids
    ]
    xtable = None
    if extra_label and extra_table is not None:
        xmax = max(int(c.max()) for n in order for c in groups[n]["codes"] if c.size)
        xtable = extra_table(xmax)
    size = write_glb(
        path, specs, build_property_table(rows), schema, encoding=encoding, extra_table=xtable
    )
    return Box.from_points(enu_all), size


def hex_rgba(colour: str, alpha: float = 1.0) -> tuple[int, int, int, int]:
    """``#rrggbb`` plus alpha in [0, 1] as an RGBA byte tuple."""
    c = colour.lstrip("#")
    if len(c) != 6:
        raise ValueError(f"not a #rrggbb colour: {colour!r}")
    return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), round(255 * alpha))
