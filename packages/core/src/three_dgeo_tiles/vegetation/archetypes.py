# SPDX-License-Identifier: AGPL-3.0-or-later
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
KINDS = (
    "round_broadleaf",
    "conifer",
    "columnar",
    "mangrove",
    # Arid (Phase 2 D2, ADR 0068)
    "palm",
    "desert_broadleaf",
    "desert_shrub",
    "columnar_succulent",
)
#: Column radius of a columnar succulent relative to its height, with limits (m).
SUCCULENT_REL, SUCCULENT_MIN_M, SUCCULENT_MAX_M = 0.035, 0.2, 0.4
DETAILS = ("low", "high")
#: Trees at least this tall get the high-detail archetype.
HIGH_DETAIL_MIN_M = 8.0
#: Trunk radius relative to the crown radius, with an absolute floor (m).
TRUNK_REL, TRUNK_MIN_M = 0.08, 0.12
#: Default texture repeat (m). Texture coordinates are in metres; around a trunk or
#: crown they are rounded to whole multiples of the repeat so the seam matches.
TEXTURE_M = 2.0


@dataclass(frozen=True)
class Mesh:
    """``ang``: per vertex, the angle around the axis as a fraction of a turn (lathe
    surfaces, unit frame). ``uv``: texture coordinates in metres (placed meshes)."""

    xyz: FloatArray
    tris: IndexArray
    part: npt.NDArray[np.int8]  # per vertex: TRUNK or CROWN
    ang: FloatArray | None = None
    uv: FloatArray | None = None


def _concat(meshes: list[Mesh]) -> Mesh:
    off = np.cumsum([0, *[len(m.xyz) for m in meshes[:-1]]])

    def cat(name: str, width: int) -> FloatArray | None:
        arrs = [getattr(m, name) for m in meshes]
        if all(a is None for a in arrs):
            return None
        return np.concatenate(
            [a if a is not None else np.zeros((len(m.xyz), width) if width > 1 else len(m.xyz))
             for a, m in zip(arrs, meshes, strict=True)]
        )  # fmt: skip

    return Mesh(
        np.vstack([m.xyz for m in meshes]),
        np.vstack([m.tris + o for m, o in zip(meshes, off, strict=True)]),
        np.concatenate([m.part for m in meshes]),
        cat("ang", 1),
        cat("uv", 2),
    )


def _lathe_uv(profile: list[tuple[float, float]], sides: int, part: int) -> Mesh:
    """Surface of revolution of ``profile`` [(radius, z)] from bottom to top, closed
    with a point (radius 0) or a flat cap at each end; outward, counter-clockwise."""
    # sides + 1 vertices per ring: the seam vertex is repeated so that texture
    # coordinates can run from 0 to a whole number of repeats around the axis.
    frac = np.arange(sides + 1) / sides
    ang = frac * 2 * np.pi
    rings: list[FloatArray] = []
    fracs: list[FloatArray] = []
    mid = (np.arange(sides) + 0.5) / sides
    for r, z in profile:
        if r == 0:
            # A pole: one vertex per segment, at the segment's middle angle, so each
            # fan triangle spans one segment of texture instead of all of it.
            rings.append(np.tile([0.0, 0.0, z], (sides, 1)))
            fracs.append(mid)
        else:
            rings.append(np.column_stack([r * np.cos(ang), r * np.sin(ang), np.full(sides + 1, z)]))
            fracs.append(frac)
    xyz = [np.zeros((0, 3))]
    angs = [np.zeros(0)]
    tris = []
    base = 0
    starts = []
    for ring, fr in zip(rings, fracs, strict=True):
        starts.append(base)
        xyz.append(ring)
        angs.append(fr)
        base += len(ring)
    for a, b in zip(range(len(rings) - 1), range(1, len(rings)), strict=True):
        ra, rb, sa, sb = rings[a], rings[b], starts[a], starts[b]
        for i in range(sides):
            j = i + 1
            if len(ra) == sides:  # pole at the bottom
                tris.append([sa + i, sb + j, sb + i])
            elif len(rb) == sides:  # pole at the top
                tris.append([sa + i, sa + j, sb + i])
            else:
                tris += [[sa + i, sa + j, sb + j], [sa + i, sb + j, sb + i]]
    # Flat caps where an end ring is not a point.
    for end, flip in ((0, True), (len(rings) - 1, False)):
        ring = rings[end]
        if len(ring) == sides:  # a pole: no cap
            continue
        c = base
        xyz.append(np.tile([0.0, 0.0, ring[0, 2]], (sides, 1)))
        angs.append(mid)
        base += sides
        s0 = starts[end]
        for i in range(sides):
            j = i + 1
            tris.append([c + i, s0 + j, s0 + i] if flip else [c + i, s0 + i, s0 + j])
    v = np.vstack(xyz)
    return Mesh(
        v,
        np.asarray(tris, dtype=np.int64),
        np.full(len(v), part, dtype=np.int8),
        ang=np.concatenate(angs),
    )


