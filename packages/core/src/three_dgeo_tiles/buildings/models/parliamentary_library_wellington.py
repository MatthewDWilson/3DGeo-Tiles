# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Parliamentary Library, Wellington (Thomas Turnbull and John Campbell, 1899).

The record beside this file (``parliamentary_library_wellington.json``) gives the sources, the
rights and the position.

Built in the building's own axes and turned at the end: x runs from the back to the entrance
front (nearly east), y along that front (nearly north). Heights are metres in NZVD2016 while
building; the anchor height is taken off at the end.

**Measured** in the open 2019 to 2020 Wellington LiDAR: walls, all roofs, parapets, gables,
chimneys, the porch and its steps.

**Measured from photographs:** the entrance front, the porch and the south walls of the two front
blocks. The cameras of three photographs were worked out together, from points that LiDAR also
measured. The windows of the west wall come from an aerial view of 1992.

**Rebuilt from 1992 to 1995:** everything behind that west wall, which was kept. The roofs, the
north gables and the low south wing at the back are of that time.

**Drawn plainly:** the lion over the porch is a plain shape, not a copy of the sculpture. The
leaf and tile patterns of the gilt bands are flat colour.

**Guesses:** the windows of the north side and of the low south wing at the back, which no open
photograph shows as they are now.

**Left out:** the bridge to Parliament House of the 1990s, four rooflights in the light well, and a
low flat-roofed part at the back. Who designed them, and when, isn't known to us.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.church import Church, arch, disc, pointed
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Walls, rect, span

#: Anticlockwise from east to the x axis.
TURN_DEG = -4.527
#: The anchor height: the ground at the north end of the entrance front.
DATUM = 16.6
FOOT = 12.0
#: Middles of the two gables on the entrance front, and the walls they stand on.
GABLE_S, GABLE_N = -8.15, 8.65
FRONT_S, FRONT_N = 20.95, 32.35
#: The porch: its front, its middle, and its floor.
PORCH, MID, FLOOR = 27.3, -8.05, 18.7

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e4d8c6", 0.85),
    "trim": ("#efe7da", 0.8),
    "shade": ("#cdbfab", 0.9),
    "gilt": ("#c09d52", 0.7),
    "roof": ("#a5474b", 0.7),
    "iron": ("#7a2c40", 0.6),
    "pot": ("#b5493c", 0.85),
    "glass": ("#3f4c55", 0.3),
    "dark": ("#5a4f47", 0.9),
    "step": ("#a39c90", 0.9),
}

#: Mouldings round the front blocks: material, bottom, top, and how far they stand out.
BANDS = [("shade", FOOT, 18.7, 0.2), ("wall", 18.7, 19.45, 0.12), ("gilt", 23.72, 24.0, 0.12),
         ("trim", 24.0, 24.1, 0.2), ("trim", 24.75, 24.98, 0.14), ("gilt", 29.3, 29.8, 0.18),
         ("trim", 29.8, 30.05, 0.4)]  # fmt: skip


