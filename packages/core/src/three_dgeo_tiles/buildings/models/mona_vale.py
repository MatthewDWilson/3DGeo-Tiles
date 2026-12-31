# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mona Vale homestead, Christchurch (Joseph Clarkson Maddison, 1899 to 1900), built as Karewa.
The record beside this file (``mona_vale.json``) gives the sources, the rights and the position.

Built in the house's own axes: x runs along the garden front, to the right (west) as seen from
the garden, from the middle of the balcony. y runs back (south) from the front's upper wall.
Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2021, after the repairs of 2016): every roof, the chimneys, the
carriage porch and the low parts on the east.

**Measured in photographs** of about 1900 to 2020, with their cameras worked out from LiDAR: the
garden front, the entrance side and the west side.

**Simplified or left out:** the leaded panes, the teeth of the ridge tiles, the lamps, the pipes,
the ropes and the fire stair are left out, and the railings have a simpler pattern. No open
photograph shows the east side, so it has no windows. The wing's south gable has the timbers of
the 1900s photograph, taken when that gable stood about 5 m further north.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, rect, span

#: The lawn and the drive, which are height 0 in the finished model.
DATUM = 9.8
FOOT = 9.3
#: The way the garden front runs (degrees from east, anticlockwise).
TURN = 155.0

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "tile": ("#b5603f", 0.8),
    "ridge": ("#a9573c", 0.8),
    "brick": ("#a34d38", 0.85),
    "arch": ("#b45a40", 0.85),
    "stucco": ("#e0d3a6", 0.85),
    "timber": ("#454b51", 0.65),
    "cornice": ("#33373b", 0.6),
    "cove": ("#25282a", 0.8),
    "yellow cove": ("#a08a54", 0.8),
    "maroon": ("#4c3539", 0.6),
    "glass": ("#2b3038", 0.2),
    "stone": ("#dedad0", 0.7),
    "white": ("#e6e4dc", 0.65),
    "shade": ("#2c2523", 0.9),
    "roofing": ("#8f9092", 0.7),
    "render": ("#d9cda6", 0.85),
    "paving": ("#a39f98", 0.9),
}

#: The gabled roofs: ridge, its height, fall per metre, half the width at the eaves.
Roof = tuple[float, float, float, float]
EAST: Roof = (-5.65, 19.62, 0.945, 3.68)
WEST: Roof = (5.45, 19.64, 0.945, 3.72)
BALCONY: Roof = (0.0, 17.84, 1.0, 1.82)
HALL: Roof = (-0.05, 19.92, 0.945, 3.42)
WING: Roof = (-5.8, 19.08, 0.93, 3.66)
#: These two run along x.
WEST_GABLE: Roof = (5.83, 18.75, 0.84, 2.85)
EAST_GABLE: Roof = (15.33, 19.0, 0.95, 3.52)
#: The floor between the storeys: the foot and the top of the cornice round it.
FLOOR = (13.52, 13.92)
#: Where the brick ends and the stucco begins, behind that cornice.
JOINT = 13.7
#: The lines of the walls: the entrance side's west gable, the hall's gable, the wing's end.
ENTRY, HALL_WALL, END = 13.33, 14.58, 23.33
WEST_SIDE = 8.6


