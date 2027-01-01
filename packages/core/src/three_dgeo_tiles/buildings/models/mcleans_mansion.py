# SPDX-License-Identifier: AGPL-3.0-or-later
"""McLean's Mansion, once Holly Lea, in Christchurch (R. W. England, 1899 to 1900).

Sizes: the roofs, the towers, the parapets and the porch come from LiDAR of 2020 and 2021, the
openings from photographs of the 1910s and 1956 whose cameras were worked out from it, and the
floors from the architect's own section of March 1899, which agrees with the LiDAR. Heights are
above NZVD2016. The plan's x axis runs to the right as seen from Manchester Street, and y goes into
the house. Both halves of the front part mirror each other about ``MID`` (ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e6e4dc", 0.85),
    "white": ("#f1f0ea", 0.75),
    "roof": ("#9a9c9a", 0.6),
    "lead": ("#a9afb0", 0.55),
    "rib": ("#8d9495", 0.55),
    "stone": ("#cfccc0", 0.9),
    "glass": ("#2b363b", 0.25),
    "sky": ("#8d979b", 0.3),
    "door": ("#4a3b30", 0.6),
}

DATUM = 5.8
TURN = 90.0
CENTRE = (0.0, 0.0)
FOOT = 5.1

MID = 1.57
DECK = 16.9  # the gutters behind the parapet
TOWER = (8.41, -17.7)  # from MID to the middle of a tower
HALF: Section = [  # the right half of the two storeys, from the middle of the front to the back
    (6.41, -18.9), (6.41, -20.08), (7.28, -20.95), (9.54, -20.95), (10.42, -20.07), (10.42, -9.34),
    (12.75, -9.34), (14.12, -7.97), (14.12, -4.5), (12.03, -2.41), (12.03, 3.06), (13.87, 4.9),
    (13.87, 8.25), (12.03, 10.09),
]  # fmt: skip
BACK: Section = [(13.6, 15.2), (5.5, 15.2), (5.5, 6.2), (-2.3, 6.2), (-2.3, 19.0), (-10.46, 19.0)]
LOW: Section = [(0.85, 6.3), (0.85, 24.8), (-10.12, 24.8), (-10.12, 18.9)]
PORCH: Section = [(2.5, -23.05), (2.5, -21.4), (5.35, -21.4), (6.6, -20.15)]


def _both(half: Section) -> Section:
    """The left half, mirrored and run backwards, then the right half."""
    return [(MID - u, y) for u, y in reversed(half)] + [(MID + u, y) for u, y in half]


def _round() -> Section:
    """The closed outline of the two storeys, anticlockwise from above."""
    return [(MID + u, y) for u, y in HALF] + BACK + [(MID - u, y) for u, y in reversed(HALF)]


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


def _octagon(c: tuple[float, float], hx: float, hy: float, a: float) -> Section:
    """An oblong with its corners cut at 45 degrees; ``a`` is half of its front."""
    b = hy - (hx - a)
    ring = [(-a, -hy), (a, -hy), (hx, -b), (hx, b), (a, hy), (-a, hy), (-hx, b), (-hx, -b)]
    return [(c[0] + u, c[1] + v) for u, v in ring]


class _Wood(Boarded):
    """A piece of a wooden wall in its own axes."""

    def window(self, t: float, half: float, z0: float, z1: float, lights: int = 1, rail: float = 0.56) -> None:  # type: ignore[override]  # noqa: E501  # fmt: skip
        """Sash windows side by side under top lights, in one surround with a sill."""
        for s in (-1, 1):
            a, b = sorted((t + s * half, t + s * (half + 0.17)))
            self.strip("white", a, b, z0 - 0.05, z1 + 0.2, 0.07, 0.15)
        self.strip("white", t - half, t + half, z1, z1 + 0.2, 0.07, 0.15)
        self.strip("glass", t - half, t + half, z0, z1, 0.02)
        self.strip("white", t - half, t + half, z1 - rail - 0.05, z1 - rail + 0.05, 0.05, 0.1)
        m = (z0 + z1 - rail) / 2
        self.strip("white", t - half, t + half, m - 0.03, m + 0.03, 0.035, 0.1)
        for k in range(1, lights):
            x = t - half + 2 * half * k / lights
            self.strip("white", x - 0.07, x + 0.07, z0, z1, 0.06, 0.1)


def _course(w: _Wood, material: str, path: Section, closed: bool, out: float, back: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
    """A moulding that follows a path, mitred at the corners: one solid."""
    a, b = _shift(path, out, closed), _shift(path, -back, closed)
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


def _edges(path: Section, closed: bool) -> list[tuple[tuple[float, float], float, float]]:
    """The middle, the direction in degrees and the length of every side of a path."""
    pairs = list(itertools.pairwise([*path, path[0]] if closed else path))
    return [(((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), math.dist(a, b)) for a, b in pairs]  # noqa: E501  # fmt: skip


def _brackets(w: _Wood, path: Section, closed: bool, top: float, out: float, drop: float, step: float) -> None:  # noqa: E501  # fmt: skip
    """The brackets under a cornice, each a plain corner with a point below."""
    for at, turn, length in _edges(path, closed):
        n = max(1, round(length / step))
        f = _Wood("brackets")
        for k in range(n):
            x = (k + 0.5) * length / n - length / 2
            v = [(x - 0.11, 0.03, top), (x + 0.11, 0.03, top), (x, -out, top), (x, 0.03, top - drop)]  # noqa: E501  # fmt: skip
            f.m.add("white", v, [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)])
        w.put(f, turn, at)


def _rails(w: _Wood, path: Section, closed: bool, z0: float, z1: float, step: float) -> None:
    """A balustrade along a path: two rails, a post at each corner and balusters."""
    _course(w, "white", path, closed, 0.13, 0.13, z1 - 0.15, z1)
    _course(w, "white", path, closed, 0.1, 0.1, z0, z0 + 0.1)
    for x, y in path if closed else path[1:-1]:
        w.box("white", x - 0.16, x + 0.16, y - 0.16, y + 0.16, z0, z1 - 0.05)
    for (ax, ay), turn, length in _edges(path, closed):
        n = max(1, round((length - 0.3) / step))
        c, s = math.cos(math.radians(turn)), math.sin(math.radians(turn))
        for k in range(n):
            t = (k + 0.5) * (length - 0.3) / n - (length - 0.3) / 2
            x, y = ax + t * c, ay + t * s
            plan = [(x + 0.07 * s, y - 0.07 * c), (x + 0.06 * c - 0.04 * s, y + 0.06 * s + 0.04 * c), (x - 0.06 * c - 0.04 * s, y - 0.06 * s + 0.04 * c)]  # noqa: E501  # fmt: skip
            w.upright("white", plan, z0 + 0.08, z1 - 0.12)


def _storeys(w: _Wood) -> None:
    """The two main storeys, their mouldings, the big cornice and the parapet."""
    w.box("wall", MID - 10.42, MID + 10.42, -18.9, -9.2, FOOT, DECK)
    w.box("wall", MID - 12.03, MID + 12.03, -9.34, 6.2, FOOT, DECK)
    w.box("wall", -10.46, -2.3, 6.1, 19.0, FOOT, DECK)
    w.box("wall", 5.5, 13.6, 6.1, 15.2, FOOT, DECK)
    for bay in (HALF[6:10], HALF[10:14]):
        for s in (-1, 1):
            plan = [(MID + s * u, y) for u, y in ((11.0, bay[0][1]), *bay, (11.0, bay[3][1]))]
            w.upright("wall", plan if s > 0 else plan[::-1], FOOT, DECK)
    path = _round()
    _course(w, "stone", path, True, 0.1, 0.05, FOOT, 6.95)
    _course(w, "white", path, True, 0.3, 0.05, 11.72, 11.95)
    _course(w, "white", path, True, 0.06, 0.05, 11.0, 11.4)
    _course(w, "white", path, True, 0.08, 0.05, 12.62, 12.76)
    _course(w, "white", path, True, 0.72, 0.05, 16.28, 16.55)
    _course(w, "white", path, True, 0.1, 0.05, 16.55, 17.12)
    _brackets(w, path, True, 16.28, 0.55, 0.38, 0.72)
    sides = [(MID + 10.42, -15.0), *path[5 : len(path) - 5], (MID - 10.42, -15.0)]
    _rails(w, _shift(sides, -0.17, False), False, 17.1, 17.95, 0.42)
    for s in (-1, 1):
        ends = sorted((MID + s * 3.1, MID + s * 6.45))
        _rails(w, [(ends[0], -18.72), (ends[1], -18.72)], False, 17.1, 17.95, 0.42)


def _openings(w: _Wood) -> None:
    """The windows of the sides. Only the right side is in an old photograph; the left side,
    whose walls mirror it, is given the same."""
    for s in (-1, 1):
        f = _Wood("front block")  # along it, x is s times the plan's y
        for y, half, floors in ((-16.75, 0.7, 2), (-13.4, 0.68, 1), (-10.7, 0.66, 2)):
            f.window(s * y, half, 12.95, 15.58, 2)
            if floors == 2:
                f.window(s * y, half, 7.9, 10.55, 2)
        w.put(f, s * 90, (MID + s * 10.42, 0.0))
        f = _Wood("main side")
        f.window(s * -0.79, 0.74, 12.95, 15.58, 2)
        f.window(s * 2.55, 0.37, 12.95, 15.58)
        f.window(s * -0.8, 1.04, 7.9, 10.55, 3)
        f.strip("white", s * 2.8 - 0.72, s * 2.8 + 0.72, 7.05, 10.6, 0.06)
        f.strip("door", s * 2.8 - 0.55, s * 2.8 + 0.55, 7.05, 9.6, 0.09)
        f.strip("glass", s * 2.8 - 0.55, s * 2.8 + 0.55, 9.75, 10.45, 0.09)
        w.put(f, s * 90, (MID + s * 12.03, 0.0))
        for face, y, half, slant in ((14.12, -6.24, 1.2, 0.395), (13.87, 6.57, 1.08, 0.33)):
            f = _Wood("bay")
            f.window(s * y, half, 12.95, 15.58, 3)
            f.window(s * y, half, 7.9, 10.55, 3)
            w.put(f, s * 90, (MID + s * face, 0.0))
            first = 6 if y < 0 else 10
            for k in (first, first + 2):
                (ax, ay), (bx, by) = HALF[k], HALF[k + 1]
                f = _Wood("slant")
                f.window(0.0, slant, 12.95, 15.58)
                f.window(0.0, slant, 7.9, 10.55)
                turn = math.degrees(math.atan2(by - ay, bx - ax))
                w.put(f, turn if s > 0 else -turn, (MID + s * (ax + bx) / 2, (ay + by) / 2))


def _sided(s: int, points: dict[str, tuple[float, float, float]]) -> dict[str, Point]:
    return {k: (MID + s * u, y, z) for k, (u, y, z) in points.items()}


def _hipped(w: _Wood, x: tuple[float, float], y: tuple[float, float], z: float, ridge: tuple[Point, Point], low: float) -> None:  # noqa: E501  # fmt: skip
    """A roof on an oblong, hipped up to a level ridge that runs along x or y."""
    p, q = ridge
    roof: dict[str, Point] = {
        "a": (x[0], y[0], z), "b": (x[1], y[0], z), "c": (x[1], y[1], z), "d": (x[0], y[1], z),
        "p": p, "q": q,
    }  # fmt: skip
    along_x = abs(p[0] - q[0]) > abs(p[1] - q[1])
    w.mesh("roof", (roof, "a b q,a q p,b c q,c d p,c p q,d a p" if along_x else "a b p,b c q,b q p,c d q,d a p,d p q"), low)  # noqa: E501  # fmt: skip


def _roofs(w: _Wood) -> None:
    _hipped(w, (MID - 9.87, MID + 9.87), (-18.17, -9.31), 16.95, ((MID - 5.57, -13.85, 20.58), (MID + 5.57, -13.85, 20.58)), 16.8)  # noqa: E501  # fmt: skip
    for s, end in ((-1, 14.95), (1, 11.25)):
        inner, outer = sorted((MID + s * 4.45, MID + s * 11.45))
        x = MID + s * 7.97
        _hipped(w, (inner, outer), (-8.7, end + 3.4), 16.9, ((x, -5.2, 19.8), (x, end, 19.8)), 16.8)
        gable = [(MID + s * u, z) for u, z in ((4.46, 16.85), (9.75, 16.85), (7.17, 19.12))]
        w.m.prism("roof", gable if s > 0 else gable[::-1], "y", -13.3, -5.8)
        for y in (-6.23, 6.57):
            k = 0.0 if y < 0 else 0.2
            fan = _sided(s, {
                "p": (9.05, y, 19.15), "q": (7.9, y, 19.15), "a": (9.0, y - 2.65 + k, 16.95),
                "b": (11.5, y - 2.65 + k, 16.95), "c": (13.37 - k, y - 1.3, 16.95),
                "d": (13.37 - k, y + 1.3, 16.95), "e": (11.5, y + 2.65 - k, 16.95),
                "f": (9.0, y + 2.65 - k, 16.95),
            })  # fmt: skip
            w.mesh("roof", (fan, "q a p,a b p,b c p,c d p,d e p,e f p,f q p"), 16.8)
    w.m.prism("roof", [(MID - 2.58, 16.9), (MID + 2.58, 16.9), (MID, 19.97)], "y", -18.7, -14.3)
    roof: dict[str, Point] = {
        "a": (MID - 3.9, -7.15, 16.95), "b": (MID + 3.9, -7.15, 16.95), "c": (MID + 3.9, -13.6, 16.95),  # noqa: E501
        "d": (MID - 3.9, -13.6, 16.95), "p": (MID, -10.67, 20.0), "q": (MID, -13.6, 20.0),
    }  # fmt: skip
    w.mesh("roof", (roof, "a b p,b c q,b q p,d a p,d p q"), 16.8)
    roof = {
        "a": (MID - 4.95, -7.35, 17.22), "b": (MID + 4.95, -7.35, 17.22),
        "c": (MID + 6.4, -11.35, 18.6), "d": (MID - 6.4, -11.35, 18.6),
    }  # fmt: skip
    w.mesh("roof", (roof, "a b c,a c d"), 16.8)
    # the roof with the skylights over the stair hall, and the one behind it
    _hipped(w, (-3.54, 6.59), (-7.42, 0.61), 17.25, ((0.33, -3.49, 20.25), (2.81, -3.49, 20.25)), 16.8)  # noqa: E501  # fmt: skip
    _hipped(w, (-1.95, 5.1), (0.39, 5.29), 17.18, ((0.55, 2.84, 19.16), (2.65, 2.84, 19.16)), 16.8)
    front, back = (lambda y: 0.772 * y + 22.98), (lambda y: -0.736 * y + 17.74)
    for height, y0, y1 in ((front, -6.8, -4.2), (back, -3.0, -0.3)):
        pane = {k: (x, y, height(y)) for k, x, y in (("a", 0.5, y0), ("b", 2.6, y0), ("c", 2.6, y1), ("d", 0.5, y1))}  # noqa: E501  # fmt: skip
        w.mesh("sky", (pane, "a b c,a c d"), 17.0)
    for x0, x1 in ((-2.9, -0.6), (3.75, 6.05)):
        rise = (lambda x: 0.775 * x + 20.03) if x0 < 0 else (lambda x: -0.794 * x + 22.51)
        pane = {k: (x, y, rise(x)) for k, x, y in (("a", x0, -4.6), ("b", x1, -4.6), ("c", x1, -2.4), ("d", x0, -2.4))}  # noqa: E501  # fmt: skip
        w.mesh("sky", (pane, "a b c,a c d"), 17.0)


def _gable(w: _Wood) -> None:
    """The shaped gable between the towers, with its balls and the flagpole behind it."""
    curve = [(0.0, 20.6), (0.95, 20.6), (0.9, 20.24), (1.15, 19.8), (1.65, 19.52), (2.2, 19.32), (2.5, 18.85), (2.6, 18.5)]  # noqa: E501  # fmt: skip
    f = _Wood("gable")
    f.box("wall", -3.1, 3.1, 0.0, 0.3, DECK, 18.5)
    f.box("wall", -0.9, 0.9, 0.0, 0.3, 18.4, 20.62)
    for s in (-1, 1):
        for (a, za), (b, zb) in itertools.pairwise(curve[2:]):
            part = [(s * a, 18.45), (s * b, 18.45), (s * b, max(zb, 18.47)), (s * a, za)]
            f.m.prism("wall", part if s > 0 else part[::-1], "y", 0.0, 0.3)
            d = math.hypot(b - a, zb - za)
            n = (-(zb - za) / d * 0.07, (b - a) / d * 0.07)
            cope = [(a - n[0], za - n[1]), (b - n[0], zb - n[1]), (b + n[0], zb + n[1]), (a + n[0], za + n[1])]  # noqa: E501  # fmt: skip
            f.m.prism("white", [(s * u, z) for u, z in (cope if s > 0 else cope[::-1])], "y", -0.16, 0.36)  # noqa: E501  # fmt: skip
        f.box("white", *sorted((s * 2.5, s * 3.16)), -0.16, 0.42, 18.45, 18.62)
        f.box("white", s * 2.83 - 0.17, s * 2.83 + 0.17, -0.02, 0.32, 18.6, 19.25)
        f.box("white", s * 2.83 - 0.22, s * 2.83 + 0.22, -0.07, 0.37, 19.22, 19.32)
        ball = Model("ball")
        ball.turned("white", [(0.0, 19.3), (0.16, 19.4), (0.16, 19.55), (0.0, 19.66)], 6)
        f.put_model(ball, 0, (s * 2.83, 0.15))
        f.strip("white", *sorted((s * 1.0, s * 1.9)), 17.2, 17.9, 0.05)
    f.box("white", -1.25, 1.25, -0.2, 0.42, 20.56, 20.74)
    arc = [(0.84 * math.cos(math.pi * k / 8), 20.66 + 0.84 * math.sin(math.pi * k / 8)) for k in range(9)]  # noqa: E501  # fmt: skip
    f.m.prism("white", arc, "y", -0.16, 0.36)
    f.flat("wall", [(u * 0.62, 20.72 + (z - 20.66) * 0.62) for u, z in arc], 0.0, 0.17)
    f.window(0.0, 0.33, 18.1, 19.1, 1, 0.3)
    f.strip("white", -0.62, 0.62, 19.32, 19.44, 0.16)
    f.flat("white", [(-0.5, 19.44), (0.5, 19.44), (0.0, 19.85)], 0.0, 0.12)
    f.strip("white", -0.75, 0.75, 17.2, 17.9, 0.05)
    w.put(f, 0, (MID, -18.9))
    w.m.rod("white", (MID, -18.45, 18.9), (MID, -18.45, 28.3), 0.06, 0.035, 5)


def _tower(w: _Wood, s: int) -> None:
    """A tower of three storeys with its dome. The inner side faces the gable."""
    c = (MID + s * TOWER[0], TOWER[1])
    wall = _octagon(c, 2.0, 3.25, 1.13)
    w.upright("wall", wall, FOOT, 20.4)
    _course(w, "white", wall, True, 0.06, 0.05, 17.82, 17.96)
    _course(w, "white", wall, True, 0.82, 0.05, 20.58, 20.92)
    _course(w, "white", wall, True, 0.25, 0.05, 20.3, 20.58)
    _brackets(w, wall, True, 20.58, 0.62, 0.36, 0.7)
    f = _Wood("tower front")
    for z0, z1 in ((7.88, 10.52), (12.85, 15.5), (18.05, 20.1)):
        f.window(0.0, 0.77, z0, z1, 2)
    for x in (-0.42, 0.42):
        f.flat("white", arched(0.3, 17.2, 17.42, 4), x, 0.04)
    w.put(f, 0, (c[0], c[1] - 3.25))
    for k in (-1, 1):
        f = _Wood("tower slant")
        outer = k == s
        for z0, z1 in ((7.88, 10.52), (12.85, 15.5), (18.05, 20.1)):
            f.window(0.0, 0.29, z0, z1)
        f.flat("white", arched(0.3, 17.2, 17.42, 4), 0.0, 0.04)
        w.put(f, k * 45, (c[0] + k * 1.565, c[1] - 2.815))
        f = _Wood("tower side")
        for y in (-1.07, 1.07) if outer else (-1.07,):
            f.window(k * y, 0.69, 18.05, 20.1, 2)
            for x in (-0.4, 0.4):
                f.flat("white", arched(0.3, 17.2, 17.42, 4), k * y + x, 0.04)
        w.put(f, k * 90, (c[0] + k * 2.0, c[1]))
    rows = [(2.84, 4.02, 20.9), (2.1, 3.34, 21.27), (1.98, 3.22, 21.9), (1.86, 3.11, 23.15), (1.6, 2.9, 23.7), (1.3, 2.6, 24.08), (0.95, 2.28, 24.37), (0.5, 1.8, 24.77), (0.2, 1.46, 25.1), (0.06, 1.36, 25.38)]  # noqa: E501  # fmt: skip
    rings = [_octagon(c, hx, hy, hx * 0.52) for hx, hy, _ in rows]
    verts: list[Point] = [(*p, z) for ring, (_, _, z) in zip(rings, rows, strict=True) for p in ring]  # noqa: E501  # fmt: skip
    tris = [(0, k + 1, k) for k in range(1, 7)]
    last = 8 * (len(rows) - 1)
    tris += [(last, last + k, last + k + 1) for k in range(1, 7)]
    for r in range(len(rows) - 1):
        for k in range(8):
            a, b = 8 * r + k, 8 * r + (k + 1) % 8
            tris += [(a, b, b + 8), (a, b + 8, a + 8)]
    w.m.add("lead", verts, tris)
    lines = [[ring[k] for ring in rings] for k in range(8)]  # the rolls on the dome
    for k, t in ((0, 0.5), (4, 0.5), (2, 0.33), (2, 0.67), (6, 0.33), (6, 0.67)):
        ends = [(ring[k], ring[k + 1]) for ring in rings]
        lines.append([(a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t) for a, b in ends])
    for line in lines:
        for r, q in ((1, 3), (3, 5), (5, 8)):
            w.m.rod("rib", (*line[r], rows[r][2]), (*line[q], rows[q][2]), 0.035, 0.035, 3)
    w.box("rib", c[0] - 0.02, c[0] + 0.02, c[1] - 1.3, c[1] + 1.3, 25.3, 25.52)
    for y in (c[1] - 1.36, c[1] + 1.36):
        w.m.tapered("rib", (c[0], y), [(0.07, 25.3), (0.13, 25.48), (0.05, 25.62), (0.02, 25.9)], 4)


def _front(w: _Wood) -> None:
    """The wall between the towers and the two-storey porch before it."""
    f = _Wood("front")
    for s in (-1, 1):
        f.window(s * 4.37, 0.76, 12.85, 15.4, 2)
        f.window(s * 1.95, 0.31, 12.85, 15.4)
        f.window(s * 4.37, 0.76, 7.9, 10.38, 2)
        f.window(s * 1.17, 0.5, 7.7, 10.44, 2, 0.8)
    f.strip("white", -0.9, 0.9, 12.02, 15.6, 0.06)
    f.flat("glass", arched(0.69, 12.05, 14.55, 6), 0.0, 0.09)
    f.strip("white", -0.05, 0.05, 12.05, 14.5, 0.11, 0.1)
    f.strip("door", -0.56, 0.56, 7.02, 9.6, 0.08)
    f.strip("glass", -0.56, 0.56, 9.7, 10.44, 0.08)
    w.put(f, 0, (MID, -18.9))

    path = _both(PORCH)
    for z0, z1, out in ((FOOT, 6.95, 0.15), (10.72, 11.95, 0.0)):
        edge = _shift(path, out, False)
        w.box("stone" if z0 < 9 else "wall", edge[3][0], edge[4][0], edge[3][1], -18.8, z0, z1 + 0.05)  # noqa: E501  # fmt: skip
        plan = [edge[0], edge[1], edge[6], edge[7], (edge[7][0], -18.8), (edge[0][0], -18.8)]
        w.upright("stone" if z0 < 9 else "wall", plan, z0, z1)
    _course(w, "white", path, False, 0.35, 0.1, 11.72, 12.02)
    _course(w, "white", path, False, 0.1, 0.1, 11.3, 11.42)
    _course(w, "white", path, False, 0.06, 0.1, 10.74, 10.9)
    _rails(w, _shift(path, -0.2, False), False, 12.0, 12.92, 0.36)
    for s in (-1, 1):
        x0, x1 = sorted((MID + s * 1.5, MID + s * 2.62))
        w.box("wall", x0, x1, -23.17, -22.5, 6.9, 7.72)
        part = _shift(path[5:] if s > 0 else path[:3], -0.05, False)
        _course(w, "wall", part, False, 0.1, 0.15, 6.9, 7.72)
        for u, y in ((1.68, -22.82), (2.3, -22.82), (3.05, -21.17), (4.85, -21.17), (5.45, -21.0), (6.15, -20.3)):  # noqa: E501  # fmt: skip
            x = MID + s * u
            w.m.tapered("white", (x, y), [(0.17, 7.72), (0.13, 7.85), (0.105, 10.5)], 8)
            w.box("white", x - 0.19, x + 0.19, y - 0.13, y + 0.13, 10.5, 10.74)


def _steps(w: _Wood) -> None:
    """The flight before the porch, between curved walls, and the flights on the two sides."""
    edge = [(2.1, -22.9, 7.2), (1.97, -23.6, 6.9), (2.02, -24.25, 6.62), (2.45, -24.8, 6.52), (2.95, -25.2, 6.5), (3.6, -25.7, 6.55)]  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        for (a, ya, za), (b, yb, zb) in itertools.pairwise(edge):
            d = math.hypot(b - a, yb - ya)
            n, m = -(yb - ya) / d * 0.17, (b - a) / d * 0.17
            wall = _sided(s, {"a": (a - n, ya - m, za), "b": (b - n, yb - m, zb), "c": (b + n, yb + m, zb), "d": (a + n, ya + m, za)})  # noqa: E501  # fmt: skip
            w.mesh("white", (wall, "a b c,a c d"), FOOT)
        w.m.tapered("white", (MID + s * 3.7, -25.8), [(0.38, FOOT), (0.38, 6.72), (0.48, 6.78), (0.48, 6.9)], 8)  # noqa: E501  # fmt: skip
    for k, half in enumerate((1.9, 1.9, 1.85, 1.85, 2.1, 2.5, 3.0)):
        w.box("stone", MID - half, MID + half, -22.8 - 0.45 * k, -22.0, FOOT, 6.85 - 0.15 * k)
    for s in (-1, 1):
        for reach, top in ((12.5, 7.05), (13.0, 6.87), (13.45, 6.65), (13.95, 6.44), (14.4, 6.25), (14.85, 6.06)):  # noqa: E501  # fmt: skip
            w.box("stone", *sorted((MID + s * 12.0, MID + s * reach)), 0.95, 4.75, FOOT, top)
        for y in (0.8, 4.9):
            w.box("white", *sorted((MID + s * 12.0, MID + s * 15.1)), y - 0.14, y + 0.14, FOOT, 6.7)
            w.box("white", *sorted((MID + s * 14.85, MID + s * 15.4)), y - 0.27, y + 0.27, FOOT, 6.9)  # noqa: E501  # fmt: skip


def _rear(w: _Wood) -> None:
    """The single-storey rooms behind. No open photograph shows their openings."""
    w.box("wall", -2.4, 0.85, 6.1, 19.1, FOOT, 10.75)
    w.box("wall", -10.12, 0.85, 18.9, 24.8, FOOT, 10.75)
    _course(w, "stone", LOW, False, 0.1, 0.05, FOOT, 6.95)
    _course(w, "white", LOW, False, 0.52, 0.05, 10.4, 10.67)
    _course(w, "white", LOW, False, 0.08, 0.05, 10.67, 10.95)
    _brackets(w, LOW, False, 10.4, 0.4, 0.3, 0.8)
    _rails(w, _shift(LOW, -0.17, False), False, 10.93, 11.7, 0.42)
    w.m.prism("roof", [(-2.35, 10.7), (0.3, 10.7), (0.3, 10.85), (-2.35, 11.68)], "y", 6.1, 19.6)
    _hipped(w, (-9.85, 0.3), (19.05, 24.3), 10.8, ((-7.35, 21.72, 12.2), (-2.3, 21.72, 12.2)), 10.7)
    w.m.prism("roof", [(-7.0, 10.75), (-2.8, 10.75), (-4.9, 12.2)], "y", 18.95, 21.72)


def build() -> Model:
    w = _Wood("mcleans_mansion")
    _storeys(w)
    _openings(w)
    _roofs(w)
    _gable(w)
    _front(w)
    for s in (-1, 1):
        _tower(w, s)
    _steps(w)
    _rear(w)
    return w.m.placed(TURN, CENTRE, DATUM)
