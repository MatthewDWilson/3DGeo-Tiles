# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Wharf Office Building of the Wellington Harbour Board (Shed 7), Wellington (Frederick de
Jersey Clere, 1896; the parapet was renewed after an earthquake in 1936).

The record beside this file (``wharf_office_wellington.json``) gives the sources, the rights and
the position.

x runs east and y runs north from the anchor, in the survey's own axes, because the building is
a bent wedge without one main direction. The heights are those of the survey until the end,
where they become metres above the anchor. Its walls are *runs*, anticlockwise from the
south-west corner. A *pavilion* is a run that stands forward of the others, between two
pilasters or as a plain pier.

**Measured** in the open Wellington LiDAR of 2019: the line of the cornice with its steps, the
parapet, the roof, its terraces and boxes, and the two domes.

**Measured from photographs:** the heights of all the bands and windows, and the windows' places
on the west, south and round north sides and on most of the east side. The cameras of six
photographs were worked out from LiDAR.

**Judged by eye:** how deep the pilasters and the frames are.

**Not seen in any open photograph:** the northern half of the east side, which repeats the bays
that are seen, and the ground floor of the east side behind the trees.

**Simplified or left out:** the lettering, the joints between the blocks of the ground floor, the
flutes of the pilasters, the carving on capitals and panels, and the roof's railing and plants.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from itertools import pairwise
from typing import NamedTuple

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, arched

#: The ground's height in the survey, on the pavement at the south-west corner.
DATUM = 2.0
#: No turn: the model is drawn in the survey's axes.
TURN = 0.0

P2 = tuple[float, float]

MATERIALS: dict[str, tuple[str, float]] = {
    "stucco": ("#e6e1d3", 0.8),
    "cream": ("#e7d59c", 0.8),
    "brick": ("#7a4034", 0.9),
    "plinth": ("#2c5a48", 0.8),
    "panel": ("#1f4034", 0.7),
    "glass": ("#3d474f", 0.25),
    "sash": ("#f1eee6", 0.6),
    "roof": ("#8b8f91", 0.8),
    "deck": ("#a39d92", 0.9),
    "copper": ("#5b3529", 0.5),
}

#: How far the cornice reaches past the frieze, and a pavilion past the wall beside it.
LIP, STEP = 0.48, 0.3
#: The top of the plinth; the first band, its frieze and its string; the second; the third.
PLINTH = 2.82
FIRST, SECOND, THIRD = (6.82, 7.28, 7.76), (13.14, 13.58, 14.14), (17.04, 17.6, 18.1)
#: The top of the parapet, the roof inside it and the terraces cut into that roof.
CAP, ROOF, DECK = 19.45, 19.38, 18.82


class Run(NamedTuple):
    """A stretch of wall on the line of its frieze, and whether it is a pavilion."""

    name: str
    a: P2
    b: P2
    forward: bool


def _unit(a: P2, b: P2) -> P2:
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    return ((b[0] - a[0]) / d, (b[1] - a[1]) / d)


def _at(p: P2, d: P2, along: float, inward: float) -> P2:
    return (p[0] + d[0] * along - d[1] * inward, p[1] + d[1] * along + d[0] * inward)


def _cross(p: P2, d: P2, q: P2, e: P2) -> P2:
    """Where two lines meet, each given by a point and a direction."""
    k = ((q[0] - p[0]) * e[1] - (q[1] - p[1]) * e[0]) / (d[0] * e[1] - d[1] * e[0])
    return (p[0] + k * d[0], p[1] + k * d[1])


def _offset(plan: Sequence[P2], out: float) -> list[P2]:
    """A closed outline, anticlockwise, moved outwards with sharp corners."""
    n = len(plan)
    res = []
    for k in range(n):
        d, e = _unit(plan[k - 1], plan[k]), _unit(plan[k], plan[(k + 1) % n])
        f = out / (1 + d[0] * e[0] + d[1] * e[1])
        res.append((plan[k][0] + f * (d[1] + e[1]), plan[k][1] - f * (d[0] + e[0])))
    return res


# -- the plan ---------------------------------------------------------------------------------

#: The corners of the cornice on the west side's pavilions, from north to south.
WEST: dict[str, tuple[P2, P2]] = {
    "f": ((-4.96, 43.75), (-5.54, 40.47)),
    "e": ((-6.77, 34.53), (-7.12, 31.0)),
    "d": ((-9.33, 14.71), (-9.3, 11.46)),
    "m": ((-9.58, 9.14), (-9.92, -2.51)),
    "c": ((-10.36, -4.82), (-10.25, -8.1)),
    "b": ((-9.67, -22.42), (-9.26, -25.72)),
}
#: The south front's line at its middle, the south-west corner and the middle of the turret.
SOUTH, CORNER, TURRET = ((-1.13, -33.73), (8.13, -32.22)), (-7.5, -34.0), (13.555, -30.634)
#: The east side's two lines, on the cornice of their pavilions.
EAST = (((13.98, -28.1), (10.7, -8.4)), ((12.04, -3.16), (5.85, 34.6)))
#: The narrow northern part's east side, on the frieze of its pier, and the round end.
NORTH = ((2.42, 35.2), (1.46, 43.3))
ROUND, RADIUS = (-1.65, 43.5), 2.9


