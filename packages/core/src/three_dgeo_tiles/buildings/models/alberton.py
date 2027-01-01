# SPDX-License-Identifier: AGPL-3.0-or-later
"""Alberton, Mount Albert, Auckland (1863, enlarged in the 1870s). The record beside this file
(``alberton.json``) gives the sources, the rights and the position.

Built in the house's own axes: x runs along the front, to the right as seen from the front, and
y runs back. The front faces north-east. Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2024): every roof, the three towers, the chimneys, the porch and the
low parts at the back.

**Measured in two photographs** of 2024, with their cameras worked out from LiDAR: the front and
the right side, with their verandahs, arches, railings, doors and windows.

**From a small photograph of 1976:** the left side, which has the same verandahs as the front.

**Simplified or left out:** the chevrons on the tower posts, the holes in the arches' brackets,
the pipes, the plants and the front steps with their urns are left out, and the balusters are
plain. The windows on the left side and at the back can't be seen, so those walls are plain.
"""

from __future__ import annotations

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, span

#: The drive at the right side, which is height 0 in the finished model.
DATUM = 57.9
#: The ground falls to the left; the walls go down to here.
FOOT = 56.7
#: The way the front runs (degrees from east, anticlockwise).
TURN = 131.4
CENTRE = (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "white": ("#eceded", 0.6),
    "boards": ("#dfe1df", 0.7),
    "roof": ("#2f8567", 0.55),
    "tower roof": ("#1d6a4e", 0.55),
    "gutter": ("#1c4f3e", 0.55),
    "ceiling": ("#2c5a48", 0.75),
    "iron": ("#1f4a3f", 0.6),
    "ledge": ("#5a5e63", 0.7),
    "deck": ("#8d9190", 0.8),
    "glass": ("#262b31", 0.2),
    "dark": ("#1c1d1f", 0.8),
    "door": ("#17503f", 0.5),
    "brick": ("#a5603f", 0.85),
    "pot": ("#6d6661", 0.8),
}

#: Heights: lower floor, its handrail, the spring and the crown of its arches, its beam; the
#: same for the upper floor, and the edge of the verandah roofs.
DECK, RAIL, SPRING, CROWN, BEAM = 58.04, 58.97, 60.11, 60.78, 60.9
FLOOR, RAIL2, SPRING2, CROWN2, BEAM2, EAVES = 61.48, 62.4, 63.13, 63.69, 63.78, 64.06
#: The posts stand on these lines, and the walls behind them on the next.
FRONT, RIGHT, LEFT, WING = -11.48, 8.45, -7.9, -5.15
WALL, WALL_R, WALL_L, WALL_W = -9.35, 6.3, -5.75, -3.4
#: The towers: their middles, and half the width of their walls.
TOWERS = ((-6.86, -10.62), (7.44, -10.62), (7.4, -1.65))
HALF = 1.35
#: The rise of the verandah roofs for each metre back from their edge.
PITCH = 0.29

#: Gabled roofs: ridge, its height, fall per metre, half the width at the eaves.
Roof = tuple[float, float, float, float]
MAIN: Roof = (-6.12, 67.68, 1.23, 2.45)
GABLE: Roof = (0.27, 67.52, 1.5, 1.85)
LEFT_WING: Roof = (-0.42, 66.75, 1.168, 2.77)
MIDDLE_WING: Roof = (-3.03, 66.9, 1.6, 2.12)
RIGHT_WING: Roof = (3.38, 66.93, 1.427, 2.37)
SMALL: Roof = (-10.05, 66.74, 1.33, 1.5)
REAR: Roof = (-7.12, 66.8, 1.4, 2.2)
PASSAGE: Roof = (0.88, 62.42, 1.14, 1.62)


