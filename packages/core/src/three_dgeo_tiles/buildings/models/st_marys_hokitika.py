# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Mary's Church, Hokitika (1914), with its portico and domed tower (1920 to 1921).

Sizes: the heights, the roofs and the tower's plan come from LiDAR of the West Coast, and the
walls, openings and mouldings from five photographs of 2012 and 2020, whose cameras were worked
out together with it. In this file, heights count from 2 m. The plan's x axis runs to the right
as seen from the street, with 0 on the middle line, and y goes from the front to the back
(ADR 0156)."""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence

from three_dgeo_tiles.buildings.models.church import disc
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, rect, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#c9cacb", 0.85),
    "trim": ("#d6d7d7", 0.8),
    "joint": ("#85878a", 0.9),
    "dome": ("#dcdddd", 0.7),
    "slate": ("#4c4f58", 0.7),
    "deck": ("#8b8d8e", 0.9),
    "cream": ("#e9e2bd", 0.7),
    "green": ("#2f6a45", 0.6),
    "glass": ("#3c464b", 0.2),
}

DATUM = 2.0
TURN = 55.7
CENTRE = (-1.15, 0.0)
FOOT = -0.5  # the bottom of the model

TOWER, HALF = -15.15, 2.68  # the tower's middle and half its width
FRONT, SIDE, BACK = -18.24, 7.45, -11.7  # the walls of the front block
NAVE, RECESS, END = 6.84, 0.32, 18.54  # the nave's piers, the depth of its bays, its back wall
CORNICE, RAIL = 9.46, 10.68  # tops, on the front block
RIDGE, PITCH = 13.18, 0.545
#: The nave's piers: where each begins, from the front to the back.
PIERS = (-9.5, -6.42, -3.24, -0.07, 3.1, 6.23, 9.43, 12.26, 15.07)
PIER = 0.65


class _Part(Boarded):
    """A piece of a front in its own axes: x to the right as seen from outside."""

    def ribbon(self, material: str, outer: Section, inner: Section, out: float, back: float) -> None:  # noqa: E501  # fmt: skip
        """A bent bar between two lines on the wall, from ``back`` behind it to ``out`` in
        front. Both lines run from right to left, ``outer`` above ``inner``."""
        v: list[Point] = []
        for (a, b), (c, d) in zip(outer, inner, strict=True):
            v += [(a, -out, b), (a, back, b), (c, back, d), (c, -out, d)]
        tris: list[tuple[int, int, int]] = [(0, 2, 1), (0, 3, 2)]
        for k in range(len(outer) - 1):
            p, q = 4 * k, 4 * k + 4
            for i in range(4):
                j = (i + 1) % 4
                tris += [(p + i, q + j, q + i), (p + i, p + j, q + j)]
        e = 4 * (len(outer) - 1)
        tris += [(e, e + 1, e + 2), (e, e + 2, e + 3)]
        self.m.add(material, v, tris)

    def edging(self, material: str, outer: Section, inner: Section, out: float) -> None:
        """Like ``ribbon``, but with its edges running back to one line inside the wall."""
        v: list[Point] = []
        for (a, b), (c, d) in zip(outer, inner, strict=True):
            v += [(a, -out, b), ((a + c) / 2, 0.25, (b + d) / 2), (c, -out, d)]
        tris: list[tuple[int, int, int]] = [(0, 2, 1)]
        for k in range(len(outer) - 1):
            p, q = 3 * k, 3 * k + 3
            for i in range(3):
                j = (i + 1) % 3
                tris += [(p + i, q + j, q + i), (p + i, p + j, q + j)]
        e = 3 * (len(outer) - 1)
        self.m.add(material, v, [*tris, (e, e + 1, e + 2)])

    def turning(self, material: str, outline: Section, sides: int, at: tuple[float, float]) -> None:
        part = Model("turning")
        part.turned(material, outline, sides)
        self.put_model(part, 0, at)

    def arch_wall(self, x: float, half: float, x0: float, x1: float, spring: float, top: float, back: float, steps: int) -> None:  # noqa: E501  # fmt: skip
        """The wall over a round arch, from ``x0`` to ``x1`` and up to ``top``."""
        ring = arched(half, 0.0, spring, 2 * steps)[2:]
        for side, edge in ((ring[: steps + 1], x1 - x), (ring[steps:][::-1], x0 - x)):
            self.on("wall", [(edge, spring), *side, (0.0, top), (edge, top)], x, 0.0, back)


def _baluster(p: _Part, x: float, y: float, z0: float, z1: float) -> None:
    h = z1 - z0
    p.m.tapered("trim", (x, y), [(0.06, z0), (0.09, z0 + 0.35 * h), (0.045, z1)])


def _capital(p: _Part, x: float, half: float, out: float, top: float) -> None:
    """An Ionic capital in plain shapes: a slab on two scrolls."""
    p.box("trim", x - half - 0.1, x + half + 0.1, -out - 0.1, 0.2 - out, top - 0.09, top)
    p.box("trim", x - half, x + half, -out - 0.04, 0.2 - out, top - 0.42, top - 0.08)
    scroll = [(0.14 * math.cos(a), top - 0.24 + 0.14 * math.sin(a)) for a in (math.pi * k / 3 for k in range(6))]  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        p.on("trim", scroll, x + s * (half - 0.01), out + 0.08, 0.3)


def _pilaster(p: _Part, x: float, out: float, half: float = 0.32, deep: float = 0.3) -> None:
    p.box("wall", x - half, x + half, -out, deep, 2.4, 7.5)
    p.box("trim", x - half - 0.07, x + half + 0.07, -out - 0.07, deep, 2.15, 2.47)
    _capital(p, x, half, out, 7.84)


def _window(p: _Part, x: float, half: float, z0: float, z1: float, out: float) -> None:
    """A leaded window: two lights in the middle, one at each side."""
    p.flat("cream", rect(half, z0, z1), x, out, 0.7)
    p.flat("glass", rect(half - 0.07, z0 + 0.13, z1 - 0.07), x, out + 0.01, 0.7)
    for u, t in ((-0.29, 0.018), (0.0, 0.022), (0.29, 0.018)):
        p.strip("cream", x + u - t, x + u + t, z0 + 0.1, z1 - 0.05, out + 0.02, 0.7)
    p.strip("cream", x - 0.29, x + 0.29, z1 - 0.62, z1 - 0.56, out + 0.02, 0.7)
    for s in (-1, 1):
        p.strip("cream", *span(x + s * 0.29, x + s * (half - 0.05)), z1 - 0.95, z1 - 0.91, out + 0.02, 0.7)  # noqa: E501  # fmt: skip


def _window_bay(p: _Part, x: float, x0: float, x1: float) -> None:
    """A bay of the front block: two windows, one over the other, in one tall frame."""
    half = 0.535
    for a, b in ((x0, x - half), (x + half, x1)):
        p.box("wall", a, b, 0.0, 0.5, FOOT, 7.9)
    for z0, z1 in ((FOOT, 2.53), (4.44, 5.54), (7.44, 7.9)):
        p.box("wall", x - half, x + half, 0.0, 0.5, z0, z1)
    for z0, z1 in ((2.53, 4.44), (5.54, 7.44)):
        _window(p, x, half, z0, z1, -0.42)
    for s in (-1, 1):
        p.strip("trim", *span(x + s * (half + 0.03), x + s * 0.8), 2.45, 7.66, 0.05, 0.45)
    p.strip("trim", x - 0.56, x + 0.56, 7.47, 7.66, 0.05, 0.45)
    p.box("trim", x - 0.84, x + 0.84, -0.09, 0.2, 2.36, 2.5)
    for z in (4.8, 5.36):
        p.box("trim", x - 0.64, x + 0.64, -0.13, 0.2, z, z + 0.08)


def _rail(p: _Part, posts: Section, gaps: Sequence[tuple[float, float, int]]) -> None:
    """The balustrade over the cornice. Its line is the outer face of its posts."""
    for a, b in posts:
        p.box("wall", a, b, 0.0, 0.42, CORNICE - 0.1, 10.5)
        p.box("trim", a - 0.07, b + 0.07, -0.07, 0.46, CORNICE - 0.1, 9.82)
        p.box("trim", a - 0.1, b + 0.1, -0.1, 0.5, 10.48, RAIL + 0.03)
    for a, b, n in gaps:
        p.box("wall", a, b, 0.04, 0.38, CORNICE - 0.1, 9.84)
        p.box("trim", a, b, -0.02, 0.42, 10.47, RAIL)
        for k in range(n):
            _baluster(p, a + (k + 0.5) * (b - a) / n, 0.2, 9.82, 10.49)


def _block_side() -> _Part:
    """A side of the front block, from its middle: one bay between two pilasters."""
    p = _Part("side")
    _window_bay(p, 0.0, -2.9, 2.9)
    for s in (-1, 1):
        p.box("wall", *span(s * 2.85, s * 3.5), 0.0, 0.5, FOOT, 7.9)
        p.box("wall", *span(s * 2.08, s * 3.24), -0.4, 0.3, FOOT, 2.18)
        _pilaster(p, s * 2.53, 0.27)
    p.box("wall", -2.1, 2.1, -0.1, 0.3, FOOT, 1.13)
    _rail_side = [(-2.75, -2.12), (2.25, 2.88)]
    rail = _Part("rail")
    _rail(rail, _rail_side, [(-2.12, 2.25, 15)])
    p.put(rail, 0, (0.0, -0.17))
    return p


def _front() -> _Part:
    """The front of the block, either side of the portico. Its line is the wall."""
    p = _Part("front")
    for s in (-1, 1):
        x0, x1 = span(s * 3.0, s * SIDE)
        _window_bay(p, s * 4.445, x0, x1)
        p.box("wall", *span(s * 5.57, s * 7.69), -0.38, 0.3, FOOT, 2.2)
        p.box("wall", *span(s * 3.3, s * 5.6), -0.08, 0.3, FOOT, 1.13)
        for x in (6.08, 7.2):
            _pilaster(p, s * x, 0.26)
    rail = _Part("rail")
    posts: Section = []
    gaps: list[tuple[float, float, int]] = []
    for s in (-1, 1):
        posts += [span(s * a, s * b) for a, b in ((2.5, 3.12), (5.72, 6.35), (6.9, 7.6))]
        gaps += [(*span(s * 3.12, s * 5.72), 10), (*span(s * 6.35, s * 6.9), 2)]
    _rail(rail, posts, gaps)
    p.put(rail, 0, (0.0, 0.06))
    return p


def _portico() -> _Part:
    """The portico and the wall behind it, from the line of the beam over its columns."""
    p = _Part("portico")
    wall, door = 1.08, 1.72  # how far back the wall and the door stand
    half = 1.07
    for s in (-1, 1):
        p.box("wall", *span(s * 1.31, s * 3.32), -0.09, 1.0, FOOT, 2.2)
        p.box("wall", *span(s * 2.43, s * 3.25), 0.96, 1.5, FOOT, 7.9)
        p.box("wall", *span(s * half, s * 3.1), wall, 1.85, FOOT, 7.9)
        pier = _Part("pier")
        _pilaster(pier, s * 2.77, 0.0, 0.34, 0.66)
        p.put(pier, 0, (0.0, 0.05))
        x = s * 1.78
        p.m.tapered("wall", (x, 0.4), [(0.42, 2.18), (0.42, 2.34), (0.325, 2.5), (0.32, 4.2), (0.28, 7.5)], 12)  # noqa: E501  # fmt: skip
        top = _Part("top")
        _capital(top, 0.0, 0.32, 0.0, 7.84)
        p.put(top, 0, (x, 0.08))
        p.box("trim", x - 0.32, x + 0.32, 0.2, 0.72, 7.42, 7.84)
    # the door, and the arched window over it
    p.box("wall", -half, half, wall, 1.85, 4.08, 5.68)
    over = _Part("over")
    over.arch_wall(0.0, half, -3.1, 3.1, 6.38, 7.9, 0.77, 5)
    p.put(over, 0, (0.0, wall))
    for z in (4.82, 5.4):
        p.box("trim", -1.2, 1.2, wall - 0.1, 1.5, z, z + 0.09)
    frame = _Part("frame")
    outer = [(1.4, 1.3), *arched(1.4, 0.0, 6.38, 10)[2:], (-1.4, 1.3)]
    inner = [(1.12, 1.3), *arched(1.12, 0.0, 6.38, 10)[2:], (-1.12, 1.3)]
    frame.edging("trim", outer, inner, 0.07)
    p.put(frame, 0, (0.0, wall))
    back = _Part("door")
    back.flat("cream", rect(1.1, 1.2, 4.12), 0.0, 0.0)
    back.strip("joint", -0.012, 0.012, 1.25, 4.05, 0.01, 0.05)
    back.flat("cream", arched(1.1, 5.6, 6.38, 10), 0.0, 0.0)
    back.flat("glass", arched(0.99, 5.8, 6.36, 10), 0.0, 0.01)
    for u, z in ((-0.72, 7.0), (-0.47, 7.2), (-0.23, 7.3), (0.23, 7.3), (0.47, 7.2), (0.72, 7.0)):
        back.strip("cream", u - 0.015, u + 0.015, 5.78, z, 0.02, 0.05)
    back.strip("green", -0.045, 0.045, 5.72, 7.4, 0.05, 0.05)
    back.strip("green", -0.37, 0.37, 6.83, 6.93, 0.05, 0.05)
    for s in (-1, 1):
        back.strip("green", s * 0.54 - 0.035, s * 0.54 + 0.035, 1.9, 3.42, 0.02, 0.05)
        back.strip("green", s * 0.54 - 0.22, s * 0.54 + 0.22, 3.13, 3.2, 0.03, 0.05)
    p.put(back, 0, (0.0, door))
    for z, y in ((1.25, 1.35), (1.1, 1.05)):
        p.box("trim", -half - 0.02, half + 0.02, y, 1.85, FOOT, z)
    p.box("trim", -1.35, 1.35, -0.15, 1.5, FOOT, 0.97)
    for k, (w, z) in enumerate(((2.24, 0.97), (2.62, 0.84), (3.02, 0.7), (3.44, 0.56))):
        p.box("trim", -w, w, -0.4 - 0.3 * k, 0.1, FOOT, z)
    p.box("wall", -3.1, 3.1, 0.05, 1.5, 7.84, 8.1)
    # the pediment
    p.on("wall", [(-3.3, 9.35), (3.3, 9.35), (0.0, 10.8)], 0.0, -0.05, 1.6)
    for s in (-1, 1):
        p.on("trim", [(s * 3.66, CORNICE - 0.03), (0.0, 11.02), (0.0, 10.72), (s * 2.95, CORNICE - 0.03)], 0.0, 0.42, 1.55)  # noqa: E501  # fmt: skip
        for k in range(8):
            x = s * (0.25 + 0.36 * k)
            z = 10.72 - 0.427 * abs(x)
            p.on("trim", [(-0.07, z + 0.05), (0.07, z + 0.05), (0.0, z - 0.14)], x, 0.32, 0.1)
    return p


def _outline() -> Section:
    """The line of the walls under the cornice, from the back on the left to the back on the
    right. It steps forward over the pilasters and the portico."""
    left = [(-7.7, -11.95), (-7.7, -13.15), (-SIDE, -13.15), (-SIDE, -17.3), (-7.7, -17.3)]
    left += [(-7.7, -18.5), (-5.65, -18.5), (-5.65, FRONT), (-3.18, FRONT), (-3.18, -19.56)]
    return left + [(-x, y) for x, y in reversed(left)]


def _bracket(w: _Part, at: tuple[float, float], along: tuple[float, float]) -> None:
    """A block under the cornice, standing out to the right of ``along``."""
    (x, y), (ux, uy) = at, along
    v: list[Point] = []
    for s in (-0.065, 0.065):
        for d, z in ((-0.02, 8.98), (0.3, 9.16), (-0.02, 9.16)):
            v.append((x + s * ux + d * uy, y + s * uy - d * ux, z))
    w.m.add("trim", v, [(0, 1, 2), (3, 5, 4), (0, 3, 4), (0, 4, 1), (2, 1, 4), (2, 4, 5), (0, 2, 5), (0, 5, 3)])  # noqa: E501  # fmt: skip


def _entablature(w: _Part) -> None:
    path = _outline()
    w.along("wall", path, 0.0, 7.84, 9.4, False, 0.55)
    for z0, z1, out in ((8.2, 8.29, 0.1), (9.14, 9.31, 0.38), (9.29, CORNICE, 0.45)):  # fmt: skip
        w.along("trim", path, out, z0, z1, False, 0.1)
    for (ax, ay), (bx, by) in itertools.pairwise(path):
        d = math.hypot(bx - ax, by - ay)
        n = round(d / 0.36)
        ux, uy = (bx - ax) / d, (by - ay) / d
        for k in range(n if d > 0.5 else 0):
            t = (k + 0.5) * d / n
            x, y = ax + ux * t, ay + uy * t  # (uy, -ux) points outwards
            _bracket(w, (x, y), (ux, uy))


def _block(w: _Part) -> None:
    w.box("wall", -6.95, 6.95, -17.72, BACK, FOOT, 9.4)
    w.box("wall", -SIDE, SIDE, BACK - 0.5, BACK, FOOT, 9.4)
    w.box("deck", -7.5, 7.5, -18.3, BACK - 0.1, 9.3, 9.5)
    w.put(_front(), 0, (0.0, FRONT))
    side = _block_side()
    w.put(side, 90, (SIDE, -15.24))
    w.put(side, -90, (-SIDE, -15.24))
    w.put(_portico(), 0, (0.0, -19.56))
    _entablature(w)


def _tower_face(window: bool) -> _Part:
    """One side of the tower, from its middle."""
    p = _Part("face")
    z0, z1 = 9.4, 16.5
    for s in (-1, 1):
        p.box("wall", *span(s * 1.95, s * 2.5), -0.1, 0.2, 11.0, z1)
        for k in range(14):
            z = 11.03 + 0.4 * k
            p.strip("joint", *span(s * 1.95, s * 2.5), z - 0.022, z + 0.022, 0.11, 0.05)
    for k in range(24):
        x = -2.76 + 0.24 * k
        p.strip("trim", x - 0.06, x + 0.06, 16.56, 16.66, 0.13, 0.2)
    if not window:
        p.box("wall", -HALF, HALF, 0.0, 0.3, z0, z1)
        return p
    half = 0.54
    for s in (-1, 1):
        p.box("wall", *span(s * half, s * HALF), 0.0, 0.3, z0, z1)
        p.box("trim", *span(s * 0.78, s * 1.0), -0.07, 0.2, 11.5, 15.3)
        p.on("trim", [(-0.1, 15.2), (0.1, 15.2), (0.1, 15.78), (-0.1, 15.78)], s * 0.89, 0.25, 0.2)
        # the lower shutters, with a pane over each
        p.strip("glass", *span(s * 0.09, s * 0.46), 13.09, 13.42, -0.17, 0.5)
    p.box("wall", -half, half, 0.0, 0.3, z0, 11.65)
    p.box("wall", -half, half, 0.0, 0.3, 15.45, z1)
    p.box("trim", -1.3, 1.3, -0.4, 0.2, 15.76, 16.0)
    p.box("trim", -1.16, 1.16, -0.26, 0.2, 15.68, 15.8)
    p.box("trim", -0.63, 0.63, -0.1, 0.3, 13.53, 13.7)
    p.box("cream", -half, half, 0.18, 0.4, 11.6, 15.5)
    for low, n in ((11.8, 7), (13.82, 9)):
        for k in range(n):
            p.strip("joint", -0.48, 0.48, low + 0.17 * k, low + 0.06 + 0.17 * k, -0.17, 0.5)
    p.strip("cream", -0.045, 0.045, 11.65, 15.45, -0.16, 0.5)
    return p


def _tower(w: _Part) -> None:
    w.box("wall", -2.45, 2.45, TOWER - 2.45, TOWER + 2.45, 9.4, 16.6)
    w.box("trim", -2.95, 2.95, TOWER - 2.95, TOWER + 2.75, 9.4, 10.95)
    for turn in (0, 90, -90):
        w.put(_tower_face(True), turn, _beside(turn))
    w.put(_tower_face(False), 180, _beside(180))
    c = HALF
    square = [(-c, TOWER - c), (c, TOWER - c), (c, TOWER + c), (-c, TOWER + c)]
    for z0, z1, out in ((16.46, 16.58, 0.08), (16.66, 16.76, 0.26), (16.74, 16.86, 0.34)):
        w.along("trim", square, out, z0, z1)
    w.box("deck", -2.7, 2.7, TOWER - 2.7, TOWER + 2.7, 16.5, 16.84)
    _gallery(w)


def _beside(turn: float) -> tuple[float, float]:
    """The middle of the tower's side that faces ``turn``: 0 is the street."""
    a = math.radians(turn)
    return round(HALF * math.sin(a), 6), round(TOWER - HALF * math.cos(a), 6)


