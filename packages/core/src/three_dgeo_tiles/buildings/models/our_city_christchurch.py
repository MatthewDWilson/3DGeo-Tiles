# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Municipal Chambers of Christchurch, known as Our City Ōtautahi (Samuel Hurst
Seager, 1886 to 1887).

The record beside this file (``our_city_christchurch.json``) gives the sources, the rights and
the position.

x runs along the south front (Worcester Street) from west to east, and y runs from that front
to the back. The heights are those of the survey until the end, where they become metres above
the anchor.

**Measured** in the open Christchurch LiDAR of 2020 and the surface model of 2024: the roofs,
their ridges and valleys, the gutters, and the ground.

**Measured from photographs:** the walls, windows, doors, gables, chimneys, bay windows, the
turret and its spire. The cameras of six photographs were worked out together. LiDAR gives
their scale: the ridges above, and the ground at the feet of the walls below.

**Judged by eye:** the depth of mouldings and frames, and how far the low rooms at the back
reach.

**Not seen in any open photograph:** the west side, which is a plain wall here, with the
courses of the south front carried round.

**Simplified or left out:** the two figures on the south front are plain shapes. The patterned
panels are one colour. The windows are nearly flush with the wall. The carving, the stone
beasts at the east door, the iron gates, the ridge tiles and the notices are left out.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, bow, rect

#: The ground's height in the survey, on the pavement of Oxford Terrace.
DATUM = 3.75
#: Degrees anticlockwise from the model's x axis to the grid's east.
TURN = 0.5
#: The middle of the building, which is the anchor.
CENTRE = (0.0, 1.0)

MATERIALS: dict[str, tuple[str, float]] = {
    "brick": ("#7a453b", 0.9),
    "mould": ("#54342f", 0.9),
    "weave": ("#9b6a50", 0.9),
    "ochre": ("#cdb48c", 0.85),
    "stone": ("#d8d1c0", 0.8),
    "terracotta": ("#a4603e", 0.85),
    "basalt": ("#63625f", 0.85),
    "tile": ("#7d4a3e", 0.85),
    "ridge": ("#96523b", 0.8),
    "iron_roof": ("#a05448", 0.7),
    "valley": ("#5b5f63", 0.6),
    "glass": ("#39434e", 0.25),
    "sash": ("#e8e5dc", 0.6),
    "gutter": ("#6e332b", 0.6),
    "paving": ("#8f8d89", 0.9),
}

#: The west wing: its west and east walls, its south and north walls, and the ridge.
WEST, WING, SOUTH, WING_N, RIDGE = -10.15, 0.02, -9.01, 5.95, (-5.05, 18.85)
#: The east front, the gable at its north end, and the north wall.
EAST, GABLE_E, NORTH = 10.22, 10.3, 10.99
#: The middle of the gable at the north end of the east front.
GABLE_Y = 8.24
#: The wall behind the balcony, and the wall in front of it.
INNER, LOGGIA = -6.3, -7.85
#: The turret: its middle, and half its width between opposite faces.
TURRET, HALF = (8.43, -7.11), 1.71
#: How deep the walls reach into the ground.
FOOT = 3.3

Plan = list[tuple[float, float]]


def _loft(m: Model, material: str, rings: list[tuple[Plan, float]], apex: Point | None = None) -> None:  # noqa: E501  # fmt: skip
    """A solid through convex plans with the same number of corners, one above the other, each
    anticlockwise from above. With ``apex`` it ends in a point."""
    n = len(rings[0][0])
    v: list[Point] = [(x, y, z) for plan, z in rings for x, y in plan]
    tris = [(0, k + 1, k) for k in range(1, n - 1)]
    for r in range(len(rings) - 1):
        for k in range(n):
            a, b = r * n + k, r * n + (k + 1) % n
            tris += [(a, b, b + n), (a, b + n, a + n)]
    top = (len(rings) - 1) * n
    if apex is None:
        tris += [(top, top + k, top + k + 1) for k in range(1, n - 1)]
    else:
        v.append(apex)
        tris += [(top + k, top + (k + 1) % n, top + n) for k in range(n)]
    m.add(material, v, tris)


def _octagon(half: float) -> Plan:
    r = half / math.cos(math.pi / 8)
    ring = [math.pi / 8 + math.pi / 4 * k for k in range(8)]
    return [(TURRET[0] + r * math.cos(a), TURRET[1] + r * math.sin(a)) for a in ring]


