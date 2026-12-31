# SPDX-License-Identifier: AGPL-3.0-or-later
"""The main building of Otago Boys' High School, Dunedin (Robert Lawson, 1885). The record
beside this file (``otago_boys_high.json``) gives the sources, the rights and the position.

Built in the building's own axes: x runs along the front on Arthur Street, to the right as
seen from the street, and y runs back from it. The building is the same either side of x = 0.

**Measured** in open LiDAR (2021): the lines of the walls, every roof, the tips of the gables,
the chimneys, and the plan and height of both towers and their turrets.

**Measured in photographs** whose cameras were worked out from the LiDAR: the windows, bands,
bays, porch and tower of the front, and the south side of its end pavilion.

**Measured in a view of about 1890**, in the same way: the windows and doors of the south side and
the back. No recent open photograph shows them. The north side is taken as the mirror of the
south, which its roofs are in LiDAR.

**Simplified or left out:** carving, the arms on the tower, joints in the stone, corbels under
the eaves, drain pipes, the flag. The wide roof with a flat top over the old
hall isn't in the old views. It is a plain shape here, from LiDAR alone.
"""

from __future__ import annotations

import itertools
import math

import numpy as np

from three_dgeo_tiles.buildings.models.church import pointed
from three_dgeo_tiles.buildings.models.mesh import Model, Point, Solid
from three_dgeo_tiles.buildings.models.walls import Front, Section, bow, rect

#: The ground at the front door, which is height 0 in the finished model.
DATUM = 87.3
FOOT = 86.3
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN, ANCHOR = 71.07, (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#575049", 0.95),
    "stone": ("#d3cbb8", 0.85),
    "ledge": ("#8f897c", 0.9),
    "slate": ("#464b54", 0.7),
    "deck": ("#8b8f92", 0.7),
    "door": ("#3b4250", 0.6),
    "white": ("#e8e8e6", 0.5),
    "glass": ("#2b3134", 0.25),
}

#: Heights of the front: the ledge over the plinth, the two ledges between the floors, the eaves.
PLINTH, LOW, HIGH, EAVE = 89.0, 92.8, 93.65, 96.4
#: The windows of the two floors: sill, bar, top.
GROUND, FIRST = (89.65, 90.9, 92.1), (94.2, 95.5, 96.62)
#: The front of the wings, of the pavilions and of the tower, and the back of the front range.
WING, PAV, FACE, BACK = -21.55, -24.0, -24.27, -14.5


