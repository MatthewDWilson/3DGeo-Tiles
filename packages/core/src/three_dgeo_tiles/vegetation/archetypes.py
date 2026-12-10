"""Low-poly tree archetypes generated in code, and canopy-patch meshes (plan §6.8 step 5).

Each archetype is a closed mesh in a unit frame: the trunk base at the origin, the tree
top at z = 1, the crown radius 1 in x and y. :func:`place` scales it to a tree. Parts
are tagged ``TRUNK`` or ``CROWN`` so the style can colour them.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import cache
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.surfaces import polygons_of, triangulate

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

TRUNK, CROWN = 0, 1
KINDS = ("round_broadleaf", "conifer", "columnar")
DETAILS = ("low", "high")
#: Trees at least this tall get the high-detail archetype.
HIGH_DETAIL_MIN_M = 8.0
#: Trunk radius relative to the crown radius, with an absolute floor (m).
TRUNK_REL, TRUNK_MIN_M = 0.08, 0.12


@dataclass(frozen=True)
class Mesh:
    xyz: FloatArray
    tris: IndexArray
    part: npt.NDArray[np.int8]  # per vertex: TRUNK or CROWN


def _concat(meshes: list[Mesh]) -> Mesh:
    off = np.cumsum([0, *[len(m.xyz) for m in meshes[:-1]]])
    return Mesh(
        np.vstack([m.xyz for m in meshes]),
        np.vstack([m.tris + o for m, o in zip(meshes, off, strict=True)]),
        np.concatenate([m.part for m in meshes]),
    )


def _lathe(profile: list[tuple[float, float]], sides: int, part: int) -> Mesh:
    """Surface of revolution of ``profile`` [(radius, z)] from bottom to top, closed
    with a point (radius 0) or a flat cap at each end; outward, counter-clockwise."""
    ang = np.arange(sides) * 2 * np.pi / sides
    rings: list[FloatArray] = []
    for r, z in profile:
        if r == 0:
            rings.append(np.array([[0.0, 0.0, z]]))
        else:
            rings.append(np.column_stack([r * np.cos(ang), r * np.sin(ang), np.full(sides, z)]))
    xyz = [np.zeros((0, 3))]
    tris = []
    base = 0
    starts = []
    for ring in rings:
        starts.append(base)
        xyz.append(ring)
        base += len(ring)
    for a, b in zip(range(len(rings) - 1), range(1, len(rings)), strict=True):
        ra, rb, sa, sb = rings[a], rings[b], starts[a], starts[b]
        for i in range(sides):
            j = (i + 1) % sides
            if len(ra) == 1:
                tris.append([sa, sb + j, sb + i])
            elif len(rb) == 1:
                tris.append([sa + i, sa + j, sb])
            else:
                tris += [[sa + i, sa + j, sb + j], [sa + i, sb + j, sb + i]]
    # Flat caps where an end ring is not a point.
    for end, flip in ((0, True), (len(rings) - 1, False)):
        ring = rings[end]
        if len(ring) == 1:
            continue
        c = base
        xyz.append(np.array([[0.0, 0.0, ring[0, 2]]]))
        base += 1
        s0 = starts[end]
        for i in range(sides):
            j = (i + 1) % sides
            tris.append([c, s0 + j, s0 + i] if flip else [c, s0 + i, s0 + j])
    v = np.vstack(xyz)
    return Mesh(v, np.asarray(tris, dtype=np.int64), np.full(len(v), part, dtype=np.int8))


def _ellipsoid(
    cz: float, rz: float, rh: float, rings: int, sides: int
) -> list[tuple[float, float]]:
    t = np.linspace(-np.pi / 2, np.pi / 2, rings + 2)
    return [
        (
            0.0 if abs(abs(a) - np.pi / 2) < 1e-12 else rh * float(np.cos(a)),
            cz + rz * float(np.sin(a)),
        )
        for a in t
    ]


@cache
def unit_archetype(kind: str, detail: str) -> Mesh:
    """The archetype ``kind`` at ``detail`` in the unit frame (crown radius 1, top 1).

    The trunk has radius 1 here and is scaled separately by :func:`place`.
    """
    hi = detail == "high"
    sides = 10 if hi else 6
    if kind == "round_broadleaf":
        trunk_top = 0.45
        crown = _ellipsoid(0.63, 0.37, 1.0, 5 if hi else 3, sides)
    elif kind == "conifer":
        trunk_top = 0.2
        crown = (
            [(0.0, 0.1), (1.0, 0.15), (0.55, 0.5), (0.75, 0.5), (0.0, 1.0)]
            if hi
            else [(0.0, 0.12), (1.0, 0.15), (0.0, 1.0)]
        )
    elif kind == "columnar":
        trunk_top = 0.2
        crown = _ellipsoid(0.56, 0.44, 1.0, 5 if hi else 3, sides)
    else:
        raise ValueError(f"unknown archetype {kind!r}")
    trunk = _lathe([(1.0, 0.0), (1.0, trunk_top)], 5 if hi else 4, TRUNK)
    return _concat([trunk, _lathe(crown, sides, CROWN)])


def place(
    kind: str, detail: str, x: float, y: float, base_z: float, top_z: float, crown_r: float
) -> Mesh:
    """``kind`` scaled to a tree: trunk base at (x, y, base_z), top at ``top_z``."""
    m = unit_archetype(kind, detail)
    h = max(top_z - base_z, 0.5)
    trunk_r = max(TRUNK_REL * crown_r, TRUNK_MIN_M)
    if kind == "columnar":
        crown_r = crown_r * 0.6
    scale_h = np.where(m.part == TRUNK, trunk_r, crown_r)
    xyz = np.column_stack(
        [x + m.xyz[:, 0] * scale_h, y + m.xyz[:, 1] * scale_h, base_z + m.xyz[:, 2] * h]
    )
    return Mesh(xyz, m.tris.copy(), m.part.copy())


def canopy_mesh(polygon: BaseGeometry, base_z: float, top_z: float, edge_m: float = 1.5) -> Mesh:
    """A canopy patch: walls up to 85% of the height, then a cap that rises to
    ``top_z`` within ``edge_m`` of the edge, so the silhouette is rounded."""
    polys: list[shapely.Polygon] = []
    for p in polygons_of(polygon):
        simple = shapely.make_valid(shapely.Polygon(p.exterior).simplify(0.25))
        polys += [q for q in polygons_of(simple) if q.area > 0]
    meshes = []
    z1 = base_z + 0.85 * (top_z - base_z)
    for poly in polys:
        surf = triangulate(poly, segment_m=1.0, steiner_m=2.0)
        if not len(surf.tris):
            continue
        d = shapely.distance(shapely.points(surf.xy), poly.boundary)
        frac = np.clip(d / edge_m, 0.0, 1.0)
        cap_z = z1 + (top_z - z1) * np.sin(frac * np.pi / 2)
        meshes.append(
            Mesh(
                np.column_stack([surf.xy, cap_z]),
                surf.tris,
                np.full(len(surf.xy), CROWN, dtype=np.int8),
            )
        )
        ring = shapely.segmentize(poly.exterior, 1.0)
        if not ring.is_ccw:
            ring = ring.reverse()
        pts = np.asarray(ring.coords)[:-1, :2]
        k = len(pts)
        v = np.vstack(
            [np.column_stack([pts, np.full(k, base_z)]), np.column_stack([pts, np.full(k, z1)])]
        )
        i = np.arange(k)
        j = (i + 1) % k
        t = np.vstack([np.column_stack([i, j, j + k]), np.column_stack([i, j + k, i + k])])
        meshes.append(Mesh(v, t.astype(np.int64), np.full(len(v), CROWN, dtype=np.int8)))
    if not meshes:
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64), np.zeros(0, dtype=np.int8))
    return _concat(meshes)


def choose(rng: Any, height: float, weights: dict[str, dict[str, float]]) -> str:
    """Archetype for a tree of ``height`` from the height-band ``weights``.

    ``weights`` maps band upper bounds ("6", "15", "inf") to {kind: weight}.
    """
    for bound in sorted(weights, key=float):
        if height < float(bound):
            w = weights[bound]
            break
    else:
        w = weights[max(weights, key=float)]
    kinds = sorted(w)
    p = np.array([w[k] for k in kinds], dtype=np.float64)
    return kinds[int(rng.choice(len(kinds), p=p / p.sum()))]
