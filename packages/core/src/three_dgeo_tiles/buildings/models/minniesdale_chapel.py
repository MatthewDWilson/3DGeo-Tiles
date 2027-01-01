# SPDX-License-Identifier: AGPL-3.0-or-later
"""Minniesdale Chapel at Wharehine, north of Auckland (1867).

Sizes: the roofs and the distance between the walls come from LiDAR of Auckland, and the openings,
the belfry and the timbers from four photographs of 2025 whose cameras were worked out from it.
In this file, heights count from 80 m. The plan's x axis runs to the right as seen from the
porch, from the ridge of the chapel, and y goes from the front to the back (ADR 0156)."""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import pointed
from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#f0f0ec", 0.7),
    "trim": ("#fafaf7", 0.6),
    "roof": ("#3b7aa9", 0.5),
    "blue": ("#2a5c8c", 0.5),
    "glass": ("#3a4248", 0.2),
    "dark": ("#3a3934", 0.9),
    "bell": ("#3f4038", 0.5),
}

DATUM = 80.0
TURN = 130.992
CENTRE = (-0.345, 0.0)
FOOT = -0.6  # the bottom of the model

HALF, EAVE = 2.315, 2.72  # the walls and the edge of the roof
FRONT, STEP, BACK = -4.9, 1.08, 4.2
FLOOR = 2.22  # the bottom of the nave's boards, on posts
NAVE = (6.96, 0.68, -5.05, 1.4)  # ridge, slope, and the two ends of the roof
CHANCEL = (6.5, 0.678, 1.3, 4.38)
PORCH = (5.64, 0.738, -6.56, FRONT)
PORCH_X, PORCH_HALF, PORCH_EAVE, PORCH_FRONT = 0.03, 0.97, 1.35, -6.43
WINDOWS = (-3.31, -0.32)
BATTEN = 0.226


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def battens(self, a: float, b: float, z0: float, top: tuple[float, float, float] | float, gaps: list[tuple[float, float, float, float]]) -> None:  # noqa: E501  # fmt: skip
        """Upright strips over the joints of the boards. ``top`` is a height, or the middle,
        height and slope of a gable. ``gaps`` are openings: left, right, bottom and top."""
        n = max(1, round((b - a) / BATTEN))
        for k in range(n + 1):
            u = min(max(a + (b - a) * k / n, a + 0.025), b - 0.025)
            z1 = top if isinstance(top, float) else top[1] - top[2] * (abs(u - top[0]) + 0.025)
            low = z0
            for p, q, lo, hi in gaps:
                if p < u < q and hi > low:
                    if lo - low > 0.1:
                        self.strip("trim", u - 0.025, u + 0.025, low, lo, 0.022)
                    low = hi
            if z1 - low > 0.1:
                self.strip("trim", u - 0.025, u + 0.025, low, z1, 0.022)

    def lancet(self, at: float, half: float, sill: float, tip: float, rails: tuple[float, ...]) -> None:  # noqa: E501  # fmt: skip
        """A pointed window with a hood on its arch and a sill board."""
        arch = rails[0]
        rise = min(tip - arch, half * math.sqrt(3))
        self.flat("trim", pointed(half + 0.09, rise + 0.13, arch, arch - 0.06, 4), at, 0.035)
        self.flat("trim", pointed(half + 0.05, rise + 0.09, arch, sill - 0.05, 4), at, 0.04)
        self.flat("glass", pointed(half, rise, arch, sill, 4), at, 0.05)
        self.strip("trim", at - 0.015, at + 0.015, sill, tip - 0.06, 0.065)
        for z in rails:
            self.strip("trim", at - half, at + half, z - 0.015, z + 0.015, 0.065)
        self.box("blue", at - half - 0.17, at + half + 0.17, -0.1, 0.02, sill - 0.11, sill - 0.05)


