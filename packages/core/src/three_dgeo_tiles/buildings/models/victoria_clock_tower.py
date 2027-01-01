# SPDX-License-Identifier: AGPL-3.0-or-later
"""Victoria Clock Tower, Christchurch (iron tower by B. W. Mountfort, 1859; stone base by
Strouts and Ballantyne, 1897; moved to Victoria Street in 1930).

The record beside this file (``victoria_clock_tower.json``) gives the sources, the rights and
the position.

The tower has four like sides, so one side is built and turned, and most of each stage above
the gallery is one of eight like faces. The axis is x = y = 0, x runs roughly east, and the
heights are those of the survey less 6.7 m until the end, where they become metres above the
anchor.

**Measured** in the open 2020 Canterbury LiDAR: the position and direction, the ledges, the
buttresses, the roofs, the spire and the height.

**Measured from photographs:** the arches, the string course, the windows, the clock faces and
the louvres, mostly in one photograph of the west side. The camera's place was worked out from
points that LiDAR also measured.

**Simplified or left out:** the lettering, the carving, the twist of the iron columns, most of
the iron leaves, and the seat or fountain between the arches. The clocks show an arbitrary time.
The south side is a copy of the north side.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import pointed
from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: Anticlockwise from east to the x axis.
TURN_DEG = 2.5
#: The paving under the tower, which is the anchor's height, and the foot below it.
PAVING, FOOT = 0.4, -1.0
#: The stone walls: how far their faces stand from the axis, and the top of the open arches.
WALL, INNER, CROWN = 1.83, 1.05, 4.2
#: The arches: half the opening, its rise and the height where it springs.
OPEN, RISE, SPRING = 0.96, 0.86, 2.43
#: The iron stage's glass, the clock's panel, the octagon and the lantern: axis to face.
GLASS, PANEL, OCTAGON, LANTERN = 1.4, 1.42, 1.1, 0.55
#: The middle of the clock face.
DIAL = 11.53
#: Half a face of an octagon, as a share of the distance from its axis to the face.
EIGHTH = math.tan(math.pi / 8)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#56433d", 0.95),
    "trim": ("#d6cdb8", 0.88),
    "coping": ("#857a6c", 0.95),
    "plinth": ("#3e3b3a", 0.95),
    "iron": ("#3f2d2a", 0.6),
    "red": ("#7c4034", 0.6),
    "gilt": ("#c2a45a", 0.4),
    "cream": ("#c9c0a1", 0.7),
    "roof": ("#66696c", 0.6),
    "glass": ("#3d4237", 0.3),
    "amber": ("#84672a", 0.3),
    "green": ("#46694a", 0.3),
    "violet": ("#4c3d52", 0.3),
    "dial": ("#ebe8e0", 0.6),
    "ink": ("#222225", 0.6),
    "void": ("#1f1e20", 0.95),
}


def _ribbon(part: Front, material: str, outer: Section, inner: Section, at: float, out: float, deep: float) -> None:  # noqa: E501  # fmt: skip
    """The strip between two lines of as many points, ``deep`` thick, its face at ``out``."""
    n = len(outer)
    front = [(at + u, -out, z) for line in (outer, inner) for u, z in line]
    verts = front + [(x, y + deep, z) for x, y, z in front]
    tris: list[tuple[int, int, int]] = []
    for k in range(n - 1):
        a, b, c, d = k, k + 1, n + k + 1, n + k
        e = 2 * n
        tris += [(a, c, d), (a, b, c), (e + a, e + d, e + c), (e + a, e + c, e + b)]
        tris += [(a, e + b, b), (a, e + a, e + b), (d, c, e + c), (d, e + c, e + d)]
    for a, d, turn in ((0, n, False), (n - 1, 2 * n - 1, True)):
        ends = [(a, 2 * n + a, 2 * n + d), (a, 2 * n + d, d)]
        tris += ends if turn else [(i, k, j) for i, j, k in ends]
    part.m.add(material, verts, tris)


def _curve(half: float, rise: float, spring: float, steps: int = 4) -> Section:
    """The right half of a low pointed arch, from its foot to its top: a flat curve that stands
    out from the straight line by a seventh of its length."""
    line = []
    for k in range(steps + 1):
        s = k / steps
        out = 4 * s * (1 - s) / 7
        line.append((half * (1 - s) + rise * out, spring + rise * s + half * out))
    return line


def _arched(half: float, rise: float, spring: float, foot: float, steps: int = 4) -> Section:
    """A pointed arch as a line from its right foot over the top to its left foot."""
    feet = [(half, foot)] if foot < spring else []
    points = [*feet, *_curve(half, rise, spring, steps)]
    return [*points, *[(-y, z) for y, z in reversed(points[:-1])]]


def _bud(m: Model, x: float, y: float, z: float, size: float) -> None:
    """A small gilt knob or leaf, with eight faces."""
    around = [(x + size, y, z), (x, y + size, z), (x - size, y, z), (x, y - size, z)]
    tris = [(k, (k + 1) % 4, 4) for k in range(4)] + [((k + 1) % 4, k, 5) for k in range(4)]
    m.add("gilt", [*around, (x, y, z + size), (x, y, z - size)], tris)


def _base(plaque: bool) -> Front:
    """One side of the stone base, with half of each corner."""
    f = Front("base")
    head = _curve(OPEN, RISE, SPRING)
    for side in (-1, 1):  # the wall over the arch, in two halves
        half = [(side * y, z) for y, z in [(OPEN, CROWN), *head, (0.0, CROWN)]]
        f.on("stone", half, 0.0, WALL, WALL - INNER)
    # the mouldings round it: half, rise and spring of the outer and the inner edge
    rings = (((1.5, 1.13, 2.78), (1.37, 1.02, 2.68), 2.6, 0.13),
             ((1.37, 1.1, 2.55), (1.17, 0.98, 2.48), 1.2, 0.08),
             ((1.17, 0.98, 2.48), (OPEN, RISE, SPRING), 1.2, 0.03))  # fmt: skip
    for outer, inner, foot, over in rings:
        _ribbon(f, "trim", _arched(*outer, foot), _arched(*inner, foot), 0.0, WALL + over, 0.3)
    for side in (-1, 1):
        a, b = (1.3, 1.9) if side > 0 else (-1.9, -1.3)
        f.band("trim", a, b, 2.42, 2.56, WALL + 0.06, 0.1 - WALL)
        a, b = (0.92, 1.95) if side > 0 else (-1.95, -0.92)
        f.m.prism("trim", [(-WALL - 0.13, 0.95), (-WALL - 0.13, 1.08), (-WALL - 0.02, 1.3),
                           (-WALL + 0.3, 1.3), (-WALL + 0.3, 0.95)], "x", a, b)  # fmt: skip
        f.on("trim", rect(0.13, CROWN - 0.1, 6.45), side * 1.7, WALL + 0.02)
        for z in (4.12, 4.62, 5.45, 6.0):  # corner stones
            f.on("trim", rect(0.12, z, z + 0.26), side * 1.46, WALL + 0.02)
        a, b = (0.68, 1.93) if side > 0 else (-1.93, -0.68)
        f.band("trim", a, b, 4.86, 4.98, WALL + 0.09, 0.3 - WALL)
        f.on("trim", rect(0.06, 4.86, 5.4), side * 0.74, WALL + 0.09)
        if not plaque:
            shield = [(0.0, 4.32), (0.17, 4.42), (0.17, 4.86), (-0.17, 4.86), (-0.17, 4.42)]
            f.on("trim", shield, side * 0.86, WALL + 0.05)
    f.band("trim", -0.8, 0.8, 5.3, 5.42, WALL + 0.09, 0.3 - WALL)
    if plaque:
        f.on("dial", rect(0.6, 4.5, 5.26), 0.0, WALL + 0.05)
    return f


def _corner() -> Front:
    """A corner of the base, seen along its diagonal: the buttress and the little column."""
    f, half = Front("corner"), 0.235
    for low, out, front, back, inner in ((FOOT, 3.0, 1.95, 2.45, 2.72), (2.45, 2.72, 3.45, 3.95, 2.3)):  # noqa: E501  # fmt: skip
        f.m.prism("trim", [(-2.0, low), (-out, low), (-out, front), (-inner, back), (-2.0, back)],
                  "x", -half, half)  # fmt: skip
        f.m.prism("trim", [(-out - 0.06, front - 0.06), (-out - 0.06, front + 0.04),
                           (-inner, back + 0.1), (-inner, back - 0.03)], "x", -half - 0.05,
                  half + 0.05)  # fmt: skip
        f.on("stone", rect(0.08, front - 0.62, front - 0.46), 0.0, out + 0.015)
    f.band("trim", -half - 0.07, half + 0.07, 2.42, 2.56, 2.8, -2.0)
    f.band("plinth", -half - 0.09, half + 0.09, FOOT, 0.95, 3.13, -2.0)
    f.m.prism("trim", [(-3.13, 0.95), (-3.13, 1.08), (-3.0, 1.28), (-2.0, 1.28), (-2.0, 0.95)],
              "x", -half - 0.09, half + 0.09)  # fmt: skip
    place = (0.0, -1.83 * math.sqrt(2) + 0.02)
    f.m.tapered("trim", place, [(0.15, 4.05), (0.15, 4.2), (0.09, 4.28), (0.09, 5.86),
                                (0.17, 6.0), (0.17, 6.08)], 5)  # fmt: skip
    f.m.tapered("trim", place, [(0.15, 4.84), (0.15, 5.0)], 5)
    return f


def _windows() -> Front:
    """One side of the iron stage: three windows of coloured glass."""
    f = Front("windows")
    f.on("glass", rect(1.42, 7.95, 10.2), 0.0, GLASS)
    f.on("iron", rect(1.5, 7.66, 8.0), 0.0, GLASS + 0.1)
    for k in range(6):  # the lattice below the windows
        lozenge = [(0.0, 7.73), (0.13, 7.85), (0.0, 7.97), (-0.13, 7.85)]
        f.on("ink", lozenge, -1.2 + 0.48 * k, GLASS + 0.12)
    for n, at in enumerate((-1.01, 0.0, 1.01)):
        for k, tint in enumerate(("amber", "green", "violet", "green", "amber", "green")):
            row, col = divmod((7 * k + 5 * n + 1) % 18, 3)
            z = 8.13 + 0.3 * row
            f.on(tint, rect(0.12, z, z + 0.28), at + 0.25 * (col - 1), GLASS + 0.01)
        for u in (-0.125, 0.125):
            f.on("dial", rect(0.012, 8.1, 9.85), at + u, GLASS + 0.02)
        for k in range(1, 6):
            f.on("dial", rect(0.37, 8.1 + 0.3 * k, 8.125 + 0.3 * k), at, GLASS + 0.02)
        f.on("cream", rect(0.4, 8.05, 8.11), at, GLASS + 0.06)
        _ribbon(f, "red", _arched(0.44, 0.6, 9.52, 9.52, 2), _arched(0.35, 0.47, 9.52, 9.52, 2), at,
                GLASS + 0.12, 0.12)  # fmt: skip
        for side in (-1, 1):  # the wall beside the arch's head
            curve = [(side * y, z) for y, z in _curve(0.44, 0.6, 9.52, 2)]
            f.on("iron", [(side * 0.51, 10.22), (side * 0.51, 9.52), *curve, (0.0, 10.22)], at,
                 GLASS + 0.06)  # fmt: skip
    for at in (-0.505, 0.505):
        f.m.tapered("iron", (at, -GLASS - 0.06), [(0.11, 8.0), (0.11, 8.12), (0.055, 8.2),
                                                  (0.055, 9.35), (0.12, 9.48), (0.12, 9.6)])  # fmt: skip  # noqa: E501
        f.on("cream", rect(0.07, 9.62, 10.12), at, GLASS + 0.12)
    f.m.prism("iron", [(-1.6, 10.2), (-1.66, 10.26), (-1.5, 10.42), (-1.5, 10.6), (-1.3, 10.6),
                       (-1.3, 10.2)], "x", -1.6, 1.6)  # fmt: skip
    return f


def _clock() -> Front:
    """One side of the clock stage."""
    f = Front("clock")
    f.on("cream", rect(1.4, 10.6, 12.75), 0.0, PANEL)
    ring = [(1.24 * math.cos(math.pi * k / 10), 1.18 * math.sin(math.pi * k / 10)) for k in range(11)]  # noqa: E501  # fmt: skip
    _ribbon(f, "iron", [(u * 1.1, DIAL + z * 1.04) for u, z in ring],
            [(u, DIAL + z) for u, z in ring], 0.0, PANEL + 0.1, 0.15)  # fmt: skip
    for side in (-1, 1):  # the gilt corners over the arch
        curve = [(side * u * 1.1, DIAL + z * 1.04) for u, z in ring[1:5]]
        f.on("gilt", [(side * 1.38, 12.74), (side * 1.38, curve[0][1]), *curve,
                      (curve[-1][0], 12.74)], 0.0, PANEL + 0.07)  # fmt: skip
        hole = [(side * 1.33, 12.69), (side * 1.33, 12.38), (side * 0.93, 12.69)]
        f.on("iron", hole, 0.0, PANEL + 0.08, 0.05)
    for material, size, over in (("gilt", 1.05, 0.13), ("cream", 0.97, 0.15), ("red", 0.8, 0.16), ("dial", 0.76, 0.17)):  # noqa: E501  # fmt: skip
        circle = [(size * math.cos(math.pi * k / 8), DIAL + size * math.sin(math.pi * k / 8))
                  for k in range(16)]  # fmt: skip
        f.on(material, circle, 0.0, PANEL + over)
    turned = [(math.sin(math.pi * k / 6), math.cos(math.pi * k / 6)) for k in range(12)]
    marks = [(s, c, 0.55, 0.69, 0.028) for s, c in turned]
    for angle, long, wide in ((-54.0, 0.62, 0.025), (57.0, 0.42, 0.035)):  # ten to two
        s, c = math.sin(math.radians(angle)), math.cos(math.radians(angle))
        marks.append((s, c, -0.12, long, wide))
    for s, c, near, far, wide in marks:
        corners = ((near, -wide), (far, -wide), (far, wide), (near, wide))
        f.on("ink", [(r * s + t * c, DIAL + r * c - t * s) for r, t in corners], 0.0,
             PANEL + 0.185)  # fmt: skip
    f.on("iron", rect(1.45, 12.72, 12.8), 0.0, PANEL + 0.12)
    return f


def _gallery() -> Front:
    """One side of the gallery's railing, with the iron flowers along it."""
    f, line = Front("gallery"), -1.56
    for z in (13.06, 13.68):
        f.box("iron", -1.56, 1.56, line - 0.015, line + 0.015, z, z + 0.035)
    for k in range(9):
        x = -1.28 + 0.32 * k
        f.m.tapered("iron", (x, line), [(0.012, 12.9), (0.012, 13.75)], 3)
        _bud(f.m, x, line - 0.02, 13.8, 0.075)
        _bud(f.m, x + 0.16 * (-1) ** k, line - 0.03, 13.28 + 0.2 * (k % 2), 0.075)
    return f


