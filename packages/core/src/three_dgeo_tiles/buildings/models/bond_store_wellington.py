# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Head Office and Bond Store of the Wellington Harbour Board, now the Wellington Museum
(Frederick de Jersey Clere, 1892).

The record beside this file (``bond_store_wellington.json``) gives the sources, the rights and
the position.

x runs along the west front from north to south, which is to the right as seen from Jervois
Quay, and y runs from the front to the back. The heights are those of the survey until the end,
where they become metres above the anchor.

**Measured** in the open Wellington LiDAR of 2019: the cornice, the string course, the steep
roof with its places for the dormers, the tower on the west side, the flagpoles, the boxes on
the roof, the lift tower and its bridge.

**Measured from photographs:** the pilasters, the windows and the doors of the west and north
sides, the dormers' shape and the ironwork. The cameras of three photographs were worked out
from LiDAR.

**Judged by eye:** how deep the wall panels and the window frames are, and the underside of the
bridge.

**Not seen in any open photograph:** the south side, which repeats the north side without its
door and balcony, and most of the east side, which repeats the bays of the west side. One
photograph shows at a steep angle that the east side's first bays are the same.

**Simplified or left out:** the lettering, signs and flags, the pictures on the door, the gates
and lamps, the grooves of the pilasters, the scrolls of the ironwork, and the vents and cellar
windows in the plinth. The machinery on the roof is plain boxes.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, arched, bow

#: The ground's height in the survey, on the pavement at the north-west corner.
DATUM = 1.85
#: Degrees anticlockwise from the model's x axis to the grid's east.
TURN = 277.33
#: The middle of the building, which is the anchor.
CENTRE = (-1.57, -0.43)

MATERIALS: dict[str, tuple[str, float]] = {
    "trim": ("#b4c0d2", 0.8),
    "wall": ("#7d879f", 0.85),
    "joint": ("#6d7690", 0.9),
    "dormer": ("#9fb9d3", 0.7),
    "glass": ("#39434e", 0.25),
    "sash": ("#e9e9e6", 0.6),
    "red": ("#a63a22", 0.7),
    "door": ("#8c2a20", 0.7),
    "iron_roof": ("#9ba1a6", 0.6),
    "strip": ("#aab4bd", 0.6),
    "gutter": ("#6b6f73", 0.6),
    "kerb": ("#85847f", 0.9),
    "deck": ("#9c9b97", 0.9),
    "ironwork": ("#3d3f4c", 0.5),
    "pole": ("#dddddb", 0.5),
    "plant": ("#c9c6ba", 0.7),
    "cladding": ("#8f979c", 0.6),
}

#: The line of the cornice: west, east, north and south.
WEST, EAST, NORTH, SOUTH = -8.24, 7.38, -30.25, 27.1
#: The wall panels stand this far behind the cornice, and the pilasters this far.
PANEL, FACE = -0.25, -0.05
#: The top of the plinth, and the bottom and the top of the cornice's flat band.
PLINTH, BAND = 3.12, (12.33, 12.72)
#: The steep roof's foot and head: height, then west, east, north and south.
FOOT, HEAD = (13.4, -7.3, 6.28, -29.2, 26.05), (17.0, -6.22, 5.4, -28.42, 25.27)
#: The top of the kerb round the flat roof.
KERB = 17.2

#: The pilasters of the long sides, by their middles, from north to south.
PIERS = (-24.9, -19.6, -14.4, -5.25, 1.4, 10.72, 15.8, 21.85)
#: The upper windows of the long sides: middle, and how many lights wide.
UPPER = ((-27.35, 3), (-22.4, 3), (-17.1, 3), (-11.95, 2), (-8.25, 2), (-2.0, 3), (3.58, 2),
         (7.39, 2), (12.97, 3), (18.15, 3), (24.2, 3))  # fmt: skip
#: The lower windows, by their middles. The west side has doors in the bays without any.
LOWER = (-28.57, -26.57, -23.36, -21.68, -18.15, -16.25, -11.82, -8.1, 3.7, 7.53, 12.32, 14.1,
         23.6, 25.4)  # fmt: skip
