# SPDX-License-Identifier: AGPL-3.0-or-later
"""The courthouse in Reefton, on the West Coast (the Colonial Architect's office, 1872).

Sizes: the roofs come from LiDAR of the West Coast, and the walls, the openings and the trim from
photographs of 2011 and 2020 whose cameras were worked out from it. In this file, heights count
from the ground at the front. The plan's x axis runs to the right as seen from Bridge Street
(south), and y goes into the building (ADR 0156)."""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#b3c8d6", 0.75),
    "trim": ("#7d3c42", 0.65),
    "flashing": ("#a85f5d", 0.6),
    "roof": ("#a0575d", 0.55),
    "white": ("#e6e9ea", 0.6),
    "door": ("#c6cac9", 0.65),
    "base": ("#aeb0ba", 0.85),
    "glass": ("#2b3134", 0.2),
}

DATUM = 196.81
TURN = -92.39
CENTRE = (-0.02, 0.0)
FOOT = -1.2  # the bottom of the model

HALL, WING = 2.95, 6.0  # half the width of the hall, and of the whole front
FRONT, WINGS, JOIN, BACK = -7.55, -7.06, 4.3, 10.5  # walls: hall, wings, rear block, back
PLINTH, FLOOR = 0.43, 0.65
RIDGE, SLOPE, CORNICE = 7.09, 0.548, 5.19
PORCH = (4.58, 5.84, -5.42)  # its two sides, and the wall at its back
TRIPLE = (-1.99, 2.47)  # the windows in the side walls


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def boards(self, a: float, b: float, z0: float, z1: float, gable: bool = False) -> None:
        """Weatherboards, each leaning out a little at its foot, and in the gable cut to its
        slope."""
        n = max(1, round((z1 - z0) / 0.222))
        step = (z1 - z0) / n
        for k in range(n):
            z = z0 + k * step
            wide = (RIDGE - 0.3 - z - step) / SLOPE if gable else math.inf
            u, v = max(a, -wide), min(b, wide)
            if v - u > 0.05:
                self.m.prism("wall", [(0.02, z), (0.02, z + step), (0.0, z + step), (-0.025, z)], "x", u, v)  # noqa: E501  # fmt: skip

    def surround(self, at: float, half: float, inner: float, z0: float, z1: float) -> None:
        """Flat boards at the sides and the top of an opening."""
        for s in (-1, 1):
            self.strip("trim", *span(at + s * inner, at + s * half), z0, z1, 0.06)
        self.strip("trim", at - half, at + half, z1 - half + inner, z1, 0.065)

    def round_window(self, at: float) -> None:
        """One of the three tall windows of the front."""
        out, inner, spring = 0.655, 0.5, 3.17
        self.flat("white", arched(inner + 0.02, 1.66, spring), at, 0.03)
        self.flat("glass", arched(0.435, 1.78, spring), at, 0.04)
        for s in (-1, 1):
            self.strip("trim", *span(at + s * inner, at + s * out), 1.66, spring, 0.06)
        rings = [[(at + r * math.cos(a), spring + r * math.sin(a)) for a in (math.pi * k / 10 for k in range(11))] for r in (out, inner)]  # noqa: E501  # fmt: skip
        for (p, q), (r, t) in zip(pairwise(rings[0]), pairwise(rings[1]), strict=True):
            self.m.prism("trim", [p, q, t, r], "y", -0.06, 0.02)
        self.strip("trim", at - 0.735, at + 0.735, 1.56, 1.66, 0.13)

    def triple(self, at: float) -> None:
        """A sash window in three lights, with broad boards between them."""
        half, z0, z1, rail = 0.97, 1.57, 3.31, 2.47
        self.strip("trim", at - half, at + half, z0, z1, 0.035)
        for a, b in ((-0.9, -0.77), (-0.44, 0.3), (0.63, 0.9)):
            self.strip("white", at + a, at + b, z0 + 0.02, z1 - 0.06, 0.045)
            for lo, hi in ((z0 + 0.13, rail - 0.03), (rail + 0.03, z1 - 0.1)):
                self.strip("glass", at + a + 0.05, at + b - 0.05, lo, hi, 0.055)
        self.strip("white", at - 0.085, at - 0.055, z0 + 0.1, z1 - 0.1, 0.065)
        self.strip("trim", at - 1.08, at + 1.08, z0 - 0.08, z0, 0.12)


