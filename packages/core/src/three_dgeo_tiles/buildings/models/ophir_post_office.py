# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Ophir Post Office in Central Otago (Public Works Department, 1886).

Sizes: the roofs, the parapet, the chimney and the additions at the back come from LiDAR of 2022 and
2016, and the front from photographs of 2005 and 2011 whose cameras were worked out from it. In this
file, heights count from the ground before the building. The plan's x axis runs to the right as seen
from the street, and y goes into the building (ADR 0156)."""

from __future__ import annotations

import math
from itertools import pairwise

import numpy as np

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, rect, span

MATERIALS: dict[str, tuple[str, float]] = {
    "render": ("#ecd5b2", 0.9),
    "mortar": ("#cdbd9f", 0.95),
    "schist": ("#b0a382", 0.9),
    "brown schist": ("#ad8d62", 0.9),
    "grey schist": ("#989078", 0.9),
    "roof": ("#8a373c", 0.55),
    "trim": ("#702a26", 0.6),
    "gutter": ("#9a5348", 0.5),
    "green": ("#3a4537", 0.6),
    "glass": ("#1d2022", 0.2),
    "plaster": ("#b5a791", 0.9),
    "vent": ("#7b4941", 0.9),
    "iron": ("#4b4a40", 0.5),
}

DATUM = 296.87
TURN = 192.24
CENTRE = (0.0, 0.0)
FOOT = -0.3

WEST, EAST, BACK = 4.85, -2.78, 2.65  # the walls; the front's is at FACE
FACE, GLASS = -2.93, -2.75
RIDGE: tuple[Point, Point] = ((-0.03, -0.15, 4.96), (2.17, -0.15, 4.96))
EAVES = (-2.97, 5.24, -3.26, 2.86)  # left, right, front, back
EAVE = 3.27
# the arcade: five arches round MID, PITCH apart
MID, PITCH, HALF, SPRING = 1.045, 1.085, 0.4, 2.51
ARCADE, PILLAR, CORNICE = -3.37, -3.16, -3.47
PARAPET_BACK, PARAPET, APEX = -3.04, 3.64, 4.15
SILL = 1.04
ARCHES = [MID + k * PITCH for k in range(-2, 3)]
PIERS = [MID + (k - 2.5) * PITCH for k in range(6)]


def _courses(f: Boarded, u0: float, u1: float, z0: float, z1: float, seed: int, row: float, long: float) -> None:  # noqa: E501  # fmt: skip
    """Flat stones in rows."""
    r = np.random.default_rng(seed)
    n = max(1, round((z1 - z0) / row))
    cuts = [z0 + (z1 - z0) * (k + (0.0 if k in (0, n) else float(r.integers(-20, 21)) / 100)) / n for k in range(n + 1)]  # noqa: E501  # fmt: skip
    gap = 0.012
    for a, b in pairwise(cuts):
        u = u0
        while u1 - u > 0.06:
            e = u + long * float(r.integers(55, 150)) / 100
            e = u1 if u1 - e < 0.35 * long else e
            stone = ("schist", "schist", "grey schist", "brown schist")[int(r.integers(0, 4))]
            if b - a > 3 * gap and e - u > 3 * gap:
                f.strip(stone, u + gap, e - gap, a + gap, b - gap, 0.015, 0.1)
            u = e


# -- the front ------------------------------------------------------------------------------


def _wall(w: Boarded) -> None:
    """The stone walls, the corners, the plinth and the sill."""
    w.box("mortar", EAST + 0.02, WEST - 0.02, GLASS + 0.03, BACK - 0.02, FOOT, 3.1)
    w.box("mortar", EAST + 0.02, WEST - 0.02, FACE, 0.0, FOOT, SILL - 0.1)
    w.box("mortar", EAST + 0.02, WEST - 0.02, FACE, 0.0, 2.95, 3.1)
    for a, b in ((EAST + 0.02, PIERS[0] + 0.13), (PIERS[-1] - 0.13, WEST - 0.02)):
        w.box("mortar", a, b, FACE, 0.0, SILL - 0.2, 3.0)
    for p in PIERS[1:-1]:
        w.box("render", p - 0.135, p + 0.135, FACE, -2.6, SILL - 0.2, 3.0)
    f = Boarded("front")
    for k, (a, b) in enumerate(((-2.44, PIERS[0] - 0.14), (PIERS[-1] + 0.14, 4.54))):
        _courses(f, a, b, SILL, 2.97, 31 + k, 0.19, 0.42)
    _courses(f, -2.44, 4.54, 0.23, 0.89, 33, 0.165, 0.5)
    w.put(f, 0, (0, FACE))
    for x0, x1 in ((EAST - 0.02, -2.44), (4.54, WEST + 0.02)):
        w.box("render", x0, x1, FACE - 0.05, FACE + 0.2, FOOT, 3.08)
        w.box("render", x0 + 0.1, x1, BACK - 0.27, BACK + 0.02, FOOT, 3.08)
    w.along("render", [(EAST, FACE), (WEST, FACE), (WEST, BACK), (EAST, BACK)], 0.06, FOOT, 0.23)
    w.box("render", -2.81, 4.89, -3.2, FACE + 0.1, 0.89, SILL)
    for x in (-1.125, 1.11, 3.235):
        w.box("vent", x - 0.11, x + 0.11, FACE - 0.07, FACE, -0.06, 0.08)
    for out, turn, at, a, b, seed in ((WEST - 0.02, 90, 0.0, FACE + 0.2, BACK - 0.27, 41), (EAST + 0.02, -90, 0.0, -BACK + 0.27, -FACE - 0.2, 42)):  # noqa: E501  # fmt: skip
        s = Boarded("side")
        _courses(s, a, b, 0.24, 3.07, seed, 0.135, 0.36)
        w.put(s, turn, (out, at))
    rear = Boarded("back")
    _courses(rear, -WEST + 0.3, -EAST - 0.3, 0.24, 3.07, 43, 0.135, 0.36)
    w.put(rear, 180, (0, BACK - 0.02))


def _openings(w: Boarded) -> None:
    """Under the arches: a sash window or a panel of stone, in turn."""
    for k, x in enumerate(ARCHES):
        f = Boarded("bay")
        if k % 2:
            f.on("mortar", rect(HALF + 0.02, SILL - 0.05, 3.0), x, 0.0, 0.2)
            _courses(f, x - HALF, x + HALF, SILL, SPRING + HALF, 50 + k, 0.19, 0.42)
            w.put(f, 0, (0, -2.85))
            continue
        f.flat("green", arched(HALF + 0.02, SILL - 0.02, SPRING, 10), x, 0.0, 0.1)
        for low, high in ((1.17, 1.99), (2.05, 0.0)):
            pane = arched(0.34, low, SPRING, 10) if not high else rect(0.34, low, high)
            f.flat("glass", pane, x, 0.012, 0.06)
        f.strip("green", x - 0.37, x + 0.37, 1.99, 2.05, 0.03, 0.06)
        w.put(f, 0, (0, GLASS))
    box = ARCHES[3]
    w.box("iron", box - 0.38, box + 0.38, -2.9, -2.8, SILL, 1.2)  # the letter box


def _arcade(w: Boarded) -> None:
    """Pillars, consoles, arches, and the parapet with its small gable."""
    curl: Section = [(-2.9, 2.04), (PILLAR - 0.015, 2.04), (-3.18, 2.12), (-3.215, 2.2), (-3.3, 2.27), (-3.355, 2.33), (ARCADE, 2.4), (-2.9, 2.4)]  # noqa: E501  # fmt: skip
    for k, p in enumerate(PIERS):
        w.box("render", p - 0.13, p + 0.13, PILLAR, -2.9, SILL - 0.02, 2.06)
        w.m.prism("render", curl, "x", p - 0.14, p + 0.14)
        wide = 0.235 if k in (0, 5) else 0.195
        w.box("render", p - wide, p + wide, ARCADE - 0.05, -2.9, 2.4, 2.46)
        w.m.prism("render", [(-3.0, 0.72), (-3.0, 0.9), (-3.17, 0.9), (-3.15, 0.8), (-3.08, 0.72)], "x", p - 0.14, p + 0.14)  # noqa: E501  # fmt: skip
        for s in (-1, 1):
            if k == (0 if s < 0 else 5):
                w.box("render", *span(p, p + s * 0.135), ARCADE, PARAPET_BACK, 2.46, 3.1)
                continue
            far = PITCH / 2
            curve = [(far - HALF * math.cos(t), SPRING + HALF * math.sin(t)) for t in (math.pi / 2 * i / 7 for i in range(8))]  # noqa: E501  # fmt: skip
            part = [(0.0, 3.1), (0.0, 2.46), (far - HALF, 2.46), *curve, (far, 3.1)]
            w.m.prism("render", [(p + s * u, z) for u, z in part], "y", ARCADE, PARAPET_BACK)
    meet = math.acos(PITCH / 2 / 0.6)
    for k, x in enumerate(ARCHES):  # the mouldings over the arches
        a0, a1 = (0.0 if k == 4 else meet), math.pi - (0.0 if k == 0 else meet)
        ring = [a0 + (a1 - a0) * i / 12 for i in range(13)]
        for s0, s1 in pairwise(ring):
            q = [(x + r * math.cos(t), SPRING + r * math.sin(t)) for r, t in ((0.555, s0), (0.6, s0), (0.6, s1), (0.555, s1))]  # noqa: E501  # fmt: skip
            w.m.prism("render", q, "y", ARCADE - 0.035, ARCADE + 0.05)
    left, right = PIERS[0] - 0.135, PIERS[-1] + 0.135
    w.box("render", left, right, ARCADE, PARAPET_BACK, 3.05, 3.5)
    w.box("render", left - 0.03, right + 0.03, ARCADE - 0.035, PARAPET_BACK, 3.08, 3.14)
    b0, b1, rise = MID - 0.825, MID + 0.825, APEX - PARAPET
    w.m.prism("render", [(b0, 3.49), (b1, 3.49), (MID, 3.49 + rise)], "y", ARCADE, PARAPET_BACK)
    for z0, z1, out in ((3.47, 3.53, 0.03), (3.53, 3.595, 0.06), (3.595, PARAPET, 0.1)):
        for path in (((left - out, 0.0), (b0, 0.0)), ((b0, 0.0), (MID, rise)), ((MID, rise), (b1, 0.0)), ((b1, 0.0), (right + out, 0.0))):  # noqa: E501  # fmt: skip
            (u0, h0), (u1, h1) = path
            w.m.prism("render", [(u0, z0 + h0), (u1, z0 + h1), (u1, z1 + h1), (u0, z1 + h0)], "y", ARCADE - out, PARAPET_BACK)  # noqa: E501  # fmt: skip


# -- the roof, the chimney and the low parts ------------------------------------------------


def _roof(w: Boarded) -> None:
    x0, x1, y0, y1 = EAVES
    (a, y, z), (b, _, _) = RIDGE
    points: dict[str, Point] = {"a": (x0, y0, EAVE), "b": (x1, y0, EAVE), "c": (x1, y1, EAVE), "d": (x0, y1, EAVE), "r": (a, y, z), "s": (b, y, z)}  # noqa: E501  # fmt: skip
    w.mesh("roof", (points, "a b s,a s r,b c s,c d r,c r s,d a r"), EAVE - 0.05)
    lines = [("r", "s"), ("a", "r"), ("d", "r"), ("b", "s"), ("c", "s")]
    for p, q in lines:
        w.m.rod("roof", points[p], points[q], 0.05, 0.05, 6)
    w.box("trim", x0 - 0.01, x1 - 0.16, y0 + 0.02, y1 - 0.01, 3.05, 3.23)
    left, right = PIERS[0] - 0.13, PIERS[-1] + 0.13
    for u0, u1, v0, v1 in ((-3.09, left, -3.38, -3.24), (right, 5.23, -3.38, -3.24), (-3.09, 5.23, 2.84, 2.97), (-3.09, -2.96, -3.3, 2.9), (5.1, 5.23, -3.3, 2.9)):  # noqa: E501  # fmt: skip
        w.box("gutter", u0, u1, v0, v1, 3.21, 3.315)
    for x in (2.65, 2.99):
        w.m.rod("iron", (x, -2.5, 3.6), (x, -2.5, 3.96), 0.035, 0.035, 8)


def _chimney(w: Boarded) -> None:
    w.box("render", 4.19, 4.78, -0.64, 0.28, 3.2, 4.2)
    w.box("render", 4.19, 4.78, -0.64, 0.2, 3.3, 5.1)
    plan = [(4.19, -0.64), (4.78, -0.64), (4.78, 0.2), (4.19, 0.2)]
    for z0, z1, out in ((4.83, 4.87, 0.02), (5.02, 5.07, 0.04), (5.07, 5.13, 0.08), (5.13, 5.2, 0.13)):  # noqa: E501  # fmt: skip
        w.along("render", plan, out, z0, z1)
    for z0, z1, o0, o1 in ((5.2, 5.25, 0.12, 0.07), (5.25, 5.32, 0.07, 0.03), (5.32, 5.42, 0.03, 0.0)):  # noqa: E501  # fmt: skip
        ring = [[(4.19 - o, -0.64 - o), (4.78 + o, -0.64 - o), (4.78 + o, 0.2 + o), (4.19 - o, 0.2 + o)] for o in (o0, o1)]  # noqa: E501  # fmt: skip
        v: list[Point] = [(*p, z) for r, z in zip(ring, (z0, z1), strict=True) for p in r]
        sides = [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]  # noqa: E501  # fmt: skip
        w.m.add("render", v, [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), *sides])
    w.box("glass", 4.36, 4.61, -0.37, -0.07, 5.3, 5.425)  # the flue


def _low_parts(w: Boarded) -> None:
    """The entry at the left, and the two additions at the back."""
    w.box("render", -3.9, EAST + 0.05, -2.65, -0.5, FOOT, 2.42)
    f = Boarded("entry")
    f.strip("green", -3.68, -2.92, 0.02, 2.14, 0.02)
    w.put(f, 0, (0, -2.65))
    w.box("vent", -3.72, -2.86, -2.8, -2.6, FOOT, 0.02)
    wall, edge, low, high = -2.77, -4.2, 2.55, 2.955
    points: dict[str, Point] = {"a": (edge, -2.78, low), "b": (wall, -2.78, low), "c": (wall, -0.22, low), "d": (edge, -0.22, low), "e": (wall, -2.2, high), "g": (wall, -1.37, high)}  # noqa: E501  # fmt: skip
    w.mesh("roof", (points, "a b e,a e g,a g d,g c d"), low - 0.05)
    w.box("trim", -4.09, EAST + 0.05, -2.68, -0.32, 2.35, 2.51)
    for u0, u1, v0, v1 in ((-4.29, wall, -2.86, -2.76), (-4.29, -4.18, -2.8, -0.16)):
        w.box("gutter", u0, u1, v0, v1, 2.48, 2.565)
    for x0, x1, y1 in ((-1.75, 0.28, 4.5), (2.42, 4.28, 5.0)):
        w.box("plaster", x0 + 0.1, x1 - 0.1, BACK - 0.05, y1 - 0.12, FOOT, 2.71 - 0.2 * (y1 - 2.98) - 0.06)  # noqa: E501  # fmt: skip
        top = [(y, 2.71 - 0.2 * (y - 2.98)) for y in (BACK - 0.05, y1)]
        w.m.prism("roof", [(top[0][0], top[0][1] - 0.07), (y1, top[1][1] - 0.07), top[1], top[0]], "x", x0, x1)  # noqa: E501  # fmt: skip
        for x in (x0 + 0.11, x1 - 0.11):  # the wall under the slope
            w.m.prism("plaster", [(BACK - 0.05, 2.0), (y1 - 0.12, 2.0), (y1 - 0.12, top[1][1] - 0.05), (BACK - 0.05, top[0][1] - 0.05)], "x", x - 0.01, x + 0.01)  # noqa: E501  # fmt: skip


def build() -> Model:
    w = Boarded("ophir_post_office")
    _wall(w)
    _openings(w)
    _arcade(w)
    _roof(w)
    _chimney(w)
    _low_parts(w)
    return w.m.placed(TURN, CENTRE)
