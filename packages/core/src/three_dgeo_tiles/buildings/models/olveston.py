# SPDX-License-Identifier: AGPL-3.0-or-later
"""Olveston, Dunedin (Ernest George, 1904 to 1907), a house on Royal Terrace. The record beside
this file (``olveston.json``) gives the sources, the rights and the position.

Built in the house's own axes: x runs along the entrance front, to the right (north) as seen from
the drive, and y runs back from it (west). Walls are named here by the side that they face.

**Measured** in open LiDAR (2021): every wall line and roof, the gables, the tower, the chimneys,
the bays, the loggia and the low wing.

**Read from the architect's drawing** of 1905 (scale 1/8 inch to the foot): the windows of the
entrance front's bays and tower, and of the west side. It fits the house as built to 0.2 to 0.4 m.

**Measured in photographs**: the windows of the south side (2008), the west and north sides of
the wing and the north gable (2026 or a little before), and the loggia (2007).

**Taken by likeness:** the lower windows of the north side, which trees hide.

**Simplified or left out:** the lead bars of the windows, the drain pipes, carving, the hanging
porch over the door, the flag, the glasshouse beside the house.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, rect

#: The drive before the front door, which is height 0 in the finished model. The ground falls by
#: about 2 m to the west side.
DATUM = 71.25
FOOT = 68.6
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN, ANCHOR = 69.97, (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#96734d", 0.95),
    "stone": ("#d9d0bd", 0.85),
    "tile": ("#b4583f", 0.85),
    "lead": ("#7d8387", 0.7),
    "white": ("#e4dfd0", 0.7),
    "door": ("#40291d", 0.7),
    "glass": ("#262c30", 0.25),
}

#: The eaves of the main roofs and their ridges.
EAVE, RIDGE = 78.55, 82.43
#: Half the outline of the curved gables, from the tip outwards: over the entrance front and over
#: the south side.
ROUND = [(0.0, 83.05), (0.55, 82.93), (1.0, 82.55), (1.3, 82.05), (1.36, 81.6), (1.85, 81.6),
         (1.95, 81.15), (2.25, 80.7), (2.7, 80.38), (3.2, 80.2)]  # fmt: skip
SCROLL = [(0.0, 83.02), (0.9, 82.65), (0.9, 82.35), (1.08, 81.85), (1.45, 81.42), (1.45, 81.2),
          (2.2, 80.95), (2.75, 80.5), (2.92, 80.08), (3.1, 80.08)]  # fmt: skip


class _House(Front):
    """Adds the parts of this house. Every part of a wall stands on its line y = 0."""

    def lights(self, at: float, half: float, z0: float, z1: float, n: int, bars: tuple[float, ...] = (), round_top: bool = False, teeth: bool = True, hood: bool = False) -> None:  # noqa: E501  # fmt: skip
        """A window of ``n`` lights in a stone frame, with stone ``bars`` across."""
        self.on("stone", rect(half + 0.2, z0 - 0.17, z1 + 0.22), at, 0.08)
        if teeth:
            for k in range(max(2, round((z1 - z0) / 0.75))):
                z = z0 + 0.1 + 0.72 * k
                self.on("stone", rect(half + 0.36, z, z + 0.34), at, 0.07)
        if hood:
            self.on("stone", rect(half + 0.4, z1 + 0.22, z1 + 0.34), at, 0.16)
        wide = 2 * half / n
        if round_top:
            for k in range(n):
                r = wide / 2 - 0.06
                self.on("glass", arched(r, z0, z1 - r, 4), at - half + (k + 0.5) * wide, 0.1)
        else:
            self.on("glass", rect(half, z0, z1), at, 0.1)
            for k in range(1, n):
                self.on("stone", rect(0.06, z0, z1), at - half + k * wide, 0.13)
        for z in bars:
            self.on("stone", rect(half, z - 0.05, z + 0.05), at, 0.13)

    def gable(self, at: float, half: list[tuple[float, float]], z0: float, deep: float = 0.42, rim: float = 0.2) -> None:  # noqa: E501  # fmt: skip
        """A gable wall with a stone rim. ``half`` is its outline from the tip to one side."""
        for s in (-1, 1):
            self.on("stone", [(0.0, z0), *((s * d, z) for d, z in half), (s * half[-1][0], z0)],
                    at, 0.02, deep)  # fmt: skip
            inner = [(max(0.0, d - rim * 0.7 * (d > 0)), z - rim) for d, z in half[:-1]]
            end = (half[-1][0], half[-1][1] - rim)
            self.on("wall", [(0.0, z0), *((s * d, z) for d, z in [*inner, end]), (s * end[0], z0)],
                    at, 0.04, deep)  # fmt: skip

    def corner(self, x: float, y: float, sx: int, sy: int, z0: float, z1: float) -> None:
        """Long and short stones up an outside corner. ``sx`` and ``sy`` point into the wall."""
        n = round((z1 - z0) / 0.62)
        h = (z1 - z0) / n
        for k in range(n):
            for a, b, lo, hi in ((0.5, 0.3, 0.0, 0.5), (0.3, 0.5, 0.5, 1.0)):
                self.box("stone", x - 0.05 * sx, x + a * sx, y - 0.05 * sy, y + b * sy,
                         z0 + (k + lo) * h, z0 + (k + hi) * h)  # fmt: skip

    def merlons(self, wide: float, z0: float, z1: float, n: int) -> None:
        """The battlements of one face, from x = 0 to ``wide``: ``n`` blocks with gaps."""
        self.box("wall", 0.0, wide, 0.0, 0.3, z0, z1 - 0.32)
        self.box("stone", 0.0, wide, -0.06, 0.34, z1 - 0.4, z1 - 0.3)
        step = wide / (n - 0.45)
        for k in range(n):
            a, b = k * step, min(wide, k * step + 0.55 * step)
            self.box("wall", a, b, 0.0, 0.3, z1 - 0.3, z1 - 0.1)
            self.box("stone", a, b, -0.06, 0.34, z1 - 0.1, z1)

    def around(self, plan: Section) -> list[tuple[float, float, tuple[float, float]]]:
        """The faces of a plan with the outside on the right hand: length, turn and start."""
        return [(math.hypot(b[0] - a[0], b[1] - a[1]),
                 math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), a)
                for a, b in itertools.pairwise(plan)]  # fmt: skip

    def chimney(self, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float, pots: int = 2) -> None:  # noqa: E501  # fmt: skip
        e = 0.12
        self.box("wall", x0 + e, x1 - e, y0 + e, y1 - e, z0, z1 - 0.3)
        self.box("stone", x0 + e / 2, x1 - e / 2, y0 + e / 2, y1 - e / 2, z1 - 0.42, z1 - 0.18)
        self.box("stone", x0, x1, y0, y1, z1 - 0.18, z1)
        along = x1 - x0 > y1 - y0
        for k in range(pots):
            t = (k + 0.5) / pots
            at = (x0 + t * (x1 - x0), (y0 + y1) / 2) if along else ((x0 + x1) / 2, y0 + t * (y1 - y0))  # noqa: E501  # fmt: skip
            self.m.tapered("tile", at, [(0.13, z1 - 0.05), (0.1, z1 + 0.32)], 6)

    def roof(self, axis: str, lo: float, hi: float, left: tuple[float, float], ridge: tuple[float, float], right: tuple[float, float], z0: float) -> None:  # noqa: E501  # fmt: skip
        """A tiled roof along ``axis``, on the points of its cross-section."""
        self.m.prism("tile", [(left[0], z0), (right[0], z0), right, ridge, left], axis, lo, hi)


def _walls(w: _House) -> None:
    top = EAVE + 0.02
    for x0, x1, y0, y1 in ((-7.9, -0.9, -8.9, 15.4), (-1.4, 6.05, -8.9, 17.65),
                           (-13.55, -7.5, 2.0, 15.45), (5.5, 6.9, 8.4, 15.55),
                           (5.5, 6.95, -3.65, 0.75)):  # fmt: skip
        w.box("wall", x0, x1, y0, y1, FOOT, top)
    w.box("wall", 6.0, 6.3, 15.4, 17.65, FOOT, top)
    w.box("stone", -8.05, 6.12, -9.02, -8.0, FOOT, 72.42)  # the plinth of the entrance front
    w.box("stone", -8.05, -7.8, -8.9, -1.7, FOOT, 72.42)
    # the stone course under the eaves
    for x0, x1, y0, y1 in ((-8.05, -7.5, -8.8, -1.7), (-13.4, -11.5, 1.85, 2.4),
                           (5.7, 6.2, -8.8, 17.5), (-13.5, -1.4, 15.0, 15.58)):  # fmt: skip
        w.box("stone", x0, x1, y0, y1, 78.2, 78.45)
    # the low wing: a gabled part and a flat part to the north of it
    w.box("wall", -1.75, 5.2, 17.6, 23.35, FOOT, 74.75)
    w.box("wall", 5.1, 8.6, 15.45, 23.35, FOOT, 74.88)
    for x0, x1, y0, y1 in ((8.3, 8.66, 15.4, 23.4), (5.2, 8.6, 23.05, 23.4),
                           (6.9, 8.6, 15.4, 15.75)):  # fmt: skip
        w.box("stone", x0, x1, y0, y1, 75.02, 75.22)
        w.box("wall", x0, x1 - 0.06, y0 + 0.05, y1 - 0.05, 74.5, 75.02)
    for x, y, sx, sy, z0, z1 in (
        (-7.9, -8.9, 1, 1, 72.42, 78.2), (6.05, -8.9, -1, 1, 72.42, 78.2),
        (-13.55, 2.0, 1, 1, 71.0, 79.4), (-13.55, 15.45, 1, -1, 71.8, 79.4),
        (-11.5, -1.65, 1, 1, 75.3, 82.2), (-7.2, -1.65, -1, 1, 78.6, 82.2),
        (-11.5, 2.25, 1, -1, 78.6, 82.2), (-13.5, -1.7, 1, 1, 72.4, 75.0),
        (6.3, 17.65, -1, -1, 75.0, 79.2), (-1.4, 17.65, 1, -1, 75.0, 79.2),
        (6.9, 15.55, -1, -1, 73.0, 79.2), (6.9, 8.4, -1, 1, 73.0, 79.2),
        (6.95, -3.65, -1, 1, 73.0, 79.2), (6.95, 0.75, -1, -1, 73.0, 79.2),
        (8.6, 23.35, -1, -1, 69.4, 74.9), (-1.75, 23.35, 1, -1, 69.4, 75.0),
        (8.6, 15.45, -1, 1, 71.0, 74.9),
    ):  # fmt: skip
        w.corner(x, y, sx, sy, z0, z1)


def _roofs(w: _House) -> None:
    low = EAVE - 0.1
    valley = 79.33
    w.roof("y", -8.6, 5.7, (-8.15, 78.5), (-4.14, RIDGE), (-0.98, valley), low)
    w.roof("y", -8.6, 17.4, (-0.98, valley), (2.23, RIDGE), (6.22, 78.52), low)
    w.roof("x", -13.3, -4.1, (1.8, 78.6), (5.68, 82.45), (8.81, 79.47), low)
    w.roof("x", -13.3, 6.7, (8.81, 79.47), (11.87, 82.46), (15.72, 78.72), low)
    w.roof("y", 13.5, 17.4, (-1.6, 78.6), (2.3, RIDGE), (6.4, 78.52), low)
    w.roof("x", 3.6, 6.75, (-3.5, 78.7), (-1.35, 80.9), (0.75, 78.8), low)
    w.roof("y", 17.6, 23.2, (-1.95, 74.68), (1.73, 78.1), (5.12, 74.95), 74.5)
    # the flat lead roof between the ridges, the slope east of it, and the lower one by the tower
    w.m.prism("tile", [(-0.55, 79.3), (2.35, 79.3), (2.35, 82.18)], "x", -4.14, 2.23)
    for x0, x1, y0, y1, z in ((-4.2, 2.25, 2.33, 11.87, 82.2), (-5.95, -4.2, 5.7, 11.87, 82.03),
                              (-9.8, -4.3, 2.55, 4.95, 81.72)):  # fmt: skip
        w.box("lead", x0, x1, y0, y1, low, z)
    # the dormers, which have flat tops
    for turn, x, y, half, deep, z in (
        (90.0, 4.8, 3.95, 0.6, 1.6, 81.43), (90.0, 4.8, 7.8, 0.72, 1.6, 81.48),
        (180.0, -3.45, 14.4, 0.6, 1.8, 81.76), (90.0, -7.6, 7.75, 0.85, 2.1, 81.36),
    ):  # fmt: skip
        d = _House("dormer")
        d.box("lead", -half, half, 0.0, deep, z - 1.9, z)
        d.box("lead", -half - 0.08, half + 0.08, -0.1, deep, z - 0.12, z)
        for s in (-0.5, 0.5):
            d.on("glass", rect(half / 2 - 0.1, z - 1.05, z - 0.25), s * half, 0.03)
        w.put(d, turn, (x, y))


def _gables(w: _House) -> None:
    front = _House("front gables")
    for at in (-4.14, 2.23):
        front.gable(at, ROUND, 78.2)
    for a, b in ((-7.95, -7.3), (5.4, 6.1)):
        front.box("stone", a, b, -0.08, 0.5, 79.55, 79.8)
        front.box("wall", a, b, 0.0, 0.42, 78.2, 79.55)
    w.put(front, 0.0, (0.0, -8.9))
    south = _House("south gables")
    for at in (-5.75, -11.95):
        south.gable(at, SCROLL, 78.2)
    for a, b in ((-2.75, -1.98), (-15.47, -14.95)):
        south.box("stone", a, b, -0.1, 0.5, 79.85, 80.08)
        south.box("wall", a, b, 0.0, 0.42, 78.2, 79.85)
    # the tall window of the stairs, and the stone oriel over it
    south.lights(-5.65, 1.12, 72.95, 76.85, 4, (74.4, 75.8), hood=True)
    south.box("stone", -6.55, -4.95, -0.45, 0.1, 78.9, 81.2)
    south.on("stone", [(-0.8, 81.2), (0.8, 81.2), (0.55, 81.6), (0.0, 81.78), (-0.55, 81.6)],
             -5.75, 0.4, 0.5)  # fmt: skip
    south.m.tapered("stone", (-5.75, -0.1), [(0.15, 77.85), (0.2, 78.2), (0.75, 78.9)], 4)
    south.box("glass", -6.1, -5.4, -0.47, 0.0, 79.65, 80.95)
    south.box("glass", -6.57, -4.93, -0.32, -0.12, 79.65, 80.95)
    south.lights(-12.25, 1.15, 76.95, 78.35, 4, (77.6,), hood=True)
    south.on("stone", rect(0.55, 79.95, 81.0), -12.0, 0.06)
    south.on("wall", rect(0.28, 80.15, 80.75), -12.0, 0.08)
    w.put(south, -90.0, (-13.55, 0.0))
    # straight gables: north, north again (small), west, and over the wing
    for turn, wall, x, tip, half, foot, z0 in (
        (90.0, (6.9, 0.0), 12.0, 82.95, 3.6, 79.5, 78.2),
        (90.0, (6.95, 0.0), -1.42, 81.15, 2.2, 79.65, 78.2),
        (180.0, (0.0, 17.65), -2.45, 83.2, 3.85, 79.5, 78.2),
        (180.0, (0.0, 23.35), -1.73, 78.6, 3.5, 75.3, 74.3),
    ):  # fmt: skip
        g = _House("gable")
        g.gable(x, [(0.0, tip), (half - 0.55, foot + 0.05), (half, foot + 0.05)], z0)
        if tip == 82.95:
            g.lights(11.75, 0.85, 79.6, 80.65, 3, (), True, False)
        w.put(g, turn, wall)


def _bay(w: _House, at: float) -> None:
    """A bay of two floors on the entrance front, with battlements."""
    plan = [(-2.05, 0.0), (-2.05, -0.95), (-0.92, -1.95), (0.92, -1.95), (2.05, -0.95), (2.05, 0.0)]
    grown = [(x * 1.03, y * 1.05 if y else 0.0) for x, y in plan]
    b = _House("bay")
    b.upright("wall", plan, 72.0, 79.1)
    b.upright("lead", [(x * 0.9, y * 0.9) for x, y in plan], 79.0, 79.12)
    for z0, z1 in ((FOOT, 72.42), (75.15, 75.3), (78.45, 78.6)):
        b.upright("stone", grown, z0, z1)
    for k, (wide, turn, start) in enumerate(b.around(plan)):
        face = _House("face")
        if 0 < k < 4:
            half = wide / 2 - 0.2
            face.box("stone", 0.0, wide, -0.03, 0.2, 72.42, 72.62)
            for z0, z1, bar in ((72.62, 74.95, 73.95), (76.45, 78.3, 77.5)):
                face.lights(wide / 2, half, z0, z1, 2, (bar,), teeth=False)
            for x in (0.0, wide):  # the stone corners between the windows
                for z in (75.45, 76.0):
                    face.on("stone", rect(0.3, z, z + 0.3), x + (0.3 if x == 0.0 else -0.3), 0.04)
        face.merlons(wide, 78.6, 79.62, 2 if k in (1, 2, 3) else 1)
        b.put(face, turn, start)
    w.put(b, 0.0, (at, -8.9))


def _tower(w: _House) -> None:
    x0, x1, y0, y1 = -11.5, -7.2, -1.65, 2.25
    xm, ym = (x0 + x1) / 2, (y0 + y1) / 2
    w.box("wall", x0, x1, y0, y1, FOOT, 82.5)
    w.roof("x", x0 + 0.3, x1 - 0.3, (y0 + 0.2, 82.4), (ym, 83.85), (y1 - 0.2, 82.4), 82.0)
    w.roof("y", y0 + 0.3, y1 - 0.3, (x0 + 0.2, 82.4), (xm, 83.85), (x1 - 0.2, 82.4), 82.0)
    for turn, at, wide in ((0.0, (xm, y0), x1 - x0), (-90.0, (x0, ym), y1 - y0),
                           (180.0, (xm, y1), x1 - x0), (90.0, (x1, ym), y1 - y0)):  # fmt: skip
        side = _House("tower side")
        side.gable(0.0, [(0.0, 84.22), (wide / 2 - 0.3, 82.55), (wide / 2, 82.55)], 82.2, 0.35)
        if turn == 0.0:
            side.lights(-0.05, 0.55, 80.1, 81.2, 2, (), True, hood=True)
            side.lights(0.02, 0.97, 76.9, 78.25, 3, (), True, hood=True)
            side.lights(0.83, 0.23, 72.95, 74.75, 1, (73.9,), teeth=True)
            side.on("stone", rect(0.95, 71.7, 74.5), -0.75, 0.08)
            side.on("door", arched(0.62, 71.7, 73.7, 4), -0.75, 0.1)
            side.box("lead", -1.95, 0.45, -1.0, 0.0, 74.5, 74.62)  # the flat porch over the door
        if turn == -90.0:
            side.lights(-0.1, 0.5, 80.15, 81.2, 2, (), True, hood=True)
            side.lights(-0.32, 1.02, 77.0, 78.2, 4, (), True, hood=True)
        w.put(side, turn, at)
    for x, y in ((x0, y0), (x1, y0), (x0, y1)):
        w.m.tapered("stone", (x, y), [(0.2, 82.4), (0.2, 82.8), (0.1, 82.95), (0.2, 83.2),
                                      (0.04, 83.65)], 4)  # fmt: skip
    # the steps, from the drive up to the door
    for k in range(5):
        out, z = 1.7 + 0.35 * k, 72.1 - 0.17 * k
        w.box("stone", -12.4 - 0.35 * k, -7.9, y0 - out, y0, FOOT, z)


def _porch(w: _House) -> None:
    """The low part before the tower's south side."""
    w.box("wall", -13.5, -11.4, -1.7, 2.1, FOOT, 74.7)
    w.box("stone", -13.6, -11.4, -1.8, 2.1, FOOT, 72.42)
    w.box("lead", -13.3, -11.4, -1.5, 2.0, 74.7, 74.74)
    east, south = _House("porch front"), _House("porch side")
    east.merlons(2.0, 74.7, 75.48, 3)
    south.merlons(3.8, 74.7, 75.48, 4)
    south.lights(2.2, 0.62, 73.0, 74.05, 3, (), True)
    w.put(east, 0.0, (-13.5, -1.7))
    w.put(south, -90.0, (-13.5, 2.1))


