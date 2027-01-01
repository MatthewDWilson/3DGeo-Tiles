# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Mary's Church in Parnell, Auckland (finished in 1898, moved across the road in 1982).
The record beside this file (``st_marys_parnell.json``) gives the sources, the rights and the
position.

Built in the church's own axes: x runs along the entrance front, to the right (west) as seen from
the forecourt. y runs back (south) from the verge over the entrance front to the chancel. Heights
are those of the LiDAR until the last step.

**Measured** in open LiDAR (2024): every roof and gable, and most walls, which the laser also hit.

**Measured in photographs** of 2006, 2024 and 2025, with their cameras worked out from LiDAR: the
entrance front, the windows, the bands, the brackets, the hoods over the doors, the crosses and
the pattern of the slates.

**Simplified or left out:** the slates of the pattern are larger than the real ones, the heads of
the windows are plain points, the boards have fewer battens, and the leading, the pipes and the
notice board are left out. Trees hide the lower half of both long sides. The windows there follow
the ones that can be seen.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect, span

#: The paving in front of the entrance, which is height 0 in the finished model. The ground on
#: the south side is 0.4 m lower.
DATUM = 67.15
FOOT = 66.5
#: The way the entrance front runs (degrees from east, anticlockwise).
TURN = 181.96

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#ccd0c6", 0.75),
    "batten": ("#d8dbd2", 0.75),
    "trim": ("#eeefeb", 0.65),
    "shade": ("#8d918c", 0.85),
    "glass": ("#2c3038", 0.2),
    "slate": ("#62656b", 0.7),
    "pale slate": ("#b4ae94", 0.75),
    "lead": ("#85898a", 0.65),
    "brick": ("#a98560", 0.85),
    "door": ("#6b2b28", 0.6),
    "panel": ("#dd926f", 0.6),
    "iron": ("#2c2d30", 0.5),
}

#: The ridges of the roofs: centre, height, rise per metre, half the width at the eaves.
Roof = tuple[float, float, float, float]
C = 0.53
NAVE: Roof = (C, 81.98, 1.322, 4.85)
NORTHWEST: Roof = (7.13, 77.62, 1.500, 3.45)
SOUTHWEST: Roof = (33.81, 79.78, 1.590, 3.60)
#: The gables along the aisles: the first one is larger. Those of the west side start at the third.
FIRST: Roof = (3.65, 76.20, 1.600, 2.35)
GABLES = (8.50, 12.65, 16.85, 21.05, 25.15, 29.00)
#: The walls: aisles (half width), their front and back; the chancel's two half widths and steps.
AISLE, FRONT, BACK = 8.95, 0.72, 30.75
CHANCEL, STEP, APSE = 5.30, 38.40, 4.15
#: The outer walls of the two wings, and the porch: its sides and front.
NW_WALL, SW_WALL = 12.95, 10.20
PORCH = (-3.69, 5.07, -4.35)


