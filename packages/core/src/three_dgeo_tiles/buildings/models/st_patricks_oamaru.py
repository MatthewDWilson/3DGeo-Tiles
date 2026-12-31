# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Patrick's Basilica, Oamaru (Francis Petre, 1893 to 1918). The record beside this file
(``st_patricks_oamaru.json``) gives the sources, the rights and the position.

Built in the church's own axes: x runs along the front, to the right (north) as seen from the
street, from the middle of the nave. y runs back (west) from the front walls of the two towers.
Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2021, checked against 2016): every roof, ledge and dome.

**Measured in photographs** (soon after 1918, 2011 and 2012), with their cameras worked out together
from LiDAR: the columns, the walls, the windows, the doors, the bands and the finials.

**Taken by likeness:** the south side, as the mirror of the north side.

**Not seen in any open photograph:** the walls of the transept and the back below the roofs. They
are left plain, with only the ledges that LiDAR shows.

**Simplified or left out:** the flutes and leaves of the columns, the teeth under the cornices, the
ribs of the small domes, the lead bars, the rails, the lamps, the fence and the gates. The two
statues are plain shapes, not copies of the sculptures.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, rect, span

#: The lawn at the foot of the towers, which is height 0 in the finished model. The street is 2 m
#: lower, and the lane along the sides 0.6 m higher.
DATUM = 16.1
FOOT = 15.4
#: The way the front runs (degrees from east, anticlockwise).
TURN = 71.71

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#cfc2a0", 0.85),
    "course": ("#dccd9f", 0.85),
    "joint": ("#b8a274", 0.9),
    "weathered": ("#a8a18c", 0.9),
    "grey": ("#a9a69a", 0.85),
    "dome": ("#98937f", 0.9),
    "copper": ("#86b5a3", 0.65),
    "statue": ("#e9e5d8", 0.7),
    "shade": ("#8f8261", 0.95),
    "glass": ("#2b302f", 0.25),
    "bar": ("#b9b196", 0.7),
    "door": ("#35211f", 0.7),
    "iron": ("#8b9599", 0.55),
    "step": ("#8d887c", 0.95),
    "tread": ("#5f5b52", 0.95),
}

#: The middle of a tower, half its width and half its depth.
TOWER_X, TOWER_Y, TOWER, DEEP = 9.30, 2.13, 2.33, 2.13
#: Half the width of the nave, of the aisles and of the transept's two gabled parts.
NAVE, AISLE, ARM = 5.55, 8.13, 8.55
#: Where the wide part at the back starts and ends, and the middle of the main dome.
WIDE, END, DOME_Y = 27.5, 39.35, 32.03
#: The pilasters along the nave: the first one behind the tower, and the step.
PILASTER, BAY = 6.31, 1.75
#: The floor of the portico, the middle of its columns, and their places.
FLOOR, COLUMN_Y = 16.66, -2.83
COLUMNS = (1.40, 3.37, 5.31)


class _Church(Boarded):
    """Adds the parts of this church. Every piece of a wall stands on its line y = 0."""

    def ledge(self, material: str, x: float, y0: float, y1: float, z0: float, z1: float) -> None:
        """A flat slab across the church."""
        self.box(material, -x, x, y0, y1, z0, z1)

    def modillions(self, x0: float, x1: float, z: float, out: float) -> None:
        """The small blocks under a cornice."""
        n = round((x1 - x0) / 0.47)
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.m.prism("stone", [(0.1, z - 0.2), (0.1, z), (-out, z)], "x", x - 0.1, x + 0.1)

    def grid(self, half: float, z0: float, z1: float, out: float, cols: int, rows: int) -> None:
        """The bars of a window."""
        for k in range(1, cols):
            x = -half + 2 * half * k / cols
            self.strip("bar", x - 0.02, x + 0.02, z0, z1, out, 0.05)
        for k in range(1, rows):
            z = z0 + (z1 - z0) * k / rows
            self.strip("bar", -half, half, z - 0.02, z + 0.02, out, 0.05)

    def cross(self, y: float, z0: float, z1: float, at: float, arm: float, half: float) -> None:
        """A plain cross that faces the front."""
        self.box("weathered", -half, half, y - half, y + half, z0, z1)
        self.box("weathered", -arm, arm, y - half, y + half, at - half, at + half)


