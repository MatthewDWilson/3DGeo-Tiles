# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Government Buildings in Hokitika, also called Seddon House (John Campbell, 1908 to
1913).

The record beside this file (``hokitika_government_buildings.json``) gives the sources, the
rights and the position.

x runs along the front (Sewell Street) from left to right as seen from the street, and y runs
from the front to the back. The heights are those of the survey until the end, where they become
metres above the anchor. The front is symmetrical about ``MID``: a middle bay with the door, two
wings of three window groups, and a pavilion at each end.

**Measured** in the open West Coast LiDAR of 2020: the roofs, their ridges and eaves, the
parapets with their width and depth, the block behind the middle, and the ground.

**Measured from photographs:** the front with its windows, piers, columns and bands, and the
first three window groups of the left end. The cameras of three photographs were worked out
together, with the scale from LiDAR.

**Judged by eye:** the depth of mouldings and frames.

**Not seen in any open photograph:** the back, the right end and the rest of the left end. They
are brick walls without windows here, with the bands of the front carried round the ends. The
colour of the roof isn't seen either.

**Simplified or left out:** the windows are nearly flush with the wall. The carving on the piers
is a plain shape, and the capitals are blocks. The statue of Richard Seddon in front of the door
is a monument of its own and isn't part of this model.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, bow

#: The ground's height in the survey, in front of the door.
DATUM = 2.35
#: Degrees anticlockwise from the model's x axis to the grid's east.
TURN = -124.0
#: The middle of the front, and the anchor, which lies inside the building.
MID = -1.25
CENTRE = (MID, 0.0)

MATERIALS: dict[str, tuple[str, float]] = {
    "brick": ("#7d4033", 0.9),
    "stone": ("#e3dac3", 0.8),
    "shade": ("#cfc5ad", 0.85),
    "joint": ("#a89f8b", 0.9),
    "glass": ("#39424d", 0.25),
    "sash": ("#efebe0", 0.6),
    "door": ("#a3242c", 0.6),
    "iron_roof": ("#8d8b87", 0.7),
    "gutter": ("#77756f", 0.7),
}

#: From the middle of the front to the middle of a pavilion, and from there to its side walls.
PAVILION, SIDE = 18.1, 4.49
#: The walls, from the street backwards: pavilion corners, pavilion bay, middle bay, wing.
CORNER, BAY, MIDDLE, WING = -9.46, -9.16, -8.75, -7.72
#: The back wall between the pavilions, and where the parapet of the ends stops.
BACK, PARAPET_END = 4.95, -3.8
#: The middles of a wing's window groups, outward from the middle of the front.
GROUPS = (4.14, 7.91, 11.66)
#: The three groups that are seen on the left end, as y.
END_GROUPS = (-6.44, -2.45, 0.9)
#: How deep the walls reach into the ground.
FOOT = 2.0

#: The white bands, as bottom and top. The last one of each storey lies at the sills.
UPPER = ((11.08, 11.43), (9.68, 10.03), (8.33, 8.68))
LOWER = ((6.94, 7.30), (5.56, 5.90))
STRING, PLINTH, LEDGE = (4.02, 4.19), 3.32, (8.30, 8.47)
#: The cornice, the parapet over it, and the parapet's top.
CORNICE, TOP = (12.04, 12.22), 13.12
JOINTS = (2.70, 2.97, 3.68, *(round(4.56 + 0.34 * k, 2) for k in range(11)))


