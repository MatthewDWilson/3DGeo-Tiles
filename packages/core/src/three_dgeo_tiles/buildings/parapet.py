# SPDX-License-Identifier: AGPL-3.0-or-later
"""Crenellated parapets on flat roof parts (ADR 0137; the look field of ADR 0133).

A look may carry a ``parapet``. This module turns it into extra wall triangles: a low
upstand along the level outer edges of a building's flat roof parts, with merlons
standing on it. The building's measured geometry is not changed: the triangles are
drawing only, added when the tile is written, and never reach the city model.

Everything here is a pure function of the mesh, the outline and the look's numbers.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings.cityjson import ROOF, TriMesh

FloatArray = npt.NDArray[np.float64]

#: Changes when the geometry drawn for the same input changes (buildings fingerprint).
PARAPET_VERSION = "2"  # 2: the plain form with a coping (ADR 0138)
#: At most this many extra triangles per building (ADR 0133).
MAX_TRIANGLES = 4000
#: The upstand below the gaps, as a share of the parapet's height.
SILL_SHARE = 0.5
#: A roof edge counts as on the outline within this distance (m).
OUTLINE_TOL_M = 0.3
#: An edge this close to a shared (party) outline gets no parapet (m).
PARTY_REACH_M = 0.75
#: A wall-top edge is level when it rises less than this per metre.
LEVEL_MAX_RISE = 0.05
#: Edges join into one run when their directions agree within this (degrees) ...
RUN_ANGLE_DEG = 3.0
#: ... and their heights within this (m).
RUN_STEP_M = 0.05
#: Coordinates are matched after rounding to this (m).
SNAP_M = 0.001
#: Triangles of a plain upstand (outer, inner, top and two ends).
PLAIN_TRIANGLES = 10
#: The coping of the plain form (ADR 0138): a slab this thick on the upstand, standing
#: this far out past each of its faces (m). Fixed; there is no field.
COPING_M = 0.05
#: Triangles of a run of the plain form: the upstand without its top, and the coping.
COPED_TRIANGLES = 8 + 10

DEFAULTS: dict[str, float] = {
    "height_m": 1.2,
    "thickness_m": 0.4,
    "merlon_m": 1.5,
    "gap_m": 0.8,
    "max_roof_slope_deg": 10.0,
}


@dataclass(frozen=True)
class Run:
    """One straight, level stretch of wall top: from ``a`` to ``b`` (x, y), at height
    ``z``, with the roof on the side of the unit vector ``inward``."""

    a: tuple[float, float]
    b: tuple[float, float]
    z: float
    inward: tuple[float, float]

    @property
    def length(self) -> float:
        return math.hypot(self.b[0] - self.a[0], self.b[1] - self.a[1])


def settings(spec: Mapping[str, Any]) -> dict[str, float]:
    """The look's parapet numbers with the schema's defaults filled in."""
    return {k: float(spec.get(k, v)) for k, v in DEFAULTS.items()}


def _key(p: FloatArray) -> tuple[int, int, int]:
    q = np.rint(np.asarray(p, dtype=float) / SNAP_M).astype(np.int64)
    return int(q[0]), int(q[1]), int(q[2])


def roof_edges(
    mesh: TriMesh,
    outline: BaseGeometry,
    max_slope_deg: float,
    party: BaseGeometry | None = None,
) -> list[Run]:
    """The level edges of the flat roof parts of ``mesh`` that lie on ``outline`` (the
    building's footprint) and away from ``party`` (its shared outline), one per roof
    triangle edge, in a fixed order."""
    if mesh.empty or outline is None or outline.is_empty:
        return []
    tri = mesh.xyz[mesh.tris[mesh.kind == ROOF]]
    if not len(tri):
        return []
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    norm = np.linalg.norm(n, axis=1)
    ok = norm > 1e-12
    flat = ok & (np.abs(n[:, 2]) >= np.cos(np.radians(max_slope_deg)) * np.where(ok, norm, 1.0))
    tri = tri[flat]
    if not len(tri):
        return []
    # An edge used by one flat roof triangle only is on the rim of a flat part.
    seen: dict[tuple[tuple[int, int, int], tuple[int, int, int]], list[tuple[int, int]]] = {}
    for t in range(len(tri)):
        for e in range(3):
            ka, kb = _key(tri[t, e]), _key(tri[t, (e + 1) % 3])
            if ka == kb:
                continue
            seen.setdefault((min(ka, kb), max(ka, kb)), []).append((t, e))
    ring = outline.boundary
    out: list[Run] = []
    for k in sorted(seen):
        if len(seen[k]) != 1:
            continue
        t, e = seen[k][0]
        a, b, c = tri[t, e], tri[t, (e + 1) % 3], tri[t, (e + 2) % 3]
        d = b[:2] - a[:2]
        length = float(np.hypot(d[0], d[1]))
        if length < 2 * SNAP_M or abs(float(b[2] - a[2])) > LEVEL_MAX_RISE * length:
            continue
        pts = shapely.points([a[:2], (a[:2] + b[:2]) / 2, b[:2]])
        if float(shapely.distance(ring, pts).max()) > OUTLINE_TOL_M:
            continue
        near_party = (
            party is not None
            and not party.is_empty
            and float(shapely.distance(party, pts[1])) <= PARTY_REACH_M
        )
        if near_party:
            continue
        u = d / length
        nrm = np.array([-u[1], u[0]])
        if float(np.dot(c[:2] - a[:2], nrm)) < 0:
            nrm = -nrm
        # Run from the lower key to the higher, so the order of the input does not matter.
        if _key(a) > _key(b):
            a, b = b, a
        out.append(
            Run(
                (float(a[0]), float(a[1])),
                (float(b[0]), float(b[1])),
                float(max(a[2], b[2])),
                (float(nrm[0]), float(nrm[1])),
            )
        )
    return out


def join_runs(edges: list[Run]) -> list[Run]:
    """Edges that continue one another (a shared end, the same direction, height and
    side) joined into single runs, so merlons are fitted to the whole wall and not to
    each roof triangle."""
    if not edges:
        return []

    def end(p: tuple[float, float]) -> tuple[int, int]:
        return round(p[0] / SNAP_M), round(p[1] / SNAP_M)

    def direction(r: Run) -> float:
        return math.degrees(math.atan2(r.b[1] - r.a[1], r.b[0] - r.a[0])) % 180.0

    def continues(r: Run, s: Run) -> bool:
        da = abs(direction(r) - direction(s))
        return (
            min(da, 180.0 - da) <= RUN_ANGLE_DEG
            and abs(r.z - s.z) <= RUN_STEP_M
            and r.inward[0] * s.inward[0] + r.inward[1] * s.inward[1] > 0.9
        )

    left = sorted(edges, key=lambda r: (r.a, r.b, r.z))
    used = [False] * len(left)
    by_end: dict[tuple[int, int], list[int]] = {}
    for i, r in enumerate(left):
        by_end.setdefault(end(r.a), []).append(i)
        by_end.setdefault(end(r.b), []).append(i)
    out: list[Run] = []
    for i in range(len(left)):
        if used[i]:
            continue
        used[i] = True
        pts = [left[i].a, left[i].b]
        z = left[i].z
        for at_end in (1, 0):  # grow from b, then from a
            grown = True
            while grown:
                grown = False
                tip = pts[-1] if at_end else pts[0]
                for j in by_end.get(end(tip), ()):
                    if used[j] or not continues(left[i], left[j]):
                        continue
                    used[j] = True
                    other = left[j].b if end(left[j].a) == end(tip) else left[j].a
                    if at_end:
                        pts.append(other)
                    else:
                        pts.insert(0, other)
                    z = max(z, left[j].z)
                    grown = True
                    break
        a, b = pts[0], pts[-1]
        if a > b:
            a, b = b, a
        out.append(Run(a, b, z, left[i].inward))
    return sorted(out, key=lambda r: (r.a, r.b, r.z))


def _box(
    run: Run,
    s0: float,
    s1: float,
    z0: float,
    z1: float,
    thick: float,
    *,
    ends: bool,
    top: bool,
    out: float = 0.0,
) -> list[list[tuple[float, float, float]]]:
    """Triangles (wound outwards) of a box along ``run`` from ``s0`` to ``s1`` metres,
    between heights ``z0`` and ``z1``, ``thick`` deep on the roof side and ``out``
    further on each side (a coping). No bottom."""
    length = run.length
    ux, uy = (run.b[0] - run.a[0]) / length, (run.b[1] - run.a[1]) / length
    ix, iy = run.inward

    def p(s: float, w: float, z: float) -> tuple[float, float, float]:
        return (run.a[0] + ux * s + ix * w, run.a[1] + uy * s + iy * w, z)

    # Is (along, inward, up) right-handed? If not, flip every face.
    right = ux * iy - uy * ix > 0
    quads = [
        (p(s0, -out, z0), p(s1, -out, z0), p(s1, -out, z1), p(s0, -out, z1)),  # outer face
        (p(s1, thick + out, z0), p(s0, thick + out, z0), p(s0, thick + out, z1),
         p(s1, thick + out, z1)),  # inner
    ]  # fmt: skip
    w0, w1 = -out, thick + out
    if top:
        quads.append((p(s0, w0, z1), p(s1, w0, z1), p(s1, w1, z1), p(s0, w1, z1)))
    if ends:
        quads.append((p(s0, w1, z0), p(s0, w0, z0), p(s0, w0, z1), p(s0, w1, z1)))
        quads.append((p(s1, w0, z0), p(s1, w1, z0), p(s1, w1, z1), p(s1, w0, z1)))
    tris = []
    for q in quads:
        a, b, c, d = q if right else (q[0], q[3], q[2], q[1])
        tris.append([a, b, c])
        tris.append([a, c, d])
    return tris


def merlon_count(length: float, merlon_m: float, gap_m: float) -> int:
    """Whole merlons on a run (a merlon at each end, gaps between), or 0 where the run
    is too short for one merlon and one gap and gets a plain upstand."""
    if length < merlon_m + gap_m:
        return 0
    return max(2, round((length + gap_m) / (merlon_m + gap_m)))


def crenellated_triangles(count: int) -> int:
    """Triangles of a crenellated run with ``count`` merlons."""
    return 4 + 4 + 10 * count + 2 * (count - 1) if count else PLAIN_TRIANGLES


def run_triangles(
    run: Run, cfg: Mapping[str, float], *, plain: bool = False
) -> list[list[tuple[float, float, float]]]:
    """The triangles of one run: an upstand to the sill with merlons to the full
    height, or one full-height upstand where ``plain`` or the run is too short."""
    length = run.length
    h, thick = cfg["height_m"], cfg["thickness_m"]
    count = 0 if plain else merlon_count(length, cfg["merlon_m"], cfg["gap_m"])
    if not count:
        return _box(run, 0.0, length, run.z, run.z + h, thick, ends=True, top=True)
    sill = run.z + SILL_SHARE * h
    # Merlon and gap are scaled together so that whole merlons fill the run.
    f = length / (count * cfg["merlon_m"] + (count - 1) * cfg["gap_m"])
    m, g = cfg["merlon_m"] * f, cfg["gap_m"] * f
    tris = _box(run, 0.0, length, run.z, sill, thick, ends=True, top=False)
    for i in range(count):
        s0 = i * (m + g)
        s1 = length if i == count - 1 else s0 + m
        tris += _box(run, s0, s1, sill, run.z + h, thick, ends=True, top=True)
        if i < count - 1:  # the sill's top shows in the gap
            tris += _box(run, s1, s1 + g, sill, sill, thick, ends=False, top=True)[4:]
    return tris


def coped_triangles(
    run: Run, cfg: Mapping[str, float], *, coping: bool = True
) -> tuple[list[list[tuple[float, float, float]]], list[list[tuple[float, float, float]]]]:
    """A run of the plain form (ADR 0138): the upstand's triangles and the coping's.
    The coping is a slab :data:`COPING_M` thick, the top of the ``height_m``, standing
    :data:`COPING_M` out past the upstand's faces. Without ``coping``, the plain upstand
    of :func:`run_triangles`."""
    if not coping:
        return run_triangles(run, cfg, plain=True), []
    length, h, thick = run.length, cfg["height_m"], cfg["thickness_m"]
    under = run.z + h - COPING_M
    upstand = _box(run, 0.0, length, run.z, under, thick, ends=True, top=False)
    cap = _box(run, 0.0, length, under, run.z + h, thick, ends=True, top=True, out=COPING_M)
    return upstand, cap


def parapet_triangles(
    mesh: TriMesh,
    outline: BaseGeometry,
    spec: Mapping[str, Any],
    party: BaseGeometry | None = None,
) -> tuple[FloatArray, dict[str, Any]]:
    """The parapet of one building as ``(k, 3, 3)`` triangles in the mesh's
    coordinates, and counts for the QA.

    Beyond :data:`MAX_TRIANGLES` every run is drawn as a plain upstand, longest first,
    for as many as fit.

    ``spec["form"] == "plain"`` (ADR 0138) draws every run as a full-height upstand
    with a coping. The coping's triangles are the last ``coping_triangles`` (in the
    counts) of the result, for the caller to colour as trim. Beyond the cap the copings
    go first, then the shortest runs.
    """
    cfg = settings(spec)
    runs = join_runs(roof_edges(mesh, outline, cfg["max_roof_slope_deg"], party))
    runs = [r for r in runs if r.length >= cfg["thickness_m"]]
    stats: dict[str, Any] = {"runs": len(runs), "merlons": 0, "plain": 0, "capped": False}
    if not runs:
        return np.zeros((0, 3, 3)), {**stats, "length_m": 0.0, "triangles": 0}
    if spec.get("form") == "plain":
        coping = COPED_TRIANGLES * len(runs) <= MAX_TRIANGLES
        if not coping and PLAIN_TRIANGLES * len(runs) > MAX_TRIANGLES:
            order = sorted(range(len(runs)), key=lambda i: (-runs[i].length, i))
            keep = set(order[: MAX_TRIANGLES // PLAIN_TRIANGLES])
            runs = [r for i, r in enumerate(runs) if i in keep]
        walls: list[list[tuple[float, float, float]]] = []
        caps: list[list[tuple[float, float, float]]] = []
        for r in runs:
            up, cap = coped_triangles(r, cfg, coping=coping)
            walls += up
            caps += cap
        stats.update(
            runs=len(runs), plain=len(runs), capped=not coping,
            length_m=round(sum(r.length for r in runs), 2),
            triangles=len(walls) + len(caps), coping_triangles=len(caps),
        )  # fmt: skip
        return np.asarray(walls + caps, dtype=float).reshape(-1, 3, 3), stats
    counts = [merlon_count(r.length, cfg["merlon_m"], cfg["gap_m"]) for r in runs]
    plain = sum(crenellated_triangles(c) for c in counts) > MAX_TRIANGLES
    if plain:
        stats["capped"] = True
        order = sorted(range(len(runs)), key=lambda i: (-runs[i].length, i))
        keep = set(order[: MAX_TRIANGLES // PLAIN_TRIANGLES])
        runs = [r for i, r in enumerate(runs) if i in keep]
        counts = [0] * len(runs)
    tris: list[list[tuple[float, float, float]]] = []
    for r, c in zip(runs, counts, strict=True):
        tris += run_triangles(r, cfg, plain=plain)
        stats["merlons"] += c
        stats["plain"] += c == 0
    stats["runs"] = len(runs)
    stats["length_m"] = round(sum(r.length for r in runs), 2)
    stats["triangles"] = len(tris)
    return np.asarray(tris, dtype=float).reshape(-1, 3, 3), stats