class _House(Boarded):
    """Adds the parts of this house. A piece of a verandah has its posts on the line y = 0."""

    # -- roofs --------------------------------------------------------------------------

    def gabled(self, axis: str, roof: Roof, lo: float, hi: float, walls: tuple[float, float], foot: float) -> None:  # noqa: E501  # fmt: skip
        """A gabled roof, and the boarded wall under it between ``walls`` down to ``foot``."""
        c, ridge, fall, half = roof
        low = ridge - fall * half
        for s in (-1, 1):
            self.m.prism("roof", [(c, ridge), (c + s * half, low), (c + s * half, low - 0.1), (c, ridge - 0.16)], axis, lo, hi)  # noqa: E501  # fmt: skip
        e = half - 0.25
        z = ridge - fall * e - 0.12
        self.m.prism("boards", [(c - e, foot), (c + e, foot), (c + e, z), (c, ridge - 0.13), (c - e, z)], axis, *walls)  # noqa: E501  # fmt: skip

    def verge(self, roof: Roof, tip: float, window: tuple[float, float, float] | None) -> None:
        """The end of a gable, on the line y = 0: white boards along its edges, the post at its
        top with a finial ``tip`` high, and a window as (half width, sill, top)."""
        c, ridge, fall, half = roof
        low = ridge - fall * half
        for s in (-1, 1):
            self.m.prism("white", [(c + s * half, low - 0.03), (c, ridge - 0.03), (c, ridge - 0.5), (c + s * (half - 0.3), low)], "y", -0.02, 0.08)  # noqa: E501  # fmt: skip
        self.box("white", c - 0.06, c + 0.06, -0.08, 0.06, ridge - 0.95, ridge + 0.45)
        top = Model("finial")
        top.turned("white", [(0.05, ridge + 0.4), (0.1, ridge + 0.5), (0.09, ridge + 0.6), (0.03, tip - 0.06), (0.0, tip)], 6)  # noqa: E501  # fmt: skip
        self.put_model(top, 0.0, (c, 0.0))
        if window:
            w, z0, z1 = window
            wall = _House("window")
            wall.light(c, w, z0, z1, 0, 0.12)
            self.put(wall, 0.0, (0.0, 0.35))

    # -- openings -----------------------------------------------------------------------

    def light(self, c: float, half: float, z0: float, z1: float, panes: int, edge: float = 0.14) -> None:  # noqa: E501  # fmt: skip
        """A sash window with ``panes`` broad panes, narrow ones round them, and a frame."""
        self.strip("white", c - half - edge, c + half + edge, z0 - edge, z1 + edge, 0.05)
        self.strip("glass", c - half, c + half, z0, z1, 0.07)
        mid = (z0 + z1) / 2
        self.strip("white", c - half, c + half, mid - 0.025, mid + 0.025, 0.09, 0.05)
        if panes:
            for z in (z0 + 0.2, z1 - 0.25):
                self.strip("white", c - half, c + half, z - 0.012, z + 0.012, 0.09, 0.05)
            for x in (c - half + 0.16, c + half - 0.16):
                self.strip("white", x - 0.012, x + 0.012, z0, z1, 0.092, 0.05)

    # -- verandahs ----------------------------------------------------------------------

    def railing(self, x0: float, x1: float, floor: float, top: float) -> None:
        self.box("white", x0, x1, -0.05, 0.05, top - 0.07, top)
        self.box("white", x0, x1, -0.025, 0.025, top - 0.2, top - 0.06)
        self.box("white", x0, x1, -0.04, 0.04, floor + 0.06, floor + 0.14)
        n = max(1, round((x1 - x0) / 0.205))
        for k in range(n):
            at = (x0 + (k + 0.5) * (x1 - x0) / n, 0.0)
            self.m.tapered("white", at, [(0.045, floor + 0.13), (0.027, top - 0.19)], 3)

    def arch(self, x0: float, x1: float, curve: list[tuple[float, float]], top: float) -> None:
        """The board over an opening. ``curve`` runs from its side to its middle, as (part of
        half the width, height)."""
        c, h = (x0 + x1) / 2, (x1 - x0) / 2
        for s in (-1, 1):
            edge = [(c + s * h * u, z) for u, z in curve]
            self.m.prism("white", [(c + s * h, top), *edge, (c, top)], "y", -0.04, 0.04)

    def low_arch(self, x0: float, x1: float) -> None:
        """An arch of the lower floor, with a small drop on each side of its middle."""
        self.arch(x0, x1, [(1.0, SPRING), (0.95, 60.32), (0.8, 60.5), (0.58, 60.57), (0.5, 60.7), (0.38, CROWN)], BEAM + 0.02)  # noqa: E501  # fmt: skip
        c, h = (x0 + x1) / 2, (x1 - x0) / 2
        for s in (-1, 1):
            a, b = span(c + s * 0.52 * h, c + s * 0.63 * h)
            self.box("white", a, b, -0.05, 0.05, 60.43, 60.62)

    def high_arch(self, x0: float, x1: float) -> None:
        self.arch(x0, x1, [(1.0, SPRING2), (0.94, 63.37), (0.8, 63.57), (0.58, CROWN2)], BEAM2 + 0.02)  # noqa: E501  # fmt: skip

    def post(self, x: float, z0: float, z1: float, half: float, spring: float) -> None:
        self.box("white", x - half, x + half, -half, half, z0, z1)
        self.box("white", x - half - 0.05, x + half + 0.05, -half - 0.03, half + 0.03, spring - 0.1, spring)  # noqa: E501  # fmt: skip

    def verandah(self, posts: list[float], ends: tuple[float, float], gap: int = -1, gutter: bool = True) -> None:  # noqa: E501  # fmt: skip
        """Two floors of bays between ``ends``, parted by ``posts``. Bay ``gap`` has no railing
        on the lower floor."""
        at = [ends[0], *posts, ends[1]]
        for x in posts:
            self.post(x, DECK, BEAM, 0.08, SPRING)
            self.post(x, FLOOR, BEAM2, 0.065, SPRING2)
        for k in range(len(at) - 1):
            a, b = at[k] + 0.07, at[k + 1] - 0.07
            if k != gap:
                self.railing(a, b, DECK, RAIL)
            self.low_arch(a, b)
            self.railing(a, b, FLOOR, RAIL2)
            self.high_arch(a, b)
        self.floor_edge(*ends)
        self.box("white", *ends, -0.07, 0.07, BEAM2, EAVES - 0.02)
        if gutter:
            self.box("gutter", *ends, -0.55, -0.42, EAVES - 0.15, EAVES - 0.01)

    def floor_edge(self, x0: float, x1: float, more: float = 0.0) -> None:
        """The beam, the row of brackets and the cornice between the floors, and the skirt."""
        self.box("white", x0, x1, -0.07, 0.09, BEAM, 61.12)
        self.box("white", x0 - more, x1 + more, -0.42, 0.1, 61.2, 61.34)
        self.box("ledge", x0 - more * 0.8, x1 + more * 0.8, -0.34, 0.1, 61.33, 61.43)
        n = max(1, round((x1 - x0) / 0.24))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.strip("white", x - 0.06, x + 0.06, 61.05, 61.21, 0.2)
        self.box("white", x0, x1, -0.1, 0.1, FOOT, DECK + 0.02)

    def tower_side(self, floors: str) -> None:
        """One side of a tower. ``floors`` names those that have a railing and an arch."""
        h = HALF
        if "l" in floors:
            self.railing(-h + 0.4, h - 0.4, DECK, RAIL)
        if "a" in floors:
            self.low_arch(-h + 0.42, h - 0.42)
        if "u" in floors:
            self.railing(-h + 0.5, h - 0.5, FLOOR, RAIL2)
        for x in (-h + 0.56, 0.0, h - 0.56):
            self.box("white", x - 0.05, x + 0.05, -0.05, 0.05, RAIL2 - 0.02, 63.5)
            if "u" in floors:
                self.box("white", x - 0.09, x + 0.09, -0.08, 0.08, 63.38, 63.48)
        for a, b in ((-h + 0.5, 0.0), (0.0, h - 0.5)):
            self.arch(a, b, [(0.86, 63.48), (0.72, 63.76), (0.36, 63.88)], 63.96)
        # The beam and the brackets under the roof.
        self.box("white", -h, h, -0.04, 0.12, 63.94, 64.36)
        for k in range(9):
            x = (k - 4) * 0.31
            self.strip("white", x - 0.07, x + 0.07, 64.1, 64.28, 0.18)