#: The dormers, by the middle of each, from LiDAR.
DORMERS_WEST = (-27.3, -23.6, -20.85, -16.95, -11.7, -8.05, -2.05, 3.75, 7.45, 12.7, 18.25, 23.87)
DORMERS_EAST = (-27.2, -21.8, -16.4, -11.7, -9.1, -6.5, -3.1, -0.6, 3.1, 5.4, 8.0, 17.2, 19.5, 23.7)
DORMERS_END = (-5.25, -0.45, 4.35)
#: The flagpoles: x, y and the top. Each stands inside a square of ironwork.
POLES = ((-27.2, 4.4, 22.4), (-27.0, -5.15, 22.4), (-16.85, -5.35, 22.3), (12.65, -5.3, 22.3),
         (24.2, -5.35, 22.2), (23.95, 4.35, 22.3))  # fmt: skip


class _Side(Boarded):
    """One side. y = 0 is the cornice's line."""

    def upper(self, x: float, lights: int, high: bool) -> None:
        """A first-floor window with two or three lights side by side and small ones above.
        ``high``: it reaches the moulding under the cornice."""
        half, step = (0.4, 0.98) if lights == 3 else (0.39, 1.33)
        at = [x + (k - (lights - 1) / 2) * step for k in range(lights)]
        edge = (lights - 1) / 2 * step + half
        wide = edge + 0.26
        top, head, t1, t0, sill = (11.72, 11.6, 10.12, 9.84, 7.99) if high else (11.2, 11.0, 10.28, 9.95, 8.04)  # noqa: E501  # fmt: skip
        near, back = -PANEL - 0.12, -PANEL + 0.1
        self.strip("glass", x - edge, x + edge, sill, head, PANEL + 0.02)
        for a, b in ((x - wide, x - edge), (x + edge, x + wide)):
            self.box("trim", a, b, near, back, sill - 0.05, top)
        for one, two in pairwise(at):
            self.box("trim", one + half, two - half, near + 0.03, back, sill, head)
        self.box("trim", x - edge, x + edge, near, back, head, top)
        self.box("trim", x - edge, x + edge, near + 0.02, back, t0, t1)
        self.box("trim", x - wide - 0.06, x + wide + 0.06, near - 0.08, back, sill - 0.24, sill)
        self.strip("sash", x - edge, x + edge, 8.98, 9.06, PANEL + 0.03)

    def lower(self, x: float, head: float = 5.84) -> None:
        """A ground-floor window: one tall light in a wide frame, with a panel above it."""
        near, back = -PANEL - 0.1, -PANEL + 0.1
        self.strip("glass", x - 0.48, x + 0.48, 4.0, head, PANEL + 0.02)
        self.strip("sash", x - 0.48, x + 0.48, 5.08, 5.16, PANEL + 0.03)
        for a, b in ((x - 0.75, x - 0.48), (x + 0.48, x + 0.75)):
            self.box("trim", a, b, near, back, 4.0, 6.57)
        self.box("trim", x - 0.48, x + 0.48, near, back, head, 6.57)
        self.box("trim", x - 0.88, x + 0.88, near - 0.12, back, 3.82, 4.0)

    def pilaster(self, a: float, b: float) -> None:
        self.box("trim", a, b, -FACE, 0.4, 7.6, BAND[0])
        self.box("trim", a, b, -FACE, 0.4, PLINTH - 0.1, 6.95)

    def plinth(self, a: float, b: float, top: float = PLINTH) -> None:
        self.box("trim", a, b, -0.11, 0.5, 1.4, top)
        for z in (2.21, 2.53, 2.84):
            self.strip("joint", a, b, z - 0.02, z + 0.02, 0.12)

    def arch(self, material: str, x: float, inner: list[tuple[float, float]], outer: list[tuple[float, float]], out: float) -> None:  # noqa: E501  # fmt: skip
        """A band between two curves with the same number of points."""
        for k in range(len(inner) - 1):
            part = [inner[k], outer[k], outer[k + 1], inner[k + 1]]
            self.on(material, part, x, out, 0.4)

    def carriage(self, x: float) -> None:
        """A wide doorway under a flat arch."""
        self.strip("door", x - 1.6, x + 1.6, 1.5, 5.5, PANEL + 0.02)
        self.flat("door", [(-1.6, 5.3), (1.6, 5.3), *bow(1.6, 0.4, 5.4)], x, PANEL + 0.02)
        for a, b in ((x - 1.95, x - 1.6), (x + 1.6, x + 1.95)):
            self.box("trim", a, b, 0.05, 0.4, 1.4, 5.46)
        self.arch("trim", x, bow(1.6, 0.27, 5.46, 7), bow(1.95, 0.52, 5.46, 7), -0.05)

    def top(self, a: float, b: float, high: bool) -> None:
        """The strip of wall over a bay: plain, or a moulding below a recess."""
        if high:
            self.box("trim", a, b, 0.14, 0.4, 11.74, BAND[0])
            self.m.prism("trim", [(0.3, 11.74), (0.12, 11.78), (0.0, 11.98), (0.0, 12.06), (0.3, 12.06)], "x", a, b)  # noqa: E501  # fmt: skip
        else:
            self.box("trim", a, b, -FACE, 0.4, 11.76, BAND[0])

    def dormer(self, x: float, lights: int, half: float = 0.72, peak: float = 16.25) -> None:
        """A window in the steep roof under its own small gable. Its front is y = 0."""
        z0, eave, head = 13.42, peak - 0.52, peak - 0.8
        self.box("cladding", x - half + 0.02, x + half - 0.02, 0.03, 0.9, z0, eave)
        light = half - 0.27
        self.strip("glass", x - light, x + light, z0 + 0.35, head, -0.01, 0.1)
        self.strip("sash", x - light, x + light, 14.62, 14.7, 0.0, 0.1)
        for a, b in ((x - half, x - light), (x + light, x + half)):
            self.box("dormer", a, b, -0.04, 0.12, z0, eave - 0.1)
        self.box("dormer", x - light, x + light, -0.04, 0.12, head, eave - 0.1)
        self.box("dormer", x - light, x + light, -0.06, 0.12, z0, z0 + 0.35)
        if lights == 2:
            self.box("dormer", x - 0.07, x + 0.07, -0.04, 0.12, z0 + 0.35, head)
        wide = half + 0.3
        self.box("dormer", x - wide + 0.08, x + wide - 0.08, -0.2, 0.75, eave - 0.14, eave)
        self.on("dormer", [(-wide + 0.08, eave), (wide - 0.08, eave), (0.0, peak - 0.06)], x, 0.2, 0.3)  # noqa: E501  # fmt: skip
        self.flat("wall", [(-wide * 0.5, eave + 0.1), (wide * 0.5, eave + 0.1), (0.0, peak - 0.18)], x, 0.21, 0.1)  # noqa: E501  # fmt: skip
        for s in (-1, 1):
            edge, low = s * wide, eave - 0.03
            self.m.prism("iron_roof", [(x + edge, low), (x, peak - 0.05), (x, peak), (x + edge, low + 0.05)], "y", -0.26, 1.0)  # noqa: E501  # fmt: skip


