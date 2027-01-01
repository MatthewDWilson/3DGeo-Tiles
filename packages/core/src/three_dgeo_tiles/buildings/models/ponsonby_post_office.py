# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Ponsonby Post Office in Auckland (1912), with its clock tower (1913).

Sizes: the plan, the roofs, the tower and the heights come from LiDAR of Auckland, and the
openings and mouldings from photographs of 2012 and 2026 whose cameras were worked out from it.
In this file, heights count from 53 m. The plan's x axis runs to the right as seen from the
entrance, and y goes from the front to the back (ADR 0156)."""

from __future__ import annotations

import math
from collections.abc import Sequence

from three_dgeo_tiles.buildings.models.church import disc
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, bow, rect, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e6e3da", 0.8),
    "trim": ("#f1efe8", 0.7),
    "recess": ("#cbbfa9", 0.85),
    "joint": ("#a9a59a", 0.9),
    "plinth": ("#3b3a3c", 0.8),
    "roof": ("#8f9190", 0.6),
    "dome": ("#3a3b40", 0.5),
    "frame": ("#33292a", 0.6),
    "glass": ("#56646b", 0.2),
    "timber": ("#8a7f70", 0.8),
    "dial": ("#eceef0", 0.5),
    "black": ("#1e1f22", 0.6),
}

DATUM = 53.0
TURN = -80.0
CENTRE = (0.0, 0.0)
FOOT = -1.8  # the bottom of the model

LEFT, RIGHT, FACE = -3.73, 2.54, -12.69  # the corners and the line of the entrance front
MIDDLE = -0.55
SOUTH, NORTH = 74.2, -56.76  # the turns of the two long fronts
SOUTH_END, NORTH_END = 24.0, 10.3
STRING, CORNICE, RAIL, CAP, PANEL = 6.2, 11.1, 12.7, 13.03, 13.46  # tops
TOWER, TOWER_FACE, HALF = -0.58, -12.33, 1.91
EAVES, GABLE, KNEE = 18.73, 19.7, 1.33
CLOCK = 17.28


class _Part(Boarded):
    """A piece of a front in its own axes: x to the right as seen from the street."""

    def ribbon(self, material: str, outer: Section, inner: Section, out: float, back: float) -> None:  # noqa: E501  # fmt: skip
        """A bent bar between two lines on the wall, from ``back`` behind it to ``out`` in
        front. Both lines run from right to left, ``outer`` above ``inner``."""
        v: list[Point] = []
        for (a, b), (c, d) in zip(outer, inner, strict=True):
            v += [(a, -out, b), (a, back, b), (c, back, d), (c, -out, d)]
        tris: list[tuple[int, int, int]] = [(0, 1, 2), (0, 2, 3)]
        for k in range(len(outer) - 1):
            p, q = 4 * k, 4 * k + 4
            for i in range(4):
                j = (i + 1) % 4
                tris += [(p + i, q + i, q + j), (p + i, q + j, p + j)]
        e = 4 * (len(outer) - 1)
        tris += [(e, e + 2, e + 1), (e, e + 3, e + 2)]
        self.m.add(material, v, [(a, c, b) for a, b, c in tris])

    def lines(self, x0: float, x1: float, heights: Sequence[float], out: float) -> None:
        """The level joints in a pier."""
        for z in heights:
            self.strip("joint", x0, x1, z - 0.018, z + 0.018, out, 0.05)

    def pier(self, x0: float, x1: float, z0: float, z1: float, out: float = 0.0, deep: float = 0.5) -> None:  # noqa: E501  # fmt: skip
        self.box("wall", x0, x1, -out, deep, z0, z1)

    def turning(self, material: str, outline: Section, sides: int, at: tuple[float, float]) -> None:
        part = Model("turning")
        part.turned(material, outline, sides)
        self.put_model(part, 0, at)


def _sash(p: _Part, x: float, half: float, z0: float, z1: float, out: float, rows: Sequence[float] = (0.27, 0.5, 0.77)) -> None:  # noqa: E501  # fmt: skip
    """A window of two sliding sashes, with its dark frame."""
    p.flat("frame", rect(half, z0, z1), x, out)
    p.flat("glass", rect(half - 0.07, z0 + 0.14, z1 - 0.06), x, out + 0.01)
    p.strip("frame", x - 0.018, x + 0.018, z0 + 0.1, z1 - 0.03, out + 0.02)
    for part in rows:
        z = z1 - part * (z1 - z0)
        t = 0.035 if part == 0.5 else 0.018
        p.strip("frame", x - half + 0.03, x + half - 0.03, z - t, z + t, out + 0.02)


def _upper_window(p: _Part, x: float) -> None:
    """A window of the upper floor in its moulded frame, with a tall keystone."""
    z0, z1, half = 7.06, 9.53, 0.6
    for s in (-1, 1):
        p.strip("trim", *span(x + s * half, x + s * 0.9), z0, 9.9, 0.03, 2.5)
        p.strip("trim", *span(x + s * 0.2, x + s * half), z1, z1 + 0.2, 0.01, 2.5)
    p.on("trim", [(-0.19, 9.5), (0.19, 9.5), (0.24, 9.96), (-0.24, 9.96)], x, 0.06, 0.3)
    _sash(p, x, half, z0, z1, -0.12)


def _arched_sash(p: _Part, x: float, half: float, sill: float, spring: float, rise: float) -> None:
    def shape(w: float, low: float, up: float) -> Section:
        return [(-w, low), (w, low), *bow(w, up, spring, 8)]

    p.flat("frame", shape(half, sill, rise), x, -0.11)
    p.flat("glass", shape(half - 0.09, sill + 0.17, rise - 0.08), x, -0.1)
    p.strip("frame", x - 0.06, x + 0.06, sill + 0.1, spring + rise - 0.03, -0.09)
    p.strip("frame", x - half + 0.03, x + half - 0.03, spring - 0.28, spring - 0.14, -0.085)


def _arch(p: _Part, x: float, half: float, x0: float, x1: float, apart: float) -> None:
    """The ground floor of a wide bay, between ``x0`` and ``x1``: an arch over two windows."""
    spring, crown = 4.08, 5.4
    over = bow(half, crown - spring, spring, 12)
    for s, side in ((1, over[:7]), (-1, over[6:][::-1])):
        edge = x1 - x if s > 0 else x0 - x
        p.on("wall", [(edge, spring), *side, (0.0, 5.9), (edge, 5.9)], x, 0.0, 0.5)
        p.pier(*span(x + edge, x + s * half), FOOT, spring)
    p.box("wall", x - half, x + half, 0.0, 0.5, FOOT, 2.1)
    p.box("trim", x - half - 0.02, x + half + 0.02, -0.12, 0.5, 2.08, 2.33)
    for s in (-1, 1):
        _arched_sash(p, x + s * apart, 0.78, 2.33, 4.03, 0.7)
        p.turning("trim", [(0.02, 4.55), (0.12, 4.7), (0.13, 4.92), (0.03, 5.05)], 5, (x + s * 0.55, 0.12))  # noqa: E501  # fmt: skip
        p.strip("trim", *span(x + s * 0.2, x + s * 0.27), 2.5, 4.6, -0.12)
    p.on("trim", [(-0.14, 4.75), (0.14, 4.75), (0.19, 5.85), (-0.19, 5.85)], x, 0.05, 0.3)
    p.turning("trim", [(0.02, 4.1), (0.09, 4.6), (0.03, 4.78)], 5, (x, 0.12))
    for deg in (22, 36, 50, 64, 77, 103, 116, 130, 144, 158):
        a = math.radians(deg)
        c, n = math.cos(a), math.sin(a)
        top = min(0.62, (5.78 - spring - 1.36 * n) / n)
        p.bar("joint", (x + (half + 0.03) * c, spring + 1.35 * n), (x + (half + 0.03 + top) * c, spring + (1.35 + top) * n), 0.014, 0.012, 0.05)  # noqa: E501  # fmt: skip


def _wide_bay(p: _Part, x: float, x0: float, x1: float, apart: float, half: float) -> None:
    """A bay with two windows on each floor. ``x0`` and ``x1`` are the middles of its piers."""
    _arch(p, x, half, x0, x1, 1.4 if apart > 1.2 else 1.24)
    for s in (-1, 1):
        w = x + s * apart
        _upper_window(p, w)
        p.box("trim", w - 0.95, w + 0.95, -0.06, 0.3, 6.84, 7.05)
        p.box("wall", w - 0.88, w + 0.88, 0.02, 0.3, 6.1, 6.9)


def _narrow_bay(p: _Part, x: float, door: bool) -> None:
    """The bay under the small arched gable: one window above, a door or a small window below."""
    _upper_window(p, x)
    p.box("trim", x - 1.0, x + 1.0, -0.06, 0.3, 6.84, 7.05)
    p.box("wall", x - 0.92, x + 0.92, 0.02, 0.3, 6.1, 6.9)
    if door:
        p.box("wall", x - 1.4, x + 1.4, 0.0, 0.5, 4.0, 5.9)
        for s in (-1, 1):
            p.pier(*span(x + s * 0.97, x + s * 1.5), FOOT, 4.05)
            p.box("trim", *span(x + s * 1.02, x + s * 1.5), -0.1, 0.3, 4.15, 5.85)
            p.box("trim", *span(x + s * 0.97, x + s * 1.55), -0.2, 0.3, 3.95, 4.17)
        p.box("trim", x - 0.98, x + 0.98, 0.0, 0.5, 3.72, 4.02)
        for k in range(14):
            p.strip("joint", x - 0.91 + 0.135 * k, x - 0.86 + 0.135 * k, 3.77, 3.89, 0.01, 0.05)
        p.strip("frame", x - 0.97, x + 0.97, 1.0, 3.74, -0.1, 0.3)
        p.box("wall", x - 0.97, x + 0.97, 0.0, 0.5, FOOT, 1.02)
        p.flat("trim", disc(0.6, 4.78), x, 0.02)
        p.flat("glass", disc(0.47, 4.78), x, 0.03)
        for a, b in (((-0.45, 4.78), (0.45, 4.78)), ((0.0, 4.33), (0.0, 5.23))):
            p.bar("frame", (x + a[0], a[1]), (x + b[0], b[1]), 0.02, 0.04, 0.05)
        return
    p.box("wall", x - 2.15, x + 2.6, 0.0, 0.5, FOOT, 5.9)
    p.box("trim", x - 0.78, x + 0.78, -0.05, 0.2, 2.0, 4.1)
    p.box("trim", x - 0.95, x + 0.95, -0.12, 0.2, 2.03, 2.27)
    _sash(p, x, 0.45, 2.3, 3.9, 0.07, (0.5,))
    p.on("trim", [(-1.0, 4.35), (1.0, 4.35), (0.75, 4.58), (-0.75, 4.58)], x, 0.2, 0.2)
    p.on("trim", [(-0.15, 4.0), (0.15, 4.0), (0.24, 4.85), (-0.24, 4.85)], x, 0.24, 0.2)


def _frieze(p: _Part, x0: float, x1: float, gaps: Sequence[tuple[float, float]], out: float = 0.0) -> None:  # noqa: E501  # fmt: skip
    """The band over the upper windows, with the blocks that carry the cornice."""
    p.box("wall", x0, x1, -out, 0.5, 9.97, 11.0)
    n = round((x1 - x0) / 0.66)
    for k in range(n):
        x = x0 + (k + 0.5) * (x1 - x0) / n
        if not any(a - 0.1 < x < b + 0.1 for a, b in gaps):
            p.strip("trim", x - 0.15, x + 0.15, 10.76, 10.98, out + 0.42, 1.0)


def _arched_gable(p: _Part, x: float) -> None:
    """The small arched gable over a narrow bay, with the tall panel behind it."""
    top = [(a, CORNICE + 1.17 * math.sin(math.acos(a / 2.06) * 1.0)) for a in (2.06, 1.85, 1.5, 1.05, 0.5, 0.0, -0.5, -1.05, -1.5, -1.85, -2.06)]  # noqa: E501  # fmt: skip
    low = [(a * 0.83, CORNICE + (z - CORNICE) * 0.7) for a, z in top]
    p.on("wall", [(-2.0, 10.9), (2.0, 10.9), *low], x, 0.02, 0.4)
    p.ribbon("trim", [(x + a, z) for a, z in top], [(x + a, z) for a, z in low], 0.58, 0.1)
    p.box("trim", x - 1.8, x + 1.8, -0.12, 0.3, 12.42, PANEL)
    p.box("wall", x - 2.15, x + 2.15, -0.02, 0.4, CORNICE - 0.1, 12.75)
    for s in (-1, 1):
        p.box("trim", *span(x + s * 1.2, x + s * 1.8), -0.12, 0.3, 12.25, 12.45)
        p.on("trim", [(s * 1.8, 12.7), (s * 2.25, 12.7), (s * 2.2, 12.95), (s * 1.95, 13.08), (s * 1.8, 13.2)], x, 0.0, 0.3)  # noqa: E501  # fmt: skip
    # the oval shield and its garland
    p.turning("trim", [(0.03, 9.95), (0.13, 10.15), (0.1, 10.3), (0.24, 10.5), (0.3, 10.8), (0.24, 11.1), (0.05, 11.35)], 8, (x, 0.0))  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        p.turning("trim", [(0.03, 10.1), (0.11, 10.3), (0.12, 10.62), (0.03, 10.8)], 5, (x + s * 0.5, 0.02))  # noqa: E501  # fmt: skip


def _balustrade(p: _Part, x0: float, x1: float, posts: int = 5) -> None:
    p.box("trim", x0 - 0.05, x1 + 0.05, -0.05, 0.38, 12.45, RAIL)
    for k in range(posts):
        x = x0 + (k + 0.5) * (x1 - x0) / posts
        p.turning("trim", [(0.11, 11.58), (0.13, 11.9), (0.065, 12.2), (0.1, 12.34), (0.1, 12.48)], 6, (x, 0.16))  # noqa: E501  # fmt: skip


def _parapet_pier(p: _Part, x0: float, x1: float, top: float = CAP) -> None:
    p.box("wall", x0, x1, 0.0, 0.42, CORNICE, 12.5)
    p.box("trim", x0 - 0.08, x1 + 0.08, -0.08, 0.46, 12.48, 12.78)
    if top > 12.8:
        p.box("wall", x0 + 0.05, x1 - 0.05, 0.02, 0.4, 12.7, top)


def _blind(p: _Part, x0: float, x1: float) -> None:
    """The low wall under the balusters."""
    p.box("wall", x0, x1, 0.02, 0.4, CORNICE - 0.1, 11.6)


PIER_JOINTS = tuple(6.68 + 0.47 * k for k in range(7))
LOW_JOINTS = tuple(1.95 + 0.47 * k for k in range(5))


def _long_front(length: float, sign: int) -> _Part:
    """The south front (``sign`` 1) or the north-west front (-1), from the entrance's corner."""
    p = _Part("side")

    def at(a: float, b: float) -> tuple[float, float]:
        return span(sign * a, sign * b)

    piers: Section
    edges: Section
    posts: Section
    rails: Section
    wide: list[float]
    if sign > 0:
        piers = [(0.0, 0.9), (6.18, 7.22), (12.5, 13.3), (15.88, 16.98), (22.5, length)]
        wide, narrow, half = [3.55, 9.86, 19.8], 14.58, 2.44
        edges = [(0.0, 6.7), (6.7, 12.5), (17.1, length)]
        posts = [(3.1, 3.95), (6.2, 7.1), (9.25, 10.2), (19.4, 20.3), (23.0, length)]
        rails = [(0.9, 3.1), (3.95, 6.2), (7.1, 9.25), (10.2, 12.4), (16.8, 19.4), (20.3, 23.0)]
        apart = 1.4
    else:
        piers = [(0.0, 1.13), (5.5, 6.59), (9.15, length)]
        wide, narrow, half = [3.32], 7.87, 2.27
        edges = [(0.0, 6.4)]
        posts, rails, apart = [(3.16, 3.95)], [(1.4, 3.16), (3.95, 5.65)], 1.05
    gap = (narrow - 0.36, narrow + 0.36)
    for a, b in piers:
        x0, x1 = at(a, b)
        p.pier(x0, x1, 5.9, 10.0)
        p.lines(x0, x1, PIER_JOINTS, 0.012)
    for x, (a, b) in zip(wide, edges, strict=True):
        _wide_bay(p, sign * x, *at(a, b), apart, half)
        p.lines(*at(a, x - half), LOW_JOINTS, 0.012)
        p.lines(*at(x + half, b), LOW_JOINTS, 0.012)
    _narrow_bay(p, sign * narrow, sign < 0)
    if sign < 0:
        p.pier(*at(9.0, length), FOOT, 5.9)
        p.lines(*at(9.4, length), LOW_JOINTS, 0.012)
    _frieze(p, *at(0.0, length), [at(*gap)])
    _blind(p, *at(0.0, length))
    p.box("recess", *at(0.0, length), 0.15, 0.4, 9.0, 10.0)
    _arched_gable(p, sign * narrow)
    _parapet_pier(p, *at(0.0, 0.95 if sign > 0 else 1.4), 12.75)
    for a, b in posts:
        _parapet_pier(p, *at(a, b))
    for a, b in rails:
        _balustrade(p, *at(a, b), round((b - a) / 0.43))
    for s in (-1, 1):
        _parapet_pier(p, *at(narrow + s * 2.0, narrow + s * 2.3), 12.75)
    return p


