# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Ferry Building, Auckland (A. Wiseman, 1912; fifth storey 1988).

The record beside this file (``ferry_building_auckland.json``) gives the sources, the rights
and the position.

Built in the building's own axes and turned at the end: x runs along it (east-south-east),
y towards the harbour (north-north-east), from near its middle. Heights are metres above the
anchor.

**Measured** in the open 2024 Auckland LiDAR: the roof, the cornices and ledges, the walls'
outline, the tower's stages and mast, the terrace and its canopy.

**Measured from photographs:** windows, columns, arches and the clock faces. The camera's
place was worked out for three photographs from points that LiDAR also measured. The harbour
front and the bays along the street are then drawn evenly about the middle, as built.

**Simplified or left out:** ornament, statues, lettering, brackets under the cornices, glazing
bars finer than a cross, furniture on the terrace. The east end is a copy of the west end,
because no open photograph shows it.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Section, Walls, arched, rect

#: The tower's axis, which is the anchor, in the building's own axes.
TOWER = (0.22, -4.35)
#: Anticlockwise from east to the x axis.
TURN_DEG = -19.3
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0
#: The middle and half the length, and the street and harbour walls.
MID, HALF, SOUTH, NORTH = 0.25, 31.6, -7.0, 6.95
#: Heights: top of the ground storey, main cornice, upper ledge, parapet and eaves.
FIRST, CORNICE, LEDGE, PARAPET, EAVES = 6.2, 15.75, 18.7, 20.1, 21.95
#: Distance between the window bays on the harbour side.
BAY = 5.87

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "brick": ("#8c4636", 0.92),
    "stone": ("#cb9f5f", 0.9),
    "granite": ("#7c7b79", 0.95),
    "tile": ("#8a4f3c", 0.85),
    "eaves": ("#6c2c29", 0.8),
    "lead": ("#8d9092", 0.6),
    "white": ("#ece9e1", 0.7),
    "glass": ("#3b4650", 0.3),
    "louvre": ("#55504a", 0.9),
    "canopy": ("#3a3b3d", 0.8),
    "iron": ("#5d6b73", 0.6),
}


def _segment(half: float, rise: float, z: float, steps: int = 10) -> Section:
    """The part of a circle over a chord ``2 * half`` long at height ``z``."""
    r = (half * half + rise * rise) / (2 * rise)
    a = math.asin(half / r)
    ang = [a - 2 * a * k / steps for k in range(steps + 1)]
    return [(r * math.sin(t), z + rise - r + r * math.cos(t)) for t in ang]


class _Ferry(Walls):
    frame = "stone"

    def sash(self, axis: str, at: float, face: float, out: int, half: float, sill: float, top: float) -> None:  # noqa: E501  # fmt: skip
        """A white sash window in a stone surround."""
        self.plate("stone", rect(half + 0.28, sill - 0.25, top + 0.32), axis, at, face, out, 0.1)
        self.plate("white", rect(half, sill, top), axis, at, face, out, 0.13)
        z = sill + 0.6 * (top - sill)
        self.plate("glass", rect(half - 0.08, sill + 0.09, top - 0.09), axis, at, face, out, 0.15)
        self.plate("white", rect(0.05, sill, top), axis, at, face, out, 0.17)
        self.plate("white", rect(half, z - 0.05, z + 0.05), axis, at, face, out, 0.17)

    def hood(self, axis: str, at: float, face: float, out: int, half: float, z: float) -> None:
        """A curved hood over a window."""
        self.plate("stone", _segment(half, 0.7, z, 6), axis, at, face, out, 0.35)

    def column(self, axis: str, at: float, face: float, out: int, z0: float = 6.3, z1: float = 14.2) -> None:  # noqa: E501  # fmt: skip
        """A round column standing in front of a wall."""
        d = face + 0.32 * out
        x, y = (d, at) if axis == "x" else (at, d)
        self.m.tapered("stone", (x, y), [(0.5, z0), (0.42, z0 + 0.35), (0.37, z1 - 0.4), (0.52, z1)], 8)  # noqa: E501  # fmt: skip

    def band(self, axis: str, at: float, face: float, out: int, half: float, rise: float, z: float, thick: float, depth: float) -> None:  # noqa: E501  # fmt: skip
        """A curved moulding over an arch."""
        outer = _segment(half, rise, z, 8)
        inner = _segment(half - thick, rise - thick * 0.8, z, 8)
        for i in range(8):
            quad = [inner[i], outer[i], outer[i + 1], inner[i + 1]]
            self.m.prism("stone", [(at + u, h) for u, h in quad], axis, face - 0.1 * out,
                         face + depth * out)  # fmt: skip

    def slab(self, material: str, grow: float, z0: float, z1: float) -> None:
        """A layer over the whole plan, ``grow`` wider than the walls on every side."""
        self.box(material, MID - HALF - grow, MID + HALF + grow, SOUTH - grow, NORTH + grow, z0, z1)