class _Side(Boarded):
    """One side of the building. y = 0 is the wall."""

    def window(self, x0: float, x1: float, z0: float, z1: float, lights: int, bars: tuple[tuple[float, float], ...], top: float = 0.2, wide: float = 0.0, post: float = 0.14) -> None:  # type: ignore[override]  # noqa: E501  # fmt: skip
        """Lights side by side in a stone frame. ``bars``: the stone bars across, as bottom and
        top. ``wide``: how far the lintel and the sill pass the frame."""
        side = 0.12
        self.strip("stone", x0, x1, z0, z1, 0.04)
        self.box("stone", x0 - wide, x1 + wide, -0.09, 0.1, z1 - top, z1)
        self.box("stone", x0 - wide * 0.6, x1 + wide * 0.6, -0.14, 0.1, z0, z0 + 0.2)
        step = (x1 - x0 - 2 * side + post) / lights
        rows = [z0 + 0.2, *(z for bar in bars for z in bar), z1 - top]
        for k in range(lights):
            a = x0 + side + k * step
            for lo, hi in zip(rows[::2], rows[1::2], strict=True):
                self.strip("glass", a, a + step - post, lo, hi, 0.05)
            self.strip("sash", a, a + step - post, rows[0], rows[0] + 0.07, 0.06)
        for lo, hi in bars:
            self.box("stone", x0 - wide, x1 + wide, -0.12, 0.1, lo, hi)

    def ring(self, x: float, inner: Section, outer: Section, out: float = 0.04) -> None:
        """A band between two curves with the same number of points."""
        for k in range(len(inner) - 1):
            part = [inner[k], outer[k], outer[k + 1], inner[k + 1]]
            self.on("mould", part, x, out, 0.2)

    def ring_of(self, material: str, x: float, inner: Section, half: float, top: float) -> None:
        """The wall round an arch, up to a straight top."""
        n = len(inner) - 1
        for k in range(n):
            (a, za), (b, zb) = inner[k], inner[k + 1]
            p, q = half * (1 - 2 * k / n), half * (1 - 2 * (k + 1) / n)
            self.on(material, [(b, zb), (a, za), (p, top), (q, top)], x, 0.12, 0.2)

    def lunette(self, x: float, half: float, z: float, rise: float, wide: float = 0.2, steps: int = 8) -> None:  # noqa: E501  # fmt: skip
        """The patterned half circle over a window, with its arch."""
        inner = bow(half, rise, z, steps)
        self.flat("weave", inner, x, 0.03)
        self.ring(x, inner, bow(half + wide, rise + wide, z, steps))

    def studs(self, x0: float, x1: float, z: float, n: int, w: float = 0.06, h: float = 0.08) -> None:  # noqa: E501  # fmt: skip
        """A row of pale bricks set on their corners."""
        for k in range(n):
            x = x0 + (x1 - x0) * k / max(1, n - 1)
            self.flat("ochre", [(-w, z), (0.0, z - h), (w, z), (0.0, z + h)], x, 0.025, 0.1)

    def course(self, x0: float, x1: float, z0: float, z1: float, out: float = 0.09) -> None:
        self.box("mould", x0, x1, -out, 0.1, z0, z1)

    def eaves(self, x0: float, x1: float, low: float = 11.2) -> None:
        """The brackets under the gutter, as two courses."""
        self.course(x0, x1, low, low + 0.14, 0.06)
        self.course(x0, x1, low + 0.14, low + 0.28, 0.14)

    def coping(self, a: tuple[float, float], b: tuple[float, float], thick: float = 0.12) -> None:
        """Dark bricks along the slope of a gable, from its foot ``a`` to its head ``b``."""
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        u, w = -(b[1] - a[1]) / d * thick, (b[0] - a[0]) / d * thick
        if w < 0:
            u, w = -u, -w
        self.on("mould", [a, b, (b[0] + u, b[1] + w), (a[0] + u, a[1] + w)], 0.0, 0.1, 0.55)


def _wing_gable(s: _Side, x: float) -> None:
    """The stepped gable of the west wing, with its middle at ``x``."""
    s.box("brick", x - 5.04, x + 5.05, 0.0, 0.45, FOOT, 13.56)
    for f in (-1, 1):
        a, b = sorted((x + f * 4.73, x + f * 5.26))
        s.box("mould", a, b, -0.08, 0.5, 13.31, 13.72)
        s.coping((x + f * 4.73, 13.56), (x + f * 2.75, 16.15))
        s.coping((x + f * 2.34, 16.58), (x + f * 0.68, 18.7))
    s.on("brick", [(-4.73, 13.56), (4.73, 13.56), (2.75, 16.15), (-2.75, 16.15)], x, 0.0, 0.45)
    s.box("brick", x - 2.75, x + 2.75, 0.0, 0.45, 16.13, 16.59)
    s.box("mould", x - 2.75, x - 2.3, -0.06, 0.5, 16.47, 16.61)
    s.box("mould", x + 2.3, x + 2.75, -0.06, 0.5, 16.47, 16.61)
    s.on("brick", [(-2.34, 16.58), (2.34, 16.58), (0.68, 18.7), (-0.68, 18.7)], x, 0.0, 0.45)


def _south_gable() -> _Side:
    s = _Side("south")
    x = -5.02
    _wing_gable(s, x)
    s.box("brick", x - 0.68, x + 0.68, -0.04, 0.55, 18.65, 19.32)
    s.box("stone", x - 0.76, x + 0.76, -0.14, 0.65, 19.32, 19.57)
    s.on("stone", bow(0.66, 0.5, 19.57, 8), x, 0.08, 0.65)
    s.studs(x - 0.35, x + 0.35, 18.95, 3)
    s.studs(x - 1.1, x + 1.1, 17.87, 9, 0.05, 0.06)
    s.strip("ochre", x - 1.3, x + 1.3, 17.67, 17.73, 0.02)
    s.studs(x - 2.56, x + 2.56, 16.21, 22, 0.04, 0.09)
    for f in (-1, 1):
        s.studs(x + f * 2.71, x + f * 4.93, 13.5, 7, 0.11, 0.05)
    # The great window.
    s.box("stone", x - 2.5, x + 2.5, -0.1, 0.1, 9.76, 9.9)
    s.strip("stone", x - 2.5, x + 2.5, 9.9, 14.12, 0.04)
    for a, b in ((-2.37, -1.36), (-1.22, -0.19), (0.19, 1.21), (1.38, 2.39)):
        for lo, hi in ((9.9, 11.61), (11.75, 12.78), (12.88, 13.56)):
            s.strip("glass", x + a, x + b, lo, hi, 0.05)
        s.flat("glass", [(a, 13.56), (b, 13.56), (b - 0.2, 13.8), (a + 0.2, 13.8)], x, 0.05)
    s.box("stone", x - 0.19, x + 0.19, -0.1, 0.1, 9.9, 13.96)
    s.ring(x, bow(2.45, 1.32, 14.15, 14), bow(2.81, 1.66, 14.12, 14))
    for z, n, half in ((14.28, 13, 2.22), (14.55, 11, 2.07), (14.8, 10, 1.87), (15.04, 7, 1.45), (15.27, 4, 0.8)):  # noqa: E501  # fmt: skip
        s.studs(x - half, x + half, z, n)
    # The figures in their niches.
    for at in (x - 3.83, x + 3.85):
        s.flat("mould", [(-0.36, 10.89), (0.36, 10.89), *bow(0.36, 0.36, 12.28, 6)], at, 0.02)
        s.ring(at, bow(0.36, 0.36, 12.28, 6), bow(0.55, 0.55, 12.28, 6))
        for z0, z1, h0, h1 in ((10.28, 10.5, 0.06, 0.2), (10.5, 10.74, 0.24, 0.32), (10.74, 10.89, 0.4, 0.4)):  # noqa: E501  # fmt: skip
            _loft(s.m, "stone", [([(at - h, 0.05), (at - h, -h), (at + h, -h), (at + h, 0.05)], z) for h, z in ((h0, z0), (h1, z1))])  # noqa: E501  # fmt: skip
        figure = [(0.2, 10.89), (0.17, 11.39), (0.19, 12.03), (0.07, 12.23), (0.11, 12.38), (0.05, 12.55)]  # noqa: E501  # fmt: skip
        s.m.tapered("terracotta", (at, -0.16), figure, 6)
    s.course(x - 5.04, x + 5.05, 9.58, 9.75)
    s.strip("weave", x - 4.88, x + 4.88, 9.36, 9.56, 0.02)
    # The ground floor.
    s.strip("stone", x - 2.48, x + 2.46, 5.85, 9.24, 0.04)
    s.box("stone", x - 2.56, x + 2.52, -0.14, 0.1, 5.65, 5.85)
    for a, b in ((-2.19, -1.37), (-1.05, -0.19), (0.32, 1.21), (1.51, 2.36)):
        s.strip("weave", x + a, x + b, 8.38, 9.14, 0.05)
        s.strip("glass", x + a, x + b, 7.43, 8.04, 0.05)
        s.strip("glass", x + a, x + b, 5.95, 7.28, 0.05)
        s.strip("sash", x + a, x + b, 6.61, 6.67, 0.06)
    s.box("stone", x - 2.52, x + 2.5, -0.12, 0.1, 7.28, 7.43)
    for at in (x - 3.8, x + 3.82):
        s.window(at - 0.49, at + 0.49, 5.65, 8.28, 1, ((7.28, 7.41),))
        s.lunette(at, 0.43, 8.28, 0.33, 0.28)
    s.course(x - 5.04, x + 5.05, 5.51, 5.63)
    s.box("brick", x - 5.04, x + 5.05, -0.06, 0.1, FOOT, 4.55)
    return s