def _post() -> Front:
    """A corner of the iron stages, seen along its diagonal."""
    f, root = Front("post"), math.sqrt(2)
    y = -1.56 * root
    f.m.rod("iron", (0.0, y, 12.9), (0.0, y, 15.1), 0.03, 0.018, 5)
    for z, size in ((15.15, 0.1), (14.55, 0.07), (13.95, 0.07)):
        _bud(f.m, 0.0, y, z, size)
    for side in (-1, 1):
        f.m.rod("iron", (0.0, y, 14.2), (side * 0.17, y, 14.75), 0.012, 0.012, 3)
        _bud(f.m, side * 0.17, y, 14.8, 0.08)
        f.m.rod("iron", (0.0, y, 13.7), (side * 0.24, y - 0.08, 14.0), 0.014, 0.014, 3)
        _bud(f.m, side * 0.24, y - 0.08, 14.05, 0.06)
    f.m.tapered("red", (0.0, -1.32 * root), [(0.05, 12.9), (0.05, 14.35), (0.02, 14.6)])
    _bud(f.m, 0.0, -1.32 * root, 14.65, 0.06)
    strut = [(-1.32 * root, 13.82), (-1.32 * root, 13.9), (-1.12, 14.35), (-1.12, 14.27)]
    f.m.prism("red", strut, "x", -0.03, 0.03)  # to the louvres
    return f


