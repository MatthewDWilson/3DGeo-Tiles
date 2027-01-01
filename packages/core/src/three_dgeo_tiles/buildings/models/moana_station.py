# SPDX-License-Identifier: AGPL-3.0-or-later
"""Moana Railway Station, on the West Coast (1926).

Sizes: the roof comes from LiDAR of the West Coast, and the platform front and the gable end from
one photograph of 2012 whose camera was worked out from the roof. A survey from the air shows
a small annexe at the left end, which that photograph hides. In this file, heights count
from 94 m. The plan's x axis runs to the right as seen from the platform, from the middle of the
building, and y goes from the ridge to the back (ADR 0156)."""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#dcd8cc", 0.8),
    "trim": ("#e6e3d8", 0.7),
    "shade": ("#8f8b7f", 0.9),
    "green": ("#0f6b47", 0.6),
    "roof": ("#83bfb0", 0.5),
    "glass": ("#3d4143", 0.2),
    "white": ("#ecebe6", 0.6),
    "black": ("#1b1b1b", 0.7),
}

DATUM = 94.0
TURN = 177.141
CENTRE = (-0.964, 1.504)
FOOT = -0.4  # the bottom of the model

HALF, FRONT, BACK = 9.3, -0.12, 3.84  # the walls
RIDGE, PITCH_FRONT, PITCH_BACK = 4.6, 0.2705, 0.256
END, EAVE_FRONT, EAVE_BACK = 9.42, -3.29, 4.42  # the edges of the roof
BASE = 0.56  # the top of the green board at the foot of the walls
ANNEXE = (-11.95, 1.4)  # the far end and the front edge of the small roof at the left
LAP = 0.178  # from one weatherboard to the next
ARCH, SILL = 3.47, 1.46  # the frames of the windows
BRACKETS = (-9.14, -5.24, -1.78, 1.55, 5.29, 9.13)


def _under(y: float) -> float:
    """The height of the underside of the roof."""
    return RIDGE - 0.07 - (PITCH_BACK * y if y > 0 else -PITCH_FRONT * y)


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def laps(self, a: float, b: float, top: float, gaps: list[tuple[float, float, float, float]]) -> None:  # noqa: E501  # fmt: skip
        """The shadow lines of weatherboards between ``a`` and ``b``, and the board at the foot.
        ``gaps`` are openings: left, right, bottom and top, from left to right."""
        z = BASE + LAP
        while z < top:
            at = a
            for p, q, lo, hi in [*gaps, (b, b, 0.0, 9.0)]:
                if lo < z < hi:
                    if p - at > 0.05:
                        self.strip("shade", at, p, z - 0.009, z + 0.009, 0.012, 0.1)
                    at = q
            z += LAP

    def surround(self, a: float, b: float, sill: tuple[float, float] | None, top: float = ARCH) -> None:  # noqa: E501  # fmt: skip
        """The green boards round an opening, and its sill."""
        self.strip("green", a, b, SILL if sill else 0.45, top, 0.03)
        if sill:
            self.box("green", *sill, -0.1, 0.05, SILL - 0.09, SILL)

    def panes(self, a: float, b: float, top: float = 3.31) -> None:
        """A window of two panes, one above the other."""
        self.strip("trim", a - 0.04, b + 0.04, SILL + 0.005, top + 0.03, 0.04)
        self.strip("glass", a, b, 1.58, 2.44, 0.05)
        self.strip("glass", a, b, 2.48, top, 0.05)

    def door(self, a: float, b: float, columns: int) -> None:
        """A green door with pale panels below a small window."""
        self.strip("trim", a - 0.05, b + 0.05, 0.5, 3.22, 0.04)
        self.strip("glass", a + 0.02, b - 0.02, 2.66, 3.17, 0.05)
        self.strip("green", a, b, 0.5, 2.55, 0.05)
        step = (b - a) / columns
        for k in range(columns):
            p, q = a + k * step + 0.05, a + (k + 1) * step - 0.03
            self.strip("white", p, q, 0.8, 1.3, 0.06)
            self.strip("white", p, q, 1.5, 2.45, 0.06)


def _roof(w: _Wall) -> None:
    for y, pitch in ((EAVE_FRONT, PITCH_FRONT), (EAVE_BACK, PITCH_BACK)):
        low = RIDGE - pitch * abs(y)
        w.m.prism("roof", [(0.0, RIDGE), (y, low), (y, low - 0.03), (0.0, RIDGE - 0.03)], "x", -END, END)  # noqa: E501  # fmt: skip
        out = y * (1 - 0.03 / abs(y))
        at = RIDGE - pitch * abs(out)
        w.m.prism("wall", [(0.0, RIDGE - 0.025), (out, at - 0.025), (out, at - 0.07), (0.0, RIDGE - 0.07)], "x", 0.03 - END, END - 0.03)  # noqa: E501  # fmt: skip
        # the boards along the gables
        for s in (-1, 1):
            w.m.prism("green", [(0.0, RIDGE - 0.02), (y, low - 0.02), (y, low - 0.3), (0.0, RIDGE - 0.32)], "x", s * (END - 0.06), s * (END - 0.015))  # noqa: E501  # fmt: skip
        # the gutter and the board behind it
        s = 1 if y > 0 else -1
        w.box("green", 0.06 - END, END - 0.06, *span(y - s * 0.06, y + s * 0.07), low - 0.13, low - 0.03)  # noqa: E501  # fmt: skip
        w.box("green", 0.06 - END, END - 0.06, *span(y - s * 0.06, y - s * 0.02), low - 0.28, low - 0.1)  # noqa: E501  # fmt: skip
    w.m.prism("roof", [(-0.13, RIDGE - 0.025), (0.13, RIDGE - 0.025), (0.0, RIDGE + 0.015)], "x", -END, END)  # noqa: E501  # fmt: skip


