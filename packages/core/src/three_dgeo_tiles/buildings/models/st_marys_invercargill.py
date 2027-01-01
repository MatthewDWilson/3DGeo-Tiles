# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Mary's Basilica, Tyne Street, Invercargill (Francis William Petre, 1905). The record beside
this file (``st_marys_invercargill.json``) gives the sources, the rights and the position.

Built in the church's own axes: x runs along the front, to the right (west) as seen from the
street. y runs back (south) from the middle of the dome. The plan is a cross with four equal arms.
Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2021): every roof, gable and cross, the dome, and the plan and the
heights of the low parts.

**Measured in photographs** (1925 and 2011), with their cameras worked out together from LiDAR:
the front, the right side and the back of the church, the drum, the lantern and the dome's ribs.
The porch and the colonnade come from a photograph of 2006.

**Taken by likeness:** the left side has the right side's windows, which photographs from a
distance show to be alike. All 16 bays of the drum are the same.

**Simplified or left out:** the studs on the arches, the leading of the glass, the lettering, the
statue, the railings, the pipes, the signs and the plants.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, rect, span

#: The ground beside the church, which is height 0 in the finished model. In front of the
#: colonnade it is about 0.5 m lower.
DATUM = 2.85
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN = 183.23
CENTRE = (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "brick": ("#7d3d30", 0.9),
    "stone": ("#e6e0d0", 0.85),
    "shade": ("#cfc39f", 0.85),
    "render": ("#dedacb", 0.9),
    "concrete": ("#a5a39b", 0.95),
    "glass": ("#2b3a3c", 0.25),
    "dark": ("#3a3430", 0.9),
    "slate": ("#5c4e4a", 0.7),
    "lead": ("#4c5150", 0.6),
    "copper": ("#4b3d36", 0.55),
    "rib": ("#6f7f74", 0.6),
    "porch": ("#5f2a2a", 0.85),
    "door": ("#4a2a24", 0.7),
    "step": ("#8a7468", 0.9),
}

#: The lowest point of the walls, under the ground.
BASE = 2.0
#: The wall of each gable from the middle of the dome, and half the width of an arm.
WALL, HALF = 11.65, 6.05
#: The top of the plinth, the sills, the line where the arches start, and the band at that line.
PLINTH, SILL, SPRING, BAND = 4.93, 8.76, 12.45, 12.36


def _round(r: float, x: float, z: float, n: int, turn: float = 0.0) -> Section:
    ring = [turn + 2 * math.pi * k / n for k in range(n)]
    return [(x + r * math.cos(a), z + r * math.sin(a)) for a in ring]