class _Part(Boarded):
    """A piece of a wall. y = 0 is its face, and the street is -y."""

    def crown(self, x0: float, x1: float) -> None:
        """The cornice and the parapet."""
        self.box("stone", x0, x1, -0.07, 0.4, CORNICE[0], CORNICE[0] + 0.08)
        self.box("stone", x0, x1, -0.16, 0.4, CORNICE[0] + 0.08, CORNICE[1])
        self.box("stone", x0, x1, 0.0, 0.4, CORNICE[1], TOP)

    def bands(self, x0: float, x1: float, levels: tuple[tuple[float, float], ...], corner: bool = False) -> None:  # noqa: E501  # fmt: skip
        """White bands in the brick. With ``corner`` they turn the wall's corners."""
        for lo, hi in levels:
            if corner:
                self.box("stone", x0 - 0.02, x1 + 0.02, -0.02, 0.2, lo, hi)
            else:
                self.strip("stone", x0, x1, lo, hi, 0.02)

    def base(self, x0: float, x1: float, string: bool = True) -> None:
        """The plinth, and the thin course under the windows."""
        self.box("stone", x0, x1, -0.09, 0.2, FOOT, PLINTH)
        for z in JOINTS[:2]:
            self.strip("joint", x0, x1, z, z + 0.03, 0.095)
        if string:
            self.box("stone", x0, x1, -0.08, 0.2, *STRING)

    def cut_stone(self, x0: float, x1: float, out: float = 0.0) -> None:
        """The joints of a lower storey of cut stone."""
        for z in JOINTS[2:]:
            self.strip("joint", x0, x1, z, z + 0.035, out + 0.006)

    def light(self, x: float, half: float, z0: float, z1: float, columns: int = 3) -> None:
        """A sash window: two rows of panes over three."""
        self.strip("glass", x - half, x + half, z0, z1, 0.045)
        bottom = z0 + 0.13
        self.strip("sash", x - half, x + half, z0, bottom, 0.065)
        for side in (-half, half - 0.05):
            self.strip("sash", x + side, x + side + 0.05, bottom, z1, 0.065)
        row = (z1 - bottom) / 5
        for k in range(1, 5):
            thick = 0.05 if k == 3 else 0.022
            self.strip("sash", x - half, x + half, bottom + k * row - thick / 2, bottom + k * row + thick / 2, 0.06)  # noqa: E501  # fmt: skip
        for k in range(1, columns):
            at = x - half + 0.05 + (2 * half - 0.1) * k / columns
            self.strip("sash", at - 0.011, at + 0.011, bottom, z1, 0.055)

    def hood_over(self, x: float, half: float, z: float, bowed: bool | None, gable: float) -> None:
        """The shelf over a window with a bow or a small gable on it."""
        self.box("stone", x - half + 0.08, x + half - 0.08, -0.16, 0.1, z - 0.18, z - 0.08)
        self.box("stone", x - half, x + half, -0.3, 0.1, z - 0.08, z)
        if bowed is None:
            return
        self.box("stone", x - half + 0.2, x + half - 0.2, -0.05, 0.1, z, z + 0.14)
        top: Section = bow(gable, 0.47, z, 8) if bowed else [(gable, z), (0.0, z + 0.55), (-gable, z)]  # noqa: E501  # fmt: skip
        self.on("stone", top, x, 0.28, 0.5)
        inner: Section = bow(gable - 0.17, 0.33, z, 8) if bowed else [(gable - 0.33, z + 0.03), (0.0, z + 0.36), (0.33 - gable, z + 0.03)]  # noqa: E501  # fmt: skip
        self.flat("shade", inner, x, 0.285)

    def group(self, x: float, z: float, bowed: bool | None, upper: bool) -> None:
        """Two sash windows in one white frame. ``z`` is the sill."""
        head = z + (2.24 if upper else 2.37)
        foot = z - 0.33 if upper else z - 0.02
        for a, b in ((-1.30, -1.09), (-0.24, 0.24), (1.09, 1.30)):
            self.box("stone", x + a, x + b, -0.1, 0.1, foot, head + 0.17)
        self.box("stone", x - 1.30, x + 1.30, -0.05, 0.1, head, head + 0.45)
        for s in (-0.665, 0.665):
            self.light(x + s, 0.425, z, head)
            self.box("stone", x + s - 0.33, x + s + 0.33, -0.12, 0.1, head, head + 0.45)
            if upper:
                self.box("stone", x + s - 0.55, x + s + 0.55, -0.16, 0.1, z - 0.13, z)
                self.box("stone", x + s - 0.44, x + s + 0.44, -0.07, 0.1, z - 0.67, z - 0.13)
        if not upper:
            self.box("stone", x - 1.13, x + 1.13, -0.07, 0.1, 3.57, z)
            self.box("stone", x - 0.74, x + 0.74, -0.09, 0.1, 3.49, z)
        if bowed is not None:
            self.hood_over(x, 1.46, head + 0.63, bowed, 0.97)

    def single(self, x: float) -> None:
        """An upper window of a pavilion."""
        z, head = 8.55, 10.77
        for a, b in ((-0.735, -0.525), (0.525, 0.735)):
            self.box("stone", x + a, x + b, -0.1, 0.1, 7.92, head + 0.2)
        self.box("stone", x - 0.735, x + 0.735, -0.05, 0.1, head, 11.3)
        self.box("stone", x - 0.36, x + 0.36, -0.12, 0.1, head, 11.3)
        self.light(x, 0.525, z, head, 4)
        self.box("stone", x - 0.735, x + 0.735, -0.05, 0.1, 7.92, z)
        self.box("stone", x - 0.65, x + 0.65, -0.15, 0.1, z - 0.13, z)
        self.strip("joint", x - 0.48, x + 0.48, 8.04, 8.07, 0.056)
        self.hood_over(x, 0.95, 11.46, False, 0.92)

    def arch(self) -> None:
        """The round-headed window of a pavilion in its stepped white surround."""
        half, sill, spring = 1.29, 4.22, 5.62
        for z0, z1, w in ((4.19, 4.40, 1.64), (4.40, 4.72, 1.76), (4.72, 5.07, 1.64), (5.07, 5.56, 1.75), (5.90, 6.20, 1.56), (6.20, 6.55, 1.44), (6.55, 6.94, 1.32), (7.30, 7.65, 0.72)):  # noqa: E501  # fmt: skip
            self.strip("stone", -w, w, z0, z1, 0.02)
        self.on("stone", [(-0.15, 6.85), (0.15, 6.85), (0.36, 7.76), (-0.36, 7.76)], 0.0, 0.1, 0.2)
        self.on("glass", arched(half, sill, spring, 14), 0.0, 0.05, 0.1)
        for x in (-0.455, 0.455):
            top = spring + math.sqrt(half**2 - (abs(x) + 0.06) ** 2)
            self.box("sash", x - 0.055, x + 0.055, -0.08, 0.05, sill, top)
        self.box("sash", -half, half, -0.08, 0.05, 5.60, 5.72)
        self.box("sash", -half, half, -0.06, 0.05, sill, sill + 0.14)
        for x in (-0.87, 0.0, 0.87):
            top = spring + math.sqrt(half**2 - (abs(x) + 0.03) ** 2) - 0.02
            self.strip("sash", x - 0.014, x + 0.014, sill, top, 0.065)
        for z in (4.76, 5.18, 6.14, 6.52):
            w = half - 0.02 if z < spring else math.sqrt(half**2 - (z + 0.03 - spring) ** 2) - 0.02
            self.strip("sash", -w, w, z - 0.014, z + 0.014, 0.065)
        self.box("stone", -1.30, 1.30, -0.05, 0.1, 3.57, sill)
        self.box("stone", -0.94, 0.94, -0.12, 0.1, 3.50, sill)

    def column(self, x: float, out: float) -> None:
        c = Model("column")
        c.turned("stone", [(0.27, 8.78), (0.27, 8.88), (0.21, 9.0), (0.185, 11.88), (0.2, 11.95)], 10)  # noqa: E501  # fmt: skip
        self.put_model(c, 0.0, (x, -out))
        self.box("stone", x - 0.28, x + 0.28, -out - 0.24, -out + 0.2, 11.90, 12.06)


