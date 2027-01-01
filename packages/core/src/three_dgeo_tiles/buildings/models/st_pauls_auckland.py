# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Paul's Church, Symonds Street, Auckland (William Skinner, 1894 to 1895). The record beside
this file (``st_pauls_auckland.json``) gives the sources, the rights and the position.

Built in the church's own axes: x runs along the front, to the right (south-west) as seen from the
street, from the ridge of the nave. y runs back (south-east) from the anchor in the middle of the
nave. Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2024): every roof, parapet and gable, the crosses and the pinnacles.

**Measured in photographs** (1909 and 2025), with their cameras worked out together from LiDAR: the
front, the unfinished tower with its stair turret, the porches, the buttresses and the windows.

**Taken by likeness:** the left side has the right side's sizes. The 1909 photograph shows that its
windows and buttresses stand at the same places. The left windows of the chancel mirror the right.

**Not seen in any open photograph of today:** the left transept, the back of the chancel and the
low rooms on both sides of it. They are plain walls under the roofs that LiDAR gives.

**Simplified or left out:** the joints of the stone, most of the carving, the lead bars, the pipes
of the gutters, the hinges, the signs, the garden wall, the fence and the plants.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, span

#: The step of the doors, which is height 0 in the finished model. The ground falls about 8 m to
#: the back.
DATUM = 47.4
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN = 230.96
CENTRE = (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "basalt": ("#58453b", 0.95),
    "dark": ("#2f2826", 0.9),
    "plinth": ("#4a3933", 0.9),
    "stone": ("#d3c8b2", 0.85),
    "reveal": ("#b5a88f", 0.9),
    "weathered": ("#8c857a", 0.9),
    "render": ("#8d8375", 0.95),
    "glass": ("#23272c", 0.25),
    "tile": ("#7e7b73", 0.8),
    "slate": ("#5a586a", 0.6),
    "iron": ("#84898c", 0.55),
    "gutter": ("#2c2b2b", 0.6),
    "door": ("#7c1c22", 0.6),
    "slat": ("#a5744d", 0.8),
}

#: The lowest point of the walls, under the ground at the back.
BASE = 38.4
#: The wall of the front, and half the width of the nave and of the aisles, to the face of the wall.
WALL, NAVE, AISLE = -18.44, 6.25, 8.95
#: The string course over the plinth.
STRING = 48.6
#: The middles of the windows along the nave, and of the buttresses between them.
WINDOWS = (-15.95, -11.4, -6.7, -2.1, 2.5, 6.9)
BUTTRESSES = (-13.7, -9.05, -4.45, 0.15, 4.8)


def _arch(half: float, spring: float, apex: float, at: float = 0.0, n: int = 3) -> Section:
    """The curve of a pointed arch, from right to left."""
    rise = apex - spring
    r = (half * half + rise * rise) / (2 * half)
    end = math.asin(min(1.0, rise / r))
    side = [(half - r + r * math.cos(end * k / n), spring + r * math.sin(end * k / n)) for k in range(n + 1)]  # noqa: E501  # fmt: skip
    return [(at + x, z) for x, z in side] + [(at - x, z) for x, z in side[-2::-1]]


def _pointed(half: float, sill: float, spring: float, apex: float, at: float = 0.0, n: int = 3) -> Section:  # noqa: E501  # fmt: skip
    """An opening with a pointed top."""
    return [(at - half, sill), (at + half, sill), *_arch(half, spring, apex, at, n)]


def _round(r: float, x: float, z: float, n: int, turn: float = 0.0) -> Section:
    ring = [turn + 2 * math.pi * k / n for k in range(n)]
    return [(x + r * math.cos(a), z + r * math.sin(a)) for a in ring]


def _oval(half: float, tall: float) -> Section:
    """The small pointed oval over the middle door."""
    side = [(0.0, -tall), (0.85 * half, -0.45 * tall), (0.85 * half, 0.45 * tall)]
    return [(x, 53.25 + z) for x, z in [*side, *((-x, -z) for x, z in side)]]


class _Church(Boarded):
    """Adds the parts of this church. Every piece of a wall stands on its line y = 0."""

    def teeth(self, at: float, half: float, z0: float, z1: float, out: float, step: float = 0.44, wide: float = 0.14) -> None:  # noqa: E501  # fmt: skip
        """The ragged edges of the white stones on both sides of an opening or a corner."""
        n = max(1, round((z1 - z0) / (2 * step)))
        for k in range(n):
            z = z0 + 2 * k * step
            for s in (-1, 1):
                a, b = span(at + s * half, at + s * (half + wide))
                self.strip("stone", a, b, z, min(z + step, z1), out)

    def squares(self, at: float, z0: float, z1: float, out: float, half: float = 0.15) -> None:
        """The dark stones in the white face of a buttress."""
        if z1 - z0 < 0.3:
            return
        n = max(1, round((z1 - z0) / 0.8))
        for k in range(n):
            z = z1 - (k + 0.5) * (z1 - z0) / n
            self.strip("basalt", at - half, at + half, z - 0.15, z + 0.15, out)

    def voussoirs(self, at: float, half: float, spring: float, apex: float, out: float) -> None:
        """The ring of dark stones over an arch."""
        self.flat("dark", _pointed(half + 0.29, spring, spring + 0.01, apex + 0.3, at, 2), 0.0, out)

    def lancet(self, at: float, half: float, sill: float, spring: float, apex: float, glass: tuple[float, float, float, float], bar: float | None) -> None:  # noqa: E501  # fmt: skip
        """A narrow pointed window in white stone. ``glass`` is its half width, sill, spring and
        top, and ``bar`` the height of its crossbar."""
        self.voussoirs(at, half, spring, apex, 0.02)
        self.flat("stone", _pointed(half, sill, spring, apex, at), 0.0, 0.05)
        self.teeth(at, half, sill, spring - 0.1, 0.05)
        g, z0, s, z1 = glass
        self.flat("reveal", _pointed(g + 0.14, z0 - 0.02, s, z1 + 0.16, at), 0.0, 0.07)
        self.flat("glass", _pointed(g, z0, s, z1, at, 2), 0.0, 0.09)
        if bar is not None:
            self.strip("stone", at - g, at + g, bar - 0.06, bar + 0.06, 0.12)
        self.m.prism("weathered", [(0.0, sill - 0.14), (0.0, sill + 0.16), (-0.14, sill), (-0.14, sill - 0.14)], "x", at - g - 0.2, at + g + 0.2)  # noqa: E501  # fmt: skip

    def curve(self, material: str, at: float, inner: Section, outer: Section, y0: float, y1: float) -> None:  # noqa: E501  # fmt: skip
        """The stones of an arch, between two curves with as many points."""
        for k in range(len(inner) - 1):
            a, b, c, d = inner[k], outer[k], outer[k + 1], inner[k + 1]
            self.m.prism(material, [(at + x, z) for x, z in (a, b, c, d)], "y", y0, y1)

    def over(self, material: str, at: float, curve: Section, top: list[float], y0: float, y1: float) -> None:  # noqa: E501  # fmt: skip
        """The wall over an arch, up to a height for each point of the curve."""
        for k in range(len(curve) - 1):
            (xa, za), (xb, zb) = curve[k], curve[k + 1]
            sec = [(at + xb, zb), (at + xa, za), (at + xa, max(top[k], za + 0.02)), (at + xb, max(top[k + 1], zb + 0.02))]  # noqa: E501  # fmt: skip
            self.m.prism(material, sec, "y", y0, y1)

    def rail(self, x0: float, x1: float, z0: float, z1: float, n: int, back: float = 0.24) -> None:
        """A parapet of white stone with a row of pierced, leaf-shaped openings."""
        self.box("stone", x0, x1, 0.0, back, z0, z1)
        self.box("weathered", x0, x1, -0.07, back + 0.07, z1 - 0.13, z1)
        self.box("weathered", x0, x1, -0.07, back + 0.05, z0 - 0.16, z0)
        r = 0.31 * (z1 - z0)
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            z = (z0 + z1 - 0.13) / 2
            self.flat("dark", _round(0.8 * r, x, z, 6, 0.52), 0.0, 0.03, 0.05)

    def stump(self, half: float, top: float, stages: tuple[tuple[float, float, float], ...], foot: float, back: float = 0.5, squares: bool = True, body: str = "stone") -> None:  # noqa: E501  # fmt: skip
        """A stepped buttress, against the wall at ``back``. Its top face stands at y = 0. Each of
        ``stages`` is the top and the foot of a sloping ledge and how far its foot stands out."""
        z1, out = top, 0.0
        for t, f, lip in (*stages, (foot, foot - 0.01, 9.0)):
            self.box(body, -half, half, -out, back, f - 0.02, z1)
            if body != "stone":
                self.strip("stone", -half, half, f, z1, out + 0.015)
                self.squares(0.0, t, z1, out + 0.03, 0.17)
            if squares and body == "stone" and z1 - t > 0.3:
                self.squares(0.0, t, z1, out + 0.02)
            if lip < 9.0:
                sec: Section = [(0.1 - out, t), (-out, t), (-lip - 0.05, f), (-lip - 0.05, f - 0.08), (0.1 - out, f - 0.08)]  # noqa: E501  # fmt: skip
                self.m.prism("weathered", sec, "x", -half - 0.03, half + 0.03)
                z1, out = f, lip
        self.box("weathered", -half - 0.05, half + 0.05, -out - 0.08, back, STRING - 0.1, STRING + 0.07)  # noqa: E501  # fmt: skip
        self.box("plinth", -half - 0.04, half + 0.04, -out - 0.12, back, BASE, STRING - 0.55)


