"""Church of the Good Shepherd, Lake Tekapo: a model made in code (ADR 0156).

The record beside this file (``good_shepherd_tekapo.json``) gives the sources, the rights and
the anchor. Heights here are NZVD2016. The church's own axes: x runs along the ridge from the
door (south) to the window over the lake (north), y towards the west.

**Measured from LiDAR:** the direction, both roof slopes, the raised gable ends, and the place
and height of the bell gable.

**Read from photographs:** the buttresses, windows, door, cross and all colours. The spacing of
the buttresses comes from one photograph's perspective, scaled to the measured length.

**Simplified or left out:** the stones are one colour; no plaque, glazing bars, paving or
boulders. The inside, where the church asks visitors not to take photographs, isn't modelled.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Walls, arched, rect

#: The middle of the ridge, which is the anchor, in the church's own axes.
TOWER = (0.0, 0.0)
#: Anticlockwise from east to the church's x axis.
TURN_DEG = 74.75
#: The anchor's height, and how far down the walls go.
DATUM, FOOT = 714.9, 713.9
#: Half the length and half the width of the walls.
LONG, WIDE = 5.02, 2.97
RIDGE, SLOPE, EAVES = 720.93, 1.042, 3.32
BUTTRESSES = (3.66, 1.42, -0.82, -3.05)
WINDOWS = (2.3, 0.13, -2.06)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#8c7d69", 0.95),
    "slate": ("#4d5157", 0.7),
    "slab": ("#8b8f91", 0.8),
    "white": ("#d8d6cd", 0.7),
    "glass": ("#36434b", 0.25),
    "timber": ("#3f2d20", 0.8),
    "bronze": ("#3a3a30", 0.5),
}


def _roof(y: float, above: float = 0.0) -> float:
    return RIDGE - SLOPE * abs(y) + above


def _body(s: Walls) -> None:
    m = s.m
    pentagon = [(-WIDE, FOOT), (WIDE, FOOT), (WIDE, _roof(WIDE, -0.1)), (0.0, _roof(0, -0.1)),
                (-WIDE, _roof(WIDE, -0.1))]  # fmt: skip
    m.prism("stone", pentagon, "x", -LONG + 0.2, LONG - 0.2)
    for side in (-1, 1):
        slope = [(0.0, _roof(0)), (side * EAVES, _roof(EAVES)),
                 (side * EAVES, _roof(EAVES, -0.12)), (0.0, _roof(0, -0.16))]  # fmt: skip
        m.prism("slate", slope, "x", -LONG + 0.45, LONG - 0.4)
        s.box("timber", -LONG + 0.5, LONG - 0.5, side * 3.12 - 0.1, side * 3.12 + 0.1, 717.4, 717.5)
        for x in BUTTRESSES:
            wall, face = side * (WIDE - 0.1), side * 3.5
            m.prism("stone", [(wall, FOOT), (face, FOOT), (face, 716.2), (wall, 716.5)], "x",
                    x - 0.3, x + 0.3)  # fmt: skip
            cap = [(wall, 716.5), (side * 3.56, 716.17), (side * 3.56, 716.26), (wall, 716.6)]
            m.prism("slab", cap, "x", x - 0.34, x + 0.34)
        for x in WINDOWS:
            for at in (x - 0.34, x + 0.34):
                s.plate("white", arched(0.23, 716.32, 716.95), "y", at, side * WIDE, side, 0.03)
                s.plate("glass", arched(0.18, 716.38, 716.95), "y", at, side * WIDE, side, 0.06)


def _gable(s: Walls, x0: float, x1: float, sides: tuple[tuple[float, float], ...]) -> None:
    """A gable wall that stands above the roof, with stone slabs along the slopes given."""
    outline = [(-WIDE, FOOT), (WIDE, FOOT), (WIDE, _roof(WIDE, 0.12)), (0.0, _roof(0, 0.12)),
               (-WIDE, _roof(WIDE, 0.12))]  # fmt: skip
    s.m.prism("stone", outline, "x", x0, x1)
    for a, b in sides:
        slab = [(a, _roof(a, 0.04)), (b, _roof(b, 0.04)), (b, _roof(b, 0.27)), (a, _roof(a, 0.27))]
        s.m.prism("slab", slab, "x", x0 - 0.06, x1 + 0.06)


def _bell_gable(s: Walls) -> None:
    """The small gable beside the door end's west slope, with an open arch for the bell."""
    m = s.m
    x0, x1, y0, y1, mid = -LONG - 0.02, -4.12, 1.35, 2.75, 2.05
    half, sill, spring, top = 0.29, 719.2, 719.7, 720.2
    s.box("stone", x0, x1, y0, y1, 717.0, sill)
    for a, b in ((y0, mid - half), (mid + half, y1)):
        s.box("stone", x0, x1, a, b, sill, top)
    ring = [math.pi * k / 6 for k in range(7)]
    pts = [(mid + half * math.cos(a), spring + half * math.sin(a)) for a in ring]
    for (ya, za), (yb, zb) in itertools.pairwise(pts):
        m.prism("stone", [(yb, zb), (ya, za), (ya, top), (yb, top)], "x", x0, x1)
    m.prism("stone", [(y0, top), (y1, top), (mid, top + 0.36)], "x", x0, x1)
    for side in (-1, 1):
        edge = mid + side * 0.8
        slab = [(mid, top + 0.33), (edge, top - 0.06), (edge, top + 0.03), (mid, top + 0.42)]
        m.prism("slab", slab, "x", x0 - 0.05, x1 + 0.05)
    m.tapered("bronze", ((x0 + x1) / 2, mid),
              [(0.2, 719.33), (0.13, 719.55), (0.06, 719.7), (0.03, 719.98)], 8)  # fmt: skip


def build() -> Model:
    s = Walls(Model("good_shepherd_tekapo"))
    m = s.m
    _body(s)
    _gable(s, LONG - 0.48, LONG, ((-3.4, 0.0), (0.0, 3.4)))
    _gable(s, -LONG, -LONG + 0.48, ((-3.4, 0.0), (0.0, 1.36), (2.74, 3.4)))
    _bell_gable(s)
    # the window over the lake, between two narrow ones
    for y, half in ((0.0, 0.72), (-1.45, 0.17), (1.45, 0.17)):
        s.plate("white", rect(half + 0.08, 715.92, 717.25), "x", y, LONG, 1, 0.03)
        s.plate("glass", rect(half, 716.0, 717.18), "x", y, LONG, 1, 0.06)
    # the cross on the lake end
    s.box("slab", 4.68, 4.84, -0.09, 0.09, 721.1, 721.6)
    s.box("slab", 4.69, 4.83, -0.19, 0.19, 721.33, 721.48)
    # the door, a narrow window beside it, and a slit under the ridge
    s.plate("stone", arched(0.78, FOOT, 716.75), "x", -0.1, -LONG, -1, 0.03)
    s.plate("timber", arched(0.56, 715.1, 716.75), "x", -0.1, -LONG, -1, 0.06)
    s.plate("white", rect(0.19, 716.05, 716.9), "x", 1.85, -LONG, -1, 0.03)
    s.plate("glass", rect(0.14, 716.1, 716.85), "x", 1.85, -LONG, -1, 0.06)
    s.plate("timber", rect(0.07, 719.1, 719.65), "x", 0.0, -LONG, -1, 0.03)
    s.box("slab", -LONG - 1.0, -LONG + 0.1, -1.0, 0.8, FOOT, 714.95)
    s.box("slab", -LONG - 0.55, -LONG + 0.1, -0.75, 0.55, FOOT, 715.1)
    return m.placed(TURN_DEG, TOWER, DATUM)
