# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mansion House, Kawau Island (1845, enlarged 1865, verandahs about 1890).

Sizes: the roofs, the chimneys, the verandahs' edges and the walls come from LiDAR of 2024, and the
openings from four photographs (1898, 1901, 2006 and 2024) whose cameras were worked out from it.
Heights are above NZVD2016. The plan's x axis runs to the right as seen from the beach, and y goes
into the house: the main block with its two verandahs stands at the left and the old wing at the
right (ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e3dfd0", 0.9),
    "cream": ("#d8caa2", 0.9),
    "white": ("#eceeea", 0.7),
    "slate": ("#7d8896", 0.7),
    "hip": ("#a9afb4", 0.7),
    "iron": ("#a3a7a6", 0.6),
    "gutter": ("#3a3a3c", 0.5),
    "glass": ("#27343a", 0.25),
    "door": ("#3c2a22", 0.6),
    "shade": ("#35302a", 0.95),
}

DATUM = 2.2
TURN = 202.81
CENTRE = (0.0, 0.0)
FOOT = 1.7

T8 = math.tan(math.pi / 8)
Q = math.sqrt(0.5)
FRONT = (-5.69, -11.0)  # the middle of the many-sided front of the main block
BAY = (-10.05, -2.72)  # the middle of the many-sided bay on the side
END = (10.3, -7.35)  # the middle of the many-sided end of the old wing
WALL, POSTS, EAVE = 3.07, 5.72, 6.0  # distances from FRONT to the faces
FLOOR = 6.45  # the upper verandah


def _half_ring(c: tuple[float, float], r: float, facing: str) -> Section:
    """The four outer corners of half an octagon, anticlockwise from above."""
    k = r * T8
    if facing == "front":
        return [(c[0] - r, c[1] - k), (c[0] - k, c[1] - r), (c[0] + k, c[1] - r), (c[0] + r, c[1] - k)]  # noqa: E501  # fmt: skip
    s = 1 if facing == "right" else -1
    return [(c[0] + s * k, c[1] - s * r), (c[0] + s * r, c[1] - s * k), (c[0] + s * r, c[1] + s * k), (c[0] + s * k, c[1] + s * r)]  # noqa: E501  # fmt: skip


def _facet(c: tuple[float, float], r: float, turn: float) -> tuple[float, float]:
    """The middle of the face that looks towards ``turn`` (0 is the front)."""
    a = math.radians(turn)
    return (c[0] + r * math.sin(a), c[1] - r * math.cos(a))