def _way(turn_deg: float, r: float) -> tuple[float, float]:
    """The point ``r`` from the middle on the side that a part turned by ``turn_deg`` faces."""
    a = math.radians(turn_deg)
    return r * math.sin(a), -r * math.cos(a)


def _gable(w: _Church, half: float, apex: float, rise: float, y0: float, y1: float, thick: float) -> None:  # noqa: E501  # fmt: skip
    """The two sloping cornices of a pediment that faces the front."""
    for s in (-1, 1):
        w.m.prism("weathered", [(s * half, apex - rise * half), (0.0, apex), (0.0, apex - thick),
                                (s * (half - thick / rise), apex - rise * half)],
                  "y", y0, y1)  # fmt: skip


def _column() -> Model:
    """A column of the portico on its pedestal."""
    m = Model("column")
    m.tapered("grey", (0.0, 0.0), [(0.62, FLOOR - 0.3), (0.62, 16.86), (0.45, 17.0), (0.45, 18.7),
                                   (0.67, 18.84), (0.67, 19.0)])  # fmt: skip
    m.turned("stone", [(0.49, 19.0), (0.47, 19.2), (0.37, 19.42), (0.285, 25.1), (0.34, 25.16),
                       (0.31, 25.24), (0.45, 25.84)], 9)  # fmt: skip
    m.tapered("stone", (0.0, 0.0), [(0.47, 25.84), (0.47, 26.02)])
    return m


def _small_column(z0: float, z1: float) -> Model:
    m = Model("small column")
    m.turned("stone", [(0.26, z0), (0.19, z0 + 0.22), (0.165, z1 - 0.42), (0.28, z1)], 8)
    return m


def _portico(w: _Church) -> None:
    w.ledge("step", 6.1, -3.65, 0.3, 13.8, FLOOR)
    for s in (-1, 1):
        for x in COLUMNS:
            w.put_model(_column(), 0.0, (s * x, COLUMN_Y))
        w.put_model(_column(), 0.0, (s * COLUMNS[2], -0.85))
    n = 17
    rise, tread, foot = (FLOOR - 14.05) / n, 0.395, 13.6
    steps: Section = [(-3.4, foot), (-3.65 - n * tread, foot)]
    for k in range(n):
        y = -3.65 - (n - k) * tread
        steps += [(y, 14.05 + k * rise), (y, 14.05 + (k + 1) * rise)]
    steps[2:3] = []
    w.m.prism("step", [*steps, (-3.4, FLOOR)], "x", -6.2, 6.2)
    for k in range(n):  # the shadow under the edge of each step
        f = _Church("step")
        z = 14.05 + (k + 1) * rise
        f.strip("tread", -6.2, 6.2, z - 0.07, z - 0.03, 0.01, 0.1)
        w.put(f, 0.0, (0.0, -3.65 - (n - k) * tread))
    # The beam, the frieze and the cornice
    w.ledge("stone", 5.60, -3.26, 0.3, 26.02, 26.28)
    w.ledge("stone", 5.66, -3.32, 0.3, 26.28, 26.54)
    w.ledge("stone", 5.60, -3.26, 0.3, 26.54, 27.05)
    w.ledge("shade", 5.74, -3.40, 0.3, 27.05, 27.28)
    w.ledge("weathered", 6.21, -3.83, 0.3, 27.44, 27.64)
    f = _Church("cornice")
    f.modillions(-5.9, 5.9, 27.44, 0.4)
    w.put(f, 0.0, (0.0, -3.40))
    for s in (-1, 1):
        g = _Church("side of the cornice")
        g.modillions(-1.7, 1.7, 27.44, 0.4)
        w.put(g, s * 90.0, (s * 5.74, -1.7))
    # The gable, its roof, and the two blocks on the roof
    w.m.prism("stone", [(-5.55, 27.6), (5.55, 27.6), (0.0, 29.84)], "y", -3.24, -3.1)
    w.m.prism("weathered", [(-5.55, 27.6), (5.55, 27.6), (0.0, 29.86)], "y", -3.2, 0.4)
    _gable(w, 6.21, 30.16, 0.406, -3.83, -3.2, 0.3)
    _gable(w, 5.45, 29.86, 0.406, -3.45, -3.2, 0.32)
    for s in (-1, 1):
        w.box("weathered", *span(s * 3.9, s * 5.5), -3.0, -1.8, 27.9, 28.62)
    w.box("weathered", -0.42, 0.42, -3.2, -2.35, 29.6, 30.6)
    w.box("weathered", -0.52, 0.52, -3.3, -2.25, 30.6, 30.78)
    w.m.tapered("weathered", (0.0, -2.8), [(0.42, 30.78), (0.2, 31.05)])
    w.cross(-2.8, 31.0, 33.2, 32.6, 0.59, 0.125)


