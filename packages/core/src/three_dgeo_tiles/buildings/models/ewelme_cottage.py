# SPDX-License-Identifier: AGPL-3.0-or-later
"""Ewelme Cottage in Parnell, Auckland (1863 to 1864, enlarged until 1883).

Sizes: the roofs come from LiDAR of Auckland, and the walls, the openings and the verandah from
photographs of 1977 and 2024 whose cameras were worked out from it. In this file, heights count
from 52 m, just below the ground at the east end. The plan's x axis runs to the right as seen
from Ayr Street, and y goes through the house to the garden (ADR 0156)."""

from __future__ import annotations

import math
from collections.abc import Callable
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, moved, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#d3cab6", 0.75),
    "trim": ("#e2d9cc", 0.6),
    "roof": ("#b04a48", 0.5),
    "cap": ("#c25f5a", 0.5),
    "lead": ("#8d9194", 0.5),
    "brick": ("#8f7458", 0.85),
    "pot": ("#4a5258", 0.5),
    "glass": ("#2c3236", 0.2),
    "dark": ("#3a3530", 0.8),
    "floor": ("#5a6357", 0.7),
    "stone": ("#77725f", 0.85),
}

DATUM = 52.0
TURN = -40.73
CENTRE = (0.0, 0.0)
FOOT = -0.3  # the bottom of the model

RIDGE, RIDGE_Y, GABLES = 7.13, 3.98, (-2.1, 10.28)  # the main roof
SOUTH, NORTH = (0.824, 3.23), (0.768, 3.57)  # its two slopes, and how far each runs
WING_X, WING_TIP, EAVE = 0.288, -3.15, 4.2  # the wing towards the street
WING: Section = [(-1.99, 3.9), (-1.99, -3.78), (-0.92, -4.85), (1.18, -4.85), (2.42, -3.72), (2.42, 3.9)]  # noqa: E501  # fmt: skip
LOW, LOW_Y, LOW_PITCH, LOW_HALF = 4.909, 1.008, 0.559, 2.05  # the low wing at the west
LOW_ENDS = (-8.38, -3.68)

STREET, GARDEN, EAST, WEST = -1.2, 9.24, 11.85, -4.45  # the walls under the low roofs
FLOOR = 1.19  # of the verandah
INNER = 7.45  # the wall behind the verandah
POSTS = (9.81, 7.12, 4.89, 3.23, 1.05, -0.03, -1.41)  # the middles of the pairs of posts
BAY: Section = [(-1.75, GARDEN), (-2.23, 9.72), (-3.37, 9.72), (-3.85, GARDEN)]


def _street(y: float) -> float:
    return 4.0262 + 0.381 * y


def _garden(y: float) -> float:
    return 6.968 - 0.348 * y


def _east(x: float) -> float:
    return 7.474 - 0.319 * x