def _hall(w: _Wall) -> None:
    w.box("base", -HALL - 0.01, HALL + 0.01, FRONT - 0.01, JOIN, FOOT, PLINTH)
    w.box("wall", -HALL, HALL, FRONT, JOIN, PLINTH, 5.1)
    top = RIDGE - 0.09
    w.m.prism("wall", [(-HALL, 5.0), (HALL, 5.0), (HALL, top - SLOPE * HALL), (0.0, top), (-HALL, top - SLOPE * HALL)], "y", FRONT, JOIN)  # noqa: E501  # fmt: skip
    half, ends = HALL + 0.38, (-7.92, 4.5)
    for s in (-1, 1):
        edge = (s * half, RIDGE - SLOPE * half)
        w.m.prism("roof", [(0.0, RIDGE), edge, (edge[0], edge[1] - 0.07), (0.0, RIDGE - 0.07)], "y", *ends)  # noqa: E501  # fmt: skip
        foot = CORNICE - 0.01
        for d0, d1, y in ((0.01, 0.17, -7.93), (0.16, 0.31, -7.82), (0.3, 0.47, -7.7)):
            high = [(edge[0], edge[1] - 0.01), (edge[0], foot)] if d0 < 0.05 else [(s * (RIDGE - d0 - foot) / SLOPE, foot)]  # noqa: E501  # fmt: skip
            w.m.prism("trim", [(0.0, RIDGE - d0), *high, (s * (RIDGE - d1 - foot) / SLOPE, foot), (0.0, RIDGE - d1)], "y", y, FRONT + 0.05)  # noqa: E501  # fmt: skip
        w.m.prism("trim", [(0.0, RIDGE - 0.06), (edge[0], edge[1] - 0.06), (edge[0], edge[1] - 0.2), (0.0, RIDGE - 0.2)], "y", ends[1] - 0.05, ends[1] + 0.01)  # noqa: E501  # fmt: skip
    w.m.rod("roof", (0.0, ends[0], RIDGE - 0.01), (0.0, ends[1], RIDGE - 0.01), 0.04, 0.04, 6)

    def path(y: float) -> Section:
        return [(-HALL, y), (-HALL, FRONT), (HALL, FRONT), (HALL, y)]

    w.along("trim", path(JOIN), 0.38, 5.05, CORNICE, False)
    w.along("trim", path(-7.1), 0.28, 4.98, 5.06, False)
    w.along("trim", path(-7.3), 0.15, 4.89, 4.99, False)
    w.along("trim", path(-7.37), 0.06, 4.8, 4.9, False)
    f = _Wall("front")
    f.boards(-HALL, HALL, PLINTH, 4.85)
    f.boards(-HALL, HALL, CORNICE, 6.74, True)
    for x in (-1.71, 0.0, 1.72):
        f.round_window(x)
    f.strip("trim", -2.28, 2.28, 4.23, 4.76, 0.05)
    f.strip("white", -2.23, 2.23, 4.28, 4.71, 0.06)
    for s in (-1, 1):
        w.box("trim", *span(s * (HALL - 0.15), s * (HALL + 0.05)), FRONT - 0.05, FRONT + 0.15, PLINTH, 4.82)  # noqa: E501  # fmt: skip
    disc = [(math.cos(math.pi * k / 10), math.sin(math.pi * k / 10)) for k in range(20)]
    for mat, r, out in (("trim", 0.38, 0.06), ("glass", 0.31, 0.07)):
        f.flat(mat, [(r * x, 5.95 + r * z) for x, z in disc], 0.0, out)
    for k in range(-3, 4):
        long = math.sqrt(0.3**2 - (0.08 * k) ** 2)
        f.strip("white", -long, long, 5.925 + 0.08 * k, 5.975 + 0.08 * k, 0.085)
    w.put(f, 0, (0, FRONT))
    b = _Wall("back")
    b.boards(-HALL, HALL, 4.6, 6.74, True)
    w.put(b, 180, (0, JOIN))
    for s in (-1, 1):
        side = _Wall("hall side")
        side.boards(*span(s * (FRONT + 0.15), s * WINGS), PLINTH, 3.7)
        side.boards(*span(s * (FRONT + 0.15), s * JOIN), 3.7, 5.05)
        side.box("trim", *span(s * -6.3, s * -6.18), -0.14, 0.02, 3.6, 5.1)
        if s > 0:  # the other side's high window, if there is one, isn't seen in the photographs
            side.strip("trim", -2.84, -1.66, 4.2, 5.05, 0.05)
            side.strip("white", -2.7, -1.81, 4.27, 5.05, 0.06)
            for k in range(4):
                side.strip("glass", -2.66 + 0.21 * k, -2.49 + 0.21 * k, 4.32, 5.01, 0.07)
        w.put(side, s * 90, (s * HALL, 0))


