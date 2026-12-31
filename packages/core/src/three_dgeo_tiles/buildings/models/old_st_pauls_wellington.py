# SPDX-License-Identifier: AGPL-3.0-or-later
"""Old St Paul's, Wellington (F. Thatcher, 1866; additions of 1868 to 1894).

The record beside this file (``old_st_pauls_wellington.json``) gives the sources, the rights
and the position.

Built in the church's own axes and turned at the end: x runs along the nave from the tower
towards the altar (nearly east), y across it (nearly north). Heights are metres above the
anchor, which is the ground at the west front.

**Measured** in the open 2019 to 2020 Wellington LiDAR: all roofs, the outline and the spire.

**Measured from photographs:** the tower's stages, and the windows and doors of the west, north
and south sides. The cameras of five photographs were worked out from points that LiDAR also
measured; the three of the west front were solved together.

**Left out:** the flat-roofed vestry of 1944 (W. Gray Young, who died in 1962), because its
design may still be in copyright. It stands between the choir vestry and the altar's end.

**Guesses:** the windows of the south transept, the two small transepts and the east end, and
all walls that no open photograph shows.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import Church, disc, lancet
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Walls, rect

#: Where the ridges of nave and transepts cross: the anchor, in the church's own axes.
CROSSING = (1.55, -0.88)
#: Anticlockwise from east to the x axis.
TURN_DEG = -3.6
#: The walls go down to here, because the ground falls 1.6 m towards the east.
FOOT = -2.2
#: Rise over run of all the main roofs.
SLOPE = 1.54
NAVE, RIDGE = -0.88, 11.82
#: The middle of the tower, and the middles of the gables along the north aisle.
TOWER = (-16.45, 4.4)
GABLES = (-12.65, -8.65, -4.7)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e6e3da", 0.8),
    "trim": ("#f1efe8", 0.75),
    "slate": ("#8b8781", 0.85),
    "blue slate": ("#5f6878", 0.8),
    "iron": ("#7a656a", 0.6),
    "copper": ("#a5c4ad", 0.7),
    "door": ("#43342f", 0.7),
    "glass": ("#39414a", 0.3),
    "louvre": ("#b39c90", 0.9),
    "metal": ("#5e5a55", 0.5),
    "gilt": ("#a8763f", 0.5),
}

Plan = list[tuple[float, float]]


def _octagon(x: float, y: float, inner: float) -> Plan:
    """Anticlockwise, with a side to the east. ``inner`` is from the middle to a side."""
    r = inner / math.cos(math.pi / 8)
    ring = [math.pi * (2 * k - 1) / 8 for k in range(8)]
    return [(x + r * math.cos(a), y + r * math.sin(a)) for a in ring]


class _Thatcher:
    def __init__(self, model: Model) -> None:
        self.m, self.k, self.w = model, Church(model, FOOT), Walls(model)

    # -- solids over any convex plan, anticlockwise from above --------------------------

    def block(self, material: str, plan: Plan, z0: float, tops: list[float]) -> None:
        """Upright sides from ``z0`` to a height for each corner (all on one plane)."""
        n = len(plan)
        v: list[Point] = [(x, y, z0) for x, y in plan]
        v += [(x, y, z) for (x, y), z in zip(plan, tops, strict=True)]
        t = [(0, i + 1, i) for i in range(1, n - 1)]
        t += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            t += [(i, j, n + j), (i, n + j, n + i)]
        self.m.add(material, v, t)

    def cap(self, material: str, plan: Plan, z: float, apex: Point) -> None:
        n = len(plan)
        v: list[Point] = [*((x, y, z) for x, y in plan), apex]
        t = [(0, i + 1, i) for i in range(1, n - 1)]
        self.m.add(material, v, [*t, *((i, (i + 1) % n, n) for i in range(n))])

    # -- parts ------------------------------------------------------------------------

    def gabled(self, axis: str, c: float, half: float, ridge: float, lo: float, hi: float, slate: str = "slate", slope: float = SLOPE, inset: float = 0.45, walls: tuple[float, float] | None = None) -> None:  # noqa: E501  # fmt: skip
        """Walls under a pitched roof, with a line of copper along the ridge. ``walls`` is
        where the walls end, if the roof reaches past them."""
        eave = ridge - slope * half
        a, b = walls or (lo, hi)
        self.k.body(axis, c, half, eave, ridge, a - 0.15, b + 0.15, inset, 0.15)
        for s in (1, -1):
            self.m.prism(slate, [(c, ridge - 0.18), (c + s * half, eave - 0.18),
                                 (c + s * half, eave), (c, ridge)], axis, lo, hi)  # fmt: skip
        self.m.prism("copper", [(c - 0.14, ridge - 0.19), (c, ridge - 0.1),
                                (c + 0.14, ridge - 0.19), (c, ridge + 0.03)],
                     axis, lo + 0.05, hi - 0.05)  # fmt: skip

    def verge(self, axis: str, c: float, half: float, ridge: float, end: float, out: int, slope: float = SLOPE) -> None:  # noqa: E501  # fmt: skip
        """The two white boards along the edge of a gable's roof."""
        self.k.coping(axis, c, half, ridge - slope * half, ridge, end - 0.12 * out, end + 0.1 * out,
                      0.08)  # fmt: skip

    def battens(self, axis: str, face: float, out: int, lo: float, hi: float, z0: float, eave: float, middle: float | None = None, slope: float = SLOPE, clear: tuple[tuple[float, float, float, float], ...] = ()) -> None:  # noqa: E501  # fmt: skip
        """The upright boards on a wall. Under a gable they follow the roof up to ``middle``.
        ``clear`` lists (from, to, foot, top) of windows and doors."""
        n = round((hi - lo) / 0.55)
        for i in range(n + 1):
            at = lo + 0.03 + (hi - lo - 0.06) * i / n
            edge = lo if middle is not None and at < middle else hi
            top = eave + (slope * abs(at - edge) if middle is not None else 0.0)
            runs = [(z0, top)]
            for a, b, foot, head in clear:
                if a - 0.05 < at < b + 0.05:
                    runs = [r for q, t in runs for r in ((q, min(t, foot)), (max(q, head), t))]
            for q, t in runs:
                if t - q > 0.25:
                    self.w.plate("trim", rect(0.028, q, t), axis, at, face, out, 0.04)

    def light(self, axis: str, at: float, face: float, out: int, half: float, sill: float, apex: float, material: str = "glass", frame: float = 0.12) -> None:  # noqa: E501  # fmt: skip
        spring = apex - 2 * half * math.sin(math.radians(60))
        self.k.opening(axis, at, face, out, half, sill, spring, material, frame)

    def pair(self, axis: str, at: float, face: float, out: int, half: float, sill: float, apex: float) -> None:  # noqa: E501  # fmt: skip
        """Two pointed lights in one pointed frame."""
        spring = apex - 2 * half * math.sin(math.radians(60))
        self.k.plate("trim", lancet(half + 0.12, sill - 0.1, spring), axis, at, face, out, 0.07)
        for s in (-1, 1):
            part = lancet(half * 0.42, sill, spring + 0.25 * half)
            self.k.plate("glass", part, axis, at + s * half * 0.5, face, out, 0.11)

    def door(self, axis: str, at: float, face: float, out: int, half: float, foot: float, top: float) -> None:  # noqa: E501  # fmt: skip
        self.w.plate("trim", rect(half + 0.12, top, top + 0.14), axis, at, face, out, 0.16)
        self.w.plate("trim", rect(half + 0.09, foot, top), axis, at, face, out, 0.06)
        self.w.plate("door", rect(half, foot, top), axis, at, face, out, 0.09)
        self.w.plate("door", rect(half + 0.2, foot - 0.14, foot), axis, at, face, out, 0.45)

    def cross(self, x: float, y: float, foot: float, size: float) -> None:
        """A gilt cross on a small white block, with its arms across the nave."""
        self.w.box("trim", x - 0.12, x + 0.12, y - 0.12, y + 0.12, foot, foot + 0.35)
        top = foot + 0.35 + size
        self.w.box("gilt", x - 0.04, x + 0.04, y - 0.05, y + 0.05, foot + 0.3, top)
        self.w.box("gilt", x - 0.035, x + 0.035, y - 0.3 * size, y + 0.3 * size, top - 0.42 * size,
                   top - 0.28 * size)  # fmt: skip


