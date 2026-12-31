# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Old Government Buildings, Wellington (W. H. Clayton, 1876; wings lengthened 1897, 1907).

The record beside this file (``old_government_buildings.json``) gives the sources, the rights
and the position.

Built in the building's own axes and turned at the end: x runs along it (north-east), y
towards Lambton Quay (north-west). Heights are metres above the anchor.

**Measured** in the open 2019 Wellington LiDAR: every roof slope, the eaves, all 22 chimneys,
the porch roofs, the mast.

**Measured in photographs**, with the camera's place worked out from points that LiDAR also
measured: the walls, the window bays and the mouldings, from a view of 1916, and the long side
wall from one of 2011. The other half of the front is the mirror image, as built.

**Simplified or left out:** weatherboards, corner blocks, brackets, the coat of arms, urns,
railings. **Not seen in any open photograph:** the walls to the rear court and the two rear
ends. Their windows are spaced like those of the long sides.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Section, Walls, arched, rect

#: Anticlockwise from east to the x axis.
TURN_DEG = 34.23
#: The middle of the front, about which it is even. The anchor is on the main ridge there.
MID, RIDGE_Y = 1.5, -0.45
#: Walls: half the length, the wings' inner faces, and the fronts and backs.
OUTER, INNER = 39.33, 24.88
FRONT, WALL, BAY, BACK, COURT = 19.85, 6.8, 11.95, -30.2, -7.75
#: The wings' ridges and the eaves.
WING, EAVES = 32.07, 15.7
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0
#: Along the long side walls: the window bays, without the wider one in the middle.
SIDE_BAYS = (16.78, 12.74, 9.6, 6.45, 3.34, -4.48, -7.58, -10.74, -13.87, -17.66, -21.54, -24.53,
             -27.54)  # fmt: skip

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#ddd3b4", 0.9),
    "trim": ("#ebe4cd", 0.85),
    "base": ("#b9b3a2", 0.95),
    "roof": ("#a2555a", 0.7),
    "chimney": ("#ebe4d3", 0.9),
    "glass": ("#3a444c", 0.3),
    "dark": ("#4a4540", 0.9),
}