def _roof(w: _Wall, x: float, half: float, roof: tuple[float, float, float, float], barge: bool) -> None:  # noqa: E501  # fmt: skip
    """The two slopes of a roof, pale below, and the boards along its front edge."""
    ridge, pitch, y0, y1 = roof
    for s in (-1, 1):
        top = [(x + s * d, ridge - pitch * d) for d in (0.0, half)]
        w.m.prism("roof", [*top, *((a, z - 0.04) for a, z in reversed(top))], "y", y0, y1)
        low = [(a, z - 0.035) for a, z in top]
        w.m.prism("trim", [*low, *((a, z - 0.03) for a, z in reversed(low))], "y", y0 + 0.02, y1 - 0.02)  # noqa: E501  # fmt: skip
        ends = (y0, y1) if barge else (y1,)
        for y in ends:
            at = y - 0.005 if y == y0 else y + 0.005
            w.m.prism("blue", [(x, ridge), (x + s * half, ridge - pitch * half), (x + s * half, ridge - pitch * half - 0.06), (x, ridge - 0.06)], "y", at - 0.015, at + 0.015)  # noqa: E501  # fmt: skip
        if not barge:
            continue
        # a board cut into teeth: each falls a little towards the ridge, then steps up
        n = round(half / 0.178)
        step = half / n
        for k in range(n):
            out, mid = half - k * step, half - (k + 1) * step
            notch = ridge - pitch * out - 0.13
            cut = [(x + s * out, notch), (x + s * (out + mid) / 2, notch - 0.035), (x + s * mid, notch - 0.03)]  # noqa: E501  # fmt: skip
            edge = [(x + s * mid, ridge - pitch * mid - 0.05), (x + s * out, ridge - pitch * out - 0.05)]  # noqa: E501  # fmt: skip
            w.m.prism("trim", [*cut, *edge], "y", y0 + 0.005, y0 + 0.035)
    w.m.prism("blue", [(x - 0.1, ridge - 0.07), (x + 0.1, ridge - 0.07), (x, ridge + 0.02)], "y", y0, y1)  # noqa: E501  # fmt: skip


def _gutter(w: _Wall, x: float, y0: float, y1: float, z: float) -> None:
    for s in (-1, 1):
        w.box("trim", *span(s * (x - 0.02), s * (x + 0.09)), y0, y1, z - 0.1, z)


def _body(w: _Wall, x: float, half: float, roof: tuple[float, float, float, float], ends: tuple[float, float], foot: float) -> None:  # noqa: E501  # fmt: skip
    """The walls of one part, up to the underside of its roof."""
    top = roof[0] - 0.05
    low = top - roof[1] * half
    w.m.prism("wall", [(x - half, foot), (x + half, foot), (x + half, low), (x, top), (x - half, low)], "y", *ends)  # noqa: E501  # fmt: skip


def _nave(w: _Wall) -> None:
    _body(w, 0.0, HALF, NAVE, (FRONT, STEP + 0.1), FLOOR)
    w.box("dark", -HALF + 0.15, HALF - 0.15, FRONT + 0.15, STEP + 0.1, FOOT, FLOOR + 0.02)
    _roof(w, 0.0, EAVE, NAVE, True)
    eave = NAVE[0] - NAVE[1] * EAVE
    _gutter(w, EAVE, NAVE[2] + 0.03, NAVE[3] - 0.03, eave + 0.02)
    front = _Wall("front")
    front.battens(-HALF, HALF, FLOOR, (0.0, NAVE[0] - 0.1, NAVE[1]), [(PORCH_X - 1.05, PORCH_X + 1.05, 0.0, 5.45)])  # noqa: E501  # fmt: skip
    w.put(front, 0, (0.0, FRONT))
    w.box("wall", -HALF, HALF, FRONT, FRONT + 0.1, FOOT, FLOOR)
    for s in (-1, 1):
        side = _Wall("side")
        a, b = span(s * FRONT, s * STEP)
        gaps = [(s * y - 0.36, s * y + 0.36, 3.3, 4.98) for y in WINDOWS]
        side.battens(a, b, FLOOR, 5.3, sorted(gaps))
        for y in WINDOWS:
            side.lancet(s * y, 0.245, 3.41, 4.83, (4.47, 4.11, 3.75))
        # the open space below the floor: posts, rails and two braces
        for y in (FRONT + 0.06, -3.24, -1.8, -0.64, STEP - 0.06):
            side.box("trim", s * y - 0.05, s * y + 0.05, 0.0, 0.1, FOOT, FLOOR)
        for z in (2.07, 1.89, 1.73, 1.57, 1.41, 1.25, 1.09):
            side.strip("trim", a, b, z - 0.045, z + 0.045, 0.02)
        for p, q in (((-3.2, 2.1), (-1.85, 1.45)), ((-0.6, 1.2), (1.0, 2.15))):
            lo, hi = sorted(((s * p[0], p[1]), (s * q[0], q[1])))
            side.bar("trim", lo, hi, 0.045, 0.035, 0.03)
        w.put(side, s * 90, (s * HALF, 0.0))