class _Church(Boarded):
    """Adds the parts of this church. Every piece of a wall stands on its line y = 0."""

    def vault(self, material: str, at: float, z: float, r0: float, r1: float, out: float, back: float, n: int = 8) -> None:  # noqa: E501  # fmt: skip
        """Half of a round barrel, from ``out`` in front of the wall to ``back`` behind it."""
        m = Model("vault")
        m.arc(material, r0, r1, -back, out, 90.0, 90.0, n)
        s = m.solids[0]
        v: list[Point] = [(at + x, -h, z + y) for x, y, h in s.vertices.tolist()]
        self.m.add(material, v, [(a, b, c) for a, b, c in s.triangles.tolist()])

    def hoop(self, material: str, at: float, z: float, r0: float, r1: float, out: float, n: int = 8, whole: bool = False) -> None:  # noqa: E501  # fmt: skip
        """A curved band over an arch, or a whole ring. Only its front and its edges are seen, so
        it narrows to a line inside the wall."""
        count = n if whole else n + 1
        v: list[Point] = []
        for k in range(count):
            a = math.pi * k / n * (2 if whole else 1)
            c, s = math.cos(a), math.sin(a)
            for r, y in ((r1, -out), (r0, -out), ((r0 + r1) / 2, 0.45)):
                v.append((at + r * c, y, z + r * s))
        tris = [] if whole else [(0, 1, 2), (3 * n, 3 * n + 2, 3 * n + 1)]
        for k in range(n):
            p, q = 3 * k, 3 * ((k + 1) % count)
            for i in range(3):
                j = (i + 1) % 3
                tris += [(p + i, q + i, q + j), (p + i, q + j, p + j)]
        self.m.add(material, v, tris)

    def spokes(self, at: float, z: float, r0: float, r1: float, angles: list[float], out: float) -> None:  # noqa: E501  # fmt: skip
        """The white blocks that point to the middle of an arch."""
        for deg in angles:
            c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg))
            self.bar("stone", (at + r0 * c, z + r0 * s), (at + r1 * c, z + r1 * s), 0.11, out)

    def light(self, at: float) -> None:
        """One of the tall windows with a round top."""
        self.flat("stone", arched(1.43, SILL, SPRING, 8), at, 0.04)
        self.flat("glass", arched(1.15, SILL + 0.03, SPRING, 8), at, 0.07)
        self.spokes(at, SPRING, 1.38, 1.9, [22.5 * k for k in range(1, 8)], 0.03)
        self.hoop("stone", at, SPRING, 1.88, 2.28, 0.18)
        for k in range(5):
            z = SILL + 0.15 + 0.66 * k
            for s in (-1, 1):
                a, b = span(at + s * 1.4, at + s * 1.85)
                self.strip("stone", a, b, z, z + 0.32, 0.03)
        for z in (10.0, 11.2):
            self.strip("dark", at - 1.15, at + 1.15, z - 0.03, z + 0.03, 0.09)

    def sill(self, at: float) -> None:
        sec: Section = [(0.05, SILL - 0.34), (-0.12, SILL - 0.34), (-0.24, SILL - 0.05), (0.05, SILL + 0.08)]  # noqa: E501  # fmt: skip
        self.m.prism("stone", sec, "x", at - 1.88, at + 1.88)

    def band_(self, x0: float, x1: float) -> None:
        """The band with studs at the foot of the arches."""
        sec: Section = [(0.05, BAND - 0.5), (-0.07, BAND - 0.5), (-0.13, BAND - 0.28), (-0.36, BAND), (0.05, BAND)]  # noqa: E501  # fmt: skip
        self.m.prism("stone", sec, "x", x0, x1)

    def quoins(self, at: float, side: int, z0: float, z1: float, long_first: bool) -> None:
        """The stones of a corner on one of its faces. They reach back from ``at`` to ``side``."""
        a, b = span(at, at + side * 0.3)
        self.strip("stone", a, b, z0, z1, 0.04)
        n = round((z1 - z0) / 0.53)
        for k in range(0 if long_first else 1, n, 2):
            a, b = span(at + side * 0.28, at + side * 0.56)
            self.strip("stone", a, b, z0 + k * (z1 - z0) / n, z0 + (k + 1) * (z1 - z0) / n, 0.04)


def _coping(w: _Church, apex: float, slope: float, half: float, y0: float, y1: float) -> None:
    """The two slopes of stone on a gable, in two courses."""
    for s in (-1, 1):
        for a, b, lip in ((0.0, 0.26, 0.0), (0.24, 0.5, 0.14)):
            sec = [(0.0, apex - a), (s * half, apex - a - slope * half), (s * half, apex - b - slope * half), (0.0, apex - b)]  # noqa: E501  # fmt: skip
            w.m.prism("stone", sec, "y", y0 + lip, y1)


def _gable(two: bool) -> _Church:
    """The end wall of an arm, as seen from outside: two tall windows, or the round window."""
    f = _Church("gable")
    f.m.prism("brick", [(-HALF, 14.0), (HALF, 14.0), (HALF, 16.2), (0.0, 19.45), (-HALF, 16.2)], "y", 0.0, 0.5)  # noqa: E501  # fmt: skip
    _coping(f, 19.93, 0.515, 7.05, -0.4, 0.6)
    f.box("stone", -HALF - 0.06, HALF + 0.06, -0.1, 0.5, 15.42, 15.82)
    for s in (-1, 1):
        a, b = span(s * 5.5, s * (HALF + 0.05))
        f.strip("stone", a, b, 15.8, 16.45, 0.1)
        f.bar("stone", (s * 5.35, 15.78), (0.0, 18.52), 0.16, 0.12)
        # the scroll under the end of the coping
        sec = [(s * 6.0, 15.42), (s * 6.35, 15.55), (s * 6.7, 15.85), (s * 6.95, 16.2), (s * 6.0, 16.5)]  # noqa: E501  # fmt: skip
        f.m.prism("stone", sec, "y", -0.16, 0.6)
        f.quoins(s * (HALF + 0.03), -s, PLINTH, 15.42, s > 0)
    if two:
        for x in (-3.07, 3.07):
            f.light(x)
            f.sill(x)
        f.band_(-1.66, 1.66)
        for s in (-1, 1):
            a, b = span(s * 4.48, s * (HALF + 0.36))
            f.band_(a, b)
    else:
        z = 11.84
        f.hoop("stone", 0.0, z, 1.9, 2.2, 0.06, n=16, whole=True)
        f.flat("glass", _round(1.95, 0.0, z, 16), 0.0, 0.03)
        f.spokes(0.0, z, 2.15, 2.65, [22.5 * k + 11.25 for k in range(16)], 0.03)
        f.hoop("stone", 0.0, z, 2.6, 2.82, 0.05, n=16, whole=True)
        f.hoop("stone", 0.0, z, 2.72, 3.08, 0.18)
        for s in (-1, 1):
            a, b = span(s * 2.8, s * (HALF + 0.36))
            f.band_(a, b)
        f.box("stone", -4.8, 4.8, -0.15, 0.05, 8.44, 8.7)
    return f


