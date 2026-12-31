# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Matthew-in-the-City, Auckland (J. L. Pearson and F. L. Pearson, 1902 to 1905).

The record beside this file, ``st_matthews_auckland.json``, gives the position, the sources
and the rights.

Built in the church's own axes and turned at the end: x runs along the nave towards the west
front (west-north-west), y across it (south-south-west), so the tower is on the -y side.
Heights are metres above the anchor. The ground falls about 3 m from the west front to the
east end, so doors and windows near the ground stand at different heights.

**Measured** in the open 2024 Auckland LiDAR: the roofs, the outline of the walls below
them, the tower with its deck and four pinnacles, the four corner turrets, the round chapel
and the west porch.

**Read from photographs,** because LiDAR from above sees little of them: the windows, doors,
louvres, buttresses, the arcade on the west front and all colours. Expect errors of about
0.5 m there.

**Simplified or left out:** window tracery, mouldings, the pierced parapet, the steps to the
tower door, drainpipes, lamps and signs. The south and east sides are the least certain,
because no open photograph shows them from outside.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import Church
from three_dgeo_tiles.buildings.models.mesh import Model

#: The tower's axis, which is the anchor, in the church's own axes.
TOWER = (-7.78, -12.72)
#: Anticlockwise from east to the nave's direction.
TURN_DEG = 159.25
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0

NAVE_Y = -1.07
#: The nave's four bays run from the crossing to the west transept.
BAYS = [-3.6 + 4.53 * (i + 0.5) for i in range(4)]

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#cbc3b3", 0.92),
    "trim": ("#ddd6c7", 0.88),
    "slate": ("#494a4f", 0.8),
    "lead": ("#7b7f82", 0.6),
    "glass": ("#363d46", 0.3),
    "louvre": ("#45413c", 0.9),
    "door": ("#99592c", 0.7),
}


def _triplet(
    k: Church, axis: str, at: float, face: float, out: int, sill: float, spring: float,
    half: float = 0.45, gap: float = 1.25, rise: float = 0.9,
) -> None:  # fmt: skip
    """Three pointed windows side by side, the middle one taller."""
    for u, up in ((-gap, 0.0), (0.0, rise), (gap, 0.0)):
        k.opening(axis, at + u, face, out, half, sill, spring + up)


def _nave(k: Church) -> None:
    m = k.m
    k.body("x", NAVE_Y, 5.85, 17.72, 24.5, -3.6, 24.4, 0.35)
    k.roof("x", NAVE_Y, 5.85, 17.72, 24.5, -3.5, 24.0)
    k.coping("x", NAVE_Y, 5.85, 17.72, 24.5, -3.7, -3.3, 0.25)
    # the aisles, each under one slope
    for side, wall, low, high in ((-1, -13.3, 8.86, 12.65), (1, 11.0, 8.9, 12.73)):
        inner, eave = NAVE_Y + side * 5.4, wall + 0.2 * side
        m.prism("wall", [(inner, FOOT), (wall, FOOT), (wall, low - 0.3), (inner, high - 0.35)],
                "x", -4.0, 14.7)  # fmt: skip
        m.prism("slate", [(inner, high - 0.35), (eave, low - 0.35), (eave, low), (inner, high)],
                "x", -3.6, 14.6)  # fmt: skip
        m.prism("trim", [(-3.6, 8.2), (14.6, 8.2), (14.6, 8.55), (-3.6, 8.55)], "y",
                wall - 0.1 * side, wall + 0.25 * side)  # fmt: skip
        m.prism("trim", [(-3.6, 4.7), (14.6, 4.7), (14.6, 4.9), (-3.6, 4.9)], "y",
                wall - 0.1 * side, wall + 0.1 * side)  # fmt: skip
        for i, x in enumerate(BAYS):
            k.opening("y", x, NAVE_Y + side * 5.5, side, 0.5, 12.9, 15.8)
            k.opening("y", x, wall, side, 0.6, 5.1, 6.9, mullion=True)
            if i:
                k.pier("y", x - 2.265, wall, side, 0.6, [(0.7, 4.7, 5.2), (0.45, 7.2, 8.1)])


