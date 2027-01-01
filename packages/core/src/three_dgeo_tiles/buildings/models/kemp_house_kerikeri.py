# SPDX-License-Identifier: AGPL-3.0-or-later
"""Kemp House, the mission house in Kerikeri (1821 to 1822): New Zealand's oldest building.

Sizes: the roofs and chimneys come from LiDAR of 2019, and the walls and openings from photographs
of 2006 and 2018 whose cameras were worked out from it. Heights are above NZVD2016. The plan's x
axis runs to the right as seen from the river (north), and y goes into the house (ADR 0156)."""

from __future__ import annotations

from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, span

MATERIALS: dict[str, tuple[str, float]] = {
    "white": ("#efefe9", 0.75),
    "shingle": ("#766f67", 0.95),
    "iron": ("#d5dade", 0.45),
    "green": ("#48695d", 0.7),
    "glass": ("#39434a", 0.25),
    "bar": ("#8fa39a", 0.7),
    "brick": ("#a98e7c", 0.95),
    "cap": ("#857468", 0.95),
    "floor": ("#8d8a82", 0.9),
    "stone": ("#8a847a", 0.95),
}

DATUM = 4.4
TURN = 94.9
CENTRE = (0.0, 0.0)
FOOT = 3.8

LEFT, RIGHT, FRONT, BACK = -7.1, 7.08, -4.22, 0.84  # the old house
LOW = (-10.85, 10.8, 0.5, 4.55)  # the low rooms at the back
EAVE, CROWN = 10.1, 12.5
FLOOR = 4.7
OUT = (-8.95, 8.93, -6.0)  # the posts of the verandah
PAIRS = (-8.8, -6.38, -3.98, -1.66, 1.89, 4.2, 6.5, 8.8)


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def boards(self, a: float, b: float, z0: float, z1: float) -> None:
        """Weatherboards: each one leans out a little at its foot."""
        n = round((z1 - z0) / 0.215)
        step = (z1 - z0) / n
        for k in range(n):
            z = z0 + k * step
            self.m.prism("white", [(0.02, z), (0.02, z + step), (0.0, z + step), (-0.035, z)], "x", a, b)  # noqa: E501  # fmt: skip

    def window(self, at: float, half: float, z0: float, z1: float, panes: int = 3) -> None:  # type: ignore[override]  # fmt: skip
        self.strip("green", at - half, at + half, z0, z1, 0.07)
        self.strip("green", at - half - 0.06, at + half + 0.06, z1 - 0.08, z1, 0.11)
        self.strip("green", at - half - 0.05, at + half + 0.05, z0, z0 + 0.06, 0.12)
        g, low, high = half - 0.12, z0 + 0.12, z1 - 0.14
        self.strip("glass", at - g, at + g, low, high, 0.085, 0.2)
        middle = (low + high) / 2
        self.strip("green", at - g, at + g, middle - 0.03, middle + 0.03, 0.105, 0.1)
        for k in range(1, panes):
            x = at - g + 2 * g * k / panes
            self.strip("bar", x - 0.012, x + 0.012, low, high, 0.095, 0.1)
        for z in ((low + middle) / 2, (middle + high) / 2):
            self.strip("bar", at - g, at + g, z - 0.012, z + 0.012, 0.095, 0.1)


