# SPDX-License-Identifier: AGPL-3.0-or-later
"""Hokitika Clock Tower (William Parkinson & Co., 1903; its belfry was replaced in 1957).

The record beside this file (``hokitika_clock_tower.json``) gives the sources, the rights and
the position.

The tower has four like sides, so one side is built and turned. The axis is x = y = 0, x runs
along Weld Street, and heights are metres above the road.

**Measured** in the open West Coast LiDAR: the position, and the heights of the capitals, the
arches, the cornice and the roof of the belfry. Only 47 points hit the tower.

**Measured from photographs:** everything else, in one photograph taken square to a side and
two of a corner. Their cameras and the tower's sizes were worked out together from the corners
of all four sides, with the LiDAR's heights for scale.

**Simplified or left out:** the words on the plaques, the clock's numerals, which are plain
bars, the bends of the belfry's posts and railing, and the paving, kerb and plants round the
foot.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: Anticlockwise from east to the x axis: the direction of Weld Street.
TURN_DEG = -34.2
#: From the axis to the faces: the walls, the corner strips, the arches and the cornice.
WALL, STRIP, ARCH, CORNICE = 0.95, 0.98, 1.29, 1.055
#: From the axis to the middle of a corner column, along both sides.
COLUMN = 1.16
#: The top of the slab, of the plinths and of the pedestals, and the sill of the openings.
SLAB, PLINTH, PEDESTAL, SILL = 0.46, 0.99, 1.86, 0.9
#: The openings: half the width, and where the round top starts.
HALF, SPRING = 0.45, 3.18
#: The middle of the clock's face, and of the circles that the big arches are part of.
CLOCK, HUB = 6.2, 3.84
#: The belfry's posts from the axis, along both sides.
POST = 0.56

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#dfddcf", 0.9),
    "strip": ("#bab59f", 0.9),
    "olive": ("#857c66", 0.9),
    "red": ("#843236", 0.8),
    "rim": ("#b9b4a4", 0.9),
    "dial": ("#eeefec", 0.5),
    "ink": ("#23282c", 0.6),
    "plaque": ("#1d1e20", 0.4),
    "iron": ("#7b7867", 0.6),
    "copper": ("#8da19f", 0.6),
    "bell": ("#4a463f", 0.5),
}

#: The strokes of the letters on the arches, in a box 0.7 wide and 1 high.
_O = [(0.2, 0.0), (0.5, 0.0), (0.7, 0.25), (0.7, 0.75), (0.5, 1.0), (0.2, 1.0), (0.0, 0.75),
      (0.0, 0.25), (0.2, 0.0)]  # fmt: skip
LETTERS: dict[str, list[Section]] = {
    "H": [[(0.08, 0.0), (0.08, 1.0)], [(0.62, 0.0), (0.62, 1.0)], [(0.08, 0.5), (0.62, 0.5)]],
    "O": [list(p) for p in pairwise(_O)],
    "K": [[(0.08, 0.0), (0.08, 1.0)], [(0.08, 0.4), (0.62, 1.0)], [(0.25, 0.55), (0.66, 0.0)]],
    "I": [[(0.35, 0.0), (0.35, 1.0)]],
    "T": [[(0.35, 0.0), (0.35, 1.0)], [(0.02, 0.94), (0.68, 0.94)]],
    "A": [[(0.0, 0.0), (0.35, 1.0)], [(0.7, 0.0), (0.35, 1.0)], [(0.12, 0.3), (0.58, 0.3)]],
}


def _strip(f: Front, material: str, low: Section, high: Section, y0: float, y1: float) -> None:
    """A curved bar between two lines with the same number of points, each from left to right,
    from ``y0`` (towards the street) back to ``y1``."""
    n = len(low)
    verts: list[Point] = [(u, y, z) for y in (y0, y1) for line in (low, high) for u, z in line]
    a, b, c, d = 0, n, 2 * n, 3 * n  # front low, front high, back low, back high
    tris: list[tuple[int, int, int]] = []
    for k in range(n - 1):
        j = k + 1
        tris += [(a + k, a + j, b + j), (a + k, b + j, b + k)]
        tris += [(c + k, d + j, c + j), (c + k, d + k, d + j)]
        tris += [(b + k, b + j, d + j), (b + k, d + j, d + k)]
        tris += [(a + k, c + j, a + j), (a + k, c + k, c + j)]
    e = n - 1
    tris += [(a, b, d), (a, d, c), (a + e, d + e, b + e), (a + e, c + e, d + e)]
    f.m.add(material, verts, tris)


def _stud(f: Front, material: str, section: Section, out: float, deep: float = 0.06) -> None:
    """A flat shape on a wall that narrows to a point behind it: half the triangles of a plate."""
    n = len(section)
    area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(section, [*section[1:], section[0]], strict=True))  # noqa: E501  # fmt: skip
    if area < 0:
        section = section[::-1]
    u, z = (sum(p[i] for p in section) / n for i in (0, 1))
    tris = [(0, k, k + 1) for k in range(1, n - 1)] + [((k + 1) % n, k, n) for k in range(n)]
    f.m.add(material, [*((a, -out, b) for a, b in section), (u, deep - out, z)], tris)


def _stroke(f: Front, material: str, a: tuple[float, float], b: tuple[float, float], half: float, out: float) -> None:  # noqa: E501  # fmt: skip
    """A straight line drawn on a wall."""
    size = math.hypot(b[0] - a[0], b[1] - a[1])
    u, z = -(b[1] - a[1]) / size * half, (b[0] - a[0]) / size * half
    _stud(f, material, [(a[0] - u, a[1] - z), (b[0] - u, b[1] - z), (b[0] + u, b[1] + z),
                        (a[0] + u, a[1] + z)], out)  # fmt: skip


def _curve(radius: float, low: float, steps: int = 10) -> Section:
    """The part of a big arch's circle above ``low``, from left to right."""
    a = math.asin((low - HUB) / radius)
    turns = [math.pi - a - (math.pi - 2 * a) * k / steps for k in range(steps + 1)]
    return [(radius * math.cos(t), HUB + radius * math.sin(t)) for t in turns]


