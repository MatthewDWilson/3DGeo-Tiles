# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Basilica of the Sacred Heart, Timaru (Francis Petre, 1910 to 1911). The record beside this
file (``sacred_heart_timaru.json``) gives the sources, the rights and the position.

Built in the church's own axes: x runs along the front, to the right (north) as seen from the
street, from the middle of the nave. y runs back from the street (west), from a point near the
middle of the church. Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (November 2020): every roof, the domes, the drum, the two low blocks and
the low ring at the back, and the middle of each part.

**Measured in photographs** (2012 to 2026), with their cameras worked out from LiDAR: the widths of
the towers, the drum and the porch, and every window, band and course of the front, the towers,
the north side and the drum.

**Taken by likeness:** the south side, as the mirror of the north side. One photograph shows that
its transept and side porch are the same.

**Not seen in any open photograph:** the back. Its shape is LiDAR's, and its walls are left plain.

**Simplified or left out:** the lead bars of the windows, carving, the small teeth under the lower
cornices, the drain pipes, the fence and the gates.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, rect

#: The ground at the foot of the towers, which is height 0 in the finished model. The street is
#: about 1 m lower, and the ground at the back about 0.5 m higher.
DATUM = 20.6
FOOT = 18.6
#: The way the front runs (degrees from east, anticlockwise).
TURN = 90.9

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#ddd5c3", 0.85),
    "joint": ("#a89f8c", 0.95),
    "brick": ("#94493a", 0.9),
    "tile": ("#a8553c", 0.85),
    "copper": ("#8dbfae", 0.65),
    "rib": ("#55786c", 0.7),
    "plinth": ("#56666f", 0.8),
    "louvre": ("#7c4a43", 0.8),
    "dark": ("#2a1f1e", 0.9),
    "door": ("#4a201f", 0.7),
    "glass": ("#26332f", 0.25),
}

#: The middle of the towers, half their width, and how far their middle parts lie back.
TOWER_X, TOWER_Y, TOWER, DEEP = 9.2, -20.83, 3.17, 0.4
#: Half the nave's width, the length and place of the transept, and half its width.
NAVE, TRANSEPT, CROSSING, ARM = 7.4, 15.4, 4.15, 7.5
#: The height of the main cornice and of the ridges.
EAVE, RIDGE = 34.5, 38.82
#: Half the width of the drum's walls, and the middle of the dome.
DRUM, DOME_Y = 6.35, 4.0
#: The height of one course of stone on the corners.
COURSE = 0.64


def _spandrel(half: float, spring: float, top: float, steps: int = 5) -> list[Section]:
    """The two halves of a wall over a round arch."""
    out: list[Section] = []
    for s in (-1, 1):
        ring = [(s * half * math.cos(math.pi / 2 * k / steps),
                 spring + half * math.sin(math.pi / 2 * k / steps))
                for k in range(steps + 1)]  # fmt: skip
        out.append([(s * half, top), *ring, (0.0, top)])
    return out