class _Wall(Boarded):
    """A piece of a wall in its own axes."""

    frame = "white"

    def sashes(self, t: float, half: float, z0: float, z1: float, panes: int = 2, grow: float = 0.28, pane: str = "glass") -> None:  # noqa: E501  # fmt: skip
        """A sash window in its raised surround, with a sill."""
        for s in (-1, 1):
            a, b = sorted((t + s * half, t + s * (half + grow)))
            self.strip("white", a, b, z0 - 0.06, z1 + 0.06, 0.06, 0.2)
        self.strip("white", t - half - grow, t + half + grow, z1 + 0.06, z1 + grow, 0.06, 0.2)
        self.band("white", t - half - grow - 0.05, t + half + grow + 0.05, z0 - 0.2, z0 - 0.06, 0.13, 0.1)  # noqa: E501  # fmt: skip
        self.strip(pane, t - half, t + half, z0 - 0.06, z1 + 0.06, 0.015)
        bar = "door" if pane == "door" else "white"
        m = (z0 + z1) / 2
        for z, w in ((z0 - 0.02, 0.04), (m, 0.03), (z1 + 0.02, 0.04)):
            self.strip(bar, t - half, t + half, z - w, z + w, 0.04, 0.1)
        for k in range(1, panes):
            x = t - half + 2 * half * k / panes
            self.strip(bar, x - 0.015, x + 0.015, z0, z1, 0.03, 0.1)

    def french(self, t: float, half: float, z0: float, z1: float) -> None:
        """A pair of brown glazed doors."""
        self.strip("door", t - half, t + half, z0, z1, 0.04)
        for s in (-1, 1):
            a, b = sorted((t + s * 0.1, t + s * (half - 0.16)))
            self.strip("glass", a, b, z0 + 0.75, z1 - 0.3, 0.06)

    def round_window(self, t: float, half: float, z0: float, z1: float) -> None:
        arc = arched(half, z0, z1 - half, 6)
        self.flat("white", arched(half + 0.09, z0 - 0.05, z1 - half, 6), t, 0.03)
        self.flat("glass", arc, t, 0.05)
        self.strip("white", t - half, t + half, (z0 + z1) / 2 - 0.03, (z0 + z1) / 2 + 0.03, 0.07)

    def cornice(self, x0: float, x1: float, top: float, out: float) -> None:
        """The plain eave board and the small blocks under it."""
        self.band("white", x0, x1, top - 0.12, top, out, 0.1)
        n = max(1, round((x1 - x0) / 0.36))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.box("white", x - 0.07, x + 0.07, -0.12, 0.05, top - 0.3, top - 0.12)
        self.strip("white", x0, x1, top - 0.5, top - 0.44, 0.03, 0.1)

    def spans(self, length: float) -> None:
        """One bay of the two verandahs between two posts, about its middle."""
        h = length / 2
        self.box("white", -h, h, -0.05, 0.05, 7.29, 7.36)
        self.box("white", -h, h, -0.04, 0.04, 6.54, 6.6)
        n = round(length / 0.166)
        for k in range(n):
            x = -h + (k + 0.5) * length / n
            self.box("white", x - 0.027, x + 0.027, -0.027, 0.027, 6.57, 7.32)
        self.box("white", -h, h, -0.06, 0.06, 9.04, 9.3)
        self.box("white", -h, h, -0.06, 0.06, 6.06, 6.3)
        for z in (5.58, 5.82):
            self.box("white", -h, h, -0.03, 0.03, z - 0.03, z + 0.03)
        n = round(length / 0.24)
        for k in range(n):
            x = -h + (k + 0.5) * length / n
            self.box("white", x - 0.04, x + 0.04, -0.012, 0.012, 5.58, 6.1)
        for z in (9.06, 5.57):  # the brackets beside the posts
            for s in (-1, 1):
                a, b = s * (h - 0.05), s * (h - 0.55)
                part = [(a, z), (b, z), ((a + b) / 2, z - 0.22), (a, z - 0.55)]
                self.m.prism("white", part, "y", -0.02, 0.02)


def _post(w: _Wall, x: float, y: float, upper: bool = True) -> None:
    """A round iron post with its base and capital, on each floor."""
    for z0, capital, z1 in ((2.15, 4.8, 5.6), (FLOOR, 8.43, 9.06)) if upper else ((2.15, 4.8, 5.6),):  # noqa: E501  # fmt: skip
        w.box("white", x - 0.15, x + 0.15, y - 0.15, y + 0.15, z0, z0 + 0.26)
        w.m.tapered("white", (x, y), [(0.085, z0 + 0.2), (0.07, capital + 0.05)], 6)
        w.m.tapered("white", (x, y), [(0.08, capital), (0.1, capital + 0.2), (0.17, capital + 0.28)], 4)  # noqa: E501  # fmt: skip
        w.box("white", x - 0.075, x + 0.075, y - 0.075, y + 0.075, capital + 0.2, z1)


def _verandahs(w: _Wall) -> None:
    """The two verandahs round the front of the main block."""
    inner, outer = _half_ring(FRONT, 3.0, "front"), _half_ring(FRONT, EAVE, "front")
    left, right = -5.75, -11.85
    ins = [(inner[0][0], left), *inner, (inner[3][0], right)]
    outs = [(outer[0][0], left), *outer, (outer[3][0], right)]
    for material, zi, zo, z0 in (("iron", 9.74, 9.43, 9.34), ("white", FLOOR + 0.03, FLOOR - 0.02, FLOOR - 0.1)):  # noqa: E501  # fmt: skip
        roof: dict[str, Point] = {f"i{k}": (*p, zi) for k, p in enumerate(ins)}
        roof |= {f"o{k}": (*p, zo) for k, p in enumerate(outs)}
        faces = [f for k in range(5) for f in (f"i{k} o{k} o{k + 1}", f"i{k} o{k + 1} i{k + 1}")]
        w.mesh(material, (roof, ",".join(faces)), z0)
    for z0, z1 in ((9.3, 9.42), (FLOOR - 0.12, FLOOR - 0.03)):  # gutters
        for (a, b), turn in zip(itertools.pairwise(outs), (-90, -45, 0, 45, 90), strict=True):
            g = _Wall("gutter")
            h = math.dist(a, b) / 2
            g.box("gutter", -h - 0.03, h + 0.03, -0.07, 0.05, z0, z1)
            w.put(g, turn, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
    ring = _half_ring(FRONT, POSTS, "front")
    x0, x1 = ring[0][0], ring[3][0]
    posts = [(x0, -6.4), (x0, -8.72), (x0, -11.05), ring[0]]
    for a, b in itertools.pairwise(ring):
        posts += [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), b]
    posts.append((x1, -12.4))
    for x, y in posts:
        _post(w, x, y)
    turns = (-90, -90, -90, -45, -45, 0, 0, 45, 45, 90)
    for (a, b), turn in zip(itertools.pairwise(posts), turns, strict=True):
        s = _Wall("span")
        s.spans(math.dist(a, b))
        w.put(s, turn, ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2))
    w.upright("iron", [(-8.7, left), *outs], FOOT, 2.17)