class _House(Boarded):
    """Adds the parts of this house. Every piece of a wall stands on its line y = 0."""

    def post(self, x: float, z0: float, z1: float, half: float = 0.065) -> None:
        self.strip("timber", x - half, x + half, z0, z1, 0.04, 0.05)

    def brace(self, a: tuple[float, float], b: tuple[float, float], half: float = 0.055) -> None:
        self.bar("timber", *((a, b) if a[0] < b[0] else (b, a)), half, 0.035, 0.05)

    def cornice(self, x0: float, x1: float) -> None:
        """The moulded timber band between the storeys."""
        self.box("cornice", x0, x1, -0.12, 0.1, FLOOR[0], 13.68)
        self.box("cornice", x0 - 0.06, x1 + 0.06, -0.24, 0.1, 13.64, 13.8)
        self.box("cornice", x0 - 0.1, x1 + 0.1, -0.32, 0.1, 13.78, FLOOR[1])

    # -- roofs --------------------------------------------------------------------------

    def roof(self, axis: str, roof: Roof, lo: float, hi: float, *eaves: tuple[int, float, float]) -> None:  # noqa: E501  # fmt: skip
        """The two slopes of a gabled roof and the tiles along its ridge. ``eaves`` are the
        stretches with a gutter, as (side, from, to)."""
        c, ridge, fall, half = roof
        low = ridge - fall * half
        for s in (-1, 1):
            self.m.prism("tile", [(c, ridge), (c + s * half, low), (c + s * half, low - 0.1), (c, ridge - 0.16)], axis, lo, hi)  # noqa: E501  # fmt: skip
        for s, p, q in eaves:
            a, b = span(c + s * (half - 0.02), c + s * (half + 0.08))
            self.m.prism("cornice", rect((b - a) / 2, low - 0.14, low - 0.02, (a + b) / 2), axis, p, q)  # noqa: E501  # fmt: skip
        self.m.prism("ridge", [(c - 0.12, ridge - 0.1), (c + 0.12, ridge - 0.1), (c, ridge + 0.1)], axis, lo + 0.05, hi - 0.05)  # noqa: E501  # fmt: skip

    def verge(self, roof: Roof, over: float, tip: bool = True, colour: str = "timber") -> None:
        """The boards along the edges of a gable, ``over`` in front of the wall, and a finial."""
        c, ridge, fall, half = roof
        low, deep = ridge - fall * half, 0.33
        for s in (-1, 1):
            foot = [(c + s * half, low - 0.02), (c, ridge - 0.02)]
            self.m.prism(colour, [*foot, (c, ridge - deep * 1.38), (c + s * (half - 0.3 * deep), low - 0.75 * deep)], "y", -over, 0.12 - over)  # noqa: E501  # fmt: skip
            self.m.prism("cornice", [*foot, (c, ridge - 0.16), (c + s * half, low - 0.14)], "y", -over - 0.05, 0.05 - over)  # noqa: E501  # fmt: skip
        if tip:
            top = Model("finial")
            top.turned("ridge", [(0.11, ridge - 0.1), (0.09, ridge + 0.12), (0.045, ridge + 0.2), (0.06, ridge + 0.38), (0.1, ridge + 0.46), (0.06, ridge + 0.55), (0.0, ridge + 0.58)], 6)  # noqa: E501  # fmt: skip
            self.put_model(top, 0.0, (c, 0.05 - over))

    def gable(self, roof: Roof, tie: float, plate: float, out: float, studs: tuple[int, float], cove: str = "cove", face: str = "stucco") -> None:  # noqa: E501  # fmt: skip
        """The half-timbered triangle of a gable. It stands ``out`` in front of the wall, on a
        beam at height ``tie``, with a cove from there back to the wall at height ``plate``."""
        c, ridge, fall, _ = roof
        half = (ridge - tie) / fall - 0.12
        top = ridge - 0.12 * fall
        self.m.prism(face, [(c - half, tie), (c + half, tie), (c, top - 0.02)], "y", -out, 0.3)
        e = half - 0.1
        self.box("timber", c - e, c + e, -out - 0.06, 0.1, tie - 0.13, tie + 0.13)
        reach = half + 0.05
        self.m.prism(cove, [(0.0, plate), (0.2, plate), (0.2, tie - 0.1), (0.02 - out, tie - 0.1)], "x", c - reach, c + reach)  # noqa: E501  # fmt: skip
        self.box("timber", c - reach, c + reach, -0.06, 0.1, plate - 0.07, plate + 0.05)
        f = _House("studs")
        n, step = studs
        for k in range(-n, n + 1):
            head = top - fall * abs(k * step) - 0.3
            if head > tie + 0.3:
                f.post(c + k * step, tie + 0.1, head, 0.05)
        self.put(f, 0.0, (0.0, -out))

    def collar(self, roof: Roof, z: float, tie: float, out: float) -> None:
        """The upper beam and the slanting timbers in the garden front's two gables."""
        c, ridge, fall, _ = roof
        half = (ridge - z) / fall - 0.3
        f = _House("collar")
        f.strip("timber", c - half, c + half, z - 0.05, z + 0.05, 0.05, 0.05)
        for s in (-1, 1):
            f.brace((c + s * 0.1, tie + 0.12), (c + s * (half + 0.18), z - 0.12))
            f.brace((c, z + 0.05), (c + s * 0.3, z + 0.4))
        self.put(f, 0.0, (0.0, -out))

    # -- windows ------------------------------------------------------------------------

    def broad(self, c: float) -> None:
        """An upper window of the garden front: a broad pane between two narrow lights, and
        a row of four pointed timbers under it."""
        a, b, lo, hi = c - 1.42, c + 1.42, 14.34, 16.12
        self.strip("maroon", a, b, lo, hi, 0.07)
        self.strip("glass", c - 0.62, c + 0.62, lo + 0.14, hi - 0.13, 0.085)
        for s in (-1, 1):
            p, q = span(c + s * 0.74, c + s * 1.31)
            self.strip("glass", p, q, lo + 0.14, 15.48, 0.085)
            self.strip("glass", p, q, 15.6, hi - 0.13, 0.085)
        w = (b - a) / 4
        for k in range(4):
            x = a + (k + 0.5) * w
            self.brace((x - w / 2 + 0.03, FLOOR[1]), (x - 0.06, lo - 0.03), 0.06)
            self.brace((x + 0.06, lo - 0.03), (x + w / 2 - 0.03, FLOOR[1]), 0.06)
        for k in range(5):
            self.post(a + k * w, FLOOR[1], lo + 0.02, 0.045)

    def shop(self, c: float, half: float) -> None:
        """A ground-floor window of the garden front: three small lights over a broad pane."""
        lo, hi = 11.22, 13.2
        self.flat("arch", [(-half - 0.05, hi), (half + 0.05, hi), (half + 0.22, FLOOR[0] - 0.02), (-half - 0.22, FLOOR[0] - 0.02)], c, 0.015)  # noqa: E501  # fmt: skip
        self.strip("timber", c - half, c + half, lo, hi, 0.02)
        self.strip("glass", c - half + 0.07, c + half - 0.07, lo + 0.08, 12.58, 0.035)
        w = (2 * half - 0.1) / 3
        for k in range(3):
            x = c - half + 0.05 + (k + 0.5) * w
            self.strip("glass", x - w / 2 + 0.05, x + w / 2 - 0.05, 12.72, hi - 0.08, 0.035)
        self.box("stone", c - half - 0.1, c + half + 0.1, -0.1, 0.1, lo - 0.28, lo)

    def slit(self, x: float, half: float, z0: float, z1: float, frame: str = "timber") -> None:
        """A narrow window."""
        self.strip(frame, x - half - 0.06, x + half + 0.06, z0 - 0.06, z1 + 0.06, 0.05)
        self.strip("glass", x - half, x + half, z0, z1, 0.065)

    # -- railings and arches ----------------------------------------------------------------

    def railing(self, x0: float, x1: float, z0: float, z1: float, colour: str, mid: str) -> None:
        """A railing of short bars at right angles to each other, between two rails."""
        self.box(mid, x0, x1, -0.04, 0.04, z1 - 0.08, z1)
        self.box(mid, x0, x1, -0.03, 0.03, z0, z0 + 0.06)
        n = max(1, round((x1 - x0) / 0.62))
        w, h = (x1 - x0) / n, z1 - z0 - 0.14
        lo = z0 + 0.06

        def stick(a: float, b: float, c: float, d: float) -> None:
            self.box(colour, a, b, -0.02, 0.02, c, d)

        for k in range(n):
            a = x0 + k * w
            stick(a + 0.25 * w - 0.022, a + 0.25 * w + 0.022, lo, lo + 0.62 * h)
            stick(a + 0.75 * w - 0.022, a + 0.75 * w + 0.022, lo + 0.38 * h, lo + h)
            stick(a, a + 0.75 * w, lo + 0.62 * h, lo + 0.62 * h + 0.045)
            stick(a + 0.25 * w, a + w, lo + 0.34 * h, lo + 0.34 * h + 0.045)

    def arcade(self, x0: float, x1: float, arches: tuple[tuple[float, float, float, float], ...], back: float) -> None:  # noqa: E501  # fmt: skip
        """A brick wall with round openings, each as (middle, half width, spring, rise)."""
        at = x0
        for c, half, spring, rise in arches:
            self.box("brick", at, c - half, 0.0, back, FOOT, FLOOR[0] + 0.1)
            at = c + half
            n = 10
            curve = [(c - half * math.cos(math.pi * k / n), spring + rise * math.sin(math.pi * k / n)) for k in range(n + 1)]  # noqa: E501  # fmt: skip
            ring = [(c - (half + 0.27) * math.cos(math.pi * k / n), spring + (rise + 0.25) * math.sin(math.pi * k / n)) for k in range(n + 1)]  # noqa: E501  # fmt: skip
            for (a, p), (b, q) in pairwise(curve):
                self.m.prism("brick", [(a, FLOOR[0] + 0.1), (b, FLOOR[0] + 0.1), (b, q), (a, p)], "y", 0.0, back)  # noqa: E501  # fmt: skip
            for k in range(n):
                self.m.prism("arch", [curve[k], curve[k + 1], ring[k + 1], ring[k]], "y", -0.02, 0.1)  # noqa: E501  # fmt: skip
        self.box("brick", at, x1, 0.0, back, FOOT, FLOOR[0] + 0.1)

    def cap(self, x0: float, x1: float, back: float, z0: float = 12.28, z1: float = 12.6) -> None:
        """The white stone band at the springing of an arch."""
        self.box("stone", x0 - 0.05, x1 + 0.05, -0.05, back, z0, z1 - 0.1)
        self.box("stone", x0 - 0.1, x1 + 0.1, -0.1, back + 0.05, z1 - 0.12, z1)

    def chimney(self, at: tuple[float, float], shafts: tuple[tuple[float, float], ...], foot: float, base: float, top: float) -> None:  # noqa: E501  # fmt: skip
        """Square brick shafts set cornerwise in a row on a plain base, with stepped heads."""

        def corners(x: float, y: float, r: float) -> list[tuple[float, float]]:
            return [(x + r, y), (x, y + r), (x - r, y), (x, y - r)]

        xs, ys = [x for x, _ in shafts], [y for _, y in shafts]
        self.box("brick", at[0] + min(xs) - 0.4, at[0] + max(xs) + 0.4, at[1] + min(ys) - 0.4, at[1] + max(ys) + 0.4, foot, base)  # noqa: E501  # fmt: skip
        for u, v in shafts:
            x, y = at[0] + u, at[1] + v
            self.upright("brick", corners(x, y, 0.43), base - 0.1, top - 0.5)
            for r, a, b in ((0.48, 1.05, 0.95), (0.49, 0.58, 0.4), (0.56, 0.42, 0.12), (0.5, 0.14, 0.0)):  # noqa: E501  # fmt: skip
                self.upright("brick", corners(x, y, r), top - a, top - b)