class _Church(Front):
    """Adds the parts of this church. Every part of a wall stands on its line y = 0."""

    def light(self, at: float, half: float, sill: float, top: float, frame: float, out: float) -> None:  # noqa: E501  # fmt: skip
        """A window with a round top, in a stone surround ``frame`` wide."""
        spring = top - half
        if frame:
            self.on("stone", arched(half + frame, sill - 0.1, spring, 5), at, out)
        self.on("glass", arched(half, sill, spring, 5), at, out + 0.03)

    def impost(self, x0: float, x1: float, z: float, out: float) -> None:
        self.band("stone", x0, x1, z - 0.3, z, out, 0.3)

    def courses(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, sides: str) -> None:  # noqa: E501  # fmt: skip
        """The joints between the courses of a stone corner: on both of its outer sides, or only
        on the one across ``x`` or ``y`` (in front, or to the right for a positive ``x1``)."""
        a0, a1, b0, b1 = x0 - 0.012, x1 + 0.012, y0 - 0.012, y1 + 0.012
        for k in range(1, math.ceil((z1 - z0) / COURSE - 0.2)):
            z = z0 + k * COURSE
            lo, hi = z - 0.035, z + 0.035
            if sides == "xy":
                self.box("joint", a0, a1, b0, b1, lo, hi)
            elif sides == "x":
                self.m.prism("joint", [(b0, lo), (b0, hi), (b0 + 0.1, z)], "x", a0, a1)
            else:
                out, back = (a1, a1 - 0.1) if x1 > 0 else (a0, a0 + 0.1)
                self.m.prism("joint", [(out, lo), (out, hi), (back, z)], "y", b0, b1)

    def rail(self, x0: float, x1: float, y: float, z0: float, z1: float, count: int) -> None:
        """A row of stone balusters between a foot and a rail."""
        self.box("stone", x0, x1, y - 0.16, y + 0.16, z0, z0 + 0.25)
        self.box("stone", x0, x1, y - 0.2, y + 0.2, z1 - 0.24, z1)
        for k in range(count):
            x = x0 + (k + 0.5) * (x1 - x0) / count
            low, high = z0 + 0.25, z1 - 0.24
            self.m.tapered("stone", (x, y), [(0.11, low), (0.07, high)], 3)

    def gable(self, half: float, z0: float, z1: float, y0: float, y1: float, thick: float, back: float) -> None:  # noqa: E501  # fmt: skip
        """A three-cornered gable: a wall from ``back`` with a sloping cornice from ``y0`` to
        ``y1``."""
        self.m.prism("stone", [(-half + 0.1, z0), (half - 0.1, z0), (0, z1 - 0.05)], "y", back, y1)
        self.box("stone", -half, half, y0, y1, z0 - 0.03, z0 + 0.14)
        for s in (-1, 1):
            low = half * (1 - thick / (z1 - z0))
            self.m.prism("stone", [(s * half, z0), (0, z1), (0, z1 - thick), (s * low, z0)], "y",
                         y0, y1)  # fmt: skip

    def cross(self, x: float, y: float, z0: float, z1: float, arm: float, half: float, thick: float) -> None:  # noqa: E501  # fmt: skip
        self.box("stone", x - thick, x + thick, y - thick, y + thick, z0, z1)
        self.box("stone", x - half, x + half, y - thick * 0.9, y + thick * 0.9, arm - thick,
                 arm + thick)  # fmt: skip


def _curve(centre: tuple[float, float], r: float, a0: float, a1: float, steps: int) -> Section:
    """Points on a half circle round the back, by the angle from the x axis."""
    ang = [math.radians(a0 + (a1 - a0) * k / steps) for k in range(steps + 1)]
    return [(centre[0] + r * math.cos(a), centre[1] + r * math.sin(a)) for a in ang]


# -- the towers -------------------------------------------------------------------------------


def _tower_face(rows: bool) -> _Church:
    """One side of a tower between its corners, from the line of the brick. ``rows`` adds the
    windows, which the two outward sides have."""
    w = _Church("side of a tower")
    for half in _spandrel(1.8, 35.93, 38.6):
        w.on("stone", half, 0.0, DEEP)
    if not rows:
        return w
    # the pair of windows under the arch
    w.on("stone", arched(1.34, 34.45, 35.87, 6), 0.0, 0.1)
    for s in (-1, 1):
        w.on("glass", arched(0.37, 34.55, 35.88, 5), s * 0.56, 0.13)
    w.band("stone", -1.8, 1.8, 34.0, 34.45, 0.3, 0.3)
    # the square pair
    w.on("stone", rect(1.33, 31.72, 33.38), 0.0, 0.1)
    for s in (-1, 1):
        w.on("glass", rect(0.34, 31.8, 33.02), s * 0.68, 0.13)
    w.on("stone", rect(0.27, 31.85, 33.0), 0.0, 0.2)
    w.band("stone", -1.8, 1.8, 31.35, 31.7, 0.2, 0.3)
    # the arched pair on its band
    w.on("stone", rect(1.8, 27.2, 29.9), 0.0, 0.05)
    for s in (-1, 1):
        w.light(s * 0.77, 0.4, 28.39, 30.51, 0.34, 0.12)
    w.band("stone", -1.8, 1.8, 27.45, 27.86, 0.28, 0.3)
    # the lower window
    w.on("stone", rect(1.2, 25.9, 27.2), 0.0, 0.05)
    w.on("stone", rect(1.45, 22.0, 25.3), 0.0, 0.05)
    w.light(0.0, 0.7, 23.6, 26.1, 0.0, 0.14)
    w.impost(-1.8, 1.8, 25.35, 0.12)
    return w