def _louvres() -> Front:
    """One of the eight faces of the louvred stage, and the corner on its right."""
    f, wide = Front("louvres"), OCTAGON * EIGHTH
    f.on("void", rect(wide - 0.02, 13.0, 15.25), 0.0, OCTAGON - 0.05, 0.3)
    f.on("cream", rect(wide, 12.9, 13.9), 0.0, OCTAGON, 0.2)
    for k in range(5):
        z = 14.0 + 0.23 * k
        y = 0.08 - OCTAGON
        slat = [(-OCTAGON, z), (-OCTAGON, z + 0.09), (y, z + 0.13), (y, z + 0.04)]
        f.m.prism("cream", slat, "x", 0.07 - wide, wide - 0.07)
    for at in (0.045 - wide, wide - 0.045):
        f.on("cream", rect(0.045, 13.9, 15.25), at, OCTAGON, 0.2)
    corner = (OCTAGON + 0.06) / math.cos(math.pi / 8)
    x, y = corner * math.sin(math.pi / 8), -corner * math.cos(math.pi / 8)
    f.m.tapered("red", (x, y), [(0.045, 12.9), (0.045, 14.9), (0.03, 15.25)])
    _bud(f.m, 1.18 * x, 1.18 * y, 15.32, 0.08)
    return f