def _entrance(w: _Church) -> None:
    """The wall behind the columns."""
    f = _Church("entrance")
    f.band("stone", -7.05, 7.05, FOOT, 27.2, 0.0, 4.0)
    f.band("weathered", -7.05, 7.05, 27.05, 27.66, 0.3, 4.0)
    for x in (-4.39, -2.47, 0.0, 2.47, 4.39):
        f.strip("shade", x - 0.6, x + 0.6, 24.55, 25.82, 0.03)
        f.strip("glass", x - 0.52, x + 0.52, 24.66, 25.72, 0.05)
        for k in range(3):
            f.strip("bar", x - 0.52, x + 0.52, 24.88 + 0.27 * k, 24.95 + 0.27 * k, 0.07, 0.1)
            f.strip("bar", x - 0.29 + 0.26 * k, x - 0.23 + 0.26 * k, 24.66, 25.72, 0.07, 0.1)
        f.on("stone", rect(0.75, 24.3, 24.46), x, 0.18)
        f.on("stone", rect(0.62, 24.12, 24.3), x, 0.1)
    f.band("stone", -7.0, 7.0, 20.92, 21.12, 0.14)
    f.band("stone", -7.0, 7.0, 20.58, 20.66, 0.05)
    f.band("grey", -7.0, 7.0, FLOOR, 18.84, 0.05)
    f.on("stone", rect(0.98, FLOOR, 20.36), 0.0, 0.1)
    f.on("door", rect(0.8, FLOOR, 20.15), 0.0, 0.13)
    f.on("bar", rect(0.02, FLOOR, 20.1), 0.0, 0.14)
    f.on("stone", [(-1.28, 21.12), (1.28, 21.12), (0.0, 21.98)], 0.0, 0.3)
    f.on("shade", [(-0.8, 21.24), (0.8, 21.24), (0.0, 21.76)], 0.0, 0.31)
    f.on("weathered", rect(0.17, 21.9, 22.2), 0.0, 0.25)
    f.on("weathered", rect(0.05, 22.2, 23.0), 0.0, 0.2, 0.1)
    f.on("weathered", rect(0.22, 22.69, 22.79), 0.0, 0.2, 0.1)
    for x in (-4.39, 4.39):
        f.on("stone", rect(0.7, FLOOR, 20.05), x, 0.08)
        f.on("door", rect(0.52, FLOOR, 19.55), x, 0.12)
        f.on("weathered", rect(1.47, 20.18, 20.36), x, 0.3)
        f.on("stone", rect(1.3, 20.03, 20.18), x, 0.16)
    w.put(f, 0.0, (0.0, 0.15))


