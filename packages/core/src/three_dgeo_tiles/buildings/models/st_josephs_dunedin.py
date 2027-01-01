# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Joseph's Cathedral, Dunedin (Francis Petre, 1878 to 1886). The record beside this file
(``st_josephs_dunedin.json``) gives the sources, the rights and the position.

Built in the church's own axes: x runs along the front, to the right (north) as seen from the
street, from the middle of the nave. y runs back (west) from the cornice of the two towers. Heights
are those of the LiDAR until the last step.

**Measured** in open LiDAR (2021): every roof, parapet, gable and pinnacle, and the steps.

**Measured in photographs** (1912, 2007 and 2023), with their cameras worked out together from
LiDAR: the buttresses and their ledges, the windows, the porch, the bands and the belfries.

**Taken by likeness:** the windows of the north side, as the mirror of the south side.

**Not seen in any open photograph:** the walls at the back and the ends of the two low arms. They
are left plain.

**Simplified or left out:** the joints of the stone, the ragged edges of the corner stones, the
carving, the lead bars, the crockets, the pipes, the rails, the lamps and the gates.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect, span

#: The paving along both long sides, which is height 0 in the finished model. The street in front is
#: about 6 m lower.
DATUM = 51.8
#: The way the front runs (degrees from east, anticlockwise).
TURN = 69.6

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "basalt": ("#504f4e", 0.9),
    "plinth": ("#5b564e", 0.9),
    "stone": ("#d3c9ae", 0.85),
    "reveal": ("#b5aa8d", 0.9),
    "weathered": ("#8f8d85", 0.9),
    "cement": ("#8a877c", 0.9),
    "shade": ("#6d6858", 0.95),
    "cream": ("#c3ab78", 0.9),
    "glass": ("#262a2e", 0.25),
    "slat": ("#8d877a", 0.8),
    "door": ("#2d2a26", 0.7),
    "slate": ("#504c5c", 0.7),
    "iron": ("#8b9599", 0.55),
    "step": ("#77736a", 0.95),
    "cross": ("#dfddd3", 0.6),
}

#: The cornice of the towers: its front, back and outer side. The middle of a tower.
FRONT, BACK, SIDE = 0.02, 5.04, 10.48
TOWER_X, TOWER_Y = 7.855, 2.555
#: Half the distance between the middles of two turrets, and from there out to the belfry's wall.
TURRET = 2.015
#: The buttresses of the front, and the depth of the wall behind the cornice.
OUTER, INNER, WALL = 9.90, 5.90, 0.36
#: Half the width of the nave and of the aisles, to the face of the wall.
NAVE, AISLE = 4.30, 8.05
#: The first pier behind the towers, and the step from pier to pier.
PIER, BAY = 8.27, 3.35
#: The arms at the back: their front, their back and their outer side.
ARM_Y0, ARM_Y1, ARM_X = 28.18, 36.75, 11.13
#: The floor of the porch, and its back wall.
FLOOR, INSIDE = 52.13, 4.2
GROUND = 50.6


def _pointed(half: float, sill: float, spring: float, apex: float, at: float = 0.0, n: int = 3) -> Section:  # noqa: E501  # fmt: skip
    """An opening with a pointed top."""
    return [(at - half, sill), (at + half, sill), *_arch(half, spring, apex, at, n)]


def _arch(half: float, spring: float, apex: float, at: float = 0.0, n: int = 3) -> Section:
    """The curve of a pointed arch, from right to left."""
    rise = apex - spring
    r = (half * half + rise * rise) / (2 * half)
    end = math.asin(min(1.0, rise / r))
    side = [(half - r + r * math.cos(end * k / n), spring + r * math.sin(end * k / n)) for k in range(n + 1)]  # noqa: E501  # fmt: skip
    return [(at + x, z) for x, z in side] + [(at - x, z) for x, z in side[-2::-1]]


def _round(r: float, x: float, z: float, n: int) -> Section:
    return [(x + r * math.cos(2 * math.pi * k / n), z + r * math.sin(2 * math.pi * k / n)) for k in range(n)]  # noqa: E501  # fmt: skip