def _pinnacle(w: _Church, at: tuple[float, float], z: float, half: float, tip: float) -> None:
    """A small square pinnacle with four gablets, from ``z`` to ``tip``."""
    m = Model("pinnacle")
    m.tapered("stone", (0.0, 0.0), [(half, z), (half, z + 0.62)])
    m.tapered("weathered", (0.0, 0.0), [(half + 0.06, z + 0.6), (half + 0.04, z + 0.75), (0.13, z + 1.15)])  # noqa: E501  # fmt: skip
    m.tapered("stone", (0.0, 0.0), [(0.13, z + 1.1), (0.05, tip - 0.45)])
    m.tapered("weathered", (0.0, 0.0), [(0.05, tip - 0.5), (0.14, tip - 0.3), (0.02, tip)])
    w.put_model(m, 0.0, at)


def _wheel_cross(w: _Church, y: float, foot: float) -> None:
    """The cross with a ring on the ridge: 2.2 m tall."""
    m = Model("cross")
    m.tapered("weathered", (0.0, 0.0), [(0.42, foot - 0.5), (0.2, foot + 0.15), (0.2, foot + 0.55), (0.11, foot + 0.68), (0.1, foot + 1.15), (0.17, foot + 1.3)])  # noqa: E501  # fmt: skip
    w.put_model(m, 0.0, (0.0, y))
    z = foot + 1.72
    inner, outer = _round(0.27, 0.0, z, 8, 0.39), _round(0.39, 0.0, z, 8, 0.39)
    for k in range(8):
        j = (k + 1) % 8
        w.m.prism("weathered", [inner[k], outer[k], outer[j], inner[j]], "y", y - 0.08, y + 0.08)
    for a, b in (((-0.25, z - 0.14), (0.0, z + 0.3)), ((0.25, z - 0.14), (0.0, z + 0.3))):
        dx = 0.045
        w.m.prism("weathered", [(a[0] - dx, a[1]), (a[0] + dx, a[1]), (b[0] + dx, b[1]), (b[0] - dx, b[1])], "y", y - 0.05, y + 0.05)  # noqa: E501  # fmt: skip
    w.box("weathered", -0.26, 0.26, y - 0.05, y + 0.05, z - 0.18, z - 0.1)
    for x0, x1, z0, z1 in ((-0.52, -0.36, z - 0.09, z + 0.09), (0.36, 0.52, z - 0.09, z + 0.09), (-0.08, 0.08, z + 0.36, z + 0.5)):  # noqa: E501  # fmt: skip
        w.box("weathered", x0, x1, y - 0.09, y + 0.09, z0, z1)


def _coping(w: _Church, apex: float, slope: float, half: float, y0: float, y1: float, lower: str) -> None:  # noqa: E501  # fmt: skip
    """The two slopes of stone on a gable, in two courses."""
    for s in (-1, 1):
        for material, a, b, lip in (("weathered", 0.0, 0.3, 0.0), (lower, 0.28, 0.62, 0.05)):
            sec = [(0.0, apex - a), (s * half, apex - a - slope * half), (s * half, apex - b - slope * half), (0.0, apex - b)]  # noqa: E501  # fmt: skip
            w.m.prism(material, sec, "y", y0 + lip, y1 - lip)


def _nave(w: _Church) -> None:
    """The nave, the aisles, the chancel and their roofs."""
    w.m.prism("basalt", [(-NAVE, BASE), (NAVE, BASE), (NAVE, 57.9), (0.0, 65.55), (-NAVE, 57.9)], "y", WALL + 0.3, 9.4)  # noqa: E501  # fmt: skip
    w.m.prism("tile", [(-6.66, 57.3), (6.66, 57.3), (6.66, 57.6), (0.0, 65.82), (-6.66, 57.6)], "y", -17.95, 9.15)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        a, b = span(s * 6.6, s * 6.8)
        w.box("gutter", a, b, -17.5 if s > 0 else -12.6, 8.9, 57.36, 57.55)
        y0, y1 = (-9.0, 8.55) if s > 0 else (-12.75, 8.55)
        x0, x1 = s * (NAVE - 0.1), s * (AISLE + 0.24)
        w.m.prism("basalt", [(x0, BASE), (s * AISLE, BASE), (s * AISLE, 51.8), (x0, 54.1)], "y", y0, y1)  # noqa: E501  # fmt: skip
        w.m.prism("tile", [(x0, 54.15), (x0, 54.42), (x1, 51.87), (x1, 51.7)], "y", y0, y1)
        a, b = span(s * 9.14, s * 9.3)
        w.box("gutter", a, b, y0, y1, 51.66, 51.83)
    # the gable between the nave and the chancel
    w.m.prism("basalt", [(-5.9, 57.0), (5.9, 57.0), (5.9, 59.0), (0.0, 66.1), (-5.9, 59.0)], "y", 9.05, 9.7)  # noqa: E501  # fmt: skip
    _coping(w, 66.57, 1.2, 5.9, 8.98, 9.78, "stone")
    _wheel_cross(w, 9.4, 66.5)
    for s in (-1, 1):
        x = s * 6.25
        a, b = span(x - 0.45, x + 0.45)
        w.box("stone", a, b, 8.85, 9.75, 50.0, 56.9)
        m = Model("pinnacle")
        m.tapered("stone", (0.0, 0.0), [(0.36, 56.8), (0.36, 58.7), (0.44, 58.78), (0.44, 58.92), (0.28, 59.35)])  # noqa: E501  # fmt: skip
        m.tapered("stone", (0.0, 0.0), [(0.25, 59.3), (0.25, 60.25), (0.34, 60.33), (0.34, 60.42)], 8)  # noqa: E501  # fmt: skip
        m.tapered("weathered", (0.0, 0.0), [(0.29, 60.4), (0.06, 61.6), (0.17, 61.8), (0.03, 62.1)], 6)  # noqa: E501  # fmt: skip
        w.put_model(m, 0.0, (x, 9.25))
    _chancel(w)