def _nave(s: _Thatcher) -> None:
    end, wall = -15.2, -14.87
    s.gabled("x", NAVE, 3.95, RIDGE, end, 1.55, walls=(wall, 1.55))
    s.verge("x", NAVE, 3.95, RIDGE, end, -1)
    s.cross(end + 0.05, NAVE, 11.85, 0.55)
    clear = ((-2.35, 0.35, 3.8, 8.0),)
    s.battens("x", wall, -1, -4.35, 2.2, 3.85, 5.8, NAVE, clear=clear)
    # The west window: four lights, two small roses and one large
    at, face = -1.0, wall
    s.k.plate("trim", lancet(1.45, 3.85, 5.42), "x", at, face, -1, 0.05)
    s.k.plate("trim", lancet(1.26, 3.9, 5.45), "x", at, face, -1, 0.1)
    for y in (-0.87, -0.32, 0.32, 0.87):
        s.k.plate("glass", lancet(0.23, 4.02, 5.55), "x", at + y, face, -1, 0.14)
    for y, z, r in ((-0.58, 6.25, 0.25), (0.58, 6.25, 0.25), (0.0, 6.95, 0.27)):
        s.k.plate("glass", disc(r, z), "x", at + y, face, -1, 0.14)


def _baptistery(s: _Thatcher) -> None:
    """The low room of 1866 and 1891 in front of the nave, with its iron roof."""
    plan = [(-14.8, 2.2), (-17.2, 2.2), (-18.25, 0.45), (-18.25, -2.2), (-17.2, -4.05), (-14.8, -4.05)]  # noqa: E501  # fmt: skip
    eave = [(-14.8, 2.2), (-17.35, 2.2), (-18.5, 0.6), (-18.5, -2.35), (-17.35, -4.05), (-14.8, -4.05)]  # noqa: E501  # fmt: skip
    s.block("wall", plan, FOOT, [2.35] * 6)
    s.cap("iron", eave, 2.32, (-14.85, -0.95, 3.8))
    face = -18.25
    s.w.plate("trim", rect(1.36, 1.3, 1.4), "x", -0.87, face, -1, 0.07)
    s.battens("x", face, -1, -2.2, 0.45, -0.1, 1.3)
    for y in (-0.46, -0.94, -1.42):
        s.light("x", y, face, -1, 0.13, 1.45, 2.14, frame=0.05)


