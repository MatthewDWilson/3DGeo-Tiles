# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Antigua Boat Sheds, Christchurch (1882 to 1883, half rebuilt after a fire in 1907). The
record beside this file (``antigua_boat_sheds.json``) gives the sources, the rights and the
position.

Built in the sheds' own axes: x runs along the front, to the right as seen from the river, and y
runs back to the street. Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2020 to 2021): every roof with its sags, the lean-to at the back, the
flat roof of the terrace, the awning and the tall mast.

**Measured in photographs** of 2016 and 2024, with their cameras worked out from LiDAR: the doors,
windows and shutters of the front, the left side and the left half of the back, and the height of
the terrace's striped sides.

**By eye from photographs:** the back of the tall sheds, the hatch on the right side, the railings
of the terrace, and the second mast.

**Simplified or left out:** the battens have the right spacing but not their exact places. The
signs, the holes in the gable boards, the pipes on the walls, the deck, the seats and the boats are
left out.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section

#: The path on the street side, which is height 0 in the finished model.
DATUM = 4.9
#: The walls go down to here: the deck on the river side is lower, and slopes.
FOOT = 3.7
#: The way the front runs (degrees from east, anticlockwise).
TURN = -29.63
CENTRE = (0.0, 0.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "white": ("#e6e7e2", 0.7),
    "green": ("#1f5a39", 0.65),
    "door": ("#1d5234", 0.6),
    "roof": ("#4a7d5a", 0.55),
    "glass": ("#23292b", 0.2),
    "wood": ("#8a4a22", 0.7),
    "gap": ("#15251c", 0.9),
    "awning": ("#166a61", 0.8),
    "cloth": ("#e9ebe6", 0.85),
    "floor": ("#77695a", 0.85),
    "mast": ("#2c5f45", 0.55),
}

#: The walls: the front, the backs of the low and the tall sheds, the lean-to, and the two ends.
FRONT, BACK, BACK_TALL, LEAN, LEFT, STEP, RIGHT = -4.45, 5.0, 4.85, 7.3, -11.85, 6.5, 16.0
#: The roofs end here, in front and behind.
EDGE, EDGE_LOW, EDGE_TALL = -4.7, 5.25, 5.05
#: The roofs in the middle of their depth, where the sags are measured too.
MID = 0.5
#: (x, height) of the eaves, ridges and valleys at the front, in the middle and at the back.
LOW = (
    ((-12.0, 7.52), (-9.32, 8.95), (-7.09, 7.67), (-4.77, 8.83), (-2.58, 7.46), (-0.29, 8.68), (2.1, 7.6), (4.42, 8.67), (6.55, 7.57)),  # noqa: E501
    ((-12.0, 7.6), (-9.33, 9.03), (-7.08, 7.78), (-4.77, 8.91), (-2.5, 7.63), (-0.28, 8.79), (2.07, 7.72), (4.43, 8.7), (6.55, 7.68)),  # noqa: E501
    ((-12.0, 7.68), (-9.33, 9.14), (-7.06, 7.9), (-4.76, 9.14), (-2.53, 7.88), (-0.22, 9.03), (1.98, 7.81), (4.45, 9.06), (6.55, 7.92)),  # noqa: E501
)  # fmt: skip
TALL = (
    ((6.35, 9.38), (9.13, 10.69), (11.42, 9.53), (13.73, 10.66), (16.15, 9.54)),
    ((6.35, 9.69), (8.95, 10.95), (11.21, 9.87), (13.73, 10.93), (16.15, 9.81)),
    ((6.35, 9.92), (8.87, 11.13), (11.2, 9.98), (13.63, 11.16), (16.15, 10.0)),
)
#: The battens: how wide, and how far from one to the next.
BATTEN, STEP_B = 0.105, 0.21

#: A hole in the battens: from x to x, and from height to height.
Gap = tuple[float, float, float, float]


def _height(line: tuple[tuple[float, float], ...], x: float) -> float:
    """How high a zigzag line is at ``x``."""
    for (a, za), (b, zb) in pairwise(line):
        if a <= x <= b:
            return za + (zb - za) * (x - a) / (b - a)
    return line[0][1] if x < line[0][0] else line[-1][1]