def build() -> Model:
    w = _House("alberton")
    _walls(w)
    _roofs(w)
    _verandahs(w)
    for k, at in enumerate(TOWERS):
        _tower(w, at, k)
    _front(w)
    _right_side(w)
    _left_side(w)
    _porch(w)
    _chimneys(w)
    return w.m.placed(TURN, CENTRE, DATUM)


def _walls(w: _House) -> None:
    w.box("boards", WALL_L, WALL_R, WALL, -0.4, FOOT, 64.66)
    w.box("boards", WALL_L, WALL_R, -0.5, 1.95, FOOT, 64.05)
    w.box("boards", -12.35, WALL_L, WALL_W, 2.05, FOOT, 63.6)
    w.box("boards", -4.9, 5.45, 1.9, 6.4, FOOT, 63.3)
    w.box("boards", 1.7, 5.45, 6.3, 9.6, FOOT, 63.5)


def _roofs(w: _House) -> None:
    w.gabled("x", MAIN, -6.1, 6.72, (WALL_L, 6.38), 64.0)
    w.gabled("y", GABLE, -9.68, MAIN[0], (-9.33, MAIN[0]), 64.0)
    w.gabled("x", LEFT_WING, -12.62, -3.1, (-12.35, -3.1), 62.6)
    w.gabled("y", MIDDLE_WING, -5.4, 6.62, (-5.2, 6.3), 62.6)
    w.gabled("y", RIGHT_WING, -5.4, 9.78, (-5.2, 9.55), 62.6)
    w.gabled("y", SMALL, -3.65, LEFT_WING[0], (WALL_W, LEFT_WING[0]), 63.5)
    w.gabled("y", REAR, LEFT_WING[0], 2.42, (LEFT_WING[0], 2.07), 63.0)
    w.gabled("y", PASSAGE, 6.3, 18.05, (6.3, 17.85), FOOT)
    # The low roof between the two wings, falling to the back from a flat part.
    top = [(-6.0, 66.88), (-3.13, 66.86), (0.2, 64.81), (6.55, 63.45)]
    under = [(y, z - 0.1) for y, z in reversed(top)]
    for k in range(3):
        w.m.prism("roof", [top[k], top[k + 1], under[2 - k], under[3 - k]], "x", MIDDLE_WING[0], RIGHT_WING[0])  # noqa: E501  # fmt: skip
        a, b = top[k], top[k + 1]
        w.m.prism("boards", [(a[0], 62.0), (b[0] - 0.02, 62.0), (b[0] - 0.02, b[1] - 0.09), (a[0], a[1] - 0.09)], "x", MIDDLE_WING[0], RIGHT_WING[0])  # noqa: E501  # fmt: skip

    def lean(axis: str, a: tuple[float, float], b: tuple[float, float], lo: float, hi: float) -> None:  # noqa: E501  # fmt: skip
        """A plain slope from its edge ``a`` up to ``b``, as (place, height)."""
        w.m.prism("roof", [a, b, (b[0], b[1] - 0.08), (a[0], a[1] - 0.08)], axis, lo, hi)

    # The verandah roofs, which run up to the foot of the steep roofs.
    lean("x", (-12.0, 64.07), (-8.2, 65.08), -5.7, 6.2)
    lean("y", (8.8, 64.01), (5.8, 64.95), -9.3, -2.9)
    lean("y", (-8.2, 64.05), (-5.4, 64.85), -9.3, -2.0)
    lean("x", (-5.5, 64.08), (-1.75, 65.22), -12.62, -5.7)
    points: dict[str, Point] = {
        "a": (5.3, -0.35, 64.92), "b": (6.1, -0.35, 64.92), "c": (8.8, -0.35, 64.12),
        "d": (8.8, 2.42, 64.1), "e": (5.3, 2.42, 64.11),
    }  # fmt: skip
    w.mesh("roof", (points, "a b e,b d e,b c d"), 64.02)
    lean("y", (-6.0, 64.76), (-3.8, 65.37), -4.4, -1.4)
    w.box("roof", 5.2, 6.25, -3.5, 0.3, 64.6, 64.95)
    # The low parts at the back.
    w.m.prism("boards", [(-7.2, FOOT), (-4.9, FOOT), (-4.9, 62.35), (-7.2, 60.88)], "y", 2.0, 6.15)
    lean("y", (-7.35, 60.88), (-4.9, 62.48), 2.0, 6.25)
    w.box("boards", -11.0, -7.3, 2.0, 3.85, FOOT, 61.56)
    lean("x", (4.0, 61.59), (2.0, 61.71), -11.1, -7.3)
    w.box("boards", 1.7, 5.4, 9.5, 10.75, FOOT, 62.45)
    w.box("roof", 1.55, 5.5, 9.5, 10.85, 62.43, 62.54)