def _tower_face(half: float, niche: bool, low: int) -> _Church:
    """One side of a tower. The panel in the middle lies 0.1 m back from the corners. The
    raised courses start with number ``low``: the aisle hides the ones below."""
    f = _Church("side of a tower")
    pier = half - 0.82 if niche else half - 0.66
    for s in (-1, 1):
        a, b = span(s * (half - 0.05), s * (half - pier + 0.05))
        for k in range(low, 23):
            z = 19.2 + 0.2975 * k
            cut = a + (b - a) * (0.32 if k % 2 else 0.68)
            f.strip("course", a, cut - 0.03, z, z + 0.2, 0.05, 0.1)
            f.strip("course", cut + 0.03, b, z, z + 0.2, 0.05, 0.1)
    if low == 0:
        for s in (-1, 1):
            f.strip("shade", s * 1.54 - 0.62, s * 1.54 + 0.62, 17.28, 18.54, 0.02)
            f.strip("grey", s * 1.54 - 0.5, s * 1.54 + 0.5, 17.4, 18.42, 0.05)
    if niche:
        f.on("stone", rect(0.78, 24.23, 24.46), 0.0, 0.06)
        f.on("stone", arched(0.6, 20.25, 23.18, 6), 0.0, -0.05)
        f.on("shade", arched(0.45, 20.25, 23.18, 6), 0.0, -0.03)
        f.on("grey", rect(0.72, 20.03, 20.25), 0.0, 0.2, 0.2)
        f.m.tapered("statue", (0.0, 0.0), [(0.3, 20.25), (0.24, 20.6), (0.28, 21.6), (0.24, 22.1),
                                           (0.09, 22.25), (0.13, 22.45),
                                           (0.05, 22.65)], 6)  # fmt: skip
    elif low == 0:
        f.on("stone", arched(0.6, 20.22, 23.17, 6), 0.0, -0.06)
        f.on("glass", arched(0.48, 20.3, 23.17, 6), 0.0, -0.04)
        g = _Church("bars")
        g.grid(0.48, 20.3, 23.5, -0.03, 3, 8)
        f.put(g, 0.0, (0.0, 0.0))
        f.on("grey", rect(0.66, 20.03, 20.22), 0.0, 0.12, 0.2)
    f.modillions(-half - 0.2, half + 0.2, 27.43, 0.55)
    return f


def _tower() -> _Church:
    """The north tower, about its own middle, with its outer side to the right."""
    t = _Church("tower")

    def slab(material: str, out: float, z0: float, z1: float) -> None:
        t.box(material, -TOWER - out, TOWER + out, -DEEP - out, DEEP + out, z0, z1)

    slab("stone", -0.1, FOOT, 26.6)
    slab("grey", 0.08, FOOT, 17.08)
    slab("grey", 0.0, 17.08, 18.83)
    slab("grey", 0.12, 18.83, 19.07)
    for sx in (-1, 1):
        for sy in (-1, 1):
            t.box("joint", *span(sx * TOWER, sx * 0.82), *span(sy * DEEP, sy * 0.66), 19.07, 26.11)
    slab("stone", 0.0, 26.0, 26.11)
    slab("stone", 0.08, 26.11, 26.57)
    slab("stone", 0.0, 26.57, 27.05)
    slab("shade", 0.14, 27.05, 27.23)
    slab("weathered", 0.68, 27.43, 27.66)
    slab("stone", 0.1, 27.23, 27.6)
    t.put(_tower_face(TOWER, True, 0), 0.0, (0.0, -DEEP))
    t.put(_tower_face(DEEP, False, 0), 90.0, (TOWER, 0.0))
    t.put(_tower_face(TOWER, False, 17), 180.0, (0.0, DEEP))
    # The open octagon with its dome
    t.m.tapered("weathered", (0.0, 0.0), [(2.2, 27.6), (2.2, 28.2), (2.42, 28.3), (2.42, 28.44),
                                          (2.36, 28.54)], 8)  # fmt: skip
    for k in range(8):
        x, y = _way(45.0 * k + 22.5, 2.17)
        t.put_model(_small_column(28.54, 31.66), 0.0, (x, y))
    t.m.tapered("stone", (0.0, 0.0), [(2.2, 31.64), (2.2, 32.08), (2.3, 32.2), (2.42, 32.26),
                                      (2.42, 32.4), (2.15, 32.42), (2.13, 32.84)], 8)  # fmt: skip
    t.m.tapered("dome", (0.0, 0.0), [(2.08, 32.8), (2.11, 33.36), (1.98, 34.03), (1.69, 34.62),
                                     (1.24, 35.22), (0.74, 35.64), (0.3, 35.9)], 8)  # fmt: skip
    t.m.turned("weathered", [(0.33, 35.8), (0.31, 36.1), (0.12, 36.42), (0.07, 36.66),
                             (0.155, 36.82), (0.05, 36.98)], 8)  # fmt: skip
    t.cross(0.0, 36.95, 37.64, 37.41, 0.145, 0.04)
    return t