def _gable_cross() -> Model:
    m = Model("cross")
    m.tapered("stone", (0.0, 0.0), [(0.52, 19.5), (0.52, 19.98), (0.33, 20.1), (0.33, 20.35), (0.16, 20.5)])  # noqa: E501  # fmt: skip
    m.tapered("stone", (0.0, 0.0), [(0.1, 20.45), (0.1, 21.55)])
    m.prism("stone", rect(0.46, 21.08, 21.28), "y", -0.09, 0.09)
    return m


def _return(w: _Church, turn: float, at: tuple[float, float], s: int, door: bool) -> None:
    """The side wall of an arm between the corner and the angle with the next arm. The line of the
    part starts at the middle of its window, 8.65 m from the axis. Its outer corner lies to the
    right where ``s`` = 1."""
    f = _Church("return")
    inner, outer = 8.65 - HALF, WALL - 8.65
    f.light(0.0)
    f.sill(0.0)
    a, b = span(s * 1.41, s * (outer + 0.36))
    f.band_(a, b)
    a, b = span(-s * 1.41, -s * (inner - 0.02))
    f.band_(a, b)
    f.quoins(s * (outer + 0.03), -s, PLINTH, 15.42, True)
    # the eaves
    a, b = span(-s * (inner - 0.1), s * (outer - 0.1))
    f.m.prism("stone", [(0.1, 15.4), (-0.08, 15.4), (-0.12, 15.68), (-0.45, 15.82), (-0.72, 16.0), (-0.72, 16.1), (0.1, 16.1)], "x", a, b)  # noqa: E501  # fmt: skip
    a, b = span(-s * inner, s * outer)
    f.box("render", a, b + 0.0, -0.25, 0.1, BASE, 4.72)
    f.box("render", a, b, -0.34, 0.1, 4.7, PLINTH)
    if door:
        _side_door(f)
    w.put(f, turn, at)


def _side_door(f: _Church) -> None:
    """The door in the angle beside the front, under its round hood."""
    z, out = 6.3, 1.75
    f.vault("stone", 0.0, z, 0.9, 1.38, out, 0.1)
    for s in (-1, 1):
        a, b = span(s * 0.9, s * 1.38)
        f.box("stone", a, b, -out, 0.1, 5.75, z + 0.02)
        f.box("brick", a + 0.03, b - 0.03, -0.9, 0.1, PLINTH, 5.8)
        f.box("render", a - 0.06, b + 0.06, -1.0, 0.1, BASE, PLINTH)
    f.box("step", -1.3, 1.3, -1.5, 0.1, BASE, 3.6)
    f.flat("door", arched(0.9, 3.6, z, 8), 0.0, 0.4, 0.5)
    f.strip("stone", -0.9, 0.9, 5.95, 6.12, 0.43)


