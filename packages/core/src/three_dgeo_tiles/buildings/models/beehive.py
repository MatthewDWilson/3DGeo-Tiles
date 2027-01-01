"""The Beehive (Executive Wing), Wellington: a model made in code (ADR 0156).

The record beside this file (``beehive.json``) gives the sources, the rights and the anchor.
Heights here are NZVD2016. The z axis is the axis of the drum. The model's own x axis runs
from the drum's middle to the forecourt, square to the podium's sides.

**Measured from LiDAR:** the axis, every floor edge and sunshade, the balcony, the terrace,
the crown with its six groups of fins, the roof, the podium, the block behind it and the
bridge to Parliament House. The columns' number and direction, too.

**Read from photographs:** the depth of the bands, columns and beams, the block's windows and
all colours. The number of fins on each storey comes from few LiDAR points, and agrees with
the spacing in photographs.

**Simplified or left out:** railings, window frames, the seams of the copper, the entrance and
its glass link, stairs, retaining walls, aerials and the flag. The sides towards Parliament
House are the least certain.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model

#: Anticlockwise from east to the model's x axis.
TURN_DEG = -3.1
#: The drum's axis is the anchor, so nothing is moved.
TOWER = (0.0, 0.0)
#: The anchor's height, and how far down the walls go.
DATUM, FOOT = 10.6, 6.5
SIDES = 46

#: The office storeys from the top down: the floor edge above (height, radius), the sunshade
#: (height, radius), the floor edge below, the radius of the windows, and the number of fins.
STOREYS = (
    ((45.56, 18.5), (44.24, 19.05), (41.82, 19.8), 17.95, 140, -0.77),
    ((41.82, 19.8), (40.57, 20.25), (38.16, 21.05), 19.15, 150, -0.68),
    ((38.16, 21.05), (36.91, 21.5), (34.50, 22.25), 20.35, 160, -1.12),
    ((34.50, 22.25), (33.26, 22.7), (30.85, 23.45), 21.6, 170, 0.89),
    ((30.85, 23.45), (29.63, 23.9), (26.99, 24.6), 22.8, 180, 0.69),
)
BAND = 0.95
COLUMNS = 30
#: The fins between the windows of the block behind the drum.
BLOCK_FINS = 66
#: The faces of a fin: its sharp edge first, then its outer edge, anticlockwise from above.
WEDGE = [(0, 2, 1), (3, 4, 5), (0, 1, 4), (0, 4, 3), (1, 2, 5), (1, 5, 4), (2, 0, 3), (2, 3, 5)]
#: The middle of each group of fins on the crown, and the fins on each side of it.
CROWN_GROUPS, CROWN_FINS, CROWN_STEP = 6, 5, 3.0

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "concrete": ("#bdb4a5", 0.9),
    "marble": ("#cfccc4", 0.6),
    "stone": ("#a7a9a8", 0.8),
    "copper": ("#69504a", 0.55),
    "shade": ("#2e2b2a", 0.9),
    "glass": ("#2f3740", 0.25),
    "steel": ("#dadcdc", 0.4),
}


def _fin(
    m: Model, material: str, deg: float, inner: tuple[float, float], outer: tuple[float, float],
    z0: float, z1: float, width: float,
) -> None:  # fmt: skip
    """An upright fin: ``width`` wide at its outer edge and sharp at the wall, where nobody
    sees it. ``inner`` and ``outer`` are the radii at the foot ``z0`` and the top ``z1``."""
    a = math.radians(deg)
    c, s, h = math.cos(a), math.sin(a), width / 2
    verts = [
        (r * c - t * s, r * s + t * c, z)
        for k, z in ((0, z0), (1, z1))
        for r, t in ((inner[k], 0.0), (outer[k], -h), (outer[k], h))
    ]
    m.add(material, verts, WEDGE)


def _disc(m: Model, material: str, radius: float, z0: float, z1: float) -> None:
    m.turned(material, [(radius, z0), (radius, z1)], SIDES)


def _drum(m: Model) -> None:
    """The office storeys, the terrace and the columns below them."""
    walls = [(22.5, 16.4), (22.5, 26.5)]
    for _, _, (low, _), wall, _, _ in reversed(STOREYS):
        walls += [(wall, max(low - 0.2, walls[-1][1])), (wall, low + 3.4)]
    m.turned("glass", [*walls, (16.4, 45.4), (16.4, 48.95)], SIDES)
    for (top, edge), (shade_z, shade_r), (low, low_r), wall, count, phase in STOREYS:
        _disc(m, "concrete", edge, top - BAND, top)
        _disc(m, "concrete", shade_r - 0.08, shade_z - 0.12, shade_z)
        head = top - BAND + 0.05
        inner = (wall - 0.05, wall - 0.05)
        outer = (low_r - 0.05, shade_r - (low_r - shade_r) * (head - shade_z) / (shade_z - low))
        for k in range(count):
            _fin(m, "concrete", phase + 360 * k / count, inner, outer, low - 0.05, head, 0.17)
    _disc(m, "concrete", 26.1, 26.35, 26.99)
    m.turned("shade", [(24.0, 14.4), (27.4, 16.05)], SIDES)
    _disc(m, "concrete", 27.6, 16.0, 16.54)
    for k in range(COLUMNS):
        a = 360 * k / COLUMNS
        m.panel("concrete", _rect(24.9, 26.05, 16.5, 26.4), a, 0.5)
        _fin(m, "concrete", a, (16.3, 16.3), (17.3, 16.65), 45.5, 48.9, 0.5)
        m.panel("marble", _rect(22.4, 23.1, 16.5, 25.4), a, 0.6)
        m.panel("concrete", _rect(23.0, 25.0, 21.6, 22.8), a, 0.25)
        for side in (-4.0, 4.0):
            m.panel("concrete", [(22.4, 24.9), (25.95, 25.75), (25.95, 26.4), (22.4, 26.4)],
                    a + side, 0.3)  # fmt: skip


def _crown(m: Model) -> None:
    """The copper roof with its fins, and what stands on it."""
    m.turned("concrete", [(16.6, 48.85), (17.95, 48.93), (17.95, 49.0)], SIDES)
    m.turned("copper", [(18.15, 48.95), (18.15, 49.16), (17.45, 49.3), (15.65, 55.42),
                        (14.3, 55.93), (9.25, 56.36), (9.25, 59.86), (8.05, 59.86),
                        (8.05, 58.88)], SIDES)  # fmt: skip
    for g in range(CROWN_GROUPS):
        mid = 360 * g / CROWN_GROUPS
        half = CROWN_FINS * CROWN_STEP + 0.3
        m.arc("shade", 14.5, 16.8, 49.9, 54.15, mid, half - 0.2, 4)
        m.arc("copper", 14.8, 17.3, 54.1, 54.32, mid, half, 4)
        for k in range(-CROWN_FINS, CROWN_FINS + 1):
            _fin(m, "copper", mid + CROWN_STEP * k, (17.1, 15.6), (17.95, 17.95), 49.4, 54.8, 0.14)
    m.tapered("copper", (0.0, 0.0), [(2.1, 58.8), (2.1, 61.17)], 8)
    m.tapered("steel", (0.0, 0.0), [(0.45, 61.1), (0.35, 65.0), (0.12, 65.2), (0.06, 77.1)], 8)


def _rect(r0: float, r1: float, z0: float, z1: float) -> list[tuple[float, float]]:
    return [(r0, z0), (r1, z0), (r1, z1), (r0, z1)]


def _box(
    m: Model, material: str, x: tuple[float, float], y: tuple[float, float], z0: float, z1: float
) -> None:
    m.prism(material, _rect(y[0], y[1], z0, z1), "x", x[0], x[1])


def _podium(m: Model) -> None:
    """The podium, the long block behind the drum, and the bridge."""
    _box(m, "stone", (-43.5, 27.8), (-27.8, 28.1), FOOT, 14.62)
    x, y = (-55.9, -42.6), (-27.8, 28.8)
    inner = ((x[0] + 0.7, x[1] - 0.3), (y[0] + 0.7, y[1] - 0.7))
    _box(m, "stone", (x[0] + 0.3, x[1]), (y[0] + 0.3, y[1] - 0.3), FOOT, 14.5)
    _box(m, "shade", *inner, 14.4, 15.3)
    _box(m, "concrete", x, y, 15.25, 17.0)
    _box(m, "glass", *inner, 16.9, 18.6)
    _box(m, "concrete", x, y, 18.55, 19.6)
    for k in range(BLOCK_FINS):
        t = y[0] + 0.5 + (y[1] - y[0] - 1.0) * k / (BLOCK_FINS - 1)
        foot = [(x[0] + 0.8, t), (x[0] + 0.05, t + 0.09), (x[0] + 0.05, t - 0.09)]
        verts = [(u, v, z) for z in (16.95, 18.6) for u, v in foot]
        m.add("concrete", verts, WEDGE)
    _box(m, "concrete", (-2.35, 2.35), (24.0, 32.6), 19.4, 22.57)


def build() -> Model:
    m = Model("beehive")
    _drum(m)
    _crown(m)
    _podium(m)
    return m.placed(TURN_DEG, TOWER, DATUM)
