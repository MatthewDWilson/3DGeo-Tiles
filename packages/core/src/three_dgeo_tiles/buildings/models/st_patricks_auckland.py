# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Patrick's Cathedral, Auckland (Edward Mahoney, 1885; Thomas Mahoney, 1908).

The record beside this file, ``st_patricks_auckland.json``, gives the position, the
sources and the rights.

Built in the cathedral's own axes and turned at the end: x runs along the nave from the
sanctuary towards the tower (west-north-west), y across it (south-south-west). Heights are
metres above the anchor.

**Measured** in the open 2024 Auckland LiDAR: the roofs, the outline of the walls below
them, the tower and its spire, the spire over the crossing, the porch and the annex.

**Read from photographs,** because LiDAR from above sees little of them: the windows,
doors, louvres and buttresses, the small gabled bays at the foot of the nave, the green
bands in the slates and all colours. Expect errors of about 0.5 m there.

**Simplified or left out:** window tracery, mouldings, the dentils under the eaves, the
glass entrance on the south side, lamps, fences, signs and statues.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model

#: The tower's axis, which is the anchor, in the cathedral's own axes.
TOWER = (21.95, 2.41)
#: Anticlockwise from east to the nave's direction.
TURN_DEG = 158.0
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0

# nave and transepts share one section; the transepts' ridge is at x = CROSS_X
NAVE_Y, CROSS_X = 2.2, -11.0
HALF, EAVE, RIDGE = 7.1, 8.3, 17.12
WALL = HALF - 0.45
SLOPE = (RIDGE - EAVE) / HALF

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#dcc9bb", 0.9),
    "trim": ("#e8dbd0", 0.85),
    "slate": ("#4b5160", 0.75),
    "slate_green": ("#78958b", 0.75),
    "lead": ("#4c4b35", 0.6),
    "glass": ("#343b40", 0.3),
    "louvre": ("#5b534c", 0.9),
    "door": ("#7f322d", 0.7),
    "cross": ("#b09a50", 0.5),
}

Section = list[tuple[float, float]]


def _lancet(half: float, sill: float, spring: float) -> Section:
    """A pointed opening: two arcs that spring at ``spring`` and meet over the middle."""
    right = [(half, sill), (half, spring)]
    for deg in (20, 40):
        a = math.radians(deg)
        right.append((-half + 2 * half * math.cos(a), spring + 2 * half * math.sin(a)))
    top = (0.0, spring + 2 * half * math.sin(math.radians(60)))
    return [*right, top, *((-x, z) for x, z in reversed(right))]


def _disc(radius: float, height: float) -> Section:
    ring = [2 * math.pi * (k + 0.5) / 12 for k in range(12)]
    return [(radius * math.cos(a), height + radius * math.sin(a)) for a in ring]