def _verandahs(w: _House) -> None:
    front = _House("front")
    front.verandah([-3.34, -0.94, 1.45, 3.9], (TOWERS[0][0] + HALF, TOWERS[1][0] - HALF), gap=2)
    w.put(front, 0.0, (0.0, FRONT))
    edge = TOWERS[0][1] + HALF
    right = _House("right")
    right.verandah([-7.22, -5.08], (edge, TOWERS[2][1] - HALF))
    w.put(right, 90.0, (RIGHT, 0.0))
    # The last bay on the right, whose lower floor is closed by a window.
    a, b = TOWERS[2][1] + HALF, 1.62
    last = _House("last bay")
    last.verandah([], (a, b))
    last.box("glass", a, b, 0.05, 0.09, RAIL, CROWN)
    last.box("white", a, b, 0.0, 0.1, 58.1, 58.95)
    last.box("white", a, b, -0.03, 0.1, 60.1, 60.18)
    for x in (a + 0.06, (a + b) / 2, b - 0.06):
        last.box("white", x - 0.03, x + 0.03, 0.0, 0.1, RAIL, 60.7)
    for z0, z1 in ((FOOT, BEAM + 0.1), (FLOOR - 0.02, EAVES)):
        last.box("white", b - 0.02, 2.1, -0.09, 0.4, z0, z1)
    w.put(last, 90.0, (RIGHT, 0.0))
    # Its open end, towards the back.
    end = _House("end")
    end.railing(-RIGHT + 0.4, -WALL_R, FLOOR, RAIL2)
    end.high_arch(-RIGHT + 0.4, -WALL_R)
    end.box("white", -RIGHT, -WALL_R, -0.07, 0.07, BEAM2, EAVES - 0.02)
    end.box("boards", -RIGHT + 0.1, -WALL_R, 0.0, 0.1, FOOT, 61.2)
    end.box("gutter", -RIGHT - 0.4, -WALL_R + 0.9, -0.38, -0.27, EAVES - 0.1, EAVES + 0.03)
    w.put(end, 180.0, (0.0, 2.0))
    # The left side, and the front of the left wing.
    left = _House("left")
    left.verandah([7.2], (-WING, -edge))
    w.put(left, -90.0, (LEFT, 0.0))
    wing = _House("left wing")
    wing.verandah([-10.1], (-12.35, LEFT))
    for x in (-12.35, LEFT):
        wing.post(x, FOOT, BEAM + 0.1, 0.09, SPRING)
        wing.post(x, FLOOR, EAVES - 0.02, 0.08, SPRING2)
    w.put(wing, 0.0, (0.0, WING))
    side = _House("left wing's end")
    side.verandah([], (-WALL_W, -WING), gutter=False)
    w.put(side, -90.0, (-12.35, 0.0))
    # The floors, and the ceilings under the upper one.
    for x0, x1, y0, y1 in ((-8.0, 8.6, FRONT, WALL), (WALL_R, RIGHT, WALL, 2.0), (LEFT, WALL_L, WALL, WALL_W), (-12.35, WALL_L, WING, WALL_W)):  # noqa: E501  # fmt: skip
        w.box("deck", x0, x1, y0, y1, FOOT, DECK)
        w.box("ceiling", x0, x1, y0, y1, 61.0, 61.3)
        w.box("deck", x0, x1, y0, y1, 61.28, FLOOR)