def _runs() -> list[Run]:
    """The walls above the ground floor, anticlockwise from the south-west corner."""
    res: list[Run] = []
    s = _unit(*SOUTH)
    line = _at(SOUTH[0], s, 0, LIP)

    def along(x: float) -> P2:
        """A point on the south front, ``x`` metres from the south-west corner's cornice."""
        return _at(line, s, x - 6.46, 0)

    res.append(Run("s1", along(0.42), along(3.78), True))
    res.append(Run("s2", along(6.94), along(15.42), True))
    e = _unit(*EAST[0])
    first = _at(EAST[0][0], e, 0, LIP)
    res.append(Run("e1", _at(first, e, 9.72, 0), _at(first, e, 12.42, 0), True))
    g = _unit(*EAST[1])
    second = _at(EAST[1][0], g, LIP, LIP)
    for name, lo, hi in (("e2", 0.0, 2.6), ("e3", 18.3, 20.9), ("e4", 34.9, 37.4)):
        res.append(Run(name, _at(second, g, lo, 0), _at(second, g, hi, 0), True))
    h = _unit(*NORTH)
    res.append(Run("n1", NORTH[0], _at(NORTH[0], h, 3.9, 0), True))
    res.append(Run("n2", _at(NORTH[1], h, -0.2, STEP), _at(NORTH[1], h, 0.0, STEP), False))
    for name, (a, b) in WEST.items():
        d = _unit(a, b)
        res.append(Run(name, _at(a, d, LIP, LIP), _at(b, d, -LIP, LIP), True))
    d = _unit((-8.4, -31.13), (-7.95, -34.3))
    res.append(Run("a", _at((-8.4, -31.13), d, LIP, LIP), CORNER, True))
    return res


def _plans() -> tuple[list[P2], list[P2], list[P2], list[Run]]:
    """The frieze's outline above the ground floor and round it, the outline of the walls
    behind the pavilions, and all the runs."""
    runs = {r.name: r for r in _runs()}

    def back(r: Run) -> tuple[P2, P2]:
        if not r.forward:
            return r.a, r.b
        d = _unit(r.a, r.b)
        return _at(r.a, d, 0, STEP), _at(r.b, d, 0, STEP)

    s1, s2 = runs["s1"], runs["s2"]
    e = _unit(*EAST[0])
    turn = _cross(back(s2)[0], _unit(s2.a, s2.b), back(runs["e1"])[0], e)
    notch = _cross(back(runs["e1"])[0], e, runs["e2"].a, _unit(*SOUTH))
    upper: list[P2] = [CORNER, s1.b, back(s1)[1], back(s2)[0], s2.a, s2.b, back(s2)[1], turn]
    ground: list[P2] = [CORNER, _cross(s2.a, _unit(s2.a, s2.b), back(runs["e1"])[0], e)]
    side: list[P2] = [back(runs["e1"])[0], runs["e1"].a, runs["e1"].b, back(runs["e1"])[1], notch]
    side += [runs["e2"].a, runs["e2"].b, back(runs["e2"])[1]]
    side += [back(runs["e3"])[0], runs["e3"].a, runs["e3"].b, back(runs["e3"])[1]]
    side += [back(runs["e4"])[0], runs["e4"].a, runs["e4"].b]
    n1 = runs["n1"]
    side += [_cross(runs["e4"].b, _unit(*SOUTH), n1.a, _unit(*NORTH)), n1.b, back(n1)[1]]
    arc = [(ROUND[0] + RADIUS * math.cos(t), ROUND[1] + RADIUS * math.sin(t)) for t in (math.radians(6 + 15 * k) for k in range(12))]  # noqa: E501  # fmt: skip
    west: list[P2] = []
    for name in WEST:
        a, b = back(runs[name])
        west += [runs[name].a, runs[name].b, b] if name == "f" else [a, runs[name].a, runs[name].b, b]  # noqa: E501  # fmt: skip
    west += [back(runs["a"])[0], runs["a"].a]
    square: list[P2] = [runs["n2"].b, (1.0, 44.6), (0.4, 46.05), (-3.65, 46.05), (-4.3, 44.6)]
    walls = list(runs.values())
    gaps = ["s1 s2", "e2 e3", "e3 e4", "f e", "e d", "d m", "m c", "c b", "b a"]
    for one, two in (word.split() for word in gaps):
        walls.append(Run(one + two, back(runs[one])[1], back(runs[two])[0], False))
    walls.append(Run("s2t", back(s2)[1], turn, False))
    walls.append(Run("te1", turn, back(runs["e1"])[0], False))
    walls.append(Run("e1n", back(runs["e1"])[1], notch, False))
    walls.append(Run("notch", notch, runs["e2"].a, False))
    south = (back(s1)[0], _unit(s1.a, s1.b))
    end = runs["e4"]
    core = [_cross(*south, back(runs["a"])[1], _unit(runs["a"].a, runs["a"].b)), turn, notch]
    core.append(_cross(notch, _unit(*SOUTH), back(runs["e2"])[0], g := _unit(*EAST[1])))
    core.append(_cross(back(end)[0], g, end.b, _unit(*SOUTH)))
    core.append(_cross(end.b, _unit(*SOUTH), back(n1)[0], _unit(*NORTH)))
    core += [back(n1)[1], *arc]
    for name in (*WEST, "a"):
        core += [p for p in back(runs[name]) if name != "a" or p != back(runs[name])[1]]
    return upper + side + arc + west, ground + side + square + west, core, walls


