# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Dunedin Law Courts (John Campbell, 1902). The record beside this file
(``dunedin_law_courts.json``) gives the sources, the rights and the position.

Built in the building's own axes: x runs along the front on Stuart Street, to the right as
seen from the street, and y runs back from it.

**Measured** in open LiDAR (2021): the lines of the walls, every roof, the parapets, the tips of
the gables, the tower's plan and the heights of its roof and railing.

**Measured in photographs** whose cameras were worked out from the LiDAR: the windows, bands,
turrets and porches of the fronts on Stuart Street and Anzac Avenue, and the tower's top.

**Simplified or left out:** carving, the statue's face, joints in the stone, drain pipes, stairs
and gates of iron. **Not seen in any open photograph:** the windows of the south end, which are
left out, and the yard side. The large flat-roofed block at the back is
later. It is a plain box here, from LiDAR alone.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import pointed
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, bow, rect

#: The ground at the door on Stuart Street, which is height 0 in the finished model.
DATUM = 2.8
FOOT = 1.4
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN, ANCHOR = 160.76, (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#5d564b", 0.95),
    "base": ("#68625a", 0.9),
    "stone": ("#d9d0be", 0.85),
    "shade": ("#b9b09e", 0.9),
    "slate": ("#4b5058", 0.7),
    "deck": ("#8d9296", 0.7),
    "copper": ("#83b598", 0.6),
    "lead": ("#828b98", 0.6),
    "iron": ("#8d2f2b", 0.6),
    "brick": ("#9b4a36", 0.9),
    "plain": ("#a9a69e", 0.9),
    "marble": ("#eae8e2", 0.6),
    "white": ("#e8e8e6", 0.5),
    "glass": ("#2b3032", 0.25),
}

#: Heights: the ledge over the plinth, the band of stone between the floors, the cornice, and
#: the bottom and top of the parapet.
PLINTH, BAND, CORNICE, WALK, TOP = 4.2, (8.4, 9.6), 13.0, 13.5, 14.5
#: The tower's middle, and half its width.
TOWER, HALF = (-1.54, -12.57), 2.57


def _ring(radius: float, sides: int) -> Section:
    """A round opening about height 0."""
    turn = [2 * math.pi * k / sides for k in range(sides)]
    return [(radius * math.cos(a), radius * math.sin(a)) for a in turn]