def _post(radius: float, corner: bool) -> _Part:
    """A column of the gallery on its pedestal, ``radius`` from the middle. Those at the
    tower's corners stand further out, each with a pier behind it."""
    p = _Part("post")
    inner = -2.34 if corner else 0.3 - radius
    p.box("wall", -0.28, 0.28, -radius - 0.28, inner, 16.8, 17.95)
    p.box("trim", -0.33, 0.33, -radius - 0.33, inner, 16.8, 17.12)
    p.box("trim", -0.35, 0.35, -radius - 0.35, inner, 17.93, 18.07)
    p.m.tapered("wall", (0.0, -radius), [(0.23, 18.05), (0.18, 18.2), (0.15, 20.9)], 6)
    p.box("trim", -0.27, 0.27, -radius - 0.19, 0.19 - radius, 20.86, 21.17)
    if corner:
        p.box("wall", -0.19, 0.19, -2.75, -2.38, 18.0, 21.2)
        p.box("wall", -0.25, 0.25, -radius - 0.25, -2.3, 21.15, 21.68)
        p.box("trim", -0.43, 0.43, -radius - 0.43, -2.3, 21.66, 21.9)
    return p


def _gallery(w: _Part) -> None:
    """The round gallery with its eight columns, the dome and the cross."""
    at = (0.0, TOWER)
    g = Model("gallery")
    sides = 20
    g.turned("wall", [(2.78, 16.8), (2.78, 17.12)], sides)
    g.ring("trim", [(2.42, 17.78), (2.76, 17.78), (2.76, 17.93), (2.42, 17.93)], sides)
    g.turned("wall", [(1.54, 16.8), (1.54, 21.2)], sides)
    g.turned("trim", [(2.75, 21.15), (2.8, 21.42), (2.72, 21.46), (2.72, 21.66), (2.95, 21.72), (2.98, 21.88), (2.5, 21.92)], sides)  # noqa: E501  # fmt: skip
    rise = [math.radians(a) for a in (0, 17, 34, 51, 68, 80, 90)]
    g.turned("dome", [(2.53 * math.cos(a) if a < 1.57 else 0.0, 21.85 + 2.25 * math.sin(a)) for a in rise], sides)  # noqa: E501  # fmt: skip
    g.turned("trim", [(0.2, 24.0), (0.15, 24.2), (0.14, 24.5), (0.2, 24.6), (0.1, 24.75)], 8)
    w.put_model(g, 0, at)
    w.box("dome", -0.065, 0.065, TOWER - 0.065, TOWER + 0.065, 24.6, 26.68)
    w.box("dome", -0.54, 0.54, TOWER - 0.06, TOWER + 0.06, 26.0, 26.15)
    for k in range(4):
        w.put(_post(2.66, False), 90 * k, at)
        w.put(_post(3.22, True), 45 + 90 * k, at)
    for k in range(8):
        slit = _Part("slit")
        slit.strip("glass", -0.055, 0.055, 19.5, 20.5, 1.56, -1.3)
        w.put(slit, 22.5 + 45 * k, at)
        for d in (-11.5, -5.75, 0.0, 5.75, 11.5):
            a = math.radians(22.5 + 45 * k + d)
            _baluster(w, 2.6 * math.sin(a), TOWER - 2.6 * math.cos(a), 17.1, 17.8)