def _column(p: _Part, x: float, y: float, r: float, z0: float, z1: float, sides: int = 12) -> None:
    """A round column with its base and a scrolled capital."""
    cap = 1.25 * r
    p.turning("trim", [(1.45 * r, z0), (1.45 * r, z0 + 0.3 * r), (1.1 * r, z0 + 0.7 * r), (r, z0 + 0.8 * r), (0.86 * r, z1 - cap)], sides, (x, y))  # noqa: E501  # fmt: skip
    p.box("trim", x - 1.1 * r, x + 1.1 * r, y - 1.05 * r, y + 1.05 * r, z1 - cap, z1)
    for s in (-1, 1):
        part = _Part("scroll")
        part.on("trim", disc(0.55 * r, z1 - 0.62 * cap), 0.0, 1.12 * r, 2.24 * r)
        p.put(part, 0, (x + s * 1.05 * r, y))


def _entrance() -> _Part:
    """The narrow front with the door, from its middle."""
    p = _Part("entrance")
    lo, hi = LEFT - MIDDLE, RIGHT - MIDDLE
    for s, end in ((-1, lo), (1, hi)):
        p.pier(*span(s * 2.08, end), FOOT, 11.0)
        p.lines(*span(s * 2.08, end), PIER_JOINTS, 0.012)
        x = s * 2.6
        p.box("trim", x - 0.34, x + 0.34, -0.42, 0.1, STRING, 6.75)
        _column(p, x, -0.14, 0.23, 6.75, 9.96)
        p.box("wall", x - 0.24, x + 0.24, -0.36, 0.1, 9.95, 10.7)
        p.box("trim", x - 0.34, x + 0.34, -0.44, 0.1, 10.55, 10.78)
        # the pairs of small columns beside the door
        for dx in (-0.23, 0.23):
            _column(p, s * 2.47 + dx, -0.14, 0.13, 2.56, 3.45, 8)
            p.turning("trim", [(0.16, 1.5), (0.13, 1.65), (0.13, 2.3)], 8, (s * 2.47 + dx, -0.14))
        p.box("trim", *span(s * 2.0, s * 2.94), -0.32, 0.1, 2.27, 2.57)
        p.box("trim", *span(s * 2.0, s * 2.94), -0.28, 0.1, 3.43, 3.75)
        p.box("trim", *span(s * 1.95, s * 3.02), -0.36, 0.1, 3.75, 4.05)
        p.turning("trim", [(0.03, 4.75), (0.12, 4.9), (0.07, 5.1), (0.15, 5.2), (0.15, 5.45), (0.05, 5.6)], 6, (s * 2.55, 0.0))  # noqa: E501  # fmt: skip
        p.box("recess", *span(s * 1.79, s * 2.1), 0.15, 0.6, 5.9, 11.0)
    # the arch over the door
    spring, crown = 4.3, 5.31
    r = (2.08**2 + (crown - spring) ** 2) / (2 * (crown - spring))
    curve = [(2.08 * c, crown - r + math.sqrt(r * r - (2.08 * c) ** 2)) for c in (1, 0.84, 0.66, 0.45, 0.23, 0, -0.23, -0.45, -0.66, -0.84, -1)]  # noqa: E501  # fmt: skip
    for s, side in ((1, curve[:6]), (-1, curve[5:][::-1])):
        p.on("wall", [(s * 2.09, 4.28), *side, (0.0, 5.95), (s * 2.09, 5.95)], 0.0, 0.0, 0.6)
    for deg in (52, 60, 68, 76, 83, 97, 104, 112, 120, 128):
        c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
        b = crown - r
        q = (5.8 - b) / n
        p.bar("joint", ((r + 0.03) * c, b + (r + 0.03) * n), (min(q, r + 0.75) * c, b + min(q, r + 0.75) * n), 0.014, 0.012, 0.05)  # noqa: E501  # fmt: skip
    p.on("trim", [(-0.19, 5.16), (0.19, 5.16), (0.25, 5.8), (-0.25, 5.8)], 0.0, 0.28, 0.3)
    p.box("recess", -2.1, 2.1, 0.38, 0.9, FOOT, 5.9)
    # the door in its carved frame
    for s in (-1, 1):
        p.box("trim", *span(s * 0.97, s * 1.3), 0.3, 0.6, 1.7, 4.95)
        p.box("trim", *span(s * 0.98, s * 1.5), 0.18, 0.6, 0.9, 1.72)
        p.strip("timber", *span(s * 0.03, s * 0.9), 1.18, 2.25, -0.345, 0.6)
    p.box("trim", -1.3, 1.3, 0.3, 0.6, 4.3, 5.1)
    p.box("trim", -1.08, 1.08, 0.15, 0.6, 4.42, 4.6)
    for k in range(13):
        p.box("trim", -0.97 + 0.15 * k, -0.89 + 0.15 * k, 0.22, 0.4, 4.26, 4.42)
    p.strip("frame", -0.98, 0.98, 1.14, 4.3, -0.35, 0.6)
    p.turning("trim", [(0.05, 4.62), (0.26, 4.72), (0.28, 4.9), (0.06, 5.02)], 8, (0.0, 0.3))
    for s in (-1, 1):
        p.turning("trim", [(0.03, 4.62), (0.13, 4.7), (0.11, 4.85), (0.03, 4.95)], 6, (s * 0.62, 0.3))  # noqa: E501  # fmt: skip
    p.box("plinth", -1.55, 1.55, -0.2, 0.5, FOOT, 1.0)
    p.box("plinth", -1.3, 1.3, 0.05, 0.5, 0.9, 1.15)
    # the bay with two windows over the door
    p.box("recess", -1.8, 1.8, -0.2, 0.5, STRING - 0.1, 10.0)
    p.box("trim", -1.9, 1.9, -0.36, 0.3, 6.9, 7.1)
    p.box("trim", -1.83, 1.83, -0.28, 0.3, 6.8, 6.92)
    p.box("wall", -1.91, 1.91, -0.3, 0.5, 10.03, 10.72)
    for s in (-1, 1):
        x = s * 0.78
        for a in (-1, 1):
            p.box("trim", *span(x + a * 0.54, x + a * 0.775), -0.25, 0.1, 7.1, 9.95)
            p.box("trim", *span(x + a * 0.26, x + a * 0.55), -0.25, 0.1, 9.6, 9.8)
        p.on("trim", [(-0.25, 9.57), (0.25, 9.57), (0.27, 10.04), (-0.27, 10.04)], x, 0.3, 0.1)
        _sash(p, x, 0.545, 7.1, 9.61, 0.21)
        p.flat("trim", rect(0.15, 10.22, 10.5), s * 1.36, 0.31, 0.05)
    _frieze(p, -1.95, 1.95, [], 0.3)
    _front_gable(p, lo, hi)
    return p