class _Court(Front):
    """Adds the parts of this building. Every part of a front stands on its line y = 0."""

    def lathe(self, material: str, outline: Section, sides: int, at: tuple[float, float]) -> None:
        part = Model("lathe")
        part.turned(material, outline, sides)
        self.put_model(part, 0.0, at)

    def turret(self, x: float, y: float, r: float, z0: float, top: float, corbel: bool = True) -> None:  # noqa: E501  # fmt: skip
        """A small turret with a domed cap and a ball: its shaft starts at ``z0``."""
        cap = top - r - 0.36
        foot = [(0.06, z0 - 1.7 * r), (0.8 * r, z0 - 0.8 * r)] if corbel else []
        head = [
            (r, cap - 0.05),
            (1.2 * r, cap),
            (0.88 * r, cap + 0.6 * r),
            (0.12, cap + r),
            (0.13, top - 0.12),
        ]
        self.lathe("stone", [*foot, (r, z0), *head, (0.03, top)],
                   8 if r > 0.47 else 6, (x, y))  # fmt: skip

    def run_low(self, x0: float, x1: float, y: float = 0.0) -> None:
        self.box("base", x0, x1, y - 0.14, y + 0.3, FOOT, PLINTH)
        for z0, z1 in ((4.68, 4.95), (6.45, 6.7)):
            self.box("stone", x0, x1, y - 0.03, y + 0.3, z0, z1)

    def run(self, x0: float, x1: float, y: float, low: bool = True, hidden: tuple[float, float] = (0.0, 0.0)) -> None:  # noqa: E501  # fmt: skip
        """The bands along a piece of wall whose face is at ``y``. ``hidden`` is the part that a
        gable stands in front of."""
        if low:
            self.run_low(x0, x1, y)
        self.box("stone", x0, x1, y - 0.06, y + 0.3, *BAND)
        self.box("stone", x0, x1, y - 0.16, y + 0.3, BAND[1] - 0.16, BAND[1])
        self.box("stone", x0, x1, y - 0.03, y + 0.3, 11.35, 11.8)
        self.box("shade", x0, x1, y - 0.12, y + 0.3, CORNICE, 13.32)
        self.box("stone", x0, x1, y - 0.3, y + 0.3, 13.32, WALK)
        self.box("stone", x0, x1, y - 0.06, y + 0.3, WALK, TOP - 0.1)
        self.box("lead", x0, x1, y - 0.16, y + 0.4, TOP - 0.1, TOP)
        n = max(1, round((x1 - x0) / 1.8))
        for k in range(n):  # the blind arches of the parapet
            at = x0 + (k + 0.5) * (x1 - x0) / n
            if not hidden[0] < at < hidden[1]:
                self.on("shade", rect(0.68, 13.68, 14.22), at, 0.09 - y, 0.1)

    def lancet(self, at: float, y: float, half: float = 0.42) -> None:
        """An upper window with a pointed head."""
        self.on("stone", pointed(half + 0.33, 1.0, 11.55, 9.6, 2), at, 0.1 - y)
        self.on("glass", pointed(half - 0.03, 0.62, 11.4, 9.75, 2), at, 0.15 - y)

    def pair(self, at: float, y: float, z0: float, z1: float, n: int = 2) -> None:
        """A straight-headed window of ``n`` lights on the ground floor."""
        half = 0.32 * n + 0.2
        self.on("stone", rect(half + 0.2, z1, z1 + 0.42), at, 0.07 - y)
        self.on("stone", rect(half, z0 - 0.15, z1), at, 0.06 - y)
        self.lights(at, n, 0.1 - y, (z0, z1 - 1.0, z1 - 0.2), 0.68, 0.25, 1)

    def bowed(self, at: float, y: float, n: int = 2, step: float = 0.72) -> None:
        """An upper window of ``n`` lights under a low round arch."""
        half = step / 2 * n + 0.2
        self.on("stone", rect(half - 0.02, 9.6, 11.4), at, 0.08 - y)
        wide = half + 0.24 if step > 0.7 else half
        self.on("stone", [(-wide, 11.3), (wide, 11.3), *bow(wide, 0.62, 11.95, 4)], at, 0.13 - y)
        self.lights(at, n, 0.17 - y, (9.8, 11.12, 12.05), step, 0.375 * step)

    def lights(self, at: float, n: int, out: float, z: tuple[float, float, float], step: float, half: float, arc: int = 2) -> None:  # noqa: E501  # fmt: skip
        """Panes with pointed heads side by side. Upstairs there is a bar across them."""
        for k in range(n):
            x = at + (k - (n - 1) / 2) * step
            self.on("glass", pointed(half, half, z[2] - half, z[0], arc), x, out)
        if arc > 1:
            self.on("stone", rect(step * n / 2, z[1] - 0.07, z[1] + 0.07), at, out + 0.03)

    def cross(self, at: float, y: float, z: float, high: float = 1.05) -> None:
        """The stone cross on the point of a gable."""
        self.box("stone", at - 0.16, at + 0.16, y - 0.16, y + 0.16, z - 0.2, z + 0.3 * high)
        self.box("stone", at - 0.07, at + 0.07, y - 0.07, y + 0.07, z, z + high)
        self.box("stone", at - 0.25, at + 0.25, y - 0.07, y + 0.07, z + 0.62 * high, z + 0.8 * high)

    def gable(self, at: float, y: float, half: float, z0: float, top: float, back: float) -> None:
        """A gable of dark stone with pale bands, its coping, and the roof behind it."""
        self.m.prism("wall", [(at - half, z0), (at + half, z0), (at, top)], "y", y, y + 0.45)
        self.m.prism("slate", [(at - half, z0 - 0.3), (at + half, z0 - 0.3), (at, top - 0.25)], "y",
                     y + 0.4, back)  # fmt: skip
        for s in (-1, 1):
            low = at + s * (half + 0.13)
            edge = [
                (at, top - 0.02),
                (at + s * half, z0 - 0.02),
                (low, z0 + 0.05),
                (at, top + 0.22),
            ]
            self.m.prism("lead", edge, "y", y - 0.12, y + 0.5)

    def big_gable(self, at: float, y: float, back: float, seen: bool = True) -> None:
        """One of the five main gables, on a piece of wall that stands ``-y`` forward. No
        photograph shows the one at the south end, so it has no windows."""
        self.box("wall", at - 3.1, at + 3.1, y, 0.5, FOOT, WALK)
        self.run(at - 3.1, at + 3.1, y)
        self.gable(at, y, 2.6, 14.45, 18.0, back)
        self.cross(at, y + 0.2, 18.1, 0.95)
        for z in (15.1, 16.05, 17.0):
            h = 2.6 * (18.0 - z) / 3.55 - 0.1
            self.on("stone", rect(h, z - 0.09, z + 0.09), at, 0.03 - y)
        for s in (-1, 1):
            self.turret(at + s * 3.1, y - 0.05, 0.45, 12.9, 16.0)
        if not seen:
            return
        self.on("stone", [(u, z + 15.7) for u, z in _ring(0.72, 8)], at, 0.1 - y)
        self.on("glass", [(u, z + 15.7) for u, z in _ring(0.42, 6)], at, 0.13 - y)
        for s in (-1, 1):
            self.lancet(at + s * 0.87, y)
            self.pair(at + s * 0.98, y, 4.95, 7.45)


