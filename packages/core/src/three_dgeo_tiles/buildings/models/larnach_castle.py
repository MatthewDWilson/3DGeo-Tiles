"""Larnach Castle, Dunedin: a model made in code (ADR 0156).

The record beside this file (``larnach_castle.json``) gives the sources, the rights and the
anchor. Heights here are NZVD2016. The castle's own axes: x runs from the front to the back
(17.2 degrees north of east), y along the front towards the north.

**Measured from LiDAR:** the outline and roofs of every block, the tower with its turret, the
battlements' heights, the chimneys, the ballroom and the stairs' slope.

**Read from photographs,** which show only the front: the windows and door, the two-storey
verandah with its posts, the stonework and all colours.

**Simplified or left out:** lions and eagles, lace ironwork, lamps, corbels, the fence, plants
and the flag. No open photograph shows the sides and the back, so their walls are plain.
"""

from __future__ import annotations

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Section, Walls, arched, rect

#: The turret's axis, which is the anchor, in the castle's own axes.
TOWER = (-3.75, 22.4)
#: Anticlockwise from east to the castle's x axis.
TURN_DEG = 17.2
#: The anchor's height, and how far down the walls go.
DATUM, FOOT = 299.5, 296.0
FRONT, NORTH, SOUTH, BACK = -8.45, 38.2, 12.3, 12.2

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#a98a5e", 0.92),
    "pale": ("#c3b295", 0.9),
    "basalt": ("#5b554c", 0.92),
    "iron": ("#cdbfc2", 0.6),
    "green": ("#26332f", 0.6),
    "glass": ("#39434a", 0.3),
    "roof": ("#6d7075", 0.7),
    "cream": ("#d9cfb4", 0.8),
    "door": ("#8a5a30", 0.7),
}


class _Castle(Walls):
    frame = "pale"

    def battlement(
        self, x0: float, x1: float, y0: float, y1: float, base: float, low: float, top: float,
        merlons: tuple[int, int],
    ) -> None:  # fmt: skip
        """A parapet round a flat roof from ``base`` to ``low``, with ``merlons`` along each
        side parallel to x and to y, up to ``top``."""
        t = 0.45
        for y in (y0, y1 - t):
            self.box("basalt", x0, x1, y, y + t, base, low)
        for x in (x0, x1 - t):
            self.box("basalt", x, x + t, y0 + t, y1 - t, base, low)
        for count, a, b, along_x in ((merlons[0], x0, x1, True), (merlons[1], y0, y1, False)):
            step = (b - a) / (count - 0.4)
            for k in range(count):
                p, q = a + k * step, a + k * step + 0.6 * step
                for edge in (y0, y1 - t) if along_x else (x0, x1 - t):
                    if along_x:
                        self.box("basalt", p, q, edge, edge + t, low, top)
                    else:
                        self.box("basalt", edge, edge + t, p, q, low, top)

    def lights(
        self, axis: str, at: float, face: float, out: int, count: int, sill: float, top: float
    ) -> None:
        """A square-headed window of ``count`` tall lights in a pale frame."""
        half = 0.36 * count + 0.05
        self.plate("pale", rect(half + 0.35, sill - 0.3, top + 0.4), axis, at, face, out, 0.1)
        for k in range(count):
            mid = at + 0.72 * (k - (count - 1) / 2)
            self.plate("glass", rect(0.27, sill, top), axis, mid, face, out, 0.14)