def _pier(half: float, columns: tuple[float, ...], low: float, high: float) -> _Part:
    """A pier with columns on its upper half. ``low`` and ``high``: how far its lower part and
    the brick behind the columns stand in front of the wall."""
    p = _Part("pier")
    out = high + 0.22
    p.box("stone", -half, half, -low, 0.1, FOOT, LEDGE[0])
    p.box("stone", -half - 0.1, half + 0.1, -low - 0.09, 0.1, FOOT, PLINTH)
    p.box("stone", -half - 0.09, half + 0.09, -low - 0.08, 0.1, *STRING)
    p.box("stone", -half - 0.16, half + 0.16, -low - 0.13, 0.1, *LEDGE)
    p.box("stone", -half - 0.03, half + 0.03, -out - 0.06, 0.1, LEDGE[1], 8.78)
    p.box("brick", -half - 0.03, half + 0.03, -high, 0.1, 8.7, CORNICE[0] + 0.02)
    for lo, hi in (UPPER[0], (10.39, 10.72), UPPER[1], (9.02, 9.36)):
        p.box("stone", -half - 0.04, half + 0.04, -high - 0.01, 0.1, lo, hi)
    for x in columns:
        p.column(x, high)
    wide = max(columns) + 0.245
    for lo, hi in ((8.98, 9.36), (9.69, 10.05), (10.37, 10.77)):
        p.box("stone", -wide, wide, -out, 0.0, lo, hi)
    p.box("stone", -wide - 0.09, wide + 0.09, -out - 0.06, 0.1, 12.06, 12.16)
    p.box("stone", -wide - 0.17, wide + 0.17, -out - 0.14, 0.1, 12.16, 12.26)
    p.box("stone", -half - 0.02, half + 0.02, -high, 0.4, 12.05, TOP - 0.08)
    for grow, top in ((0.02, 12.9), (-0.03, 13.04), (-0.09, 13.16)):
        p.box("stone", -wide - grow, wide + grow, -out - grow, 0.4, 12.26, top)
    return p


