# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Esplanade Hotel, Devonport, Auckland (1903).

Sizes: the heights, the roofs and the wall lines come from LiDAR of Auckland, and the fronts from
three open photographs, two of them of 2024, whose cameras were worked out together with it. In
this file, heights count from 2 m. The hotel stands on a corner: a pavilion between two wings,
joined to it by curved walls. The plan's x axis runs to the right as seen from in front of the
pavilion, and y goes from the front to the back (ADR 0156).

Each wing has its own axes: s runs along its front, to the right as seen from the street, and n
from the street to the back."""

from __future__ import annotations

import itertools
import math
from collections.abc import Sequence

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#ddd3ba", 0.85),
    "trim": ("#c9a869", 0.8),
    "joint": ("#b9ae95", 0.9),
    "navy": ("#26355c", 0.6),
    "glass": ("#5c6a76", 0.2),
    "roof": ("#b4b9bc", 0.6),
    "dark": ("#463c40", 0.7),
    "deck": ("#a5a39d", 0.9),
    "awning": ("#22459a", 0.8),
    "rail": ("#25262a", 0.6),
}

DATUM = 2.0
TURN = 27.05
CENTRE = (0.0, 0.0)
FOOT = -0.3  # the bottom of the model

EAST, WEST = 36.5, -41.6  # how far the two wings turn away from the pavilion
MID = 0.38  # the pavilion's middle line
PARAPET = 13.64
TOP, FIRST, GROUND = (9.95, 11.87), (5.93, 8.1), (1.45, 3.7)  # the windows of each floor
#: The storeys' openings, as half a width with heights.
Column = tuple[float, float, tuple[tuple[float, float], ...]]


def _at(angle: float, s: float, n: float) -> tuple[float, float]:
    """A wing's point in the axes of the model."""
    c, t = math.cos(math.radians(angle)), math.sin(math.radians(angle))
    return round(c * s - t * n, 6), round(t * s + c * n, 6)


class _Part(Boarded):
    """A piece of a front in its own axes: x to the right as seen from outside."""

    def edging(self, material: str, outer: Section, inner: Section, out: float) -> None:
        """A moulding between two lines on the wall, from right to left, ``outer`` above."""
        v: list[Point] = []
        for (a, b), (c, d) in zip(outer, inner, strict=True):
            v += [(a, -out, b), ((a + c) / 2, 0.15, (b + d) / 2), (c, -out, d)]
        tris: list[tuple[int, int, int]] = [(0, 2, 1)]
        for k in range(len(outer) - 1):
            p, q = 3 * k, 3 * k + 3
            for i in range(3):
                j = (i + 1) % 3
                tris += [(p + i, q + j, q + i), (p + i, p + j, q + j)]
        e = 3 * (len(outer) - 1)
        self.m.add(material, v, [*tris, (e, e + 1, e + 2)])

    def slab(self, material: str, x0: float, x1: float, out: float, z0: float, z1: float) -> None:
        """A block on a wall, whose back is never seen: its sides run on to one point."""
        self.strip(material, x0, x1, z0, z1, out, 1.0)

    def turning(self, material: str, outline: Section, sides: int, at: tuple[float, float]) -> None:
        part = Model("turning")
        part.turned(material, outline, sides)
        self.put_model(part, 0, at)


def _round(radius: float, x: float, z: float, n: int = 8) -> Section:
    a = [2 * math.pi * (k + 0.5) / n for k in range(n)]
    return [(x + radius * math.cos(b), z + radius * math.sin(b)) for b in a]


def _sash(p: _Part, x: float, half: float, z0: float, z1: float, back: float = 0.2, deep: float = 1.5) -> None:  # noqa: E501  # fmt: skip
    """A sash window in its opening, ``back`` behind the wall: two panes wide, two high."""
    p.flat("navy", rect(half, z0, z1), x, -back, deep)
    mid = (z0 + z1) / 2
    for a, b in ((z0 + 0.17, mid - 0.03), (mid + 0.03, z1 - 0.09)):
        p.flat("glass", rect(half - 0.09, a, b), x, 0.01 - back, deep)
    p.strip("navy", x - 0.02, x + 0.02, z0 + 0.1, z1 - 0.05, 0.02 - back, deep)


def _wall(p: _Part, x0: float, x1: float, cols: Sequence[Column], z0: float, z1: float) -> None:
    """A wall with openings, one over the other in each column."""
    edge = x0
    for x, half, holes in cols:
        p.box("wall", edge, x - half, 0.0, 0.35, z0, z1)
        low = z0
        for a, b in holes:
            p.box("wall", x - half, x + half, 0.0, 0.35, low, a)
            low = b
        p.box("wall", x - half, x + half, 0.0, 0.35, low, z1)
        edge = x + half
    p.box("wall", edge, x1, 0.0, 0.35, z0, z1)


def _architrave(p: _Part, x: float, half: float, z0: float, z1: float, top: str) -> None:
    """A moulded frame round a window, with a keystone or a crest over it."""
    for s in (-1, 1):
        p.strip("trim", *span(x + s * half, x + s * (half + 0.19)), z0 - 0.04, z1, 0.05)
    p.strip("trim", x - half - 0.21, x + half + 0.21, z1, z1 + 0.19, 0.06)
    if top == "key":
        p.on("trim", [(-0.08, z1), (0.08, z1), (0.14, z1 + 0.34), (-0.14, z1 + 0.34)], x, 0.12)
    if top == "crest":
        p.flat("trim", [(-0.34, z1 + 0.2), (0.34, z1 + 0.2), (0.12, z1 + 0.36), (0.0, z1 + 0.5), (-0.12, z1 + 0.36)], x, 0.06)  # noqa: E501  # fmt: skip