def _keep(s: _Castle) -> None:
    """The main house above the verandah roofs, the tower and the turret."""
    m = s.m
    s.box("stone", -4.2, 9.0, 15.6, 34.7, FOOT, 306.9)
    s.box("stone", -4.2, 4.0, 28.0, 34.7, 306.9, 311.6)
    s.box("stone", -4.4, 3.4, 15.6, 21.5, 306.9, 311.6)
    s.box("stone", -3.6, 8.3, 20.8, 28.9, 306.9, 313.4)
    s.box("glass", -0.3, 4.0, 23.4, 26.7, 313.4, 315.7)
    m.prism("roof", [(23.2, 315.65), (26.9, 315.65), (25.05, 316.05)], "x", -0.5, 4.2)
    s.battlement(-4.5, 4.3, 27.9, 34.9, 311.4, 312.05, 312.5, (6, 5))
    s.battlement(-4.7, 3.6, 15.4, 21.6, 311.4, 312.05, 312.5, (6, 5))
    s.battlement(-3.7, 8.5, 20.6, 29.1, 313.2, 313.95, 314.4, (8, 6))
    for y0, y1, x in ((29.3, 33.0, 2.3), (17.1, 20.7, 2.4)):
        s.box("stone", x - 0.1, x + 0.9, y0, y1, 311.5, 313.6)
        for k in range(5):
            y = y0 + (y1 - y0) * (k + 0.5) / 5
            m.tapered("cream", (x + 0.4, y), [(0.22, 313.5), (0.22, 315.1), (0.32, 315.2),
                                              (0.32, 315.4)], 8)  # fmt: skip
    # behind the battlements: low gables on the wings, flat roofs on the middle and the tower
    for x1, y0, y1 in ((3.9, 28.2, 34.0), (3.3, 16.0, 21.4)):
        ridge = [(y0, 311.45), (y1, 311.45), (y1, 311.55), ((y0 + y1) / 2, 312.55), (y0, 311.55)]
        m.prism("roof", ridge, "x", -4.1, x1)
    s.box("roof", -3.5, 8.2, 20.9, 28.8, 313.3, 313.48)
    s.box("roof", -9.0, -3.0, 21.7, 27.8, 316.3, 316.45)
    # the tower
    x0, x1, y0, y1 = -9.1, -2.9, 21.6, 27.9
    mid = (y0 + y1) / 2
    s.box("stone", x0, x1, y0, y1, FOOT, 316.4)
    for z, by in ((307.4, 0.1), (312.2, 0.15), (315.95, 0.25)):
        s.box("pale", x0 - by, x1 + by, y0 - by, y1 + by, z, z + 0.25)
    s.battlement(x0 - 0.3, x1 + 0.3, y0 - 0.3, y1 + 0.3, 316.15, 317.0, 317.65, (5, 5))
    s.lights("x", mid, x0, -1, 4, 312.95, 315.2)
    s.lights("y", -6.0, y1, 1, 3, 312.95, 315.2)
    for axis, at, face, out in (("x", mid, x0, -1), ("y", -6.0, y1, 1)):
        s.plate("pale", _pointed(1.65, 308.1, 310.4, 0.9), axis, at, face, out, 0.12)
        for side in (-0.62, 0.62):
            s.plate("glass", arched(0.5, 308.5, 309.95), axis, at + side, face, out, 0.16)
    s.plate("pale", rect(1.65, 303.0, 308.2), "x", mid, x0, -1, 0.12)
    s.plate("stone", rect(1.2, 307.05, 307.95), "x", mid, x0, -1, 0.15)
    s.plate("glass", _pointed(1.05, 303.1, 305.9, 0.75), "x", mid, x0, -1, 0.16)
    s.plate("door", rect(0.75, 303.1, 305.5), "x", mid, x0, -1, 0.2)
    m.tapered("stone", TOWER, [(1.25, 316.3), (1.25, 318.7)], 8)
    m.tapered("basalt", TOWER, [(1.4, 318.6), (1.4, 319.2)], 8)
    for k, (dx, dy) in enumerate(((1, 0), (0, 1), (-1, 0), (0, -1))):
        w, d = (0.2, 0.4) if k % 2 == 0 else (0.4, 0.2)
        x, y = TOWER[0] + 1.15 * dx, TOWER[1] + 1.15 * dy
        s.box("basalt", x - w, x + w, y - d, y + d, 319.1, 319.75)
    m.tapered("iron", TOWER, [(0.05, 319.1), (0.05, 323.7)])
    for y0, y1 in ((28.0, 34.7), (15.6, 21.5)):
        s.lights("x", (y0 + y1) / 2 + (0.6 if y0 > 20 else -0.6), -4.2 if y0 > 20 else -4.4, -1, 3,
                 308.4, 310.6)  # fmt: skip


def _pointed(half: float, sill: float, spring: float, rise: float) -> Section:
    """An opening with a low pointed arch."""
    x, z = 0.62 * half, spring + 0.72 * rise
    return [(-half, sill), (half, sill), (half, spring), (x, z), (0.0, spring + rise), (-x, z),
            (-half, spring)]  # fmt: skip