def _south_aisle(s: _Thatcher) -> None:
    c, end, wall = -6.1, -17.12, -16.87
    s.gabled("x", c, 2.42, 7.1, end, -2.4, inset=0.5, walls=(wall, -2.4))
    s.verge("x", c, 2.42, 7.1, end, -1)
    south = c - 1.92
    s.battens("x", wall, -1, south, c + 1.92, 0.0, 3.95, c,
              clear=((-6.9, -5.3, 0.1, 2.6), (-6.85, -5.35, 3.1, 4.7)))  # fmt: skip
    s.k.plate("trim", disc(0.74, 3.9), "x", c, wall, -1, 0.08)
    s.k.plate("glass", disc(0.52, 3.9), "x", c, wall, -1, 0.12)
    for k in range(3):  # the dark triangle of the tracery is drawn as three round lights
        a = math.radians(90 + 120 * k)
        s.k.plate("trim", disc(0.07, 3.9 + 0.3 * math.sin(a)), "x", c + 0.3 * math.cos(a), wall,
                  -1, 0.14)  # fmt: skip
    s.door("x", c, wall, -1, 0.61, 0.3, 2.42)
    s.door("y", -15.68, south, -1, 0.67, 0.38, 2.4)
    s.pair("y", -11.9, south, -1, 0.42, 1.65, 3.15)
    s.light("y", -9.2, south, -1, 0.2, 1.7, 3.1)
    s.pair("y", -6.9, south, -1, 0.42, 1.65, 3.15)
    s.light("y", -4.3, south, -1, 0.2, 1.7, 3.1)
    holes = tuple((x - h, x + h, 1.45, 3.35) for x, h in ((-11.9, 0.6), (-9.2, 0.38), (-6.9, 0.6), (-4.3, 0.38)))  # noqa: E501  # fmt: skip
    s.battens("y", south, -1, wall, -2.5, 0.0, 3.5, clear=((-16.5, -14.9, 0.1, 2.6), *holes))