def _pavilion(w: _Part, x: float) -> None:
    f = _Part("pavilion")
    pier = _pier(0.61, (-0.318, 0.318), 0.55, 0.26)
    for z in JOINTS[2:]:
        pier.box("joint", -0.615, 0.615, -0.556, 0.0, z, z + 0.035)
    for z in JOINTS[:2]:
        pier.strip("joint", -0.71, 0.71, z, z + 0.03, 0.646)
    pier.box("stone", -0.48, 0.48, -0.6, 0.0, 7.7, LEDGE[0])
    oval = [(0.32 * math.cos(math.pi * k / 6), 7.32 + 0.4 * math.sin(math.pi * k / 6)) for k in range(12)]  # noqa: E501  # fmt: skip
    pier.on("stone", oval, 0.0, 0.6, 0.2)
    pier.flat("shade", [(0.7 * a, 7.32 + 0.75 * (z - 7.32)) for a, z in oval], 0.0, 0.605)
    pier.on("stone", [(0.0, 6.35), (0.13, 6.62), (0.06, 6.95), (-0.06, 6.95), (-0.13, 6.62)], 0.0, 0.6, 0.2)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        a, b, c = sorted((s * 2.27, s * SIDE))[0], sorted((s * 2.27, s * SIDE))[1], s * 3.48
        f.box("brick", a, b, 0.0, 0.5, LEDGE[1], CORNICE[0])
        f.bands(a, b, UPPER[:2], True)
        f.crown(a, b)
        a, b = sorted((s * 2.46, s * SIDE))
        f.box("stone", a, b, 0.0, 0.5, FOOT, LEDGE[0])
        f.bands(a, b, ((LEDGE[1], 8.68),), True)
        f.box("stone", a - 0.08, b + 0.08, -0.13, 0.4, *LEDGE)
        f.base(a - 0.05, b + 0.05)
        f.cut_stone(a, b)
        f.put(pier, 0.0, (c, 0.0))
    w.put(f, 0.0, (x, CORNER))
    g = _Part("bay")
    g.bands(-2.3, 2.3, UPPER)
    g.bands(-2.5, 2.5, LOWER)
    g.base(-2.5, 2.5)
    g.crown(-2.3, 2.3)
    for at in (-1.265, 1.265):
        g.single(at)
    g.arch()
    w.put(g, 0.0, (x, BAY))