class _School(Front):
    """Adds the parts of this building. Every part of a front stands on its line y = 0."""

    def shaft(self, material: str, outline: Section, at: tuple[float, float], sides: int = 4) -> None:  # noqa: E501  # fmt: skip
        self.m.tapered(material, at, outline, sides)

    def lights(self, at: float, n: int, z: tuple[float, float, float], step: float = 0.68, half: float = 0.27, frame: bool = True, flat: bool = False, out: float = 0.0, toothed: bool = False) -> None:  # noqa: E501  # fmt: skip
        """A window of ``n`` lights side by side, with a stone bar across them."""
        sill, bar, top = z
        wide = step * n / 2
        if frame:
            self.on("stone", rect(wide + 0.17, sill - 0.08, top + 0.2), at, out + 0.07)
            # the long and short stones at its sides
            for z0 in (sill + 0.35, bar + 0.1) if toothed else ():
                self.on("stone", rect(wide + 0.4, z0, z0 + 0.5), at, out + 0.05)
        for k in range(n):
            x = at + (k - (n - 1) / 2) * step
            head = [(half, top), (-half, top)] if flat else bow(half, 0.1, top - 0.1, 2)
            self.on("glass", [(-half, sill), (half, sill), *head], x, out + 0.11)
        self.on("stone", rect(wide - 0.05, bar - 0.06, bar + 0.08), at, out + 0.16)

    def ledges(self, x0: float, x1: float, high: bool = True) -> None:
        self.box("ledge", x0, x1, -0.12, 0.2, PLINTH - 0.1, PLINTH + 0.06)
        for z in (LOW, HIGH) if high else (LOW,):
            self.box("ledge", x0, x1, -0.14, 0.2, z, z + 0.1)
            self.box("stone", x0, x1, -0.08, 0.2, z - 0.14, z)

    def corner(self, x: float, inward: int, z0: float, z1: float, step: float = 1.05) -> None:
        """The pale stones at a corner, long and short in turn."""
        a, b = sorted((x, x + inward * 0.3))
        self.box("stone", a, b, -0.04, 0.2, z0, z1)
        n = round((z1 - z0) / step) if step else 0
        for k in range(n):
            z = z0 + (k + 0.25) * (z1 - z0) / n
            a, b = sorted((x + inward * 0.25, x + inward * 0.6))
            self.box("stone", a, b, -0.04, 0.1, z, z + step / 2)

    def coping(self, at: float, half: float, z0: float, top: float, depth: float = 0.5) -> None:
        for s in (-1, 1):
            low = at + s * (half + 0.12)
            edge = [(at, top - 0.05), (at + s * half, z0 - 0.05), (low, z0 + 0.03), (at, top + 0.2)]
            self.m.prism("ledge", edge, "y", -0.1, depth)

    def gable(self, at: float, half: float, z0: float, top: float, back: float) -> None:
        """A gable of dark stone with its coping, and the roof behind it."""
        self.m.prism("wall", [(at - half, z0), (at + half, z0), (at, top)], "y", 0.0, 0.45)
        self.m.prism("slate", [(at - half, z0 - 0.3), (at + half, z0 - 0.3), (at, top - 0.3)], "y",
                     0.4, back)  # fmt: skip
        self.coping(at, half, z0, top)
        tip = 0.4 if half > 2 else 0.28
        slope = (top - z0) / half
        self.on("stone", [(at - tip, top - tip * slope), (at + tip, top - tip * slope), (at, top)],
                0.0, 0.04)  # fmt: skip

    def slot(self, at: float, z: float) -> None:
        """The small pointed opening in a gable."""
        self.on("stone", pointed(0.3, 0.3, z + 0.3, z - 0.3, 1), at, 0.05)
        self.on("glass", pointed(0.11, 0.2, z + 0.15, z - 0.3, 2), at, 0.09)

    def notched(self, plan: Section, z0: float, z1: float, wide: float) -> None:
        """The top of a bay: a pale parapet with notches in it."""
        self.upright("stone", plan, z0, z1 - 0.3)
        sides = list(itertools.pairwise(plan[1:-1]))
        for (ax, ay), (bx, by) in sides:
            run = math.dist((ax, ay), (bx, by))
            tx, ty = (bx - ax) / run, (by - ay) / run
            n = 4 if len(sides) == 3 and ay == by else 2
            for k in range(n):
                a = 0.0 if k == 0 else (k - 0.5) * run / (n - 1) + wide / 2
                b = run if k == n - 1 else (k + 0.5) * run / (n - 1) - wide / 2
                corners = [(ax + tx * u - ty * d, ay + ty * u + tx * d)
                           for u, d in ((a, 0.0), (b, 0.0), (b, 0.35), (a, 0.35))]  # fmt: skip
                self.upright("stone", corners, z1 - 0.35, z1)


def _bay_plan(front: float, outer: float, depth: float, by: float = 0.0) -> Section:
    f = front + 0.4 * by
    return [
        (-outer - by, 0.3),
        (-outer - by, 0.0),
        (-f, -depth - by),
        (f, -depth - by),
        (outer + by, 0.0),
        (outer + by, 0.3),
    ]


def _bay(w: _School, size: tuple[float, float, float], layers: list[tuple[str, float, float, float]], floors: list[tuple[float, float, float]], flat: bool) -> None:  # noqa: E501  # fmt: skip
    """A bay with three lights in front and one on each slanting side."""
    front, outer, depth = size
    for material, by, z0, z1 in layers:
        w.upright(material, _bay_plan(front, outer, depth, by), z0, z1)
    turn = math.degrees(math.atan2(depth, outer - front))
    middle = ((front + outer) / 2, -depth / 2)
    for s in (-1, 1):
        side = _School("bay side")
        for sill, bar, top in floors:
            side.lights(0.0, 1, (sill, bar, top), 0.8, 0.3, False, flat)
            for z in (sill + 0.3, top - 0.75):  # dark stones by the corners
                side.on("wall", rect(0.12, z, z + 0.5), -s * 0.75, 0.03)
        w.put(side, s * turn, (s * middle[0], middle[1]))
    ahead = _School("bay front")
    for sill, bar, top in floors:
        ahead.lights(0.0, 3, (sill, bar, top), 0.71, 0.28, False, flat)
    w.put(ahead, 0.0, (0.0, -depth))