def _nave_window(p: _Part, x: float, sill: float) -> None:
    """A tall window with a round top, in its moulded frame. Its line is the recessed wall."""
    spring, half = 6.72, 0.55
    outer = [(0.7, sill), *arched(0.7, 0.0, spring, 6)[2:], (-0.7, sill)]
    inner = [(half, sill), *arched(half, 0.0, spring, 6)[2:], (-half, sill)]
    p.edging("trim", [(x + a, z) for a, z in outer], [(x + a, z) for a, z in inner], 0.06)
    p.box("trim", x - 0.74, x + 0.74, -0.1, 0.3, sill - 0.12, sill + 0.02)
    p.flat("cream", arched(half + 0.02, sill, spring, 6), x, -0.3, 0.6)
    p.flat("glass", arched(half - 0.1, sill + 0.12, spring, 6), x, -0.29, 0.6)
    p.strip("green", x - 0.04, x + 0.04, sill + 0.8, spring + 0.45, -0.27, 0.6)
    p.strip("green", x - 0.42, x + 0.42, 6.1, 6.18, -0.26, 0.6)


def _nave_side(sign: int) -> _Part:
    """A long side of the nave. ``sign`` is 1 where the back lies to the right."""
    p = _Part("nave")

    def at(a: float, b: float) -> tuple[float, float]:
        return span(sign * a, sign * b)

    wall = _Part("wall")
    starts = [BACK - 0.05 - PIER, *PIERS, 17.9]
    for k, (a, b) in enumerate(itertools.pairwise(starts)):
        x0, x1 = at(a + PIER - 0.05, b + 0.05)
        x = (x0 + x1) / 2
        wall.box("trim", x0, x1, -0.09, 0.2, 8.2, 8.47)
        if k in (0, 9):
            wall.box("wall", x0, x1, 0.0, 0.5, 0.0, 8.7)
            continue
        door = sign < 0 and k == 7  # a low door under the window
        sill, half = (3.72 if door else 3.07), 0.55
        for u0, u1 in ((x0, x - half), (x + half, x1)):
            wall.box("wall", u0, u1, 0.0, 0.5, 0.0, 6.72)
        wall.box("wall", x - half, x + half, 0.0, 0.5, 0.0, sill)
        wall.arch_wall(x, half, x0, x1, 6.72, 8.7, 0.5, 3)
        _nave_window(wall, x, sill)
        if door:
            wall.flat("cream", rect(0.5, 0.75, 2.85), x, 0.03)
            wall.box("trim", x - 0.62, x + 0.62, -0.75, 0.2, FOOT, 0.72)
    p.put(wall, 0, (0.0, RECESS))
    for a in PIERS:
        p.box("wall", *at(a, a + PIER), 0.0, 0.6, 1.0, 8.9)
    p.box("wall", *at(17.9, END), 0.0, 0.6, 1.0, 8.9)
    p.box("wall", *at(BACK - 0.1, END), 0.0, 0.6, 8.55, 8.9)
    gaps = ((BACK - 0.1, 10.55), (11.8, END)) if sign < 0 else ((BACK - 0.1, END),)
    for a, b in gaps:
        p.on("wall", [(-(b - a) / 2, FOOT), ((b - a) / 2, FOOT), ((b - a) / 2, 1.3), (-(b - a) / 2, 1.3)], sign * (a + b) / 2, 0.18, 0.6)  # noqa: E501  # fmt: skip
    return p