class _Church(Boarded):
    """Adds the parts of this church. Every piece of a wall stands on its line y = 0."""

    def diamonds(self, x0: float, x1: float, z0: float, z1: float, n: int, out: float) -> None:
        """A band of carved stone: a row of dark, four-cornered hollows."""
        step, z = (x1 - x0) / n, (z0 + z1) / 2
        for k in range(n):
            x = x0 + (k + 0.5) * step
            h = (z1 - z0) / 2
            self.flat("shade", [(x, z - h), (x + 0.42 * step, z), (x, z + h), (x - 0.42 * step, z)], 0.0, out)  # noqa: E501  # fmt: skip

    def squares(self, z0: float, z1: float, n: int, out: float) -> None:
        """The pairs of dark stones in the white face of a buttress."""
        for k in range(n):
            z = z1 - (k + 0.5) * (z1 - z0) / n
            self.strip("basalt", -0.15, 0.15, z - 0.14, z + 0.14, out)

    def curve(self, material: str, at: float, inner: Section, outer: Section, y0: float, y1: float) -> None:  # noqa: E501  # fmt: skip
        """The stones of an arch, between two curves with as many points."""
        for k in range(len(inner) - 1):
            a, b, c, d = inner[k], outer[k], outer[k + 1], inner[k + 1]
            self.m.prism(material, [(at + x, z) for x, z in (a, b, c, d)], "y", y0, y1)

    def over(self, material: str, at: float, curve: Section, top: list[float], y0: float, y1: float) -> None:  # noqa: E501  # fmt: skip
        """The wall over an arch, up to a height for each point of the curve."""
        for k in range(len(curve) - 1):
            (xa, za), (xb, zb) = curve[k], curve[k + 1]
            if top[k] > za + 0.01 or top[k + 1] > zb + 0.01:
                sec = [(at + xb, zb), (at + xa, za), (at + xa, max(top[k], za + 0.01)), (at + xb, max(top[k + 1], zb + 0.01))]  # noqa: E501  # fmt: skip
                self.m.prism(material, sec, "y", y0, y1)


#: The five sets of sloping ledges on a buttress of a tower: top, foot, and how far the foot stands
#: in front of the cornice. Then the heights where the white stone and the plinth end.
LEDGES = ((66.2, 65.2, 0.15), (63.64, 62.52, 0.40), (61.27, 60.02, 0.64), (58.70, 57.60, 0.93), (55.98, 54.90, 1.28))  # noqa: E501  # fmt: skip
PIER_LEDGES = ((58.42, 57.45, 0.40), (55.88, 54.92, 0.76))
WHITE, PLINTH = 52.87, 51.95


def _buttress(name: str, ledges: tuple[tuple[float, float, float], ...], top: float, count: tuple[int, ...], half: float, back: float, lean: float) -> _Church:  # noqa: E501  # fmt: skip
    """A stepped buttress. Its topmost face is the line y = 0. Its dark body starts ``lean`` behind
    that line and keeps just behind the white stones all the way down."""
    w = _Church(name)
    outs = [0.0] + [lip - 0.04 for _, _, lip in ledges]
    low = outs[-1] + 0.1
    body: Section = [(back, GROUND), (back, top), (lean, top), (0.06 - outs[-1], WHITE),
                     (-low, WHITE - 0.2), (-low, GROUND)]  # fmt: skip
    w.m.prism("basalt", body[::-1], "x", -half + 0.02, half - 0.02)
    tops = [top] + [f for _, f, _ in ledges]
    feet = [t for t, _, _ in ledges] + [WHITE]
    for z1, z0, out, n in zip(tops, feet, outs, count, strict=True):
        if z1 - z0 > 0.3:
            w.box("stone", -half, half, -out - 0.015, -out + 0.3, z0, z1)
            w.squares(z0, z1, n, out + 0.03)
    for (t, f, lip), a in zip(ledges, outs, strict=False):
        dy, dz = (lip - a) / 2, (t - f) / 2
        sec: Section = [(-a + 0.25, f), (-a + 0.25, t), (-a - 0.01, t)]
        sec += [(-a - dy, t - dz), (-a - dy + 0.06, t - dz - 0.03), (-lip, f)]
        w.m.prism("weathered", sec[::-1], "x", -half - 0.02, half + 0.02)
    return w


def _turret(w: _Church, x: float, y: float) -> None:
    """A corner turret of a belfry, with its pinnacle."""
    m = Model("turret")
    m.tapered("stone", (0.0, 0.0), [(0.46, 66.6), (0.52, 67.72), (0.37, 67.84), (0.37, 70.6),
                                    (0.46, 70.7), (0.35, 72.1)], 8)  # fmt: skip
    m.tapered("cement", (0.0, 0.0), [(0.49, 72.08), (0.36, 72.4), (0.43, 73.2), (0.21, 73.76),
                                     (0.2, 74.38)], 8)  # fmt: skip
    m.tapered(
        "cement",
        (0.0, 0.0),
        [(0.31, 74.36), (0.19, 75.0), (0.06, 76.14), (0.13, 76.36), (0.03, 76.58)],
        4,
    )
    w.put_model(m, 0.0, (x, y))