def _belfry() -> _Church:
    """The eight-sided top of a tower with its dome, about its own middle."""
    w = _Church("belfry")
    m = w.m
    m.tapered("stone", (0, 0), [(2.62, 39.2), (2.62, 39.55), (2.45, 39.65)], 8)
    m.tapered("brick", (0, 0), [(2.4, 39.3), (2.4, 45.7)], 8)
    m.tapered("stone", (0, 0), [(2.5, 40.85), (2.55, 40.95), (2.55, 41.08)], 8)
    m.tapered("stone", (0, 0), [(2.5, 45.6), (2.5, 46.2), (2.6, 46.35), (2.95, 46.65),
                                (2.98, 46.9)], 8)  # fmt: skip
    m.tapered("stone", (0, 0), [(2.46, 44.05), (2.46, 44.3)], 8)
    for k in range(8):
        side = _Church("side")
        side.on("stone", arched(0.86, 41.05, 44.3, 5), 0.0, 0.07)
        side.on("dark", arched(0.63, 41.1, 44.3, 5), 0.0, 0.09)
        for j in range(4):
            z = 41.6 + 0.8 * j
            half = 0.6 if z < 44.3 else math.sqrt(0.63**2 - (z - 44.3) ** 2) - 0.03
            side.m.prism("louvre", [(-0.17, z - 0.1), (-0.06, z + 0.1), (-0.05, z)], "x", -half,
                         half)  # fmt: skip
        w.put(side, 45.0 * k, (_way(45.0 * k, 2.4)))
        post = _Church("corner")
        post.box("stone", -0.37, 0.37, -3.22, -2.3, 39.3, 40.95)
        post.m.rod("stone", (0, -2.88, 40.95), (0, -2.88, 45.2), 0.23, 0.19, 5)
        post.box("stone", -0.31, 0.31, -3.19, -2.4, 45.2, 46.35)
        post.m.prism("stone", [(-2.4, 46.35), (-3.2, 46.35), (-3.52, 46.92), (-2.4, 46.92)], "x",
                     -0.42, 0.42)  # fmt: skip
        post.pyramid("stone", [(-0.27, -3.27), (0.27, -3.27), (0.27, -2.73), (-0.27, -2.73)],
                     46.9, (0.0, -3.0, 48.5))  # fmt: skip
        w.put(post, 45.0 * k + 22.5, (0, 0))
    rise = [math.radians(a) for a in (16, 32, 47, 60, 71)]
    m.tapered("copper", (0, 0), [(2.5, 46.85), (2.6, 47.5),
                                 *((2.6 * math.cos(a), 47.5 + 3.2 * math.sin(a)) for a in rise)],
              8)  # fmt: skip
    m.tapered("rib", (0, 0), [(0.7, 50.3), (0.95, 50.5), (0.95, 50.68), (0.7, 50.85), (0.6, 51.25),
                              (0.36, 51.6), (0.1, 51.8)], 8)  # fmt: skip
    m.rod("rib", (0, 0, 51.5), (0, 0, 53.5), 0.06, 0.045, 5)
    m.rod("rib", (-0.4, 0, 53.03), (0.4, 0, 53.03), 0.05, 0.05, 5)
    return w


def _way(turn_deg: float, r: float) -> tuple[float, float]:
    """The point ``r`` from the middle that a side turned by ``turn_deg`` faces."""
    a = math.radians(turn_deg)
    return r * math.sin(a), -r * math.cos(a)