def _pilaster(p: _Part, x: float, lower: bool = True) -> None:
    """An Ionic pilaster on the top floor, with a plain one under it."""
    half = 0.2
    p.slab("trim", x - half, x + half, 0.12, TOP[0] - 0.02, 12.0)
    for u in (-0.07, 0.07):
        p.strip("joint", x + u - 0.02, x + u + 0.02, 10.12, 11.78, 0.125, 0.1)
    p.slab("trim", x - half - 0.05, x + half + 0.05, 0.19, 12.14, 12.22)
    for s in (-1, 1):
        p.flat("trim", _round(0.1, 0.0, 12.06, 6), x + s * (half + 0.01), 0.2, 0.1)
    if not lower:
        return
    p.slab("trim", x - half, x + half, 0.1, 5.86, 8.87)
    p.slab("trim", x - half - 0.05, x + half + 0.05, 0.15, 8.42, 8.5)
    p.strip("joint", x - 0.1, x + 0.1, 8.58, 8.79, 0.11, 0.1)


def _joints(
    p: _Part, x0: float, x1: float, low: float = 1.2, gap: tuple[float, float] | None = None
) -> None:
    """The lines of the blocks on the ground floor, on both sides of a window in the ``gap``."""
    for k in range(int((4.45 - low) / 0.43) + 1):
        z = low + 0.43 * k
        for a, b in [(x0, gap[0]), (gap[1], x1)] if gap and z < 3.7 else [(x0, x1)]:
            p.strip("joint", a, b, z - 0.02, z + 0.02, 0.01, 0.1)


def _awning(p: _Part, x0: float, x1: float, top: float, low: float, out: float, cloth: str) -> None:
    v: list[Point] = []
    for x in (x0, x1):
        v += [(x, 0.1, top), (x, -out, low), (x, -out, low - 0.35), (x, 0.1, low - 0.35)]
    tris = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    for i in range(4):
        j = (i + 1) % 4
        tris += [(i, j, 4 + j), (i, 4 + j, 4 + i)]
    p.m.add(cloth, v, tris)


def _urn(p: _Part, x: float, y: float, z: float) -> None:
    p.turning("wall", [(0.1, z), (0.05, z + 0.12), (0.17, z + 0.32), (0.18, z + 0.42), (0.06, z + 0.52), (0.0, z + 0.68)], 6, (x, y))  # noqa: E501  # fmt: skip