def _east_front() -> _Side:
    """The Oxford Terrace front: part x is y."""
    s = _Side("east")
    lo, hi = -5.63, 5.3
    for u0, u1, v0, v1 in ((-3.57, -2.11, -3.49, -2.15), (3.08, 4.44, 2.99, 4.29)):
        s.window(u0, u1, 9.06, 11.37, 2, ((10.46, 10.59),), 0.22, 0.12)
        s.window(v0, v1, 5.15, 7.73, 2, ((6.77, 6.89),), 0.18)
        s.lunette((v0 + v1) / 2, (v1 - v0) / 2 - 0.02, 7.73, 0.52, 0.3)
    for a, b in ((lo, -3.75), (-1.92, -0.7), (1.84, 2.86), (4.64, hi)):
        s.strip("ochre", a, b, 11.29, 11.35, 0.02)
        s.strip("ochre", a, b, 11.13, 11.19, 0.02)
        s.strip("ochre", a, b, 10.42, 10.66, 0.015)
        s.studs(a + 0.15, b - 0.15, 10.54, max(2, round((b - a) / 0.35)), 0.05, 0.07)
    for a, b in ((lo, -0.7), (1.84, hi)):
        s.course(a, b, 8.88, 9.04)
        s.studs(a + 0.2, b - 0.2, 8.74, round((b - a) / 0.42))
        s.course(a, b, 5.03, 5.16)
        s.eaves(a, b)
        s.box("brick", a, b, -0.06, 0.1, FOOT, 4.55)
    s.box("gutter", lo, hi, -0.22, 0.05, 12.14, 12.26)
    for x in (-4.54, 5.05):
        s.box("gutter", x - 0.05, x + 0.05, -0.13, 0.05, FOOT, 12.14)
    _door(s, 0.53)
    _oriel(s, 0.57)
    _stone_dormer(s, 0.5)
    return s


def _door(s: _Side, x: float) -> None:
    """The dark stone doorway under the bay window."""
    spring = 5.93
    s.flat("glass", [(-0.8, 4.35), (0.8, 4.35), *bow(0.8, 0.8, spring, 10)], x, 0.02)
    s.ring_of("basalt", x, bow(0.8, 0.8, spring, 10), 1.12, 7.08)
    for f in (-1, 1):
        a, b = sorted((x + f * 0.8, x + f * 1.2))
        s.box("basalt", a, b, -0.16, 0.1, FOOT, spring)
        s.box("basalt", a - 0.05, b + 0.05, -0.24, 0.1, FOOT, 4.89)
        s.box("basalt", a - 0.05, b + 0.05, -0.26, 0.1, 5.8, 6.0)
        s.box("basalt", a + 0.05, b - 0.05, -0.3, 0.1, 6.0, 6.86)
        s.box("basalt", a - 0.04, b + 0.04, -0.4, 0.1, 6.86, 7.02)
    s.box("basalt", x - 0.75, x + 0.75, -0.24, 0.1, 7.04, 7.18)
    for k in range(3):
        s.box("paving", x - 0.79, x + 0.79, -0.12 - 0.2 * k, 0.1 - 0.2 * k, FOOT, 4.3 - 0.17 * k)


def _bay(x: float, wall: float, front: float, out: float) -> Plan:
    """The plan of a bay window with slanting sides."""
    return [(x - wall, 0.1), (x - wall, 0.0), (x - front, -out), (x + front, -out), (x + wall, 0.0), (x + wall, 0.1)]  # noqa: E501  # fmt: skip


def _faces(x: float, wall: float, front: float, out: float) -> list[tuple[float, float, tuple[float, float]]]:  # noqa: E501  # fmt: skip
    """The three faces of a bay window: half the width, the turn and the middle of each."""
    side = math.hypot(wall - front, out)
    lean = math.degrees(math.atan2(out, wall - front))
    mid, back = (wall + front) / 2, -out / 2
    return [(side / 2, -lean, (x - mid, back)), (front, 0.0, (x, -out)), (side / 2, lean, (x + mid, back))]  # noqa: E501  # fmt: skip