def _belfry() -> _Church:
    """The upper part of a tower, about the middle of the tower."""
    w = _Church("belfry")
    c = TURRET
    w.box("basalt", -c + 0.04, c - 0.04, -c + 0.04, c - 0.04, 66.4, 71.92)
    for turn in (0, 90, 180, -90):
        f = _Church("belfry wall")
        f.m.prism(
            "weathered", [(-0.5, 66.6), (0.0, 67.42), (0.6, 67.42), (0.6, 66.6)], "x", -1.6, 1.6
        )
        f.flat("stone", [(-1.42, 67.45), (1.42, 67.45), (1.42, 70.6), (1.1, 71.45), (-1.1, 71.45), (-1.42, 70.6)], 0.0, 0.06)  # noqa: E501  # fmt: skip
        for x in (-0.84, 0.0, 0.84):
            f.flat("stone", _pointed(0.5, 70.4, 70.9, 71.74, x, 1), 0.0, 0.10)
            f.flat("glass", _pointed(0.23, 67.58, 70.35, 71.08, x, 2), 0.0, 0.14)
            for k in range(0 if turn == 180 else 3):
                z = 68.05 + 0.85 * k
                f.strip("slat", x - 0.22, x + 0.22, z, z + 0.34, 0.20)
        f.box("cement", -1.75, 1.75, -0.22, 0.05, 71.98, 72.6)
        for a, b in ((-1.18, -0.54), (-0.32, 0.32), (0.54, 1.18)):
            f.box("cement", a, b, -0.2, 0.05, 72.55, 72.89)
        a = math.radians(turn)
        w.put(f, turn, (c * math.sin(a), -c * math.cos(a)))
    for x in (-c, c):
        for y in (-c, c):
            _turret(w, x, y)
    return w


def _three_lights(w: _Church, glazed: bool) -> None:
    """The square-headed window of a tower, with two rows of three lights."""
    w.flat("stone", rect(1.32, 61.2, 65.72), 0.0, 0.10)
    w.flat("reveal", rect(1.16, 61.25, 65.4), 0.0, 0.13)
    for x in (-0.81, 0.0, 0.81):
        for z0, spring, z1 in ((63.4, 64.5, 65.12), (61.3, 62.4, 63.03)):
            w.flat("glass" if glazed else "reveal", _pointed(0.29, z0, spring, z1, x, 2), 0.0, 0.19)
    for x in (-0.41, 0.41):
        w.strip("stone", x - 0.07, x + 0.07, 61.25, 65.3, 0.22)
    w.strip("stone", -1.16, 1.16, 63.17, 63.36, 0.24)
    w.strip("weathered", -1.6, 1.6, 61.02, 61.22, 0.2)


def _low_window(w: _Church, glazed: bool) -> None:
    """The large pointed window at the foot of a tower."""
    w.flat("stone", _pointed(1.5, 54.7, 57.2, 59.82), 0.0, 0.16)
    w.flat("reveal", _pointed(1.22, 54.75, 57.2, 59.35), 0.0, 0.19)
    w.flat("stone", _pointed(1.04, 54.8, 57.2, 58.95), 0.0, 0.22)
    for x in (-0.72, 0.0, 0.72):
        dark = glazed and x != 0
        w.flat("glass" if dark else "reveal", _pointed(0.31, 54.95, 57.1, 57.72, x, 2), 0.0, 0.26)
    for x in (-0.36, 0.36):
        w.box("stone", x - 0.05, x + 0.05, -0.3, 0.0, 54.8, 57.3)
    w.m.prism("weathered", [(-0.45, 54.5), (0.0, 54.85), (0.0, 54.4), (-0.42, 54.4)][::-1], "x", -1.6, 1.6)  # noqa: E501  # fmt: skip


def _tower_face(kind: str) -> _Church:
    """The wall between two buttresses. ``kind`` is front, south, north or back."""
    w = _Church("tower face")
    w.strip("stone", -1.65, 1.65, 65.74, 66.27, 0.12)
    if kind == "back":
        return w
    w.diamonds(-1.6, 1.6, 65.8, 66.18, 7, 0.15)
    w.strip("stone", -1.65, 1.65, 60.12, 61.04, 0.12)
    w.diamonds(-1.6, 1.6, 60.24, 60.92, 5, 0.15)
    w.strip("weathered", -1.65, 1.65, 60.04, 60.18, 0.2)
    if kind != "north":
        _three_lights(w, True)
        _low_window(w, kind == "front")
    return w


