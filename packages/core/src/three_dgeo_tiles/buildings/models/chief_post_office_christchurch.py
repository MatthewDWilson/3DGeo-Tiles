# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Chief Post Office in Cathedral Square, Christchurch (W. H. Clayton, 1877 to 1879;
the western part of the north front by P. F. M. Burrows, 1907).

Sizes: the roofs, the tower and the porch come from LiDAR of 2015 and 2021, and the walls and
openings from photographs of 2020, 2022 and 2025 whose cameras were worked out from it. Heights are
above NZVD2016. The plan's x axis runs to the right as seen from the Square (north), and y goes into
the building (west). It is shown as it was in 2024 and 2025, after its repair (ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, bow, span

MATERIALS: dict[str, tuple[str, float]] = {
    "brick": ("#9a4a35", 0.9),
    "stone": ("#eeece6", 0.8),  # painted white
    "block": ("#dcd9d1", 0.9),  # the corner stones, with their worked faces
    "base": ("#77736c", 0.95),
    "black": ("#2b2d30", 0.7),
    "glass": ("#2c343a", 0.25),
    "sash": ("#4a4e50", 0.6),
    "roof": ("#67666a", 0.6),
    "deck": ("#a6a5a1", 0.9),
    "canopy": ("#c3cbcc", 0.3),
    "door": ("#8d8f8e", 0.7),
    "gold": ("#b08a3a", 0.5),
    "dial": ("#b9c2c0", 0.5),
}

DATUM = 4.8
TURN = 90.17
CENTRE = (0.0, 0.0)
FOOT = 4.5

BAY = -22.7  # the brick faces to the Square: the two bays, the walls between, the tower
WALL = -22.25
TOWER = (-9.43, -4.68, -23.4, -18.67)
MID = (TOWER[0] + TOWER[1]) / 2
GABLES = (-11.67, 6.05, 20.5)  # the middles of the three north gables, along y
HALF = 4.34  # half the width of a north bay
NORTH = 11.0  # the brick faces to the north: the bays, and between them from east to west
CORNER, MIDDLE, ENTRY, WEST = 10.57, 10.05, 10.62, 10.35
EAST = ((-24.33, -16.12), (2.05, 10.57))  # the two bays to the Square
END = 27.5
CROWN, EAVE = 17.66, 15.52

# the outline of the fronts, from the south corner to the west corner
SOUTH_PART: Section = [(-24.33, -17.6), (-24.33, BAY), (-16.12, BAY), (-16.12, WALL), (-9.43, WALL)]
TOWER_PART: Section = [(-9.43, -23.4), (-4.68, -23.4)]
NORTH_PART: Section = [
    (-4.68, WALL), (2.05, WALL), (2.05, BAY), (CORNER, BAY),
    (CORNER, GABLES[0] - HALF), (NORTH, GABLES[0] - HALF), (NORTH, GABLES[0] + HALF),
    (MIDDLE, GABLES[0] + HALF), (MIDDLE, GABLES[1] - HALF), (NORTH, GABLES[1] - HALF),
    (NORTH, GABLES[1] + HALF), (ENTRY, GABLES[1] + HALF), (ENTRY, GABLES[2] - HALF),
    (NORTH, GABLES[2] - HALF), (NORTH, GABLES[2] + HALF), (WEST, GABLES[2] + HALF), (WEST, END),
]  # fmt: skip


def _shift(path: Section, d: float, closed: bool) -> Section:
    """The path moved ``d`` outwards (to its right), with its corners mitred."""
    n = len(path)
    out: Section = []
    for k, (x, y) in enumerate(path):
        ends = []
        for i, j in ((k - 1, k), (k, k + 1)):
            if closed or (i >= 0 and j < n):
                (ax, ay), (bx, by) = path[i % n], path[j % n]
                m = math.hypot(bx - ax, by - ay)
                ends.append(((by - ay) / m, (ax - bx) / m))
        (px, py), (qx, qy) = ends[0], ends[-1]
        s = d / (1 + px * qx + py * qy)
        out.append((x + (px + qx) * s, y + (py + qy) * s))
    return out


def _course(w: Boarded, material: str, path: Section, closed: bool, out: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
    """A moulding that follows a path, mitred at the corners: one solid."""
    a, b = _shift(path, out, closed), _shift(path, -0.06, closed)
    n = len(path)
    v: list[Point] = [(*p, z) for o, i in zip(a, b, strict=True) for p, z in ((o, z0), (i, z0), (i, z1), (o, z1))]  # noqa: E501  # fmt: skip
    tris: list[tuple[int, int, int]] = []
    for k in range(n if closed else n - 1):
        p, q = 4 * k, 4 * ((k + 1) % n)
        for c in range(4):
            d = (c + 1) % 4
            tris += [(p + c, p + d, q + d), (p + c, q + d, q + c)]
    if not closed:
        e = 4 * (n - 1)
        tris += [(0, 2, 1), (0, 3, 2), (e, e + 1, e + 2), (e, e + 2, e + 3)]
    w.m.add(material, v, tris)


class _Wall(Boarded):
    """A piece of a front in its own axes. Along the north front, x runs to the west."""

    def upper(self, t: float, drop: float = 0.0) -> None:
        """A window of the upper storey: a round head in a pointed hood, between two columns."""
        arc = [(0.85, 13.15), (0.84, 13.45), (0.72, 13.88), (0.47, 14.22), (0.0, 14.5)]
        hood = [*arc, *((-u, z) for u, z in arc[-2::-1])]
        self.flat("stone", [(u, z - drop) for u, z in hood], t, 0.14)
        self.strip("stone", t - 0.8, t + 0.8, 11.15 - drop, 13.2 - drop, 0.05)
        self.flat("glass", arched(0.54, 11.2 - drop, 13.17 - drop, 6), t, 0.18, 0.2)
        self.strip("sash", t - 0.54, t + 0.54, 12.42 - drop, 12.5 - drop, 0.2, 0.1)
        self.strip("sash", t - 0.03, t + 0.03, 11.2 - drop, 13.7 - drop, 0.195, 0.1)
        for s in (-1, 1):
            self.box("stone", *span(t + s * 0.61, t + s * 0.77), -0.24, -0.02, 11.2 - drop, 12.62 - drop)  # noqa: E501  # fmt: skip
            self.strip("black", *span(t + s * 0.55, t + s * 0.85), 12.62 - drop, 12.87 - drop, 0.28)

    def lower(self, t: float, door: bool = False) -> None:
        """A window of the ground storey, under a flat arch with a keystone."""
        self.flat("stone", [(-0.9, 5.55), (0.9, 5.55), *bow(0.9, 0.34, 9.17, 4)], t, 0.1)
        self.strip("stone", t - 0.11, t + 0.11, 9.2, 9.85, 0.16)
        self.flat("glass", [(-0.55, 6.5), (0.55, 6.5), *bow(0.55, 0.13, 9.14, 4)], t, 0.14, 0.2)
        self.strip("sash", t - 0.55, t + 0.55, 7.9, 7.98, 0.16, 0.1)
        for s in (-1, 1):
            self.strip("stone", *span(t + s * 0.88, t + s * 1.02), 6.45, 7.05, 0.1)
        if door:
            self.strip("door", t - 0.55, t + 0.55, 5.55, 8.0, 0.17, 0.2)
            return
        self.strip("sash", t - 0.03, t + 0.03, 6.5, 9.2, 0.155, 0.1)
        self.strip("brick", t - 0.42, t + 0.42, 5.86, 6.1, 0.12)

    def between(self, a: float, b: float, gaps: list[float], drop: float = 0.0) -> None:
        """The patterned band of the upper storey and the black one of the ground storey."""
        for material, z0, z1, half, out in (("block", 12.87 - drop, 13.2 - drop, 0.54, 0.24), ("black", 8.05, 8.28, 0.56, 0.18)):  # noqa: E501  # fmt: skip
            stops = [a, *(t + s * half for t in gaps for s in (-1, 1)), b]
            for p, q in itertools.batched(stops, 2):
                self.strip(material, p, q, z0, z1, out)

    def quoin(self, a: float, b: float, z0: float, z1: float, plain: bool = False) -> None:
        """Corner stones: one long block, then two short ones."""
        self.strip("stone", a, b, z0, z1, 0.05)
        n = round((z1 - z0) / 0.325)
        step = (z1 - z0) / n
        for k in range(n):
            low, high = z0 + k * step + 0.03, z0 + (k + 1) * step - 0.03
            parts = [(a, b)] if plain or k % 2 == 0 else [(a, (a + b) / 2 - 0.04), ((a + b) / 2 + 0.04, b)]  # noqa: E501  # fmt: skip
            for p, q in parts:
                self.strip("block", p, q, low, high, 0.11)

    def pilaster(self, at: float, s: int) -> None:
        """The plain corner strip of the ground storey; ``s`` points into the wall."""
        self.strip("stone", *span(at, at + s * 0.35), 5.55, 9.86, 0.08)
        for z0, z1 in ((6.45, 7.05), (8.78, 9.2)):
            self.strip("stone", *span(at + s * 0.33, at + s * 0.46), z0, z1, 0.08)

    def bay(self, a: float, b: float, windows: list[float], lower: list[float], doors: tuple[float, ...] = ()) -> None:  # noqa: E501  # fmt: skip
        """A bay with its corner stones and its pediment."""
        for p, q in ((a, a + 0.68), (b - 0.68, b)):
            self.quoin(p, q, 11.2, 14.62)
        self.pilaster(a, 1)
        self.pilaster(b, -1)
        self.openings(a - 0.08, b + 0.08, windows, lower, doors)
        self.pediment((a + b) / 2, (b - a) / 2 + 0.68)

    def openings(self, a: float, b: float, windows: list[float], lower: list[float], doors: tuple[float, ...] = ()) -> None:  # noqa: E501  # fmt: skip
        for t in windows:
            self.upper(t)
        for t in lower:
            self.lower(t, t in doors)
        if windows == lower:
            self.between(a, b, windows)

    def pediment(self, c: float, half: float) -> None:
        """The raking boards, the small brick field and the brackets with their drops."""
        rise = CROWN + 0.04 - EAVE
        for s in (-1, 1):
            board = [(c + s * half, EAVE), (c, EAVE + rise), (c, EAVE + rise - 0.46), (c + s * (half - 1.1), EAVE)]  # noqa: E501  # fmt: skip
            self.m.prism("stone", board if s < 0 else board[::-1], "y", -0.72, 0.1)
            top = [(c + s * half, EAVE), (c + s * half, EAVE + 0.05), (c, EAVE + rise + 0.05), (c, EAVE + rise)]  # noqa: E501  # fmt: skip
            self.m.prism("roof", top if s < 0 else top[::-1], "y", -0.66, 0.1)
            for k in range(5):
                u = c + s * (0.45 + 0.72 * k)
                self.bracket(u, EAVE + rise - 0.46 - abs(u - c) * rise / half, 0.5)
        self.flat("stone", [(-half + 1.2, EAVE), (half - 1.2, EAVE), (0.0, EAVE + rise - 0.5)], c, 0.03)  # noqa: E501  # fmt: skip
        self.flat("brick", [(-1.85, 15.86), (1.85, 15.86), (0.0, 16.62)], c, 0.06)

    def bracket(self, x: float, top: float, out: float) -> None:
        """A bracket, and the dark turned drop under its end."""
        v: list[Point] = [(x - 0.09, 0.03, top), (x + 0.09, 0.03, top), (x, -out, top), (x, 0.03, top - 0.36)]  # noqa: E501  # fmt: skip
        self.m.add("stone", v, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)])
        y = -out + 0.1
        drop: list[Point] = [(x - 0.07, y + 0.05, top - 0.04), (x + 0.07, y + 0.05, top - 0.04), (x, y - 0.08, top - 0.04), (x, y, top - 0.33)]  # noqa: E501  # fmt: skip
        self.m.add("black", drop, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)])