def _north_aisle(s: _Thatcher) -> None:
    """The aisle that Toxward widened in 1874, with its three gables to the north."""
    s.gabled("x", 4.6, 1.6, 6.97, -14.6, -2.4, "blue slate")
    s.w.box("wall", -14.55, -2.4, 2.0, 10.7, FOOT, 3.7)
    for x in GABLES:
        s.gabled("y", x, 1.98, 7.0, 4.6, 11.1, "blue slate", inset=0.03, walls=(4.6, 10.75))
        s.verge("y", x, 1.95, 7.0, 11.1, 1)
        s.pair("y", x + (0.2 if x == GABLES[2] else 0.0), 10.75, 1, 0.5, 1.62, 4.65)
        s.battens("y", 10.75, 1, x - 1.95, x + 1.95, -0.3, 3.75, x,
                  clear=((x - 0.75, x + 0.95, 1.4, 4.9),))  # fmt: skip
    # The small porch between the aisle and the tower
    c, end, wall = 7.88, -17.25, -16.95
    s.gabled("x", c, 1.54, 5.4, end, -13.3, "blue slate", 1.42, 0.3, (wall, -13.3))
    s.verge("x", c, 1.54, 5.4, end, -1, 1.42)
    s.k.plate("trim", disc(0.42, 3.4), "x", 7.72, wall, -1, 0.08)
    s.k.plate("glass", disc(0.28, 3.4), "x", 7.72, wall, -1, 0.12)
    s.door("x", 7.63, wall, -1, 0.61, 0.28, 2.38)
    s.light("y", -16.0, c + 1.24, 1, 0.12, 1.4, 2.5)
    s.battens("x", wall, -1, c - 1.24, c + 1.24, 0.0, 3.25, c, 1.42,
              ((6.95, 8.35, 0.1, 2.55), (7.25, 8.2, 2.9, 3.9)))  # fmt: skip


def _tower(s: _Thatcher) -> None:
    m, w = s.m, s.w
    x, y = TOWER

    def square(material: str, half: float, z0: float, z1: float) -> None:
        w.box(material, x - half, x + half, y - half, y + half, z0, z1)

    square("wall", 2.2, FOOT, 2.42)
    square("trim", 2.3, 2.38, 2.48)
    square("wall", 2.05, 2.42, 6.6)
    square("trim", 2.17, 6.5, 6.62)
    square("slate", 2.32, 6.62, 6.86)
    for sx in (-1, 1):  # sloping corners between the square and the octagon
        for sy in (-1, 1):
            plan = [(x + sx * a, y + sy * b) for a, b in ((2.3, 2.3), (0.7, 2.3), (0.7, 0.7), (2.3, 0.7))]  # noqa: E501  # fmt: skip
            s.cap("slate", plan if sx * sy > 0 else plan[::-1], 6.8, (x + sx * 1.33, y + sy * 1.33, 7.84))  # noqa: E501  # fmt: skip
    m.tapered("wall", TOWER, [(1.85, 6.8), (1.85, 9.0)], 8)
    m.tapered("trim", TOWER, [(1.93, 8.8), (1.93, 8.98)], 8)
    m.tapered("blue slate", TOWER, [(2.1, 8.95), (1.95, 9.4), (1.65, 10.2), (1.32, 11.7),
                                    (1.02, 13.5), (0.45, 17.3), (0.19, 19.35)], 8)  # fmt: skip
    m.tapered("metal", TOWER, [(0.19, 19.3), (0.16, 19.6), (0.07, 19.85), (0.09, 20.0),
                               (0.02, 20.1)], 8)  # fmt: skip
    m.rod("metal", (x, y, 20.0), (x, y, 21.33), 0.025, 0.02, 6)
    for axis, a, b in (("x", 0.32, 0.02), ("y", 0.02, 0.32)):
        w.box(
            "metal", x - a, x + a, y - b, y + b, *((20.6, 20.65) if axis == "x" else (20.7, 20.75))
        )
    # The sides: faces of the square, then of the octagon
    for axis, mid, across in (("x", y, x), ("y", x, y)):
        for out in (-1, 1):
            octagon = across + 1.85 * out
            s.light(axis, mid, octagon, out, 0.27, 7.25, 8.72, "louvre")
            for z in (7.4, 7.6, 7.8, 8.0, 8.2):
                w.plate("door", rect(0.27, z, z + 0.05), axis, mid, octagon, out, 0.13)
    for turn in (45.0, 135.0, 225.0, 315.0):  # small lights over the sloping corners
        part = Model("light")
        Church(part, 0.0).round_window("x", 0.0, 8.5, 1.85, 1, 0.24, "louvre")
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for solid in part.placed(turn, (-(x * c + y * q), x * q - y * c)).solids:
            m.solids.append(solid)
    face = x - 2.05
    # West: the main door under its gable, a pierced panel and a row of brackets
    low, front = x - 2.2, y + 0.05
    m.prism(
        "wall", [(front - 1.3, 2.4), (front + 1.3, 2.4), (front, 4.45)], "x", face + 0.1, low - 0.05
    )
    for t in (-1, 1):
        m.prism("iron", [(front, 4.45), (front, 4.6), (front + 1.45 * t, 2.42),
                         (front + 1.35 * t, 2.35)], "x", face + 0.1, low - 0.25)  # fmt: skip
    s.k.plate("trim", lancet(0.78, 2.4, 2.45), "x", front, low - 0.05, -1, 0.05)
    s.k.plate("wall", lancet(0.6, 2.42, 2.45), "x", front, low - 0.05, -1, 0.08)
    s.door("x", front, low, -1, 0.78, 0.19, 2.3)
    s.cross(low - 0.1, front, 4.5, 0.4)
    w.plate("trim", rect(1.13, 5.0, 5.33), "x", y - 0.05, face, -1, 0.08)
    for i in range(6):
        w.plate("wall", [(-0.12, 5.17), (0.0, 5.06), (0.12, 5.17), (0.0, 5.28)], "x",
                y - 0.94 + 0.355 * i, face, -1, 0.11)  # fmt: skip
    for axis, mid, wall, out in (("x", y, face, -1), ("y", x, y - 2.05, -1), ("y", x, y + 2.05, 1)):
        w.plate("trim", rect(1.42, 5.62, 5.72), axis, mid, wall, out, 0.1)
        for i in range(4):
            w.plate("trim", rect(0.06, 5.48, 5.64), axis, mid - 1.3 + 0.867 * i, wall, out, 0.13)
        if axis == "y":  # the pointed window with its round light
            s.k.plate("trim", lancet(0.72, 3.75, 3.85), axis, mid, wall, out, 0.06)
            s.k.plate("trim", disc(0.76, 4.0), axis, mid, wall, out, 0.06)
            s.k.plate("glass", disc(0.5, 4.0), axis, mid, wall, out, 0.12)
        hole = ((mid - 1.4, mid + 1.4, 2.4, 5.75),) if axis == "x" else ((mid - 0.9, mid + 0.9, 3.15, 5.1),)  # noqa: E501  # fmt: skip
        s.battens(axis, wall, out, mid - 2.05, mid + 2.05, 2.5, 6.5, clear=hole)
    s.battens("x", low, -1, y - 2.2, y + 2.2, -0.05, 2.38, clear=((y - 1.0, y + 1.1, -1.0, 2.5),))