def _west(x: float) -> float:
    return 4.899 + 0.302 * x


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def boards(self, a: float, b: float, z0: float, z1: float, wide: Callable[[float], tuple[float, float]] | None = None) -> None:  # noqa: E501  # fmt: skip
        """Weatherboards, each leaning out a little at its foot. ``wide`` gives their ends at a
        height, for a gable."""
        n = max(1, round((z1 - z0) / 0.19))
        h = (z1 - z0) / n
        for z in (z0 + k * h for k in range(n)):
            p, q = wide(z + h) if wide else (a, b)
            p, q = max(a, p), min(b, q)
            if q - p > 0.1:
                self.m.prism("wall", [(0.02, z), (0.02, z + h), (0.0, z + h), (-0.025, z)], "x", p, q)  # noqa: E501  # fmt: skip

    def panes(self, at: float, half: float, z0: float, z1: float, cols: int, rows: int, out: float = 0.05) -> None:  # noqa: E501  # fmt: skip
        """A pane of glass and its bars."""
        self.strip("glass", at - half, at + half, z0, z1, out)
        for k in range(1, cols):
            u = at - half + 2 * half * k / cols
            self.strip("trim", u - 0.013, u + 0.013, z0, z1, out + 0.015)
        for k in range(1, rows):
            z = z0 + (z1 - z0) * k / rows
            self.strip("trim", at - half, at + half, z - 0.013, z + 0.013, out + 0.015)

    def casing(self, at: float, half: float, z0: float, z1: float, side: float = 0.13) -> None:
        """The boards round an opening, and its sill."""
        self.strip("trim", at - half - side, at + half + side, z0 - 0.1, z1 + side, 0.04)
        self.box("trim", at - half - side - 0.03, at + half + side + 0.03, -0.11, 0.02, z0 - 0.17, z0 - 0.09)  # noqa: E501  # fmt: skip
        self.box("trim", at - half - side - 0.02, at + half + side + 0.02, -0.08, 0.02, z1 + side - 0.03, z1 + side + 0.02)  # noqa: E501  # fmt: skip

    def sashes(self, at: float, half: float, z0: float, rail: float, z1: float, cols: int, rows: int) -> None:  # noqa: E501  # fmt: skip
        self.panes(at, half, z0, rail - 0.03, cols, rows)
        self.panes(at, half, rail + 0.03, z1, cols, rows, 0.07)

    def leaves(self, at: float, half: float, z0: float, z1: float, rows: int, cols: int = 2) -> None:  # noqa: E501  # fmt: skip
        """A pair of casements or glazed doors that meet at ``at``."""
        for s in (-1, 1):
            self.panes(at + s * half / 2 + s * 0.02, half / 2 - 0.05, z0, z1, cols, rows)

    def lattice(self, a: float, b: float, z0: float, z1: float, step: float = 0.21) -> None:
        """Crossed laths over a dark ground."""
        self.strip("dark", a, b, z0, z1, 0.01)
        high = z1 - z0
        for k in range(1, math.ceil((b - a + high) / step)):
            u = a - high + k * step
            p, q = max(a, u), min(b, u + high)
            if q - p > 0.03:
                lo, hi = z0 + p - u, z0 + q - u
                self.bar("trim", (p, lo), (q, hi), 0.028, 0.03)
                self.bar("trim", (a + b - p, lo), (a + b - q, hi), 0.028, 0.04)

    def face(self, a: tuple[float, float], b: tuple[float, float]) -> tuple[_Wall, Callable[[], None]]:  # noqa: E501  # fmt: skip
        """A new wall from ``a`` to ``b`` on the plan, with its outside to the right, and the
        call that puts it in its place."""
        part = _Wall("wall")
        turn = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        return part, lambda: self.put(part, turn, a)

    def plain(self, a: tuple[float, float], b: tuple[float, float], z0: float, z1: float) -> None:
        part, done = self.face(a, b)
        part.boards(0.0, math.dist(a, b), z0, z1)
        for u in (0.05, math.dist(a, b) - 0.05):
            part.strip("trim", u - 0.05, u + 0.05, z0, z1, 0.035)
        done()


def _gable(w: _Wall, y: float, top: float, slopes: tuple[tuple[float, float], tuple[float, float]], ends: tuple[float, float]) -> None:  # noqa: E501  # fmt: skip
    """A roof whose ridge runs along x, with white boards along both gables."""
    w.m.rod("cap", (ends[0], y, top), (ends[1], y, top), 0.05, 0.05, 6)
    for s, (pitch, run) in zip((-1, 1), slopes, strict=True):
        low = top - pitch * run
        w.m.prism("roof", [(y, top), (y + s * run, low), (y + s * run, low - 0.06), (y, top - 0.06)], "x", *ends)  # noqa: E501  # fmt: skip
        for x0, x1 in ((ends[0] - 0.03, ends[0] + 0.03), (ends[1] - 0.03, ends[1] + 0.03)):
            foot, deep = y + s * (run + 0.02), 0.21
            w.m.prism("trim", [(y, top + 0.01), (foot, low), (foot - s * 0.03, low - deep), (y, top - deep)], "x", x0, x1)  # noqa: E501  # fmt: skip