def _small_gable(p: _Part, x: float) -> None:
    """A round pediment on the parapet, over a pair of pilasters."""
    arc = [(0.72 * math.cos(a), 13.62 + 0.5 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]  # noqa: E501  # fmt: skip
    p.on("wall", arc, x, 0.02, 0.35)
    inner = [(0.6 * math.cos(a), 13.62 + 0.4 * math.sin(a)) for a in (math.pi * k / 6 for k in range(7))]  # noqa: E501  # fmt: skip
    p.edging("trim", [(x + a, z) for a, z in arc], [(x + a, z) for a, z in inner], 0.1)
    p.on("trim", [(-0.14, 14.06), (0.14, 14.06), (0.1, 14.28), (0.0, 14.38), (-0.1, 14.28)], x, 0.14, 0.05)  # noqa: E501  # fmt: skip
    p.box("trim", x - 0.72, x + 0.72, -0.1, 0.1, 13.56, 13.64)
    p.strip("joint", x - 0.48, x + 0.48, 13.2, 13.42, 0.01, 0.1)


def _round_gable(p: _Part, x: float) -> None:
    """The gable over the middle of a wing, between two urns on piers."""
    half = [(0.98, 13.64), (0.95, 13.9), (0.8, 14.02), (0.78, 14.28), (0.62, 14.28)]
    half += [(0.62 * math.cos(a), 14.28 + 0.56 * math.sin(a)) for a in (0.35, 0.7, 1.05, 1.35)]
    line = [*half, *((-a, z) for a, z in reversed(half))]
    p.on("wall", [(0.0, 13.6), *line], x, 0.0, 0.3)
    inner = [(0.86 * a, 13.64 + 0.9 * (z - 13.64)) for a, z in line]
    p.edging("trim", [(x + a, z) for a, z in line], [(x + a, z) for a, z in inner], 0.08)
    p.flat("trim", _round(0.31, x, 14.18, 12), 0.0, 0.05, 0.1)
    p.flat("wall", _round(0.2, x, 14.18, 12), 0.0, 0.06, 0.1)
    p.on("trim", [(-0.3, 14.78), (0.3, 14.78), (0.16, 14.98), (0.0, 15.2), (-0.16, 14.98)], x, 0.08, 0.05)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        at = x + s * 1.22
        p.box("wall", at - 0.21, at + 0.21, -0.16, 0.3, 13.0, 14.08)
        _urn(p, at, 0.07, 14.06)


#: The curved walls, from left to right. The long piece in the middle has the windows.
WEST_CURVE = [_at(WEST, 2.42, -14.6), (-7.25, -13.05), (-5.97, -13.7), (-5.2, -14.0), (-4.42, -14.2)]  # noqa: E501  # fmt: skip
EAST_CURVE = [(5.17, -14.2), (6.0, -14.08), (6.75, -13.95), (8.14, -13.6), _at(EAST, -0.5, -15.95)]


def _line(full: bool) -> Section:
    """The line of the upper walls, from the west wing's back to the east wing's. ``full`` steps
    forward round every pilaster."""

    def west(*points: tuple[float, float]) -> Section:
        return [_at(WEST, s, n) for s, n in points]

    def east(*points: tuple[float, float]) -> Section:
        return [_at(EAST, s, n) for s, n in points]

    def step(x: float, wall: float, out: float) -> Section:
        return [(x - 0.27, wall), (x - 0.27, out), (x + 0.27, out), (x + 0.27, wall)]

    path = west((-6.75, -5.05), (-6.75, -15.16), (-5.6, -15.16), (-5.6, -14.95))
    if full:
        path += west(*step(-3.47, -14.95, -15.1), *step(-1.01, -14.95, -15.1))
    path += west((1.27, -14.95), (1.27, -15.16), (2.42, -15.16)) + WEST_CURVE
    path += [(-4.42, -15.6), (-4.54, -15.6), (-4.54, -16.68), (-3.38, -16.68), (-3.38, -16.5)]
    if full:
        path += [*step(-1.24, -16.5, -16.62), *step(1.98, -16.5, -16.62)]
    path += [(4.11, -16.5), (4.11, -16.68), (5.3, -16.68), (5.3, -15.6), (5.17, -15.6)]
    path += EAST_CURVE + east((-0.5, -16.5), (3.36, -16.5), (3.36, -15.85))
    if full:
        path += east(*step(5.85, -15.85, -16.0), *step(8.2, -15.85, -16.0))
    return path + east((10.72, -15.85), (10.72, -16.5), (14.75, -16.5), (14.75, -6.45))


def _east_wing(w: _Part) -> None:
    both = (FIRST, TOP)
    bays = _Part("bays")
    half = 0.49
    _wall(bays, -0.5, 3.36, [(1.35, half, both)], FOOT, PARAPET)
    _wall(bays, 10.72, 14.75, [(12.8, half, both)], FOOT, PARAPET)
    for x in (-0.3, 0.53, 2.18, 3.1, 11.0, 11.84, 13.7, 14.6):
        _pilaster(bays, x)
    for x in (1.35, 12.8):
        for z0, z1 in both:
            _sash(bays, x, half, z0, z1)
    for x in (0.1, 2.64, 11.4, 14.06):
        _small_gable(bays, x)
    # the ground floor: a wall painted blue with a door, and a second door at the far end
    bays.flat("navy", rect(1.75, 0.5, 4.55), 1.45, 0.02)
    bays.strip("wall", 0.34, 0.56, 0.5, 3.6, 0.03)
    bays.strip("glass", 0.68, 1.85, 2.3, 3.4, 0.03)
    _awning(bays, -0.6, 3.25, 4.45, 3.95, 0.9, "wall")
    _joints(bays, 10.72, 12.0)
    _joints(bays, 13.45, 14.75)
    bays.flat("navy", rect(0.65, 0.5, 3.9), 12.72, 0.02)
    _awning(bays, 10.85, 14.15, 4.5, 3.87, 0.9, "awning")
    w.put(bays, EAST, _at(EAST, 0.0, -16.5))

    middle = _Part("middle")
    columns = (4.71, 7.06, 9.45)
    _wall(middle, 3.3, 10.8, [(x, half, both) for x in columns], 5.0, PARAPET)
    for x in columns:
        _sash(middle, x, half, *TOP)
        _architrave(middle, x, half, *TOP, "key")
        _architrave(middle, x, half, *FIRST, "crest" if x == 7.06 else "")
    for x in (4.71, 9.45):
        _sash(middle, x, half, *FIRST)
    _glazed_door(middle, 7.06, half)
    for x in (5.85, 8.2):
        middle.box("wall", x - 0.27, x + 0.27, -0.03, 0.1, 9.0, 12.5)
        _pilaster(middle, x, False)
    _round_gable(middle, 7.06)
    w.put(middle, EAST, _at(EAST, 0.0, -15.85))

    # the end wall, whose right is the back
    end = _Part("end")
    columns = (-11.95, -10.3, -7.55)
    _wall(end, -16.5, -6.45, [(x, 0.42, both) for x in columns], FOOT, PARAPET)
    for x in columns:
        for z0, z1 in both:
            _sash(end, x, 0.42, z0, z1)
            _architrave(end, x, 0.42, z0, z1, "key")
    w.put(end, EAST + 90, _at(EAST, 14.75, 0.0))

    shop = _Part("shop")
    doors = ((4.65, 0.95), (7.05, 0.92), (9.42, 0.95))
    _wall(shop, 3.25, 10.6, [(x, h, ((0.45, 3.4),)) for x, h in doors], FOOT, 5.1)
    for x, h in doors:
        shop.flat("navy", rect(h, 0.45, 3.4), x, -0.12)
        for s in (-1, 1):
            shop.strip("glass", *span(x + s * 0.17, x + s * 0.6), 1.1, 3.05, -0.11)
        shop.flat("navy", rect(1.0 if x != 7.05 else 1.17, 3.62, 4.36), x, 0.03)
    for x in (4.65, 9.42):
        for a, b in ((-0.88, -0.48), (-0.34, 0.4), (0.54, 0.9)):
            shop.strip("glass", x + a, x + b, 3.85, 4.24, 0.04)
    w.put(shop, EAST, _at(EAST, 0.0, -18.45))
    side = _Part("side")
    _sash(side, 17.5, 0.4, 1.3, 3.5, -0.02, 0.3)
    w.put(side, EAST - 90, _at(EAST, 3.25, 0.0))
    _balcony(w, EAST, (3.25, 10.6), (-18.45, -15.9), 5.3, 6.53, (3.9, 10.45))


def _glazed_door(p: _Part, x: float, half: float) -> None:
    """The door to a balcony, with a light over it."""
    p.flat("navy", rect(half, *FIRST), x, -0.2, 1.5)
    p.flat("glass", rect(half - 0.1, 7.42, 8.0), x, -0.19, 1.5)
    p.flat("glass", rect(half - 0.19, 6.3, 7.24), x, -0.19, 1.5)


def _balcony(w: _Part, angle: float, along: tuple[float, float], across: tuple[float, float], floor: float, rail: float, posts: tuple[float, float]) -> None:  # noqa: E501  # fmt: skip
    """The top of a block on the ground floor: its side walls, cornice, parapet and railing."""
    (s0, s1), (n0, n1) = along, across
    b = _Part("balcony")
    for a, c in ((s0, s0 + 0.3), (s1 - 0.3, s1)):
        b.box("wall", a, c, n0 + 0.05, n1, FOOT, 5.1)
    b.box("deck", s0 + 0.1, s1 - 0.1, n0 + 0.1, n1, 4.6, floor)
    line = [(s0, n1), (s0, n0), (s1, n0), (s1, n1)]
    for z0, z1, out in ((4.72, 4.95, 0.18), (4.92, 5.13, 0.3)):
        b.along("trim", line, out, z0, z1, False)
    b.along("wall", line, -0.05, 5.1, 5.84, False, 0.15)
    a, c = posts
    rails = [(a, n1), (a, n0 + 0.2), (c, n0 + 0.2), (c, n1)]
    b.along("rail", rails, 0.02, rail - 0.05, rail, False, 0.02)
    front = _Part("bars")
    n = round((c - a) / 0.28)
    for k in range(n + 1):
        x = a + k * (c - a) / n
        front.strip("rail", x - 0.012, x + 0.012, 5.8, rail - 0.02, 0.0, 0.02)
    b.put(front, 0, (0.0, n0 + 0.2))
    for x in (a, c):
        for k in range(1, 7):
            y = n0 + 0.2 + k * (n1 - n0 - 0.2) / 7
            b.box("rail", x - 0.01, x + 0.01, y - 0.01, y + 0.01, floor, rail - 0.02)
    w.put(b, angle, (0.0, 0.0))


def _piers(p: _Part, piers: Sequence[float], doorway: tuple[float, float] | None, half: float = 0.21) -> None:  # noqa: E501  # fmt: skip
    """A ground-floor front of piers with large windows between them."""
    p.box("wall", piers[0] - half, piers[-1] + half, 0.02, 0.35, 4.28, 5.1)
    for x in piers:
        p.box("trim", x - half, x + half, 0.0, 0.35, 1.3, 4.3)
        p.box("wall", x - half - 0.06, x + half + 0.06, -0.06, 0.35, FOOT, 1.45)
        p.strip("trim", x - half - 0.07, x + half + 0.07, 1.45, 1.6, 0.07, 0.35)
        p.strip("trim", x - half - 0.06, x + half + 0.06, 4.13, 4.33, 0.06, 0.35)
        for u in (-0.07, 0.07):
            p.strip("joint", x + u - 0.02, x + u + 0.02, 1.75, 3.95, 0.005, 0.1)
    for a, b in itertools.pairwise(piers):
        x0, x1 = a + half, b - half
        if doorway and x0 > doorway[0] and x1 < doorway[1]:
            continue
        p.box("trim", x0, x1, 0.08, 0.35, FOOT, 1.52)
        p.flat("navy", rect((x1 - x0) / 2, 1.5, 4.3), (x0 + x1) / 2, -0.12)
        d = (x1 - x0 - 0.16) / 4
        for c, e in ((0.0, 1.0), (1.15, 2.85), (3.0, 4.0)):
            p.strip("glass", x0 + 0.08 + c * d, x0 + 0.08 + e * d, 3.3, 4.18, -0.11)
        for k in range(3):
            c = x0 + 0.08 + k * 4 * d / 3
            p.strip("glass", c + 0.04, c + 4 * d / 3 - 0.04, 1.72, 3.05, -0.11)


def _pavilion(w: _Part) -> None:
    half = 0.77
    front = _Part("front")
    wide = (9.66, 11.82)
    columns = [(-2.42, half, (wide,)), (0.37, 0.48, ((9.3, 11.8),)), (3.17, half, (wide,))]
    _wall(front, -4.42, 5.17, columns, FOOT, PARAPET)
    for x in (-2.42, 3.17):
        front.flat("navy", rect(half, *wide), x, -0.15, 1.5)
        front.flat("glass", rect(half - 0.06, 9.72, 10.96), x, -0.14, 1.5)
        front.flat("glass", rect(half - 0.09, 11.07, 11.7), x, -0.14, 1.5)
        front.strip("navy", x - 0.7, x + 0.7, 11.35, 11.39, -0.13, 1.5)
        for u in (-0.34, 0.0, 0.34):
            front.strip("navy", x + u - 0.02, x + u + 0.02, 11.05, 11.72, -0.13, 1.5)
    front.flat("navy", rect(0.48, 9.3, 11.8), 0.37, -0.15, 1.5)
    for a, b in ((10.0, 10.8), (10.88, 11.72)):
        for s in (-1, 1):
            front.strip("glass", *span(0.37 + s * 0.02, 0.37 + s * 0.43), a, b, -0.14, 1.5)
    _architrave(front, 0.37, 0.48, 9.9, 11.8, "key")
    w.put(front, 0, (0.0, -16.5))
    # the pilasters, whose backs stand forward of the wall
    piers = _Part("piers")
    for a, b in ((-4.54, -3.38), (4.11, 5.3)):
        piers.box("wall", a, b, 0.0, 0.3, 5.0, PARAPET)
        for x in (a + 0.22, b - 0.22):
            _pilaster(piers, x)
    for x in (-1.24, 1.98):
        piers.box("wall", x - 0.27, x + 0.27, 0.06, 0.3, 9.0, PARAPET)
        _pilaster(piers, x, False)
    w.put(piers, 0, (0.0, -16.68))
    for s, at in ((1, 5.17), (-1, -4.42)):
        side = _Part("side")
        floors = (GROUND, FIRST, TOP)
        _wall(side, *span(s * -16.4, s * -14.2), [(s * -15.05, 0.45, floors)], FOOT, PARAPET)
        for z0, z1 in floors:
            _sash(side, s * -15.05, 0.45, z0, z1)
        side.box("wall", *span(s * -16.68, s * -15.6), -0.12, 0.2, 5.0, PARAPET)
        _joints(side, *span(s * -16.5, s * -14.2), gap=span(s * -15.5, s * -14.6))
        pair = _Part("pair")
        for x in (-16.46, -15.85):
            _pilaster(pair, s * x)
        side.put(pair, 0, (0.0, -0.12))
        w.put(side, 90 * s, (at, 0.0))
    _top_gable(w)
    for x in (-3.96, 4.72):
        _cupola(w, x)
    _porch(w)


def _top_gable(w: _Part) -> None:
    """The gable over the pavilion: a storey with a name board, scrolls and a round top."""
    g = _Part("gable")
    x = MID
    g.box("wall", x - 1.62, x + 1.62, 0.0, 0.35, PARAPET - 0.1, 15.1)
    g.flat("navy", rect(1.1, 13.97, 14.55), x, 0.03)
    for s in (-1, 1):
        at = x + s * 1.61
        g.box("wall", at - 0.2, at + 0.2, -0.1, 0.35, 13.0, 15.05)
        g.box("trim", at - 0.3, at + 0.3, -0.22, 0.4, 15.03, 15.24)
        g.box("wall", at - 0.19, at + 0.19, -0.08, 0.3, 15.2, 15.68)
        _urn(g, at, 0.11, 15.66)
        # the scrolled side
        outer = [(3.0, 13.6), (3.0, 13.88), (2.8, 13.9), (2.7, 14.1), (2.52, 14.3), (2.5, 14.36)]
        outer += [(2.36, 14.38), (2.28, 14.55), (2.1, 14.7), (2.08, 14.78), (1.8, 14.78)]
        section = [(s * a, z) for a, z in [*outer, (1.8, 13.6)]]
        g.on("wall", section, x, 0.0, 0.25)
        inner = [(a - 0.12 if a > 1.9 else a, z - 0.13) for a, z in outer[1:]]
        lines = [(x + s * a, z) for a, z in outer[1:]], [(x + s * a, z) for a, z in inner]
        if s > 0:
            g.edging("trim", *lines, 0.07)
        else:
            g.edging("trim", lines[0][::-1], lines[1][::-1], 0.07)
        g.flat("trim", _round(0.2, x + s * 2.1, 13.92, 6), 0.0, 0.04, 0.1)
    g.box("trim", x - 1.4, x + 1.4, -0.1, 0.35, 15.05, 15.22)
    half = [(1.34, 15.2), (1.3, 15.5), (1.05, 15.72), (1.02, 16.02), (0.82, 16.05)]
    half += [(0.82 * math.cos(a), 16.05 + 0.7 * math.sin(a)) for a in (0.3, 0.6, 0.9, 1.2, 1.45)]
    line = [*half, *((-a, z) for a, z in reversed(half))]
    g.on("wall", [(0.0, 15.15), *line], x, 0.0, 0.3)
    low = [(0.88 * a, 15.2 + 0.92 * (z - 15.2)) for a, z in line]
    g.edging("trim", [(x + a, z) for a, z in line], [(x + a, z) for a, z in low], 0.08)
    g.flat("trim", _round(0.47, x, 15.88, 16), 0.0, 0.05, 0.1)
    g.flat("wall", _round(0.36, x, 15.88, 16), 0.0, 0.06, 0.1)
    g.on("trim", [(-0.4, 16.66), (0.4, 16.66), (0.22, 16.9), (0.0, 17.15), (-0.22, 16.9)], x, 0.06, 0.06)  # noqa: E501  # fmt: skip
    w.put(g, 0, (0.0, -16.6))


def _cupola(w: _Part, x: float) -> None:
    y, half = -16.1, 0.56
    w.box("wall", x - half, x + half, y - half, y + half, 13.5, 14.85)
    for z0, z1, out in ((14.72, 14.84, 0.07), (14.82, 14.97, 0.16)):
        w.box("trim", x - half - out, x + half + out, y - half - out, y + half + out, z0, z1)
    for turn in (0, 90, -90):
        face = _Part("face")
        face.flat("trim", _round(0.21, 0.0, 14.17, 10), 0.0, half + 0.03, 0.0)
        face.flat("joint", _round(0.13, 0.0, 14.17, 10), 0.0, half + 0.04, 0.0)
        for s in (-1, 1):
            face.strip("joint", *span(s * 0.36, s * 0.5), 13.8, 14.55, half + 0.01, 0.0)
        w.put(face, turn, (x, y))
    dome = [(0.58, 14.95), (0.58, 15.12), (0.5, 15.35), (0.34, 15.5), (0.2, 15.58), (0.07, 15.68)]
    w.turning("wall", [*dome, (0.06, 15.78), (0.0, 16.02)], 10, (x, y))


def _porch(w: _Part) -> None:
    """The block in front of the pavilion, with its glazed balcony."""
    s0, s1, n0, n1 = -3.48, 4.12, -19.6, -16.45
    front = _Part("porch")
    piers = (s0 + 0.21, -1.25, 1.85, s1 - 0.21)
    _piers(front, piers, (-1.3, 1.9))
    front.flat("navy", rect(1.3, 0.6, 4.2), 0.3, -0.98, 2.0)
    for s in (-1, 1):
        front.strip("glass", *span(0.3 + s * 0.75, 0.3 + s * 1.05), 1.4, 3.0, -0.97, 2.0)
    front.box("deck", -1.0, 1.6, -0.1, 1.0, FOOT, 0.6)
    _awning(front, -1.5, 2.08, 4.4, 3.4, 1.0, "awning")
    w.put(front, 0, (0.0, n0))
    for s, at in ((1, s1), (-1, s0)):
        side = _Part("side")
        a, b = span(s * (n0 + 0.21), s * -17.0)
        _piers(side, (a, b), None)
        w.put(side, 90 * s, (at, 0.0))
    line = [(s0, n1), (s0, n0), (s1, n0), (s1, n1)]
    for z0, z1, out in ((4.44, 4.5, 0.05), (4.65, 4.85, 0.18), (4.83, 5.06, 0.34)):
        w.along("trim" if z0 > 4.5 else "wall", line, out, z0, z1, False)
    a0, a1 = s0 + 0.12, s1 - 0.08
    w.box("wall", a0, a1, n0 + 0.02, n1, 4.9, 5.85)
    w.box("wall", a0 - 0.05, a1 + 0.05, n0 - 0.03, n1, 5.66, 5.82)
    # the glazed balcony
    a0, a1 = -3.28, 4.0
    w.box("navy", a0, a1, n0 + 0.06, -17.3, 5.8, 7.92)
    w.box("wall", a0 + 0.05, a1 - 0.05, -17.4, n1, 5.8, 7.95)
    box = _Part("box")
    for a, b in ((-3.08, -2.57), (-2.48, -1.98), (-1.88, -1.38), (-1.06, -0.6), (-0.47, 0.0), (0.72, 1.18), (1.32, 1.77), (2.1, 2.6), (2.72, 3.2), (3.32, 3.8)):  # noqa: E501  # fmt: skip
        for z0, z1 in ((6.02, 7.15), (7.31, 7.8)):
            box.strip("glass", a, b, z0, z1, 0.01)
    w.put(box, 0, (0.0, n0 + 0.06))
    for s, at in ((1, a1), (-1, a0)):
        end = _Part("end")
        for k in range(4):
            a, b = span(s * (-19.44 + 0.53 * k), s * (-19.44 + 0.53 * k + 0.45))
            for z0, z1 in ((6.02, 7.15), (7.31, 7.8)):
                end.strip("glass", a, b, z0, z1, 0.01)
        w.put(end, 90 * s, (at, 0.0))
    w.box("wall", -3.78, 4.48, -20.08, n1, 7.9, 8.03)
    rings = [(0.0, 8.0), (0.0, 8.1), (0.36, 8.2), (0.5, 8.4), (0.75, 8.5), (1.6, 8.58)]
    v: list[Point] = []
    for d, z in rings:
        v += [(-3.85 + d, n1, z), (-3.85 + d, -20.15 + d, z), (4.55 - d, -20.15 + d, z), (4.55 - d, n1, z)]  # noqa: E501  # fmt: skip
    tris: list[tuple[int, int, int]] = [(0, 2, 1), (0, 3, 2)]
    for k in range(len(rings) - 1):
        p, q = 4 * k, 4 * k + 4
        for i in range(4):
            j = (i + 1) % 4
            tris += [(p + i, p + j, q + j), (p + i, q + j, q + i)]
    e = 4 * (len(rings) - 1)
    w.m.add("dark", v, [*tris, (e, e + 1, e + 2), (e, e + 2, e + 3)])


def _west_wing(w: _Part) -> None:
    half = 0.48
    both = (FIRST, TOP)
    wall = _Part("wall")
    columns = (-4.63, -2.15, 0.3)
    _wall(wall, -6.75, 2.42, [(x, half, both) for x in columns], FOOT, PARAPET)
    for x in columns:
        _sash(wall, x, half, *TOP)
        _architrave(wall, x, half, *TOP, "key")
        _architrave(wall, x, half, *FIRST, "crest" if x == -2.15 else "")
    _sash(wall, -4.63, half, *FIRST)
    _sash(wall, 0.3, half, *FIRST)
    _glazed_door(wall, -2.15, half)
    for x in (-3.47, -1.01):
        wall.box("wall", x - 0.27, x + 0.27, -0.05, 0.1, 9.0, 12.5)
        _pilaster(wall, x, False)
    _round_gable(wall, -2.24)
    _joints(wall, -6.75, -5.5)
    _joints(wall, 1.4, 2.42)
    w.put(wall, WEST, _at(WEST, 0.0, -14.95))
    ends = _Part("ends")
    for a, b in ((-6.75, -5.6), (1.27, 2.42)):
        ends.box("wall", a, b, 0.0, 0.3, 5.0, PARAPET)
        for x in (a + 0.2, b - 0.22):
            _pilaster(ends, x)
        _small_gable(ends, (a + b) / 2)
    w.put(ends, WEST, _at(WEST, 0.0, -15.16))
    side = _Part("end")
    side.box("wall", 5.05, 15.1, 0.0, 0.35, FOOT, PARAPET)
    w.put(side, WEST - 90, _at(WEST, -6.75, 0.0))

    shop = _Part("shop")
    _piers(shop, (-5.24, -3.32, -1.08, 1.14), None)
    w.put(shop, WEST, _at(WEST, 0.0, -17.1))
    _balcony(w, WEST, (-5.45, 1.35), (-17.1, -15.0), 5.05, 6.27, (-5.2, 1.05))
    door = _Part("door")
    _awning(door, -16.95, -15.5, 4.4, 3.4, 0.9, "awning")
    w.put(door, WEST + 90, _at(WEST, 1.35, 0.0))
    low = _Part("low")
    windows = (-11.45, -8.65)
    upper = ((5.97, 8.13),)
    _wall(low, -13.5, -6.7, [(x, 0.48, upper) for x in windows], FOOT, 10.06)
    for x in windows:
        _sash(low, x, 0.48, *upper[0])
        _architrave(low, x, 0.48, *upper[0], "crest")
    # three tall windows in one frame, under the pediment
    low.flat("navy", rect(1.8, 1.0, 4.0), -10.05, 0.02)
    for k in range(3):
        for s in (-1, 1):
            at = -10.05 + 1.2 * (k - 1)
            low.strip("glass", *span(at + s * 0.03, at + s * 0.44), 1.15, 3.88, 0.03)
    for k in range(4):
        x = -11.85 + 1.2 * k
        low.strip("trim", x - 0.13, x + 0.13, 0.9, 4.1, 0.08)
    for z0, z1, out in ((4.66, 4.84, 0.1), (4.82, 5.0, 0.24), (5.76, 5.88, 0.07), (8.83, 8.95, 0.08), (8.93, 9.05, 0.16), (9.8, 9.92, 0.08)):  # noqa: E501  # fmt: skip
        low.box("trim", -13.55, -6.7, -out, 0.2, z0, z1)
    low.on("wall", [(-2.1, 4.95), (2.1, 4.95), (0.0, 5.85)], -10.05, 0.05)
    for s in (-1, 1):
        low.on("trim", [(s * 2.3, 4.98), (0.0, 6.0), (0.0, 5.82), (s * 1.9, 4.98)], -10.05, 0.2)
    for k in range(16):
        x = -13.0 + 0.386 * k
        oval = [(-0.1, 9.25), (0.0, 9.15), (0.1, 9.25), (0.1, 9.62), (0.0, 9.72), (-0.1, 9.62)]
        low.flat("trim", oval, x, 0.03, 0.1)
    w.put(low, WEST, _at(WEST, 0.0, -14.6))


def _curves(w: _Part) -> None:
    """The curved walls between the pavilion and the wings."""
    floors = (GROUND, FIRST, TOP)
    for curve in (WEST_CURVE, EAST_CURVE):
        for (ax, ay), (bx, by) in itertools.pairwise(curve):
            length = math.hypot(bx - ax, by - ay)
            x = length / 2
            p = _Part("piece")
            if length > 1.38:
                _wall(p, 0.0, length, [(x, 0.47, floors)], FOOT, PARAPET)
                for z0, z1 in floors:
                    _sash(p, x, 0.47, z0, z1)
                for z0, z1 in floors[1:]:
                    _architrave(p, x, 0.47, z0, z1, "key" if z0 > 9 else "crest")
            else:
                _wall(p, 0.0, length, [], FOOT, PARAPET)
            _joints(p, 0.0, length, gap=(x - 0.47, x + 0.47) if length > 1.38 else None)
            # the rings on the parapet
            n = max(1, round(length / 0.55))
            for k in range(n):
                u = (k + 0.5) * length / n
                p.flat("trim", _round(0.21, u, 13.28, 8), 0.0, 0.04, 0.1)
                p.flat("joint", _round(0.11, u, 13.28, 6), 0.0, 0.05, 0.1)
            turn = math.degrees(math.atan2(by - ay, bx - ax))
            w.put(p, turn, (ax, ay))


def _mouldings(w: _Part) -> None:
    full, plain = _line(True), _line(False)
    w.along("wall", plain, 0.04, 12.34, 12.41, False)
    for z0, z1, out in ((12.62, 12.82, 0.12), (12.8, 13.05, 0.27)):
        w.along("trim", full, out, z0, z1, False)
    for z0, z1, out in ((9.74, 9.94, 0.09), (8.84, 9.08, 0.17)):
        w.along("trim", plain, out, z0, z1, False)
    w.along("trim", plain, 0.08, 5.72, 5.88, False)
    w.along("wall", plain, 0.04, 13.52, PARAPET + 0.02, False)
    for z0, z1, out in ((4.66, 4.84, 0.1), (4.82, 5.02, 0.22)):
        w.along("trim", plain, out, z0, z1, False)


def _roofs(w: _Part) -> None:
    def west(s: float, n: float, z: float) -> Point:
        return (*_at(WEST, s, n), z)

    def east(s: float, n: float, z: float) -> Point:
        return (*_at(EAST, s, n), z)

    top, low = 15.3, 12.55
    points = {
        "a": west(-6.5, -14.75, low), "b": west(2.2, -14.5, low), "c": (-4.5, -13.9, 12.85),
        "d": (5.25, -13.9, 12.85), "e": east(-0.2, -15.6, low), "f": east(14.5, -15.6, low),
        "g": east(14.5, -6.7, low), "h": (3.83, -5.45, low), "i": (-1.7, -5.45, low),
        "j": west(-6.5, -5.25, low), "A": (-7.7, -6.7, top), "B": (-3.5, -10.4, top),
        "C": (5.1, -10.4, top), "D": (14.5, -3.45, top),
    }  # fmt: skip
    faces = "a b B,a B A,b c B,c d C,c C B,d e C,e f D,e D C,f g D,g h C,g C D,h i B,h B C,i j A,i A B,j a A"  # noqa: E501  # fmt: skip
    w.mesh("roof", (points, faces), 12.3)
    w.m.prism("roof", [(-4.3, 12.5), (5.05, 12.5), (5.05, 12.75), (MID, 15.32), (-4.3, 12.75)], "y", -16.4, -10.4)  # noqa: E501  # fmt: skip
    # the walls at the back, and the platform for the aerials
    line = [_at(EAST, 14.75, -6.45), (3.83, -5.25), (-1.7, -5.25), _at(WEST, -6.75, -5.05)]
    for (ax, ay), (bx, by) in itertools.pairwise(line):
        p = _Part("back")
        p.box("wall", 0.0, math.hypot(bx - ax, by - ay), 0.0, 0.3, FOOT, PARAPET)
        w.put(p, math.degrees(math.atan2(by - ay, bx - ax)), (ax, ay))
    w.box("deck", 3.45, 6.3, -10.4, -6.85, 14.0, 15.77)
    b = _Part("block")
    b.box("wall", -3.55, -0.6, -5.3, -2.3, FOOT, 12.1)
    b.m.prism("roof", [(-3.65, 12.0), (-0.5, 12.0), (-0.5, 12.1), (-2.3, 12.95), (-3.65, 12.7)], "y", -5.3, -2.2)  # noqa: E501  # fmt: skip
    w.put(b, WEST, (0.0, 0.0))
    # the decks behind the stepped front
    e = _Part("decks")
    e.box("deck", -0.3, 3.3, -16.3, -15.5, 12.4, 12.72)
    e.box("deck", 10.8, 14.5, -16.3, -15.5, 12.4, 12.72)
    w.put(e, EAST, (0.0, 0.0))


def _chimney(p: _Part, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, pots: int) -> None:  # noqa: E501  # fmt: skip
    p.box("wall", x0, x1, y0, y1, z0, z1)
    for a, b, out in ((0.3, 0.04, 0.14),):
        p.box("wall", x0 - out, x1 + out, y0 - out, y1 + out, z1 - a, z1 - b)
    for k in range(pots):
        y = y0 + (k + 0.5) * (y1 - y0) / pots
        p.m.tapered("wall", ((x0 + x1) / 2, y), [(0.14, z1 - 0.02), (0.11, z1 + 0.45)], 6)


def _chimneys(w: _Part) -> None:
    _chimney(w, 5.3, 5.8, -14.0, -12.45, 12.6, 15.1, 4)
    _chimney(w, -4.75, -4.15, -13.5, -12.1, 12.6, 14.75, 3)
    e = _Part("east")
    _chimney(e, 13.95, 14.5, -11.55, -10.3, 12.6, 15.2, 2)
    _chimney(e, 2.95, 3.45, -7.05, -6.55, 12.0, 15.9, 0)
    _chimney(e, 10.55, 11.05, -7.05, -6.55, 12.0, 15.5, 0)
    w.put(e, EAST, (0.0, 0.0))
    a = _Part("west")
    _chimney(a, -6.5, -5.9, -12.6, -11.4, 12.6, 14.5, 1)
    w.put(a, WEST, (0.0, 0.0))


def _hip(p: _Part, x0: float, x1: float, y0: float, y1: float, low: float, ridge: Point, end: Point, bottom: float) -> None:  # noqa: E501  # fmt: skip
    points: dict[str, Point] = {
        "a": (x0, y0, low), "b": (x1, y0, low), "c": (x1, y1, low), "d": (x0, y1, low),
        "r": ridge, "s": end,
    }  # fmt: skip
    p.mesh("roof", (points, "a b r,b c s,b s r,c d s,d a r,d r s"), bottom)


def _low_wing(w: _Part) -> None:
    """The two-storeyed wing at the west end, behind its front."""
    p = _Part("low")
    p.box("wall", -13.5, -6.75, -14.3, -3.0, FOOT, 9.35)
    p.box("wall", -6.8, -5.9, -5.1, -3.0, FOOT, 10.0)
    p.box("wall", -11.1, -9.4, -3.7, -2.9, 9.3, 11.3)
    p.box("wall", -13.5, -13.25, -14.3, -3.0, 9.3, 10.0)
    p.box("wall", -13.5, -6.75, -3.3, -3.0, 9.3, 10.0)
    _hip(p, -13.2, -7.3, -14.2, -4.0, 9.35, (-10.35, -11.9, 10.85), (-10.35, -6.6, 10.75), 9.2)
    w.put(p, WEST, (0.0, 0.0))


def _yard(w: _Part) -> None:
    """The low buildings in the yard, from LiDAR alone: plain walls and roofs."""
    p = _Part("yard")
    p.box("wall", 6.55, 15.3, -6.3, 7.0, FOOT, 4.25)
    p.mesh("roof", ({
        "a": (6.55, -6.3, 4.55), "b": (15.5, -6.3, 4.0), "c": (15.5, 7.1, 4.0),
        "d": (6.55, 7.1, 4.55), "r": (10.6, -2.6, 7.0), "s": (10.6, 7.1, 7.0),
    }, "a b r,b c s,b s r,d a r,d r s"), 3.9)  # fmt: skip
    p.box("wall", -0.3, 6.6, -6.3, 2.9, FOOT, 3.0)
    p.m.prism("roof", [(-0.4, 2.8), (6.65, 2.8), (6.65, 4.85), (4.4, 6.25), (-0.4, 3.15)], "y", -6.3, 2.95)  # noqa: E501  # fmt: skip
    p.box("deck", 3.0, 4.0, -0.9, 2.9, 5.0, 7.0)
    p.box("wall", -0.3, 2.8, 2.9, 4.4, FOOT, 3.2)
    p.m.prism("roof", [(-0.4, 2.8), (2.8, 2.8), (2.8, 5.2), (-0.4, 3.3)], "y", 2.9, 4.4)
    p.box("wall", -4.3, 2.8, 4.3, 12.9, FOOT, 3.2)
    _gable_along(p, -4.4, 2.9, [(4.2, 3.35), (10.0, 6.4), (13.0, 4.8)], 3.0)
    p.box("wall", -1.6, 5.2, 12.9, 13.9, FOOT, 5.3)
    p.box("wall", 2.2, 4.8, 13.9, 14.9, FOOT, 5.3)
    p.box("wall", 2.7, 5.1, 2.9, 12.9, FOOT, 3.3)
    _gable_along(p, 2.7, 5.1, [(2.9, 4.0), (12.9, 4.2)], 3.2)
    p.box("deck", 5.0, 6.6, 2.9, 12.5, FOOT, 3.05)
    p.box("wall", 6.7, 14.0, 7.9, 11.3, FOOT, 3.55)
    _gable_along(p, 6.6, 14.0, [(7.8, 3.5), (11.4, 4.2)], 3.4)
    p.box("wall", 13.8, 16.8, 7.0, 16.5, FOOT, 3.6)
    p.m.prism("roof", [(13.7, 3.5), (16.9, 3.5), (16.9, 3.9), (15.4, 4.75), (13.7, 3.95)], "y", 7.0, 16.6)  # noqa: E501  # fmt: skip
    p.box("deck", 5.5, 12.7, 12.5, 15.4, FOOT, 3.2)
    p.box("deck", -1.8, 2.3, 13.8, 14.9, FOOT, 3.4)
    p.box("roof", -1.0, 1.9, -6.5, -3.4, FOOT, 5.95)
    w.put(p, EAST, (0.0, 0.0))


def _gable_along(p: _Part, x0: float, x1: float, line: Section, low: float) -> None:
    """A roof whose ridge runs along x, from its line over y."""
    points: dict[str, Point] = {}
    faces: list[str] = []
    for k, (y, z) in enumerate(line):
        points[f"a{k}"], points[f"b{k}"] = (x0, y, z), (x1, y, z)
    for k in range(len(line) - 1):
        faces += [f"a{k} b{k} b{k + 1}", f"a{k} b{k + 1} a{k + 1}"]
    p.mesh("roof", (points, ",".join(faces)), low)


def build() -> Model:
    w = _Part("esplanade_hotel")
    _pavilion(w)
    _curves(w)
    _east_wing(w)
    _west_wing(w)
    _mouldings(w)
    _roofs(w)
    _chimneys(w)
    _low_wing(w)
    _yard(w)
    return w.m.placed(TURN, CENTRE)