def _brackets(w: _Wall, path: Section) -> None:
    for (ax, ay), (bx, by) in itertools.pairwise(path):
        length = math.hypot(bx - ax, by - ay)
        if length < 1:
            continue
        n = round(length / 0.745)
        f = _Wall("brackets")
        for k in range(n):
            f.bracket((k + 0.5) * length / n - length / 2, 15.2, 0.5)
        w.put(f, math.degrees(math.atan2(by - ay, bx - ax)), ((ax + bx) / 2, (ay + by) / 2))


def _bodies(w: _Wall) -> None:
    w.box("brick", -6.8, MIDDLE, WALL, END, FOOT, 15.5)
    w.box("brick", MIDDLE - 0.1, CORNER, BAY, GABLES[0] - HALF + 0.1, FOOT, 15.5)
    w.box("brick", MIDDLE - 0.1, ENTRY, GABLES[1] + HALF - 0.1, GABLES[2] - HALF + 0.1, FOOT, 15.5)
    w.box("brick", MIDDLE - 0.1, WEST, GABLES[2] + HALF - 0.1, END, FOOT, 15.5)
    w.box("brick", -24.33, -6.7, WALL, -17.6, FOOT, 15.5)
    for a, b in EAST:
        w.box("brick", a, b, BAY, WALL + 0.1, FOOT, 15.5)
    for c in GABLES:
        w.box("brick", MIDDLE - 0.1, NORTH, c - HALF, c + HALF, FOOT, 15.5)
    w.box("deck", -13.88, -6.7, -17.7, -12.7, FOOT, 19.17)  # the newer part behind the tower
    for path in (SOUTH_PART, NORTH_PART):
        _course(w, "base", path, False, 0.12, FOOT, 5.55)
        _course(w, "stone", path, False, 0.1, 9.85, 10.15)
        _course(w, "stone", path, False, 0.36, 10.15, 10.44)
        _course(w, "stone", path, False, 0.12, 10.44, 11.2)
        _course(w, "stone", path, False, 0.1, 14.62, 14.84)
        _course(w, "stone", path, False, 0.04, 14.84, 15.2)
        _course(w, "stone", path, False, 0.66, 15.18, EAVE)
        _brackets(w, path)