def _hump(wide: float, shoulder: float, crown: float, half: float = 0.72, steps: int = 10) -> Section:  # noqa: E501  # fmt: skip
    """A level line that rises in the middle, as the cornice does over the clock."""
    rise = crown - shoulder
    radius = (half * half + rise * rise) / (2 * rise)
    us = [-half + 2 * half * k / steps for k in range(steps + 1)]
    arc = [(u, crown - radius + math.sqrt(radius * radius - u * u)) for u in us]
    return [(-wide, shoulder), *arc, (wide, shoulder)]


def _upended(f: Front, part: Model, z: float, out: float) -> None:
    """A round shape made about the z axis, laid against the wall at the height ``z``."""
    for s in part.solids:
        points = [(x, -out - h, z + y) for x, y, h in s.vertices.tolist()]
        f.m.add(s.material, points, [tuple(t) for t in s.triangles.tolist()])


def _opening(f: Front) -> None:
    """The wall round an opening, in two halves, with its imposts, keystone and grille."""
    ring = [math.pi / 2 * k / 6 for k in range(7)]
    curve = [(HALF * math.cos(t), SPRING + 0.44 * math.sin(t)) for t in ring]
    for side in (-1, 1):
        shape = [(side * WALL, 4.5), (side * WALL, SILL - 0.05), (side * HALF, SILL - 0.05), *((side * u, z) for u, z in curve), (0.0, 4.5)]  # noqa: E501  # fmt: skip
        f.on("wall", shape, 0.0, WALL, 0.5)
        a, b = (-0.95, -0.44) if side < 0 else (0.44, 0.95)
        base = [(a, -WALL, 2.87), (b, -WALL, 2.87), (b, -WALL, 3.19), (a, -WALL, 3.19)]
        ridge = [(a + 0.16, -WALL - 0.09, 3.03), (b - 0.16, -WALL - 0.09, 3.03)]
        f.m.add("olive", [*base, *ridge], [(0, 2, 1), (0, 3, 2), (0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 4), (2, 4, 5), (3, 0, 4)])  # noqa: E501  # fmt: skip
    _stud(f, "olive", [(-0.115, 3.61), (0.115, 3.61), (0.17, 3.89), (-0.17, 3.89)], WALL + 0.05, 0.12)  # noqa: E501  # fmt: skip
    y = -WALL + 0.12
    for k in range(-3, 4):
        u = 0.125 * k
        top = SPRING + 0.44 * math.sqrt(1 - (u / HALF) ** 2) + 0.02
        f.m.rod("iron", (u, y, SILL - 0.02), (u, y, top), 0.014, 0.014, 3)
    for z in (0.97, 1.05, 1.73, 2.46):
        f.m.rod("iron", (-HALF - 0.02, y, z), (HALF + 0.02, y, z), 0.013, 0.013, 3)