# -- solids round the plan --------------------------------------------------------------------


def _belt(m: Model, material: str, plan: Sequence[P2], section: Sequence[P2]) -> None:
    """A moulding all the way round. ``section`` is closed, as (out, height), anticlockwise."""
    n, rows = len(plan), len(section)
    v = [(x, y, z) for out, z in section for x, y in _offset(plan, out)]
    tris = []
    for r in range(rows):
        for k in range(n):
            a, b = r * n + k, r * n + (k + 1) % n
            c, d = (r + 1) % rows * n + (k + 1) % n, (r + 1) % rows * n + k
            tris += [(a, b, c), (a, c, d)]
    m.add(material, v, tris)


def _ears(plan: Sequence[P2]) -> list[tuple[int, int, int]]:
    """Cuts an outline, anticlockwise, into triangles."""

    def area(i: int, j: int, k: int) -> float:
        (ax, ay), (bx, by), (cx, cy) = plan[i], plan[j], plan[k]
        return (bx - ax) * (cy - ay) - (by - ay) * (cx - ax)

    left, tris = list(range(len(plan))), []
    while len(left) > 3:
        best, where = 0.0, -1
        for n in range(len(left)):
            i, j, k = left[n - 1], left[n], left[(n + 1) % len(left)]
            others = [q for q in left if q not in (i, j, k)]
            if any(area(i, j, q) >= 0 and area(j, k, q) >= 0 and area(k, i, q) >= 0 for q in others):  # noqa: E501  # fmt: skip
                continue
            size = area(i, j, k)
            if size > best:
                best, where = size, n
        tris.append((left[where - 1], left[where], left[(where + 1) % len(left)]))
        del left[where]
    return [*tris, (left[0], left[1], left[2])]


def _block(m: Model, material: str, plan: Sequence[P2], z0: float, z1: float) -> None:
    n = len(plan)
    v = [(x, y, z) for z in (z0, z1) for x, y in plan]
    cut = _ears(plan)
    tris = [(i, k, j) for i, j, k in cut] + [(n + i, n + j, n + k) for i, j, k in cut]
    for k in range(n):
        j = (k + 1) % n
        tris += [(k, j, n + j), (k, n + j, n + k)]
    m.add(material, v, tris)


# -- windows and pilasters --------------------------------------------------------------------