def _wing(w: _Wall, x0: float, x1: float, c: float, sides: tuple[float, float], z: float, crown: float, hip: float) -> None:  # noqa: E501  # fmt: skip
    """A roof whose ridge runs along x at y = c; it is hipped at x0 and runs into another roof at
    x1."""
    roof: dict[str, Point] = {
        "a": (x0, c - sides[0], z), "b": (x1, c - sides[0], z), "c": (x1, c + sides[1], z),
        "d": (x0, c + sides[1], z), "p": (x0 + hip, c, crown), "q": (x1, c, crown),
    }  # fmt: skip
    w.mesh("roof", (roof, "a b q,a q p,c d p,c p q,d a p"), 15.3)


def _roofs(w: _Wall) -> None:
    low = 15.3
    # along the north front, up to the gable to the Square
    south, crown = 1.2, 17.6
    for x, slope, y0, y1 in ((11.17, 0.379, -22.6, -7.3), (10.65, 0.42, -7.3, 1.7), (11.2, 0.379, 1.7, 21.3)):  # noqa: E501  # fmt: skip
        edge = crown - (x - 6.1) * slope
        w.m.prism("roof", [(south, low), (x, low), (x, edge), (6.1, crown), (south, crown - (6.1 - south) * 0.378)], "y", y0, y1)  # noqa: E501  # fmt: skip
    # the flat-topped roof at the west end, and its slopes to the south and the north
    w.m.prism("roof", [(15.4, low), (27.7, low), (27.7, 15.85), (23.09, crown), (19.53, crown), (15.4, 16.04)], "x", -2.7, 6.1)  # noqa: E501  # fmt: skip
    for x, end, z0, z1 in ((-2.7, -7.0, 15.89, 15.85), (6.1, 11.0, 15.75, 15.75)):
        roof: dict[str, Point] = {
            "a": (end, 15.4, z0), "b": (x, 15.4, 16.04), "c": (x, 27.7, 15.85),
            "d": (end, 27.7, z1), "p": (x, 19.53, crown), "q": (x, 23.09, crown),
        }  # fmt: skip
        w.mesh("roof", (roof, "a b p,a p q,a q d,d q c"), low)
    _wing(w, -7.0, 6.1, GABLES[1] - 0.08, (4.3, 4.45), 15.9, crown, 4.4)
    _wing(w, -7.0, 2.8, 12.7, (2.2, 2.4), 15.88, 16.93, 2.7)
    roof = {
        "a": (-6.8, -13.2, 15.9), "b": (2.3, -13.2, 15.9), "c": (2.3, -7.2, 15.85),
        "d": (-6.8, -7.2, 15.85), "p": (-6.8, -10.2, 16.95), "q": (-0.5, -10.2, 16.95),
    }  # fmt: skip
    w.mesh("roof", (roof, "a b q,a q p,b c q,c d p,c p q"), low)
    # along the Square: the ridge, and the slope to the front alone beside the newer part
    c, z = -17.4, 17.65
    front, back = -22.95, -13.0
    fz, bz = z + (front - c) * 0.382, z - (back - c) * 0.4
    w.m.prism("roof", [(front, low), (back, low), (back, bz), (c, z), (front, fz)], "x", -6.8, 6.1)
    w.m.prism("roof", [(front, low), (c, low), (c, z + 0.13), (front, fz + 0.15)], "x", -20.3, -6.7)
    roof = {
        "a": (-24.98, BAY, EAVE + 0.3), "b": (-15.5, BAY, EAVE + 0.3), "c": (-15.5, c, EAVE + 0.3),
        "d": (-24.98, c, EAVE + 0.3), "p": (-20.23, BAY, 17.62), "q": (-20.23, c, 17.62),
    }  # fmt: skip
    w.mesh("roof", (roof, "a p q,a q d,p b c,p c q"), EAVE - 0.05)
    w.m.prism("roof", [(0.75, EAVE), (11.25, EAVE), (11.25, 15.68), (6.1, 17.64), (0.75, 15.68)], "y", BAY, -17.4)  # noqa: E501  # fmt: skip
    for g in GABLES:
        w.m.prism("roof", [(g - 5.0, EAVE), (g + 5.0, EAVE), (g, 17.64)], "x", 6.1, NORTH)
    # the yard, roofed since 2021
    w.box("roof", -6.95, 6.0, 10.3, 15.5, low, 15.72)  # the gutters beside the small roof
    w.box("deck", -6.9, 1.3, -7.3, 1.75, low, 15.62)
    w.box("canopy", -3.9, 2.7, -7.3, 1.0, 16.42, 16.5)
    for x, y in itertools.product((-3.8, -0.6, 2.5), (-7.2, 0.9)):
        w.box("canopy", x - 0.05, x + 0.05, y - 0.05, y + 0.05, 15.5, 16.44)
    w.m.rod("stone", (6.1, -5.3, 17.5), (6.1, -5.3, 22.4), 0.06, 0.04, 5)