def build() -> Model:
    w = _House("mona_vale")
    _walls(w)
    _roofs(w)
    _garden_front(w)
    _balcony(w)
    _entrance_side(w)
    _west_side(w)
    _porch(w)
    _wing(w)
    _low_parts(w)
    _chimneys(w)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)


def _walls(w: _House) -> None:
    """The bodies of the blocks: brick below, stucco above. They run into one another."""
    east = [(-7.14, 0.0), (-3.4, 0.0), (-3.4, 13.0), (-8.45, 13.0), (-8.45, 1.31)]
    w.upright("brick", east, FOOT, JOINT)
    w.upright("stucco", east, JOINT, 16.4)
    w.upright("brick", [(3.4, 0.13), (7.6, 0.13), (WEST_SIDE, 1.13), (WEST_SIDE, ENTRY), (3.4, ENTRY)], FOOT, JOINT)  # noqa: E501  # fmt: skip
    w.box("stucco", 2.45, WEST_SIDE, 0.0, ENTRY, JOINT, 16.3)
    w.box("brick", 3.0, 10.0, 3.8, 8.75, FOOT, JOINT)
    w.box("stucco", 3.0, 10.0, 3.73, 8.53, JOINT, 16.5)
    w.box("brick", -2.05, 3.0, 9.0, HALL_WALL, FOOT, 17.0)
    w.box("brick", -9.0, -2.65, 12.9, END, FOOT, 13.25)
    w.box("stucco", -9.0, -2.65, 12.9, END, 13.25, 15.75)
    w.box("brick", -11.0, -5.8, 12.6, 18.3, FOOT, 13.25)
    w.box("stucco", -11.0, -5.8, 12.6, 18.3, 13.25, 15.7)
    # The walls inside the gables, up to the slopes.
    for fill, axis, roof, half, foot, lo, hi in (("stucco", "y", WEST, 3.1, 16.2, 0.0, ENTRY), ("stucco", "y", EAST, 2.2, 16.3, 0.0, 12.9), ("stucco", "x", WEST_GABLE, 2.0, 16.4, 6.0, 10.0), ("brick", "y", HALL, 2.8, 16.5, 9.0, HALL_WALL)):  # noqa: E501  # fmt: skip
        c, ridge, fall, _ = roof
        z = ridge - fall * half - 0.12
        w.m.prism(fill, [(c - half, foot), (c + half, foot), (c + half, z), (c, ridge - 0.14), (c - half, z)], axis, lo, hi)  # noqa: E501  # fmt: skip
    # The middle, behind the arches and the balcony.
    w.box("brick", -3.5, 3.5, 1.75, 9.5, FOOT, JOINT)
    w.box("stucco", -3.5, 2.6, 1.4, 9.5, JOINT, 16.85)