def _gable(w: _Part, y0: float, y1: float, low: float) -> None:
    """A gable wall that stands above the roof, with its coping."""
    w.m.prism("wall", [(-7.74, low), (7.74, low), (7.74, 10.3), (-7.74, 10.3)], "y", y0, y1)
    w.m.prism("wall", [(-6.8, 10.2), (6.8, 10.2), (0.0, 14.02)], "y", y0, y1)
    top, under = [(7.84, 10.57), (6.72, 10.57), (0.0, 14.25), (-6.72, 10.57), (-7.84, 10.57)], [(7.84, 10.3), (6.64, 10.3), (0.0, 13.95), (-6.64, 10.3), (-7.84, 10.3)]  # noqa: E501  # fmt: skip
    part = _Part("coping")
    part.ribbon("trim", top, under, 0.08, y1 - y0 + 0.08)
    w.put(part, 0, (0.0, y0))


def _nave(w: _Part) -> None:
    middle = 0.0
    w.box("wall", -6.0, 6.0, BACK - 0.3, END - 0.2, FOOT, 8.9)
    w.put(_nave_side(1), 90, (NAVE, middle))
    w.put(_nave_side(-1), -90, (-NAVE, middle))
    eave = RIDGE - PITCH * 7.38
    w.m.prism("slate", [(-7.38, eave - 0.1), (7.38, eave - 0.1), (7.38, eave), (0.0, RIDGE), (-7.38, eave)], "y", BACK - 0.3, END - 0.3)  # noqa: E501  # fmt: skip
    w.box("cream", -7.3, 7.3, BACK - 0.3, END - 0.3, 8.8, 9.05)
    for s in (-1, 1):
        w.box("green", *span(s * 7.3, s * 7.48), BACK - 0.1, END - 0.33, 8.87, eave + 0.02)