class _Church(Boarded):
    """Adds the parts of this church. Every piece of a wall stands on its line y = 0."""

    def boards(self, x0: float, x1: float, z0: float, z1: float, roof: Roof | None = None) -> None:
        """The upright battens over the joints of the wall's boards, up to ``z1`` or a gable."""
        n = max(1, round((x1 - x0) / 0.42))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            top = z1 if roof is None else roof[1] - roof[2] * abs(x - roof[0]) - 0.2
            if top > z0 + 0.1:
                self.strip("batten", x - 0.025, x + 0.025, z0, min(top, z1), 0.03, 0.05)

    def light(self, x: float, half: float, sill: float, spring: float, top: float, out: float, bars: int = 0) -> None:  # noqa: E501  # fmt: skip
        """The glass of one light with a pointed head."""
        mid = spring + 0.6 * (top - spring)
        self.flat("glass", [(-half, sill), (half, sill), (half, spring), (0.55 * half, mid), (0.0, top), (-0.55 * half, mid), (-half, spring)], x, out)  # noqa: E501  # fmt: skip
        for k in range(bars):
            z = spring - (spring - sill) * k / 3
            self.strip("trim", x - half, x + half, z - 0.02, z + 0.02, out + 0.015, 0.05)

    def pair(self, x: float, gap: float, half: float, sill: float, spring: float, top: float, peak: float, bars: int = 2) -> None:  # noqa: E501  # fmt: skip
        """Two lights in a white frame, whose own head rises to ``peak``."""
        w = gap + half + 0.13
        self.flat("trim", [(-w, sill - 0.08), (w, sill - 0.08), (w, spring), (0.0, peak), (-w, spring)] if peak > spring + 0.1 else rect(w, sill - 0.08, top), x, 0.045)  # noqa: E501  # fmt: skip
        for s in (-1, 1):
            self.light(x + s * gap, half, sill, spring, top, 0.06, bars)

    def bracket(self, x: float, z0: float, z1: float, out: float, half: float = 0.07) -> None:
        """A white bracket, deepest at its top."""
        self.m.prism("trim", [(0.05, z0), (0.05, z1), (-out, z1), (-out, z1 - 0.4 * (z1 - z0))], "x", x - half, x + half)  # noqa: E501  # fmt: skip

    def scallops(self, roof: Roof, z0: float, out: float, deep: float) -> None:
        """The panel of round-ended shingles in the head of a gable. ``deep`` is the depth of the
        gable's boards, which cover its edges."""
        c, ridge, rise, _ = roof
        top = ridge - deep * 0.8
        half = (top - z0) / rise
        self.m.prism("trim", [(c - half, z0), (c + half, z0), (c, top)], "y", -out, 0.3 - out)
        rows = max(2, round((top - z0) / 0.24))
        for r in range(rows - 1):
            z = z0 + 0.03 + (top - z0) * r / rows
            w = (top - z) / rise - 0.05
            n = max(1, round(2 * w / 0.36))
            self.strip("shade", c - w, c + w, z, z + 0.02, out + 0.005, 0.0)
            for k in range(1, n):
                x = c - w + 2 * w * k / n
                self.flat("shade", [(-0.07, z), (0.07, z), (0.0, z + 0.09)], x, out + 0.006, 0.0)

    def verge(self, roof: Roof, over: float, deep: float = 0.4) -> None:
        """The boards along a gable's edges, ``over`` in front of the wall."""
        c, ridge, rise, half = roof
        low = ridge - rise * half
        for s in (-1, 1):
            self.m.prism("trim", [(c + s * half, low - 0.04), (c, ridge - 0.04), (c, ridge - 0.04 - 1.25 * deep), (c + s * (half - 0.3 * deep), low - 0.8 * deep)], "y", -over - 0.02, -over + 0.12)  # noqa: E501  # fmt: skip

    def roof(self, axis: str, roof: Roof, lo: float, hi: float) -> None:
        """The two slopes of a gabled roof and the lead on its ridge."""
        c, ridge, rise, half = roof
        low = ridge - rise * half
        for s in (-1, 1):
            self.m.prism("slate", [(c, ridge), (c + s * half, low), (c + s * half, low - 0.1), (c, ridge - 0.18)], axis, lo, hi)  # noqa: E501  # fmt: skip
        self.m.prism("lead", [(c - 0.09, ridge - 0.08), (c + 0.09, ridge - 0.08), (c, ridge + 0.03)], axis, lo + 0.03, hi - 0.03)  # noqa: E501  # fmt: skip

    def block(self, axis: str, roof: Roof, walls: tuple[float, float], lo: float, hi: float, foot: float = FOOT) -> None:  # noqa: E501  # fmt: skip
        """The walls and gable of a block under ``roof``, in two convex parts."""
        c, ridge, rise, _ = roof
        for e in walls:
            z = ridge - rise * abs(e - c) - 0.14
            self.m.prism("wall", [(c, foot), (e, foot), (e, z), (c, ridge - 0.14)], axis, lo, hi)

    def gable(self, roof: Roof, wall: float, sill: float, foot: float) -> None:
        """One gable of an aisle: its boards, its two lights, the round one and the shingles."""
        c, ridge, _, half = roof
        self.boards(c - half + 0.06, c + half - 0.06, foot, ridge, (c, ridge - 0.15, *roof[2:]))
        self.pair(c, 0.33, 0.21, sill, 73.4, 73.97, 73.41)
        self.strip("trim", c - 0.45, c + 0.45, 73.3, ridge - 1.2, 0.046)
        self.flat("glass", [(0.16 * math.cos(math.pi * k / 4), ridge - 1.38 + 0.16 * math.sin(math.pi * k / 4)) for k in range(8)], c, 0.06)  # noqa: E501  # fmt: skip
        self.scallops(roof, ridge - 1.13, wall - 0.22, 0.4)
        self.verge(roof, wall, 0.34)
        for s in (-1, 1):
            self.bracket(c + s * (half - 0.32), 71.35, 72.75, 0.2, 0.05)

    def eave(self, x0: float, x1: float) -> None:
        """The edge of the roof over the apse, past the wall."""
        self.m.prism("slate", [(-0.27, 76.14), (0.05, 76.14), (0.05, 76.55), (-0.27, 76.2)], "x", x0, x1)  # noqa: E501  # fmt: skip

    def cross(self, x: float, y: float, z: float, top: float, arm: float, wheel: float) -> None:
        """An iron cross on a ridge, with a wheel of radius ``wheel`` if it has one."""
        c = top - 1.15 * arm
        self.m.rod("iron", (x, y, z), (x, y, top), 0.03, 0.03, 4)
        self.m.rod("iron", (x - arm, y, c), (x + arm, y, c), 0.03, 0.03, 4)
        for dx, z1 in ((0.0, top), (-arm, c), (arm, c)):
            self.box("iron", x + dx - 0.06, x + dx + 0.06, y - 0.035, y + 0.035, z1 - 0.07, z1)
        if wheel:
            ring = [(x + wheel * math.cos(math.pi * k / 5), y, c + wheel * math.sin(math.pi * k / 5)) for k in range(10)]  # noqa: E501  # fmt: skip
            for k in range(10):
                self.m.rod("iron", ring[k], ring[(k + 1) % 10], 0.025, 0.025, 3)

    def hooded_door(self, x: float, half: float, top: float) -> None:
        """A pair of doors up to ``top`` under a small slate roof on brackets."""
        self.strip("trim", x - half - 0.18, x + half + 0.18, FOOT, top + 0.15, 0.04)
        for s in (-1, 1):
            a, b = span(x + s * 0.02, x + s * half)
            self.strip("door", a, b, FOOT, top, 0.06)
            self.strip("panel", a + 0.13, b - 0.13, top - 1.78, top - 1.05, 0.075)
            self.light((a + b) / 2, 0.2, top - 0.75, top - 0.6, top - 0.1, 0.075)
            self.bracket(x + s * (half + 0.3), top - 1.05, top + 0.16, 0.55, 0.06)