def _wing(w: _Part, side: int) -> None:
    f = _Part("wing")
    a, b = sorted((side * 2.15, side * (PAVILION - SIDE)))
    f.bands(a, b, UPPER + LOWER)
    f.base(a, b)
    f.crown(a, b)
    for k, u in enumerate(GROUPS):
        f.group(side * u, 8.49, k != 1, True)
        f.group(side * u, 4.21, k != 1, False)
    for u in (2.47, PAVILION - SIDE - 0.3):
        f.m.rod("stone", (side * u, -0.12, FOOT), (side * u, -0.12, 11.5), 0.055, 0.055, 6)
        f.box("stone", side * u - 0.14, side * u + 0.14, -0.24, 0.05, 11.47, 11.78)
    w.put(f, 0.0, (MID, WING))


def _return(x0: float, x1: float) -> _Part:
    """The side of a part that stands in front of its neighbour: cut stone below, brick above."""
    f = _Part("return")
    f.box("stone", x0, x1, -0.004, 0.2, FOOT, LEDGE[0])
    f.box("stone", x0, x1, -0.12, 0.2, *LEDGE)
    f.bands(x0, x1, ((LEDGE[1], 8.68),), True)
    f.base(x0, x1)
    f.cut_stone(x0, x1)
    f.bands(x0, x1, UPPER[:2], True)
    f.crown(x0, x1)
    return f


def _end(windows: bool, side: int, back: float) -> _Part:
    """An end of the building. ``side`` turns y into the part's own x."""
    f = _Part("end")

    def across(y0: float, y1: float) -> tuple[float, float]:
        return min(side * y0, side * y1), max(side * y0, side * y1)

    corner, rest, front = across(CORNER, -8.74), across(-8.74, back), across(CORNER, PARAPET_END)
    f.box("stone", *corner, -0.004, 0.2, FOOT, LEDGE[0])
    f.cut_stone(*corner)
    f.base(*across(CORNER, back))
    f.box("stone", *across(CORNER, back), -0.12, 0.2, *LEDGE)
    f.bands(*rest, LOWER, True)
    f.bands(*across(CORNER, back), UPPER[1:2], True)
    f.bands(*front, UPPER[:1], True)
    f.crown(*front)
    if windows:
        for k, y in enumerate(END_GROUPS):
            x = side * y
            f.group(x, 8.49, None if k else False, True)
            f.box("stone", x - 1.25, x + 1.25, -0.04, 0.1, 7.0, LEDGE[0])
            f.group(x, 4.21, True, False)
        f.m.rod("stone", (side * -8.42, -0.12, 8.5), (side * -8.42, -0.12, 11.5), 0.055, 0.055, 6)
        f.box("stone", side * -8.42 - 0.14, side * -8.42 + 0.14, -0.24, 0.05, 11.47, 11.78)
        f.m.rod("stone", (side * -4.53, -0.14, FOOT), (side * -4.53, -0.14, 7.2), 0.055, 0.055, 6)
    return f