def _pavilion() -> _School:
    """The front of an end pavilion, about its middle."""
    w = _School("pavilion")
    half = 3.72
    w.box("wall", -half, half, 0.0, 0.5, FOOT, 97.0)
    w.ledges(-half, half)
    for s in (-1, 1):
        w.corner(s * half, -s, 87.2, 96.8)
        w.box("stone", s * half - 0.22, s * half + 0.22, -0.2, 0.3, 96.45, 97.15)
        w.shaft("stone", [(0.17, 97.1), (0.17, 97.45), (0.03, 97.95)], (s * half, 0.05))
    w.gable(0.0, half, 96.95, 101.3, 4.0)
    w.slot(0.0, 99.1)
    _bay(w, (1.35, 2.6, 1.79),
         [("wall", 0.0, FOOT, PLINTH), ("ledge", 0.1, PLINTH - 0.1, PLINTH + 0.06),
          ("stone", 0.0, PLINTH, 92.4), ("wall", 0.0, 92.4, LOW),
          ("ledge", 0.1, LOW, LOW + 0.1), ("wall", 0.0, LOW, HIGH),
          ("ledge", 0.1, HIGH, HIGH + 0.1),
          ("wall", 0.0, HIGH, 94.05), ("stone", 0.0, 94.05, 96.95), ("wall", 0.0, 96.95, 97.25),
          ("ledge", 0.14, 97.25, 97.4)],
         [(89.55, 90.9, 92.05), (94.15, 95.5, 96.68)], False)  # fmt: skip
    w.notched(_bay_plan(1.35, 2.6, 1.79), 97.3, 98.08, 0.2)
    for x in (-1.13, 1.13):
        w.on("stone", rect(0.35, LOW + 0.1, HIGH), x, 1.83)
    return w


def _wing(s: int) -> _School:
    """The front between the tower and a pavilion. ``s`` is -1 on the left of the tower."""
    w = _School("wing")
    a, b = sorted((s * 3.5, s * 11.1))
    w.box("wall", a, b, 0.0, 0.5, FOOT, EAVE - 0.3)
    w.ledges(a, b)
    w.box("stone", a, b, -0.06, 0.5, EAVE - 0.35, EAVE - 0.08)
    w.box("ledge", a, b, -0.2, 0.5, EAVE - 0.08, EAVE + 0.02)
    for at in (s * 5.4, s * 9.36):
        w.box("wall", at - 1.28, at + 1.28, -0.04, 0.5, EAVE - 0.4, 97.35)
        w.on("stone", rect(1.3, 96.85, 97.0), at, 0.12)
        for t in (-1, 1):
            w.on("stone", rect(0.17, 96.4, 97.35), at + t * 1.12, 0.1)
        w.gable(at, 1.28, 97.3, 99.42, 2.9)
        w.slot(at, 97.75)
        w.lights(at, 3, FIRST, 0.62, 0.25, toothed=True)
        w.lights(at, 3, GROUND, 0.66, 0.27, toothed=True)
    for z0, z1, n in ((87.4, 92.5, 4), (93.35, 95.55, 2)):  # the strip that carries a pipe
        w.on("stone", rect(0.2, z0, z1), s * 7.42, 0.1)
        for k in range(n):
            z = z0 + (k + 0.4) * (z1 - z0) / n
            w.on("glass", rect(0.06, z, z + 0.24), s * 7.42, 0.12)
    return w


def _side() -> _School:
    """The outer side of an end pavilion, as the south one is seen: x runs from its back corner
    (0) to its front corner."""
    w = _School("side")
    long = BACK - PAV
    w.box("wall", 0.0, long, 0.0, 0.5, FOOT, 96.7)
    w.ledges(0.0, long)
    w.box("stone", 0.0, long, -0.08, 0.5, 96.45, 96.7)
    for x, s in ((0.0, 1), (long, -1)):
        w.corner(x, s, 87.2, 96.45, 1.55)
    at = long - 4.6
    w.box("wall", at - 2.5, at + 2.5, -0.06, 0.5, 96.0, 97.15)
    for s in (-1, 1):
        w.box("stone", at + s * 2.4 - 0.2, at + s * 2.4 + 0.2, -0.16, 0.4, 96.1, 97.2)
        w.shaft("stone", [(0.15, 97.15), (0.03, 97.8)], (at + s * 2.4, 0.05))
    w.gable(at, 2.5, 97.1, 99.95, 3.4)
    w.on("stone", rect(1.75, 97.3, 97.5), at, 0.06)
    w.on("stone", rect(0.2, 97.7, 98.9), at, 0.06)
    w.on("stone", rect(0.45, 98.1, 98.45), at, 0.06)
    for x, n in ((at, 4), (long - 1.15, 1), (1.1, 1)):
        w.lights(x, n, FIRST if n > 1 else (94.25, 95.0, 95.85), 0.6, 0.24)
        w.lights(x, n, GROUND if n > 1 else (89.75, 90.7, 91.6), 0.6, 0.24)
    return w