def _chancel(w: _Church) -> None:
    half, end = 5.2, 21.95
    w.box("render", -half, half, 9.5, end, BASE, 59.45)
    w.m.prism("render", [(-half, 59.3), (half, 59.3), (half, 59.35), (0.0, 65.2), (-half, 59.35)], "y", end - 0.45, end)  # noqa: E501  # fmt: skip
    w.m.prism("tile", [(-4.75, 59.3), (4.75, 59.3), (4.35, 59.47), (0.0, 64.95), (-4.35, 59.47)], "y", 9.6, end - 0.3)  # noqa: E501  # fmt: skip
    _coping(w, 65.75, 1.22, half + 0.06, end - 0.55, end + 0.05, "render")
    for s in (-1, 1):
        a, b = span(s * (half - 0.3), s * (half + 0.06))
        w.box("basalt", a, b, 9.7, end - 0.1, 57.1, 59.84)
        f = _Church("chancel side")
        for at, sec in ((16.5, _pointed(0.27, 53.8, 55.4, 55.9)), (20.0, _round(0.62, 0.0, 54.9, 10))):  # noqa: E501  # fmt: skip
            f.flat("stone", [(x * 1.5, 54.9 + 1.12 * (z - 54.9)) for x, z in sec], s * at, 0.04)
            f.flat("glass", sec, s * at, 0.07)
        w.put(f, 90.0 * s, (s * half, 0.0))
    y = end - 0.25
    w.m.tapered("weathered", (0.0, y), [(0.3, 65.3), (0.1, 66.05), (0.08, 66.2)])
    w.box("weathered", -0.07, 0.07, y - 0.07, y + 0.07, 66.1, 67.07)
    w.box("weathered", -0.34, 0.34, y - 0.07, y + 0.07, 66.58, 66.72)


def _low_rooms(w: _Church) -> None:
    """The left transept and the low rooms beside the chancel. No open photograph shows them."""
    # the left transept
    w.m.prism("render", [(9.05, BASE), (15.0, BASE), (15.0, 55.5), (12.0, 58.95), (9.05, 55.5)], "x", -10.55, -5.1)  # noqa: E501  # fmt: skip
    w.m.prism("tile", [(8.9, 55.55), (15.15, 55.55), (15.15, 55.66), (12.0, 59.2), (8.9, 55.66)], "x", -10.65, -5.1)  # noqa: E501  # fmt: skip
    w.m.prism("render", [(-8.8, BASE), (-5.1, BASE), (-5.1, 52.3), (-7.15, 53.85), (-8.8, 52.3)], "y", 14.9, 16.8)  # noqa: E501  # fmt: skip
    w.m.prism("iron", [(-8.95, 52.3), (-5.1, 52.3), (-5.1, 52.5), (-7.15, 54.02), (-8.95, 52.45)], "y", 14.9, 16.9)  # noqa: E501  # fmt: skip
    # the rooms on the right
    w.m.prism("render", [(5.1, BASE), (9.8, BASE), (9.8, 51.7), (5.1, 54.0)], "y", 9.0, 14.5)
    w.m.prism("iron", [(5.1, 53.9), (5.1, 54.16), (9.95, 51.74), (9.95, 51.6)], "y", 9.0, 14.65)
    w.m.prism("render", [(5.1, BASE), (6.55, BASE), (6.55, 51.3), (5.1, 52.0)], "y", 14.4, 16.6)
    # the ends of the aisle walls, with their buttresses
    for s in (-1, 1):
        a, b = span(s * 8.8, s * 10.7)
        w.box("basalt", a, b, 8.5, 9.2, BASE, 51.95)
        a, b = span(s * 8.8, s * 10.8)
        w.box("weathered", a, b, 8.42, 9.28, 51.9, 52.05)
        for turn, at in ((0.0, (s * 9.95, 8.15)), (90.0 * s, (s * 11.05, 8.85))):
            f = _Church("buttress")
            f.stump(0.28, 51.8, ((51.0, 50.3, 0.25),), STRING, 0.45)
            w.put(f, turn, at)


def _rose(f: _Church) -> None:
    """The square frame of white stone with the rose window in it."""
    x, z = 0.0, 58.03
    f.strip("stone", -2.32, 2.32, 55.55, 60.42, 0.05)
    f.strip("basalt", -2.1, 2.1, 55.84, 60.16, 0.07)
    f.flat("stone", _round(2.22, x, z, 24), 0.0, 0.1)
    f.flat("reveal", _round(2.02, x, z, 24), 0.0, 0.12)
    f.flat("glass", _round(1.9, x, z, 24), 0.0, 0.14)
    for k in range(12):
        a, b = math.radians(30 * k), math.radians(30 * k + 15)
        ca, sa, cb, sb = math.cos(a), math.sin(a), math.cos(b), math.sin(b)
        f.flat("stone", _round(0.36, 1.3 * cb, z + 1.3 * sb, 6, b), 0.0, 0.155)
        f.flat("glass", _round(0.25, 1.28 * cb, z + 1.28 * sb, 6, b), 0.0, 0.17)
        f.bar("stone", (0.45 * ca, z + 0.45 * sa), (1.16 * ca, z + 1.16 * sa), 0.045, 0.18)
        for s in (-1, 1):
            c = a + s * math.radians(11)
            f.bar("stone", (1.5 * math.cos(c), z + 1.5 * math.sin(c)), (1.9 * ca, z + 1.9 * sa), 0.045, 0.165)  # noqa: E501  # fmt: skip
    f.flat("stone", _round(0.54, x, z, 12), 0.0, 0.19)
    f.flat("glass", _round(0.4, x, z, 10), 0.0, 0.205)
    for k in range(3):
        a = math.radians(120 * k + 30)
        line = [(0.4, 0.0), (0.33, 0.55), (0.18, 0.95), (0.0, 0.0)]
        pts = [(d * math.cos(a + t), z + d * math.sin(a + t)) for d, t in line]
        for p, q in pairwise(pts):
            f.bar("stone", p, q, 0.04, 0.22)


