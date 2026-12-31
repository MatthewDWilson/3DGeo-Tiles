# SPDX-License-Identifier: AGPL-3.0-or-later
"""ChristChurch Cathedral, Christchurch, as it stood before the earthquakes of 2011
(G. G. Scott, B. W. Mountfort and others, built from 1864 to 1904).

**The cathedral doesn't look like this today.** The tower and spire fell on 22 February 2011,
the west front followed, and the repairs aren't finished. The record beside this file
(``christchurch_cathedral_before_2011.json``) says so, and gives the sources and the rights.

Built in the church's own axes and turned at the end: x runs along the nave from the west front
(-24.9) to the apse (38), y across it to the north from under the nave's ridge. The anchor is
the point where the ridges of the nave and the transepts cross. Heights are metres above the
ground at the church.

**Measured** in the open LiDAR surveys of 2015 and 2020: every roof that still stood then, which
is the nave, aisles, transepts, chancel, apse and the two side porches, and the turret at the
south-east.

**Measured from photographs:** the west front, the west porch, the tower and the spire. The
places of seven cameras were worked out together from points that LiDAR also measured and points
that several photographs share. The spire's height is the documented 63 m; the photographs alone
give about 61.6 m and fit 63 m equally well.

**Simplified:** window tracery, carvings, the holes in the spire and the slate pattern. The
windows of the apse, the chancel and the lower transepts are a guess, because no open
photograph shows them.

**Left out,** because their designs may still be in copyright: the vestries and chapter room of
1962 (Paul Pascoe), two low, flat-roofed blocks at the east end, and the visitors' centre of
1994. ``christchurch_cathedral_2024`` is the same building after the earthquakes, and shares the
parts that still stand.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import Church, disc
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Walls, rect, span

#: Where the ridges of nave and transepts cross: the anchor, which is still there.
CROSS = (14.45, 0.0)
#: Anticlockwise from east to the x axis.
TURN_DEG = 0.2
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0
RIDGE, EAVE, HALF = 22.38, 14.65, 5.7
#: The outside of the west front, of the transepts' west and east walls, and the apse's centre.
WEST, ARM_W, ARM_E, APSE = -24.9, 8.8, 20.1, 32.3
#: The spire's axis and half the width of the tower's walls.
TOWER, TOWER_HALF = (-23.15, 15.55), 3.95
#: The buttresses between the nave's six bays, 5.2 m apart.
PIERS = (-17.3, -12.1, -6.9, -1.7, 3.5)
BAYS = (-20.45, -14.7, -9.5, -4.3, 0.9, 6.1)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#77746f", 0.95),
    "trim": ("#cdc4b0", 0.9),
    "spire": ("#938d80", 0.92),
    "slate": ("#5f666d", 0.8),
    "pale slate": ("#8d969b", 0.8),
    "copper": ("#7cc0a8", 0.6),
    "glass": ("#363c44", 0.3),
    "louvre": ("#7a3d35", 0.85),
    "door": ("#83392e", 0.7),
}


def spring(half: float, apex: float) -> float:
    """Where a pointed opening starts to curve, from the height of its point."""
    return apex - 2 * half * math.sin(math.radians(60))


def pointed(half: float, sill: float, base: float, steps: int) -> list[tuple[float, float]]:
    """A pointed opening whose sides are drawn with ``steps`` points between spring and tip."""
    right = [(half, sill), (half, base)]
    for i in range(1, steps + 1):
        a = math.radians(60 * i / (steps + 1))
        right.append((-half + 2 * half * math.cos(a), base + 2 * half * math.sin(a)))
    top = (0.0, base + 2 * half * math.sin(math.radians(60)))
    return [*right, top, *((-x, z) for x, z in reversed(right))]


class Parts:
    """The cathedral's repeated parts."""

    def __init__(self, model: Model) -> None:
        self.m, self.k, self.w = model, Church(model, FOOT), Walls(model)

    def light(self, axis: str, at: float, face: float, out: int, half: float, sill: float, apex: float, material: str = "glass", mullion: bool = False, frame: float = 0.2) -> None:  # noqa: E501  # fmt: skip
        """A pointed window or door in its frame. Small ones get fewer points."""
        steps = 0 if half < 0.4 else 1 if half < 1.0 else 2
        base = spring(half, apex)
        for mat, h, low, deep in (("trim", half + frame, sill - frame, 0.07),
                                  (material, half, sill, 0.11)):  # fmt: skip
            self.k.plate(mat, pointed(h, low, base, steps), axis, at, face, out, deep)
        if mullion:
            self.k.plate("trim", rect(0.05, sill, base + 1.2 * half), axis, at, face, out, 0.15)

    def quoins(self, axis: str, at: float, face: float, out: int, half: float, z0: float, z1: float, w: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        """Pale stones up both edges of a wall face."""
        for s in (-1, 1):
            self.k.plate("trim", rect(w / 2, z0, z1, s * (half - w / 2 + 0.02)), axis, at, face,
                         out, 0.04)  # fmt: skip

    def pier(self, axis: str, at: float, face: float, out: int, width: float, steps: list[tuple[float, float, float]], low: float = FOOT) -> None:  # noqa: E501  # fmt: skip
        """A buttress in steps, deepest first, with pale edges and sloping stone tops."""
        self.k.pier(axis, at, face, out, width, steps)
        edges = width > 0.7
        along = "y" if axis == "x" else "x"
        for deep, front, back in steps:
            if edges:
                self.quoins(axis, at, face + out * deep, out, width / 2, low, front)
            edge, back_at = face + out * (deep + 0.06), face - 0.1 * out
            top = [
                (edge, front - 0.05),
                (back_at, back - 0.02),
                (back_at, back + 0.14),
                (edge, front + 0.12),
            ]
            self.m.prism("trim", top, along, at - width / 2 - 0.04, at + width / 2 + 0.04)
            low = front + 0.1

    def cross(self, x: float, y: float, foot: float, top: float, axis: str) -> None:
        self.m.tapered("trim", (x, y), [(0.22, foot), (0.08, foot + 0.5), (0.08, top)])
        c, at = (x, y) if axis == "y" else (y, x)
        self.m.prism("trim", rect(0.35, top - 0.65, top - 0.47, c), axis, at - 0.08, at + 0.08)

    def turret(self, x: float, y: float, body: float, eave: float, tip: float, string: float) -> None:  # noqa: E501  # fmt: skip
        """An eight-sided turret with a pointed slate roof."""
        self.m.tapered("wall", (x, y), [(body, FOOT), (body, eave)], 8)
        for z, r in ((string, body + 0.1), (eave - 0.35, body + 0.12)):
            self.m.tapered("trim", (x, y), [(r, z), (r, z + 0.3)], 8)
        self.m.tapered("slate", (x, y), [(body + 0.22, eave - 0.05), (body * 0.62, eave + 1.0),
                                         (0.05, tip)], 8)  # fmt: skip
        self.m.tapered("trim", (x, y), [(0.05, tip - 0.2), (0.14, tip + 0.1), (0.03, tip + 0.75)])
        for s in (-1, 1):
            for axis, along, across in (("x", y, x), ("y", x, y)):
                self.light(
                    axis, along, across + s * body, s, 0.16, string + 0.45, eave - 0.45, frame=0.08
                )

    def on_slope(self, side: int, u: list[tuple[float, float]], half: float = HALF) -> None:
        """A flat shape in paler slate on the nave's roof. Its points are (x, share of the way
        from the ridge down to the eave), anticlockwise on the north side's drawing."""
        up = 0.035
        verts: list[Point] = []
        for lift in (-0.05, up):
            for x, t in u:
                verts.append((x, side * half * t, RIDGE - (RIDGE - EAVE) * t + lift))
        n = len(u)
        tris = [(0, i + 1, i) for i in range(1, n - 1)]
        tris += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            tris += [(i, j, n + j), (i, n + j, n + i)]
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(u, [*u[1:], u[0]], strict=True))
        if area * side < 0:
            tris = [(a, c, b) for a, b, c in tris]
        self.m.add("pale slate", verts, tris)