def _main(w: _Wall) -> None:
    """The main block: a hipped roof over two floors, with a many-sided front and side bay."""
    ring = _half_ring(FRONT, WALL, "front")
    w.upright("wall", [(ring[0][0], 7.95), *ring, (ring[3][0], 7.95)], FOOT, 10.15)
    ring = _half_ring(BAY, 3.14, "left")
    w.upright("wall", [(-6.5, ring[3][1]), (-6.5, ring[0][1]), *ring], FOOT, 10.12)
    e = _half_ring(FRONT, 3.5, "front")
    roof: dict[str, Point] = {
        "r": (*FRONT, 12.47), "s": (FRONT[0], 4.74, 12.47), "a": (e[0][0], 8.28, 10.23),
        **{k: (*p, 10.23) for k, p in zip("bcde", e, strict=True)}, "f": (e[3][0], 8.28, 10.23),
    }  # fmt: skip
    w.mesh("slate", (roof, "r a b,r s a,r b c,r c d,r d e,r e f,r f s,s f a"), 10.12)
    _hips(w, roof, "s a,s f,r b,r c,r d,r e,r s")
    b = _half_ring(BAY, 3.52, "left")
    roof = {
        "r": (*BAY, 12.45), "s": (-5.7, BAY[1], 12.45), "a": (-5.7, b[0][1], 10.2),
        **{k: (*p, 10.2) for k, p in zip("bcde", b, strict=True)}, "f": (-5.7, b[3][1], 10.2),
    }  # fmt: skip
    w.mesh("slate", (roof, "r a b,r s a,r b c,r c d,r d e,r e f,r f s"), 10.1)
    _hips(w, roof, "r b,r c,r d,r e,r s")

    for turn in (-45, 0, 45):
        f = _Wall("face")
        f.strip("cream", -1.25, 1.25, 2.15, 5.95, 0.005, 0.1)
        if turn:
            f.sashes(0.0, 0.5, 7.5, 9.27)
            f.sashes(0.0, 0.52, 2.95, 5.46)
        else:
            f.french(0.0, 0.72, FLOOR, 9.46)
            f.sashes(0.0, 0.545, 2.95, 5.48)
        f.cornice(-1.27, 1.27, 10.2, 0.4)
        w.put(f, turn, _facet(FRONT, WALL, turn))
    for turn in (-45, -90, -135):
        f = _Wall("bay")
        f.sashes(0.0, 0.5, 7.42, 9.28)
        f.sashes(0.0, 0.53, 2.82, 5.4)
        f.band("wall", -1.32, 1.32, 6.26, 6.62, 0.05, 0.1)
        f.band("wall", -1.32, 1.32, FOOT, 2.5, 0.05, 0.1)
        f.cornice(-1.3, 1.3, 10.18, 0.36)
        w.put(f, turn, _facet(BAY, 3.14, turn))
    f = _Wall("bay front")  # under the verandahs
    f.french(0.0, 0.65, FLOOR, 9.3)
    f.french(0.0, 0.5, 2.3, 5.42)
    f.strip("cream", -1.25, -0.5, 2.15, 5.95, 0.005, 0.1)
    f.strip("cream", 0.5, 1.28, 2.15, 5.95, 0.005, 0.1)
    w.put(f, 0, (BAY[0], BAY[1] - 3.14))

    f = _Wall("side")  # towards the garden; along it, x is minus the plan's y
    for y in (7.0, 5.52, 4.02):
        f.round_window(-y, 0.2, 7.38, 9.13)
    f.band("white", -7.35, -3.65, 6.98, 7.16, 0.1, 0.1)
    f.round_window(-7.0, 0.2, 3.45, 4.89)
    f.sashes(-1.77, 0.42, 7.3, 9.27)
    f.band("wall", -7.95, -0.5, 6.28, 6.4, 0.05, 0.1)
    f.cornice(-8.0, -0.5, 10.2, 0.38)
    w.put(f, -90, (FRONT[0] - WALL, 0.0))
    f = _Wall("court")  # along it, x is the plan's y
    f.french(1.75, 0.55, 5.9, 8.7)
    f.sashes(5.3, 0.5, 6.75, 8.56)
    f.strip("glass", -3.38, -2.18, 9.1, 9.65, 0.03)
    f.sashes(5.3, 0.5, 3.1, 4.9)
    f.strip("door", 2.0, 2.9, 2.3, 4.5, 0.04)
    f.cornice(-11.7, 8.0, 10.2, 0.38)
    w.put(f, 90, (FRONT[0] + WALL, 0.0))
    f = _Wall("back")
    f.cornice(-WALL, WALL, 10.2, 0.3)
    w.put(f, 180, (FRONT[0], 7.95))