def _tympanum(f: _Church) -> None:
    """The white triangle over the rose, with its raised pattern."""
    f.flat("stone", [(-2.42, 60.6), (2.42, 60.6), (0.0, 63.8)], 0.0, 0.1)
    for row in range(7):
        n = 7 - row
        z = 60.75 + 0.38 * row
        for k in range(n):
            x = (k - (n - 1) / 2) * 0.51
            f.flat("reveal", [(x - 0.17, z), (x + 0.17, z), (x, z + 0.26)], 0.0, 0.13)
    for s in (-1, 1):
        sec = [(s * 2.62, 60.5), (s * 0.28, 63.72), (s * 0.28, 63.98), (s * 2.8, 60.5)]
        f.m.prism("weathered", sec, "y", -0.34, 0.1)
    f.box("weathered", -0.44, 0.4, -0.34, 0.1, 63.72, 64.02)
    f.m.prism("weathered", [(0.1, 60.3), (-0.12, 60.3), (-0.36, 60.42), (-0.1, 60.68), (0.1, 60.68)], "x", -2.5, 2.45)  # noqa: E501  # fmt: skip
    for k in range(7):
        x = -2.1 + 0.7 * k
        f.strip("dark", x - 0.1, x + 0.1, 60.2, 60.34, 0.2)


def _front(w: _Church) -> None:
    """The front of the nave, over and beside the middle porch."""
    slope = [(-5.7, BASE), (5.7, BASE), (5.7, 59.2), (0.0, 66.05), (-5.7, 59.2)]
    w.m.prism("basalt", slope, "y", WALL, WALL + 0.6)
    _coping(w, 66.57, 1.2, 5.62, WALL - 0.16, WALL + 0.72, "stone")
    _wheel_cross(w, -18.1, 66.5)
    f = _Church("front")
    _rose(f)
    _tympanum(f)
    f.lancet(-0.03, 0.34, 63.95, 64.95, 65.45, (0.1, 63.95, 64.6, 64.82), None)
    for k in range(3):
        f.strip("slat", -0.13, 0.07, 64.02 + 0.22 * k, 64.12 + 0.22 * k, 0.12)
    for x in (-4.23, 4.21):
        f.lancet(x, 0.69, 54.01, 57.47, 58.18, (0.3, 54.32, 57.3, 57.82), 55.96)
    for x in (-2.58, 2.53):
        f.box("stone", x - 0.21, x + 0.21, -0.3, 0.1, 54.6, 61.5)
        f.m.prism("weathered", [(0.1, 61.45), (-0.34, 61.45), (-0.34, 61.58), (0.0, 62.22), (0.1, 62.22)], "x", x - 0.24, x + 0.24)  # noqa: E501  # fmt: skip
        f.m.prism("stone", [(0.1, 53.9), (-0.42, 53.9), (-0.42, 54.35), (-0.28, 54.75), (0.1, 54.75)], "x", x - 0.24, x + 0.24)  # noqa: E501  # fmt: skip
    f.m.prism("weathered", [(0.1, 55.1), (-0.3, 55.1), (-0.3, 55.24), (-0.06, 55.62), (0.1, 55.62)], "x", -2.4, 2.35)  # noqa: E501  # fmt: skip
    for x in (-1.3, 1.25):
        f.flat("stone", _round(0.47, x, 54.36, 4), 0.0, 0.05)
        f.flat("reveal", _round(0.24, x, 54.36, 8), 0.0, 0.07)
    for s in (-1, 1):
        _five_lights(f, s)
    f.box("weathered", -5.9, 6.2, -0.2, 0.1, STRING - 0.08, STRING + 0.08)
    f.box("plinth", -5.9, 6.2, -0.16, 0.1, BASE, STRING - 0.55)
    w.put(f, 0.0, (0.0, WALL))
    b = _Church("buttress")
    b.stump(0.31, 57.0, ((56.66, 56.0, 0.15), (53.65, 53.23, 0.23), (49.46, 49.08, 0.31)), STRING, 0.5, True, "basalt")  # noqa: E501  # fmt: skip
    w.put(b, 0.0, (5.91, WALL - 0.42))
    _big_pinnacle(w)


def _five_lights(f: _Church, s: int) -> None:
    """The row of five narrow arches beside the middle porch, two of them glazed."""
    a, b = span(s * 2.93, s * 5.6)
    f.strip("stone", a, b, 49.3, 52.05, 0.05)
    f.box("weathered", a, b, -0.2, 0.05, 52.03, 52.2)
    f.m.prism("weathered", [(0.05, 49.15), (-0.18, 49.15), (-0.18, 49.24), (-0.03, 49.42), (0.05, 49.42)], "x", a, b)  # noqa: E501  # fmt: skip
    for k in range(5):
        x = s * (3.2 + 0.54 * k)
        f.flat("glass" if k in (1, 3) else "reveal", _pointed(0.2, 49.46, 51.1, 51.4, x, 2), 0.0, 0.08)  # noqa: E501  # fmt: skip
        for t in (-1, 1):
            f.bar("weathered", (x + t * 0.27, 51.5), (x, 51.85), 0.035, 0.1)
    f.strip("stone", s * 4.2 - 0.28, s * 4.2 + 0.28, 48.72, 49.02, 0.04)
    f.flat("dark", [(s * 4.2 - 0.13, 48.78), (s * 4.2 + 0.13, 48.78), (s * 4.2, 48.98)], 0.0, 0.06)


def _big_pinnacle(w: _Church) -> None:
    """The tall pinnacle at the right shoulder of the front."""
    at = (6.0, -18.12)
    m = Model("pinnacle")
    m.tapered("stone", (0.0, 0.0), [(0.51, 56.9), (0.51, 60.1)])
    m.tapered("weathered", (0.0, 0.0), [(0.65, 60.08), (0.65, 60.25), (0.44, 60.85)])
    m.tapered("stone", (0.0, 0.0), [(0.4, 60.8), (0.4, 62.1)], 8)
    m.tapered("weathered", (0.0, 0.0), [(0.47, 61.75), (0.5, 62.1), (0.36, 62.35), (0.08, 64.4)], 8)
    m.tapered("weathered", (0.0, 0.0), [(0.07, 64.35), (0.23, 64.62), (0.16, 64.75), (0.03, 64.95)], 6)  # noqa: E501  # fmt: skip
    w.put_model(m, 0.0, at)
    f = _Church("panel")
    f.flat("reveal", _pointed(0.23, 57.3, 59.4, 59.75), 0.0, 0.02)
    f.m.prism("weathered", [(-0.55, 56.5), (0.55, 56.5), (0.0, 57.25)], "y", -0.35, 0.05)
    w.put(f, 0.0, (at[0], at[1] - 0.51))
    w.put(f, 90.0, (at[0] + 0.51, at[1]))
    # the sloping wall from the nave down to the aisle
    w.m.prism("basalt", [(6.2, 54.0), (6.9, 54.0), (6.9, 55.9), (6.2, 56.9)], "y", -18.42, -17.95)
    w.m.prism("stone", [(6.2, 56.85), (6.2, 57.2), (7.05, 55.95), (6.95, 55.75)], "y", -18.52, -17.85)  # noqa: E501  # fmt: skip