class _Wall(Boarded):
    """One run. y = 0 is the frieze of the walls between pavilions; the brick is 0.08 behind."""

    def pane(self, x: float, half: float, z0: float, z1: float, out: float, bar: float | None = None) -> None:  # noqa: E501  # fmt: skip
        self.strip("glass", x - half, x + half, z0, z1, out)
        if bar is not None:
            self.strip("sash", x - half, x + half, bar - 0.04, bar + 0.04, out + 0.01)

    def tall(self, x: float, out: float = 0.0, half: float = 0.32, edge: float = 0.17) -> None:
        """Two windows with a green panel between them, in one frame up to the second band."""
        self.strip("stucco", x - half - edge, x + half + edge, 7.7, 13.0, out)
        self.pane(x, half, 7.95, 9.82, out + 0.01, 9.4)
        self.strip("panel", x - half, x + half, 10.13, 10.58, out + 0.01)
        self.pane(x, half, 10.95, 12.62, out + 0.01, 11.35)

    def gabled(self, x: float) -> None:
        """A long window under a small gable."""
        self.strip("stucco", x - 0.7, x + 0.7, 8.25, 12.36, 0.0)
        self.pane(x, 0.47, 8.78, 11.74, 0.01, 10.0)
        self.strip("panel", x - 0.47, x + 0.47, 11.8, 12.16, 0.01)
        self.on("stucco", [(-0.95, 12.3), (0.95, 12.3), (0.95, 12.42), (0.0, 12.93), (-0.95, 12.42)], x, 0.26, 0.4)  # noqa: E501  # fmt: skip
        self.strip("stucco", x - 0.82, x + 0.82, 8.12, 8.28, 0.1)

    def upper(self, x: float, hood: bool = True) -> None:
        """A window of the top storey."""
        self.strip("stucco", x - 0.64, x + 0.64, 14.1, 16.32, 0.0)
        self.pane(x, 0.42, 14.42, 15.88, 0.01, 14.95)
        if hood:
            self.box("stucco", x - 0.92, x + 0.92, -0.24, 0.12, 16.3, 16.56)

    def arch(self, x: float, half: float, sill: float, spring: float, surround: float, out: float = 0.0) -> None:  # noqa: E501  # fmt: skip
        """An arched opening of the ground floor, in a surround of blocks if it has one."""
        if surround:
            self.strip("stucco", x - surround, x + surround, PLINTH, spring, out)
            self.flat("stucco", arched(surround, spring - 0.1, spring, 4), x, out)
        self.flat("glass", arched(half, sill, spring, 4), x, out + 0.01)
        self.strip("sash", x - half, x + half, spring - 0.16, spring - 0.04, out + 0.02)

    def pilaster(self, x: float, half: float = 0.31, face: float = STEP) -> None:
        """A pilaster over two storeys and the one above it, in front of the wall."""
        a, b = x - half, x + half
        self.box("stucco", a - 0.07, b + 0.07, -face - 0.06, 0.1, 7.7, 8.44)
        self.box("panel", a, b, -face - 0.01, 0.1, 8.44, 9.62)
        self.strip("stucco", x - 0.12, x + 0.12, 8.85, 9.2, face + 0.05)
        self.box("stucco", a, b, -face, 0.1, 9.62, 12.36)
        self.m.prism("stucco", [(0.1, 12.36), (-face, 12.36), (-face - 0.12, 13.0), (0.1, 13.0)], "x", a - 0.08, b + 0.08)  # noqa: E501  # fmt: skip
        self.box("stucco", a - 0.06, b + 0.06, -face - 0.05, 0.1, 14.1, 14.62)
        self.box("stucco", a, b, -face, 0.1, 14.62, 16.12)
        self.m.prism("stucco", [(0.1, 16.12), (-face, 16.12), (-face - 0.13, 16.5), (-face - 0.13, 16.64), (0.1, 16.64)], "x", a - 0.1, b + 0.1)  # noqa: E501  # fmt: skip

    def slim(self, x: float, brick: bool) -> None:
        """The narrow windows between two pilasters."""
        for z0, z1 in ((8.1, 9.0), (11.55, 12.7)) if brick else ((7.95, 9.82), (10.95, 12.62)):
            self.pane(x, 0.25, z0, z1, 0.02)
        if brick:
            self.strip("brick", x - 0.25, x + 0.25, 9.1, 9.9, 0.02)
            self.pane(x, 0.25, 10.0, 11.0, 0.02)
        else:
            self.strip("panel", x - 0.25, x + 0.25, 10.13, 10.58, 0.02)
        self.pane(x, 0.25, 14.42, 15.7, 0.02, 14.95)
        self.strip("brick", x - 0.25, x + 0.25, 15.98, 16.2, 0.02)

    def pier(self, x0: float, x1: float, floors: bool = True) -> None:
        """A pier of blocks, forward of the walls beside it, with narrow windows."""
        self.box("stucco", x0, x1, -STEP + 0.04, 0.3, 7.7, 16.7)
        x = (x0 + x1) / 2
        if floors:
            for z0, z1 in ((8.4, 9.6), (11.2, 12.2), (14.4, 15.6)):
                self.pane(x, 0.2, z0, z1, STEP - 0.03)


def _spread(length: float, n: int, step: float) -> list[float]:
    """``n`` places, ``step`` apart, about the middle of a wall."""
    return [length / 2 + (k - (n - 1) / 2) * step for k in range(n)]