def _oriel(s: _Side, x: float) -> None:
    """The white stone bay over the east door."""
    wall, front, out = 1.24, 0.67, 0.57
    _loft(s.m, "stone", [(_bay(x, wall, front, out), 7.9), (_bay(x, wall, front, out), 11.31)])
    _loft(s.m, "stone", [(_bay(x, 0.85, 0.5, 0.12), 7.18), (_bay(x, 0.95, 0.6, 0.3), 7.46), (_bay(x, 1.12, 0.62, 0.42), 7.8), (_bay(x, wall, front, out), 7.91)])  # noqa: E501  # fmt: skip
    for z0, z1, more in ((8.19, 8.31, 0.08), (9.08, 9.21, 0.1), (11.31, 11.52, 0.13)):
        plan = _bay(x, wall + more, front + more * 0.6, out + more)
        _loft(s.m, "stone", [(plan, z0), (plan, z1)])
    for half, turn, at in _faces(x, wall, front, out):
        p = _Side("face")
        lights = [(-half + 0.13, -0.05), (0.05, half - 0.13)] if turn == 0 else [(-half + 0.18, half - 0.18)]  # noqa: E501  # fmt: skip
        for a, b in lights:
            p.strip("glass", a, b, 9.28, 10.5, 0.015, 0.05)
            p.strip("glass", a, b, 10.64, 11.17, 0.015, 0.05)
            p.flat("sash", rect(0.14, 8.51, 8.84), (a + b) / 2, 0.02, 0.05)
        p.box("stone", -half, half, -0.05, 0.05, 10.5, 10.64)
        s.put(p, turn, at)
    # Its roof of stone, and the gable in front.
    _loft(s.m, "stone", [(_bay(x, wall + 0.1, front + 0.06, out + 0.1), 11.5), (_bay(x, 0.75, 0.4, 0.12), 12.08)])  # noqa: E501  # fmt: skip
    s.on("stone", [(-front - 0.04, 11.5), (front + 0.04, 11.5), (0.0, 12.12)], x, out + 0.12, 0.6)
    s.box("stone", x - 1.2, x + 1.2, -0.12, 0.1, 11.5, 12.45)


def _stone_dormer(s: _Side, x: float) -> None:
    """The white stone window in the roof above the bay."""
    s.box("stone", x - 0.76, x + 0.76, -0.1, 0.25, 12.39, 14.02)
    s.strip("glass", x - 0.42, x + 0.42, 12.69, 13.64, 0.11, 0.05)
    s.strip("sash", x - 0.03, x + 0.03, 12.69, 13.64, 0.12, 0.05)
    s.strip("sash", x - 0.42, x + 0.42, 13.14, 13.2, 0.12, 0.05)
    s.box("stone", x - 0.84, x + 0.84, -0.18, 0.25, 13.97, 14.13)
    s.on("stone", [(-0.55, 14.13), (0.55, 14.13), (0.27, 14.76), (-0.27, 14.76)], x, 0.08, 0.3)
    s.on("stone", [(-0.38, 14.74), (0.38, 14.74), *bow(0.33, 0.27, 14.84, 6)], x, 0.12, 0.35)
    for f in (-1, 1):
        s.on("stone", [(f * 0.76, 12.39), (f * 1.2, 12.39), (f * 0.92, 12.79), (f * 0.76, 13.38)], x, 0.02, 0.2)  # noqa: E501  # fmt: skip
        s.m.tapered("stone", (x + f * 0.72, -0.02), [(0.1, 14.13), (0.05, 14.27), (0.11, 14.42), (0.03, 14.61)], 6)  # noqa: E501  # fmt: skip
    s.box("tile", x - 0.75, x + 0.75, 0.2, 1.5, 12.2, 13.97)
    s.on("tile", [(-0.84, 13.87), (0.84, 13.87), (0.0, 14.66)], x, -0.24, 1.95)


def _east_gable() -> _Side:
    """The gable at the north end of the east front: part x is y."""
    s = _Side("gable")
    x = GABLE_Y
    s.box("brick", x - 2.95, x + 2.95, 0.0, 0.4, FOOT, 12.75)
    s.on("brick", [(-2.9, 12.7), (2.9, 12.7), (0.75, 15.87), (-0.75, 15.87)], x, 0.0, 0.4)
    for f in (-1, 1):
        a, b = sorted((x + f * 2.75, x + f * 3.12))
        s.box("mould", a, b, -0.08, 0.5, 12.55, 13.01)
        s.coping((x + f * 2.75, 12.92), (x + f * 0.72, 15.92))
    s.box("mould", x - 0.72, x + 0.72, -0.08, 0.5, 15.84, 16.01)
    s.on("brick", [(-0.6, 16.01), (0.6, 16.01), (0.35, 16.33), (-0.35, 16.33)], x, 0.02, 0.4)
    s.box("stone", x - 0.24, x + 0.24, -0.06, 0.42, 16.33, 16.57)
    urn = [(0.18, 16.57), (0.07, 16.67), (0.19, 16.87), (0.04, 17.12)]
    s.m.tapered("stone", (x, 0.18), urn, 6)
    s.studs(x - 0.75, x + 0.75, 15.42, 5)
    s.studs(x - 0.5, x + 0.5, 15.67, 3)
    s.window(x - 0.53, x + 0.53, 12.73, 14.15, 2, ((13.64, 13.74),), 0.14, 0.05)
    s.lunette(x, 0.48, 14.15, 0.34, 0.26)
    s.window(x - 1.21, x + 1.19, 9.05, 11.34, 3, ((10.47, 10.6),), 0.22, 0.03)
    s.lunette(x, 1.16, 11.34, 0.52, 0.22, 10)
    s.window(x - 1.24, x + 1.1, 5.17, 7.68, 3, ((6.76, 6.89),), 0.18, 0.03)
    for k in range(3):
        a = x - 1.16 + k * 0.76
        s.strip("weave", a, a + 0.68, 7.72, 8.53, 0.03)
    s.box("stone", x - 1.24, x + 1.1, -0.06, 0.1, 8.53, 8.63)
    for a, b in ((x - 2.95, x - 1.3), (x + 1.3, x + 2.95)):
        s.strip("ochre", a, b, 11.28, 11.34, 0.02)
        s.strip("ochre", a, b, 11.13, 11.19, 0.02)
        s.studs(a + 0.15, b - 0.15, 8.71, 4)
    s.course(x - 2.95, x + 2.95, 8.85, 9.01)
    s.course(x - 2.95, x + 2.95, 4.99, 5.12)
    s.box("brick", x - 2.95, x + 2.95, -0.06, 0.1, FOOT, 4.55)
    return s