def _arms(w: _Church) -> None:
    """The walls and the roofs of the four arms."""
    wall = [(-HALF, BASE), (HALF, BASE), (HALF, 15.95), (0.0, 19.25), (-HALF, 15.95)]
    roof = [(-6.8, 15.85), (6.8, 15.85), (6.8, 16.0), (0.0, 19.58), (-6.8, 16.0)]
    for axis in ("x", "y"):
        w.m.prism("brick", wall, axis, -WALL, WALL)
        w.m.prism("slate", roof, axis, -11.15, 11.15)
        for s in (-1, 1):
            a, b = span(s * 6.68, s * 6.82)
            for t in (-1, 1):
                lo, hi = span(t * 6.7, t * 11.1)
                w.m.prism("lead", rect((b - a) / 2, 15.98, 16.14, (a + b) / 2), axis, lo, hi)
    for turn, at in ((0.0, (0.0, -WALL)), (90.0, (WALL, 0.0)), (180.0, (0.0, WALL)), (-90.0, (-WALL, 0.0))):  # noqa: E501  # fmt: skip
        f = _gable(turn != 180.0)
        reach = HALF + 0.25
        f.box("render", -reach, reach, -0.25, 0.3, BASE, 4.72)
        f.box("render", -reach - 0.1, reach + 0.1, -0.35, 0.3, 4.7, PLINTH)
        f.box("render", -reach - 0.1, reach + 0.1, -0.33, 0.3, BASE, 3.55)
        f.put_model(_gable_cross(), 0.0, (0.0, 0.15))
        w.put(f, turn, at)
    for s in (-1, 1):
        for t in (-1, 1):  # the sides of the arms that run along x, and then along y
            x, y = s * 8.65, t * 8.65
            _return(w, 0.0 if t < 0 else 180.0, (x, t * HALF), -s * t, t < 0)
            _return(w, 90.0 * s, (s * HALF, y), s * t, False)


def _around(w: _Church, part: _Church, r: float, k: int) -> None:
    """Puts a part on the flat face ``k`` of a shaft with 32 sides."""
    a = math.radians(11.25 * k)
    w.put(part, 11.25 * k + 90.0, (r * math.cos(a), r * math.sin(a)))


def _drum(w: _Church) -> None:
    o = (0.0, 0.0)
    w.m.tapered("lead", o, [(8.8, 16.2), (7.5, 18.1), (6.75, 19.6), (6.35, 20.3)], 32)
    w.m.tapered("stone", o, [(6.3, 20.2), (6.14, 20.42), (6.14, 21.95), (6.34, 22.02), (6.34, 22.14), (6.12, 22.5)], 32)  # noqa: E501  # fmt: skip
    w.m.tapered("stone", o, [(5.9, 22.4), (5.9, 24.95), (6.12, 25.08), (6.18, 25.4)], 32)
    w.m.tapered("shade", o, [(6.14, 25.38), (6.9, 26.15)], 32)
    w.m.tapered("copper", o, [(7.02, 26.12), (7.18, 26.2), (7.18, 26.38), (6.3, 26.62), (6.24, 27.4)], 32)  # noqa: E501  # fmt: skip
    bay = _Church("window bay")
    bay.flat("shade", arched(0.56, 22.5, 24.42, 6), 0.0, 0.02)
    bay.flat("glass", arched(0.48, 22.56, 24.42, 6), 0.0, 0.04)
    for z in (23.2, 23.8):
        bay.strip("dark", -0.48, 0.48, z - 0.02, z + 0.02, 0.06, 0.1)
    bay.strip("dark", -0.02, 0.02, 22.56, 24.85, 0.06, 0.1)
    low = _Church("panel")
    low.strip("shade", -0.36, 0.36, 20.68, 21.36, 0.03)
    low.strip("stone", -0.27, 0.27, 20.76, 21.28, 0.05)
    low.flat("shade", [(-0.52, 21.62), (0.52, 21.62), (0.42, 21.9), (-0.42, 21.9)], 0.0, 0.03)
    pair = _Church("pilaster bay")
    for s in (-1, 1):
        x = s * 0.3
        pair.strip("stone", x - 0.17, x + 0.17, 22.42, 24.62, 0.24, 0.9)
        pair.m.prism("stone", [(0.0, 25.45), (-0.5, 25.45), (-0.9, 26.1), (0.0, 26.1)], "x", x - 0.1, x + 0.1)  # noqa: E501  # fmt: skip
    pair.strip("stone", -0.56, 0.56, 22.16, 22.48, 0.32, 0.9)
    pair.m.prism("stone", [(0.1, 24.6), (-0.3, 24.6), (-0.5, 25.2), (-0.5, 25.38), (0.1, 25.38)], "x", -0.58, 0.58)  # noqa: E501  # fmt: skip
    base = _Church("grille bay")
    base.strip("stone", -0.6, 0.6, 20.4, 21.98, 0.1)
    base.box("stone", -0.64, 0.64, -0.44, 0.1, 21.94, 22.16)
    base.strip("shade", -0.36, 0.36, 20.56, 21.28, 0.13)
    for x in (-0.17, 0.0, 0.17):
        base.strip("dark", x - 0.045, x + 0.045, 20.62, 21.2, 0.15)
    for k in range(16):
        _around(w, bay, 5.9, 2 * k)
        _around(w, low, 6.14, 2 * k)
        _around(w, pair, 5.9, 2 * k + 1)
        _around(w, base, 6.14, 2 * k + 1)