def _face(r: Run) -> _Wall:
    """Everything on one run of the wall, above the plinth."""
    f = _Wall(r.name)
    length = math.hypot(r.b[0] - r.a[0], r.b[1] - r.a[1])
    out = STEP if r.forward else 0.0
    if r.name != "n2":
        for z0, z1 in (FIRST[:2], SECOND[:2], THIRD[:2])[1 if r.name[0] == "s" else 0 :]:
            f.strip("cream", 0.0, length, z0, z1, out + 0.01)
    white = r.name in "abcdefm" or r.name in ("ba", "s1", "s2", "s1s2", "s2t")
    if white and not r.name.startswith("s"):
        f.box("stucco", 0.0, length, -out, 0.3, PLINTH, 6.85)
    if r.name == "te1":
        f.box("stucco", -0.31, length, 0.0, 0.3, PLINTH, 6.85)
    if r.name in "abcdef" or r.name == "s1":
        f.strip("stucco", 0.0, length, 7.7, 16.7, 0.0)
        mid = length / 2 + (0.1 if r.name == "a" else 0.0)
        for s in (-0.8, 0.8) if r.name != "s1" else (-1.27, 1.27):
            f.pilaster(mid + s)
        if r.name == "s1":
            f.tall(mid)
            f.upper(mid, hood=False)
        else:
            f.slim(mid, brick=r.name not in "af")
        if r.name == "a":
            f.arch(mid, 0.33, 3.55, 5.6, 0.0, STEP)
    elif r.name == "m":
        f.box("brick", 0.0, length, -STEP + 0.05, 0.3, 7.7, 16.7)
        w = _Wall("middle")
        for x in _spread(length, 3, 3.07):
            w.gabled(x)
            w.upper(x)
        for x in (0.35, length - 0.35):
            for k in range(16):
                z = 7.8 + 0.56 * k
                if not 12.7 < z < 14.1:
                    reach = 0.35 if k % 2 else 0.2
                    lo, hi = (0.0, x + reach) if x < 1 else (x - reach, length)
                    w.strip("stucco", lo, hi, z, z + 0.5, 0.0)
        for x in (length / 2 - 3.07, length / 2 + 3.07):
            w.arch(x, 0.47, 3.76, 5.6, 0.0, 0.01)
        door = [(1.19 * math.cos(t), 5.55 + 0.88 * math.sin(t)) for t in (math.pi * k / 8 for k in range(9))]  # noqa: E501  # fmt: skip
        w.flat("deck", [(-1.19, 2.05), (1.19, 2.05), *door], length / 2, 0.01)
        w.strip("stucco", length / 2 - 1.19, length / 2 + 1.19, 4.5, 4.62, 0.02)
        f.put(w, 0.0, (0.0, -STEP))
    elif r.name in ("cb", "ed", "dm", "mc"):
        n = 5 if r.name in ("cb", "ed") else 1
        for k, x in enumerate(_spread(length, n, 3.02 if r.name == "cb" else 3.43)):
            x += 0.14 if r.name == "ed" else 0.0
            f.gabled(x)
            f.upper(x)
            wide = n == 5 and k == 2
            f.arch(x, 1.0 if wide else 0.38, 3.75, 5.45 if wide else 5.65, 1.45 if wide else 0.72)
    elif r.name in ("ba", "fe"):
        n, step = (3, 2.17) if r.name == "ba" else (4, 1.75)
        for x in _spread(length, n, step):
            f.tall(x)
            f.upper(x)
            f.arch(x, 0.36, 3.55, 5.6, 0.0 if r.name == "ba" else 0.66, 0.01)
    elif r.name == "s1s2":
        for x in (length / 2 - 0.76, length / 2 + 0.76):
            f.tall(x)
            f.upper(x, hood=False)
    elif r.name == "s2":
        f.strip("stucco", 0.0, 2.8, 7.7, 16.7, 0.0)
        f.strip("stucco", length - 2.8, length, 7.7, 16.7, 0.0)
        f.strip("brick", 2.8, length - 2.8, 7.7, 16.7, -0.02)
        mid = length / 2
        for s in (-3.92, -1.83, 1.83, 3.92):
            f.pilaster(mid + s)
        for s in (-2.85, -0.77, 0.77, 2.85):
            f.tall(mid + s, 0.02)
            f.upper(mid + s, hood=False)
    elif r.name == "s2t":
        for x in (0.95, 2.5):
            f.tall(x)
            f.upper(x, hood=False)
        f.pilaster(3.75, 0.27, 0.2)
    elif r.name == "te1":
        for x in (length - 9.3, length - 6.85, length - 4.3, length - 1.75):
            f.tall(x)
            f.upper(x)
            f.arch(x, 0.36, 3.55, 5.6, 0.0, 0.01)
    elif r.name in ("e1n", "e2e3", "e3e4"):
        n, step = {"e1n": (4, 3.05), "e2e3": (5, 3.28), "e3e4": (4, 3.27)}[r.name]
        for x in _spread(length, n, step):
            f.tall(x)
            f.upper(x)
            f.arch(x, 0.36, 3.75, 5.6, 0.7)
    elif r.name == "n1":
        f.pier(0.0, length)
    elif r.forward:
        f.pier(0.0, length)
        f.box("stucco", 0.0, length, -STEP, 0.3, PLINTH, 6.85)
    elif r.name == "notch":
        f.strip("stucco", 0.0, length, PLINTH, 16.7, 0.0)
        f.pane(length / 2 + 0.2, 0.3, 14.45, 15.7, 0.01)
    return f


def _south_ground(f: _Wall) -> None:
    """The openings of the south front's ground floor, on the line of the middle's frieze."""
    f.strip("cream", 0.42, 20.6, *FIRST[:2], 0.01)
    for x in (2.2, 8.15, 14.05):
        f.pane(x, 0.32, 4.6, 6.15, 0.01)
        f.pane(x, 0.32, 3.42, 4.42, 0.01)
    for x in (5.3, 16.95):
        f.flat("glass", arched(1.42, 3.45, 4.7, 8), x, 0.01)
        for u in (-0.55, 0.55):
            f.strip("sash", x + u - 0.07, x + u + 0.07, 3.45, 5.9, 0.02)
        f.strip("sash", x - 1.42, x + 1.42, 4.55, 4.67, 0.02)
    f.pane(19.8, 0.36, 3.42, 4.52, 0.01)
    f.strip("panel", 9.6, 12.6, 2.5, 4.75, 0.01)
    for k in range(4):
        f.strip("sash", 9.66 + 0.92 * k, 9.78 + 0.92 * k, 2.5, 4.75, 0.02)
    # the round awning over the door
    v = [(11.1, 0.1, 4.75), (11.1, 0.1, 6.5)]
    n = 8
    for r, z in ((1.95, 4.75), (1.62, 5.75), (0.9, 6.33)):
        v += [(11.1 + r * math.cos(math.pi * (1 + k / n)), 0.1 + 0.85 * r * math.sin(math.pi * (1 + k / n)), z) for k in range(n + 1)]  # noqa: E501  # fmt: skip
    rows = [[2 + i * (n + 1) + k for k in range(n + 1)] for i in range(3)]
    tris = [(0, b, a) for a, b in pairwise(rows[0])] + [(a, b, 1) for a, b in pairwise(rows[2])]
    for low, high in pairwise(rows):
        for (a, b), (c, d) in zip(pairwise(low), pairwise(high), strict=True):
            tris += [(a, b, d), (a, d, c)]
    ring = [0, rows[0][0], rows[1][0], rows[2][0], 1, rows[2][-1], rows[1][-1], rows[0][-1]]
    tris += [(ring[0], ring[k], ring[k + 1]) for k in range(1, 7)]
    f.m.add("panel", v, tris)