def _long_side(west: bool) -> _Side:
    """The west side, or the east side as if it were seen from the west: its caller turns it
    round, so the places are mirrored there."""
    s = _Side("side")
    f = 1 if west else -1

    def span(a: float, b: float) -> tuple[float, float]:
        return min(f * a, f * b), max(f * a, f * b)

    edges = [NORTH, *PIERS, SOUTH]
    for x in PIERS:
        s.pilaster(*span(x - 0.33, x + 0.33))
    s.pilaster(*span(NORTH - FACE, -29.63))
    s.pilaster(*span(26.52, SOUTH + FACE))
    for a, b in pairwise(edges):
        lo = a + 0.33 if a > NORTH else -29.63
        hi = b - 0.33 if b < SOUTH else 26.52
        s.top(*span(lo, hi), a > -15)
    for x, n in UPPER:
        s.upper(f * x, n, x > -15)
    for x in LOWER:
        s.lower(f * x, 6.3 if x < -15 else 5.84)
    if west:
        s.carriage(-2.0)
        s.carriage(18.2)
        s.plinth(-25.4, -3.95)
        s.plinth(-0.05, 16.25)
        s.plinth(20.15, SOUTH + 0.11)
        s.plinth(NORTH - 0.11, -25.4, 3.8)
    else:
        for x in (-2.95, -1.05, 17.2, 19.1):
            s.lower(f * x)
        s.plinth(*span(NORTH - 0.11, SOUTH + 0.11), 3.3)
    return s