def build() -> Model:
    w = _Church("st_marys_parnell")
    _blocks(w)
    _apse(w)
    _front_gable(w)
    _clerestory(w)
    _porch(w)
    _long_sides(w)
    _northwest_wing(w)
    _southwest_wing(w)
    _pattern(w)
    w.cross(C, -0.05, 81.9, 83.65, 0.46, 0.27)
    w.cross(C, 39.9, 81.9, 83.34, 0.38, 0.0)
    side = _Church("crosses")
    side.cross(NORTHWEST[0], -13.38, 77.5, 78.81, 0.34, 0.2)
    side.cross(SOUTHWEST[0], -10.6, 79.7, 81.12, 0.3, 0.0)
    w.put(side, 90.0, (0.0, 0.0))
    return w.m.placed(TURN, (0.0, 0.0), DATUM)


def _blocks(w: _Church) -> None:
    """The walls and roofs. They run into one another."""
    w.block("y", NAVE, (C - 4.8, C + 4.8), 0.8, STEP)
    w.block("y", NAVE, (C - 4.8, C + 4.8), 0.45, 0.9, 75.1)
    w.block("y", NAVE, (C - APSE, C + APSE), STEP - 0.1, 39.9)
    w.roof("y", NAVE, -0.2, STEP + 0.15)
    w.roof("y", (*NAVE[:3], 4.45), STEP + 0.1, 39.9)
    edge = NAVE[1] - NAVE[2] * NAVE[3]
    for s in (-1, 1):
        # An aisle. Its roof is flatter than the nave's and starts where that one ends.
        foot = edge - 0.715 * (9.42 - NAVE[3])
        w.m.prism("wall", [(C + s * 4.6, FOOT), (C + s * AISLE, FOOT), (C + s * AISLE, foot + 0.2), (C + s * 4.6, edge)], "y", FRONT, BACK)  # noqa: E501  # fmt: skip
        # Between the gables it ends at the wall. In front of them it has an eave.
        for d, y0, y1 in ((AISLE - 0.1, 1.2, 31.05), (9.42 if s > 0 else 9.1, 0.02, 1.3)):
            low = edge - 0.715 * (d - NAVE[3])
            w.m.prism("slate", [(C + s * 4.75, edge + 0.07), (C + s * d, low), (C + s * d, low - 0.1), (C + s * 4.75, edge - 0.05)], "y", y0, y1)  # noqa: E501  # fmt: skip
        # The chancel, wider than the nave's steep roof as far as the step.
        w.m.prism("wall", [(C + s * 4.6, FOOT), (C + s * CHANCEL, FOOT), (C + s * CHANCEL, 75.0), (C + s * 4.6, 75.6)], "y", BACK - 0.1, STEP)  # noqa: E501  # fmt: skip
        w.m.prism("slate", [(C + s * 4.8, edge + 0.05), (C + s * 5.55, 74.98), (C + s * 5.55, 74.88), (C + s * 4.8, edge - 0.1)], "y", 31.0, STEP + 0.25)  # noqa: E501  # fmt: skip
        for gable in _gables(s):
            y, ridge, _, half = gable
            wall = [(y - half + 0.05, 72.0), (y + half - 0.05, 72.0), (y, ridge - 0.14)]
            w.m.prism("wall", wall, "x", *span(C + s * 4.9, C + s * AISLE))
            w.roof("x", gable, *span(C + s * 4.9, C + s * 9.45))


def _gables(side: int) -> list[Roof]:
    """The gables of the east (-1) or west (1) aisle. The north-west wing takes one's place."""
    row: list[Roof] = [(y, 75.70, 1.600, 2.06) for y in GABLES]
    return [FIRST, *(row if side < 0 else row[1:])]