def _turret(w: Boarded) -> None:
    """The eight-sided oriel at the south-east corner, its foot and its dome."""
    r = 1.88
    t = Boarded("turret")
    ring = Model("bands")
    for z0, z1 in ((7.0, 17.7),):
        ring.turned("stucco", [(r - 0.04, z0), (r - 0.04, z1)], 8)
    ring.turned("stucco", [(0.0, 4.75), (0.25, 5.0), (0.55, 5.35), (1.1, 5.75), (1.25, 6.1), (1.8, 6.6), (2.0, 6.7), (2.0, 6.85), (r, 6.9), (r, 7.28), (2.15, 7.5), (2.2, 7.78), (r - 0.1, 7.85)], 8)  # noqa: E501  # fmt: skip
    ring.turned("stucco", [(r - 0.2, 12.95), (1.98, 12.95), (1.98, 13.14), (r, 13.16), (r, 13.58), (2.2, 13.8), (2.24, 14.14), (r - 0.1, 14.22)], 8)  # noqa: E501  # fmt: skip
    ring.turned("stucco", [(r - 0.2, 16.62), (1.98, 16.62), (1.98, 17.0), (r, 17.04), (r, 17.6), (2.05, 17.68), (2.25, 17.9), (2.4, 18.0), (2.4, 18.12), (1.84, 18.22), (1.84, 19.1), (1.95, 19.25), (1.95, 19.5), (1.6, 19.55)], 8)  # noqa: E501  # fmt: skip
    ring.turned("copper", [(1.42, 19.5), (1.42, 19.75), (1.34, 20.2), (1.13, 20.75), (0.8, 21.18), (0.4, 21.43), (0.1, 21.53), (0.03, 21.55), (0.02, 23.1), (0.0, 23.1)], 12)  # noqa: E501  # fmt: skip
    t.put_model(ring, 76.25, (0, 0))
    face = r * math.cos(math.pi / 8)
    f = _Wall("side")
    for z0, z1 in (FIRST[:2], SECOND[:2], THIRD[:2]):
        f.strip("cream", -0.68, 0.68, z0, z1, 0.02)
    f.pane(0.0, 0.42, 8.0, 9.85, 0.0, 8.7)
    f.strip("panel", -0.42, 0.42, 10.1, 10.6, 0.0)
    f.strip("stucco", -0.3, 0.3, 10.24, 10.42, 0.02)
    f.pane(0.0, 0.42, 10.95, 12.5, 0.0, 11.4)
    f.pane(0.0, 0.42, 14.4, 15.75, 0.0, 14.95)
    f.flat("panel", arched(0.42, 15.88, 15.92, 5), 0.0, 0.0)
    for k in range(5):
        a = 8.75 + 45 * (k - 3)
        g = math.radians(a + 45)
        t.put(f, a + 135, (face * math.cos(g), face * math.sin(g)))
    w.put(t, 0.0, TURRET)


def _round_end(w: Boarded) -> None:
    """Pilasters, windows and bands on the round north end."""
    for k in range(3):
        a = 96.5 + 39 * (k - 1)
        f = _Wall("bow")
        for lo in (-0.52, 0.52):
            f.strip("stucco", lo - 0.12, lo + 0.12, 7.9, 12.95, 0.1)
        f.pane(0.0, 0.36, 8.55, 12.6, 0.07, 9.55)
        for z in (10.35, 11.1, 11.9):
            f.strip("sash", -0.36, 0.36, z - 0.04, z + 0.04, 0.08)
        f.pane(0.0, 0.32, 14.42, 15.6, 0.07, 14.85)
        f.strip("brick", -0.36, 0.36, 16.05, 16.25, 0.07)
        w.put(f, a + 90, _on_round(a))
    for k in range(4):
        a = 96.5 + 39 * (k - 1.5)
        f = _Wall("bow")
        f.pilaster(0.0, 0.29, 0.24)
        w.put(f, a + 90, _on_round(a))


def _on_round(a: float) -> P2:
    r = RADIUS - 0.08
    return (ROUND[0] + r * math.cos(math.radians(a)), ROUND[1] + r * math.sin(math.radians(a)))


# -- the roof ---------------------------------------------------------------------------------