def _tower_side(kind: str) -> _School:
    """One side of the front tower above the roofs, seen from outside, about its middle."""
    w = _School("tower side")
    # the arms over the parapet, and the rails and posts beside them
    w.box("stone", -1.26, 1.26, 0.0, 0.35, 105.2, 107.2)
    w.box("ledge", -1.32, 1.32, -0.06, 0.4, 107.2, 107.3)
    w.on("stone", [(-0.8, 107.25), (0.8, 107.25), *bow(0.8, 0.5, 107.3, 4)], 0.0, 0.05, 0.35)
    w.on("ledge", [(-0.62, 105.5), (0.62, 105.5), (0.62, 106.75), (-0.62, 106.75)], 0.0, 0.06)
    w.on("stone", rect(0.45, 105.65, 106.55), 0.0, 0.1)
    for s in (-1, 1):
        a, b = sorted((s * 1.2, s * 2.7))
        for z0, z1, m in ((105.2, 105.5, "stone"), (106.4, 106.68, "stone"), (106.68, 106.8, "ledge")):  # noqa: E501  # fmt: skip
            w.box(m, a, b, 0.0, 0.3, z0, z1)
        for x in (1.68, 2.13):
            w.box("stone", s * x - 0.07, s * x + 0.07, 0.03, 0.27, 105.45, 106.45)
    top = 104.3
    if kind == "front":
        w.lights(0.0, 3, (102.6, 103.6, top), 0.6, 0.23, True, True, -0.03)
    elif kind == "side":
        w.box("stone", -2.6, 2.6, -0.05, 0.1, 101.85, 102.1)
        w.lights(0.0, 4, (102.3, 103.5, top), 0.6, 0.23, True, True, -0.03)
    else:
        w.lights(0.0, 3, (98.8, 100.6, 102.9), 0.8, 0.3, True, True, -0.03)
    return w


def _pier(w: _School, sx: int, sy: int, mid: float) -> None:
    """A corner of the front tower, with its turret."""
    x, y = sx * 3.25, mid + sy * 3.35
    grow, half = 0.08, 0.65
    foot = [(half, FOOT), (half, 97.2), (half + 0.12, 97.26), (half + 0.12, 97.38), (half, 97.42),
            (half + 0.02, 98.05), (half + 0.1, 98.2)]  # fmt: skip
    shaft = [(half, 98.3), (half, 104.0), (half + 0.1, 104.05), (half + 0.1, 104.15), (half, 104.2),
             (half, 104.7), (half + 0.2, 105.0), (half + 0.02, 105.2),
             (half + 0.02, 106.55)]  # fmt: skip
    w.shaft("stone", foot + shaft if sy < 0 else [(half, 97.0), *shaft[1:]], (x, y))
    sides = [(90.0 * sx, (x + sx * half, y)), (0.0 if sy < 0 else 180.0, (x, y + sy * half))]
    for turn, at in sides:
        face = _School("pier")
        low = [(87.5 + 1.2 * k, 97.0) for k in range(8)]
        high = [(98.5 + 1.1 * k, 103.95) for k in range(5)]
        strips = [(87.3, 97.1, 0.2), (98.35, 103.95, 0.2)]
        strips += [(104.25, 104.6, 0.45), (105.35, 105.65, 0.45)]
        for z0, z1, wide in strips if sy < 0 else strips[1:]:
            face.on("wall", rect(wide, z0, z1), 0.0, 0.03, 0.1)
        for z, stop in low + high if sy < 0 else high if turn != 180.0 else []:
            if z + 0.55 < stop:
                face.on("wall", rect(0.4, z, z + 0.55), 0.0, 0.03, 0.1)
        w.put(face, turn, at)
    w.shaft("ledge", [(half + grow, 106.55), (half + grow, 106.65), (0.6, 107.0)], (x, y))
    w.shaft("stone", [(0.6, 107.0), (0.6, 107.4), (0.52, 107.5), (0.52, 107.7), (0.46, 107.8),
                      (0.46, 109.35), (0.62, 109.55), (0.62, 110.0), (0.55, 110.05),
                      (0.55, 110.5)], (x, y))  # fmt: skip
    steps = [(0.5, 110.45)]
    for k in range(4):  # the stepped point
        r, z = 0.5 - 0.095 * k, 110.45 + 0.36 * k
        steps += [(r + 0.03, z + 0.14), (r - 0.11, z + 0.36)]
    w.shaft("ledge", steps, (x, y))
    w.shaft("ledge", [(0.12, 111.8), (0.12, 112.3), (0.24, 112.5), (0.24, 112.85), (0.03, 113.1)],
            (x, y))  # fmt: skip


