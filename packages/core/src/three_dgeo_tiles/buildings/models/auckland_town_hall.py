# SPDX-License-Identifier: AGPL-3.0-or-later
"""Auckland Town Hall (J. J. and E. J. Clark, 1911): a wedge between Queen Street and Aotea
Square, with a round end, a clock tower and two halls. The record beside this file
(``auckland_town_hall.json``) gives the sources, the rights and the position.

Built in metres east and north of the anchor. Each front is made in its own axes, x to the
right as seen from the street and -y towards the street, and then set in its place.

**Measured** in open LiDAR: the lines of both long fronts, ledges, cornices, parapets, the
tower and every roof (2024), and the round end (2013 and 2016, because in 2024 it stood
behind scaffolding, which is not in the model).

**Measured in photographs** whose cameras were worked out from the LiDAR: every window and
door of the front to the square, from the Sky Tower; the bays of the front to Queen Street
and the round end, from two photographs, one of them from 1924.

**Simplified or left out:** carving, joints in the stone, flags, signs, the canopies over
the doors to the square, the fence and steps at the round end. **Not seen in any open
photograph:** the back, against the next building.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, rect

#: The pavement at the round end, which is height 0 in the finished model.
DATUM = 21.85
FOOT = 18.0
#: How far the walls stand behind the line of each front.
BACK = 0.5
#: The top of the dark stone at the foot, and of the cornices of the two halves.
BASE, HIGH, LOW = 24.1, 36.3, 34.2

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#d9d0b8", 0.85),
    "stone": ("#e4dcc6", 0.8),
    "basalt": ("#55534f", 0.9),
    "slate": ("#868b8e", 0.7),
    "zinc": ("#b3bfc0", 0.5),
    "copper": ("#9fcab6", 0.6),
    "dial": ("#f1efe6", 0.6),
    "door": ("#7c2f2c", 0.7),
    "glass": ("#2d3234", 0.25),
}

#: Where each long front starts, and the way it runs (degrees from east, anticlockwise).
QUEEN = ((6.98, -37.5), 69.25)
SQUARE = ((28.75, 52.47), -136.0)
#: The round end: its centre, and the way it faces.
END, FACING = (29.57, 43.2), 55.9
TOWER, TURN = (30.32, 44.07), 56.6

#: The middles of the pavilions along each front, and the bays between them.
BAYS = [15.8 + 3.86 * k for k in range(7)]
NORTH_QUEEN = [50.29 + 3.86 * k for k in range(7)]
SOUTH_QUEEN = [8.755 + 3.86 * k for k in range(5)]


def _at(front: tuple[tuple[float, float], float], s: float, out: float) -> tuple[float, float]:
    """East and north of a point ``s`` along a front and ``out`` in front of it."""
    (x, y), deg = front
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x + s * c + out * n, y + s * n - out * c


def _round(radius: float, half_deg: float, steps: int) -> list[tuple[float, float]]:
    """Points round the end, anticlockwise from above."""
    ang = [math.radians(FACING + half_deg * (2 * k / steps - 1)) for k in range(steps + 1)]
    return [(END[0] + radius * math.cos(a), END[1] + radius * math.sin(a)) for a in ang]


def _turned(m: Model, material: str, at: tuple[float, float], outline: Section, sides: int) -> None:
    """A solid of revolution about an upright line at ``at``."""
    part = Model("turned")
    part.turned(material, outline, sides)
    m.solids += part.placed(0.0, (-at[0], -at[1])).solids


class _Front(Front):
    def window(self, at: float, half: float, z0: float, z1: float, frame: float = 0.2) -> None:  # type: ignore[override]  # fmt: skip
        """A straight window in a flat frame."""
        self.on("stone", rect(half + frame, z0 - 0.15, z1 + frame), at, 0.07 - BACK)
        self.sash(at, half, z0, z1, 0.09 - BACK)

    def archway(self, material: str, at: float, half: float, z0: float, spring: float, frame: float = 0.0, out: float = 0.1, steps: int = 4) -> None:  # noqa: E501  # fmt: skip
        if frame:
            self.on("stone", arched(half + frame, z0, spring, steps), at, out - 0.04 - BACK)
        self.on(material, arched(half, z0, spring, steps), at, out - BACK)

    def cornice(self, x0: float, x1: float, top: float, out: float = 0.25) -> None:
        self.brackets(x0, x1, 1.93, top - 0.85, top - 0.4, BACK - 0.05, out - 0.1)
        self.band("stone", x0, x1, top - 0.4, top, out)
        self.box("wall", x0, x1, BACK, 1.6, top - 1.0, top - 0.2)
        self.band("stone", x0, x1, top - 1.2, top - 1.05, 0.12 - BACK)

    def balustrade(self, x0: float, x1: float, piers: list[float], z: float) -> None:
        """Between ``x0`` and ``x1``: a plinth, small posts and a rail, 1.4 m high in all."""
        self.box("stone", x0, x1, 0.35, 0.95, z, z + 0.45)
        self.box("stone", x0, x1, 0.35, 0.95, z + 1.18, z + 1.42)
        edges = [x0, *[p + e for p in piers for e in (-0.35, 0.35)], x1]
        for p in piers:
            self.box("stone", p - 0.35, p + 0.35, 0.32, 0.98, z + 0.4, z + 1.2)
        for a, b in zip(edges[::2], edges[1::2], strict=True):
            n = max(1, round((b - a) / 0.95))
            for k in range(n):
                x = a + (k + 0.5) * (b - a) / n
                self.box("stone", x - 0.2, x + 0.2, 0.52, 0.78, z + 0.44, z + 1.19)

    def bay(self, at: float, base: str) -> None:
        """One bay of the northern half: three storeys over the dark foot."""
        self.on("stone", rect(1.0, 33.25, 34.87), at, 0.07 - BACK)
        for side in (-1, 1):
            self.sash(at + side * 0.54, 0.33, 33.4, 34.75, 0.09 - BACK)
        self.window(at, 0.6, 29.2, 31.5)
        self.hood(at, 1.15, 32.05, 0.3, True, 0.35 - BACK, 3)
        self.window(at, 0.6, 24.7, 27.3)
        self.band("stone", at - 1.0, at + 1.0, 27.5, 27.85, 0.2 - BACK)
        self.hood(at, 1.4, 27.95, 0.85, False, 0.45 - BACK)
        if base == "window":
            self.archway("glass", at, 0.53, 20.4, 22.15)
        elif base == "door":
            self.archway("door", at, 0.55, FOOT, 22.1)

    def pavilion(self, at: float, top: float, half: float = 1.87, deep: float = 1.3) -> None:
        """A bay that stands forward under a deep arched hood, with a carved block over it.
        ``top`` is the top of the cornice beside it."""
        d = top - HIGH
        for side in (-1, 1):
            x = at + side * 2.02
            for k in range(4):  # rusticated piers
                z = BASE + k * 2.28
                self.band("stone", x - 0.5, x + 0.5, z + 0.1, z + 2.18, 0.25 - BACK)
        ring = [(2.45 * math.cos(math.pi * k / 6), 33.75 + d + 1.85 * math.sin(math.pi * k / 6))
                for k in range(7)]  # fmt: skip
        hole = [(2.1 * math.cos(math.pi * k / 6), 33.75 + d + 1.5 * math.sin(math.pi * k / 6))
                for k in range(7)]  # fmt: skip
        for k in range(6):
            self.on("stone", [ring[k], ring[k + 1], hole[k + 1], hole[k]], at, 0.4)
        for side in (-1, 1):
            self.box("stone", at + side * 2.27 - 0.3, at + side * 2.27 + 0.3, -0.4, 0.6, 33.4 + d, 33.8 + d)  # noqa: E501  # fmt: skip
        self.window(at, 0.6, 33.3 + d, 34.75 + d)
        self.window(at, 0.58, 29.2, 31.5 if d == 0 else 31.2)
        self.hood(at, 1.25, 32.0 + min(d, 0) * 0.2, 0.7, True, 0.45 - BACK)
        self.band("stone", at - 1.5, at + 1.5, 27.9, 28.1, 0.75 - BACK)
        self.band("stone", at - 1.1, at + 1.1, 28.1, 28.9, 0.55 - BACK)
        # the block on top, with a scroll at each side
        z = top
        self.box("stone", at - 2.65, at + 2.65, 0.15, deep, z, z + 0.75)
        for side in (-1, 1):
            x = at + side * 2.0
            self.box("stone", x - 0.35, x + 0.35, 0.2, 1.2, z + 0.75, z + 1.55)
        self.box("wall", at - half + 0.2, at + half - 0.2, 0.2, 1.1, z + 0.7, z + 2.35)
        self.box("wall", at - half, at + half, 1.0, deep + 0.1, z + 0.6, z + 1.8)
        self.box("stone", at - half, at + half, 0.05, 1.2, z + 2.35, z + 2.65)
        self.on("stone", rect(0.5, z + 1.0, z + 2.1), at, -0.05, 0.4)
        if d == 0:
            self.m.rod("stone", (at, 0.8, z + 2.5), (at, 0.8, z + 8.0), 0.07, 0.04, 4)

    def flank(self, at: float, posts: list[float], x0: float, x1: float) -> None:
        """The flat piece between a pavilion and the round end."""
        self.window(at, 0.55, 29.3, 31.3)
        self.hood(at, 1.0, 31.8, 0.3, True, 0.3 - BACK, 3)
        self.band("stone", at - 1.2, at + 1.2, 27.95, 28.15, 0.2 - BACK)
        for r, mat, out in ((0.72, "stone", 0.08), (0.5, "glass", 0.12)):
            self.on(mat, [(r * math.cos(math.pi * k / 4), 27.0 + r * math.sin(math.pi * k / 4))
                          for k in range(8)], at, out - BACK)  # fmt: skip
        for x in posts:
            self.on("stone", rect(0.38, 25.9, 32.6), x, 0.25 - BACK)
            self.on("stone", rect(0.48, 32.1, 32.6), x, 0.35 - BACK)
        self.band("stone", x0, x1, 25.7, 25.95, 0.1)
        self.band("stone", x0, x1, 32.6, 33.35, 0.35 - BACK)
        self.cornice(x0, x1, LOW, 0.0)


def _bodies(w: _Front) -> None:
    """The walls behind the fronts, up to just under the roofs."""
    q, s = QUEEN, SQUARE
    for mat, out, z0, z1 in (("basalt", -0.35, FOOT, BASE), ("wall", -BACK, BASE - 0.1, 35.75)):  # noqa: E501  # fmt: skip
        w.upright(mat, [_at(q, 42.2, out), _at(q, 81.9, out), _at(s, 7.65, out), _at(s, 47.3, out)], z0, z1)  # noqa: E501  # fmt: skip
        z1 = min(z1, LOW - 0.1)
        w.upright(mat, [_at(q, 81.0, out), _at(q, 88.0, out), _at(s, 1.2, out), _at(s, 8.5, out)], z0, z1)  # noqa: E501  # fmt: skip
        w.upright(mat, [_at(q, 0.0, out), _at(q, 42.4, out), _at(q, 42.4, -17.6), _at(q, 0.0, -17.6)], z0, min(z1, 32.9))  # noqa: E501  # fmt: skip
        w.upright(mat, [_at(q, 0.0, out), _at(q, 42.4, out), _at(q, 42.4, -1.8), _at(q, 0.0, -1.8)], z0, z1)  # noqa: E501  # fmt: skip
        w.upright(mat, [_at(s, 47.0, out), _at(s, 91.6, out), _at(s, 91.6, -24.0), _at(s, 57.0, -24.0), _at(s, 47.0, -17.0)], z0, z1)  # noqa: E501  # fmt: skip
        w.upright(mat, [_at(s, 91.0, -5.4), _at(s, 102.0, -5.4), _at(s, 97.2, -19.5), _at(s, 91.0, -19.5)], z0, z1)  # noqa: E501  # fmt: skip
    w.upright("wall", [_at(s, 57.0, -0.95), _at(s, 91.6, -0.95), _at(s, 91.6, -24.0), _at(s, 57.0, -24.0)], 33.5, 35.25)  # noqa: E501  # fmt: skip
    # the deck of the northern half; behind it a lower flat roof, up to the great hall
    w.upright("zinc", [_at(q, 42.2, -1.5), _at(q, 79.0, -1.5), _at(s, 10.5, -1.5), _at(s, 43.5, -1.5), _at(s, 43.5, -21.6), _at(q, 42.2, -10.5)], 35.5, 36.95)  # noqa: E501  # fmt: skip
    w.upright("zinc", [_at(s, 43.0, -5.5), _at(s, 47.0, -5.5), _at(s, 47.0, -18.6), _at(q, 42.2, -13.5), _at(q, 43.2, -10.5)], 32.0, 35.78)  # noqa: E501  # fmt: skip
    # between the two halls, and against the next building
    w.upright("zinc", [_at(q, 0.3, -23.0), _at(q, 0.3, -16.5), _at(q, 28.0, -16.5), _at(s, 58.0, -24.8), _at(s, 85.5, -24.8)], FOOT, 32.85)  # noqa: E501  # fmt: skip
    w.upright("wall", [_at(q, -0.7, -0.5), _at(q, 0.4, -0.5), _at(q, 0.4, -18.2), _at(q, -0.7, -18.2)], FOOT, 34.43)  # noqa: E501  # fmt: skip
    w.upright("wall", [_at(q, -0.7, -18.1), _at(q, 0.3, -18.1), _at(q, 0.3, -22.2), _at(q, -0.7, -22.2)], FOOT, 37.2)  # noqa: E501  # fmt: skip
    w.upright("wall", [_at(s, 84.0, -26.2), _at(s, 90.5, -26.2), _at(s, 90.5, -28.7), _at(s, 84.0, -28.7)], FOOT, 31.2)  # noqa: E501  # fmt: skip
    w.upright("zinc", [_at(s, 84.0, -20.5), _at(s, 95.0, -20.5), _at(s, 94.0, -26.5), _at(s, 84.0, -26.5)], FOOT, 27.4)  # noqa: E501  # fmt: skip
    # the low wing at the far end of the square's front
    w.upright("wall", [_at(s, 91.0, -BACK), _at(s, 96.2, -BACK), _at(s, 96.2, -8.0), _at(s, 91.0, -8.0)], FOOT, 31.0)  # noqa: E501  # fmt: skip
    w.upright("wall", [_at(s, 96.0, -BACK), _at(s, 104.6, -BACK), _at(s, 101.5, -7.5), _at(s, 96.0, -7.5)], FOOT, 27.7)  # noqa: E501  # fmt: skip


def _square_front(w: _Front) -> None:
    f = _Front("square")
    f.cornice(7.6, 47.4, HIGH)
    f.band("stone", 13.0, 42.0, 32.95, 33.1, 0.1 - BACK)
    f.band("stone", 13.0, 42.0, 27.9, 28.05, 0.08 - BACK)
    f.balustrade(13.05, 41.95, [13.6, *[17.73 + 3.86 * k for k in range(6)], 41.4], HIGH)
    for at, base in zip(BAYS, ("window", "window", "window", "door", "window", "door", "door"), strict=True):  # noqa: E501  # fmt: skip
        f.bay(at, base)
    for at in (10.4, 44.6):
        f.pavilion(at, HIGH, deep=2.3)
        f.window(at, 0.6, 24.7, 27.3)
    for x in (8.95, 11.65):
        f.window(x, 0.2, 24.7, 27.3, 0.1)
    f.flank(4.55, [2.05, 3.0, 6.5], 1.15, 7.7)
    f.box("stone", 0.9, 7.6, 0.6, 1.2, LOW, 35.65)
    f.box("stone", 2.9, 6.6, 0.4, 1.0, LOW, 36.6)
    f.archway("door", 4.85, 0.55, FOOT, 22.1)
    # the southern half: three small bays, then the great hall's windows
    f.cornice(47.3, 91.6, LOW)
    f.box("stone", 47.4, 57.0, 0.35, 0.85, LOW, 34.72)
    f.box("stone", 56.4, 57.5, 0.6, 1.6, LOW, 36.5)
    f.band("stone", 47.4, 91.6, 29.35, 29.6, 0.12 - BACK)
    f.band("stone", 47.4, 57.0, 28.2, 28.4, 0.2 - BACK)
    for at in (49.2, 51.95, 54.75):
        f.window(at, 0.42, 32.5, 33.45, 0.12)
        f.archway("glass", at, 0.75, 29.55, 29.6, 0.25)
        f.window(at, 0.6, 24.85, 27.6)
    for k in range(6):
        at = 63.6 + 4.26 * k
        f.archway("glass", at, 0.82, 26.1, 29.65, 0.3, steps=6)
        f.band("stone", at - 1.0, at + 1.0, 25.95, 26.15, 0.15 - BACK)
    for k in range(8):
        x = 57.4 + 4.26 * k
        f.on("stone", rect(0.35, 24.3, 32.0), x, 0.12 - BACK)
        f.on("stone", rect(0.55, 31.9, 32.3), x, 0.3 - BACK)
    for x in (59.2, 67.7, 81.1, 89.2, 93.8):
        f.archway("door", x, 0.65, FOOT, 22.3)
    for x in (92.7, 94.8):
        f.archway("glass", x, 0.42, 28.3, 29.7)
    f.band("stone", 91.5, 96.4, 30.6, 31.0, 0.1)
    f.box("stone", 91.5, 96.4, 0.4, 0.9, 31.0, 31.6)
    f.band("stone", 96.3, 104.4, 27.6, 27.95, 0.1)
    w.put(f, SQUARE[1], SQUARE[0])


def _queen_front(w: _Front) -> None:
    f = _Front("queen")
    f.cornice(41.9, 82.0, HIGH)
    f.band("stone", 47.4, 76.4, 32.95, 33.1, 0.1 - BACK)
    f.balustrade(47.45, 76.35, [48.0, *[52.22 + 3.86 * k for k in range(6)], 75.8], HIGH)
    for at in NORTH_QUEEN:
        f.bay(at, "")
    for k in range(8):  # flat columns between the bays
        x = 48.36 + 3.86 * k
        f.on("stone", rect(0.45, 25.6, 32.4), x, 0.22 - BACK)
        f.on("stone", rect(0.58, 31.95, 32.5), x, 0.32 - BACK)
        f.on("stone", rect(0.55, BASE, 25.6), x, 0.3 - BACK)
    for at in (44.6, 79.15):
        f.pavilion(at, HIGH)
    f.archway("glass", 44.6, 1.25, 24.9, 26.6, 0.3, steps=6)
    f.window(79.15, 0.6, 24.3, 27.3)
    f.flank(85.0, [82.95, 86.5, 87.45], 81.9, 88.35)
    f.box("stone", 81.9, 88.6, 0.6, 1.2, LOW, 35.65)
    # the door beside the round end, under a dark stone hood
    f.on("door", rect(0.75, FOOT, 25.0), 84.5, 0.12 - BACK)
    for x in (83.5, 85.5):
        f.band("basalt", x - 0.25, x + 0.25, FOOT, 25.2, 0.3)
    f.band("basalt", 83.0, 86.0, 25.2, 25.9, 0.6)
    f.hood(84.5, 1.0, 26.05, 0.4, False, 0.3)
    # the southern half
    f.cornice(-0.1, 42.0, LOW)
    f.balustrade(6.4, 26.5, [6.75, *[10.685 + 3.86 * k for k in range(4)], 26.15], LOW)
    f.box("stone", 32.0, 42.0, 0.35, 0.95, LOW, 35.65)
    f.box("stone", 35.0, 39.0, 0.3, 1.1, 35.6, 36.2)
    for at in (3.8, 29.15):
        f.pavilion(at, LOW)
        f.window(at, 0.6, 25.6, 27.4)
    for at in SOUTH_QUEEN:
        f.window(at, 0.35, 32.35, 32.95, 0.1)
        f.window(at, 0.85, 28.6, 31.6, 0.15)
    for k in range(6):
        f.on("stone", rect(0.45, 25.9, 32.0), 6.825 + 3.86 * k, 0.18 - BACK)
    f.band("stone", 6.3, 26.6, 31.65, 31.85, 0.12 - BACK)
    for at in (33.7, 37.0, 40.3):
        f.archway("glass", at, 0.95, 31.45, 31.8, 0.3, steps=6)
        f.window(at, 0.8, 28.6, 31.1, 0.12)
    f.band("stone", 32.0, 42.0, 31.2, 31.4, 0.15 - BACK)
    # the verandah: the survey gives its top, and no source shows how it is held up
    f.m.prism("zinc", [(0.6, 27.55), (0.6, 27.95), (-5.4, 27.32), (-5.4, 26.95)], "x", 31.9, 42.0)
    w.put(f, QUEEN[1], QUEEN[0])


def _round_end(w: _Front) -> None:
    f, half = Model("round end"), 44.2
    w.upright("basalt", [*_round(8.62, half, 11), END], FOOT, BASE)
    w.upright("wall", [*_round(8.5, half, 11), END], BASE - 0.1, 25.75)
    w.upright("wall", [*_round(7.15, half, 11), END], 25.7, 32.7)
    w.upright("stone", [*_round(8.2, half, 11), END], 32.6, 33.85)
    w.upright("stone", [*_round(8.72, half, 11), END], 33.8, LOW)
    w.upright("zinc", [*_round(7.7, 52, 10), _at(SQUARE, 8.0, -1.0), _at(QUEEN, 81.5, -1.0)], LOW - 0.1, 34.87)  # noqa: E501  # fmt: skip
    f.arc("stone", 7.4, 8.7, 25.7, 25.95, FACING, half, 11)
    f.arc("stone", 7.35, 7.95, LOW, 34.65, FACING, half + 6, 10)
    f.arc("stone", 7.35, 7.98, 35.42, 35.65, FACING, half + 6, 10)
    for k in range(17):
        f.arc("stone", 7.5, 7.8, 34.6, 35.45, FACING + (k - 8) * 5.2, 1.2, 1)
    for a in (-45.5, -14.0, 14.0, 45.5):
        f.arc("stone", 7.33, 8.0, 34.6, 35.45, FACING + a, 2.6, 1)
    for k in range(16):  # brackets
        f.arc("stone", 8.1, 8.55, 33.45, 33.82, FACING + (k - 7.5) * 5.5, 1.1, 1)
    for a in (-37.2, -13.2, 13.2, 37.2):
        t = math.radians(FACING + a)
        x, y = 8.05 * math.cos(t), 8.05 * math.sin(t)
        f.rod("stone", (x, y, 25.9), (x, y, 26.25), 0.6, 0.55, 6)
        f.rod("stone", (x, y, 26.2), (x, y, 32.05), 0.45, 0.37, 8)
        f.rod("stone", (x, y, 32.0), (x, y, 32.62), 0.4, 0.62, 6)
    w.put_model(f, 0.0, END)
    for a in (-25.2, 0.0, 25.2):  # the bays between the columns
        g = _Front("bay")
        g.on("stone", rect(1.05, 27.9, 31.75), 0.0, 0.1)
        g.on("glass", rect(0.74, 28.25, 31.35), 0.0, 0.14)
        for r, mat, out in ((0.78, "stone", 0.08), (0.52, "glass", 0.14)):
            g.on(mat, [(r * math.cos(math.pi * k / 4), 27.0 + r * math.sin(math.pi * k / 4))
                       for k in range(8)], 0.0, out)  # fmt: skip
        g.on("glass", rect(0.55 if a == 0 else 0.35, 22.4, 23.7), 0.0, 1.55, 0.6)
        t = math.radians(FACING + a)
        w.put(g, FACING + a + 90.0, (END[0] + 7.1 * math.cos(t), END[1] + 7.1 * math.sin(t)))


def _tower(w: _Front) -> None:
    # the block round the tower's foot, at the level of the deck behind
    b = _Front("foot")
    b.box("zinc", -5.2, 5.2, 1.0, 9.3, 34.0, 38.5)
    for x in (-3.8, 3.8):
        b.box("wall", x - 1.3, x + 1.3, -1.0, 1.9, 34.0, 38.5)
        b.box("stone", x - 1.4, x + 1.4, -1.2, 2.1, 38.5, 38.85)
        b.box("door", x - 0.5, x + 0.5, -1.06, 0.0, 34.9, 37.1)
    w.put(b, TURN + 90.0, TOWER)
    t = _Front("tower")
    shaft = [(2.72, 33.0), (2.68, 47.0), (2.85, 47.05), (2.85, 47.5), (3.1, 47.6), (3.36, 47.95), (3.36, 48.28), (2.6, 48.5)]  # noqa: E501  # fmt: skip
    t.m.tapered("wall", (0.0, 0.0), shaft)
    t.m.tapered("wall", (0.0, 0.0), [(2.45, 48.4), (2.4, 53.2)])
    octagon = [(2.0, 53.0), (2.0, 55.3), (2.1, 55.35), (2.1, 55.55), (1.8, 55.6), (1.8, 57.6), (2.1, 57.65), (2.1, 57.9), (2.48, 58.05), (2.48, 58.4), (1.95, 58.55)]  # noqa: E501  # fmt: skip
    t.m.tapered("stone", (0.0, 0.0), octagon, 8)
    dome = [(1.7, 58.4), (1.66, 59.0), (1.45, 59.65), (1.08, 60.2), (0.6, 60.6), (0.44, 60.65), (0.42, 61.4), (0.62, 61.5), (0.5, 61.75), (0.12, 62.0)]  # noqa: E501  # fmt: skip
    t.m.turned("copper", dome, 14)
    t.m.rod("copper", (0.0, 0.0, 61.9), (0.0, 0.0, 68.57), 0.09, 0.05, 6)
    for k in range(8):
        a = math.pi * (2 * k + 1) / 8
        x, y = 2.35 * math.cos(a), 2.35 * math.sin(a)
        _turned(t.m, "stone", (x, y), [(0.12, 58.35), (0.12, 58.85), (0.3, 59.1), (0.0, 59.45)], 4)
        x, y = 1.99 * math.cos(a), 1.99 * math.sin(a)
        t.m.rod("stone", (x, y, 55.5), (x, y, 57.7), 0.24, 0.2, 4)
        o = _Front("opening")
        o.on("glass", arched(0.33, 55.65, 56.85, 4), 0.0, 1.84)
        t.put(o, 45.0 * k, (0.0, 0.0))
    for k in range(4):
        g = _Front("face")
        for x in (-1.2, 0.0, 1.2):
            g.on("glass", rect(0.37, 44.2, 46.5), x, 2.74)
        for x in (-1.75, -0.6, 0.6, 1.75):
            g.on("stone", rect(0.16, 44.2, 46.75), x, 2.88)
        g.box("stone", -2.0, 2.0, -3.1, -2.5, 43.15, 43.95)
        g.box("stone", -2.15, 2.15, -3.25, -2.5, 43.95, 44.15)
        g.box("stone", -2.2, 2.2, -3.38, -2.5, 42.85, 43.15)
        for x in (-1.6, 0.0, 1.6):
            g.box("stone", x - 0.2, x + 0.2, -3.2, -2.5, 42.4, 42.85)
        g.on("glass", rect(0.14, 40.0, 41.1), 0.0, 2.76)
        g.on("door", rect(0.62, 34.8, 36.4), 0.0, 2.76)
        # the clock, between small corner turrets, under a gable
        for r, mat, out in ((1.52, "stone", 2.52), (1.28, "dial", 2.56)):
            g.on(mat, [(r * math.cos(math.pi * j / 6), 51.05 + r * math.sin(math.pi * j / 6))
                       for j in range(12)], 0.0, out)  # fmt: skip
        g.on("glass", [(-0.06, 50.95), (0.06, 50.95), (0.04, 52.05), (-0.04, 52.05)], 0.0, 2.6)
        g.on("glass", [(-0.03, 50.98), (0.0, 50.9), (0.72, 51.4), (0.67, 51.47)], 0.0, 2.6)
        for x in (-2.0, 2.0):
            g.on("stone", rect(0.3, 48.4, 53.0), x, 2.6)
        g.box("stone", -2.5, 2.5, -2.6, 0.0, 52.75, 53.1)
        g.on("wall", [(-2.3, 53.1), (2.3, 53.1), (0.0, 54.5)], 0.0, 2.45, 2.45)
        for side in (-1, 1):
            slope: Section = [(side * 2.7, 53.05), (0.0, 54.7), (0.0, 54.4), (side * 2.2, 53.05)]
            g.on("stone", slope, 0.0, 2.72, 2.72)
        t.put(g, 90.0 * k, (0.0, 0.0))
        a = math.pi * (2 * k + 1) / 4
        x, y = 2.62 * 2**0.5 * math.cos(a), 2.62 * 2**0.5 * math.sin(a)
        for r, z0, z1 in ((0.38, 48.4, 49.9), (0.46, 49.9, 50.05), (0.3, 50.05, 50.6)):
            t.box("stone", x - r, x + r, y - r, y + r, z0, z1)
        _turned(t.m, "stone", (x * 0.94, y * 0.94), [(0.12, 53.0), (0.12, 53.6), (0.3, 53.85), (0.0, 54.2)], 4)  # noqa: E501  # fmt: skip
    w.put(t, TURN + 90.0, TOWER)


def _vent(f: Front, x: float, y: float, z: float, size: float) -> None:
    """A ventilator on a ridge at height ``z``: louvres under a small dome."""
    f.m.tapered("stone", (x, y), [(0.6 * size, z - 0.5), (0.55 * size, z + 1.2 * size)])
    for k in range(2):
        a = z + (0.2 + 0.5 * k) * size
        f.m.tapered("stone", (x, y), [(0.74 * size, a), (0.6 * size, a + 0.2 * size)])
    f.m.tapered("stone", (x, y), [(0.78 * size, z + 1.2 * size), (0.62 * size, z + 1.45 * size),
                                  (0.3 * size, z + 1.85 * size), (0.03, z + 2.2 * size)])  # noqa: E501  # fmt: skip


def _roofs(w: _Front) -> None:
    f = _Front("great hall")  # in the square front's axes
    f.m.prism("slate", [(0.35, 35.2), (0.35, 35.35), (12.5, 42.2), (24.6, 35.35), (24.6, 35.2)], "x", 57.6, 87.1)  # noqa: E501  # fmt: skip
    hip: dict[str, Point] = {
        "e1": (87.0, 0.35, 35.3), "e2": (91.7, 0.35, 35.3), "e3": (91.7, 24.6, 35.3),
        "e4": (87.0, 24.6, 35.3), "t1": (87.3, 4.7, 37.8), "t2": (87.3, 20.2, 37.8),
    }  # fmt: skip
    f.mesh("slate", (hip, "e1 e2 t1,t1 e2 e3,t1 e3 t2,t2 e3 e4"), 35.0)
    end = [(87.0, 5.3), (101.6, 5.3), (99.4, 12.5), (97.4, 19.6), (87.0, 19.6)]
    low: dict[str, Point] = {f"e{k}": (x, y, 35.95) for k, (x, y) in enumerate(end)}
    low |= {"e2": (99.4, 12.5, 39.1), "r": (87.0, 12.5, 39.1)}
    f.mesh("slate", (low, "e0 e1 e2,e0 e2 r,r e2 e3,r e3 e4"), 35.0)
    f.m.prism("slate", [(5.0, 34.6), (5.0, 35.05), (12.5, 38.95), (19.0, 35.8), (19.0, 34.6)], "x", 46.9, 57.7)  # noqa: E501  # fmt: skip
    # the end towards the tower: three sloping faces
    apse: dict[str, Point] = {
        "a": (57.4, 0.35, 35.45), "b": (50.9, 6.2, 35.6), "c": (50.9, 18.7, 35.6),
        "d": (57.4, 24.6, 35.45), "t1": (57.7, 9.5, 39.5), "t2": (57.7, 15.4, 39.5),
    }  # fmt: skip
    f.mesh("slate", (apse, "a b t1,b c t2,b t2 t1,c d t2"), 34.0)
    for x in (59.61, 67.65, 76.28, 84.8):
        _vent(f, x, 12.6, 42.1, 1.0)
    _vent(f, 50.8, 12.6, 38.85, 1.0)
    f.m.prism("zinc", [(1.2, 36.3), (4.05, 37.92), (5.9, 36.9), (5.9, 36.3)], "x", 13.3, 46.2)
    f.box("wall", 46.1, 46.8, 2.0, 5.6, 34.0, 37.7)
    f.box("zinc", 46.7, 57.5, 0.8, 9.0, 34.0, 34.65)
    f.box("slate", 91.6, 96.2, 0.8, 7.8, 30.9, 31.1)
    w.put(f, SQUARE[1], SQUARE[0])
    f = _Front("small hall")  # in the Queen Street front's axes
    hall: dict[str, Point] = {
        "a": (0.3, 1.3, 34.5), "b": (31.5, 1.3, 34.4), "c": (31.5, 14.2, 34.4),
        "c1": (28.5, 17.1, 33.1), "d": (0.3, 17.1, 33.1),
        "r1": (7.1, 7.96, 37.85), "r2": (25.0, 7.96, 37.85),
    }  # fmt: skip
    f.mesh("slate", (hall, "a b r2,a r2 r1,b c r2,c c1 r2,c1 d r1,c1 r1 r2,d a r1"), 32.5)
    for x in (24.2, 16.28, 8.38):
        _vent(f, x, 7.9, 37.75, 0.96)
    # beside it a roof like a saw's tooth
    f.m.prism("slate", [(32.2, 32.5), (32.2, 34.05), (37.4, 36.1), (37.4, 32.5)], "y", 1.3, 14.6)
    f.m.prism("slate", [(37.3, 32.5), (37.3, 35.5), (41.4, 33.9), (41.4, 32.5)], "y", 1.3, 14.6)
    f.box("slate", 31.4, 42.3, 1.3, 14.6, 32.5, 34.0)
    f.m.prism("zinc", [(1.2, 36.3), (4.05, 37.92), (5.9, 36.9), (5.9, 36.3)], "x", 43.0, 77.5)
    w.put(f, QUEEN[1], QUEEN[0])
    # over the council chamber: a cone, cut straight along Queen Street
    mid = (13.47, 17.63)
    rim = [(mid[0] + 7.95 * math.cos(math.radians(a)), mid[1] + 7.95 * math.sin(math.radians(a)))
           for a in range(62, 275, 21)]  # fmt: skip
    rim += [(17.6, 8.3), (23.0, 22.6)]
    cone: dict[str, Point] = {"m": (*mid, 41.05)}
    cone |= {f"p{k}": (x, y, 38.1) for k, (x, y) in enumerate(rim)}
    n = len(rim)
    w.mesh("zinc", (cone, ",".join(f"m p{k} p{(k + 1) % n}" for k in range(n))), 36.6)
    _turned(w.m, "zinc", mid, [(1.4, 40.2), (1.4, 40.92)], 16)
    w.box("stone", -1.5, -0.4, 15.4, 16.4, 36.5, 38.86)


def build() -> Model:
    """The building on the map grid, with the anchor at height 0."""
    w = _Front("auckland_town_hall")
    _bodies(w)
    _square_front(w)
    _queen_front(w)
    _round_end(w)
    _tower(w)
    _roofs(w)
    return w.m.placed(0.0, (0.0, 0.0), DATUM)