def _towers(w: _Church) -> None:
    big = _buttress("buttress", LEDGES, 66.3, (0, 1, 1, 1, 1, 2), 0.39, 0.5, 0.2)
    for s in (-1, 1):
        x0, x1 = span(s * 5.3, s * (SIDE - WALL))
        w.box("basalt", x0, x1, FRONT + WALL, BACK - WALL, GROUND, 66.4)
        a, b = span(s * 5.35, s * SIDE)
        w.box("stone", a, b, FRONT, BACK, 66.26, 66.46)
        w.box("weathered", a, b, FRONT - 0.05, BACK + 0.05, 66.46, 66.64)
        t0, t1 = span(s * 5.3, s * (SIDE + 1.6))
        w.box("plinth", t0, t1, -1.6, 5.6, 49.0, PLINTH - 0.01)
        w.put(_belfry(), 0.0, (s * TOWER_X, TOWER_Y))
        for x in (OUTER, INNER):
            w.put(big, 0.0, (s * x, FRONT))
        for y in (0.61, 4.58):
            w.put(big, 90.0 * s, (s * SIDE, y))
        w.put(big, 180.0, (s * OUTER, BACK))
        w.put(_tower_face("front"), 0.0, (s * 7.9, FRONT + WALL))
        w.put(_tower_face("north" if s > 0 else "south"), 90.0 * s, (s * (SIDE - WALL), 2.6))
        w.put(_tower_face("back"), 180.0, (s * 7.7, BACK - WALL))


def _rose(w: _Church) -> None:
    z = 63.64
    w.flat("stone", _round(2.29, 0.0, z, 20), 0.0, 0.08)
    w.flat("reveal", _round(1.9, 0.0, z, 18), 0.0, 0.11)
    w.flat("stone", _round(1.72, 0.0, z, 16), 0.0, 0.14)
    w.flat("glass", _round(1.62, 0.0, z, 16), 0.0, 0.17)
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        x, y = math.cos(a), math.sin(a)
        w.flat("stone", _round(0.48, 1.12 * x, z + 1.12 * y, 6), 0.0, 0.19)
        w.flat("glass", _round(0.37, 1.12 * x, z + 1.12 * y, 6), 0.0, 0.21)
        w.bar("stone", (0.2 * x, z + 0.2 * y), (0.75 * x, z + 0.75 * y), 0.04, 0.2)
    w.flat("stone", _round(0.24, 0.0, z, 8), 0.0, 0.22)


def _tall_window(w: _Church, at: float) -> None:
    """One of the two pointed windows beside the rose."""
    w.flat("stone", _pointed(1.2, 61.2, 63.8, 66.0, at), 0.0, 0.08)
    w.flat("reveal", _pointed(0.98, 61.2, 63.8, 65.55, at), 0.0, 0.11)
    w.flat("stone", _pointed(0.84, 61.2, 63.8, 65.25, at), 0.0, 0.13)
    for s in (-1, 1):
        w.flat("glass", _pointed(0.33, 61.32, 63.9, 64.45, at + s * 0.42, 2), 0.0, 0.16)
    w.flat("glass", _round(0.29, at, 64.63, 6), 0.0, 0.16)