def _tower(w: _School) -> None:
    back = -16.9
    mid = (FACE + back) / 2
    w.box("wall", -3.6, 3.6, FACE, back, FOOT, 105.1)
    w.box("deck", -3.3, 3.3, FACE + 0.3, back - 0.3, 105.0, 105.2)
    for by, m, z0, z1 in ((0.12, "ledge", 97.26, 97.38), (0.03, "stone", 97.38, 98.06),
                          (0.1, "ledge", 98.06, 98.2), (0.06, "stone", 104.55, 104.8),
                          (0.16, "ledge", 104.8, 104.92), (0.2, "stone", 104.92, 105.1),
                          (0.24, "ledge", 105.1, 105.2)):  # fmt: skip
        w.box(m, -3.6 - by, 3.6 + by, FACE - by, back + by, z0, z1)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _pier(w, sx, sy, mid)
    w.put(_tower_side("front"), 0.0, (0.0, FACE - 0.05))
    w.put(_tower_side("back"), 180.0, (0.0, back + 0.05))
    for s in (-1, 1):
        w.put(_tower_side("side"), s * 90.0, (s * 3.65, mid))
        low = _School("tower foot side")  # beside the wings
        low.lights(0.0, 1, (94.25, 95.7, 96.65), 0.7, 0.27)
        low.lights(0.0, 1, (89.7, 91.1, 92.1), 0.7, 0.27)
        low.box("ledge", -1.0, 1.2, -0.12, 0.2, LOW, LOW + 0.14)
        w.put(low, s * 90.0, (s * 3.6, -22.5))
    bay = _School("tower bay")
    _bay(bay, (1.35, 2.2, 1.9),
         [("wall", 0.0, 92.9, 94.1), ("stone", 0.0, 94.1, 97.0), ("wall", 0.0, 97.0, 97.3),
          ("ledge", 0.14, 97.3, 97.44), ("stone", 0.0, 97.44, 98.02),
          ("ledge", 0.12, 98.02, 98.18), ("wall", 0.0, 98.18, 98.42), ("stone", 0.0, 98.42, 101.3),
          ("wall", 0.0, 101.3, 101.75), ("ledge", 0.14, 101.75, 101.9)],
         [(94.25, 96.0, 96.8), (98.55, 100.25, 100.9)], True)  # fmt: skip
    bay.notched(_bay_plan(1.35, 2.2, 1.9), 101.85, 102.65, 0.24)
    w.put(bay, 0.0, (0.0, FACE))
    w.m.rod("white", (0.0, mid, 105.1), (0.0, mid, 115.05), 0.06, 0.045, 4)
    _porch(w)


def _porch(w: _School) -> None:
    """The entrance between its two turrets, at the foot of the tower."""
    face, inner = -26.95, 1.33
    for s in (-1, 1):
        a, b = sorted((s * inner, s * 2.2))
        w.box("stone", a, b, face, FACE, FOOT, 92.8)
        at = (s * 2.18, -26.8)
        w.shaft("stone", [(0.74, FOOT), (0.74, 88.0), (0.68, 88.1), (0.68, 92.75), (0.8, 92.85),
                          (0.8, 92.95), (0.66, 93.05), (0.66, 93.95), (0.8, 94.05), (0.8, 94.14),
                          (0.68, 94.2), (0.68, 94.5)], at, 8)  # fmt: skip
        for k in range(8):
            part = _School("turret side")
            part.on("stone", rect(0.2, 94.4, 94.95), 0.0, 0.0, 0.2)
            w.put(part, 45.0 * k, _spoke(at, 45.0 * k, 0.68))
            if k in (0, 1, 7):  # the sides that can be seen
                holes = _School("turret holes")
                for z in (89.05, 89.8, 90.55, 91.3, 92.05):
                    holes.on("glass", rect(0.1, z, z + 0.3), 0.0, 0.02, 0.1)
                if k == 0:
                    holes.on("glass", rect(0.1, 93.35, 93.65), 0.0, 0.0, 0.1)
                w.put(holes, 45.0 * k, _spoke(at, 45.0 * k, 0.68))
    head = pointed(inner, 1.2, 91.0, 87.3, 4)[1:-1]
    for (ax, az), (bx, bz) in itertools.pairwise(head):  # over the arch
        piece = [(ax, az), (ax, 92.8), (bx, 92.8), (bx, bz)]
        w.m.prism("stone", piece, "y", face, face + 0.6)
    w.box("ledge", -1.6, 1.6, face - 0.14, FACE, 92.8, 92.95)
    w.box("stone", -1.6, 1.6, face, face + 0.3, 92.95, 93.3)
    w.box("deck", -1.6, 1.6, face + 0.25, FACE, 92.95, 93.0)
    for a, b in ((-1.6, -0.98), (-0.7, -0.14), (0.14, 0.7), (0.98, 1.6)):
        w.box("stone", a, b, face, face + 0.3, 93.25, 93.55)
        w.box("ledge", a, b, face - 0.03, face + 0.33, 93.55, 93.6)
    door = _School("door")
    door.on("stone", rect(1.33, 87.3, 92.7), 0.0, 0.05)
    door.on("door", pointed(0.75, 0.42, 91.05, 87.4, 3), 0.0, 0.1)
    for s in (-1, 1):
        door.on("glass", rect(0.2, 87.5, 91.1), s * 1.08, 0.1)
        door.on("glass", pointed(0.22, 0.25, 90.2, 88.3, 2), s * 0.36, 0.13)
    door.on("glass", [(0.62, 90.95), *bow(0.62, 0.42, 91.0, 3), (-0.62, 90.95)], 0.0, 0.13)
    w.put(door, 0.0, (0.0, FACE))
    w.box("ledge", -1.4, 1.4, face - 0.3, FACE, FOOT, 87.42)


