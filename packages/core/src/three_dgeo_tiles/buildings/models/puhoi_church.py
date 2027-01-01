# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Church of Saints Peter and Paul in Puhoi, north of Auckland (James Wrigley, 1881).

Sizes: the roofs, the walls and the ramp come from LiDAR of 2024 and 2016, and the windows, the
trim and the belfry from photographs of 2014 and 2025 whose cameras were worked out from it. In
this file, heights count from the ground at the front door. The plan's x axis runs to the right
of the ridge as seen from the road (east), and y goes into the church (ADR 0156)."""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, span

MATERIALS: dict[str, tuple[str, float]] = {
    "white": ("#e4e6e6", 0.75),
    "trim": ("#76838f", 0.7),
    "door": ("#5f7186", 0.7),
    "base": ("#46586f", 0.8),
    "roof": ("#b0605a", 0.55),
    "gutter": ("#5e2a2b", 0.5),
    "spire": ("#85392f", 0.6),
    "glass": ("#2b2a28", 0.2),
    "louvre": ("#33312f", 0.8),
    "iron": ("#2e2b2b", 0.5),
    "deck": ("#8f8f88", 0.9),
}

DATUM = 9.68
TURN = 93.83
CENTRE = (0.55, 0.0)
FOOT, BOARDS = -2.5, -0.49  # the bottom of the model, and of the weatherboards

LEFT, RIGHT, FRONT, BACK = -3.86, 3.92, -10.35, 8.59
RIDGE, SLOPE, EAVE = 9.11, 1.144, 4.28
ENDS = (-10.7, 9.0)  # the roof, front and back
PORCH = (-1.31, 1.25, -12.17)
WINGS = ((-6.54, -6.88, 4.15, 5.92), (6.68, 6.92, 4.21, 5.96))  # wall, roof end, ridge, height
NAVE_WINDOWS = (-8.18, -5.91, -3.49, -1.07, 1.2, 7.35)
SPIRE = (0.03, -9.64)


def _pointed(half: float, sill: float, spring: float, apex: float, steps: int = 5) -> Section:
    """An opening with a pointed arch."""
    h = apex - spring
    if h < half:  # a low arch
        side = [(half, spring), (0.86 * half, spring + 0.33 * h), (0.58 * half, spring + 0.65 * h), (0.27 * half, spring + 0.87 * h)]  # noqa: E501  # fmt: skip
    else:
        r = (half * half + h * h) / (2 * half)
        end = math.asin(h / r)
        side = [(half - r + r * math.cos(end * k / steps), spring + r * math.sin(end * k / steps)) for k in range(steps)]  # noqa: E501  # fmt: skip
    return [(-half, sill), (half, sill), *side, (0.0, apex), *((-x, z) for x, z in reversed(side))]


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def boards(self, a: float, b: float, z0: float, z1: float, peak: tuple[float, float, float] | None = None) -> None:  # noqa: E501  # fmt: skip
        """Weatherboards, each leaning out a little at its foot, and under a gable's slope
        (middle, height, slope) cut to its width."""
        n = round((z1 - z0) / 0.19)
        step = (z1 - z0) / n
        for k in range(n):
            z = z0 + k * step
            u, v = a, b
            if peak:
                wide = (peak[1] - z - step) / peak[2]
                u, v = max(a, peak[0] - wide), min(b, peak[0] + wide)
            if v - u > 0.05:
                self.m.prism("white", [(0.02, z), (0.02, z + step), (0.0, z + step), (-0.03, z)], "x", u, v)  # noqa: E501  # fmt: skip
        if peak:
            middle, high, slope = peak
            for s, edge in ((-1, a), (1, b)):
                far = abs(edge - middle)
                ends = [(middle, high - 0.14), (middle + s * far, high - 0.14 - slope * far)]
                self.bar("white", ends[s > 0], ends[s < 0], 0.11, 0.045)

    def lancet(self, at: float, half: float, jamb: float, foot: float, apex: float, top: float, cap: float, sill: float) -> None:  # noqa: E501  # fmt: skip
        """A pointed window: ``half`` its glass, ``jamb`` its frame, ``top`` the peak of its hood,
        ``cap`` the height of the blocks the hood stands on, ``sill`` half the sill."""
        inner = half + 0.05
        self.flat("trim", _pointed(jamb - 0.02, foot, cap, top - 0.02), at, 0.035)
        self.flat("glass", _pointed(half, foot, cap, apex), at, 0.05)
        for s in (-1, 1):
            self.strip("trim", *span(at + s * inner, at + s * jamb), foot, cap, 0.1)
            self.strip("trim", *span(at + s * inner, at + s * (jamb + 0.08)), cap - 0.07, cap + 0.06, 0.14)  # noqa: E501  # fmt: skip
        outside, inside = (_pointed(r, foot, cap, z)[2:] for r, z in ((jamb, top), (inner, apex + 0.05)))  # noqa: E501  # fmt: skip
        for (p, q), (r, t) in zip(pairwise(outside), pairwise(inside), strict=True):
            self.m.prism("trim", [(at + x, z) for x, z in (p, q, t, r)], "y", -0.11, 0.0)
        self.strip("trim", at - sill, at + sill, foot - 0.1, foot, 0.15)


def _gable(w: _Wall, axis: str, mid: float, top: float, slope: float, half: float, ends: tuple[float, float], barge: float, sides: tuple[bool, bool]) -> None:  # noqa: E501  # fmt: skip
    """A roof of two slopes along an axis, with gutters, and deep barge boards at its ends."""
    a, b = ends
    for s in (-1, 1):
        edge = (mid + s * half, top - slope * half)
        w.m.prism("roof", [(mid, top), edge, (edge[0], edge[1] - 0.08), (mid, top - 0.08)], axis, a, b)  # noqa: E501  # fmt: skip
        lip = span(edge[0] - s * 0.01, edge[0] + s * 0.13)
        w.m.prism("gutter", [(lip[0], edge[1] - 0.13), (lip[1], edge[1] - 0.13), (lip[1], edge[1]), (lip[0], edge[1])], axis, a + 0.05, b - 0.05)  # noqa: E501  # fmt: skip
        low = [(mid, top - 0.06), (edge[0], edge[1] - 0.06), (edge[0], edge[1] - 0.17), (edge[0] - s * 0.22, edge[1] - 0.17), (mid, top - barge)]  # noqa: E501  # fmt: skip
        for at, on in ((a, sides[0]), (b - 0.05, sides[1])):
            if on:
                w.m.prism("trim", low, axis, at - 0.01, at + 0.06)
    p, q = ((mid, a, top - 0.01), (mid, b, top - 0.01)) if axis == "y" else ((a, mid, top - 0.01), (b, mid, top - 0.01))  # noqa: E501  # fmt: skip
    w.m.rod("roof", p, q, 0.04, 0.04, 6)


def _nave(w: _Wall) -> None:
    for mat, z in (("base", FOOT), ("white", BOARDS)):
        inset = 0.03 if mat == "base" else 0.0
        w.box(mat, LEFT + inset, RIGHT - inset, FRONT + inset, BACK - inset, z, BOARDS + 0.02 if mat == "base" else 4.5)  # noqa: E501  # fmt: skip
    w.m.prism("white", [(LEFT, 4.4), (RIGHT, 4.4), (0.03, RIDGE - 0.1)], "y", FRONT, BACK)
    _gable(w, "y", 0.0, RIDGE, SLOPE, EAVE, ENDS, 0.41, (True, True))
    peak = (0.0, RIDGE - 0.06, SLOPE)
    f = _Wall("front")
    f.boards(LEFT, RIGHT, BOARDS, 8.8, peak)
    for x in (-2.44, 2.42):
        f.lancet(x, 0.32, 0.43, 1.14, 3.0, 3.14, 2.43, 0.5)
    for x in (-1.72, 1.72):
        f.lancet(x, 0.27, 0.37, 4.29, 5.76, 5.93, 5.32, 0.49)
    f.lancet(0.02, 0.23, 0.37, 6.54, 7.88, 8.12, 7.43, 0.48)
    f.strip("trim", -3.66, -3.01, 1.69, 2.27, 0.05)
    f.strip("white", -3.63, -3.04, 1.72, 2.24, 0.06)
    for x in (LEFT + 0.06, RIGHT - 0.06):
        f.strip("white", x - 0.07, x + 0.07, BOARDS, 4.3, 0.05)
    w.put(f, 0, (0, FRONT))
    b = _Wall("back")
    b.boards(-RIGHT, -LEFT, BOARDS, 8.8, peak)
    w.put(b, 180, (0, BACK))
    for x, turn, s in ((RIGHT, 90, 1), (LEFT, -90, -1)):
        side = _Wall("side")
        side.boards(*span(s * FRONT, s * BACK), BOARDS, 4.3)
        for y in NAVE_WINDOWS:
            side.lancet(s * y, 0.28, 0.38, 1.15, 2.95, 3.15, 2.36, 0.49)
            if y < 2:
                side.strip("white", s * y - 0.32, s * y + 0.32, 3.56, 4.13, 0.06)
                side.strip("louvre", s * y - 0.25, s * y + 0.25, 3.65, 4.05, 0.07)
                for k in range(1, 4):
                    side.strip("trim", s * y - 0.25, s * y + 0.25, 3.63 + 0.1 * k, 3.66 + 0.1 * k, 0.085, 0.1)  # noqa: E501  # fmt: skip
        side.strip("white", *span(s * FRONT, s * (FRONT + 0.13)), BOARDS, 4.2, 0.05)
        w.put(side, turn, (x, 0))


def _porch(w: _Wall) -> None:
    x0, x1, y = PORCH
    w.box("white", x0, x1, y, FRONT, -0.4, 3.3)
    w.m.prism("white", [(x0, 3.2), (x1, 3.2), (0.0, 4.75)], "y", y, FRONT)
    _gable(w, "y", 0.0, 4.83, 1.09, 1.55, (-12.42, FRONT + 0.1), 0.46, (True, False))
    f = _Wall("porch")
    f.boards(x0, x1, -0.4, 4.6, (0.0, 4.78, 1.09))
    f.flat("trim", _pointed(0.77, 0.0, 2.42, 2.82), -0.03, 0.07)
    f.flat("door", _pointed(0.62, 0.12, 2.35, 2.66), -0.03, 0.08)
    f.strip("iron", -0.04, -0.02, 0.12, 2.64, 0.09, 0.1)
    f.strip("deck", -0.9, 0.84, -0.4, 0.12, 0.3)
    f.strip("trim", -0.51, 0.43, 3.39, 3.72, 0.05)
    f.strip("white", -0.48, 0.4, 3.42, 3.69, 0.06)
    w.put(f, 0, (0, y))
    for x, turn, s in ((x1, 90, 1), (x0, -90, -1)):
        side = _Wall("porch side")
        side.boards(*span(s * y, s * FRONT), -0.4, 3.25)
        side.lancet(s * -11.28, 0.25, 0.33, 1.09, 2.22, 2.37, 1.66, 0.41)
        w.put(side, turn, (x, 0))


def _wings(w: _Wall) -> None:
    for s, (wall, end, mid, top) in zip((-1, 1), WINGS, strict=True):
        y0, y1 = mid - 1.8, mid + 1.95
        a, b = span(wall, s * 3.0)
        w.box("base", a + 0.03, b, y0 + 0.03, y1 - 0.03, FOOT, BOARDS + 0.02)
        under = [(y, top - 0.1 - 1.045 * abs(y - mid)) for y in (y1, mid, y0)]
        w.m.prism("white", [(mid, BOARDS), (y1, BOARDS), *under, (y0, BOARDS)], "x", a, b)
        _gable(w, "x", mid, top, 1.045, 2.2, span(end, s * 2.9), 0.42, (s < 0, s > 0))
        f = _Wall("wing end")
        u = s * mid
        f.boards(*span(s * y0, s * y1), BOARDS, top - 0.25, (u, top - 0.06, 1.045))
        f.lancet(s * 4.29, 0.29, 0.39, 1.12, 3.04, 3.2, 2.42, 0.5)
        w.put(f, s * 90, (wall, 0))
        f = _Wall("wing front")
        f.boards(*span(wall, s * RIGHT), BOARDS, 3.8)
        x0, x1, z1 = (-5.77, -4.57, 2.41) if s < 0 else (4.45, 5.33, 2.64)
        f.strip("trim", x0, x1, 0.25, z1, 0.06)
        f.strip("door", x0 + 0.11, x1 - 0.1, 0.25, z1 - 0.14, 0.075)
        w.put(f, 0, (0, y0))
        r = _Wall("wing back")
        r.boards(*span(-wall, -s * RIGHT), BOARDS, 3.8)
        w.put(r, 180, (0, y1))
    w.m.prism("roof", [(1.88, 2.9), (2.5, 3.03), (2.5, 3.08), (1.88, 2.95)], "x", 4.25, 6.15)
    w.box("deck", 3.95, 6.2, 1.7, 2.5, FOOT, 0.3)


def _belfry(w: _Wall) -> None:
    x, y = SPIRE
    low, high = 0.97, 0.6  # the skirt leans in on two sides only
    v: list[Point] = [(x + p * r, q, z) for r, z in ((low, 7.9), (high, 9.64)) for p, q in ((-1, -10.3), (1, -10.3), (1, -8.97), (-1, -8.97))]  # noqa: E501  # fmt: skip
    sides = [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]  # noqa: E501  # fmt: skip
    block = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), *sides]
    w.m.add("spire", v, block)
    half, deep, post = 0.6, 0.65, 0.17
    for p in (-1, 1):
        for q in (-1, 1):
            w.box("white", *span(x + p * half, x + p * (half - post)), *span(y + q * deep, y + q * (deep - post)), 9.6, 10.95)  # noqa: E501  # fmt: skip
            w.box("white", *span(x + p * (half + 0.06), x + p * (half - post)), *span(y + q * (deep + 0.05), y + q * (deep - post)), 10.62, 10.95)  # noqa: E501  # fmt: skip
    for turn, far, wide in ((0, deep, half), (180, deep, half), (90, half, deep), (-90, half, deep)):  # noqa: E501  # fmt: skip
        f = _Wall("arch")
        inner = wide - post
        for s in (-1, 1):
            curve = [(s * inner * math.cos(t), 10.25 + 0.53 * math.sin(t)) for t in (math.pi / 2 * k / 6 for k in range(7))]  # noqa: E501  # fmt: skip
            f.m.prism("white", [(s * inner, 10.9), *curve, (0.0, 10.9)], "y", 0.04, 0.12)
        f.strip("white", -inner, inner, 10.84, 10.95, -0.02, 0.2)
        w.put(f, turn, (x + {90: far, -90: -far}.get(turn, 0.0), y + {0: -far, 180: far}.get(turn, 0.0)))  # noqa: E501  # fmt: skip
    w.box("white", x - 0.69, x + 0.69, y - 0.68, y + 0.68, 10.93, 11.13)
    rows = ((0.735, 0.725, 11.12), (0.53, 0.52, 11.47), (0.035, 0.035, 14.1))
    v = [(x + p * a, y + q * b, z) for a, b, z in rows for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E501  # fmt: skip
    upper = [(a + 4, b + 4, c + 4) for a, b, c in sides]
    w.m.add("spire", v, [(0, 2, 1), (0, 3, 2), (8, 9, 10), (8, 10, 11), *sides, *upper])
    bell = Model("bell")
    bell.turned("iron", [(0.17, 10.48), (0.12, 10.58), (0.09, 10.72), (0.0, 10.78)], 10)
    w.put_model(bell, 0, (x, y))
    w.m.rod("iron", (x, y, 14.05), (x, y, 14.83), 0.02, 0.02, 6)
    w.m.rod("iron", (x - 0.25, y, 14.58), (x + 0.25, y, 14.58), 0.02, 0.02, 6)


def _ramp(w: _Wall) -> None:
    """The ramp to the door of the left wing, with its rails."""
    x0, x1, y0, y1, y2 = -5.95, -4.55, -6.0, 0.45, 2.36
    low, high = -0.17, 0.25
    w.m.prism("base", [(y0, FOOT + 1), (y1, FOOT + 1), (y1, high - 0.08), (y0, low - 0.08)], "x", x0 + 0.05, x1 - 0.05)  # noqa: E501  # fmt: skip
    w.m.prism("deck", [(y0, low - 0.1), (y1, high - 0.1), (y1, high), (y0, low)], "x", x0, x1)
    w.box("base", -6.5, LEFT, y1, y2, FOOT + 1, high - 0.08)
    w.box("deck", -6.54, LEFT, y1, y2, high - 0.1, high)

    def rail(a: Point, b: Point) -> None:
        """Two rails and their balusters between two points of the deck."""
        n = max(2, round(math.dist(a, b) / 0.17))
        side = a[0] == b[0]
        for z0, z1, r in ((0.1, 0.16, 0.025), (0.86, 0.93, 0.045)):
            p, q = (a[1], b[1]) if side else (a[0], b[0])
            at = a[0] if side else a[1]
            w.m.prism("white", [(p, a[2] + z0), (q, b[2] + z0), (q, b[2] + z1), (p, a[2] + z1)], "x" if side else "y", at - r, at + r)  # noqa: E501  # fmt: skip
        for k in range(n + 1):
            x, y, z = (a[i] + (b[i] - a[i]) * k / n for i in range(3))
            r, top = (0.05, 0.98) if k in (0, n) else (0.015, 0.88)
            w.box("white", x - r, x + r, y - r, y + r, z - 0.1, z + top)

    for x in (x0 + 0.05, x1 - 0.05):
        rail((x, y0, low), (x, y1, high))
    rail((-6.5, y1, high), (x0 + 0.05, y1, high))
    rail((-6.5, y1, high), (-6.5, y2 - 0.1, high))


def build() -> Model:
    w = _Wall("puhoi_church")
    _nave(w)
    _porch(w)
    _wings(w)
    _belfry(w)
    _ramp(w)
    return w.m.placed(TURN, CENTRE)