def _transepts(s: _Thatcher) -> None:
    x, half, ridge = 1.55, 3.95, 11.76
    s.gabled("y", x, half, ridge, -13.05, 13.05, walls=(-12.65, 12.65))
    for out in (-1, 1):
        wall = 12.65 * out
        inner = x - 3.5, x + 3.5
        s.verge("y", x, half, ridge, 13.05 * out, out)
        s.k.plate("trim", lancet(1.3, 2.35, 4.35), "y", x, wall, out, 0.06)
        for d in (-0.6, 0.6):
            s.k.plate("glass", lancet(0.5, 2.45, 5.1), "y", x + d, wall, out, 0.11)
        s.battens("y", wall, out, *inner, 2.7, 5.9, x, clear=((x - 1.5, x + 1.5, 2.6, 6.8),))
    s.cross(x, -12.95, 11.8, 0.55)
    # West of the north transept its wall shows between the aisle and the corner
    s.battens("x", x - 3.5, -1, 10.9, 12.6, -0.4, 5.6)
    # The sloping porch round the north transept
    s.block("slate", [(0.0, 12.6), (7.0, 12.6), (7.0, 14.25), (0.0, 14.25)], 1.75, [2.17, 2.17, 1.83, 1.83])  # noqa: E501  # fmt: skip
    s.w.box("wall", 0.15, 6.85, 12.6, 14.05, FOOT, 1.8)
    s.block("slate", [(5.0, 8.3), (9.95, 8.3), (9.95, 11.35), (5.0, 11.35)], 1.85, [2.98, 2.98, 1.93, 1.93])  # noqa: E501  # fmt: skip
    s.block("slate", [(5.0, 11.3), (7.0, 11.3), (7.0, 12.7), (5.0, 12.7)], 1.85, [2.17] * 4)
    s.w.box("wall", 5.0, 6.85, 11.0, 12.7, FOOT, 1.9)
    s.w.box("wall", 5.0, 9.95, 8.0, 11.2, FOOT, 1.9)
    s.door("x", 13.45, 0.15, -1, 0.42, -0.45, 1.5)
    for at in (1.5, 5.6):
        s.light("y", at, 14.05, 1, 0.1, -0.1, 1.3, frame=0.07)
    # The porch of 1894 on the south transept
    s.block("slate", [(-2.4, -14.25), (5.5, -14.25), (5.5, -13.0), (-2.4, -13.0)], 1.7, [1.82, 1.82, 2.75, 2.75])  # noqa: E501  # fmt: skip
    s.w.box("wall", -2.4, 5.35, -14.05, -12.6, FOOT, 1.8)
    s.gabled("x", -12.5, 1.75, 3.35, -4.3, -2.0, slope=0.84, inset=0.2)