def _apse(w: _Church) -> None:
    """The chancel beyond the step, and its end with three faces."""
    plan = [(-APSE, 39.7), (APSE, 39.7), (APSE, 41.17), (1.62, 43.7), (-1.62, 43.7), (-APSE, 41.17)]
    w.upright("wall", [(C + x, y) for x, y in plan], FOOT, 76.3)
    points: dict[str, Point] = {"p": (C, 39.9, 81.98)}
    points |= {k: (C + x, max(y, 39.9), 76.5) for k, (x, y) in zip("fabcde", plan, strict=True)}
    w.mesh("slate", (points, "p a b,p b c,p c d,p d e,p e f"), 76.2)
    # The gables over the windows of the three faces.
    f = _Church("south face")
    _face(f, 1.62, 71.98, (0.0, 79.30, 1.62, 1.42))
    for x, spring, top in ((-0.73, 76.95, 77.42), (0.0, 77.92, 78.41), (0.73, 76.95, 77.42)):
        f.light(x, 0.21, 72.12, spring, top, 0.06, 2)
    f.strip("trim", -0.36, 0.28, 69.3, 69.8, 0.04)
    f.strip("glass", -0.28, 0.2, 69.36, 69.72, 0.05)
    w.put(f, 180.0, (C, 43.7))
    for s in (-1, 1):
        f = _Church("slanting face")
        _face(f, 1.79, 71.57, (0.0, 78.55, 1.65, 1.15))
        f.pair(0.0, 0.31, 0.21, 71.87, 76.6, 77.12, 77.75)
        ring = [(0.17 * math.cos(math.pi * k / 4), 77.38 + 0.17 * math.sin(math.pi * k / 4)) for k in range(8)]  # noqa: E501  # fmt: skip
        f.flat("glass", ring, 0.0, 0.06)
        w.put(f, 180.0 - 45.0 * s, (C + s * 2.885, 42.435))
        # The straight side between the step and the slanting face. Its x is y (west) or minus y.
        f = _Church("side of the apse")
        lo, hi = span(s * STEP, s * 41.17)
        _plain(f, lo, hi, 71.44, 76.45)
        f.eave(lo, hi)
        f.pair(s * 39.8, 0.29, 0.18, 71.52, 75.25, 75.72, 75.26)
        w.put(f, 90.0 * s, (C + s * APSE, 0.0))
        # The step itself, and the wall of the wider part.
        f = _Church("step")
        lo, hi = span(-s * APSE, -s * CHANCEL)
        _plain(f, lo, hi, 71.12, 75.0)
        w.put(f, 180.0, (C, STEP))
        f = _Church("chancel wall")
        lo, hi = span(s * (37.1 if s > 0 else 36.15), s * STEP)
        _plain(f, lo, hi, 71.12, 74.95)
        f.pair(s * 37.5, 0.0, 0.17, 71.33, 74.5, 74.97, 74.51)
        if s < 0:
            _plain(f, -36.15, -BACK, 70.62, 74.95)
            f.pair(-34.9, 0.31, 0.2, 70.75, 74.4, 74.9, 74.41)
        w.put(f, 90.0 * s, (C + s * CHANCEL, 0.0))


def _plain(f: _Church, x0: float, x1: float, band: float, top: float, window: float = 0.0) -> None:
    """A piece of the chancel's wall: brick, boards, a band at ``band`` and a frieze, which stops
    at a tall window with half width ``window`` about x = 0."""
    f.strip("brick", x0, x1, FOOT, 68.4, 0.04)
    f.strip("trim", x0, x1, 68.38, 68.5, 0.07)
    f.strip("trim", x0, x1, band - 0.16, band, 0.09)
    f.boards(x0 + 0.04, x1 - 0.04, 68.5, band - 0.16)
    for a, b in ((x0, -window), (window, x1)) if window else ((x0, x1),):
        f.strip("trim", a, b, top - 0.3, top, 0.08)
        f.boards(a + 0.04, b - 0.04, band, top - 0.3)
    f.strip("trim", x0, x0 + 0.1, 68.5, top, 0.04)
    f.strip("trim", x1 - 0.1, x1, 68.5, top, 0.04)


def _face(f: _Church, half: float, band: float, gable: Roof) -> None:
    """One face of the apse with the gable over its window."""
    _, ridge, rise, eave = gable
    _plain(f, -half, half, band, 76.45, eave - 0.2)
    f.eave(-half - 0.1, -eave + 0.1)
    f.eave(eave - 0.1, half + 0.1)
    w = eave - 0.2
    f.m.prism("wall", [(-w, 72.5), (w, 72.5), (w, ridge - rise * w - 0.14), (0.0, ridge - 0.14), (-w, ridge - rise * w - 0.14)], "y", -0.03, 1.2)  # noqa: E501  # fmt: skip
    f.strip("trim", -w, w, band, ridge - rise * w - 0.1, 0.045)
    f.flat("trim", [(-w, ridge - rise * w - 0.12), (w, ridge - rise * w - 0.12), (0.0, ridge - 0.2)], 0.0, 0.045)  # noqa: E501  # fmt: skip
    f.roof("y", gable, -0.42, 1.95)
    f.verge(gable, 0.42, 0.24)
    for s in (-1, 1):
        f.bracket(s * (half - 0.06), 74.75, 76.3, 0.15, 0.05)