#: The ridge, from south to north.
RIDGE: list[P2] = [(2.2, -30.5), (2.2, -24.0), (0.5, -4.5), (0.9, 4.0), (-1.7, 28.5), (-1.7, 33.5)]
#: The terraces on each side: from, to, and how far they reach in from the parapet's line.
WEST_CUTS = (
    (-33.0, -27.0, -1.0), (-21.5, -19.0, -4.4), (-15.6, -12.0, -5.0), (-4.5, -1.8, -3.0),
    (4.0, 7.0, -4.0), (15.0, 20.3, -4.7),
)  # fmt: skip
EAST_CUTS = (
    (-30.0, -21.0, 7.6), (-13.5, -6.0, 6.9), (1.0, 4.0, 6.0), (8.3, 12.8, 5.7),
    (17.4, 21.4, 4.0), (25.5, 29.0, 3.2),
)  # fmt: skip
#: Boxes on the roof: from west to east, from south to north, and the top.
BOXES = (
    (-5.0, -3.0, -15.7, -12.7, 21.13), (-5.0, -3.0, 13.0, 15.7, 21.8),
    (-4.3, -3.0, -21.7, -19.5, 21.16),
    (-4.3, -2.6, -0.5, 2.9, 21.8), (-3.9, -2.2, 4.3, 6.5, 21.14), (-2.4, -1.3, -30.5, -27.5, 21.15),
    (-2.1, -0.5, 34.3, 36.9, 21.15), (0.2, 2.7, -29.3, -25.5, 21.06),
    (2.2, 3.7, -22.4, -19.6, 21.7),
    (3.7, 5.8, -21.4, -19.6, 21.7), (2.1, 3.5, 26.6, 28.6, 21.15), (2.7, 4.2, 19.0, 21.4, 21.15),
    (4.1, 5.7, 10.2, 12.6, 21.15), (4.4, 5.9, 1.8, 4.1, 21.15), (5.0, 7.0, -12.5, -8.3, 21.15),
)  # fmt: skip


def _along(path: Sequence[P2], y: float) -> float:
    """The x of a line that runs north, at ``y``."""
    for (xa, ya), (xb, yb) in pairwise(path):
        if y <= yb:
            return xa + (xb - xa) * (y - ya) / (yb - ya)
    return path[-1][0]


def _roof(w: Boarded, upper: list[P2], runs: dict[str, Run]) -> None:
    sides = (
        [_at(runs[n].a, _unit(runs[n].a, runs[n].b), 0, STEP + 0.35) for n in "abcmde"],
        [runs[n].a for n in ("te1", "e1n")] + [runs[n].b for n in ("e2", "e3", "e4")],
    )
    west = [(-7.0, -33.0), *sorted(sides[0], key=lambda p: p[1])]
    e1, e2 = runs["te1"], runs["e2e3"]
    d, g, s = _unit(e1.a, e1.b), _unit(e2.a, e2.b), _unit(*SOUTH)
    notch = runs["notch"].a
    east = [_at(e1.a, d, 0, 0.35), (notch[0] - 0.5, notch[1] + 0.5), (runs["e2"].a[0] - 0.7, notch[1] + 0.55), _at(e2.a, g, 0, 0.35), _at(e2.b, g, 16.0, 0.35)]  # noqa: E501  # fmt: skip
    start = -30.0
    for path, cuts, side in ((west, WEST_CUTS, -1), (east, EAST_CUTS, 1)):
        marks = {start, 34.6, *(c for cut in cuts for c in cut[:2])}
        marks |= {p[1] for p in (*RIDGE, *path)}
        ys = sorted(y for y in marks if start <= y <= 34.6)
        for a, b in pairwise(ys):
            if b - a < 0.1:
                continue
            x = next((cut[2] for cut in cuts if cut[0] <= (a + b) / 2 <= cut[1]), None)
            lo, hi = a + 0.001, b - 0.001
            ridge = [(_along(RIDGE, lo), a), (_along(RIDGE, hi), b)]
            edge = [(x, a), (x, b)] if x is not None else [(_along(path, lo), a), (_along(path, hi), b)]  # noqa: E501  # fmt: skip
            quad = [ridge[0], edge[0], edge[1], ridge[1]] if side > 0 else [edge[0], ridge[0], ridge[1], edge[1]]  # noqa: E501  # fmt: skip
            w.upright("roof", quad, DECK - 0.1, ROOF)
    line = _at(SOUTH[0], s, 0, LIP + STEP + 0.35)
    front = [_cross(line, s, (x, 0.0), (0.0, 1.0)) for x in (-1.0, 11.0)]
    w.upright("roof", [*front, (11.0, start), (-1.0, start)], DECK - 0.1, ROOF)
    v = [(x + u, y, z) for x, y in RIDGE for u, z in ((-1.9, ROOF - 0.05), (1.9, ROOF - 0.05), (0.0, 20.5))]  # noqa: E501  # fmt: skip
    n = len(RIDGE)
    tris = [(0, 1, 2), (3 * n - 3, 3 * n - 1, 3 * n - 2)]
    for k in range(n - 1):
        for i in range(3):
            j = (i + 1) % 3
            tris += [(3 * k + i, 3 * k + 3 + i, 3 * k + 3 + j), (3 * k + i, 3 * k + 3 + j, 3 * k + j)]  # noqa: E501  # fmt: skip
    w.m.add("roof", v, tris)
    for x0, x1, y0, y1, z in BOXES:
        w.box("roof", x0, x1, y0, y1, DECK - 0.1, z)
    dome = Model("north dome")
    dome.turned("copper", [(1.75, 18.7), (1.75, 20.2), (1.68, 20.7), (1.48, 21.25), (1.1, 21.72), (0.6, 22.05), (0.1, 22.12), (0.03, 22.2), (0.02, 23.6), (0.0, 23.6)], 16)  # noqa: E501  # fmt: skip
    w.put_model(dome, 0.0, (-1.65, 43.6))