def _lathe_plain(profile: list[tuple[float, float]], sides: int, part: int) -> Mesh:
    """Surface of revolution of ``profile`` [(radius, z)] from bottom to top, closed
    with a point (radius 0) or a flat cap at each end; outward, counter-clockwise.
    No texture coordinates: the R4 topology, kept so untextured output is unchanged."""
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
def unit_archetype(kind: str, detail: str, textured: bool = False) -> Mesh:
    """The archetype ``kind`` at ``detail`` in the unit frame (crown radius 1, top 1).

    The trunk has radius 1 here and is scaled separately by :func:`place`.
    ``textured`` adds a seam vertex per ring and one pole vertex per segment, so that
    texture coordinates can wrap without squeezing (ADR 0021); otherwise the mesh is
    exactly the untextured one.
    """
    _lathe = _lathe_uv if textured else _lathe_plain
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
    elif kind == "mangrove":
        # Low, dense and spreading (#52): a short trunk under a broad, flattened dome
        # that reaches nearly down to the water.
        trunk_top = 0.25
        crown = _ellipsoid(0.6, 0.4, 1.0, 4 if hi else 3, sides)
    elif kind == "palm":
        # A tall bare trunk under a drooping fan of fronds (Washingtonia, Phoenix).
        trunk_top = 0.84
        crown = [(0.0, 0.8), (1.0, 0.86), (0.75, 0.93), (0.3, 0.99), (0.0, 1.0)]
    elif kind == "desert_broadleaf":
        # Mesquite, palo verde: a short trunk under a wide, flat, open crown.
        trunk_top = 0.4
        crown = _ellipsoid(0.68, 0.32, 1.0, 4 if hi else 3, sides)
    elif kind == "desert_shrub":
        # Creosote, bursage, jojoba: a mound from the ground, no visible trunk.
        trunk_top = 0.05
        crown = _ellipsoid(0.5, 0.5, 1.0, 3 if hi else 2, sides)
    elif kind == "columnar_succulent":
        # Saguaro: one green column with two arms; all of it is "crown" (the style's
        # palette colours it), with a token trunk at the base.
        col = [(0.0, 0.02), (1.0, 0.03), (1.0, 0.94), (0.6, 0.99), (0.0, 1.0)]
        arm = [(0.0, 0.45), (0.8, 0.47), (0.8, 0.8), (0.45, 0.84), (0.0, 0.85)]
        s2 = 8 if hi else 6
        parts = [_lathe([(1.0, 0.0), (1.0, 0.02)], 4, TRUNK), _lathe(col, s2, CROWN)]
        for dx, top in ((1.9, 0.0), (-1.9, -0.08)):
            a = _lathe([(r, z + top if z > 0.5 else z) for r, z in arm], s2, CROWN)
            parts.append(Mesh(a.xyz + np.array([dx, 0.0, 0.0]), a.tris, a.part, a.ang))
        return _concat(parts)
    else:
        raise ValueError(f"unknown archetype {kind!r}")
    trunk = _lathe([(1.0, 0.0), (1.0, trunk_top)], 5 if hi else 4, TRUNK)
    return _concat([trunk, _lathe(crown, sides, CROWN)])


def place(
    kind: str,
    detail: str,
    x: float,
    y: float,
    base_z: float,
    top_z: float,
    crown_r: float,
    repeat_m: float | None = None,
) -> Mesh:
    """``kind`` scaled to a tree: trunk base at (x, y, base_z), top at ``top_z``. With
    ``repeat_m``, the mesh is the textured one and carries metric ``uv``."""
    m = unit_archetype(kind, detail, repeat_m is not None)
    h = max(top_z - base_z, 0.5)
    trunk_r = max(TRUNK_REL * crown_r, TRUNK_MIN_M)
    if kind == "columnar":
        crown_r = crown_r * 0.6
    elif kind == "mangrove":
        crown_r = crown_r * 1.15  # crowns of neighbouring mangroves merge
    elif kind == "columnar_succulent":
        # The measured crown is the CHM's blur of a narrow column: use a column radius
        # from the height instead (saguaros are about 0.3-0.4 m across, ADR 0068).
        crown_r = float(np.clip(SUCCULENT_REL * h, SUCCULENT_MIN_M, SUCCULENT_MAX_M))
    scale_h = np.where(m.part == TRUNK, trunk_r, crown_r)
    xyz = np.column_stack(
        [x + m.xyz[:, 0] * scale_h, y + m.xyz[:, 1] * scale_h, base_z + m.xyz[:, 2] * h]
    )
    if repeat_m is None:
        return Mesh(xyz, m.tris.copy(), m.part.copy())
    assert m.ang is not None
    # Around the axis: the widest circumference in metres, rounded to whole repeats of
    # ``repeat_m`` so the seam matches. One count for every ring: different counts per
    # ring shear the texture between rings. Up the axis: metres above the base.
    circ = np.maximum(np.round(2 * np.pi * scale_h / repeat_m), 1.0) * repeat_m
    uv = np.column_stack([m.ang * circ, m.xyz[:, 2] * h])
    return Mesh(xyz, m.tris.copy(), m.part.copy(), uv=uv)