def _tower(w: _House, at: tuple[float, float], which: int) -> None:
    """A corner tower: open on both floors, with a tall curved roof."""
    x, y = at
    h = HALF
    for sx in (-1, 1):
        for sy in (-1, 1):
            for wide, z0, z1 in ((0.38, FOOT, 61.2), (0.5, FLOOR - 0.03, 64.0)):
                a, b = span(x + sx * (h - wide), x + sx * h)
                c, d = span(y + sy * (h - wide), y + sy * h)
                w.box("white", a, b, c, d, z0, z1)
    # Sides that look out have railings; the others open on to the verandah.
    out = {0: ("lau", "", "a", "lau"), 1: ("lau", "lau", "a", ""), 2: ("", "u", "", "")}[which]
    for k, floors in enumerate(out):
        if which == 2 and k == 3:
            continue
        side = _House("side")
        side.tower_side(floors)
        if floors in ("lau", "u"):
            side.floor_edge(-h, h, 0.42)
        turn = 90.0 * k
        dx, dy = ((0.0, -h), (h, 0.0), (0.0, h), (-h, 0.0))[k]
        w.put(side, turn, (x + dx * 0.96, y + dy * 0.96))
    w.box("deck", x - h + 0.05, x + h - 0.05, y - h + 0.05, y + h - 0.05, FOOT, DECK)
    w.box("deck", x - h + 0.05, x + h - 0.05, y - h + 0.05, y + h - 0.05, 61.0, FLOOR)
    w.m.tapered("white", at, [(h + 0.2, 64.27), (h + 0.3, 64.33), (h + 0.3, 64.41)])
    w.m.tapered("tower roof", at, [(h + 0.33, 64.4), (h + 0.3, 64.45), (1.4, 64.48), (1.37, 64.75), (1.29, 65.08), (1.1, 65.44), (0.8, 65.82), (0.6, 66.17), (0.48, 66.55), (0.42, 67.0), (0.42, 67.08)])  # noqa: E501  # fmt: skip
    w.m.tapered("gutter", at, [(0.44, 67.05), (0.56, 67.13), (0.56, 67.21)])
    # The iron cresting.
    e = 0.44
    for k in range(4):
        rail = _House("cresting")
        for z in (67.3, 67.68):
            rail.box("iron", -e, e, -0.012, 0.012, z - 0.015, z + 0.015)
        for i in range(3):
            u = (i - 1) * 0.22
            rail.box("iron", u - 0.012, u + 0.012, -0.012, 0.012, 67.2, 67.78)
        dx, dy = ((0.0, -e), (e, 0.0), (0.0, e), (-e, 0.0))[k]
        w.put(rail, 90.0 * k, (x + dx, y + dy))
        knob = Model("knob")
        knob.turned("iron", [(0.03, 67.2), (0.03, 67.85), (0.065, 67.98), (0.0, 68.24)], 5)
        w.put_model(knob, 0.0, (x + dx - dy, y + dy + dx))