def _bow(w: _House) -> None:
    """The bow window of the dining room, on the south side."""
    plan = [(-13.6, 13.85), (-14.7, 13.65), (-15.6, 12.9), (-15.92, 11.75), (-15.6, 10.6),
            (-14.7, 9.85), (-13.6, 9.65)]  # fmt: skip
    w.upright("wall", plan, FOOT, 75.5)
    w.upright("lead", [(-13.5 + (x + 13.5) * 0.9, 11.75 + (y - 11.75) * 0.9) for x, y in plan], 75.4, 75.88)  # noqa: E501  # fmt: skip
    cx, cy = -13.6, 11.75
    for z0, z1 in ((72.38, 72.55), (75.2, 75.4)):
        w.upright("stone", [(cx + (x - cx) * 1.04, cy + (y - cy) * 1.04) for x, y in plan], z0, z1)
    for wide, turn, start in w.around(plan):
        face = _House("face")
        face.lights(wide / 2, wide / 2 - 0.14, 72.75, 75.0, 2, (74.15,), teeth=False)
        face.merlons(wide, 75.4, 76.48, 1)
        w.put(face, turn, start)


def _loggia(w: _House) -> None:
    """The open loggia of the west side, with a balcony on its roof."""
    line = [(-5.85, 15.4), (-5.85, 17.05), (-7.7, 17.05), (-8.45, 18.3), (-10.75, 18.3),
            (-11.75, 17.05), (-13.55, 17.05), (-13.55, 15.4)]  # fmt: skip
    mid = [(-7.7, 17.05), (-8.45, 18.3), (-10.75, 18.3), (-11.75, 17.05)]
    for material, z0, z1 in (("wall", FOOT, 71.5), ("white", 71.5, 71.95), ("white", 75.05, 75.75)):
        w.box(material, -13.55, -5.85, 15.4, 17.05, z0, z1)
        w.upright(material, mid, z0, z1)
    w.box("white", -13.65, -5.75, 15.4, 17.15, 75.55, 75.7)
    for x, y in ((-6.05, 16.85), (-7.75, 16.9), (-8.6, 18.05), (-10.6, 18.05), (-11.7, 16.9),
                 (-13.35, 16.85)):  # fmt: skip
        w.m.tapered("white", (x, y), [(0.24, 71.95), (0.24, 72.1), (0.18, 72.15), (0.15, 74.8),
                                      (0.23, 74.9), (0.23, 75.05)], 8)  # fmt: skip
    for wide, turn, start in w.around(line):
        rail = _House("rail")
        rail.box("white", 0.0, wide, 0.0, 0.22, 75.75, 75.88)
        rail.box("white", 0.0, wide, 0.0, 0.22, 76.62, 76.76)
        n = max(2, round(wide / 0.32))
        for k in range(n + 1):
            post = k in (0, n)
            h = 0.12 if post else 0.05
            x = min(max(k * wide / n, h), wide - h)
            rail.box("white", x - h, x + h, 0.05, 0.19, 75.88, 76.62)
        w.put(rail, turn, start)