class _Offices(Walls):
    frame = "trim"

    def pane(self, axis: str, at: float, face: float, out: int, half: float, z0: float, z1: float, bar: bool = True) -> None:  # noqa: E501  # fmt: skip
        self.plate("trim", rect(half + 0.17, z0 - 0.12, z1 + 0.15), axis, at, face, out, 0.08)
        self.plate("glass", rect(half, z0, z1), axis, at, face, out, 0.11)
        if bar:
            z = (z0 + z1) / 2
            self.plate("trim", rect(half, z - 0.05, z + 0.05), axis, at, face, out, 0.13)

    def bay(self, axis: str, at: float, face: float, out: int, ground: bool = True) -> None:
        """One bay of windows, from the ground to the eaves."""
        self.pane(axis, at, face, out, 0.55, 12.97, 14.95, False)
        self.pane(axis, at, face, out, 0.55, 9.6, 11.75)
        self.pane(axis, at, face, out, 0.55, 5.95, 8.08)
        self.gable(axis, at, face, out, 1.2)
        self.plate("trim", rect(1.15, 11.95, 12.2), axis, at, face, out, 0.32)
        if ground:
            self.plate("trim", arched(0.98, 3.55, 3.8, 4), axis, at, face, out, 0.16)
            self.plate("glass", arched(0.6, 2.2, 3.75, 4), axis, at, face, out, 0.19)

    def plain(self, axis: str, at: float, face: float, out: int) -> None:
        """A bay on a wall that no open photograph shows: four plain windows."""
        for z0, z1 in ((12.97, 14.95), (9.6, 11.75), (5.95, 8.08), (1.75, 3.45)):
            self.plate("glass", rect(0.55, z0, z1), axis, at, face, out, 0.11)

    def gable(self, axis: str, at: float, face: float, out: int, half: float, z: float = 8.6, rise: float = 0.55) -> None:  # noqa: E501  # fmt: skip
        self.plate("trim", [(-half, z), (half, z), (0.0, z + rise)], axis, at, face, out, 0.32)

    def wide(self, axis: str, at: float, face: float, out: int, lights: list[tuple[float, float]]) -> None:  # noqa: E501  # fmt: skip
        """A bay of several lights side by side, each given as (place, half the width)."""
        half = max(abs(x) + w for x, w in lights) + 0.2
        for z0, z1 in ((12.97, 14.95), (9.6, 11.8), (5.95, 8.1)):
            self.plate("trim", rect(half, z0 - 0.12, z1 + 0.15), axis, at, face, out, 0.08)
            for x, w in lights:
                self.plate("glass", rect(w, z0, z1, x), axis, at, face, out, 0.11)
        self.plate("trim", rect(half + 0.3, 11.95, 12.2), axis, at, face, out, 0.32)
        self.plate("trim", rect(half + 0.3, 8.4, 8.62), axis, at, face, out, 0.32)
        self.gable(axis, at, face, out, 1.1)

    def upright(self, material: str, plan: list[tuple[float, float]], z0: float, z1: float) -> None:
        """A block with a convex outline seen from above, in either direction round."""
        n = len(plan)
        area = sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(plan, plan[1:] + plan[:1], strict=True))  # noqa: E501  # fmt: skip
        q = plan if area > 0 else plan[::-1]
        v = [(x, y, z) for z in (z0, z1) for x, y in q]
        t = [(0, i + 1, i) for i in range(1, n - 1)] + [(n, n + i, n + i + 1) for i in range(1, n - 1)]  # noqa: E501  # fmt: skip
        for k in range(n):
            j = (k + 1) % n
            t += [(k, j, n + j), (k, n + j, n + k)]
        self.m.add(material, v, t)

    def belts(self, x0: float, x1: float, y0: float, y1: float) -> None:
        """A block of walls with its base, mouldings and gutter."""
        self.box("wall", x0, x1, y0, y1, FOOT, 15.5)
        for grow, z0, z1, mat in ((0.1, FOOT, 1.45, "base"), (0.12, 3.55, 3.85, "trim"),
                                  (0.22, 5.4, 5.83, "trim"), (0.15, 9.2, 9.5, "trim"),
                                  (0.15, 12.62, 12.87, "trim")):  # fmt: skip
            self.box(mat, x0 - grow, x1 + grow, y0 - grow, y1 + grow, z0, z1)

    def hip(self, x0: float, x1: float, y0: float, y1: float, top: float, ends: tuple[bool, bool] = (True, True)) -> None:  # noqa: E501  # fmt: skip
        """A hipped roof over a rectangle of eaves, its ridge along the longer side. An end
        that is not hipped stays upright, where the roof runs into another one."""
        along = x1 - x0 >= y1 - y0
        if along:
            a0, a1, b0, b1 = x0, x1, y0, y1
        else:
            a0, a1, b0, b1 = y0, y1, x0, x1
        mid, h = (b0 + b1) / 2, (b1 - b0) / 2
        g, low, mid_z = 0.75, EAVES - 0.25, EAVES + 0.12
        lo, hi = (g if ends[0] else 0.0), (g if ends[1] else 0.0)
        rows = [(a0, a1, b0, b1, low), (a0, a1, b0, b1, EAVES),
                (a0 + lo, a1 - hi, b0 + g, b1 - g, mid_z)]  # fmt: skip
        v = [(a, b, z) for p, q, r, s, z in rows for a, b in ((p, r), (q, r), (q, s), (p, s))]
        v += [(a0 + (h if ends[0] else 0.0), mid, top), (a1 - (h if ends[1] else 0.0), mid, top)]
        t = [(0, 2, 1), (0, 3, 2)]
        for i in (0, 4):
            for k in range(4):
                j = (k + 1) % 4
                t += [(i + k, i + j, i + 4 + j), (i + k, i + 4 + j, i + 4 + k)]
        t += [(8, 9, 13), (8, 13, 12), (9, 10, 13), (10, 11, 12), (10, 12, 13), (11, 8, 12)]
        if not along:
            v = [(b, a, z) for a, b, z in v]
            t = [(i, k, j) for i, j, k in t]
        self.m.add("roof", v, t)


