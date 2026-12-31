# SPDX-License-Identifier: AGPL-3.0-or-later
"""First Church of Otago, Dunedin (R. A. Lawson, opened in 1873).

The record beside this file (``first_church_otago.json``) gives the sources, the rights and
the position.

Built in the church's own axes and turned at the end: y runs along the nave towards the tower
(north-north-west), x across it (east-north-east), from the middle of the nave. Heights are
metres above the anchor.

**Measured** in the open 2021 Dunedin LiDAR: the roofs, the outline, the places of the
pinnacles and their heights, the tower's stages and the spire.

**Measured from photographs:** the windows, the doors, the steps of the buttresses and the tips
that LiDAR misses. The camera's place was worked out for one photograph of 1906 and one of 2023
from points that LiDAR also measured. The two agree within about 0.4 m.

**Simplified or left out:** window tracery, carvings, crockets, the small spirelets between
gables, the ridge ornaments, lamps and fences. The east side is a copy of the west side below
the roofs, because no open photograph shows it.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import Church
from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Walls

#: The spire's axis, which is the anchor, in the church's own axes.
TOWER = (0.05, 20.25)
#: Anticlockwise from east to the x axis.
TURN_DEG = 24.6
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0
#: Height of the dark stone base.
BASE = 0.85
RIDGE, SLOPE = 17.4, 1.24
#: The middle of the transepts along the nave, and half the width of nave and transepts.
CROSS_Y, HALF = 1.47, 7.75

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#cdc5b3", 0.92),
    "trim": ("#ddd7c9", 0.88),
    "base": ("#6f6963", 0.95),
    "slate": ("#53504d", 0.8),
    "copper": ("#74b397", 0.6),
    "timber": ("#e4e6e5", 0.7),
    "glass": ("#3a4048", 0.3),
    "louvre": ("#57524a", 0.9),
    "door": ("#a8743c", 0.7),
}


def _spring(half: float, apex: float) -> float:
    """Where a pointed opening starts to curve, from the height of its point."""
    return apex - 2 * half * math.sin(math.radians(60))


class _Lawson:
    def __init__(self, model: Model) -> None:
        self.m, self.k, self.w = model, Church(model, FOOT), Walls(model)

    def light(self, axis: str, at: float, face: float, out: int, half: float, sill: float, apex: float, material: str = "glass", mullion: bool = False) -> None:  # noqa: E501  # fmt: skip
        self.k.opening(axis, at, face, out, half, sill, _spring(half, apex), material, 0.16,
                       mullion)  # fmt: skip

    def pinnacle(self, x: float, y: float, neck: float, top: float, half: float = 0.42) -> None:
        """A square pier that ends in a small spire."""
        self.m.tapered("wall", (x, y), [(half + 0.1, FOOT), (half + 0.1, neck - 1.2),
                                        (half, neck - 1.0), (half, neck)])  # fmt: skip
        self.m.tapered("trim", (x, y), [(half + 0.08, neck), (0.13, top - 0.75), (0.1, top - 0.7)])
        self.finial(x, y, top)

    def finial(self, x: float, y: float, top: float, size: float = 0.2) -> None:
        self.m.tapered("trim", (x, y), [(0.07, top - 0.8), (size, top - 0.45), (size, top - 0.3),
                                        (0.05, top)])  # fmt: skip

    def cross(self, x: float, y: float, foot: float, top: float, axis: str) -> None:
        self.m.tapered("trim", (x, y), [(0.28, foot), (0.1, foot + 0.6), (0.1, top)])
        c = x if axis == "y" else y
        at = y if axis == "y" else x
        self.m.prism("trim", [(c - 0.4, top - 0.7), (c + 0.4, top - 0.7), (c + 0.4, top - 0.48),
                              (c - 0.4, top - 0.48)], axis, at - 0.09, at + 0.09)  # fmt: skip

    def pier(self, axis: str, at: float, face: float, out: int, width: float = 0.95) -> None:
        """A buttress in three steps, as round the nave and the transepts."""
        self.k.pier(axis, at, face, out, width, [(1.15, 3.9, 4.9), (0.75, 5.7, 6.5),
                                                 (0.4, 8.0, 8.6)])  # fmt: skip

    def gablet(self, axis: str, at: float, face: float, out: int, inner: float, half: float, eave: float, top: float) -> None:  # noqa: E501  # fmt: skip
        """A small gable over a window, with its roof running back to ``inner``."""
        rows = [(at - half, eave), (at + half, eave), (at, top)]
        self.m.prism("wall", rows, axis, face - 0.45 * out, face)
        self.m.prism("slate", [(u, z - 0.2) for u, z in rows], axis, inner, face - 0.4 * out)
        self.k.coping(axis, at, half, eave, top, face - 0.45 * out, face + 0.1 * out, 0.12)

    def base(self, x0: float, x1: float, y0: float, y1: float) -> None:
        self.w.box("base", x0 - 0.2, x1 + 0.2, y0 - 0.2, y1 + 0.2, FOOT, BASE)
        self.w.box("trim", x0 - 0.12, x1 + 0.12, y0 - 0.12, y1 + 0.12, BASE, BASE + 0.3)


def _nave(s: _Lawson) -> None:
    k, eave = s.k, RIDGE - SLOPE * HALF
    k.body("y", 0.0, HALF, eave, RIDGE, -8.8, 17.4, 0.15)
    k.roof("y", 0.0, HALF, eave, RIDGE, -8.5, 17.1)
    s.base(-7.6, 7.6, -8.6, 17.2)
    for y, out in ((-8.65, -1), (17.25, 1)):
        k.coping("y", 0.0, HALF, eave, RIDGE, y - 0.35 * out, y + 0.05 * out, 0.3)
        for x in (-1, 1):
            corner = (12.4, 10.4) if out < 0 else (14.1, 11.4)
            s.pinnacle(x * 7.25, y - 0.2 * out, corner[1], corner[0])
            s.pinnacle(x * 4.3, y - 0.2 * out, 14.6, 17.4 if out < 0 else 17.0)
            s.light("y", x * 5.8, y, out, 0.6, 1.7 if out > 0 else 8.0, 8.8 if out > 0 else 9.6)
            s.pier("x", y - 0.5 * out, x * 7.6, x)
            s.pier("y", x * 7.25, y, out)
    s.cross(0.0, -8.5, RIDGE, 19.4, "y")
    for x in (-1, 1):
        wall = x * 7.65
        for y, tall in ((15.7, False), (12.75, True), (10.0, False)):
            s.gablet("x", y, wall, x, x * 5.2, 1.3, 8.1, 10.95)
            if tall:
                s.light("x", y, wall, x, 0.65, 1.7, 9.3, mullion=True)
            else:
                s.light("x", y, wall, x, 0.65, 1.8, 5.35, mullion=True)
                s.light("x", y, wall, x, 0.65, 6.0, 9.3, mullion=True)
        for y in (14.2, 11.3):
            s.pinnacle(x * 7.4, y, 10.2, 12.9, 0.34)
            s.pier("x", y, wall, x, 0.8)
    # the slender spire over the crossing
    at = (0.04, 1.41)
    s.m.tapered("timber", at, [(1.25, 15.5), (1.25, 17.8), (1.35, 18.0), (0.85, 19.4),
                               (0.8, 21.5)], 8)  # fmt: skip
    s.m.tapered("copper", at, [(0.88, 21.5), (0.06, 25.6)], 8)
    s.m.tapered("copper", at, [(0.06, 25.3), (0.17, 25.7), (0.04, 26.2)])
    for axis, c, face in (("x", at[1], at[0]), ("y", at[0], at[1])):
        for out in (-1, 1):
            k.plate("louvre", [(-0.2, 19.6), (0.2, 19.6), (0.2, 21.0), (0.0, 21.3), (-0.2, 21.0)],
                    axis, c, face + 0.82 * out, out, 0.05)  # fmt: skip


def _transepts(s: _Lawson) -> None:
    k, eave, wall = s.k, RIDGE - SLOPE * HALF, 13.05
    k.body("x", CROSS_Y, HALF, eave, RIDGE, -wall - 0.15, wall + 0.15, 0.15)
    k.roof("x", CROSS_Y, HALF, eave, RIDGE, 0.35 - wall, wall - 0.35)
    s.base(-wall, wall, CROSS_Y - 7.6, CROSS_Y + 7.6)
    for x in (-1, 1):
        face = x * wall
        k.coping("x", CROSS_Y, HALF, eave, RIDGE, face - 0.4 * x, face + 0.05 * x, 0.3)
        s.cross(x * 12.85, CROSS_Y, RIDGE, 19.75, "x")
        s.light("x", CROSS_Y, face, x, 1.9, 3.8, 13.4)
        for u in (-1.2, -0.6, 0.0, 0.6, 1.2):
            bar = [(u - 0.05, 3.8), (u + 0.05, 3.8), (u + 0.05, 10.2), (u - 0.05, 10.2)]
            k.plate("trim", bar, "x", CROSS_Y, face, x, 0.16)
        k.plate("trim", [(-3.4, 2.7), (3.4, 2.7), (3.4, 3.0), (-3.4, 3.0)], "x", CROSS_Y, face, x,
                0.3)  # fmt: skip
        for side in (-1, 1):
            s.light("x", CROSS_Y + side * 5.6, face, x, 0.65, 1.65, 8.7)
            s.pinnacle(x * 12.6, CROSS_Y + side * 4.2, 14.6, 17.45)
            s.pinnacle(x * 12.62, CROSS_Y + side * 7.2, 11.4, 14.15)
            s.pinnacle(x * 9.7, CROSS_Y + side * 7.3, 10.2, 12.9, 0.34)
            out = CROSS_Y + side * 7.65
            for u in (8.35, 11.15):
                s.gablet("y", x * u, out, side, CROSS_Y + side * 5.2, 1.2, 8.1, 10.9)
                s.light("y", x * u, out, side, 0.62, 1.9, 5.35, mullion=True)
                s.light("y", x * u, out, side, 0.62, 6.1, 9.25, mullion=True)
            s.pier("y", x * 9.7, out, side, 0.8)
            s.pier("y", x * 12.6, out, side)
            s.pier("x", CROSS_Y + side * 7.2, face, x)
            s.pier("x", CROSS_Y + side * 4.2, face, x)


def _rear(s: _Lawson) -> None:
    """The low wing behind the church: a middle roof with small cross roofs, an apse with
    canted corners and two turrets."""
    m, k, c = s.m, s.k, 0.15
    # the first bay is wider than the rest
    m.prism("wall", [(-7.3, FOOT), (7.5, FOOT), (7.5, 5.8), (-7.3, 5.8)], "y", -11.7, -8.4)
    m.prism("slate", [(-11.8, 5.6), (-8.4, 5.6), (-8.4, 6.2), (-9.9, 7.5), (-11.8, 5.95)],
            "x", -7.2, 7.4)  # fmt: skip
    for x in (-7.1, 7.3):
        s.pinnacle(x, -11.4, 8.8, 11.6, 0.34)
    m.prism("wall", [(-5.55, FOOT), (5.85, FOOT), (5.85, 5.3), (-5.55, 5.3)], "y", -23.6, -11.5)
    s.base(-5.55, 5.85, -23.6, -11.5)
    for y in (-13.1, -16.7, -20.3):
        rows = [(y - 1.8, 5.35), (y + 1.8, 5.35), (y, 7.75)]
        m.prism("slate", rows, "x", -5.2, 5.5)
        for x, face in ((-1, -5.55), (1, 5.85)):
            m.prism("wall", rows, "x", face - 0.4 * x, face)
            k.coping("x", y, 1.7, 5.5, 7.75, face - 0.45 * x, face + 0.1 * x, 0.12)
            m.tapered("trim", (face - 0.2 * x, y), [(0.3, 7.4), (0.3, 9.6), (0.12, 10.2),
                                                    (0.12, 10.5), (0.04, 10.85)])  # fmt: skip
            s.light("x", y, face, x, 0.85, 1.1, 4.75, mullion=True)
        for x, face in ((-1, -5.55), (1, 5.85)):
            k.pier("x", y - 1.8, face, x, 0.6, [(0.7, 2.6, 3.3), (0.35, 4.2, 4.8)])
    m.prism("slate", [(-23.4, 5.3), (-21.9, 5.3), (-22.1, 5.45), (-23.4, 5.75)], "x", -5.4, 5.7)
    # the middle roof, lower at its north end
    for lo, hi, top in ((-14.4, -8.4, 8.85), (-24.0, -14.3, 10.0)):
        m.prism("slate", [(c - 3.0, top - 4.8), (c + 3.0, top - 4.8), (c, top)], "y", lo, hi)
    # the apse
    plan = [(c - 3.0, -23.5), (c - 3.0, -24.3), (c - 1.35, -26.5), (c + 1.35, -26.5),
            (c + 3.0, -24.3), (c + 3.0, -23.5)]  # fmt: skip
    n = len(plan)
    for mat, z0, z1, grow in (("base", FOOT, BASE, 0.15), ("wall", FOOT, 6.1, 0.0),
                              ("trim", 5.95, 6.3, 0.1)):  # fmt: skip
        ring = [(c + (x - c) * (1 + grow / 3), y - grow, z) for z in (z0, z1) for x, y in plan]
        tris = [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]  # noqa: E501  # fmt: skip
        for i in range(n):
            j = (i + 1) % n
            tris += [(i, j, n + j), (i, n + j, n + i)]
        m.add(mat, ring, tris)
    tip = [(x, y, 6.1) for x, y in plan] + [(c, -23.6, 10.0)]
    m.add("slate", tip, [*((0, i + 1, i) for i in range(1, n - 1)),
                         *((i, (i + 1) % n, n) for i in range(n))])  # fmt: skip
    s.light("y", c, -26.5, -1, 0.85, 1.6, 5.2, mullion=True)
    for x in (-5.65, 5.95):
        at = (x, -23.25)
        m.tapered("base", at, [(1.3, FOOT), (1.3, BASE)], 8)
        m.tapered("wall", at, [(1.1, FOOT), (1.1, 5.2), (1.0, 7.4), (0.95, 9.3)], 8)
        m.tapered("trim", at, [(1.2, 5.1), (1.2, 5.35)], 8)
        m.tapered("trim", at, [(1.08, 7.5), (1.08, 7.7)], 8)
        m.tapered("trim", at, [(1.12, 9.2), (0.07, 14.6)], 8)
        s.finial(*at, 15.4)
        for axis, along, across in (("x", at[1], at[0]), ("y", at[0], at[1])):
            for out in (-1, 1):
                k.opening(axis, along, across + 0.97 * out, out, 0.22, 7.9, 8.6, "louvre", 0.06)


def _tower(s: _Lawson) -> None:
    m, k, (x0, y0) = s.m, s.k, TOWER
    m.tapered("base", TOWER, [(3.6, FOOT), (3.6, BASE)])
    m.tapered("wall", TOWER, [(3.35, FOOT), (3.35, 19.0)])
    for z, half in ((BASE, 3.5), (6.8, 3.5), (7.95, 3.55), (18.9, 3.5)):
        m.tapered("trim", TOWER, [(half, z), (half, z + 0.3)])
    m.tapered("trim", TOWER, [(3.35, 19.2), (3.35, 19.6), (2.3, 21.3)])
    # the eight-sided stage and the spire
    m.tapered("wall", TOWER, [(2.05, 19.5), (2.0, 32.5), (1.35, 38.5), (0.13, 52.6)], 8)
    m.tapered("trim", TOWER, [(0.13, 52.4), (0.3, 52.7), (0.3, 53.0), (0.15, 53.2), (0.26, 53.5),
                              (0.05, 54.2)])  # fmt: skip
    for axis, along, across in (("x", y0, x0), ("y", x0, y0)):
        for out in (-1, 1):
            face = across + 3.35 * out
            for u in (-0.82, 0.82):
                s.light(axis, along + u, face, out, 0.36, 15.3, 18.35, "louvre")
            if (axis, out) != ("y", -1):
                s.light(axis, along, face, out, 0.68, 8.3, 13.1, mullion=True)
            _bay(s, axis, along, across, out)
            for u in (-2.6, 2.6):  # the buttresses at the corners
                behind = (axis, out) == ("y", -1)
                k.pier(axis, along + u, face, out, 1.35,
                       [(0.65, 17.5, 18.5), (0.7 if behind else 0.95, 11.7, 12.6),
                        (0.7 if behind else 1.35, 4.9, 6.0)])  # fmt: skip
                k.coping(axis, along + u, 0.7, 17.3, 18.6, face, face + 0.7 * out, 0.1)
            if not (axis == "y" and out < 0):
                for u in (-0.75, 0.0, 0.75):
                    k.round_window(axis, along + u, 7.5, face + 0.05 * out, out, 0.24)
    _front(s, y0 + 3.35)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _corner(s, x0 + sx * 2.55, y0 + sy * 2.55)


def _bay(s: _Lawson, axis: str, along: float, across: float, out: int) -> None:
    """One of the four tall window bays round the foot of the spire."""
    m, k, face = s.m, s.k, across + 2.8 * out
    body = [(along - 1.05, 19.4), (along + 1.05, 19.4), (along + 1.05, 32.9), (along, 35.9),
            (along - 1.05, 32.9)]  # fmt: skip
    m.prism("wall", body, axis, across + 0.6 * out, face)
    k.coping(axis, along, 1.05, 32.9, 35.9, face - 0.35 * out, face + 0.08 * out, 0.1)
    k.plate("trim", [(-1.1, 27.0), (1.1, 27.0), (1.1, 27.3), (-1.1, 27.3)], axis, along, face, out,
            0.12)  # fmt: skip
    s.light(axis, along, face, out, 0.45, 21.7, 26.5, "louvre", True)
    s.light(axis, along, face, out, 0.45, 27.8, 33.4, "louvre", True)
    x, y = (face - 0.15 * out, along) if axis == "x" else (along, face - 0.15 * out)
    s.finial(x, y, 37.6)
    m.tapered("trim", (x, y), [(0.16, 35.6), (0.08, 37.0)])


def _corner(s: _Lawson, x: float, y: float) -> None:
    """A tall pinnacle over a corner of the tower, with four small ones round it."""
    m, k = s.m, s.k
    m.tapered("wall", (x, y), [(0.62, 18.0), (0.6, 21.5), (0.5, 22.3), (0.5, 26.8)])
    m.tapered("trim", (x, y), [(0.62, 26.8), (0.4, 28.2), (0.12, 30.2)])
    s.finial(x, y, 30.9)
    for axis, along, across in (("x", y, x), ("y", x, y)):
        for out in (-1, 1):
            k.opening(axis, along, across + 0.5 * out, out, 0.24, 23.2, 26.0, "louvre", 0.05)
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.tapered("trim", (x + 0.55 * sx, y + 0.55 * sy),
                      [(0.17, 19.0), (0.17, 23.6), (0.05, 25.6)])  # fmt: skip


def _front(s: _Lawson, face: float) -> None:
    """The main door with its steps, and the gable round the window over it."""
    m, k, c = s.m, s.k, TOWER[0]
    k.opening("y", c, face, 1, 1.6, 1.1, _spring(1.6, 6.3), "wall", 0.25)
    k.opening("y", c, face + 0.1, 1, 1.1, 1.1, _spring(1.1, 5.3), "door", 0.2)
    for i in range(4):
        s.w.box("base", c - 2.6, c + 2.6, face - 0.5, face + 2.6 - 0.4 * i, FOOT, 0.275 * (i + 1))
    for side in (-1, 1):
        m.prism("trim", [(c + side * 1.3, 11.2), (c + side * 1.05, 11.2), (c, 15.5), (c, 16.1)],
                "y", face - 0.1, face + 0.3)  # fmt: skip
        m.tapered("trim", (c + side * 1.45, face + 0.2), [(0.2, 8.2), (0.2, 11.8), (0.05, 13.8)])
        m.tapered("trim", (c + side * 1.95, face + 1.3), [(0.3, 0.8), (0.18, 1.4), (0.18, 3.8),
                                                         (0.42, 4.6), (0.42, 5.0), (0.06, 7.2)])  # fmt: skip
    s.finial(c, face + 0.15, 16.9)


def build() -> Model:
    """The church on the map grid, with the spire's axis and the anchor height at 0."""
    s = _Lawson(Model("first_church_otago"))
    _nave(s)
    _transepts(s)
    _rear(s)
    _tower(s)
    return s.m.placed(TURN_DEG, TOWER)
