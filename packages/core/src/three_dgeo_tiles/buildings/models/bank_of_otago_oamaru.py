# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Bank of Otago, later the National Bank, in Oamaru (Robert Lawson, 1870 to 1871).

Sizes: the roofs, parapets and cornices come from LiDAR of 2021, and the front from photographs of
2009 and 2010 whose cameras were worked out from it. Heights are above NZVD2016. The plan's x axis
runs to the right as seen from Thames Street (south), and y goes into the building (ADR 0156)."""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, arched, rect, span

MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#d9d0b8", 0.85),
    "iron": ("#c3cdd2", 0.45),
    "pale iron": ("#dfe2e0", 0.45),
    "glass": ("#39424a", 0.25),
    "frame": ("#4a4f50", 0.6),
    "door": ("#3d4a41", 0.6),
    "paving": ("#a5a299", 0.95),
    "unit": ("#b9bcbb", 0.6),
}

DATUM = 7.6
TURN = -108.2
CENTRE = (0.0, 0.0)
FOOT = 4.2

MID = 1.69  # the middle of the front
HALF, FACE, REAR = 8.1, -9.45, -0.57  # the front block
PORCH, EDGE = 4.5, -12.28  # the portico
OUT = 0.67  # the cornice
CORNICE, PARAPET, APEX = 17.46, 18.18, 19.46
SLOPE = (APEX - CORNICE) / (PORCH + OUT)
COLUMNS = (-4.08, -1.36, 1.36, 4.08)
PATH: Section = [(MID - HALF, REAR), (MID - HALF, FACE), (MID - PORCH, FACE), (MID - PORCH, EDGE), (MID + PORCH, EDGE), (MID + PORCH, FACE), (MID + HALF, FACE), (MID + HALF, REAR)]  # noqa: E501  # fmt: skip
SHAFT, NECK, ARCHITRAVE = 8.74, 14.83, 15.75


def _fluted(w: Boarded, x: float, y: float, r0: float, r1: float, z0: float, z1: float, flutes: int = 18) -> None:  # noqa: E501  # fmt: skip
    """A shaft with sharp-edged flutes, a little narrower at the top."""
    n = 2 * flutes
    v: list[Point] = [(x, y, z0)]
    for r, z in ((r0, z0), ((r0 * 2 + r1) / 3 + 0.01, (z0 * 2 + z1) / 3), (r1, z1)):
        for k in range(n):
            q = r * (1.0 if k % 2 else 0.9)
            v.append((x + q * math.cos(math.pi * k / flutes), y + q * math.sin(math.pi * k / flutes), z))  # noqa: E501  # fmt: skip
    v.append((x, y, z1))
    top = len(v) - 1
    tris: list[tuple[int, int, int]] = []
    for k in range(n):
        j = (k + 1) % n
        tris += [(0, 1 + j, 1 + k), (top, 1 + 2 * n + k, 1 + 2 * n + j)]
        for a in (1, 1 + n):
            tris += [(a + k, a + j, a + n + j), (a + k, a + n + j, a + n + k)]
    w.m.add("stone", v, tris, 10.0)


def _leaf(w: Boarded, x: float, y: float, a: float, r: float, z: float, high: float, wide: float) -> None:  # noqa: E501  # fmt: skip
    """A leaf of a capital: it stands against the bell, and its tip bends outwards."""
    c, s = math.cos(a), math.sin(a)
    p = [(r - 0.05, -wide, z), (r - 0.05, wide, z), (r + 0.05, wide * 0.8, z + high * 0.7),
         (r + 0.05, -wide * 0.8, z + high * 0.7), (r + 0.15, 0.0, z + high)]  # fmt: skip
    v: list[Point] = [(x + u * c - t * s, y + u * s + t * c, q) for u, t, q in p]
    v.append((x + (r - 0.08) * c, y + (r - 0.08) * s, z + high * 0.6))
    w.m.add("stone", v, [(0, 1, 2), (0, 2, 3), (3, 2, 4), (1, 0, 5), (2, 1, 5), (4, 2, 5), (3, 4, 5), (0, 3, 5)])  # noqa: E501  # fmt: skip


def _column(w: Boarded, x: float, y: float) -> None:
    w.box("stone", x - 0.63, x + 0.63, y - 0.63, y + 0.63, FOOT + 2.6, 8.42)
    w.box("stone", x - 0.56, x + 0.56, y - 0.56, y + 0.56, 8.42, 8.53)
    m = Model("turned")
    m.turned("stone", [(0.52, 8.53), (0.54, 8.6), (0.43, 8.66), (0.47, SHAFT), (0.4, 8.78)], 20)
    m.turned("stone", [(0.34, NECK - 0.04), (0.4, NECK), (0.35, NECK + 0.05), (0.36, 15.3), (0.47, 15.6)], 16)  # noqa: E501  # fmt: skip
    w.put_model(m, 0, (x, y))
    _fluted(w, x, y, 0.385, 0.355, SHAFT + 0.02, NECK)
    for k in range(8):
        _leaf(w, x, y, math.pi * k / 4, 0.36, NECK + 0.05, 0.36, 0.13)
        _leaf(w, x, y, math.pi * (k + 0.5) / 4, 0.38, NECK + 0.3, 0.36, 0.11)
    for k in range(4):  # the scrolls under the corners
        _leaf(w, x, y, math.pi * (k + 0.5) / 2, 0.5, 15.3, 0.33, 0.1)
    w.box("stone", x - 0.52, x + 0.52, y - 0.52, y + 0.52, 15.6, ARCHITRAVE)


def _pilaster(f: Boarded, x: float) -> None:
    """A flat column on the wall, with the same capital as the round ones."""
    f.strip("stone", x - 0.47, x + 0.47, 8.0, 8.43, 0.2)
    f.strip("stone", x - 0.56, x + 0.56, 8.43, 8.58, 0.24)
    f.strip("stone", x - 0.51, x + 0.51, 8.58, 8.74, 0.19)
    f.strip("stone", x - 0.45, x + 0.45, 8.74, NECK, 0.07)
    for k in range(6):
        u = x - 0.45 + 0.9 * (k + 0.5) / 6
        f.strip("stone", u - 0.045, u + 0.045, 8.8, NECK - 0.06, 0.12)
    f.strip("stone", x - 0.49, x + 0.49, NECK - 0.04, NECK + 0.04, 0.15)
    f.strip("stone", x - 0.45, x + 0.45, NECK, 15.6, 0.1)
    f.strip("stone", x - 0.6, x + 0.6, 15.6, ARCHITRAVE, 0.26)
    for n, z, half in ((3, NECK + 0.05, 0.17), (4, NECK + 0.33, 0.13)):
        for k in range(n):
            u = x + 0.9 * ((k + 0.5) / n - 0.5)
            f.m.add("stone", [(u - half, -0.1, z), (u + half, -0.1, z), (u + half * 0.7, -0.17, z + 0.26), (u - half * 0.7, -0.17, z + 0.26), (u, -0.27, z + 0.36), (u, 0.0, z + 0.2)], [(0, 1, 2), (0, 2, 3), (3, 2, 4), (1, 0, 5), (2, 1, 5), (4, 2, 5), (3, 4, 5), (0, 3, 5)])  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        f.flat("stone", rect(0.12, 15.3, 15.6), x + s * 0.47, 0.24)


def _pane(f: Boarded, at: float, half: float, z0: float, z1: float, out: float = 0.05) -> None:
    """The bars of a sash window on its glass."""
    f.strip("frame", at - half, at + half, (z0 + z1) / 2 - 0.035, (z0 + z1) / 2 + 0.035, out, 0.1)


def _arch(f: Boarded, at: float, half: float, sill: float, top: float, rim: float) -> None:
    """A round-headed window with a moulded arch and a keystone."""
    spring = top - half
    f.flat("stone", arched(half + rim, spring - 0.1, spring, 12), at, 0.1)
    f.flat("stone", arched(half + 0.16, sill - 0.05, spring, 12), at, 0.13)
    f.flat("frame", arched(half, sill, spring, 12), at, 0.14, 0.2)
    f.flat("glass", arched(half - 0.06, sill + 0.08, spring, 12), at, 0.15, 0.2)
    _pane(f, at, half - 0.04, sill, top, 0.17)
    f.strip("stone", at - 0.13, at + 0.13, top + 0.02, top + rim + 0.06, 0.2)


def _square(f: Boarded, at: float, half: float, sill: float, top: float) -> None:
    f.strip("stone", at - half - 0.2, at + half + 0.2, sill - 0.05, top + 0.2, 0.08)
    f.strip("stone", at - half - 0.27, at + half + 0.27, top + 0.2, top + 0.34, 0.2)
    f.strip("frame", at - half, at + half, sill, top, 0.1, 0.2)
    f.strip("glass", at - half + 0.06, at + half - 0.06, sill + 0.08, top - 0.06, 0.11, 0.2)
    _pane(f, at, half - 0.04, sill, top, 0.13)


def _bay(f: Boarded, at: float) -> None:
    """A bay at the corners: a square window over a round-headed one."""
    _square(f, at, 0.55, 12.95, 15.1)
    f.strip("stone", at - 0.75, at + 0.75, 12.78, 12.9, 0.16)
    _arch(f, at, 0.59, 9.05, 11.74, 0.4)
    for s in (-1, 1):
        f.strip("stone", *span(at + s * 0.59, at + s * 1.02), 10.95, 11.1, 0.15)
    f.strip("stone", at - 0.8, at + 0.8, 8.88, 9.02, 0.16)


def _front(w: Boarded) -> None:
    f = Boarded("front")
    for x in (-6.84, *COLUMNS, 6.84):
        _pilaster(f, x)
    for x in (-5.45, 5.45):
        _bay(f, x)
    for x in (-2.72, 0.0, 2.72):
        _arch(f, x, 0.56, 12.95, 15.32, 0.3)
        f.strip("stone", x - 0.75, x + 0.75, 12.78, 12.9, 0.16)
    for x in (-2.72, 2.72):
        _square(f, x, 0.58, 9.26, 11.78)
        f.strip("stone", x - 0.8, x + 0.8, 9.06, 9.2, 0.16)
    f.strip("stone", -0.85, 0.85, 8.0, 11.95, 0.1)
    f.strip("stone", -0.95, 0.95, 11.95, 12.1, 0.2)
    f.strip("door", -0.6, 0.6, 8.02, 11.25, 0.12, 0.2)
    f.strip("glass", -0.6, 0.6, 11.33, 11.78, 0.12, 0.2)
    for x in (-0.28, 0.28):
        for z0, z1 in ((8.25, 9.1), (9.3, 11.05)):
            f.strip("frame", x - 0.2, x + 0.2, z0, z1, 0.135, 0.1)
    stops = [-HALF, *(x + s * 0.5 for x in (-6.84, *COLUMNS, 6.84) for s in (-1, 1)), HALF]
    for a, b in zip(stops[::2], stops[1::2], strict=True):
        f.strip("stone", a, b, 12.3, 12.5, 0.1)
        f.strip("stone", a, b, 12.5, 12.62, 0.2)
        f.strip("stone", a, b, 8.0, 8.45, 0.1)
    w.put(f, 0, (MID, FACE))

    for s in (-1, 1):  # the two sides
        f = Boarded("side")
        for z0, z1, o in ((12.3, 12.5, 0.1), (12.5, 12.62, 0.2), (8.0, 8.45, 0.1)):
            f.strip("stone", *span(s * FACE, s * REAR), z0, z1, o)
        if s > 0:  # the only bay of the sides that a photograph shows
            _bay(f, FACE + 1.77)
        w.put(f, s * 90, (MID + s * HALF, 0.0))
        corner = MID + s * HALF
        for k in range(14):
            z = 8.55 + 0.52 * k if k < 7 else 12.72 + 0.49 * (k - 7)
            a, b = (0.62, 0.36) if k % 2 else (0.36, 0.62)
            w.box("stone", *span(corner - s * a, corner + s * 0.05), FACE - 0.05, FACE + b, z, z + 0.3)  # noqa: E501  # fmt: skip


def _teeth(w: Boarded) -> None:
    """The small blocks and the brackets under the cornice, on every wall but the back."""
    for (ax, ay), (bx, by) in pairwise(PATH):
        n = math.hypot(bx - ax, by - ay)
        turn = math.degrees(math.atan2(by - ay, bx - ax))
        f = Boarded("teeth")
        ends = [0.0, n]
        if (ax, ay) == PATH[1] or (ax, ay) == PATH[5]:  # room for the corner with the portico
            ends = [0.0, n - OUT] if (ax, ay) == PATH[1] else [OUT, n]
        if (ax, ay) in (PATH[2], PATH[4]):
            ends = [OUT, n] if (ax, ay) == PATH[2] else [0.0, n - OUT]
        for step, half, z0, z1, out in ((0.21, 0.055, 16.84, 17.0, 0.2), (0.7, 0.12, 17.1, 17.3, 0.56)):  # noqa: E501  # fmt: skip
            k = round((ends[1] - ends[0]) / step)
            for i in range(k):
                x = ends[0] + (i + 0.5) * (ends[1] - ends[0]) / k
                f.strip("stone", x - half, x + half, z0, z1, out, 0.05)
                if out > 0.5:
                    f.box("stone", x - half, x + half, -out, 0.0, z0 + 0.06, z1 + 0.02)
        w.put(f, turn, (ax, ay))


def _gable(w: Boarded, y0: float, y1: float, teeth: bool) -> None:
    """A low gable on the cornice: two sloping cornices over a flat face."""
    far = PORCH + OUT
    for s in (-1, 1):

        def line(u: float, drop: float, s: int = s) -> tuple[float, float]:
            return MID + s * u, CORNICE + (far - u) * SLOPE - drop

        def slab(a: float, b: float, drop: float, deep: float, front: float, back: float) -> None:
            w.m.prism("stone", [line(a, drop), line(b, drop), line(b, drop + deep), line(a, drop + deep)], "y", front, back)  # noqa: E501  # fmt: skip

        slab(0.0, far, 0.0, 0.17, y0, y1)
        if not teeth:
            continue
        slab(0.0, far - 0.3, 0.17, 0.08, y0 + 0.1, y1)
        slab(0.0, far - 1.25, 0.47, 0.24, y0 + 0.52, y1)
        for k in range(7):
            u = 0.4 + 0.64 * k
            slab(u, u + 0.24, 0.24, 0.2, y0 + 0.12, y0 + 0.9)
        for k in range(19):
            u = 0.1 + 0.2 * k
            slab(u, u + 0.11, 0.52, 0.16, y0 + 0.46, y0 + 0.8)
    face = y0 + (OUT if teeth else 0.06)
    w.m.prism("stone", [(MID - far + 0.3, CORNICE - 0.1), (MID + far - 0.3, CORNICE - 0.1), (MID, APEX - 0.15)], "y", face, y1)  # noqa: E501  # fmt: skip


def _block(w: Boarded) -> None:
    """The front block with its portico, cornices, parapets and roof."""
    left, right = MID - HALF, MID + HALF
    w.box("stone", left, right, FACE, REAR, FOOT, 16.5)
    w.box("stone", MID - PORCH, MID + PORCH, EDGE, FACE + 0.1, ARCHITRAVE, 17.35)
    for z0, z1, out in ((ARCHITRAVE, 15.98, 0.0), (15.98, 16.12, 0.05), (16.12, 16.22, 0.12), (16.75, 16.84, 0.08), (17.0, 17.1, 0.24), (17.3, 17.38, 0.6), (17.38, CORNICE, OUT)):  # noqa: E501  # fmt: skip
        if out:
            w.along("stone", PATH, out, z0, z1, deep=0.4)
    _teeth(w)
    for a, b, y0, y1 in ((left, left + 0.53, FACE, REAR), (right - 0.53, right, FACE, REAR)):
        w.box("stone", a, b, y0, y1, 16.4, PARAPET)
    for s in (-1, 1):
        a, b = MID + s * HALF, MID + s * PORCH
        w.box("stone", *span(a, b - s * 0.5), FACE, FACE + 0.5, 16.4, PARAPET - 0.005)
        w.box("stone", *span(b, b - s * 0.5), EDGE, FACE + 0.2, 17.3, PARAPET - 0.01)
        w.box("stone", *span(a, MID + s * 3.0), REAR - 0.53, REAR, 16.4, PARAPET - 0.005)
    _gable(w, EDGE - OUT - 0.01, -11.4, True)
    _gable(w, REAR - 0.48, REAR + OUT + 0.01, False)
    for s in (-1, 1):  # the roof falls from the ridge to two gutters, and rises to the parapets
        ridge, gutter, side = (
            (1.81, 19.09),
            (1.71 + s * 5.56, 16.9),
            (MID + s * (HALF - 0.5), 17.66),
        )
        w.m.prism("iron", [(ridge[0], 16.3), (gutter[0], 16.3), gutter, ridge], "y", FACE + 0.4, REAR - 0.4)  # noqa: E501  # fmt: skip
        w.m.prism("iron", [(gutter[0], 16.3), (side[0], 16.3), side, gutter], "y", FACE + 0.4, REAR - 0.4)  # noqa: E501  # fmt: skip
        w.m.prism("iron", [(1.81, 17.2), (MID + s * 4.1, 17.2), (MID + s * 4.1, 17.48), ridge], "y", -11.5, FACE + 0.5)  # noqa: E501  # fmt: skip
    w.box("unit", -0.75, -0.2, -3.15, -2.3, 18.0, 19.1)
    w.m.prism("glass", [(3.6, 18.3), (4.5, 18.0), (4.5, 18.12), (3.6, 18.46)], "y", -2.5, -1.95)


def _wing(w: Boarded) -> None:
    """The flat-roofed wing at the back, of the 1980s."""
    a, b, y1, top = -6.35, 8.2, 12.25, 13.07
    w.box("stone", a, b, REAR, y1, FOOT, 12.1)
    w.m.prism("pale iron", [(REAR, 12.0), (y1 - 0.2, 12.0), (y1 - 0.2, 12.26), (REAR, 12.54)], "x", a + 0.2, b - 0.2)  # noqa: E501  # fmt: skip
    w.box("stone", a, a + 0.4, REAR, y1, 12.0, top)
    w.box("stone", b - 0.4, b, 1.8, y1, 12.0, top)
    w.box("stone", a, b, y1 - 0.35, y1, 12.0, top - 0.005)
    w.box("stone", b - 0.1, 9.85, REAR, 1.8, FOOT, 12.7)
    w.box("stone", 9.45, 9.85, REAR, 1.8, 12.6, top)
    for x0, x1, y2, y3, z in ((-0.3, 0.55, 0.3, 1.35, 14.04), (1.15, 1.75, 0.5, 1.2, 13.9), (2.6, 3.65, 0.3, 1.3, 13.57), (5.5, 6.15, 0.0, 0.65, 14.04)):  # noqa: E501  # fmt: skip
        w.box("unit", x0, x1, y2, y3, 12.3, z)


def _forecourt(w: Boarded) -> None:
    """The raised ground before the doors, and the low wall along the street."""
    w.box("paving", MID - HALF, MID + HALF, -11.75, FACE, FOOT + 2.6, 8.0)
    w.box("paving", MID - 0.73, MID + 0.73, -12.15, -11.7, FOOT + 2.6, 7.8)
    for a, b in ((-8.9, -4.7), (-3.45, -1.99), (1.99, 3.45), (4.7, 7.5)):
        w.box("stone", MID + a, MID + b, -12.1, -11.75, FOOT + 2.6, 8.35)
        w.box("stone", MID + a, MID + b, -12.16, -11.69, 8.3, 8.44)
    w.box("stone", 9.2, 9.95, -12.4, -11.65, FOOT + 2.6, 8.75)
    w.box("stone", 9.12, 10.03, -12.48, -11.57, 8.75, 8.93)


def build() -> Model:
    w = Boarded("bank_of_otago_oamaru")
    _block(w)
    _front(w)
    for x in COLUMNS:
        _column(w, MID + x, -11.86)
    _wing(w)
    _forecourt(w)
    return w.m.placed(TURN, CENTRE, DATUM)