def _lucarne() -> Front:
    """A little gable on the lower roof, with its finial."""
    f = Front("lucarne")
    outline = [(-0.22, 15.45), (0.22, 15.45), (0.22, 15.75), (0.0, 16.22), (-0.22, 15.75)]
    f.on("roof", outline, 0.0, 1.1, 0.5)
    edge = [(0.25, 15.45), (0.25, 15.76), (0.0, 16.28), (-0.25, 15.76), (-0.25, 15.45)]
    inner = [(0.18, 15.45), (0.18, 15.73), (0.0, 16.11), (-0.18, 15.73), (-0.18, 15.45)]
    _ribbon(f, "cream", edge, inner, 0.0, 1.13, 0.1)
    f.on("void", pointed(0.11, 0.2, 15.72, 15.55, 2), 0.0, 1.11, 0.1)
    f.m.rod("iron", (0.0, -1.08, 16.2), (0.0, -1.08, 16.72), 0.018, 0.012, 4)
    for x, z in ((0.0, 16.76), (-0.09, 16.48), (0.09, 16.48)):
        _bud(f.m, x, -1.08, z, 0.05)
    return f


def _lantern() -> Front:
    """One of the eight faces of the lantern, with its gable and the spire's ornaments."""
    f, wide = Front("lantern"), LANTERN * EIGHTH
    light = pointed(0.145, 0.24, 17.45, 16.62, 2)
    f.on("cream", pointed(0.185, 0.3, 17.45, 16.58, 2), 0.0, LANTERN + 0.01, 0.1)
    f.on("void", light, 0.0, LANTERN + 0.02, 0.1)
    for k in range(3):
        z = 16.66 + 0.3 * k
        for s in (-1, 1):
            bar = [(-0.14 * s, z), (-0.1 * s, z), (0.14 * s, z + 0.27), (0.1 * s, z + 0.27)]
            f.on("dial", bar, 0.0, LANTERN + 0.03, 0.03)
    f.on("roof", [(-wide, 17.4), (wide, 17.4), (0.0, 18.2)], 0.0, LANTERN + 0.02, 0.35)
    _ribbon(f, "cream", [(wide + 0.03, 17.38), (0.0, 18.28), (-wide - 0.03, 17.38)],
            [(wide - 0.05, 17.38), (0.0, 18.08), (0.05 - wide, 17.38)], 0.0, LANTERN + 0.07,
            0.08)  # fmt: skip
    f.on("red", [(-0.1, 17.72), (0.1, 17.72), (0.0, 18.06)], 0.0, LANTERN + 0.035, 0.05)
    f.m.tapered("iron", (0.0, -0.58), [(0.014, 18.2), (0.01, 18.5)], 3)
    _bud(f.m, 0.0, -0.58, 18.54, 0.05)
    return f