def _front_gable(p: _Part, lo: float, hi: float) -> None:
    """The broken arched gable over the entrance, and the tall panel behind it. The royal arms
    are left out: a plain oval stands in their place."""
    p.box("wall", lo, hi, 0.0, 0.45, CORNICE - 0.1, 12.5)
    for s, end in ((-1, lo), (1, hi)):
        p.box("trim", *span(s * 2.3, end + s * 0.05), -0.08, 0.45, 12.48, 12.78)
        p.on("trim", [(s * 2.3, 12.76), (s * 3.0, 12.76), (s * 3.05, 12.92), (s * 2.9, 13.04), (s * 2.7, 12.98), (s * 2.5, 13.12), (s * 2.3, 13.2)], 0.0, 0.0, 0.3)  # noqa: E501  # fmt: skip
    dip = [(0.75, 13.46), (0.5, 13.43), (0.25, 13.32), (0.0, 13.28), (-0.25, 13.32), (-0.5, 13.43), (-0.75, 13.46)]  # noqa: E501  # fmt: skip
    p.on("wall", [(-2.32, 10.95), (2.32, 10.95), (2.32, 13.3), (-2.32, 13.3)], 0.0, 0.2, 0.45)
    for s, part in ((1, dip[:4]), (-1, dip[3:][::-1])):
        p.on("trim", [(0.0, 13.12), (s * 2.43, 13.12), (s * 2.43, 13.46), *part], 0.0, 0.3, 0.5)
    c, big, small = 9.2, 3.85, 3.5
    for s in (1, -1):
        rim = [math.radians(a) for a in (30.0, 38.0, 46.0, 54.0, 62.0, 70.0, 77.5)]
        outer = [(s * big * math.cos(a), c + big * math.sin(a)) for a in rim]
        inner = [(s * small * math.cos(a), c + small * math.sin(a)) for a in rim]
        if s < 0:
            outer, inner = outer[::-1], inner[::-1]
        p.ribbon("trim", outer, inner, 0.72, 0.05)
        for a in rim[1:-1]:
            x, z = s * (small - 0.02) * math.cos(a), c + (small - 0.02) * math.sin(a)
            p.box("trim", x - 0.11, x + 0.11, -0.6, 0.0, z - 0.16, z + 0.06)
    p.turning("trim", [(0.1, 11.2), (0.42, 11.45), (0.5, 11.85), (0.42, 12.25), (0.1, 12.5)], 10, (0.0, 0.02))  # noqa: E501  # fmt: skip


