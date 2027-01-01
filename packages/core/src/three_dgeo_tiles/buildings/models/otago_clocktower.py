# SPDX-License-Identifier: AGPL-3.0-or-later
"""The clock tower building of the University of Otago, Dunedin (Maxwell Bury, 1879; Edmund
Anscombe, to 1922). The record beside this file (``otago_clocktower.json``) gives the sources,
the rights and the position.

Built in the building's own axes: x runs along the main front, to the right as seen from the
lawn to its west, and y runs back from the front.

**Measured** in open LiDAR (2021): the lines of the walls, every roof, the tower's plan and the
heights of its ledges, parapet, roof and pinnacles.

**Measured in photographs**: every window of the main front, from a flattened photograph of the
whole of it; their heights and the detail of the tower, from a photograph whose camera was
worked out from the LiDAR.

**Simplified or left out:** carving, joints in the stone, drain pipes, the ironwork on the
tower's roof. **Not seen in any open photograph:** the back and the two ends, which have plain
walls here.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.church import arch, pointed
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: The ground at the entrance, which is height 0 in the finished model.
DATUM = 12.1
FOOT = 9.5
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN, ANCHOR = -109.6, (49.437, 8.8463)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#57504c", 0.9),
    "trim": ("#d6cab0", 0.85),
    "slate": ("#7f878d", 0.7),
    "pale": ("#a4aea4", 0.7),
    "lead": ("#b4bab9", 0.6),
    "copper": ("#84b79c", 0.6),
    "red": ("#7a2c2a", 0.7),
    "brown": ("#6d5247", 0.9),
    "timber": ("#565a45", 0.7),
    "dial": ("#f1efe6", 0.6),
    "glass": ("#2b3032", 0.25),
}

#: The lines of the front, from the north: the north block, the first range, the range south of
#: the entrance, the range of 1914 to 1922, and the south block.
NORTH, RANGE, LATER, SOUTH = 0.4, 2.0, -0.6, -3.2
#: The ledges under the ground floor's windows and under the first floor's.
SILL, FLOOR = 14.0, 18.5
#: The tower: its middle, and half its width.
TOWER, HALF = (27.84, 0.21), 2.2
#: The middle and the number of lights of each window, ground floor and first floor alike.
FIRST = [(10.9, 3), (13.3, 2), (15.95, 2), (18.9, 2), (21.7, 3), (24.1, 2)]
MIDDLE = [(39.45, 2), (42.25, 3), (45.4, 2), (48.4, 2), (51.3, 3), (53.95, 2)]
LAST = [(56.5, 2), (59.6, 3), (62.85, 3), (66.2, 2), (69.35, 2), (72.5, 3), (75.75, 3), (78.75, 2)]
BLOCK = [(81.2, 2), (84.9, 3), (87.6, 2), (90.25, 3), (94.0, 2)]


def _dot(radius: float, z: float, sides: int = 6) -> Section:
    """A small round opening."""
    ring = [2 * math.pi * (k + 0.5) / sides for k in range(sides)]
    return [(radius * math.cos(a), z + radius * math.sin(a)) for a in ring]


class _Hall(Front):
    """Adds the parts of this building. Every ``face`` is a y; the lawn is at -y."""

    frame = "trim"

    def face(self, material: str, section: Section, at: float, y: float, out: float) -> None:
        self.plate(material, section, "y", at, y, -1, out)

    def lathe(self, material: str, outline: Section, sides: int, at: tuple[float, float]) -> None:
        part = Model("lathe")
        part.turned(material, outline, sides)
        self.put_model(part, 0.0, at)

    def string(self, x0: float, x1: float, y: float, z: float, out: float = 0.14, high: float = 0.2) -> None:  # noqa: E501  # fmt: skip
        """A ledge along a wall."""
        self.box("trim", x0, x1, y - out, y + 0.1, z - high / 2, z + high / 2)

    def lights(self, at: float, n: int, y: float, z0: float, z1: float, out: float, half: float = 0.27, tops: bool = True) -> None:  # noqa: E501  # fmt: skip
        """The panes of a window, side by side."""
        for k in range(n):
            x = at + (k - (n - 1) / 2) * 0.72
            shape = (pointed(half, 1.2 * half, z1 - 1.2 * half, z0, 1) if tops else
                     rect(half, z0, z1))  # fmt: skip
            self.face("glass", shape, x, y, out)

    def upper(self, at: float, n: int, y: float) -> None:
        """A first-floor window of the ranges, under a straight lintel."""
        half = 0.36 * n + 0.2
        self.face("trim", rect(half, FLOOR, 21.4), at, y, 0.05)
        for side in (-1, 1):
            self.face("trim", rect(0.12, 19.6, 20.3), at + side * (half + 0.11), y, 0.04)
        self.lights(at, n, y, 19.0, 21.05, 0.08, tops=False)

    def lower(self, at: float, n: int, y: float, lift: float = 0.0, top: float = 17.9) -> None:
        """A window with pointed lights under one pointed hood."""
        half, rise = 0.36 * n + 0.42, 0.95 + 0.17 * n
        base = SILL + lift
        self.face("trim", pointed(half, rise, top - rise, base, 2), at, y, 0.1)
        self.lights(at, n, y, base + 0.2, top - 1.0, 0.14)
        self.face("glass", _dot(0.17, top - 0.66, 4), at, y, 0.13)

    def basement(self, at: float, y: float, half: float = 0.8) -> None:
        self.face("glass", rect(half, 11.6, 13.1), at, y, 0.05)

    def pier(self, at: float, y: float, steps: list[tuple[float, float]], half: float = 0.46) -> None:  # noqa: E501  # fmt: skip
        """A buttress of pale stone with dark blocks up its middle. ``steps`` are (how far it
        stands out, the height where it slopes back), from the bottom."""
        low = FOOT
        for k, (out, top) in enumerate(steps):
            back = steps[k + 1][0] if k + 1 < len(steps) else 0.0
            slope = top + 1.3 * (out - back)
            self.m.prism(
                "trim",
                [
                    (y + 0.1, FOOT),
                    (y - out, FOOT),
                    (y - out, top),
                    (y - back, slope),
                    (y + 0.1, slope),
                ],
                "x",
                at - half,
                at + half,
            )
            z = max(low, 13.4) + 0.35
            while z + 0.7 < top:
                self.face("wall", rect(half * 0.55, z, z + 0.75), at, y - out, 0.03)
                z += 1.2
            low = slope

    def eaves(self, x0: float, x1: float, y: float, z: float) -> None:
        """The gutter and the row of stone brackets under it."""
        self.box("timber", x0, x1, y - 0.42, y + 0.1, z - 0.22, z)
        n = round((x1 - x0) / 1.6)
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.m.prism("trim", [(y + 0.05, z - 0.62), (y + 0.05, z - 0.2), (y - 0.32, z - 0.2)],
                         "x", x - 0.11, x + 0.11)  # fmt: skip

    def slates(self, x0: float, x1: float, y0: float, z0: float, y1: float, z1: float) -> None:
        """The three paler bands on the front of a long roof."""
        for a, b in ((0.12, 0.25), (0.43, 0.58), (0.74, 0.89)):
            p = [(y0 + t * (y1 - y0), z0 + t * (z1 - z0)) for t in (a, b)]
            self.m.prism(
                "pale",
                [
                    (p[0][0], p[0][1] + 0.03),
                    (p[1][0], p[1][1] + 0.03),
                    (p[1][0], p[1][1] - 0.2),
                    (p[0][0], p[0][1] - 0.2),
                ],
                "x",
                x0,
                x1,
            )

    def skylight(self, at: float, y: float, z: float) -> None:
        """A small dormer that lies almost flat on the slope."""
        self.m.prism("slate", [(y, z), (y, z + 0.55), (y + 1.25, z + 1.8), (y + 1.25, z + 1.4)],
                     "x", at - 0.5, at + 0.5)  # fmt: skip
        self.face("glass", rect(0.38, z + 0.1, z + 0.45), at, y, 0.04)

    def coping(self, at: float, half: float, eave: float, ridge: float, y0: float, y1: float, ends: tuple[int, ...] = (-1, 1)) -> None:  # noqa: E501  # fmt: skip
        """The raised stone edge of a gable that faces the lawn."""
        for s in ends:
            self.m.prism(
                "trim",
                [
                    (at, ridge - 0.15),
                    (at + s * half, eave - 0.15),
                    (at + s * half, eave + 0.45),
                    (at, ridge + 0.6),
                ],
                "y",
                y0,
                y1,
            )

    def quoins(self, x: float, side: int, y: float, z0: float, z1: float) -> None:
        """The pale corner of a wall, with every other block longer."""
        self.face("trim", rect(0.16, z0, z1), x + side * 0.16, y, 0.05)
        n = max(1, round((z1 - z0) / 1.4))
        for k in range(n):
            z = z0 + (k + 0.25) * (z1 - z0) / n
            self.face("trim", rect(0.12, z, z + 0.57), x + side * 0.42, y, 0.05)


def _north_block(w: _Hall) -> None:
    y, mid = NORTH, 4.87
    gable = [(0.0, FOOT), (9.6, FOOT), (9.6, 22.5), (mid, 28.3), (0.0, 22.5)]
    w.m.prism("wall", gable, "y", y, 17.9)
    for s in (0.0, 9.6):
        out = -0.3 if s == 0.0 else 9.9
        w.m.prism("slate", [(mid, 28.25), (out, 22.2), (out, 22.55), (mid, 28.65)], "y", 1.0, 18.0)
    w.coping(mid, 4.9, 23.2, 28.65, y - 0.08, y + 0.6)
    w.coping(mid, 4.9, 22.9, 28.5, 17.6, 18.0)
    for x in (0.0, 9.55):  # the shoulders of the gable
        w.box("trim", x - 0.45, x + 0.45, y - 0.12, y + 1.4, 22.2, 23.9)
        w.m.prism("trim", [(x - 0.45, 23.85), (x + 0.45, 23.85), (x, 24.5)], "y", y - 0.12, y + 1.4)
        w.quoins(x, 1 if x < 1 else -1, y, 13.2, 22.3)
    for z, half in ((22.4, 4.8), (24.7, 3.7), (26.4, 2.2), (27.8, 1.0)):
        w.string(mid - half, mid + half, y, z, 0.05, 0.24)
    w.face("trim", rect(0.75, 24.7, 26.4), mid, y, 0.05)
    for x in (-0.3, 0.3):
        w.face("glass", rect(0.16, 25.0, 26.15), mid + x, y, 0.08)
    for side in (-1, 1):
        w.string(mid + side * 2.2, mid + side * 4.85, y, FLOOR)
        w.string(mid + side * 3.0, mid + side * 4.85, y, SILL)
        x = mid + side * 3.15  # a carved shield in a niche
        w.face("trim", pointed(0.62, 0.55, 20.75, 19.9, 2), x, y, 0.1)
        w.face("brown", pointed(0.36, 0.38, 20.65, 20.05, 2), x, y, 0.12)
        x = mid + side * 2.2
        w.face("trim", _dot(0.36, 15.85), x, y, 0.05)
        w.face("trim", pointed(0.88, 1.0, 14.0, 12.6, 3), x, y, 0.1)
        w.face("glass", pointed(0.5, 0.65, 13.8, 12.8, 3), x, y, 0.14)
    w.pier(mid, y, [(1.2, 14.1), (0.7, 15.4)], 0.4)
    # the oriel: a corbel, a stone foot, timber windows and a lead roof
    plan = [(mid - 1.85, y), (mid - 1.05, y - 1.25), (mid + 1.05, y - 1.25), (mid + 1.85, y)]

    def grown(by: float) -> Section:
        ring = [(mid + (px - mid) * (1 + by), y - (y - py) * (1 + by)) for px, py in plan]
        return [*ring, (ring[3][0], y + 0.1), (ring[0][0], y + 0.1)]

    w.m.prism("trim", [(y + 0.1, 16.2), (y - 0.35, 16.4), (y - 0.9, 17.2), (y + 0.1, 17.2)], "x",
              mid - 0.8, mid + 0.8)  # fmt: skip
    for by, z0, z1 in ((-0.12, 17.15, 17.5), (0.0, 17.5, 18.35), (0.08, 18.35, 18.55)):
        w.upright("trim", grown(by), z0, z1)
    w.upright("timber", grown(-0.03), 18.5, 22.75)
    w.upright("lead", grown(0.1), 22.75, 22.95)
    foot = grown(0.06)[:4]
    top = [(mid - 1.0, y + 0.1), (mid - 0.6, y - 0.55), (mid + 0.6, y - 0.55), (mid + 1.0, y + 0.1)]
    roof: dict[str, Point] = {f"a{k}": (*p, 22.95) for k, p in enumerate(foot)}
    roof |= {f"b{k}": (*p, 23.85) for k, p in enumerate(top)}
    w.mesh("lead", (roof, "a0 a1 b1,a0 b1 b0,a1 a2 b2,a1 b2 b1,a2 a3 b3,a2 b3 b2,b0 b1 b2,b0 b2 b3"), 22.9)  # noqa: E501  # fmt: skip
    for k in range(3):
        x = mid - 0.66 + 0.66 * k
        w.face("glass", rect(0.24, 18.8, 20.75), x, y - 1.21, 0.03)
        w.face("glass", rect(0.24, 21.0, 22.4), x, y - 1.21, 0.03)
    for side in (-1, 1):  # the slanting sides
        pane = _Hall("side")
        for z0, z1 in ((18.8, 20.75), (21.0, 22.4)):
            pane.on("glass", rect(0.42, z0, z1), 0.0, 0.03, 0.1)
        w.put(pane, side * 57.4, (mid + side * 1.405, y - 0.6))


def _ranges(w: _Hall) -> None:
    """The three long ranges between the end blocks: walls, windows and roofs."""
    for x0, x1, y, back in ((9.5, 30.5, RANGE, 15.0), (30.0, 55.4, RANGE, 16.4),
                            (55.2, 80.3, LATER, 16.4)):  # fmt: skip
        w.box("wall", x0, x1, y, back, FOOT, 20.8 if x0 < 10 else 21.75)
        w.box("wall", x0, x1, y, y + 2.0, 20.0, 22.0)
    for x0, x1, y, bays, piers in (
        (9.6, 25.6, RANGE, FIRST, (17.45,)),
        (38.3, 55.0, RANGE, MIDDLE, (46.85,)),
        (55.5, 80.0, LATER, LAST, (67.75,)),
    ):
        for at, n in bays:
            w.upper(at, n, y)
            w.lower(at, n, y)
            w.basement(at, y, 0.5 if at == 24.1 else 0.8)
        for z in (SILL, FLOOR):
            w.string(x0, x1, y, z)
        w.string(x0, x1, y, 13.2, 0.1, 0.16)
        w.eaves(x0, x1, y, 22.1)
        for at in piers:
            w.pier(at, y, [(0.95, 16.4), (0.55, 18.6), (0.2, 21.8)])
    w.quoins(55.2, 1, LATER, 13.2, 21.9)
    w.box("trim", 55.12, 55.5, LATER - 0.06, RANGE, 21.4, 22.2)
    for x in (12.1, 14.6, 20.3, 22.9, 40.85, 43.9, 49.85, 52.65, 58.05, 61.2, 64.5, 70.9, 74.1, 77.2):  # noqa: E501  # fmt: skip
        y = RANGE if x < 55 else LATER  # small round openings between the hoods
        w.face("trim", _dot(0.3, 18.05, 4), x, y, 0.04)
    w.m.prism(
        "slate", [(1.55, 21.9), (5.2, 26.7), (8.5, 22.5), (8.5, 21.0), (2.0, 21.0)], "x", 7.6, 32.4
    )
    w.m.prism("slate", [(8.4, 20.7), (8.4, 22.5), (12.0, 20.95), (12.0, 20.7)], "x", 9.7, 30.5)
    w.box("slate", 9.7, 30.5, 11.9, 15.1, 20.7, 20.93)
    # where the first range meets the next: a slope to the north, and a small roof before it
    w.m.prism("slate", [(29.5, 21.6), (29.5, 22.0), (32.4, 26.1), (32.6, 26.1), (32.6, 21.6)], "y",
              6.6, 16.4)  # fmt: skip
    w.m.prism("slate", [(10.7, 20.8), (10.7, 21.3), (12.6, 24.0), (14.4, 21.7), (14.4, 20.8)], "x",
              24.1, 30.6)  # fmt: skip
    w.box("slate", 26.2, 30.0, 14.2, 16.0, 20.8, 21.85)
    for x0, x1, y, crest in ((32.4, 55.3, RANGE, 5.2), (55.2, 81.0, LATER, 3.0)):
        eave = 22.0 if y == RANGE else 22.3
        front = y - 0.45
        w.m.prism("slate", [(front, eave - 0.05), (crest - 0.35, 26.2), (13.0, 26.05), (15.9, 21.9),
                            (15.9, 21.7), (front, 21.7)], "x", x0, x1)  # fmt: skip
        w.m.prism("slate", [(crest - 0.5, 26.0), (crest, 26.68), (crest + 0.6, 26.0)], "x", x0, x1)
        w.box("slate", x0, x1, 15.0, 16.6, 21.6, 21.9)
        w.slates(max(x0, 38.4), x1 if x1 < 60 else 80.6, front, eave, crest, 26.68)
    w.slates(9.7, 25.7, 1.55, 21.95, 5.2, 26.7)
    for at in (15.5, 20.5, 44.2, 49.85, 61.1, 67.3, 73.55):
        w.skylight(at, 3.1 if at < 55 else 0.85, 23.95)
    for at in (40.5, 46.0, 51.1):  # three dormers at the back
        w.box("slate", at - 1.15, at + 1.15, 12.6, 14.95, 22.4, 25.42)
    w.box("slate", 51.6, 53.1, 6.3, 7.8, 25.9, 27.4)
    w.m.prism(
        "trim",
        [(-0.9, 22.0), (-0.9, 22.8), (3.1, 27.1), (6.3, 26.8), (6.3, 26.0)],
        "x",
        55.05,
        55.45,
    )
    w.m.prism("slate", [(65.0, 21.8), (67.2, 24.6), (69.4, 21.8)], "y", 12.8, 16.9)


def _entrance(w: _Hall) -> None:
    """The gabled porch beside the tower, open on two floors, and the low bay next to it."""
    mid, y = 32.6, 0.0
    w.box("wall", 29.9, 38.3, 1.6, 4.0, FOOT, 22.0)
    w.m.prism("wall", [(30.2, 21.0), (35.0, 21.0), (35.0, 25.1), (mid, 28.35), (30.2, 25.1)], "y",
              1.6, 5.2)  # fmt: skip
    # the front wall round two pointed openings
    x0, x1 = 30.0, 35.0
    for z0, spring, half, rise, top in ((13.2, 15.6, 1.4, 1.6, 18.1), (18.1, 21.2, 1.62, 2.5, 0.0)):
        w.box("wall", x0, mid - half, y, y + 0.7, z0 if top == 0.0 else FOOT, spring)
        w.box("wall", mid + half, x1, y, y + 0.7, z0 if top == 0.0 else FOOT, spring)
        cuts = [x0, *(mid + half * k / 4 for k in range(-4, 5)), x1]
        for a, b in pairwise(cuts):
            za, zb = (arch(half, rise, spring, min(half, abs(x - mid))) for x in (a, b))
            ta, tb = (top or 28.35 - 1.36 * abs(x - mid) for x in (a, b))
            w.m.prism("wall", [(a, za), (b, zb), (b, tb), (a, ta)], "y", y, y + 0.7)
        inner = pointed(half, rise, spring, z0, 5)[1:-1]
        outer = pointed(half + 0.42, rise + 0.55, spring, z0, 5)[1:-1]
        for k in range(len(inner) - 1):
            w.m.prism("trim", [(mid + u, z) for u, z in
                               (inner[k], outer[k], outer[k + 1], inner[k + 1])],
                      "y", y - 0.12, y + 0.75)  # fmt: skip
        for side in (-1, 1):
            w.box("trim", mid + side * half - 0.21 + side * 0.21, mid + side * half + 0.21
                  + side * 0.21, y - 0.12, y + 0.75, z0, spring)  # fmt: skip
    w.box("trim", 30.1, 35.0, -0.05, 1.7, 17.95, 18.2)
    w.box("trim", 30.9, 34.5, -1.0, 0.0, 17.95, 18.25)  # the balcony
    w.box("trim", 30.9, 34.5, -1.0, -0.8, 19.0, 19.15)
    for k in range(9):
        big = k % 4 == 0
        x, r = 31.02 + 0.42 * k, 0.12 if big else 0.05
        w.box("trim" if big else "timber", x - r, x + r, -0.98, -0.8, 18.2, 19.05)
    for x in (30.95, 34.45):
        w.box("trim", x - 0.05, x + 0.05, -0.9, 0.0, 19.0, 19.15)
        w.m.prism("trim", [(0.0, 16.3), (0.0, 18.0), (-0.95, 18.0)], "x", x - 0.12,
                  x + 0.12)  # fmt: skip
    for k in range(4):
        w.box("trim", 30.9, 34.3, -1.6 + 0.4 * k, 1.7, FOOT, 12.33 + 0.22 * k)
    w.face("trim", rect(1.25, 13.0, 16.2), mid, 1.6, 0.05)
    w.face("timber", pointed(0.75, 0.7, 15.0, 13.0, 3), mid, 1.6, 0.1)
    for x, n in ((31.45, 1), (mid, 2), (33.75, 1)):
        w.face("trim", rect(0.36 * n + 0.1, 18.7, 21.6), x, 1.6, 0.05)
        w.lights(x, n, 1.6, 18.9, 21.3, 0.1)
    # the gable, its bands and its niche
    w.coping(mid, 2.55, 25.1, 28.65, y - 0.1, y + 0.7)
    for z, half in ((25.15, 2.3), (26.25, 1.5), (27.35, 0.75)):
        w.string(mid - half, mid + half, y, z, 0.05, 0.22)
    w.face("trim", pointed(0.6, 0.6, 26.1, 25.3, 2), mid, y, 0.1)
    w.face("brown", pointed(0.35, 0.4, 26.0, 25.4, 2), mid, y, 0.13)
    for x in (30.25, 35.0):
        w.box("trim", x - 0.35, x + 0.35, y - 0.15, y + 1.2, 21.6 if x > 31 else 24.0, 24.7)
        w.m.prism("trim", [(x - 0.35, 24.65), (x + 0.35, 24.65), (x, 25.35)], "y", y - 0.15, y + 1.2)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        w.m.prism("slate", [(mid, 28.3), (mid + s * 2.7, 24.6), (mid + s * 2.7, 25.0),
                            (mid, 28.72)], "y", y + 0.6, 4.3)  # fmt: skip
    # where that roof comes down on the long one
    ridge: dict[str, Point] = {
        "a": (mid - 2.7, 4.2, 25.0), "b": (mid + 2.7, 4.2, 25.0), "r": (mid, 4.2, 28.72),
        "e": (mid, 6.2, 26.3), "c": (mid - 2.7, 5.6, 25.4), "d": (mid + 2.7, 5.6, 25.4),
    }  # fmt: skip
    w.mesh("slate", (ridge, "a r c,c r e,r b d,r d e"), 22.0)
    w.lathe("lead", [(0.28, 26.2), (0.05, 27.4), (0.03, 28.3)], 6, (mid, 6.0))
    # the low bay
    y = -0.1
    w.box("wall", 34.9, 38.25, y, 3.0, FOOT, 22.0)
    low = [(y - 0.35, 21.85), (1.2, 24.0), (2.9, 21.85)]
    w.m.prism("slate", low, "x", 34.9, 38.1)
    w.m.prism("wall", [(y, 21.9), (1.2, 23.75), (2.7, 21.9)], "x", 38.0, 38.26)
    for s, half in ((-1, 1.5), (1, 1.5)):
        w.m.prism("trim", [(1.2, 23.8), (1.2 + s * half, 21.95), (1.2 + s * half, 22.3),
                           (1.2, 24.4)], "x", 37.95, 38.45)  # fmt: skip
    w.upper(36.4, 2, y)
    w.lower(36.4, 2, y, 0.1)
    w.eaves(35.4, 37.7, y, 21.95)
    w.quoins(38.26, -1, y, 13.2, 21.7)
    for z in (SILL, FLOOR, 13.2):
        w.string(35.0, 38.3, y, z)
        w.box("trim", 38.2, 38.4, y - 0.14, 2.0, z - 0.1, z + 0.1)
    for sill, spring in ((14.4, 16.0), (18.8, 20.5)):  # the bay's end
        w.plate("trim", pointed(0.6, 0.9, spring, sill - 0.2, 3), "x", 1.05, 38.25, 1, 0.08)
        w.plate("glass", pointed(0.34, 0.55, spring, sill, 3), "x", 1.05, 38.25, 1, 0.12)


def _south_block(w: _Hall) -> None:
    y, a, b, low = SOUTH, 85.0, 90.2, 87.6
    left, right = 80.1, 95.4
    w.box("wall", left, right, y, 18.5, FOOT, 22.65)
    w.box("slate", 94.7, right + 0.1, y + 0.4, 18.6, 22.5, 22.85)
    w.m.prism("wall", [(left, 22.6), (left, 22.7), (a, 28.75), (low, 26.7), (low, 22.6)], "y", y, 1.0)  # noqa: E501  # fmt: skip
    w.m.prism("wall", [(low, 22.6), (low, 26.7), (b, 28.75), (94.8, 22.6)], "y", y, 1.0)
    slab = 0.4
    for p, q in (((left - 0.15, 22.75), (a, 29.1)), ((a, 29.1), (low, 27.0)),
                 ((low, 27.0), (b, 29.1)), ((b, 29.1), (94.95, 22.75))):  # fmt: skip
        w.m.prism("slate", [p, q, (q[0], q[1] - slab), (p[0], p[1] - slab)], "y", y + 0.4, 1.5)
    w.m.prism("slate", [(left, 22.6), (left, 25.9), (82.5, 29.0), (b, 29.1), (94.95, 22.75),
                        (94.95, 22.6)], "y", 2.6, 16.0)  # fmt: skip
    w.m.prism("slate", [(left, 22.6), (left, 22.95), (84.9, 29.0), (b, 29.1), (94.95, 22.75),
                        (94.95, 22.6)], "y", -1.2, 2.7)  # fmt: skip
    w.box("wall", 77.6, 80.5, 14.0, 18.5, FOOT, 22.4)
    w.m.prism(
        "slate",
        [(77.3, 22.0), (77.3, 22.2), (82.5, 29.05), (83.0, 29.05), (83.0, 22.0)],
        "y",
        12.9,
        18.6,
    )
    w.m.prism("slate", [(82.9, 22.0), (82.9, 29.05), (86.5, 26.2), (86.5, 22.0)], "y", 15.9, 18.6)
    w.m.prism("slate", [(86.5, 22.6), (86.5, 26.2), (90.0, 29.05), (94.95, 22.75), (94.95, 22.6)],
              "y", 15.9, 18.6)  # fmt: skip
    for mid, half, eave in ((a, 4.95, 22.95), (b, 5.25, 22.75)):
        w.coping(mid, half, eave, 29.0, y - 0.1, y + 0.5, (-1,) if mid == a else (1,))
        w.coping(mid, 2.6, 26.95, 29.0, y - 0.1, y + 0.5, (1,) if mid == a else (-1,))
    for x, side in ((left, 1), (right, -1)):
        w.box("trim", x - 0.4, x + 0.45, y - 0.12, y + 1.3, 21.8, 23.7)
        w.m.prism("trim", [(x - 0.4, 23.65), (x + 0.45, 23.65), (x, 24.3)], "y", y - 0.12, y + 1.3)
        w.quoins(x, side, y, 13.0, 21.9)
    for z, inset in ((22.5, 0.4), (24.2, 1.3)):
        w.string(left + inset, right - inset, y, z, 0.06, 0.24)
    for mid, sides in ((a, ((-1, 2.75), (1, 2.6))), (b, ((-1, 2.6), (1, 2.75)))):
        reach = [mid + s * d for s, d in sides]
        w.string(min(reach), max(reach), y, 25.75, 0.06, 0.24)
        w.string(mid - 1.5, mid + 1.5, y, 27.1, 0.06, 0.24)
        w.face("trim", rect(0.8, 24.35, 25.7), mid, y, 0.05)
        for x in (-0.32, 0.32):
            w.face("glass", rect(0.17, 24.6, 25.5), mid + x, y, 0.08)
    w.face("trim", pointed(0.72, 0.7, 24.3, 23.5, 3), low, y, 0.09)
    w.face("glass", pointed(0.45, 0.45, 24.2, 23.75, 3), low, y, 0.12)
    for at, n in BLOCK:
        side = at < 82 or at > 93
        w.lower(at, n, y, 0.0)
        w.lower(at, n, y, 4.45, 21.3 if side else 22.1)
    for z in (SILL, FLOOR - 0.1):
        w.string(left, right, y, z)
    w.string(left, right, y, 12.9, 0.16, 0.24)
    for at in (82.9, 92.45):
        w.pier(at, y, [(1.1, 16.4), (0.65, 19.0), (0.3, 21.6)])
    # the stair tower at the back of the south end
    w.box("wall", 93.8, 99.0, 13.1, 20.8, FOOT, 25.36)
    for x0, x1, y0, y1 in ((93.8, 99.0, 13.1, 13.7), (93.8, 99.0, 20.2, 20.8),
                           (93.8, 94.4, 13.7, 20.2), (98.5, 99.0, 13.7, 20.2)):  # fmt: skip
        w.box("trim", x0, x1, y0, y1, 25.3, 26.5)


def _back(w: _Hall) -> None:
    """The parts behind: seen only from the air."""
    w.box("wall", 9.4, 12.2, 13.0, 18.5, FOOT, 22.2)
    w.m.prism("slate", [(12.8, 22.0), (16.25, 26.2), (19.0, 22.4), (19.0, 22.0)], "x", 6.0, 12.3)
    w.box("wall", 0.3, 11.0, 17.8, 25.0, FOOT, 17.6)
    w.m.prism("wall", [(17.8, 17.5), (17.8, 18.4), (21.3, 21.9), (25.0, 17.6), (25.0, 17.5)], "x",
              0.4, 9.8)  # fmt: skip
    w.m.prism("slate", [(17.8, 18.5), (21.3, 22.2), (25.2, 17.75), (25.2, 17.4), (17.8, 18.0)], "x",
              0.2, 10.0)  # fmt: skip
    w.m.prism("slate", [(6.2, 18.0), (6.2, 20.2), (8.4, 22.3), (10.2, 18.6), (10.2, 18.0)], "y",
              17.9, 25.2)  # fmt: skip
    w.box("slate", 9.9, 12.3, 18.0, 23.8, 17.0, 18.8)
    w.box("trim", 4.6, 5.5, 20.7, 22.0, 21.0, 23.2)
    # the bay in the middle of the back
    bay = [(28.4, 14.8), (35.8, 14.8), (35.8, 17.2), (33.9, 20.0), (30.3, 20.0), (28.4, 17.2)]
    w.upright("wall", bay, FOOT, 21.0)
    roof: dict[str, Point] = {f"p{k}": (*p, 21.0) for k, p in enumerate(bay)}
    roof |= {"q0": (28.4, 12.9, 21.1), "q1": (35.8, 12.9, 21.1), "r0": (32.1, 12.9, 25.8),
             "r1": (32.1, 16.4, 25.6)}  # fmt: skip
    w.mesh("slate", (roof, "q0 r0 r1,q0 r1 p0,p0 r1 p5,p5 r1 p4,p4 r1 p3,p3 r1 p2,p2 r1 p1,p1 r1 q1,q1 r1 r0"), 20.8)  # noqa: E501  # fmt: skip


def _tower_side(lower: bool) -> _Hall:
    """One side of the tower in its own axes: the wall is y = 0 and the middle is x = 0."""
    f, h = _Hall("side"), HALF
    if lower:  # the ground floor and the first, with a buttress at each corner
        for x in (-2.02, 2.02):
            f.pier(x, 0.0, [(0.75, 17.3), (0.42, 21.3)], 0.58)
        f.box("trim", -h, h, -0.3, 0.1, 18.15, 18.6)
        for k in range(5):
            f.on("wall", _dot(0.13, 18.37, 4), -1.2 + 0.6 * k, 0.32, 0.1)
        f.string(-h, h, 0.0, 13.6, 0.3, 0.2)
        f.on("trim", pointed(0.72, 0.95, 16.5, 14.0, 3), 0.0, 0.1)
        f.on("glass", pointed(0.38, 0.5, 16.4, 14.3, 3), 0.0, 0.14)
        f.on("trim", pointed(1.25, 1.75, 21.1, 18.7, 3), 0.0, 0.12)
        f.on("brown", pointed(0.95, 1.3, 21.0, 18.8, 3), 0.0, 0.15)
        for x in (-0.55, 0.0, 0.55):
            f.on("glass", pointed(0.2, 0.3, 20.6, 18.9, 1), x, 0.19)
        f.on("glass", _dot(0.2, 21.55), 0.0, 0.19)
        for s in (-1, 1):  # the sloping stones under the panels
            f.m.prism(
                "trim",
                [(s * 0.1, 22.95), (s * 0.1, 23.35), (s * 1.55, 21.95), (s * 1.55, 21.55)],
                "y",
                -0.12,
                0.1,
            )
    for s in (-1, 1):  # two tall panels, each with a small window and a pierced head
        f.on("trim", pointed(0.76, 0.8, 28.85, 23.0, 2), s, 0.09)
        f.on("wall", pointed(0.48, 0.5, 28.7, 23.2, 2), s, 0.11)
        f.on("trim", pointed(0.42, 0.65, 25.2, 24.0, 1), s, 0.14)
        f.on("glass", pointed(0.18, 0.35, 25.1, 24.2, 1), s, 0.17)
        f.on("trim", rect(0.47, 28.05, 28.75), s, 0.13)
        f.on("glass", _dot(0.25, 28.42, 4), s, 0.16)
        f.on("trim", rect(0.14, 22.3, 30.0), s * (h - 0.14), 0.07)
        for k in range(4):
            z = 23.0 + 1.75 * k
            f.on("trim", rect(0.13, z, z + 0.85), s * (h - 0.4), 0.06)
    for k in range(4):
        f.on("trim", rect(0.2, 23.0 + 1.75 * k, 23.85 + 1.75 * k), 0.0, 0.05)
    # the clock
    f.on("trim", pointed(1.72, 1.95, 32.15, 30.4, 4), 0.0, 0.2)
    f.on("brown", pointed(1.38, 1.6, 32.1, 30.55, 4), 0.0, 0.22)
    for radius, material, out in ((1.24, "trim", 0.25), (1.0, "glass", 0.28), (0.9, "dial", 0.31)):
        f.on(material, _dot(radius, 31.68, 12), 0.0, out)
    f.on("glass", [(-0.05, 31.6), (0.05, 31.6), (0.02, 32.35), (-0.02, 32.35)], 0.0, 0.34)
    f.on("glass", [(-0.1, 31.72), (-0.06, 31.62), (0.5, 31.84), (0.48, 31.9)], 0.0, 0.34)
    for s in (-1, 1):
        f.on("trim", rect(0.17, 30.3, 33.95), s * (h - 0.17), 0.04)
    f.box("trim", -h, h, -0.12, 0.1, 34.0, 34.28)
    # a row of small arches carries the parapet
    for k in range(7):
        x = -1.65 + 0.55 * k
        f.m.prism("trim", [(0.05, 34.35), (0.05, 35.25), (-0.4, 35.25), (-0.4, 34.95)], "x",
                  x - 0.09, x + 0.09)  # fmt: skip
    f.box("trim", -h, h, -0.42, 0.1, 35.2, 36.0)
    for k in range(6):
        f.on("wall", _dot(0.15, 35.6, 4), -1.5 + 0.6 * k, 0.44, 0.1)
    # red panels under the roof, and a small vent on it
    for k in range(3):
        x = -1.0 + 1.0 * k
        f.m.prism("red", [(x + u, z) for u, z in rect(0.42, 36.75, 37.45)], "y", 0.38, 0.6)
    return f


def _tower(w: _Hall) -> None:
    cx, cy = TOWER
    w.m.tapered("wall", TOWER, [(HALF, FOOT), (HALF, 36.0)])
    w.m.tapered("trim", TOWER, [(2.24, 29.85), (2.36, 30.1), (2.36, 30.2), (2.22, 30.4)])
    # the lower floors show only on the front and, above the porch, to the south
    w.put(_tower_side(True), 0.0, (cx, cy - HALF))
    w.put(_tower_side(True), -90.0, (cx - HALF, cy))
    w.put(_tower_side(False), 90.0, (cx + HALF, cy))
    w.put(_tower_side(False), 180.0, (cx, cy + HALF))
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (cx + sx * HALF, cy + sy * HALF)
            inner = (cx + sx * (HALF - 0.1), cy + sy * (HALF - 0.1), 30.9)
            w.m.rod("trim", inner, (*at, 33.25), 0.06, 0.52, 8)
            for k, (r, z0, z1) in enumerate(((0.6, 33.2, 33.5), (0.52, 33.5, 37.1), (0.56, 34.1, 34.5), (0.56, 35.2, 36.05), (0.6, 37.1, 37.3))):  # noqa: E501  # fmt: skip
                w.m.rod("wall" if k == 1 else "trim", (*at, z0), (*at, z1), r, r, 8)
            w.m.rod("trim", (*at, 37.3), (*at, 40.15), 0.46, 0.1, 8)
            w.lathe("trim", [(0.1, 40.1), (0.27, 40.32), (0.2, 40.5), (0.12, 40.65)], 6, at)
    w.m.tapered("copper", TOWER, [(2.25, 35.9), (2.2, 36.05), (1.65, 36.5)])
    w.m.tapered("timber", TOWER, [(1.65, 36.4), (1.65, 37.6), (1.95, 37.85), (1.95, 37.95)])
    e, r = 1.97, 0.62
    roof: dict[str, Point] = {
        "a": (cx - e, cy - e, 37.95), "b": (cx + e, cy - e, 37.95), "c": (cx + e, cy + e, 37.95),
        "d": (cx - e, cy + e, 37.95), "p": (cx - r, cy, 42.5), "q": (cx + r, cy, 42.5),
    }  # fmt: skip
    w.mesh("copper", (roof, "a b q,a q p,b c q,c d p,c p q,d a p"), 37.9)
    for turn in (0.0, 90.0, 180.0, 270.0):
        vent, lean = _Hall("vent"), 1.97 / 4.55 if turn % 180 == 0 else 1.35 / 4.55
        y0 = -1.97 + 0.55 * lean
        vent.m.prism("copper", [(y0, 38.5), (y0 - 0.05, 39.2), (y0 + 1.9 * lean, 40.4),
                                (y0 + 0.6, 38.5)], "x", -0.3, 0.3)  # fmt: skip
        vent.m.prism("glass", [(y0 - 0.06, 38.58), (y0 - 0.08, 39.05), (y0 + 0.1, 39.05),
                               (y0 + 0.1, 38.58)], "x", -0.2, 0.2)  # fmt: skip
        w.put(vent, turn, TOWER)
    for x, top in ((cx - r, 44.2), (cx + r, 44.0)):
        w.m.rod("timber", (x, cy, 42.4), (x, cy, top), 0.05, 0.03, 5)
        w.box("timber", x - 0.18, x + 0.18, cy - 0.03, cy + 0.03, 43.3, 43.38)
    w.box("timber", cx - r, cx + r, cy - 0.03, cy + 0.03, 42.85, 42.92)


def build() -> Model:
    """The building on the map grid, with the anchor at height 0."""
    w = _Hall("otago_clocktower")
    _ranges(w)
    _north_block(w)
    _entrance(w)
    _south_block(w)
    _back(w)
    _tower(w)
    return w.m.placed(TURN, ANCHOR, DATUM)