def _wing(w: _Wall, s: int) -> None:
    """A lean-to beside the hall, with a corner porch. Its roof falls towards the hall."""
    x0, x1, deep = PORCH

    def block(a: float, b: float, y0: float, y1: float, z0: float) -> None:
        tops = [(s * x, min(3.9, 3.55 + 0.214 * (x - HALL))) for x in (b, a)]
        w.m.prism("wall", [(s * a, z0), (s * b, z0), *tops], "y", y0, y1)

    foot = PLINTH if s > 0 else -0.45  # at the side: on the left, the boards reach the ground
    w.box("base", *span(s * HALL, s * (WING + 0.01)), WINGS - 0.01, WINGS + 0.1, FOOT, PLINTH)
    w.box(
        "base",
        *span(s * HALL, s * (WING + 0.01)),
        WINGS + 0.05,
        BACK if s > 0 else JOIN,
        FOOT,
        foot,
    )
    w.box("base", *span(s * (x0 - 0.1), s * (x1 + 0.1)), WINGS, deep + 0.1, -0.5, FLOOR)
    block(HALL - 0.05, WING, deep, JOIN, foot - 0.05)
    block(HALL - 0.05, x0, WINGS, deep + 0.05, foot - 0.05)
    block(x1, WING, WINGS, deep + 0.05, foot - 0.05)
    block(x0 - 0.05, x1 + 0.05, WINGS, deep + 0.05, 3.03)
    w.m.prism("roof", [(s * 2.9, 3.64), (s * 5.95, 4.295), (s * 5.95, 4.1), (s * 2.9, 3.5)], "y", -7.0, 4.6)  # noqa: E501  # fmt: skip
    path: Section = [(HALL - 0.02, WINGS), (WING, WINGS), (WING, 4.55)]
    if s < 0:
        path = [(-x, y) for x, y in reversed(path)]
    w.along("flashing", path, -0.02, 3.93, 4.33, False, 0.1)
    w.along("flashing", path, 0.24, 3.91, 3.95, False)
    w.along("trim", path, 0.21, 3.85, 3.915, False)
    w.along("trim", path, 0.12, 3.78, 3.86, False)
    w.along("trim", path, 0.06, 3.7, 3.79, False)

    f = _Wall("wing front")
    f.boards(*span(s * HALL, s * 4.47), PLINTH, 3.72)
    f.boards(*span(s * 4.6, s * 5.78), 3.14, 3.72)
    f.box("trim", *span(s * 4.46, s * 4.62), -0.05, 0.16, FLOOR, 3.72)
    f.box("trim", *span(s * 4.6, s * 5.78), -0.05, 0.1, 3.01, 3.14)
    f.box("trim", *span(s * 5.76, s * (WING + 0.05)), -0.05, 0.22, foot, 3.72)
    at = s * 3.77
    f.strip("white", at - 0.3, at + 0.3, 1.65, 3.01, 0.04)
    f.strip("glass", at - 0.225, at + 0.225, 1.75, 2.96, 0.05)
    f.surround(at, 0.44, 0.29, 1.65, 3.15)
    f.strip("trim", at - 0.52, at + 0.52, 1.54, 1.65, 0.12)
    f.box("trim", *span(s * 3.01, s * 3.18), -0.2, 0.02, 3.34, 3.58)
    f.box("trim", *span(s * 3.05, s * 3.13), -0.12, -0.02, 0.15, 3.4)
    w.put(f, 0, (0, WINGS))

    p = _Wall("porch back")
    at = s * 5.24
    p.strip("white", at - 0.42, at + 0.42, 1.63, 3.02, 0.04)
    p.strip("glass", at - 0.34, at + 0.34, 1.73, 2.96, 0.05)
    p.strip("trim", at - 0.6, at + 0.6, 1.55, 1.64, 0.1)
    for e in (-1, 1):
        p.strip("trim", *span(at + e * 0.42, at + e * 0.58), 1.6, 3.02, 0.05)
    w.put(p, 0, (0, deep))
    d = _Wall("porch door")
    a, b = span(s * -6.6, s * -5.88)
    d.strip("trim", a - 0.13, b + 0.13, FLOOR, 2.95, 0.04)
    d.strip("door", a, b, FLOOR + 0.02, 2.79, 0.055)
    for u in (a + 0.2, b - 0.2):
        for z0, z1 in ((0.9, 1.37), (1.56, 2.69)):
            d.strip("white", u - 0.13, u + 0.13, z0, z1, 0.065)
            d.strip("door", u - 0.1, u + 0.1, z0 + 0.03, z1 - 0.03, 0.075)
    w.put(d, s * 90, (s * x0, 0))

    side = _Wall("side")
    side.boards(*span(s * WINGS, s * BACK), foot, 3.72)
    for y in TRIPLE:
        side.triple(s * y)
    if s > 0:  # the far end of the other side is behind a tree in the photographs
        side.triple(8.3)
        side.strip("trim", 5.13, 5.97, FLOOR, 3.37, 0.05)
        side.strip("white", 5.24, 5.86, 2.84, 3.28, 0.06)
        side.strip("glass", 5.3, 5.8, 2.9, 3.22, 0.07)
        side.strip("door", 5.24, 5.86, FLOOR, 2.74, 0.06)
        side.box("base", 5.0, 6.1, -0.5, 0.0, FOOT, FLOOR)
    w.put(side, s * 90, (s * WING, 0))

    for a, b in ((4.53, 4.74), (5.82, 6.03)):
        w.m.prism("base", [(WINGS, FOOT), (WINGS, FLOOR), (-7.15, FLOOR), (-7.9, 0.28), (-7.9, FOOT)], "x", *span(s * a, s * b))  # noqa: E501  # fmt: skip
    for k in range(1, 4):
        w.box("base", *span(s * 4.7, s * 5.85), -7.06 - 0.27 * (4 - k), WINGS, FOOT, 0.16 * k)