def _north_wall() -> _Side:
    """The back of the north range. Part x is -x, because the wall is seen from behind."""
    s = _Side("north")
    lo, hi = -6.35, 2.15
    for a, b in ((0.02, 1.36), (-2.46, -1.16), (-4.88, -3.6)):
        s.window(a, b, 8.97, 11.2, 2, ((10.35, 10.48),), 0.22, 0.1)
    s.window(-6.42, -5.5, 8.67, 11.2, 1, ((10.35, 10.48),), 0.2)
    for x in (0.16, -3.18):
        s.window(x - 1.22, x + 1.22, 5.19, 7.68, 3, ((6.7, 6.83),), 0.18)
        s.lunette(x, 1.18, 7.68, 0.7, 0.26, 10)
    s.course(-10.22, -8.75, 8.77, 8.93)
    s.course(lo, hi, 8.77, 8.93)
    s.course(-10.22, -8.75, 4.88, 5.01)
    s.course(lo, hi, 4.88, 5.01)
    s.eaves(-10.22, -8.75)
    s.eaves(lo, hi)
    for a, b in ((-10.22, -8.75), (-5.4, -5.0), (-3.48, -2.58), (-1.04, -0.1), (1.48, hi)):
        s.strip("ochre", a, b, 11.12, 11.18, 0.02)
        s.strip("ochre", a, b, 10.39, 10.49, 0.02)
    s.box("gutter", -10.22, hi, -0.24, 0.05, 12.08, 12.2)
    # The chimney on the outside of the wall.
    s.box("brick", -8.73, -6.4, -0.23, 0.1, FOOT, 11.64)
    slope = [([(a, 0.1), (a, -0.23), (b, -0.23), (b, 0.1)], z) for a, b, z in ((-8.73, -6.4, 11.64), (-8.07, -6.76, 13.42))]  # noqa: E501  # fmt: skip
    _loft(s.m, "brick", slope)
    s.box("brick", -8.07, -6.76, -0.23, 0.45, 13.42, 16.68)
    for a in (-7.95, -7.5, -7.06):
        s.box("brick", a, a + 0.18, -0.3, 0.1, 13.52, 16.48)
    s.box("mould", -8.12, -6.71, -0.28, 0.5, 16.68, 16.93)
    _pots(s, [(x, 0.13) for x in (-7.9, -7.57, -7.24, -6.91)], 16.93)
    p = _Side("slit")
    p.window(-8.1, -7.48, 5.66, 7.78, 1, ((7.14, 7.22),), 0.12)
    s.put(p, 0.0, (0.0, -0.23))
    # Two flat-topped windows in the roof.
    for a, b in ((-1.95, 0.8), (-5.8, -3.4)):
        s.box("sash", a, b, 0.22, 0.6, 12.43, 13.71)
        for k in range(3):
            x = a + (b - a) * (k + 0.5) / 3
            s.strip("glass", x - 0.27, x + 0.27, 12.75, 13.52, -0.21, 0.35)
            s.strip("sash", x - 0.02, x + 0.02, 12.75, 13.52, -0.2, 0.3)
        s.m.prism("tile", [(0.05, 13.67), (1.9, 14.72), (1.9, 12.13), (0.5, 12.73), (0.3, 13.67)], "x", a - 0.08, b + 0.08)  # noqa: E501  # fmt: skip
    return s


def _pots(s: _Side, places: list[tuple[float, float]], z: float) -> None:
    for x, y in places:
        s.m.tapered("ridge", (x, y), [(0.14, z - 0.05), (0.11, z + 0.34)], 6)


def _low_course(s: _Side, x0: float, x1: float, high: bool) -> None:
    """The courses of the south front, carried along another wall."""
    s.course(x0, x1, 9.58, 9.75)
    s.course(x0, x1, 5.51, 5.63)
    s.box("brick", x0, x1, -0.06, 0.1, FOOT, 4.55)
    if high:
        s.box("gutter", x0, x1, -0.27, 0.1, 12.2, 12.34)


def _turret(s: _Side) -> None:
    """The eight-sided corner turret with its spire."""
    m = s.m
    _loft(m, "brick", [(_octagon(HALF), FOOT), (_octagon(HALF), 15.26)])
    for z0, z1, more, material in ((FOOT, 4.55, 0.06, "brick"), (5.03, 5.15, 0.09, "mould"), (8.82, 9.0, 0.1, "mould"), (11.61, 11.99, 0.11, "mould"), (11.99, 12.24, 0.05, "brick"), (14.35, 14.59, 0.03, "stone"), (15.12, 15.24, 0.06, "mould")):  # noqa: E501  # fmt: skip
        _loft(m, material, [(_octagon(HALF + more), z0), (_octagon(HALF + more), z1)])
    _loft(m, "mould", [(_octagon(HALF + 0.06), 15.24), (_octagon(HALF + 0.28), 15.64)])
    _loft(m, "gutter", [(_octagon(HALF + 0.34), 15.62), (_octagon(HALF + 0.36), 15.74)])
    spire = [(HALF + 0.27, 15.72), (HALF - 0.14, 16.4), (0.2, 20.77), (0.11, 21.01)]
    _loft(m, "tile", [(_octagon(h), z) for h, z in spire])
    finial = [(0.15, 20.93), (0.05, 21.41), (0.12, 21.53), (0.04, 21.63), (0.09, 21.81), (0.02, 22.14)]  # noqa: E501  # fmt: skip
    m.tapered("mould", TURRET, finial, 6)
    for k in range(8):
        turn = 45.0 * k - 45.0
        a = math.radians(turn - 90.0)
        p = _Side("face")
        for x in (-0.42, 0.0, 0.42):
            p.strip("terracotta", x - 0.16, x + 0.16, 14.69, 15.04, 0.02, 0.1)
        if k < 4:
            p.window(-0.44, 0.44, 12.35, 14.39, 1, ((13.66, 13.78),), 0.05, 0.1)
            p.window(-0.44, 0.44, 9.02, 11.42, 1, ((10.52, 10.64),), 0.22, 0.14)
            p.window(-0.4, 0.4, 5.19, 7.69, 1, ((6.8, 6.91),), 0.17, 0.06)
            p.lunette(0.0, 0.36, 7.69, 0.42, 0.22, 6)
            p.strip("ochre", -0.55, 0.55, 8.44, 8.7, 0.02, 0.1)
        s.put(p, turn, (TURRET[0] + HALF * math.cos(a), TURRET[1] + HALF * math.sin(a)))