def canopy_mesh(
    polygon: BaseGeometry,
    base_z: float,
    top_z: float,
    edge_m: float = 1.5,
    textured: bool = False,
    surface: Any = None,
) -> Mesh:
    """A canopy patch: walls up to 85% of the height, then a cap that rises to
    ``top_z`` within ``edge_m`` of the edge, so the silhouette is rounded.

    ``textured`` adds metric ``uv`` (cap: plan x, y; walls: arc length, height) and
    keeps each wall's closing vertex so the arc length does not wrap to 0.

    ``surface`` (``xy -> (ground, canopy height)``, #52) gives the patch relief: the
    top follows ground + canopy height at each vertex, with the walls up to 85% of
    the local height, instead of one flat level."""
    polys: list[shapely.Polygon] = []
    for p in polygons_of(polygon):
        # holes are kept: building footprints cut out of the patch (ADR 0045)
        simple = shapely.make_valid(p.simplify(0.25))
        polys += [q for q in polygons_of(simple) if q.area > 0]
    meshes = []

    def levels(xy: FloatArray) -> tuple[Any, Any]:
        """Wall top and cap top at ``xy``."""
        if surface is None:
            return np.full(len(xy), base_z + 0.85 * (top_z - base_z)), np.full(len(xy), top_z)
        g, hc = surface(xy)
        return np.maximum(g + 0.85 * hc, base_z), np.maximum(g + hc, base_z)

    for poly in polys:
        surf = triangulate(poly, segment_m=1.0, steiner_m=2.0)
        if not len(surf.tris):
            continue
        d = shapely.distance(shapely.points(surf.xy), poly.boundary)
        frac = np.clip(d / edge_m, 0.0, 1.0)
        z1, top = levels(surf.xy)
        cap_z = z1 + (top - z1) * np.sin(frac * np.pi / 2)
        meshes.append(
            Mesh(
                np.column_stack([surf.xy, cap_z]),
                surf.tris,
                np.full(len(surf.xy), CROWN, dtype=np.int8),
                uv=surf.xy.copy() if textured else None,
            )
        )
        # walls face away from the canopy: the exterior counter-clockwise, holes
        # clockwise (their walls face into the hole)
        for ring_geom, ccw in [(poly.exterior, True), *((r, False) for r in poly.interiors)]:
            meshes.append(_patch_wall(ring_geom, ccw, base_z, levels, textured))
    if not meshes:
        return Mesh(np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64), np.zeros(0, dtype=np.int8))
    return _concat(meshes)


def _patch_wall(ring_geom: Any, ccw: bool, base_z: float, levels: Any, textured: bool) -> Mesh:
    """Wall of a canopy patch along one ring, from ``base_z`` to the wall top."""
    ring = shapely.segmentize(ring_geom, 1.0)
    if ring.is_ccw != ccw:
        ring = ring.reverse()
    if not textured:
        pts = np.asarray(ring.coords)[:-1, :2]
        k = len(pts)
        v = np.vstack(
            [np.column_stack([pts, np.full(k, base_z)]), np.column_stack([pts, levels(pts)[0]])]
        )
        i = np.arange(k)
        j = (i + 1) % k
        t = np.vstack([np.column_stack([i, j, j + k]), np.column_stack([i, j + k, i + k])])
        return Mesh(v, t.astype(np.int64), np.full(len(v), CROWN, dtype=np.int8))
    # The closing vertex is kept (k + 1 per row) so the wall texture runs along
    # the arc length without wrapping back to 0 across the last quad.
    pts = np.asarray(ring.coords)[:, :2]
    k = len(pts)
    arc = np.concatenate([[0.0], np.cumsum(np.hypot(*np.diff(pts, axis=0).T))])
    wall = levels(pts)[0]
    v = np.vstack([np.column_stack([pts, np.full(k, base_z)]), np.column_stack([pts, wall])])
    uv = np.vstack([np.column_stack([arc, np.zeros(k)]), np.column_stack([arc, wall - base_z])])
    i = np.arange(k - 1)
    j = i + 1
    t = np.vstack([np.column_stack([i, j, j + k]), np.column_stack([i, j + k, i + k])])
    return Mesh(v, t.astype(np.int64), np.full(len(v), CROWN, dtype=np.int8), uv=uv)


def shape_rule(height: float, crown_r: float, rules: list[dict[str, Any]] | None) -> str | None:
    """The archetype of the first ``shape_rules`` entry the tree's measured shape meets
    (ADR 0068), or None. A rule may bound ``height`` (``min_height_m``,
    ``max_height_m``) and the crown radius over the height (``min_crown_ratio``,
    ``max_crown_ratio``): a palm is tall with a small crown."""
    ratio = crown_r / max(height, 1e-6)
    for r in rules or []:
        if height < r.get("min_height_m", 0.0) or height >= r.get("max_height_m", np.inf):
            continue
        if ratio < r.get("min_crown_ratio", 0.0) or ratio >= r.get("max_crown_ratio", np.inf):
            continue
        return str(r["archetype"])
    return None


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