def _towers(w: _Church) -> None:
    line = TOWER - DEEP
    for s in (-1, 1):
        cx = s * TOWER_X
        w.box("brick", cx - line, cx + line, TOWER_Y - line, TOWER_Y + line, FOOT, 38.6)
        for sx in (-1, 1):
            for sy in (-1, 1):
                x0, x1 = sorted((cx + sx * 1.8, cx + sx * TOWER))
                y0, y1 = sorted((TOWER_Y + sy * 1.8, TOWER_Y + sy * TOWER))
                w.box("stone", x0, x1, y0, y1, 22.6, 38.6)
                if sx == s or sy < 0:
                    sides = "xy" if sx == s and sy < 0 else "x" if sy < 0 else "y"
                    w.courses(x0, x1, y0, y1, 22.6, 38.6, sides)
                w.box("plinth", x0 - 0.15, x1 + 0.15, y0 - 0.15, y1 + 0.15, 21.95, 22.66)
        half = TOWER + 0.3
        w.box("plinth", cx - half, cx + half, TOWER_Y - half, TOWER_Y + half, FOOT, 21.98)
        w.m.tapered("stone", (cx, TOWER_Y), [(3.19, 38.55), (3.24, 38.8), (3.24, 38.92),
                                             (3.46, 39.12), (3.46, 39.38)])  # fmt: skip
        for turn in (0.0, 90.0, 180.0, 270.0):
            x, y = _way(turn, line)
            w.put(_tower_face(turn in (0.0, 90.0 if s > 0 else 270.0)), turn, (cx + x, TOWER_Y + y))
        w.put(_belfry(), 0.0, (cx, TOWER_Y))


# -- between the towers -----------------------------------------------------------------------


def _front(w: _Church) -> None:
    side, mid = -23.07, -23.45
    w.box("brick", -6.1, 6.1, side, -17.9, FOOT, 34.4)
    w.box("brick", -3.5, 3.5, mid, side + 0.1, FOOT, 34.4)
    w.box("plinth", -3.6, 3.6, mid - 0.12, side, FOOT, 21.9)
    w.box("stone", -6.1, 6.1, -23.1, -17.6, 34.3, EAVE)
    f = _Church("the front between the towers")
    for s in (-1, 1):
        at = s * 4.72
        f.on("stone", rect(1.35, 21.9, 30.6), at, 0.06)
        f.light(at, 0.7, 29.44, 32.0, 0.33, 0.14)
        f.light(at, 0.7, 23.68, 26.22, 0.0, 0.14)
        f.on("stone", [(-0.11, 32.0), (0.11, 32.0), (0.17, 32.6), (-0.17, 32.6)], at, 0.2)
        f.band("stone", at - 1.35, at + 1.35, 29.05, 29.35, 0.16, 0.3)
        f.band("stone", at - 1.35, at + 1.35, 27.68, 28.09, 0.2, 0.3)
        for z in (31.3, 25.52):
            f.impost(at - 1.35, at + 1.35, z, 0.12)
        f.on("plinth", rect(1.35, FOOT, 21.98), at, 0.3)
        # the edge of the middle part, with its long and short stones
        x0, x1 = sorted((s * 3.55, s * 3.22))
        f.box("stone", x0, x1, mid - side - 0.06, 0.2, 26.4, 33.4)
        x0, x1 = sorted((s * 3.55, s * 6.05))
        f.box("stone", x0, x1, -0.1, 0.2, 33.27, 33.85)
        f.m.prism("stone", [(0.2, 33.8), (-0.15, 33.8), (-0.3, 34.1), (-0.55, 34.25), (-0.55, 34.6),
                            (0.2, 34.6)], "x", x0, x1)  # fmt: skip
        x0, x1 = sorted((s * 3.6, s * 6.03))
        f.rail(x0, x1, -0.13, 34.6, 35.91, 6)
        f.box("stone", s * 3.2 - 0.36, s * 3.2 + 0.36, -0.95, -0.2, 34.6, 35.98)
    f.box("stone", -3.55, 3.55, mid - side - 0.1, 0.2, 33.27, 33.85)
    f.m.prism("stone", [(0.2, 33.8), (-0.55, 33.8), (-0.7, 34.1), (-0.95, 34.25), (-0.95, 34.6),
                        (0.2, 34.6)], "x", -3.75, 3.75)  # fmt: skip
    f.rail(-2.84, 2.84, -0.55, 34.6, 35.91, 15)
    w.put(f, 0.0, (0.0, side))

    d = _Church("the door")
    d.on("stone", arched(1.56, 21.9, 26.4, 7), 0.0, 0.1)
    d.on("joint", arched(1.12, 25.9, 26.37, 6), 0.0, 0.112)
    d.on("stone", arched(1.02, 25.9, 26.37, 6), 0.0, 0.124)
    d.on("door", rect(1.03, 21.95, 26.0), 0.0, 0.14)
    d.band("stone", -1.56, 1.56, 26.0, 26.25, 0.22, 0.2)
    for s in (-1, 1):
        d.box("stone", s * 2.76 - 0.3, s * 2.76 + 0.3, -0.25, 0.2, 21.9, 28.1)
        d.box("stone", s * 2.76 - 0.38, s * 2.76 + 0.38, -0.33, 0.2, 27.65, 28.06)
    w.put(d, 0.0, (0.0, mid))