def _porch(w: _Church) -> None:
    """The three deep arches between the towers, and the doors behind them."""
    y0, y1 = 0.36, 1.0
    top = 60.0
    w.box("cream", -5.4, 5.4, INSIDE, INSIDE + 0.4, 50.8, top)
    w.box("step", -5.4, 5.4, -0.45, INSIDE + 0.1, 50.7, FLOOR)
    w.box("cream", -5.4, 5.4, y1 - 0.05, INSIDE + 0.1, 59.3, top)
    for at, half, spring, apex, outer, crown in ((0.0, 1.86, 56.2, 58.71, 2.52, 59.70), (-4.07, 0.6, 56.16, 57.15, 1.17, 58.1), (4.07, 0.6, 56.16, 57.15, 1.17, 58.1)):  # noqa: E501  # fmt: skip
        n = 3 if at == 0 else 2
        inner = _arch(half, spring, apex, 0.0, n)
        middle = _arch((half + outer) / 2, spring, (apex + crown) / 2, 0.0, n)
        rim = _arch(outer, spring, crown, 0.0, n)
        w.over("cream", at, inner, [top] * len(inner), y0 + 0.2, y1)
        w.over("basalt", at, rim, [top] * len(rim), y0 + 0.04, y0 + 0.24)
        w.curve("reveal", at, inner, middle, y0 - 0.06, y0 + 0.1)
        peak, slope = (61.99, 1.96) if at == 0 else (59.45, 1.76)
        gable = [peak - slope * abs(x) for x, _ in middle]
        w.over("stone", at, middle, gable, y0 - 0.14, y0 + 0.1)
        foot = 57.1 if at == 0 else 57.35
        for s in (-1, 1):
            x = (peak - foot) / slope
            sec = [(at + s * x, foot), (at, peak), (at, peak - 0.42), (at + s * (x - 0.2), foot)]
            w.m.prism("weathered", sec, "y", y0 - 0.26, y0 + 0.1)
        w.box("weathered", at - 0.09, at + 0.09, y0 - 0.26, y0 - 0.02, peak - 0.1, peak + (0.9 if at == 0 else 0.8))  # noqa: E501  # fmt: skip
        w.box("weathered", at - 0.2, at + 0.2, y0 - 0.3, y0, peak + 0.4, peak + 0.62)
    for s in (-1, 1):
        for a, b, n in ((1.86, 3.47, 6), (4.67, 5.5, 3)):
            u0, u1 = span(s * a, s * b)
            w.box("cream", u0, u1, y0, y1, FLOOR, 56.2)
            w.box("basalt", u0 + (0.5 if n == 6 else 0.4), u1 - (0.5 if n == 6 else 0.0), y0 + 0.04, y1, 56.1, top)  # noqa: E501  # fmt: skip
            w.box("weathered", u0 - 0.08, u1 + 0.08, y0 - 0.22, y1 + 0.05, 55.8, 56.2)
            w.box("plinth", u0 - 0.06, u1 + 0.06, y0 - 0.24, y1 + 0.05, 51.0, 52.9)
            for k in range(n):
                x = u0 + (k + 0.5) * (u1 - u0) / n
                w.upright("stone", [(x - 0.13, y0), (x - 0.07, y0 - 0.18), (x + 0.07, y0 - 0.18), (x + 0.13, y0)], 52.8, 55.85)  # noqa: E501  # fmt: skip
        for x in (2.69, 5.38):
            m = Model("pinnacle")
            m.tapered(
                "stone",
                (0.0, 0.0),
                [(0.11, 56.2), (0.11, 57.6), (0.24, 57.75), (0.12, 57.95), (0.12, 58.78)],
            )
            m.tapered("weathered", (0.0, 0.0), [(0.21, 58.74), (0.21, 59.2), (0.03, 60.42)])
            w.put_model(m, 0.0, (s * x, y0 - 0.16))
    d = _Church("doors")
    d.flat("stone", _pointed(1.95, FLOOR, 55.5, 58.3), 0.0, 0.06)
    d.flat("reveal", _pointed(1.72, FLOOR, 55.5, 57.95), 0.0, 0.1)
    d.flat("stone", _pointed(1.52, FLOOR, 55.55, 57.7), 0.0, 0.14)
    d.flat("glass", _pointed(1.3, 55.6, 55.62, 57.4), 0.0, 0.17)
    d.flat("stone", _round(0.72, 0.0, 56.32, 10), 0.0, 0.19)
    d.flat("glass", _round(0.6, 0.0, 56.32, 10), 0.0, 0.21)
    d.box("reveal", -1.5, 1.5, -0.22, 0.0, 54.98, 55.3)
    for s in (-1, 1):
        a, b = span(s * 0.26, s * 1.46)
        d.strip("door", a, b, 52.6, 54.65, 0.18)
        d.flat("reveal", _pointed(0.35, 52.9, 54.2, 54.8, s * 3.7, 2), 0.0, 0.05)
        d.flat("reveal", _pointed(0.35, 52.9, 54.2, 54.8, s * 4.5, 2), 0.0, 0.05)
    d.box("step", -1.9, 1.9, -0.4, 0.0, FLOOR - 0.1, 52.6)
    w.put(d, 0.0, (0.0, INSIDE))