def _chancel(w: _Wall) -> None:
    _body(w, 0.0, HALF, CHANCEL, (STEP, BACK), FOOT)
    _roof(w, 0.0, EAVE, CHANCEL, False)
    ridge, pitch, _, tip = CHANCEL
    eave = ridge - pitch * EAVE
    _gutter(w, EAVE, NAVE[3], tip - 0.03, eave + 0.02)
    for s in (-1, 1):
        w.m.prism("trim", [(0.0, ridge - 0.05), (s * EAVE, eave - 0.05), (s * EAVE, eave - 0.19), (0.0, ridge - 0.19)], "y", tip - 0.035, tip - 0.005)  # noqa: E501  # fmt: skip
        side = _Wall("side")
        side.battens(*span(s * STEP, s * BACK), FOOT, 4.85, [])
        w.put(side, s * 90, (s * HALF, 0.0))
    back = _Wall("back")
    gaps = [(at - 0.34, at + 0.34, 2.9, 4.9) for at in (-1.03, 1.03)]
    back.battens(-HALF, HALF, FOOT, (0.0, ridge - 0.1, pitch), sorted([*gaps, (-0.5, 0.5, 4.72, 5.6)]))  # noqa: E501  # fmt: skip
    for at in (-1.03, 1.03):
        back.lancet(at, 0.235, 3.09, 4.72, (4.33, 3.92, 3.51))
    back.strip("trim", -0.46, 0.46, 4.74, 5.58, 0.03)
    for at in (-0.26, 0.0, 0.26):
        back.strip("glass", at - 0.1, at + 0.1, 4.84, 5.48, 0.04)
    w.put(back, 180, (0.0, BACK))


def _porch(w: _Wall) -> None:
    _body(w, PORCH_X, PORCH_HALF, PORCH, (PORCH_FRONT, FRONT + 0.05), FOOT)
    _roof(w, PORCH_X, PORCH_EAVE, PORCH, True)
    front = _Wall("front")
    front.battens(-PORCH_HALF, PORCH_HALF, 1.9, (0.0, PORCH[0] - 0.1, PORCH[1]), [(-0.66, 0.66, 0.0, 4.9)])  # noqa: E501  # fmt: skip
    front.flat("trim", pointed(0.655, 0.95, 3.93, 2.4, 6), 0.0, 0.02)
    front.flat("blue", pointed(0.63, 0.92, 3.93, 2.4, 6), 0.0, 0.05)
    front.flat("trim", pointed(0.53, 0.8, 3.93, 2.42, 6), 0.0, 0.06)
    front.strip("dark", -0.008, 0.008, 2.42, 4.68, 0.065)
    for s in (-1, 1):
        front.strip("wall", *span(s * 0.1, s * 0.43), 2.55, 3.05, 0.07)
        front.strip("wall", *span(s * 0.1, s * 0.43), 3.2, 3.95, 0.07)
    w.put(front, 0, (PORCH_X, PORCH_FRONT))
    for s in (-1, 1):
        side = _Wall("side")
        side.battens(*span(s * PORCH_FRONT, s * FRONT), 1.9, 4.75, [])
        w.put(side, s * 90, (PORCH_X + s * PORCH_HALF, 0.0))


def _belfry(w: _Wall) -> None:
    x, y, out, eave, top = -0.05, -4.46, 0.375, 7.43, 8.04
    w.box("wall", x - out + 0.03, x + out - 0.03, y - out + 0.03, y + out - 0.03, 6.6, 6.98)
    w.box("trim", x - out + 0.01, x + out - 0.01, y - out + 0.01, y + out - 0.01, 6.97, 7.01)
    for a in (-1, 1):
        for b in (-1, 1):
            p, q = x + a * (out - 0.05), y + b * (out - 0.05)
            w.box("trim", p - 0.05, p + 0.05, q - 0.05, q + 0.05, 6.6, eave + 0.01)
    w.box("trim", x - 0.4, x + 0.4, y - 0.4, y + 0.4, eave, eave + 0.03)
    w.pyramid("roof", [(x - 0.42, y - 0.42), (x + 0.42, y - 0.42), (x + 0.42, y + 0.42), (x - 0.42, y + 0.42)], eave + 0.02, (x, y, top + 0.05))  # noqa: E501  # fmt: skip
    w.box("trim", x - 0.05, x + 0.05, y - 0.05, y + 0.05, top - 0.06, top + 0.08)
    part = _Wall("part")
    part.m.turned("trim", [(0.03, top + 0.07), (0.045, top + 0.12), (0.03, top + 0.2), (0.042, top + 0.3), (0.03, top + 0.36), (0.008, 9.17)], 8)  # noqa: E501  # fmt: skip
    part.m.turned("bell", [(0.1, 7.2), (0.075, 7.25), (0.055, 7.34), (0.045, 7.42), (0.015, 7.45)], 10)  # noqa: E501  # fmt: skip
    w.put(part, 0, (x, y))


def build() -> Model:
    w = _Wall("minniesdale_chapel")
    _nave(w)
    _chancel(w)
    _porch(w)
    _belfry(w)
    return w.m.placed(TURN, CENTRE)