def _spoke(at: tuple[float, float], turn: float, r: float) -> tuple[float, float]:
    a = math.radians(turn)
    return at[0] + r * math.sin(a), at[1] - r * math.cos(a)


def _hip(w: _School, material: str, base: tuple[float, float, float, float], z0: float, deck: tuple[float, float, float, float], z1: float) -> None:  # noqa: E501  # fmt: skip
    """A roof with four slopes up to a flat top (or a ridge)."""
    (a0, a1, b0, b1), (c0, c1, d0, d1) = base, deck
    low: list[Point] = [(a0, b0, z0), (a1, b0, z0), (a1, b1, z0), (a0, b1, z0)]
    top: list[Point] = [(c0, d0, z1), (c1, d0, z1), (c1, d1, z1), (c0, d1, z1)]
    tris = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    for k in range(4):
        j = (k + 1) % 4
        tris += [(k, j, 4 + j), (k, 4 + j, 4 + k)]
    w.m.add(material, [*low, *top], tris)


def _low_side() -> _School:
    """The low south side in its own axes: x runs from the back (0 at y = 19.07) to the front."""
    w = _School("low side")
    # the hall's wall, 3.67 m behind the end of the back range
    wall = _School("hall wall")
    wall.box("wall", 8.0, 34.0, 0.0, 0.5, FOOT, 93.5)
    wall.box("ledge", 8.0, 34.0, -0.1, 0.2, 88.5, 88.62)
    wall.box("stone", 8.0, 34.0, -0.1, 0.5, 93.2, 93.45)
    for at in (13.1, 16.45, 26.55, 29.2):
        wall.lights(at, 3, (88.75, 90.8, 91.85), 0.62, 0.25, flat=True)
    w.put(wall, 0.0, (0.0, 3.67))
    # the gable end of the back range
    w.box("wall", 0.0, 8.17, 0.0, 0.5, FOOT, 92.9)
    w.gable(4.08, 4.08, 92.85, 97.65, 0.6)
    w.box("ledge", 0.0, 8.17, -0.1, 0.2, 88.5, 88.62)
    w.box("stone", 0.0, 8.17, -0.08, 0.2, 92.4, 92.6)
    w.lights(4.15, 4, (88.95, 90.55, 91.8), 0.62, 0.24, flat=True)
    w.lights(4.15, 3, (93.15, 94.3, 95.1), 0.5, 0.2, flat=True)
    for x, s in ((0.0, 1), (8.17, -1)):
        w.corner(x, s, 87.2, 92.8, 1.9)
    # the side door under its gable
    porch = _School("side porch")
    porch.box("wall", -2.3, 2.3, 0.0, 3.2, FOOT, 93.1)
    porch.gable(0.0, 2.3, 93.0, 95.7, 4.0)
    porch.on("stone", pointed(0.8, 0.7, 90.4, 87.3, 2), 0.0, 0.06)
    porch.on("door", pointed(0.55, 0.5, 90.35, 87.3, 2), 0.0, 0.1)
    for s in (-1, 1):
        porch.corner(s * 2.3, -s, 87.2, 93.0, 0.0)
    w.put(porch, 0.0, (19.65, 0.72))
    # the small room beside the pavilion
    room = _School("room")
    room.box("wall", -1.75, 1.75, 0.0, 3.0, FOOT, 93.3)
    room.box("stone", -1.75, 1.75, -0.06, 0.2, 93.05, 93.3)
    room.lights(-0.35, 4, (89.5, 90.8, 91.9), 0.6, 0.23, flat=True)
    w.put(room, 0.0, (31.95, 0.82))
    return w