def _valance(w: _Wall) -> None:
    """The boards that close the two ends of the verandah, with a scalloped lower edge.
    Only the one with the name curves down to the wall."""
    n = 20
    step = (3.33 + FRONT) / n

    def edge(y: float) -> float:
        d = -y - 0.45
        return 3.25 if d > 1.05 else 2.84 + 0.41 * math.sin(math.pi / 2 * max(d, 0.0) / 1.05)

    for s in (-1, 1):
        face = span(s * (HALF - 0.02), s * (HALF + 0.03))
        for k in range(n):
            a = -3.33 + k * step
            b = a + step
            z = edge((a + b) / 2) if s > 0 else 3.33
            rim = [
                (0.0, 0.065),
                (0.12, 0.025),
                (0.32, 0.0),
                (0.68, 0.0),
                (0.88, 0.025),
                (1.0, 0.065),
            ]
            curve = [(a + u * step, z + d) for u, d in rim]
            w.m.prism("trim", [*curve, (b, _under(b)), (a, _under(a))], "x", *face)


LETTERS: dict[str, list[tuple[float, float, float, float]]] = {
    "M": [
        (0.05, 0.0, 0.05, 1.0),
        (0.05, 1.0, 0.5, 0.1),
        (0.5, 0.1, 0.95, 1.0),
        (0.95, 1.0, 0.95, 0.0),
    ],
    "A": [(0.03, 0.0, 0.5, 1.0), (0.5, 1.0, 0.97, 0.0), (0.2, 0.3, 0.8, 0.3)],
    "N": [(0.05, 0.0, 0.05, 1.0), (0.05, 1.0, 0.95, 0.0), (0.95, 0.0, 0.95, 1.0)],
}


def _name(end: _Wall) -> None:
    """The station's name on the end that faces the footbridge."""
    z, tall = 3.38, 0.265
    for letter, a, b in (("M", -2.42, -1.95), ("A", -1.57, -1.24), ("N", -1.19, -0.84), ("A", -0.79, -0.45)):  # noqa: E501  # fmt: skip
        for x0, z0, x1, z1 in LETTERS[letter]:
            end.bar("black", (a + x0 * (b - a), z + z0 * tall), (a + x1 * (b - a), z + z1 * tall), 0.035, 0.045)  # noqa: E501  # fmt: skip
    ring = [2 * math.pi * k / 12 for k in range(12)]
    for material, r, out in (("black", 1.0, 0.045), ("trim", 0.42, 0.055)):
        end.flat(material, [(0.165 * r * math.cos(t), z + tall / 2 + 0.145 * (r if r == 1 else 0.6) * math.sin(t)) for t in ring], -1.76, out)  # noqa: E501  # fmt: skip


def _platform_front(w: _Wall) -> None:
    f = _Wall("front")
    frames = ((-5.95, -5.22), (-4.63, -3.15), (-2.49, -1.76), (-0.03, 0.99), (1.97, 4.88), (5.36, 6.35), (7.09, 9.04))  # noqa: E501  # fmt: skip
    gaps = [(a, b, 0.0 if k in (1, 6) else SILL - 0.09, ARCH) for k, (a, b) in enumerate(frames)]
    f.laps(-HALF, HALF, 4.4, gaps)
    for k in (0, 2, 3, 4, 5):
        a, b = frames[k]
        f.surround(a, b, (a - 0.12, b + 0.12))
    f.panes(-5.77, -5.39)
    f.panes(-2.32, -1.92)
    f.panes(0.14, 0.82)
    for a in (2.16, 3.11, 4.06):
        f.panes(a, a + 0.68)
    f.panes(5.54, 6.20)
    f.surround(-4.63, -3.15, None, 3.36)
    f.door(-4.41, -3.34, 2)
    # the door and the window beside it share one frame
    f.surround(7.09, 8.15, None, 3.36)
    f.door(7.32, 8.00, 3)
    f.surround(8.12, 9.04, (8.15, 9.08), 3.36)
    f.panes(8.32, 8.91, 3.28)
    f.laps(8.15, 9.04, SILL - 0.1, [])
    for a, b in ((-HALF, -4.63), (-3.15, 7.09), (8.15, HALF)):
        f.box("green", a, b, -0.035, 0.05, FOOT, BASE)
    for a, b in ((-4.63, -3.15), (7.09, 8.15)):
        f.box("green", a - 0.16, b + 0.04, -0.28, 0.05, 0.4, 0.47)
        f.box("green", a, b, -0.03, 0.05, FOOT, 0.5)
    for s in (-1, 1):
        f.strip("trim", *span(s * (HALF - 0.1), s * (HALF + 0.02)), BASE, 4.45, 0.02)
    # old rails bent into brackets that carry the verandah
    for x in BRACKETS:
        f.box("trim", x - 0.035, x + 0.035, -0.11, 0.0, BASE, 2.9)
        f.m.prism("trim", [(-0.11, 2.86), (0.0, 2.9), (0.0, 3.01), (-1.96, 4.02), (-1.98, 3.9)], "x", x - 0.035, x + 0.035)  # noqa: E501  # fmt: skip
        f.box("green", x - 0.04, x + 0.04, -0.12, 0.0, FOOT, BASE)
    # a bench
    f.box("green", 1.91, 4.94, -0.58, -0.16, 0.77, 0.81)
    for x in (2.12, 3.33, 4.62):
        f.box("green", x - 0.09, x + 0.09, -0.54, -0.18, FOOT, 0.78)
    w.put(f, 0, (0.0, FRONT))