def _middle(w: _Part) -> None:
    """The bay with the door."""
    f = _Part("middle")
    # Below: cut stone round the door, which lies deep in the wall.
    for a, b in ((-2.17, -0.82), (0.82, 2.17)):
        f.box("stone", a, b, -0.12, 0.6, FOOT, LEDGE[0])
        f.cut_stone(a, b, 0.12)
        f.box("stone", a - 0.05, b + 0.05, -0.2, 0.4, *STRING)
    for s in (-1, 1):
        a, b = sorted((s * 0.86, s * 2.24))
        f.box("stone", a, b, -0.21, 0.4, FOOT, PLINTH)
        a, b = sorted((s * 0.9, s * 2.27))
        f.box("stone", a, b, -0.24, 0.4, *LEDGE)
    f.box("stone", -0.83, 0.83, -0.05, 0.6, 5.95, 7.10)
    f.on("stone", [(-0.26, 5.95), (0.26, 5.95), (0.42, 6.63), (-0.42, 6.63)], 0.0, 0.1, 0.2)
    f.box("brick", -0.83, 0.83, 0.02, 0.6, 7.10, 8.6)
    f.box("stone", -0.83, 0.83, -0.05, 0.2, 7.64, 8.49)
    f.box("stone", -0.5, 0.5, -0.05, 0.2, 7.10, 7.64)
    f.box("stone", -0.82, 0.82, -0.3, 0.6, FOOT, 2.42)
    f.box("door", -0.80, 0.80, 0.42, 0.6, 2.42, 4.70)
    f.box("sash", -0.80, 0.80, 0.40, 0.6, 4.70, 4.82)
    f.box("glass", -0.80, 0.80, 0.44, 0.6, 4.82, 5.95)
    for x in (-0.78, 0.0, 0.78):
        f.box("sash", x - 0.03, x + 0.03, 0.41, 0.6, 2.42 if x else 4.82, 5.95)
    f.box("joint", -0.012, 0.012, 0.41, 0.6, 2.42, 4.70)
    # The hood over the door: two shelves and a small gable between them.
    for s in (-1, 1):
        a, b = sorted((s * 0.52, s * 1.03))
        f.box("stone", a, b, -0.4, 0.0, 6.65, 6.9)
        a, b = sorted((s * 0.52, s * 1.15))
        f.box("stone", a, b, -0.56, 0.0, 6.95, 7.09)
        rake: Section = [(s * 0.66, 6.95), (s * 0.60, 7.09), (0.0, 7.52), (0.0, 7.30)]
        f.on("stone", rake, 0.0, 0.58, 0.6)
    f.on("shade", [(-0.5, 7.0), (0.5, 7.0), (0.0, 7.34)], 0.0, 0.3, 0.3)
    # Above: brick, with the double window.
    for a, b in ((-2.21, -0.98), (0.98, 2.21)):
        f.box("brick", a, b, 0.0, 0.6, LEDGE[1], CORNICE[0])
        f.bands(a, b, (*UPPER[:2], (LEDGE[1], 8.68)), True)
    f.box("brick", -1.0, 1.0, 0.08, 0.6, 8.4, CORNICE[0])
    f.crown(-2.21, 2.21)
    n = _Part("window")
    for a, b in ((-0.97, -0.78), (-0.13, 0.13), (0.78, 0.97)):
        n.box("stone", a, b, -0.1, 0.1, 8.49, 10.90)
    for x in (-0.455, 0.455):
        n.light(x, 0.325, 8.51, 10.68, 2)
    n.box("stone", -0.97, 0.97, -0.12, 0.1, 8.42, 8.53)
    n.box("stone", -0.97, 0.97, -0.08, 0.1, 10.68, 10.90)
    n.box("stone", -0.67, 0.67, -0.12, 0.1, 10.70, 11.43)
    n.on("stone", [(-0.2, 10.68), (0.2, 10.68), (0.36, 11.69), (-0.36, 11.69)], 0.0, 0.18, 0.3)
    n.on("stone", [(-0.2, 11.6), (0.2, 11.6), (0.23, 12.04), (-0.23, 12.04)], 0.0, 0.18, 0.3)
    f.put(n, 0.0, (0.0, 0.08))
    pier = _pier(0.47, (0.0,), 0.46, 0.22)
    pier.box("stone", -0.2, 0.2, -0.52, 0.0, 7.82, LEDGE[0])
    pier.box("stone", -0.2, 0.2, -0.52, 0.0, STRING[1], 4.69)
    pier.strip("shade", -0.33, 0.33, 4.59, 7.95, 0.464)
    fall: Section = [(0.0, 4.95), (0.13, 5.15), (0.06, 5.4), (0.13, 7.3), (-0.13, 7.3), (-0.06, 5.4), (-0.13, 5.15)]  # noqa: E501  # fmt: skip
    pier.on("stone", [fall[k] for k in (0, 1, 2, 5, 6)], 0.0, 0.5, 0.2)
    pier.on("stone", [fall[k] for k in (2, 3, 4, 5)], 0.0, 0.5, 0.2)
    for z in JOINTS[:2]:
        pier.strip("joint", -0.57, 0.57, z, z + 0.03, 0.556)
    for x in (-1.525, 1.525):
        f.put(pier, 0.0, (x, 0.0))
    w.put(f, 0.0, (MID, MIDDLE))
    w.m.rod("sash", (MID, -8.55, 12.2), (MID, -8.55, 18.5), 0.07, 0.05, 8)