def _inset(d_front: float, d_side: float) -> tuple[tuple[float, float], tuple[float, float]]:
    """The two corners of the entrance front, moved inwards."""
    out = []
    for x, turn in ((LEFT, 180 + NORTH), (RIGHT, SOUTH)):
        a = math.radians(turn)
        c, s = math.cos(a), math.sin(a)
        side = 1 if x == RIGHT else -1
        # a point on the moved front line that is d_side inside the other wall
        out.append((x + (d_front * c - side * d_side) / s, FACE + d_front))
    return out[0], out[1]


def _south(s: float, d: float) -> tuple[float, float]:
    """The point ``s`` along the south front and ``d`` inside it."""
    a = math.radians(SOUTH)
    return RIGHT + s * math.cos(a) - d * math.sin(a), FACE + s * math.sin(a) + d * math.cos(a)


def _north(s: float, d: float) -> tuple[float, float]:
    a = math.radians(180 + NORTH)
    return LEFT + s * math.cos(a) + d * math.sin(a), FACE + s * math.sin(a) - d * math.cos(a)


def _body(w: _Part) -> None:
    """The walls behind the fronts, the plain back and the roofs."""
    left, right = _inset(0.55, 0.15)
    far = _north(NORTH_END, 0.15)
    w.upright("recess", [left, right, _south(19.5, 0.15), _south(19.5, 13.5), far], FOOT, 7.2)
    w.upright("recess", [left, right, _south(19.5, 0.15), _south(19.5, 12.75), _south(5.2, 12.75), _north(9.6, 0.15)], 7.0, 9.2)  # noqa: E501  # fmt: skip
    w.upright("recess", [_south(19.4, 0.15), _south(SOUTH_END, 0.15), _south(SOUTH_END, 8.0), _south(19.4, 8.0)], FOOT, 9.4)  # noqa: E501  # fmt: skip
    w.upright("recess", [_south(19.4, 7.9), _south(23.9, 7.9), _south(23.9, 10.85), _south(19.4, 10.85)], FOOT, 8.0)  # noqa: E501  # fmt: skip
    w.upright("recess", [_south(19.4, 7.9), _south(22.9, 7.9), _south(22.9, 10.75), _south(19.4, 10.75)], 7.9, 9.4)  # noqa: E501  # fmt: skip

    def main(s: float, d: float) -> Point:
        return (*_south(s, d), 11.392 + 0.0022 * s - 0.1657 * d)

    def wing(s: float, d: float) -> Point:
        return (*_south(s, d), 9.063 + 0.0015 * s + 0.1701 * d)

    def valley(s: float) -> Point:
        return main(s, (11.392 - 9.063 + 0.0007 * s) / (0.1657 + 0.1701))

    low = main(-1.0, 4.9)
    roof = {"a": main(0.1, 0.3), "b": main(8.2, 0.3), "c": main(23.9, 0.3), "d": main(23.9, 8.0), "e": main(22.9, 8.0), "f": main(22.9, 10.8), "g": main(19.5, 10.8), "h": main(19.5, 12.75), "i": main(8.2, 12.75), "j": valley(8.2), "k": low, "v": valley(4.2)}  # noqa: E501  # fmt: skip
    w.mesh("roof", (roof, "a b j,a j v,a v k,b c e,c d e,b e g,e f g,b g j,j g h,j h i"), 9.05)
    north = {"k": low, "j": valley(8.2), "v": valley(4.2), "l": wing(8.2, 13.5), "m": wing(5.1, 13.5), "t": wing(4.2, 12.4), "n": (*_south(-1.25, 6.0), 11.05)}  # noqa: E501  # fmt: skip
    w.mesh("roof", (north, "v j l,v l m,v m t,v t n,v n k"), 9.05)
    # the end wall of the north-west wing, and what stands on the roof
    for s0, s1, d0, d1, z0, z1, material in (
        (7.95, 8.3, 8.0, 13.55, 9.0, 11.35, "recess"),
        (5.0, 8.3, 13.2, 13.6, 9.0, 12.1, "recess"),
        (10.58, 12.07, 6.64, 7.31, 9.5, 12.23, "recess"),
        (13.96, 16.33, 2.71, 3.69, 10.5, 11.75, "roof"),
        (19.59, 20.82, 2.41, 3.6, 10.5, 12.5, "recess"),
        (18.2, 19.2, 2.9, 3.6, 10.5, 11.45, "roof"),
        (18.6, 18.97, 6.9, 9.2, 9.0, 10.5, "roof"),
        (18.6, 18.97, 9.2, 11.4, 9.0, 10.1, "roof"),
        (15.87, 16.83, 12.7, 13.65, 6.5, 11.35, "recess"),
        (23.6, 24.0, 0.3, 8.0, 9.0, 11.45, "recess"),
    ):  # fmt: skip
        w.upright(material, [_south(s0, d0), _south(s1, d0), _south(s1, d1), _south(s0, d1)], z0, z1)  # noqa: E501  # fmt: skip