def _attic(w: _Church) -> None:
    """The tall block over the entrance."""
    w.ledge("stone", 5.50, 0.35, 4.45, 27.0, 31.2)
    w.ledge("stone", 5.66, 0.19, 4.61, 30.66, 30.88)
    w.ledge("weathered", 6.03, -0.44, 4.98, 31.22, 31.42)
    w.ledge("stone", 5.40, 0.45, 4.35, 31.4, 32.0)
    w.ledge("weathered", 5.64, 0.0, 4.82, 32.0, 32.18)
    for turn, half, at in ((0.0, 5.5, 0.35), (90.0, 2.05, 5.5), (-90.0, 2.05, 5.5)):
        f = _Church("side of the attic")
        f.modillions(-half - 0.3, half + 0.3, 31.22, 0.42)
        for x in (-4.45, -2.6, 2.6, 4.45) if half > 3 else (-1.0, 1.0):
            f.strip("shade", x - 0.8, x + 0.8, 29.52, 30.38, 0.02)
            f.strip("stone", x - 0.74, x + 0.74, 29.58, 30.32, 0.04)
        for x in (-4.4, -2.67, -0.9, 0.9, 2.67, 4.4) if half > 3 else (-0.9, 0.9):
            f.strip("shade", x - 0.67, x + 0.67, 31.55, 31.83, -0.07)
        w.put(f, turn, (0.0, at) if turn == 0.0 else (math.copysign(at, turn), 2.4))


def _long_wall(w: _Church, side: int) -> None:
    """The aisle and the row of windows over it, on one side."""
    a, c = _Church("aisle"), _Church("nave")
    mid = 16.0
    for k in range(-1, 13):
        y = PILASTER + BAY * k
        at = (y - mid) * side
        if k >= 0:
            a.on("course", rect(0.29, 19.17, 22.14), at, 0.12)
            a.strip("weathered", at - 0.34, at + 0.34, 22.14, 22.4, 0.18)
            a.on("course", rect(0.38, 22.4, 22.72), at, 0.24)
            c.on("course", rect(0.22, 23.9, 27.16), at, 0.1)
            c.strip("weathered", at - 0.29, at + 0.29, 27.14, 27.4, 0.18)
        if k < 12:
            m = at + side * BAY / 2
            a.strip("glass", m - 0.45, m + 0.45, 20.9, 21.86, 0.02)
            c.strip("glass", m - 0.5, m + 0.5, 25.92, 27.12, 0.02)
            for q in (-0.15, 0.15):
                a.strip("bar", m + q - 0.02, m + q + 0.02, 20.9, 21.86, 0.03, 0.05)
                c.strip("bar", m + q - 0.02, m + q + 0.02, 25.92, 27.12, 0.03, 0.05)
    c.band("stone", *span(side * (4.2 - mid), side * (WIDE - mid)), 25.78, 25.9, 0.06, 0.3)
    w.put(a, side * 90.0, (side * AISLE, mid))
    w.put(c, side * 90.0, (side * NAVE, mid))