#: The outline of the dome: radius and height.
DOME: Section = [(6.17, 27.35), (6.15, 28.5), (5.98, 29.5), (5.62, 30.45), (5.06, 31.55), (4.12, 32.75), (2.9, 33.72), (1.5, 34.45)]  # noqa: E501  # fmt: skip


def _dome(w: _Church) -> None:
    m = Model("dome")
    m.turned("copper", DOME, 32)
    n = len(DOME)
    for k in range(16):  # a rib on the joint of each bay: a flat face, and an edge inside the dome
        a = math.radians(22.5 * k + 11.25)
        c, s = math.cos(a), math.sin(a)
        v: list[Point] = []
        for r, z in DOME:
            for q, t in ((r - 0.15, 0.0), (r + 0.06, 0.07), (r + 0.06, -0.07)):
                v.append((q * c - t * s, q * s + t * c, z + 0.03))
        tris = [(0, 1, 2), (3 * n - 3, 3 * n - 1, 3 * n - 2)]
        for i in range(0, 3 * n - 3, 3):
            for j in range(3):
                h = (j + 1) % 3
                tris += [(i + j, i + 3 + h, i + h), (i + j, i + 3 + j, i + 3 + h)]
        m.add("rib", v, tris)
    w.put_model(m, 0.0, (0.0, 0.0))
    o = (0.0, 0.0)
    w.m.tapered("stone", o, [(1.62, 34.25), (1.62, 34.62), (1.3, 34.9), (1.3, 36.35), (1.52, 36.5), (1.52, 36.68)], 16)  # noqa: E501  # fmt: skip
    w.m.tapered("lead", o, [(1.4, 36.66), (1.38, 37.1), (0.9, 37.5), (0.3, 37.75)], 16)
    f = _Church("lantern bay")
    f.strip("dark", -0.3, 0.3, 34.95, 36.25, 0.03)
    f.flat("stone", arched(0.42, 36.68, 36.85, 5), 0.0, 0.14, 0.4)
    f.flat("dark", arched(0.27, 36.7, 36.85, 4), 0.0, 0.17, 0.4)
    for k in range(8):
        a = math.radians(45 * k)
        w.put(f, 45.0 * k + 90.0, (1.3 * math.cos(a), 1.3 * math.sin(a)))
    w.m.tapered("stone", o, [(0.3, 37.7), (0.3, 37.9), (0.18, 38.0), (0.17, 40.5)])
    w.box("stone", -1.12, 1.12, -0.15, 0.15, 39.15, 39.52)