def _chancel(k: Church) -> None:
    m = k.m
    k.body("x", NAVE_Y, 5.95, 17.0, 23.48, -21.1, -3.4, 0.45)
    k.roof("x", NAVE_Y, 5.95, 17.0, 23.48, -20.9, -3.4)
    k.coping("x", NAVE_Y, 5.95, 17.0, 23.48, -21.05, -20.6)
    for x in (-18.0, -14.2):
        k.opening("y", x, NAVE_Y - 5.5, -1, 0.5, 11.6, 15.3)
    k.opening("y", -18.0, NAVE_Y + 5.5, 1, 0.5, 11.6, 15.3)
    _triplet(k, "x", NAVE_Y, -20.95, -1, 9.0, 16.0, 0.6, 1.9, 1.2)
    # the turrets at the east corners, and their buttresses
    for y, side in ((-5.6, -1), (3.45, 1)):
        _turret(k, (-20.2, y), 21.4, 26.0)
        k.pier("x", y, -20.95, -1, 1.5, [(0.55, 12.0, 13.5)])
        k.pier("y", -20.2, y + 0.9 * side, side, 1.3, [(0.7, 10.0, 11.5), (0.35, 17.0, 18.5)])
    # the chapel on the south side, in the corner of the chancel and the transept
    k.body("y", -13.2, 2.85, 13.2, 17.0, 3.0, 12.0, 0.25)
    k.roof("y", -13.2, 2.85, 13.2, 17.0, 3.0, 11.8, 0.3)
    k.coping("y", -13.2, 2.85, 13.2, 17.0, 11.5, 11.95, 0.2)
    k.opening("y", -13.2, 11.85, 1, 0.6, 8.0, 11.5, mullion=True)
    # the low link between the chancel and the round chapel
    m.prism("wall", [(-18.6, FOOT), (-11.6, FOOT), (-11.6, 9.9), (-18.6, 9.9)], "y", -10.0, -6.0)
    m.prism("lead", [(-18.7, 9.85), (-11.6, 9.85), (-11.6, 10.05), (-18.7, 10.05)], "y",
            -10.0, -6.2)  # fmt: skip


def _round_chapel(k: Church) -> None:
    m, y, x = k.m, -12.88, -16.9
    k.body("x", y, 3.9, 9.22, 13.55, x, -11.0, 0.3, 0.25)
    k.roof("x", y, 3.9, 9.22, 13.55, x, -11.6, 0.25)
    m.tapered("wall", (x, y), [(3.6, FOOT), (3.6, 9.2)], 24)
    m.tapered("slate", (x, y), [(3.9, 8.97), (3.9, 9.22), (0.05, 13.55)], 24)
    m.tapered("trim", (x, y), [(3.68, 5.6), (3.68, 5.8)], 24)
    m.tapered("lead", (x, y), [(0.05, 13.4), (0.05, 14.6)])
    for deg in (-45.0, 0.0, 45.0):
        part, a = Model("window"), math.radians(deg)
        Church(part, FOOT).opening("x", 0.0, -3.6, -1, 0.32, 6.0, 7.9, frame=0.1)
        back = (-x * math.cos(a) - y * math.sin(a), x * math.sin(a) - y * math.cos(a))
        m.solids.extend(part.placed(deg, back).solids)
    # the small cross gable towards the street
    k.body("y", -13.9, 1.9, 9.9, 12.1, -16.75, -12.9, 0.2, 0.25)
    k.roof("y", -13.9, 1.9, 9.9, 12.1, -16.6, -12.9, 0.25)
    k.coping("y", -13.9, 1.9, 9.9, 12.1, -16.75, -16.4, 0.2)
    _triplet(k, "y", -13.9, -16.6, -1, 6.6, 8.6, 0.28, 0.75, 0.5)