def _windows(w: _House) -> None:
    south = _House("south of the front block")  # x is minus y here
    south.lights(3.22, 0.75, 77.05, 77.95, 3, (), True)
    south.lights(3.17, 1.08, 73.38, 75.4, 4, (74.5,))
    w.put(south, -90.0, (-7.9, 0.0))

    west = _House("west of the main block")  # x is minus x here
    for at in (3.45, 7.45):
        west.lights(at, 0.75, 77.05, 78.1, 2, (77.8,))
    west.lights(10.4, 0.55, 76.0, 78.1, 2, (77.8,))
    west.lights(3.45, 0.9, 72.85, 75.0, 3, (74.0,))
    west.on("stone", arched(0.75, 71.95, 74.3, 6), 9.65, 0.05)
    west.on("glass", arched(0.58, 71.95, 74.3, 6), 9.65, 0.07)
    for at in (8.3, 11.0):
        west.lights(at, 0.27, 72.85, 74.5, 1)
    west.lights(2.9, 0.88, 70.05, 71.15, 3)
    west.on("door", rect(0.42, 69.1, 71.1), 5.0, 0.06)
    w.put(west, 180.0, (0.0, 15.4))

    loggia = _House("under the loggia")
    loggia.lights(9.6, 0.6, 70.05, 71.15, 2, teeth=False)
    w.put(loggia, 180.0, (0.0, 18.3))

    gable = _House("west gable")
    gable.lights(-4.0, 0.22, 79.35, 80.45, 1, (), True)
    gable.lights(-5.4, 0.2, 76.5, 77.65, 1)
    gable.lights(-0.1, 0.55, 76.75, 78.0, 2)
    w.put(gable, 180.0, (0.0, 17.65))

    wing = _House("west of the wing")
    wing.lights(-1.9, 1.3, 72.75, 74.95, 4, (73.9,))
    wing.lights(-6.7, 0.48, 73.1, 74.15, 2)
    for at in (-4.0, -2.2, -0.2):
        wing.lights(at, 0.4, 70.3, 71.0, 1, teeth=False)
    w.put(wing, 180.0, (0.0, 23.35))
    side = _House("south of the wing")
    side.lights(-19.2, 0.6, 73.3, 74.1, 2)
    w.put(side, -90.0, (-1.75, 0.0))
    side = _House("north of the wing")
    side.lights(20.95, 0.85, 72.95, 73.95, 3)
    side.lights(17.05, 0.27, 72.95, 73.65, 1)
    side.m.prism("lead", [(0.0, 74.2), (-0.7, 73.75), (-0.7, 73.6), (0.0, 73.6)], "x", 16.55, 17.6)
    w.put(side, 90.0, (8.6, 0.0))

    north = _House("north gable")
    north.lights(14.25, 0.7, 76.6, 77.8, 3)
    north.lights(9.75, 0.5, 76.8, 77.85, 2)
    north.lights(12.0, 0.9, 73.0, 74.9, 3, (74.0,))
    w.put(north, 90.0, (6.9, 0.0))
    north = _House("small north gable")
    north.lights(-1.45, 0.8, 76.6, 78.0, 3)
    north.lights(-1.45, 0.9, 73.0, 74.9, 3, (74.0,))
    w.put(north, 90.0, (6.95, 0.0))
    north = _House("north of the main block")
    for at in (2.4, 5.4):
        north.lights(at, 0.7, 76.8, 77.8, 3)
        north.lights(at, 0.8, 73.0, 74.9, 3, (74.0,))
    w.put(north, 90.0, (6.05, 0.0))