def _hips(w: _Wall, roof: dict[str, Point], pairs: str, r: float = 0.05) -> None:
    """Pale metal strips on the hips and ridges."""
    for pair in pairs.split(","):
        a, b = (roof[k] for k in pair.split())
        w.m.rod("hip", a, b, r, r, 4)


def _porch(w: _Wall) -> None:
    """The entrance porch on the side, and the low room beside it."""
    f = _Wall("porch")
    arc = arched(0.8, 2.15, 4.56, 8)
    f.strip("shade", -2.6, -0.85, 2.0, 5.5, -0.3, 0.6)
    for s, edge in ((1, -0.66), (-1, -3.85)):
        half = sorted((p for p in arc if p[1] >= 4.56 and p[0] * s > -1e-9), key=lambda p: p[1])
        part = [(edge, 6.2), (edge, FOOT), (-1.7 + s * 0.8, FOOT)]
        part += [(-1.7 + u, z) for u, z in half]
        f.on("wall", [*part, (-1.7, 6.2)], 0.0, 0.0, 0.3)
    f.band("white", -3.9, -0.66, 5.75, 5.83, 0.05, 0.1)
    f.cornice(-3.95, -0.66, 6.5, 0.25)
    w.put(f, -90, (-11.1, 0.0))
    w.box("wall", -10.6, -8.6, 0.4, 3.85, FOOT, 6.4)
    w.box("wall", -11.1, -10.6, 3.55, 3.85, FOOT, 6.4)
    roof: dict[str, Point] = {
        "a": (-11.38, 0.5, 6.5), "b": (-11.38, 4.05, 6.5), "c": (-8.7, 4.05, 6.55),
        "d": (-8.7, 2.4, 7.07), "e": (-8.7, 0.5, 7.07), "f": (-10.9, 2.4, 6.7),
        "g": (-10.9, 0.5, 6.7),
    }  # fmt: skip
    w.mesh("iron", (roof, "a b f,a f g,b c d,b d f,g f d,g d e"), 6.42)
    w.m.prism("wall", [(-10.5, FOOT), (-8.6, FOOT), (-8.6, 5.7), (-10.5, 4.65)], "y", 3.8, 6.15)
    w.m.prism("iron", [(-10.7, 4.68), (-8.7, 5.72), (-8.7, 5.82), (-10.7, 4.78)], "y", 3.85, 6.28)
    f = _Wall("low room")
    f.strip("glass", -4.75, -4.35, 3.15, 4.15, 0.03)
    f.band("white", -4.85, -4.25, 3.05, 3.15, 0.08, 0.1)
    w.put(f, -90, (-10.5, 0.0))
    w.box("door", -10.05, -9.35, 6.1, 6.18, 2.2, 4.3)