def _verandah(s: _Castle) -> None:
    """Two glazed storeys round the house, open to view at the front."""
    m = s.m
    s.box("stone", -4.0, BACK - 0.1, SOUTH + 0.15, NORTH - 0.15, FOOT, 306.75)
    for y0, y1 in ((SOUTH, 21.7), (27.8, NORTH)):
        s.box("glass", FRONT + 0.45, -3.9, y0 + 0.25, y1 - 0.02 if y0 < 20 else y1 - 0.25,
              FOOT, 306.7)  # fmt: skip
        s.box("green", FRONT + 0.1, -3.9, y0 + 0.05, y1 - 0.05, 302.35, 303.1)
        s.box("iron", FRONT + 0.05, FRONT + 0.13, y0, y1, 303.05, 303.95)
        s.box("iron", FRONT + 0.05, FRONT + 0.13, y0, y1, 306.15, 306.6)
        s.box("green", FRONT + 0.35, FRONT + 0.5, y0 + 0.1, y1 - 0.1, 299.0, 300.2)
        corner = y0 if y0 < 20 else y1
        turn = 1 if y0 < 20 else -1
        posts = [corner + turn * d for d in (0.1, 1.3, 4.2, 7.1)]
        for y in posts:
            m.tapered("iron", (FRONT + 0.12, y), [(0.08, 299.0), (0.08, 302.4)])
            m.tapered("iron", (FRONT + 0.12, y), [(0.07, 303.0), (0.07, 306.6)])
            for z in (302.35, 306.55):
                lo, hi = max(y - 0.45, y0), min(y + 0.45, y1)
                m.prism("iron", [(lo, z), (y, z - 0.6), (hi, z)], "x", FRONT + 0.08, FRONT + 0.16)
        n = 9
        for k in range(1, n):
            y = y0 + (y1 - y0) * k / n
            for z0, z1 in ((299.9, 302.4), (303.1, 306.6)):
                s.box("green", FRONT + 0.38, FRONT + 0.47, y - 0.05, y + 0.05, z0, z1)
    # the roofs rise a little towards the house, with a steeper one behind it
    x0, x1, y0, y1 = FRONT - 0.15, BACK + 0.1, SOUTH - 0.2, NORTH + 0.15
    outer = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    inner = [(-5.3, 15.0), (8.4, 15.0), (8.4, 34.4), (-5.3, 34.4)]
    _hipped(m, "roof", outer, 306.7, 306.83, inner, 307.42)
    _hipped(m, "roof", [(3.3, 15.2), (8.4, 15.2), (8.4, 34.2), (3.3, 34.2)], 307.2, 307.35,
            [(3.4, 17.2), (5.1, 17.2), (5.1, 31.8), (3.4, 31.8)], 308.2)  # fmt: skip


def _hipped(
    m: Model, material: str, eaves: list[tuple[float, float]], z0: float, z1: float,
    top: list[tuple[float, float]], z2: float,
) -> None:  # fmt: skip
    """A slab over ``eaves``, sloping in to the smaller ``top``; both anticlockwise."""
    v = [(x, y, z) for ring, z in ((eaves, z0), (eaves, z1), (top, z2)) for x, y in ring]
    tris = [(0, 2, 1), (0, 3, 2), (8, 9, 10), (8, 10, 11)]
    for lo in (0, 4):
        for k in range(4):
            a, b = lo + k, lo + (k + 1) % 4
            tris += [(a, b, b + 4), (a, b + 4, a + 4)]
    m.add(material, v, tris)


def _stairs(s: _Castle) -> None:
    """The front stairs between their stone sides, up to the door."""
    mid = 24.75
    n = 14
    for k in range(n):
        s.box("basalt", -15.2 + 6.2 * k / n, -9.0, mid - 1.05, mid + 1.05,
              299.0 if k == 0 else 299.4 + 3.6 * k / n, 299.5 + 3.6 * (k + 1) / n)  # fmt: skip
    for y in (mid - 1.6, mid + 1.05):
        s.m.prism("pale", [(-15.0, 298.8), (-9.0, 298.8), (-9.0, 304.0), (-15.0, 300.6)], "y", y,
                  y + 0.55)  # fmt: skip
        for x, z in ((-15.2, 301.4), (-11.6, 303.6)):
            s.box("pale", x, x + 1.0, y - 0.15, y + 0.7, 298.8, z)


