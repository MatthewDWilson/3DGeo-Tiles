# SPDX-License-Identifier: AGPL-3.0-or-later
"""Steps on stairs (ADR 0020, amendment; register row 82).

Paths mapped as stairs (class ``steps``) are draped like any other path, which gives a
smooth ramp. Here the ramp gets steps: level treads that stand on it, with a face down to
it on every side.

The height along the centreline decides where the steps are. A new one starts where the
ramp has risen by one riser, so a level landing between two flights stays level, and a
gentle slope gets long treads. Every tread is at least as high as the ramp under it, so
neither the ramp nor the ground comes through.

Pure functions; the stage's worker calls :func:`steps_of` once per stairway and
:func:`step_mesh` per tile piece.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from itertools import pairwise
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
import shapely.ops
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.surfaces import polygonal, polygons_of, surface_height_at, triangulate

STAIRS_VERSION = "1"
#: The ramp is read this often along the centreline (m).
STATION_M = 0.1
#: A flight without room for treads this long is a jump in the ground model: no steps.
SHORTEST_M = 0.05
#: A step's face goes this far into the ramp, so no gap shows.
SINK_M = 0.02
#: No face where the tread is less than this above the ramp: its upper end.
FLUSH_M = 0.01

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]


@dataclass(frozen=True)
class Tread:
    """A level part of a stairway: from ``start`` to ``end`` (m along the centreline)."""

    start: float
    end: float
    z: float


def runs_of(z: FloatArray, turn_m: float) -> list[tuple[int, int]]:
    """Cut a height profile where it turns from up to down or back by more than
    ``turn_m``: stairs over a hump, or down to a landing and up again."""
    cuts = [0]
    lo = hi = 0  # the lowest and the highest station since the last cut
    way = 0
    for i in range(1, len(z)):
        if z[i] > z[hi]:
            hi = i
        if z[i] < z[lo]:
            lo = i
        if way >= 0 and z[hi] - z[i] > turn_m and hi >= lo:
            if way > 0 or z[hi] - z[cuts[-1]] > turn_m:
                cuts.append(hi)
            way, lo = -1, i
        elif way <= 0 and z[i] - z[lo] > turn_m and lo >= hi:
            if way < 0 or z[cuts[-1]] - z[lo] > turn_m:
                cuts.append(lo)
            way, hi = 1, i
    cuts.append(len(z) - 1)
    return [(a, b) for a, b in pairwise(cuts) if b > a]


def _leaves(s: FloatArray, up: FloatArray, level: float) -> float:
    """Where a profile that never falls rises above ``level``."""
    i = min(int(np.searchsorted(up, level + 1e-6)), len(s) - 1)
    if i == 0:
        return float(s[0])
    f = (level - up[i - 1]) / max(float(up[i] - up[i - 1]), 1e-9)
    return float(s[i - 1] + np.clip(f, 0.0, 1.0) * (s[i] - s[i - 1]))


def _with_room(at: list[float], end: float, going: float) -> list[float]:
    """Where the treads start, each at least ``going`` long. They only move towards the
    low end, which keeps every tread above the ramp; the first may end up before the flight."""
    out = list(at)
    for k in range(len(out) - 1, -1, -1):
        out[k] = min(out[k], (out[k + 1] if k + 1 < len(out) else end) - going)
    return out


def _flight(s: FloatArray, z: FloatArray, cfg: Mapping[str, Any]) -> list[Tread]:
    """The treads of one run that climbs along ``s`` (or falls: it is then turned round)."""
    if z[-1] < z[0]:
        back = _flight(s[-1] - s[::-1], z[::-1], cfg)
        return [Tread(float(s[-1]) - t.end, float(s[-1]) - t.start, t.z) for t in back[::-1]]
    up = np.maximum.accumulate(z)
    climb = float(up[-1] - up[0])
    if climb < float(cfg["min_climb_m"]):
        return []
    going = float(cfg["min_going_m"])
    n = max(1, round(climb / float(cfg["riser_m"])))
    # Steeper than stairs are: higher steps, up to max_riser_m, then narrower ones. The
    # ground model shows a stairway cut into a quay wall as the wall.
    fewest = min(n, math.ceil(climb / float(cfg["max_riser_m"]) - 1e-9))
    n = max(fewest, min(n, math.floor((s[-1] - s[0]) / going)))
    while True:
        rise = climb / n
        # a tread starts where the ramp leaves the level of the one below
        at = [_leaves(s, up, float(up[0]) + k * rise) for k in range(n)]
        at = _with_room(at, float(s[-1]), going)
        if at[0] >= s[0] - 1e-9:
            break
        if n > fewest:
            n -= 1
        else:
            going *= 0.8
            if going < SHORTEST_M:  # a jump in the ground model, not a flight
                return []
    at[0] = max(at[0], float(s[0]))
    ends = [*at[1:], float(s[-1])]
    return [
        Tread(a, b, float(up[0] + (k + 1) * rise))
        for k, (a, b) in enumerate(zip(at, ends, strict=True))
    ]


def steps_of(
    line: BaseGeometry, xyz: FloatArray, tris: IndexArray, width_m: float, cfg: Mapping[str, Any]
) -> list[Tread]:
    """The treads of one stairway from its whole draped ramp (``xyz``, ``tris``).

    The height at a station is the highest of the ramp's across the path, as a tread is
    level from side to side. A flight whose ramp mostly tilts sideways by more than
    ``max_tilt_m`` gets none: there the ground model shows a wall or a bank."""
    if line.is_empty or line.length < 2 * STATION_M or not len(tris):
        return []
    s = np.linspace(0.0, line.length, max(2, math.ceil(line.length / STATION_M)) + 1)
    p = shapely.get_coordinates(shapely.line_interpolate_point(line, s))
    d = np.gradient(p, axis=0)
    d /= np.maximum(np.hypot(d[:, 0], d[:, 1]), 1e-9)[:, None]
    side = np.column_stack([-d[:, 1], d[:, 0]])
    z, bottom = np.full(len(s), -np.inf), np.full(len(s), np.inf)
    for off in (-0.45, -0.225, 0.0, 0.225, 0.45):
        q = p + side * (off * width_m)
        h = surface_height_at(xyz, tris, q[:, 0], q[:, 1])
        z = np.fmax(z, np.where(np.isfinite(h), h, -np.inf))
        bottom = np.fmin(bottom, np.where(np.isfinite(h), h, np.inf))
    ok = np.isfinite(z)
    out: list[Tread] = []
    edges = np.flatnonzero(np.diff(np.concatenate([[0], ok.astype(np.int8), [0]])))
    for a, b in zip(edges[::2], edges[1::2], strict=True):  # parts of the path on this ramp
        if b - a < 3:
            continue
        for i, j in runs_of(z[a:b], 2 * float(cfg["riser_m"])):
            tilt = np.median((z - bottom)[a + i : a + j + 1])
            if tilt > float(cfg["max_tilt_m"]):
                continue
            out += _flight(s[a + i : a + j + 1], z[a + i : a + j + 1], cfg)
    return out


def _bands(
    line: BaseGeometry, treads: Sequence[Tread], width_m: float
) -> list[tuple[Tread, BaseGeometry]]:
    """The strip across the path that each tread covers. It is no wider than the path, or
    it would reach into the next leg at a bend."""
    reach = width_m / 2 + 0.05
    out = []
    for t in treads:
        part = shapely.ops.substring(line, t.start, t.end)
        if part.geom_type == "LineString" and part.length > 1e-3:
            flat = shapely.buffer(part, reach, cap_style="flat", join_style="mitre")
            out.append((t, flat))
    return out


def step_mesh(
    piece: BaseGeometry,
    line: BaseGeometry,
    treads: Sequence[Tread],
    xyz: FloatArray,
    tris: IndexArray,
    width_m: float,
) -> tuple[FloatArray, IndexArray, FloatArray, IndexArray]:
    """The steps within ``piece``, on its ramp (``xyz``, ``tris``): the treads, and the
    faces around them, each with its own vertices so that the edges stay sharp."""
    tops: list[FloatArray] = []
    top_tris: list[IndexArray] = []
    quads: list[FloatArray] = []
    n = 0
    left = piece
    for t, band in _bands(line, treads, width_m):
        g = polygonal(shapely.intersection(left, band), min_area=1e-3)
        if g.is_empty:
            continue
        left = shapely.difference(left, band)
        surf = triangulate(g)
        if not len(surf.tris):
            continue
        tops.append(np.column_stack([surf.xy, np.full(len(surf.xy), t.z)]))
        top_tris.append(surf.tris + n)
        n += len(surf.xy)
        for poly in polygons_of(g):
            poly = shapely.geometry.polygon.orient(poly)  # outside is on the right
            for ring in (poly.exterior, *poly.interiors):
                xy = np.asarray(ring.coords, dtype=np.float64)[:, :2]
                h = surface_height_at(xyz, tris, xy[:, 0], xy[:, 1])
                h = np.where(np.isfinite(h), h, np.nanmin(h) if np.isfinite(h).any() else t.z)
                for a in range(len(xy) - 1):
                    b = a + 1
                    if t.z - min(h[a], h[b]) < FLUSH_M:
                        continue
                    low = (min(h[a], t.z) - SINK_M, min(h[b], t.z) - SINK_M)
                    quads.append(
                        np.array([[*xy[a], low[0]], [*xy[b], low[1]], [*xy[b], t.z], [*xy[a], t.z]])
                    )
    if not tops:
        none = (np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64))
        return *none, *none
    base = np.arange(len(quads), dtype=np.int64)[:, None] * 4
    faces = np.concatenate([base + np.array([0, 1, 2]), base + np.array([0, 2, 3])])
    return (
        np.concatenate(tops),
        np.concatenate(top_tris),
        np.concatenate(quads) if quads else np.zeros((0, 3)),
        faces,
    )