def _rear(w: _Wall) -> None:
    """The offices behind, under a hipped roof."""
    w.box("base", -WING + 0.01, WING - 0.01, JOIN - 0.1, BACK - 0.01, FOOT, -0.4)
    w.box("wall", -WING, WING, JOIN, BACK, -0.45, 4.15)
    b = _Wall("rear")
    b.boards(-WING, WING, -0.45, 4.0)
    w.put(b, 180, (0, BACK))
    x, y0, y1, low, high, mid = 6.35, 4.29, 10.95, 4.23, 5.4, 7.505
    plan = [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    v: list[Point] = [(*p, z) for z in (low - 0.1, low) for p in plan]
    v += [(-3.0, mid, high), (3.0, mid, high)]
    walls = [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]  # noqa: E501  # fmt: skip
    top = [(4, 5, 9), (4, 9, 8), (5, 6, 9), (6, 7, 8), (6, 8, 9), (7, 4, 8)]
    w.m.add("roof", v, [(0, 2, 1), (0, 3, 2), *walls, *top])
    # A lower ridge joins this roof to the back of the hall.
    w.m.prism("roof", [(-3.3, low), (3.3, low), (0.0, high - 0.03)], "y", JOIN - 0.05, mid)
    w.along("trim", plan, 0.06, low - 0.13, low - 0.01, True, 0.1)
    for s in (-1, 1):
        for y in (y0, y1):
            w.m.rod("roof", (s * 3.0, mid, high - 0.01), (s * x, y, low - 0.01), 0.04, 0.04, 6)
    w.m.rod("roof", (-3.0, mid, high - 0.01), (3.0, mid, high - 0.01), 0.04, 0.04, 6)


def build() -> Model:
    w = _Wall("reefton_courthouse")
    _hall(w)
    for s in (-1, 1):
        _wing(w, s)
    _rear(w)
    return w.m.placed(TURN, CENTRE)
