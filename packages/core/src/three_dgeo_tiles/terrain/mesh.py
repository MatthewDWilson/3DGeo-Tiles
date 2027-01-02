# SPDX-License-Identifier: AGPL-3.0-or-later
"""Terrain cell meshing (plan §6.4 steps 1-5), in
processing-CRS metres and heights (NZTM and NZVD2016 in NZ).

Node grid: a cell ``[x0, x1) x [y0, y1)`` gets ``n x n`` nodes (n = 257) with spacing
``s / (n - 1)``. Row 0 is the **north** edge (y1) and column 0 the west edge (x0), so
``grid[r, c]`` is the height at ``(x0 + c*step, y1 - r*step)``. Neighbouring cells sample
identical positions along a shared edge.

pymartini returns vertices as ``(col, row)``. With row 0 at the north edge its
triangles are counter-clockwise viewed from above (checked in the M5 spike and in
``test_terrain_mesh``).
"""

from __future__ import annotations

from dataclasses import dataclass

import mapbox_earcut
import numpy as np
import numpy.typing as npt
import shapely
from matplotlib.tri import LinearTriInterpolator, Triangulation
from pymartini import Martini
from scipy import ndimage
from shapely.geometry.base import BaseGeometry

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]
#: Coordinates closer than this to a cell edge count as on it (metres).
EDGE_TOL = 1e-6


@dataclass(frozen=True)
class NodeGrid:
    x0: float
    y1: float
    step: float
    z: npt.NDArray[np.float32]  # (n, n), row 0 = north

    @property
    def n(self) -> int:
        return int(self.z.shape[0])

    @property
    def bounds(self) -> tuple[float, float, float, float]:
        size = self.step * (self.n - 1)
        return (self.x0, self.y1 - size, self.x0 + size, self.y1)


@dataclass
class Mesh:
    """Triangle mesh: ``xyz`` (m, 3) in the processing CRS (x, y, H), ``tris`` (k, 3)."""

    xyz: FloatArray
    tris: IndexArray

    def area_2d(self) -> float:
        p = self.xyz[self.tris][:, :, :2]
        return float(np.abs(_cross2(p)).sum() / 2)


def _cross2(p: FloatArray) -> FloatArray:
    """Twice the signed area of each triangle in ``p`` (k, 3, 2+); > 0 is CCW from above."""
    out: FloatArray = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (
        p[:, 1, 1] - p[:, 0, 1]
    ) * (p[:, 2, 0] - p[:, 0, 0])
    return out


def fill_nodata(
    arr: npt.NDArray[np.float32], valid: npt.NDArray[np.bool_]
) -> npt.NDArray[np.float32]:
    """Replace invalid cells by the nearest valid value (heights outside the DEM only
    shape triangles that the AOI clip removes)."""
    if valid.all():
        return arr
    if not valid.any():
        raise ValueError("no valid DEM values in the window")
    idx = ndimage.distance_transform_edt(~valid, return_distances=False, return_indices=True)
    out: npt.NDArray[np.float32] = arr[tuple(idx)]
    return out


def sample_nodes(
    dem: npt.NDArray[np.float32],
    dem_left: float,
    dem_top: float,
    res: float,
    cell: tuple[float, float, float, float],
    n: int,
) -> NodeGrid:
    """Bilinearly sample a north-up DEM (pixel edges at ``dem_left``/``dem_top``) at the
    ``n x n`` node grid of ``cell``. ``dem`` must already be gap-filled."""
    x0, _, x1, y1 = cell
    step = (x1 - x0) / (n - 1)
    k = np.arange(n, dtype=np.float64)
    cols = (x0 + k * step - dem_left) / res - 0.5
    rows = (dem_top - (y1 - k * step)) / res - 0.5
    rr, cc = np.meshgrid(rows, cols, indexing="ij")
    z = ndimage.map_coordinates(dem, [rr, cc], order=1, mode="nearest").astype(np.float32)
    return NodeGrid(x0, y1, step, z)