def _wing_roofs(w: _Wall) -> None:
    e = _half_ring(END, 3.05, "right")
    roof: dict[str, Point] = {
        "r": (*END, 9.57), "s": (0.45, END[1], 9.57), "a": (-2.5, e[0][1], 7.87),
        "b": (*e[0], 7.87), "c": (*e[1], 7.87), "d": (*e[2], 7.87), "e": (*e[3], 7.87),
        "f": (-2.5, e[3][1], 7.87),
    }  # fmt: skip
    w.mesh("slate", (roof, "s a b,s b r,r b c,r c d,r d e,r e s,s e f,s f a"), 7.78)
    _hips(w, roof, "s a,s r,r b,r c")
    roof = {
        "a": (-2.35, -7.5, 7.97), "b": (4.85, -7.5, 7.97), "c": (4.85, -0.25, 7.97), "d": (-2.35, -0.25, 7.97),  # noqa: E501
        "p": (0.45, -7.4, 9.56), "q": (1.8, -7.4, 9.56), "r": (1.8, -3.1, 9.56), "s": (0.45, -3.1, 9.56),  # noqa: E501
    }  # fmt: skip
    w.mesh("slate", (roof, "p q r,p r s,a p s,a s d,q b c,q c r,s r c,s c d,a b q,a q p"), 7.78)
    roof = {
        "a": (3.5, -5.45, 7.9), "b": (10.42, -5.45, 7.9), "c": (10.42, 1.43, 7.9), "d": (3.5, 1.43, 7.9),  # noqa: E501
        "r": (7.05, -1.6, 10.13),
    }  # fmt: skip
    w.mesh("slate", (roof, "r a b,r b c,r c d,r d a"), 7.78)
    _hips(w, roof, "r c,r d")
    section = [(-0.5, 7.8), (1.43, 7.8), (1.43, 7.92), (0.38, 8.66), (-0.5, 8.06)]
    w.m.prism("slate", section, "x", -2.4, 5.0)


def _vented(w: _Wall, x: tuple[float, float], y: tuple[float, float], foot: float, top: float) -> None:  # noqa: E501  # fmt: skip
    """A chimney whose cap stands on small piers. ``x`` and ``y`` are the sizes of the cap."""
    (x0, x1), (y0, y1) = x, y
    i = 0.24
    w.box("white", x0 + i, x1 - i, y0 + i, y1 - i, foot, top - 0.7)
    w.box("white", x0 + 0.14, x1 - 0.14, y0 + 0.14, y1 - 0.14, top - 0.72, top - 0.58)
    w.box("shade", x0 + 0.3, x1 - 0.3, y0 + 0.3, y1 - 0.3, top - 0.6, top - 0.26)
    w.box("white", x0, x1, y0, y1, top - 0.28, top)
    nx, ny = (4, 3) if x1 - x0 > y1 - y0 else (3, 4)
    for a in range(nx):
        for b in range(ny):
            if 0 < a < nx - 1 and 0 < b < ny - 1:
                continue
            px = x0 + 0.22 + (x1 - x0 - 0.44) * a / (nx - 1)
            py = y0 + 0.22 + (y1 - y0 - 0.44) * b / (ny - 1)
            w.box("white", px - 0.07, px + 0.07, py - 0.07, py + 0.07, top - 0.6, top - 0.26)


def _plain(w: _Wall, x: tuple[float, float], y: tuple[float, float], foot: float, top: float) -> None:  # noqa: E501  # fmt: skip
    (x0, x1), (y0, y1) = x, y
    w.box("white", x0 + 0.13, x1 - 0.13, y0 + 0.13, y1 - 0.13, foot, top)
    w.box("white", x0, x1, y0, y1, top - 0.34, top - 0.14)
    w.box("white", x0 + 0.07, x1 - 0.07, y0 + 0.07, y1 - 0.07, top - 0.44, top - 0.34)


def _chimneys(w: _Wall) -> None:
    _plain(w, (-6.5, -4.8), (-0.15, 0.9), 12.0, 13.92)
    _plain(w, (-3.45, -2.2), (-9.43, -7.73), 10.6, 13.17)
    _vented(w, (-1.3, 0.72), (-5.8, -4.38), 8.2, 12.47)
    _vented(w, (5.42, 7.2), (-5.82, -4.38), 8.0, 12.47)
    _vented(w, (9.15, 10.6), (-3.46, -1.33), 7.5, 12.47)
    _plain(w, (-3.43, -2.38), (12.33, 13.54), 9.5, 11.37)
    _plain(w, (-1.1, -0.15), (12.38, 13.6), 9.5, 11.32)
    _plain(w, (-10.13, -8.93), (14.53, 15.52), 8.3, 10.67)