def _middle(w: _Church) -> None:
    """The front between the towers, over the porch."""
    w.box("basalt", -5.4, 5.4, 0.4, 4.6, 59.95, 66.5)
    f = _Church("middle")
    f.box("stone", -5.45, 5.45, -0.12, 0.0, 60.14, 61.02)
    f.box("weathered", -5.45, 5.45, -0.22, 0.0, 61.02, 61.14)
    f.box("weathered", -5.45, 5.45, -0.2, 0.0, 60.04, 60.15)
    for s in (-1, 1):
        a, b = span(s * 0.95, s * 5.45)
        f.diamonds(a, b, 60.26, 60.9, 7, 0.15)
        _tall_window(f, s * 4.2)
    _rose(f)
    w.put(f, 0.0, (0.0, 0.4))
    w.box("stone", -5.35, 5.35, 0.12, 0.7, 66.42, 66.8)
    w.box("reveal", -5.35, 5.35, 0.18, 0.58, 66.8, 67.28)
    w.box("weathered", -5.35, 5.35, 0.08, 0.66, 67.26, 67.42)
    p = _Church("openings")
    for k in range(20):
        x = -4.84 + 0.51 * k
        p.flat("shade", _pointed(0.12, 66.83, 66.98, 67.15, x, 1), 0.0, 0.03)
    w.put(p, 0.0, (0.0, 0.18))
    w.m.prism("iron", [(0.5, 66.4), (4.3, 66.4), (4.3, 66.62), (2.35, 67.84), (0.5, 66.55)], "x", -5.3, 5.3)  # noqa: E501  # fmt: skip


def _nave(w: _Church) -> None:
    end = 36.92
    w.box("basalt", -NAVE, NAVE, 4.3, end, GROUND, 66.5)
    w.m.prism("slate", [(-4.05, 66.4), (4.05, 66.4), (4.05, 66.55), (0.0, 71.14), (-4.05, 66.55)][::-1], "y", 4.6, end - 0.2)  # noqa: E501  # fmt: skip
    w.box("iron", -0.03, 0.03, 4.8, end - 0.4, 71.1, 71.3)
    # the two gables: coping, wall and cross
    for y0, y1, apex, z0, slope, face in ((4.3, 4.72, 72.05, 66.4, 1.23, "basalt"), (36.88, 37.5, 72.32, 66.4, 1.22, "cement")):  # noqa: E501  # fmt: skip
        half = (apex - 67.4) / slope
        w.m.prism(face, [(-half, z0), (half, z0), (half, 67.2), (0.0, apex - 0.2), (-half, 67.2)][::-1], "y", y0 + 0.06, y1 - 0.04)  # noqa: E501  # fmt: skip
        for s in (-1, 1):
            sec = [(s * half, 67.4), (0.0, apex), (0.0, apex - 0.42), (s * (half - 0.34), 67.4)]
            w.m.prism("stone" if face == "basalt" else "cross", sec, "y", y0, y1)
    g = _Church("gable")
    g.flat("stone", _pointed(1.05, 68.6, 69.3, 70.9), 0.0, 0.05)
    g.flat("glass", _pointed(0.62, 69.0, 69.6, 70.4), 0.0, 0.08)
    w.put(g, 0.0, (0.0, 4.36))
    w.box("weathered", -0.22, 0.22, 4.3, 4.72, 71.75, 72.28)
    w.m.rod("stone", (0.0, 4.5, 72.2), (0.0, 4.5, 72.72), 0.16, 0.05, 6)
    for y, z1, at in ((4.5, 74.05, 73.55), (37.2, 73.42, 73.05)):
        w.box("cross", -0.045, 0.045, y - 0.045, y + 0.045, z1 - 1.5, z1)
        w.box("cross", -0.39, 0.39, y - 0.045, y + 0.045, at - 0.05, at + 0.05)


