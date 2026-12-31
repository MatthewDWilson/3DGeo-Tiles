# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Mary of the Angels, Wellington (F. de Jersey Clere, 1922).

The record beside this file (``st_mary_of_the_angels_wellington.json``) gives the sources, the
rights and the position.

Built in the church's own axes and turned at the end: x runs along the nave towards the street
front (nearly east), y across it (nearly north). Heights are metres above the anchor, which is
the ground on the south side. The street in front is 3 m lower.

**Measured** in the open 2019 to 2020 Wellington LiDAR: all roofs, parapets, buttresses and
pinnacles, the towers, the porch and the steps.

**Measured from photographs:** everything on the street front, and the east gable and upper
windows of the south side. The cameras of two photographs were worked out together, from points
that LiDAR also measured.

**Drawn plainly:** the statue over the front is a plain shape, not a copy of the sculpture, and
the tracery of the windows is simplified.

**Guesses:** the lower windows of the nave, the whole north side below the roofs (drawn like
the south side) and the back, which no open photograph shows.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.church import Church, Section, disc
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Walls, rect, span

#: Anticlockwise from east to the x axis.
TURN_DEG = -7.887
#: The walls go down to here, because the street in front is 3 m lower than the anchor.
FOOT = -4.0
#: Rise over run of the nave roof, its ridge, and the pinnacles that mark the nave's bays.
SLOPE, RIDGE = 1.203, 18.85
BAY, BAY_0 = 4.07, 0.5
#: The faces of the towers, of the wall between them and of the arcade in front of that.
TOWER, GABLE, ARCADE = 21.75, 21.1, 22.6

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#c09a78", 0.9),
    "trim": ("#c9c4b9", 0.8),
    "slate": ("#66686b", 0.85),
    "glass": ("#465462", 0.3),
    "door": ("#40352f", 0.7),
    "statue": ("#efeeea", 0.6),
    "gilt": ("#a9763f", 0.5),
}


def pointed(half: float, rise: float, spring: float, sill: float, steps: int = 4) -> Section:
    """An opening with a pointed top of any ``rise``, from two equal arcs."""
    off = (rise * rise - half * half) / (2 * half)
    r = half + off
    right = [(half, sill)]
    for k in range(steps):
        a = math.asin(rise / r) * k / steps
        right.append((r * math.cos(a) - off, spring + r * math.sin(a)))
    return [*right, (0.0, spring + rise), *((-y, z) for y, z in reversed(right))]


def arch(half: float, rise: float, spring: float, y: float) -> float:
    """The height of the same arch at ``y``."""
    off = (rise * rise - half * half) / (2 * half)
    return spring + math.sqrt(max(0.0, (half + off) ** 2 - (abs(y) + off) ** 2))