def _pavilion(left: float, right: float, windows: tuple[float, ...]) -> _Court:
    """The end pavilions' fronts on Stuart Street: a gable with a window either side."""
    w = _Court("pavilion")
    w.box("wall", left, right, 0.0, 0.5, FOOT, WALK)
    w.run(left, right, 0.0, hidden=(-3.0, 3.0))
    w.big_gable(0.0, -0.4, 5.0)
    for at in windows:
        w.lancet(at, 0.0)
        w.pair(at, 0.0, 4.95, 7.45)
    return w


def _middle(left: float, right: float, gable: float, windows: tuple[float, ...]) -> _Court:
    """The lower fronts between a pavilion and the tower, each with a small gable."""
    w = _Court("middle")
    w.box("wall", left, right, 0.0, 0.5, FOOT, WALK)
    w.run(left, right, 0.0)
    for at in windows:
        w.bowed(at, 0.0)
        w.pair(at, 0.0, 4.95, 7.45)
    w.gable(gable, 0.0, 1.3, 14.45, 16.35, 3.0)
    w.on("stone", rect(0.75, 15.0, 15.16), gable, 0.03)
    w.on("glass", rect(0.05, 15.2, 15.75), gable, 0.03)
    w.cross(gable, 0.2, 16.4, 0.75)
    for s in (-1, 1):
        w.turret(gable + s * 1.45, 0.0, 0.28, 13.4, 15.75)
    return w


def _east() -> _Court:
    """The front on Anzac Avenue. In its own axes x runs north, from 0 at y = 0."""
    w = _Court("east")
    w.box("wall", -16.1, 15.5, 0.0, 0.5, FOOT, WALK)
    w.run(-16.1, -3.0, 0.0, hidden=(-13.5, -7.4))
    w.run(2.5, 15.5, 0.0, hidden=(6.5, 12.6))
    w.big_gable(9.5, -0.35, 5.0)
    w.big_gable(-10.45, -0.35, 5.0)
    for at in (13.95, 5.55, 3.7, -5.8, -14.45):
        w.lancet(at, 0.0)
    for at in (13.95, -14.45):
        w.pair(at, 0.0, 4.95, 7.45)
    # the bay on the first floor
    plan = [(-3.0, 0.3), (-3.0, -1.6), (-1.6, -2.95), (1.1, -2.95), (2.5, -1.6), (2.5, 0.3)]

    def grown(by: float) -> Section:
        sides = (-1, -1, -0.4, 0.4, 1, 1)
        return [(x + by * s, y if y > 0 else y - by) for (x, y), s in zip(plan, sides, strict=True)]

    for m, by, z0, z1 in (("wall", 0.0, 8.0, WALK), ("stone", 0.06, 11.35, 11.8),
                          ("shade", 0.12, CORNICE, 13.32), ("stone", 0.3, 13.32, WALK),
                          ("stone", 0.06, WALK, TOP), ("lead", 0.16, TOP, TOP + 0.1)):  # fmt: skip
        w.upright(m, grown(by), z0, z1)
    w.bowed(-0.25, -2.95, 3)
    for at, turn in ((1.8, 46.0), (-2.3, -46.0)):
        side = _Court("side")
        side.bowed(0.0, 0.0, 2)
        side.on("shade", rect(0.55, 13.75, 14.3), 0.0, 0.12)
        w.put(side, turn, (at, -2.275))
    w.on("stone", rect(1.0, 14.4, 15.05), -0.25, 3.03, 0.35)
    w.on("stone", rect(0.55, 15.0, 15.45), -0.25, 3.03, 0.35)
    w.on("shade", rect(0.62, 13.75, 15.1), -0.25, 3.08)
    for x, y in ((-3.05, -1.65), (-1.65, -3.0), (1.15, -3.0), (2.55, -1.65)):
        w.turret(x, y, 0.27, 12.75, 15.75)
    _porch(w)
    return w


