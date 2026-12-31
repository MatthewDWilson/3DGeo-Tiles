# SPDX-License-Identifier: AGPL-3.0-or-later
"""National Tobacco Company Building, Ahuriri, Napier (Louis Hay, 1925; front 1933).

The record beside this file (``national_tobacco_napier.json``) gives the sources, the rights
and the position. The model is the office block at the corner, not the factory behind it.

x runs to the right (north-west) along the entrance front, y runs back, and the heights are
those of the survey until the end, where they become metres above the anchor.

**Measured** in the open 2023 Hawke's Bay LiDAR: the position and direction, the walls'
corners, the parapets, the roofs, the chimneys and the flagpoles.

**Measured from photographs:** the arch and its flowers, the doors, the friezes, windows,
panels and mouldings, the steps and the lamps.

**Assumed:** the window of the second side bay, which a lamp post half hides, and the side
walls that no open photograph shows, which are plain. The roof's colour is a guess.

**Simplified or left out:** the lettering over the door, the leaves of the carved flowers and
vines, the coloured glass, the carving of the doors, flags, signs, wires and plants.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: Anticlockwise from east to the x axis, and the paving before the door in the survey's
#: heights.
TURN_DEG, GROUND = 145.5, 3.3
#: The foot below the ground, the flat roof behind the parapets and the parapets' top.
FOOT, ROOF, TOP = 2.4, 8.0, 9.48
THICK = 0.32
#: The entrance front: left, right and its line; and the line of the wings beside it.
LEFT, RIGHT, FRONT, WING = -3.9, 3.7, -0.18, 1.66
#: The sides: the left wing, the wider part behind it, and the three steps to the right.
SIDE, BACK_SIDE = -8.72, -9.2
FIRST, SECOND, THIRD = (4.68, 6.7), (6.6, 10.02), (9.28, 18.25)
#: The arch: its middle, the height where it springs and its four radii.
MID, SPRING = -0.1, 5.24
HOLE, INNER, PANEL, OUTER = 1.45, 1.62, 2.56, 2.86
#: The opening under the arch, left and right of its middle, and the top step.
JAMBS, SILL = (-1.12, 1.09), 4.05

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "cream": ("#dfd3ab", 0.9),
    "pale": ("#e9e0c2", 0.9),
    "joint": ("#c6b98f", 0.95),
    "pink": ("#dfbcb0", 0.9),
    "rose": ("#c08386", 0.9),
    "flower": ("#963f3b", 0.8),
    "white": ("#e8e6e0", 0.7),
    "green": ("#5b7048", 0.8),
    "groove": ("#3a4636", 0.9),
    "glass": ("#2b2f36", 0.25),
    "lamp": ("#9db4ac", 0.4),
    "bronze": ("#5a4433", 0.6),
    "brass": ("#a5873f", 0.45),
    "wood": ("#935c33", 0.7),
    "carved": ("#5f3b24", 0.8),
    "tile": ("#3d4c54", 0.5),
    "nosing": ("#a4493d", 0.7),
    "roof": ("#a3a49f", 0.8),
}


def _stud(f: Front, material: str, section: Section, out: float) -> None:
    """A flat shape on the wall that narrows to a point behind it."""
    n = len(section)
    u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
    tris = [(0, k, k + 1) for k in range(1, n - 1)] + [((k + 1) % n, k, n) for k in range(n)]
    f.m.add(material, [*((a, -out, b) for a, b in section), (u, 0.08 - out, z)], tris)


def _disc(u: float, z: float, r: float, sides: int, turn: float = 0.0) -> Section:
    """A round shape with ``sides`` corners."""
    angles = [turn + 2 * math.pi * k / sides for k in range(sides)]
    return [(u + r * math.cos(a), z + r * math.sin(a)) for a in angles]


def _line(p: tuple[float, float], q: tuple[float, float], w: float) -> Section:
    """A bar ``w`` wide between two points on the wall."""
    d = math.hypot(q[0] - p[0], q[1] - p[1])
    a, b = -(q[1] - p[1]) / d * w / 2, (q[0] - p[0]) / d * w / 2
    return [(p[0] - a, p[1] - b), (q[0] - a, q[1] - b), (q[0] + a, q[1] + b), (p[0] + a, p[1] + b)]


def _rose(f: Front, u: float, z: float, r: float, out: float, heart: str = "cream") -> None:
    """A flower: a five-cornered leaf shape with a heart."""
    _stud(f, "pale", _disc(u, z, r, 5, 0.3), out)
    _stud(f, heart, _disc(u, z, 0.45 * r, 5), out + 0.015)


def _frieze(f: Front, a: float, b: float, z0: float, z1: float, roses: int) -> None:
    """A pink strip with roses, and flutes between each pair of them."""
    f.band("pink", a, b, z0, z1, 0.012, 0.1)
    each = (b - a) / roses
    for k in range(roses):
        _rose(f, a + (k + 0.5) * each, (z0 + z1) / 2, 0.12, 0.03)
        if k % 2 == 0:
            for j in range(4):
                u = a + k * each + 0.03 + 0.05 * j - (0.09 if k else 0.0)
                _stud(f, "cream", rect(0.014, z0, z1, u), 0.03)


def _garland(f: Front, at: float, half: float, z0: float, z1: float) -> None:
    """A pink panel with a rose in both upper corners and stems hanging from them."""
    f.band("pink", at - half, at + half, z0, z1, 0.012, 0.1)
    for side in (-1, 1):
        u = at + side * (half - 0.13)
        _rose(f, u, z1 - 0.12, 0.12, 0.035)
        _rose(f, u, z0 + 0.36 * (z1 - z0), 0.08, 0.035)
        for d in (-0.035, 0.035):
            _stud(f, "cream", rect(0.012, z0 + 0.12, z1 - 0.2, u + d), 0.025)


def _window(f: Front, at: float, half: float, z0: float, z1: float) -> None:
    """A sash window in its opening: the upper pane is leaded."""
    f.band("green", at - half, at + half, z0, z1, -0.12, 0.3)
    f.band("white", at - half + 0.035, at + half - 0.035, z0 + 0.02, z1 - 0.035, -0.1, 0.3)
    split = z0 + 0.63 * (z1 - z0)
    _stud(f, "glass", rect(half - 0.08, z0 + 0.13, split - 0.03, at), -0.085)
    _stud(f, "glass", rect(half - 0.08, split + 0.03, z1 - 0.08, at), -0.085)
    for k in range(1, 5):
        u = at + (half - 0.08) * (k / 2.5 - 1)
        _stud(f, "lamp", rect(0.006, split + 0.03, z1 - 0.08, u), -0.07)
    z = split + 0.55 * (z1 - split)
    _stud(f, "lamp", _line((at - half + 0.08, z), (at + half - 0.08, z), 0.03), -0.065)


def _joints(f: Front, a: float, b: float, z0: float, z1: float, arch: list[tuple[float, float]]) -> None:  # noqa: E501  # fmt: skip
    """The level joints that divide the plaster into blocks, up to the edge of ``arch``
    (middle, radius)."""
    count = round((z1 - z0) / 0.29)
    for k in range(count + 1):
        z = z0 + (z1 - z0) * k / count
        parts = [(a, b)]
        for at, r in arch:
            if z - SPRING < r:
                w = math.sqrt(r * r - (z - SPRING) ** 2)
                parts = [(a, at - w), (at + w, b)]
        for lo, hi in parts:
            _stud(f, "joint", rect((hi - lo) / 2, z - 0.007, z + 0.007, (lo + hi) / 2), 0.012)


def _wall(
    a: float, b: float, ends: tuple[bool, bool] = (False, False),
    holes: tuple[tuple[float, float, float, float], ...] = (), raised: bool = False,
) -> Front:  # fmt: skip
    """A wall of the wings from ``a`` to ``b`` with its mouldings. ``ends`` says at which end
    the mouldings turn an outer corner, and ``holes`` gives (middle, half, bottom, top)."""
    f = Front("wall")
    edge = a
    for at, half, z0, z1 in holes:
        f.band("cream", edge, at - half, FOOT, TOP, 0.0, THICK)
        f.band("cream", at - half, at + half, FOOT, z0, 0.0, THICK)
        f.band("cream", at - half, at + half, z1, TOP, 0.0, THICK)
        edge = at + half
    f.band("cream", edge, b, FOOT, TOP, 0.0, THICK)

    def strip(material: str, z0: float, z1: float, out: float) -> None:
        f.band(material, a - out * ends[0], b + out * ends[1], z0, z1, out, 0.1)

    strip("cream", 8.3, 8.5, 0.12)
    strip("pink", 8.36, 8.44, 0.13)
    strip("cream", 7.85, 7.9, 0.06)
    strip("cream", 7.73, 7.78, 0.04)
    strip("rose", FOOT, 3.95, 0.06)
    if not holes:
        for z0, z1 in ((4.24, 4.96), (5.68, 7.44), (8.8, 9.2)):
            _joints(f, a, b, z0, z1, [])
    if not raised:
        strip("cream", 5.25, 5.4, 0.1)
    return f


def _bay(f: Front, at: list[float], half: float, z0: float) -> None:
    """Windows with the upright strips beside them, the panels below and the frieze above."""
    for u in at:
        _window(f, u, half, z0, 7.4)
        _garland(f, u, half, 4.05, 5.05 if z0 < 6 else 6.15)
    gap = at[1] - at[0] - 2 * half if len(at) > 1 else 0.0
    for u in at[1:]:  # the flutes at the top of the piers
        for j in range(-2, 3):
            _stud(f, "groove", rect(0.008, 7.55, 7.7, u - half - gap / 2 + 0.055 * j), 0.012)
    a, b = at[0] - half - 0.13, at[-1] + half + 0.13
    for u in (a, b):
        _rose(f, u, 7.62, 0.07, 0.03)
        _rose(f, u, 7.48, 0.06, 0.03)
    _frieze(f, a - 0.1, b + 0.1, 8.84, 9.14, 2 * len(at))


def _arch(f: Front) -> None:
    """The wall round the arch, its rings and the fourteen flowers on their stems."""
    n = 20
    turns = [math.pi * k / n for k in range(n + 1)]

    def at(r: float, t: float) -> tuple[float, float]:
        return MID + r * math.cos(t), SPRING + r * math.sin(t)

    mean = (PANEL + OUTER) / 2
    for k in range(n):
        s, t = turns[k], turns[k + 1]
        p, q = at(mean, s), at(mean, t)
        f.on("cream", [q, p, (p[0], 8.12), (q[0], 8.12)], 0.0, 0.0, THICK)
        for material, r0, r1, out, deep in (("pale", PANEL, OUTER, 0.07, 0.3), ("pink", INNER, PANEL, 0.0, 0.3), ("pale", HOLE, INNER, 0.05, 0.95)):  # noqa: E501  # fmt: skip
            f.on(material, [at(r0, s), at(r1, s), at(r1, t), at(r0, t)], 0.0, out, deep)
    f.band("cream", LEFT, MID - mean, SPRING, 8.12, 0.0, THICK)
    f.band("cream", MID + mean, RIGHT, SPRING, 8.12, 0.0, THICK)
    f.band("cream", LEFT, RIGHT, 8.1, TOP, 0.0, THICK)
    for side in (-1, 1):
        f.on("pale", _disc(MID + side * (mean + 0.17), SPRING + 0.13, 0.13, 8), 0.0, 0.08)
    for k in range(14):
        t = math.radians(90 + 13.6 * (k - 6.5))
        _stud(f, "pale", _line(at(INNER + 0.1, t), at(2.2, t), 0.035), 0.03)
        _stud(f, "pale", _disc(*at(INNER + 0.05, t), 0.075, 5, t), 0.06)
        _stud(f, "pale", _disc(*at(2.38, t), 0.17, 5, t), 0.035)
        for d in (-0.032, 0.032):
            _stud(f, "flower", _disc(*at(2.38, t + d), 0.055, 5), 0.055)


def _vine(f: Front, a: float, b: float) -> None:
    """The vine in the upper corner of the front, from ``a`` (the corner) to ``b``."""
    lo, hi = min(a, b), max(a, b)
    f.band("pink", lo, hi, 7.9, 8.5, 0.012, 0.1)
    for j in range(3):
        z = 8.03 + 0.04 * j
        _stud(f, "cream", rect((hi - lo) / 2, z, z + 0.02, (lo + hi) / 2), 0.03)
    for share, z, r in ((0.13, 8.33, 0.15), (0.42, 8.36, 0.16), (0.7, 8.3, 0.13), (0.9, 8.33, 0.13),
                        (0.15, 7.97, 0.08)):  # fmt: skip
        _stud(f, "pale", _disc(a + share * (b - a), z, r, 5, 7 * share), 0.045)
    for u, z in ((0.0, 8.16), (-0.05, 8.09), (0.05, 8.09), (0.0, 8.02)):
        _stud(f, "pale", _disc(a + 0.74 * (b - a) + u, z, 0.045, 5), 0.06)


def _doorway(f: Front) -> None:
    """The doors at the back of the porch, with the reeds and flowers beside them."""
    a, b = MID + JAMBS[0], MID + JAMBS[1]
    deep = 0.8
    f.band("rose", a - 0.4, b + 0.4, FOOT, SPRING + HOLE + 0.1, -deep, deep + 0.15)
    f.band("wood", -0.94, 0.65, SILL, 6.5, 0.06 - deep, deep)
    for at in (-0.545, 0.255):
        _stud(f, "carved", rect(0.008, SILL, 6.28, at + 0.4), 0.075 - deep)
        _stud(f, "carved", rect(0.21, 5.85, 6.12, at), 0.075 - deep)
        _stud(f, "carved", rect(0.2, 4.45, 4.63, at), 0.075 - deep)
        for j in range(5):
            _stud(f, "carved", rect(0.012, 4.68, 5.82, at + 0.08 * (j - 2)), 0.075 - deep)
    for side in (-1, 1):  # the handles
        f.band("bronze", -0.145 + side * 0.07 - 0.02, -0.145 + side * 0.07 + 0.02, 4.95, 5.45, 0.13 - deep, deep)  # noqa: E501  # fmt: skip
    _stud(f, "carved", rect(0.72, 6.32, 6.44, -0.145), 0.075 - deep)
    for lo, hi in ((a, -0.96), (0.67, b)):
        u, w = (lo + hi) / 2, (hi - lo) / 2
        for j in range(4):
            _stud(f, "pale", rect(0.015, SILL, 5.6, lo + (j + 0.5) * w / 2), 0.03 - deep)
        for z, r in ((4.85, 0.12), (5.55, 0.17), (5.95, 0.12)):
            _stud(f, "pale", _disc(u, z, min(r, w + 0.05), 5, z), 0.045 - deep)


def _lamp(f: Front, at: float) -> None:
    """A hanging lantern on its bracket."""
    f.band("bronze", at - 0.05, at + 0.05, 6.4, 7.5, 0.1, 0.05)
    f.band("lamp", at - 0.09, at + 0.09, 6.8, 7.3, 0.26, -0.08)
    f.band("bronze", at - 0.11, at + 0.11, 7.28, 7.38, 0.28, 0.05)
    f.band("bronze", at - 0.11, at + 0.11, 6.72, 6.82, 0.28, 0.05)


def _portal() -> Front:
    """The entrance front."""
    f = Front("portal")
    a, b = MID + JAMBS[0], MID + JAMBS[1]
    for lo, hi, outer in ((LEFT, a, LEFT), (b, RIGHT, RIGHT)):
        f.band("cream", lo, hi, FOOT, SPRING, 0.0, 0.95)
        out = 0.08
        f.band("cream", lo - out * (lo == LEFT), hi + out * (hi == RIGHT), 5.1, SPRING, out, 0.95)
        block = (a - 2.01, a) if outer == LEFT else (b, b + 2.11)
        f.band("cream", *block, 4.2, 5.1, 0.06, 0.3)
        f.band("rose", *block, FOOT, 4.2, 0.07, 0.3)
        f.band("rose", lo - 0.05 * (lo == LEFT), hi + 0.05 * (hi == RIGHT), FOOT, 3.98, 0.05, 0.3)
        u, w = (block[0] + block[1]) / 2, (block[1] - block[0]) / 2
        for j in range(7):
            z = 5.08 - 0.142 * j
            _stud(f, "groove", rect(w, z - 0.017, z + 0.017, u), 0.066)
    _arch(f)
    _joints(f, LEFT, RIGHT, 5.53, 9.3, [(MID, OUTER)])
    _vine(f, LEFT, -2.35)
    _vine(f, RIGHT, 2.19)
    _doorway(f)
    for at in (-3.13, 2.95):
        _lamp(f, at)
    return f


def _return(facing_left: bool) -> Front:
    """The short side of the entrance block; the vine and the ledge go round its corner."""
    f = Front("return")
    deep = WING - FRONT
    f.band("cream", 0.0, deep, FOOT, TOP, 0.0, THICK)
    f.band("cream", 0.0, deep, 5.1, SPRING, 0.08, 0.1)
    f.band("rose", 0.0, deep, FOOT, 3.98, 0.05, 0.1)
    if facing_left:
        _vine(f, deep, deep - 0.75)
    else:
        _vine(f, 0.0, 0.75)
    return f


def _steps(w: Front) -> None:
    """Six tiled steps, the brass rails beside them and the one in the middle."""
    for k, half in enumerate((1.12, 1.28, 1.57, 1.9, 2.26, 2.65)):
        top, y = SILL - 0.117 * k, FRONT - 0.05 - 0.38 * k
        a, b = MID - 0.05 - half, MID - 0.05 + half
        w.box("tile", a + 0.02, b - 0.02, y + 0.02, FRONT + 0.7, FOOT, top - 0.03)
        w.box("nosing", a, b, y, FRONT + 0.6, top - 0.04, top - 0.005)
        w.box("white", a + 0.07, b - 0.07, y + 0.07, FRONT + 0.85, top - 0.03, top)
    for x, end in ((-2.23, MID + JAMBS[0]), (1.93, MID + JAMBS[1])):
        w.m.rod("brass", (x, -1.6, 3.4), (x, -1.6, 4.5), 0.03, 0.03, 5)
        mid = ((x + end) / 2, -0.95, 4.55)
        w.m.rod("brass", (x, -1.6, 4.49), mid, 0.022, 0.022, 5)
        w.m.rod("brass", mid, (end, FRONT, 4.85), 0.022, 0.022, 5)
    for y, z in ((-0.35, 3.9), (-1.7, 3.5)):
        w.m.rod("brass", (-0.1, y, z), (-0.1, y, z + 0.95), 0.025, 0.025, 5)
    w.m.rod("brass", (-0.1, -0.35, 4.84), (-0.1, -1.7, 4.44), 0.022, 0.022, 5)


def _roofs(w: Front) -> None:
    """The flat roof behind the parapets, the two hipped roofs on it and what stands there."""
    for x0, x1, y0, y1 in ((BACK_SIDE, THIRD[0], 10.02, 18.25), (BACK_SIDE, 0.0, 7.0, 10.4),
                           (SIDE, SECOND[0], 6.7, 10.4), (SIDE, FIRST[0], WING, 7.1),
                           (LEFT, RIGHT, 1.0, 2.0)):  # fmt: skip
        w.box("roof", x0 + 0.2, x1 - 0.2, y0 + 0.2, y1 - 0.02 * (y1 > 18), FOOT, ROOF)
    w.box("roof", LEFT + 0.2, RIGHT - 0.2, FRONT + 0.2, 2.9, 7.95, 8.27)
    # the gentle slopes at both sides of the long roof
    w.m.prism("roof", [(BACK_SIDE + 0.3, 7.9), (-3.3, 7.9), (-3.3, 8.45), (BACK_SIDE + 0.3, 7.97)], "y", 7.2, 17.3)  # noqa: E501  # fmt: skip
    w.m.prism("roof", [(SIDE + 0.3, 7.9), (-3.3, 7.9), (-3.3, 8.45), (SIDE + 0.3, 8.0)], "y", 1.9, 7.2)  # noqa: E501  # fmt: skip
    for x1, y0, y1 in ((FIRST[0], 1.9, 6.9), (SECOND[0], 6.9, 10.2), (THIRD[0], 10.2, 18.2)):
        w.m.prism("roof", [(3.2, 7.9), (x1 - 0.3, 7.9), (x1 - 0.3, 8.18), (3.2, 8.38)], "y", y0, y1)
    long = {"a": (-3.7, 2.7, 8.15), "b": (3.7, 2.7, 8.15), "c": (3.7, 17.3, 8.15),
            "d": (-3.7, 17.3, 8.15), "p": (0.0, 5.95, 9.76), "q": (0.0, 13.7, 9.76)}  # fmt: skip
    w.mesh("roof", (long, "a b p,b c q,b q p,c d q,d a p,d p q"), 8.0)
    cross = {"a": (-1.75, 11.35, 8.15), "b": (8.35, 11.35, 8.15), "c": (8.35, 18.24, 8.15),
             "d": (-1.75, 18.24, 8.15), "p": (3.3, 16.2, 10.42), "q": (3.3, 18.2, 10.42)}  # fmt: skip  # noqa: E501
    w.mesh("roof", (cross, "a b p,b c q,b q p,c d q,d a p,d p q"), 8.0)
    w.m.prism("roof", [(2.85, 8.3), (5.3, 8.3), (5.3, 9.36), (2.85, 9.13)], "x", -1.3, 1.35)
    w.box("cream", BACK_SIDE, -1.9, 17.2, 17.52, ROOF - 0.1, TOP)
    fire = [(11.6, ROOF), (17.9, ROOF), (17.9, 10.35), (16.3, 10.25), (15.2, 9.23), (11.6, 9.23)]
    w.m.prism("cream", fire, "x", -5.17, -4.86)
    w.box("bronze", 3.33, 3.93, 14.7, 15.3, ROOF, 11.02)
    for x0, x1, y0, y1, z in ((-5.5, -4.15, 9.85, 11.7, 9.65), (-8.2, -7.12, 14.25, 15.7, 9.93),
                              (4.65, 5.05, 8.5, 9.5, 9.3),
                              (4.7, 5.5, 10.7, 11.2, 9.3)):  # fmt: skip
        w.box("cream", x0, x1, y0, y1, ROOF, z)
    for x in (-2.8, -0.15, 2.47):
        w.m.rod("white", (x, 0.22, 8.1), (x, 0.22, 15.15), 0.06, 0.04, 8)
        w.m.tapered("white", (x, 0.22), [(0.03, 15.1), (0.11, 15.16), (0.11, 15.26), (0.03, 15.32)], 6)  # noqa: E501  # fmt: skip


def build() -> Model:
    """The office block: x and y in metres from the middle of its front, z above the anchor."""
    w = Front("national_tobacco_napier")
    w.put(_portal(), 0, (0, FRONT))
    w.put(_return(True), -90, (LEFT, WING))
    w.put(_return(False), 90, (RIGHT, FRONT))

    half = 0.42
    wing = [-6.93, -5.73, -4.53]
    f = _wall(SIDE, LEFT, (True, False), tuple((u, half, 5.46, 7.4) for u in wing))
    _bay(f, wing, half, 5.46)
    w.put(f, 0, (0, WING))
    w.put(_wall(0, 7.0 - WING, (False, True)), -90, (SIDE, 7.0))
    w.put(_wall(BACK_SIDE, SIDE, (True, False)), 0, (0, 7.0))
    w.put(_wall(0, 18.25 - 7.0, (False, True)), -90, (BACK_SIDE, 18.25))

    w.put(_wall(RIGHT, FIRST[0], (False, True)), 0, (0, WING))
    high = [3.11, 4.2, 5.26]
    f = _wall(WING, FIRST[1], (True, False), tuple((u, 0.39, 6.5, 7.4) for u in high), True)
    _bay(f, high, 0.39, 6.5)
    a, b = high[0] - 0.55, high[-1] + 0.75  # the sill steps up under the high windows
    f.band("cream", a, b, 6.3, 6.45, 0.1, 0.1)
    for lo, hi in ((WING - 0.1, a), (b, FIRST[1])):
        f.band("cream", lo, hi, 5.25, 5.4, 0.1, 0.1)
    for u in (a, b):
        f.band("cream", u - 0.07, u + 0.07, 5.25, 6.45, 0.1, 0.1)
    w.put(f, 90, (FIRST[0], 0))

    w.put(_wall(FIRST[0], SECOND[0], (False, True)), 0, (0, FIRST[1]))
    f = _wall(FIRST[1], SECOND[1], (True, False), ((8.36, 0.5, 5.46, 7.4),))
    _bay(f, [8.36], 0.5, 5.46)
    w.put(f, 90, (SECOND[0], 0))
    w.put(_wall(SECOND[0], THIRD[0], (False, True)), 0, (0, SECOND[1]))
    last = [11.25, 13.7, 16.2]
    f = _wall(SECOND[1], THIRD[1], (True, False), tuple((u, half, 5.46, 7.4) for u in last))
    for u in last:
        _bay(f, [u], half, 5.46)
    w.put(f, 90, (THIRD[0], 0))

    _roofs(w)
    _steps(w)
    return w.m.placed(TURN_DEG, (0, 0), GROUND)