def _low_parts(w: _Church) -> None:
    """The blocks in the angles at the back, the annexe and the small parts of the right side."""
    for s, edge in ((1, 11.0), (-1, 11.2)):
        y = 11.6
        a, b = span(s * 6.0, s * edge)
        w.box("brick", a, b, 6.0, y, BASE, 8.14)
        w.box("lead", a, b, 6.0, y, 8.1, 8.16)
        lo, hi = span(s * (edge - 0.4), s * (edge + 0.1))
        for z0, z1, out in ((8.12, 9.02, 0.0), (9.0, 9.15, 0.05)):
            w.box("stone", lo - out, hi + out, 6.05, y + 0.1 + out, z0, z1)
            p, q = span(s * 6.05, s * (edge + 0.1))
            w.box("stone", p, q, y - 0.35 - out, y + 0.1 + out, z0, z1)
        p, q = span(s * 6.0, s * (edge + 0.2))
        w.box("render", p, q, 6.0, y + 0.2, BASE, PLINTH)
        f = _Church("side")
        u = s * (8.5 - 6.05 - (y - 6.05) / 2)
        f.hoop("stone", u, 6.5, 0.72, 1.0, 0.16)
        f.flat("stone", arched(0.75, PLINTH + 0.05, 6.5, 8), u, 0.05)
        f.flat("glass", arched(0.52, 5.06, 6.5, 8), u, 0.07)
        for t in (-1, 1):
            a, b = span(u + t * 0.68, u + t * 1.05)
            f.strip("stone", a, b, 6.3, 6.52, 0.18)
        f.quoins(s * ((y - 6.05) / 2 + 0.03), -s, PLINTH, 8.3, True)
        w.put(f, 90.0 * s, (s * edge, 6.05 + (y - 6.05) / 2))
        g = _Church("back")
        c = (6.05 + edge) / 2
        if s < 0:  # the same window again on the back of the left block, seen in 2006
            g.hoop("stone", 0.0, 6.5, 0.72, 1.0, 0.16)
            g.flat("stone", arched(0.75, PLINTH + 0.05, 6.5, 8), 0.0, 0.05)
            g.flat("glass", arched(0.52, 5.06, 6.5, 8), 0.0, 0.07)
        g.quoins(-s * ((edge - 6.05) / 2 + 0.03), s, PLINTH, 8.3, False)
        w.put(g, 180.0, (s * c, y))
    # the white annexe at the back
    w.box("render", 2.3, 10.1, WALL - 0.1, 15.65, BASE, 6.56)
    f = _Church("annexe")
    f.strip("dark", -7.4, -6.4, 2.9, 6.05, 0.02)
    f.strip("door", -5.65, -3.7, 2.9, 4.95, 0.02)
    w.put(f, 180.0, (0.0, 15.65))
    # the right side: two low projections, and the niche between the windows
    for y0, y1 in ((-4.85, -1.55), (1.35, 4.85)):
        w.box("brick", WALL - 0.1, 12.8, y0, y1, BASE, 6.0)
        w.box("stone", WALL - 0.1, 12.88, y0 - 0.08, y1 + 0.08, 5.98, 6.27)
        w.box("render", WALL - 0.1, 13.0, y0 - 0.2, y1 + 0.2, BASE, PLINTH)
        f = _Church("slot")
        f.strip("glass", -0.22, 0.22, 5.2, 5.8, 0.02)
        w.put(f, 90.0, (12.8, (y0 + y1) / 2))
    f = _Church("niche")
    f.flat("stone", arched(0.62, 6.4, 8.52, 8), 0.0, 0.1)
    f.flat("shade", arched(0.4, 6.55, 8.52, 8), 0.0, 0.12)
    f.hoop("stone", 0.0, 8.52, 0.5, 0.72, 0.24)
    w.put(f, 90.0, (WALL, -0.05))
    # the landing and the ramp on the left side
    w.m.prism("render", [(1.5, BASE), (9.9, BASE), (9.9, 3.92), (5.5, 3.8), (1.5, 3.1)], "x", -14.0, -11.9)  # noqa: E501  # fmt: skip