def _porch(w: _Wall) -> None:
    """The gabled porch in the middle of the north front."""
    c, half, face = (GABLES[0] + GABLES[1]) / 2, 2.2, 11.3
    w.box("brick", MIDDLE - 0.1, face, c - half, c + half, FOOT, 10.2)
    w.box("base", MIDDLE - 0.1, face + 0.1, c - half - 0.1, c + half + 0.1, FOOT, 5.55)
    for s in (-1, 1):
        w.box("stone", MIDDLE - 0.1, face - 0.02, *span(c + s * 2.0, c + s * 2.24), 5.5, 10.0)
    w.m.prism("roof", [(c - 2.55, 10.42), (c + 2.55, 10.42), (c, 11.25)], "x", MIDDLE - 0.2, face + 0.25)  # noqa: E501  # fmt: skip
    f = _Wall("porch")
    f.band("stone", -2.6, 2.6, 10.1, 10.44, 0.32, 0.9)
    f.band("stone", -2.28, 2.28, 9.85, 10.1, 0.08, 0.5)
    for s in (-1, 1):
        f.quoin(*span(s * 1.58, s * 2.2), 5.6, 8.05, True)
        f.quoin(*span(s * 1.58, s * 2.2), 8.28, 9.85, True)
        f.strip("black", *span(s * 1.05, s * 2.28), 8.05, 8.28, 0.16)
        board = [(s * 2.6, 10.44), (0.0, 11.33), (0.0, 11.1), (s * 1.95, 10.44)]
        f.m.prism("stone", board if s < 0 else board[::-1], "y", -0.32, 0.1)
    f.flat("stone", [(-1.45, 5.55), (1.45, 5.55), *bow(1.45, 0.42, 9.05, 6)], 0.0, 0.08)
    f.flat("glass", [(-1.05, 5.55), (1.05, 5.55), *bow(1.05, 0.25, 8.85, 6)], 0.0, 0.12, 0.2)
    f.strip("stone", -0.17, 0.17, 9.05, 9.85, 0.16)
    w.put(f, 90, (face, c))