def _porch(w: _Church) -> None:
    """The porch over the front door, and its steps."""
    front, back = -27.35, -23.4
    for x in (-2.76, -1.75, 1.75, 2.76):
        w.m.rod("stone", (x, -26.6, 23.2), (x, -26.6, 27.7), 0.33, 0.28, 8)
        w.box("stone", x - 0.4, x + 0.4, -27.0, -26.2, 22.9, 23.22)
        w.box("stone", x - 0.41, x + 0.41, -26.98, -26.22, 27.66, 28.06)
    for s in (-1, 1):
        at = s * 2.26
        w.box("plinth", at - 1.14, at + 1.14, -27.18, -25.9, 20.0, 22.94)
        w.box("plinth", at - 1.24, at + 1.24, -27.28, -25.8, 22.72, 22.95)
        w.box("plinth", at - 1.3, at + 1.3, -27.34, -25.74, FOOT, 21.75)
        w.box("plinth", s * 2.7 - 0.6, s * 2.7 + 0.6, -25.8, back, FOOT, 21.95)
        w.m.prism("tile", [(0.0, 31.27), (s * 3.5, 29.74), (s * 3.5, 29.8), (0.0, 31.33)], "y",
                  -26.7, back)  # fmt: skip
    w.box("stone", -3.18, 3.18, -27.02, back, 28.04, 29.2)
    w.box("stone", -3.45, 3.45, -27.2, back, 29.15, 29.35)
    w.box("stone", -3.64, 3.64, front, back, 29.33, 29.55)
    w.m.prism("stone", [(-3.5, 29.5), (3.5, 29.5), (3.5, 29.74), (0, 31.27), (-3.5, 29.74)], "y",
              -26.95, back)  # fmt: skip
    for s in (-1, 1):
        w.m.prism("stone", [(s * 3.64, 29.5), (s * 3.64, 29.72), (0, 31.31), (0, 30.95),
                            (s * 3.1, 29.55)], "y", front, -26.7)  # fmt: skip
    w.box("stone", -0.3, 0.3, -27.25, -26.7, 31.1, 31.45)
    w.cross(0.0, -27.0, 31.4, 33.15, 32.75, 0.42, 0.09)
    w.box("stone", -2.2, 2.2, -25.4, back, FOOT, 21.95)
    for k in range(4):
        w.box("stone", -1.2, 1.2, -27.1 + 0.42 * k, -25.3, FOOT, 21.27 + 0.17 * k)
    for k in range(4):
        half = 6.0 - 0.45 * k
        w.box("stone", -half, half, -29.9 + 0.45 * k, -27.0, FOOT, 20.32 + 0.16 * k)


# -- the nave and the transept ----------------------------------------------------------------