def _end(north: bool) -> _Side:
    """The north side, or the south side without a door."""
    s = _Side("end")
    f = 1 if north else -1
    lo, hi = -EAST, -WEST
    ends = ((lo - FACE, lo + 0.66), (-2.17, -1.67), (2.48, 3.06), (hi - 0.62, hi + FACE))
    for a, b in ends:
        s.pilaster(min(f * a, f * b), max(f * a, f * b))
    for k in range(3):
        a, b = sorted((f * ends[k][1], f * ends[k + 1][0]))
        s.top(a, b, k == 1)
    for x, n in ((-4.5, 3), (0.37, 2), (5.33, 3)):
        s.upper(f * x, n, False)
    for x in (-5.42, -3.57, 4.15, 6.25):
        s.lower(f * x, 6.3)
    if north:
        _porch(s)
        s.plinth(lo - 0.11, -1.4)
        s.plinth(2.1, hi + 0.11)
        for a, b in ((-6.35, -2.75), (3.45, 7.0)):
            s.box("trim", a, b, -0.03, 0.4, PLINTH, 3.82)
    else:
        for x in (-0.55, 1.35):
            s.lower(f * x, 6.3)
        s.plinth(-hi - 0.11, -lo + 0.11)
    return s


def _porch(s: _Side) -> None:
    """The main door on the north side: a red arch, a fanlight and a balcony above."""
    x, spring = 0.35, 5.0
    s.strip("red", x - 1.4, x + 1.4, 6.0, 6.95, PANEL + 0.03)
    for a in (x - 1.93, x + 1.77):
        s.strip("red", a, a + 0.16, 3.6, 6.45, PANEL + 0.03)
    s.strip("door", x - 1.02, x + 1.02, 2.0, 4.6, PANEL + 0.03)
    s.strip("sash", x - 0.03, x + 0.03, 2.1, 4.6, PANEL + 0.04)
    s.flat("glass", arched(1.02, 4.8, spring, 8), x, PANEL + 0.04)
    s.box("sash", x - 1.02, x + 1.02, 0.12, 0.4, 4.58, 4.9)
    for k in range(1, 6):
        t = math.pi * k / 6
        c, z = math.cos(t), math.sin(t)
        s.bar("sash", (x + 1.0 * c, spring + 1.0 * z), (x + 0.35 * c, spring + 0.35 * z), 0.025, PANEL + 0.06, 0.4)  # noqa: E501  # fmt: skip
    curves = [[(r * math.cos(math.pi * k / 8), spring + r * math.sin(math.pi * k / 8)) for k in range(9)] for r in (1.02, 1.3, 1.6, 1.74)]  # noqa: E501  # fmt: skip
    for material, inner, outer, out in (("red", 0, 1, -0.1), ("red", 1, 2, 0.02), ("trim", 2, 3, 0.05)):  # noqa: E501  # fmt: skip
        s.arch(material, x, curves[inner], curves[outer], out)
    for sign in (-1, 1):
        for a, b, out in ((1.02, 1.3, -0.1), (1.3, 1.6, 0.02)):
            lo, hi = sorted((x + sign * a, x + sign * b))
            s.box("red", lo, hi, -out, 0.4, 1.9, spring)
    for at in (-1.25, 0.35, 1.95):
        s.m.prism("trim", [(0.2, 6.7), (-0.1, 6.7), (-0.25, 7.0), (-0.75, 7.15), (-0.95, 7.42), (0.2, 7.42)], "x", at - 0.13, at + 0.13)  # noqa: E501  # fmt: skip
    a, b = -1.62, 2.3
    s.box("trim", a - 0.1, b + 0.1, -1.26, 0.2, 7.42, 7.66)
    s.box("trim", a, b, -1.15, -1.0, 7.66, 8.38)
    s.strip("wall", a + 0.35, b - 0.35, 7.82, 8.22, 1.16)
    for p, q in ((a, a + 0.15), (b - 0.15, b)):
        s.box("trim", p, q, -1.0, 0.2, 7.66, 8.38)


def _belt(m: Model, material: str, section: list[tuple[float, float]]) -> None:
    """A moulding round the four sides. ``section`` is closed and anticlockwise: how far out
    from the cornice's line, and the height."""
    n = len(section)
    v: list[Point] = []
    for out, z in section:
        x0, x1, y0, y1 = NORTH - out, SOUTH + out, WEST - out, EAST + out
        v += [(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)]
    tris = []
    for r in range(n):
        for k in range(4):
            a, b = 4 * r + k, 4 * r + (k + 1) % 4
            c, d = 4 * ((r + 1) % n) + (k + 1) % 4, 4 * ((r + 1) % n) + k
            tris += [(a, b, c), (a, c, d)]
    m.add(material, v, tris)