def _wings(s: _Castle) -> None:
    """The low wings: east behind the house, the yard, and the ballroom to the south."""
    m = s.m
    s.box("stone", 12.1, 22.8, 21.1, 28.5, 294.5, 307.4)
    _hipped(m, "roof", [(12.1, 21.3), (22.8, 21.3), (22.8, 28.3), (12.1, 28.3)], 307.3, 307.45,
            [(16.1, 24.65), (19.0, 24.65), (19.0, 24.95), (16.1, 24.95)], 309.0)  # fmt: skip
    for y in (21.0, 28.2):
        s.box("stone", 12.1, 22.9, y, y + 0.35, 307.2, 308.02)
    s.box("stone", 22.3, 23.3, 23.5, 26.3, 307.3, 311.05)
    s.box("stone", 22.8, 28.0, 21.2, 28.4, 294.5, 302.9)
    _hipped(m, "roof", [(22.8, 21.0), (27.8, 21.0), (27.8, 28.6), (22.8, 28.6)], 302.8, 302.92,
            [(22.9, 24.3), (24.9, 24.3), (24.9, 25.2), (22.9, 25.2)], 303.65)  # fmt: skip
    s.box("stone", 27.7, 28.1, 21.1, 28.5, 302.6, 303.28)
    s.box("stone", 15.5, 19.1, 11.9, 21.2, 297.5, 302.8)
    _hipped(m, "roof", [(15.2, 11.6), (19.5, 11.6), (19.5, 21.2), (15.2, 21.2)], 302.7, 302.82,
            [(17.2, 13.4), (17.6, 13.4), (17.6, 17.6), (17.2, 17.6)], 303.65)  # fmt: skip
    s.box("stone", 12.1, 13.3, 15.8, 19.6, 297.5, 304.85)
    s.box("roof", 12.1, 13.4, 15.7, 19.7, 304.8, 305.0)
    # the stone wing beside the front, the link and the ballroom
    s.box("stone", -8.2, 0.2, 2.6, 12.4, 298.0, 301.75)
    s.box("stone", -8.2, -4.1, -4.0, 2.7, 298.0, 301.65)
    m.prism("roof", [(-8.35, 301.6), (0.35, 301.6), (0.35, 302.15), (-6.2, 302.0),
                     (-8.35, 301.75)], "y", 2.5, 12.3)  # fmt: skip
    m.prism("roof", [(-8.35, 301.5), (-4.0, 301.5), (-4.0, 301.85), (-6.2, 301.98),
                     (-8.35, 301.67)], "y", -4.1, 2.6)  # fmt: skip
    s.box("stone", -10.5, -1.9, -4.1, 0.0, 298.0, 301.2)
    s.box("roof", -10.6, -1.8, -4.05, 0.1, 301.15, 301.35)
    for y in (4.0, 6.6, 9.3):
        s.plate("glass", rect(0.15, 300.0, 301.0), "x", y, -8.2, -1, 0.05)
    s.box("stone", -10.8, -1.0, -32.0, -4.1, 297.5, 302.4)
    _hipped(m, "roof", [(-11.0, -32.2), (-0.8, -32.2), (-0.8, -4.0), (-11.0, -4.0)], 302.3, 302.42,
            [(-6.05, -27.4), (-5.85, -27.4), (-5.85, -9.2), (-6.05, -9.2)], 304.57)  # fmt: skip
    for y0, y1 in ((-12.6, -9.9), (-20.5, -16.1), (-27.1, -24.2)):
        s.box("green", -7.4, -4.5, y0, y1, 303.6, 305.15)
        m.prism("roof", [(-7.6, 305.1), (-4.3, 305.1), (-5.95, 305.45)], "y", y0 - 0.15, y1 + 0.15)
    s.box("stone", -11.0, -9.8, -19.1, -17.6, 302.0, 305.1)
    s.box("stone", -12.4, 0.2, -40.0, -32.0, 297.5, 301.45)
    _hipped(m, "roof", [(-12.6, -40.2), (0.4, -40.2), (0.4, -32.0), (-12.6, -32.0)], 301.4, 301.5,
            [(-6.0, -37.2), (-3.4, -37.2), (-3.4, -33.6), (-6.0, -33.6)], 302.4)  # fmt: skip


def build() -> Model:
    s = _Castle(Model("larnach_castle"))
    _keep(s)
    _verandah(s)
    _stairs(s)
    _wings(s)
    return s.m.placed(TURN_DEG, TOWER, DATUM)