def _stair(s: _Side) -> None:
    """The half-round stair between the great gable and the balcony."""
    m = s.m
    plan: Plan = [(-0.2, -8.83), (1.45, -8.83), (2.32, LOGGIA + 0.05), (2.32, INNER), (-0.2, INNER)]

    def wider(d: float) -> Plan:
        return [(-0.2, -8.83 - d), (1.45 + d * 0.4, -8.83 - d), (2.32 + d, LOGGIA + 0.05 - d * 0.4), (2.32 + d, INNER), (-0.2, INNER)]  # noqa: E501  # fmt: skip

    _loft(m, "brick", [(plan, FOOT), (plan, 12.23)])
    for z0, z1, more, material in ((FOOT, 4.55, 0.06, "brick"), (11.17, 11.39, 0.03, "stone"), (11.59, 11.88, 0.09, "mould"), (12.18, 12.3, 0.2, "gutter")):  # noqa: E501  # fmt: skip
        _loft(m, material, [(wider(more), z0), (wider(more), z1)])
    _loft(m, "tile", [(wider(0.16), 12.28)], (0.6, -7.1, 14.56))
    m.tapered("ridge", (0.6, -7.1), [(0.12, 14.36), (0.05, 14.66), (0.12, 14.86), (0.03, 15.08)], 4)
    p = _Side("face")
    p.window(0.33, 1.13, 6.6, 9.7, 1, ((8.07, 8.21), (8.91, 9.04)), 0.14, 0.06)
    p.lunette(0.73, 0.34, 9.7, 0.3, 0.18, 6)
    s.put(p, 0.0, (0.0, -8.83))
    dx, dy = 0.87, 1.03
    q = _Side("face")
    q.window(-0.4, 0.4, 7.4, 10.63, 1, ((8.93, 9.06), (9.72, 9.86)), 0.2, 0.08)
    s.put(q, math.degrees(math.atan2(dy, dx)), (1.885, -8.315))


def _loggia(s: _Side) -> None:
    """The entrance arches on Worcester Street, the balcony over them and the row of windows
    under the roof."""
    p = _Side("loggia")
    left, right, deep = 2.32, 6.82, 0.42
    # The wall over the arches and round the great arch.
    for x, r, spring, top in ((3.44, 0.94, 6.56, 7.94), (5.74, 0.935, 6.56, 7.94), (4.6, 1.915, 9.05, 12.23)):  # noqa: E501  # fmt: skip
        curve = bow(r, r, spring, 12)
        for (a, za), (b, zb) in pairwise(curve):
            p.on("brick", [(b, zb), (a, za), (a, top), (b, top)], x, 0.0, deep)
        p.ring(x, curve, bow(r + 0.25, r + 0.25, spring, 12), 0.05)
    for a, b, z0, z1 in ((left, 2.51, FOOT, 7.94), (4.37, 4.82, 6.56, 7.94), (6.67, right, FOOT, 7.94), (left, 2.71, 7.94, 12.23), (6.5, right, 7.94, 12.23)):  # noqa: E501  # fmt: skip
        p.box("brick", a, b, 0.0, deep, z0, z1)
    p.m.tapered("basalt", (4.59, 0.21), [(0.17, 4.5), (0.15, 6.07), (0.25, 6.32), (0.27, 6.56)], 8)
    for a, b in ((left, 2.67), (6.53, right)):
        p.box("basalt", a, b, -0.1, deep + 0.05, 6.12, 6.56)
    p.box("brick", left, right, 0.0, deep, 7.89, 8.29)
    p.studs(left + 0.2, right - 0.2, 8.0, 14)
    p.box("stone", left - 0.05, right, -0.12, 0.25, 8.2, 8.3)
    p.box("stone", left - 0.08, right, -0.16, 0.26, 8.83, 9.02)
    for k in range(12):
        x = 2.9 + 0.315 * k
        p.m.tapered("stone", (x, 0.06), [(0.1, 8.28), (0.05, 8.43), (0.1, 8.63), (0.07, 8.85)], 4)
    p.eaves(left, right, 11.53)
    for x in (2.65, 6.55):
        p.strip("terracotta", x - 0.15, x + 0.15, 10.65, 10.93, 0.02)
    p.box("gutter", left, right, -0.2, 0.1, 12.18, 12.29)
    s.put(p, 0.0, (0.0, LOGGIA))
    s.box("paving", 2.23, 6.87, LOGGIA + 0.3, INNER + 0.1, 7.89, 8.27)
    s.m.prism("tile", [(LOGGIA - 0.15, 12.2), (INNER + 0.1, 12.95), (INNER + 0.1, 12.1)], "x", 2.23, 7.07)  # noqa: E501  # fmt: skip
    # Behind the arches.
    q = _Side("inner")
    q.window(4.9, 6.63, 4.55, 6.82, 2, ((6.56, 6.68),), 0.1)
    for a, b in ((2.67, 4.06), (5.19, 6.58)):
        q.window(a, b, 8.29, 10.21, 2, ((9.61, 9.73),), 0.2)
    for x in (3.17, 4.59, 6.02):
        q.window(x - 0.5, x + 0.5, 12.93, 13.77, 2, (), 0.15, 0.12, 0.05)
    q.box("gutter", 2.0, 6.87, -0.2, 0.1, 13.84, 13.96)
    s.put(q, 0.0, (0.0, INNER))
    # The floor of the porch, its steps and the low walls beside them.
    s.box("paving", 2.33, 6.95, -9.2, INNER, FOOT, 4.55)
    for k in range(2):
        s.box("paving", 2.44, 6.95, -9.5 - 0.3 * k, -9.2 - 0.3 * k, FOOT, 4.4 - 0.15 * k)
    for a, b in ((-0.6, 2.44), (6.95, 7.75)):
        s.box("stone", a, b, -9.9, -8.85, FOOT, 4.57)