def _north(w: _Wall) -> None:
    f = _Wall("bays")
    c = GABLES[0]
    f.bay(c - HALF, c + HALF, [c - 2.15, c, c + 2.15], [c - 2.15, c, c + 2.15])
    c = GABLES[1]
    f.bay(c - HALF, c + HALF, [c - 2.2, c, c + 2.2], [c - 2.2, c, c + 2.2])
    c = GABLES[2]
    f.bay(c - HALF, c + HALF, [c - 2.6, c, c + 2.6], [c - 2.6, c, c + 2.6], (c,))
    w.put(f, 90, (NORTH, 0.0))
    f = _Wall("corner")
    f.quoin(BAY, BAY + 0.68, 11.2, 14.62)
    f.pilaster(BAY, 1)
    f.openings(BAY - 0.08, GABLES[0] - HALF, [-19.3], [-19.3], (-19.3,))
    w.put(f, 90, (CORNER, 0.0))
    f = _Wall("middle")
    a, b = GABLES[0] + HALF, GABLES[1] - HALF
    m = (a + b) / 2
    places = [m - 3.2, m, m + 3.2]
    for t in places:
        f.upper(t)
    f.lower(places[0])
    f.lower(places[2])
    f.between(a, b, places)
    w.put(f, 90, (MIDDLE, 0.0))
    f = _Wall("entry")
    a, b = GABLES[1] + HALF, GABLES[2] - HALF
    f.upper(13.28)
    f.strip("block", a, 12.74, 12.87, 13.2, 0.24)
    f.strip("block", 13.82, b, 12.87, 13.2, 0.24)
    f.flat("stone", [(-1.65, 5.55), (1.9, 5.55), *bow(1.9, 0.4, 9.1, 6)[:-1], (-1.65, 9.2)], 12.15, 0.1)  # noqa: E501  # fmt: skip
    f.flat("glass", [(-1.4, 8.0), (1.4, 8.0), *bow(1.4, 0.3, 8.85, 6)], 12.15, 0.14, 0.2)
    f.strip("door", 10.75, 13.55, 5.55, 8.0, 0.14, 0.2)
    for x in (11.45, 12.15, 12.85):
        f.strip("sash", x - 0.03, x + 0.03, 5.55, 8.0, 0.16, 0.1)
    f.strip("black", 14.1, b, 8.05, 8.28, 0.18)
    w.put(f, 90, (ENTRY, 0.0))
    f = _Wall("west")
    f.openings(GABLES[2] + HALF, END, [25.95], [25.95])
    w.put(f, 90, (WEST, 0.0))