def _chimneys(w: _House) -> None:
    w.chimney(-8.42, -6.8, 1.95, 3.32, 78.0, 84.93)
    w.chimney(1.36, 3.2, -3.75, -2.2, 80.0, 84.38)
    w.chimney(-2.3, -0.83, -3.1, -1.38, 79.0, 84.33)
    w.chimney(1.22, 3.17, 8.37, 9.8, 80.0, 84.45)
    w.chimney(-6.7, -4.92, 10.5, 13.4, 80.0, 84.46, 3)
    w.chimney(-13.2, -11.93, 14.2, 15.6, 79.9, 83.76, 1)
    w.chimney(0.42, 3.08, 16.6, 18.4, FOOT, 84.47, 3)
    # the wide foot of the west chimney, with its sloping shoulders, and the south one's stone foot
    w.m.prism("wall", [(0.45, 77.0), (4.3, 77.0), (4.3, 78.0), (2.9, 79.2), (0.45, 79.2)], "y",
              17.6, 18.25)  # fmt: skip
    w.box("wall", 0.45, 4.3, 17.6, 18.25, FOOT, 77.0)
    w.box("stone", -13.3, -11.85, 14.1, 15.65, 78.9, 80.1)
    w.m.rod("white", (-6.95, 2.65, 84.6), (-6.95, 2.65, 87.34), 0.05, 0.03, 5)  # the flagpole


def build() -> Model:
    """The house in metres: x and y from the anchor in the axes of the entrance front, z from the
    drive before the door."""
    w = _House("olveston")
    _walls(w)
    _roofs(w)
    _gables(w)
    for at in (-4.1, 2.5):
        _bay(w, at)
    _tower(w)
    _porch(w)
    _bow(w)
    _loggia(w)
    _windows(w)
    _chimneys(w)
    return w.m.placed(TURN, ANCHOR, DATUM)
