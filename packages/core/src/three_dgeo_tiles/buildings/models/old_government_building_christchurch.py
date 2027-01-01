# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Old Government Building in Cathedral Square, Christchurch (Joseph Clarkson Maddison, 1910
to 1913).

The record beside this file (``old_government_building_christchurch.json``) gives the sources,
the rights and the position.

x runs along the front (Worcester Street) from left to right as seen from the street, counted
from the middle, and y runs from the front to the back. The heights are those of the survey
until the end, where they become metres above the anchor.

**Measured** in the open Christchurch LiDAR of 2020 to 2021: the plan of the roofs, the
parapets with their steps, the main cornice, the storey set back on the roof, the back walls and
the ground.

**Measured from photographs:** the front, the end to Cathedral Square and the first windows of
the other end. The cameras of five photographs were worked out together from the parapets, the
cornice and the ground of the LiDAR; the front is taken as symmetrical.

**Simplified:** the capitals, the consoles and the mouldings; the row of dentils is a plain band,
the rock-faced stone has only its courses, and the lettering is left out. The back is drawn
without windows, as no open photograph shows it.
"""

from __future__ import annotations

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, bow, rect

MATERIALS = {
    "brick": ("#87504a", 0.9),
    "stone": ("#c9bfa6", 0.85),  # round the windows, the bands and the columns
    "rock": ("#b1a794", 0.95),  # the ground storey
    "base": ("#84786a", 0.95),  # the darker stone at the foot
    "joint": ("#857c6d", 0.95),
    "cream": ("#dcd5c2", 0.8),  # the painted cornice and parapets
    "render": ("#d0c9b6", 0.9),
    "sash": ("#ebe8df", 0.6),
    "glass": ("#3a444d", 0.2),
    "dark": ("#25282a", 0.8),
    "roof": ("#8d9092", 0.8),
}

TURN = 180.40  # degrees: the front faces north
CENTRE = (0.0, 0.0)  # the anchor: behind the middle of the front
DATUM = 5.35  # the pavement in front of the door

YP, YW = -12.76, -11.82  # the brick faces of the end pavilions and of the wings
YE, YA = -12.79, -12.95  # the middle: its entablature and its stone ground storey
XO, XI = 39.25, 27.55  # a pavilion's outer and inner corner
W0, W1 = -6.84, 4.60  # the west end: the open part between its two brick parts
BACK, BACK_R = 9.10, 12.15  # the back walls, left and right
XB = 21.30  # where the back steps out
CORE = 0.5  # the walls' thickness in front of the plain blocks behind them

PAV = (30.10, 33.40, 36.71)
WING = (12.03, 15.49, 18.93, 22.36, 25.80)
MID = (0.0, 3.89, 7.78)
WEST, WEST_B = -9.83, 7.50
COLUMNS = (1.94, 5.85)
PILASTER = 9.76
PORTICO = (-6.2, -2.79, 0.63, 4.05)

FOOT, PLINTH, STONE = 4.9, 6.85, 12.0  # the bottom, the top of the base, of the ground storey
FLOOR1, STRING0, STRING1 = 13.17, 18.03, 18.55
ARCH, FRIEZE, CORNICE = 21.65, 22.32, 23.62


class Face(Boarded):
    """One face of the building. Its brick face is y = 0."""

    def fill(self, material: str, x0: float, x1: float, z0: float, z1: float, holes: list[tuple[float, float, float, float]]) -> None:  # noqa: E501  # fmt: skip
        """A wall from ``x0`` to ``x1`` with a row of openings (middle, half width, bottom, top),
        all of the same height."""
        _, _, low, high = holes[0] if holes else (0.0, 0.0, z0, z1)
        if low > z0:
            self.box(material, x0, x1, 0.0, CORE, z0, low)
        if high < z1:
            self.box(material, x0, x1, 0.0, CORE, high, z1)
        left = x0
        for at, half, _, _ in [*sorted(holes), (x1, 0.0, low, high)]:
            self.box(material, left, at - half, 0.0, CORE, low, high)
            left = at + half

    def lights(self, at: float, half: float, z0: float, z1: float, rail: float, lower: int, deep: float = 0.3, upper: int = 3) -> None:  # noqa: E501  # fmt: skip
        """The window itself: three small panes over one or two large ones."""
        self.flat("sash", rect(half, z0, z1), at, -deep, deep + 0.25)
        for n, a, b in ((upper, rail + 0.06, z1 - 0.08), (lower, z0 + 0.12, rail - 0.06)):
            w = (2 * half - 0.10 - 0.08 * n) / n
            for k in range(n):
                x = at - half + 0.09 + w / 2 + k * (w + 0.08)
                self.flat("glass", rect(w / 2, a, b), x, 0.03 - deep, deep + 0.2)

    def surround(self, material: str, at: float, inner: float, outer: float, z0: float, z1: float, z2: float, front: float, back: float) -> None:  # noqa: E501  # fmt: skip
        """The stone round an opening: two sides and a head. Only the face and the reveal are
        seen, so the back of each piece runs slantwise through the wall."""
        for s in (-1, 1):
            plan = [(at + s * outer, front), (at + s * inner, front), (at + s * inner, back)]
            self.upright(material, plan if s < 0 else plan[::-1], z0, z2)
        self.m.prism(material, [(front, z2), (front, z1), (back, z1)], "x", at - inner, at + inner)

    def upper(self, at: float) -> None:
        self.surround("stone", at, 0.69, 1.02, STRING1, 21.05, 21.38, -0.07, 0.36)
        self.lights(at, 0.69, STRING1 + 0.05, 21.05, 20.28, 2)

    def first(self, at: float, bowed: bool, consoles: bool = True) -> None:
        for s in (-1, 1) if consoles else ():
            self.m.prism("stone", [(0.0, 16.2), (0.0, 17.02), (-0.36, 17.02)], "x",
                         at + s * 1.0, at + s * 1.2)  # fmt: skip
        self.surround("stone", at, 0.75, 1.23, FLOOR1, 16.52, 17.02, -0.09, 0.36)
        self.flat("stone", [(-0.2, 16.45), (0.2, 16.45), (0.36, 17.02), (-0.36, 17.02)], at, 0.17)
        top = bow(1.46, 0.56, 17.18, 4) if bowed else [(1.46, 17.18), (0.0, 17.74), (-1.46, 17.18)]
        self.on("stone", [(-1.46, 17.0), (1.46, 17.0), *top], at, 0.42, 0.7)
        low = bow(0.95, 0.30, 17.22, 3) if bowed else [(0.85, 17.22), (0.0, 17.53), (-0.85, 17.22)]
        self.flat("joint", low if bowed else [low[2], low[0], low[1]], at, 0.43)
        self.lights(at, 0.75, FLOOR1 + 0.1, 16.52, 15.62, 1)

    def ground(self, at: float, half: float = 0.97, head: float = 11.2) -> None:
        sash = half - 0.17
        self.surround("stone", at, sash, half, 7.75, head - 0.12, head, 0.14, 0.45)
        rail, panes = (10.02, 3) if half > 0.8 else (9.2, 1)
        self.lights(at, sash, 7.75, head - 0.12, rail, 1, 0.38, panes)
        w = half / 0.97
        self.flat("rock", [(-0.30 * w, 10.95), (0.30 * w, 10.95), (0.52 * w, STONE), (-0.52 * w, STONE)], at, 0.07)  # noqa: E501  # fmt: skip
        if half > 0.8:
            self.flat("dark", rect(0.55, 5.88, 6.48), at, 0.13)

    def courses(self, x0: float, x1: float, holes: list[tuple[float, float, float, float]]) -> None:
        """Every second joint between the courses of the ground storey."""
        for k in range(1, 5):
            z, left = PLINTH + k * (STONE - PLINTH) / 5.5, x0
            for at, half, bottom, top in [*sorted(holes), (x1, 0.0, 0.0, 99.0)]:
                if bottom < z < top:
                    self.strip("joint", left, at - half, z - 0.02, z + 0.02, 0.012)
                    left = at + half

    def brackets(self, x0: float, x1: float, step: float = 0.85, z0: float = 23.17, z1: float = 23.43, back: float = 0.25, out: float = 0.72) -> None:  # noqa: E501  # fmt: skip
        super().brackets(x0, x1, step, z0, z1, back, out)

    def storeys(self, x0: float, x1: float, bays: tuple[float, ...], bow_first: bool = False) -> None:  # noqa: E501  # fmt: skip
        """Three storeys of stone and brick with a window in each at every bay."""
        low = [(at, 0.97, 7.7, 11.2) for at in bays]
        self.fill("rock", x0, x1, PLINTH, STONE, low)
        self.courses(x0, x1, low)
        self.fill("brick", x0, x1, FLOOR1, STRING0, [(at, 0.8, FLOOR1, 16.6) for at in bays])
        self.fill("brick", x0, x1, STRING1, ARCH, [(at, 0.8, STRING1, 21.1) for at in bays])
        for k, at in enumerate(bays):
            self.upper(at)
            self.first(at, (k % 2 == 1) != bow_first)
            self.ground(at)

    def ring(self, x0: float, x1: float, y0: float, y1: float, low: bool = True, high: bool = True) -> None:  # noqa: E501  # fmt: skip
        """The base, the bands and the cornice round a block of the building. The cornice
        stands above the roofs, so its blocks are strips along the walls."""

        def r(material: str, z0: float, z1: float, out: float) -> None:
            self.box(material, x0 - out, x1 + out, y0 - out, y1 + out, z0, z1)

        if low:
            r("base", FOOT, PLINTH, 0.10)
            r("stone", STONE, 12.2, 0.18)
            r("stone", 12.2, 12.4, 0.34)
            r("stone", 12.4, 13.0, 0.05)
            r("stone", 13.0, FLOOR1, 0.14)
        if high:
            r("stone", ARCH, 22.0, 0.03)
            r("stone", 22.0, FRIEZE, 0.08)
            r("cream", FRIEZE, 22.84, 0.0)
            r("cream", 22.84, 23.02, 0.14)
            r("cream", 23.02, 23.43, 0.25)
            r("cream", 23.43, CORNICE, 0.80)

    def string(self, x0: float, x1: float, y0: float, y1: float) -> None:
        self.box("stone", x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, STRING0, 18.38)
        self.box("stone", x0 - 0.13, x1 + 0.13, y0 - 0.13, y1 + 0.13, 18.38, STRING1)

    def parapet(self, x0: float, x1: float, y0: float, y1: float, top: float = 26.33) -> None:
        self.box("cream", x0 - 0.05, x1 + 0.05, y0 - 0.05, y1 + 0.05, CORNICE, 24.21)
        self.box("cream", x0, x1, y0, y1, 24.21, top - 0.58)
        for z0, z1, out in ((0.58, 0.30, 0.12), (0.30, 0.12, 0.36), (0.12, 0.0, 0.08)):
            self.box("cream", x0 - out, x1 + out, y0 - out, y1 + out, top - z0, top - z1)

    def balustrade(self, x0: float, x1: float, panels: list[float]) -> None:
        self.box("cream", x0, x1, -0.02, 0.45, CORNICE, 24.23)
        self.box("cream", x0, x1, -0.07, 0.50, 25.17, 25.33)
        left = x0
        for at in panels:
            self.box("cream", left, at - 1.23, 0.0, 0.42, 24.23, 25.17)
            left = at + 1.23
            for k in range(5):
                self.m.tapered("cream", (at + (k - 2) * 0.41, 0.2),
                               [(0.07, 24.23), (0.13, 24.52), (0.06, 25.17)], 3)  # fmt: skip
        self.box("cream", left, x1, 0.0, 0.42, 24.23, 25.17)

    def archway(self, material: str, at: float, half: float, spring: float, deep: float) -> None:
        """The wall over a round arch up to its crown, in two halves."""
        top = spring + half
        for s in (-1, 1):
            arc = [(at - s * u, z) for u, z in bow(half, half, spring, 12)[7:]]
            self.m.prism(material, [(at + s * half, top), (at, top), *arc], "y", 0.0, deep)


def _column() -> Face:
    c = Face("column")
    c.box("stone", -0.62, 0.62, -0.62, 0.62, FLOOR1, 13.35)
    c.m.turned("stone", [(0.60, 13.35), (0.47, 13.68), (0.41, 20.58)], 10)  # fmt: skip
    c.m.turned("stone", [(0.45, 20.55), (0.45, 20.66), (0.50, 21.05), (0.68, 21.50)], 8)
    c.box("stone", -0.60, 0.60, -0.60, 0.60, 21.50, ARCH)
    return c


def _front(b: Face) -> None:
    for s in (-1, 1):
        x0, x1 = sorted((s * XI, s * XO))
        p = Face("pavilion")
        p.storeys(x0, x1, tuple(sorted(s * u for u in PAV)))
        p.brackets(x0 - 0.6, x1 + 0.6)
        b.put(p, 0, (0, YP))
        w = Face("wing")
        x0, x1 = sorted((s * 10.27, s * XI))
        # the hoods are bowed and pointed by turns, from a bow beside the middle
        w.storeys(x0, x1, tuple(sorted(s * u for u in WING)), bow_first=True)
        w.brackets(x0 + 0.3, x1 - 0.3)
        w.balustrade(x0, x1, sorted(s * u for u in WING))
        b.put(w, 0, (0, YW))
        b.ring(x0, x1, YW, YW + 1)
        b.string(x0, x1, YW, YW + 1)
        # the bay with the pilaster
        x0, x1 = sorted((s * 6.4, s * 10.27))
        q = Face("bay")
        low = [(s * MID[2], 0.97, 7.7, 11.2)]
        q.fill("rock", x0, x1, PLINTH, STONE, low)
        q.courses(x0, x1, low)
        q.ground(s * MID[2])
        q.brackets(x0, x1)
        b.put(q, 0, (0, YW - 0.27))
        b.ring(x0, x1, YW - 0.27, YW + 1)
        b.box("stone", s * PILASTER - 0.55, s * PILASTER + 0.55, YW - 0.40, YW, FLOOR1, 13.72)
        b.box("stone", s * PILASTER - 0.42, s * PILASTER + 0.42, YW - 0.25, YW, 13.72, 20.6)
        b.m.prism("stone", [(s * PILASTER - 0.45, 20.6), (s * PILASTER + 0.45, 20.6), (s * PILASTER + 0.66, ARCH), (s * PILASTER - 0.66, ARCH)], "y", YW - 0.36, YW)  # noqa: E501  # fmt: skip
        b.parapet(min(s * 6.2, s * 10.25), max(s * 6.2, s * 10.25), YW - 0.27, YW + 0.5)
        for u in COLUMNS:
            b.put(_column(), 0, (s * u, -12.27))
    # the wall behind the columns
    m = Face("middle")
    bays = tuple(s * u for s in (-1, 1) for u in MID if s > 0 or u > 0)
    m.fill("brick", -10.27, 10.27, FLOOR1, STRING0, [(at, 0.8, FLOOR1, 16.6) for at in bays])
    m.fill("brick", -10.27, 10.27, STRING1, ARCH, [(at, 0.8, STRING1, 21.1) for at in bays])
    for at in bays:
        m.upper(at)
        m.first(at, abs(at) == MID[1])
    b.put(m, 0, (0, YW))
    b.string(-10.27, 10.27, YW, YW + 1)


def _middle(b: Face) -> None:
    """The arch, the entablature over the columns, the pediment and the attic."""
    a = Face("arch")
    z, r, u = 8.88, 2.45, 6.51
    holes = [(s * 4.03, 0.67, 7.9, 10.4) for s in (-1, 1)]
    for s in (-1, 1):
        x0, x1 = sorted((s * r, s * u))
        side = [h for h in holes if h[0] * s > 0]
        a.fill("rock", x0, x1, PLINTH, STONE, side)
        a.box("rock", min(s * 6.0, s * u), max(s * 6.0, s * u), 0.4, 1.4, PLINTH, STONE)
        a.box("base", x0 - (s < 0) * 0.1, x1 + (s > 0) * 0.1, -0.1, 1.6, FOOT, PLINTH)
        a.courses(x0, x1, side)
        a.ground(s * 4.03, 0.67, 10.4)
    a.box("rock", -r, r, 0.0, 1.0, z + r, STONE)
    a.archway("rock", 0.0, r, z, 1.0)
    for s in (-1, 1):  # the sides of the porch
        a.box("rock", min(s * r, s * (r + 0.4)), max(s * r, s * (r + 0.4)), 0.0, 2.4, PLINTH, STONE)
    a.box("dark", -r, r, 2.3, 2.6, FOOT, STONE)
    for k in range(4):
        a.box("base", -r, r, 0.35 * k, 2.4, FOOT, 5.70 + 0.35 * k)
    a.m.prism("rock", [(-0.45, 11.1), (0.45, 11.1), (0.72, 12.55), (-0.72, 12.55)], "y", -0.45, 0.3)
    b.put(a, 0, (0, YA))
    for z0, z1, out in ((STONE, 12.2, 0.12), (12.2, 12.4, 0.28), (12.4, 13.0, 0.0), (13.0, FLOOR1, 0.1)):  # noqa: E501  # fmt: skip
        b.box("stone", -u - out, u + out, YA - out, YW + CORE, z0, z1)
    b.ring(-6.42, 6.42, YE, YW, low=False)
    p = Face("pediment")
    p.brackets(-7.0, 7.0)
    end, foot, apex = 7.22, CORNICE, 26.58
    p.on("cream", [(-6.4, foot), (6.4, foot), (0.0, 26.1)], 0.0, 0.10, 0.6)
    for s in (-1, 1):  # the slopes: a thin upper moulding over a thicker one that holds the blocks
        for t, d, out in ((0.0, 0.2, 0.80), (0.2, 0.62, 0.28)):
            f = [(s * end * (1 - k / (apex - foot)), foot) for k in (t, d)]
            f = [f[0], (0.0, apex - t), (0.0, apex - d), f[1]]
            p.on("cream", f, 0.0, out, 0.6)
        for k in range(8):
            x = 0.42 + k * 0.80
            h = apex - 0.2 - x * (apex - foot) / end
            p.flat("cream", rect(0.14, h - 0.24, h - 0.02), s * x, 0.70, 0.1)  # fmt: skip
    b.put(p, 0, (0, YE))
    b.parapet(-6.42, 6.42, YE + 0.02, YE + 0.85, 27.78)


def _west(b: Face) -> None:
    """The end to Cathedral Square: two brick parts, and columns over three arches between."""
    p = Face("west")
    p.storeys(YP, W0, (WEST,))
    p.storeys(W1, BACK_R, (WEST_B,))
    p.brackets(YP - 0.6, W0 + 0.6)
    p.brackets(W1 - 0.6, BACK_R)
    b.put(p, 90, (XO, 0))
    a = Face("arcade")
    mids = [(PORTICO[k] + PORTICO[k + 1]) / 2 for k in range(3)]
    r, z = 1.19, 10.03
    a.fill("base", W0, W1, PLINTH, z + r, [(at, r, PLINTH, z + r) for at in mids])
    a.box("base", W0, W1, 0.0, CORE, z + r, STONE)
    for at in mids:
        a.archway("base", at, r, z, CORE)
    for at, h in zip(PORTICO, (0.6, 0.52, 0.52, 0.6), strict=True):
        a.box("base", at - h, at + h, -0.08, CORE, FOOT, PLINTH)
    a.balustrade(W0, W1, mids)
    a.brackets(W0, W1)
    b.put(a, 90, (38.50, 0))
    b.box("base", 34.8, 38.45, W0, W1, FOOT, 5.9)  # the porch floor
    for z0, z1, out in ((STONE, 12.4, 0.25), (12.4, 13.0, 0.0), (13.0, FLOOR1, 0.1)):
        b.box("stone", 34.8, 38.50 + out, W0, W1, z0, z1)
    b.ring(37.7, 38.43, W0, W1, low=False)
    for y in PORTICO:
        b.put(_column(), 0, (38.02, y))
    # the wall behind the columns, and the brick sides
    w = Face("recess")
    bays = (-4.16, -0.74, 2.67)
    w.fill("brick", W0, W1, FLOOR1, STRING0, [(at, 0.8, FLOOR1, 16.6) for at in bays])
    w.fill("brick", W0, W1, STRING1, ARCH, [(at, 0.8, STRING1, 21.1) for at in bays])
    w.fill("base", W0, W1, 5.0, STONE, [])
    for k, at in enumerate(bays):
        w.upper(at)
        w.first(at, k != 1, consoles=False)
        w.flat("dark", rect(0.7, 5.9, 9.8), at, 0.02)
    b.put(w, 90, (35.28, 0))
    b.string(34.8, 35.28, W0, W1)
    for y0, y1 in ((W0 - CORE, W0), (W1, W1 + CORE)):
        b.box("brick", 34.8, XO - 0.01, y0, y1, FLOOR1, ARCH)
        b.box("base", 34.8, XO - 0.01, y0, y1, FOOT, STONE)


def _east(b: Face) -> None:
    """The other end is rendered. Only its first windows are seen in a photograph."""
    e = Face("east")
    at = 9.98
    x0, x1 = -BACK, -YP
    e.fill("render", x0, x1 - 0.6, FOOT, STONE, [(at, 0.76, 7.75, 10.86)])
    e.fill("render", x0, x1, STONE, STRING0, [(at, 0.76, 13.3, 16.5)])
    e.fill("render", x0, x1, STRING0, ARCH, [(at, 0.70, 18.6, 21.07)])
    for half, z0, z1, rail, n in ((0.76, 7.75, 10.86, 9.95, 1), (0.76, 13.3, 16.5, 15.6, 1), (0.70, 18.6, 21.07, 20.3, 2)):  # noqa: E501  # fmt: skip
        e.lights(at, half, z0, z1, rail, n)
        e.box("render", at - half - 0.12, at + half + 0.12, -0.1, 0.3, z0 - 0.15, z0)
    e.brackets(x0, x1 + 0.6)
    b.put(e, -90, (-XO - 0.01, 0))


def _roofs(b: Face) -> None:
    c, inner = CORE, XO - CORE
    b.box("render", -XI, -2.85, YW + c, YA + 2.6, FOOT, ARCH)
    b.box("render", 2.85, XI, YW + c, YA + 2.6, FOOT, ARCH)
    b.box("render", -2.85, 2.85, YW + c, YA + 2.6, STONE, ARCH)
    for x0, x1, y1, z1 in ((-XI, XI, BACK, 23.07), (-24.4, 21.9, YA + 2.7, 23.5)):
        b.box("roof", x0, x1, YW + c, y1, ARCH + 0.01, z1)
    for x0, x1, y0, y1, z1 in ((-XI, XI, YA + 2.6, BACK, 23.05), (-inner, -XI, YP + c, BACK, 23.05),
                               (XI, inner, YP + c, W0 - c, 23.07),
                               (XI, 34.8, W0 - c, W1 + c, 23.07),
                               (XB, inner, W1 + c, BACK_R, 23.05)):  # fmt: skip
        b.box("render", x0, x1, y0, y1, FOOT, ARCH)
        b.box("roof", x0, 37.8 if x1 == 34.8 else x1, y0, y1, ARCH, z1)
    # the parapets, one strip for each side
    t = 0.75
    for s in (-1, 1):
        b.parapet(min(s * XI, s * XO), max(s * XI, s * XO), YP, YP + t)
    b.parapet(XO - t, XO, YP + t, W0)
    b.parapet(XO - t, XO, W1, BACK_R)
    b.parapet(-XO, -XO + t, YP + t, -6.4)
    b.parapet(-XO, -XO + t, 1.4, BACK)
    b.box("cream", -XO + 0.02, -XO + 0.5, -6.4, 1.4, CORNICE, 25.33)
    b.box("cream", -XO, -24.4, BACK - 0.8, BACK + 0.02, ARCH, 24.3)
    b.box("cream", XB - 0.02, XO, BACK_R - 0.8, BACK_R + 0.02, ARCH, 24.24)
    # the storey set back on the roof, with a recess behind the middle
    for x0, x1, y0 in ((-24.4, -6.1, -7.4), (-6.1, 5.6, -5.3), (5.6, 21.9, -7.4)):
        ridge = 0.7
        z = 27.23 - (ridge - y0) * 0.083
        b.m.prism("roof", [(y0, 23.0), (BACK, 23.0), (BACK, 26.53), (ridge, 27.23), (y0, z)], "x", x0, x1)  # noqa: E501  # fmt: skip
        b.box("render", x0, x1, y0 - 0.02, y0 + 0.5, 23.0, 27.45)
    b.box("render", -24.4, 21.9, BACK - 0.35, BACK + 0.02, ARCH, 26.72)
    b.box("glass", -6.1, -0.8, YW + 0.6, -5.3, 23.4, 26.95)
    b.box("render", -7.4, -4.3, -1.1, 2.7, 26.8, 28.74)
    b.box("render", -4.3, 3.9, -1.2, 2.2, 26.8, 28.33)
    b.box("render", 24.4, 26.1, 0.6, 2.2, 23.0, 27.35)
    for x in (-17.2, 13.65):
        b.box("render", x - 0.95, x + 0.95, BACK - 0.7, BACK + 1.05, FOOT, 30.12)


def build() -> Model:
    b = Face("old_government_building_christchurch")
    _roofs(b)
    b.ring(-XO, -XI, YP, YP + 0.4)
    b.ring(-XO, -XO + CORE, YP + 0.4, BACK - 0.8, low=False)
    b.string(-XO, -XI, YP, YP + 0.4)
    for y0, y1 in ((YP, W0), (W1, BACK_R - 0.8)):
        b.ring(XI if y0 < 0 else 34.8, XO, y0, y1, high=False)
        b.string(XI if y0 < 0 else 34.8, XO, y0, y1)
    b.ring(XI, XO, YP, YP + 0.4, low=False)
    for y0, y1 in ((YP + 0.4, W0), (W1, BACK_R - 0.8)):
        b.ring(XO - CORE, XO, y0, y1, low=False)
    _front(b)
    _middle(b)
    _west(b)
    _east(b)
    return b.m.placed(TURN, CENTRE, DATUM)