def _roofs(w: _Wall) -> None:
    main: dict[str, Point] = {
        "a": (-7.25, -4.38, EAVE), "b": (7.2, -4.38, EAVE), "c": (7.2, 1.0, EAVE), "d": (-7.25, 1.0, EAVE),  # noqa: E501
        "p": (-4.58, -1.67, CROWN), "q": (4.45, -1.67, CROWN),
    }  # fmt: skip
    w.mesh("shingle", (main, "a b q,a q p,b c q,c d p,c p q,d a p"), EAVE - 0.09)
    low: dict[str, Point] = {
        "a": (-11.0, 0.4, 7.42), "b": (-11.0, 4.73, 7.33), "c": (10.95, 4.73, 7.4), "d": (10.95, 0.4, 7.39),  # noqa: E501
        "p": (-6.4, 0.4, 8.69), "q": (6.43, 0.4, 8.69),
    }  # fmt: skip
    w.mesh("iron", (low, "a p b,b p q,b q c,c q d"), 7.24)
    wing: dict[str, Point] = {
        "a": (6.25, 3.9, 7.6), "b": (10.7, 3.9, 7.67), "c": (10.7, 7.22, 6.91), "d": (6.25, 7.22, 6.84)}  # noqa: E501  # fmt: skip
    w.mesh("iron", (wing, "a b c,a c d"), 6.74)
    roof: dict[str, Point] = {
        "a": (-9.07, 0.45, 7.27), "b": (-9.07, -6.13, 7.27), "c": (9.05, -6.13, 7.27), "d": (9.05, 0.45, 7.27),  # noqa: E501
        "e": (-7.05, 0.45, 8.06), "f": (-7.05, -4.17, 7.97), "g": (7.03, -4.17, 7.97), "h": (7.03, 0.45, 7.97),  # noqa: E501
    }  # fmt: skip
    w.mesh("iron", (roof, "a b f,a f e,b c g,b g f,c d h,c h g"), 7.17)
    for x in (2.07, -2.3):  # skylights in the back slope
        w.m.prism("iron", [(-1.5, 12.2), (-1.03, 11.78), (-1.03, 12.0), (-1.5, 12.43)], "x", x - 0.36, x + 0.36)  # noqa: E501  # fmt: skip
        w.m.prism("glass", [(-1.45, 12.2), (-1.08, 11.9), (-1.08, 12.06), (-1.45, 12.4)], "x", x - 0.3, x + 0.3)  # noqa: E501  # fmt: skip


def _chimneys(w: _Wall) -> None:
    for a, b, top in ((-4.7, -3.88, 13.46), (3.66, 4.47, 13.31)):
        steps = (
            (7.6, 0.14),
            (9.12, 0.14),
            (9.38, 0.06),
            (9.9, 0.06),
            (10.12, 0.0),
            (top - 0.62, 0.0),
        )
        for (z0, p), (z1, q) in pairwise(steps):
            w.m.prism("brick", [(a - p, z0), (b + p, z0), (b + q, z1), (a - q, z1)], "y", 0.79, 1.44)  # noqa: E501  # fmt: skip
        w.box("brick", a - 0.03, b + 0.03, 0.77, 1.47, top - 0.62, top - 0.05)
        w.box("cap", a + 0.02, b - 0.02, 0.82, 1.42, top - 0.05, top)
    w.box("brick", 9.93, 10.6, 1.78, 2.38, 7.2, 9.96)
    w.box("cap", 9.97, 10.56, 1.82, 2.34, 9.96, 10.04)


def _verandah(w: _Wall) -> None:
    x0, x1, y = OUT
    w.box("floor", x0, x1, y, FRONT, FOOT, FLOOR)
    for a, b in ((x0, LEFT), (RIGHT, x1)):
        w.box("floor", a, b, FRONT, LOW[2], FOOT, FLOOR)
    w.box("stone", -0.9, 1.05, y - 0.35, y, FOOT, 4.55)
    w.box("white", x0, x1, y - 0.04, y + 0.06, 7.05, 7.2)
    for a, b in ((x0 - 0.04, x0 + 0.06), (x1 - 0.06, x1 + 0.04)):
        w.box("white", a, b, y, LOW[2], 7.05, 7.2)

    def post(x: float, q: float) -> None:
        w.box("white", x - 0.05, x + 0.05, q - 0.05, q + 0.05, FLOOR, 7.1)

    for c in PAIRS:
        for s in (-0.21, 0.21):
            post(c + s, y)
    for x in (x0, x1):
        for q in (-5.58, -2.9, -2.5, 0.36):
            post(x, q)
    for a, b in pairwise(PAIRS):
        if a < 0 < b:
            continue  # the way in
        w.box("white", a, b, y - 0.03, y + 0.03, 5.64, 5.72)
        for k in range(1, 4):
            x = a + (b - a) * k / 4
            w.box("white", x - 0.025, x + 0.025, y - 0.02, y + 0.02, FLOOR, 5.66)
    for x in (x0, x1):
        w.box("white", x - 0.03, x + 0.03, y, 0.4, 5.64, 5.72)
        for q in (-4.9, -4.2, -3.5, -1.8, -1.1, -0.4):
            w.box("white", x - 0.02, x + 0.02, q - 0.025, q + 0.025, FLOOR, 5.66)