def _shell(w: _Ferry) -> None:
    m = w.m
    w.slab("granite", 0.4, FOOT, 0.35)
    w.slab("stone", 0.25, FOOT, FIRST - 0.5)
    w.slab("stone", 0.5, FIRST - 0.5, FIRST - 0.1)
    w.slab("brick", 0.0, FIRST - 0.2, 14.4)
    w.slab("stone", 0.12, 14.2, 15.3)
    w.slab("stone", 0.5, 15.2, 15.45)
    w.slab("stone", 0.95, 15.4, CORNICE)
    w.slab("brick", -0.2, CORNICE - 0.1, 20.0)
    w.slab("stone", 0.05, 18.1, 18.4)
    w.slab("stone", 0.4, 18.4, LEDGE)
    w.slab("stone", -0.05, 19.85, PARAPET)
    w.box("granite", MID - HALF - 0.35, MID + HALF + 0.35, SOUTH - 0.35, SOUTH + 1.0, FOOT, 1.55)
    for side in (-1, 1):
        end = MID + side * (HALF - 0.6)
        w.box("granite", end, end + 0.95 * side, SOUTH, NORTH, FOOT, 1.55)
    # the glazed fifth storey, set back, and the roof over it
    w.slab("glass", -0.75, PARAPET - 0.1, 21.6)
    for i in range(17):
        x = MID - 30.6 + 61.2 * i / 16
        w.box("white", x - 0.05, x + 0.05, SOUTH + 0.68, NORTH - 0.68, PARAPET, 21.6)
    w.box("eaves", MID - 31.6, MID + 31.7, -7.62, 7.25, 21.55, 21.85)
    # from the edge, over a nearly level strip, then up to the flat middle
    rings = [(-31.6, 31.7, -7.62, 7.25, 21.8), (-31.6, 31.7, -7.62, 7.25, 21.9),
             (-30.8, 30.85, -6.75, 6.42, 21.98), (-26.55, 26.45, -2.5, 2.15, 24.48)]  # fmt: skip
    v = [(MID + x, y, z) for x0, x1, y0, y1, z in rings
         for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]  # fmt: skip
    tris = [(0, 2, 1), (0, 3, 2), (12, 13, 14), (12, 14, 15)]
    for lo in (0, 4, 8):
        for k in range(4):
            j = (k + 1) % 4
            tris += [(lo + k, lo + j, lo + 4 + j), (lo + k, lo + 4 + j, lo + 4 + k)]
    m.add("tile", v, tris)
    w.box("lead", MID - 26.4, MID + 26.3, -2.4, 2.05, 24.4, 24.54)
    w.box("lead", MID - 10.0, MID - 7.0, -1.8, -0.9, 24.4, 25.4)
    w.box("lead", MID + 6.0, MID + 11.5, -1.3, 0.1, 24.4, 25.4)


