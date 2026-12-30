# SPDX-License-Identifier: AGPL-3.0-or-later
"""Dunedin Railway Station (George Troup, 1906).

The record beside this file, ``dunedin_station.json``, gives the position, the sources and
the rights.

Built in the station's own axes and turned at the end: x runs along the building (north-
east), y towards the square (north-west), with the origin on the map point (1406676,
4916792). **Heights are metres above NZVD2016 here,** and are counted from the anchor in the
finished model.

**Measured** in the open 2021 Dunedin LiDAR: every roof, the parapets, the balcony and
porch, the clock tower with its cornices, dome and pole, the corner turret, the three
cupolas and the outline.

**Read from photographs,** because LiDAR from above sees little of them: the arches and
columns, windows, clocks, dormer fronts, the white corner stones and all colours. Expect
errors of about 0.5 m there.

**Simplified or left out:** carving, statues, urns' shapes, balusters, the frieze, the crest
of the ridges, the front flagpole, the platform with its long canopy, the footbridge, lamps
and signs. The side towards the tracks and the windows of the north wing are the least
certain.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model

#: The clock tower's axis, which is the anchor, in the station's own axes.
TOWER = (-43.35, 1.95)
#: Anticlockwise from east to the building's long direction.
TURN_DEG = 48.2
#: The anchor's height, and how far down the walls go.
DATUM, FOOT = 2.3, 1.3

RIDGE_Y, CENTRE_X = -5.95, -9.45
FRONT, BACK = 0.7, -12.9
#: The gabled dormers over the street front; the arches below stand at half their spacing.
DORMERS = (-35.05, -27.8, -20.55, 1.55, 8.85, 16.15)
BAY = 3.65

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "basalt": ("#494643", 0.92),
    "stone": ("#e6dfd0", 0.88),
    "stone_shade": ("#a59d8f", 0.92),
    "tile": ("#8e4532", 0.85),
    "tile_brown": ("#6b4335", 0.88),
    "copper": ("#86b5a6", 0.6),
    "paint": ("#5a2d29", 0.7),
    "granite": ("#8b6258", 0.6),
    "glass": ("#3a434b", 0.3),
    "clock": ("#dfe3e4", 0.5),
}

Section = list[tuple[float, float]]


def _span(a: float, b: float) -> tuple[float, float]:
    return min(a, b), max(a, b)


def _rect(half: float, z0: float, z1: float, at: float = 0.0) -> Section:
    return [(at - half, z0), (at + half, z0), (at + half, z1), (at - half, z1)]


def _arched(half: float, sill: float, spring: float, steps: int = 8) -> Section:
    """An opening with a round top."""
    ring = [math.pi * k / steps for k in range(steps + 1)]
    return [(-half, sill), (half, sill),
            *((half * math.cos(a), spring + half * math.sin(a)) for a in ring)]  # fmt: skip


def _disc(radius: float, height: float, sides: int = 16) -> Section:
    ring = [2 * math.pi * (k + 0.5) / sides for k in range(sides)]
    return [(radius * math.cos(a), height + radius * math.sin(a)) for a in ring]


class _Station:
    def __init__(self, model: Model) -> None:
        self.m = model

    def box(self, material: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
        self.m.prism(material, [(y0, z0), (y1, z0), (y1, z1), (y0, z1)], "x", x0, x1)

    def plate(self, material: str, section: Section, axis: str, at: float, face: float, out: int, depth: float) -> None:  # noqa: E501  # fmt: skip
        """A flat shape on a wall, standing ``depth`` in front of it."""
        self.m.prism(material, [(at + u, z) for u, z in section], axis, face - 0.1 * out,
                     face + depth * out)  # fmt: skip

    def window(self, axis: str, at: float, face: float, out: int, half: float, sill: float, top: float, hood: bool = True) -> None:  # noqa: E501  # fmt: skip
        """A straight window in a white frame, with a small pediment."""
        self.plate("stone", _rect(half + 0.25, sill - 0.2, top + 0.25), axis, at, face, out, 0.09)
        self.plate("glass", _rect(half, sill, top), axis, at, face, out, 0.13)
        if hood:
            w = half + 0.4
            self.plate("stone", [(-w, top + 0.2), (w, top + 0.2), (0.0, top + 0.85)], axis, at,
                       face, out, 0.25)  # fmt: skip

    def arched_window(self, axis: str, at: float, face: float, out: int, half: float, sill: float, spring: float, frame: float = 0.35) -> None:  # noqa: E501  # fmt: skip
        self.plate("stone", _arched(half + frame, sill - 0.2, spring), axis, at, face, out, 0.09)
        self.plate("glass", _arched(half, sill, spring), axis, at, face, out, 0.13)

    def arch(self, axis: str, at: float, half: float, bay0: float, bay1: float, spring: float, top: float, lo: float, hi: float) -> None:  # noqa: E501  # fmt: skip
        """The wall over one open arch, between ``bay0`` and ``bay1``, up to ``top``."""
        ring = [math.pi * k / 8 for k in range(9)]
        pts = [(at + half * math.cos(a), spring + half * math.sin(a)) for a in ring]
        for (xa, za), (xb, zb) in itertools.pairwise(pts):
            self.m.prism("stone", [(xb, zb), (xa, za), (xa, top), (xb, top)], axis, lo, hi)
        for a, b in ((bay0, at - half), (at + half, bay1)):
            if b - a > 0.02:
                self.m.prism("stone", [(a, spring), (b, spring), (b, top), (a, top)], axis, lo, hi)

    def pyramid(self, material: str, base: list[tuple[float, float]], z: float, apex: tuple[float, float, float]) -> None:  # noqa: E501  # fmt: skip
        """Four corners, anticlockwise from above, and the point over them."""
        v = [(x, y, z) for x, y in base] + [apex]
        self.m.add(material, v, [(0, 2, 1), (0, 3, 2), *((k, (k + 1) % 4, 4) for k in range(4))])

    def dormer(self, axis: str, at: float, face: float, out: int, base: float = 13.6) -> None:
        """A gabled front with an oval window, standing on the parapet."""
        self.plate("stone", _rect(1.65, base, base + 1.3), axis, at, face, out, 0.3)
        self.plate("stone", _rect(1.05, base, 16.95), axis, at, face, out, 0.3)
        self.plate("basalt", _rect(0.75, base + 0.3, 16.6), axis, at, face, out, 0.34)
        oval = [(0.62 * u, 15.3 + 1.35 * (z - 15.3)) for u, z in _disc(0.75, 15.3, 12)]
        self.plate("stone", oval, axis, at, face, out, 0.4)
        self.plate("glass", [(0.55 * u, 15.3 + 0.6 * (z - 15.3)) for u, z in oval], axis, at, face,
                   out, 0.44)  # fmt: skip
        self.plate("stone", [(-1.3, 16.9), (1.3, 16.9), (0.0, 17.7)], axis, at, face, out, 0.45)

    def urn(self, x: float, y: float, z: float, tall: float = 1.2) -> None:
        self.m.tapered("stone", (x, y), [(0.24, z), (0.24, z + 0.3 * tall), (0.32, z + 0.6 * tall),
                                         (0.04, z + tall)], 6)  # fmt: skip


def _main(s: _Station) -> None:
    m = s.m
    s.box("basalt", -46.3, 32.5, BACK, FRONT, FOOT, 13.25)
    s.box("basalt", -51.75, -46.3, BACK, -0.8, FOOT, 13.25)
    # the roof: long slopes, a hip at each end, and a narrow steep gable to the south
    m.prism("tile", [(-12.2, 13.2), (0.3, 13.2), (0.3, 13.27), (RIDGE_Y, 18.08), (-12.2, 13.27)],
            "x", -43.6, 25.75)  # fmt: skip
    s.pyramid("tile", [(25.75, -12.2), (31.95, -12.2), (31.95, 0.3), (25.75, 0.3)], 13.2,
              (25.75, RIDGE_Y, 18.08))  # fmt: skip
    s.pyramid("tile", [(-49.8, -12.2), (-43.6, -12.2), (-43.6, 0.3), (-49.8, 0.3)], 13.2,
              (-43.6, RIDGE_Y, 18.08))  # fmt: skip
    m.prism("tile", [(-8.4, 13.2), (-3.5, 13.2), (RIDGE_Y, 18.05)], "x", -51.4, -43.6)
    # cornice and parapet
    for y0, y1 in ((FRONT - 0.1, FRONT + 0.4), (BACK - 0.35, BACK + 0.5)):
        s.box("stone", -46.0 if y0 > 0 else -51.8, 32.6, y0, y1, 12.9, 13.6)
        s.box("stone", -46.0 if y0 > 0 else -51.8, 32.6, y0 + 0.05, y1 - 0.05, 13.6, 14.72)
    for x0, y0, y1 in ((-52.0, BACK, -0.8), (32.1, BACK, 0.7)):
        s.box("stone", x0, x0 + 0.55, y0, y1, 12.9, 14.72)
    # the street front above the balcony: round windows under the dormers, small ones between
    for x in DORMERS:
        s.dormer("y", x, FRONT + 0.15, 1)
        m.prism("tile", [(x - 1.95, 13.25), (x + 1.95, 13.25), (x, 16.5)], "y", -4.1, 0.8)
        s.arched_window("y", x, FRONT, 1, 1.0, 9.9, 11.2)
        s.plate("stone_shade", _rect(3.3, 13.8, 14.5), "y", x, FRONT + 0.35, 1, 0.03)
        for side in (-1.55, 1.55):
            s.plate("stone", _rect(0.18, 8.9, 13.0), "y", x + side, FRONT, 1, 0.3)
            s.urn(x + 1.3 * side, FRONT + 0.15, 14.7)
    for x in (-38.7, -31.43, -24.18, -16.9, -2.1, 5.2, 12.5, 19.8):
        s.window("y", x, FRONT, 1, 0.5, 10.0, 11.7)
    # the south end
    s.box("basalt", -51.95, -51.3, -8.4, -3.5, 13.2, 15.2)
    s.box("stone", -51.97, -51.25, -7.25, -4.65, 13.4, 18.3)
    s.box("basalt", -52.0, -51.3, -6.8, -5.1, 14.0, 18.0)
    s.plate("stone", [(-1.6, 18.2), (1.6, 18.2), (0.0, 19.2)], "x", RIDGE_Y, -51.5, -1, 0.65)
    s.box("basalt", -51.6, -50.7, -11.9, -10.5, 13.2, 17.0)  # a chimney
    s.window("x", RIDGE_Y, -51.75, -1, 1.0, 9.6, 12.0, hood=False)
    for y in (-10.2, -5.95):
        s.window("x", y, -51.75, -1, 0.55, 4.0, 6.8, hood=False)
    s.box("stone", -52.0, -51.6, BACK, -0.8, 8.3, 8.9)
    # the back, above the platform's canopy
    s.box("stone", -51.8, 32.5, BACK - 0.12, BACK + 0.1, 9.9, 10.1)
    for x in (*DORMERS, -42.6, 23.4):
        s.window("y", x, BACK, -1, 0.55, 10.3, 12.2, hood=False)


def _round_bay(s: _Station) -> None:
    """The rounded south-west corner, with an open arcade on its upper floor."""
    m, c = s.m, (-46.3, -0.8)
    m.tapered("basalt", c, [(5.45, FOOT), (5.45, 8.3)], 24)
    m.tapered("stone", c, [(5.45, 8.2), (5.6, 8.4), (5.6, 9.9)], 24)
    m.tapered("stone", c, [(5.4, 9.8), (5.4, 13.05)], 24)
    ring = Model("ring")
    ring.arc("stone", 5.2, 5.65, 12.9, 13.6, 135.0, 45.0, 8)
    ring.arc("stone", 5.25, 5.6, 13.6, 14.72, 135.0, 45.0, 8)
    m.solids.extend(ring.placed(0.0, (-c[0], -c[1])).solids)
    for deg in (105.0, 120.0, 135.0, 150.0, 165.0):
        part, a = Model("bay"), math.radians(deg)
        side = _Station(part)
        side.plate("basalt", _arched(0.5, 10.0, 11.5), "x", 0.0, 5.4, 1, 0.06)
        if deg in (120.0, 150.0):
            side.window("x", 0.0, 5.45, 1, 0.5, 4.0, 6.8, hood=False)
        back = (-c[0] * math.cos(a) - c[1] * math.sin(a), c[0] * math.sin(a) - c[1] * math.cos(a))
        m.solids.extend(part.placed(deg, back).solids)


def _arcade(s: _Station) -> None:
    """The open arcade along the street, with the balcony on top."""
    m = s.m
    for x0, x1, first in ((-40.4, -15.3, -20.55 + BAY), (-3.6, 22.2, 1.55 - BAY)):
        s.box("stone", x0, x1, FRONT, 4.45, 8.3, 8.93)
        s.box("stone", x0, x1, 4.1, 4.5, 8.9, 9.9)
        step = -BAY if x0 < -20 else BAY
        for i in range(7):
            x = first + step * i
            lo, hi = max(x - BAY / 2, x0), min(x + BAY / 2, x1)
            s.arch("y", x, 1.42, lo, hi, 5.3, 8.35, 3.75, 4.35)
            half = (hi - lo) / 2 - 0.35
            s.plate("stone_shade", _rect(half, 9.15, 9.7), "y", (lo + hi) / 2, 4.5, 1, 0.03)
            if i:
                edge = x - step / 2
                m.tapered("granite", (edge, 4.05), [(0.4, FOOT), (0.4, 5.0)], 8)
                for z in (2.6, 3.8, 4.95):
                    m.tapered("stone", (edge, 4.05), [(0.45, z), (0.45, z + 0.4)], 4)
                s.urn(edge, 4.3, 9.9, 0.9)
            if i % 2:
                s.window("y", x, FRONT, 1, 0.55, 3.6, 6.4, hood=False)
            else:
                s.plate("paint", _arched(0.75, 2.4, 5.4), "y", x, FRONT, 1, 0.1)


def _centre(s: _Station) -> None:
    """The booking hall: the porch, the tall front gable and the roof behind it."""
    m, x = s.m, CENTRE_X
    s.box("basalt", x - 5.5, x + 5.5, FRONT, 4.6, FOOT, 13.3)
    m.prism("tile", [(x - 5.05, 13.15), (x + 5.05, 13.15), (x, 21.86)], "y", -13.0, 4.2)
    s.plate("stone", [(-5.3, 13.2), (5.3, 13.2), (0.0, 22.4)], "y", x, -12.9, -1, 0.25)
    s.plate("basalt", [(-4.2, 13.9), (4.2, 13.9), (0.0, 21.2)], "y", x, -13.1, -1, 0.12)
    # the front, from the balcony up
    s.box("stone", x - 5.65, x + 5.65, 4.4, 4.95, 12.9, 13.6)
    s.box("stone", x - 5.55, x + 5.55, 4.2, 4.85, 13.6, 15.3)
    s.plate("stone", [(-4.7, 15.2), (4.7, 15.2), (2.75, 18.9), (-2.75, 18.9)], "y", x, 4.3, 1, 0.5)
    s.plate("basalt", [(-3.7, 15.5), (3.7, 15.5), (2.2, 17.4), (-2.2, 17.4)], "y", x, 4.3, 1, 0.56)
    s.plate("stone", _rect(2.85, 18.8, 19.9), "y", x, 4.3, 1, 0.55)
    s.plate("stone", [(-2.3, 19.8), (2.3, 19.8), (0.6, 22.8), (-0.6, 22.8)], "y", x, 4.3, 1, 0.45)
    s.plate("basalt", [(-1.7, 20.1), (1.7, 20.1), (0.45, 22.3), (-0.45, 22.3)], "y", x, 4.3, 1,
            0.5)  # fmt: skip
    s.plate("stone", _rect(0.2, 19.9, 22.7), "y", x, 4.3, 1, 0.58)
    s.plate("stone", _rect(0.8, 22.4, 23.5), "y", x, 4.2, 1, 0.75)
    s.plate("stone", [(-1.1, 23.4), (1.1, 23.4), (0.0, 24.2)], "y", x, 4.1, 1, 0.95)
    s.arched_window("y", x, 4.6, 1, 1.75, 9.9, 10.9, 0.5)
    for side in (-1, 1):
        s.urn(x + side * 5.1, 4.5, 15.3, 1.9)
        s.urn(x + side * 2.6, 4.6, 19.9, 1.6)
        s.window("y", x + side * 3.9, 4.6, 1, 0.4, 10.2, 11.7, hood=False)
        for k in range(4):
            z = 9.2 + 1.0 * k
            s.box("stone", x + side * 5.1 - 0.5, x + side * 5.1 + 0.5, 4.2, 4.68, z, z + 0.5)
    # the porch
    x0, x1, y1 = x - 6.05, x + 6.05, 10.75
    s.box("stone", x0, x1, 4.6, y1, 8.2, 8.9)
    s.box("stone", x0, x1, y1 - 0.4, y1, 8.9, 9.85)
    s.plate("stone_shade", _rect(5.6, 9.1, 9.65), "y", x, y1, 1, 0.03)
    for side, edge in ((-1, x0), (1, x1)):
        thin, thick = _span(edge, edge - 0.6 * side), _span(edge, edge - 1.0 * side)
        s.box("stone", *_span(edge, edge - 0.4 * side), 4.6, y1, 8.9, 9.85)
        s.plate("stone_shade", _rect(2.6, 9.1, 9.65), "x", 7.8, edge, side, 0.03)
        s.arch("x", 7.7, 1.7, 4.6, y1, 5.4, 8.25, thin[0], thin[1])
        s.box("stone", thin[0], thin[1], 4.6, 5.9, FOOT, 5.4)
        s.box("stone", thick[0], thick[1], y1 - 1.3, y1, FOOT, 5.45)
        s.arch("y", x + side * 4.05, 0.7, *_span(x + side * 2.6, x + side * 6.05), 5.4, 8.25,
               y1 - 0.6, y1)  # fmt: skip
        s.box("stone", *_span(x + side * 1.9, x + side * 3.35), y1 - 0.9, y1, FOOT, 5.45)
        for z in (2.6, 3.7, 4.8):
            s.box("basalt", *_span(x + side * 1.88, x + side * 3.37), y1 - 0.5, y1 + 0.03, z,
                  z + 0.45)  # fmt: skip
            s.box("basalt", *_span(x + side * 5.05, x + side * 6.08), y1 - 0.9, y1 + 0.03, z,
                  z + 0.45)  # fmt: skip
    s.arch("y", x, 1.9, x - 2.6, x + 2.6, 5.4, 8.25, y1 - 0.6, y1)
    s.plate("paint", _arched(1.6, 2.4, 5.4), "y", x, 4.6, 1, 0.1)


def _north_end(s: _Station) -> None:
    """The block beside the turret, the turret, and the long low wing."""
    m = s.m
    s.box("basalt", 22.2, 29.6, FRONT, 5.05, FOOT, 13.3)
    m.prism("tile", [(23.25, 13.2), (28.15, 13.2), (25.7, 17.45)], "y", -4.5, 4.9)
    for y0, y1, z0, z1 in ((4.75, 5.3, 12.9, 14.7), (4.95, 5.15, 8.2, 8.9)):
        s.box("stone", 22.1, 29.4, y0, y1, z0, z1)
    s.box("stone", 22.0, 22.5, 1.1, 5.2, 12.9, 14.7)
    s.dormer("y", 25.7, 4.95, 1)
    s.window("y", 25.7, 5.05, 1, 0.6, 9.9, 11.7)
    s.arched_window("y", 25.7, 5.05, 1, 0.8, 3.6, 5.8)
    for x in (22.6, 28.4):
        for k in range(8):
            z = 2.8 + 1.3 * k
            s.box("stone", x - 0.35, x + 0.35, 4.8, 5.12, z, z + 0.65)
    c = (31.65, 4.0)
    m.tapered("stone", c, [(2.65, FOOT), (2.65, 16.4)], 8)
    m.tapered("stone", c, [(2.65, 16.1), (3.0, 16.45), (3.0, 16.7)], 8)
    for z in (8.2, 12.9):
        m.tapered("stone", c, [(2.8, z), (2.8, z + 0.5)], 8)
    m.tapered("tile", c, [(2.95, 16.65), (2.2, 18.1), (1.35, 20.6), (0.06, 24.4)], 8)
    m.tapered("copper", c, [(0.06, 24.2), (0.06, 25.9)])
    for deg in (45.0, 90.0, 135.0):
        part, a = Model("side"), math.radians(deg)
        face = _Station(part)
        face.plate("glass", _arched(0.4, 14.2, 15.0), "x", 0.0, 2.65, 1, 0.06)
        face.arched_window("x", 0.0, 2.65, 1, 0.45, 3.8, 5.6, 0.2)
        if deg == 90.0:
            face.window("x", 0.0, 2.65, 1, 0.45, 9.8, 11.6)
        else:
            face.plate("basalt", _rect(0.8, 9.0, 12.7), "x", 0.0, 2.65, 1, 0.05)
        back = (-c[0] * math.cos(a) - c[1] * math.sin(a), c[0] * math.sin(a) - c[1] * math.cos(a))
        m.solids.extend(part.placed(deg, back).solids)
    s.box("stone", 32.0, 34.0, -2.6, 1.6, FOOT, 14.9)  # between the turret and the wing
    s.box("basalt", 32.3, 33.1, -4.1, -2.9, 13.2, 17.0)  # a chimney
    s.box("basalt", 32.4, 72.2, -14.5, -2.0, FOOT, 12.75)
    ridge = -8.27
    m.prism("tile_brown", [(-15.1, 12.5), (-1.45, 12.5), (-1.45, 12.86), (ridge, 14.98),
                           (-15.1, 12.72)], "x", 33.3, 72.6)  # fmt: skip
    for i in range(9):
        s.arched_window("y", 38.0 + 3.8 * i, -2.0, 1, 0.75, 4.6, 7.4, 0.25)


def _dome(m: Model, at: tuple[float, float], radius: float, foot: float, tall: float) -> None:
    ring = [(radius * math.cos(math.radians(d)), foot + tall * math.sin(math.radians(d)))
            for d in (0, 25, 50, 72)]  # fmt: skip
    m.tapered("copper", at, [*ring, (0.06, foot + tall)], 12)


def _cupolas(s: _Station) -> None:
    m, c = s.m, (CENTRE_X, RIDGE_Y)
    m.tapered("copper", c, [(2.1, 18.6), (1.75, 20.6), (1.5, 22.4)])
    m.tapered("paint", c, [(1.45, 22.3), (1.45, 26.1)])
    m.tapered("paint", c, [(1.5, 26.0), (1.85, 26.25), (1.85, 26.45)])
    _dome(m, c, 1.3, 26.4, 1.85)
    m.tapered("copper", c, [(0.05, 28.1), (0.05, 29.9)])
    for axis, along, across in (("x", c[1], c[0]), ("y", c[0], c[1])):
        for out in (1, -1):
            s.plate("glass", _arched(0.75, 23.0, 24.7), axis, along, across + out * 1.45, out, 0.06)
    for at in ((-24.1, RIDGE_Y), (5.35, RIDGE_Y)):
        m.tapered("copper", at, [(1.15, 16.9), (0.75, 18.5)])
        m.tapered("paint", at, [(0.7, 18.4), (0.7, 20.2), (0.92, 20.35), (0.92, 20.55)])
        _dome(m, at, 0.68, 20.5, 0.95)
        m.tapered("copper", at, [(0.04, 21.3), (0.04, 22.4)])


def _tower(s: _Station) -> None:
    m, (x0, y0) = s.m, TOWER
    m.tapered("basalt", TOWER, [(2.95, FOOT), (2.95, 25.3)])
    m.tapered("stone", TOWER, [(3.0, FOOT), (3.0, 2.9)])
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (x0 + sx * 2.58, y0 + sy * 2.58)
            for k in range(17):
                m.tapered("stone", at, [(0.42, 3.6 + 1.26 * k), (0.42, 4.23 + 1.26 * k)])
            top = (x0 + sx * 2.65, y0 + sy * 2.65)
            m.tapered("stone", top, [(0.5, 30.2), (0.5, 31.5), (0.35, 31.9), (0.3, 32.7)])
    m.tapered("stone", TOWER, [(2.95, 24.7), (3.05, 25.2), (3.5, 25.6), (3.5, 25.9)])
    m.tapered("stone", TOWER, [(2.9, 25.8), (2.9, 29.6)])
    m.tapered("stone", TOWER, [(2.95, 29.4), (3.27, 29.8), (3.27, 30.15)])
    m.tapered("stone", TOWER, [(2.8, 30.1), (2.8, 31.2)])
    m.tapered("copper", TOWER, [(2.6, 31.1), (2.1, 32.4), (1.2, 33.5), (1.2, 33.8)], 8)
    m.tapered("paint", TOWER, [(0.75, 33.7), (0.75, 35.9)], 8)
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        at = (x0 + 1.02 * math.cos(a), y0 + 1.02 * math.sin(a))
        m.tapered("paint", at, [(0.11, 33.7), (0.11, 35.9)])
    m.tapered("copper", TOWER, [(1.2, 35.7), (1.45, 35.95), (1.45, 36.15)], 12)
    _dome(m, TOWER, 1.2, 36.1, 1.45)
    m.tapered("stone", TOWER, [(0.06, 37.3), (0.06, 43.7)])
    for axis, along, across in (("x", y0, x0), ("y", x0, y0)):
        for out in (1, -1):
            face = across + out * 2.95
            s.plate("stone", _rect(1.15, 17.4, 20.9), axis, along, face, out, 0.3)
            s.plate("stone", [(-1.4, 20.8), (1.4, 20.8), (0.0, 21.9)], axis, along, face, out, 0.4)
            s.plate("stone", [(-0.5, 16.3), (0.5, 16.3), (1.0, 17.5), (-1.0, 17.5)], axis, along,
                    face, out, 0.3)  # fmt: skip
            s.plate("glass", _disc(0.98, 19.3), axis, along, face, out, 0.34)
            s.plate("clock", _disc(0.84, 19.3), axis, along, face, out, 0.37)
            for u in (-1.4, 0.0, 1.4):
                s.plate("glass", _arched(0.42, 26.6, 28.1), axis, along + u, across + out * 2.9,
                        out, 0.06)  # fmt: skip
            s.plate("stone", [(-1.5, 30.1), (1.5, 30.1), (1.1, 31.7), (0.0, 32.5), (-1.1, 31.7)],
                    axis, along, across + out * 2.85, out, 0.25)  # fmt: skip
    s.window("y", x0, y0 + 2.95, 1, 0.6, 3.8, 6.2)


def build() -> Model:
    """The station on the map grid, with the tower's axis and the anchor height at 0."""
    m = Model("dunedin_station")
    s = _Station(m)
    _main(s)
    _round_bay(s)
    _arcade(s)
    _centre(s)
    _north_end(s)
    _cupolas(s)
    _tower(s)
    return m.placed(TURN_DEG, TOWER, DATUM)