def _walls(w: _Wall) -> None:
    w.box("white", LEFT, RIGHT, FRONT, BACK, FOOT, EAVE)
    a, b, y0, y1 = LOW
    w.box("white", a, b, y0, y1, FOOT, 7.3)
    w.box("white", 6.4, 10.55, y1 - 0.1, 7.05, FOOT, 6.8)
    w.box("stone", a - 0.03, b + 0.03, y0 - 0.02, y1 + 0.03, FOOT, 4.87)
    w.box("stone", 6.37, 10.58, y1, 7.08, FOOT, 4.87)
    # the boarded ends of the low roof, beside the old house
    w.m.prism("white", [(a, 7.2), (LEFT, 7.2), (LEFT, 8.43), (a, 7.4)], "y", 0.37, 0.52)
    w.m.prism("white", [(RIGHT, 7.2), (b, 7.2), (b, 7.37), (RIGHT, 8.43)], "y", 0.37, 0.52)

    f = _Wall("front")
    f.boards(LEFT, RIGHT, FLOOR, 7.2)
    f.boards(LEFT, RIGHT, 7.95, EAVE - 0.08)
    for c in (-4.25, 0.08, 4.33):
        f.window(c, 0.47, 8.67, 10.0)
    for c in (-5.13, -3.54, 3.66, 5.28):
        f.window(c, 0.53, 5.87, 7.17)
    for c in (-1.17, 1.24):
        f.window(c, 0.31, 5.76, 7.05, 2)
    f.strip("green", -0.53, 0.68, FLOOR, 7.15, 0.07)
    f.strip("glass", -0.38, 0.53, 6.88, 7.05, 0.085, 0.2)
    f.strip("bar", -0.38, 0.53, FLOOR + 0.05, 6.8, 0.085, 0.2)
    for x in (-0.3, 0.12):
        for z0, z1 in ((4.9, 5.65), (5.8, 6.68)):
            f.strip("green", x, x + 0.33, z0, z1, 0.1, 0.1)
    w.put(f, 0, (0.0, FRONT))

    for s, x, low in ((-1, LEFT, -2.3), (1, RIGHT, -1.4)):
        f = _Wall("side")
        f.boards(*span(s * FRONT, s * BACK), 7.95, EAVE - 0.08)
        f.boards(*span(s * FRONT, s * LOW[2]), FLOOR, 7.2)
        f.window(s * -1.73, 0.48, 8.53, 9.98)
        f.window(s * low, 0.53, 5.87, 7.17)
        w.put(f, s * 90, (x, 0.0))

    f = _Wall("back")
    f.boards(-RIGHT, -LEFT, 8.3, EAVE - 0.08)
    for c in (2.76, -0.08, -2.86):
        f.window(-c, 0.5, 8.62, 9.93)
    w.put(f, 180, (0.0, BACK))

    f = _Wall("low back")
    f.boards(-6.4, -a, 4.87, 7.24)
    f.window(8.43, 0.53, 6.0, 7.1)
    w.put(f, 180, (0.0, y1))
    f = _Wall("low front")
    for p, q in ((a, LEFT), (RIGHT, b)):
        f.boards(p, q, 4.87, 7.24)
    for c in (-8.05, 8.35):
        f.window(c, 0.5, 5.87, 7.12)
    w.put(f, 0, (0.0, y0))
    f = _Wall("low south side")
    f.boards(-y1, -y0, 4.87, 7.24)
    f.window(-2.1, 0.48, 5.73, 7.0)
    w.put(f, -90, (a, 0.0))
    f = _Wall("low north side")
    f.boards(y0, y1, 4.87, 7.24)
    w.put(f, 90, (b, 0.0))
    f = _Wall("wing north side")
    f.boards(y1, 7.05, 4.87, 6.75)
    w.put(f, 90, (10.55, 0.0))
    f = _Wall("wing")
    f.boards(-10.55, -6.4, 4.87, 6.75)
    w.put(f, 180, (0.0, 7.05))
    f = _Wall("wing south side")
    f.boards(-7.05, -y1, 4.87, 6.75)
    w.put(f, -90, (6.4, 0.0))
    for x, y in ((LEFT, FRONT), (RIGHT, FRONT), (LEFT, BACK), (RIGHT, BACK)):
        w.box("white", *span(x + (0.05 if x < 0 else -0.05), x + (-0.05 if x < 0 else 0.05)), *span(y + 0.05, y - 0.05), FLOOR, EAVE - 0.05)  # noqa: E501  # fmt: skip


def build() -> Model:
    w = _Wall("kemp_house_kerikeri")
    _walls(w)
    _roofs(w)
    _chimneys(w)
    _verandah(w)
    return w.m.placed(TURN, CENTRE, DATUM)