class _Wall(Boarded):
    """A wall of white boards with green battens, seen from outside."""

    def battens(self, x0: float, x1: float, foot: float, top: Callable[[float], float], gaps: list[Gap]) -> None:  # noqa: E501  # fmt: skip
        n = max(1, round((x1 - x0) / STEP_B))
        for k in range(n):
            a = x0 + (k + 0.5) * (x1 - x0) / n - BATTEN / 2
            b = a + BATTEN
            cuts = sorted((g[2], g[3]) for g in gaps if g[0] < b - 0.02 and g[1] > a + 0.02)
            z = foot
            for lo, hi in [*cuts, (99.0, 99.0)]:
                if lo > 90:
                    if min(top(a), top(b)) > z + 0.05:
                        self.flat("green", [(a, z), (b, z), (b, top(b)), (a, top(a))], 0.0, 0.03)
                elif lo > z + 0.05:
                    self.strip("green", a, b, z, lo, 0.03)
                z = max(z, hi)

    def doors(self, x0: float, x1: float, z0: float, z1: float, split: bool = True) -> Gap:
        """A pair of plain green doors under a green board."""
        self.strip("door", x0, x1, z0, z1, 0.05)
        if split:
            m = (x0 + x1) / 2
            self.strip("gap", m - 0.02, m + 0.02, z0, z1, 0.056)
        self.strip("green", x0 - 0.12, x1 + 0.12, z1, z1 + 0.1, 0.07)
        return (x0, x1, z0, z1 + 0.1)

    def shutter(self, x0: float, x1: float, z0: float, z1: float) -> Gap:
        """A green door that stands open against the wall, with its boards."""
        self.strip("door", x0, x1, z0, z1, 0.07)
        for z in (z0 + 0.12, z1 - 0.12):
            self.strip("green", x0, x1, z - 0.06, z + 0.06, 0.1)
        self.bar("green", (x0 + 0.08, z0 + 0.2), (x1 - 0.08, z1 - 0.2), 0.05, 0.09)
        return (x0, x1, z0, z1)

    def loft(self, x0: float, x1: float, z0: float, z1: float) -> Gap:
        """A closed hatch in two halves, with boards above and below."""
        self.strip("door", x0, x1, z0, z1, 0.05)
        m = z0 + 0.42 * (z1 - z0)
        self.strip("green", x0, x1, m - 0.03, m + 0.03, 0.08)
        for z in (z0 - 0.06, z1):
            self.strip("green", x0 - 0.1, x1 + 0.1, z, z + 0.07, 0.08)
        return (x0, x1, z0 - 0.06, z1 + 0.07)

    def pane(self, x0: float, x1: float, z0: float, z1: float, frame: str = "green", bars: int = 1, cross: bool = True) -> Gap:  # noqa: E501  # fmt: skip
        """A window in a frame, with upright bars and one bar across."""
        self.strip(frame, x0 - 0.07, x1 + 0.07, z0 - 0.07, z1 + 0.07, 0.05)
        self.strip("glass", x0, x1, z0, z1, 0.06)
        for k in range(1, bars + 1):
            x = x0 + k * (x1 - x0) / (bars + 1)
            self.strip(frame, x - 0.02, x + 0.02, z0, z1, 0.07)
        if cross:
            m = (z0 + z1) / 2
            self.strip(frame, x0, x1, m - 0.02, m + 0.02, 0.07)
        return (x0 - 0.07, x1 + 0.07, z0 - 0.07, z1 + 0.07)

    def gables(self, line: tuple[tuple[float, float], ...], out: float) -> None:
        """The boards along the edges of the roofs, with their scallops, and the finials."""
        for (a, za), (b, zb) in pairwise(line):
            d = math.hypot(b - a, zb - za)
            u, w = (b - a) / d, (zb - za) / d
            self.bar("green", (a, za - 0.075), (b, zb - 0.075), 0.065, out, 0.06 - out)
            n = round(d / 0.42)
            for k in range(n):
                s = (k + 0.5) * d / n
                x, z, r = a + s * u, za + s * w - 0.13, 0.38 * d / n
                ring = [math.pi * (1 + j / 5) for j in range(6)]
                arc = [(r * math.cos(t), 0.6 * r * math.sin(t)) for t in ring]
                section: Section = [(x + p * u - q * w, z + p * w + q * u) for p, q in arc]
                self.flat("green", section, 0.0, out - 0.01, 0.05 - out)
        for x, z in line[1::2]:
            self.m.tapered("green", (x, -out), [(0.045, z - 0.3), (0.045, z + 0.12), (0.03, z + 0.14), (0.035, z + 0.3), (0.006, z + 0.6)])  # noqa: E501  # fmt: skip

    def rainwater(self, x: float, z: float, foot: float) -> None:
        """The box under a valley, and its pipe."""
        self.box("green", x - 0.19, x + 0.19, -0.27, 0.05, z - 0.36, z - 0.06)
        self.box("green", x - 0.06, x + 0.06, -0.13, 0.05, foot, z - 0.36)