def _roofs(w: _School) -> None:
    m = w.m
    # the front range and its end pavilions
    ridge = [(WING, EAVE), (-18.0, 100.6), (BACK, EAVE)]
    m.prism("slate", ridge, "x", -14.8, 14.8)
    w.box("wall", -11.1, 11.1, -16.0, BACK, FOOT, EAVE)
    for s in (-1, 1):
        mid = s * 14.77
        ridge = [(mid - 3.75, 96.45), (mid, 100.7), (mid + 3.75, 96.45)]
        m.prism("slate", ridge, "y", PAV + 0.3, BACK - 0.2)
        a, b = sorted((s * 11.05, s * 11.6))
        w.box("wall", a, b, PAV, WING + 0.2, FOOT, 96.6)
        a, b = sorted((s * 10.93, s * 11.6))
        w.box("ledge", a, b, PAV, WING + 0.2, LOW, LOW + 0.1)
        # chimneys: one is wide from front to back, the other from side to side
        cx, cy, hx, hy = (-8.0, -17.05, 0.3, 0.6) if s < 0 else (7.05, -16.8, 0.6, 0.3)
        w.box("ledge", cx - hx - 0.1, cx + hx + 0.1, cy - hy - 0.1, cy + hy + 0.1, 98.5, 100.6)
        w.box("stone", cx - hx, cx + hx, cy - hy, cy + hy, 100.0, 102.8)
        w.box("stone", cx - hx - 0.12, cx + hx + 0.12, cy - hy - 0.12, cy + hy + 0.12, 102.8, 103.25)  # noqa: E501  # fmt: skip
        for t in (-1, 1):
            x, y = (cx, cy + t * 0.5) if s < 0 else (cx + t * 0.5, cy)
            w.box("ledge", x - 0.24, x + 0.24, y - 0.24, y + 0.24, 103.2, 103.58)
        # the back range's end, the room by the pavilion
        a, b = sorted((s * 7.0, s * 18.4))
        w.box("wall", a, b, 10.95, 18.8, FOOT, 92.95)
        ridge = [(10.9, 93.0), (15.0, 97.5), (19.07, 93.0), (19.07, 92.0), (10.9, 92.0)]
        m.prism("slate", ridge, "x", s * 7.0, s * 18.2)
        room = [(s * 17.75, 93.3), (s * 16.4, 95.0), (s * 14.0, 93.4), (s * 14.0, 93.0), (s * 17.75, 93.0)]  # noqa: E501  # fmt: skip
        m.prism("slate", room, "y", -14.6, -11.1)
    # the later roof over the old hall, and the flat roofs in front of it
    _hip(w, "slate", (-14.45, 14.45, -11.5, 10.9), 93.7, (-8.35, 8.35, -5.8, 5.0), 99.7)
    w.box("wall", -14.7, 14.7, -11.5, 11.0, FOOT, 93.45)
    w.box("wall", -14.7, 14.7, -14.6, -11.4, FOOT, 92.6)
    w.shaft("slate", [(1.15, 99.6), (1.15, 100.4), (0.75, 101.1), (0.75, 101.4), (0.05, 102.4)],
            (0.0, -0.5))  # fmt: skip
    w.box("deck", -14.3, 14.3, -14.6, -11.3, 92.5, 92.93)
    w.box("wall", -8.95, 8.95, -14.6, -11.35, FOOT, 96.1)
    for x0, x1, y0, y1 in ((-9.0, 9.0, -11.95, -11.65), (-9.0, -8.75, -14.5, -11.65), (8.75, 9.0, -14.5, -11.65)):  # noqa: E501  # fmt: skip
        w.box("stone", x0, x1, y0, y1, 96.0, 97.1)
    # the room behind the front tower, and the raised hall at the back
    w.box("wall", -4.3, 4.3, -17.0, -14.5, FOOT, 98.4)
    w.box("stone", -4.35, 4.35, -14.85, -14.45, 98.3, 99.3)
    w.box("wall", -7.45, 7.45, 10.5, 21.35, FOOT, 98.05)
    for x0, x1, y0, y1 in ((-7.5, 7.5, 10.45, 10.8), (-7.5, 7.5, 21.1, 21.4), (-7.5, -7.2, 10.5, 21.4), (7.2, 7.5, 10.5, 21.4)):  # noqa: E501  # fmt: skip
        w.box("stone", x0, x1, y0, y1, 98.0, 99.35)
    _hip(w, "slate", (-6.4, 6.4, 10.5, 21.0), 98.0, (-2.2, 2.2, 15.8, 16.8), 100.8)
    w.shaft("slate", [(0.4, 100.5), (0.4, 101.3), (0.1, 101.7), (0.03, 103.4)], (0.0, 15.9))