def _crockets() -> Front:
    """The gilt knobs up one ridge of the spire."""
    f = Front("crockets")
    for z in (18.55, 18.95, 19.35):
        _bud(f.m, 0.0, -(0.06 + 0.31 * (19.68 - z)) / math.cos(math.pi / 8) - 0.05, z, 0.05)
    return f


def _solid(w: Front) -> None:
    """The parts that go all the way round."""
    m, axis = w.m, (0.0, 0.0)
    for x in (-1, 1):
        for y in (-1, 1):
            a, b = sorted((x * OPEN, x * WALL)), sorted((y * OPEN, y * WALL))
            w.box("stone", a[0], a[1], b[0], b[1], FOOT, CROWN)
            a, b = sorted((x * 0.92, x * 1.95)), sorted((y * 0.92, y * 1.95))
            w.box("plinth", a[0], a[1], b[0], b[1], FOOT, 0.95)
            m.tapered("trim", (x * 1.72, y * 1.72), [(0.15, 6.9), (0.15, 7.3)])
            m.tapered("coping", (x * 1.68, y * 1.68), [(0.2, 7.3), (0.2, 7.56), (0.15, 7.68)])
            for low, high, size, material in ((7.6, 10.22, 0.1, "red"), (10.55, 12.75, 0.1, "iron")):  # noqa: E501  # fmt: skip
                place = (x * 1.5, y * 1.5)
                rows = [(0.16, low), (0.16, low + 0.35), (size, low + 0.5), (size, high - 0.35),
                        (0.15, high - 0.2), (0.15, high)]  # fmt: skip
                m.tapered(material, place, rows)
    m.tapered("stone", axis, [(WALL, CROWN), (WALL, 6.45)])
    m.tapered("trim", axis, [(1.96, 6.42), (1.96, 6.54), (2.06, 6.72), (2.14, 6.76), (2.14, 6.83),
                             (1.8, 6.95)])  # fmt: skip
    m.tapered("stone", axis, [(1.78, 6.9), (1.78, 7.32)])
    m.tapered("trim", axis, [(1.78, 7.32), (1.78, 7.52), (1.55, 7.68)])
    m.tapered("iron", axis, [(1.3, 7.6), (1.3, 12.8)])
    m.tapered("iron", axis, [(1.58, 12.74), (1.72, 12.86), (1.72, 12.93)])
    m.tapered("roof", axis, [(1.26, 15.16), (1.26, 15.24), (0.55, 16.62)], 8)
    m.tapered("cream", axis, [(1.17, 15.06), (1.17, 15.15)], 8)
    m.tapered("red", axis, [(LANTERN, 16.4), (LANTERN, 17.5)], 8)
    m.tapered("roof", axis, [(0.56, 17.5), (0.56, 18.05), (0.06, 19.68)], 8)
    m.rod("iron", (0.0, 0.0, 19.6), (0.0, 0.0, 22.75), 0.035, 0.018, 6)
    for z, size in ((19.72, 0.07), (20.3, 0.07), (20.75, 0.05), (22.8, 0.09)):
        _bud(m, 0.0, 0.0, z, size)
    for k in range(4):
        angle = math.pi / 2 * k
        c, s = math.cos(angle), math.sin(angle)
        m.rod("iron", (0.0, 0.0, 20.95), (0.24 * c, 0.24 * s, 21.3), 0.014, 0.014, 3)
        _bud(m, 0.24 * c, 0.24 * s, 21.33, 0.07)
        _bud(m, 0.13 * c, 0.13 * s, 22.4, 0.07)


def build() -> Model:
    """The clock tower: x and y in metres from its axis, z in metres above the anchor."""
    w = Front("victoria_clock_tower")
    _solid(w)
    for turn in range(4):
        for part in (_base(turn % 2 == 1), _windows(), _clock(), _gallery(), _lucarne()):
            w.put(part, 90 * turn, (0, 0))
        for part in (_corner(), _post()):
            w.put(part, 90 * turn + 45, (0, 0))
    for turn in range(8):
        for part in (_louvres(), _lantern()):
            w.put(part, 45 * turn, (0, 0))
        w.put(_crockets(), 45 * turn + 22.5, (0, 0))
    return w.m.placed(TURN_DEG, (0, 0), PAVING)