def _sheet(m: Model, material: str, corners: list[Point], thick: float) -> None:
    """Four corners, anticlockwise from above, as a sheet of roofing."""
    v = [*corners, *((x, y, z - thick) for x, y, z in corners)]
    tris = [(0, 1, 2), (0, 2, 3), (4, 6, 5), (4, 7, 6)]
    for i in range(4):
        j = (i + 1) % 4
        tris += [(i, 4 + i, 4 + j), (i, 4 + j, j)]
    m.add(material, v, tris)


def _roofs(w: Boarded, lines: tuple[tuple[tuple[float, float], ...], ...], back: float, wall: float, x0: float, x1: float) -> None:  # noqa: E501  # fmt: skip
    """The roofs of a row of sheds, and the white walls under them."""
    ys = (EDGE, MID, back)
    for s in range(2):
        for k in range(len(lines[0]) - 1):
            (a, za), (b, zb) = lines[s][k : k + 2]
            (c, zc), (d, zd) = lines[s + 1][k : k + 2]
            _sheet(w.m, "roof", [(a, ys[s], za), (b, ys[s], zb), (d, ys[s + 1], zd), (c, ys[s + 1], zc)], 0.05)  # noqa: E501  # fmt: skip
    points: dict[str, Point] = {}
    n = len(lines[0])
    for s, (y, line) in enumerate(zip((FRONT, MID, wall), lines, strict=True)):
        for k, (x, _) in enumerate(line):
            x = min(max(x, x0), x1)
            points[f"{s}{k}"] = (x, y, _height(line, x) - 0.04)
    faces = [f"{s}{k} {s}{k + 1} {s + 1}{k + 1},{s}{k} {s + 1}{k + 1} {s + 1}{k}" for s in range(2) for k in range(n - 1)]  # noqa: E501  # fmt: skip
    w.mesh("white", (points, ",".join(faces)), FOOT)


def _front(w: _Wall) -> None:
    low, tall = LOW[0], TALL[0]
    f = _Wall("front")
    gaps = [
        f.shutter(-6.85, -5.72, 4.4, 6.5),
        f.pane(-5.5, -4.0, 5.75, 6.42, "wood", 0, False),
        f.shutter(-3.93, -3.0, 4.4, 6.5),
        f.doors(-1.35, 0.55, FOOT, 6.53),
        f.doors(3.48, 5.42, FOOT, 6.5),
    ]
    f.strip("green", -6.9, -2.95, 6.5, 6.62, 0.08)
    f.battens(-6.95, STEP, FOOT, lambda x: _height(low, x) - 0.1, [*gaps, (-6.9, -2.95, 6.5, 6.62)])
    f.battens(LEFT, -7.2, FOOT, lambda x: _height(low, x) - 0.1, [])
    gaps = [
        f.pane(7.03, 7.73, 7.97, 9.03),
        f.loft(8.4, 9.12, 7.0, 9.05),
        f.doors(8.05, 10.08, FOOT, 6.38),
        f.loft(13.3, 14.05, 6.95, 9.0),
        f.doors(12.85, 14.68, FOOT, 6.3),
    ]
    f.battens(STEP + 0.05, RIGHT, FOOT, lambda x: _height(tall, x) - 0.1, gaps)
    f.gables(low, 0.27)
    f.gables(tall, 0.27)
    for x, z in (low[2], low[4], low[6], (6.33, 7.6), (11.42, 9.53)):
        f.rainwater(x, z, FOOT)
    w.put(f, 0.0, (0.0, FRONT))


def _back(w: _Wall) -> None:
    """The gables over the lean-to, and the tall sheds' back with its door and hatch. Seen from
    behind, so x runs the other way."""
    low = tuple((-x, z) for x, z in reversed(LOW[2]))
    tall = tuple((-x, z) for x, z in reversed(TALL[2]))
    f = _Wall("low")
    f.battens(-1.55, -LEFT, 7.6, lambda x: _height(low, x) - 0.1, [])
    f.battens(-STEP, -1.7, FOOT, lambda x: _height(low, x) - 0.1, [])
    f.gables(low, 0.27)
    w.put(f, 180.0, (0.0, BACK))
    f = _Wall("tall")
    gaps = [f.doors(-14.3, -13.0, 4.6, 6.95), f.loft(-14.4, -12.95, 7.65, 9.6)]
    gaps += [f.shutter(-15.0, -14.34, 4.75, 6.9), f.shutter(-12.94, -12.2, 4.75, 6.9)]
    f.battens(-RIGHT, -STEP - 0.05, FOOT, lambda x: _height(tall, x) - 0.1, gaps)
    f.gables(tall, 0.22)
    f.rainwater(-11.2, 9.98, FOOT)
    w.put(f, 180.0, (0.0, BACK_TALL))