def _mouldings(w: _Part) -> None:
    """The plinth, the course between the floors and the cornice, mitred round the corners."""
    corners = [(LEFT, FACE), (RIGHT, FACE)]
    ends = [_north(NORTH_END, 0.5), _north(NORTH_END, 0.0)], [_south(SOUTH_END, 0.0), _south(SOUTH_END, 0.5)]  # noqa: E501  # fmt: skip
    whole = [*ends[0], *corners, *ends[1]]
    w.along("trim", whole, 0.36, 6.0, STRING, False, 0.3)
    w.along("trim", whole, 0.2, 5.8, 6.01, False, 0.3)
    door = (_north(8.85, 0.0), _north(6.9, 0.0))
    for path in ([*ends[0], door[0]], [door[1], corners[0], (MIDDLE - 2.05, FACE)], [(MIDDLE + 2.05, FACE), corners[1], *ends[1]]):  # noqa: E501  # fmt: skip
        w.along("plinth", path, 0.08, FOOT, 1.42, False, 0.3)
    a, b = 7.87, 14.58
    for path in ([*ends[0], _north(a + 0.36, 0.0)], [_north(a - 0.36, 0.0), *corners, _south(b - 0.36, 0.0)], [_south(b + 0.36, 0.0), *ends[1]]):  # noqa: E501  # fmt: skip
        w.along("trim", path, 0.6, 10.95, CORNICE, False, 0.2)
        w.along("trim", path, 0.14, 10.66, 10.8, False, 0.2)
    w.box("trim", MIDDLE - 2.41, MIDDLE + 2.41, FACE - 0.78, FACE, 10.94, CORNICE + 0.02)
    w.box("trim", MIDDLE - 2.06, MIDDLE + 2.06, FACE - 0.5, FACE, 6.02, STRING + 0.07)
    w.box("trim", MIDDLE - 2.0, MIDDLE + 2.0, FACE - 0.36, FACE, 5.72, 6.03)