def martini_mesh(grid: NodeGrid, max_error: float) -> tuple[Mesh, npt.NDArray[np.uint16]]:
    """RTIN mesh of ``grid`` within ``max_error`` of the nodes. Also returns the vertices
    in grid units ``(col, row)`` (for :func:`MeshSampler`)."""
    tile = Martini(grid.n).create_tile(np.ascontiguousarray(grid.z, dtype=np.float32))
    v, t = tile.get_mesh(max_error)
    cr = v.reshape(-1, 2)
    tris = t.reshape(-1, 3).astype(np.int64)
    c, r = cr[:, 0].astype(np.int64), cr[:, 1].astype(np.int64)
    xyz = np.column_stack(
        [grid.x0 + c * grid.step, grid.y1 - r * grid.step, grid.z[r, c].astype(np.float64)]
    )
    return Mesh(xyz, tris), cr


class MeshSampler:
    """Linear interpolation on a mesh's triangles at arbitrary (x, y)."""

    def __init__(self, mesh: Mesh) -> None:
        tri = Triangulation(mesh.xyz[:, 0], mesh.xyz[:, 1], mesh.tris)
        self._interp = LinearTriInterpolator(tri, mesh.xyz[:, 2])

    def __call__(self, x: npt.ArrayLike, y: npt.ArrayLike) -> FloatArray:
        """Heights at (x, y); NaN outside the mesh."""
        z = self._interp(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
        return np.ma.filled(z.astype(np.float64), np.nan)


def lower_to_ceiling(
    mesh: Mesh, px: FloatArray, py: FloatArray, ceiling: FloatArray, passes: int = 4
) -> tuple[Mesh, float]:
    """Lower the mesh so it is nowhere above ``ceiling`` at the points (px, py).

    Each pass interpolates the mesh at the points; every triangle with a point above
    its ceiling has its three vertices lowered by the largest excess. Returns the new
    mesh and the largest amount any vertex was lowered (ADR 0030)."""
    if not len(px) or not len(mesh.tris):
        return mesh, 0.0
    tri = Triangulation(mesh.xyz[:, 0], mesh.xyz[:, 1], mesh.tris)
    finder = tri.get_trifinder()
    owner = np.asarray(finder(px, py), dtype=np.int64)
    ok = owner >= 0
    px, py, ceiling, owner = px[ok], py[ok], ceiling[ok], owner[ok]
    z0 = mesh.xyz[:, 2].copy()
    z = z0.copy()
    for _ in range(passes):
        h = np.ma.filled(LinearTriInterpolator(tri, z)(px, py).astype(np.float64), np.nan)
        excess = np.where(np.isfinite(h), h - ceiling, 0.0)
        if excess.max(initial=0.0) <= 1e-4:
            break
        need = np.zeros(len(mesh.tris))
        np.maximum.at(need, owner, np.maximum(excess, 0.0))
        drop = np.zeros(len(z))
        for k in range(3):
            np.maximum.at(drop, mesh.tris[:, k], need)
        z -= drop
    xyz = mesh.xyz.copy()
    xyz[:, 2] = z
    return Mesh(xyz, mesh.tris), float((z0 - z).max(initial=0.0))


def clip_to_polygon(mesh: Mesh, poly: BaseGeometry) -> Mesh:
    """Exact clip (plan §6.4 step 3). Triangles inside ``poly`` are kept as they are;
    boundary triangles are intersected with ``poly`` and the pieces re-triangulated
    with earcut, Z on the original triangle's plane. Output triangles are CCW."""
    p = mesh.xyz[mesh.tris]  # (k, 3, 3)
    rings = np.concatenate([p[:, :, :2], p[:, :1, :2]], axis=1)
    tri_geoms = shapely.polygons(rings)
    shapely.prepare(poly)
    inside = shapely.contains(poly, tri_geoms)
    touching = ~inside & shapely.intersects(poly, tri_geoms)
    keep = mesh.tris[inside]
    xyz = [mesh.xyz]
    tris = [keep]
    base = len(mesh.xyz)
    for k in np.flatnonzero(touching):
        piece = shapely.intersection(tri_geoms[k], poly)
        plane = _plane(p[k])
        for part in _polygons(piece):
            v, t = _earcut(part)
            if not len(t):
                continue
            z = plane[0] * v[:, 0] + plane[1] * v[:, 1] + plane[2]
            xyz.append(np.column_stack([v, z]))
            tris.append(t + base)
            base += len(v)
    out = Mesh(np.concatenate(xyz), np.concatenate(tris).astype(np.int64))
    return compact(_drop_degenerate(_ccw(out)))


def compact(mesh: Mesh) -> Mesh:
    """Drop vertices no triangle uses (keeps the order of the rest)."""
    used = np.unique(mesh.tris)
    remap = np.full(len(mesh.xyz), -1, dtype=np.int64)
    remap[used] = np.arange(len(used))
    return Mesh(mesh.xyz[used], remap[mesh.tris])


def _plane(tri: FloatArray) -> tuple[float, float, float]:
    """(a, b, c) with z = a x + b y + c through the three points of ``tri`` (3, 3)."""
    a = np.column_stack([tri[:, 0], tri[:, 1], np.ones(3)])
    sol = np.linalg.solve(a, tri[:, 2])
    return float(sol[0]), float(sol[1]), float(sol[2])


def _polygons(g: BaseGeometry) -> list[shapely.Polygon]:
    if g.is_empty:
        return []
    if g.geom_type == "Polygon":
        return [g]
    if hasattr(g, "geoms"):
        return [q for part in g.geoms for q in _polygons(part)]
    return []  # points and lines: zero area


def _earcut(poly: shapely.Polygon) -> tuple[FloatArray, IndexArray]:
    rings = [np.asarray(poly.exterior.coords)[:-1, :2]]
    rings += [np.asarray(r.coords)[:-1, :2] for r in poly.interiors]
    verts = np.concatenate(rings)
    ends = np.cumsum([len(r) for r in rings]).astype(np.uint32)
    idx = mapbox_earcut.triangulate_float64(verts, ends).astype(np.int64)
    return verts, idx.reshape(-1, 3)


def _ccw(mesh: Mesh) -> Mesh:
    tris = mesh.tris.copy()
    cw = _cross2(mesh.xyz[tris]) < 0
    tris[cw] = tris[cw][:, [0, 2, 1]]
    return Mesh(mesh.xyz, tris)


def _drop_degenerate(mesh: Mesh, min_area: float = 1e-8) -> Mesh:
    a = np.abs(_cross2(mesh.xyz[mesh.tris])) / 2
    return Mesh(mesh.xyz, mesh.tris[a > min_area])


def add_skirts(
    mesh: Mesh, cell: tuple[float, float, float, float], depth: float
) -> tuple[Mesh, int]:
    """Add vertical skirts below every triangle edge lying on the cell boundary
    (plan §6.4 step 4); edges on the AOI boundary get none. Skirt faces point outward.
    Returns the new mesh and the number of skirt quads."""
    x0, y0, x1, y1 = cell
    xy = mesh.xyz[:, :2]
    on_line = [
        np.abs(xy[:, 0] - x0) < EDGE_TOL,
        np.abs(xy[:, 0] - x1) < EDGE_TOL,
        np.abs(xy[:, 1] - y0) < EDGE_TOL,
        np.abs(xy[:, 1] - y1) < EDGE_TOL,
    ]
    edges = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        ia, ib = mesh.tris[:, i], mesh.tris[:, j]
        hit = np.zeros(len(mesh.tris), dtype=bool)
        for line in on_line:
            hit |= line[ia] & line[ib]
        edges.append(np.column_stack([ia[hit], ib[hit]]))
    e = np.concatenate(edges) if edges else np.zeros((0, 2), dtype=np.int64)
    if not len(e):
        return mesh, 0
    # Directed a->b is CCW around the triangle, so outward is to its right.
    used = np.unique(e)
    low_index = np.full(len(mesh.xyz), -1, dtype=np.int64)
    low_index[used] = len(mesh.xyz) + np.arange(len(used))
    low = mesh.xyz[used].copy()
    low[:, 2] -= depth
    a, b = e[:, 0], e[:, 1]
    al, bl = low_index[a], low_index[b]
    skirt = np.concatenate([np.column_stack([a, bl, b]), np.column_stack([a, al, bl])])
    return Mesh(np.concatenate([mesh.xyz, low]), np.concatenate([mesh.tris, skirt])), len(e)


def texcoords(xy: FloatArray, cell: tuple[float, float, float, float]) -> FloatArray:
    """glTF UVs from processing-CRS x/y relative to the cell (origin top-left, v down)."""
    x0, y0, x1, y1 = cell
    u = (xy[:, 0] - x0) / (x1 - x0)
    v = (y1 - xy[:, 1]) / (y1 - y0)
    out: FloatArray = np.column_stack([u, v])
    return out