def slates(s: Parts, lo: float, hi: float) -> None:
    """The nave's pattern of two slates: a row of diamonds between two rows of slants."""
    n = round((hi - lo) / 2.55)
    step = (hi - lo) / n
    for side in (-1, 1):
        for t in (0.3, 0.72):
            s.on_slope(side, [(lo, t), (hi, t), (hi, t + 0.035), (lo, t + 0.035)])
        for i in range(n):
            c = lo + step * (i + 0.5)
            s.on_slope(side, [(c - 0.72, 0.53), (c, 0.38), (c + 0.72, 0.53), (c, 0.68)])
            for a, b in ((0.08, 0.26), (0.79, 0.96)):
                s.on_slope(side, [(c - 0.7, b), (c + 0.2, a), (c + 0.7, a), (c - 0.2, b)])


def nave(s: Parts, west: float, bays: tuple[float, ...] = BAYS) -> None:
    """The nave from ``west`` to the transepts, and the chancel behind them."""
    k = s.k
    k.body("x", 0.0, HALF, EAVE, RIDGE, west - 0.15, APSE + 0.1, 0.12)
    k.roof("x", 0.0, HALF, EAVE, RIDGE, west + 0.5, APSE - 0.35)
    slates(s, west + 0.8, 8.2)
    slates(s, 20.8, 31.5)
    for y in (-1, 1):
        wall = y * 5.58
        for x in bays:
            for d in (-0.95, 0.95):
                s.light("y", x + d, wall, y, 0.36, 11.0, 13.8)
        for x in PIERS:
            if x > west:
                s.pier("y", x, wall, y, 0.65, [(0.5, 12.5, 13.2)], 10.4)
        s.m.prism("trim", [(wall, 14.2), (wall + 0.2 * y, 14.2), (wall + 0.2 * y, 14.55),
                           (wall, 14.55)], "x", west + 0.3, APSE)  # fmt: skip