def _tower_side() -> _Part:
    """One side of the tower, from its middle. All four are alike."""
    p = _Part("tower side")
    for z0, z1 in ((17.93, 18.36), (17.02, 17.48), (16.14, 16.58)):
        for s in (-1, 1):
            p.strip("recess", *span(s * 1.24, s * HALF), z0, z1, 0.012, 0.05)
    for s in (-1, 1):
        p.lines(*span(s * 1.05, s * HALF), (15.09, 14.74, 14.38, 14.03), 0.012)
        p.box("trim", *span(s * 1.24, s * (HALF + 0.12)), -0.12, 0.1, 15.46, 15.64)
        # a louvred opening with crossed bars
        x = s * 0.595
        p.strip("trim", x - 0.42, x - 0.27, 13.2, 14.95, 0.05, 0.05)
        p.strip("trim", x + 0.27, x + 0.42, 13.2, 14.95, 0.05, 0.05)
        p.strip("trim", x - 0.3, x + 0.3, 14.7, 14.95, 0.05, 0.05)
        p.strip("joint", x - 0.28, x + 0.28, 13.3, 14.71, 0.01, 0.05)
        for z in (13.45, 14.07):
            for a, b in ((-0.27, 0.27), (0.27, -0.27)):
                p.bar("black", (x + a, z), (x + b, z + 0.6), 0.035, 0.03, 0.05)
        for k in range(4):
            p.strip("black", x - 0.27, x + 0.27, 13.45 + 0.32 * k, 13.6 + 0.32 * k, 0.02, 0.05)
        p.strip("black", *span(s * 0.47, s * 0.69), 18.53, 18.72, 0.02, 0.05)
        p.on("recess", [(s * 0.36, 18.5), (s * 0.95, 18.44), (s * 0.62, 18.84), (s * 0.4, 18.98)], 0.0, 0.012, 0.1)  # noqa: E501  # fmt: skip
    p.box("trim", -1.33, 1.33, -0.17, 0.1, 14.95, 15.16)
    p.box("trim", -0.48, 0.48, -0.1, 0.1, 15.22, 15.4)

    # the clock in its arched frame
    def round_top(half: float, low: float) -> Section:
        return [(-half, low), (half, low), *bow(half, half * 0.96, CLOCK, 12)]

    p.on("trim", round_top(1.2, 15.64), 0.0, 0.09, 0.1)
    p.on("wall", round_top(1.0, 15.3), 0.0, 0.11, 0.1)
    for material, r, out in (("black", 0.81, 0.15), ("dial", 0.73, 0.16), ("black", 0.43, 0.17), ("joint", 0.4, 0.18)):  # noqa: E501  # fmt: skip
        ring = [(r * math.cos(math.tau * (k + 0.5) / 20), CLOCK + r * math.sin(math.tau * (k + 0.5) / 20)) for k in range(20)]  # noqa: E501  # fmt: skip
        p.flat(material, ring, 0.0, out, 0.0)
    for k in range(12):
        c, n = math.cos(math.tau * k / 12), math.sin(math.tau * k / 12)
        p.bar("black", (0.44 * c, CLOCK + 0.44 * n), (0.68 * c, CLOCK + 0.68 * n), 0.045, 0.17, 0.0)
    # the eaves, which rise into a gable
    w = HALF + 0.3
    for s in (-1, 1):
        p.on("trim", [(s * 1.3, 18.37), (s * w, 18.45), (s * w, EAVES), (s * KNEE, EAVES), (0.0, GABLE), (0.0, 19.32)], 0.0, 0.3, 0.1)  # noqa: E501  # fmt: skip
        p.on("trim", [(s * 1.28, 18.3), (s * (HALF + 0.14), 18.3), (s * (HALF + 0.14), 18.5), (s * 1.28, 18.5), (0.0, 19.45), (0.0, 19.24)], 0.0, 0.14, 0.1)  # noqa: E501  # fmt: skip
    return p