def _back() -> _Part:
    """The plain back wall, with a blind arch and a round vent."""
    p = _Part("back")
    half, spring, sill = 1.33, 5.87, 3.0
    for s in (-1, 1):
        p.box("wall", *span(s * half, s * 6.83), 0.0, 0.3, FOOT, spring)
        p.on("wall", [(s * 6.7, 8.2), (s * 6.83, 8.27), (s * 7.74, 8.77), (s * 7.74, 8.9), (s * 6.7, 8.9)], 0.0, 0.0, 0.42)  # noqa: E501  # fmt: skip
    p.box("wall", -half, half, 0.0, 0.3, FOOT, sill)
    p.box("wall", -6.83, 6.83, 0.1, 0.45, FOOT, 8.9)
    p.arch_wall(0.0, half, -6.83, 6.83, spring, 8.8, 0.3, 5)
    p.box("trim", -1.52, 1.52, -0.12, 0.2, sill - 0.15, sill)
    p.box("wall", -7.02, 7.02, -0.18, 0.3, FOOT, 1.25)
    p.flat("joint", disc(0.7, 10.7), 0.0, 0.01)
    p.flat("cream", disc(0.6, 10.68), 0.05, 0.02)
    for k in range(9):
        z = 10.24 + 0.11 * k
        u = math.sqrt(0.36 - (z - 10.68) ** 2) - 0.04
        p.strip("joint", 0.05 - u, 0.05 + u, z - 0.02, z + 0.02, 0.03, 0.05)
    return p