def _right_block(w: _Church) -> None:
    """The gabled end of the right aisle, its sloping parapet and the side porch."""
    y, edge = -18.25, 10.1
    w.m.prism("basalt", [(6.1, BASE), (edge, BASE), (edge, 51.9), (9.83, 52.1), (6.95, 54.6), (6.1, 54.6)], "y", y, y + 0.55)  # noqa: E501  # fmt: skip
    w.m.prism("stone", [(6.95, 54.5), (6.95, 55.45), (9.83, 53.1), (9.83, 52.1)], "y", y - 0.03, y + 0.27)  # noqa: E501  # fmt: skip
    w.m.prism("weathered", [(6.95, 55.35), (6.95, 55.5), (9.83, 53.15), (9.83, 53.0)], "y", y - 0.1, y + 0.34)  # noqa: E501  # fmt: skip
    w.m.prism("weathered", [(6.95, 54.42), (6.95, 54.58), (9.83, 52.18), (9.83, 52.02)], "y", y - 0.1, y + 0.1)  # noqa: E501  # fmt: skip
    f = _Church("aisle front")
    for k in range(8):
        x, z = 7.2 + 0.325 * k, 54.77 - 0.277 * k
        f.flat("dark", _round(0.15, x, z, 6, 0.5), 0.0, 0.05, 0.05)
    x = 7.96
    f.strip("stone", x - 0.64, x + 0.64, 49.13, 52.11, 0.05)
    f.teeth(x, 0.64, 49.13, 51.0, 0.05)
    f.box("weathered", x - 0.68, x + 0.68, -0.14, 0.05, 51.98, 52.12)
    f.flat("reveal", _pointed(0.4, 49.4, 51.5, 51.88, x), 0.0, 0.07)
    f.flat("glass", _pointed(0.26, 49.42, 51.3, 51.7, x), 0.0, 0.09)
    f.strip("stone", edge - 0.32, edge + 0.01, STRING, 51.9, 0.03)
    f.teeth(edge - 0.32, 0.0, STRING, 51.8, 0.03, 0.44, 0.16)
    f.box("weathered", 6.2, edge + 0.2, -0.2, 0.05, STRING - 0.08, STRING + 0.08)
    f.box("plinth", 6.2, edge + 0.16, -0.16, 0.05, BASE, STRING - 0.55)
    w.put(f, 0.0, (0.0, y))
    _pinnacle(w, (9.98, -18.1), 52.6, 0.25, 55.02)
    w.box("stone", 9.73, 10.24, -18.38, -17.85, 51.8, 52.65)
    # the gable on the side, and the slate roof behind it
    ridge, apex = -15.35, 55.35
    w.m.prism("basalt", [(-18.2, BASE), (-12.3, BASE), (-12.3, 51.95), (-12.9, 52.3), (ridge, 54.95), (-17.75, 52.3), (-18.2, 51.95)], "x", 6.1, edge)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        for material, a, b, lip in (("weathered", 0.0, 0.2, 0.0), ("stone", 0.18, 0.42, 0.06)):
            sec = [(ridge, apex - a), (ridge + s * 2.5, apex - a - 2.85), (ridge + s * 2.5, apex - b - 2.85), (ridge, apex - b)]  # noqa: E501  # fmt: skip
            w.m.prism(material, sec, "x", edge - 0.55 + lip, edge + 0.14 - lip)
    w.m.prism("slate", [(-17.75, 52.6), (-12.9, 52.6), (-12.9, 53.0), (ridge, 55.15), (-17.75, 53.05)], "x", 6.1, edge - 0.5)  # noqa: E501  # fmt: skip
    w.m.tapered("stone", (edge - 0.2, ridge), [(0.16, 55.2), (0.16, 55.55), (0.08, 55.65), (0.07, 56.0)])  # noqa: E501  # fmt: skip
    w.box("stone", edge - 0.27, edge - 0.13, ridge - 0.07, ridge + 0.07, 55.9, 56.95)
    w.box("stone", edge - 0.27, edge - 0.13, ridge - 0.28, ridge + 0.28, 56.45, 56.62)
    g = _Church("side window")
    g.voussoirs(0.0, 1.02, 51.65, 53.1, 0.02)
    g.flat("stone", _pointed(1.02, 49.15, 51.65, 53.1), 0.0, 0.05)
    g.teeth(0.0, 1.02, 49.15, 51.5, 0.05)
    g.flat("reveal", _pointed(0.72, 49.4, 51.65, 52.8), 0.0, 0.07)
    for s in (-1, 1):
        g.flat("glass", _pointed(0.24, 49.45, 51.5, 51.95, s * 0.3, 2), 0.0, 0.1)
    g.flat("glass", _round(0.2, 0.0, 52.3, 8), 0.0, 0.1)
    g.box("weathered", -2.9, 2.5, -0.18, 0.05, STRING - 0.08, STRING + 0.08)
    g.box("plinth", -2.9, 2.5, -0.14, 0.05, BASE, STRING - 0.55)
    g.strip("stone", -2.86, -2.55, STRING, 51.9, 0.03)
    g.teeth(-2.55, 0.0, STRING, 51.8, 0.03, 0.44, 0.16)
    w.put(g, 90.0, (edge, ridge + 0.05))
    # the low roof behind the gable, up to the stone edge at its end
    w.m.prism("basalt", [(6.1, BASE), (9.95, BASE), (9.95, 51.9), (6.1, 54.8)], "y", -13.2, -8.85)
    w.m.prism("slate", [(6.1, 54.8), (6.1, 55.15), (9.9, 52.13), (9.9, 51.9)], "y", -14.0, -9.2)
    w.m.prism("weathered", [(6.3, 54.9), (6.3, 55.5), (9.45, 52.95), (9.45, 52.4)], "y", -9.3, -8.8)
    _side_porch(w)


def _side_porch(w: _Church) -> None:
    y0, y1, face = -12.55, -8.75, 10.62
    w.box("basalt", 9.9, face, y0, y1, BASE, 52.05)
    f = _Church("side porch")
    half = (y1 - y0) / 2
    f.rail(-half + 0.5, half - 0.5, 52.16, 52.9, 5)
    f.box("weathered", -half - 0.1, half + 0.1, -0.14, 0.72, 51.9, 52.08)
    at = 0.2
    f.voussoirs(at, 0.9, 50.3, 51.72, 0.02)
    f.flat("stone", _pointed(0.9, 47.3, 50.3, 51.72, at), 0.0, 0.05)
    f.flat("reveal", _pointed(0.72, 47.3, 50.3, 51.5, at), 0.0, 0.07)
    f.flat("door", _pointed(0.56, 47.3, 50.3, 51.25, at), 0.0, 0.09)
    for s in (-1, 1):
        b = _Church("buttress")
        b.stump(0.29, 51.85, ((51.8, 51.35, 0.16), (49.8, 49.4, 0.26)), STRING, 0.4, False)
        f.put(b, 0.0, (s * (half - 0.28), -0.12))
        tip = 55.05 if s < 0 else 54.55
        _pinnacle(f, (s * (half - 0.28), 0.1), tip - 2.1, 0.2, tip)
        f.box("stone", *span(s * (half - 0.5), s * (half - 0.06)), -0.12, 0.3, 52.05, tip - 2.05)
    w.put(f, 90.0, (face, (y0 + y1) / 2))