def _low_roofs(w: _Wall) -> None:
    """The flatter roofs round the house, over the verandah and the rooms beside it. Each corner
    lies where the planes of two of them meet."""
    c = {"a": (2.2, -1.42), "b": (12.0, -1.42), "c": (12.0, -0.998), "d": (9.734, 0.9), "e": (2.2, 0.9)}  # noqa: E501  # fmt: skip
    c |= {"g": (12.0, 9.42), "h": (11.862, 9.42), "i": (9.55, 7.3), "j": (-4.0, 9.42), "k": (-1.621, 7.3)}  # noqa: E501  # fmt: skip
    c |= {"l": (-4.85, 9.42), "m": (-4.85, 2.6), "n": (-1.621, 2.6)}
    high: dict[str, Point] = {}
    for k, (x, y) in c.items():
        z = _street(y) if k in "abcde" else _east(x) if k == "g" else _garden(y) if k in "hijk" else _west(x)  # noqa: E501  # fmt: skip
        high[k] = (x, y, z)
    w.mesh("roof", (high, "a b c,a c d,a d e,c g h,c h i,c i d,h j k,h k i,j l m,j m n,j n k"), 3.37)  # noqa: E501  # fmt: skip

    shed = {"a": (-5.15, -2.64), "b": (-1.85, -2.64), "c": (-1.85, 0.655), "d": (-3.72, -1.02), "e": (-5.15, -1.02)}  # noqa: E501  # fmt: skip
    points: dict[str, Point] = {k: (x, y, 4.118 + 0.34 * y) for k, (x, y) in shed.items()}
    points |= {"f": (-1.85, 2.7, _west(-1.85)), "g": (-3.72, 2.7, _west(-3.72))}
    w.mesh("roof", (points, "a b c,a c d,a d e,d c f,d f g"), 3.1)
    w.box("trim", -5.18, -5.12, -2.66, -1.0, 3.09, 3.22)
    w.m.prism("trim", [(-2.66, 3.06), (-2.66, 3.23), (-0.95, 3.81), (-0.95, 3.64)], "x", -5.19, -5.13)  # noqa: E501  # fmt: skip

    side = {"a": (2.2, -2.89), "b": (3.1, -2.89), "c": (3.1, -1.07), "d": (2.2, 0.289)}
    w.mesh("roof", ({k: (x, y, 5.4056 - 0.577 * x) for k, (x, y) in side.items()}, "a b c,a c d"), 3.4)  # noqa: E501  # fmt: skip
    w.m.prism("trim", [(2.2, 4.13), (3.12, 3.6), (3.12, 3.42), (2.2, 3.95)], "y", -2.93, -2.87)

    gutters: list[list[Point]] = [
        [(3.13, -2.89, 3.58), (3.13, -1.45, 3.52), (12.03, -1.45, 3.52), (12.03, 9.45, 3.6)],
        [(12.03, 9.45, 3.6), (-4.0, 9.45, 3.65), (-4.88, 9.45, 3.42), (-4.88, 3.1, 3.42)],
        [(-5.15, -2.67, 3.2), (-2.0, -2.67, 3.2)],
        [(-8.35, -1.07, 3.72), (-5.2, -1.07, 3.72)],
    ]
    fascias = (
        (3.05, 12.01, -1.44, -1.4, 3.49), (11.98, 12.02, -1.44, 9.44, 3.63),
        (-4.0, 12.01, 9.4, 9.44, 3.7), (-4.87, -3.9, 9.4, 9.44, 3.43),
        (-4.87, -4.83, 3.0, 9.44, 3.43), (3.08, 3.12, -2.89, -1.4, 3.6),
        (-5.15, -1.9, -2.66, -2.62, 3.21),
    )  # fmt: skip
    for x0, x1, y0, y1, z in fascias:
        w.box("trim", x0, x1, y0, y1, 3.08 if z < 3.3 else 3.34, z)
    soffits = (
        (-4.84, 11.98, 7.2, 9.41),
        (10.0, 11.98, -1.4, 7.3),
        (2.2, 10.1, -1.4, 0.0),
        (-4.84, -2.9, 2.7, 7.3),
    )
    for x0, x1, y0, y1 in soffits:
        w.box("trim", x0, x1, y0, y1, 3.335, 3.38)
    w.box("trim", 2.2, 3.1, -2.88, -1.3, 3.37, 3.42)
    for line in gutters:
        for p, q in pairwise(line):
            w.m.rod("trim", p, q, 0.055, 0.055, 6)