def _roofs(s: _Side) -> None:
    m = s.m
    x, z = RIDGE
    m.prism("tile", [(WEST - 0.25, 12.36), (x, z), (0.1, 12.42)], "y", SOUTH + 0.42, WING_N - 0.4)
    m.prism("ridge", [(x - 0.14, z - 0.1), (x + 0.14, z - 0.1), (x, z + 0.12)], "y", SOUTH + 0.42, WING_N - 0.4)  # noqa: E501  # fmt: skip
    # The small vents of the west wing's roof.
    for y in (-7.05, -3.45, 0.1, 3.65):
        s.m.prism("tile", [(y - 0.44, 16.45), (y + 0.44, 16.45), (y, 17.2)], "x", -4.2, -3.05)
        vent = _Side("vent")
        vent.flat("mould", [(-0.24, 16.55), (0.24, 16.55), (0.0, 16.98)], 0.0, 0.01, 0.1)
        s.put(vent, 90.0, (-3.05, y))
    # The other ranges: their eaves, ridges and valleys.
    p: dict[str, Point] = {
        "A": (-1.1, INNER + 0.02, 13.88), "B": (8.75, INNER + 0.02, 13.88),
        "C": (10.45, -7.0, 11.8), "D": (7.1, -4.4, 16.05), "E": (-2.84, -4.4, 16.05),
        "F": (-1.12, -1.15, 13.92), "G": (4.3, -1.15, 13.92), "H": (4.3, 5.9, 13.92),
        "I": (-2.1, 5.9, 13.92), "J": (-2.1, 8.2, 16.08), "K": (7.1, 8.2, 16.08),
        "L": (10.45, 5.0, 11.8), "M": (10.28, 8.2, 16.08), "N": (10.28, 11.36, 12.0),
        "O": (-2.1, 11.36, 12.0),
    }  # fmt: skip
    faces = "A B D,A D E,B C D,C L D,L K D,L M K,K M N,K N O,K O J,J I H,J H K,H G D,H D K,G F E,G E D,F G H,F H I"  # noqa: E501  # fmt: skip
    s.mesh("tile", (p, faces), 11.7)
    for start, end in (("E", "D"), ("D", "K"), ("J", "M"), ("B", "D")):
        s.m.rod("ridge", p[start], p[end], 0.1, 0.1, 5)

    def lie(material: str, quad: list[Point], up: float = 0.03) -> None:
        """A thin sheet on a slope."""
        n = len(quad)
        if sum(a[0] * b[1] - b[0] * a[1] for a, b in pairwise([*quad, quad[0]])) < 0:
            quad = quad[::-1]
        v = [(a, b, c + up) for a, b, c in quad] + [(a, b, c - 0.1) for a, b, c in quad]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        tris += [(n, n + k + 1, n + k) for k in range(1, n - 1)]
        for k in range(n):
            j = (k + 1) % n
            tris += [(k, n + j, j), (k, n + k, n + j)]
        m.add(material, v, tris)

    # Iron on the slopes round the glass roof over the middle.
    lie("iron_roof", [(-2.8, -4.3, 15.98), (-1.14, -1.2, 13.95), (4.3, -1.2, 13.95), (7.0, -4.3, 15.98)])  # noqa: E501  # fmt: skip
    lie("iron_roof", [(-2.62, -3.9, 15.8), (-2.62, 5.55, 15.8), (-1.12, 5.55, 13.92), (-1.12, -1.15, 13.92)], 0.06)  # noqa: E501  # fmt: skip
    lie("valley", [(-1.12, -1.1, 13.92), (-1.12, 5.85, 13.92), (4.35, 5.85, 13.92), (4.35, -1.1, 13.92)])  # noqa: E501  # fmt: skip
    glass: dict[str, Point] = {"a": (0.7, 0.05, 14.05), "b": (7.0, 0.05, 14.05), "c": (7.0, 5.0, 14.05), "d": (0.7, 5.0, 14.05), "e": (2.9, 2.5, 15.95), "f": (7.0, 2.5, 15.95)}  # noqa: E501  # fmt: skip
    s.mesh("iron_roof", (glass, "a b f,a f e,c d e,c e f,d a e"), 13.5)
    for f in (-1, 1):
        for a, b in ((2.75, 3.3), (3.38, 3.93), (4.01, 4.56)):
            quad = [(a, 2.5 + f * 2.35, 14.13), (b, 2.5 + f * 2.35, 14.13), (b, 2.5 + f * 0.8, 15.33), (a, 2.5 + f * 0.8, 15.33)]  # noqa: E501  # fmt: skip
            lie("glass", quad, 0.05)
    # The box and the low roof that the survey of 2024 shows beside the west wing.
    s.box("valley", -1.95, 0.45, 3.1, 5.0, 13.8, 16.0)
    s.box("valley", -0.9, 3.0, -2.95, -1.1, 13.8, 15.65)


def _chimneys(s: _Side) -> None:
    for y in (-1.05, 5.4):
        s.box("brick", 6.55, 8.16, y - 0.35, y + 0.35, 13.4, 16.75)
        for z0, z1, d in ((16.65, 16.85, 0.06), (16.85, 17.4, 0.12), (17.4, 17.62, 0.05)):
            s.box("brick" if d == 0.12 else "mould", 6.55 - d, 8.16 + d, y - 0.35 - d, y + 0.35 + d, z0, z1)  # noqa: E501  # fmt: skip
        _pots(s, [(6.74 + 0.41 * k, y) for k in range(4)], 17.62)
    # At the west end of the north range.
    s.box("brick", -2.55, -1.88, 6.95, 8.5, 12.0, 17.2)
    s.box("mould", -2.6, -1.83, 6.9, 8.55, 17.05, 17.5)
    _pots(s, [(-2.22, 7.17 + 0.37 * k) for k in range(4)], 17.5)
    s.m.prism("brick", [(8.85, 15.75), (11.35, 12.68), (11.35, 12.0), (8.85, 12.0)], "x", -2.3, -1.9)  # noqa: E501  # fmt: skip
    s.m.prism("mould", [(8.85, 15.75), (11.2, 12.86), (11.45, 12.74), (11.2, 12.6), (8.85, 15.6)], "x", -2.38, -1.82)  # noqa: E501  # fmt: skip