def _middle_porch(w: _Church) -> None:
    """The gabled porch of the middle door."""
    at, y = -0.21, -20.3
    half, spring, apex = 1.58, 50.3, 52.28
    rim = _arch(half, spring, apex)
    top = [max(52.5, 54.7 - 1.97 * abs(x)) for x, _ in rim]
    w.over("basalt", at, rim, top, y, y + 0.55)
    w.curve("dark", at, rim, _arch(half + 0.25, spring, apex + 0.28), y - 0.02, y + 0.3)
    halves = (1.58, 1.37, 1.16, 0.95)
    for k in range(3):
        outer = _arch(halves[k], spring, apex - 0.22 * k)
        inner = _arch(halves[k + 1], spring, apex - 0.22 * (k + 1))
        front = y - 0.03 + 0.13 * k
        w.curve("stone", at, inner, outer, front, y + 0.55)
        for s in (-1, 1):
            a, b = span(at + s * halves[k + 1], at + s * halves[k])
            w.box("stone", a, b, front, y + 0.55, STRING, spring)
    for s in (-1, 1):
        a, b = span(at + s * half, at + s * 2.35)
        w.box("basalt", a, b, y, y + 0.55, BASE, 52.5)
        a, b = span(at + s * 0.95, at + s * 1.75)
        w.box("plinth", a, b, y - 0.14, y + 0.55, BASE, STRING)
        m = Model("column")
        m.tapered("stone", (0.0, 0.0), [(0.12, STRING), (0.08, 48.9), (0.08, 50.0), (0.15, 50.3)], 6)  # noqa: E501  # fmt: skip
        w.put_model(m, 0.0, (at + s * 1.3, y - 0.02))
    w.box("plinth", at - 1.0, at + 1.0, y - 0.1, y + 0.6, BASE, DATUM)
    w.box("basalt", at - 2.35, at + 2.35, y + 0.54, WALL + 0.05, BASE, 52.5)
    d = _Church("door")
    d.flat("door", _pointed(0.98, DATUM, spring, 51.62), 0.0, 0.02)
    d.strip("dark", -0.015, 0.015, DATUM, 51.5, 0.03)
    for s in (-1, 1):
        for z in (47.95, 50.0):
            a, b = span(s * 0.25, s * 0.95)
            d.strip("dark", a, b, z - 0.04, z + 0.04, 0.035)
    w.put(d, 0.0, (at, y + 0.5))
    # the gable
    for s in (-1, 1):
        for material, a, b, lip in (("weathered", 0.0, 0.22, 0.0), ("stone", 0.2, 0.46, 0.05)):
            sec = [(at, 55.2 - a), (at + s * 2.28, 50.7 - a), (at + s * 2.28, 50.7 - b), (at, 55.2 - b)]  # noqa: E501  # fmt: skip
            w.m.prism(material, sec, "y", y - 0.14 + lip, y + 0.1)
        sec = [(at, 55.2), (at + s * 1.25, 52.73), (at + s * 1.25, 52.4), (at, 54.6)]
        w.m.prism("weathered", sec, "y", y + 0.05, y + 0.75)
    w.m.tapered("stone", (at, y + 0.15), [(0.14, 55.0), (0.14, 55.35), (0.07, 55.45)])
    w.box("stone", at - 0.05, at + 0.05, y + 0.1, y + 0.2, 55.4, 56.12)
    w.box("stone", at - 0.24, at + 0.24, y + 0.1, y + 0.2, 55.8, 55.92)
    f = _Church("gable")
    f.flat("stone", _oval(0.26, 0.41), 0.0, 0.04)
    f.flat("reveal", _oval(0.17, 0.29), 0.0, 0.06)
    w.put(f, 0.0, (at, y))
    # the roof, the parapets, the corner buttresses and their pinnacles
    w.m.prism("slate", [(y + 0.5, 52.4), (WALL + 0.05, 52.4), (WALL + 0.05, 53.9), (y + 0.5, 52.65)], "x", at - 2.2, at + 2.2)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        r = _Church("rail")
        r.rail(0.95, 2.2, 52.65, 53.38, 2)
        if s < 0:
            r = _Church("rail")
            r.rail(-2.2, -0.95, 52.65, 53.38, 2)
        w.put(r, 0.0, (at, y + 0.1))
        a, b = span(at + s * 2.25, at + s * 2.5)
        w.m.prism("stone", [(y + 0.3, 52.55), (WALL, 53.9), (WALL, 54.85), (y + 0.3, 53.3)], "x", a, b)  # noqa: E501  # fmt: skip
        w.m.prism("basalt", [(y + 0.3, 52.3), (WALL, 52.3), (WALL, 54.0), (y + 0.3, 52.6)], "x", a + 0.03, b - 0.03)  # noqa: E501  # fmt: skip
        a, b = span(at + s * 2.2, at + s * 2.56)
        w.m.prism("weathered", [(y + 0.3, 53.28), (WALL, 54.83), (WALL, 54.98), (y + 0.3, 53.43)], "x", a, b)  # noqa: E501  # fmt: skip
        x = at + s * 2.56
        b_ = _Church("buttress")
        b_.stump(0.26, 52.45, ((52.35, 51.95, 0.1), (49.44, 49.07, 0.2)), STRING, 0.5, False)
        for side in (-1, 1):
            for k in range(3):
                z = 49.85 + 0.66 * k + (0.33 if side > 0 else 0.0)
                b_.strip("basalt", side * 0.12 - 0.05, side * 0.12 + 0.05, z, z + 0.2, 0.12)
        w.put(b_, 0.0, (x, y - 0.3))
        w.put(b_, 90.0 * s, (at + s * 2.75, y + 0.3))
        _pinnacle(w, (x, y + 0.02), 52.72, 0.21, 55.0)
        w.box("stone", x - 0.24, x + 0.24, y - 0.22, y + 0.26, 52.4, 52.78)
        g = _Church("side light")
        g.lancet(-s * 0.35, 0.3, 49.5, 51.0, 51.5, (0.12, 49.7, 51.0, 51.3), None)
        w.put(g, 90.0 * s, (at + s * 2.35, -19.1))