def _wing(w: _Wall) -> None:
    """The wing towards the street. It ends in three sides of an octagon."""
    names = "abcdef"
    points: dict[str, Point] = {k: (x, y, EAVE) for k, (x, y) in zip(names, WING, strict=True)}
    points |= {"p": (WING_X, WING_TIP, 7.14), "q": (WING_X, 3.9, 7.14)}
    w.mesh("roof", (points, "a b p,a p q,b c p,c d p,d e p,e f q,e q p"), EAVE - 0.06)
    for p, q in (("p", "q"), *((k, "p") for k in "bcde")):
        w.m.rod("cap", points[p], points[q], 0.05, 0.05, 6)
    walls = moved(WING, -0.12, closed=False)
    w.upright("wall", walls, FOOT, EAVE - 0.03)
    w.along("trim", WING, 0.07, EAVE - 0.11, EAVE - 0.01, closed=False, deep=0.12)
    w.plain(walls[0], walls[1], 1.2, EAVE - 0.05)
    w.plain(walls[4], walls[5], 0.9, EAVE - 0.05)
    for k, windows in ((1, 1), (2, 2), (3, 1)):
        a, b = walls[k], walls[k + 1]
        part, done = w.face(a, b)
        long = math.dist(a, b)
        part.boards(0.0, long, 0.8, 2.1)
        part.strip("trim", 0.0, long, 2.14, EAVE - 0.05, 0.03)
        for u in (0.04, long - 0.04):
            part.strip("trim", u - 0.04, u + 0.04, 0.8, EAVE - 0.05, 0.05)
        part.box("trim", -0.04, long + 0.04, -0.12, 0.02, 2.1, 2.19)
        for n in range(windows):
            at = long * (2 * n + 1) / (2 * windows)
            part.strip("trim", at - 0.52, at + 0.52, 2.19, 4.06, 0.035)
            part.strip("wall", at - 0.43, at + 0.43, 2.3, 3.98, 0.04)
            part.sashes(at, 0.385, 2.37, 3.12, 3.93, 2, 1)
        done()

    # The wide dormer on the west slope. Its roof runs up to the ridge.
    x, y0, y1, z0, z1 = -1.22, -0.78, 0.62, 5.2, 6.76
    w.m.prism("wall", [(x + 0.02, z0), (x + 0.02, z1), (0.2, 7.08), (0.2, 6.9)], "y", y0 + 0.03, y1 - 0.03)  # noqa: E501  # fmt: skip
    w.m.prism("roof", [(x - 0.07, z1), (x - 0.07, z1 + 0.06), (0.28, 7.18), (0.28, 7.12)], "y", y0 - 0.05, y1 + 0.05)  # noqa: E501  # fmt: skip
    part, done = w.face((x, y1), (x, y0))
    part.strip("trim", 0.0, y1 - y0, z0, z1, 0.03)
    part.box("trim", -0.05, y1 - y0 + 0.05, -0.1, 0.02, z0 - 0.02, z0 + 0.07)
    for s in (-1, 1):
        at = (y1 - y0) / 2 + s * 0.335
        part.panes(at, 0.25, 5.38, 6.16, 2, 3)
        part.panes(at, 0.25, 6.3, 6.6, 2, 1)
    done()


def _stacks(w: _Wall) -> None:
    """The four brick chimneys and their pots."""

    def stack(x: float, y: float, half: tuple[float, float], z0: float, top: float, cap: float) -> None:  # noqa: E501  # fmt: skip
        a, b = half
        w.box("brick", x - a, x + a, y - b, y + b, z0, top)
        for d, lo, hi in ((0.045, cap, top - 0.22), (0.085, cap + 0.08, top - 0.3)):
            w.box("brick", x - a - d, x + a + d, y - b - d, y + b + d, lo, hi)

    def pot(x: float, y: float, z: float, top: float) -> None:
        w.m.rod("pot", (x, y, z - 0.05), (x, y, top - 0.3), 0.13, 0.09, 8)
        w.m.rod("pot", (x, y, top - 0.32), (x, y, top - 0.05), 0.14, 0.14, 8)
        w.m.rod("pot", (x, y, top - 0.05), (x, y, top), 0.18, 0.18, 8)

    stack(5.76, 4.75, (0.3, 0.3), 5.5, 8.08, 7.45)
    pot(5.76, 4.75, 8.08, 9.1)
    stack(10.35, 3.09, (0.27, 0.27), 3.5, 8.1, 7.5)
    pot(10.35, 3.09, 8.1, 8.88)
    stack(-2.19, -1.62, (0.29, 0.26), 3.2, 7.5, 6.93)
    pot(-2.19, -1.62, 7.5, 8.33)
    w.box("roof", -2.56, -1.85, -1.96, -1.28, 3.3, 3.92)
    stack(-8.66, 1.0, (0.28, 0.32), FOOT, 5.85, 5.2)
    w.box("brick", -8.94, -8.15, 0.68, 1.32, FOOT, 4.35)
    w.m.prism("brick", [(0.33 * math.cos(math.pi * k / 6), 5.84 + 0.24 * math.sin(math.pi * k / 6)) for k in range(7)], "x", -8.9, -8.42)  # noqa: E501  # fmt: skip
    # That arch is over y = 0, so move it to the chimney.
    arch = w.m.solids[-1].vertices
    arch[:, 1] += 1.0