def _roofs(w: _Offices) -> None:
    for s in (-1, 1):
        x = MID + s * WING
        w.hip(x - 8.1, x + 8.1, -30.95 if s < 0 else -31.25, 20.65, 18.78)
        # the small gable in the middle of the long side
        out = MID + s * 40.17
        w.m.prism("roof", [(-3.72, 15.6), (2.82, 15.6), (2.82, 15.95), (-0.45, 17.6),
                           (-3.72, 15.95)], "x", out - s * 7.5, out)  # fmt: skip
        w.box("chimney", out - 0.75 * s, out - 0.1 * s, -0.75, -0.15, 17.2, 18.95)
    w.hip(MID - WING, MID + WING, -8.6, 7.68, 18.82, (False, False))
    w.hip(-6.42, 9.45, 0.0, 12.75, 18.72, (False, False))
    # the wings' rear parts are wider, with lower ridges of their own
    w.hip(-26.5, -17.92, -30.95, -13.1, 17.2)
    w.hip(-31.0, -17.92, -21.2, -13.1, 17.05, (False, True))
    w.hip(-31.0, -17.92, -30.95, -22.9, 17.05, (False, True))
    w.box("roof", -27.5, -21.5, -28.0, -16.0, 15.6, 16.6)
    w.hip(20.95, 34.0, -20.9, -13.15, 17.2, (True, False))
    w.hip(20.95, 34.0, -31.25, -19.2, 17.95, (True, False))
    w.box("roof", 22.6, 30.0, -21.5, -18.6, 15.6, 16.55)
    for x0, x1 in ((-24.0, -20.0), (22.9, 27.0)):
        w.box("roof", x0, x1, -13.4, -8.4, 15.35, 15.62)