def _tower(w: _Part) -> None:
    x, y = TOWER, TOWER_FACE + HALF
    w.box("wall", x - HALF, x + HALF, y - HALF, y + HALF, 9.0, 18.5)
    t = HALF + 0.27
    for a in (-1, 1):
        for b in (-1, 1):
            w.box("dome", *span(x + a * 1.28, x + a * t), *span(y + b * 1.28, y + b * t), 18.6, EAVES - 0.02)  # noqa: E501  # fmt: skip
    for turn in (0, 90):
        gable = _Part("gable")
        gable.on("dome", [(-KNEE, EAVES - 0.05), (KNEE, EAVES - 0.05), (0.0, GABLE - 0.02)], 0.0, HALF - 0.03, 2 * HALF - 0.06)  # noqa: E501  # fmt: skip
        gable.on("wall", [(-1.3, 18.4), (1.3, 18.4), (0.0, 19.4)], 0.0, HALF, 2 * HALF)
        w.put(gable, turn, (x, y))
    side = _tower_side()
    for turn, at in ((0, (x, y - HALF)), (90, (x + HALF, y)), (180, (x, y + HALF)), (270, (x - HALF, y))):  # noqa: E501  # fmt: skip
        w.put(side, turn, at)
    dome = [(1.66 * math.cos(math.radians(a)), 18.75 + 2.1 * math.sin(math.radians(a))) for a in (0, 12, 24, 36, 48, 60, 71, 81)]  # noqa: E501  # fmt: skip
    px = x - 0.07
    w.turning("dome", [(1.66, 18.6), *dome, (0.16, 20.95), (0.13, 21.25)], 18, (px, y))
    w.turning("dome", [(0.08, 21.2), (0.18, 21.35), (0.19, 21.48), (0.12, 21.62), (0.05, 21.68)], 8, (px, y))  # noqa: E501  # fmt: skip
    w.turning("trim", [(0.05, 21.6), (0.03, 24.9), (0.05, 24.91), (0.05, 24.97)], 8, (px, y))


def build() -> Model:
    w = _Part("ponsonby_post_office")
    _body(w)
    _mouldings(w)
    w.put(_entrance(), 0, (MIDDLE, FACE))
    w.put(_long_front(SOUTH_END, 1), SOUTH, (RIGHT, FACE))
    w.put(_long_front(NORTH_END, -1), NORTH, (LEFT, FACE))
    _tower(w)
    return w.m.placed(TURN, CENTRE)