def _east(w: _Wall) -> None:
    f = _Wall("bays")
    f.bay(*EAST[0], [-22.25, -20.25, -18.25], [-22.25, -20.25, -18.25], (-22.25,))
    f.bay(*EAST[1], [4.25, 6.33, 8.4], [4.25, 6.33, 8.4])
    w.put(f, 0, (0.0, BAY))
    f = _Wall("between")
    f.openings(EAST[0][1], TOWER[0], [-14.46, -11.09], [-14.46, -11.09])
    f.openings(TOWER[1], EAST[1][0], [-2.99, 0.34], [-2.99, 0.34])
    w.put(f, 0, (0.0, WALL))


def _clock(f: _Wall) -> None:
    def disc(r: float, n: int) -> Section:
        ring = [2 * math.pi * k / n for k in range(n)]
        return [(r * math.cos(a), 20.92 + r * math.sin(a)) for a in ring]

    f.flat("stone", disc(1.33, 20), 0.0, 0.14)
    f.flat("block", disc(1.1, 20), 0.0, 0.17)
    f.flat("dial", disc(0.85, 16), 0.0, 0.2)
    for k in range(12):
        s, c = math.sin(k * math.pi / 6), math.cos(k * math.pi / 6)
        f.bar("black", (0.58 * s, 20.92 + 0.58 * c), (0.76 * s, 20.92 + 0.76 * c), 0.035, 0.215)
    f.bar("black", (0.0, 20.75), (0.0, 21.62), 0.04, 0.23)
    f.bar("black", (0.0, 20.75), (0.0, 21.4), 0.07, 0.222)