def _ends(w: _Wall) -> None:
    for s in (-1, 1):
        e = _Wall("end")
        lo, hi = span(s * FRONT, s * BACK)
        z = BASE + LAP
        while z < 4.35:
            room = (RIDGE - 0.34 - z) / PITCH_BACK
            a, b = span(s * FRONT, s * min(BACK, room))
            e.strip("shade", a, b, z - 0.009, z + 0.009, 0.012, 0.1)
            z += LAP
        e.box("green", lo, hi, -0.035, 0.05, FOOT, BASE)
        e.strip("trim", *span(s * (FRONT - 0.02), s * (FRONT + 0.1)), BASE, 4.45, 0.02)
        e.strip("trim", *span(s * (BACK + 0.02), s * (BACK - 0.1)), BASE, 3.55, 0.02)
        if s > 0:
            _name(e)
        w.put(e, s * 90, (s * HALF, 0.0))


def _annexe(w: _Wall) -> None:
    """A lower part at the left end, set back from the platform under the same back slope.
    Only its roof has been seen, from the air, so its walls are plain."""
    end, edge = ANNEXE
    low = RIDGE - PITCH_BACK * EAVE_BACK
    high = RIDGE - PITCH_BACK * edge
    slope = [(edge, high), (EAVE_BACK, low), (EAVE_BACK, low - 0.03), (edge, high - 0.03)]
    w.m.prism("roof", slope, "x", end, 0.02 - END)
    w.m.prism("green", [(edge + 0.01, high - 0.03), (EAVE_BACK - 0.01, low - 0.03), (EAVE_BACK - 0.01, low - 0.18), (edge + 0.01, high - 0.18)], "x", end + 0.01, end + 0.05)  # noqa: E501  # fmt: skip
    w.box("green", end + 0.02, -END, edge + 0.01, edge + 0.05, high - 0.18, high - 0.03)
    w.box("green", end + 0.02, 0.06 - END, EAVE_BACK - 0.07, EAVE_BACK + 0.06, low - 0.13, low - 0.03)  # noqa: E501  # fmt: skip
    a, y0 = end + 0.12, edge + 0.12
    w.m.prism("wall", [(y0, FOOT), (BACK, FOOT), (BACK, _under(BACK) + 0.02), (y0, _under(y0) + 0.02)], "x", a, 0.1 - HALF)  # noqa: E501  # fmt: skip
    w.box("green", a - 0.035, 0.1 - HALF, y0 - 0.035, BACK + 0.035, FOOT, BASE)
    front = _Wall("front")
    front.laps(a, -HALF, 4.05, [])
    w.put(front, 0, (0.0, y0))
    side = _Wall("side")
    z = BASE + LAP
    while z < 4.05:
        side.strip("shade", -min(BACK, (RIDGE - 0.2 - z) / PITCH_BACK), -y0, z - 0.009, z + 0.009, 0.012, 0.1)  # noqa: E501  # fmt: skip
        z += LAP
    w.put(side, -90, (a, 0.0))


def _back(w: _Wall) -> None:
    b = _Wall("back")
    b.laps(-HALF, -ANNEXE[0] - 0.12, 3.5, [])
    b.box("green", -HALF, HALF, -0.035, 0.05, FOOT, BASE)
    for s in (-1, 1):
        x = HALF if s < 0 else -ANNEXE[0] - 0.12
        b.strip("trim", *span(s * (x - 0.1), s * (x + 0.02)), BASE, 3.55, 0.02)
    w.put(b, 180, (0.0, BACK))


def build() -> Model:
    w = _Wall("moana_station")
    outline = [(FRONT, FOOT), (BACK, FOOT), (BACK, _under(BACK)), (0.0, _under(0.0)), (FRONT, _under(FRONT))]  # noqa: E501  # fmt: skip
    w.m.prism("wall", outline, "x", -HALF, HALF)
    _roof(w)
    _valance(w)
    _platform_front(w)
    _ends(w)
    _annexe(w)
    _back(w)
    return w.m.placed(TURN, CENTRE)