def _long_side() -> _Church:
    """A long side of the church: x runs from the towers to the back, and y = 0 is the wall of the
    nave. The aisle and the arm stand in front of it."""
    w = _Church("side")
    out = AISLE - NAVE
    # the aisle
    w.m.prism("basalt", [(0.2, GROUND), (0.2, 60.5), (-out, 60.1), (-out, GROUND)][::-1], "x", 4.6, ARM_Y0 + 0.1)  # noqa: E501  # fmt: skip
    w.m.prism("iron", [(0.05, 60.4), (0.05, 60.86), (-out + 0.05, 60.16), (-out + 0.05, 60.0)][::-1], "x", 4.6, ARM_Y0)  # noqa: E501  # fmt: skip
    w.box("stone", 4.6, ARM_Y0, -out - 0.3, -out + 0.1, 60.14, 60.72)
    w.box("weathered", 4.6, ARM_Y0, -out - 0.4, -out + 0.12, 60.7, 60.84)
    w.box("weathered", 4.6, ARM_Y0, -out - 0.36, -out, 60.02, 60.14)
    w.box("plinth", 4.6, ARM_Y0, -out - 0.12, 0.0, GROUND, 52.65)
    pier = _buttress("pier", PIER_LEDGES, 60.95, (1, 1, 2), 0.35, 0.7, 0.34)
    aisle = _Church("aisle")
    for k in range(6):
        x = PIER + k * BAY
        w.put(pier, 0.0, (x, -out - 0.52))
        w.m.prism("weathered", [(x - 0.37, 60.93), (x + 0.37, 60.93), (x + 0.3, 61.2), (x - 0.3, 61.2)], "y", -out - 0.56, -out + 0.3)  # noqa: E501  # fmt: skip
        w.m.prism("weathered", [(0.05, 65.9), (-out + 0.1, 61.08), (-out + 0.1, 60.1), (0.05, 64.95)], "x", x - 0.24, x + 0.24)  # noqa: E501  # fmt: skip
        w.strip("stone", x - 0.34, x + 0.34, 65.6, 67.45, 0.2)
        w.box("weathered", x - 0.4, x + 0.4, -0.3, 0.2, 67.42, 67.54)
    for k in range(7):
        x = PIER + (k - 0.5) * BAY
        near = 0.12 if k == 0 else 0.0
        half = BAY / 2 - 0.38 - near
        aisle.diamonds(x - half + near, x + half + near, 60.2, 60.66, 3, 0.33)
        aisle.flat("stone", _pointed(1.05, 54.7, 57.4, 59.7, x), 0.0, 0.06)
        aisle.flat("glass", _pointed(0.7, 54.8, 57.4, 59.0, x), 0.0, 0.12)
        aisle.flat("stone", _round(0.36, x, 58.12, 6), 0.0, 0.14)
        aisle.flat("glass", _round(0.27, x, 58.12, 6), 0.0, 0.16)
        aisle.strip("stone", x - 0.05, x + 0.05, 54.8, 57.8, 0.15)
        aisle.strip("weathered", x - 1.1, x + 1.1, 54.54, 54.72, 0.18)
        w.flat("stone", _pointed(1.08, 60.9, 63.9, 65.9, x), 0.0, 0.06)
        w.flat("glass", _pointed(0.7, 61.0, 63.9, 65.2, x), 0.0, 0.12)
        w.strip("stone", x - 0.06, x + 0.06, 61.0, 64.6, 0.15)
    w.put(aisle, 0.0, (0.0, -out))
    # the parapet of the nave
    w.box("weathered", 4.7, 37.4, -0.2, 0.2, 66.46, 66.72)
    w.box("reveal", 4.7, 37.4, -0.14, 0.1, 66.72, 67.3)
    w.box("weathered", 4.7, 37.4, -0.25, 0.16, 67.28, 67.42)
    strips = (28.4, 32.45, 36.5)
    ends = [4.95, *(PIER + k * BAY for k in range(6)), *strips]
    for a, b in pairwise(ends):
        n = 4
        for j in range(n):
            x = a + 0.4 + (j + 0.5) * (b - a - 0.8) / n
            w.strip("shade", x - 0.14, x + 0.14, 66.8, 67.16, 0.17)
    for x in strips:
        w.box("stone", x - 0.34, x + 0.34, -0.16, 0.1, 59.6, 67.45)
        w.box("weathered", x - 0.4, x + 0.4, -0.3, 0.2, 67.42, 67.54)
        for j in range(4):
            w.strip("basalt", x - 0.14, x + 0.14, 61.5 + 1.2 * j, 61.8 + 1.2 * j, 0.19)
    for x in (30.7, 34.45):
        w.flat("stone", _round(1.03, x, 63.55, 16), 0.0, 0.12)
        w.flat("cross", _round(0.88, x, 63.55, 16), 0.0, 0.15)
    return w