def _wing(w: _Wall) -> None:
    """The old wing, with its many-sided end and the low verandah along the front."""
    ring = _half_ring(END, 2.7, "right")
    w.upright("wall", [(-2.7, ring[0][1]), *ring, (-2.7, ring[3][1])], FOOT, 7.8)
    w.box("wall", 4.15, 10.1, -5.0, 1.15, FOOT, 7.8)
    w.box("wall", -2.7, 4.2, -5.0, 0.0, FOOT, 7.8)
    _wing_roofs(w)
    f = _Wall("wing front")
    for t in (3.33, 6.75):
        f.sashes(t, 0.385, 5.97, 7.45)
    f.strip("cream", -2.6, 10.9, 2.15, 5.6, 0.005, 0.1)
    f.strip("door", -0.39, 0.4, 2.2, 4.7, 0.04)
    f.strip("door", 2.71, 4.12, 2.2, 4.7, 0.04)
    f.sashes(6.78, 0.4, 2.75, 4.6, 2, 0.1)
    f.band("gutter", -2.4, END[0] + 1.25, 7.74, 7.87, 0.33, 0.1)
    w.put(f, 0, (0.0, END[1] - 2.75))
    for turn in (45, 90, 135):
        f = _Wall("end")
        f.sashes(0.0, 0.5, 5.72, 7.5)
        f.sashes(0.0, 0.5, 2.6, 4.46)
        f.band("gutter", -1.25, 1.25, 7.74, 7.87, 0.33, 0.1)
        w.put(f, turn, _facet(END, 2.7, turn))
    f = _Wall("wing side")
    f.sashes(-0.1, 0.45, 5.98, 7.5, 2, 0.12)
    f.strip("glass", -0.3, 0.38, 4.42, 4.79, 0.03)
    f.band("gutter", -2.6, 1.4, 7.74, 7.87, 0.33, 0.1)
    w.put(f, 90, (10.1, 0.0))

    y0 = END[1] - 2.7
    curve = [(y0, 5.63), (-10.4, 5.36), (-10.7, 5.17), (-11.05, 4.98), (-11.5, 4.82), (-12.0, 4.7), (-12.48, 4.62)]  # noqa: E501  # fmt: skip
    w.m.prism("iron", [(y0, 4.55), *curve, (-12.48, 4.55)], "x", -2.55, 11.4)
    for k in range(13):  # the rolls of the iron roof
        x = 1.0 + 0.885 * (k - 2)
        low = [(y, z - 0.03) for y, z in (curve[1], curve[3], curve[4], curve[6])]
        for (a, b), (c, d) in itertools.pairwise(low):
            w.m.prism("iron", [(a, b), (c, d), (c, d + 0.08), (a, b + 0.08)], "x", x - 0.025, x + 0.025)  # noqa: E501  # fmt: skip
    w.box("gutter", -2.1, 11.45, -12.56, -12.46, 4.53, 4.64)
    w.box("white", -2.0, 11.35, -12.38, -12.24, 4.4, 4.58)
    for k in range(7):
        x = 0.94 + 1.76 * (k - 1)
        w.box("white", x - 0.065, x + 0.065, -12.375, -12.245, 2.15, 4.42)
        for s in (-1, 1):
            part = [(x + s * 0.06, 4.42), (x + s * 0.34, 4.42), (x + s * 0.06, 4.18)]
            w.m.prism("white", part, "y", -12.33, -12.29)
    w.box("iron", -2.0, 11.3, -12.5, y0, FOOT, 2.17)