def _nave(w: _Church) -> None:
    w.box("stone", -NAVE, NAVE, -18.4, -2.0, FOOT, 33.6)
    for s in (-1, 1):
        x0, x1 = sorted((s * 6.8, s * 7.76))
        w.box("stone", x0, x1, -17.7, -3.4, 33.95, EAVE)
        x0, x1 = sorted((s * 6.8, s * 7.52))
        w.box("stone", x0, x1, -17.7, -3.4, 33.35, 34.0)
        side = _Church("side of the nave")
        for y in (-15.1, -10.77, -6.42):
            at = s * y
            side.on("brick", rect(1.5, 31.3, 33.4), at, 0.02)
            side.light(at, 0.69, 29.37, 31.97, 0.4, 0.12)
            side.on("stone", [(-0.12, 31.97), (0.12, 31.97), (0.2, 32.75), (-0.2, 32.75)], at, 0.18)
            side.light(at, 0.72, 23.6, 26.24, 0.0, 0.12)
            for z in (31.35, 25.55):
                side.impost(at - 1.52, at + 1.52, z, 0.1)
        x0, x1 = sorted((s * -17.6, s * -3.4))
        side.band("stone", x0, x1, 27.55, 28.0, 0.22, 0.2)
        side.band("plinth", x0, x1, FOOT, 21.98, 0.35, 0.2)
        for y, half in ((-12.93, 0.63), (-8.6, 0.63), (-4.25, 0.6), (-17.25, 0.4)):
            side.box("stone", s * y - half, s * y + half, -0.25, 0.1, 21.98, 33.4)
        w.put(side, 90.0 * s, (s * NAVE, 0.0))
    w.mesh("tile", ({"a": (-7.0, -18.7, 34.58), "b": (7.0, -18.7, 34.58), "c": (7.0, 0.0, 34.62),
                     "d": (-7.0, 0.0, 34.62), "e": (0.0, -11.85, RIDGE), "f": (0.0, 0.0, RIDGE)},
                    "a b e,b c f,b f e,a e f,a f d"), 34.0)  # fmt: skip