def _tower(w: _Wall) -> None:
    x0, x1, y0, y1 = TOWER
    half, deep = (x1 - x0) / 2, (y0 + y1) / 2
    w.box("brick", x0, x1, y0, y1, FOOT, 23.3)
    ring: Section = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    for out, z0, z1 in ((0.07, 17.48, 17.82), (0.07, 18.93, 19.25), (0.08, 22.53, 22.68), (0.03, 22.68, 23.22), (0.68, 23.2, 23.6)):  # noqa: E501  # fmt: skip
        _course(w, "stone", ring, True, out, z0, z1)
    front = [(x0, WALL), (x0, y0), (x1, y0), (x1, WALL)]
    for material, out, z0, z1 in (("base", 0.1, FOOT, 5.55), ("stone", 0.06, 9.85, 10.08), ("stone", 0.34, 10.08, 10.38), ("stone", 0.1, 10.38, 11.12), ("stone", 0.07, 14.6, 15.15), ("stone", 0.12, 15.15, 15.52)):  # noqa: E501  # fmt: skip
        _course(w, material, front, False, out, z0, z1)
    w.pyramid("roof", [(MID - 3.03, deep - 3.03), (MID + 3.03, deep - 3.03), (MID + 3.03, deep + 3.03), (MID - 3.03, deep + 3.03)], 23.58, (MID, deep, 24.82))  # noqa: E501  # fmt: skip
    f = _Wall("front")
    for s in (-1, 1):
        for z0, z1 in ((5.6, 8.05), (8.28, 9.85), (11.12, 14.6), (15.52, 17.48), (17.82, 18.93), (19.25, 22.53)):  # noqa: E501  # fmt: skip
            f.quoin(*span(s * (half - 0.72), s * half), z0, z1)
        f.strip("black", *span(s * 1.1, s * (half + 0.08)), 8.05, 8.28, 0.17)
        f.strip("block", *span(s * 0.54, s * (half + 0.08)), 12.8, 13.15, 0.24)
        f.box("stone", *span(s * 1.17, s * 1.42), -0.22, 0.0, 5.55, 8.05)
    f.upper(0.0, 0.05)
    # the door with its steps
    f.flat("stone", [(-1.5, 8.2), (1.5, 8.2), *bow(1.5, 0.38, 9.1, 6)], 0.0, 0.08)
    f.strip("stone", -1.5, 1.5, 5.55, 8.2, 0.05)
    f.flat("glass", [(-1.12, 8.13), (1.12, 8.13), *bow(1.12, 0.24, 8.87, 6)], 0.0, 0.12, 0.2)
    f.strip("black", -1.12, 1.12, 7.9, 8.13, 0.14)
    f.strip("door", -1.1, 1.1, 5.55, 7.9, 0.12)
    f.strip("stone", -0.18, 0.18, 9.05, 9.85, 0.17)
    for k in range(4):
        f.box("deck", -1.15, 1.15, -1.5 + 0.33 * k, 0.0, FOOT, 4.93 + 0.2 * k)
    # the white fields: the rosettes, the royal arms as a plain shape, and the interlaced rings
    f.strip("stone", -half + 0.72, half - 0.72, 15.52, 17.48, 0.05)
    f.flat("gold", [(-0.5, 15.65), (0.5, 15.65), (1.15, 16.0), (1.15, 16.95), (0.4, 17.2), (0.0, 17.38), (-0.4, 17.2), (-1.15, 16.95), (-1.15, 16.0)], 0.0, 0.16)  # noqa: E501  # fmt: skip
    f.strip("stone", -half + 0.72, half - 0.72, 17.82, 18.93, 0.05)
    for k in range(4):
        for r, material, out in ((0.47, "block", 0.1 + 0.02 * (k % 2)), (0.24, "stone", 0.14)):
            ring8 = [math.pi * j / 5 for j in range(10)]
            f.flat(material, [(r * math.cos(a), 18.37 + r * math.sin(a)) for a in ring8], -1.13 + 0.753 * k, out)  # noqa: E501  # fmt: skip
    for k in range(12):
        u = -half + 0.2 + k * (2 * half - 0.4) / 11
        f.flat("block", [(-0.12, 15.33), (0.0, 15.21), (0.12, 15.33), (0.0, 15.45)], u, 0.17)
    _clock(f)
    w.put(f, 0, (MID, y0))
    for turn, at in ((90, (x1, deep)), (-90, (x0, deep)), (180, (MID, y1))):
        f = _Wall("side")
        for s in (-1, 1):
            f.quoin(*span(s * (half - 0.72), s * half), 19.25, 22.53, True)
            if s * turn < 0:  # beside the front
                for z0, z1 in ((15.52, 17.48), (17.82, 18.93)):
                    f.quoin(*span(s * (half - 0.72), s * half), z0, z1, True)
        _clock(f)
        w.put(f, turn, at)
    for turn, at in ((0, (MID, y0)), (90, (x1, deep)), (-90, (x0, deep)), (180, (MID, y1))):
        f = _Wall("tower brackets")
        for x in (-2.25, -1.7, -0.57, 0.57, 1.7, 2.25):
            f.m.prism("stone", [(0.0, 22.7), (0.0, 23.22), (-0.55, 23.22), (-0.5, 23.05), (-0.16, 22.8), (-0.14, 22.7)], "x", x - 0.09, x + 0.09)  # noqa: E501  # fmt: skip
        w.put(f, turn, at)
    _bell(w, deep)


