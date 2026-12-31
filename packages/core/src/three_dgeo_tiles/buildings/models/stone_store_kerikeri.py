# SPDX-License-Identifier: AGPL-3.0-or-later
"""Stone Store, Kerikeri (John Hobbs, 1832 to 1836), New Zealand's oldest stone building.

The record beside this file (``stone_store_kerikeri.json``) gives the sources, the rights and
the position.

The front with the door is y = -4.4, x runs to the right (north) along it, and y runs back.
The heights are those of the survey until the end, where they become metres above the anchor.

**Measured** in the open 2018 Northland LiDAR: the position and direction, the roof, its eaves
and ridge, the three dormers, the chimney and the terrace.

**Measured from photographs:** the walls under the eaves, the windows, the door, the string
course and the steps on the front; the windows of the north side, and three windows of the
back, which are all that the trees leave visible in open photographs.

**Assumed:** the south side has the windows of the north side.

**Invented:** the pattern of the dark stones. Their size, colour and courses follow the
photographs, but no stone stands for a real one. The same pattern comes out in every build.

**Simplified or left out:** the signs, the bars behind the windows, the drain pipes, the
shingles, the barrels and the plants.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: Anticlockwise from east to the x axis, and the gravel before the door in the survey's heights.
TURN_DEG, GROUND = 93.86, 3.5
#: The walls: left, right, front and back.
LEFT, RIGHT, FRONT, BACK = -8.62, 6.65, -4.4, 5.1
#: The foot below the ground, the string course over the plinth and the top under the eaves.
FOOT, STRING, TOP = 2.3, 4.5, 9.82
#: How far the windows and the door stand back, and how far the plinth stands out.
RECESS, PLINTH = 0.32, 0.08
#: The eaves (left, right, front, back and height) and the ridge (left, right, across, height).
EAVES = (-9.35, 7.35, -5.02, 5.7, 9.95)
RIDGE = (-4.19, 2.0, 0.36, 14.12)
#: Windows: sill, head and half the width, for the lower and the upper storey.
LOW, HIGH = (4.92, 6.62, 0.54), (7.86, 9.08, 0.45)
#: The door: its middle, half its width, its sill and where its arch springs.
DOOR, WIDE, SILL, SPRING = -0.9, 0.72, 4.05, 6.02

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "mortar": ("#aaa092", 0.95),
    "basalt": ("#4d4a47", 0.95),
    "brown": ("#6b5a4d", 0.95),
    "sandstone": ("#b8a78e", 0.92),
    "shingle": ("#6b6762", 0.95),
    "soffit": ("#c9c2ae", 0.85),
    "gutter": ("#34322f", 0.7),
    "green": ("#4b6a60", 0.7),
    "board": ("#a3b1ab", 0.8),
    "glass": ("#4a5654", 0.3),
    "dark": ("#1f1e1d", 0.95),
    "brick": ("#b07f60", 0.95),
    "lead": ("#7c8683", 0.7),
}

#: An opening in a wall: middle, half the width, bottom, top.
Hole = tuple[float, float, float, float]


def _stud(f: Front, material: str, section: Section, out: float) -> None:
    """A flat shape on the wall that narrows to a point behind it."""
    n = len(section)
    u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
    tris = [(0, k, k + 1) for k in range(1, n - 1)] + [((k + 1) % n, k, n) for k in range(n)]
    f.m.add(material, [*((a, -out, b) for a, b in section), (u, 0.08 - out, z)], tris)


def _chance(*key: int) -> float:
    """A number from 0 to 1 that depends only on ``key``."""
    h = 2166136261
    for k in key:
        h = (h ^ (k & 0xFFFF)) * 16777619 % 2**32
        h = (h ^ (h >> 13)) * 1540483477 % 2**32
    return (h ^ (h >> 15)) % 65536 / 65536


def _shell(f: Front, a: float, b: float, holes: list[Hole]) -> None:
    """The outer part of a wall, as blocks round its openings."""
    levels = sorted({FOOT, TOP, *(h[2] for h in holes), *(h[3] for h in holes)})
    for z0, z1 in pairwise(levels):
        edge = a
        for c, half, low, high in sorted(holes):
            if low < z1 and high > z0:
                f.band("mortar", edge, c - half, z0, z1, 0.0, RECESS + 0.1)
                edge = c + half
        f.band("mortar", edge, b, z0, z1, 0.0, RECESS + 0.1)


def _window(f: Front, at: float, sizes: tuple[float, float, float]) -> list[Hole]:
    """A sash window in its sandstone surround. Returns the places that stones must leave
    free."""
    sill, head, half = sizes
    back = -RECESS
    f.band("green", at - half, at + half, sill, head, back + 0.05, RECESS + 0.1)
    panes = half - 0.08
    middle = (sill + head) / 2
    for z0, z1 in ((sill + 0.08, middle - 0.03), (middle + 0.03, head - 0.1)):
        _stud(f, "glass", rect(panes, z0, z1, at), back + 0.065)
        z = (z0 + z1) / 2
        _stud(f, "green", rect(panes, z - 0.014, z + 0.014, at), back + 0.08)
        for u in (-panes / 2, 0.0, panes / 2):
            _stud(f, "green", rect(0.014, z0, z1, at + u), back + 0.08)
    # the jambs, the sill, and the flat arch with its keystone
    for side in (-1, 1):
        a, b = sorted((at + side * half, at + side * (half + 0.2)))
        f.band("sandstone", a, b, sill, head, 0.03, RECESS)
        count = round((head - sill) / 0.3)
        for k in range(count):
            z = sill + (head - sill) * k / count
            if k % 2 == 0:
                a, b = sorted((at + side * (half + 0.19), at + side * (half + 0.55)))
                _stud(f, "sandstone", rect((b - a) / 2, z, z + 0.29, (a + b) / 2), 0.03)
    f.band("sandstone", at - half - 0.1, at + half + 0.1, sill - 0.1, sill, 0.1, RECESS)
    arch = [(at - half, head - 0.02), (at + half, head - 0.02), (at + half + 0.17, head + 0.5),
            (at - half - 0.17, head + 0.5)]  # fmt: skip
    f.m.prism("sandstone", arch, "y", -0.035, RECESS)
    for k in (-1, 1):
        u = k * 0.13
        joint = [(at + u - 0.008, head), (at + u + 0.008, head), (at + 1.3 * u + 0.008, head + 0.5),
                 (at + 1.3 * u - 0.008, head + 0.5)]  # fmt: skip
        _stud(f, "mortar", joint, 0.045)
    return [(at, half + 0.23, sill - 0.12, head + 0.55), (at, half + 0.57, sill, head)]


def _door(f: Front) -> list[Hole]:
    """The arched doorway: an open door under a fan window."""
    back = -RECESS - 0.25
    f.band("dark", DOOR - WIDE, DOOR + WIDE, SILL, SPRING, back, RECESS + 0.4)
    steps = 8
    turns = [math.pi * k / steps for k in range(steps + 1)]
    inner = [(DOOR + WIDE * math.cos(t), SPRING + WIDE * math.sin(t)) for t in turns]
    f.m.prism("glass", inner, "y", RECESS + 0.25, RECESS + 0.4)
    f.band("green", DOOR - WIDE, DOOR + WIDE, SPRING - 0.06, SPRING + 0.04, back + 0.05, RECESS + 0.4)  # noqa: E501  # fmt: skip
    for k in range(1, 6):  # the bars of the fan
        t = math.pi * k / 6
        c, s = math.cos(t), math.sin(t)
        bar = [(DOOR + r * c + w * s, SPRING + r * s - w * c)
               for r, w in ((0.1, 0.012), (0.7, 0.012), (0.7, -0.012), (0.1, -0.012))]  # fmt: skip
        _stud(f, "green", bar, back + 0.02)
    outer = WIDE + 0.42
    for k in range(steps):  # the stones of the arch
        a, b = turns[k], turns[k + 1]
        stone = [(DOOR + r * math.cos(t), SPRING + r * math.sin(t))
                 for r, t in ((WIDE, a), (outer, a), (outer, b), (WIDE, b))]  # fmt: skip
        f.m.prism("sandstone", stone, "y", -0.03, RECESS + 0.3)
    for k in range(1, steps):
        t = turns[k]
        c, s = math.cos(t), math.sin(t)
        joint = [(DOOR + r * c + w * s, SPRING + r * s - w * c)
                 for r, w in ((WIDE, 0.008), (outer, 0.008), (outer, -0.008),
                              (WIDE, -0.008))]  # fmt: skip
        _stud(f, "mortar", joint, 0.04)
    f.m.prism("sandstone", [(DOOR - 0.14, 6.72), (DOOR + 0.14, 6.72), (DOOR + 0.19, 7.24),
                            (DOOR - 0.19, 7.24)], "y", -0.07, 0.2)  # fmt: skip
    for side in (-1, 1):
        a, b = sorted((DOOR + side * WIDE, DOOR + side * (WIDE + 0.3)))
        f.band("sandstone", a, b, SILL - 0.4, SPRING, 0.03, RECESS + 0.3)
        f.band("sandstone", a - 0.06, b + 0.06, SPRING - 0.08, SPRING + 0.02, 0.1, RECESS + 0.3)
        for k in range(3):
            z = 4.1 + 0.65 * k
            a, b = sorted((DOOR + side * (WIDE + 0.29), DOOR + side * (WIDE + 0.62)))
            _stud(f, "sandstone", rect((b - a) / 2, z, z + 0.32, (a + b) / 2), 0.03)
    return [(DOOR, WIDE + 0.65, FOOT, SPRING), (DOOR, WIDE + 0.47, SPRING, 7.28)]


def _corners(f: Front, a: float, b: float) -> list[Hole]:
    """The sandstone blocks up both corners, long and short in turn."""
    count = 16
    taken: list[Hole] = []
    for k in range(count):
        z0 = STRING + 0.04 + (TOP - STRING - 0.04) * k / count
        z1 = STRING + 0.04 + (TOP - STRING - 0.04) * (k + 1) / count - 0.02
        for left in (True, False):
            half = 0.39 if (k + left) % 2 else 0.24
            at = a + half if left else b - half
            _stud(f, "sandstone", rect(half, z0, z1, at), 0.03)
            taken.append((at, half + 0.03, z0, z1))
    return taken


def _stones(f: Front, a: float, b: float, taken: list[Hole], seed: int) -> None:
    """Dark stones in rough courses, wherever nothing else is on the wall."""
    z, row = 3.12, 0
    while z < TOP - 0.15:
        if STRING - 0.33 < z < STRING + 0.05:
            z = STRING + 0.06
        high = min(0.24 + 0.08 * _chance(seed, row, 1), TOP - z)
        out = 0.03 + (PLINTH if z < STRING else 0.0)
        busy = sorted((c - half, c + half) for c, half, low, top in taken
                      if low < z + high - 0.05 and top > z + 0.05)  # fmt: skip
        x, n = a + 0.03, 0
        for left, right in [*busy, (b - 0.03, b)]:
            while left - x > 0.16:  # as many stones as the gap takes, none of them a sliver
                wide = 0.34 + 0.36 * _chance(seed, row, n, 3)
                if left - x < wide + 0.25:
                    wide = left - x if left - x < 0.6 else (left - x) / 2
                j = [0.06 * _chance(seed, row, n, 4 + i) for i in range(6)]
                shape = [(x + j[0], z + j[1]), (x + wide - 0.03 - j[2], z + j[3] / 2),
                         (x + wide - 0.03 - j[4], z + high - j[1]),
                         (x + j[5], z + high - j[3] / 2)]  # fmt: skip
                tone = "brown" if z < 7.4 and _chance(seed, row, n, 10) < 0.35 else "basalt"
                _stud(f, tone, shape, out)
                x += wide
                n += 1
            x = max(x, right)
        z += high + 0.035
        row += 1


def _wall(a: float, b: float, low: list[float], high: list[float], door: bool, seed: int) -> Front:
    """One wall from ``a`` to ``b``, with the middles of its lower and upper windows."""
    f = Front("wall")
    holes: list[Hole] = [(c, LOW[2], LOW[0], LOW[1]) for c in low]
    holes += [(c, HIGH[2], HIGH[0], HIGH[1]) for c in high]
    taken = _corners(f, a, b)
    for c in low:
        taken += _window(f, c, LOW)
    for c in high:
        taken += _window(f, c, HIGH)
    ends = [(a - PLINTH, b + PLINTH)]
    if door:
        holes.append((DOOR, WIDE + 0.02, SILL, SPRING + WIDE))
        taken += _door(f)
        ends = [(a - PLINTH, DOOR - WIDE - 0.02), (DOOR + WIDE + 0.02, b + PLINTH)]
    _shell(f, a, b, holes)
    for x0, x1 in ends:
        f.band("mortar", x0, x1, FOOT, STRING, PLINTH, 0.1)
        f.band("sandstone", x0, x1, STRING - 0.05, STRING + 0.03, PLINTH + 0.03, 0.1)
    _stones(f, a, b, taken, seed)
    return f


def _dormer() -> Front:
    """A dormer in its own axes: x from its middle, y and z as in the building."""
    f = Front("dormer")
    f.box("board", -0.62, 0.62, -3.75, -1.2, 10.6, 12.5)
    f.on("board", rect(0.66, 10.85, 12.5), 0.0, 3.78)
    f.on("green", rect(0.42, 11.1, 12.38), 0.0, 3.8)
    for z0, z1 in ((11.18, 11.7), (11.76, 12.3)):
        _stud(f, "glass", rect(0.34, z0, z1), 3.815)
        _stud(f, "board", rect(0.34, (z0 + z1) / 2 - 0.012, (z0 + z1) / 2 + 0.012), 3.83)
        for u in (-0.11, 0.11):
            _stud(f, "board", rect(0.012, z0, z1, u), 3.83)
    for side in (-1, 1):  # the edges of the weatherboards
        for k in range(1, 6):
            z = 11.0 + 0.25 * k
            back = (z - 13.8) / 0.786 + 0.15
            face = side * 0.625
            line = [(-3.74, z), (-3.74, z + 0.02), (back, z + 0.02), (back, z)]
            a, b = sorted((face - side * 0.02, face + side * 0.02))
            f.m.prism("lead", line, "x", a, b)
    wide, eave, ridge, back = 0.75, 12.57, 13.07, -0.92
    roof = {"a": (-wide, -3.95, eave), "b": (wide, -3.95, eave), "c": (0.0, -3.2, ridge),
            "d": (0.0, back, ridge), "g": (-wide, back, eave), "h": (wide, back, eave)}  # fmt: skip
    f.mesh("shingle", (roof, "a b c,a c d,a d g,b h d,b d c"), 12.47)
    return f


def _roof(w: Front) -> None:
    """The hipped roof, its eaves and the chimney."""
    x0, x1, y0, y1, low = EAVES
    a, b, across, high = RIDGE
    roof = {"p": (x0, y0, low), "q": (x1, y0, low), "r": (x1, y1, low), "s": (x0, y1, low),
            "a": (a, across, high), "b": (b, across, high)}  # fmt: skip
    w.mesh("shingle", (roof, "p q b,p b a,q r b,r s a,r a b,s p a"), low - 0.05)
    w.box("soffit", x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, TOP - 0.02, low - 0.04)
    for x, y, along in ((x0, y0, False), (x1, y0, False), (x0, y0, True), (x0, y1, True)):
        if along:
            w.box("gutter", x0 - 0.05, x1 + 0.05, y - 0.05, y + 0.05, low - 0.13, low + 0.02)
        else:
            w.box("gutter", x - 0.05, x + 0.05, y0 - 0.05, y1 + 0.05, low - 0.13, low + 0.02)
    w.box("brick", 5.72, 6.58, 0.0, 0.82, 10.0, 14.34)
    w.box("lead", 5.68, 6.62, -0.04, 0.86, 14.32, 14.45)


def _terrace(w: Front) -> None:
    """The low stone terrace before the front, and the steps to the door."""
    left = [(-8.4, FOOT), (-1.85, FOOT), (-1.85, 4.0), (-3.6, 3.95), (-8.4, 3.6)]
    right = [(0.5, FOOT), (7.2, FOOT), (7.2, 3.3), (2.2, 3.85), (0.5, 3.95)]
    for side in (left, right):
        w.m.prism("brown", side, "y", -5.65, FRONT + 0.05)
    for k in range(3):
        w.box("sandstone", -1.87, 0.52, -4.95 - 0.35 * k, FRONT + 0.4, FOOT, SILL - 0.17 * k)


def build() -> Model:
    """The store: x and y in metres from a point under the ridge, z above the anchor."""
    w = Front("stone_store_kerikeri")
    w.box("dark", LEFT + 0.4, RIGHT - 0.4, FRONT + 0.4, BACK - 0.4, FOOT, TOP)
    front = _wall(LEFT, RIGHT, [-5.2, 3.32], [-5.2, DOOR, 3.32], True, 1)
    w.put(front, 0, (0, FRONT))
    side = _wall(-(BACK - FRONT) / 2, (BACK - FRONT) / 2, [-2.1, 1.7], [-2.1, 1.7], False, 2)
    w.put(side, 90, (RIGHT, (FRONT + BACK) / 2))
    south = _wall(-(BACK - FRONT) / 2, (BACK - FRONT) / 2, [-1.7, 2.1], [-1.7, 2.1], False, 3)
    w.put(south, -90, (LEFT, (FRONT + BACK) / 2))
    middle = (LEFT + RIGHT) / 2
    back = _wall(LEFT - middle, RIGHT - middle, [middle + 0.45], [middle - 2.2, middle + 3.0], False, 4)  # noqa: E501  # fmt: skip
    w.put(back, 180, (middle, BACK))
    _roof(w)
    for at in (-5.26, -1.03, 3.19):
        w.put(_dormer(), 0, (at, 0))
    _terrace(w)
    return w.m.placed(TURN_DEG, (0, 0), GROUND)