def _verandah(w: _Wall) -> None:
    """The verandah on the garden side, with its pairs of posts."""
    w.box("floor", BAY[0][0], 10.05, INNER - 0.1, GARDEN + 0.06, FLOOR - 0.07, FLOOR)
    w.box("trim", BAY[0][0], 10.05, GARDEN - 0.1, GARDEN, 3.28, 3.39)
    for at in POSTS:
        for s in (-1, 1):
            x = at + s * 0.138
            w.box("trim", x - 0.04, x + 0.04, GARDEN - 0.09, GARDEN - 0.01, FLOOR, 3.3)
        w.box("trim", at - 0.14, at + 0.14, GARDEN - 0.08, GARDEN - 0.02, 3.05, 3.11)
    stops = [(POSTS[6], POSTS[6]), (POSTS[5], POSTS[0])]  # the way out lies between them
    for a, b in stops:
        a, b = a - 0.14, b + 0.14
        w.box("trim", a, b, GARDEN - 0.085, GARDEN - 0.015, 1.91, 1.98)
        w.box("trim", a, b, GARDEN - 0.075, GARDEN - 0.025, 1.22, 1.27)
        n = round((b - a) / 0.135)
        for k in range(1, n):
            x = a + (b - a) * k / n
            w.box("trim", x - 0.013, x + 0.013, GARDEN - 0.063, GARDEN - 0.037, 1.26, 1.92)
    for k, z in enumerate((0.96, 0.8, 0.64)):
        w.box("stone", -1.2, -0.25, GARDEN, GARDEN + 0.35 * (k + 1), FOOT, z)

    back, done = w.face((10.05, INNER), (BAY[0][0], INNER))
    along = (10.05).__sub__  # the wall runs towards -x
    back.boards(0.0, along(BAY[0][0]), FLOOR, 3.4)
    for x in (8.1, 4.06, 0.47):
        back.strip("trim", along(x) - 0.68, along(x) + 0.68, FLOOR, 3.42, 0.04)
        back.leaves(along(x), 0.56, 1.99, 3.33, 3)
        for s in (-1, 1):
            back.strip("wall", *span(along(x) + s * 0.09, along(x) + s * 0.5), 1.34, 1.84, 0.05)
    done()


def _garden_bay(w: _Wall) -> None:
    """The bay window at the west end of the garden side, under its own lead roof."""
    for a, b in pairwise(BAY):
        part, done = w.face(a, b)
        long = math.dist(a, b)
        part.boards(0.0, long, 0.3, 1.44)
        part.strip("trim", 0.0, long, 1.48, 3.34, 0.03)
        half = 0.37 if long > 1 else 0.19
        part.strip("trim", long / 2 - half - 0.08, long / 2 + half + 0.08, 1.6, 3.15, 0.045)
        part.sashes(long / 2, half, 1.74, 2.41, 3.08, 2 if long > 1 else 1, 1)
        for u in (0.03, long - 0.03):
            part.strip("trim", u - 0.03, u + 0.03, 0.3, 3.2, 0.05)
        done()
    w.upright("wall", BAY, FOOT, 3.3)
    w.upright("lead", BAY, 3.3, 3.42)
    w.along("trim", BAY, 0.12, 1.43, 1.52, closed=False)
    w.along("trim", BAY, 0.09, 3.18, 3.27, closed=False)
    w.along("trim", BAY, 0.15, 3.27, 3.36, closed=False)
    w.along("lead", BAY, 0.27, 3.36, 3.44, closed=False)