def _rear_cross(w: _Part) -> None:
    """The green cross in a ring, on the back gable."""
    p = _Part("cross")
    z = 15.69
    p.on("green", [(-0.13, 14.2), (0.13, 14.2), (0.06, z), (-0.06, z)], 0.0, 0.05, 0.05)
    for a, b in ((0.0, 0.62), (90.0, 0.7), (180.0, 0.62)):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        ends = ((0.0, 0.05), (b, 0.15), (b, -0.15), (0.0, -0.05))
        p.on("green", [(u * c - v * s, z + u * s + v * c) for u, v in ends], 0.0, 0.04, 0.04)
    ring = [2 * math.pi * k / 16 for k in range(17)]
    p.ribbon("green", [(0.4 * math.cos(a), z + 0.4 * math.sin(a)) for a in ring], [(0.33 * math.cos(a), z + 0.33 * math.sin(a)) for a in ring], 0.03, 0.03)  # noqa: E501  # fmt: skip
    w.put(p, 0, (0.0, END - 0.3))


def build() -> Model:
    w = _Part("st_marys_hokitika")
    _block(w)
    _tower(w)
    _nave(w)
    _gable(w, -12.45, -11.85, 9.3)
    _gable(w, END - 0.6, END, 8.77)
    w.put(_back(), 180, (0.0, END))
    _rear_cross(w)
    return w.m.placed(TURN, CENTRE)