def _porch(w: _Court) -> None:
    """The porch along the ground floor of the front on Anzac Avenue."""
    x0, x1, face = -7.35, 6.6, -2.8
    door, half = -1.35, 1.4
    for a, b in ((x0, door - half), (door + half, x1)):
        w.box("wall", a, b, face, 0.2, FOOT, 8.3)
        w.box("base", a, b, face - 0.14, 0.2, FOOT, PLINTH + 0.4)
        for z0, z1 in ((4.68, 4.95), (6.45, 6.7)):
            w.box("stone", a, b, face - 0.03, 0.2, z0, z1)
    w.box("wall", door - half, door + half, face + 1.6, 0.2, FOOT, 8.3)
    w.box("base", door - half, door + half, face, 0.2, FOOT, 3.95)
    for k in range(6):
        w.box("base", door - half, door + half, face - 0.3 * (k + 1), face, FOOT, 3.75 - 0.22 * k)
    # the archway, in pale stone between the two middle turrets
    head = pointed(half - 0.15, 1.75, 6.2, 3.9, 4)
    ring = pointed(half + 0.35, 2.1, 6.2, 3.9, 4)
    for (ax, az), (bx, bz), (cx, cz), (dx, dz) in zip(head[1:], ring[1:], ring[2:], head[2:], strict=False):  # noqa: E501  # fmt: skip
        if az > 6.0 and dz > 6.0:
            w.m.prism("stone", [(door + ax, az), (door + bx, bz), (door + cx, cz), (door + dx, dz)],
                      "y", face - 0.12, face + 0.8)  # fmt: skip
    for s in (-1, 1):
        out = door + s * 2.1
        w.box("stone", min(out, door + s * 1.25), max(out, door + s * 1.25), face - 0.1,
              face + 0.8, 3.95, 6.25)  # fmt: skip
        spandrel = [
            (out, 6.2),
            (door + s * 1.75, 6.2),
            (door + s * 1.2, 7.55),
            (door, 8.3),
            (out, 8.3),
        ]
        w.m.prism("stone", spandrel, "y", face - 0.06, face + 0.8)
    w.on("iron", pointed(1.1, 1.5, 6.1, 3.95, 3), door, 0.05 - (face + 1.6))
    w.box("deck", x0 + 0.1, x1 - 0.1, face + 0.1, 0.2, 8.2, 8.55)
    w.box("stone", x0, x1, face - 0.05, face + 0.3, 8.2, 9.1)
    for x in (x0, x1 - 0.3):
        w.box("stone", x, x + 0.3, face, 0.2, 8.2, 9.2)
    w.box("lead", x0, x1, face - 0.14, face + 0.3, 9.1, 9.2)
    w.box("stone", x0, x1, face - 0.14, face + 0.3, 8.2, 8.32)
    w.box("stone", door - 2.0, door + 2.0, face - 0.05, face + 0.3, 9.1, 9.35)
    for at, wide in ((-0.95, 0.38), (0.0, 0.45), (0.95, 0.38)):
        w.box("stone", door + at - wide, door + at + wide, face - 0.05, face + 0.3, 9.3,
              9.75 + (0.2 if at == 0.0 else 0.0))  # fmt: skip
    for k in range(6):
        at = x0 + (k + 0.5) * (x1 - x0) / 6
        w.on("shade", rect(0.55, 8.42, 8.95), at, 0.08 - face, 0.1)
    for at in (4.0, -5.55):
        w.pair(at, face, 4.95, 7.45)
    for x in (-7.5, -3.55, 0.9, 6.3):
        post = (x, face - 0.1)
        w.m.tapered("base", post, [(0.62, FOOT), (0.62, 4.4), (0.5, 4.75)])
        w.lathe("stone", [(0.5, 4.7), (0.5, 5.85), (0.58, 5.95), (0.46, 6.1), (0.46, 8.3)], 8, post)
        w.turret(x, face - 0.1, 0.46, 8.3, 11.05, corbel=False)
    side = _Court("side")  # the porch's north end
    side.run_low(-2.6, 0.0)
    side.pair(-1.3, 0.0, 4.95, 7.45, 1)
    w.put(side, 90.0, (x1, 0.0))