def _tower(w: _Wall) -> None:
    """The small arched tower at the head of the outside stair, and the stair itself."""
    x0, x1, y0, y1 = 10.05, 11.95, -4.78, -2.68
    w.box("wall", x0, x1, y0, y1, FOOT, 5.1)
    w.box("wall", x0, x1, y0, y1, 8.0, 8.5)
    w.box("wall", x0, 10.35, y0, y1, 5.0, 8.1)
    w.box("glass", 10.34, 10.38, -4.25, -3.1, 5.1, 7.7)
    w.box("wall", x0, x1, y0, y0 + 0.25, 5.0, 8.1)
    for a, b in ((y0, -4.29), (-3.07, y1)):
        w.box("wall", x1 - 0.3, x1, a, b, 5.0, 8.1)
    for s in (-1, 1):  # the corners above the arch
        m, half = -3.68, 0.61
        arc = [(m + s * half * math.sin(t), 7.49 + half * math.cos(t)) for t in (math.pi / 8 * k for k in range(5))]  # noqa: E501  # fmt: skip
        w.m.prism("wall", [(m + s * half, 8.12), (m, 8.12), *arc], "x", x1 - 0.3, x1)
    w.box("white", x1 - 0.2, x1, -4.29, -3.07, 5.8, 5.92)
    for k in range(4):
        y = -4.145 + 0.31 * k
        w.box("white", x1 - 0.17, x1 - 0.05, y - 0.06, y + 0.06, 5.1, 5.84)
    w.box("white", x1, x1 + 0.06, y0, y1, 5.0, 5.12)
    f = _Wall("tower")
    f.sashes(-3.65, 0.2, 3.55, 4.42, 2, 0.1)
    f.cornice(y0, y1, 8.55, 0.2)
    w.put(f, 90, (x1, 0.0))
    f = _Wall("tower back")
    f.cornice(-x1, -10.3, 8.55, 0.2)
    w.put(f, 180, (0.0, y1))
    f = _Wall("tower front")
    f.cornice(10.3, x1, 8.55, 0.2)
    w.put(f, 0, (0.0, y0))
    a, b, c, d = 9.7, 12.18, -5.03, -2.5
    w.pyramid("slate", [(a, c), (b, c), (b, d), (a, d)], 8.53, (10.95, -3.76, 9.82))
    w.m.rod("white", (10.95, -3.76, 9.7), (10.95, -3.76, 10.2), 0.07, 0.04, 6)

    steps = 11
    rise, run = (5.05 - 3.1) / steps, 2.85 / steps
    for k in range(steps):  # down towards the back, along the wall
        y = y1 + k * run
        w.box("white", 10.0, 11.6, y - 0.05, y + run, FOOT, 5.05 - (k + 1) * rise + rise / 2)
    w.box("white", 10.0, 11.9, 0.1, 1.15, FOOT, 3.1)
    for k in range(6):  # and then away from the wall
        x = 11.9 + 0.24 * k
        w.box("white", x - 0.05, x + 0.24, 0.1, 1.15, FOOT, 3.1 - 0.155 * (k + 1))
    w.m.prism("wall", [(y1, FOOT), (0.1, FOOT), (0.1, 3.3), (y1, 5.2)], "x", 11.6, 11.95)
    w.m.prism("white", [(y1, 5.72), (0.1, 3.85), (0.1, 3.97), (y1, 5.84)], "x", 11.64, 11.92)
    for k in range(9):
        y = y1 + 0.2 + 0.3 * k
        z = 5.72 - (y - y1) * 0.66
        w.box("white", 11.72, 11.84, y - 0.05, y + 0.05, z - 0.62, z + 0.03)
    for y in (0.1, 1.35):
        w.box("white", 11.6, 12.0, y - 0.2, y + 0.2, FOOT, 4.35)
        w.box("white", 11.54, 12.06, y - 0.26, y + 0.26, 4.35, 4.48)