def aisle(s: Parts, side: int, west: float) -> None:
    """The long, low roof beside the nave."""
    m, lo, hi, wall = s.m, west, ARM_W + 0.2, 11.3 * side
    m.prism("wall", [(side * 5.4, FOOT), (wall, FOOT), (wall, 6.95), (side * 5.4, 10.45)], "x",
            lo, hi)  # fmt: skip
    m.prism("slate", [(side * 5.4, 10.45), (side * 11.6, 6.85), (side * 11.6, 7.22),
                      (side * 5.4, 10.86)], "x", lo + 0.3, hi)  # fmt: skip
    s.w.box("trim", lo, hi, min(wall, wall + 0.12 * side), max(wall, wall + 0.12 * side), 6.35, 6.7)
    s.w.box("trim", lo, hi, min(wall, wall + 0.1 * side), max(wall, wall + 0.1 * side), 2.55, 2.75)
    for x in BAYS:
        if x > west and not (abs(x + 9.7) < 1):
            s.light("y", x, wall, side, 0.85, 3.15, 6.1, mullion=True)
    for x in PIERS:
        if x > west and not (abs(x + 12.1) < 1 or abs(x + 6.9) < 1):
            s.pier("y", x, wall, side, 0.8, [(1.3, 2.7, 4.0), (0.8, 4.6, 5.7)])


def transepts(s: Parts) -> None:
    k, c = s.k, CROSS[0]
    south, north = -15.9, 15.5
    k.body("y", c, HALF, EAVE, RIDGE, south - 0.15, north + 0.15, 0.1)
    k.roof("y", c, HALF, EAVE, RIDGE, south + 0.3, north - 0.3)
    for y, out in ((south, -1), (north, 1)):
        k.coping("y", c, HALF + 0.1, EAVE, RIDGE, y - 0.4 * out, y + 0.1 * out, 0.4)
        s.cross(c, y - 0.15 * out, RIDGE + 0.3, 24.3, "y")
        k.round_window("y", c, 18.0, y, out, 0.85)
        for d in (-2.0, 0.0, 2.0):
            s.light("y", c + d, y, out, 0.65, 12.0, 15.7)
        k.plate("trim", rect(5.4, 11.3, 11.55), "y", c, y, out, 0.12)
        for d in (-3.0, 0.0, 3.0):
            s.light("y", c + d, y, out, 0.8, 3.6, 9.4, mullion=True)
        for d in (-1, 1):
            x = c + d * 5.6
            steps = [(1.2, 4.4, 6.0), (0.85, 8.8, 10.4), (0.45, 12.6, 13.7)]
            s.pier("y", x - 0.55 * d, y, out, 1.1, steps)
            s.pier("x", y - 0.6 * out, x, d, 1.1, steps)
            for v in (abs(y) - 2.4, abs(y) - 3.95, abs(y) - 6.35, abs(y) - 7.9):
                if d > 0 and v < 12.0:
                    continue  # behind the roof of the chancel's aisle
                s.light("x", v * out, x, d, 0.36, 10.95, 13.85)
            (x0, x1), (y0, y1) = span(x, x + 0.2 * d), span(6.0 * out, y)
            s.w.box("trim", x0, x1, y0, y1, 14.2, 14.5)