def _transept(w: _Church) -> None:
    y0, y1 = CROSSING - ARM, CROSSING + ARM
    w.box("brick", -TRANSEPT, TRANSEPT, y0, y1, FOOT, 33.6)
    w.box("stone", -TRANSEPT - 0.12, TRANSEPT + 0.12, y0 - 0.12, y1 + 0.12, 33.35, 34.0)
    w.box("stone", -15.9, 15.9, CROSSING - 8.0, CROSSING + 8.0, 33.95, EAVE)
    w.box("plinth", -TRANSEPT - 0.35, TRANSEPT + 0.35, y0 - 0.35, y1 + 0.35, FOOT, 21.98)
    w.m.prism(
        "tile",
        [
            (CROSSING - 7.0, 34.4),
            (CROSSING - 7.0, 34.62),
            (CROSSING, RIDGE),
            (CROSSING + 7.0, 34.62),
            (CROSSING + 7.0, 34.4),
        ],
        "x",
        -14.7,
        14.7,
    )
    for s in (-1, 1):
        for sy, y in ((-1, y0), (1, y1)):
            a, b = sorted((s * 13.72, s * (TRANSEPT + 0.12)))
            lo, hi = sorted((y - sy * 1.8, y + sy * 0.12))
            w.box("stone", a, b, lo, hi, 21.98, 33.4)
        end = _Church("end of the transept")
        end.box("stone", -1.4, 1.4, -0.12, 0.3, 21.98, 33.4)
        for e in (-1, 1):
            at = e * 3.5
            end.on("stone", rect(1.0, 28.1, 29.4), at, 0.08)
            end.light(at, 0.76, 29.4, 32.15, 0.38, 0.14)
            end.on("stone", [(-0.12, 32.15), (0.12, 32.15), (0.2, 33.36), (-0.2, 33.36)], at, 0.2)
            end.band("stone", at - 1.05, at + 1.05, 29.1, 29.34, 0.2, 0.2)
            end.on("stone", rect(1.45, 26.05, 27.5), at, 0.05)
            end.light(at, 0.77, 23.55, 26.22, 0.36, 0.14)
            for z in (31.4, 25.5):
                end.impost(at - 2.15, at + 2.15, z, 0.12)
        end.band("stone", -7.5, 7.5, 27.5, 28.1, 0.24, 0.2)
        # the gable, its brick and its cross
        end.gable(8.0, EAVE, 39.0, -0.5, 0.95, 0.52, -0.02)
        end.on("brick", [(-6.3, 34.62), (6.3, 34.62), (0.0, 38.14)], 0.0, 0.05, 0.2)
        end.box("stone", -0.4, 0.4, -0.35, 0.45, 38.75, 39.25)
        end.cross(0.0, 0.05, 39.2, 41.0, 40.55, 0.42, 0.1)
        w.put(end, 90.0 * s, (s * TRANSEPT, CROSSING))

        front = _Church("the transept's side to the street")
        front.light(0.0, 1.12, 29.45, 32.55, 0.5, 0.14)
        front.on("stone", [(-0.15, 32.55), (0.15, 32.55), (0.24, 33.36), (-0.24, 33.36)], 0.0, 0.2)
        front.band("stone", -1.7, 1.7, 28.95, 29.38, 0.22, 0.2)
        front.impost(-2.8, 2.8, 31.45, 0.12)
        w.put(front, 0.0, (s * 10.95, y0))
        x0, x1 = sorted((s * 7.4, s * 8.0))
        w.box("stone", x0, x1, y0 - 0.1, y0 + 0.2, 21.98, 33.4)

        porch = _Church("side porch")
        porch.box("brick", -1.95, 1.95, -2.15, 0.1, FOOT, 25.8)
        porch.box("plinth", -2.1, 2.1, -2.3, 0.1, FOOT, 21.98)
        for e in (-1, 1):
            porch.box("stone", e * 1.7 - 0.3, e * 1.7 + 0.3, -2.22, 0.1, 21.9, 25.8)
            porch.m.prism("tile", [(0.0, 27.42), (e * 2.15, 26.36), (e * 2.15, 26.42), (0.0, 27.5)],
                          "y", -2.0, 0.1)  # fmt: skip
        porch.light(0.0, 0.7, 22.0, 24.9, 0.35, 2.2)
        porch.box("stone", -2.05, 2.05, -2.27, 0.1, 25.7, 26.12)
        porch.box("stone", -2.25, 2.25, -2.4, 0.1, 26.1, 26.36)
        porch.m.prism("brick", [(-2.1, 26.3), (2.1, 26.3), (0.0, 27.38)], "y", -2.2, 0.1)
        for e in (-1, 1):
            porch.m.prism("stone", [(e * 2.25, 26.3), (e * 2.25, 26.42), (0.0, 27.58), (0.0, 27.25),
                                    (e * 1.75, 26.33)], "y", -2.4, -2.0)  # fmt: skip
        porch.cross(0.0, -2.2, 27.45, 28.55, 28.25, 0.27, 0.07)
        w.put(porch, 0.0, (s * 10.95, y0))


# -- the drum, the dome and the back ----------------------------------------------------------


def _drum(w: _Church) -> None:
    y = DOME_Y
    w.box("stone", -DRUM, DRUM, y - DRUM, y + DRUM, 33.0, 41.2)
    w.box("brick", -DRUM, DRUM, y - DRUM, y + DRUM, 41.1, 42.8)
    w.m.tapered("stone", (0.0, y), [(6.45, 42.7), (6.45, 43.1), (6.95, 43.12), (6.95, 43.3),
                                    (7.37, 43.42), (7.37, 43.58)])  # fmt: skip
    for turn in (0.0, 90.0, 180.0, 270.0):
        side = _Church("side of the drum")
        for k in range(-2, 3):
            at = 2.45 * k
            side.light(at, 0.59, 39.7, 41.9, 0.36, 0.12)
        side.band("stone", -6.45, 6.45, 41.05, 41.28, 0.1, 0.2)
        for e in (-1, 1):
            x0, x1 = sorted((e * 6.0, e * 6.41))
            side.band("stone", x0, x1, 41.2, 42.75, 0.06, 0.2)
        for k in range(12):
            x = -6.3 + 1.1455 * k
            side.m.prism("stone", [(0.0, 42.75), (0.0, 43.14), (-0.55, 43.14)], "x", x - 0.13,
                         x + 0.13)  # fmt: skip
        side.rail(-6.45, 6.45, -0.3, 43.55, 44.83, 18)
        side.box("stone", -6.85, -6.35, -0.5, 0.0, 43.55, 44.88)
        x, dy = _way(turn, DRUM)
        w.put(side, turn, (x, y + dy))
    dome = Model("dome")
    base, r = 43.02, 6.33
    ring = [math.radians(a) for a in (5, 22, 40, 60, 83)]
    dome.turned("copper", [(r * math.cos(a), base + r * math.sin(a)) for a in ring], 32)
    for k in range(16):
        out = [((r + 0.05) * math.cos(a), base + (r + 0.05) * math.sin(a)) for a in ring]
        inner = [((r - 0.35) * math.cos(a), base + (r - 0.35) * math.sin(a)) for a in ring]
        for j in (0, 2):
            dome.panel("rib", [inner[j], out[j], out[j + 1], out[j + 2], inner[j + 2]], 22.5 * k,
                       0.09)  # fmt: skip
    dome.turned("rib", [(0.95, 49.0), (0.8, 49.35), (0.4, 49.75), (0.32, 50.2), (0.62, 50.45),
                        (0.62, 50.6), (0.4, 50.72), (0.28, 51.1), (0.14, 51.3)], 8)  # fmt: skip
    w.put_model(dome, 0.0, (0.0, y))
    w.box("rib", -0.12, 0.12, y - 0.12, y + 0.12, 51.2, 53.75)
    w.box("rib", -0.65, 0.65, y - 0.11, y + 0.11, 52.95, 53.19)