def _porch(w: _Church) -> None:
    """The gabled porch of today, with the round entrance arch and the steps."""
    y0, y1, half = -18.8, -12.55, 6.6
    sec = [(-half, BASE), (half, BASE), (half, 9.15), (0.0, 13.2), (-half, 9.15)]
    w.m.prism("porch", sec, "y", y0, y1)
    w.m.prism("slate", [(-7.0, 9.0), (7.0, 9.0), (7.0, 9.14), (0.0, 13.42), (-7.0, 9.14)], "y", y0 + 0.3, y1 - 0.3)  # noqa: E501  # fmt: skip
    f = _Church("porch")
    _coping(f, 13.84, 0.611, 7.05, -0.15, 1.4)
    _coping(f, 13.84, 0.611, 7.05, 5.25, 6.55)
    for s in (-1, 1):
        f.bar("stone", (s * 6.1, 8.9), (0.0, 12.55), 0.1, 0.05)
        f.m.prism("stone", [(s * 6.6, 9.9), (s * 7.05, 9.5), (s * 6.95, 9.05), (s * 6.55, 8.75), (s * 6.2, 8.7), (s * 6.3, 8.95)], "y", -0.1, 1.4)  # noqa: E501  # fmt: skip
    f.flat("stone", _round(0.98, 0.0, 10.55, 16), 0.0, 0.05)
    f.flat("glass", _round(0.76, 0.0, 10.55, 16), 0.0, 0.07)
    w.put(f, 0.0, (0.0, y0))
    # a low link joins it to the old front, which stands free behind it
    w.box("porch", -4.5, 4.5, y1 - 0.1, -WALL + 0.1, BASE, 7.9)
    w.box("lead", -4.55, 4.55, y1 - 0.1, -WALL + 0.1, 7.88, 8.02)
    w.box("step", -6.9, 6.9, y1 - 0.9, -WALL, BASE, 3.55)
    # the entrance, whose arch is like the one that the front had in 1925
    front, z = -23.6, 6.33
    e = _Church("entrance")
    e.vault("stone", 0.0, z, 0.92, 1.8, 0.0, 4.6)
    e.vault("stone", 0.0, z, 1.72, 2.02, 0.12, 0.9)
    e.hoop("shade", 0.0, z, 1.25, 1.6, 0.03)
    for s in (-1, 1):
        a, b = span(s * 0.92, s * 1.95)
        e.box("stone", a, b, 0.0, 1.0, 5.72, z + 0.02)
        e.box("porch", a + 0.04, b - 0.04, 0.05, 1.0, 4.3, 5.75)
        e.box("render", a - 0.06, b + 0.06, -0.08, 1.1, BASE, 4.33)
    w.put(e, 0.0, (0.0, front))
    d = _Church("door")
    d.flat("dark", arched(0.95, 3.6, z, 10), 0.0, 0.02)
    d.strip("door", -0.85, 0.85, 3.6, 6.2, 0.05)
    d.strip("stone", -0.02, 0.02, 3.6, 6.2, 0.08)
    w.put(d, 0.0, (0.0, -21.6))
    w.box("porch", -1.6, 1.6, -21.6, y0, BASE, 7.0)
    w.box("step", -5.4, 5.4, -23.4, y0, BASE, 3.6)
    for k in range(5):
        w.box("step", -4.4, 4.4, front - 0.4 * (k + 1) - 0.1, -23.3, BASE, 3.42 - 0.18 * k)
    for s in (-1, 1):
        a, b = span(s * 4.4, s * 4.9)
        w.box("render", a, b, front - 2.9, front - 2.45, BASE, 4.0)


def _colonnade(w: _Church) -> None:
    """The two curved wings of the colonnade, about a point 30 m in front of the dome."""
    mid, end = -30.0, 1.72
    for s in (-1, 1):
        m = Model("wing")
        # from the porch round to the end, as angles from the x axis
        a0, a1 = math.degrees(math.asin(end / 12.35)), 72.0
        a, half = (a0 + a1) / 2, (a1 - a0) / 2
        at = a if s > 0 else 180.0 - a
        m.arc("render", 8.7, 12.35, 6.75, 6.93, at, half, 6)
        m.arc("stone", 8.55, 8.85, 6.25, 7.2, at, half, 6)
        m.arc("stone", 12.15, 12.45, 6.25, 7.2, at, half, 6)
        m.arc("concrete", 12.2, 12.4, BASE, 5.45, at, half, 6)
        m.arc("step", 8.75, 12.2, BASE, 3.0, at, half, 6)
        m.arc("concrete", 8.62, 8.78, BASE, 3.7, at, half, 6)
        w.put_model(m, 0.0, (0.0, mid))
        for deg in (a0 + 1.5, 24.0, 38.0, 52.0, 66.0):
            t = math.radians(deg)
            for r in (8.7, 12.3):
                x, y = s * r * math.cos(t), mid + r * math.sin(t)
                w.box("stone", x - 0.16, x + 0.16, y - 0.16, y + 0.16, BASE, 6.3)
        # the straight roof in front of the porch
        a, b = span(s * 1.9, s * 5.6)
        w.box("render", a, b, -23.2, -19.0, 6.75, 6.93)
        w.box("stone", a, b, -23.3, -23.0, 6.25, 7.2)


def build() -> Model:
    """The whole church."""
    w = _Church("st_marys_invercargill")
    _arms(w)
    _drum(w)
    _dome(w)
    _low_parts(w)
    _porch(w)
    _colonnade(w)
    return w.m.placed(TURN, CENTRE, DATUM)