def _lean_to(w: _Wall) -> None:
    """The lean-to along the back of the low sheds, and its left end's sloping board."""
    x0, x1, y1 = LEFT, 1.65, 7.5
    z0, z1 = 7.79, 7.24
    w.m.prism("white", [(4.9, FOOT), (LEAN, FOOT), (LEAN, 7.24), (4.9, 7.74)], "x", x0, x1)
    _sheet(w.m, "roof", [(x0 - 0.1, 5.0, z0), (x1 + 0.1, 5.0, z0), (x1 + 0.1, y1, z1), (x0 - 0.1, y1, z1)], 0.05)  # noqa: E501  # fmt: skip
    w.box("green", x0 - 0.1, x1 + 0.1, y1, y1 + 0.1, z1 - 0.13, z1 - 0.02)
    for x in (x0 - 0.13, x1 + 0.1):
        w.m.prism("green", [(5.0, z0 - 0.17), (y1, z1 - 0.17), (y1, z1 + 0.03), (5.0, z0 + 0.03)], "x", x, x + 0.03)  # noqa: E501  # fmt: skip
    f = _Wall("back")
    gaps = [
        f.pane(9.05, 10.58, 6.38, 6.92),
        f.shutter(8.2, 8.95, 6.32, 6.95),
        f.shutter(10.68, 11.4, 6.32, 6.95),
    ]
    f.battens(-x1, -x0, FOOT, lambda _: 7.15, gaps)
    w.put(f, 180.0, (0.0, LEAN))
    f = _Wall("end")
    f.battens(BACK, LEAN, FOOT, lambda y: 8.95 - 0.227 * y - 0.1, [])
    w.put(f, 90.0, (x1, 0.0))


def _ends(w: _Wall) -> None:
    """The cafe's side with its awning, the right end, and the tall sheds' wall over the roofs."""
    f = _Wall("cafe")  # seen from the left: x is -y
    f.strip("white", -0.93, 0.83, 4.85, 6.95, 0.05)
    for a in (-0.78, 0.13):
        f.strip("glass", a, a + 0.6, 5.8, 6.8, 0.06)
    gaps = [
        (-0.93, 0.83, 4.85, 6.95),
        f.pane(-3.33, -2.5, 6.25, 6.95),
        f.shutter(-2.4, -1.95, 6.2, 6.95),
        f.shutter(-1.8, -0.97, 4.85, 6.95),
        f.shutter(1.53, 2.47, 4.7, 6.9),
    ]
    f.battens(-LEAN, -5.1, FOOT, lambda x: 8.95 + 0.227 * x - 0.15, gaps)
    f.battens(-5.1, -FRONT, FOOT, lambda x: 7.56 - 0.016 * x, gaps)
    f.bar("green", (-5.1, 7.61), (4.65, 7.46), 0.05, 0.24, -0.1)
    w.put(f, -90.0, (LEFT, 0.0))
    w.m.prism("awning", [(LEFT, 7.0), (LEFT, 7.47), (-13.1, 7.08), (-13.1, 6.95), (-13.05, 6.95)], "y", -1.9, 3.85)  # noqa: E501  # fmt: skip
    f = _Wall("right")  # seen from the right: x is y
    gaps = [
        f.pane(-1.25, 1.0, 8.05, 9.1, "green", 2),
        f.pane(0.85, 1.65, 5.45, 6.6, "green", 0, False),
        f.shutter(0.3, 0.76, 5.4, 6.65),
        f.shutter(1.74, 2.2, 5.4, 6.65),
    ]
    f.battens(FRONT, BACK_TALL, FOOT, lambda y: 9.6 + 0.045 * (y - FRONT), gaps)
    w.put(f, 90.0, (RIGHT, 0.0))
    f = _Wall("over")
    f.battens(-BACK_TALL, -FRONT, 7.5, lambda y: 9.3 + 0.055 * (-y - FRONT), [])
    w.put(f, -90.0, (STEP, 0.0))