def chancel(s: Parts) -> None:
    """The gabled aisles beside the chancel, and the apse."""
    m = s.m
    lo, hi = ARM_E - 0.1, 28.1
    for y in (-1, 1):
        m.prism("wall", [(y * 5.0, FOOT), (y * 11.95, FOOT), (y * 11.95, 11.4), (y * 8.15, 16.7),
                         (y * 6.8, 14.75), (y * 5.0, 14.75)], "x", lo, hi)  # fmt: skip
        m.prism("slate", [(y * 8.15, 16.6), (y * 12.2, 11.15), (y * 12.2, 11.6), (y * 8.15, 17.05)],
                "x", lo, hi - 0.35)  # fmt: skip
        m.prism("slate", [(y * 8.15, 16.6), (y * 6.75, 14.4), (y * 6.75, 14.92), (y * 8.15, 17.05)],
                "x", lo, hi - 0.35)  # fmt: skip
        m.prism("trim", [(y * 8.15, 16.6), (y * 12.3, 10.9), (y * 12.3, 11.75), (y * 8.15, 17.4)],
                "x", hi - 0.4, hi + 0.1)  # fmt: skip
        m.prism("trim", [(y * 8.15, 16.6), (y * 6.75, 14.4), (y * 6.75, 15.25), (y * 8.15, 17.4)],
                "x", hi - 0.4, hi + 0.1)  # fmt: skip
        s.light("x", y * 9.0, hi, 1, 0.8, 7.2, 12.6, mullion=True)
        for x in (22.4, 25.6):
            s.light("y", x, y * 11.95, y, 0.6, 6.2, 9.9, mullion=True)
        s.pier("x", y * 11.3, hi, 1, 1.0, [(1.6, 6.5, 8.4), (0.8, 9.2, 10.6)])
        s.pier("y", APSE - 0.6, y * 5.58, y, 0.9, [(1.5, 8.0, 10.0), (0.9, 12.0, 13.0)])
    apse(s)


def apse(s: Parts) -> None:
    m, r = s.m, 5.62
    ang = [math.radians(-90 + 36 * i) for i in range(6)]

    def ring(radius: float) -> list[tuple[float, float]]:
        return [(APSE + radius * math.cos(a), radius * math.sin(a)) for a in ang]

    def solid(material: str, plan: list[tuple[float, float]], z0: float, z1: float) -> None:
        n = len(plan)
        tris = [(0, i + 1, i) for i in range(1, n - 1)]
        tris += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
        for i in range(n):
            j = (i + 1) % n
            tris += [(i, j, n + j), (i, n + j, n + i)]
        m.add(material, [(x, y, z) for z in (z0, z1) for x, y in plan], tris)

    solid("wall", ring(r), FOOT, 14.5)
    solid("trim", ring(r + 0.15), 14.05, 14.45)
    solid("trim", ring(r + 0.1), 5.2, 5.45)
    plan = ring(r + 0.3)
    n = len(plan)
    m.add("slate", [*((x, y, EAVE - 0.35) for x, y in plan), (APSE - 0.35, 0.0, RIDGE)],
          [*((0, i + 1, i) for i in range(1, n - 1)),
           *((i, (i + 1) % n, n) for i in range(n))])  # fmt: skip
    for a in (math.radians(-72 + 36 * i) for i in range(5)):
        for material, half, sill, apex, deep in (("trim", 0.62, 6.0, 12.6, 0.07),
                                                 ("glass", 0.42, 6.2, 12.2, 0.12)):  # fmt: skip
            bar = [(-half, sill), (half, sill), (half, apex - 1.0), (0.0, apex), (-half, apex - 1)]
            _leaning(m, material, bar, a, r * math.cos(math.radians(18)), deep)