class _Church:
    """Adds the parts of a church to a model. ``axis`` is the way a roof runs, or the way
    a wall faces; ``out`` is +1 or -1, the side of the wall that is outdoors."""

    def __init__(self, model: Model) -> None:
        self.m = model

    def body(
        self, axis: str, c: float, half: float, eave: float, ridge: float, lo: float, hi: float,
        inset: float = 0.45, thick: float = 0.35,
    ) -> None:  # fmt: skip
        """The walls and gables under a pitched roof."""
        w = half - inset
        z = ridge - (ridge - eave) / half * w - thick
        self.m.prism("wall", [(c - w, FOOT), (c + w, FOOT), (c + w, z), (c, ridge - thick),
                              (c - w, z)], axis, lo + 0.15, hi - 0.15)  # fmt: skip

    def roof(
        self, axis: str, c: float, half: float, eave: float, ridge: float, lo: float, hi: float,
        thick: float = 0.35,
    ) -> None:  # fmt: skip
        for s in (1, -1):
            self.m.prism("slate", [(c, ridge - thick), (c + s * half, eave - thick),
                                   (c + s * half, eave), (c, ridge)], axis, lo, hi)  # fmt: skip

    def bands(self, axis: str, c: float, lo: float, hi: float) -> None:
        """The two rows of green slates on each side of the main roofs."""
        for s in (1, -1):
            for d0, d1 in ((3.0, 3.7), (5.0, 5.7)):
                z0, z1 = RIDGE - SLOPE * d0, RIDGE - SLOPE * d1
                self.m.prism("slate_green", [(c + s * d0, z0 - 0.1), (c + s * d1, z1 - 0.1),
                                             (c + s * d1, z1 + 0.03), (c + s * d0, z0 + 0.03)],
                             axis, lo, hi)  # fmt: skip

    def coping(
        self, axis: str, c: float, half: float, eave: float, ridge: float, lo: float, hi: float,
        up: float = 0.35,
    ) -> None:  # fmt: skip
        """The raised edge along the top of a gable wall."""
        w, drop = half + 0.1, 0.1 * (ridge - eave) / half
        for s in (1, -1):
            self.m.prism("trim", [(c, ridge - 0.4), (c + s * w, eave - 0.4 - drop),
                                  (c + s * w, eave + up - drop), (c, ridge + up)],
                         axis, lo, hi)  # fmt: skip

    def plate(
        self, material: str, section: Section, axis: str, at: float, face: float, out: int,
        depth: float,
    ) -> None:  # fmt: skip
        """A flat shape on a wall, standing ``depth`` in front of it."""
        self.m.prism(material, [(at + u, z) for u, z in section], axis, face - 0.1 * out,
                     face + depth * out)  # fmt: skip

    def opening(
        self, axis: str, at: float, face: float, out: int, half: float, sill: float,
        spring: float, material: str = "glass", frame: float = 0.14, mullion: bool = False,
    ) -> None:  # fmt: skip
        """A pointed window or door in its frame."""
        self.plate("trim", _lancet(half + frame, sill - frame, spring), axis, at, face, out, 0.07)
        self.plate(material, _lancet(half, sill, spring), axis, at, face, out, 0.11)
        if mullion:
            top = spring + 1.2 * half
            bar = [(-0.05, sill), (0.05, sill), (0.05, top), (-0.05, top)]
            self.plate("trim", bar, axis, at, face, out, 0.15)

    def round_window(
        self, axis: str, at: float, z: float, face: float, out: int, radius: float,
        material: str = "glass",
    ) -> None:  # fmt: skip
        self.plate("trim", _disc(radius + 0.13, z), axis, at, face, out, 0.07)
        self.plate(material, _disc(radius, z), axis, at, face, out, 0.11)

    def buttress(self, axis: str, at: float, face: float, out: int, top: float) -> None:
        """A buttress in two steps, each with a sloping top."""
        deep = 0.85
        along = "y" if axis == "x" else "x"
        lower = [(0.0, FOOT), (deep, FOOT), (deep, top * 0.42), (deep * 0.55, top * 0.55),
                 (0.0, top * 0.62)]  # fmt: skip
        upper = [(0.0, FOOT), (deep * 0.55, FOOT), (deep * 0.55, top * 0.8), (0.0, top)]
        for part in (lower, upper):
            section = [(face + out * (d if d else -0.1), z) for d, z in part]
            self.m.prism("wall", section, along, at - 0.32, at + 0.32)

    def vent(self, x: float, side: int) -> None:
        """A small three-sided vent on the nave's roof."""
        d, z = 3.35, RIDGE - SLOPE * 3.35
        front, back = NAVE_Y + side * (d + 0.25), NAVE_Y + side * d
        v = [(x - 0.45, front, z - 0.31), (x + 0.45, front, z - 0.31), (x, front, z + 0.5),
             (x, NAVE_Y + side * (d - 0.45), z + 0.5), (x - 0.45, back, z - 0.35),
             (x + 0.45, back, z - 0.35)]  # fmt: skip
        t = [(0, 1, 2), (0, 2, 3), (0, 3, 4), (1, 5, 3), (1, 3, 2), (3, 5, 4), (0, 4, 5), (0, 5, 1)]
        self.m.add("trim", v, t if side < 0 else [(a, c, b) for a, b, c in t])


def _transepts(k: _Church) -> None:
    m, y0, y1 = k.m, -16.6, 17.5
    k.body("y", CROSS_X, HALF, EAVE, RIDGE, y0, y1)
    k.roof("y", CROSS_X, HALF, EAVE, RIDGE, y0 + 0.2, y1 - 0.2)
    k.bands("y", CROSS_X, -16.0, NAVE_Y)  # its end is hidden under the nave's roof
    k.bands("y", CROSS_X, NAVE_Y, 16.9)
    for face, out in ((-16.45, -1), (17.35, 1)):
        k.coping("y", CROSS_X, HALF, EAVE, RIDGE, face + 0.25 * out, face - 0.3 * out)
        k.opening("y", CROSS_X, face, out, 1.25, 7.6, 11.4, mullion=True)
        for x in (-3.7, 3.7):
            k.opening("y", CROSS_X + x, face, out, 0.5, 4.4, 7.0)
        k.opening("y", CROSS_X, face, out, 0.95, FOOT + 0.1, 2.2, "door", 0.3)
        for x in (-6.2, 6.2):
            k.buttress("y", CROSS_X + x, face, out, 8.2)
        post = [(-0.12, 17.3), (0.12, 17.3), (0.12, 18.7), (-0.12, 18.7)]
        k.plate("trim", post, "y", CROSS_X, face, out, 0.1)
    # the west wall of the south transept: a window and a niche
    k.opening("x", 11.3, CROSS_X + WALL, 1, 0.52, 2.6, 5.7, mullion=True)
    k.buttress("x", 13.3, CROSS_X + WALL, 1, 7.4)
    k.opening("x", 15.2, CROSS_X + WALL, 1, 0.3, 4.2, 5.4, "wall")
    # chapels behind the transepts
    for lo, hi in ((-16.6, -4.6), (9.0, 17.4)):
        m.prism("wall", [(-21.8, FOOT), (-17.5, FOOT), (-17.5, 8.2), (-21.8, 5.3)], "y",
                lo + 0.1, hi - 0.1)  # fmt: skip
        m.prism("slate", [(-22.0, 5.25), (-17.5, 8.25), (-17.5, 8.6), (-22.0, 5.6)], "y", lo, hi)