def _back(s: _Side) -> None:
    """The north end of the west wing, the tower beside it and the low rooms in front."""
    p = _Side("wing")
    _wing_gable(p, 5.09)
    _low_course(p, -0.03, 10.2, False)
    p.box("brick", 4.7, 5.48, -0.3, 0.4, 13.0, 19.89)
    p.box("mould", 4.69, 5.49, -0.31, 0.41, 19.79, 20.13)
    _pots(p, [(4.92, 0.05), (5.26, 0.05)], 20.13)
    # Its stone bay window.
    x, wall, front, out = 7.73, 1.2, 0.62, 0.68
    _loft(p.m, "stone", [(_bay(x, wall, front, out), 8.51), (_bay(x, wall, front, out), 11.63)])
    _loft(p.m, "stone", [(_bay(x, 0.3, 0.15, 0.1), 8.02), (_bay(x, wall, front, out), 8.52)])
    _loft(p.m, "stone", [(_bay(x, wall + 0.08, front + 0.05, out + 0.08), z) for z in (9.23, 9.39)])
    _loft(p.m, "tile", [(_bay(x, wall + 0.14, front + 0.08, out + 0.14), 11.61), (_bay(x, 0.65, 0.35, 0.05), 12.60)])  # noqa: E501  # fmt: skip
    for half, turn, at in _faces(x, wall, front, out):
        f = _Side("face")
        f.strip("glass", -half + 0.12, half - 0.12, 9.49, 10.89, 0.015, 0.05)
        f.strip("glass", -half + 0.12, half - 0.12, 11.03, 11.49, 0.015, 0.05)
        if turn == 0:
            f.strip("sash", -0.05, 0.05, 9.49, 10.89, 0.025, 0.05)
        p.put(f, turn, at)
    s.put(p, 180.0, (0.0, WING_N))
    # The tower.
    s.box("brick", -5.93, -2.25, WING_N - 0.2, 8.55, FOOT, 13.7)
    t = _Side("tower")
    for a, b, z0, z1 in ((2.54, 3.1, 12.32, 13.53), (4.7, 5.28, 12.27, 13.51), (2.5, 3.1, 9.85, 11.23), (4.65, 5.24, 8.52, 9.90)):  # noqa: E501  # fmt: skip
        t.window(a, b, z0, z1, 1, (), 0.1)
        t.strip("sash", a + 0.12, b - 0.12, (z0 + z1) / 2, (z0 + z1) / 2 + 0.06, 0.06)
    t.course(2.25, 5.93, 9.2, 9.35)
    t.eaves(2.25, 5.93, 13.4)
    s.put(t, 180.0, (0.0, 8.55))
    roof: dict[str, Point] = {"a": (-6.17, 5.8, 13.85), "b": (-6.17, 8.8, 13.85), "c": (-2.1, 8.8, 13.85), "d": (-2.1, 5.8, 13.85), "e": (-4.2, 6.95, 16.7), "f": (-4.2, 5.8, 16.7)}  # noqa: E501  # fmt: skip
    s.mesh("tile", (roof, "b a f,b f e,c b e,d c e,d e f"), 13.68)
    # The low rooms.
    s.box("brick", -5.85, -2.4, 8.5, 11.6, FOOT, 6.95)
    room: Plan = [(-6.05, 8.6), (-2.2, 8.6), (-2.2, 11.82), (-6.05, 11.82)]
    _loft(s.m, "gutter", [(room, 6.86), (room, 6.98)])
    s.pyramid("tile", room, 6.97, (-4.15, 9.9, 9.05))
    s.box("brick", -9.95, -5.8, WING_N - 0.1, 11.6, FOOT, 6.3)
    low: dict[str, Point] = {"a": (-10.15, 5.9, 6.3), "b": (-5.8, 5.9, 6.3), "c": (-5.8, 11.82, 6.3), "d": (-10.15, 11.82, 6.3), "e": (-8.7, 9.0, 7.65), "f": (-5.8, 9.0, 7.65)}  # noqa: E501  # fmt: skip
    s.mesh("tile", (low, "a b f,a f e,c d e,c e f,d a e"), 6.2)
    r = _Side("rooms")
    for a, b, z0, z1 in ((2.75, 3.25, 5.30, 6.58), (4.0, 4.95, 5.30, 6.58), (7.4, 7.95, 5.10, 6.04), (9.35, 9.8, 4.51, 5.94)):  # noqa: E501  # fmt: skip
        r.window(a, b, z0, z1, 1, (), 0.1)
    s.put(r, 180.0, (0.0, 11.6))


def build() -> Model:
    w = _Side("our_city_christchurch")
    # The walls behind the fronts.
    w.box("brick", WEST, WING, SOUTH + 0.4, WING_N - 0.4, FOOT, 12.4)
    w.box("brick", -0.2, 7.0, INNER, -1.0, FOOT, 13.75)
    w.box("brick", -0.2, EAST, -5.6, 6.0, FOOT, 11.9)
    w.box("brick", -2.15, EAST, 5.9, NORTH, FOOT, 11.98)
    w.put(_south_gable(), 0.0, (0.0, SOUTH))
    w.put(_east_front(), 90.0, (EAST, 0.0))
    w.put(_east_gable(), 90.0, (GABLE_E, 0.0))
    w.put(_north_wall(), 180.0, (0.0, NORTH))
    west = _Side("west")
    _low_course(west, -WING_N, -SOUTH, True)
    w.put(west, -90.0, (WEST, 0.0))
    _roofs(w)
    _chimneys(w)
    _turret(w)
    _stair(w)
    _loggia(w)
    _back(w)
    res = w.m.placed(TURN, CENTRE, DATUM)
    res.name = "our_city_christchurch"
    return res


__all__ = ["DATUM", "MATERIALS", "TURN", "build"]
