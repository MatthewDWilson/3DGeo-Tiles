# SPDX-License-Identifier: AGPL-3.0-or-later
"""Canopy height model, tree tops, crowns and canopy patches (plan §6.8 steps 2-4).

Pure functions on arrays, so they can be tested on synthetic data. A :class:`Raster`
is north-up: row 0 is the top, ``(x0, y1)`` the top-left corner, ``res`` the cell size.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from rasterio.features import shapes
from rasterio.transform import Affine
from scipy import ndimage
from shapely.geometry.base import BaseGeometry
from skimage.feature import peak_local_max
from skimage.segmentation import watershed

FloatArray = npt.NDArray[np.float64]

#: Plan §6.8 constants.
MIN_TREE_HEIGHT_M = 3.0
CROWN_MASK_M = 2.0
MIN_CROWN_AREA_M2 = 4.0
MIN_PATCH_AREA_M2 = 10.0
WINDOW_BASE_M = 1.5
WINDOW_PER_M = 0.1


@dataclass(frozen=True)
class Raster:
    z: FloatArray
    x0: float
    y1: float
    res: float

    @property
    def transform(self) -> Affine:
        return Affine(self.res, 0, self.x0, 0, -self.res, self.y1)

    def centre(self, row: npt.ArrayLike, col: npt.ArrayLike) -> tuple[FloatArray, FloatArray]:
        r, c = np.asarray(row, dtype=np.float64), np.asarray(col, dtype=np.float64)
        return self.x0 + (c + 0.5) * self.res, self.y1 - (r + 0.5) * self.res


def build_chm(
    xyz_hag: FloatArray, x0: float, y1: float, width: int, height: int, res: float
) -> Raster:
    """Max height-above-ground per cell (§6.8 step 2, before smoothing); 0 where empty.

    ``xyz_hag`` is (n, 3) with the third column already height above ground.
    """
    z = np.zeros((height, width))
    if len(xyz_hag):
        col = np.floor((xyz_hag[:, 0] - x0) / res).astype(np.int64)
        row = np.floor((y1 - xyz_hag[:, 1]) / res).astype(np.int64)
        ok = (col >= 0) & (col < width) & (row >= 0) & (row < height)
        np.maximum.at(z, (row[ok], col[ok]), np.maximum(xyz_hag[ok, 2], 0.0))
    return Raster(z, x0, y1, res)


def smooth(chm: Raster, sigma_cells: float = 1.0) -> Raster:
    return Raster(ndimage.gaussian_filter(chm.z, sigma_cells), chm.x0, chm.y1, chm.res)


def tree_tops(chm: Raster) -> npt.NDArray[np.int64]:
    """Tree tops (row, col) on a smoothed CHM (§6.8 step 3).

    A top is at least ``MIN_TREE_HEIGHT_M`` high and the highest point within a circle
    of radius 1.5 m + 0.1 h around it. Candidates come from ``peak_local_max`` (1.5 m
    minimum distance); they are then visited from the highest down (ties by row, col)
    and kept only if no higher point and no kept top lies within their own window.
    """
    z = chm.z
    cand = peak_local_max(  # type: ignore[no-untyped-call]
        z,
        min_distance=max(1, round(WINDOW_BASE_M / chm.res)),
        threshold_abs=MIN_TREE_HEIGHT_M,
        exclude_border=False,
    )
    if not len(cand):
        return np.zeros((0, 2), dtype=np.int64)
    h = z[cand[:, 0], cand[:, 1]]
    order = np.lexsort((cand[:, 1], cand[:, 0], -h))
    kept: list[tuple[int, int]] = []
    taken = np.zeros(z.shape, dtype=bool)
    for i in order:
        r, c = int(cand[i, 0]), int(cand[i, 1])
        rad = (WINDOW_BASE_M + WINDOW_PER_M * h[i]) / chm.res
        k = int(np.ceil(rad))
        r0, r1 = max(0, r - k), min(z.shape[0], r + k + 1)
        c0, c1 = max(0, c - k), min(z.shape[1], c + k + 1)
        rr, cc = np.mgrid[r0:r1, c0:c1]
        disk = (rr - r) ** 2 + (cc - c) ** 2 <= rad**2
        if z[r0:r1, c0:c1][disk].max() > h[i] + 1e-9:
            continue
        if taken[r0:r1, c0:c1][disk].any():
            continue
        kept.append((r, c))
        taken[r, c] = True
    return np.asarray(kept, dtype=np.int64).reshape(-1, 2)


@dataclass(frozen=True)
class Tree:
    row: int
    col: int
    x: float
    y: float
    height: float  # raw CHM maximum inside the crown (m above ground)
    crown_area: float  # m²
    crown_radius: float  # m, of the circle with the crown's area
    #: placed on the crown-fill lattice (ADR 0100), not at a CHM peak
    filled: bool = False


@dataclass(frozen=True)
class Patch:
    polygon: shapely.Polygon | shapely.MultiPolygon
    height: float  # P90 of the raw CHM over the patch (m above ground)
    area: float


def crowns(
    raw: Raster, smoothed: Raster, tops: npt.NDArray[np.int64]
) -> tuple[list[Tree], npt.NDArray[np.int64]]:
    """Watershed crowns (§6.8 step 3) and the trees with crowns of at least 4 m².

    Returns the trees (ordered like ``tops``, small crowns dropped) and the label image
    (label k + 1 for ``tops[k]``; 0 outside every crown).
    """
    mask = smoothed.z > CROWN_MASK_M
    markers = np.zeros(raw.z.shape, dtype=np.int64)
    for k, (r, c) in enumerate(tops):
        markers[r, c] = k + 1
    labels = (
        watershed(-smoothed.z, markers, mask=mask)  # type: ignore[no-untyped-call]
        if len(tops)
        else np.zeros_like(markers)
    )
    cell = raw.res**2
    counts = np.bincount(labels.ravel(), minlength=len(tops) + 1)
    maxima = ndimage.maximum(raw.z, labels, index=np.arange(1, len(tops) + 1)) if len(tops) else []
    trees = []
    for k, (r, c) in enumerate(tops):
        area = float(counts[k + 1] * cell)
        if area < MIN_CROWN_AREA_M2:
            continue
        x, y = raw.centre(r, c)
        trees.append(
            Tree(
                int(r),
                int(c),
                float(x),
                float(y),
                float(maxima[k]),
                area,
                float(np.sqrt(area / np.pi)),
            )
        )
    return trees, labels


def canopy_patches(raw: Raster, smoothed: Raster, tree_mask: npt.NDArray[np.bool_]) -> list[Patch]:
    """Vegetation regions outside tree crowns, of at least 10 m² (§6.8 step 4).

    Regions are 8-connected cells of the smoothed CHM above 2 m. Each becomes the union
    of its cells, with the P90 of the raw CHM over it as the height.
    """
    veg = (smoothed.z > CROWN_MASK_M) & ~tree_mask
    labels, n = ndimage.label(veg, structure=np.ones((3, 3)))
    out: list[Patch] = []
    cell = raw.res**2
    if not n:
        return out
    counts = np.bincount(labels.ravel(), minlength=n + 1)
    for k, sl in enumerate(ndimage.find_objects(labels), start=1):
        if sl is None or counts[k] * cell < MIN_PATCH_AREA_M2:
            continue
        sel = labels[sl] == k
        x0 = raw.x0 + sl[1].start * raw.res
        y1 = raw.y1 - sl[0].start * raw.res
        transform = Affine(raw.res, 0, x0, 0, -raw.res, y1)
        geoms = [
            shapely.geometry.shape(g)
            for g, v in shapes(sel.astype(np.uint8), mask=sel, transform=transform)
            if v == 1
        ]
        poly = shapely.union_all(geoms)
        vals = raw.z[sl][sel]
        vals = vals[vals > 0]
        if not len(vals):
            continue
        out.append(Patch(poly, float(np.percentile(vals, 90)), float(counts[k] * cell)))
    return out


def smooth_outline(poly: BaseGeometry, radius_m: float) -> BaseGeometry:
    """A patch outline without the raster's stair-steps (ADR 0106): a closing then an
    opening by ``radius_m`` (round), then a simplify by a third of it. A patch narrower
    than ``2 x radius_m`` keeps the closing alone rather than vanish."""
    if radius_m <= 0 or poly.is_empty:
        return poly
    closed = poly.buffer(radius_m, quad_segs=4).buffer(-radius_m, quad_segs=4)
    opened = closed.buffer(-radius_m, quad_segs=4).buffer(radius_m, quad_segs=4)
    out = opened if opened.area >= 0.5 * poly.area else closed
    out = shapely.make_valid(out.simplify(radius_m / 3))
    return shapely.union_all(
        [g for g in shapely.get_parts(out) if g.geom_type == "Polygon" and g.area > 0]
    )


def _unit(ii: npt.NDArray[np.int64], jj: npt.NDArray[np.int64], k: int) -> Any:
    """A hash of lattice index ``(ii, jj)`` and salt ``k`` in [0, 1): SplitMix64 over the
    packed index and salt, so different salts give independent values. (Before vegetation
    algorithm 21 the salts only flipped low bits: the x and y jitters were tied, and
    (y − x) took four values per cell, which showed as diagonal rows; ADR 0100.)"""
    m = np.uint64(0xFFFFFFFFFFFFFFFF)
    with np.errstate(over="ignore"):
        z = (
            (ii.astype(np.uint64) & np.uint64(0xFFFFFFFF)) << np.uint64(32)
            | (jj.astype(np.uint64) & np.uint64(0xFFFFFFFF))
        ) ^ (np.uint64(k) * np.uint64(0x9E3779B97F4A7C15) & m)
        z = (z + np.uint64(0x9E3779B97F4A7C15)) & m
        z = ((z ^ (z >> np.uint64(30))) * np.uint64(0xBF58476D1CE4E5B9)) & m
        z = ((z ^ (z >> np.uint64(27))) * np.uint64(0x94D049BB133111EB)) & m
        z = z ^ (z >> np.uint64(31))
    return (z >> np.uint64(11)).astype(np.float64) / float(1 << 53)


#: The lattice jitter keeps this share of the spacing clear at each cell edge (ADR 0100).
JITTER_MARGIN = 0.15


def lattice(
    i0: int, i1: int, j0: int, j1: int, spacing_m: float
) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.float64], npt.NDArray[np.int64]]:
    """The global jittered lattice (ADR 0100) over index ranges ``[i0, i1) x [j0, j1)``:
    each point placed in the middle ``1 - 2 * JITTER_MARGIN`` of its own cell by two
    independent hashes of its index, so there are no rows, neighbours stay at least
    ``2 * JITTER_MARGIN`` x the spacing apart (tree IDs are 1 m positions), and
    neighbouring tiles place the same points along their seam. Also returns a per-point
    hash key."""
    gi, gj = np.meshgrid(np.arange(i0, i1), np.arange(j0, j1))
    ii, jj = gi.ravel().astype(np.int64), gj.ravel().astype(np.int64)
    span = 1.0 - 2.0 * JITTER_MARGIN
    x = (ii + JITTER_MARGIN + span * _unit(ii, jj, 1)) * spacing_m
    y = (jj + JITTER_MARGIN + span * _unit(ii, jj, 2)) * spacing_m
    key = ((ii * 73856093) ^ (jj * 19349663)) & 0x7FFFFFFF
    return x, y, key


def shrub_points(
    poly: BaseGeometry, spacing_m: float, bounds: tuple[float, float, float, float]
) -> tuple[npt.NDArray[np.float64], npt.NDArray[np.int64]]:
    """Shrub positions for a low-vegetation patch drawn close up (ADR 0107): the global
    lattice points inside ``poly`` and inside the half-open ``bounds`` (x0, y0, x1, y1),
    so a patch split over tiles gets each point once. Returns ``(xy, key)``."""
    if poly.is_empty:
        return np.zeros((0, 2)), np.zeros(0, dtype=np.int64)
    px0, py0, px1, py1 = poly.bounds
    bx0, by0, bx1, by1 = bounds
    x0, y0, x1, y1 = max(px0, bx0), max(py0, by0), min(px1, bx1), min(py1, by1)
    if x0 >= x1 or y0 >= y1:
        return np.zeros((0, 2)), np.zeros(0, dtype=np.int64)
    i0, i1 = int(np.floor(x0 / spacing_m)) - 1, int(np.ceil(x1 / spacing_m)) + 1
    j0, j1 = int(np.floor(y0 / spacing_m)) - 1, int(np.ceil(y1 / spacing_m)) + 1
    x, y, key = lattice(i0, i1, j0, j1, spacing_m)
    ok = (x >= bx0) & (x < bx1) & (y >= by0) & (y < by1)
    x, y, key = x[ok], y[ok], key[ok]
    inside = shapely.contains_xy(poly, x, y)
    order = np.lexsort((x[inside], y[inside]))
    xy = np.column_stack([x[inside], y[inside]])[order]
    return xy, key[inside][order]


def fill_crowns(
    trees: list[Tree],
    labels: npt.NDArray[np.int64],
    raw: Raster,
    smoothed: Raster,
    radius_per_m: float,
    spacing_m: float = 8.0,
    min_height_m: float = MIN_TREE_HEIGHT_M,
    radius_spread: float = 0.0,
    observed: BaseGeometry | None = None,
) -> list[Tree]:
    """Individual crowns for closed forest from a smooth canopy raster (ADR 0100).

    Watershed crowns larger than 1.5 x an allometric crown (radius ``radius_per_m`` x
    height) are replaced by trees on a global lattice of ``spacing_m``, each point
    placed in the middle 70% of its cell by a hash of its lattice index. The lattice is
    in world coordinates, so neighbouring cells place the same trees along their seam.
    A point becomes a tree where it falls in such a crown with the smoothed CHM at least
    ``min_height_m`` and no kept tree within 1.5 m. The tree's height is the raw CHM
    maximum within its allometric radius, and its crown is that radius, times a factor in
    ``[1 - radius_spread, 1 + radius_spread]`` drawn by a hash of the lattice point (ADR
    0100 amendment, 1 January 2027), so filled crowns are not all of one shape. A crown
    whose top lies in ``observed`` (where survey LiDAR resolves single crowns, ADR 0145)
    is never refilled."""
    big = {
        int(labels[t.row, t.col])
        for t in trees
        if labels[t.row, t.col]
        and t.crown_area > 1.5 * np.pi * (radius_per_m * t.height) ** 2
        and (observed is None or not shapely.contains_xy(observed, t.x, t.y))
    }
    if not big:
        return trees
    keep = [t for t in trees if int(labels[t.row, t.col]) not in big]
    res, (rows, cols) = raw.res, raw.z.shape
    x0, y1 = raw.x0, raw.y1
    i0, i1 = int(np.floor(x0 / spacing_m)) - 1, int(np.ceil((x0 + cols * res) / spacing_m)) + 1
    j0, j1 = int(np.floor((y1 - rows * res) / spacing_m)) - 1, int(np.ceil(y1 / spacing_m)) + 1
    x, y, key = lattice(i0, i1, j0, j1, spacing_m)
    factor = 1.0 + radius_spread * (2.0 * _unit(key, np.zeros_like(key), 3) - 1.0)
    c = np.floor((x - x0) / res).astype(np.int64)
    r = np.floor((y1 - y) / res).astype(np.int64)
    ok = (r >= 0) & (r < rows) & (c >= 0) & (c < cols)
    r, c, factor = r[ok], c[ok], factor[ok]
    sel = np.isin(labels[r, c], list(big)) & (smoothed.z[r, c] >= min_height_m)
    r, c, factor = r[sel], c[sel], factor[sel]
    order = np.lexsort((c, r))
    out = list(keep)
    taken = np.array([[t.x, t.y] for t in keep]) if keep else np.zeros((0, 2))
    for k in order:
        rk, ck = int(r[k]), int(c[k])
        xk, yk = raw.centre(rk, ck)
        if len(taken) and (((taken - (xk, yk)) ** 2).sum(1) < 1.5**2).any():
            continue
        h0 = float(smoothed.z[rk, ck])
        n = int(np.ceil(radius_per_m * h0 / res))
        h = float(raw.z[max(0, rk - n) : rk + n + 1, max(0, ck - n) : ck + n + 1].max())
        rad = radius_per_m * h * float(factor[k])
        out.append(Tree(rk, ck, float(xk), float(yk), h, float(np.pi * rad**2), rad, True))
    return out