def _south() -> _Court:
    """The south end: LiDAR shows its gable and turrets, and no photograph shows its windows."""
    w = _Court("south")
    w.box("wall", 15.9, 25.3, 0.0, 0.5, FOOT, WALK)
    w.run(15.9, 25.3, 0.0, hidden=(17.1, 23.1))
    w.big_gable(20.1, -0.35, 4.0, seen=False)
    return w


def _west() -> _Court:
    """The low stone front at the west end, with its dormer over the upper window."""
    w = _Court("west")
    w.box("wall", 0.0, 5.55, 0.0, 9.9, FOOT, 13.7)
    w.box("brick", 5.2, 5.58, 0.6, 9.9, FOOT, 13.72)
    w.box("base", 0.0, 5.6, -0.14, 0.3, FOOT, PLINTH)
    for z0, z1 in ((4.68, 4.95), (8.9, 9.25), (11.35, 11.8), (13.3, 13.6)):
        w.box("stone", 0.0, 5.6, -0.04, 0.3, z0, z1)
    for at in (1.5, 4.1):
        w.lancet(at, 0.0, 0.5)
        w.pair(at, 0.0, 4.95, 7.45)
    w.gable(1.5, -0.15, 0.95, 13.6, 16.2, 3.0)
    w.on("stone", pointed(0.75, 1.3, 14.0, 12.6, 3), 1.5, 0.2)
    w.on("glass", pointed(0.4, 0.75, 13.9, 12.8, 3), 1.5, 0.24)
    return w


def _tower_side(front: bool) -> _Court:
    """One side of the tower, seen from outside: x is 0 at its middle, and y at the axis."""
    w = _Court("tower side")
    y = -HALF
    for s in (-1, 1):  # the two strips up the middle, and what they carry
        at = s * 0.99
        w.on("wall", rect(0.2, 14.4, 20.45), at, 0.09 - y)
        w.on("stone", rect(0.2, 20.45, 21.4), at, 0.11 - y)
        w.on("stone", rect(0.27, 21.3, 22.2), at, 0.36 - y, 0.4)
        w.lathe("stone", [(0.03, 23.35), (0.21, 23.75), (0.19, 24.7), (0.24, 24.75), (0.21, 25.0),
                          (0.05, 25.3)], 4, (s * 1.12, y - 0.3))  # fmt: skip
        w.on("stone", rect(0.17, 22.2, 24.3), s * 1.12, 0.24 - y)
        w.on("shade", rect(0.3, 22.75, 23.75), s * 1.62, 0.2 - y)
    # the gabled window
    peak = [(-0.95, 22.2), (0.95, 22.2), (0.95, 24.35), (0.0, 26.05), (-0.95, 24.35)]
    w.m.prism("stone", peak, "y", y - 0.22, y + 0.4)
    for s in (-1, 1):
        w.on("glass", pointed(0.29, 0.42, 23.45, 22.35, 3), s * 0.37, 0.26 - y)
        edge = [(0.0, 26.0), (s * 1.0, 24.2), (s * 1.12, 24.3), (0.0, 26.25)]
        w.m.prism("slate", edge, "y", y - 0.25, y + 0.42)
    w.on("glass", [(u, z + 24.45) for u, z in _ring(0.33, 6)], 0.0, 0.26 - y)
    w.m.prism("slate", [(-0.95, 24.2), (0.95, 24.2), (0.0, 26.0)], "y", y + 0.35, -1.6)
    vent = [(-0.42, 26.95), (0.42, 26.95), (0.0, 27.75)]
    w.m.prism("copper", vent, "y", -1.85, -1.0)
    w.on("shade", [(-0.24, 27.03), (0.24, 27.03), (0.0, 27.5)], 0.0, 1.88)
    # the railing on the roof
    for z in (29.4, 30.5):
        w.box("iron", -0.9, 0.9, -0.92, -0.88, z, z + 0.04)
    for k in range(5):
        x = -0.72 + 0.36 * k
        w.box("iron", x - 0.015, x + 0.015, -0.915, -0.885, 29.25, 30.5)
    if front:
        w.on("stone", rect(0.62, 15.7, 18.55), 0.0, 0.08 - y)
        w.on("shade", pointed(0.4, 0.45, 17.85, 15.9, 3), 0.0, 0.12 - y)
        w.m.prism("stone", [(-0.62, 18.1), (0.62, 18.1), (0.0, 18.75)], "y", y - 0.45, y)
        w.box("stone", -0.1, 0.1, y - 0.4, y, 18.6, 19.15)
        w.lathe(
            "stone", [(0.05, 15.05), (0.3, 15.45), (0.55, 15.7), (0.55, 15.9)], 6, (0.0, y - 0.25)
        )
        w.lathe("marble", [(0.26, 15.9), (0.22, 16.6), (0.27, 17.2), (0.1, 17.5), (0.13, 17.68),
                           (0.03, 17.85)], 6, (0.0, y - 0.3))  # fmt: skip
        for s in (-1, 1):
            w.box("stone", s * 0.55 - 0.07, s * 0.55 + 0.07, y - 0.35, y, 15.9, 18.15)
    else:
        w.on("stone", pointed(0.42, 0.6, 18.2, 16.3, 3), 0.0, 0.08 - y)
        w.on("glass", pointed(0.17, 0.3, 18.15, 16.5, 3), 0.0, 0.12 - y)
    return w