def _arched_bay(w: _Ferry, x: float, wall: float, out: int) -> None:
    """The bays near the ends, with a wide arch that breaks through the main cornice."""
    face = wall + 0.55 * out
    w.box("stone", x - 4.3, x + 4.3, wall - out, face, FIRST - 0.3, PARAPET + 0.05)
    for side in (-1, 1):
        w.box("stone", x + side * 3.0, x + side * 4.35, wall, face + 0.12 * out, 6.2, 15.3)
        w.box("stone", x + side * 3.0, x + side * 4.75, wall, wall + 1.45 * out, 15.35, CORNICE)
        w.box("stone", x + side * 3.4, x + side * 4.35, wall, face + 0.15 * out, 17.0, 20.3)
    w.band("y", x, face, out, 4.75, 3.2, CORNICE - 0.05, 0.6, 0.8)
    w.plate("white", _segment(1.35, 0.4, 17.4, 6), "y", x, face, out, 0.1)
    w.plate("glass", _segment(1.25, 0.35, 17.38, 6), "y", x, face, out, 0.12)
    w.sash("y", x, face, out, 1.35, 16.1, 17.4)


def _harbour_front(w: _Ferry) -> None:
    wall, out = NORTH, 1
    for i in range(-2, 3):
        x = MID + BAY * i
        w.sash("y", x, wall, out, 0.78, 11.35, 13.65)
        w.sash("y", x, wall, out, 0.7, 6.3, 9.0)
        w.hood("y", x, wall, out, 1.45, 10.0)
        w.sash("y", x, wall - 0.2, out, 0.62, 16.05, 17.9)
        w.plate("stone", arched(2.55, 0.0, 1.55, 12), "y", x, wall + 0.25, out, 0.12)
        w.plate("glass", arched(2.25, 0.05, 1.55, 12), "y", x, wall + 0.25, out, 0.16)
    single = [2.5 * BAY - 0.27]
    pairs = [BAY * (k + 0.5) + d for k in (0, 1) for d in (-0.6, 0.6)]
    for u in (*single, *pairs):
        for side in (-1, 1):
            w.column("y", MID + side * u, wall, out)
            w.plate("stone", rect(0.32, CORNICE, 18.2), "y", MID + side * u, wall - 0.2, out, 0.2)
    for side in (-1, 1):
        x = MID + side * 18.95
        _arched_bay(w, x, wall, out)
        for u, half in ((0.0, 0.85), (-1.75, 0.5), (1.75, 0.5)):
            w.sash("y", x + u, wall + 0.55, out, half, 11.55, 13.8)
            w.sash("y", x + u, wall + 0.55, out, half, 6.4, 9.0)
        w.hood("y", x, wall + 0.55, out, 1.5, 9.7)
        w.plate("stone", [(-1.1, 14.6), (1.1, 14.6), (0.0, 15.2)], "y", x, wall + 0.55, out, 0.3)
        w.plate("stone", arched(3.1, 0.0, 1.4, 12), "y", x, wall + 0.25, out, 0.12)
        w.plate("glass", arched(2.8, 0.05, 1.4, 12), "y", x, wall + 0.25, out, 0.16)
        for u in (25.3, 28.0):
            w.sash("y", MID + side * u, wall, out, 0.62, 11.4, 13.6)
            w.sash("y", MID + side * u, wall, out, 0.62, 6.5, 9.2)
        w.sash("y", MID + side * 26.65, wall - 0.2, out, 0.65, 16.05, 17.9)
        for u in (23.8, 29.7):
            w.column("y", MID + side * u, wall, out)
            w.plate("stone", rect(0.36, CORNICE, 20.0), "y", MID + side * u, wall - 0.2, out, 0.2)