def _roofs(w: _Part) -> None:
    # The long roof, up to the slopes of the pavilions.
    a, b = MID - PAVILION, MID + PAVILION
    long: dict[str, Point] = {"a": (-15.12, -6.15, 12.12), "b": (13.19, -6.15, 12.12), "c": (16.67, -1.44, 14.15), "d": (-19.18, -1.44, 14.15), "e": (12.1, 5.3, 11.47), "f": (-13.85, 5.3, 11.47)}  # noqa: E501  # fmt: skip
    w.mesh("iron_roof", (long, "a b c,a c d,d c e,d e f"), 11.36)
    w.box("gutter", a + SIDE - 0.4, b - SIDE + 0.4, WING + 0.3, -6.1, 11.9, 12.1)
    w.box("gutter", MID - 1.8, MID + 1.8, MIDDLE + 0.3, WING + 0.4, 11.9, 12.1)
    left: dict[str, Point] = {"fl": (-22.5, -7.9, 12.45), "fr": (-15.7, -7.9, 12.42), "e": (-15.12, -7.3, 12.13), "g": (-14.08, -3.9, 11.62), "r": (-19.18, -3.9, 14.14), "s": (-19.18, 4.67, 14.14), "wl": (-22.5, -3.8, 12.46), "we": (-24.2, -3.8, 11.6), "bl": (-24.2, 9.7, 11.6), "br": (-14.08, 9.7, 11.62)}  # noqa: E501  # fmt: skip
    sides = "fl fr r,fr e r,e g r,g s r,g br s,br bl s,bl wl s,bl we wl,wl r s,wl fl r"
    w.mesh("iron_roof", (left, sides), 11.42)
    right: dict[str, Point] = {"fl": (20.0, -7.8, 12.41), "fr": (13.66, -7.8, 12.40), "e": (13.17, -7.3, 12.12), "g": (12.28, -4.2, 11.60), "r": (16.67, -4.2, 14.14), "s": (16.67, 4.47, 14.14), "wl": (20.0, -3.8, 12.41), "we": (21.7, -3.8, 11.53), "bl": (21.7, 9.6, 11.53), "br": (12.28, 9.6, 11.60)}  # noqa: E501  # fmt: skip
    w.mesh("iron_roof", (right, sides), 11.36)
    for lo, hi, x0, x1 in ((a - 4.1, a + 4.1, -23.5, -22.3), (b - 4.1, b + 4.1, 19.8, 21.0)):
        w.box("gutter", lo, hi, CORNER + 0.35, -7.0, 12.2, 12.4)
        w.box("gutter", x0, x1, -7.9, PARAPET_END, 12.2, 12.4)
    # The short wing at the back of the right end, and the block behind the middle.
    short: dict[str, Point] = {"a": (19.4, 6.4, 12.75), "b": (21.3, 6.4, 12.75), "c": (21.7, 3.1, 11.5), "d": (23.75, 3.1, 11.5), "e": (23.75, 9.65, 11.5), "f": (21.7, 9.65, 11.5)}  # noqa: E501  # fmt: skip
    w.mesh("iron_roof", (short, "c d b,c b a,d e b,e f b,f a b"), 11.36)
    w.m.prism("iron_roof", [(-4.75, 8.72), (2.45, 8.72), (2.45, 8.86), (-1.15, 9.93), (-4.75, 8.86)], "y", 4.5, 10.5)  # noqa: E501  # fmt: skip
    w.m.prism("brick", [(-4.45, FOOT), (2.15, FOOT), (2.15, 9.2), (-1.15, 10.2), (-4.45, 9.2)], "y", 10.45, 11.05)  # noqa: E501  # fmt: skip