def _roofs(w: _House) -> None:
    w.roof("y", EAST, -0.62, 13.0, (-1, -0.5, 11.7))
    w.roof("y", WEST, -0.62, 13.93, (1, -0.5, 3.0), (1, 8.7, 13.8))
    w.roof("y", BALCONY, -0.4, 2.8)
    w.roof("y", HALL, 7.5, 15.18)
    w.roof("y", WING, 12.6, 23.68, (1, 14.7, 23.5), (-1, 19.8, 23.5))
    w.roof("x", WEST_GABLE, 5.6, 10.6, (-1, 8.9, 10.5), (1, 8.9, 10.5))
    w.roof("x", EAST_GABLE, -11.6, -6.0, (-1, -11.5, -9.4), (1, -11.5, -9.5))
    # The cross roof between the two long ones, with a short steep slope at each end.
    top, mid, front, foot = 20.66, 19.62, 17.06, 15.95
    y0, d, n, e = 6.58, 1.44, 5.0, 6.5
    points: dict[str, Point] = {
        "a": (4.65, y0, top), "b": (-4.85, y0, top),
        "c": (5.4, y0 - d, mid), "d": (5.4, y0 + d, mid),
        "e": (-5.6, y0 - d, mid), "f": (-5.6, y0 + d, mid),
        "g": (5.4, y0 - n, front), "h": (5.4, y0 + e, foot),
        "i": (-5.6, y0 - n, front), "j": (-5.6, y0 + e, foot),
    }  # fmt: skip
    w.mesh("tile", (points, "a b e,a e c,c e i,c i g,a b f,a f d,d f j,d j h,a c d,b e f"), 15.6)
    # Its foot over the balcony, down to where the three front gables meet.
    for fill, z in (("tile", 0.0), ("stucco", -0.08)):
        w.m.prism(fill, [(1.7, 17.14 + z), (0.1, 15.99 + z), (0.1, 15.91 + z), (1.7, 17.06 + z)], "x", -3.4, 2.5)  # noqa: E501  # fmt: skip
    w.m.prism("ridge", [(y0 - 0.12, top - 0.1), (y0 + 0.12, top - 0.1), (y0, top + 0.1)], "x", -4.85, 4.65)  # noqa: E501  # fmt: skip
    for s, x in ((-1, -4.8), (1, 4.6)):
        w.m.prism("ridge", [(x, top), (x + s * 0.12, top), (x + s * 0.2, top + 0.42), (x + s * 0.02, top + 0.42)], "y", y0 - 0.05, y0 + 0.05)  # noqa: E501  # fmt: skip