def _tower(w: _Court) -> None:
    m, mid = w.m, TOWER
    x0, x1, y = -4.3, 1.22, -15.4
    w.box("wall", x0, x1, y, -9.6, FOOT, WALK)
    front = _Court("tower foot")
    front.run(x0, x1, 0.0)
    for x in (-2.53, -0.55):
        front.on("wall", rect(0.2, 9.6, CORNICE), x, 0.15)
    front.bowed(mid[0], 0.0, 2, 0.6)
    w.put(front, 0.0, (0.0, y))
    for at, turn in ((x0, -90.0), (x1, 90.0)):
        side = _Court("tower foot side")
        side.box("stone", -1.75, 1.75, -0.06, 0.3, WALK, TOP)
        side.box("stone", -1.75, 1.75, -0.3, 0.3, 13.2, WALK)
        side.box("stone", -1.75, 1.75, -0.03, 0.3, 11.35, 11.8)
        w.put(side, turn, (at, y + 1.75))
    m.tapered("wall", mid, [(HALF, 13.4), (HALF, 20.45)])
    for z in (15.58, 16.91, 18.26, 19.41):
        m.tapered("stone", mid, [(HALF + 0.11, z - 0.13), (HALF + 0.11, z + 0.13)])
    m.tapered("stone", mid, [(HALF, 20.45), (HALF, 21.25), (HALF + 0.2, 21.4), (HALF + 0.2, 21.5),
                             (HALF + 0.08, 21.55), (HALF + 0.08, 22.05), (HALF + 0.25, 22.15),
                             (HALF + 0.05, 22.25), (HALF + 0.05, 24.2), (HALF + 0.12, 24.25),
                             (HALF + 0.12, 24.35)])  # fmt: skip
    m.tapered("slate", mid, [(HALF - 0.1, 24.3), (0.95, 29.15)])
    m.tapered("copper", mid, [(0.93, 29.05), (1.0, 29.1), (1.0, 29.28)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.rod("copper", (mid[0] + sx * 2.44, mid[1] + sy * 2.44, 24.35),
                  (mid[0] + sx * 0.93, mid[1] + sy * 0.93, 29.2), 0.09, 0.09, 4)  # fmt: skip
            w.turret(mid[0] + sx * 2.5, mid[1] + sy * 2.5, 0.48, 21.35, 25.95)
            x, yy = mid[0] + sx * 0.9, mid[1] + sy * 0.9
            m.rod("iron", (x, yy, 29.25), (x, yy, 31.3), 0.025, 0.02, 4)
            w.box("iron", x - 0.17, x + 0.17, yy - 0.015, yy + 0.015, 30.95, 30.99)
            w.box("iron", x - 0.015, x + 0.015, yy - 0.17, yy + 0.17, 30.95, 30.99)
    m.rod("white", (*mid, 29.2), (*mid, 34.7), 0.06, 0.045, 6)
    m.rod("white", (*mid, 34.7), (*mid, 34.85), 0.09, 0.05, 6)
    for k in range(4):
        w.put(_tower_side(k == 0), 90.0 * k, mid)
    _door(w)


def _door(w: _Court) -> None:
    """The entrance on Stuart Street, at the foot of the tower."""
    mid, face = TOWER[0], -16.2
    for s in (-1, 1):
        a, b = sorted((mid + s * 1.45, mid + s * 2.15))
        w.box("wall", a, b, face, -15.3, FOOT, 8.6)
        w.box("base", a, b, face - 0.1, -15.3, FOOT, PLINTH)
        w.box("stone", a, b, face - 0.03, -15.3, 5.9, 8.6)
        x = mid + s * 2.07
        w.turret(x, face - 0.05, 0.4, 7.7, 11.0)
        w.lathe("stone", [(0.4, 9.45), (0.5, 9.55), (0.4, 9.65)], 8, (x, face - 0.05))
    door = _Court("door")
    door.on("stone", rect(1.6, 6.2, 9.5), 0.0, 0.0, 0.8)
    door.on("shade", pointed(1.42, 1.5, 6.75, 6.0, 4), 0.0, 0.05)
    door.on("glass", pointed(1.0, 0.95, 6.75, 6.1, 4), 0.0, 0.09)
    door.box("lead", -1.7, 1.7, -0.12, 0.8, 8.6, 8.72)
    for at, half, top in ((-1.0, 0.36, 9.85), (0.0, 0.42, 9.95), (1.0, 0.36, 9.85)):
        door.on("stone", rect(half, 9.4, top), at, 0.0, 0.3)
    for s in (-1, 1):
        door.on("shade", rect(0.5, 8.85, 9.35), s * 0.65, 0.03, 0.1)
    door.box("iron", -1.2, 1.2, 0.6, 0.85, 3.9, 6.1)
    for k in range(4):
        door.box("base", -1.4, 1.4, -0.35 * k, 0.8, FOOT, 3.9 - 0.25 * k)
    w.put(door, 0.0, (mid, face))


def _hip(w: _Court, base: tuple[float, float, float, float], z0: float, deck: tuple[float, float, float, float], z1: float) -> None:  # noqa: E501  # fmt: skip
    """A roof with four slopes up to a flat top (or a ridge), with copper along its corners."""
    (a0, a1, b0, b1), (c0, c1, d0, d1) = base, deck
    low: list[Point] = [(a0, b0, z0), (a1, b0, z0), (a1, b1, z0), (a0, b1, z0)]
    top: list[Point] = [(c0, d0, z1), (c1, d0, z1), (c1, d1, z1), (c0, d1, z1)]
    tris = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    for k in range(4):
        j = (k + 1) % 4
        tris += [(k, j, 4 + j), (k, 4 + j, 4 + k)]
    w.m.add("slate", [*low, *top], tris)
    for p, q in zip(low, top, strict=True):
        w.m.rod("copper", p, q, 0.09, 0.09, 3)
    for k in range(4):
        if math.dist(top[k], top[(k + 1) % 4]) > 0.3:
            w.m.rod("copper", top[k], top[(k + 1) % 4], 0.09, 0.09, 3)


def _roofs(w: _Court) -> None:
    m = w.m
    ridge = [(-13.3, 13.5), (-10.25, 17.65), (-4.1, 12.75), (-4.1, 11.0), (-13.3, 11.0)]
    m.prism("slate", ridge, "x", -17.0, 13.0)
    w.box("copper", -14.0, 11.0, -10.34, -10.16, 17.55, 17.72)
    ridge = [(-24.75, 13.7), (-21.5, 17.75), (-16.9, 11.8), (-16.9, 11.0), (-24.75, 11.0)]
    m.prism("slate", ridge, "y", -9.0, 10.0)
    w.box("copper", -21.59, -21.41, -8.0, 8.0, 17.63, 17.82)
    _hip(w, (-24.75, -13.5, -14.95, -4.7), 13.6, (-21.9, -16.4, -12.2, -7.7), 17.8)
    _hip(w, (10.2, 21.2, -15.1, -4.6), 13.6, (12.8, 18.4, -12.5, -7.8), 17.8)
    _hip(w, (-24.75, -15.9, 5.0, 15.5), 13.6, (-21.7, -18.5, 8.0, 12.8), 17.8)
    _hip(w, (21.0, 27.8, -14.45, -4.4), 13.4, (24.2, 24.9, -11.7, -7.2), 16.65)
    m.prism("slate", [(-2.3, 14.0), (0.2, 17.55), (2.7, 14.0)], "x", -26.6, -18.9)  # over the bay
    _hip(w, (-28.0, -25.0, -2.4, 2.8), 14.0, (-26.3, -25.2, 0.1, 0.3), 17.4)
    # the roofs behind, which only the sky sees
    hall = [(-4.2, 11.8), (0.4, 16.1), (4.2, 12.0), (4.2, 11.0), (-4.2, 11.0)]
    m.prism("slate", hall, "x", -17.0, -2.4)
    for x in (-14.7, -7.8):  # skylights
        for y0, z0, y1, z1 in ((-2.3, 13.6, -0.3, 15.46), (2.7, 13.64, 1.0, 15.47)):
            pane = [(y0, z0), (y1, z1), (y1, z1 + 0.12), (y0, z0 + 0.12)]
            m.prism("glass", pane, "x", x - 1.6, x + 1.6)
    hall = [(-4.2, 10.3), (0.35, 14.4), (4.3, 10.5), (4.3, 10.0), (-4.2, 10.0)]
    m.prism("slate", hall, "x", -2.5, 22.3)
    m.prism("slate", [(22.2, 12.3), (24.9, 9.0), (24.9, 8.0), (22.2, 8.0)], "y", -4.0, 4.3)


def _yard(w: _Court) -> None:
    """The walls on the yard side, and the later block, all plain."""
    w.box("brick", -25.0, 27.5, -9.0, -4.1, FOOT, 12.0)
    w.box("brick", -25.0, -15.7, -9.0, 15.9, FOOT, 14.0)
    w.box("brick", -16.0, 25.0, -5.0, 4.4, FOOT, 11.05)
    w.box("brick", 22.0, 24.9, -4.2, 4.4, FOOT, 8.9)
    w.box("plain", 24.8, 27.5, -4.2, 4.4, FOOT, 4.0)
    w.box("deck", -16.0, -3.4, 4.0, 11.0, FOOT, 12.15)
    w.m.prism("deck", [(10.9, FOOT), (15.8, FOOT), (15.8, 8.15), (10.9, 11.75)], "x", -16.0, -3.4)
    w.m.prism("plain", [(4.4, FOOT), (17.6, FOOT), (17.6, 15.2), (4.4, 15.75)], "x", -3.2, 28.2)
    w.box("plain", -3.6, -3.1, 4.4, 17.6, FOOT, 14.9)
    w.box("plain", -2.7, 6.1, 10.1, 17.1, 15.0, 18.12)
    w.box("plain", 2.7, 6.1, 5.0, 10.3, 15.0, 18.4)
    w.box("plain", -0.5, 2.8, 7.0, 9.1, 15.0, 17.2)


def build() -> Model:
    """The courts in metres: x and y from the anchor in the axes of the front, z from the
    ground at the door on Stuart Street."""
    w = _Court("dunedin_law_courts")
    w.put(_pavilion(-6.5, 5.45, (-5.0, 4.3)), 0.0, (-18.8, -15.5))
    w.put(_pavilion(-6.25, 6.35, (-4.6, 4.8)), 0.0, (15.75, -15.7))
    for x, y in ((-13.6, -15.5), (9.7, -15.7), (21.9, -15.7)):  # the sides of the pavilions
        w.box("wall", x - 0.24, x + 0.24, y, -12.0, FOOT, WALK)
        for z0, z1 in (BAND, (11.35, 11.8), (CORNICE, TOP)):
            w.box("stone", x - 0.28, x + 0.28, y, -12.0, z0, z1)
    w.put(_middle(-13.4, -4.2, -8.3, (-11.05, -8.25, -5.5)), 0.0, (0.0, -13.65))
    w.put(_middle(1.1, 9.6, 5.05, (2.5, 5.2, 7.9)), 0.0, (0.0, -13.75))
    w.put(_east(), -90.0, (-25.3, 0.0))
    w.put(_south(), 180.0, (0.0, 16.1))
    w.put(_west(), 0.0, (22.05, -14.2))
    _tower(w)
    _roofs(w)
    _yard(w)
    return w.m.placed(TURN, ANCHOR, DATUM)