def _back(w: _Part) -> None:
    """The walls behind the front, and the low rooms against the back."""
    a, b = MID - PAVILION, MID + PAVILION
    w.box("brick", a, b, WING, -6.2, FOOT, CORNICE[0])
    w.box("brick", a, b, -6.3, BACK, FOOT, 11.55)
    for x in (a, b):
        w.box("brick", x - SIDE, x + SIDE, BAY, PARAPET_END, FOOT, CORNICE[0])
        w.box("brick", x - SIDE, x + SIDE, PARAPET_END - 0.1, BACK, FOOT, 11.6)
    w.box("brick", MID - 2.21, MID + 2.21, MIDDLE + 0.55, WING + 0.1, FOOT, CORNICE[0])
    w.box("brick", a - SIDE, -14.42, BACK - 0.1, 9.38, FOOT, 11.6)
    w.box("brick", 12.6, b + SIDE, BACK - 0.1, 9.28, FOOT, 11.5)
    w.box("brick", b, 23.4, 3.45, 9.28, FOOT, 11.5)
    w.box("brick", -4.45, 2.15, BACK - 0.1, 10.5, FOOT, 8.8)
    for x0, x1, y in ((-23.85, -14.42, 9.38), (-14.42, -4.45, BACK), (2.15, 12.6, BACK), (12.6, 23.4, 9.28)):  # noqa: E501  # fmt: skip
        w.box("stone", x0, x1, y - 0.1, y + 0.12, *LEDGE)
    w.box("brick", 16.4, 19.0, 9.2, 11.05, FOOT, 10.95)
    w.box("gutter", 16.3, 19.1, 9.2, 11.15, 10.95, 11.05)
    w.m.prism("brick", [(9.2, FOOT), (11.6, FOOT), (11.6, 5.1), (9.2, 6.0)], "x", 15.0, 23.2)
    w.m.prism("iron_roof", [(9.2, 6.0), (11.75, 5.05), (11.75, 5.15), (9.2, 6.12)], "x", 14.9, 23.3)
    w.box("brick", 12.6, 15.0, 9.2, 10.4, FOOT, 4.9)
    w.box("iron_roof", 12.5, 15.0, 9.2, 10.5, 4.9, 5.0)


def build() -> Model:
    w = _Part("hokitika_government_buildings")
    _back(w)
    _middle(w)
    a, b = MID - PAVILION, MID + PAVILION
    for side, x in ((-1, a), (1, b)):
        _pavilion(w, x)
        _wing(w, side)
    # The sides of the pavilions and of the middle bay, back to the wings.
    w.put(_return(CORNER, WING), 90.0, (a + SIDE, 0.0))
    w.put(_return(-WING, -CORNER), -90.0, (b - SIDE, 0.0))
    w.put(_return(MIDDLE, WING), 90.0, (MID + 2.21, 0.0))
    w.put(_return(-WING, -MIDDLE), -90.0, (MID - 2.21, 0.0))
    w.put(_end(True, -1, 9.38), -90.0, (a - SIDE, 0.0))
    w.put(_end(False, 1, 3.45), 90.0, (b + SIDE, 0.0))
    _roofs(w)
    res = w.m.placed(TURN, CENTRE, DATUM)
    res.name = "hokitika_government_buildings"
    return res


__all__ = ["DATUM", "MATERIALS", "TURN", "build"]