def _rail(w: _Wall, a: tuple[float, float], b: tuple[float, float]) -> None:
    """A piece of the terrace's edge between two posts: a boarded railing with a cross on it."""
    d = math.hypot(b[0] - a[0], b[1] - a[1])
    f = _Wall("rail")
    f.box("door", 0.0, d, 0.0, 0.05, 4.55, 5.35)
    for z in (4.62, 5.3):
        f.box("green", 0.0, d, -0.04, 0.08, z - 0.06, z + 0.06)
    for p, q in (((0.15, 4.7), (d - 0.15, 5.22)), ((0.15, 5.22), (d - 0.15, 4.7))):
        f.bar("green", p, q, 0.05, 0.03, 0.02)
    f.box("green", -0.08, 0.08, -0.08, 0.08, FOOT, 7.7)
    w.put(f, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), a)


def _terrace(w: _Wall) -> None:
    """The cafe's terrace by the river, under a striped canopy with upright sides."""
    x0, x1, bend, y0, y1, yb = -16.5, -7.1, -10.6, -9.75, -8.35, -4.9
    n = 20

    def front(x: float) -> float:
        return y0 if x <= bend else y0 + (y1 - y0) * (x - bend) / (x1 - bend)

    plan = [(x0, y0), (bend, y0), (x1, y1), (x1, FRONT), (x0, FRONT)]
    w.upright("gap", plan, FOOT - 0.3, 4.45)
    w.upright("floor", [(x + 0.03 * (1 if x < -12 else -1), y + 0.04) for x, y in plan], 4.4, 4.55)
    xs = [x0 + (x1 - x0) * k / n for k in range(n + 1)]
    for k, (a, b) in enumerate(pairwise(xs)):
        m = "awning" if k % 2 else "cloth"
        w.upright(m, [(a, front(a)), (b, front(b)), (b, yb), (a, yb)], 7.73, 7.79)
        w.upright(m, [(a, front(a) - 0.03), (b, front(b) - 0.03), (b, front(b) + 0.02), (a, front(a) + 0.02)], 6.52, 7.795)  # noqa: E501  # fmt: skip
        if b < LEFT + 0.1:
            w.box(m, a, b, yb - 0.02, yb + 0.03, 6.52, 7.795)
    for x, lo, c in ((x0, y0, 11), (x1, y1, 8)):
        for k in range(c):
            a, b = (lo + (yb - lo) * (k + j) / c for j in (0, 1))
            w.box("awning" if k % 2 else "cloth", x - 0.03, x + 0.03, a, b, 6.52, 7.795)
    line = [(x0, yb), (x0, -7.3), (x0, y0), (-13.55, y0), (bend, y0), (-8.85, front(-8.85)), (x1, y1), (x1, -6.4), (x1, FRONT - 0.1)]  # noqa: E501  # fmt: skip
    inside = [(min(max(x, x0 + 0.12), x1 - 0.12), y + (0.12 if y < -5 else -0.1)) for x, y in line]
    for start, end in pairwise(inside):
        _rail(w, start, end)
    for x in (-14.2, -12.05):
        w.box("green", x - 0.08, x + 0.08, yb - 0.18, yb - 0.02, 4.5, 7.7)


def _masts(w: _Wall) -> None:
    w.m.rod("mast", (1.8, -4.85, FOOT), (1.8, -4.85, 11.6), 0.1, 0.085, 8)
    w.m.rod("mast", (1.8, -4.85, 11.6), (1.8, -4.85, 17.9), 0.06, 0.03, 6)
    w.m.rod("mast", (0.6, -4.85, 11.6), (3.1, -4.85, 11.6), 0.03, 0.03, 4)
    w.m.rod("mast", (2.05, 4.4, 7.6), (2.05, 4.4, 17.2), 0.05, 0.025, 6)
    fan = [(-2.65, 8.95), (-2.65, 7.5), (-3.25, 7.5), (-3.25, 9.1), (-3.08, 9.42), (-2.72, 9.58), (-2.38, 9.46), (-2.15, 9.15), (-2.15, 8.85)]  # noqa: E501  # fmt: skip
    w.m.prism("green", fan, "y", -0.1, 0.75)


def build() -> Model:
    w = _Wall("antigua_boat_sheds")
    _roofs(w, LOW, EDGE_LOW, BACK, LEFT, STEP)
    _roofs(w, TALL, EDGE_TALL, BACK_TALL, STEP, RIGHT)
    _front(w)
    _back(w)
    _lean_to(w)
    _ends(w)
    _terrace(w)
    _masts(w)
    return w.m.placed(TURN, CENTRE, DATUM)