def _bell(w: _Wall, y: float) -> None:
    """The open turret with the bell."""
    w.box("stone", MID - 0.85, MID + 0.85, y - 0.85, y + 0.85, 24.1, 24.72)
    for i, j in itertools.product((-1, 1), (-1, 1)):
        w.box("stone", *span(MID + i * 0.54, MID + i * 0.8), *span(y + j * 0.54, y + j * 0.8), 24.5, 26.3)  # noqa: E501  # fmt: skip
    for turn in (0, 90, 180, 270):
        f = _Wall("arch")
        arc = [(0.55 * math.cos(math.pi * k / 6), 25.45 + 0.55 * math.sin(math.pi * k / 6)) for k in range(7)]  # noqa: E501  # fmt: skip
        for (a, za), (b, zb) in itertools.pairwise(arc):
            f.m.prism("stone", [(b, zb), (a, za), (a, 26.3), (b, 26.3)], "y", 0.0, 0.14)
        f.box("stone", -0.56, 0.56, 0.04, 0.12, 25.13, 25.22)
        r = math.radians(turn)
        w.put(f, turn, (MID + 0.8 * math.sin(r), y - 0.8 * math.cos(r)))
    _square(w, "stone", y, [(0.8, 26.15), (0.92, 26.3), (0.92, 26.42)])
    _square(w, "black", y, [(1.02, 26.38), (1.02, 26.45), (0.62, 26.74), (0.37, 27.15), (0.22, 27.55), (0.14, 27.84)])  # noqa: E501  # fmt: skip
    for material, rows in (
        ("black", [(0.0, 27.75), (0.14, 27.8), (0.21, 28.0), (0.14, 28.14), (0.03, 28.2), (0.0, 28.32)]),  # noqa: E501
        ("black", [(0.0, 25.0), (0.36, 25.02), (0.24, 25.25), (0.2, 25.55), (0.0, 25.66)]),
    ):  # fmt: skip
        part = Model("turned")
        part.turned(material, rows, 8)
        w.put_model(part, 0, (MID, y))
    w.box("black", MID - 0.03, MID + 0.03, y - 0.03, y + 0.03, 25.5, 26.4)


def _square(w: _Wall, material: str, y: float, rows: list[tuple[float, float]]) -> None:
    """A square solid whose half width changes with the height."""
    v: list[Point] = [(MID + i * r, y + j * r, z) for r, z in rows for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E501  # fmt: skip
    last = 4 * (len(rows) - 1)
    tris = [(0, 2, 1), (0, 3, 2), (last, last + 1, last + 2), (last, last + 2, last + 3)]
    for r in range(len(rows) - 1):
        for k in range(4):
            a, b = 4 * r + k, 4 * r + (k + 1) % 4
            tris += [(a, b, b + 4), (a, b + 4, a + 4)]
    w.m.add(material, v, tris)


def build() -> Model:
    w = _Wall("chief_post_office_christchurch")
    _bodies(w)
    _roofs(w)
    _east(w)
    _north(w)
    _porch(w)
    _tower(w)
    return w.m.placed(TURN, CENTRE, DATUM)
