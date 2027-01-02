# SPDX-License-Identifier: AGPL-3.0-or-later
"""Meshes for fences, hedges and walls: a thin box along a line, on the ground.

Faces are separate (flat shading), with metric texture coordinates: along the line
(``u``) and up the face (``v``) on the sides and caps, along and across on the top.
"""

from __future__ import annotations

import itertools
from collections.abc import Callable
from dataclasses import dataclass

import numpy as np
import numpy.typing as npt
import shapely

FloatArray = npt.NDArray[np.float64]
Ground = Callable[[FloatArray, FloatArray], FloatArray]

#: The box starts this far below the ground, so it meets sloping terrain without a gap.
SINK_M = 0.15


@dataclass(frozen=True)
class WallMesh:
    xyz: FloatArray  # (n, 3) processing CRS (x, y, H)
    tris: npt.NDArray[np.int64]  # (m, 3), counter-clockwise seen from outside
    normals: FloatArray  # (n, 3), per face
    uv: FloatArray  # (n, 2), metres

    @staticmethod
    def empty() -> WallMesh:
        return WallMesh(
            np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64), np.zeros((0, 3)), np.zeros((0, 2))
        )


def _stations(line: shapely.LineString, step: float) -> FloatArray:
    """Vertices of ``line``, with extra points so no span is longer than ``step``."""
    xy = np.asarray(line.coords, dtype=np.float64)[:, :2]
    out = [xy[0]]
    for a, b in itertools.pairwise(xy):
        d = float(np.hypot(*(b - a)))
        n = max(1, int(np.ceil(d / step)))
        for k in range(1, n + 1):
            out.append(a + (b - a) * k / n)
    pts = np.asarray(out)
    keep = np.concatenate([[True], np.hypot(*np.diff(pts, axis=0).T) > 1e-6])
    kept: FloatArray = pts[keep]
    return kept


def wall_mesh(
    line: shapely.LineString, height: float, width: float, ground: Ground, step: float = 3.0
) -> WallMesh:
    """A box ``width`` wide and ``height`` tall on the ground along ``line``."""
    p = _stations(line, step)
    if len(p) < 2:
        return WallMesh.empty()
    g = ground(p[:, 0], p[:, 1])
    if not np.isfinite(g).any():
        return WallMesh.empty()
    g = np.where(np.isfinite(g), g, np.nanmedian(g))
    seg = np.diff(p, axis=0)
    seg_len = np.hypot(seg[:, 0], seg[:, 1])
    t = seg / seg_len[:, None]
    n_seg = np.column_stack([-t[:, 1], t[:, 0]])
    # Mitred normals at inner vertices (limited), segment normals at the ends.
    n = np.vstack([n_seg[:1], n_seg[:-1] + n_seg[1:], n_seg[-1:]])
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-9)
    cos = np.ones(len(p))
    cos[1:-1] = np.maximum(np.einsum("ij,ij->i", n[1:-1], n_seg[:-1]), 0.5)
    off = n * (width / 2 / cos)[:, None]
    left, right = p + off, p - off
    base, top = g - SINK_M, g + height
    s = np.concatenate([[0.0], np.cumsum(seg_len)])

    xyz: list[FloatArray] = []
    nrm: list[FloatArray] = []
    uvs: list[FloatArray] = []
    tris: list[npt.NDArray[np.int64]] = []

    def quad(c: FloatArray, uv: FloatArray) -> None:
        """Corners in counter-clockwise order seen from outside."""
        e1, e2 = c[1] - c[0], c[2] - c[0]
        f = np.cross(e1, e2)
        f /= max(float(np.linalg.norm(f)), 1e-12)
        k = sum(len(a) for a in xyz)
        xyz.append(c)
        nrm.append(np.tile(f, (4, 1)))
        uvs.append(uv)
        tris.append(np.array([[k, k + 1, k + 2], [k, k + 2, k + 3]], dtype=np.int64))

    for i in range(len(p) - 1):
        j = i + 1
        h0, h1 = top[i] - base[i], top[j] - base[j]
        # Left side (normal +n), right side (normal -n), top.
        quad(
            np.array(
                [[*left[j], base[j]], [*left[i], base[i]], [*left[i], top[i]], [*left[j], top[j]]]
            ),
            np.array([[s[j], 0.0], [s[i], 0.0], [s[i], h0], [s[j], h1]]),
        )
        quad(
            np.array(
                [
                    [*right[i], base[i]],
                    [*right[j], base[j]],
                    [*right[j], top[j]],
                    [*right[i], top[i]],
                ]
            ),
            np.array([[s[i], 0.0], [s[j], 0.0], [s[j], h1], [s[i], h0]]),
        )
        quad(
            np.array(
                [[*right[i], top[i]], [*right[j], top[j]], [*left[j], top[j]], [*left[i], top[i]]]
            ),
            np.array([[s[i], 0.0], [s[j], 0.0], [s[j], width], [s[i], width]]),
        )
    for i, sign in ((0, 1.0), (len(p) - 1, -1.0)):
        a, b = (left[i], right[i]) if sign > 0 else (right[i], left[i])
        h = top[i] - base[i]
        quad(
            np.array([[*a, base[i]], [*b, base[i]], [*b, top[i]], [*a, top[i]]]),
            np.array([[0.0, 0.0], [width, 0.0], [width, h], [0.0, h]]),
        )
    return WallMesh(np.vstack(xyz), np.vstack(tris), np.vstack(nrm), np.vstack(uvs))