def _front(w: _House) -> None:
    f = _House("front wall")
    f.strip("white", -0.48, 1.01, DECK, 61.0, 0.05)
    f.strip("glass", -0.24, 0.77, 59.96, 60.9, 0.07)
    f.strip("dark", -0.29, 0.81, DECK + 0.02, 59.8, 0.07)
    for c in (-3.26, 3.77):
        f.light(c, 0.53, 58.4, 60.86, 1)
    f.light(0.265, 0.5, FLOOR + 0.12, 63.96, 1)
    # The corners of the first house, at the feet of its gable.
    for x in (-1.6, 2.07):
        f.strip("white", x - 0.06, x + 0.06, FLOOR, 64.4, 0.03)
    w.put(f, 0.0, (0.0, WALL))
    g = _House("front gable")
    g.verge(GABLE, 68.5, (0.21, 65.15, 65.95))
    w.put(g, 0.0, (0.0, -9.68))
    # The step at the front door, between two short railings.
    w.box("deck", -0.8, 1.35, -12.1, FRONT, FOOT, DECK - 0.16)
    for x in (-0.94, 1.45):
        r = _House("return")
        r.railing(0.1, 0.75, DECK - 0.1, RAIL)
        w.put(r, -90.0, (x, FRONT))


def _right_side(w: _House) -> None:
    f = _House("right wall")
    f.light(-6.17, 0.52, 59.1, 60.72, 1)
    for a, b in ((-7.14, -6.32), (-6.02, -5.24)):
        f.light((a + b) / 2, (b - a) / 2, 61.95, 64.05, 1, 0.1)
    for x in (-8.44, -3.89):
        f.strip("white", x - 0.06, x + 0.06, FLOOR, 64.6, 0.03)
    f.strip("white", -1.95, -0.9, FLOOR, 63.8, 0.05)
    f.strip("dark", -1.8, -1.05, FLOOR, 63.65, 0.07)
    for c in (0.3, 1.15):
        f.light(c, 0.31, 62.3, 63.82, 1, 0.1)
    w.put(f, 90.0, (WALL_R, 0.0))
    g = _House("right gable")
    g.verge(MAIN, 68.62, (0.26, 65.55, 66.4))
    w.put(g, 90.0, (6.72, 0.0))
    wing = _House("right wing")
    wing.light(3.63, 0.3, 62.24, 63.3, 0, 0.1)
    wing.light(5.05, 0.13, 59.68, 60.05, 0, 0.08)
    w.put(wing, 90.0, (5.45, 0.0))