def _terrace(w: _Ferry) -> None:
    y0, y1 = NORTH, 11.9
    x0, x1 = MID - 23.1, MID + 23.1
    w.box("stone", x0, x1, y0, y1, 5.85, 6.2)
    w.box("iron", x0, x1, y1 - 0.12, y1 - 0.06, 7.15, 7.25)
    for i in range(-4, 5):
        x = MID + BAY * (i - 0.5) if i > 0 else MID + BAY * (i + 0.5)
        if i:
            w.box("iron", x - 0.12, x + 0.12, y1 - 0.45, y1 - 0.2, FOOT, 9.2 if abs(i) < 4 else 7.2)
    for i in range(18):
        x = x0 + 0.1 + (x1 - x0 - 0.2) * i / 17
        w.box("iron", x - 0.03, x + 0.03, y1 - 0.12, y1 - 0.06, 6.1, 7.2)
    w.box("canopy", MID - 14.4, MID + 14.4, y0 + 0.2, y1, 9.2, 9.36)
    w.box("canopy", MID - 14.4, MID + 14.4, y1 - 0.08, y1, 8.6, 9.3)


def _street_front(w: _Ferry) -> None:
    wall, out = SOUTH, -1
    for side in (-1, 1):
        for u in (6.25, 11.9):
            x = MID + side * u
            w.sash("y", x, wall, out, 0.6, 11.25, 13.5)
            w.sash("y", x, wall, out, 0.6, 6.3, 8.8)
            w.hood("y", x, wall, out, 1.2, 9.6)
            w.sash("y", x, wall + 0.2, out, 0.5, 16.3, 17.8)
            w.plate("stone", arched(1.6, 0.0, 2.7), "y", x, wall - 0.25, out, 0.12)
            w.plate("glass", arched(1.35, 1.6, 2.7), "y", x, wall - 0.25, out, 0.16)
        for u in (8.45, 9.7, 13.6, 4.75):
            w.column("y", MID + side * u, wall, out)
            w.plate("stone", rect(0.3, CORNICE, 18.2), "y", MID + side * u, wall + 0.2, out, 0.2)
        x = MID + side * 18.25
        _arched_bay(w, x, wall, out)
        w.plate("white", arched(0.85, 10.2, 12.9), "y", x, wall - 0.55, out, 0.1)
        w.plate("glass", arched(0.75, 10.3, 12.9), "y", x, wall - 0.55, out, 0.13)
        w.sash("y", x, wall - 0.55, out, 0.7, 6.4, 8.9)
        w.plate("stone", [(-1.3, 9.3), (1.3, 9.3), (0.0, 10.0)], "y", x, wall - 0.55, out, 0.3)
        for u in (-2.0, 2.0):
            w.column("y", x + u, wall - 0.5, out)
        w.plate("stone", arched(2.5, 0.0, 2.1, 12), "y", x, wall - 0.25, out, 0.12)
        w.plate("louvre", arched(2.2, 0.05, 2.1, 12), "y", x, wall - 0.25, out, 0.16)
        for u in (24.55, 28.1):
            w.sash("y", MID + side * u, wall, out, 0.55, 11.2, 13.5)
            w.sash("y", MID + side * u, wall, out, 0.55, 6.3, 8.9)
            w.sash("y", MID + side * u, wall + 0.2, out, 0.5, 16.35, 18.0)
            w.sash("y", MID + side * (u - 0.6), wall - 0.25, out, 1.1, 1.8, 4.3)
        for u in (23.1, 29.4):
            w.column("y", MID + side * u, wall, out)
            w.plate("stone", rect(0.3, CORNICE, 20.0), "y", MID + side * u, wall + 0.2, out, 0.2)
    # the middle bay, which carries the tower
    x, face = TOWER[0], -7.95
    w.box("stone", x - 4.3, x + 4.3, face, SOUTH + 1, 0.0, 18.7)
    w.box("granite", x - 4.4, x + 4.4, face - 0.1, SOUTH + 1, FOOT, 0.6)
    w.box("stone", x - 4.6, x + 4.6, face - 0.8, SOUTH, 15.4, CORNICE)
    w.box("stone", x - 4.45, x + 4.45, face - 0.35, SOUTH, 5.8, 6.2)
    w.plate("stone", [(-4.3, 18.5), (4.3, 18.5), (4.3, 19.0), (0.0, 21.1), (-4.3, 19.0)], "y", x,
            face, out, 0.55)  # fmt: skip
    w.plate("stone", arched(1.6, 15.75, 17.4), "y", x, face, out, 0.12)
    w.plate("glass", arched(1.1, 16.0, 17.4), "y", x, face, out, 0.16)
    w.sash("y", x, face, out, 0.75, 11.3, 13.6)
    w.sash("y", x, face, out, 0.7, 6.4, 8.9)
    w.plate("stone", [(-1.4, 9.3), (1.4, 9.3), (0.0, 10.1)], "y", x, face, out, 0.35)
    w.plate("stone", arched(1.7, 0.0, 3.0), "y", x, face, out, 0.12)
    w.plate("louvre", arched(1.4, 0.05, 3.0), "y", x, face, out, 0.16)
    w.box("stone", x - 2.9, x + 2.9, face - 1.7, face, 5.3, 6.15)


