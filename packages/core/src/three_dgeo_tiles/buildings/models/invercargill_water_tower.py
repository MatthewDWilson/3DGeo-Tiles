# SPDX-License-Identifier: AGPL-3.0-or-later
"""Invercargill Water Tower (William Sharp, 1889; its cupola was taken down in 1934 and built
again later).

The record beside this file (``invercargill_water_tower.json``) gives the sources, the rights
and the position.

The tower has four like sides below and eight above, so one side of each storey is built and
turned. Only the west side differs, with its door and steps. The axis is x = y = 0, x runs to
the right along the west side, and the heights are those of the survey until the end, where
they become metres above the anchor.

**Measured** in the open Southland LiDAR, flown here in 2021: the position and direction, the
height of every ledge, the balcony, the dome and the lantern.

**Measured from photographs:** the arches, windows, pilasters, bands and brackets, in one
photograph of the east and north sides. The camera's place was worked out from points that
LiDAR also measured. The widths of the three lower storeys are a compromise between the two,
because the LiDAR points spread about 0.2 m past the edges.

**Simplified or left out:** the lettering and the date over the door, the joints of the tank's
plates, the wire of the balcony's railing and most of the curls in its brackets. The south and
west sides copy the other two, apart from the door.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, rect

#: Anticlockwise from east to the x axis, and the ground's height in the survey.
TURN_DEG, GROUND = -87.3, 12.85
#: From the axis to the faces: plinth, pilasters and brick of the ground storey, the arcade, the
#: tall storey's pilasters and brick, and the octagon.
PLINTH, PILASTER, BRICK = 5.9, 5.85, 5.73
ARCADE, STRIP, TALL, OCTAGON = 5.39, 5.27, 5.17, 4.75
#: The balcony's edge, the tank and the edge of its eaves.
DECK, TANK, EAVES = 6.12, 4.5, 5.0
#: Half a face of an octagon, as a share of the distance from its axis to the face.
EIGHTH = math.tan(math.pi / 8)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "brick": ("#8c4330", 0.95),
    "recess": ("#743626", 0.95),
    "blue": ("#3b3b40", 0.9),
    "stone": ("#a59c8b", 0.92),
    "frame": ("#a9ab98", 0.8),
    "glass": ("#5d6a68", 0.3),
    "door": ("#8fb2b0", 0.7),
    "paint": ("#80493c", 0.8),
    "iron": ("#4d6f69", 0.6),
    "tank": ("#a5a9ab", 0.6),
    "dome": ("#bcbdb7", 0.6),
    "eaves": ("#5f5749", 0.8),
    "void": ("#1f1e20", 0.95),
}


def _stud(f: Front, material: str, section: Section, at: float, out: float, tip: tuple[float, float] | None = None, deep: float = 0.12) -> None:  # noqa: E501  # fmt: skip
    """A flat shape on a wall that narrows to a point behind it: half the triangles of a plate.
    The first corner must see all the others. The point is behind the middle, or at ``tip``."""
    n = len(section)
    u, z = tip or (sum(p[0] for p in section) / n, sum(p[1] for p in section) / n)
    if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(section, [*section[1:], section[0]], strict=True)) < 0:  # noqa: E501  # fmt: skip
        section = [section[0], *section[:0:-1]]
    points = [(at + a, -out, b) for a, b in section]
    tris = [(0, k, k + 1) for k in range(1, n - 1)] + [((k + 1) % n, k, n) for k in range(n)]
    f.m.add(material, [*points, (at + u, deep - out, z)], tris)


def _arc(radius: float, spring: float, steps: int) -> Section:
    """Half a circle, from right to left."""
    turns = [math.pi * k / steps for k in range(steps + 1)]
    return [(radius * math.cos(a), spring + radius * math.sin(a)) for a in turns]


def _opening(f: Front, at: float, left: float, right: float, half: float, z0: float, spring: float, z1: float, out: float, steps: int = 3) -> None:  # noqa: E501  # fmt: skip
    """The brick round an arched recess, in two halves, 0.17 m deep at the outer corners."""
    curve = _arc(half, spring, 2 * steps)[: steps + 1]
    for side, edge in ((-1, left), (1, right)):
        shape = [(edge, z1), (edge, z0), (side * half, z0), *((side * u, z) for u, z in curve), (0.0, z1)]  # noqa: E501  # fmt: skip
        _stud(f, "brick", shape, at, out, (edge * 0.98, (z0 + z1) / 2), 0.17)


def _wedges(f: Front, at: float, inner: float, outer: float, spring: float, out: float, count: int) -> None:  # noqa: E501  # fmt: skip
    """The dark bricks of an arch, one gap between each two."""
    step = math.pi / (2 * count - 1)
    for k in range(count):
        a, b = 2 * k * step, (2 * k + 1) * step
        corners = ((inner, a), (outer, a), (outer, b), (inner, b))
        shape = [(r * math.cos(t), spring + r * math.sin(t)) for r, t in corners]
        _stud(f, "blue", shape, at, out)


def _hood(f: Front, at: float, inner: float, outer: float, spring: float, out: float, steps: int = 5) -> None:  # noqa: E501  # fmt: skip
    """The dark moulding over an arch, and its keystone."""
    n = steps + 1
    verts = [(at + u, -out, z) for r in (outer, inner) for u, z in _arc(r, spring, steps)]
    verts += [(at + u, 0.1 - out, z) for u, z in _arc((outer + inner) / 2, spring, steps)]
    tris: list[tuple[int, int, int]] = [(0, n, 2 * n), (n - 1, 3 * n - 1, 2 * n - 1)]
    for k in range(steps):
        a, b, c, d, e, g = k, k + 1, n + k + 1, n + k, 2 * n + k, 2 * n + k + 1
        tris += [(a, c, d), (a, b, c), (a, g, b), (a, e, g), (d, c, g), (d, g, e)]
    f.m.add("blue", verts, tris)
    top = spring + outer
    key = [(-0.12, top - 0.35), (0.12, top - 0.35), (0.17, top + 0.09), (-0.17, top + 0.09)]
    _stud(f, "blue", key, at, out + 0.04, None, 0.2)


def _light(f: Front, at: float, half: float, sill: float, spring: float, out: float, bars: int) -> None:  # noqa: E501  # fmt: skip
    """A round-headed window with its glazing bars."""
    _stud(f, "glass", arched(half, sill, spring, 6), at, out + 0.015)
    for k in range(bars):
        z = spring - k * (spring - sill) / bars
        _stud(f, "frame", rect(half, z - 0.02, z + 0.02), at, out + 0.03)
    if half > 0.3:
        for u in (-half / 3, half / 3):
            _stud(f, "frame", rect(0.015, sill, spring), at + u, out + 0.03)


def _ground_side(door: bool) -> Front:
    """One side of the ground storey, up to its cornice."""
    f = Front("ground")
    for a, b in ((-PILASTER, -5.22), (-2.12, -1.42), (1.42, 2.12), (5.22, PILASTER)):
        _stud(f, "stone", rect((b - a) / 2, 13.7, 16.95), (a + b) / 2, PILASTER, None, 0.3)
        for k in range(1, 5):  # some of the joints
            z = 13.7 + 0.65 * k
            _stud(f, "eaves", rect((b - a) / 2 - 0.04, z - 0.012, z + 0.012), (a + b) / 2, PILASTER + 0.005)  # noqa: E501  # fmt: skip
        _stud(f, "stone", rect((b - a) / 2 + 0.04, 12.0, 13.7), (a + b) / 2, PLINTH + 0.05)
    for at, left, right in ((-3.67, -1.65, 1.65), (0.0, -1.5, 1.5), (3.67, -1.65, 1.65)):
        _opening(f, at, left, right, 0.53, 13.65, 15.36, 17.0, BRICK)
        _hood(f, at, 0.83, 0.93, 15.36, BRICK + 0.05)
        _wedges(f, at, 0.53, 0.84, 15.36, BRICK + 0.01, 7)
        for side, edge in ((-1, left), (1, right)):
            a, b = sorted((at + side * 0.53, at + edge))
            _stud(f, "blue", rect((b - a) / 2, 15.22, 15.36), (a + b) / 2, BRICK + 0.03)
        if door and at == 0.0:
            _stud(f, "door", arched(0.5, 13.7, 15.36, 6), at, BRICK - 0.13)
            _stud(f, "eaves", rect(0.012, 13.75, 15.8), at, BRICK - 0.12)
            for u in (-0.25, 0.25):
                for z0, z1 in ((13.85, 14.5), (14.65, 15.4)):
                    _stud(f, "tank", rect(0.16, z0, z1), at + u, BRICK - 0.12)
        else:
            _light(f, at, 0.35, 14.17, 15.36, BRICK - 0.13, 3)
            f.on("stone", rect(0.42, 14.05, 14.15), at, BRICK - 0.08)
    # the pediment on the cornice
    for side in (-1, 1):
        rake = [(side * 2.4, 17.5), (side * 2.4, 17.78), (0.0, 18.38), (0.0, 18.1), (side * 1.1, 17.8), (side * 1.1, 17.5)]  # noqa: E501  # fmt: skip
        f.on("stone", rake, 0.0, 6.24, 0.8)
    f.on("eaves", [(-1.15, 17.5), (1.15, 17.5), (0.0, 18.12)], 0.0, 6.0, 0.5)
    f.on("stone", rect(1.1, 17.48, 17.72), 0.0, 6.12, 0.5)
    if door:
        for k in range(5):  # the steps
            half, z = 1.05 + 0.3 * k, 13.7 - 0.17 * k
            f.band("stone", -half, half, 12.0, z, 6.25 + 0.32 * k, 0.1 - PLINTH)
        f.m.rod("iron", (0.95, -BRICK - 0.05, 14.5), (1.75, -7.4, 13.75), 0.025, 0.025, 4)
    return f


def _arcade_side() -> Front:
    """One side of the low storey with nine small arches."""
    f, step = Front("arcade"), 1.155
    for k in range(-4, 5):
        at = step * k
        left, right = (-0.8 if k == -4 else -step / 2), (0.77 if k == 4 else step / 2)
        _opening(f, at, left, right, 0.41, 18.5, 20.1, 21.02, ARCADE, 2)
        _wedges(f, at, 0.41, 0.6, 20.1, ARCADE + 0.015, 5)
        if k % 3 == 0:
            _light(f, at, 0.21, 19.05, 19.98, ARCADE - 0.13, 1)
            _stud(f, "blue", rect(0.25, 18.95, 19.03), at, ARCADE - 0.1)
    for k in range(-5, 5):
        a = max(-ARCADE - 0.02, step * k + 0.38)
        b = min(ARCADE + 0.02, step * (k + 1) - 0.38)
        _stud(f, "blue", rect((b - a) / 2, 19.92, 20.08), (a + b) / 2, ARCADE + 0.03)
    return f


def _tall_side() -> Front:
    """One side of the tall storey, up to its cornice."""
    f = Front("tall")
    for a, b in ((-STRIP, -4.43), (-1.95, -1.08), (1.08, 1.95), (4.43, STRIP)):
        _stud(f, "brick", rect((b - a) / 2, 21.2, 27.0), (a + b) / 2, STRIP, None, 0.3)
        for z0, z1, over in ((21.5, 21.83, 0.1), (26.13, 26.21, 0.04), (26.56, 26.92, 0.05)):
            low, high = max(a - over, -STRIP - over), min(b + over, STRIP + over)
            _stud(f, "blue", rect((high - low) / 2, z0, z1), (low + high) / 2, STRIP + over, None, 0.25)  # noqa: E501  # fmt: skip
    for at, outer, inner, half in ((-3.19, 1.1, 0.66, 0.34), (0.0, 0.93, 0.5, 0.19), (3.19, 1.1, 0.66, 0.34)):  # noqa: E501  # fmt: skip
        edge = 1.25 if at else 1.1
        _opening(f, at, -edge, edge, inner, 22.28, 25.12, 27.0, TALL)
        _hood(f, at, outer - 0.11, outer, 25.12, TALL + 0.05)
        _wedges(f, at, inner, outer - 0.1, 25.12, TALL + 0.01, 7)
        for side in (-1, 1):
            shelf = rect((edge - inner) / 2, 24.99, 25.13)
            _stud(f, "blue", shelf, at + side * (edge + inner) / 2, TALL + 0.04)
        _light(f, at, half, 22.95, 25.12, TALL - 0.13, 3)
        f.on("blue", rect(half + 0.06, 22.8, 22.92), at, TALL - 0.06)
        f.on("blue", rect(inner + 0.2, 22.2, 22.36), at, TALL + 0.12)
    for k in range(11):  # the brackets under the cornice
        x = -4.95 + 0.99 * k
        f.m.prism("stone", [(-5.2, 28.05), (-5.2, 28.75), (-5.72, 28.75)], "x", x - 0.08, x + 0.08)
    return f


def _octagon_face(corner: bool) -> Front:
    """One of the eight faces of the shaft; ``corner`` for those over the square's corners."""
    f, wide = Front("octagon"), OCTAGON * EIGHTH
    _opening(f, 0.0, -wide, wide, 1.42, 30.9, 35.0, 37.5, OCTAGON, 4)
    _hood(f, 0.0, 1.7, 1.81, 35.0, OCTAGON + 0.05, 7)
    _wedges(f, 0.0, 1.42, 1.71, 35.0, OCTAGON + 0.01, 8)
    _wedges(f, 0.0, 0.64, 1.0, 35.0, OCTAGON - 0.14, 5)
    for side in (-1, 1):
        for z0, z1 in ((34.75, 35.0), (34.3, 34.4)):
            _stud(f, "blue", rect((wide - 1.42) / 2, z0, z1), side * (wide + 1.42) / 2, OCTAGON + 0.03)  # noqa: E501  # fmt: skip
        _stud(f, "blue", rect(0.39, 34.75, 35.0), side * 1.03, OCTAGON - 0.14)
    back = OCTAGON - 0.13
    _stud(f, "frame", arched(0.62, 31.55, 35.0, 8), 0.0, back)
    for side in (-1, 1):
        _stud(f, "glass", arched(0.21, 31.65, 34.85, 4), side * 0.28, back + 0.02)
    for k in range(5):
        z = 32.15 + 0.55 * k
        _stud(f, "frame", rect(0.5, z - 0.015, z + 0.015), 0.0, back + 0.03)
    f.on("stone", rect(0.68, 31.35, 31.57), 0.0, OCTAGON - 0.02)
    # the pedestal, with a brick panel between two stone blocks
    for side in (-1, 1):
        f.on("stone", rect(0.35, 29.0, 30.6), side * 1.78, 5.12, 0.5)
    _stud(f, "brick", rect(1.2, 30.05, 30.5), 0.0, 5.02)
    for k in range(5):  # the brackets under the cornice
        x = 0.8 * (k - 2)
        f.m.prism("stone", [(-4.7, 37.5), (-4.7, 38.05), (-5.05, 38.05)], "x", x - 0.07, x + 0.07)
    if corner:
        f.band("brick", -0.95, 0.95, 29.0, 30.62, 5.85, -4.5)
        f.band("stone", -1.03, 1.03, 30.6, 30.78, 5.95, -4.5)
        f.band("stone", -0.98, 0.98, 30.78, 31.0, 5.88, -4.5)
        _stud(f, "blue", rect(0.8, 30.2, 30.36), 0.0, 5.86)
        for x in (-0.72, 0.72):  # the pair of scrolls
            foot = [(-5.45 + 0.36 * math.cos(a), 31.36 + 0.36 * math.sin(a)) for a in (math.pi * k / 3 for k in range(6))]  # noqa: E501  # fmt: skip
            head = [(-4.98 + 0.23 * math.cos(a), 32.72 + 0.23 * math.sin(a)) for a in (math.pi * k / 2.5 for k in range(5))]  # noqa: E501  # fmt: skip
            neck = [(-4.7, 31.1), (-4.7, 32.7), (-5.12, 32.55), (-5.35, 31.1)]  # fmt: skip
            for part in (foot, head, neck):
                f.m.prism("stone", part, "x", x - 0.16, x + 0.16)
        fan = [(-5.8, 29.0), (-5.8, 30.45), (-6.05, 30.4), (-6.3, 30.2), (-6.6, 29.7), (-7.1, 29.0)]
        f.m.prism("stone", fan, "x", -0.3, 0.3)
    return f