def _back(w: _Church) -> None:
    """The round end with its low ring, and the two low blocks beside it."""
    mid = (0.0, 14.75)
    low = [(-7.8, 11.0), (7.8, 11.0), *_curve(mid, 7.8, 0, 180, 9)]
    w.upright("brick", low, FOOT, 27.6)
    w.upright("stone", [(-8.0, 11.0), (8.0, 11.0), *_curve(mid, 8.0, 0, 180, 12)], 27.5, 28.17)
    w.upright("brick", [(-5.25, 10.0), (5.25, 10.0), *_curve(mid, 5.25, 0, 180, 9)], 28.0, 33.6)
    w.upright("stone", [(-5.6, 10.0), (5.6, 10.0), *_curve(mid, 5.6, 0, 180, 10)], 33.5, 34.38)
    eave = [(5.35, 10.0), *_curve(mid, 5.35, 0, 180, 12), (-5.35, 10.0)]
    points: dict[str, Point] = {f"p{k}": (x, y, 34.4) for k, (x, y) in enumerate(eave)}
    points |= {"r": (0.0, 10.0, 37.5), "s": (0.0, 14.75, 37.5)}
    n = len(eave) - 1
    faces = ["p0 p1 s", "p0 s r", f"p{n - 1} p{n} r", f"p{n - 1} r s"]
    faces += [f"p{k} p{k + 1} s" for k in range(1, n - 1)]
    w.mesh("tile", (points, ",".join(faces)), 34.0)
    # the flat block on the south side
    w.box("brick", -14.0, -5.0, 11.0, 18.65, FOOT, 26.9)
    w.box("stone", -14.2, -5.0, 11.0, 18.85, 26.8, 27.35)
    # the one on the north side, under a sloping roof
    w.box("brick", 6.0, 13.75, 11.0, 15.55, FOOT, 25.4)
    w.box("stone", 6.0, 13.9, 11.0, 15.7, 25.2, 25.55)
    w.mesh("tile", ({"a": (6.0, 15.85, 25.55), "b": (14.0, 15.85, 25.55), "c": (14.0, 11.5, 25.55),
                     "d": (12.2, 11.5, 27.05), "e": (6.0, 11.5, 27.05)}, "a b d,a d e,b c d"),
           25.45)  # fmt: skip
    end = _Church("window of the north block")
    end.light(0.0, 0.5, 23.7, 25.05, 0.3, 0.08)
    w.put(end, 90.0, (13.75, 13.6))


def build() -> Model:
    """The church in metres: x east and y north from the anchor, z from the ground at the foot of
    the towers."""
    w = _Church("sacred_heart_timaru")
    _towers(w)
    _front(w)
    _porch(w)
    _nave(w)
    _transept(w)
    _drum(w)
    _back(w)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)