def _transepts(k: Church) -> None:
    k.body("y", -7.77, 4.35, 15.9, 21.15, -8.6, 14.2, 0.35)
    k.roof("y", -7.77, 4.35, 15.9, 21.15, -8.6, 14.0)
    k.coping("y", -7.77, 4.35, 15.9, 21.15, 13.75, 14.2)
    for u in (-1.7, -0.85, 0.0, 0.85, 1.7):
        k.opening("y", -7.77 + u, 14.05, 1, 0.32, 9.5, 14.0, frame=0.1)
    k.round_window("y", -7.77, 16.2, 14.05, 1, 0.75)
    k.body("y", 18.0, 3.6, 14.25, 19.62, -11.4, 9.5, 0.2)
    k.roof("y", 18.0, 3.6, 14.25, 19.62, -11.2, 9.3)
    for y, side in ((-11.4, -1), (9.5, 1)):
        k.coping("y", 18.0, 3.6, 14.25, 19.62, y - 0.35 * side, y + 0.05 * side, 0.2)
        _triplet(k, "y", 18.0, y - 0.15 * side, side, 9.6, 13.0, 0.42, 1.15, 1.2)


def _turret(k: Church, at: tuple[float, float], neck: float, top: float) -> None:
    k.m.tapered("wall", at, [(1.0, FOOT), (1.0, neck)], 8)
    k.m.tapered("trim", at, [(1.0, neck - 0.3), (1.12, neck - 0.1), (1.12, neck + 0.05)], 8)
    k.m.tapered("wall", at, [(1.05, neck), (0.04, top)], 8)


def _west_front(k: Church) -> None:
    m, face = k.m, 24.25
    # a flat wall between the turrets, with an arcade, and the gable above it
    m.prism("wall", [(-5.6, FOOT), (3.4, FOOT), (3.4, 21.2), (-5.6, 21.2)], "x", 23.7, face)
    k.coping("x", NAVE_Y, 3.3, 20.7, 24.5, 23.8, 24.4, 0.35)
    m.prism("trim", [(-5.0, 21.1), (2.9, 21.1), (2.9, 21.35), (-5.0, 21.35)], "x", 23.7, 24.45)
    m.prism("trim", [(-5.0, 19.3), (2.9, 19.3), (2.9, 19.6), (-5.0, 19.6)], "x", 23.8, 24.45)
    for i in range(8):
        k.opening("x", NAVE_Y + 0.9 * (i - 3.5), face, 1, 0.3, 19.7, 20.4, "wall", 0.1)
    for u in (-2.85, -0.95, 0.95, 2.85):
        k.opening("x", NAVE_Y + u, face, 1, 0.45, 11.8, 17.7, frame=0.25)
    m.tapered("trim", (24.1, NAVE_Y), [(0.09, 24.6), (0.09, 26.0)])
    m.prism("trim", [(NAVE_Y - 0.35, 25.4), (NAVE_Y + 0.35, 25.4), (NAVE_Y + 0.35, 25.6),
                     (NAVE_Y - 0.35, 25.6)], "x", 24.0, 24.2)  # fmt: skip
    for y, side in ((-5.95, -1), (3.6, 1)):
        _turret(k, (23.7, y), 21.2, 25.1)
        k.pier("x", y, 24.4, 1, 1.4, [(1.7, 7.4, 9.0), (0.65, 19.0, 20.6)])
        k.pier("y", 23.6, y + 0.8 * side, side, 1.4, [(1.2, 8.0, 9.5), (0.5, 17.6, 19.4)])
    # the porch: one steep slope between the buttresses, with two doors
    y0, y1 = NAVE_Y - 5.3, NAVE_Y + 5.3
    m.prism("wall", [(24.0, FOOT), (25.45, FOOT), (25.45, 8.1), (24.0, 11.0)], "y", y0, y1)
    m.prism("slate", [(24.0, 10.9), (25.65, 7.9), (25.65, 8.2), (24.0, 11.25)], "y", y0, y1)
    m.prism("trim", [(y0, 7.55), (y1, 7.55), (y1, 7.85), (y0, 7.85)], "x", 25.3, 25.7)
    for u in (-3.5, 3.5):
        k.opening("x", NAVE_Y + u, 25.45, 1, 0.9, 2.7, 5.2, "door", 0.4)
    _triplet(k, "x", NAVE_Y, 25.45, 1, 5.2, 6.4, 0.25, 0.7, 0.3)
    for u in (-5.2, -1.85, 1.85, 5.2):
        k.pier("x", NAVE_Y + u, 25.45, 1, 0.65, [(0.85, 5.0, 5.6), (0.6, 7.8, 8.9)])
    # the small door behind the north buttress
    k.opening("y", 22.3, NAVE_Y - 5.5, -1, 0.6, 2.4, 4.4, "door", 0.2)