def _garden_dormer(w: _Wall) -> None:
    x, y, half, foot, low, top = 3.93, 5.92, 0.62, 5.57, 6.6, 7.03
    w.m.prism("wall", [(x - half, foot - 0.4), (x + half, foot - 0.4), (x + half, low), (x, top - 0.06), (x - half, low)], "y", 4.3, y)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        edge = (x + s * 0.75, top - 0.75 * 0.62)
        w.m.prism("roof", [(x, top), edge, (edge[0], edge[1] - 0.05), (x, top - 0.05)], "y", 4.1, y + 0.1)  # noqa: E501  # fmt: skip
        w.m.prism("trim", [(x, top + 0.01), (edge[0], edge[1] + 0.01), (edge[0], edge[1] - 0.1), (x, top - 0.11)], "y", y + 0.07, y + 0.13)  # noqa: E501  # fmt: skip
    part, done = w.face((x + half, y), (x - half, y))
    part.strip("trim", 0.0, 2 * half, foot, low, 0.02)
    part.box("trim", -0.05, 2 * half + 0.05, -0.08, 0.02, foot - 0.02, foot + 0.05)
    part.leaves(half, 0.46, 5.73, 6.46, 3)
    done()


def _street_front(w: _Wall) -> None:
    """The way in from Ayr Street, between two windows with panels under them."""
    a, b = 2.96, EAST
    part, done = w.face((a, STREET), (b, STREET))
    part.boards(0.0, 5.83 - a, 0.95, 3.45)
    part.boards(9.0 - a, b - a, 1.2, 3.45)
    part.strip("trim", b - a - 0.1, b - a, 1.2, 3.45, 0.035)
    part.strip("trim", 5.83 - a, 9.0 - a, 1.2, 3.52, 0.03)
    part.strip("dark", 6.57 - a, 7.57 - a, 1.24, 3.42, 0.035)
    part.panes(6.24 - a, 0.165, 2.12, 3.37, 1, 3, 0.045)
    part.panes(8.305 - a, 0.605, 2.1, 3.38, 3, 3, 0.045)
    for u0, u1 in ((5.85, 6.5), (7.59, 8.99)):
        part.box("trim", u0 - a, u1 - a, -0.09, 0.02, 1.98, 2.07)
        part.strip("wall", u0 - a + 0.14, u1 - a - 0.14, 1.45, 1.85, 0.045)
    for u in (5.88, 6.52, 7.62, 8.96):
        part.strip("trim", u - a - 0.05, u - a + 0.05, 1.2, 3.5, 0.06)
    for s, u in ((1, 6.57), (-1, 7.57)):
        part.flat("trim", [(0.0, 3.1), (0.28, 3.42), (0.0, 3.42)] if s > 0 else [(0.0, 3.1), (0.0, 3.42), (-0.28, 3.42)], u - a, 0.05)  # noqa: E501  # fmt: skip
    part.lattice(7.67 - a, b - a, 0.85, 1.18, 0.16)
    part.box("floor", 5.83 - a, 9.0 - a, -0.07, 0.02, 1.16, 1.23)
    done()
    w.box("stone", 6.12, 7.75, STREET - 0.48, STREET, FOOT, 1.13)
    w.box("stone", 5.75, 7.5, STREET - 0.95, STREET - 0.4, FOOT, 0.97)