def _leaning(m: Model, material: str, section: list[tuple[float, float]], a: float, face: float, deep: float) -> None:  # noqa: E501  # fmt: skip
    """A flat shape on a wall that faces the angle ``a``, about the apse's centre."""
    c, d = math.cos(a), math.sin(a)
    verts: list[Point] = [
        (APSE + r * c - u * d, r * d + u * c, z)
        for r in (face - 0.1, face + deep)
        for u, z in section
    ]
    n = len(section)
    tris = [(0, i + 1, i) for i in range(1, n - 1)]
    tris += [(n, n + i, n + i + 1) for i in range(1, n - 1)]
    for i in range(n):
        j = (i + 1) % n
        tris += [(i, j, n + j), (i, n + j, n + i)]
    m.add(material, verts, tris)


def side_porch(s: Parts, c: float, half: float, eave: float, ridge: float, front: float) -> None:
    """The gabled porch of the north or the south aisle, with the turret beside it."""
    k, out = s.k, 1 if front > 0 else -1
    lo, hi = span(9.0 * out, front)
    k.body("y", c, half, eave, ridge, lo - 0.15, hi + 0.15, 0.1, 0.25)
    k.roof("y", c, half, eave, ridge, 6.5 * out, front - 0.35 * out, 0.25)
    k.coping("y", c, half + 0.05, eave, ridge, front - 0.4 * out, front + 0.08 * out, 0.35)
    tall = out > 0
    s.light("y", c, front, out, 1.1, 0.1, 6.6 if tall else 4.8, "door", True, 0.45)
    if tall:
        s.light("y", c, front, out, 0.55, 8.0, 10.1, mullion=True)
        k.plate("trim", rect(half, 7.3, 7.45), "y", c, front, out, 0.08)
    for d in (-1, 1):
        x = c + d * half
        s.pier("y", x - 0.35 * d, front, out, 0.7, [(0.8, 2.6 if not tall else 4.4, 3.8 if not tall else 6.0)])  # noqa: E501  # fmt: skip
        if not tall:
            for v in (-13.1, -13.85, -14.6):
                s.light("x", v, x - 0.1 * d, d, 0.24, 2.8, 4.0, frame=0.12)


def west_front(s: Parts) -> None:
    k, m = s.k, s.m
    k.coping("x", 0.0, HALF + 0.1, EAVE, RIDGE + 0.1, WEST - 0.08, WEST + 0.65, 0.5)
    s.cross(WEST + 0.3, 0.0, 22.9, 24.9, "x")
    # the rose window
    z = 12.25
    k.plate("trim", _round(3.1, z, 24), "x", 0.0, WEST, -1, 0.14)
    k.plate("glass", _round(2.62, z, 24), "x", 0.0, WEST, -1, 0.18)
    for i in range(10):
        a = 2 * math.pi * i / 10
        c, d = math.cos(a), math.sin(a)
        bar = [(r * c - w * d, z + r * d + w * c) for r, w in ((0.5, -0.07), (2.65, -0.07), (2.65, 0.07), (0.5, 0.07))]  # noqa: E501  # fmt: skip
        k.plate("trim", bar, "x", 0.0, WEST, -1, 0.24)
        b = 2 * math.pi * (i + 1) / 10
        arc = [(r * math.cos(t), z + r * math.sin(t)) for r, t in ((1.5, a), (1.68, a), (1.68, b), (1.5, b))]  # noqa: E501  # fmt: skip
        k.plate("trim", arc, "x", 0.0, WEST, -1, 0.22)
    k.plate("trim", disc(0.62, z), "x", 0.0, WEST, -1, 0.26)
    k.plate("glass", disc(0.38, z), "x", 0.0, WEST, -1, 0.29)
    k.plate("trim", rect(4.7, 15.8, 16.0), "x", 0.0, WEST, -1, 0.15)
    for d in (-1, 1):
        s.light("x", 0.57 * d, WEST, -1, 0.33, 16.2, 18.4, "louvre", frame=0.22)
        s.quoins("x", d * 5.0, WEST, -1, 0.62, 13.0, 14.6)
        s.pier("x", d * 4.95, WEST, -1, 1.45, [(1.0, 6.1, 7.4), (0.65, 12.4, 13.5)])
        for y in (1.75, 2.75, 3.75):
            s.light("x", d * y, WEST, -1, 0.34, 6.7, 8.75, frame=0.16)
        s.light("x", d * 8.4, WEST, -1, 0.72, 3.05, 7.75, mullion=True, frame=0.32)
        aisle_top = [(d * 5.4, 10.4), (d * 11.75, 6.7), (d * 11.75, 7.55), (d * 5.4, 11.25)]
        m.prism("trim", aisle_top, "x", WEST - 0.06, WEST + 0.5)
        k.plate("trim", rect(2.6, 2.6, 2.8), "x", d * 8.7, WEST, -1, 0.12)
    s.pier("x", -10.9, WEST, -1, 1.2, [(1.3, 2.7, 3.9), (0.8, 5.0, 6.2)])
    s.pier("y", WEST + 0.75, -11.3, -1, 1.2, [(1.3, 2.7, 4.0), (0.8, 4.6, 5.7)])
    west_porch(s)


