# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Melanesian Mission House at Mission Bay, Auckland (Reader Wood, 1859).

Sizes: the roofs, the walls and the chimneys come from LiDAR of 2024, and the windows, the stones
and the edges of the gables from photographs of 2006 to 2010 whose cameras were worked out from it.
Heights are above NZVD2016. The plan's x axis runs to the right as seen from the sea (north), and y
goes into the building (ADR 0156)."""

from __future__ import annotations

import math

import numpy as np

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section

MATERIALS: dict[str, tuple[str, float]] = {
    "shingle": ("#6f6960", 0.9),
    "cap": ("#a9a89f", 0.6),
    "mortar": ("#bdb7a8", 0.95),
    "basalt": ("#3d3e42", 0.9),
    "block": ("#494a4e", 0.9),
    "trim": ("#e2dfd6", 0.6),
    "glass": ("#2a3036", 0.2),
    "brick": ("#8a5545", 0.9),
    "pale brick": ("#a9805f", 0.9),
    "gutter": ("#4a3d35", 0.5),
    "door": ("#57504a", 0.7),
}

DATUM = 2.5
TURN = 167.59
CENTRE = (0.0, 0.0)
FOOT = 2.3

Gable = tuple[float, float, float, float, float]  # the ridge, its height, the fall, knee and eave
LONG: Gable = (0.09, 9.2, 1.234, 3.25, 3.82)
CROSS: Gable = (10.695, 9.21, 1.294, 3.05, 3.6)
SMALL: Gable = (5.79, 7.96, 1.176, 2.4, 2.95)
EAVE = 4.83  # the same all round
NORTH, WEST, EAST = -8.22, 3.84, -6.97  # the outer edges of the gables
WALL_N, WALL_S, WALL_E, WALL_W = -7.72, 13.68, -3.04, 3.22
CROSS_E, CROSS_W, CROSS_N = -6.31, 3.27, 7.71
SMALL_N, SMALL_S = 3.58, 8.0
HEAD, SILL = 4.86, 3.58

Hole = tuple[float, float, float, float]


# -- the roofs ------------------------------------------------------------------------------


def _slab(w: Boarded, roof: Gable, axis: int, plan: Section, flare: bool) -> None:
    """A piece of a roof on a convex plan, as thick as its shingles and rafters."""
    at, top, fall, knee, eave = roof
    low = top - fall * knee
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(plan, plan[1:] + plan[:1], strict=True)) < 0:
        plan = plan[::-1]

    def height(p: tuple[float, float]) -> float:
        d = abs(p[axis] - at)
        return low - (d - knee) / (eave - knee) * (low - EAVE) if flare else top - fall * d

    n = len(plan)
    thick = 0.1 if flare else 0.15
    v: list[Point] = [(*p, height(p) - thick) for p in plan] + [(*p, height(p)) for p in plan]
    tris = [(0, k + 1, k) for k in range(1, n - 1)] + [(n, n + k, n + k + 1) for k in range(1, n - 1)]  # noqa: E501  # fmt: skip
    for k in range(n):
        j = (k + 1) % n
        tris += [(k, j, n + j), (k, n + j, n + k)]
    w.m.add("shingle", v, tris)


def _roofs(w: Boarded) -> None:
    a, c, s = LONG[0], CROSS[0], SMALL[0]
    meet = (a - (LONG[1] - SMALL[1]) / LONG[2], s)  # the small ridge ends in the long roof
    deep = (-2.88, 7.854)  # where the three valleys meet
    k0, e0 = a + LONG[3], a + LONG[4]
    v0, v1 = c - LONG[3] * LONG[2] / CROSS[2], c - CROSS[4]  # the valley on the right
    _slab(w, LONG, 0, [(a, NORTH), (k0, NORTH), (k0, v0), (a, c)], False)
    _slab(w, LONG, 0, [(k0, NORTH), (e0, NORTH), (e0, v1), (k0, v0)], True)
    k0, e0 = a - LONG[3], a - LONG[4]
    _slab(w, LONG, 0, [(a, NORTH), (a, s), meet, (k0, 3.44), (k0, NORTH)], False)
    _slab(w, LONG, 0, [(a, s), (a, c), deep, meet], False)
    _slab(w, LONG, 0, [(k0, NORTH), (k0, 3.44), (e0, s - SMALL[4]), (e0, NORTH)], True)
    k1, e1 = s - SMALL[3], s - SMALL[4]
    _slab(w, SMALL, 1, [(EAST, s), meet, (k0 - 0.05, k1), (EAST, k1)], False)
    _slab(w, SMALL, 1, [(EAST, k1), (k0 - 0.05, k1), (e0, e1), (EAST, e1)], True)
    _slab(w, SMALL, 1, [(EAST, s), meet, deep, (EAST, deep[1])], False)
    _slab(w, CROSS, 1, [(a, c), (EAST, c), (EAST, deep[1]), deep], False)
    k1, e1 = c - CROSS[3], c - CROSS[4]
    _slab(w, CROSS, 1, [(a, c), (WEST, c), (WEST, k1), (a + LONG[3] - 0.05, k1)], False)
    _slab(w, CROSS, 1, [(a + LONG[3] - 0.05, k1), (WEST, k1), (WEST, e1)], True)
    k1, e1 = c + CROSS[3], c + CROSS[4]
    _slab(w, CROSS, 1, [(EAST, c), (WEST, c), (WEST, k1), (EAST, k1)], False)
    _slab(w, CROSS, 1, [(EAST, k1), (WEST, k1), (WEST, e1), (EAST, e1)], True)
    for (at, top, fall, _, _), axis, lo, hi in ((LONG, "y", NORTH, c), (CROSS, "x", EAST, WEST), (SMALL, "x", EAST, meet[0])):  # noqa: E501  # fmt: skip
        w.m.prism("cap", [(at, top + 0.03), (at - 0.13, top - 0.13 * fall + 0.02), (at, top - 0.1), (at + 0.13, top - 0.13 * fall + 0.02)], axis, lo, hi)  # noqa: E501  # fmt: skip
    right = (a + LONG[3], v0, LONG[1] - LONG[2] * LONG[3])
    left = (a - LONG[3], 3.44, LONG[1] - LONG[2] * LONG[3])
    crown, pit, tip = (a, c, LONG[1]), (*deep, 5.533), (*meet, SMALL[1])
    for p, q in ((crown, right), (right, (WEST, v1, EAVE)), (crown, pit), (tip, pit), (tip, left), (left, (e0, s - SMALL[4], EAVE))):  # noqa: E501  # fmt: skip
        w.m.rod("cap", (p[0], p[1], p[2] - 0.01), (q[0], q[1], q[2] - 0.01), 0.06, 0.06, 4)
    # the gutters and their pipes
    e1, e2 = s - SMALL[4], c + CROSS[4]
    for x0, x1, y0, y1 in ((WEST - 0.02, WEST + 0.08, NORTH + 0.1, v1), (e0 - 0.08, e0 + 0.02, NORTH + 0.1, e1), (EAST + 0.1, e0, e1 - 0.08, e1 + 0.02), (EAST + 0.1, WEST - 0.1, e2 - 0.02, e2 + 0.08)):  # noqa: E501  # fmt: skip
        w.box("gutter", x0, x1, y0, y1, EAVE - 0.12, EAVE - 0.02)
    for x, y in ((WALL_W + 0.06, -7.1), (WALL_W + 0.06, 7.4), (CROSS_W + 0.06, 8.6), (WALL_E - 0.06, 1.35), (CROSS_E - 0.06, 8.0)):  # noqa: E501  # fmt: skip
        w.box("gutter", x - 0.05, x + 0.05, y - 0.05, y + 0.05, FOOT, EAVE - 0.1)


def _barge(roof: Gable, deep: float, cut: float = 9.9) -> Boarded:
    """The white boards along a gable, as seen from outside, and the ends of the beams behind
    them. ``deep`` is the gap to the wall; ``cut`` ends the boards on the left at a valley."""
    at, top, fall, _, eave = roof
    f = Boarded("barge")
    wide, foot = 0.38, EAVE - 0.1
    for s in (-1, 1):
        out = min((top - 0.03 - foot) / fall, eave)
        if s < 0 and cut < out:
            z = top - 0.03 - fall * cut
            f.m.prism("trim", [(at, top - 0.03), (at - cut, z), (at - cut, z - wide), (at, top - wide)], "y", -0.03, 0.03)  # noqa: E501  # fmt: skip
            out = cut
        else:
            f.m.prism("trim", [(at, top - 0.03), (at + s * out, foot), (at + s * (out - wide / fall), foot), (at, top - 0.03 - wide)], "y", -0.03, 0.03)  # noqa: E501  # fmt: skip
            a, b = sorted((at + s * (out + 0.03), at + s * (out - 0.42)))
            f.box("trim", a, b, -0.04, 0.24, foot - 0.09, foot + 0.02)
        for k in range(1, 5):
            u = 0.19 * k * eave
            if u < out - 0.1:
                z = top - 0.2 - fall * (u + 0.05)
                f.box("trim", at + s * u - 0.04, at + s * u + 0.04, 0.0, deep, z - 0.1, z)
    return f


# -- the walls ------------------------------------------------------------------------------


def _cut(shape: Section, a: float, b: float, c: float) -> Section:
    """The part of a convex shape where a u + b z <= c."""
    out: Section = []
    for p, q in zip(shape, shape[1:] + shape[:1], strict=True):
        dp, dq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if dp <= 0:
            out.append(p)
        if dp * dq < 0:
            t = dp / (dp - dq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return out


def _area(shape: Section) -> float:
    return sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(shape, shape[1:] + shape[:1], strict=True)) / 2 if len(shape) > 2 else 0.0  # noqa: E501  # fmt: skip


def _rubble(f: Boarded, wall: Section, holes: list[Hole], seed: int, step: float = 0.48) -> None:
    """Dark stones of many shapes in pale mortar: the cells round scattered points."""
    r = np.random.default_rng(seed)
    u0, u1 = min(p[0] for p in wall), max(p[0] for p in wall)
    z0, z1 = min(p[1] for p in wall), max(p[1] for p in wall)
    nu, nz = int((u1 - u0) / step) + 3, int((z1 - z0) / (0.85 * step)) + 3
    jog = r.integers(-30, 31, (nz, nu, 2)) / 100.0
    seeds = [[(u0 + (i - 0.75 + 0.5 * (k % 2) + jog[k, i, 0]) * step, z0 + (k - 0.5 + jog[k, i, 1]) * 0.85 * step) for i in range(nu)] for k in range(nz)]  # noqa: E501  # fmt: skip
    gap = 0.028
    for k in range(nz):
        for i in range(nu):
            u, z = seeds[k][i]
            cell: Section = [(u - step, z - step), (u + step, z - step), (u + step, z + step), (u - step, z + step)]  # noqa: E501  # fmt: skip
            for kk in range(max(0, k - 2), min(nz, k + 3)):
                for ii in range(max(0, i - 2), min(nu, i + 3)):
                    if (kk, ii) != (k, i):
                        a, b = seeds[kk][ii][0] - u, seeds[kk][ii][1] - z
                        d = math.hypot(a, b)
                        cell = _cut(cell, a / d, b / d, (a * u + b * z) / d + d / 2 - gap)
            for p, q in zip(wall, wall[1:] + wall[:1], strict=True):
                a, b = q[1] - p[1], p[0] - q[0]
                d = math.hypot(a, b)
                cell = _cut(cell, a / d, b / d, (a * p[0] + b * p[1]) / d - gap)
            for h0, h1, g0, g1 in holes:
                inside = cell
                for a, b, c in ((-1, 0, -h0), (1, 0, h1), (0, -1, -g0), (0, 1, g1)):
                    inside = _cut(inside, a, b, c)
                if _area(inside) > 1e-4:
                    sides = [(1, 0, h0 - gap), (-1, 0, -h1 - gap), (0, 1, g0 - gap), (0, -1, -g1 - gap)]  # noqa: E501  # fmt: skip
                    cell = max((_cut(cell, a, b, c) for a, b, c in sides), key=_area)
            # corners closer than 4 cm become one
            keep = [p for p, q in zip(cell, cell[1:] + cell[:1], strict=True) if math.hypot(q[0] - p[0], q[1] - p[1]) > 0.04]  # noqa: E501  # fmt: skip
            if _area(keep) > 0.012:
                f.flat("basalt", keep, 0.0, 0.025, 0.12)


def _quoins(f: Boarded, at: float, side: int, first: int) -> Hole:
    """Cut blocks up a corner, long and short in turn."""
    for k in range(8):
        z = 2.45 + 0.3 * k
        a, b = sorted((at, at + side * (0.46 if (k + first) % 2 else 0.27)))
        f.strip("block", a, b, z + 0.012, z + 0.288, 0.04, 0.12)
    a, b = sorted((at, at + side * 0.4))
    return a, b, 2.3, 4.85


def _window(f: Boarded, at: float, half: float, lights: int, sill: float = SILL, head: float = HEAD, rows: int = 3, lintel: float = 0.3) -> Hole:  # noqa: E501  # fmt: skip
    """Narrow lights with diamond panes in a white frame, and cut blocks round them."""
    f.strip("trim", at - half, at + half, sill, head, 0.045, 0.12)
    wide = (2 * half - 0.06) / lights
    low, tall = sill + 0.13, (head - sill - 0.21) / rows
    for i in range(lights):
        a, b = at - half + 0.03 + wide * i + 0.045, at - half + 0.03 + wide * (i + 1) - 0.045
        m, t, u = (a + b) / 2, 0.017, 0.017 * 2 * tall / (b - a)
        for k in range(rows):
            z = low + tall * k
            f.flat("glass", [(m, z + u), (b - t, z + tall / 2), (m, z + tall - u), (a + t, z + tall / 2)], 0.0, 0.055, 0.1)  # noqa: E501  # fmt: skip
        for k in range(rows + 1):
            z = low + tall * k
            lo, hi = max(z - tall / 2 + u, low), min(z + tall / 2 - u, low + tall * rows)
            for x, y in ((a, m), (b, m)):
                e = y + (x - y) * (2 * t / (b - a) + (0 if k in (0, rows) else 0.06))
                tri = [(x, lo), (x, hi), (e, min(max(z, lo), hi))]
                f.flat("glass", tri if _area(tri) > 0 else tri[::-1], 0.0, 0.055, 0.1)
    f.strip("block", at - half - lintel, at + half + lintel, head + 0.03, head + 0.23, 0.05, 0.12)
    f.strip("block", at - half - 0.25, at + half + 0.25, sill - 0.2, sill - 0.01, 0.06, 0.12)
    n = max(3, round((head - sill) / 0.26))
    for k in range(n):
        z0, z1 = sill + (head - sill) * k / n, sill + (head - sill) * (k + 1) / n
        for s in (-1, 1):
            a, b = sorted((at + s * (half + 0.01), at + s * (half + (0.3 if k % 2 else 0.17))))
            f.strip("block", a, b, z0 + 0.012, z1 - 0.012, 0.035, 0.12)
    return at - half - 0.24, at + half + 0.24, sill - 0.2, head + 0.24


def _gabled(lo: float, hi: float, roof: Gable, cut: float | None = None) -> Section:
    """A wall with its gable, from the ground to just under the roof."""
    at, top = roof[:2]
    line = [(hi, 4.86), (at, top - 0.24), (lo, 4.86)]
    shape: Section = [(lo, 2.3), (hi, 2.3), *line]
    return shape if cut is None else _cut(shape, 1.0, 0.0, cut)


def _walls(w: Boarded) -> None:
    a, c, s = LONG[0], CROSS[0], SMALL[0]
    for axis, lo, hi, (at, top, _, _, _), near, far in (("y", WALL_E, WALL_W, LONG, WALL_N, c), ("x", CROSS_N, WALL_S, CROSS, CROSS_E, CROSS_W), ("x", SMALL_N, SMALL_S, SMALL, CROSS_E, a)):  # noqa: E501  # fmt: skip
        w.m.prism("mortar", [(lo, FOOT), (hi, FOOT), (hi, 4.9), (at, top - 0.2), (lo, 4.9)], axis, near, far)  # noqa: E501  # fmt: skip
    # the north gable, to the sea
    f = Boarded("north")
    holes = [_quoins(f, WALL_E, 1, 0), _quoins(f, WALL_W, -1, 1), _window(f, 0.14, 1.03, 5), _window(f, 0.14, 0.21, 1, 5.82, 7.1, 4)]  # noqa: E501  # fmt: skip
    _rubble(f, _gabled(WALL_E, WALL_W, LONG), holes, 1859)
    w.put(f, 0, (0.0, WALL_N))
    # the west side, to the road
    f = Boarded("west")
    holes = [_quoins(f, WALL_N, 1, 0), (-3.1, -1.95, 2.3, 4.9), _window(f, 5.51, 0.91, 5)]
    _rubble(f, [(WALL_N, 2.3), (CROSS_N, 2.3), (CROSS_N, 4.84), (WALL_N, 4.84)], holes, 1860)
    w.put(f, 90, (WALL_W, 0.0))
    f = Boarded("west gable")
    holes = [_quoins(f, WALL_S, -1, 0), _window(f, 9.7, 0.53, 3), _window(f, 11.85, 0.54, 3)]
    _rubble(f, _gabled(CROSS_N, WALL_S, CROSS), holes, 1861)
    w.put(f, 90, (CROSS_W, 0.0))
    # the south side: plain, as no open photograph shows it
    f = Boarded("south")
    holes = [_quoins(f, -CROSS_W, 1, 1), _quoins(f, -CROSS_E, -1, 0)]
    _rubble(f, [(-CROSS_W, 2.3), (-CROSS_E, 2.3), (-CROSS_E, 4.84), (-CROSS_W, 4.84)], holes, 1862)
    w.put(f, 180, (0.0, WALL_S))
    # the east side, to the garden: the coordinate along it runs the other way
    f = Boarded("east")
    holes = [_quoins(f, -WALL_N, -1, 1), *(_window(f, -y, 0.61, 3) for y in (0.33, -2.42, -5.15))]
    f.strip("block", 6.29, 6.78, 3.79, 4.2, 0.04, 0.12)  # a plaque
    f.strip("door", -3.2, -2.25, 2.3, 4.84, 0.04, 0.12)
    holes += [(6.29, 6.78, 3.79, 4.2), (-3.3, -2.15, 2.3, 4.9)]
    _rubble(f, [(-SMALL_N, 2.3), (-WALL_N, 2.3), (-WALL_N, 4.84), (-SMALL_N, 4.84)], holes, 1863)
    w.put(f, -90, (WALL_E, 0.0))
    f = Boarded("small north")
    holes = [_quoins(f, CROSS_E, 1, 1), _window(f, -4.64, 0.4, 2)]
    _rubble(f, [(CROSS_E, 2.3), (WALL_E, 2.3), (WALL_E, 4.84), (CROSS_E, 4.84)], holes, 1864)
    w.put(f, 0, (0.0, SMALL_N))
    f = Boarded("east gables")
    small = (-s, *SMALL[1:])
    cross = (-c, *CROSS[1:])
    holes = [_quoins(f, -SMALL_N, -1, 0), _window(f, -s, 0.55, 3)]
    _rubble(f, _cut(_gabled(-SMALL_S - 0.1, -SMALL_N, small), -1.0, 0.0, 7.85), holes, 1865)
    holes = [_quoins(f, -WALL_S, 1, 1), _window(f, -c, 0.8, 4), _window(f, -c, 0.21, 1, 5.78, 6.82, 4)]  # noqa: E501  # fmt: skip
    _rubble(f, _gabled(-WALL_S, -CROSS_N, cross, -7.85), holes, 1866)
    w.put(f, -90, (CROSS_E, 0.0))
    w.put(_barge(LONG, WALL_N - NORTH), 0, (0.0, NORTH))
    w.put(_barge(CROSS, WEST - CROSS_W), 90, (WEST, 0.0))
    w.put(_barge(cross, CROSS_E - EAST), -90, (EAST, 0.0))
    w.put(_barge(small, CROSS_E - EAST, 2.06), -90, (EAST, 0.0))


# -- the chimneys ---------------------------------------------------------------------------


def _stacks(w: Boarded) -> None:
    """The dining hall's chimney (1861), whose brick shaft stands cornerwise on its stone foot,
    and the chimney of the cross wing."""
    x0, x1, y0, y1 = 3.1, 4.12, -3.1, -1.95
    w.box("mortar", x0, x1, y0, y1, FOOT, 5.05)
    w.box("block", x0, x1 + 0.1, y0 - 0.09, y1 + 0.09, 5.05, 5.22)
    w.box("mortar", x0, x1 - 0.03, y0 + 0.04, y1 - 0.04, 5.22, 6.45)
    w.box("block", x0, x1 - 0.02, y0 + 0.03, y1 - 0.03, 6.45, 6.68)
    for turn, at, lo, hi, seed in ((90, (x1, 0.0), y0, y1, 1871), (0, (0.0, y0), x0, x1, 1872), (180, (0.0, y1), -x1, -x0, 1873)):  # noqa: E501  # fmt: skip
        f = Boarded("foot")
        g = Boarded("shoulder")
        for k in range(12):
            z = 2.3 + 0.345 * k
            part, d = (f, 0.0) if z < 4.9 else (g, 0.04)
            if z > 4.9:
                z += 0.16
            for edge, s in ((lo + d, 1), (hi - d, -1)):
                if (edge, turn) in ((x0, 0), (-x0, 180)):
                    continue  # against the wall
                a, b = sorted((edge, edge + s * (0.36 if k % 2 else 0.22)))
                part.strip("block", a, b, z + 0.01, z + 0.315, 0.035, 0.1)
        a, b = lo + (0.13 if turn == 0 else 0.26), hi - (0.13 if turn == 180 else 0.26)
        _rubble(f, [(a, 2.3), (b, 2.3), (b, 5.05), (a, 5.05)], [], seed, 0.3)  # fmt: skip
        _rubble(g, [(a + 0.03, 5.22), (b - 0.03, 5.22), (b - 0.03, 6.45), (a + 0.03, 6.45)], [], seed + 9, 0.3)  # noqa: E501  # fmt: skip
        w.put(f, turn, at)
        d = 0.03 if turn == 90 else 0.04
        sx, sy = (-d, 0.0) if turn == 90 else (0.0, d if turn == 0 else -d)
        w.put(g, turn, (at[0] + sx, at[1] + sy))
    f = Boarded("shaft")
    for half, z0, z1 in ((0.43, 6.68, 6.8), (0.38, 6.8, 6.92), (0.33, 6.92, 7.85), (0.265, 7.85, 9.15), (0.295, 9.1, 9.23), (0.325, 9.23, 9.36), (0.345, 9.36, 9.71)):  # noqa: E501  # fmt: skip
        f.box("brick", -half, half, -half, half, z0, z1)
    w.put(f, 45, (3.64, -2.56))
    x0, x1, y0, y1 = -1.4, -0.62, 11.1, 11.92
    w.box("pale brick", x0, x1, y0, y1, 7.0, 10.7)
    for z in (9.72, 9.97, 10.08):
        w.box("pale brick", x0 - 0.04, x1 + 0.04, y0 - 0.04, y1 + 0.04, z, z + 0.07)


def build() -> Model:
    w = Boarded("melanesian_mission")
    _roofs(w)
    _walls(w)
    _stacks(w)
    return w.m.placed(TURN, CENTRE, DATUM)