def _hipped(m: Model, material: str, low: tuple[float, ...], high: tuple[float, ...]) -> None:
    """A block that narrows upwards: height, then west, east, north and south of each end."""
    v: list[Point] = []
    for z, w, e, n, s in (low, high):
        v += [(n, w, z), (s, w, z), (s, e, z), (n, e, z)]
    tris = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    for k in range(4):
        j = (k + 1) % 4
        tris += [(k, j, 4 + j), (k, 4 + j, 4 + k)]
    m.add(material, v, tris)


def _ironwork(m: Model, x0: float, x1: float, y0: float, y1: float, z: float) -> None:
    """A square of railings on the roof's edge."""
    corners = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for k, (ax, ay) in enumerate(corners):
        bx, by = corners[(k + 1) % 4]
        m.rod("ironwork", (ax, ay, z - 0.1), (ax, ay, z + 0.95), 0.045, 0.03, 3)
        for up in (0.12, 0.72):
            m.rod("ironwork", (ax, ay, z + up), (bx, by, z + up), 0.025, 0.025, 3)
        n = round(math.hypot(bx - ax, by - ay) / 0.34)
        for i in range(1, n):
            x, y = ax + (bx - ax) * i / n, ay + (by - ay) * i / n
            m.rod("ironwork", (x, y, z + 0.1), (x, y, z + (0.95 if 2 * i == n else 0.72)), 0.018, 0.018, 3)  # noqa: E501  # fmt: skip


def _on_slope(side: int, along: float, z: float) -> Point:
    """A point on one face of the steep roof: 0 west, 1 east, 2 north, 3 south."""
    k = (z - FOOT[0]) / (HEAD[0] - FOOT[0])
    across = FOOT[side + 1] + k * (HEAD[side + 1] - FOOT[side + 1])
    return (along, across, z) if side < 2 else (across, along, z)


def _roof(w: _Side) -> None:
    m = w.m
    _hipped(m, "iron_roof", FOOT, HEAD)
    z, west, east, north, south = HEAD
    w.box("kerb", north - 0.1, south + 0.1, west - 0.1, east + 0.1, z - 0.05, KERB)
    w.box("deck", north + 0.6, south - 0.6, west + 0.6, east - 0.6, KERB - 0.1, KERB + 0.05)
    for one in (0, 1):
        for two in (2, 3):
            a, b = ((e[two + 1], e[one + 1], e[0]) for e in (FOOT, HEAD))
            m.rod("strip", a, b, 0.13, 0.13, 4)
    # The strips beside the pavilions: face, foot and head.
    lines = [(0, -25.1, -26.2), (0, -18.87, -17.95), (0, -14.93, -15.85), (0, 10.75, 11.65)]
    lines += [(0, 14.65, 13.75), (0, 22.1, 23.1), (0, -4.35, -3.6), (0, 0.15, -0.65)]
    lines += [(1, -25.1, -26.2), (1, 22.1, 23.1)]
    lines += [(f, a, b) for f in (2, 3) for a, b in ((1.95, 3.35), (-3.25, -4.6))]
    for face, foot, head in lines:
        m.rod("strip", _on_slope(face, foot, 13.45), _on_slope(face, head, 16.95), 0.08, 0.08, 4)
    # The tower continues the west face.
    _hipped(m, "iron_roof", (16.9, -6.25, -3.35, -3.68, -0.55), (18.75, -5.8, -3.6, -3.25, -1.0))
    w.box("kerb", -3.42, -0.82, -5.95, -3.45, 18.72, 19.05)
    _ironwork(m, -3.25, -1.0, -5.8, -3.6, 19.05)
    m.rod("pole", (-2.05, -4.55, 19.0), (-2.05, -4.55, 23.7), 0.05, 0.035, 6)
    for x, y, top in POLES:
        m.rod("pole", (x, y, 17.1), (x, y, top), 0.05, 0.035, 6)
        wall = west if y < 0 else east - 1.7
        _ironwork(m, x - 1.0, x + 1.0, wall, wall + 1.7, KERB)
    # Machinery, as plain boxes.
    for box in ((-24.8, -18.7, -2.0, 2.8, 17.85), (-18.6, -14.2, -1.8, 2.5, 18.7),
                (-15.0, -4.0, -3.95, -2.1, 18.4), (-8.6, -3.2, -2.0, 2.6, 19.7),
                (-3.2, 2.9, -0.4, 3.9, 18.5), (3.0, 5.0, 0.0, 3.9, 19.1),
                (5.0, 12.0, -2.9, 1.9, 20.65), (5.0, 17.0, 1.9, 3.9, 20.05),
                (12.0, 17.8, -2.9, 1.9, 20.05), (17.0, 18.8, 0.0, 3.9, 19.1)):  # fmt: skip
        w.box("plant", *box[:4], KERB, box[4])