def _arch(f: Front) -> None:
    """The big arch from column to column, its keystone and the town's name."""
    _strip(f, "red", _curve(1.08, 4.14), _curve(1.26, 4.14), -ARCH, -0.9)
    _strip(f, "red", _curve(0.99, 4.14), _curve(1.10, 4.14), -ARCH + 0.05, -0.9)
    _strip(f, "red", _curve(0.94, 4.14), _curve(1.00, 4.14), -ARCH + 0.1, -0.9)
    f.on("olive", [(-0.135, 4.77), (0.135, 4.77), (0.175, 5.2), (-0.175, 5.2)], 0.0, 1.35, 0.4)
    f.on("olive", [(-0.2, 5.19), (0.2, 5.19), (0.19, 5.23), (0.06, 5.29), (0.05, 5.36), (-0.05, 5.36), (-0.06, 5.29), (-0.19, 5.23)], 0.0, 1.38, 0.43)  # noqa: E501  # fmt: skip
    f.on("olive", [(-0.15, 4.74), (0.15, 4.74), (0.15, 4.78), (-0.15, 4.78)], 0.0, 1.37, 0.42)
    f.on("olive", rect(0.035, 4.67, 4.75), 0.0, 1.33, 0.07)
    word, high, step = "HOKITIKA", 0.155, 0.157
    for k, letter in enumerate(word):
        left = (k - len(word) / 2) * step + 0.02
        for line in LETTERS[letter]:
            a, b = ((left + 0.117 * u / 0.7, 4.2 + high * z) for u, z in line)
            _stroke(f, "ink", a, b, 0.015, WALL + 0.015)


def _clock(f: Front) -> None:
    """The clock's face in its round frame. The hands show ten past ten."""
    rim = Model("rim")
    rim.ring("red", [(0.625, -0.05), (0.657, -0.05), (0.657, 0.09), (0.625, 0.1)], 24)
    rim.ring("rim", [(0.45, -0.05), (0.63, -0.05), (0.63, 0.085), (0.45, 0.045)], 24)
    rim.ring("red", [(0.445, -0.04), (0.462, 0.06), (0.43, 0.055)], 24)
    rim.turned("dial", [(0.44, -0.04), (0.44, 0.02)], 24)
    rim.ring("ink", [(0.268, -0.02), (0.274, 0.032), (0.262, 0.032)], 24)
    _upended(f, rim, CLOCK, WALL)
    for hour in range(12):
        c, s = math.sin(math.pi * hour / 6), math.cos(math.pi * hour / 6)
        for w in (-0.022, 0.022) if hour % 3 else (-0.03, 0.0, 0.03):
            a, b = ((r * c + w * s, CLOCK + r * s - w * c) for r in (0.29, 0.385))
            _stroke(f, "ink", a, b, 0.007, WALL + 0.034)
    for turn, size, half in ((305.0, 0.24, 0.018), (60.0, 0.36, 0.013)):
        c, s = math.sin(math.radians(turn)), math.cos(math.radians(turn))
        _stroke(f, "ink", (-0.06 * c, CLOCK - 0.06 * s), (size * c, CLOCK + size * s), half, WALL + 0.05)  # noqa: E501  # fmt: skip