def _tower(w: _Church) -> None:
    """The unfinished tower: its deep doorway, its buttresses and its flat roof."""
    x0, x1, y0, y1 = -11.2, -5.95, -18.5, -12.65
    at, inner_y = -8.75, -17.55
    spring = 50.35
    halves = (2.15, 1.82, 1.49, 1.16, 0.82)
    tops = (53.06, 52.72, 52.38, 52.05, 51.71)
    rim = _arch(halves[0], spring, tops[0])
    w.box("basalt", x0, x1, inner_y, y1, BASE, 57.85)
    w.over("basalt", at, rim, [57.85] * len(rim), y0, inner_y + 0.05)
    w.box("basalt", x0, at - halves[0], y0, inner_y + 0.05, BASE, 57.85)
    w.box("basalt", at + halves[0], x1, y0, inner_y + 0.05, BASE, 57.85)
    gable = [max(53.3, 56.3 - 1.87 * abs(x)) for x, _ in rim]
    w.over("basalt", at, rim, gable, -19.05, y0 + 0.05)
    w.curve("dark", at, rim, _arch(halves[0] + 0.2, spring, tops[0] + 0.3), -19.07, -18.8)
    for k in range(4):
        outer = _arch(halves[k], spring, tops[k])
        inner = _arch(halves[k + 1], spring, tops[k + 1])
        front = -19.02 + 0.34 * k
        w.curve("stone" if k % 2 == 0 else "reveal", at, inner, outer, front, inner_y + 0.05)
        for s in (-1, 1):
            a, b = span(at + s * halves[k + 1], at + s * halves[k])
            w.box("reveal", a, b, front + 0.2, inner_y + 0.05, 48.75, spring)
            w.box("stone", a - 0.03, b + 0.03, front - 0.04, inner_y + 0.05, 50.17, spring + 0.06)
            if k % 2 == 0:
                a, b = span(at + s * halves[k + 2], at + s * halves[k])
                w.box("plinth", a, b, front - 0.08, inner_y + 0.05, BASE, 48.75)
            m = Model("column")
            m.tapered("stone", (0.0, 0.0), [(0.13, 48.73), (0.08, 48.95), (0.08, 50.2)], 6)
            w.put_model(m, 0.0, (at + s * (halves[k] - 0.17), front + 0.1))
    w.box("plinth", at - 0.85, at + 0.85, -19.0, inner_y + 0.05, BASE, DATUM)
    d = _Church("door")
    d.flat("door", _pointed(0.84, DATUM, spring, 51.7), 0.0, 0.02)
    d.strip("dark", -0.015, 0.015, DATUM, 51.5, 0.03)
    w.put(d, 0.0, (at, inner_y))
    # the gable of the doorway
    for s in (-1, 1):
        for material, a, b, lip in (("weathered", 0.0, 0.2, 0.0), ("stone", 0.18, 0.42, 0.05)):
            sec = [(at, 56.66 - a), (at + s * 1.86, 53.2 - a), (at + s * 1.86, 53.2 - b), (at, 56.66 - b)]  # noqa: E501  # fmt: skip
            w.m.prism(material, sec, "y", -19.18 + lip, -18.45)
        a, b = span(at + s * 1.8, at + s * 2.2)
        w.box("weathered", a, b, -19.18, -18.45, 53.2, 53.36)
    w.m.tapered("stone", (at, -19.0), [(0.13, 56.5), (0.13, 56.95), (0.07, 57.05), (0.06, 57.4)])
    w.box("stone", at - 0.06, at + 0.06, -19.06, -18.94, 57.3, 57.85)
    w.box("stone", at - 0.2, at + 0.2, -19.06, -18.94, 57.5, 57.64)
    g = _Church("diamond")
    g.flat("stone", [(0.0, 53.65), (0.53, 54.58), (0.0, 55.51), (-0.53, 54.58)], 0.0, 0.04)
    g.flat("reveal", [(0.0, 53.95), (0.36, 54.58), (0.0, 55.21), (-0.36, 54.58)], 0.0, 0.06)
    w.put(g, 0.0, (at, -19.05))
    f = _Church("tower front")
    for x in (-1.45, 1.52):
        f.lancet(x, 0.42, 54.85, 56.15, 56.6, (0.15, 55.0, 56.1, 56.35), None)
    w.put(f, 0.0, (at, y0))
    # the top
    w.box("iron", x0 + 0.1, x1 + 0.3, y0 + 0.1, y1 - 0.1, 57.8, 57.87)
    for a, b, c, e in ((x0, x1, y0, y0 + 0.35), (x0, x1 - 0.3, y1 - 0.4, y1), (x0, x0 + 0.4, y0, y1)):  # noqa: E501  # fmt: skip
        w.box("basalt", a, b, c, e, 57.8, 58.1)
        w.box("weathered", a - 0.05, b, c - 0.05, e + 0.05, 58.08, 58.2)
    _tower_buttresses(w)
    _turret(w)


def _tower_buttresses(w: _Church) -> None:
    ledges = ((57.3, 57.2, 0.02), (53.73, 53.23, 0.12), (49.53, 49.12, 0.24))
    plain = _Church("buttress")
    plain.stump(0.36, 57.35, ledges, STRING, 0.9, True, "basalt")
    plain.m.prism("weathered", [(0.9, 57.3), (-0.05, 57.3), (-0.05, 57.4), (0.3, 57.9), (0.9, 57.9)], "x", -0.39, 0.39)  # noqa: E501  # fmt: skip
    w.put(plain, 0.0, (-11.37, -18.95))
    w.put(plain, 0.0, (-6.15, -18.95))
    w.put(plain, -90.0, (-12.28, -17.95))
    w.put(plain, -90.0, (-12.28, -12.95))
    w.put(plain, 180.0, (-11.05, -11.55))
    # the right corner, which goes on up to the gable of the nave
    w.box("stone", -6.53, -5.78, -18.6, -17.8, 57.8, 59.85)
    f = _Church("corner")
    f.squares(0.0, 58.0, 59.8, 0.02)
    w.put(f, 0.0, (-6.15, -18.6))
    w.box("weathered", -6.6, -5.7, -18.68, -17.72, 59.83, 59.98)
    w.m.prism("basalt", [(-7.3, 57.8), (-6.5, 57.8), (-6.5, 59.1), (-7.25, 57.9)], "y", -18.5, -18.0)  # noqa: E501  # fmt: skip
    w.m.prism("stone", [(-7.45, 57.8), (-7.2, 57.8), (-6.5, 59.0), (-6.5, 59.35)], "y", -18.54, -17.96)  # noqa: E501  # fmt: skip


def _turret(w: _Church) -> None:
    """The eight-sided stair turret on the left of the tower."""
    cx, cy, r = -10.93, -15.06, 1.57
    m = Model("turret")
    m.tapered("basalt", (0.0, 0.0), [(r, BASE), (r, 56.75)], 8)
    m.tapered("plinth", (0.0, 0.0), [(r + 0.14, BASE), (r + 0.14, STRING - 0.55)], 8)
    for z0, z1, out in ((STRING - 0.08, STRING + 0.08, 0.16), (53.4, 53.68, 0.1), (56.7, 56.85, 0.1)):  # noqa: E501  # fmt: skip
        m.tapered("weathered", (0.0, 0.0), [(r + out, z0), (r + out, z1)], 8)
    m.tapered("stone", (0.0, 0.0), [(r + 0.05, 56.3), (r + 0.05, 56.72)], 8)
    m.tapered("stone", (0.0, 0.0), [(r + 0.04, 56.8), (r + 0.04, 57.85)], 8)
    m.tapered("weathered", (0.0, 0.0), [(r + 0.1, 57.83), (r + 0.1, 57.95), (r - 0.2, 58.25)], 8)
    for k in range(5):  # a thin shaft at each corner that can be seen
        a = math.radians(112.5 + 45 * k)
        x, y = 1.7 * math.cos(a), 1.7 * math.sin(a)
        m.rod("stone", (x, y, 53.6), (x, y, 56.4), 0.09, 0.09, 6)
    w.put_model(m, 0.0, (cx, cy))
    for turn, low in ((-90.0, 51.0), (-45.0, 49.9), (-135.0, 50.4)):
        f = _Church("turret face")
        f.lancet(0.0, 0.36, 53.85, 55.3, 55.75, (0.17, 53.95, 55.2, 55.45), None)
        f.flat("stone", _pointed(0.32, low - 0.45, low + 0.5, low + 0.8), 0.0, 0.05)
        f.flat("glass", _pointed(0.15, low - 0.3, low + 0.45, low + 0.62, 0.0, 2), 0.0, 0.07)
        for x in (-0.3, 0.3):
            f.flat("dark", _pointed(0.2, 56.25, 56.38, 56.55, x, 2), 0.0, 0.07)
        if turn == -90.0:
            f.flat("weathered", _round(0.4, 0.0, 57.35, 10), 0.0, 0.07)
            f.flat("dark", _round(0.2, 0.0, 57.35, 8), 0.0, 0.1)
            f.m.prism("weathered", [(-0.65, 57.9), (0.65, 57.9), (0.0, 58.6)], "y", -0.08, 1.3)
        else:
            for x in (-0.4, 0.1, 0.5):
                f.strip("dark", x - 0.08, x + 0.08, 57.45, 57.75, 0.06)
        a = math.radians(turn)
        w.put(f, turn, (cx + r * math.sin(a), cy - r * math.cos(a)))