def west_porch(s: Parts) -> None:
    k, w, m, face = s.k, s.w, s.m, -30.75
    w.box("wall", face, WEST + 0.2, -5.45, 5.45, FOOT, 5.3)
    for y in (-5.45, 5.45):
        w.box("trim", face, WEST, y - 0.14, y + 0.14, 5.05, 6.05)
    for y in (-1, 1):
        lo, hi = span(1.7 * y, 5.45 * y)
        w.box("trim", face - 0.1, face + 0.18, lo, hi, 5.05, 6.05)
        s.light("x", y * 3.95, face, -1, 0.72, 2.75, 4.6, mullion=True, frame=0.25)
        for at, width in ((5.3, 0.9), (1.95, 0.5)):
            s.pier("x", y * at, face, -1, width, [(0.6, 3.3, 4.2)])
            m.tapered("trim", (face - 0.05, y * at), [(0.3, 4.9), (0.3, 6.1), (0.05, 7.2)])
        s.light("y", -28.35, y * 5.45, y, 1.0, 0.1, 4.1, "door", frame=0.35)
    k.body("x", 0.0, 2.15, 5.0, 8.4, face - 0.15, WEST + 0.1, 0.05, 0.2)
    k.roof("x", 0.0, 2.15, 5.0, 8.4, face + 0.3, WEST, 0.2)
    k.coping("x", 0.0, 2.2, 5.0, 8.45, face - 0.08, face + 0.35, 0.3)
    s.light("x", 0.0, face, -1, 1.75, 0.0, 5.9, "trim", frame=0.35)
    s.light("x", 0.0, face - 0.08, -1, 1.2, 0.0, 5.1, "door", frame=0.12)
    k.round_window("x", 0.0, 7.0, face, -1, 0.42)


def _round(radius: float, height: float, sides: int) -> list[tuple[float, float]]:
    ring = [2 * math.pi * k / sides for k in range(sides)]
    return [(radius * math.cos(a), height + radius * math.sin(a)) for a in ring]