def _cornice(f: Front) -> None:
    """The red cornice, which rises over the clock and runs back as a vault to the axis."""
    _strip(f, "red", _hump(CORNICE, 7.09, 7.32), _hump(CORNICE, 7.24, 7.46), -CORNICE, 0.0)
    _strip(f, "red", _hump(1.01, 6.9, 7.17), _hump(1.01, 7.12, 7.35), -1.01, -0.7)
    top = _hump(WALL, 6.88, 7.22)[::-1]
    f.on("wall", [*top, (-WALL, 6.7), (WALL, 6.7)], 0.0, WALL, 0.2)


def _belfry_side(f: Front) -> None:
    """The railing between two posts, and the light on its arm."""
    y = -POST
    for z, r in ((7.56, 0.012), (7.8, 0.016), (7.98, 0.016)):
        f.m.rod("iron", (-POST, y, z), (POST, y, z), r, r, 4)
    for pair in ((-POST, 0.0), (0.0, POST)):
        ends = [(u, y, 8.24 - 0.1 * (1 - abs(u) / POST)) for u in pair]
        f.m.rod("iron", ends[0], ends[1], 0.02, 0.02, 4)
    for k in range(-4, 5):
        u = 0.115 * k
        f.m.rod("iron", (u, y, 7.48), (u, y, 8.1 if k % 2 else 8.04), 0.013, 0.007, 4)
        if k < 4:  # the loops of the railing, as pointed arches
            for z in (7.67, 7.88):
                loop = [(u, z - 0.07), (u + 0.0575, z + 0.08), (u + 0.115, z - 0.07)]
                for (a, za), (b, zb) in pairwise(loop):
                    f.m.rod("iron", (a, y, za), (b, y, zb), 0.009, 0.009, 3)
    f.m.rod("iron", (0.0, -0.95, 7.3), (0.0, -1.92, 7.27), 0.018, 0.018, 5)
    f.m.rod("iron", (0.0, -0.96, 6.93), (0.0, -1.35, 7.14), 0.01, 0.01, 4)
    f.m.rod("iron", (0.0, -1.35, 7.14), (0.0, -1.75, 7.25), 0.01, 0.01, 4)
    f.m.rod("iron", (0.0, -1.92, 7.08), (0.0, -1.92, 7.46), 0.012, 0.012, 4)
    for z0, z1 in ((7.38, 7.48), (7.16, 7.06)):
        f.m.rod("iron", (0.0, -1.9, z0), (0.0, -2.0, z1), 0.035, 0.06, 6)


def _corner() -> Model:
    """A corner column with its plinth, pedestal and capital, about its own axis."""
    m = Model("corner")
    m.tapered("olive", (0.023, 0.023), [(0.534, SLAB - 0.1), (0.534, PLINTH)])
    m.tapered("strip", (0.02, 0.02), [(0.385, PLINTH - 0.05), (0.385, 1.7), (0.34, 1.77), (0.34, PEDESTAL)])  # noqa: E501  # fmt: skip
    m.turned("red", [(0.32, PEDESTAL - 0.01), (0.332, 1.89), (0.32, 1.93), (0.28, 1.97), (0.262, 2.03), (0.262, 2.09), (0.24, 2.12)], 16)  # noqa: E501  # fmt: skip
    m.turned("wall", [(0.22, 2.08), (0.217, 2.6), (0.2, 3.41)], 16)
    m.turned("red", [(0.22, 3.38), (0.235, 3.4), (0.225, 3.44), (0.228, 3.58), (0.27, 3.62), (0.283, 3.68), (0.27, 3.75), (0.235, 3.79)], 16)  # noqa: E501  # fmt: skip
    m.tapered("red", (0.0, 0.0), [(0.25, 3.77), (0.25, 3.83), (0.215, 3.86), (0.235, 3.97), (0.3, 4.02), (0.348, 4.06), (0.348, 4.09), (0.27, 4.16)])  # noqa: E501  # fmt: skip
    return m