def _front_gable(w: _Church) -> None:
    """The head of the entrance front. It stands out in three steps over the wall below."""
    f = _Church("front gable")
    f.boards(-4.1, -0.7, 75.4, 78.3, NAVE)
    f.boards(1.86, 5.2, 75.4, 78.3, NAVE)
    f.boards(-1.6, 2.65, 78.45, 79.2, NAVE)
    f.strip("trim", -1.95, 3.0, 78.27, 78.46, 0.16)
    f.strip("trim", -0.7, 1.84, 75.42, 78.3, 0.03)
    for a, b in ((-0.7, -0.4), (1.54, 1.84)):
        f.strip("trim", a, b, 75.42, 78.3, 0.07)
    for x, spring, top in ((-0.09, 77.05, 77.41), (0.565, 77.6, 77.96), (1.22, 77.05, 77.41)):
        f.light(x, 0.215, 75.65, spring, top, 0.06)
    for p, q in (((-0.4, 77.28), (0.57, 78.2)), ((0.57, 78.2), (1.54, 77.28))):
        f.bar("trim", p, q, 0.09, 0.08)
    for s in (-1, 1):
        for d in (2.63, 3.27, 3.93):
            top = NAVE[1] - NAVE[2] * d - 0.55
            f.bracket(C + s * d, top - 1.05, top, 0.28)
    for k in range(7):
        f.bracket(C + 0.545 * (k - 3), 78.42, 79.18, 0.4)
    f.scallops(NAVE, 79.16, 0.45, 0.45)
    f.verge(NAVE, 0.65, 0.42)
    # The beam under the gable, with a row of small blocks.
    f.box("trim", -4.25, 5.31, -0.28, 0.4, 75.08, 75.3)
    f.box("trim", -4.3, 5.36, -0.36, 0.1, 75.3, 75.42)
    for k in range(27):
        f.strip("shade", -4.12 + 0.35 * k, -3.98 + 0.35 * k, 75.0, 75.1, 0.27, 0.0)
    w.put(f, 0.0, (0.0, 0.45))


def _clerestory(w: _Church) -> None:
    """The middle of the entrance front between the porch and the gable, and the aisles' ends."""
    f = _Church("middle windows")
    f.boards(-4.2, 5.26, 70.0, 75.05)
    for x, sill in ((-3.06, 72.14), (-0.655, 72.82), (1.85, 72.82), (4.28, 72.14)):
        f.strip("trim", x - 0.75, x + 0.75, sill - 0.12, 74.45, 0.045)
        for s in (-1, 1):
            f.light(x + s * 0.32, 0.22, sill, 73.95, 74.35, 0.06)
            f.bar("trim", *(((x - 1.02, 74.1), (x, 74.87)) if s < 0 else ((x, 74.87), (x + 1.02, 74.1))), 0.09, 0.08)  # noqa: E501  # fmt: skip
            f.strip("trim", *span(x + s * 0.88, x + s * 1.06), sill + 0.6, 74.2, 0.075)
        if sill < 72.5:
            f.strip("trim", x - 1.15, x + 1.15, 71.86, 71.98, 0.12)
    for x in (-1.87, 0.6, 3.01):
        f.bracket(x, 72.94, 75.08, 0.42, 0.13)
    for x in (-4.33, 5.42):
        f.bracket(x, 73.62, 75.0, 0.42, 0.09)
    w.put(f, 0.0, (0.0, 0.8))
    edge = NAVE[1] - NAVE[2] * NAVE[3]
    f = _Church("ends of the aisles")
    for s, x in ((-1, -6.36), (1, 7.58)):
        a, b = span(C + s * 4.85, C + s * AISLE)
        slope: Roof = (C + s * 4.85, edge - 0.1, 0.715, 0.0)
        f.boards(a + 0.05, b - 0.05, 69.77, 80.0, slope)
        f.boards(a + 0.05, b - 0.05, FOOT, 69.57)
        f.strip("trim", a, b + 0.06, 69.57, 69.77, 0.1)
        # The white frame's head follows the slope of the roof.
        g = 0.72 if s < 0 else -0.72
        f.flat("trim", [(-0.7, 69.85), (0.7, 69.85), (0.7, 73.42 + 0.7 * g), (-0.7, 73.42 - 0.7 * g)], x, 0.045)  # noqa: E501  # fmt: skip
        for t in (-1, 1):
            f.light(x + t * 0.34, 0.22, 69.95, 72.6, 73.05, 0.06, 3)
        f.strip("trim", *span(C + s * AISLE, C + s * (AISLE - 0.12)), FOOT, 72.4, 0.05)
        f.bracket(C + s * (AISLE - 0.1), 71.3, 72.3, 0.4)
        d = 9.45 if s > 0 else 9.12
        low = edge - 0.715 * (d - NAVE[3])
        f.m.prism("trim", [(C + s * d, low + 0.02), (C + s * 4.4, edge + 0.35), (C + s * 4.4, edge - 0.1), (C + s * (d - 0.15), low - 0.36), (C + s * d, low - 0.36)], "y", -0.72, -0.58)  # noqa: E501  # fmt: skip
    w.put(f, 0.0, (0.0, FRONT))