def build() -> Model:
    """The building: x east and y north in metres, z in metres above the anchor."""
    w = Boarded("wharf_office_wellington")
    upper, ground, core, runs = _plans()
    body = _offset(upper, -STEP - 0.02)
    lower = _offset(ground, -0.08)
    _block(w.m, "brick", _offset(core, -0.08), 7.72, 17.3)
    _block(w.m, "deck", body, 17.2, DECK)
    _block(w.m, "brick", lower, 1.0, 7.3)
    _belt(w.m, "plinth", ground, [(-0.3, 1.0), (0.06, 1.0), (0.06, PLINTH), (-0.3, PLINTH)])
    _belt(w.m, "stucco", ground, [(-0.4, 6.8), (0.0, 6.8), (0.0, 7.26), (0.3, 7.6), (0.32, FIRST[2]), (-0.4, 7.84)])  # noqa: E501  # fmt: skip
    _belt(w.m, "stucco", upper, [(-0.4, 12.95), (0.07, 12.95), (0.0, 13.14), (0.0, 13.56), (0.26, 13.74), (0.3, SECOND[2]), (-0.4, 14.18)])  # noqa: E501  # fmt: skip
    _belt(w.m, "stucco", upper, [(-0.42, 16.62), (0.08, 16.62), (0.0, 17.04), (0.0, 17.58), (0.3, 17.86), (LIP, 17.98), (LIP, THIRD[2]), (-0.07, 18.2), (-0.07, 19.15), (0.02, 19.2), (0.02, CAP), (-0.42, CAP)])  # noqa: E501  # fmt: skip
    named = {r.name: r for r in runs}
    for r in runs:
        d = _unit(r.a, r.b)
        start = _at(r.a, d, 0, STEP if r.forward else 0.0)
        w.put(_face(r), math.degrees(math.atan2(d[1], d[0])), start)
    s = _unit(*SOUTH)
    f = _Wall("south")
    f.box("stucco", 0.4, 21.5, 0.0, 0.5, PLINTH - 0.1, 6.85)
    _south_ground(f)
    w.put(f, math.degrees(math.atan2(s[1], s[0])), _at(_at(SOUTH[0], s, 0, LIP), s, -6.46, 0))
    end = _Wall("north")
    end.box("stucco", 0.0, 4.05, 0.0, 0.4, PLINTH, 6.85)
    end.flat("glass", [(-1.3, 2.9), (1.3, 2.9), (1.3, 5.95), (0.65, 6.15), (-0.65, 6.15), (-1.3, 5.95)], 2.02, 0.01)  # noqa: E501  # fmt: skip
    end.strip("cream", 0.0, 4.05, *FIRST[:2], 0.01)
    w.put(end, 180.0, (0.4, 46.05))
    ledge = [(1.0, 43.3), (0.95, 44.6), (0.35, 45.95), (-3.6, 45.95), (-4.2, 44.6), (-4.4, 43.3)]
    w.upright("stucco", ledge, 7.2, 7.8)
    for a, b in (((-3.65, 46.05), (-4.3, 44.6)), ((-4.3, 44.6), named["f"].a)):
        d = _unit(a, b)
        side = _Wall("curve")
        width = math.hypot(b[0] - a[0], b[1] - a[1])
        side.box("stucco", 0.0, width, 0.0, 0.3, PLINTH, 6.85)
        side.strip("cream", 0.0, width, *FIRST[:2], 0.01)
        w.put(side, math.degrees(math.atan2(d[1], d[0])), a)
    _belt(w.m, "stucco", _offset(_bow(), -0.06), [(-0.4, 7.7), (0.0, 7.7), (0.0, 13.0), (-0.4, 13.0)])  # noqa: E501  # fmt: skip
    _belt(w.m, "stucco", _offset(_bow(), -0.06), [(-0.4, 14.1), (0.0, 14.1), (0.0, 16.7), (-0.4, 16.7)])  # noqa: E501  # fmt: skip
    for z0, z1 in (SECOND[:2], THIRD[:2]):
        _belt(w.m, "cream", _bow(), [(-0.3, z0), (0.01, z0), (0.01, z1), (-0.3, z1)])
    _round_end(w)
    _turret(w)
    _roof(w, upper, named)
    res = w.m.placed(TURN, (0, 0), DATUM)
    res.name = "wharf_office_wellington"
    return res


def _bow() -> list[P2]:
    """The round end's plan as a closed half circle."""
    arc = [(ROUND[0] + RADIUS * math.cos(t), ROUND[1] + RADIUS * math.sin(t)) for t in (math.radians(6 + 15 * k) for k in range(12))]  # noqa: E501  # fmt: skip
    return [*arc, (-4.4, 42.6), (1.2, 42.6)]


__all__ = ["DATUM", "MATERIALS", "TURN", "build"]