def _side(s: int) -> _Church:
    """A long side of the church, as seen from outside. y = 0 is the wall of the nave. The right
    side is ``s`` = 1."""
    w = _Church("side")
    out = AISLE - NAVE
    upper = [y for y in WINDOWS if s > 0 or y > -12]
    piers = [y for y in BUTTRESSES if s > 0 or y > -12]
    top = _Church("upper buttress")
    top.box("stone", -0.31, 0.31, 0.05, 0.4, 56.9, 57.42)
    top.stump(0.31, 57.0, ((56.98, 56.6, 0.08), (55.0, 54.6, 0.16)), 53.9, 0.4)
    del top.m.solids[-2:]  # no plinth up here
    for y in piers:
        w.put(top, 0.0, (s * y, -0.3))
    ends = (-17.6, 8.85) if s > 0 else (-12.6, 8.85)
    a, b = span(s * ends[0], s * ends[1])
    w.box("stone", a, b, -0.1, 0.05, 57.24, 57.4)
    a, b = span(s * (ends[0] if s < 0 else -17.8), s * ends[1])
    w.m.prism("weathered", [(0.05, 54.05), (-0.13, 54.05), (-0.13, 54.22), (0.0, 54.34), (0.05, 54.34)], "x", a, b)  # noqa: E501  # fmt: skip
    for y in upper:
        _clerestory(w, s * y)
        for k in range(4):
            x = s * y + 0.92 * (k - 1.5)
            if s * x > ends[0]:
                w.m.prism("stone", [(0.05, 56.98), (-0.08, 56.98), (-0.27, 57.26), (0.05, 57.26)], "x", x - 0.1, x + 0.1)  # noqa: E501  # fmt: skip
    low = _Church("aisle")
    start = -8.8 if s > 0 else -12.6
    pier = _Church("lower buttress")
    pier.box("stone", -0.28, 0.28, 0.05, 0.4, 50.9, 51.72)
    pier.stump(0.28, 50.95, ((50.94, 50.2, 0.25),), STRING, 0.45)
    for y in BUTTRESSES[1:]:
        if y > start:
            low.put(pier, 0.0, (s * y, -0.3))
    for y in WINDOWS[2:]:
        _aisle_window(low, s * y)
    a, b = span(s * start, s * 8.5)
    low.box("stone", a, b, -0.1, 0.05, 51.5, 51.7)
    low.box("weathered", a, b, -0.18, 0.05, STRING - 0.08, STRING + 0.08)
    low.box("plinth", a, b, -0.14, 0.05, BASE, STRING - 0.9)
    if s < 0:  # the windows of the basement, seen in 1909
        for y in (2.1, 6.6):
            low.strip("stone", s * y - 0.95, s * y + 0.95, 45.4, 46.7, 0.17)
            low.strip("glass", s * y - 0.75, s * y + 0.75, 45.5, 46.5, 0.19)
    w.put(low, 0.0, (0.0, -out))
    return w


def _clerestory(w: _Church, x: float) -> None:
    """A wide pointed window of three lights, high in the wall of the nave."""
    w.voussoirs(x, 1.02, 55.45, 56.72, 0.02)
    w.flat("stone", _pointed(1.02, 54.36, 55.45, 56.72, x), 0.0, 0.05)
    w.teeth(x, 1.02, 54.4, 55.0, 0.05)
    w.flat("reveal", _pointed(0.82, 54.48, 55.45, 56.5, x), 0.0, 0.07)
    w.flat("stone", _pointed(0.72, 54.48, 55.45, 56.36, x), 0.0, 0.09)
    w.flat("glass", _pointed(0.23, 54.52, 55.95, 56.26, x, 2), 0.0, 0.11)
    for s in (-1, 1):
        w.flat("glass", _pointed(0.17, 54.52, 55.22, 55.45, x + s * 0.48, 2), 0.0, 0.11)
        w.flat("glass", [(x + s * 0.32, 55.58), (x + s * 0.55, 55.58), (x + s * 0.32, 56.02)][::s], 0.0, 0.11)  # noqa: E501  # fmt: skip


def _aisle_window(w: _Church, x: float) -> None:
    """A square-headed window of two lights in the aisle."""
    w.strip("stone", x - 0.8, x + 0.8, 49.55, 51.42, 0.05)
    w.teeth(x, 0.8, 49.55, 50.9, 0.05, 0.5)
    w.box("stone", x - 0.84, x + 0.84, -0.14, 0.05, 51.32, 51.46)
    for s in (-1, 1):
        a, b = span(x + s * 0.8, x + s * 1.0)
        w.strip("stone", a, b, 50.98, 51.16, 0.12)
        w.strip("stone", x + s * 1.4 - 0.17, x + s * 1.4 + 0.17, 51.12, 51.46, 0.04)
        w.flat("dark", _round(0.11, x + s * 1.4, 51.29, 4), 0.0, 0.06)
    w.strip("reveal", x - 0.58, x + 0.58, 49.75, 51.25, 0.07)
    for s in (-1, 1):
        w.flat("glass", _pointed(0.21, 49.8, 50.85, 51.12, x + s * 0.27, 2), 0.0, 0.1)
    w.m.prism("weathered", [(0.05, 49.4), (-0.14, 49.4), (-0.14, 49.5), (0.0, 49.7), (0.05, 49.7)], "x", x - 0.84, x + 0.84)  # noqa: E501  # fmt: skip
    w.strip("stone", x - 0.24, x + 0.24, 48.78, 49.12, 0.04)
    w.flat("dark", [(x - 0.12, 48.84), (x + 0.12, 48.84), (x, 49.06)], 0.0, 0.06)


def build() -> Model:
    """The whole church."""
    w = _Church("st_pauls_auckland")
    _nave(w)
    _low_rooms(w)
    _front(w)
    _right_block(w)
    _middle_porch(w)
    _tower(w)
    for s in (-1, 1):
        w.put(_side(s), 90.0 * s, (s * NAVE, 0.0))
    return w.m.placed(TURN, CENTRE, DATUM)