class _Clere:
    def __init__(self, model: Model) -> None:
        self.m, self.k, self.w = model, Church(model, FOOT), Walls(model)

    def box(self, material: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
        self.w.box(material, x0, x1, min(y0, y1), max(y0, y1), z0, z1)

    def bar(self, material: str, section: Section, axis: str, lo: float, hi: float) -> None:
        self.m.prism(material, section, axis, lo, hi)

    def pinnacle(self, x: float, y: float, foot: float, neck: float, tip: float, half: float) -> None:  # noqa: E501  # fmt: skip
        self.m.tapered("trim", (x, y), [(half, foot), (half, neck), (half * 1.25, neck),
                                        (0.04, tip)])  # fmt: skip

    def light(self, axis: str, at: float, face: float, out: int, half: float, sill: float, apex: float, frame: float = 0.14) -> None:  # noqa: E501  # fmt: skip
        """A narrow pointed window in its frame."""
        rise = 1.25 * half
        self.k.plate("trim", pointed(half + frame, rise + frame, apex - rise, sill - frame, 3),
                     axis, at, face, out, 0.08)  # fmt: skip
        self.k.plate("glass", pointed(half, rise, apex - rise, sill, 3), axis, at, face, out, 0.12)

    def balustrade(self, axis: str, face: float, lo: float, hi: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
        """A pierced parapet: a kerb, a rail and small posts. ``face`` is its middle."""
        for a, b, t in ((z0, z0 + 0.35, 0.17), (z1 - 0.3, z1, 0.2)):
            self.bar("trim", rect(t, a, b, face), "y" if axis == "x" else "x", lo, hi)
        n = max(2, round((hi - lo) / 0.42))
        for i in range(n):
            at = lo + (hi - lo) * (i + 0.5) / n
            along = "y" if axis == "x" else "x"
            self.bar("trim", rect(0.1, z0 + 0.3, z1 - 0.25, face), along, at - 0.09, at + 0.09)


def _nave(s: _Clere) -> None:
    lo, hi = -16.2, 20.6
    eave = RIDGE - 5 * SLOPE
    for side in (1, -1):
        s.bar("slate", [(0.0, RIDGE - 0.25), (side * 5.0, eave - 0.25), (side * 5.0, eave),
                        (0.0, RIDGE)], "x", lo, hi)  # fmt: skip
    top = eave - 0.2
    s.bar("wall", [(-5.75, FOOT), (5.75, FOOT), (5.75, top), (5.0, top), (0.0, RIDGE - 0.2),
                   (-5.0, top), (-5.75, top)], "x", lo + 0.1, 20.1)  # fmt: skip
    for side in (1, -1):
        s.box("trim", lo, 17.0, side * 4.95, side * 5.95, 12.6, 13.05)
        # Aisle: a sloping roof behind a low parapet
        s.bar("slate", [(side * 5.6, 8.35), (side * 7.65, 6.7), (side * 7.65, 6.3),
                        (side * 5.6, 6.3)], "x", 0.6, 17.0)  # fmt: skip
        s.box("wall", 0.6, 17.0, side * 5.6, side * 8.35, FOOT, 6.35)
        s.box("trim", 0.6, 17.0, side * 7.6, side * 8.42, 6.3, 6.75)
        for i in range(-3, 4):
            x = BAY_0 + BAY * i
            s.pinnacle(x, side * 5.85, 12.5, 14.6, 15.7, 0.17)
            s.box("trim", x - 0.2, x + 0.2, side * 5.6, side * 6.02, 7.0, 12.8)
            if i < 1:
                continue
            for deep, z in ((9.35, 4.9), (8.9, 7.3)):
                s.bar("trim", [(side * 7.6, FOOT), (side * deep, FOOT), (side * deep, z),
                               (side * 7.6, z + 0.9)], "x", x - 0.27, x + 0.27)  # fmt: skip
        for i in range(0, 4):
            mid = BAY_0 + BAY * (i + 0.5)
            for off in (-0.95, 0.95):
                if mid + off < 16.6:
                    s.light("y", mid + off, side * 5.75, side, 0.36, 9.65, 12.35)
            s.light("y", mid, side * 8.35, side, 0.6, 2.4, 5.9)


def _chapels(s: _Clere) -> None:
    """The gabled wings on both sides, with their sloping copings."""
    lo, hi, ridge, mid = -11.95, 0.6, 13.42, 9.03
    for side in (1, -1):
        c = side * mid
        for w in (1, -1):
            half = 3.35 if w == 1 else 3.1
            y1 = side * (mid + w * half)
            s.bar("slate", [(c, ridge - 0.2), (y1, ridge - 1.18 * half - 0.2),
                            (y1, ridge - 1.18 * half), (c, ridge)], "x", lo, hi)  # fmt: skip
        out, inner = side * 13.3, side * 5.6
        section = [(inner, FOOT), (out, FOOT), (out, 9.3), (side * 12.38, 9.3),
                   (c, ridge - 0.15), (side * 5.93, 9.6), (inner, 9.6)]  # fmt: skip
        s.bar("wall", section, "x", lo, hi)
        s.box("trim", lo, hi, side * 12.38, side * 13.36, 9.2, 9.62)
        for x0, x1 in ((lo - 0.1, lo + 0.3), (hi - 0.32, hi + 0.12)):
            for w, z in ((-1, 9.9), (1, 9.55)):
                half = 3.1 if w == -1 else 4.2
                y1 = side * (mid + w * half)
                s.bar("trim", [(c, ridge + 0.3), (y1, z - 0.2), (y1, z + 0.75), (c, 14.75)],
                      "x", x0, x1)  # fmt: skip
            end = [(side * 5.95, 9.0), (side * 13.2, 9.0), (side * 13.2, 9.7), (c, ridge + 0.7),
                   (side * 5.95, 10.3)]  # fmt: skip
            s.bar("wall", end, "x", x0 + 0.04, x1 - 0.04)
        for x in (lo + 0.1, BAY_0 - 2 * BAY, BAY_0 - BAY, hi - 0.15):
            ends = x in (lo + 0.1, hi - 0.15)
            for deep, z in ((14.45, 4.3), (13.85, 7.4)):
                s.bar("trim", [(side * 13.0, FOOT), (side * deep, FOOT), (side * deep, z),
                               (side * 13.0, z + 1.1)], "x", x - 0.3, x + 0.3)  # fmt: skip
            s.pinnacle(x, side * 13.0, 8.0, 10.4 if not ends else 11.6, 11.4 if not ends else 12.9,
                       0.2)  # fmt: skip
        for i in range(-3, 0):
            x = BAY_0 + BAY * (i + 0.5)
            for off in (-0.65, 0.65):
                s.light("y", x + off, side * 13.3, side, 0.4, 3.6, 7.4)
        # The gable to the street: a wide window of four lights, a niche and a low porch
        at, face = side * 9.35, hi
        s.k.plate("trim", pointed(1.42, 1.15, 10.8, 7.55), "x", at, face, 1, 0.08)
        s.k.plate("glass", pointed(1.18, 0.95, 10.75, 7.8), "x", at, face, 1, 0.12)
        for y in (-0.59, 0.0, 0.59):
            s.k.plate("trim", rect(0.06, 7.8, 11.35, y), "x", at, face, 1, 0.16)
        for z in (9.25, 10.55):
            s.k.plate("trim", rect(1.18, z, z + 0.12), "x", at, face, 1, 0.16)
        y = side * 11.55
        s.k.plate("trim", rect(0.62, 8.6, 10.75), "x", y, face, 1, 0.1)
        s.k.plate("glass", rect(0.36, 8.9, 10.45), "x", y, face, 1, 0.14)
        s.box("trim", face, face + 0.95, y - 1.05, y + 1.05, 4.75, 5.85)
        s.k.plate("door", rect(0.75, 0.6, 3.9), "x", y, face, 1, 0.08)
        # The lower rooms behind, with a roof of their own
        c, r, x0, x1 = side * 10.1, 9.4, -22.0, lo
        for w in (1, -1):
            s.bar("slate", [(c, r), (c + w * 2.35, 6.49), (c, 6.3)], "x", x0, x1)


def _back(s: _Clere) -> None:
    s.box("wall", -22.0, -11.9, -13.35, 13.35, FOOT, 6.2)
    s.box("trim", -22.1, -11.9, -13.42, 13.42, 6.15, 6.5)
    for w in (1, -1):
        s.bar("slate", [(0.0, 9.35), (w * 3.2, 6.47), (0.0, 6.3)], "x", -22.0, -19.0)
        # A solid wall that slopes up to the altar's end, one on each side
        side = [(-22.05, 6.2), (-16.6, 6.2), (-16.6, 13.0), (-17.0, 13.0), (-22.05, 8.1)]
        s.bar("trim", side, "y", w * 4.65, w * 6.05)
    # The altar's end: five sides under a lower ridge
    plan = [(-16.1, 5.75), (-17.2, 5.75), (-19.9, 2.6), (-19.9, -2.6), (-17.2, -5.75), (-16.1, -5.75)]  # noqa: E501  # fmt: skip
    n, eave = len(plan), 13.0
    low: list[Point] = [(x, y, FOOT) for x, y in plan]
    high: list[Point] = [(x, y, eave) for x, y in plan]
    t = [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        t += [(i, j, n + j), (i, n + j, n + i)]
    s.m.add("wall", [*low, *high], t)
    ridge: list[Point] = [(-16.1, 0.0, 16.7), (-19.45, 0.0, 16.7)]
    roof = [(0, i + 1, i) for i in range(1, n - 1)]
    roof += [(0, 1, 7), (0, 7, 6), (1, 2, 7), (2, 3, 7), (3, 4, 7), (4, 5, 7), (4 + 1, 6, 7), (5, 0, 6)]  # noqa: E501  # fmt: skip
    s.m.add("slate", [*high, *ridge], roof)
    s.box("trim", -19.65, -19.3, -0.2, 0.2, 16.0, 17.85)


def _tower(s: _Clere, side: int) -> None:
    back, front, inner, outer = 17.0, TOWER, side * 3.95, side * 8.75
    s.box("wall", back, front, inner, outer, FOOT, 14.8)
    s.box("trim", back + 0.05, front - 0.05, inner + 0.05 * side, outer - 0.05 * side, 14.7, 22.7)
    s.box("trim", back - 0.08, front + 0.14, inner - 0.08 * side, outer + 0.1 * side, 15.3, 15.55)
    s.box("trim", back, front + 0.12, inner, outer + 0.08 * side, 7.12, 7.65)
    s.box("trim", back, front + 0.08, inner, outer + 0.06 * side, 2.2, 2.42)
    s.box("trim", back - 0.05, front + 0.1, inner, outer + 0.1 * side, FOOT, 1.55)
    s.box("trim", back - 0.1, front + 0.15, inner - 0.1 * side, outer + 0.1 * side, 22.45, 22.8)
    # Belfry: two lights above two on every side that is open
    faces = [("x", front - 0.05, 1, (side * 5.3, side * 6.85)),
             ("x", back + 0.05, -1, (side * 5.4, side * 7.0)),
             ("y", outer - 0.05 * side, side, (18.4, 20.0)),
             ("y", inner + 0.05 * side, -side, (18.4, 20.0))]  # fmt: skip
    for axis, face, out, places in faces:
        for at in places:
            for sill, apex in ((19.05, 21.5), (15.7, 18.2)):
                s.light(axis, at, face, out, 0.36, sill, apex, 0.17)
        mid = (places[0] + places[1]) / 2
        s.k.plate("trim", rect(0.17, 15.5, 22.6), axis, mid, face, out, 0.2)
    # Pierced parapet and pinnacles
    s.balustrade("x", front - 0.15, *span(inner + 0.3 * side, outer - 0.9 * side), 22.7, 24.05)
    s.balustrade("x", back + 0.2, *span(inner + 0.3 * side, outer - 0.3 * side), 22.7, 24.05)
    s.balustrade("y", inner + 0.2 * side, back + 0.3, front - 0.4, 22.7, 24.05)
    s.balustrade("y", outer - 0.2 * side, back + 0.3, front - 1.0, 22.7, 24.05)
    for x, y in ((front - 0.2, side * 4.32), (back + 0.2, side * 4.25), (back + 0.2, side * 8.35)):
        s.pinnacle(x, y, 22.4, 25.2, 26.3, 0.26)
    for x, y in ((front - 0.15, side * 6.07), (19.2, side * 4.15), (19.2, side * 8.55)):
        s.pinnacle(x, y, 22.6, 24.3, 25.4, 0.15)
    # The great buttress with its turret at the outer corner of the front
    x, y = 21.75, side * 8.7
    for half, z0, z1 in ((1.16, FOOT, 1.5), (1.06, 1.4, 2.45), (1.02, 2.4, 7.2), (1.14, 7.2, 7.55)):
        s.m.tapered("trim", (x + 0.05, y), [(half, z0), (half, z1)])
    s.m.tapered("trim", (x, y), [(1.0, 7.5), (0.9, 15.6), (0.9, 16.0), (0.82, 16.25), (0.8, 22.0),
                                 (0.7, 22.5)])  # fmt: skip
    for out, axis in ((1, "x"), (side, "y")):
        mid = y if axis == "x" else x
        for off in (-0.62, 0.0, 0.62):
            wide = 0.17
            shape = [(-wide, 7.6), (wide, 7.6), (wide, 15.8), (0.0, 16.2), (-wide, 15.8)]
            at = (x if axis == "x" else y) + 0.92 * out
            s.k.plate("trim", shape, axis, mid + off, at, out, 0.15)
            s.k.plate("trim", rect(wide, 2.45, 7.2), axis, mid + off, at + 0.1 * out, out, 0.13)
            top = [(-0.14, 16.2), (0.14, 16.2), (0.14, 21.9), (0.0, 22.3), (-0.14, 21.9)]
            s.k.plate("trim", top, axis, mid + off * 0.85, at - 0.12 * out, out, 0.12)
    turret = [(0.78, 21.8), (0.78, 25.1), (0.92, 25.2), (0.82, 25.5), (0.76, 25.6),
              (0.74, 26.75), (0.8, 26.9), (0.68, 27.15), (0.17, 29.1), (0.17, 29.35),
              (0.08, 29.4), (0.08, 29.6)]  # fmt: skip
    s.m.tapered("trim", (x, y), turret, 8)
    for k in range(8):  # small dark openings under the spire
        a = math.radians(45 * k)
        px, py = x + 0.7 * math.cos(a), y + 0.7 * math.sin(a)
        ex, ey = x + 0.79 * math.cos(a), y + 0.79 * math.sin(a)
        s.m.rod("glass", (px, py, 26.2), (ex, ey, 26.2), 0.17, 0.17, 6)
    s.box("trim", x - 0.07, x + 0.07, y - 0.2, y + 0.2, 29.68, 29.84)
    s.box("trim", x - 0.07, x + 0.07, y - 0.07, y + 0.07, 29.55, 29.97)
    # The slimmer buttress beside the middle part, and those at the back
    y = side * 4.4
    s.box("trim", 21.0, 22.75, y - 0.35, y + 0.35, FOOT, 7.65)
    s.m.tapered("trim", (22.4, y), [(0.34, 7.6), (0.34, 7.75), (0.02, 8.4)])
    s.box("trim", 21.0, 22.3, y - 0.3, y + 0.3, 7.5, 15.2)
    s.bar("trim", [(y - 0.33, 15.1), (y + 0.33, 15.1), (y, 16.0)], "x", 21.5, 22.32)
    s.box("trim", 21.2, 22.05, y - 0.27, y + 0.27, 15.0, 22.3)
    for z0, z1, d in ((FOOT, 7.6, 0.45), (7.5, 15.4, 0.35), (15.3, 22.3, 0.2)):
        a, b = sorted((outer - 0.6 * side, outer + d * side))
        s.box("trim", back - d * 0.6, back + 0.5, a, b, z0, z1)
    # Front of the tower below the belfry: a tall narrow window, and a panel with a niche
    at, face = side * 6.2, front
    s.k.plate("trim", pointed(0.56, 0.6, 13.15, 9.05), "x", at, face, 1, 0.1)
    s.k.plate("trim", rect(0.62, 8.85, 9.1), "x", at, face, 1, 0.22)
    s.k.plate("glass", pointed(0.23, 0.3, 12.25, 9.55, 2), "x", at, face, 1, 0.14)
    s.k.plate("glass", disc(0.2, 12.95), "x", at, face, 1, 0.14)
    s.k.plate("trim", rect(1.15, 5.95, 6.22), "x", at, face, 1, 0.25)
    s.k.plate("trim", rect(1.1, 3.5, 3.72), "x", at, face, 1, 0.25)
    for off in (-0.98, 0.98):
        s.k.plate("trim", rect(0.12, 3.7, 6.0, off), "x", at, face, 1, 0.2)
    s.k.plate("trim", rect(0.88, 3.7, 6.0), "x", at, face, 1, 0.04)
    for off in (-0.56, 0.56):
        s.k.plate("glass", pointed(0.19, 0.25, 4.75, 3.85, 2), "x", at + off, face, 1, 0.08)
        s.k.plate("glass", disc(0.17, 5.45), "x", at + off, face, 1, 0.08)
    s.k.plate("trim", rect(0.26, 5.2, 5.75), "x", at, face, 1, 0.3)
    s.k.plate("trim", rect(0.26, 3.85, 4.15), "x", at, face, 1, 0.3)
    s.light("y", 19.2, outer, side, 0.25, 9.55, 13.2)


def _strips(s: _Clere, material: str, outer: tuple[float, float, float], inner: tuple[float, float, float], x0: float, x1: float, foot: float) -> None:  # noqa: E501  # fmt: skip
    """The band between two arches (half, rise, spring), and its two uprights."""
    half, wide = inner[0], outer[0]
    for side in (1, -1):
        s.box(material, x0, x1, side * half, side * wide, foot, outer[2] + 0.001)
    ys = [half * math.sin(math.pi / 2 * k / 6) for k in range(7)]
    for y0, y1 in itertools.pairwise(ys):
        shape = [(y0, arch(*inner, y0)), (y1, arch(*inner, y1)), (y1, arch(*outer, y1)),
                 (y0, arch(*outer, y0))]  # fmt: skip
        for side in (1, -1):
            s.bar(material, [(side * y, z) for y, z in shape], "x", x0, x1)
    foot_y = [half + (wide - half) * k for k in (0.0, 0.5, 0.8, 0.95, 1.0)]
    side_top = [(y, arch(*outer, y)) for y in foot_y]
    for side in (1, -1):
        s.bar(material, [(side * y, z) for y, z in [(half, outer[2] - 0.1), *side_top[::-1]]],
              "x", x0, x1)  # fmt: skip


def _front(s: _Clere) -> None:
    """The gable between the towers: the great arch with the rose window, and the arcade."""
    arch_out, arch_mid, arch_in = (3.55, 3.95, 11.95), (3.05, 3.4, 11.9), (2.5, 2.75, 11.8)
    slope, edge, gable = 1.02, 3.98, 15.05
    # The wall above and beside the great arch, in upright strips
    ys = [arch_out[0] * math.sin(math.pi / 2 * k / 6) for k in range(7)]
    ys = [*(-y for y in reversed(ys[1:])), *ys]
    for a, b in itertools.pairwise(ys):
        s.bar("wall", [(a, arch(*arch_out, a)), (b, arch(*arch_out, b)),
                       (b, gable + slope * (edge - abs(b))), (a, gable + slope * (edge - abs(a)))],
              "x", 20.55, GABLE)  # fmt: skip
    for side in (1, -1):
        a, b = side * arch_out[0], side * edge
        s.bar("wall", [(a, 6.5), (b, 6.5), (b, gable), (a, gable + slope * (edge - arch_out[0]))],
              "x", 20.55, GABLE)  # fmt: skip
        s.bar("trim", [(side * edge, gable - 0.1), (0.0, gable + slope * edge - 0.1),
                       (0.0, gable + slope * edge + 0.22), (side * edge, gable + 0.22)],
              "x", 20.5, GABLE + 0.22)  # fmt: skip
        # The open screen above, with a spike on every post
        s.bar("trim", rect(0.14, 18.42, 18.75, 20.95), "y", side * 0.95, side * 4.0)
        for y in (1.55, 2.1, 2.67, 3.23):
            foot = gable + slope * (edge - y)
            s.box("trim", 20.84, 21.06, side * y - 0.1, side * y + 0.1, foot, 18.7)
            s.pinnacle(20.95, side * y, 18.6, 18.8, 19.5, 0.09)
    _strips(s, "trim", arch_out, arch_mid, 20.6, GABLE + 0.1, 6.5)
    _strips(s, "trim", arch_mid, arch_in, 20.4, GABLE - 0.35, 6.5)
    # The rose window and the six lights under it
    face = 20.45
    s.box("trim", 20.2, face, -3.1, 3.1, 6.5, 11.8)
    s.bar("trim", pointed(2.95, 3.2, 11.7, 11.5), "x", 20.2, face)
    s.k.plate("trim", disc(2.32, 11.65), "x", 0.0, face, 1, 0.16)
    for k in range(8):
        a = math.radians(45 * k)
        c, q = math.cos(a), math.sin(a)
        petal = [(0.62, -0.2), (0.85, -0.33), (1.5, -0.36), (1.75, 0.0), (1.5, 0.36), (0.85, 0.33), (0.62, 0.2)]  # noqa: E501  # fmt: skip
        shape = [(t * c - w * q, 11.65 + t * q + w * c) for t, w in petal]
        s.k.plate("glass", shape, "x", 0.0, face, 1, 0.2)
        a += math.radians(22.5)
        for turn in (-0.12, 0.12):
            y, z = 1.9 * math.cos(a + turn), 1.9 * math.sin(a + turn)
            s.k.plate("glass", [(y + 0.19 * math.cos(t), 11.65 + z + 0.19 * math.sin(t))
                                for t in (math.radians(60 * i) for i in range(6))],
                      "x", 0.0, face, 1, 0.2)  # fmt: skip
    s.k.plate("glass", disc(0.38, 11.65), "x", 0.0, face, 1, 0.2)
    for y, top in ((0.36, 9.1), (1.12, 9.4), (1.86, 9.95)):
        for side in (1, -1):
            s.k.plate("glass", pointed(0.27, 0.34, top - 0.34, 7.75, 2), "x", side * y, face, 1, 0.1)  # noqa: E501  # fmt: skip
    # The niche on the gable, with a plain shape for the statue, and the cross
    for side in (1, -1):
        s.box("trim", 21.1, 21.55, side * 0.68, side * 1.05, 16.2, 19.8)
        s.box("trim", 21.05, 21.62, side * 0.62, side * 1.12, 19.8, 20.03)
    s.box("trim", 20.7, 21.15, -0.75, 0.75, 16.5, 19.9)
    s.bar("trim", [(-0.72, 19.0), (0.72, 19.0), (0.72, 19.75), (0.0, 20.2), (-0.72, 19.75)], "x",
          21.0, 21.6)  # fmt: skip
    s.m.tapered("trim", (21.4, 0.0), [(0.12, 15.95), (0.32, 16.2), (0.5, 16.45), (0.52, 16.7)], 8)
    s.m.tapered("statue", (21.42, 0.0), [(0.26, 16.7), (0.33, 17.2), (0.27, 18.0), (0.11, 18.35),
                                         (0.15, 18.5), (0.06, 18.7)], 8)  # fmt: skip
    s.m.tapered("trim", (21.2, 0.0), [(0.2, 20.0), (0.2, 20.45), (0.1, 20.65)], 8)
    s.box("gilt", 21.15, 21.25, -0.06, 0.06, 20.6, 22.17)
    s.box("gilt", 21.15, 21.25, -0.5, 0.5, 21.6, 21.72)
    # The arcade in front of the doors
    foot, spring, half, rise = 0.6, 4.05, 0.87, 1.3
    lo, hi, top = ARCADE - 0.35, ARCADE, 7.28
    s.box("trim", 20.9, hi - 0.05, -4.1, 4.1, 6.4, 7.18)
    s.box("trim", lo, hi, -4.1, 4.1, 5.55, 7.1)
    s.box("trim", lo - 0.05, hi + 0.12, -4.1, 4.1, 7.05, top)
    for y0, y1 in ((-4.1, -3.14), (-1.4, -0.87), (0.87, 1.4), (3.14, 4.1)):
        s.box("trim", lo, hi, y0, y1, foot - 0.2, 5.6)
    for c in (-2.27, 0.0, 2.27):
        steps = [half * math.sin(math.pi / 2 * k / 4) for k in range(5)]
        steps = [*(-y for y in reversed(steps[1:])), *steps]
        for a, b in itertools.pairwise(steps):
            za, zb = arch(half, rise, spring, a), arch(half, rise, spring, b)
            s.bar("trim", [(c + a, za), (c + b, zb), (c + b, 5.6), (c + a, 5.6)], "x", lo, hi)
        # Pairs of small dark openings in the parapet over each arch
        for pair in (-0.55, 0.55):
            for off in (-0.2, 0.2):
                s.k.plate("glass", pointed(0.12, 0.16, 6.62, 5.95, 2), "x", c + pair + off, hi, 1,
                          0.03)  # fmt: skip
    for k in range(7):
        s.box("trim", hi, hi + 0.12, -3.6 + 1.13 * k, -3.44 + 1.13 * k, 5.75, 7.1)
        s.pinnacle(hi, -3.4 + 1.13 * k, 7.2, 7.35, 7.95, 0.07) if 0 < k < 6 else None
    s.box("trim", 20.4, 21.0, -4.1, 4.1, FOOT, 6.6)
    for c in (-2.27, 0.0, 2.27):
        s.k.plate("door", pointed(0.78, 0.6, 2.7, foot), "x", c, 21.0, 1, 0.06)


def _porch(s: _Clere) -> None:
    """The curved platform in front of the doors, on a wall with two windows, and its steps."""
    curve = [(-4.15, 26.1), (-3.2, 26.45), (-2.2, 26.72), (-1.1, 26.95), (0.0, 27.03)]
    curve += [(-y, x) for y, x in reversed(curve[:-1])]
    for (ya, xa), (yb, xb) in itertools.pairwise(curve):
        for z0, z1, back in ((0.15, 0.62, None), (0.5, 1.55, 0.25), (1.45, 1.62, 0.33)):
            near_a, near_b = (22.0, 22.0) if back is None else (xa - back, xb - back)
            grow = 0.05 if z0 > 1 else 0.0
            v: list[Point] = [(near_a, ya, z0), (xa + grow, ya, z0), (xb + grow, yb, z0), (near_b, yb, z0)]  # noqa: E501  # fmt: skip
            v += [(x, y, z1) for x, y, _ in v]
            t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
            for i in range(4):
                j = (i + 1) % 4
                t += [(i, j, 4 + j), (i, 4 + j, 4 + i)]
            s.m.add("trim", v, t)
    s.box("trim", 20.9, 25.4, -4.1, 4.1, FOOT, 0.3)
    s.box("trim", 22.7, 26.0, 3.95, 4.2, 0.5, 1.58)
    for y in (-4.1, 4.1):
        s.m.tapered("trim", (26.1, y), [(0.24, FOOT), (0.24, 1.9), (0.3, 1.95), (0.3, 2.05),
                                        (0.05, 2.45)])  # fmt: skip
    for c in (-2.45, 0.0, 2.45):
        s.k.plate("trim", pointed(0.95, 0.7, -0.75, FOOT), "x", c, 25.4, 1, 0.1)
        if c:
            for off in (-0.36, 0.36):
                s.k.plate("glass", pointed(0.27, 0.32, -0.95, -2.7, 2), "x", c + off, 25.4, 1, 0.14)
                s.k.plate("glass", disc(0.2, -0.38), "x", c + off * 0.9, 25.4, 1, 0.14)
    n = 9
    for k in range(n):  # the steps down to the south
        y = -4.1 - 0.27 * k
        s.box("trim", 23.0, 26.0, y - 0.27, y, FOOT, 0.6 - 1.5 * (k + 1) / n + 0.08)
    for x in (22.9, 26.1):
        s.bar("trim", [(-4.1, 0.0), (-6.5, -1.5), (-6.5, -0.05), (-4.1, 1.55)], "x", x - 0.12, x + 0.12)  # noqa: E501  # fmt: skip


def build() -> Model:
    """The church on the map grid, with the middle of the nave and the anchor height at 0."""
    s = _Clere(Model("st_mary_of_the_angels_wellington"))
    _nave(s)
    _chapels(s)
    _back(s)
    for side in (-1, 1):
        _tower(s, side)
    _front(s)
    _porch(s)
    return s.m.placed(TURN_DEG, (0.0, 0.0))