def _garden_front(w: _House) -> None:
    f = _House("upper floor")
    f.cornice(-7.14, 9.0)
    for roof, c, posts in ((EAST, -5.46, (-7.07, -3.47)), (WEST, 5.51, (2.52, 3.03, 3.56, 7.42, 7.98, 8.53))):  # noqa: E501  # fmt: skip
        f.gable(roof, 16.68, 16.18, 0.37, (5, 0.47))
        f.collar(roof, 18.15, 16.68, 0.37)
        f.verge(roof, 0.62)
        f.broad(c)
        for x in posts:
            f.post(x, FLOOR[1], 16.15, 0.075)
    f.brace((2.6, 16.1), (3.5, 14.0))
    f.brace((8.5, 15.9), (7.55, 14.0))
    w.put(f, 0.0, (0.0, 0.0))
    # The slanting corner on the left, on both floors.
    g = _House("corner")
    length = math.hypot(1.31, 1.31)
    g.cornice(0.0, length)
    for x in (0.08, 0.62, 1.2, length - 0.08):
        g.post(x, FLOOR[1], 16.3)
    g.strip("timber", 0.0, length, 14.66, 14.78, 0.04)
    g.slit(0.93, 0.24, 11.3, 13.05)
    w.put(g, -45.0, (-8.45, 1.31))
    side = _House("east side")
    side.cornice(-12.6, -1.25)
    w.put(side, -90.0, (-8.45, 0.0))
    # The ground floor stands a little behind the upper one.
    b = _House("ground floor")
    b.shop(5.52, 1.17)
    back = 0.45
    b.arcade(-3.45, 3.45, ((-2.5, 0.56, 12.6, 0.6), (0.08, 1.47, 12.6, 0.72), (2.76, 0.56, 12.6, 0.6)), back)  # noqa: E501  # fmt: skip
    for x0, x1 in ((-1.94, -1.39), (1.55, 2.2)):
        b.cap(x0, x1, back)
        b.box("brick", x0 - 0.05, x1 + 0.05, -0.05, back + 0.05, FOOT, 10.75)
    b.cap(-3.6, -3.06, 0.1)
    b.cap(3.32, 3.86, 0.1)
    b.strip("stone", 7.3, 7.6, 12.4, 12.6, 0.06)
    w.put(b, 0.0, (0.0, 0.13))
    e = _House("east window")
    e.shop(-5.24, 1.13)
    w.put(e, 0.0, (0.0, 0.0))
    # The square upper corner on the right hangs over the slanting one below.
    for x0, y0, x1, y1 in ((7.7, 0.25, 8.6, 0.12), (8.5, 1.0, 8.6, 0.12)):
        for (r, z), (q, v) in pairwise(((0.0, 12.55), (0.1, 13.0), (0.4, 13.35), (1.0, FLOOR[0]))):
            w.m.rod("timber", (x0 + (x1 - x0) * r, y0 + (y1 - y0) * r, z), (x0 + (x1 - x0) * q, y0 + (y1 - y0) * q, v), 0.09, 0.09, 4)  # noqa: E501  # fmt: skip
    w.box("cornice", 7.5, 8.95, 0.0, 1.4, FLOOR[0], FLOOR[0] + 0.1)
    # The terrace, with its low wall and the rounded bed before it.
    w.box("paving", -9.4, 9.1, -1.2, 0.5, FOOT, 10.15)
    w.upright("paving", [(-4.5, 0.4), (-4.5, -1.2), (-3.9, -4.0), (-2.4, -6.0), (2.2, -6.0), (3.9, -4.0), (5.1, -1.2), (5.1, 0.4)], FOOT, 10.2)  # noqa: E501  # fmt: skip
    w.box("paving", -3.4, 3.4, -0.3, 2.0, FOOT, 10.42)


def _balcony(w: _House) -> None:
    """The balcony over the arches: its floor, doors, posts, railing and open gable."""
    w.box("cornice", -3.4, 2.5, -0.1, 1.5, FLOOR[0], FLOOR[1] + 0.02)
    f = _House("balcony back")
    for x in (-3.3, -1.9, -1.4, 1.35, 1.75):
        f.post(x, FLOOR[1], 16.3)
    for x in (-0.55, 0.4):
        f.post(x, 15.85, 16.3)
    f.strip("timber", -1.05, 1.15, FLOOR[1], 15.85, 0.05)
    for s in (-1, 1):
        f.strip("glass", *span(0.05 + s * 0.06, 0.05 + s * 0.95), FLOOR[1] + 0.25, 15.7, 0.065)
    f.slit(-2.55, 0.36, 14.0, 15.85)
    f.slit(2.15, 0.28, 14.0, 15.85)
    w.put(f, 0.0, (0.0, 1.4))
    b = _House("loggia back")
    for x, half in ((0.08, 1.12), (-2.55, 0.42), (2.8, 0.42)):
        b.strip("timber", x - half - 0.08, x + half + 0.08, 10.42, 13.1, 0.05)
        b.strip("glass", x - half, x + half, 10.75 if half > 1 else 11.4, 13.0, 0.065)
    b.strip("timber", 0.02, 0.14, 10.42, 13.05, 0.08)
    w.put(b, 0.0, (0.0, 1.75))
    y = -0.12
    for x in (-1.32, 1.33):
        w.box("timber", x - 0.07, x + 0.07, y - 0.07, y + 0.07, FLOOR[1], 16.3)
        s = 1 if x < 0 else -1
        for (a, p), (c, q) in pairwise(((0.0, 15.0), (0.1, 15.5), (0.38, 15.88), (0.85, 16.08))):
            w.m.prism("timber", [(x + s * a, p), (x + s * c, q), (x + s * c, q + 0.2), (x + s * a, p + 0.26)], "y", y - 0.05, y + 0.05)  # noqa: E501  # fmt: skip
    r = _House("railing")
    for x0, x1 in ((-3.35, -1.39), (-1.25, 1.26), (1.4, 2.42)):
        r.railing(x0, x1, FLOOR[1] + 0.06, 14.72, "timber", "timber")
    w.put(r, 0.0, (0.0, y))
    c, ridge, fall, _ = BALCONY
    w.m.prism("stucco", [(c - 1.5, 16.15), (c + 1.5, 16.15), (c, ridge - 0.25)], "y", 0.35, 1.5)
    for z in (16.2, 16.9):
        half = (ridge - z) / fall - 0.15
        w.box("timber", c - half, c + half, y - 0.05, y + 0.05, z - 0.05, z + 0.05)
    w.box("timber", c - 0.05, c + 0.05, y - 0.04, y + 0.04, 16.2, ridge - 0.3)
    t = _House("truss")
    for s in (-1, 1):
        t.m.prism("timber", [(c, 16.22), (c + s * 0.6, 16.85), (c + s * 0.7, 16.85), (c + s * 0.1, 16.22)], "y", -0.04, 0.04)  # noqa: E501  # fmt: skip
        t.m.prism("timber", [(c, 16.92), (c + s * 0.3, 17.25), (c + s * 0.4, 17.25), (c + s * 0.1, 16.92)], "y", -0.04, 0.04)  # noqa: E501  # fmt: skip
    w.put(t, 0.0, (0.0, y))
    v = _House("balcony gable")
    v.verge(BALCONY, 0.4)
    w.put(v, 0.0, (0.0, 0.0))


