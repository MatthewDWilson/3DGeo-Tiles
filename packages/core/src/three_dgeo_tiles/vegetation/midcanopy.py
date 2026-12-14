# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mid-level canopy surfaces (#52, ADR 0049): a coarse 3D canopy at L1 and L2 that the
individual trees replace at L3, so bush keeps its relief from a distance.

Each L2 batch cell returns its smoothed CHM averaged onto a ``block_res`` grid (with
the canopy share of each block and the DEM height). The stage mosaics those blocks
over the AOI, averages them again per level, and meshes the canopy blocks as a
height field: node heights are DEM plus the mean canopy height of the four blocks
around the node (zero outside the canopy), so edges round down towards the ground,
and a wall drops each outer edge to the ground. Nodes come from the AOI-wide grid,
so neighbouring tiles share their edge heights exactly.
"""

from __future__ import annotations

import base64
import warnings
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

#: A block is canopy when at least this share of its CHM pixels is vegetation.
MIN_SHARE = 0.5
#: Walls go this far below the DEM, so no sliver of sky shows under an edge.
WALL_SINK_M = 0.5


def _enc(a: FloatArray, dtype: str) -> str:
    return base64.b64encode(np.ascontiguousarray(a, dtype).tobytes()).decode()


def _dec(s: str, dtype: str, shape: tuple[int, int]) -> FloatArray:
    return np.frombuffer(base64.b64decode(s), dtype).astype(np.float64).reshape(shape)


def block_mean(a: FloatArray, f: int) -> FloatArray:
    """Mean over ``f`` x ``f`` blocks (the shape must divide by ``f``)."""
    h, w = a.shape
    return a.reshape(h // f, f, w // f, f).mean(axis=(1, 3))


def cell_blocks(
    chm: FloatArray,
    core_rc: tuple[int, int, int, int],
    chm_res: float,
    block_res: float,
    min_height: float,
    keep: npt.NDArray[np.bool_],
    ground: FloatArray,
) -> dict[str, Any]:
    """One cell's blocks. ``chm`` is the smoothed CHM window, ``core_rc`` the (row0,
    col0, rows, cols) of the cell inside it. ``keep`` (block grid) is False inside
    buildings and outside the AOI; ``ground`` is the DEM at block centres."""
    r0, c0, nr, nc = core_rc
    z = chm[r0 : r0 + nr, c0 : c0 + nc]
    f = round(block_res / chm_res)
    veg = z >= min_height
    share = block_mean(veg.astype(np.float64), f) * keep
    height = block_mean(np.where(veg, z, 0.0), f) * keep
    h, w = share.shape
    return {
        "shape": [h, w],
        "share": _enc(share, "<f2"),
        "height": _enc(height, "<f2"),  # mean over the block, zeros included
        "ground": _enc(ground, "<f4"),
    }


@dataclass
class Mosaic:
    """AOI-wide block grids, north-up, origin (x0, y1)."""

    share: FloatArray
    height: FloatArray
    ground: FloatArray
    x0: float
    y1: float
    res: float

    @classmethod
    def build(
        cls,
        blocks: Mapping[tuple[float, float], Mapping[str, Any]],
        extent: tuple[float, float, float, float],
        res: float,
    ) -> Mosaic:
        """``blocks`` maps each cell's (x0, y1) to its :func:`cell_blocks` dict."""
        x0, y0, x1, y1 = extent
        w, h = round((x1 - x0) / res), round((y1 - y0) / res)
        share = np.zeros((h, w))
        height = np.zeros((h, w))
        ground = np.full((h, w), np.nan)
        for (bx0, by1), b in blocks.items():
            bh, bw = b["shape"]
            r, c = round((y1 - by1) / res), round((bx0 - x0) / res)
            share[r : r + bh, c : c + bw] = _dec(b["share"], "<f2", (bh, bw))
            height[r : r + bh, c : c + bw] = _dec(b["height"], "<f2", (bh, bw))
            ground[r : r + bh, c : c + bw] = _dec(b["ground"], "<f4", (bh, bw))
        return cls(share, height, ground, x0, y1, res)

    def without(self, geom: Any) -> Mosaic:
        """The mosaic with no canopy in blocks whose centre lies in ``geom`` (building
        footprints, #39): the coarse surfaces then stay off roofs."""
        if geom is None or geom.is_empty:
            return self
        import rasterio.features
        from rasterio.transform import Affine

        h, w = self.share.shape
        inside = rasterio.features.geometry_mask(
            [geom], (h, w), Affine(self.res, 0, self.x0, 0, -self.res, self.y1), invert=True
        )
        return Mosaic(
            np.where(inside, 0.0, self.share),
            np.where(inside, 0.0, self.height),
            self.ground,
            self.x0,
            self.y1,
            self.res,
        )

    def level(self, f: int) -> Mosaic:
        """The mosaic averaged over ``f`` x ``f`` blocks (padded to a multiple of f)."""
        h, w = self.share.shape
        ph, pw = -h % f, -w % f

        def pad(a: FloatArray, v: float) -> FloatArray:
            return np.pad(a, ((0, ph), (0, pw)), constant_values=v)

        g = pad(self.ground, np.nan).reshape((h + ph) // f, f, (w + pw) // f, f)
        with warnings.catch_warnings():  # blocks outside the AOI stay NaN
            warnings.simplefilter("ignore", RuntimeWarning)
            ground = np.nanmean(g, axis=(1, 3))
        return Mosaic(
            block_mean(pad(self.share, 0.0), f),
            block_mean(pad(self.height, 0.0), f),
            ground,
            self.x0,
            self.y1,
            self.res * f,
        )


@dataclass
class SurfaceMesh:
    xyz: FloatArray
    tris: npt.NDArray[np.int64]
    node: npt.NDArray[np.int64]  # global (row, col) of each vertex, for colours
    canopy_area: float
    mean_height: float
    mask: npt.NDArray[np.bool_]  # canopy blocks of the cell, north-up


def surface(
    m: Mosaic, cell: tuple[float, float, float, float], min_height: float
) -> SurfaceMesh | None:
    """The canopy height field of one grid cell (bounds ``cell``) on mosaic ``m``."""
    cx0, cy0, cx1, cy1 = cell
    H, W = m.share.shape
    r0, c0 = round((m.y1 - cy1) / m.res), round((cx0 - m.x0) / m.res)
    nr, nc = round((cy1 - cy0) / m.res), round((cx1 - cx0) / m.res)
    canopy = (m.share >= MIN_SHARE) & (m.height / np.maximum(m.share, 1e-6) >= min_height)
    # Canopy height of a block: the mean over its vegetation pixels.
    hgt = np.where(canopy, m.height / np.maximum(m.share, 1e-6), 0.0)

    def blk(a: FloatArray | npt.NDArray[np.bool_], fill: Any) -> Any:
        """Rows r0-1..r0+nr, cols c0-1..c0+nc (one block of context), padded."""
        out = np.full((nr + 2, nc + 2), fill, dtype=a.dtype)
        rs, re = max(r0 - 1, 0), min(r0 + nr + 1, H)
        cs, ce = max(c0 - 1, 0), min(c0 + nc + 1, W)
        if rs < re and cs < ce:
            out[rs - (r0 - 1) : re - (r0 - 1), cs - (c0 - 1) : ce - (c0 - 1)] = a[rs:re, cs:ce]
        return out

    can, hg, gr = blk(canopy, False), blk(hgt, 0.0), blk(m.ground, np.nan)
    inner = can[1:-1, 1:-1]
    if not inner.any():
        return None

    # Node (i, j) of the cell sits between blocks (i-1..i, j-1..j) of the padded grid.
    def node_mean(a: FloatArray) -> FloatArray:
        return 0.25 * (a[:-1, :-1] + a[:-1, 1:] + a[1:, :-1] + a[1:, 1:])

    g4 = np.stack([gr[:-1, :-1], gr[:-1, 1:], gr[1:, :-1], gr[1:, 1:]])
    with warnings.catch_warnings():  # nodes with no ground around them: filled below
        warnings.simplefilter("ignore", RuntimeWarning)
        node_ground = np.nanmean(g4, axis=0)
    node_ground = np.where(np.isfinite(node_ground), node_ground, np.nanmean(gr))
    node_top = node_ground + node_mean(np.where(can, hg, 0.0))

    xs = cx0 + np.arange(nc + 1) * m.res
    ys = cy1 - np.arange(nr + 1) * m.res
    vid = -np.ones((nr + 1, nc + 1), dtype=np.int64)
    used = np.zeros((nr + 1, nc + 1), dtype=bool)
    rr, cc = np.nonzero(inner)
    for di in (0, 1):
        for dj in (0, 1):
            used[rr + di, cc + dj] = True
    ni, nj = np.nonzero(used)
    vid[ni, nj] = np.arange(len(ni))
    xyz = [np.column_stack([xs[nj], ys[ni], node_top[ni, nj]])]
    node = [np.column_stack([ni + r0, nj + c0])]
    a, b = vid[rr, cc], vid[rr, cc + 1]
    c, d = vid[rr + 1, cc], vid[rr + 1, cc + 1]
    # North-up rows: (r, c) -> (r+1, c) runs south, so (a, c, d) is counter-clockwise.
    tris = [np.column_stack([a, c, d]), np.column_stack([a, d, b])]
    # Walls on edges between a canopy block and a non-canopy one (inside or outside).
    n = len(ni)
    walls = []
    for dr, dc, e0, e1 in (
        (-1, 0, (0, 1), (0, 0)),  # north edge: from NE to NW, facing north
        (1, 0, (1, 0), (1, 1)),  # south edge: SW to SE
        (0, -1, (0, 0), (1, 0)),  # west edge: NW to SW
        (0, 1, (1, 1), (0, 1)),  # east edge: SE to NE
    ):
        out = ~can[1 + rr + dr, 1 + cc + dc]
        for r, cl in zip(rr[out], cc[out], strict=True):
            walls.append((vid[r + e0[0], cl + e0[1]], vid[r + e1[0], cl + e1[1]]))
    if walls:
        w = np.asarray(walls, dtype=np.int64)
        top0, top1 = w[:, 0], w[:, 1]
        lo = np.arange(len(w) * 2, dtype=np.int64).reshape(-1, 2) + n
        base = xyz[0][w.reshape(-1)].copy()
        base[:, 2] = node_ground[ni[w.reshape(-1)], nj[w.reshape(-1)]] - WALL_SINK_M
        xyz.append(base)
        node.append(node[0][w.reshape(-1)])
        # Outward faces: top0 -> top1 along the edge, the bases below them.
        tris += [
            np.column_stack([top0, lo[:, 0], lo[:, 1]]),
            np.column_stack([top0, lo[:, 1], top1]),
        ]
    tops = hg[1:-1, 1:-1][inner]
    return SurfaceMesh(
        np.vstack(xyz),
        np.vstack(tris).astype(np.int64),
        np.vstack(node).astype(np.int64),
        float(inner.sum()) * m.res * m.res,
        float(tops.mean()),
        inner,
    )