class _Library:
    def __init__(self, model: Model) -> None:
        self.m, self.k, self.w = model, Church(model, FOOT), Walls(model)

    def box(self, material: str, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
        self.w.box(material, x0, x1, *span(y0, y1), z0, z1)

    def slab(self, material: str, low: list[tuple[float, float]], z0: float, high: list[tuple[float, float]], z1: float) -> None:  # noqa: E501  # fmt: skip
        """A solid between two four-cornered outlines, both anticlockwise from above."""
        v: list[Point] = [(x, y, z0) for x, y in low] + [(x, y, z1) for x, y in high]
        t = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
        for i in range(4):
            j = (i + 1) % 4
            t += [(i, j, 4 + j), (i, 4 + j, 4 + i)]
        self.m.add(material, v, t)

    def cut(self, material: str, near: list[Point], far: list[Point]) -> None:
        """A bar whose two ends are the same section at different places. ``near`` has the
        smaller x and runs clockwise seen from the far end."""
        n = len(near)
        t = [(0, i, i + 1) for i in range(1, n - 1)]
        t += [(n, n + i + 1, n + i) for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            t += [(i, n + i, n + j), (i, n + j, j)]
        self.m.add(material, [*near, *far], t)

    def lancet(self, axis: str, at: float, face: float, out: int, sill: float = 25.05, plain: bool = False) -> None:  # noqa: E501  # fmt: skip
        """An upper window: a pointed light in a deep frame, with a hood over it. ``plain``
        leaves out the frame, for sides that no photograph shows."""
        spring, n = 27.25, 2 if plain else 3
        self.k.plate("trim", pointed(1.13, 1.45, spring, spring - 0.12, n), axis, at, face, out, 0.12)  # noqa: E501  # fmt: skip
        if not plain:
            self.k.plate("shade", pointed(0.8, 1.1, spring, sill, 2), axis, at, face, out, 0.14)
        self.k.plate("glass", pointed(0.47, 0.8, spring, sill + 0.05, 2), axis, at, face, out, 0.17)

    def square(self, axis: str, at: float, face: float, out: int, plain: bool = False) -> None:
        """A lower window: a light with cut corners under a straight hood."""
        self.k.plate("trim", rect(1.1, 21.95, 23.35), axis, at, face, out, 0.12)
        if plain:
            self.k.plate("glass", rect(0.47, 19.7, 22.6), axis, at, face, out, 0.17)
            return
        self.k.plate("shade", rect(0.78, 19.6, 23.05), axis, at, face, out, 0.14)
        light = [(-0.47, 19.7), (0.47, 19.7), (0.47, 22.4), (0.3, 22.72), (-0.3, 22.72), (-0.47, 22.4)]  # noqa: E501  # fmt: skip
        self.k.plate("glass", light, axis, at, face, out, 0.17)

    def rose(self, axis: str, at: float, face: float, out: int, plain: bool) -> None:
        """The round window of eight petals in a gable, or a plain round one."""
        self.k.plate("trim", pointed(1.3, 1.6, 31.75, 30.45, 3), axis, at, face, out, 0.1)
        if plain:
            self.k.plate("glass", disc(0.95, 31.75), axis, at, face, out, 0.13)
            return
        self.k.plate("shade", disc(1.08, 31.75), axis, at, face, out, 0.13)
        self.k.plate("glass", disc(0.5, 31.75), axis, at, face, out, 0.16)
        for k in range(8):
            a = math.radians(45 * k)
            c, q = 0.7 * math.cos(a), 0.7 * math.sin(a)
            petal = [(c + 0.29 * math.cos(b), 31.75 + q + 0.29 * math.sin(b))
                     for b in (a + math.radians(72 * i) for i in range(5))]  # fmt: skip
            self.k.plate("glass", petal, axis, at, face, out, 0.16)

    def pinnacle(self, x: float, y: float) -> None:
        """A spire with a leafy tip on the parapet, and the slim column on a bracket below."""
        self.m.tapered("trim", (x, y), [(0.38, 29.9), (0.36, 31.4), (0.54, 31.52), (0.5, 31.6),
                                        (0.11, 32.8), (0.1, 33.4)], 6)  # fmt: skip
        self.box("trim", x - 0.22, x + 0.22, y - 0.22, y + 0.22, 33.03, 33.17)

    def column(self, x: float, y: float) -> None:
        self.m.tapered("trim", (x, y), [(0.06, 26.5), (0.24, 26.95), (0.15, 27.0), (0.15, 28.65),
                                        (0.33, 29.0), (0.33, 29.3)])  # fmt: skip

    def finial(self, x: float, y: float, foot: float, tip: float) -> None:
        self.m.tapered("trim", (x, y), [(0.2, foot), (0.1, foot + 0.35), (0.14, tip - 0.4),
                                        (0.04, tip)])  # fmt: skip
        self.box("trim", x - 0.28, x + 0.28, y - 0.28, y + 0.28, tip - 0.62, tip - 0.42)

    def bands(self, x0: float, x1: float, y0: float, y1: float) -> None:
        """The mouldings round a front block, as boxes that stand out of its walls."""
        for name, z0, z1, d in BANDS:
            self.box(name, x0 - d, x1 + d, y0 - d, y1 + d, z0, z1)

    def parapet(self, axis: str, at: float, lo: float, hi: float, solid: bool = False, pitch: float = 0.72) -> None:  # noqa: E501  # fmt: skip
        """An arcaded parapet along ``axis``, open or with closed panels."""
        for z0, z1, half in ((30.0, 30.25, 0.2), (30.72, 30.93, 0.3)):
            self.m.prism("trim", rect(half, z0, z1, at), axis, lo, hi)
        if solid:
            self.m.prism("shade", rect(0.08, 30.2, 30.75, at), axis, lo, hi)
        n = max(1, round((hi - lo) / pitch))
        for i in range(n + 1):
            c = lo + (hi - lo) * i / n
            self.m.prism("trim", rect(0.14, 30.2, 30.75, at), axis, c - 0.11, c + 0.11)

    def cresting(self, a: tuple[float, float], b: tuple[float, float], z: float) -> None:
        """The iron railing round the flat of a roof: a rail and pointed bars."""
        along = "x" if a[1] == b[1] else "y"
        i = 0 if along == "x" else 1
        lo, hi, at = min(a[i], b[i]), max(a[i], b[i]), a[1 - i]
        self.m.prism("iron", rect(0.03, z + 0.45, z + 0.52, at), along, lo, hi)
        n = max(1, round((hi - lo) / 1.15))
        for k in range(n + 1):
            c = lo + (hi - lo) * k / n
            x, y = (c, at) if along == "x" else (at, c)
            top = z + (1.9 if k in (0, n) else 0.95)
            self.w.pyramid("iron", [(x - 0.07, y - 0.07), (x + 0.07, y - 0.07), (x + 0.07, y + 0.07), (x - 0.07, y + 0.07)], z - 0.1, (x, y, top))  # noqa: E501  # fmt: skip

    def chimney(self, x: float, y: float, dx: float, dy: float, foot: float, top: float, pots: int = 3) -> None:  # noqa: E501  # fmt: skip
        """``top`` is the top of the pots."""
        cap = top - 0.4
        for z0, z1, d in ((foot, cap - 0.75, 0.0), (cap - 1.75, cap - 1.6, 0.1), (cap - 0.9, cap - 0.72, 0.18)):  # noqa: E501  # fmt: skip
            self.box("trim", x - dx - d, x + dx + d, y - dy - d, y + dy + d, z0, z1)
        w, q = dx + 0.18, dy + 0.18
        a, b = (dx * 0.75, dy * 0.55) if dx > dy else (dx * 0.55, dy * 0.75)
        self.slab("trim", [(x - w, y - q), (x + w, y - q), (x + w, y + q), (x - w, y + q)], cap - 0.72,  # noqa: E501
                  [(x - a, y - b), (x + a, y - b), (x + a, y + b), (x - a, y + b)],
                  cap)  # fmt: skip
        for k in range(pots):
            t = (k + 0.5) / pots * 2 - 1
            px, py = (x + t * a, y) if dx > dy else (x, y + t * b)
            self.m.tapered("pot", (px, py), [(0.14, cap - 0.05), (0.11, top)])

    def gable(self, axis: str, at: float, face: float, out: int, back: float, plain: bool = False) -> None:  # noqa: E501  # fmt: skip
        """A gabled bay that stands a little out of a front block, with the roof behind it."""
        w, apex, slope = 3.95, 35.35, 1.33
        front, inner = face + 0.25 * out, face - 0.4 * out
        self.m.prism("wall", rect(w, FOOT, 30.0, at), axis, inner, front)
        for name, z0, z1, d in BANDS:
            self.m.prism(name, rect(w + d, z0, z1, at), axis, inner, front + d * out)
        half = (apex - 30.0) / slope
        self.m.prism("wall", [(at - half, 30.0), (at + half, 30.0), (at, apex)], axis, inner + 0.05 * out, front - 0.1 * out)  # noqa: E501  # fmt: skip
        for s in (1, -1):
            low = (at + s * 3.55, apex - 3.55 * slope)
            self.m.prism("trim", [(at, apex - 0.35), (low[0], low[1] - 0.35), (low[0], low[1] + 0.3), (at, apex + 0.3)], axis, inner, front)  # noqa: E501  # fmt: skip
            self.m.prism("roof", [(at, 34.3), (at + s * 3.4, 30.0), (at, 30.0)], axis, back, inner)
            for k in range(0 if plain else 5):  # leaves along the slope
                y, z = at + s * (0.5 + 0.62 * k), apex + 0.25 - slope * (0.5 + 0.62 * k)
                self.m.prism("trim", [(y - 0.08 * s, z), (y + 0.1 * s, z), (y + 0.12 * s, z + 0.3)], axis, front - 0.35 * out, front - 0.15 * out)  # noqa: E501  # fmt: skip
        self.k.plate("gilt", [(-0.85, 34.05), (0.85, 34.05), (0.0, 35.0)], axis, at, front - 0.1 * out, out, 0.03)  # noqa: E501  # fmt: skip
        self.k.plate("trim", rect(1.05, 33.88, 34.03), axis, at, front - 0.1 * out, out, 0.1)
        self.rose(axis, at, front - 0.1 * out, out, plain)
        if not plain:
            self.k.plate("gilt", rect(3.4, 27.35, 29.3), axis, at, front, out, 0.03)
        for s in (1, -1):
            x, y = (front - 0.15 * out, at + 3.83 * s) if axis == "x" else (at + 3.83 * s, front - 0.15 * out)  # noqa: E501  # fmt: skip
            self.pinnacle(x, y)
            x, y = (front + 0.12 * out, y) if axis == "x" else (x, front + 0.12 * out)
            if not plain:
                self.column(x, y)
        x, y = (front - 0.25 * out, at) if axis == "x" else (at, front - 0.25 * out)
        self.finial(x, y, apex + 0.1, 36.85)


def _north_block(s: _Library) -> None:
    x0, x1, y0, y1 = -4.0, FRONT_N, 0.85, 16.45
    s.box("wall", x0, x1, y0, y1, FOOT, 30.0)
    s.bands(x0, x1, y0, y1)
    s.slab("roof", [(-2.7, 2.4), (31.0, 2.4), (31.0, 15.2), (-2.7, 15.2)], 30.0,
           [(0.93, 6.0), (27.35, 6.0), (27.35, 11.9), (0.93, 11.9)], 34.68)  # fmt: skip
    s.box("roof", 1.4, 26.9, 7.2, 10.6, 34.6, 34.83)
    for a, b in (((0.95, 6.02), (27.33, 6.02)), ((0.95, 11.88), (27.33, 11.88)), ((27.33, 6.02), (27.33, 11.88)), ((0.95, 6.02), (0.95, 11.88))):  # noqa: E501  # fmt: skip
        s.cresting(a, b, 34.65)
    s.gable("x", GABLE_N, x1, 1, 27.0)
    s.gable("x", 8.87, x0, -1, 1.0, plain=True)
    for x in (13.78, 21.18):
        s.gable("y", x, y1, 1, 11.5, plain=True)
    for y in (y0 + 0.25, y1 - 0.25):
        s.pinnacle(x1 - 0.2, y)
        s.column(x1 + 0.12, y)
    s.pinnacle(x0 + 0.2, y1 - 0.25)
    s.parapet("y", x1 - 0.2, 1.6, 4.45)
    s.parapet("y", x1 - 0.2, 12.85, 15.75)
    s.parapet("x", y0 + 0.2, x0 + 0.2, x1 - 0.7)
    for lo, hi in ((x0 + 0.6, 9.5), (25.4, x1 - 0.7)):
        s.parapet("x", y1 - 0.2, lo, hi, pitch=1.2)
    s.parapet("y", x0 + 0.2, 1.2, 4.6, solid=True, pitch=1.2)
    s.parapet("y", x0 + 0.2, 13.1, 15.8, solid=True, pitch=1.2)
    for off in (-5.75, 5.6):
        s.lancet("x", GABLE_N + off, x1, 1)
        s.square("x", GABLE_N + off, x1, 1)
    for off in (-2.2, 0.0, 2.2):
        s.lancet("x", GABLE_N + 0.1 + off, x1 + 0.25, 1)
        s.square("x", GABLE_N + off, x1 + 0.25, 1)
        for x in (13.78, 21.18):
            s.lancet("y", x + off, y1 + 0.25, 1, plain=True)
            s.square("y", x + off, y1 + 0.25, 1, plain=True)
    for x in (22.25, 24.2, 27.55, 30.5):
        s.lancet("y", x, y0, -1)
    s.square("y", 30.55, y0, -1)
    for x in (-1.3, 2.5, 6.3, 28.4):
        s.lancet("y", x, y1, 1, plain=True)
        s.square("y", x, y1, 1, plain=True)
    s.chimney(28.4, 2.2, 1.0, 0.62, 30.0, 35.5)
    s.chimney(14.75, 2.0, 0.95, 0.6, 30.0, 35.43)
    s.chimney(24.85, 13.6, 0.65, 0.85, 31.0, 35.4)
    s.chimney(10.4, 10.55, 0.55, 1.1, 34.5, 36.95)
    s.box("trim", 2.1, 4.1, 2.4, 5.0, 30.0, 32.85)


def _south_block(s: _Library) -> None:
    x1, y0 = FRONT_S, -17.25
    s.box("wall", -0.1, x1, y0, -8.7, FOOT, 30.0)
    s.box("wall", -4.3, x1, -8.9, 1.2, FOOT, 30.0)
    s.bands(-0.1, x1, y0, -8.0)
    s.box("gilt", x1 - 1.0, x1 + 0.18, -8.0, 0.9, 29.3, 29.8)
    s.box("trim", x1 - 1.0, x1 + 0.4, -8.0, 0.9, 29.8, 30.05)
    # Two ridges with a wide valley between them, and a plain wall at the back
    south = [(-16.1, 30.4, 20.0), (-11.43, 34.6, 15.98), (-7.6, 33.45, 17.08), (-7.6, 30.0, 20.4), (-16.1, 30.0, 20.4)]  # noqa: E501  # fmt: skip
    north = [(-7.6, 30.0, 20.4), (-7.6, 33.45, 17.08), (-3.63, 34.6, 15.98), (1.1, 30.4, 20.0), (1.1, 30.0, 20.4)]  # noqa: E501  # fmt: skip
    for part, back in ((south, -0.1), (north, -4.0)):
        s.cut("roof", [(back, y, z) for y, z, _ in part], [(x, y, z) for y, z, x in part])
    s.m.prism("roof", [(-8.8, 29.9), (-8.8, 33.4), (-7.55, 33.4), (-7.55, 29.9)], "x", -4.0, 0.0)
    s.m.prism("wall", [(y0 + 0.1, 29.9), (y0 + 0.1, 30.95), (-16.3, 31.2), (-13.75, 33.5), (-8.5, 33.5), (-8.5, 29.9)], "x", -0.35, 0.5)  # noqa: E501  # fmt: skip
    s.m.prism("wall", [(-9.05, 29.4), (-9.05, 33.5), (-0.65, 33.5), (1.6, 31.1), (1.6, 29.4)], "x", -4.5, -3.7)  # noqa: E501  # fmt: skip
    s.box("wall", -4.4, 0.2, -9.05, -8.4, 29.4, 33.5)
    for a, b in (((0.5, -11.43), (15.95, -11.43)), ((15.95, -11.43), (15.95, -3.63)), ((-3.6, -3.63), (15.95, -3.63))):  # noqa: E501  # fmt: skip
        s.cresting(a, b, 34.5)
    s.slab("roof", [(6.6, -2.2), (14.0, -2.2), (14.0, 5.2), (6.6, 5.2)], 30.6,
           [(7.8, -1.3), (12.9, -1.3), (12.9, 4.7), (7.8, 4.7)], 32.42)  # fmt: skip
    s.box("roof", 5.1, 8.35, -10.75, -7.6, 33.4, 35.35)
    s.gable("x", GABLE_S, x1, 1, 16.5)
    s.pinnacle(x1 - 0.2, y0 + 0.3)
    s.column(x1 + 0.12, y0 + 0.3)
    s.parapet("y", x1 - 0.2, -16.5, -12.35, solid=True)
    s.parapet("y", x1 - 0.2, -3.95, 0.7, solid=True)
    s.parapet("x", y0 + 0.2, 0.3, x1 - 0.7, solid=True)
    for off in (-6.35, -2.2, 0.0, 2.2, 6.2):
        s.lancet("x", GABLE_S + off, x1 + (0.25 if abs(off) < 3 else 0.0), 1, sill=25.3)
    for x in (2.1, 6.05, 15.15):
        s.lancet("y", x, y0, -1)
    # The stair window, wider and lower than the others
    s.k.plate("trim", pointed(1.95, 2.2, 26.3, 26.15), "y", 10.3, y0, -1, 0.12)
    s.k.plate("shade", pointed(1.4, 1.6, 26.3, 24.1), "y", 10.3, y0, -1, 0.21)
    s.k.plate("glass", pointed(1.0, 1.2, 26.3, 24.2), "y", 10.3, y0, -1, 0.24)
    for x in (2.9, 11.0):
        s.k.plate("trim", pointed(1.6, 1.4, 21.6, 19.5), "y", x, y0, -1, 0.12)
        s.k.plate("glass", pointed(0.95, 0.85, 21.6, 19.6), "y", x, y0, -1, 0.17)
    for x in (7.1, 16.2):
        s.k.plate("trim", rect(1.1, 21.9, 22.6), "y", x, y0, -1, 0.12)
        s.k.plate("shade", rect(0.78, 19.6, 22.3), "y", x, y0, -1, 0.14)
        s.k.plate("glass", rect(0.47, 19.7, 21.95), "y", x, y0, -1, 0.17)
    s.chimney(17.35, -11.5, 0.85, 0.6, 31.0, 35.45)


def _arcade(s: _Library, axis: str, face: float, out: int, lo: float, hi: float, arches: list[tuple[float, float, float, float]], foot: float) -> None:  # noqa: E501  # fmt: skip
    """A wall with pointed openings: (middle, half width, spring, rise) from ``lo`` to
    ``hi``."""
    back, top = face - 0.55 * out, 23.75
    edges = [lo]
    for c, half, *_ in arches:
        edges += [c - half, c + half]
    edges.append(hi)
    for a, b in itertools.batched(edges, 2):
        s.m.prism("wall", [(a, foot), (b, foot), (b, top), (a, top)], axis, back, face)
        s.m.prism("gilt", [(a - 0.05, 21.42), (b + 0.05, 21.42), (b + 0.05, 21.66), (a - 0.05, 21.66)], axis, back, face + 0.1 * out)  # noqa: E501  # fmt: skip
        if b - a < 1.6:  # a free pier has a slim column on each side
            for y in (a + 0.12, b - 0.12):
                s.m.prism("trim", rect(0.1, foot, 21.45, y), axis, face - 0.1 * out, face + 0.06 * out)  # noqa: E501  # fmt: skip
    for c, half, spring, rise in arches:
        if half < 1.5:
            s.m.prism("wall", rect(half, FOOT, 19.7, c), axis, back, face - 0.05 * out)
            s.m.prism("trim", rect(half, 19.62, 19.8, c), axis, back, face + 0.05 * out)
        wide = half + (0.5 if half < 1.5 else 0.65)
        ys = [half * math.sin(math.pi / 2 * k / 3) for k in range(4)]
        for y0, y1 in itertools.pairwise(ys):
            z0, z1 = arch(half, rise, spring, y0), arch(half, rise, spring, y1)
            for d in (1, -1):
                part = [(c + d * y0, z0), (c + d * y1, z1), (c + d * y1, max(top, z0))]
                if top > z0:  # at the crown of the great arch the two meet
                    part.append((c + d * y0, top))
                s.m.prism("wall", part, axis, back, face)
        ring = [math.pi / 2 * k / 4 for k in range(5)]
        for q0, q1 in itertools.pairwise(ring):
            a0, a1, b0, b1 = half * math.sin(q0), half * math.sin(q1), wide * math.sin(q0), wide * math.sin(q1)  # noqa: E501  # fmt: skip
            for d in (1, -1):
                s.m.prism("trim", [(c + d * a0, arch(half, rise, spring, a0)), (c + d * a1, arch(half, rise, spring, a1)), (c + d * b1, arch(wide, rise + wide - half, spring, b1)), (c + d * b0, arch(wide, rise + wide - half, spring, b0))], axis, face - 0.1 * out, face + 0.1 * out)  # noqa: E501  # fmt: skip


def _porch(s: _Library) -> None:
    y0, y1, back = -17.6, 1.0, FRONT_S
    s.box("wall", back - 0.5, PORCH, y0, y1, FOOT, FLOOR)
    s.box("shade", back - 0.5, PORCH + 0.15, y0 - 0.15, y1, FOOT, 18.0)
    small = [(MID + d, 0.82, 21.7, 1.1) for d in (-7.4, -4.65, 4.65, 7.4)]
    front = [*small[:2], (MID, 1.7, 21.65, 2.35), *small[2:]]
    _arcade(s, "x", PORCH, 1, y0, y1, front, FLOOR - 0.1)
    _arcade(s, "y", y0, -1, back, PORCH - 0.5, [(22.3, 0.85, 21.7, 1.1), (25.05, 0.85, 21.7, 1.1)], FLOOR - 0.1)  # noqa: E501  # fmt: skip
    s.box("dark", back + 0.0, PORCH - 0.5, y0 + 0.5, y1, 23.7, 24.0)  # the ceiling
    s.box("roof", back, PORCH - 0.2, y0 + 0.2, y1, 24.0, 24.75)
    s.box("dark", back, back + 0.31, y0 + 0.5, y1, FLOOR, 23.75)
    for y in (-15.2, -12.4, -3.4, -0.7):
        s.k.plate("glass", pointed(0.5, 0.5, 21.6, 19.3, 2), "x", y, back + 0.31, 1, 0.05)
    s.k.plate("glass", pointed(0.95, 0.9, 21.6, FLOOR, 3), "x", MID, back + 0.31, 1, 0.05)
    # The parapet, with a row of round panels
    for a, b in ((y0, MID - 2.4), (MID + 2.4, y1)):
        s.box("gilt", PORCH - 0.6, PORCH + 0.12, a - (0.12 if a == y0 else 0.0), b, 23.72, 24.0)
        s.box("trim", PORCH - 0.6, PORCH + 0.25, a - (0.25 if a == y0 else 0.0), b, 24.0, 24.18)
        s.box("trim", PORCH - 0.45, PORCH, a, b, 24.18, 24.85)
        s.box("trim", PORCH - 0.55, PORCH + 0.15, a - (0.15 if a == y0 else 0.0), b, 24.82, 25.02)
        n = round((b - a - 1.0) / 0.52)
        for k in range(n):
            y = a + 0.7 + 0.52 * k if a == y0 else b - 0.4 - 0.52 * k
            s.k.plate("shade", [(0.19 * math.cos(math.radians(60 * i)), 24.5 + 0.19 * math.sin(math.radians(60 * i))) for i in range(6)], "x", y, PORCH, 1, 0.03)  # noqa: E501  # fmt: skip
    s.box("trim", back + 0.2, PORCH, y0, y0 + 0.45, 24.0, 24.85)
    s.box("trim", back + 0.2, PORCH + 0.15, y0 - 0.15, y0 + 0.55, 24.82, 25.02)
    s.box("trim", back + 0.2, PORCH + 0.25, y0 - 0.25, y0 + 0.5, 24.0, 24.18)
    s.box("gilt", back + 0.2, PORCH + 0.12, y0 - 0.12, y0 + 0.5, 23.72, 24.0)
    for k in range(10):
        s.k.plate("shade", [(0.19 * math.cos(math.radians(60 * i)), 24.5 + 0.19 * math.sin(math.radians(60 * i))) for i in range(6)], "y", 21.7 + 0.54 * k, y0, -1, 0.03)  # noqa: E501  # fmt: skip
    # The gable over the great arch
    apex, half, foot = 26.95, 2.45, 24.1
    slope = (apex - foot) / half
    ys = [1.7 * math.sin(math.pi / 2 * k / 4) for k in range(5)] + [half]
    for a, b in itertools.pairwise(ys):
        za = arch(1.7, 2.35, 21.65, a) if a < 1.7 else 23.7
        zb = arch(1.7, 2.35, 21.65, b) if b < 1.7 else 23.7
        low = [max(za, 23.7), max(zb, 23.7)]
        for d in (1, -1):
            s.m.prism("wall", [(MID + d * a, low[0]), (MID + d * b, low[1]), (MID + d * b, apex - slope * b), (MID + d * a, apex - slope * a)], "x", PORCH - 0.5, PORCH)  # noqa: E501  # fmt: skip
    for d in (1, -1):
        for name, z0, z1, deep in (("gilt", -0.32, 0.02, 0.12), ("trim", 0.0, 0.3, 0.25)):
            s.m.prism(name, [(MID, apex + z0), (MID + d * half, foot + z0), (MID + d * half, foot + z1), (MID, apex + z1)], "x", PORCH - 0.55, PORCH + deep)  # noqa: E501  # fmt: skip
        y = MID + 2.8 * d
        s.m.tapered("trim", (PORCH + 0.1, y), [(0.6, FOOT), (0.6, 19.3), (0.42, 19.5), (0.42, 21.8),
                                               (0.36, 21.9), (0.36, 23.7)])  # fmt: skip
        s.box("gilt", PORCH - 0.35, PORCH + 0.62, y - 0.47, y + 0.47, 21.42, 21.66)
        s.box("gilt", PORCH - 0.35, PORCH + 0.58, y - 0.46, y + 0.46, 23.72, 24.0)
        s.m.tapered("trim", (PORCH + 0.1, y), [(0.5, 24.0), (0.5, 24.15), (0.42, 24.2), (0.42, 25.5), (0.62, 25.62), (0.58, 25.75), (0.12, 27.05), (0.1, 27.65)], 8)  # noqa: E501  # fmt: skip
        s.box("trim", PORCH - 0.14, PORCH + 0.34, y - 0.24, y + 0.24, 27.25, 27.4)
    for c, z in ((0.0, 25.7), (0.0, 25.3), (-0.2, 25.5), (0.2, 25.5)):
        s.k.plate("gilt", [(c + 0.19 * math.cos(math.radians(60 * i)), z + 0.19 * math.sin(math.radians(60 * i))) for i in range(6)], "x", MID, PORCH, 1, 0.05)  # noqa: E501  # fmt: skip
    s.m.tapered("trim", (PORCH, MID), [(0.24, 26.9), (0.2, 27.9), (0.32, 28.0), (0.32, 28.1)])
    s.m.tapered("trim", (PORCH, MID), [(0.2, 28.1), (0.22, 28.3), (0.14, 28.6), (0.17, 28.75), (0.06, 28.9)], 6)  # noqa: E501  # fmt: skip
    # The platform in front, and the steps through it
    for a, b in ((-18.2, -10.2), (-5.9, -4.3)):
        s.box("step", PORCH, 30.3, a, b, FOOT, 17.85)
    n = 12
    for k in range(n):
        x = PORCH + 0.1 + 6.2 * k / n
        s.box("step", x - 0.02, x + 6.2 / n, -10.2, -5.9, FOOT, FLOOR - (FLOOR - 16.4) * (k + 0.5) / n)  # noqa: E501  # fmt: skip


def _rear(s: _Library) -> None:
    """The older-looking wings behind: a flat-topped roof round a light well."""
    s.box("wall", -29.65, -4.4, -8.95, 9.25, FOOT, 28.25)
    s.box("wall", -29.65, -13.6, 9.2, 14.3, FOOT, 28.25)
    s.box("wall", -20.8, -15.2, 14.2, 15.35, FOOT, 29.2)
    for z0, z1, d in ((FOOT, 18.7, 0.15), (23.8, 24.0, 0.12), (26.35, 26.5, 0.1), (28.3, 28.65, 0.3)):  # noqa: E501  # fmt: skip
        s.box("trim", -29.65 - d, -13.6 + d, -8.5, 14.3 + d, z0, z1)
        s.box("trim", -14.0, -4.6, -8.5, 9.25 + d, z0, z1)
    # Parapets
    for x0, x1, a, b in ((-29.75, -29.05, -8.9, 14.3), (-29.7, -4.4, -9.0, -8.3), (-29.7, -13.6, 13.75, 14.35), (-14.2, -13.55, 9.0, 14.3), (-14.2, -4.4, 8.75, 9.3), (-6.2, -4.3, -8.6, 9.0)):  # noqa: E501  # fmt: skip
        s.box("trim", x0, x1, a, b, 28.2, 29.52)
    z0, z1 = 29.2, 32.85
    s.box("roof", -29.1, -19.5, -8.4, 13.8, 28.2, z0)
    s.box("roof", -19.6, -14.1, 5.24, 13.8, 28.2, z0)
    s.box("roof", -19.6, -6.1, -8.4, -3.0, 28.2, z0)
    s.box("roof", -14.2, -6.1, 5.24, 8.8, 28.2, z0)
    s.slab("roof", [(-28.3, -7.84), (-19.5, -7.84), (-19.5, 5.24), (-28.3, 5.24)], z0,
           [(-25.12, -4.66), (-19.5, -4.66), (-19.5, 5.24), (-25.12, 5.24)], z1)  # fmt: skip
    s.slab("roof", [(-28.3, 5.24), (-14.85, 5.24), (-14.85, 12.95), (-28.3, 12.95)], z0,
           [(-25.12, 5.24), (-17.97, 5.24), (-17.97, 9.75), (-25.12, 9.75)], z1)  # fmt: skip
    s.slab("roof", [(-19.5, -7.84), (-6.7, -7.84), (-6.7, -3.0), (-19.5, -3.0)], z0,
           [(-19.5, -4.66), (-9.9, -4.66), (-9.9, -3.0), (-19.5, -3.0)], z1)  # fmt: skip
    s.slab("roof", [(-19.5, 5.2), (-6.7, 5.2), (-6.7, 8.4), (-19.5, 8.4)], z0,
           [(-19.5, 5.2), (-9.9, 5.2), (-9.9, 5.3), (-19.5, 5.3)], z1)  # fmt: skip
    # Gables to the north, west and south
    for axis, at, face, out, back in (("y", -17.95, 15.35, 1, 9.8), ("x", 5.35, -29.65, -1, -25.2), ("y", -11.3, -8.95, -1, -4.8)):  # noqa: E501  # fmt: skip
        s.m.prism("wall", [(at - 2.3, 28.2), (at + 2.3, 28.2), (at + 2.3, 29.2), (at, 32.0), (at - 2.3, 29.2)], axis, face - 0.5 * out, face)  # noqa: E501  # fmt: skip
        for d in (1, -1):
            s.m.prism("trim", [(at, 31.95), (at + 2.5 * d, 28.9), (at + 2.5 * d, 29.25), (at, 32.3)], axis, face - 0.6 * out, face + 0.1 * out)  # noqa: E501  # fmt: skip
            s.m.prism("roof", [(at, 31.8), (at + 2.3 * d, 29.0), (at, 29.0)], axis, back, face - 0.5 * out)  # noqa: E501  # fmt: skip
        x, y = (face - 0.2 * out, at) if axis == "x" else (at, face - 0.2 * out)
        s.finial(x, y, 32.2, 33.3)
    s.chimney(-25.1, 5.45, 0.9, 1.75, 31.0, 38.1, pots=2)
    s.chimney(-24.35, -8.35, 1.5, 0.75, 29.0, 39.2, pots=2)
    s.chimney(-25.45, 14.0, 1.05, 0.75, 29.0, 38.1, pots=2)
    # The wall is higher beside the two end chimneys, and round the light well
    s.m.prism("trim", [(-28.75, 28.2), (-20.0, 28.2), (-20.0, 30.65), (-21.6, 30.8), (-23.0, 32.3), (-25.7, 32.3), (-27.1, 30.9), (-28.75, 30.65)], "y", -9.35, -8.3)  # noqa: E501  # fmt: skip
    s.box("trim", -29.0, -14.2, 12.6, 14.75, 28.2, 30.5)
    s.box("roof", -19.5, -5.0, 4.4, 5.25, 28.2, 32.87)
    s.box("roof", -19.5, -5.0, -3.75, -3.0, 28.2, 32.87)
    # Windows of the old west wall, as they were in 1992
    for y in (11.34, 9.83, 6.17, 4.64, 0.94, -0.55, -3.25, -7.0):
        s.k.plate("glass", pointed(0.4, 0.5, 26.85, 25.05, 2), "x", y, -29.65, -1, 0.05)
        if y > -7:
            s.k.plate("glass", pointed(0.4, 0.5, 21.95, 19.6, 2), "x", y, -29.65, -1, 0.05)
    s.k.plate("glass", pointed(0.4, 0.45, 21.2, 20.3, 2), "x", -6.3, -29.65, -1, 0.05)
    s.k.plate("dark", rect(0.7, 17.3, 20.1), "x", -6.3, -29.65, -1, 0.05)
    # Windows: guesses
    for x, face in ((-27.4, 14.3), (-23.6, 14.3), (-19.3, 15.35), (-16.7, 15.35)):
        s.lancet("y", x, face, 1, plain=True)
        s.square("y", x, face, 1, plain=True)
    # The low wing on the south side, with a bay and gabled ends
    s.box("wall", -30.95, -0.1, -15.45, -8.9, FOOT, 25.8)
    s.box("wall", -29.0, -23.1, -16.4, -15.3, FOOT, 25.8)
    for z0, z1, d in ((FOOT, 18.6, 0.2), (21.6, 21.8, 0.12), (23.75, 23.95, 0.15)):
        s.box("trim", -30.95 - d, -0.1, -15.45 - d, -9.0, z0, z1)
        s.box("trim", -29.0 - d, -23.1 + d, -16.4 - d, -15.0, z0, z1)
    s.box("trim", -31.0, -0.1, -15.7, -14.75, 25.7, 26.1)
    s.box("trim", -29.1, -23.0, -16.7, -15.4, 25.7, 26.05)
    s.m.prism("roof", [(-14.8, 25.8), (-9.0, 25.8), (-9.0, 25.9), (-12.0, 28.72), (-14.8, 25.9)], "x", -30.4, -3.0)  # noqa: E501  # fmt: skip
    s.slab("roof", [(-3.0, -14.8), (-0.3, -14.8), (-0.3, -9.0), (-3.0, -9.0)], 25.85,
           [(-3.0, -12.05), (-2.95, -12.05), (-2.95, -11.95), (-3.0, -11.95)], 28.7)  # fmt: skip
    for d in (1, -1):
        s.m.prism("trim", [(-12.0, 28.8), (-12.0 + 3.3 * d, 25.7), (-12.0 + 3.3 * d, 26.1), (-12.0, 29.1)], "x", -31.15, -30.4)  # noqa: E501  # fmt: skip
    s.m.prism("wall", [(-15.2, 25.5), (-8.9, 25.5), (-12.0, 28.85)], "x", -31.0, -30.45)
    s.finial(-30.75, -12.0, 29.0, 30.2)
    for x in (-20.5, -15.8, -11.1, -6.4):
        s.k.plate("trim", rect(1.0, 19.6, 23.0), "y", x, -15.45, -1, 0.1)
        s.k.plate("glass", rect(0.6, 19.9, 22.7), "y", x, -15.45, -1, 0.14)
    for x in (-27.6, -26.05, -24.5):
        s.k.plate("trim", rect(0.62, 19.6, 23.0), "y", x, -16.4, -1, 0.1)
        s.k.plate("glass", rect(0.42, 19.9, 22.7), "y", x, -16.4, -1, 0.14)
    # The small wing on the north side, between the two larger parts
    s.box("wall", -11.75, -5.3, 9.0, 15.35, FOOT, 23.9)
    s.m.prism("roof", [(-11.6, 23.8), (-11.35, 24.0), (-8.4, 27.6), (-5.55, 24.0), (-5.4, 23.8)], "y", 9.0, 15.1)  # noqa: E501  # fmt: skip


def build() -> Model:
    """The building on the map grid, with the anchor at the origin."""
    s = _Library(Model("parliamentary_library_wellington"))
    _north_block(s)
    _south_block(s)
    _porch(s)
    _rear(s)
    return s.m.placed(TURN_DEG, (0.0, 0.0), DATUM)