def _entrance_side(w: _House) -> None:
    """The south side. In these pieces x is turned round: it runs to the east."""
    e = _House("end of the east roof")
    e.verge((-EAST[0], *EAST[1:]), 0.0, tip=False)
    w.put(e, 180.0, (0.0, 13.0))
    # The west gable, with its small bay window over two arches.
    f = _House("entrance gable")
    west: Roof = (-WEST[0], *WEST[1:])
    f.cornice(-WEST_SIDE, -3.0)
    f.gable(west, 17.38, 16.95, 0.35, (3, 0.44), "yellow cove")
    f.verge(west, 0.6)
    f.post(-8.52, FLOOR[1], 16.5)
    for x in (-8.05, -7.56, -7.04, -4.17, -3.66, -3.07):
        f.post(x, FLOOR[1], 16.9)
    f.brace((-8.0, 16.7), (-7.12, 14.0))
    f.brace((-3.15, 16.5), (-3.95, 14.0))
    c = -5.55
    plan = [(-0.98, 0.2), (-0.98, 0.0), (-0.62, -0.42), (0.62, -0.42), (0.98, 0.0), (0.98, 0.2)]
    b = _House("bay window")
    b.upright("timber", plan, 14.45, 16.1)
    b.upright("timber", [(x * 1.14, y * 1.25 if y < 0 else y) for x, y in plan], 16.02, 16.16)
    points: dict[str, Point] = {
        "a": (-1.12, 0.1, 16.16), "b": (-0.71, -0.52, 16.16), "c": (0.71, -0.52, 16.16),
        "d": (1.12, 0.1, 16.16), "e": (0.0, 0.1, 16.8), "f": (0.0, -0.05, 16.8),
    }  # fmt: skip
    b.mesh("timber", (points, "a b f,b c f,c d f,a f e,f d e"), 16.1)
    for x in (-0.28, 0.28):
        b.strip("yellow cove", x - 0.25, x + 0.25, 14.6, 15.95, 0.435, 0.0)
        b.strip("glass", x - 0.2, x + 0.2, 14.66, 15.9, 0.45, 0.0)
    for turn, at in ((-49.4, (-0.98, 0.0)), (49.4, (0.62, -0.42))):
        s = _House("side light")
        s.strip("yellow cove", 0.08, 0.47, 14.6, 15.95, 0.015)
        s.strip("glass", 0.13, 0.42, 14.66, 15.9, 0.03)
        b.put(s, turn, at)
    for k, (g, z0, z1) in enumerate(((0.98, 14.3, 14.5), (0.85, 14.14, 14.32), (0.62, 14.0, 14.16))):  # noqa: E501  # fmt: skip
        b.upright("stucco", [(x * g, y * g - 0.01 * k if y < 0 else y) for x, y in plan], z0, z1)
    f.put(b, 0.0, (c, 0.0))
    for x, half in ((-6.6, 0.84), (-4.45, 0.74)):
        n = 10
        ring = [(math.cos(math.pi * k / n), math.sin(math.pi * k / n)) for k in range(n + 1)]
        f.flat("arch", [(-half - 0.25, 12.15), (half + 0.25, 12.15), *(((half + 0.25) * p, 12.15 + (half + 0.25) * q) for p, q in ring[1:-1])], x, 0.015)  # noqa: E501  # fmt: skip
        f.flat("shade", [(-half, 10.2), (half, 10.2), *((half * p, 12.15 + half * q) for p, q in ring)], x, 0.03)  # noqa: E501  # fmt: skip
    f.strip("brick", -5.2, -3.7, FOOT, 11.25, 0.04)
    for k in range(3):
        f.strip("glass", -5.05 + 0.42 * k, -4.69 + 0.42 * k, 11.35, 12.1, 0.045)
    for x0, x1 in ((-8.55, -7.5), (-5.72, -5.24), (-3.66, -3.1)):
        f.cap(x0, x1, 0.1, 11.88, 12.2)
    f.box("paving", -8.2, -3.6, -0.9, 0.1, FOOT, 9.95)
    f.box("paving", -7.9, -4.0, -0.5, 0.1, FOOT, 10.08)
    w.put(f, 180.0, (0.0, ENTRY))
    # The hall's gable, of brick, with a tall window.
    h = _House("hall gable")
    hall: Roof = (-HALL[0], *HALL[1:])
    h.gable(hall, 17.42, 17.0, 0.42, (4, 0.5), "yellow cove")
    h.verge(hall, 0.6)
    x = -0.15
    h.flat("arch", [(-1.14, 15.95), (1.14, 15.95), (1.32, 16.35), (-1.32, 16.35)], x, 0.015)
    h.strip("timber", x - 1.12, x + 1.12, 13.05, 15.95, 0.03)
    for k in (-1, 0, 1):
        h.strip("glass", x + 0.71 * k - 0.29, x + 0.71 * k + 0.29, 13.16, 15.2, 0.045)
        h.strip("glass", x + 0.71 * k - 0.29, x + 0.71 * k + 0.29, 15.34, 15.86, 0.045)
    h.box("stone", x - 1.38, x + 1.38, -0.14, 0.1, 12.78, 13.05)
    for u in (-2.62, 1.75):
        h.strip("stone", u - 0.12, u + 0.12, 15.9, 16.08, 0.04)
    w.put(h, 180.0, (0.0, HALL_WALL))