def _roof(m: Model) -> None:
    """The belfry above its railing: the bell, the copper roof and the finial."""
    m.tapered("bell", (0.0, 0.0), [(0.66, 9.08), (0.687, 9.11), (0.687, 9.18), (0.61, 9.2)])
    dome = [(0.6, 9.19), (0.6, 9.27), (0.59, 9.42), (0.555, 9.6), (0.46, 9.77), (0.34, 9.89), (0.22, 9.98), (0.14, 10.07), (0.085, 10.18), (0.05, 10.35)]  # noqa: E501  # fmt: skip
    m.tapered("copper", (0.0, 0.0), dome)
    m.tapered("iron", (0.0, 0.0), [(0.05, 10.34), (0.05, 10.5)])
    m.turned("bell", [(0.285, 8.6), (0.28, 8.63), (0.2, 8.72), (0.15, 8.84), (0.13, 8.95), (0.06, 9.0)], 16)  # noqa: E501  # fmt: skip
    m.rod("iron", (0.0, 0.0, 8.95), (0.0, 0.0, 9.15), 0.03, 0.03, 6)
    m.rod("iron", (0.0, 0.0, 10.45), (0.0, 0.0, 11.44), 0.018, 0.008, 6)
    for r, z in ((0.045, 10.62), (0.03, 11.11)):
        m.turned("iron", [(0.0, z - r), (r, z), (0.0, z + r)], 6)
    curl = [(0.0, 10.68), (0.07, 10.73), (0.09, 10.82), (0.05, 10.92), (0.13, 10.95), (0.2, 11.0), (0.225, 11.09)]  # noqa: E501  # fmt: skip
    for c, s in ((1, 0), (0, 1), (-1, 0), (0, -1)):
        for (a, z0), (b, z1) in pairwise(curl):
            m.rod("iron", (a * c, a * s, z0), (b * c, b * s, z1), 0.01, 0.01, 3)


def _side() -> Front:
    """One side of the tower, from the steps to the belfry's railing."""
    f = Front("side")
    f.band("wall", -0.66, 0.66, -0.3, 0.61, 1.68, -0.9)
    f.band("wall", -0.66, 0.66, 0.5, 0.76, 1.42, -0.9)
    f.band("wall", -0.66, 0.66, 0.6, SILL, 1.15, -0.9)
    _opening(f)
    _arch(f)
    _clock(f)
    _cornice(f)
    _belfry_side(f)
    for at in (-COLUMN - 0.02, COLUMN + 0.02):  # the plaques on the pedestals
        face = COLUMN + 0.02 + 0.385
        _stud(f, "rim", [(at + u, z) for u, z in rect(0.33, 1.09, 1.61)], face + 0.006)
        _stud(f, "plaque", [(at + u, z) for u, z in rect(0.3, 1.145, 1.55)], face + 0.022)
    return f


def _points(size: float) -> Sequence[tuple[float, float]]:
    return [(-size, -size), (size, -size), (size, size), (-size, size)]


def build() -> Model:
    w = Front("hokitika_clock_tower")
    w.box("wall", -1.85, 1.85, -1.85, 1.85, -0.5, SLAB)
    w.box("wall", -0.95, 0.95, -0.95, 0.95, 0.3, SILL - 0.01)
    w.box("wall", -0.5, 0.5, -0.5, 0.5, 3.75, 4.6)
    w.box("wall", -WALL, WALL, -WALL, WALL, 4.45, 7.0)
    side, corner = _side(), _corner()
    for k in range(4):
        w.put(side, 90.0 * k, (0.0, 0.0))
    for x, y in _points(COLUMN):
        turn = math.degrees(math.atan2(y, x)) - 45.0
        w.put_model(corner, round(turn), (x, y))
    for x, y in _points((STRIP + 0.72) / 2):
        half = (STRIP - 0.72) / 2
        w.box("strip", x - half, x + half, y - half, y + half, 4.3, 6.95)
    for x, y in _points(POST):
        w.m.rod("iron", (x, y, 7.2), (x, y, 9.12), 0.045, 0.04, 8)
        w.m.rod("iron", (x, y, 9.02), (x, y, 9.12), 0.05, 0.08, 8)
        w.m.rod("iron", (x, y, 8.2), (x, y, 8.28), 0.06, 0.06, 6)
    _roof(w.m)
    return w.m.placed(TURN_DEG, (0.0, 0.0))
