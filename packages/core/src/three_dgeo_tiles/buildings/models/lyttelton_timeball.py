# SPDX-License-Identifier: AGPL-3.0-or-later
"""Lyttelton Timeball Station, near Christchurch: the tower (Thomas Cane, 1876; it fell in the
earthquakes of 2011 and was built again by 2018).

The record beside this file (``lyttelton_timeball.json``) gives the sources, the rights and the
position.

The axis of the eight-sided tower is x = y = 0. Face 0, at -y, is the one with the grey doors,
where the rest of the station stood until 2011. The other faces follow anticlockwise. The
heights are those of the survey until the end, where they become metres above the anchor.

**Measured** in the open Canterbury LiDAR, flown here on 17 February 2021: the
position, the heights of the roof, the coping, the top of the ball and the arms.

**Measured from photographs:** the direction, the width of the tower, and all its openings and
stonework, in one photograph from 2020 (the east side) and one from 2009 (the west side). The
cameras' places were worked out together with the tower's sizes. The LiDAR points spread about
0.2 m past the edges, so they make the tower look wider than it is.

**Simplified or left out:** the pattern of the dark stones, the letters on the arms, the hood
over a low opening on the west side that trees hide in the photograph, the broken stones where
the old walls joined the tower, and the ruins round it.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, Section

TURN, DATUM = 122.4, 86.2
#: From the axis to the faces: the shaft, the head above its brackets, the coping, the foot.
SHAFT, HEAD, COPING, FOOT = 1.65, 1.85, 1.943, 1.885
#: Half a face of an octagon, as a share of the distance from its axis to the face.
EIGHTH = math.tan(math.pi / 8)
#: The top of the sloping foot, the head's lower edge, the coping's edge and the roof.
SLOPE, NECK, EDGE, ROOF = 87.82, 97.7, 98.97, 98.6
#: The middle of the lowered ball, its radius, the arms and the tip of the pole.
BALL, RADIUS, ARMS, TIP = 100.37, 0.756, 104.28, 105.88
#: Where the mast stands, and the direction of the arm that points north.
MAST, NORTH = (0.03, 0.14), 85.6 - TURN
#: One course of the corner stones.
COURSE = 0.247

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "scoria": ("#746c62", 0.97),
    "stone": ("#cfc6b1", 0.92),
    "niche": ("#aaa292", 0.95),
    "concrete": ("#a3a39c", 0.95),
    "shutter": ("#a2a6b5", 0.6),
    "green": ("#86ab92", 0.7),
    "trim": ("#4a4d50", 0.6),
    "roof": ("#8d8d88", 0.8),
    "ball": ("#5e1420", 0.45),
    "yellow": ("#dcc777", 0.5),
    "timber": ("#3a3430", 0.85),
    "iron": ("#2c2e30", 0.6),
}


def _ends(a: float, b: float) -> tuple[float, float]:
    """The left end and the right end."""
    return (min(a, b), max(a, b))


def _pointed(half: float, sill: float, spring: float, top: float) -> Section:
    """An opening with a pointed arch, anticlockwise."""
    side = [(half, spring), (half * 0.86, spring + (top - spring) * 0.5), (half * 0.52, spring + (top - spring) * 0.85)]  # noqa: E501  # fmt: skip
    return [(-half, sill), (half, sill), *side, (0.0, top), *((-u, z) for u, z in reversed(side))]


def _cheeks(f: Boarded, material: str, half: float, spring: float, top: float, z1: float, out: float, deep: float) -> None:  # noqa: E501  # fmt: skip
    """The wall above the spring of a pointed arch, in two halves."""
    curve = [p for p in _pointed(half, spring - 1, spring, top) if p[0] >= 0 and p[1] >= spring]
    for s in (-1, 1):
        f.on(material, [(s * half, z1), *((s * u, z) for u, z in curve), (0.0, z1)], 0.0, out, deep)


def _shaft_face(k: int) -> Boarded:
    """One face between the foot and the head: the corner stones, and what the face holds."""
    f, half = Boarded("shaft"), SHAFT * EIGHTH
    low = 95.4 if k == 0 else SLOPE
    for s in (-1, 1):
        f.strip("stone", *_ends(s * half, s * (half - 0.2)), low, NECK, SHAFT + 0.012)
        n = round((NECK - SLOPE) / COURSE)
        for i in range(n):
            z = SLOPE + i * COURSE
            if z < low or (i + (s > 0)) % 2 or (k == 7 and s > 0 and z < 95.2):
                continue
            f.strip("stone", *_ends(s * half, s * (half - 0.36)), z, z + COURSE - 0.012, SHAFT + 0.018)  # noqa: E501  # fmt: skip
    if k == 0:  # the concrete that closes the old way into the station
        f.band("concrete", -0.84, 0.84, 85.2, 95.37, SHAFT + 0.1, 0.4 - SHAFT)
        for a, b, z0, z1 in ((-0.52, 0.55, 87.05, 89.2), (-0.49, 0.54, 89.86, 91.94), (-0.49, 0.54, 92.7, 94.78)):  # noqa: E501  # fmt: skip
            f.strip("shutter", a, b, z0, z1, SHAFT + 0.13)
            f.band("trim", a - 0.03, b + 0.03, z1, z1 + 0.05, SHAFT + 0.17, -SHAFT)
            for j in range(1, 5):
                u = a + (b - a) * j / 5
                f.strip("trim", u - 0.012, u + 0.012, z0, z1, SHAFT + 0.135)
        f.strip("trim", -0.55, 0.6, 86.8, 87.03, SHAFT + 0.12)
        f.strip("stone", -0.56, 0.56, 95.6, 97.66, SHAFT + 0.02)
        f.flat("green", [(-0.38, 95.76), (0.38, 95.76), (0.38, 97.08), (0.3, 97.28), (-0.3, 97.28), (-0.38, 97.08)], 0.0, SHAFT + 0.03)  # noqa: E501  # fmt: skip
        for j in range(1, 6):
            f.strip("trim", -0.38 + 0.127 * j - 0.006, -0.38 + 0.127 * j + 0.006, 95.76, 97.26, SHAFT + 0.034)  # noqa: E501  # fmt: skip
    if k == 7:  # the end of that concrete, round the corner
        f.band("concrete", 0.4, half + 0.05, 85.2, 95.37, SHAFT + 0.09, 0.4 - SHAFT)
    if k == 1:  # the low window beside the pipe
        f.strip("stone", -0.56, 0.56, 87.6, 89.15, SHAFT + 0.02)
        f.strip("green", -0.38, 0.38, 87.8, 88.95, SHAFT + 0.03)
        f.m.rod("trim", (-0.5, -SHAFT - 0.09, 86.0), (-0.5, -SHAFT - 0.09, 95.2), 0.045, 0.045, 6)
        f.m.rod("trim", (-0.5, -SHAFT - 0.09, 95.2), (-0.5, -SHAFT - 0.13, 97.75), 0.045, 0.045, 6)
    return f


def _niche_face() -> Boarded:
    """The face to the harbour, with four blind windows 0.15 m deep."""
    f, half, w = Boarded("niches"), SHAFT * EIGHTH, 0.36
    sets = ((88.16, 89.24, 89.7), (90.87, 91.97, 92.44), (93.62, 94.66, 95.1), (95.95, 97.02, 97.5))
    f.band("niche", -half, half, SLOPE - 0.3, NECK + 0.3, SHAFT - 0.15, 0.5 - SHAFT)
    for s in (-1, 1):  # the walls beside the windows
        f.on("stone", [(s * w, SLOPE - 0.3), (s * (half + 0.062), SLOPE - 0.3), (s * (half + 0.062), NECK + 0.3), (s * w, NECK + 0.3)], 0.0, SHAFT, 0.2)  # noqa: E501  # fmt: skip
    f.band("stone", -w, w, SLOPE - 0.3, sets[0][0], SHAFT, 0.2 - SHAFT)
    for i, (_, spring, top) in enumerate(sets):
        above = sets[i + 1][0] if i < 3 else NECK + 0.3
        _cheeks(f, "stone", w, spring, top, top + 0.12, SHAFT, 0.2)
        f.band("stone", -w, w, top + 0.12, above, SHAFT, 0.2 - SHAFT)
        if i < 3:
            f.strip("scoria", -half + 0.16, half - 0.16, top + 0.2, above - 0.12, SHAFT + 0.01)
    f.strip("scoria", -half + 0.16, half - 0.16, SLOPE + 0.03, 88.1, SHAFT + 0.01)
    return f


def _head_face() -> Boarded:
    """One face of the head: the brackets, the small arches between them and the stone above."""
    f, half = Boarded("head"), HEAD * EIGHTH
    back = 0.3 - SHAFT
    f.band("stone", -half, half, 98.22, EDGE - 0.02, HEAD, back)
    f.strip("scoria", -half + 0.17, half - 0.17, 98.4, EDGE - 0.03, HEAD + 0.012, 0.2 - HEAD)
    for s in (-1, 1):
        f.strip(
            "scoria",
            *_ends(s * (half - 0.05), s * (half - 0.18)),
            98.68,
            98.8,
            HEAD + 0.01,
            0.2 - HEAD,
        )
        # an arch 0.44 m wide, whose back is the shaft
        for a, b, c in ((s * 0.12, s * 0.12, s * 0.34), (s * 0.56, s * 0.56, s * 0.34)):
            f.on("stone", [(a, 98.23), (b, 98.05), ((b + c) / 2, 98.17), (c, 98.23)], 0.0, HEAD, 0.4)  # noqa: E501  # fmt: skip
    for a, b in ((-half, -0.56), (-0.12, 0.12), (0.56, half)):
        f.band("stone", a, b, 97.86, 98.23, HEAD, back)
        f.strip("niche", a, b, 97.86, 97.89, HEAD + 0.008)
        f.m.prism("stone", [(back, 97.86), (-HEAD, 97.86), (-HEAD + 0.03, 97.77), (-HEAD + 0.1, 97.7), (-SHAFT, 97.66), (back, 97.66)], "x", a, b)  # noqa: E501  # fmt: skip
    f.strip("stone", -SHAFT * EIGHTH, SHAFT * EIGHTH, 97.62, 98.24, SHAFT + 0.02)
    return f


def _ball(w: Boarded) -> None:
    """The ball at the foot of the mast, the mast, the arms, the vane and the stays."""
    x, y = MAST
    m = Model("ball")
    rows = [-62, -36, -9, 9, 36, 62]
    ring = [(RADIUS * math.cos(math.radians(a)), BALL + RADIUS * math.sin(math.radians(a))) for a in rows]  # noqa: E501  # fmt: skip
    m.turned("ball", ring[:3], 16)
    m.turned("yellow", ring[2:4], 16)
    m.turned("ball", ring[3:], 16)
    m.turned("roof", [(0.3, ROOF - 0.1), (0.3, 99.75)], 12)
    m.tapered("timber", (0, 0), [(0.13, 99.8), (0.13, ARMS - 0.12), (0.1, ARMS + 0.14)])
    m.turned("iron", [(0.12, ARMS + 0.14), (0.12, ARMS + 0.2), (0.045, ARMS + 0.26), (0.04, 105.1), (0.085, 105.13), (0.04, 105.18), (0.025, TIP - 0.06), (0.04, TIP - 0.03), (0.0, TIP)], 8)  # noqa: E501  # fmt: skip
    vane = Boarded("vane")
    vane.box("iron", -0.62, 0.62, -0.013, 0.013, 105.49, 105.515)
    vane.on("iron", [(0.55, 105.42), (0.78, 105.5), (0.55, 105.58)], 0.0, 0.01, 0.02)
    vane.on("iron", [(-0.8, 105.36), (-0.45, 105.4), (-0.4, 105.5), (-0.45, 105.6), (-0.8, 105.64), (-0.72, 105.5)], 0.0, 0.01, 0.02)  # noqa: E501  # fmt: skip
    m.solids += vane.m.placed(115, (0, 0)).solids
    arm = Boarded("arm")
    for s in (-1, 1):
        arm.on("timber", [(s * 0.1, ARMS - 0.1), (s * 0.93, ARMS - 0.1), (s * 1.046, ARMS), (s * 0.93, ARMS + 0.1), (s * 0.1, ARMS + 0.1)], 0.0, 0.04, 0.08)  # noqa: E501  # fmt: skip
        arm.m.rod("iron", (s * 1.03, 0, ARMS), (s * 1.24, 0, ARMS), 0.015, 0.015, 4)
        arm.on("iron", [(s * 1.24, ARMS - 0.11), (s * 1.4, ARMS - 0.11), (s * 1.4, ARMS + 0.11), (s * 1.24, ARMS + 0.11)], 0.0, 0.006, 0.012)  # noqa: E501  # fmt: skip
    for turn in (0, 90):
        m.solids += arm.m.placed(NORTH + turn, (0, 0)).solids
    w.put_model(m, 0, MAST)
    for k in range(4):
        angle = math.radians(NORTH + 90 * k)
        east, north = math.cos(angle), math.sin(angle)
        # the brackets on the head that hold the stays
        for z in (98.75, 98.4):
            w.m.rod(
                "iron",
                (1.8 * east, 1.8 * north, z),
                (2.33 * east, 2.33 * north, 98.77),
                0.02,
                0.02,
                4,
            )
        w.m.rod("iron", (2.32 * east, 2.32 * north, 98.77), (x + 0.8 * east, y + 0.8 * north, ARMS - 0.1), 0.01, 0.01, 4)  # noqa: E501  # fmt: skip


def _octagon(apothem: float) -> Section:
    r = apothem / math.cos(math.pi / 8)
    return [(r * math.cos(math.pi * (2 * k + 1) / 8), r * math.sin(math.pi * (2 * k + 1) / 8)) for k in range(8)]  # noqa: E501  # fmt: skip


def _foot(w: Boarded) -> None:
    """The wider foot with its sloping top. It ends at the concrete under the doors."""

    def plan(apothem: float) -> Section:
        side = apothem * EIGHTH + apothem - 1.7
        return [(side * (1 if x > 0 else -1), -1.7) if y < -1.7 and abs(x) < 1 else (x, y) for x, y in _octagon(apothem)]  # noqa: E501  # fmt: skip

    w.upright("scoria", plan(FOOT), 85.2, 87.53)
    low, high = plan(FOOT + 0.02), _octagon(SHAFT)
    v = [(x, y, z) for shape, z in ((low, 87.5), (low, 87.57), (high, SLOPE)) for x, y in shape]
    tris = [(0, k + 1, k) for k in range(1, 7)] + [(16, 16 + k, 17 + k) for k in range(1, 7)]
    for row in (0, 8):
        for k in range(8):
            i, j = row + k, row + (k + 1) % 8
            tris += [(i, j, j + 8), (i, j + 8, i + 8)]
    w.m.add("stone", v, tris)
    half = FOOT * EIGHTH
    for face in range(1, 8):
        part = Boarded("foot")
        for s in (-1, 1):
            if (face, s) in ((1, -1), (7, 1)):
                continue
            for i in range(4):
                reach = 0.38 if (i + (s > 0)) % 2 else 0.2
                part.strip("stone", *_ends(s * half, s * (half - reach)), 86.2 + 0.32 * i, 86.52 + 0.32 * i, FOOT + 0.012)  # noqa: E501  # fmt: skip
        w.put(part, 45.0 * face, (0, 0))


def build() -> Model:
    """The tower: x and y in metres from its axis, z in metres above the anchor."""
    w = Boarded("lyttelton_timeball")
    # the shaft's face to the harbour, at -x, stands 0.16 m back behind its blind windows
    plan = _octagon(SHAFT)
    n = (-1.0, 0.0)
    cut = [k for k, (x, y) in enumerate(plan) if abs(x * n[0] + y * n[1] - SHAFT) < 1e-6]
    first, last = cut if cut[1] == cut[0] + 1 else (cut[1], cut[0])
    for k, other in ((first, plan[first - 1]), (last, plan[(last + 1) % 8])):
        x, y = plan[k]
        d = (other[0] - x, other[1] - y)
        t = -0.16 / (d[0] * n[0] + d[1] * n[1])
        plan[k] = (x + t * d[0], y + t * d[1])
    w.upright("scoria", plan, 85.2, NECK + 0.3)
    _foot(w)
    w.m.tapered("roof", (0, 0), [(1.7, 98.2), (1.7, ROOF - 0.05), (0.3, ROOF + 0.12)], 8)
    grow = 1 / math.cos(math.pi / 8)
    ring = Model("coping")
    ring.ring("stone", [(r * grow, z) for r, z in ((1.5, 98.3), (1.83, 98.3), (1.83, 98.9), (COPING, 98.92), (COPING, EDGE), (1.86, 99.06), (1.86, 99.2), (1.79, 99.29), (1.6, 99.3), (1.5, 99.24))], 8)  # noqa: E501  # fmt: skip
    w.put_model(ring, 22.5, (0, 0))
    for k in range(8):
        turn = 45.0 * k
        w.put(_niche_face() if k == 6 else _shaft_face(k), turn, (0, 0))
        w.put(_head_face(), turn, (0, 0))
    _ball(w)
    return w.m.placed(TURN, (0, 0), DATUM)