def _nave(w: _Church) -> None:
    w.ledge("stone", AISLE, 4.2, WIDE + 0.2, FOOT, 23.2)
    w.ledge("grey", AISLE + 0.14, 4.2, WIDE + 0.2, FOOT, 17.3)
    w.ledge("grey", AISLE + 0.26, 4.2, WIDE + 0.2, 18.83, 19.17)
    w.ledge("stone", AISLE + 0.14, 4.2, WIDE + 0.2, 22.72, 22.95)
    w.ledge("shade", AISLE + 0.24, 4.2, WIDE + 0.2, 23.2, 23.4)
    w.ledge("weathered", AISLE + 0.6, 4.2, WIDE + 0.2, 23.4, 23.74)
    w.ledge("stone", NAVE, 4.2, WIDE + 0.2, 23.0, 28.0)
    w.ledge("stone", NAVE + 0.12, 4.2, WIDE + 0.2, 27.4, 27.6)
    w.ledge("shade", NAVE + 0.2, 4.2, WIDE + 0.2, 27.8, 28.0)
    w.ledge("weathered", NAVE + 0.45, 4.2, WIDE + 0.2, 28.0, 28.4)
    for s in (-1, 1):
        w.m.prism("iron", [(s * 5.4, 24.03), (s * 8.73, 23.8), (s * 8.73, 23.72), (s * 5.4, 23.72)],
                  "y", 4.2, WIDE + 0.2)  # fmt: skip
        _long_wall(w, s)
    w.m.prism("iron", [(-6.08, 28.38), (6.08, 28.38), (6.08, 28.5), (0.0, 30.985), (-6.08, 28.5)], "y", 4.4, 28.2)  # noqa: E501  # fmt: skip
    # The confessionals of 1962: plain low boxes with flat roofs
    w.box("stone", AISLE - 0.1, 11.0, 6.4, 11.35, FOOT, 19.36)
    w.box("stone", -9.55, -AISLE + 0.1, 6.95, 10.85, FOOT, 19.3)


def _wide(w: _Church) -> None:
    """The transept and the back: what LiDAR shows, on plain walls."""
    mid = (WIDE + END) / 2
    half = (END - WIDE) / 2

    def slab(material: str, out: float, z0: float, z1: float) -> None:
        w.ledge(material, AISLE + out, mid - half - out, mid + half + out, z0, z1)
        w.ledge(material, ARM + out, 28.7 - out, 35.36 + out, z0, z1)

    slab("stone", 0.0, FOOT, 28.42)
    slab("grey", 0.14, FOOT, 17.3)
    slab("grey", 0.3, 18.83, 19.2)
    slab("stone", 0.14, 22.72, 22.95)
    slab("shade", 0.24, 23.2, 23.4)
    slab("weathered", 0.62, 23.46, 23.87)
    slab("stone", 0.12, 27.3, 27.6)
    slab("shade", 0.24, 28.0, 28.2)
    slab("weathered", 0.64, 28.32, 28.67)
    for s in (-1, 1):
        w.box("weathered", *span(s * 7.7, s * 8.12), 27.7, 39.45, 28.6, 29.17)
        w.box("weathered", *span(s * 3.4, s * 8.12), 27.7, 28.15, 28.6, 29.17)
        w.box("weathered", *span(s * 3.4, s * 8.12), 38.65, 39.45, 28.6, 29.17)
    w.m.prism("iron", [(-4.05, 28.35), (4.05, 28.35), (0.0, 30.13)], "y", 35.0, 39.3)
    w.m.prism("iron", [(DOME_Y - 3.95, 28.4), (DOME_Y + 3.95, 28.4), (DOME_Y, 30.13)], "x", -8.6, 8.6)  # noqa: E501  # fmt: skip
    back = _Church("gable")
    back.m.prism("stone", [(-4.1, 28.6), (4.1, 28.6), (0.0, 30.36)], "y", -0.05, 0.6)
    _gable(back, 4.4, 30.57, 0.43, -0.64, 0.6, 0.28)
    w.put(back, 180.0, (0.0, END))
    for s in (-1, 1):
        arm = _Church("gable")
        arm.m.prism("stone", [(-3.7, 28.6), (3.7, 28.6), (0.0, 30.4)], "y", -0.05, 0.4)
        _gable(arm, 4.3, 30.6, 0.43, -0.64, 0.4, 0.28)
        arm.box("weathered", -0.3, 0.3, -0.45, 0.2, 30.2, 30.85)
        arm.cross(-0.1, 30.8, 31.97, 31.62, 0.3, 0.07)
        w.put(arm, s * 90.0, (s * ARM, DOME_Y))