def _chimneys(w: _Offices) -> None:
    lo, hi = 14.5, 20.3
    wide = [(s * 35.85, y) for s in (-1, 1) for y in (13.6, 1.6, -2.6, -14.4)]
    wide += [(s * 28.25, y) for s in (-1, 1) for y in (13.6, -14.4)]
    wide += [(s * 27.58, -2.6) for s in (-1, 1)]
    deep = [(s * x, y) for s in (-1, 1) for x, y in ((18.0, 3.35), (16.8, -4.3), (5.2, -4.3),
                                                     (3.66, 5.28))]  # fmt: skip
    for places, a, b in ((wide, 1.62, 1.27), (deep, 1.24, 1.65)):
        for x, y in places:
            v = []
            for cut, z in ((0.34, lo), (0.36, 18.75), (0.48, 19.6), (0.0, 20.0), (0.03, hi)):
                p, q = a - cut, b - cut
                v += [(MID + x + i * p, y + j * q, z) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E501  # fmt: skip
            t = [(0, 2, 1), (0, 3, 2), (16, 17, 18), (16, 18, 19)]
            for r in range(0, 16, 4):
                for k in range(4):
                    j = (k + 1) % 4
                    t += [(r + k, r + j, r + 4 + j), (r + k, r + 4 + j, r + 4 + k)]
            w.m.add("chimney", v, t)


def _porch(w: _Offices, x: float, face: float, body: tuple[float, float], nose: tuple[float, float] | None, columns: tuple[float, ...]) -> None:  # noqa: E501  # fmt: skip
    """An entrance porch: ``body`` and ``nose`` are (half the width, depth), and ``columns``
    are the places of the front row."""
    half, deep = body
    parts = [body] + ([nose] if nose else [])
    for h, d in parts:
        w.box("trim", x - h + 0.3, x + h - 0.3, face - 0.3, face + d - 0.3, 4.95, 5.6)
        w.box("trim", x - h, x + h, face - 0.3, face + d, 5.6, 5.85)
        w.box("base", x - h + 0.25, x + h - 0.25, face - 0.3, face + d - 0.25, FOOT, 1.4)
    for s in (-1, 1):
        w.box("trim", x + s * (half - 0.75), x + s * (half - 0.35), face - 0.2, face + deep - 0.35,
              5.8, 6.07)  # fmt: skip
        w.box("trim", x + s * (half - 0.35), x + s * (half - 0.85), face - 0.1, face + 0.2, 1.4, 5)
    if nose:
        front = face + nose[1]
        w.m.prism("trim", [(x - nose[0], 5.83), (x + nose[0], 5.83), (x, 6.62)], "y",
                  face + deep - 1.0, front)  # fmt: skip
        rows = [front - 0.65, face + deep - 0.65]
    else:
        front = face + deep
        w.box("trim", x - half + 0.35, x + half - 0.35, front - 0.75, front - 0.35, 5.8, 6.07)
        rows = [front - 0.65]
    for y in rows:
        for c in columns:
            w.m.tapered("trim", (x + c, y), [(0.36, 1.35), (0.27, 1.55), (0.23, 4.7), (0.33, 4.95)],
                        6)  # fmt: skip
    run = (nose or body)[0]
    for k in range(3):
        w.box("base", x - run + 0.3, x + run - 0.3, front - 0.4, front + 0.5 * (3 - k), FOOT,
              0.42 * (k + 1))  # fmt: skip
    w.plate("dark", rect(0.9, 1.4, 4.3), "y", x, face, 1, 0.12)


def _front(w: _Offices) -> None:
    three = [(0.0, 0.53), (-1.08, 0.2), (1.08, 0.2)]
    five = [(0.0, 0.52), (-2.1, 0.45), (2.1, 0.45), (-1.08, 0.17), (1.08, 0.17)]
    for s in (-1, 1):
        x = MID + s * WING
        for d in (-4.27, 4.27):
            w.bay("y", x + d, FRONT, 1)
        w.wide("y", x, FRONT, 1, three)
        _porch(w, x, FRONT, (3.4, 2.4), (2.25, 3.15), (-1.7, 1.7))
        inner = MID + s * INNER
        for y in (16.85, 12.95, 10.05):
            w.bay("x", y, inner, -s)
        for k in range(6):
            w.bay("y", MID + s * (7.88 + 2.94 * k), WALL, 1)
        # the slanting corner between the wing and the middle
        a, b = inner - 1.55 * s, WALL + 1.55
        for z0, z1, mat, grow in ((FOOT, 15.5, "wall", 0.0), (FOOT, 1.45, "base", 0.1),
                                  (5.4, 5.83, "trim", 0.22),
                                  (9.2, 9.5, "trim", 0.15), (12.62, 12.87, "trim", 0.15),
                                  (15.45, 15.82, "roof", 0.85)):  # fmt: skip
            g = grow * math.sqrt(2)
            tri = [(a - s * g, WALL), (inner + 0.2 * s, WALL - 0.2), (inner, b + g)]
            w.upright(mat, tri, z0, z1)
        corner = _Offices(Model("corner"))
        corner.bay("y", 0.0, 0.0, 1)
        t = s * math.pi / 4
        c, n = math.cos(t), math.sin(t)
        for p in corner.m.solids:
            q = [(inner - 0.775 * s + vx * c - vy * n, WALL + 0.775 + vx * n + vy * c, vz)
                 for vx, vy, vz in p.vertices.tolist()]  # fmt: skip
            w.m.add(p.material, q, [tuple(f) for f in p.triangles.tolist()])
    for d in (-4.45, 4.45):
        w.bay("y", MID + d, BAY, 1)
    w.wide("y", MID, BAY, 1, five)
    for s in (-1, 1):
        w.bay("x", 9.55, MID + s * 6.88, s)
    _porch(w, MID, BAY, (3.7, 3.45), None, (-3.0, -1.35, 1.35, 3.0))
    # the pediment with its clock, and the mast
    w.m.prism("trim", [(-6.42, 15.45), (9.45, 15.45), (9.45, 15.75), (MID, 18.92), (-6.42, 15.75)],
              "y", 12.0, 12.85)  # fmt: skip
    w.plate("wall", [(-6.0, 15.85), (6.0, 15.85), (0.0, 18.2)], "y", MID, 12.85, 1, 0.03)
    for r, mat, out in ((0.85, "trim", 0.12), (0.62, "dark", 0.16), (0.52, "trim", 0.19)):
        ring: Section = [(r * math.cos(math.pi * k / 8), 16.85 + r * math.sin(math.pi * k / 8))
                         for k in range(16)]  # fmt: skip
        w.plate(mat, ring, "y", MID, 12.85, 1, out)
    w.box("trim", MID - 1.2, MID + 1.2, 9.0, 12.0, 18.0, 20.35)
    w.m.tapered("trim", (MID, 10.4), [(0.09, 20.2), (0.05, 26.6)], 6)


def _sides(w: _Offices) -> None:
    three = [(0.0, 0.5), (-1.05, 0.2), (1.05, 0.2)]
    for s in (-1, 1):
        face = MID + s * OUTER
        for y in SIDE_BAYS:
            w.bay("x", y, face, s)
        w.box("wall", face - s, face + 0.2 * s, -2.75, 1.85, FOOT, 16.2)
        w.wide("x", RIDGE_Y, face + 0.2 * s, s, three)
        w.box("trim", face - s, face + 2.3 * s, -3.6, 2.7, 5.55, 5.85)
        w.box("trim", face - s, face + 2.0 * s, -3.3, 2.4, 4.95, 5.6)
        w.box("base", face - s, face + 2.0 * s, -3.3, 2.4, FOOT, 1.4)
        for y in (-2.95, -1.6, 0.7, 2.05):
            w.m.tapered("trim", (face + 1.65 * s, y), [(0.33, 1.35), (0.24, 1.6), (0.21, 4.7),
                                                       (0.3, 4.95)], 6)  # fmt: skip
        w.plate("dark", rect(0.9, 1.4, 4.3), "x", RIDGE_Y, face + 0.2 * s, s, 0.12)


def _rear(w: _Offices) -> None:
    for x0, x1 in ((-37.83, -18.7), (21.75, 40.83)):
        for k in range(5):
            w.plain("y", x0 + (x1 - x0) * (k + 0.5) / 5, BACK, -1)
        # a small porch, of which LiDAR shows the roof
        x = MID + math.copysign(WING, x0)
        w.box("trim", x - 2.3, x + 2.3, BACK - 2.9, BACK, 5.55, 5.85)
        w.m.prism("trim", [(x - 2.3, 5.8), (x + 2.3, 5.8), (x, 6.5)], "y", BACK - 2.9, BACK)
        w.box("base", x - 2.1, x + 2.1, BACK - 2.7, BACK, FOOT, 1.4)
        for d in (-1.8, 1.8):
            w.m.tapered("trim", (x + d, BACK - 2.5), [(0.27, 1.35), (0.23, 5.6)], 6)
    for face, out in ((-18.7, 1), (21.75, -1)):
        for y in (-16.4, -19.9, -23.9, -27.6):
            w.plain("x", y, face, out)
    for k in range(12):
        w.plain("y", MID + 3.25 * (k - 5.5), COURT, -1)


def build() -> Model:
    """The building on the map grid, with the anchor under the main ridge and at height 0."""
    w = _Offices(Model("old_government_buildings"))
    w.belts(-37.83, -23.38, BACK, FRONT)
    w.belts(26.38, 40.83, BACK, FRONT)
    w.belts(-24.0, 27.0, COURT, WALL)
    w.belts(-5.38, 8.38, 0.0, BAY)
    for x0, x1, y0, y1 in ((-30.0, -18.7, BACK, -13.9), (-30.0, -20.5, -14.5, -5.0),
                           (21.75, 33.0, BACK, -13.9), (22.4, 33.0, -14.5, -5.0)):  # fmt: skip
        w.belts(x0, x1, y0, y1)
    _roofs(w)
    _chimneys(w)
    _front(w)
    _sides(w)
    _rear(w)
    return w.m.placed(TURN_DEG, (MID, RIDGE_Y))