def _back(w: _School) -> None:
    """The back: a small gabled block on each side, and the lower tower."""
    for s in (-1, 1):
        block = _School("back block")
        block.box("wall", -2.3, 2.3, 0.0, 6.0, FOOT, 95.4)
        block.gable(0.0, 2.3, 95.3, 97.75, 6.0)
        block.box("stone", -2.3, 2.3, -0.08, 0.2, 91.95, 92.1)
        block.lights(0.0, 3, (92.45, 93.4, 94.1), 0.6, 0.24, flat=True)
        block.on("stone", rect(0.75, 87.3, 91.0), 0.0, 0.06)
        block.on("door", rect(0.5, 87.4, 90.6), 0.0, 0.1)
        for t in (-1, 1):
            block.corner(t * 2.3, -t, 87.2, 94.2, 0.0)
        w.put(block, 180.0, (s * 8.85, 23.2))
        flank = _School("back flank")  # the block's outer side, and the wall beside it
        flank.lights(0.0, 1, (88.7, 90.6, 91.4), 0.7, 0.28)
        w.put(flank, s * 90.0, (s * 11.15, 21.0))
        wall = _School("back wall")
        wall.box("wall", -3.8, 3.8, 0.0, 0.5, FOOT, 92.9)
        wall.box("stone", -3.8, 3.8, -0.08, 0.5, 92.6, 92.8)
        wall.box("ledge", -3.8, 3.8, -0.1, 0.2, 88.5, 88.62)
        for at in (-1.85, 1.85):
            wall.lights(at, 3, (88.95, 90.55, 91.7), 0.62, 0.25, flat=True)
        w.put(wall, 180.0, (s * 14.67, 19.07))
    _back_tower(w)


def _back_tower(w: _School) -> None:
    half, mid = 2.22, 23.25
    w.shaft("wall", [(half, FOOT), (half, 102.9)], (0.0, mid))
    for m, by, z0, z1 in (("ledge", 0.1, 91.4, 91.55), ("ledge", 0.1, 92.75, 92.9),
                          ("ledge", 0.1, 98.4, 98.55), ("stone", 0.03, 101.75, 102.0),
                          ("ledge", 0.14, 102.0, 102.15),
                          ("stone", 0.05, 102.15, 103.0)):  # fmt: skip
        w.shaft(m, [(half + by, z0), (half + by, z1)], (0.0, mid))
    for k in range(4):
        side = _School("back tower side")
        for x in (-0.72, 0.72):
            side.on("stone", rect(0.42, 102.9, 103.4), x, 0.05)
        if k != 0:
            side.lights(0.0, 3 if k == 2 else 4, (98.85, 100.4, 101.3), 0.62, 0.25, True, True)
        if k == 2:
            side.lights(0.0, 3, (94.3, 95.8, 96.5), 0.62, 0.25, True, True)
            side.on("stone", pointed(0.95, 0.7, 90.0, 87.3, 3), 0.0, 0.07)
            side.on("door", pointed(0.65, 0.5, 89.9, 87.3, 3), 0.0, 0.11)
        w.put(side, 90.0 * k, _spoke((0.0, mid), 90.0 * k, half))
    w.shaft("deck", [(half - 0.3, 102.8), (half - 0.3, 103.02)], (0.0, mid))
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (sx * 2.02, mid + sy * 2.02)
            w.shaft("stone", [(0.42, FOOT), (0.42, 103.3), (0.35, 103.5), (0.35, 105.45),
                              (0.46, 105.55), (0.46, 105.8)], at)  # fmt: skip
            w.shaft("ledge", [(0.42, 105.8), (0.1, 107.85), (0.18, 108.05),
                              (0.18, 108.35), (0.03, 108.5)], at)  # fmt: skip


def _both(w: _School, part: _School, at: tuple[float, float]) -> None:
    """Puts ``part`` on the south side, and its mirror image on the north side."""
    first = len(w.m.solids)
    w.put(part, -90.0, at)
    for s in w.m.solids[first:]:
        flipped = np.stack([-s.vertices[:, 0], s.vertices[:, 1], s.vertices[:, 2]], axis=1)
        w.m.solids.append(Solid(s.material, flipped, s.triangles[:, ::-1], s.smooth_deg))


def build() -> Model:
    """The school in metres: x and y from the anchor in the axes of the front, z from the
    ground at the front door."""
    w = _School("otago_boys_high")
    for s in (-1, 1):
        w.put(_pavilion(), 0.0, (s * 14.77, PAV))
        w.put(_wing(s), 0.0, (0.0, WING))
        inner = _School("pavilion back")  # the gable over the low roofs
        inner.box("wall", -3.72, 3.72, 0.0, 0.5, FOOT, 97.0)
        inner.gable(0.0, 3.72, 96.95, 101.15, 1.0)
        for z, h in ((97.2, 3.4), (98.8, 1.95)):
            inner.on("stone", rect(h, z - 0.12, z + 0.12), 0.0, 0.05)
        w.put(inner, 180.0, (s * 14.77, BACK))
    south, low = _side(), _low_side()
    _both(w, south, (-18.49, BACK))
    _both(w, low, (-18.47, 19.07))
    _tower(w)
    _roofs(w)
    _back(w)
    return w.m.placed(TURN, ANCHOR, DATUM)