def _porch(w: _Church) -> None:
    x0, x1, y0 = PORCH
    w.box("wall", x0, x1, y0, 0.9, FOOT, 70.0)
    points: dict[str, Point] = {
        "a": (x0 - 0.17, y0 - 0.42, 70.02), "b": (x1 + 0.13, y0 - 0.42, 70.02),
        "c": (x1 + 0.13, 0.85, 70.02), "d": (x0 - 0.17, 0.85, 70.02),
        "e": (-2.0, 0.85, 72.6), "f": (3.1, 0.85, 72.6),
    }  # fmt: skip
    w.mesh("slate", (points, "a b f,a f e,b c f,d a e"), 69.9)
    gable: Roof = (0.65, 72.85, 1.250, 1.48)
    w.block("y", gable, (-0.74, 2.04), -4.75, 0.7)
    w.roof("y", gable, -4.97, 0.75)
    for turn, at, lo, hi in ((0.0, (0.0, y0), x0, x1), (-90.0, (x0, 0.0), -0.75, -y0), (90.0, (x1, 0.0), y0, 0.75)):  # noqa: E501  # fmt: skip
        f = _Church("porch wall")
        f.strip("brick", lo, hi, FOOT, 67.38, 0.04)
        f.strip("trim", lo, hi, 67.37, 67.47, 0.05)
        f.strip("trim", lo, hi, 69.7, 69.88, 0.1)
        for a, b in ((lo, -0.8), (2.1, 2.4), (4.5, hi)) if turn == 0.0 else ((lo, hi),):
            f.boards(a + 0.04, b - 0.04, 67.47, 69.7)
        for x in (-3.5, -3.02, -2.54, -2.04, -1.54, -1.03, 4.9) if turn == 0.0 else ():
            f.bracket(x, 69.2, 69.82, 0.12, 0.045)
        w.put(f, turn, at)
    f = _Church("porch window")
    c = gable[0]
    f.strip("trim", -0.76, 2.06, 67.25, 70.95, 0.04)
    f.flat("trim", [(-1.42, 70.95), (1.42, 70.95), (0.0, 72.7)], c, 0.04)
    for dx, spring, top in ((-0.665, 70.78, 71.18), (0.0, 71.42, 71.85), (0.665, 70.78, 71.18)):
        f.strip("glass", c + dx - 0.24, c + dx + 0.24, 68.58, 69.59, 0.06)
        f.light(c + dx, 0.235, 69.77, spring, top, 0.06)
        for z in (68.92, 69.25, 70.1, 70.45):
            f.strip("trim", c + dx - 0.24, c + dx + 0.24, z - 0.01, z + 0.01, 0.07, 0.05)
    f.strip("trim", -0.55, 1.85, 68.29, 68.4, 0.14)
    f.strip("batten", -0.48, 1.8, 67.35, 68.25, 0.05)
    for x in (-0.05, 0.42, 0.88, 1.35):
        f.strip("trim", x - 0.05, x + 0.05, 67.33, 67.85, 0.075)
    arch = [(-0.45, 67.42), (0.0, 67.9), (c, 68.16), (1.3, 67.9), (1.75, 67.42)]
    for k in range(4):
        f.bar("trim", arch[k], arch[k + 1], 0.1, 0.1)
    f.verge(gable, 0.22, 0.3)
    for s in (-1, 1):
        f.bracket(c + s * 1.33, 69.75, 70.95, 0.2)
    w.put(f, 0.0, (0.0, -4.75))
    f = _Church("entrance")
    f.hooded_door(3.39, 0.73, 69.12)
    f.box("trim", 2.26, 4.63, -0.65, 0.1, 69.27, 69.45)
    f.m.prism("slate", [(-0.66, 69.45), (0.05, 69.45), (0.05, 69.78)], "x", 2.32, 4.57)
    w.put(f, 0.0, (0.0, y0))


def _long_sides(w: _Church) -> None:
    """The gabled sides of the aisles. In each part, x is y (west) or minus y (east)."""
    for s in (-1, 1):
        f = _Church("side of an aisle")
        lo, hi = span(s * (FRONT if s < 0 else 10.6), s * (BACK if s < 0 else 30.5))
        f.boards(lo + 0.05, hi - 0.05, FOOT, 69.25)
        for a, b in ((lo, s * GABLES[-1] - 0.9), (s * GABLES[-1] + 0.9, hi)):
            f.strip("trim", a, b, 69.25, 69.42, 0.1)
        for y, ridge, rise, half in _gables(s):
            last = y == GABLES[-1]
            f.gable((s * y, ridge, rise, half), 0.48, 71.28 if last else 69.68, 69.42)
        # The door under the last gable, with its small slate roof.
        x = s * GABLES[-1]
        f.strip("trim", x - 1.2, x + 1.2, 71.02, 71.17, 0.12)
        f.hooded_door(x, 0.72, 69.7)
        f.m.prism("slate", [(-0.88, 69.86), (0.05, 69.86), (0.05, 71.02), (0.0, 71.02), (-0.88, 69.94)], "x", x - 1.12, x + 1.12)  # noqa: E501  # fmt: skip
        for t in (-1, 1):
            f.bar("trim", (x + t * 1.12 - 0.05, 69.9), (x + t * 1.12 - 0.05, 71.0), 0.05, 0.2)
        w.put(f, 90.0 * s, (C + s * AISLE, 0.0))
    f = _Church("end of the east aisle")
    _plain(f, -C + CHANCEL, -C + AISLE, 69.42, 72.4)
    w.put(f, 180.0, (0.0, BACK))