def _ends(w: _Ferry) -> None:
    c = (SOUTH + NORTH) / 2
    for out in (-1, 1):
        wall = MID + out * HALF
        for side in (-1, 1):
            v = c + side * 5.35
            w.sash("x", v, wall, out, 0.33, 11.4, 13.15)
            w.sash("x", v, wall, out, 0.35, 6.3, 8.95)
            w.hood("x", v, wall, out, 1.05, 9.6)
            w.sash("x", v, wall - 0.2 * out, out, 0.33, 16.4, 17.9)
            for u in (1.85, 3.1):
                w.column("x", c + side * u, wall, out)
            at = c + side * 3.8
            w.plate("stone", arched(2.2, 0.0, 3.0, 12), "x", at, wall + 0.25 * out, out, 0.12)
            w.plate("glass", arched(1.85, 2.7, 3.0, 12), "x", at, wall + 0.25 * out, out, 0.16)
            w.plate("louvre", rect(0.6, 0.0, 2.2), "x", at, wall + 0.25 * out, out, 0.16)
        w.sash("x", c, wall, out, 0.55, 6.3, 9.0)
        w.plate("stone", [(-1.25, 9.6), (1.25, 9.6), (0.0, 10.4)], "x", c, wall, out, 0.35)
        ring = [2 * math.pi * k / 16 for k in range(16)]
        for r, mat, deep in ((1.05, "stone", 0.15), (0.62, "white", 0.18), (0.54, "glass", 0.2)):
            w.plate(mat, [(r * math.cos(a), 12.4 + r * math.sin(a)) for a in ring], "x", c, wall,
                    out, deep)  # fmt: skip
        high = wall - 0.2 * out
        for r, mat, deep in ((1.75, "stone", 0.2), (1.35, "white", 0.23), (1.25, "glass", 0.25)):
            half = [(r * math.cos(a), 16.3 + r * math.sin(a)) for a in ring[:9]]
            w.plate(mat, half, "x", c, high, out, deep)
        w.plate("stone", rect(2.6, 18.7, 20.0), "x", c, high, out, 0.12)


def _loft(m: Model, material: str, rows: list[tuple[float, float, float]]) -> None:
    """A square tower stage with cut-off corners. Each row is (half the width, how much is
    cut off each corner, height), from the bottom up."""
    x0, y0 = TOWER
    verts = []
    for h, c, z in rows:
        s = h - c
        plan = [(h, -s), (h, s), (s, h), (-s, h), (-h, s), (-h, -s), (-s, -h), (s, -h)]
        verts += [(x0 + x, y0 + y, z) for x, y in plan]
    e = 8 * (len(rows) - 1)
    tris = [(0, k + 1, k) for k in range(1, 7)] + [(e, e + k, e + k + 1) for k in range(1, 7)]
    for r in range(len(rows) - 1):
        for k in range(8):
            a, b = 8 * r + k, 8 * r + (k + 1) % 8
            tris += [(a, b, b + 8), (a, b + 8, a + 8)]
    m.add(material, verts, tris)