def build() -> Model:
    w = _Wall("ewelme_cottage")
    # The bodies of the house, behind the boards
    w.box("wall", GABLES[0] + 0.15, 10.13, 0.9, INNER, FOOT, 4.2)
    feet = (RIDGE_Y - SOUTH[1], 4.4), (RIDGE_Y + NORTH[1], 4.32)
    under = [*feet, (RIDGE_Y, RIDGE - 0.07)]
    w.m.prism("wall", under, "x", GABLES[0] + 0.125, 10.155)
    w.box("wall", 2.0, EAST, STREET, 1.0, FOOT, 3.4)
    w.box("wall", 10.05, EAST, 0.9, GARDEN, FOOT, 3.4)
    w.box("wall", -1.8, 10.1, INNER - 0.2, GARDEN, FOOT, FLOOR - 0.07)
    w.box("wall", WEST, BAY[0][0], 4.4, GARDEN, FOOT, 3.4)
    w.box("dark", -3.3, GABLES[0] + 0.2, -0.7, 4.4, FOOT, 3.4)
    w.box("wall", 2.2, 2.96, -2.78, STREET + 0.1, FOOT, 3.5)
    w.box("dark", -5.05, -1.9, -2.47, -0.7, FOOT, 3.12)

    _gable(w, RIDGE_Y, RIDGE, (SOUTH, NORTH), GABLES)
    _wing(w)
    _low_roofs(w)
    _stacks(w)
    _verandah(w)
    _garden_bay(w)
    _garden_dormer(w)
    _street_front(w)

    # The low wing at the west, with the kitchen chimney
    x0, x1, y0, y1 = -8.23, -3.75, -0.76, 2.78
    w.box("wall", x0, x1, y0, y1, FOOT, 3.75)
    w.m.prism("wall", [(y0, 3.7), (y1, 3.7), (LOW_Y, LOW - 0.07)], "x", x0 - 0.025, x1)
    _gable(w, LOW_Y, LOW, ((LOW_PITCH, LOW_HALF), (LOW_PITCH, LOW_HALF)), LOW_ENDS)
    w.plain((x0, y0), (-5.05, y0), 1.4, 3.72)
    w.plain((x1, y1), (x0, y1), 1.2, 3.72)
    window, done = w.face((x0, y0), (-5.05, y0))
    at = -6.06 - x0
    window.casing(at, 0.38, 2.32, 3.62)
    window.sashes(at, 0.35, 2.36, 2.96, 3.6, 3, 2)
    done()

    def rows(pitch: tuple[float, float], top: float) -> Callable[[float], tuple[float, float]]:
        return lambda z: (-(top - z) / pitch[1], (top - z) / pitch[0])

    end, done = w.face((x0, LOW_Y), (x0, LOW_Y - 1))  # u counts from under the ridge
    end.boards(LOW_Y - y1, LOW_Y - y0, 1.4, 3.72)
    end.boards(-3, 3, 3.72, LOW - 0.12, rows((LOW_PITCH, LOW_PITCH), LOW - 0.1))
    done()

    # The two gables of the main roof
    west, done = w.face((GABLES[0] + 0.15, RIDGE_Y), (GABLES[0] + 0.15, RIDGE_Y - 1))
    west.boards(-4, 4, 4.0, RIDGE - 0.15, rows((SOUTH[0], NORTH[0]), RIDGE - 0.1))
    west.casing(-0.02, 0.4, 5.36, 6.32)
    west.leaves(-0.02, 0.4, 5.39, 6.3, 3)
    done()
    east, done = w.face((10.13, RIDGE_Y), (10.13, RIDGE_Y + 1))
    east.boards(-4, 4, 4.0, RIDGE - 0.15, rows((NORTH[0], SOUTH[0]), RIDGE - 0.1))
    east.casing(0.57, 0.33, 4.97, 6.02)  # beside the chimney, as a photograph of 1904 shows it
    east.leaves(0.57, 0.33, 5.0, 6.0, 3)
    done()

    # The outer walls
    w.plain((EAST, STREET), (EAST, GARDEN), 0.1, 3.4)
    w.plain((10.05, GARDEN), (-1.75, GARDEN), 0.25, FLOOR - 0.07)
    room, done = w.face((EAST, GARDEN), (10.05, GARDEN))
    room.boards(0.0, EAST - 10.05, 0.1, 3.4)
    room.casing(EAST - 10.92, 0.5, 2.06, 3.22, 0.12)
    room.leaves(EAST - 10.92, 0.5, 2.07, 3.21, 3)
    for u in (0.05, EAST - 10.1):
        room.strip("trim", u - 0.05, u + 0.05, 0.1, 3.4, 0.035)
    done()
    w.plain((-3.85, GARDEN), (WEST, GARDEN), 0.7, 3.38)
    w.plain((WEST, GARDEN), (WEST, 4.4), 0.9, 3.38)
    w.plain((WEST, 4.4), (-3.3, 4.4), 1.0, 3.38)
    w.plain((2.28, -2.78), (2.96, -2.78), 0.95, 3.5)
    w.plain((2.96, -2.78), (2.96, STREET), 0.95, 3.5)

    shed, done = w.face((-5.05, -2.47), (-2.0, -2.47))
    shed.lattice(0.08, 2.97, 1.3, 3.1)
    for u in (0.05, 1.45, 2.97):
        shed.strip("trim", u - 0.05, u + 0.05, 1.3, 3.12, 0.05)
    done()
    shed, done = w.face((-5.05, -0.76), (-5.05, -2.47))
    shed.lattice(0.0, 1.76, 1.3, 3.1)
    shed.strip("trim", 1.72, 1.82, 1.3, 3.12, 0.05)
    done()
    return w.m.placed(TURN, CENTRE)