def _dome() -> _Church:
    """The drum and the main dome, about their own middle."""
    d = _Church("dome")
    d.m.tapered("stone", (0.0, 0.0), [(4.25, 28.3), (4.25, 31.3)])
    d.m.tapered("weathered", (0.0, 0.0), [(4.25, 31.3), (3.7, 31.66)])
    for sx, sy in ((1, 1), (-1, 1), (-1, -1), (1, -1)):
        p: list[Point] = [(sx * 4.25, sy * 4.25, 31.3), (sx * 4.25, sy * 1.2, 31.3),
                          (sx * 1.2, sy * 4.25, 31.3), (sx * 2.6, sy * 2.6, 32.14),
                          (sx * 2.6, sy * 2.6, 31.0)]  # fmt: skip
        faces = [(0, 3, 1), (0, 2, 3), (1, 3, 4), (2, 4, 3), (0, 1, 4), (0, 4, 2)]
        d.m.add("weathered", p, [(a, c, b) for a, b, c in faces] if sx * sy < 0 else faces)
    d.m.tapered("stone", (0.0, 0.0), [(3.73, 31.3), (3.73, 32.54), (3.95, 32.78), (3.95, 33.08),
                                      (3.68, 33.12), (3.68, 33.5), (3.15, 33.54),
                                      (3.15, 37.3)], 8)  # fmt: skip
    for k in range(8):
        f = _Church("window")
        f.on("stone", arched(0.72, 33.7, 36.21, 6), 0.0, 0.05)
        f.on("glass", arched(0.48, 33.8, 36.21, 6), 0.0, 0.07)
        f.grid(0.48, 33.8, 36.5, 0.08, 4, 7)
        for s in (-1, 1):
            f.strip("weathered", s * 0.6 - 0.14, s * 0.6 + 0.14, 36.1, 36.24, 0.1, 0.1)
        d.put(f, 45.0 * k, _way(45.0 * k, 3.15))
        d.put_model(_small_column(33.52, 37.3), 0.0, _way(45.0 * k + 22.5, 3.46))
    d.m.turned("stone", [(3.42, 37.27), (3.42, 37.74), (3.62, 37.9), (3.94, 38.06), (3.96, 38.27),
                         (3.62, 38.32), (3.6, 38.77), (3.3, 38.8)], 24)  # fmt: skip
    d.m.turned("dome", [(3.33, 38.7), (3.31, 39.2), (3.12, 40.13), (2.71, 41.15), (2.12, 42.04),
                        (1.27, 42.75), (0.5, 43.05)], 24)  # fmt: skip
    d.m.turned("stone", [(0.63, 42.8), (0.62, 43.3), (0.54, 43.38), (0.54, 44.42), (0.88, 44.6),
                         (0.9, 44.78)], 12)  # fmt: skip
    d.m.turned("copper", [(0.78, 44.76), (0.7, 44.96), (0.48, 45.1), (0.27, 45.56), (0.14, 45.95),
                          (0.21, 46.12), (0.3, 46.33), (0.21, 46.54),
                          (0.06, 46.64)], 8)  # fmt: skip
    for q in range(4):
        arm = _Church("arm of the cross")
        c, s = ((1, 0), (0, 1), (-1, 0), (0, -1))[q]
        flare: Section = [(0.04, -0.05), (0.47, -0.19), (0.47, 0.19), (0.04, 0.05)]
        arm.on("copper", [(c * u - s * v, 47.06 + s * u + c * v) for u, v in flare], 0.0, 0.04, 0.08)  # noqa: E501  # fmt: skip
        d.put(arm, 0.0, (0.0, 0.0))
    return d


def build() -> Model:
    w = _Church("st_patricks_oamaru")
    _portico(w)
    _entrance(w)
    north = _tower()
    w.put(north, 0.0, (TOWER_X, TOWER_Y))
    for s in north.m.solids:  # the south tower is its mirror
        v: list[Point] = [(-TOWER_X - x, TOWER_Y + y, z) for x, y, z in s.vertices.tolist()]
        w.m.add(s.material, v, [(a, c, b) for a, b, c in s.triangles.tolist()], s.smooth_deg)
    _attic(w)
    _nave(w)
    _wide(w)
    w.put(_dome(), 0.0, (0.0, DOME_Y))
    return w.m.placed(TURN, (0.0, 0.0), DATUM)