def _tower(w: _Ferry) -> None:
    m, (x0, y0) = w.m, TOWER
    m.tapered("brick", TOWER, [(3.75, 18.6), (3.75, 26.7)])
    m.tapered("stone", TOWER, [(3.8, 26.6), (3.8, 28.1), (4.1, 28.2), (4.45, 28.5), (4.45, 28.75)])
    _loft(m, "stone", [(3.75, 1.0, 28.7), (3.6, 1.0, 29.6), (3.3, 0.9, 30.4), (3.3, 0.9, 31.0)])
    _loft(m, "stone", [(2.85, 0.75, 30.9), (2.85, 0.75, 35.0)])
    cornice = [(3.2, 0.85, 34.9), (3.2, 0.85, 35.7), (3.7, 0.95, 36.1), (3.7, 0.95, 36.35)]
    attic = [(3.05, 0.8, 36.5), (3.0, 0.8, 37.5), (3.15, 0.85, 37.7), (2.6, 0.7, 38.0)]
    _loft(m, "stone", [*cornice, *attic])
    _loft(m, "stone", [(2.6, 0.7, 37.9), (1.85, 0.5, 39.6), (1.3, 0.35, 41.5), (0.98, 0.28, 42.7)])
    _loft(m, "stone", [(1.0, 0.3, 42.6), (1.3, 0.35, 42.95), (1.3, 0.35, 43.3), (1.05, 0.3, 43.9)])
    m.tapered("iron", TOWER, [(0.95, 44.75), (0.95, 44.85)], 8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            w.box("iron", x0 + sx * 0.8 - 0.03, x0 + sx * 0.8 + 0.03, y0 + sy * 0.8 - 0.03,
                  y0 + sy * 0.8 + 0.03, 43.4, 44.8)  # fmt: skip
            for d in ((2.72, 2.05), (2.05, 2.72)):
                m.tapered("stone", (x0 + sx * d[0], y0 + sy * d[1]),
                          [(0.3, 30.9), (0.26, 34.6), (0.36, 34.75), (0.36, 35.0)], 8)  # fmt: skip
    m.tapered("white", TOWER, [(0.09, 43.8), (0.05, 51.25)], 6)
    ring = [2 * math.pi * k / 16 for k in range(16)]
    for axis, at, across in (("x", y0, x0), ("y", x0, y0)):
        for out in (-1, 1):
            face = across + 3.8 * out
            w.plate("stone", [(-1.75, 25.2), (1.75, 25.2), (1.75, 27.6), (-1.75, 27.6)], axis, at,
                    face, out, 0.12)  # fmt: skip
            w.plate("stone", _segment(1.95, 1.55, 28.1), axis, at, face, out, 0.12)
            w.band(axis, at, face - 0.3 * out, out, 2.45, 1.5, 28.45, 0.42, 0.95)
            for r, mat, deep in ((1.3, "iron", 0.17), (1.15, "white", 0.2)):
                dial = [(r * math.cos(a), 27.35 + r * math.sin(a)) for a in ring]
                w.plate(mat, dial, axis, at, face, out, deep)
            w.plate("iron", [(-0.05, 27.3), (0.05, 27.3), (0.03, 28.3), (-0.03, 28.3)], axis, at,
                    face, out, 0.23)  # fmt: skip
            w.plate("iron", [(0.0, 27.28), (0.65, 27.6), (0.65, 27.68), (0.0, 27.42)], axis, at,
                    face, out, 0.23)  # fmt: skip
            belfry = across + 2.85 * out
            w.plate("stone", rect(0.95, 31.1, 34.5), axis, at, belfry, out, 0.12)
            w.plate("louvre", rect(0.65, 31.4, 34.0), axis, at, belfry, out, 0.16)


def build() -> Model:
    """The building on the map grid, with the tower's axis and the anchor height at 0."""
    w = _Ferry(Model("ferry_building_auckland"))
    _shell(w)
    _harbour_front(w)
    _terrace(w)
    _street_front(w)
    _ends(w)
    _tower(w)
    return w.m.placed(TURN_DEG, TOWER)
