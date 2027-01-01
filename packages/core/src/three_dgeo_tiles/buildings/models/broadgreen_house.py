# SPDX-License-Identifier: AGPL-3.0-or-later
"""Broadgreen, a cob house at Stoke, Nelson (William Beatson, about 1855).

Sizes: the roofs and the chimneys come from LiDAR of 2021, and the walls and windows from
photographs of about 1890 and of 2011 whose cameras were worked out from it. Heights are above
NZVD2016. The plan's x axis runs to the right as seen from the drive in front (north-west), and y
goes into the building (ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect, span

MATERIALS: dict[str, tuple[str, float]] = {
    "slate": ("#666973", 0.7),
    "iron": ("#85817a", 0.55),
    "lead": ("#8fa39b", 0.6),
    "cob": ("#e9e8e2", 0.95),
    "trim": ("#f3f2ee", 0.7),
    "red": ("#8a2026", 0.7),
    "brick": ("#8f5240", 0.95),
    "stone": ("#b3a796", 0.95),
    "glass": ("#39424a", 0.2),
    "pale glass": ("#a9b7b3", 0.15),
}

DATUM = 14.85
TURN = -126.45
CENTRE = (0.0, 0.0)
FOOT = 14.4

# the steep roofs that run from front to back: the ridge's place and height, and the fall
LEFT = (-4.143, 22.944, 1.295)
RIGHT = (2.894, 22.724, 1.308)
PORCH = (-0.557, 22.609, 1.557)  # the small gable in the middle of the front
REAR = (-0.502, 20.952, 1.159)  # and the one at the back
CROSS = (-5.473, 22.674, 0.856)  # the ridge that joins them runs across
KITCHEN = (7.258, 20.4, 0.909)
TIP, END = -10.15, 3.38  # the edges of the roofs
FRONT, BACK = -9.72, 3.0  # the walls
RECESS = -8.95  # the wall of the front door
WALL = -6.7  # the left wall
DORMER_Z, DORMER_FALL = 21.93, 0.97
BAY = ((-1.6, FRONT + 0.1), (-0.72, -10.78), (0.72, -10.78), (1.6, FRONT + 0.1))
Gable = tuple[float, float, float]


def _roof(w: Boarded, axis: str, gable: Gable, half: float, lo: float, hi: float, material: str = "slate") -> None:  # noqa: E501  # fmt: skip
    """Both slopes of a gabled roof, with the lead along its ridge."""
    at, top, fall = gable
    low, t = top - fall * half, 0.1 * math.hypot(1.0, fall)
    w.m.prism(material, [(at, top - t), (at + half, low - t), (at + half, low), (at, top), (at - half, low), (at - half, low - t)], axis, lo, hi)  # noqa: E501  # fmt: skip
    low -= t
    w.m.prism("trim", [(at, top - t - 0.03), (at + half - 0.02, low - 0.02), (at + half - 0.02, low + 0.01), (at, top - t + 0.01), (at - half + 0.02, low + 0.01), (at - half + 0.02, low - 0.02)], axis, lo + 0.02, hi - 0.02)  # noqa: E501  # fmt: skip
    w.m.prism("lead", [(at, top + 0.03), (at - 0.11, top - 0.11 * fall + 0.02), (at, top - 0.1), (at + 0.11, top - 0.11 * fall + 0.02)], axis, lo, hi)  # noqa: E501  # fmt: skip


def _barge(gable: Gable, half: float, cusps: int) -> Boarded:
    """The red boards along a gable, cut into cusps, as seen from outside."""
    at, top, fall = gable
    f = Boarded("barge")
    wide = 0.2 * math.hypot(1.0, fall)
    for s in (-1, 1):
        low = top - fall * half
        f.m.prism("red", [(at, top - 0.01), (at + s * half, low - 0.01), (at + s * half, low - wide), (at, top - wide)], "y", -0.04, 0.03)  # noqa: E501  # fmt: skip
        f.on("red", [(0.15 * math.cos(a), 0.15 * math.sin(a)) for a in (math.pi * k / 4 for k in range(8))], 0.0, 0.03, 0.06)  # noqa: E501  # fmt: skip
        knob = f.m.solids.pop()  # the round end of the board
        knob.vertices[:, 0] += at + s * (half - 0.1)
        knob.vertices[:, 2] += low - wide + 0.06
        f.m.solids.append(knob)
        for k in range(1, cusps):
            u = half * (k - 0.35) / cusps
            a, b = u - 0.1, u + 0.1
            tip = top - wide - fall * u - 0.13
            f.m.prism("red", [(at + s * a, top - wide - fall * a + 0.02), (at + s * b, top - wide - fall * b + 0.02), (at + s * (u + 0.02), tip - 0.02), (at + s * (u - 0.05), tip + 0.03)], "y", -0.03, 0.02)  # noqa: E501  # fmt: skip
    f.on("red", [(0.0, top - wide - 0.34), (0.09, top - wide - 0.05), (0.0, top - 0.05), (-0.09, top - wide - 0.05)], at, 0.03, 0.05)  # noqa: E501  # fmt: skip
    f.on("lead", rect(0.03, top - 0.05, top + 0.2), at, 0.04, 0.02)
    return f


def _casement(f: Boarded, at: float, half: float, z0: float, z1: float, hood: bool) -> None:
    """A window of two leaves with six panes each. Those at the front have a moulded hood."""
    f.strip("trim", at - half - 0.1, at + half + 0.1, z0 - 0.04, z1 + 0.12, 0.05)
    f.strip("glass", at - half, at + half, z0, z1, 0.06)
    for x, t in ((0.0, 0.05), (-half / 2, 0.018), (half / 2, 0.018), (-half, 0.04), (half, 0.04)):
        f.strip("trim", at + x - t, at + x + t, z0, z1, 0.08)
    for k in (1, 2):
        z = z0 + (z1 - z0) * k / 3
        f.strip("trim", at - half, at + half, z - 0.018, z + 0.018, 0.08)
    f.band("red", at - half - 0.15, at + half + 0.15, z0 - 0.13, z0 - 0.05, 0.13, 0.1)
    if hood:
        top = z1 + 0.4
        f.band("trim", at - 0.82, at + 0.82, top - 0.1, top, 0.2, 0.1)
        f.band("trim", at - 0.78, at + 0.78, top - 0.2, top - 0.1, 0.12, 0.1)
        for s in (-1, 1):
            f.on("trim", rect(0.06, top - 0.58, top - 0.1), at + s * 0.76, 0.1, 0.1)
            f.on("trim", rect(0.14, top - 0.62, top - 0.5), at + s * 0.88, 0.14, 0.1)


def _sash(f: Boarded, half: float, z0: float, z1: float) -> None:
    """A tall window of the bays, with its upper corners rounded."""

    def shape(d: float) -> Section:
        h, t = half + d, z1 + d
        return [(-h, z0 - d), (h, z0 - d), (h, t - 0.14), (h - 0.04, t - 0.04), (h - 0.14, t), (0.14 - h, t), (0.04 - h, t - 0.04), (-h, t - 0.14)]  # noqa: E501  # fmt: skip

    f.flat("trim", shape(0.05), 0.0, 0.03)
    f.flat("glass", shape(0.0), 0.0, 0.045)
    mid = (z0 + z1) / 2
    f.strip("trim", -half - 0.03, half + 0.03, mid - 0.03, mid + 0.03, 0.07)


def _bay(w: Boarded, at: float) -> None:
    """A bay with three sides under a small hipped roof."""
    b = Boarded("bay")
    b.upright("trim", list(BAY), FOOT, 18.5)
    path = list(BAY)
    for material, out, z0, z1 in (("cob", 0.06, FOOT, 16.0), ("red", 0.12, 16.0, 16.08), ("trim", 0.08, 16.08, 16.14), ("trim", 0.1, 18.28, 18.34), ("trim", 0.22, 18.48, 18.58), ("trim", 0.3, 18.58, 18.7)):  # noqa: E501  # fmt: skip
        b.along(material, path, out, z0, z1, closed=False)
    (x0, y0), (x1, y1) = (-1.72, FRONT), (-0.86, -11.1)
    points: dict[str, Point] = {
        "a": (x0, y0, 18.72), "b": (x1, y1, 18.72), "c": (-x1, y1, 18.72), "d": (-x0, y0, 18.72),
        "p": (-0.42, FRONT, 19.13), "q": (0.42, FRONT, 19.13),
    }  # fmt: skip
    b.mesh("iron", (points, "a b p,b c q,b q p,c d q"), 18.66)
    for turn, mid, half, glass in ((0.0, (0.0, -10.78), 0.72, 0.47), (-53.0, (-1.16, -10.2), 0.73, 0.29), (53.0, (1.16, -10.2), 0.73, 0.29)):  # noqa: E501  # fmt: skip
        f = Boarded("face")
        _sash(f, glass, 16.22, 18.17)
        n = round(2 * half / 0.15)
        for k in range(n):
            x = half * (2 * k + 1) / n - half
            f.strip("trim", x - 0.04, x + 0.04, 18.36, 18.48, 0.12)
        b.put(f, turn, mid)
    w.put(b, 0, (at, 0.0))


def _dormer(w: Boarded, side: int, at: float, face: float) -> None:
    """A dormer on a main roof. ``side`` is -1 on the left and 1 on the right."""
    f = Boarded("dormer")
    gable, half, deep = (0.0, DORMER_Z, DORMER_FALL), 1.2, 2.1
    _roof(f, "y", gable, half, -0.3, deep)
    f.m.prism("cob", [(-0.95, 19.2), (0.95, 19.2), (0.95, DORMER_Z - 1.1), (0.0, DORMER_Z - 0.16), (-0.95, DORMER_Z - 1.1)], "y", 0.0, deep)  # noqa: E501  # fmt: skip
    f.put(_barge(gable, half, 5), 0, (0.0, -0.3))
    _casement(f, 0.0, 0.35, 19.6, 20.55, False)
    f.band("trim", -0.55, 0.55, 20.68, 20.8, 0.14, 0.05)
    w.put(f, 90.0 * side, (face, at))


def _stack(w: Boarded, x: tuple[float, float], y: tuple[float, float], z0: float, z1: float, cowl: bool) -> None:  # noqa: E501  # fmt: skip
    """A brick chimney that steps out at the top. Two have a round cowl over the flues."""
    (x0, x1), (y0, y1) = x, y
    w.box("brick", x0 + 0.08, x1 - 0.08, y0 + 0.08, y1 - 0.08, z0, z1)
    for d, lo, hi in ((0.04, 0.5, 0.38), (0.0, 0.38, 0.12), (0.05, 0.12, 0.0)):
        w.box("brick", x0 + d, x1 - d, y0 + d, y1 - d, z1 - lo, z1 - hi)
    if cowl:
        c, h = (x0 + x1) / 2, (x1 - x0) / 2 - 0.12
        ring = [math.pi * k / 6 for k in range(7)]
        w.m.prism("iron", [(c + h * math.cos(a), z1 + h * 0.8 * math.sin(a)) for a in ring], "y", y0 + 0.14, y1 - 0.14)  # noqa: E501  # fmt: skip


def _main(w: Boarded) -> None:
    """The house: two long roofs with steep gables, joined by a third."""
    for gable, half, x0, x1 in ((LEFT, 2.81, WALL, -1.6), (RIGHT, 2.61, 0.58, 5.2)):
        _roof(w, "y", gable, half, TIP, END)
        at, top, fall = gable
        w.m.prism("cob", [(x0, FOOT), (x1, FOOT), (x1, top - 0.18 - fall * (x1 - at)), (at, top - 0.18), (x0, top - 0.18 - fall * (at - x0))], "y", FRONT, BACK)  # noqa: E501  # fmt: skip
        front = _barge(gable, half, 12)
        w.put(front, 0, (0.0, TIP))
        w.put(_barge((-at, top, fall), half, 12), 180, (0.0, END))
    # the gutter along the left side
    w.box("slate", -7.06, -6.92, TIP + 0.15, END - 0.1, 19.2, 19.28)
    at, top, fall = CROSS
    w.m.prism("slate", [(at - 3.45, 19.72), (at + 3.5, 19.68), (at, top)], "x", LEFT[0], RIGHT[0])
    w.m.prism("lead", [(at - 0.1, top - 0.07), (at, top - 0.15), (at + 0.1, top - 0.07), (at, top + 0.03)], "x", LEFT[0], RIGHT[0])  # noqa: E501  # fmt: skip
    # the middle: the wall of the front door, and the small gable at the back
    w.box("cob", -1.7, 0.7, RECESS, BACK, FOOT, 19.72)
    at, top, fall = REAR
    _roof(w, "y", REAR, 1.2, at - 4.0, END)
    w.m.prism("cob", [(-1.7, 19.5), (0.7, 19.5), (at, top - 0.16)], "y", 0.0, BACK)
    w.put(_barge((-at, top, fall), 1.1, 6), 180, (0.0, END))

    _dormer(w, -1, -4.6, WALL)
    _dormer(w, 1, -7.35, 5.2)
    _stack(w, (-4.52, -3.77), (-3.05, -1.9), 21.9, 23.28, True)
    _stack(w, (4.62, 5.3), (-5.27, -3.68), 19.0, 22.68, False)
    _stack(w, (4.85, 5.4), (-0.3, 0.52), 19.0, 22.14, False)


def _front(w: Boarded) -> None:
    _bay(w, LEFT[0])
    _bay(w, RIGHT[0] - 0.04)
    f = Boarded("front")
    _casement(f, -4.2, 0.48, 19.36, 20.46, True)
    _casement(f, 2.85, 0.47, 19.36, 20.46, True)
    w.put(f, 0, (0.0, FRONT))
    # the middle gable stands on a small bay window
    at, top, fall = PORCH
    _roof(w, "y", PORCH, 1.32, TIP + 0.05, CROSS[0])
    w.put(_barge(PORCH, 1.32, 6), 0, (0.0, TIP + 0.05))
    low = 20.76
    half = (top - 0.2 - low) / fall
    w.m.prism("cob", [(at - half, low), (at + half, low), (at, top - 0.2)], "y", -9.85, CROSS[0])
    w.box("trim", at - half, at + half, -9.87, -9.0, low - 0.06, low + 0.02)
    plan = [(at - 0.78, RECESS + 0.1), (at - 0.36, -9.72), (at + 0.36, -9.72), (at + 0.78, RECESS + 0.1)]  # noqa: E501  # fmt: skip
    w.upright("trim", plan, 19.2, low)
    for out, z0, z1 in ((0.08, 19.12, 19.24), (0.05, 20.42, 20.5), (0.1, 20.5, 20.58)):
        w.along("trim", plan, out, z0, z1, closed=False)
    for turn, mid, glass in ((0.0, (at, -9.72), 0.24), (-61.0, (at - 0.57, -9.335), 0.24), (61.0, (at + 0.57, -9.335), 0.24)):  # noqa: E501  # fmt: skip
        g = Boarded("oriel")
        g.strip("glass", -glass, glass, 19.33, 20.33, 0.02)
        g.strip("trim", -glass, glass, 19.8, 19.84, 0.03)
        w.put(g, turn, mid)
    # the front door under a rounded hood
    d = Boarded("door")
    d.strip("trim", -1.0, 1.0, 15.4, 17.95, 0.04)
    d.strip("red", -0.52, 0.52, 15.42, 16.45, 0.07)
    d.strip("red", -0.52, 0.52, 16.45, 17.78, 0.06)
    d.strip("glass", -0.42, 0.42, 16.5, 17.7, 0.08)
    for s in (-1, 1):
        d.strip("glass", s * 0.78 - 0.13, s * 0.78 + 0.13, 16.4, 17.78, 0.06)
        d.m.prism("trim", [(0.0, 17.35), (-0.12, 17.35), (-0.7, 17.85), (-0.7, 17.97), (0.0, 17.97)], "x", s * 0.95 - 0.06, s * 0.95 + 0.06)  # noqa: E501  # fmt: skip
        a, b = sorted((s * 0.86, s * 1.06))
        d.band("trim", a, b, 17.93, 18.03, 0.82, 0.1)
    arch = [(1.06 * math.cos(math.pi * k / 8), 18.0 + 0.44 * math.sin(math.pi * k / 8)) for k in range(9)]  # noqa: E501  # fmt: skip
    for (x0, z0), (x1, z1) in itertools.pairwise(arch):
        d.on("trim", [(x0, z0), (x1, z1), (x1 * 0.93, z1 - 0.07), (x0 * 0.93, z0 - 0.07)], 0.0, 0.85, 0.1)  # noqa: E501  # fmt: skip
    w.put(d, 0, (-0.51, RECESS))
    for k, y in enumerate((-10.3, -9.95)):
        w.box("stone", -1.58, 0.5, y, RECESS, FOOT, 15.18 + 0.18 * k)


def _left(w: Boarded) -> None:
    """The verandah and the glasshouse along the left side."""
    f0, f1, eave = -9.15, 1.0, -8.02
    curve = ((WALL + 0.05, 18.62), (-6.95, 18.33), (-7.25, 18.14), (-7.6, 17.99), (eave, 17.87))
    points: dict[str, Point] = {}
    for k, (x, z) in enumerate(curve):
        y = f0 + 1.1 * (x - eave) / (curve[0][0] - eave)
        points |= {f"a{k}": (x, f1, z), f"b{k}": (x, y, z), f"c{k}": (curve[0][0], y, z)}
    del points["c0"]
    faces = ["b0 b1 c1"]
    for k in range(4):
        faces += [f"a{k} a{k + 1} b{k + 1}", f"a{k} b{k + 1} b{k}"]
        if k:
            faces += [f"b{k} b{k + 1} c{k + 1}", f"b{k} c{k + 1} c{k}"]
    w.mesh("iron", (points, ",".join(faces)), 17.76)
    side, ends = Boarded("side"), Boarded("end")
    for f, a, b in ((side, -f1, -f0), (ends, eave, WALL)):  # the edge, cut into points
        f.band("trim", a, b, 17.68, 17.8, 0.02, 0.06)
        n = round((b - a) / 0.2)
        for k in range(n):
            x = a + (b - a) * (k + 0.5) / n
            f.flat("trim", [(x, 17.56), (x + 0.09, 17.69), (x - 0.09, 17.69)], 0.0, 0.02, 0.06)
    w.put(side, -90, (eave + 0.06, 0.0))
    w.put(ends, 0, (0.0, f0 + 0.06))
    w.box("trim", -7.97, WALL, f0 + 0.05, f1, FOOT, 15.5)
    for y in (-8.95, -7.5, -5.28, -3.03, -0.6):
        for d in (-0.13, 0.13):
            w.box("trim", -7.9, -7.82, y + d - 0.04, y + d + 0.04, 15.5, 17.76)
    w.box("trim", -7.9, -7.82, -9.0, 0.8, 16.42, 16.48)
    w.box("trim", -7.9, -7.82, -9.0, 0.8, 15.62, 15.67)
    for k in range(66):
        y = -8.75 + 0.145 * k
        w.box("trim", -7.875, -7.845, y - 0.02, y + 0.02, 15.64, 16.45)
    w.box("trim", -7.5, WALL, -9.06, -9.0, 15.5, 17.76)  # the closed end
    for k in range(7):  # and the lattice beside it
        for s in (-1, 1):
            z = 15.7 + 0.3 * k
            ends.m.solids.clear()
            ends.bar("trim", (-7.82, z + 0.15 * (1 - s)), (-7.5, z + 0.15 * (1 + s)), 0.015, 0.0, 0.03)  # noqa: E501  # fmt: skip
            w.put(ends, 0, (0.0, -9.03))
    wall = Boarded("wall")
    for y in (-7.9, -6.0, -3.8, -1.4):  # glazed doors under the verandah
        wall.strip("trim", -y - 0.55, -y + 0.55, 15.5, 17.6, 0.04)
        for s in (-1, 1):
            wall.strip("glass", -y + s * 0.25 - 0.2, -y + s * 0.25 + 0.2, 15.9, 17.5, 0.06)
    w.put(wall, -90, (WALL, 0.0))

    # the glasshouse, and the slate lean-to that shares its ridge
    x0, x1, y0, y1, ridge, low = -10.1, -6.65, 0.95, 9.8, 18.74, 16.97
    fall = (ridge - low) / (x1 - x0 + 0.2)
    w.m.prism("pale glass", [(x0, 15.6), (x1, 15.6), (x1, ridge - 0.04), (x0, low + 0.2 * fall - 0.04)], "y", y0, y1 - 0.15)  # noqa: E501  # fmt: skip
    w.box("cob", x0 - 0.04, x1, y0 - 0.04, y1 - 0.11, FOOT, 15.72)
    n = 22
    for k in range(n + 1):
        y = y0 - 0.08 + (y1 - y0 + 0.1) * k / n
        wide = 0.05 if k % 2 else 0.1
        w.m.prism("trim", [(x0 - 0.2, low - 0.04), (x1, ridge - 0.05), (x1, ridge + 0.01), (x0 - 0.2, low + 0.01)], "y", y - wide, y + wide)  # noqa: E501  # fmt: skip
    w.box("trim", x0 - 0.14, x0 - 0.02, y0 - 0.1, y1 - 0.1, low - 0.2, low - 0.05)
    eaves = Boarded("eaves")
    for k in range(25):
        y = y0 + (y1 - 0.15 - y0) * k / 24
        t = 0.07 if k % 4 == 0 else 0.025
        eaves.strip("trim", -y - t, -y + t, 15.72, low - 0.1, 0.05, 0.05)
    eaves.band("trim", 0.1 - y1, 0.05 - y0, 15.7, 15.78, 0.1, 0.05)
    w.put(eaves, -90, (x0, 0.0))
    for turn, y, s in ((0, y0, 1), (180, y1 - 0.15, -1)):
        e = Boarded("glass end")
        e.m.prism("trim", [(s * (x0 - 0.1), low - 0.16), (s * x1, ridge - 0.22), (s * x1, ridge - 0.05), (s * (x0 - 0.1), low - 0.0)], "y", -0.07, 0.05)  # noqa: E501  # fmt: skip
        e.strip("trim", *span(s * x0, s * x1), 16.7, 16.8, 0.05)
        for k in range(13):
            x = x0 + 0.08 + 0.27 * k
            t = 0.06 if k in (0, 3, 6, 9, 12) else 0.025
            e.strip("trim", s * x - t, s * x + t, 15.7, low - 0.1 + fall * (x - x0), 0.05, 0.05)
        w.put(e, turn, (0.0, y))
    w.m.prism("cob", [(x1, FOOT), (-2.55, FOOT), (-2.55, 17.4), (x1, ridge - 0.12)], "y", BACK, 9.45)  # noqa: E501  # fmt: skip
    w.m.prism("slate", [(x1, ridge - 0.12), (-2.3, 17.35), (-2.3, 17.47), (x1, ridge)], "y", BACK, 9.68)  # noqa: E501  # fmt: skip
    w.m.prism("red", [(x1 - 0.03, ridge - 0.24), (-2.3, 17.24), (-2.3, 17.46), (x1 - 0.03, ridge)], "y", 9.68, 9.74)  # noqa: E501  # fmt: skip
    v = Boarded("vent")
    for k in range(5):
        v.strip("trim", 3.3, 4.6, 16.1 + 0.11 * k, 16.19 + 0.11 * k, 0.03 + 0.01 * (k % 2))
    v.band("trim", 3.2, 4.7, 16.66, 16.72, 0.18, 0.05)
    w.put(v, 180, (0.0, 9.45))


def _rear(w: Boarded) -> None:
    f = Boarded("back")
    _casement(f, 4.12, 0.5, 19.32, 20.42, False)
    _casement(f, -2.86, 0.5, 19.46, 20.5, False)
    f.strip("trim", 0.27, 0.97, 18.93, 20.2, 0.05)
    f.strip("glass", 0.33, 0.91, 18.98, 20.12, 0.06)
    for x in (0.33, 0.62, 0.91):
        f.strip("trim", x - 0.03, x + 0.03, 18.98, 20.12, 0.08)
    f.band("red", 0.2, 1.04, 18.86, 18.94, 0.1, 0.1)
    f.strip("glass", 0.1, 1.3, 15.5, 17.8, 0.05)  # the back door
    f.band("trim", 0.0, 1.4, 17.82, 17.95, 0.12, 0.1)
    w.put(f, 180, (0.0, BACK))
    # the pantry
    w.box("trim", 0.55, 4.9, BACK, 4.85, FOOT, 18.1)
    w.m.prism("slate", [(BACK, 18.68), (5.08, 18.04), (5.08, 18.14), (BACK, 18.78)], "x", 0.4, 4.95)
    p = Boarded("pantry")
    for k in range(13):
        z = 15.0 + 0.24 * k
        p.strip("cob", -4.85, -0.6, z, z + 0.02, 0.012)
    p.strip("trim", -3.3, -1.2, 15.88, 16.86, 0.05)
    for a, b in ((-3.2, -2.68), (-2.56, -1.94), (-1.82, -1.3)):
        p.strip("glass", a, b, 15.95, 16.78, 0.06)
        p.strip("trim", (a + b) / 2 - 0.02, (a + b) / 2 + 0.02, 15.95, 16.78, 0.07)
    p.band("red", -3.4, -1.1, 15.8, 15.88, 0.12, 0.05)
    w.put(p, 180, (0.0, 4.85))
    # the kitchen wing, with an iron roof
    at, top, fall = KITCHEN
    _roof(w, "y", KITCHEN, 2.76, -1.7, 8.55, "iron")
    w.m.prism("cob", [(4.88, FOOT), (9.68, FOOT), (9.68, 18.05), (at, top - 0.15), (4.88, 18.05)], "y", -1.45, 8.25)  # noqa: E501  # fmt: skip
    for y in (-1.74, 8.52):
        for s in (-1, 1):
            w.m.prism("red", [(at, top - 0.01), (at + s * 2.76, top - fall * 2.76 - 0.01), (at + s * 2.76, top - fall * 2.76 - 0.2), (at, top - 0.25)], "y", y, y + 0.06)  # noqa: E501  # fmt: skip
    _stack(w, (6.93, 7.62), (7.2, 8.15), 19.5, 20.87, True)
    w.box("iron", 4.65, 7.8, 8.25, 10.0, 17.42, 17.5)  # the shed behind it
    w.box("trim", 4.85, 7.65, 8.2, 9.85, FOOT, 17.43)
    w.box("cob", 5.2, 7.6, -3.1, -1.4, FOOT, 17.3)  # and a porch on the right
    w.m.prism("iron", [(5.2, 17.98), (7.8, 17.2), (7.8, 17.28), (5.2, 18.06)], "y", -3.3, -1.4)
    w.m.prism("cob", [(5.2, 17.2), (7.6, 17.2), (5.2, 17.99)], "y", -3.1, -1.4)


def build() -> Model:
    w = Boarded("broadgreen_house")
    _main(w)
    _front(w)
    _left(w)
    _rear(w)
    return w.m.placed(TURN, CENTRE, DATUM)