def _back(w: _Wall) -> None:
    """The back wing, the passage that joins it to the main block, and the low stores."""
    w.box("wall", -12.9, 5.5, 10.3, 15.33, FOOT, 8.25)
    roof: dict[str, Point] = {
        "r": (-10.15, 12.86, 10.05), "s": (3.0, 12.86, 10.05), "a": (-13.2, 9.85, 8.28),
        "b": (5.9, 9.85, 8.28), "c": (5.9, 15.85, 8.28), "d": (-13.2, 15.85, 8.28),
    }  # fmt: skip
    w.mesh("slate", (roof, "r a b,r b s,s b c,s c d,s d r,r d a"), 8.18)
    _hips(w, roof, "r a,r d,s b,s c,r s")
    w.box("wall", -8.7, -2.3, 7.9, 10.4, FOOT, 7.95)
    w.m.prism("slate", [(-9.35, 7.7), (-2.3, 7.7), (-2.3, 8.2), (-5.5, 10.03), (-9.35, 7.83)], "y", 7.9, 12.8)  # noqa: E501  # fmt: skip
    section = [(-3.1, 7.9), (-0.35, 7.9), (-0.35, 8.24), (-1.7, 8.92), (-3.1, 8.3)]
    w.m.prism("slate", section, "y", 7.9, 11.2)
    f = _Wall("back end")
    f.sashes(-12.97, 0.45, 6.35, 7.81, 2, 0.1)
    f.cornice(-15.33, -10.3, 8.28, 0.28)
    w.put(f, -90, (-12.9, 0.0))
    f = _Wall("back wall")  # along it, x is minus the plan's x
    for x in (3.85, 1.1, -5.6):
        f.sashes(-x, 0.42, 6.3, 7.75, 2, 0.1)
    for x in (3.85, -5.6, -10.5):
        f.sashes(-x, 0.42, 3.25, 4.95, 2, 0.1)
    f.cornice(-5.5, 12.9, 8.28, 0.5)
    w.put(f, 180, (0.0, 15.33))
    f = _Wall("court")
    f.sashes(2.0, 0.45, 6.35, 7.75, 3, 0.1)
    f.cornice(-0.9, 5.5, 8.28, 0.42)
    w.put(f, 0, (0.0, 10.3))

    w.box("wall", 6.85, 10.1, 1.0, 15.5, FOOT, 5.05)
    roof = {
        "r": (8.48, 0.9, 6.32), "s": (8.48, 14.1, 6.32), "a": (6.5, 0.9, 4.98),
        "b": (10.42, 0.9, 4.98), "c": (10.42, 15.6, 4.98), "d": (6.5, 15.6, 4.98),
    }  # fmt: skip
    w.mesh("slate", (roof, "r a d,r d s,s d c,s c b,s b r"), 4.9)
    w.box("wall", 7.25, 11.15, 15.4, 19.1, FOOT, 4.95)
    w.box("iron", 7.05, 11.35, 15.35, 19.28, 4.93, 5.05)


def _balcony(w: _Wall) -> None:
    """The balcony of the main block towards the court, and the galleries that go on from it."""
    w.m.prism("iron", [(-2.7, 9.6), (-0.35, 9.0), (-0.35, 9.12), (-2.7, 9.78)], "y", -0.5, 7.85)
    _gallery(w, (1.2, 2.82, 4.5, 6.2, 7.85), 2.3, (5.75, 6.15, 9.1), (0, 1, 3, 4))
    _gallery(w, (8.3, 9.75), 1.9, (5.4, 5.75, 8.0), (1,))
    g = _Wall("gallery")  # behind the old wing, along its back wall
    _gallery(g, (-3.95, -1.95, 0.05, 1.9), 1.2, (4.95, 5.28, 7.95), (0, 1, 2, 3))
    w.put(g, 90, (0.0, 1.68))


def _gallery(w: _Wall, ys: tuple[float, ...], deep: float, z: tuple[float, float, float], piers: tuple[int, ...]) -> None:  # noqa: E501  # fmt: skip
    """An open gallery on piers: its floor, posts and panelled rail at x = -0.45."""
    under, floor, top = z
    w.box("white", -0.4 - deep, -0.38, ys[0] - 0.12, ys[-1] + 0.1, under, floor)
    for k, y in enumerate(ys):
        w.box("white", -0.52, -0.38, y - 0.07, y + 0.07, floor, top)
        if k in piers:
            w.box("wall", -0.72, -0.42, y - 0.15, y + 0.15, FOOT, under)
    w.box("white", -0.51, -0.39, ys[0], ys[-1], top - 0.25, top)
    for h in (0.15, 0.8):
        w.box("white", -0.49, -0.41, ys[0], ys[-1], floor + h - 0.04, floor + h + 0.04)
    for a, b in itertools.pairwise(ys):
        for k in range(1, 4):
            y = a + (b - a) * k / 4
            w.box("white", -0.48, -0.42, y - 0.06, y + 0.06, floor + 0.15, floor + 0.8)


def build() -> Model:
    w = _Wall("mansion_house_kawau")
    _main(w)
    _verandahs(w)
    _porch(w)
    _wing(w)
    _tower(w)
    _back(w)
    _balcony(w)
    _chimneys(w)
    return w.m.placed(TURN, CENTRE, DATUM)