def _arm(w: _Church, s: int) -> None:
    """One of the two low arms at the back, where the transept was to stand."""
    low = 58.92 if s < 0 else 59.5
    a, b = span(s * 4.2, s * (ARM_X - 0.3))
    w.box("basalt", a, b, ARM_Y0 + 0.05, ARM_Y1 - 0.05, GROUND, 58.8)
    a, b = span(s * 4.2, s * 8.35)
    w.box("iron", a, b, ARM_Y0 + 0.4, ARM_Y1 - 0.4, 58.7, 59.62)
    a, b = span(s * 8.3, s * (ARM_X - 0.3))
    w.box("iron", a, b, ARM_Y0 + 0.4, ARM_Y1 - 0.4, 58.6, low)
    # three parapets with their carved band
    front, side = span(s * 4.4, s * (ARM_X - 0.05)), span(s * (ARM_X - 0.38), s * ARM_X)
    for along, deep in ((front, (ARM_Y0 - 0.02, ARM_Y0 + 0.42)), (front, (ARM_Y1 - 0.42, ARM_Y1 + 0.02)), (side, (ARM_Y0, ARM_Y1))):  # noqa: E501  # fmt: skip
        w.box("weathered", *along, *deep, 58.55, 59.86)
        w.box("stone", *along, *deep, 59.86, 60.64)
        w.box(
            "weathered",
            along[0] - 0.04,
            along[1] + 0.04,
            deep[0] - 0.04,
            deep[1] + 0.04,
            60.62,
            60.76,
        )
    band = _Church("band")
    band.diamonds(-0.95, 0.95, 59.94, 60.58, 3, 0.04)
    w.put(band, 0.0, (s * 9.55, ARM_Y0 - 0.02))
    band = _Church("band")
    for x in (-2.05, 1.95):
        band.diamonds(x - 1.6, x + 1.6, 59.94, 60.58, 4, 0.04)
    w.put(band, 90.0 * s, (s * ARM_X, (ARM_Y0 + ARM_Y1) / 2))
    for y in (ARM_Y0 + 0.31, 32.5, ARM_Y1 - 0.31):
        a, b = span(s * (ARM_X - 0.58), s * (ARM_X + 0.03))
        w.box("stone", a, b, y - 0.34, y + 0.34, GROUND + 0.5, 60.95)
        w.box("weathered", a - 0.03, b + 0.03, y - 0.37, y + 0.37, 60.93, 61.18)
        face = _Church("corner")
        face.squares(53.2, 59.5, 4, 0.02)
        w.put(face, 90.0 * s, (s * (ARM_X + 0.03), y))
    face = _Church("corner")
    face.squares(53.2, 59.5, 4, 0.02)
    w.put(face, 0.0, (s * (ARM_X - 0.275), ARM_Y0 - 0.03))
    top: Section = [(4.4, 59.4), (8.2, 59.4), (8.2, 60.7), (4.4, 61.44)]
    w.m.prism("weathered", [(s * x, z) for x, z in top], "y", 28.58, 29.2)
    a, b = span(s * 4.2, s * 7.6)
    w.m.prism("slate", [(31.2, 59.55), (33.8, 59.55), (32.5, 60.97)][::-1], "x", a, b)


def _steps(w: _Church) -> None:
    """The long flight up from the street, the landing, and the short flight to the porch."""
    foot = 45.9
    lower, upper = 15, 8
    outline: Section = [(-0.4, foot), (-12.05, foot)]
    for k in range(lower):
        y, z = -12.05 + 0.596 * k, 46.27 + 0.31 * (k + 1)
        outline += [(y, z), (y + 0.596, z)]
    for k in range(upper):
        y, z = -2.85 + 0.3 * k, 50.92 + 0.151 * (k + 1)
        outline += [(y, z), (y + 0.3 if k < upper - 1 else -0.4, z)]
    w.m.prism("step", outline[::-1], "x", -4.6, 4.6)
    for s in (-1, 1):
        a, b = span(s * 4.55, s * 5.0)
        w.m.prism("plinth", [(-0.4, foot), (-12.2, foot), (-12.2, 47.1), (-3.0, 51.6), (-0.4, 52.4)][::-1], "x", a, b)  # noqa: E501  # fmt: skip


def build() -> Model:
    """The whole cathedral."""
    w = _Church("st_josephs_dunedin")
    _towers(w)
    _middle(w)
    _porch(w)
    _nave(w)
    side = _long_side()
    north = _Church("north side")
    north.put(side, 90.0, (NAVE, 0.0))
    w.put(north, 0.0, (0.0, 0.0))
    for q in north.m.solids:  # the south side is its mirror
        v: list[Point] = [(-x, y, z) for x, y, z in q.vertices.tolist()]
        w.m.add(q.material, v, [(a, c, b) for a, b, c in q.triangles.tolist()], q.smooth_deg)
    for s in (-1, 1):
        _arm(w, s)
    w.m.prism("iron", [(36.6, 55.0), (40.85, 55.0), (40.85, 55.42), (36.6, 56.68)][::-1], "x", -7.2, 7.2)  # noqa: E501  # fmt: skip
    w.box("basalt", -7.05, 7.05, 36.6, 40.7, GROUND, 55.2)
    for y0, y1 in ((8.4, 14.6), (21.9, 24.7)):  # low lean-tos between the piers of the north side
        w.m.prism("iron", [(8.0, GROUND), (9.35, GROUND), (9.35, 53.86), (8.0, 54.66)], "y", y0, y1)
    _steps(w)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)