def _nave(k: _Church) -> None:
    m = k.m
    k.body("x", NAVE_Y, HALF, EAVE, RIDGE, -21.9, 19.6)
    k.roof("x", NAVE_Y, HALF, EAVE, RIDGE, -21.9, 19.4)
    k.bands("x", NAVE_Y, CROSS_X, 19.0)
    k.coping("x", NAVE_Y, HALF, EAVE, RIDGE, 18.9, 19.45)
    k.coping("x", NAVE_Y, HALF, EAVE, RIDGE, -22.1, -21.6)
    bay = (18.6 + 3.9) / 6
    for side in (1, -1):
        face, north = NAVE_Y + side * WALL, side < 0
        for i in range(6):
            x = -3.9 + bay * (i + 0.5)
            gabled = i in ((3, 4) if north else (4, 5))
            if north and i == 5:
                k.opening("y", x, face, side, 0.5, 5.4, 6.4, mullion=True)
            elif not (north and i == 0):  # the annex hides that bay
                sill = 3.5 if gabled else 2.6
                k.opening("y", x, face, side, 0.52, sill, 5.7, mullion=True)
            if gabled:
                gable = [(-1.05, FOOT), (1.05, FOOT), (1.05, 1.9), (0.0, 3.1), (-1.05, 1.9)]
                k.plate("wall", gable, "y", x, face, side, 0.6)
                k.round_window("y", x, 1.75, face + 0.6 * side, side, 0.34)
            if i and not (north and i == 1):
                k.buttress("y", x - bay / 2, face, side, 7.4)
            k.vent(x, side)
        m.prism("trim", [(-3.9, 7.3), (18.7, 7.3), (18.7, 7.65), (-3.9, 7.65)], "y",
                face - 0.05 * side, face + 0.16 * side)  # fmt: skip
    # the small gabled building between the nave and the tower, on the north side
    k.body("y", 16.7, 1.5, 2.7, 5.2, -7.0, -4.3, 0.15)
    k.roof("y", 16.7, 1.6, 2.7, 5.2, -7.1, -4.3, 0.2)
    k.opening("y", 16.7, -6.86, -1, 0.35, 0.4, 1.9)
    # the annex in the corner of the nave and the north transept, with its low link
    m.prism("wall", [(-16.4, FOOT), (-9, FOOT), (-9, 5.1), (-12.9, 8.7), (-16.4, 5.2)], "x",
            -4.4, 3.3)  # fmt: skip
    m.prism("wall", [(-9, FOOT), (-4.6, FOOT), (-4.6, 3.35), (-7, 3.35)], "x", -4.4, 3.3)
    m.prism("wall", [(-9, FOOT), (-7, 3.35), (-9, 5.1)], "x", -4.4, 3.3)
    line = [(-16.6, 5.0), (-12.9, 8.7), (-9.0, 5.1), (-7.0, 3.35), (-4.6, 3.35)]
    for (a, za), (b, zb) in itertools.pairwise(line):
        m.prism("slate", [(a, za), (b, zb), (b, zb + 0.35), (a, za + 0.35)], "x", -4.4, 3.45)
    k.opening("x", -12.9, 3.3, 1, 0.6, 1.6, 4.4, mullion=True)