def _left_side(w: _House) -> None:
    """The gables of the left side, as in 1976, and the small finials at the back."""
    g = _House("left gable")
    c, ridge, fall, half = MAIN
    g.verge((-c, ridge, fall, half), 68.5, (0.26, 65.55, 66.4))
    w.put(g, -90.0, (-6.1, 0.0))
    s = _House("small gable")
    s.verge(SMALL, 67.3, None)
    w.put(s, 0.0, (0.0, -3.65))
    for x, y, tip in ((MIDDLE_WING[0], 6.55, 67.25), (REAR[0], 2.36, 67.35)):
        knob = Model("knob")
        knob.turned("white", [(0.06, 66.5), (0.06, tip - 0.25), (0.09, tip - 0.15), (0.0, tip)], 6)
        w.put_model(knob, 0.0, (x, y))


def _porch(w: _House) -> None:
    """The way in, under the tower on the right side."""
    x, y = TOWERS[2]
    face = x + HALF
    p = _House("way in")
    p.box("white", y - 1.0, y + 1.0, 0.12, 0.3, DECK, 61.0)
    p.strip("dark", y - 0.95, y + 0.9, DECK + 0.01, 60.24, -0.1)
    p.box("white", y + 0.42, y + 0.5, 0.0, 0.15, DECK, 60.3)
    p.box("door", y + 0.52, y + 0.92, 0.02, 0.08, DECK + 0.05, 60.22)
    p.strip("glass", y + 0.62, y + 0.82, 59.1, 60.05, 0.0, 0.06)
    p.box("door", y - 0.97, y - 0.6, 0.02, 0.08, DECK + 0.05, 60.22)
    # Its roof, on two posts.
    p.box("gutter", y - 1.42, y + 1.68, -1.52, 0.05, 60.84, 60.93)
    p.box("white", y - 0.95, y + 1.15, -1.28, -1.14, 60.52, 60.85)
    for u in (y - 0.88, y + 1.08):
        p.box("white", u - 0.07, u + 0.07, -1.28, -1.14, 57.7, 60.6)
        p.box("white", u - 0.05, u + 0.05, -1.2, 0.0, 60.6, 60.85)
    q = _House("arch")
    q.arch(y - 0.81, y + 1.01, [(1.0, 59.95), (0.88, 60.2), (0.6, 60.39), (0.25, 60.46)], 60.54)
    p.put(q, 0.0, (0.0, -1.21))
    p.box("deck", y - 1.35, y + 1.35, -1.35, 0.1, FOOT, DECK - 0.08)
    w.put(p, 90.0, (face, 0.0))


def _chimneys(w: _House) -> None:
    """Brick chimneys, as (x, y, half widths, foot, top of the brick, pots)."""
    for x, y, a, b, foot, top, pots in (
        (-1.05, -5.69, 0.27, 0.56, 65.0, 68.5, 2), (1.72, -5.65, 0.36, 0.55, 65.0, 68.55, 2),
        (3.41, 1.7, 0.37, 0.28, 65.0, 67.85, 1), (3.3, 8.86, 0.38, 0.32, 65.0, 67.75, 1),
        (-12.42, -0.47, 0.42, 0.55, FOOT, 67.8, 2),
    ):  # fmt: skip
        w.box("brick", x - a, x + a, y - b, y + b, foot, top - 0.1)
        for more, z0, z1 in ((0.05, top - 0.42, top - 0.3), (0.09, top - 0.31, top)):
            w.box("brick", x - a - more, x + a + more, y - b - more, y + b + more, z0, z1)
        for k in range(pots):
            pot = Model("pot")
            pot.turned("pot", [(0.13, top - 0.02), (0.11, top + 0.26)], 6)
            w.put_model(pot, 0.0, (x, y + (k - (pots - 1) / 2) * 0.55))