def tower(s: Parts) -> None:
    m, k, h = s.m, s.k, TOWER_HALF
    m.tapered("wall", TOWER, [(h + 0.12, FOOT), (h + 0.12, 1.25), (h, 1.35), (h, 29.4)])
    for z, r in ((1.2, 0.2), (4.35, 0.12), (13.1, 0.12), (24.55, 0.1), (27.7, 0.12)):
        m.tapered("trim", TOWER, [(h + r, z), (h + r, z + 0.22)])
    m.tapered("trim", TOWER, [(h, 18.5), (h + 0.28, 18.65), (h + 0.22, 18.95), (h, 19.6)])
    m.tapered("trim", TOWER, [(h, 28.9), (h + 0.22, 29.15), (h + 0.22, 29.6), (h - 0.3, 29.8)])
    for axis, along, across in (("x", TOWER[1], TOWER[0]), ("y", TOWER[0], TOWER[1])):
        for out in (-1, 1):
            face = across + h * out
            s.quoins(axis, along, face, out, h, 16.0, 28.9, 0.55)
            for d in (-1, 1):
                s.pier(axis, along + d * 3.3, face, out, 1.35,
                       [(1.3, 4.3, 5.8), (0.95, 11.9, 13.0), (0.6, 15.0, 16.1)])  # fmt: skip
                if (axis, out) != ("y", -1):  # the nave's aisle stands against that side
                    s.light(axis, along + d * 1.72, face, out, 0.3, 5.1, 9.6, frame=0.25)
                s.light(axis, along + d * 1.72, face, out, 0.17, 14.4, 16.3, frame=0.2)
                s.light(axis, along + d * 1.32, face, out, 0.64, 20.2, 25.2, "louvre", frame=0.42)
            if (axis, out) != ("y", -1):
                s.pier(axis, along, face, out, 1.1, [(1.1, 4.3, 5.6)])
            shaft = [(-0.5, 5.0), (0.5, 5.0), (0.5, 13.2), (0.0, 14.8), (-0.5, 13.2)]
            k.plate("wall", shaft, axis, along, face, out, 0.7)
            s.quoins(axis, along, face + 0.7 * out, out, 0.5, 5.4, 13.0, 0.24)
            k.coping(axis, along, 0.5, 13.2, 14.8, face, face + 0.75 * out, 0.1)
            _balcony(s, axis, along, face, out)
            _lucarne(s, axis, along, across, out)
    m.tapered("spire", TOWER, [(3.6, 29.7), (2.72, 38.9), (1.64, 47.9)], 8)
    m.tapered("copper", TOWER, [(1.74, 47.8), (0.42, 58.6)], 8)
    m.tapered("copper", TOWER, [(0.52, 58.5), (0.52, 58.9), (0.24, 59.3), (0.12, 60.7),
                                (0.32, 60.85), (0.32, 61.1), (0.05, 61.3),
                                (0.05, 63.0)], 8)  # fmt: skip
    x0, y0 = TOWER
    m.prism("copper", rect(0.55, 62.2, 62.3, y0), "x", x0 - 0.04, x0 + 0.04)
    for sx in (-1, 1):
        for sy in (-1, 1):
            at = (x0 + 2.85 * sx, y0 + 2.85 * sy)
            m.tapered("spire", at, [(1.15, 29.6), (1.1, 30.1), (0.1, 35.9)], 8)
            m.tapered("trim", at, [(0.1, 35.8), (0.2, 36.05), (0.05, 36.45)])


def _balcony(s: Parts, axis: str, along: float, face: float, out: int) -> None:
    """The stone balcony between the pinnacles, on corbels."""
    k = s.k
    for half, z0, z1, deep in ((1.85, 27.4, 28.2, 0.7),
                               (2.05, 28.15, 29.3, 1.0)):  # fmt: skip
        k.plate("trim", rect(half, z0, z1), axis, along, face, out, deep)
    for u in (-1.35, -0.45, 0.45, 1.35):
        k.plate("wall", rect(0.22, 28.45, 29.0, u), axis, along, face + out, out, 0.03)


def _lucarne(s: Parts, axis: str, along: float, across: float, out: int) -> None:
    """The tall gabled window at the foot of the spire, on each of the four main sides."""
    m, face, z = s.m, across + 3.62 * out, 34.2
    s.k.plate("spire", rect(1.2, 29.5, z), axis, along, face - 2.0 * out, out, 2.0)
    s.light(axis, along, face, out, 0.46, 31.0, 33.7, "louvre", frame=0.3)
    far, near = span(across + 0.8 * out, face + 0.1 * out)
    base = [(far, along - 1.3), (near, along - 1.3), (near, along + 1.3), (far, along + 1.3)]
    tip = (across + 2.45 * out, along, 40.4)
    if axis == "y":
        base = [(along - 1.3, far), (along + 1.3, far), (along + 1.3, near), (along - 1.3, near)]
        tip = (along, across + 2.45 * out, 40.4)
    s.w.pyramid("spire", base, z - 0.05, tip)
    m.tapered("trim", tip[:2], [(0.12, 40.0), (0.05, 40.6)])


def build() -> Model:
    """The cathedral on the map grid, with the crossing of its ridges on the anchor."""
    s = Parts(Model("christchurch_cathedral_before_2011"))
    nave(s, WEST)
    aisle(s, 1, WEST)
    aisle(s, -1, WEST)
    transepts(s)
    chancel(s)
    s.turret(28.75, -6.05, 1.25, 18.6, 23.4, 14.6)
    side_porch(s, -10.0, 2.75, 7.4, 11.6, 17.6)
    side_porch(s, -9.9, 2.4, 4.4, 8.35, -16.05)
    s.turret(-6.55, 11.9, 0.95, 9.8, 14.2, 7.3)
    s.turret(-12.8, -11.55, 1.0, 9.8, 14.2, 7.3)
    west_front(s)
    tower(s)
    return s.m.placed(TURN_DEG, CROSS)