def _northwest_wing(w: _Church) -> None:
    lo, hi = 3.7, 10.56
    c = NORTHWEST[0]
    w.block("x", NORTHWEST, (lo, hi), 5.0, NW_WALL)
    w.roof("x", NORTHWEST, 4.9, 13.35)
    f = _Church("west gable")
    f.boards(lo + 0.05, hi - 0.05, FOOT, 69.5)
    f.boards(lo + 0.05, hi - 0.05, 69.68, 72.45)
    f.boards(lo + 0.05, hi - 0.05, 72.68, 74.6, NORTHWEST)
    f.strip("trim", lo, hi, 69.5, 69.68, 0.1)
    f.strip("trim", lo - 0.1, hi + 0.1, 72.45, 72.68, 0.2)
    f.scallops(NORTHWEST, 74.6, 0.15, 0.42)
    f.verge(NORTHWEST, 0.4, 0.4)
    for k in range(7):
        f.bracket(c + 0.52 * (k - 3), 73.95, 74.6, 0.14, 0.05)
    for k in range(6):
        f.bracket(c + 1.6 * (k - 2.5) if 0 < k < 5 else c + (k - 2.5) * 1.3, 71.2, 72.45, 0.2, 0.06)
    for k in range(3):
        x = c + 1.6 * (k - 1)
        for p, q in (((x - 0.72, 71.6), (x, 72.35)), ((x, 72.35), (x + 0.72, 71.6))):
            f.bar("trim", p, q, 0.07, 0.07)
    f.strip("trim", c - 2.1, c - 1.1, 70.3, 71.5, 0.045)
    for x in (-0.31, 0.0, 0.31):
        f.light(c - 1.6 + x, 0.115, 70.42, 71.0, 71.28, 0.06)
    f.light(c + 1.6, 0.17, 70.2, 71.55, 71.97, 0.06)
    w.put(f, 90.0, (NW_WALL, 0.0))
    for turn, y, s in ((0.0, lo, 1), (180.0, hi, -1)):
        f = _Church("side of the wing")
        a, b = span(s * (C + AISLE), s * NW_WALL)
        f.boards(a + 0.05, b - 0.05, FOOT, 69.22)
        f.boards(a + 0.05, b - 0.05, 69.4, 72.1)
        f.strip("trim", a, b, 69.22, 69.4, 0.1)
        f.strip("trim", a, b, 72.08, 72.3, 0.08)
        f.strip("trim", *span(s * NW_WALL, s * (NW_WALL - 0.12)), FOOT, 72.3, 0.05)
        if s > 0:
            f.pair(11.13, 0.335, 0.2, 69.55, 71.55, 71.98, 71.56, 1)
        w.put(f, turn, (0.0, y))


def _southwest_wing(w: _Church) -> None:
    lo, hi = 30.52, 37.10
    c = SOUTHWEST[0]
    w.block("x", SOUTHWEST, (lo, hi), 5.0, SW_WALL)
    w.roof("x", SOUTHWEST, 1.6, 10.52)
    f = _Church("west gable")
    f.boards(lo + 0.05, hi - 0.05, FOOT, 69.08)
    f.boards(lo + 0.05, hi - 0.05, 69.22, 72.53)
    f.boards(lo + 0.05, hi - 0.05, 72.7, 77.3, SOUTHWEST)
    f.strip("trim", lo, hi, 69.08, 69.22, 0.08)
    f.strip("trim", lo - 0.05, hi + 0.08, 72.53, 72.7, 0.1)
    f.pair(c, 0.41, 0.3, 72.8, 76.1, 76.64, 77.3, 3)
    f.scallops(SOUTHWEST, 77.28, 0.18, 0.42)
    f.verge(SOUTHWEST, 0.32, 0.4)
    for s in (-1, 1):
        f.bracket(c + s * 0.84, 76.4, 77.28, 0.16, 0.05)
        f.bracket(c + s * 3.2, 73.0, 74.0, 0.25, 0.06)
    w.put(f, 90.0, (SW_WALL, 0.0))
    f = _Church("south side of the wing")
    a, b = -SW_WALL, -(C + CHANCEL)
    f.boards(a + 0.05, b - 0.05, FOOT, 68.88)
    f.boards(a + 0.05, b - 0.05, 69.0, 73.85)
    f.strip("trim", a, -6.75, 68.88, 69.0, 0.08)
    f.strip("trim", -6.1, b, 68.88, 69.0, 0.08)
    f.strip("trim", a, b, 73.85, 74.15, 0.08)
    f.strip("trim", a, a + 1.2, 72.23, 72.41, 0.09)
    f.strip("trim", a + 1.05, a + 1.2, 71.9, 72.41, 0.09)
    f.strip("trim", a + 1.05, b, 71.86, 72.02, 0.09)
    for x in (-9.62, -7.66):
        f.flat("trim", [(-0.38, 69.88), (0.38, 69.88), (0.38, 71.55), (0.0, 72.06), (-0.38, 71.55)], x, 0.05)  # noqa: E501  # fmt: skip
        f.light(x, 0.15, 70.2, 71.25, 71.67, 0.07)
    f.strip("trim", a, a + 0.12, FOOT, 74.0, 0.05)
    # The small door in the corner. Bushes hide it, but its slate roof shows.
    f.strip("door", -6.75, -6.1, FOOT, 69.7, 0.06)
    f.m.prism("slate", [(-0.9, 69.9), (0.05, 69.9), (0.05, 71.0), (0.0, 71.0), (-0.9, 69.98)], "x", -6.98, -5.88)  # noqa: E501  # fmt: skip
    w.put(f, 180.0, (0.0, hi))