def _tower(k: Church) -> None:
    m, (x0, y0) = k.m, TOWER
    m.tapered("wall", TOWER, [(4.3, FOOT), (4.3, 11.8), (3.95, 12.1), (3.95, 36.5)])
    corner = [(1.2, FOOT), (1.2, 11.7), (0.88, 12.1), (0.88, 32.3), (0.8, 32.6), (0.8, 36.4)]
    for sx in (-1, 1):
        for sy in (-1, 1):
            m.tapered("wall", (x0 + sx * 3.42, y0 + sy * 3.42), corner)
            at = (x0 + sx * 3.24, y0 + sy * 3.24)
            m.tapered("wall", at, [(0.95, 36.0), (0.95, 39.3)], 8)
            m.tapered("trim", at, [(0.95, 39.0), (1.05, 39.25), (1.05, 39.45)], 8)
            m.tapered("wall", at, [(0.97, 39.4), (0.04, 42.95)], 8)
    m.tapered("trim", TOWER, [(4.32, 36.0), (4.32, 36.3)])
    for z, half in ((6.4, 4.4), (20.8, 4.08), (24.7, 4.08)):
        m.tapered("trim", TOWER, [(half, z), (half, z + 0.25)])
    for axis, along, across in (("x", y0, x0), ("y", x0, y0)):
        for out in (1, -1):
            face = across + out * 3.95
            m.prism("trim", [(along - 2.6, 36.3), (along + 2.6, 36.3), (along + 2.6, 37.65),
                             (along - 2.6, 37.65)], axis, face - 0.2 * out,
                    face + 0.2 * out)  # fmt: skip
            for u in (-1.66, 0.0, 1.66):
                k.opening(axis, along + u, face, out, 0.58, 25.7, 32.9, "louvre", 0.2, True)
                k.opening(axis, along + u, face, out, 0.48, 21.6, 23.1, "louvre", 0.2, True)
    # towards the street, a tall window and four small ones below it
    k.opening("y", x0, y0 - 4.3, -1, 0.75, 6.9, 11.0, frame=0.25, mullion=True)
    for u in (-1.8, -0.6, 0.6, 1.8):
        k.opening("y", x0 + u, y0 - 4.3, -1, 0.3, 0.9, 1.9, frame=0.1)
    for out in (1, -1):
        for u in (-0.55, 0.55):
            k.opening("x", y0 + u, x0 + out * 3.95, out, 0.25, 14.2, 15.7, frame=0.1)
    k.opening("x", y0 - 3.0, x0 + 4.62, 1, 0.65, 2.4, 4.4, "door", 0.25)


def build() -> Model:
    """The church on the map grid, with the tower's axis and the anchor height at 0."""
    m = Model("st_matthews_auckland")
    k = Church(m, FOOT)
    _nave(k)
    _chancel(k)
    _round_chapel(k)
    _transepts(k)
    _west_front(k)
    _tower(k)
    return m.placed(TURN_DEG, TOWER)