def _tower(k: _Church) -> None:
    m, (x0, y0) = k.m, TOWER
    # wings on both sides of the tower, and the porch in front
    k.body("y", x0, 2.75, 8.6, 11.2, -4.0, 9.3, 0.2)
    k.roof("y", x0, 2.75, 8.6, 11.2, -3.8, 9.1, 0.25)
    for face, out in ((-3.85, -1), (9.15, 1)):
        k.opening("y", x0, face, out, 0.55, 4.6, 7.2, mullion=True)
        k.opening("y", x0, face, out, 0.75, FOOT + 0.1, 2.0, "door", 0.25)
        k.coping("y", x0, 2.75, 8.6, 11.2, face - 0.3 * out, face + 0.1 * out, 0.25)
    for y in (-2.1, 7.4):
        k.opening("x", y, x0 + 2.55, 1, 0.7, FOOT + 0.1, 1.9, "door", 0.25)
        k.round_window("x", y, 6.3, x0 + 2.55, 1, 0.45)
    k.body("x", 2.6, 2.7, 4.4, 7.5, 24.4, 28.7, 0.2)
    k.roof("x", 2.6, 2.7, 4.4, 7.5, 24.4, 28.5, 0.25)
    k.coping("x", 2.6, 2.7, 4.4, 7.5, 28.3, 28.65, 0.25)
    k.opening("x", 2.6, 28.55, 1, 1.0, FOOT + 0.1, 2.1, "glass", 0.35)
    # the shaft, its string courses and its openings
    m.tapered("wall", TOWER, [(2.95, FOOT), (2.95, 16.3), (2.7, 16.9), (2.7, 23.2)])
    m.tapered("trim", TOWER, [(2.7, 22.7), (3.0, 23.1), (3.2, 23.45), (3.2, 23.62)])
    for z in (12.6, 16.4):
        m.tapered("trim", TOWER, [(3.05, z), (3.05, z + 0.3)])
    for y, spring in ((-0.95, 10.0), (0.0, 10.6), (0.95, 10.0)):
        k.opening("x", y0 + y, x0 + 2.95, 1, 0.36, 7.9, spring, frame=0.1)
    # the spire: a square foot that turns into eight sides, with four small windows
    m.tapered("wall", TOWER, [(3.2, 23.6), (2.55, 25.2), (2.25, 27.0)])
    m.tapered("wall", TOWER, [(2.5, 25.0), (1.72, 30.2), (0.3, 42.3), (0.12, 42.9)], 8)
    m.tapered("trim", TOWER, [(1.85, 30.0), (1.85, 30.25)], 8)
    for axis, along, across in (("x", y0, x0), ("y", x0, y0)):
        for out in (1, -1):
            for u in (-1.15, 1.15):
                k.opening(axis, along + u, across + out * 2.7, out, 0.42, 17.9, 20.6, "louvre")
            for u in (-1.65, -0.55, 0.55, 1.65):
                k.opening(axis, along + u, across + out * 2.95, out, 0.32, 13.3, 14.9, "louvre",
                          0.1)  # fmt: skip
            m.prism("wall", [(along - 0.6, 24.8), (along + 0.6, 24.8), (along + 0.6, 27.2),
                             (along, 28.9), (along - 0.6, 27.2)], axis,
                    across + out * 1.2, across + out * 2.45)  # fmt: skip
            k.opening(axis, along, across + out * 2.45, out, 0.28, 25.4, 26.8, "louvre", 0.08)
    m.tapered("cross", TOWER, [(0.06, 42.8), (0.06, 44.3)])
    m.prism("cross", [(y0 - 0.4, 43.7), (y0 + 0.4, 43.7), (y0 + 0.4, 43.82), (y0 - 0.4, 43.82)],
            "x", x0 - 0.05, x0 + 0.05)  # fmt: skip


def _crossing(k: _Church) -> None:
    """The small spire where the roofs meet."""
    m, c = k.m, (CROSS_X, NAVE_Y)
    m.tapered("lead", c, [(1.5, 15.4), (1.05, 17.6)])
    m.tapered("trim", c, [(1.0, 17.5), (1.0, 19.6), (0.75, 20.3)])
    m.tapered("lead", c, [(0.75, 20.0), (0.04, 23.6)], 8)
    for axis, along, across in (("x", NAVE_Y, CROSS_X), ("y", CROSS_X, NAVE_Y)):
        for out in (1, -1):
            k.round_window(axis, along, 18.6, across + out * 1.0, out, 0.5, "louvre")
    for x in (-0.95, 0.95):
        for y in (-0.95, 0.95):
            m.tapered("trim", (c[0] + x, c[1] + y), [(0.13, 19.3), (0.13, 20.3), (0.02, 21.0)])


def build() -> Model:
    """The cathedral on the map grid, with the spire's axis and the anchor height at 0."""
    m = Model("st_patricks_auckland")
    k = _Church(m)
    _nave(k)
    _transepts(k)
    _tower(k)
    _crossing(k)
    return m.placed(TURN_DEG, TOWER)