def _slates(w: _Church, roof: Roof, side: int, x: float, z: float, points: Section, material: str = "pale slate", lift: float = 0.02) -> None:  # noqa: E501  # fmt: skip
    """A thin patch on a slope of ``roof``: the nave's west (1) or east (-1) one, or the north one
    of a wing (0). ``points`` are (along, height) from (``x``, ``z``), anticlockwise as seen from
    the west or the north."""
    c, ridge, rise, _ = roof
    v: list[Point] = []
    n = len(points)
    for a, h in points[::-1] if side < 0 else points:
        d = (ridge - z - h) / rise + lift
        v.append((c + side * d, x + a, z + h + lift) if side else (x + a, c - d, z + h + lift))
    p, q, r = (sum(t[k] for t in v) / n for k in range(3))
    v.append((p - 0.06 * side, q if side else q + 0.06, r - 0.06))
    tris = [(0, k, k + 1) for k in range(1, n - 1)] + [((k + 1) % n, k, n) for k in range(n)]
    w.m.add(material, v, tris)


def _band(w: _Church, roof: Roof, side: int, x0: float, x1: float, z0: float, z1: float) -> None:
    """A band of pale slates with a row of dark ones in it."""
    _slates(w, roof, side, (x0 + x1) / 2, z0, rect((x1 - x0) / 2, 0.0, z1 - z0))
    n = round((x1 - x0) / 0.6)
    t = (z1 - z0) / 3
    for k in range(n):
        at = x0 + (k + 0.5) * (x1 - x0) / n
        _slates(w, roof, side, at, z0 + t, rect(0.15, 0.0, t), "slate", 0.035)


def _dots(w: _Church, roof: Roof, side: int, x0: float, x1: float, z: float, half: float) -> None:
    """A row of crosses of pale slates around the height ``z``."""
    n = max(1, round((x1 - x0) / 0.77))
    for k in range(n):
        at = x0 + (k + 0.5) * (x1 - x0) / n
        _slates(w, roof, side, at, z, [(-half, 0.0), (0.0, -half), (half, 0.0), (0.0, half)])


def _pattern(w: _Church) -> None:
    """The pattern of the slates: the whole west slope of the nave, the south part of the east
    slope and the north slope of the north-west wing."""
    end, step = 37.9, 1.55
    for side, first in ((1, 0), (-1, 13)):
        start = step * first + 0.1
        for z0, z1 in ((79.62, 80.18), (78.42, 78.95), (77.25, 77.80)):
            _band(w, NAVE, side, start, end, z0, z1)
        _slates(w, NAVE, side, (start + end) / 2, 75.75, rect((end - start) / 2, 0.0, 0.22))
        _dots(w, NAVE, side, start, end, 76.68, 0.22)
        for k in range(first, 24):
            y = 0.62 + step * k
            up: Section = [(0.13, 0.0), (step / 2 + 0.13, 0.85), (step / 2 - 0.13, 0.85), (-0.13, 0.0)]  # noqa: E501  # fmt: skip
            _slates(w, NAVE, side, y, 80.75, up)
            _slates(w, NAVE, side, y + step, 80.75, [(-a, h) for a, h in up[::-1]])
            for x, z in ((0.0, 81.55), (step / 2, 80.85)):
                _slates(w, NAVE, side, y + x, z, [(-0.18, 0.0), (0.0, -0.16), (0.18, 0.0), (0.0, 0.16)])  # noqa: E501  # fmt: skip
    for z in (76.45, 74.65, 72.85):
        _dots(w, NORTHWEST, 0, 10.9, 13.2, z, 0.25)
    for z0, z1 in ((75.25, 75.84), (73.43, 74.02)):
        _band(w, NORTHWEST, 0, 10.0, 13.3, z0, z1)
    _band(w, FIRST, 0, 7.4, 9.9, 75.43, 75.97)