def _chancel(s: _Thatcher) -> None:
    """Moved 5 m east in 1876, with two small transepts and an eight-sided end."""
    end = 13.45
    s.gabled("x", NAVE, 3.95, RIDGE, 1.55, end)
    s.block("wall", _octagon(end, NAVE, 3.55), FOOT, [6.1] * 8)
    s.cap("slate", _octagon(end, NAVE, 3.97), 5.72, (end, NAVE, RIDGE))
    s.w.box("trim", end - 0.05, end + 0.05, NAVE - 0.05, NAVE + 0.05, 11.7, 12.5)
    s.cross(end, NAVE, 12.0, 0.6)
    for turn in (0.0, 45.0, -45.0):
        part = Model("light")
        k = _Thatcher(part)
        k.light("x", 0.0, 3.55, 1, 0.42, 1.6, 4.4)
        c, q = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for solid in part.placed(turn, (-(end * c + NAVE * q), end * q - NAVE * c)).solids:
            s.m.solids.append(solid)
    for side, ridge_at, tip in ((1, 4.45, 8.45), (-1, -6.35, -10.45)):
        s.gabled("x", ridge_at, 1.95, 6.98, 4.6, 12.3)
        near = NAVE + 2.9 * side
        flat = [(4.4, near), (8.3, near), (8.3, ridge_at), (4.4, ridge_at)]
        tops = [7.45, 7.45, 6.98, 6.98]
        if side < 0:
            flat, tops = flat[::-1], tops[::-1]
        s.block("slate", flat, 5.0, tops)
        lo, hi = sorted((ridge_at, tip))
        s.gabled("y", 8.1, 1.98, 7.0, lo, hi, inset=0.2, walls=(max(lo, -10.15), min(hi, 8.25)))
        s.verge("y", 8.1, 1.98, 7.0, tip, side)
        if side < 0:
            wall = -10.15
            s.pair("y", 8.1, wall, -1, 0.55, 1.6, 4.4)
            s.battens("y", wall, -1, 6.32, 9.88, -0.8, 4.0, 8.1, clear=((7.3, 8.9, 1.4, 4.7),))
    s.pair("y", 11.1, -7.85, -1, 0.42, 1.6, 3.2)


def _vestries(s: _Thatcher) -> None:
    # The choir's, of 1882 to 1883
    s.gabled("x", 8.73, 2.72, 5.72, 9.95, 17.4, slope=1.38, inset=0.35, walls=(9.95, 17.1))
    s.verge("x", 8.73, 2.72, 5.72, 17.4, 1, 1.38)
    s.pair("x", 8.73, 17.1, 1, 0.45, 0.6, 2.4)
    # The clergy's, with eight sides, and the passage to it with the porch of 1883
    x, y = 14.6, -7.5
    s.block("wall", _octagon(x, y, 1.95), FOOT, [2.1] * 8)
    s.cap("slate", _octagon(x, y, 2.3), 1.85, (x, y, 5.3))
    s.w.box("wall", 10.0, 13.0, -8.2, -5.0, FOOT, 2.3)
    s.w.box("slate", 10.0, 13.0, -8.3, -4.9, 2.3, 2.45)
    s.block("slate", [(9.8, -9.95), (12.0, -9.95), (12.0, -8.2), (9.8, -8.2)], 1.6, [3.85, 1.7, 1.7, 3.85])  # noqa: E501  # fmt: skip
    s.w.box("wall", 9.8, 11.75, -9.8, -8.1, FOOT, 1.7)


def build() -> Model:
    """The church on the map grid, with the crossing and the anchor height at 0."""
    s = _Thatcher(Model("old_st_pauls_wellington"))
    _nave(s)
    _baptistery(s)
    _south_aisle(s)
    _north_aisle(s)
    _tower(s)
    _transepts(s)
    _chancel(s)
    _vestries(s)
    return s.m.placed(TURN_DEG, CROSSING)