def _balcony_face() -> Front:
    """One of the eight sides of the balcony: brackets, posts and rails."""
    f, wide = Front("balcony"), DECK * EIGHTH
    line = 0.05 - DECK
    for z in (39.4, 40.15):
        f.m.rod("iron", (-wide, line, z), (wide, line, z), 0.02, 0.02, 3)
    for k in range(4):
        x = -wide + k * wide / 2
        f.m.tapered("iron", (x, line), [(0.03, 38.6), (0.03, 40.2), (0.05, 40.24), (0.01, 40.36)], 3)  # noqa: E501  # fmt: skip
        near = x * 5.0 / DECK
        f.m.rod("iron", (near, -4.95, 38.0), (x * 0.99, -6.0, 38.66), 0.04, 0.04, 3)
    return f


def _solid(w: Front) -> None:
    """The parts that go all the way round, and the ladder."""
    m, axis = w.m, (0.0, 0.0)
    m.tapered("stone", axis, [(PLINTH, 12.0), (PLINTH, 13.66), (BRICK, 13.72)])
    m.tapered("recess", axis, [(BRICK - 0.15, 13.6), (BRICK - 0.15, 17.0)])
    m.tapered("stone", axis, [(5.95, 16.93), (5.95, 17.0), (PILASTER, 17.03), (PILASTER, 17.46),
                              (6.18, 17.5), (6.22, 17.7), (PILASTER, 17.86), (PILASTER, 18.15),
                              (5.62, 18.16), (5.62, 18.52), (5.2, 18.62)])  # fmt: skip
    m.tapered("recess", axis, [(ARCADE - 0.15, 18.5), (ARCADE - 0.15, 21.1)])
    m.tapered("blue", axis, [(ARCADE + 0.05, 18.5), (ARCADE + 0.05, 18.68)])
    m.tapered("blue", axis, [(ARCADE, 20.95), (5.5, 21.0), (5.58, 21.12), (5.58, 21.17),
                             (5.42, 21.22), (5.36, 21.57), (5.2, 21.6)])  # fmt: skip
    m.tapered("recess", axis, [(TALL - 0.15, 21.4), (TALL - 0.15, 28.7)])
    m.tapered("brick", axis, [(TALL, 21.4), (TALL, 22.3)])
    m.tapered("brick", axis, [(STRIP, 26.95), (STRIP, 28.72)])
    m.tapered("blue", axis, [(5.32, 27.18), (5.32, 27.26)])
    m.tapered("stone", axis, [(STRIP, 27.78), (5.42, 27.95), (5.42, 28.0), (STRIP, 28.05)])
    m.tapered("stone", axis, [(5.76, 28.7), (5.86, 28.82), (5.86, 28.96), (4.4, 29.6)])
    m.tapered("stone", axis, [(5.0, 29.0), (5.0, 30.55), (5.14, 30.62), (5.14, 30.72), (4.9, 30.8),
                              (4.86, 30.95), (4.7, 31.05)], 8)  # fmt: skip
    m.tapered("recess", axis, [(OCTAGON - 0.15, 30.8), (OCTAGON - 0.15, 37.4)], 8)
    m.tapered("brick", axis, [(OCTAGON, 37.35), (OCTAGON, 38.1)], 8)
    m.tapered("stone", axis, [(OCTAGON, 37.28), (4.85, 37.36), (4.85, 37.42), (OCTAGON, 37.48)], 8)
    m.tapered("stone", axis, [(OCTAGON, 37.98), (5.12, 38.06), (5.16, 38.28), (5.16, 38.36), (4.9, 38.42)], 8)  # noqa: E501  # fmt: skip
    m.tapered("paint", axis, [(4.9, 38.3), (4.9, 38.8)], 8)
    m.tapered("eaves", axis, [(DECK, 38.72), (DECK, 38.88)], 8)
    m.tapered("paint", axis, [(5.2, 38.85), (5.2, 40.12), (4.3, 40.5)], 8)
    m.tapered("tank", axis, [(TANK, 40.2), (TANK, 44.75)], 16)
    m.tapered("eaves", axis, [(TANK, 44.5), (EAVES, 44.68), (EAVES, 44.84), (4.4, 45.3)], 16)
    m.tapered("dome", axis, [(4.52, 45.05), (4.45, 45.9), (4.1, 46.8), (3.2, 47.55),
                             (1.9, 48.22), (0.9, 48.7), (0.72, 49.5)], 16)  # fmt: skip
    m.tapered("eaves", axis, [(0.7, 49.4), (0.95, 49.5), (0.95, 49.58), (0.7, 49.62)], 8)
    m.tapered("dome", axis, [(0.7, 49.55), (0.7, 50.65)], 8)
    m.tapered("eaves", axis, [(0.7, 50.5), (0.98, 50.66), (0.98, 50.74), (0.6, 50.8)], 8)
    m.tapered("dome", axis, [(0.6, 50.75), (0.57, 51.15), (0.4, 51.5), (0.14, 51.7), (0.12, 51.85),
                             (0.02, 52.3)], 8)  # fmt: skip
    for k in range(8):
        part = Front("lantern")
        _stud(part, "void", arched(0.1, 49.8, 50.25, 3), 0.0, 0.71)
        w.put(part, 45 * k, axis)
    for k in range(16):  # the brackets under the eaves
        part = Front("bracket")
        part.m.prism("dome", [(-4.4, 43.9), (-4.4, 44.6), (-4.92, 44.7)], "x", -0.05, 0.05)
        w.put(part, 22.5 * k + 11.25, axis)
    ladder = Front("ladder")
    for x in (-0.2, 0.2):
        ladder.m.rod("dome", (x, -5.12, 38.9), (x, -5.12, 46.5), 0.03, 0.03, 4)
        ladder.m.rod("dome", (x, -5.12, 46.5), (x, -3.2, 48.0), 0.03, 0.03, 4)
    for z in (41.2, 43.0, 44.8):
        hoop = ((-0.35, -5.2), (-0.3, -5.75), (0.3, -5.75), (0.35, -5.2))
        for p, q in pairwise(hoop):
            ladder.m.rod("dome", (*p, z), (*q, z), 0.02, 0.02, 3)
    w.put(ladder, 202.0, axis)


def build() -> Model:
    """The tower: x and y in metres from its axis, z in metres above the anchor."""
    w = Front("invercargill_water_tower")
    _solid(w)
    for turn in range(4):
        for part in (_ground_side(turn == 0), _arcade_side(), _tall_side()):
            w.put(part, 90 * turn, (0, 0))
    for turn in range(8):
        w.put(_octagon_face(turn % 2 == 1), 45 * turn, (0, 0))
        w.put(_balcony_face(), 45 * turn, (0, 0))
    return w.m.placed(TURN_DEG, (0, 0), GROUND)