def hedge_cards(
    line: shapely.LineString,
    height: float,
    width: float,
    ground: Ground,
    rng: np.random.Generator,
    per_m2: float = 8.0,
    size_m: float = 0.4,
    push_m: float = 0.25,
) -> WallMesh:
    """Leaf cards over a hedge's sides and top (ADR 0102): square quads about ``size_m``
    across, ``per_m2`` per square metre of hedge surface, pushed up to ``push_m`` outward
    and tilted at random, so up close the hedge reads as foliage rather than a wall. Each
    card's corners run counter-clockwise seen from outside, with texture coordinates
    0-1 (a whole leaf-card texture)."""
    length = float(line.length)
    if length <= 0 or height <= 0:
        return WallMesh.empty()
    side, top = length * height, length * width
    n = round(per_m2 * (2 * side + top))
    if n == 0:
        return WallMesh.empty()
    face = rng.choice(3, size=n, p=np.array([side, side, top]) / (2 * side + top))
    s = rng.uniform(0.0, length, n)
    ds = 0.05
    a = shapely.get_coordinates(shapely.line_interpolate_point(line, np.clip(s - ds, 0, length)))
    b = shapely.get_coordinates(shapely.line_interpolate_point(line, np.clip(s + ds, 0, length)))
    xy = shapely.get_coordinates(shapely.line_interpolate_point(line, s))
    t = b - a
    t /= np.maximum(np.linalg.norm(t, axis=1, keepdims=True), 1e-9)
    nrm = np.column_stack([-t[:, 1], t[:, 0]])
    g = ground(xy[:, 0], xy[:, 1])
    g = np.where(np.isfinite(g), g, np.nanmedian(g) if np.isfinite(g).any() else 0.0)
    out = rng.uniform(0.0, push_m, n)  # pushed outward from the face
    sign = np.where(face == 1, -1.0, 1.0)
    across = np.where(face == 2, rng.uniform(-width / 2, width / 2, n), sign * (width / 2 + out))
    centre_xy = xy + nrm * across[:, None]
    z = np.where(face == 2, g + height + out, g + rng.uniform(0.15, 1.0, n) * height)
    centre = np.column_stack([centre_xy, z])
    # facing: outward on the sides, up on the top, tilted at random
    f = np.where(
        (face == 2)[:, None],
        np.array([0.0, 0.0, 1.0]),
        np.column_stack([nrm * sign[:, None], np.zeros(n)]),
    )
    f = f + rng.normal(0.0, 0.45, (n, 3))
    f /= np.maximum(np.linalg.norm(f, axis=1, keepdims=True), 1e-9)
    ref = np.where(np.abs(f[:, 2:3]) > 0.9, np.array([1.0, 0.0, 0.0]), np.array([0.0, 0.0, 1.0]))
    e1 = np.cross(ref, f)
    e1 /= np.maximum(np.linalg.norm(e1, axis=1, keepdims=True), 1e-9)
    e2 = np.cross(f, e1)  # e1 x e2 = f
    half = (size_m * rng.uniform(0.7, 1.3, n) / 2)[:, None]
    c = np.stack(
        [centre - half * (e1 + e2), centre + half * (e1 - e2),
         centre + half * (e1 + e2), centre - half * (e1 - e2)], axis=1,
    )  # fmt: skip
    xyz = c.reshape(-1, 3)
    k = np.arange(n)[:, None] * 4
    tris = np.concatenate([k + np.array([0, 1, 2]), k + np.array([0, 2, 3])], axis=1)
    tris = tris.reshape(-1, 3)
    normals = np.repeat(f, 4, axis=0)
    uv = np.tile(np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0], [0.0, 1.0]]), (n, 1))
    return WallMesh(xyz, tris.astype(np.int64), normals, uv)