def _west_side(w: _House) -> None:
    f = _House("west gable")
    west: Roof = WEST_GABLE
    f.gable(west, 16.86, 16.4, 0.3, (0, 1.0), "yellow cove", "white")
    f.verge(west, 0.6, colour="white")
    f.cornice(3.73, 8.53)
    for x in (3.8, 4.35, 5.4, 5.83, 6.3, 7.35, 7.9, 8.46):
        f.post(x, FLOOR[1], 16.35)
    f.slit(4.85, 0.16, 14.5, 15.8)
    f.slit(7.62, 0.16, 14.5, 15.8)
    for s in (-1, 1):
        f.bar("timber", *((5.83, 17.0), (5.83 + 0.55, 17.75))[::1] if s > 0 else ((5.83 - 0.55, 17.75), (5.83, 17.0)), 0.04, 0.335, -0.25)  # noqa: E501  # fmt: skip
        g = _House("window")
        g.slit(5.83 + s * 1.42, 0.17, 11.26, 12.88)
        g.strip("stone", 5.83 + s * 1.42 - 0.3, 5.83 + s * 1.42 + 0.3, 11.0, 11.18, 0.06)
        f.put(g, 0.0, (0.0, 0.0))
    w.put(f, 90.0, (10.0, 0.0))
    # The west wall north and south of that gable.
    g = _House("west wall")
    for x0, x1 in ((0.1, 3.7), (8.6, ENTRY - 0.05)):
        n = max(2, round((x1 - x0) / 0.55))
        for k in range(n + 1):
            g.post(x0 + (x1 - x0) * k / n, FLOOR[1], 16.1)
    g.cornice(0.0, 3.73)
    c = 11.85
    g.flat("arch", [(-1.55, 12.2), (1.55, 12.2), *((1.55 * math.cos(math.pi * k / 10), 12.2 + 1.2 * math.sin(math.pi * k / 10)) for k in range(1, 10))], c, 0.015)  # noqa: E501  # fmt: skip
    g.flat("shade", [(-1.3, 10.2), (1.3, 10.2), *((1.3 * math.cos(math.pi * k / 10), 12.2 + 0.95 * math.sin(math.pi * k / 10)) for k in range(11))], c, 0.03)  # noqa: E501  # fmt: skip
    g.cap(9.9, 10.5, 0.1, 11.88, 12.2)
    w.put(g, 90.0, (WEST_SIDE, 0.0))
    # The low roof between the gable and the porch's deck.
    w.box("stucco", 8.5, 9.95, 8.6, 12.6, FLOOR[0], 14.95)
    w.m.prism("stucco", [(8.5, 14.9), (9.95, 14.9), (8.5, 16.15)], "y", 8.6, 12.6)
    w.m.prism("tile", [(8.5, 16.4), (10.3, 14.95), (10.3, 14.85), (8.5, 16.28)], "y", 8.5, 12.75)
    panel = _House("panel")
    for x, z in ((-9.85, 15.0), (-9.4, 15.4), (-8.95, 15.8)):
        panel.post(x, FLOOR[1], z)
    panel.bar("timber", (-10.3, 14.85), (-8.62, 16.2), 0.1, 0.17, 0.0)
    w.put(panel, 180.0, (0.0, 12.6))


def _porch(w: _House) -> None:
    """The carriage porch: brick piers, a flat roof that is a balcony, and its railing."""
    x0, x1, y0, y1 = 8.5, 12.62, 7.65, 13.36
    w.box("cornice", x0, x1, y0, y1, 13.15, 13.55)
    for grow, a, b in ((0.03, 13.5, 13.66), (0.08, 13.62, 13.8), (0.14, 13.78, 13.9)):
        w.box("cornice", x0, x1 + grow, y0 - grow, y1 + grow, a, b)
    w.box("roofing", x0, x1, y0, y1, 13.85, FLOOR[1])
    for y in (y0 + 0.42, (y0 + y1) / 2, y1 - 0.42):
        x = x1 - 0.42
        w.box("brick", x - 0.36, x + 0.36, y - 0.36, y + 0.36, FOOT, 13.2)
        w.box("stone", x - 0.42, x + 0.42, y - 0.42, y + 0.42, 11.7, 11.92)
        w.box("stone", x - 0.48, x + 0.48, y - 0.48, y + 0.48, 11.9, 12.03)
        w.box("stone", x - 0.42, x + 0.42, y - 0.42, y + 0.42, FOOT, 10.25)
    for turn, at, length in ((180.0, (x1 - 0.05, y1 - 0.05), x1 - WEST_SIDE), (90.0, (x1 - 0.05, y0 + 0.05), y1 - y0 - 0.1), (0.0, (10.0, y0 + 0.05), x1 - 10.05)):  # noqa: E501  # fmt: skip
        r = _House("railing")
        r.railing(0.0, length, FLOOR[1] + 0.06, 14.76, "white", "timber")
        w.put(r, turn, at)
    for x, y in ((x1, y1), (x1, y0), (x1, (y0 + y1) / 2)):
        s = 0.05 if y > 10 else -0.05
        w.box("timber", x - 0.14, x + 0.04, y - s - 0.09, y - s + 0.09, 13.85, 15.02)