def _lift_tower(w: _Side) -> None:
    """The later tower behind the east side, with screens round its roof, and the bridge to it."""
    w.box("cladding", 8.42, 14.95, 9.05, 14.14, 1.4, 17.5)
    x0, x1, y0, y1 = 8.42, 14.1, 9.05, 14.14
    for box in ((x0, x1, y0, y0 + 0.15), (x0, x1, y1 - 0.15, y1), (x0, x0 + 0.15, y0 + 0.15, y1 - 0.15), (x1 - 0.15, x1, y0 + 0.15, y1 - 0.15)):  # noqa: E501  # fmt: skip
        w.box("cladding", *box, 17.4, 19.4)
    w.box("cladding", 14.95, 21.1, 9.8, 13.38, 1.4, 18.95)
    w.box("plant", 9.3, 12.85, 9.95, 12.75, 17.4, 19.7)
    w.box("cladding", 10.8, 15.3, 5.6, 9.1, 13.3, 16.2)
    w.box("cladding", 10.8, 15.3, 7.0, 9.1, 10.4, 13.3)
    w.box("cladding", 12.2, 15.2, 4.6, 6.9, 16.1, 17.9)


def build() -> Model:
    w = _Side("bond_store_wellington")
    w.box("wall", NORTH - PANEL, SOUTH + PANEL, WEST - PANEL, EAST + PANEL, 1.4, 13.38)
    _belt(w.m, "trim", [(-0.4, 6.92), (0.05, 6.92), (0.05, 7.06), (0.0, 7.08), (0.0, 7.32), (0.146, 7.42), (0.146, 7.55), (-0.06, 7.72), (-0.4, 7.72)])  # noqa: E501  # fmt: skip
    _belt(w.m, "trim", [(-0.5, BAND[0]), (0.0, BAND[0]), (0.0, BAND[1]), (-0.18, 12.76), (-0.18, 13.04), (-0.5, 13.04)])  # noqa: E501  # fmt: skip
    _belt(w.m, "gutter", [(-0.6, 13.28), (-0.09, 13.28), (-0.09, 13.4), (-0.6, 13.4)])
    w.put(_long_side(True), 0.0, (0.0, WEST))
    w.put(_long_side(False), 180.0, (0.0, EAST))
    w.put(_end(True), -90.0, (NORTH, 0.0))
    w.put(_end(False), 90.0, (SOUTH, 0.0))
    _roof(w)
    for turn, places, at in ((0.0, DORMERS_WEST, (0.0, -7.35)), (180.0, DORMERS_EAST, (0.0, 6.33))):
        s = _Side("dormers")
        for x in places:
            pair = turn == 0.0 and x in (-27.3, -16.95, -2.05, 12.7, 23.87)
            big = turn == 0.0 and x == -2.05
            s.dormer(x if turn == 0.0 else -x, 2 if pair else 1, 0.95 if big else 0.72, 16.8 if big else 16.25)  # noqa: E501  # fmt: skip
        w.put(s, turn, at)
    for turn, sign, x in ((-90.0, -1, -29.42), (90.0, 1, 26.27)):
        s = _Side("dormers")
        for y in DORMERS_END:
            middle = y == -0.45
            s.dormer(sign * y, 1 if middle else 2, 0.9 if middle else 0.78, 16.42 if middle else 16.25)  # noqa: E501  # fmt: skip
        w.put(s, turn, (x, 0.0))
    _lift_tower(w)
    res = w.m.placed(TURN, CENTRE, DATUM)
    res.name = "bond_store_wellington"
    return res


__all__ = ["DATUM", "MATERIALS", "TURN", "build"]