def _wing(w: _House) -> None:
    """The wing at the back: its west side and its south gable, and the gable on the east."""
    f = _House("wing, west side")
    n = 15
    for k in range(n + 1):
        f.post(HALL_WALL + 0.08 + (END - HALL_WALL - 0.16) * k / n, 13.3, 15.75, 0.05)
    f.strip("timber", HALL_WALL, END, 13.2, 13.36, 0.05)
    w.put(f, 90.0, (-2.65, 0.0))
    g = _House("wing, south gable")
    wing: Roof = (-WING[0], *WING[1:])
    c, ridge, fall, half = wing
    g.m.prism("stucco", [(c - 3.2, 15.7), (c + 3.2, 15.7), (c, ridge - 0.15)], "y", 0.0, 0.5)
    for k in range(-6, 7):
        x = c + 0.47 * k
        g.post(x, 13.36, 15.98, 0.05)
        head = ridge - fall * abs(x - c) - 0.45
        if head > 16.4:
            g.post(x, 16.2, head, 0.05)
    g.strip("timber", c - 3.15, c + 3.15, 13.2, 13.36, 0.05)
    g.strip("timber", c - half + 0.65, c + half - 0.65, 15.96, 16.2, 0.06)
    g.strip("timber", c - 1.0, c + 1.0, 17.7, 17.82, 0.05)
    for s in (-1, 1):
        g.brace((c + s * 0.1, 16.2), (c + s * 1.05, 17.45))
        g.post(c + s * 3.1, 13.36, 15.7)
    g.strip("timber", c - 2.7, c - 1.02, 14.24, 15.5, 0.055)
    for x in (c - 2.27, c - 1.45):
        g.strip("glass", x - 0.36, x + 0.36, 14.32, 15.42, 0.07)
    g.verge(wing, 0.35, tip=False)
    w.put(g, 180.0, (0.0, END))
    e = _House("east gable")
    east: Roof = (-EAST_GABLE[0], *EAST_GABLE[1:])
    c, ridge, fall, _ = east
    e.m.prism("stucco", [(c - 3.0, 15.6), (c + 3.0, 15.6), (c, ridge - 0.15)], "y", 0.0, 0.5)
    e.verge(east, 0.6, tip=False)
    w.put(e, -90.0, (-11.0, 0.0))
    s_ = _House("east gable, south side")
    for x in (9.15, 9.6, 10.05, 10.5, 10.93):
        s_.post(x, 13.3, 15.6, 0.05)
    w.put(s_, 180.0, (0.0, 18.3))
    # A flat-topped piece in the corner between the wing and the east gable.
    w.box("render", -10.75, -7.8, 17.4, 19.75, 13.2, 16.8)
    w.box("roofing", -10.8, -7.75, 17.4, 19.8, 16.78, 16.94)


def _low_parts(w: _House) -> None:
    """The low roofs on the east and beside the wing, which only the LiDAR shows."""
    w.box("brick", -2.7, -1.0, HALL_WALL - 0.1, 22.3, FOOT, 13.05)
    w.box("roofing", -2.7, -0.9, HALL_WALL - 0.1, 22.4, 13.03, 13.2)
    w.box("render", -16.55, -10.9, 12.7, 20.8, FOOT, 13.4)
    w.box("roofing", -16.65, -10.9, 12.6, 20.9, 13.38, 13.54)
    w.m.prism("render", [(-9.0, FOOT), (-15.2, FOOT), (-15.2, 12.55), (-9.0, 13.1)], "y", 20.8, 23.7)  # noqa: E501  # fmt: skip
    w.m.prism("roofing", [(-9.0, 13.24), (-15.3, 12.68), (-15.3, 12.55), (-9.0, 13.1)], "y", 20.8, 23.8)  # noqa: E501  # fmt: skip
    # A low block with a tiled roof, hipped at its north end.
    x, y0, y1 = -12.3, 23.6, 29.6
    w.box("render", x - 2.75, x + 2.4, y0, y1 - 0.2, FOOT, 12.75)
    points: dict[str, Point] = {
        "a": (x, 25.3, 15.0), "b": (x, y1, 15.0), "c": (x - 3.05, y0 - 0.3, 12.68),
        "d": (x + 2.7, y0 - 0.3, 12.95), "e": (x - 3.05, y1, 12.68), "f": (x + 2.7, y1, 12.95),
    }  # fmt: skip
    w.mesh("tile", (points, "a b e,a e c,a b f,a f d,a c d"), 12.6)
    w.box("render", -17.9, -15.0, 24.7, 28.2, FOOT, 12.1)
    w.box("roofing", -18.0, -15.0, 24.6, 28.3, 12.08, 12.24)
    # An open shelter with a flat roof.
    w.box("roofing", -17.1, -11.75, 5.85, 11.5, 11.98, 12.1)
    for px in (-16.9, -11.95):
        for py in (6.05, 8.7, 11.3):
            w.box("timber", px - 0.05, px + 0.05, py - 0.05, py + 0.05, FOOT, 12.0)


def _chimneys(w: _House) -> None:
    pair, line = ((-0.32, 0.0), (0.32, 0.0)), ((0.0, -0.31), (0.0, 0.31))
    w.chimney((-0.13, 7.05), pair, 18.0, 20.95, 23.15)
    w.chimney((9.17, 5.45), ((0.0, -0.53), (0.0, 0.0), (0.0, 0.53)), 16.0, 19.0, 21.6)
    w.chimney((-8.1, 7.3), line, FOOT, 18.2, 21.05)
    w.chimney((-7.25, 17.64), pair, 16.0, 19.2, 21.45)
    cowl = Model("cowl")
    cowl.turned("ridge", [(0.14, 21.5), (0.11, 21.85), (0.16, 22.0), (0.0, 22.12)], 8)
    w.put_model(cowl, 0.0, (9.17, 4.95))
