# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Old Bank Arcade, Wellington: four buildings that are now one (1884 to 1904).

No. 1, on the corner (Thomas Turnbull and Son, 1901); No. 2, on Lambton Quay (the same firm,
1904); No. 3, on Customhouse Quay and Hunter Street (Thomas Turnbull, 1884); No. 4, on
Hunter Street (Hislop and Walden, 1903). The record beside this file
(``old_bank_arcade_wellington.json``) gives the sources, the rights and the position.

Built in metres east and north of the anchor. Each front is made in its own axes, x to the
right as seen from the street and -y towards the street, and then set in its place.

**Measured** in the open 2019 Wellington LiDAR: the line of every front, the ledges and
cornices, the pediments, parapets and chimneys, the corner's attic, every roof.

**Measured in two photographs** whose cameras were worked out from the LiDAR: the levels of
the windows of No. 1, the first and second floors of No. 2 and the front of No. 3 to
Customhouse Quay. In No. 1 the windows stand midway between the parapet's piers.

**Assumed:** the front of No. 3 to Hunter Street has the same bays as the other one, and the
ground and top floors of No. 2 follow the floors between.

**Simplified or left out:** all carving, lettering and signs, the joints in the ground
floor, the modern canopies over the pavement. **Not seen in any open photograph:** the front
of No. 4. It has its measured ledges and no windows.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Section, Walls, arched, rect

#: The pavement at the corner, which is height 0 in the finished model.
DATUM = 2.6
FOOT = 1.0
#: How far the walls stand behind the line of each front, on the ground floor and above.
LOW, UP = 0.3, 0.45

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#dccbaa", 0.85),
    "stone": ("#e9dec3", 0.8),
    "ochre": ("#c79d55", 0.85),
    "capital": ("#cdb08a", 0.85),
    "roof": ("#a3434a", 0.6),
    "pots": ("#a14a32", 0.8),
    "white": ("#e4e2da", 0.6),
    "glazing": ("#9fb0b6", 0.3),
    "glass": ("#2b3034", 0.25),
}

Plan = list[tuple[float, float]]

#: Where each front starts, and the way it runs (degrees from east, anticlockwise).
FRONTS: dict[str, tuple[tuple[float, float], float]] = {
    "one lambton": ((-19.39, -0.58), -68.7),
    "one customhouse": ((4.21, -35.05), 66.0),
    "corner": ((-4.0, -42.0), -1.35),
    "two": ((-27.85, 24.88), -71.55),
    "three customhouse": ((18.26, -4.36), 66.05),
    "three hunter": ((29.34, 20.61), 156.15),
    "four": ((11.11, 28.64), 156.15),
}

#: Roofs: corner points (east, north, height) and the triangles between them, fitted to LiDAR.
ONE = (
    {"a1": (-18.35, -0.5, 21.83), "a2": (-4.44, -36.18, 21.64), "a3": (-3.5, -40.8, 21.7),
     "a4": (1.1, -40.8, 21.7), "b1": (1.43, -38.85, 21.68), "b2": (14.07, -10.43, 21.75),
     "g1": (-15.74, -0.41, 20.38), "g2": (-3.03, -33.41, 20.35), "g3": (0.54, -34.35, 20.59),
     "g4": (12.6, -7.52, 20.47), "r1": (-9.61, 1.95, 22.91), "r2": (-0.08, -22.78, 22.86),
     "v1": (-2.8, 3.5, 20.28), "v2": (2.85, -12.0, 20.35), "v3": (2.84, -20.32, 21.47),
     "s1": (7.44, -11.07, 21.65), "s2": (3.68, -19.62, 21.65)},
    "a1 a2 g2,a1 g2 g1,a2 a3 g2,a3 a4 g3,a3 g3 g2,a4 b1 g3,b1 b2 g4,b1 g4 g3,g1 g2 r2,g1 r2 r1,"
    "g2 g3 r2,r1 r2 v3,r1 v3 v2,r1 v2 v1,r2 g3 s2,r2 s2 v3,v3 s2 s1,v3 s1 v2,g3 g4 s1,g3 s1 s2",
)  # fmt: skip
TWO = (
    {"e1": (-26.05, 24.53, 21.86), "e2": (-23.41, 18.7, 22.14), "q1": (-22.23, 13.1, 24.15),
     "e3": (-19.62, 7.8, 22.02), "e4": (-18.1, 0.72, 21.77), "m1": (-11.9, 1.2, 24.05),
     "m2": (-16.43, 15.17, 24.06), "m3": (-17.7, 20.9, 24.14), "k1": (-23.2, 23.4, 22.83),
     "w1": (-4.6, 3.0, 21.43), "w2": (-7.8, 16.4, 21.04), "t1": (-0.9, 4.2, 22.17),
     "t2": (-4.6, 15.0, 22.25), "x3": (2.2, 11.4, 21.1)},
    "e1 k1 e2,e2 k1 m3,e2 m3 m2,e2 m2 q1,q1 m2 e3,e3 m2 m1,e3 m1 e4,m1 m2 w1,m2 w2 w1,m2 m3 w2,"
    "w1 w2 t2,w1 t2 t1,t1 t2 x3",
)  # fmt: skip
THREE = (
    {"c1": (16.77, -3.04, 18.06), "c2": (26.79, 19.53, 18.39), "c3": (10.79, 26.63, 18.29),
     "c4": (-0.6, 4.2, 17.99), "d1": (15.9, -3.2, 18.16), "R1": (13.95, 3.49, 20.51),
     "R2": (19.86, 17.27, 20.43), "R3": (12.56, 20.3, 20.44), "R4": (6.75, 6.88, 20.5),
     "i1": (12.02, 9.24, 18.3), "i2": (13.87, 14.81, 17.99), "i3": (7.67, 18.63, 18.59),
     "i4": (4.67, 13.22, 18.02), "w": (2.6, 11.4, 17.97), "wn": (9.1, 20.2, 18.89)},
    "c1 c2 R2,c1 R2 R1,c2 c3 R3,c2 R3 R2,c1 R1 d1,d1 R1 R4,d1 R4 c4,c4 R4 w,R1 R2 i2,R1 i2 i1,"
    "R2 R3 i3,R2 i3 i2,R1 i1 i4,R1 i4 R4,R4 i4 w,i1 i2 i3,i1 i3 i4,R3 c3 wn,R3 wn i3",
)  # fmt: skip
FOUR = (
    {"f1": (2.0, 31.6, 16.55), "f2": (10.0, 28.0, 16.39), "f3": (7.9, 23.2, 16.22),
     "f4": (0.1, 26.8, 16.57), "y1": (6.03, 29.8, 18.02), "y2": (3.78, 25.69, 18.94)},
    "f1 y1 y2,f1 y2 f4,f2 f3 y2,f2 y2 y1,f4 y2 f3",
)  # fmt: skip
FOUR_BEHIND = (
    {"h1": (-0.4, 26.7, 20.46), "h2": (7.9, 22.9, 20.45), "h3": (6.8, 19.3, 22.45),
     "h4": (-1.9, 22.9, 22.62)},
    "h1 h2 h3,h1 h3 h4",
)  # fmt: skip
#: Over the court at the back of No. 1: the glass, the lean-to round it, a lower box beside it.
COURT_GLASS = (
    {"k1": (1.0, 0.2, 22.49), "k2": (3.8, -8.3, 24.09), "k3": (10.3, -5.5, 22.95),
     "k4": (12.0, -1.4, 21.95), "k5": (1.0, 2.9, 21.98)},
    "k1 k2 k3,k1 k3 k4,k1 k4 k5",
)  # fmt: skip
COURT_ROOF = (
    {"o1": (3.9, -8.6, 23.27), "o2": (10.5, -5.8, 23.12), "o3": (12.3, -1.6, 23.1),
     "o4": (14.6, -2.9, 22.44), "o5": (12.6, -7.1, 22.73), "o6": (4.6, -10.6, 22.54)},
    "o1 o6 o5,o1 o5 o2,o2 o5 o4,o2 o4 o3",
)  # fmt: skip
COURT_BOX = (
    {"u1": (-0.7, 3.5, 22.11), "u2": (-1.2, 0.2, 22.32), "u3": (1.9, -10.9, 21.6),
     "u4": (4.0, -10.9, 21.84), "u5": (3.5, -8.4, 22.1), "u6": (0.8, 0.6, 22.1),
     "u7": (0.8, 3.2, 22.3)},
    "u1 u2 u6,u1 u6 u7,u2 u3 u5,u2 u5 u6,u3 u4 u5",
)  # fmt: skip


def _bow(half: float, rise: float, z: float, steps: int = 5) -> Section:
    """The top of a flat arch, from right to left."""
    return [(half * math.cos(math.pi * k / steps), z + rise * math.sin(math.pi * k / steps))
            for k in range(steps + 1)]  # fmt: skip


def _along(front: str, s: float, out: float) -> tuple[float, float]:
    """East and north of a point ``s`` along a front and ``out`` in front of it."""
    (x, y), deg = FRONTS[front]
    c, n = math.cos(math.radians(deg)), math.sin(math.radians(deg))
    return x + s * c + out * n, y + s * n - out * c


class _Front(Walls):
    """A piece of a front in its own axes: the front's line is y = 0 and the street is -y."""

    def __init__(self, name: str) -> None:
        super().__init__(Model(name))

    def on(self, material: str, section: Section, at: float, out: float, deep: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        """A flat shape at ``at``, from ``deep`` behind to ``out`` in front of the line."""
        self.m.prism(material, [(at + u, z) for u, z in section], "y", -out, deep - out)

    def band(self, material: str, x0: float, x1: float, z0: float, z1: float, out: float, back: float = 0.8) -> None:  # noqa: E501  # fmt: skip
        self.box(material, x0, x1, -out, back, z0, z1)

    def sash(self, at: float, half: float, z0: float, z1: float, out: float) -> None:
        self.on("glass", rect(half, z0, z1), at, out + 0.02)

    def hood(self, at: float, half: float, z: float, rise: float, bowed: bool, out: float) -> None:
        top = _bow(half, rise, z) if bowed else [(half, z), (0.0, z + rise), (-half, z)]
        self.on("stone", [(-half, z - 0.15), (half, z - 0.15), *top], at, out, 0.7)

    def brackets(self, x0: float, x1: float, step: float, z0: float, z1: float, back: float, out: float) -> None:  # noqa: E501  # fmt: skip
        """The row of brackets under a cornice."""
        n = max(1, round((x1 - x0) / step))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.m.prism("stone", [(-back, z0), (-back, z1), (-out, z1)], "x", x - 0.15, x + 0.15)

    def pediment(self, at: float, half: float, z: float, rise: float, out: float, deep: float) -> None:  # noqa: E501  # fmt: skip
        """A gable: a sunk face between two sloping mouldings, with a roof behind."""
        self.on("wall", [(-half + 0.3, z), (half - 0.3, z), (0.0, z + rise - 0.2)], at, out - 0.3, deep)  # noqa: E501  # fmt: skip
        t = 0.36
        for side in (-1, 1):
            slope = [(side * half, z), (0.0, z + rise), (0.0, z + rise - t), (side * (half - 2.0 * t), z)]  # noqa: E501  # fmt: skip
            self.on("stone", slope, at, out, deep + 0.3)

    def chimney(self, at: float, pots: bool, z0: float = 21.0) -> None:
        """A pier of No. 1's parapet, with a pair of pots one behind the other."""
        self.box("stone", at - 0.55, at + 0.55, 0.35, 1.7, z0, 22.9)
        cap: Section = [(at - 0.85, 22.72), (at + 0.85, 22.72), (at + 0.8, 22.95), (at, 23.33),
                        (at - 0.8, 22.95)]  # fmt: skip
        self.m.prism("stone", cap, "y", 0.05, 1.95)
        if pots:
            for y in (0.8, 1.4):
                self.m.rod("pots", (at, y, 23.1), (at, y, 24.32), 0.17, 0.13, 5)

    def mesh(self, material: str, roof: tuple[dict[str, Point], str], z0: float) -> None:
        """A roof of triangles, closed by upright sides and a flat bottom at ``z0``."""
        points, text = roof
        keys = list(points)
        faces: list[tuple[int, int, int]] = []
        for word in text.split(","):
            i, j, k = (keys.index(name) for name in word.split())
            (ax, ay, _), (bx, by, _), (cx, cy, _) = (points[keys[n]] for n in (i, j, k))
            left = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax) > 0
            faces.append((i, j, k) if left else (i, k, j))
        n = len(keys)
        verts: list[Point] = [points[k] for k in keys]
        verts += [(x, y, z0) for x, y, _ in points.values()]
        edges = {(f[a], f[(a + 1) % 3]) for f in faces for a in range(3)}
        tris = faces + [(n + i, n + k, n + j) for i, j, k in faces]
        for i, j in sorted(e for e in edges if (e[1], e[0]) not in edges):
            tris += [(i, n + i, n + j), (i, n + j, j)]
        self.m.add(material, verts, tris)

    def upright(self, material: str, plan: Plan, z0: float, z1: float) -> None:
        """A solid on a convex plan, anticlockwise from above."""
        n = len(plan)
        v: list[Point] = [(x, y, z) for z in (z0, z1) for x, y in plan]
        tris = [(0, k + 1, k) for k in range(1, n - 1)]
        tris += [(n, n + k, n + k + 1) for k in range(1, n - 1)]
        for k in range(n):
            j = (k + 1) % n
            tris += [(k, j, n + j), (k, n + j, n + k)]
        self.m.add(material, v, tris)

    def put(self, part: _Front, turn_deg: float, at: tuple[float, float]) -> None:
        """Adds ``part``, turned about its own origin and moved to ``at``."""
        self.m.solids += part.m.placed(turn_deg, (0, 0)).placed(0, (-at[0], -at[1])).solids

    # -- No. 1 ------------------------------------------------------------------------

    def one_upper(self, at: float, bowed: bool, face: float = -UP) -> None:
        """The first- and second-floor windows of one bay."""
        self.band("stone", at - 1.3, at + 1.3, 10.4, 11.5, face + 0.42, -face + 0.3)
        self.sash(at, 0.62, 11.6, 14.35, face + 0.05)
        for side in (-1, 1):
            x = at + side * 0.97
            self.m.rod("stone", (x, -face - 0.16, 11.5), (x, -face - 0.16, 14.5), 0.18, 0.16, 5)
            self.on("stone", rect(0.15, 16.1, 19.0), at + side * 0.93, face + 0.2)
        self.band("stone", at - 1.3, at + 1.3, 14.5, 15.3, face + 0.42, -face + 0.3)
        self.hood(at, 1.5, 15.38, 0.68, bowed, face + 0.6)
        self.band("stone", at - 1.2, at + 1.2, 15.85, 16.1, face + 0.3, -face + 0.3)
        self.on("stone", arched(0.78, 16.1, 17.95, 6), at, face + 0.1)
        self.on("glass", arched(0.57, 16.15, 17.95, 6), at, face + 0.13)
        self.band("stone", at - 1.2, at + 1.2, 18.95, 19.4, face + 0.3, -face + 0.3)

    def one_window(self, at: float) -> None:
        """A shop window of the ground floor."""
        self.on("stone", rect(0.95, 3.2, 8.75), at, 0.06 - LOW)
        self.sash(at, 0.72, 3.3, 8.45, 0.08 - LOW)

    def one_porch(self, at: float) -> None:
        """An entrance under a pediment bay: a ledge on brackets, a balcony, an arch."""
        self.band("stone", at - 3.75, at + 3.75, 9.35, 10.0, 0.8)
        self.band("stone", at - 3.9, at + 3.9, 10.0, 10.43, 1.12)
        for side in (-1, 1):
            x = at + side * 2.4
            console: Section = [(LOW, 7.0), (LOW, 9.4), (-0.75, 9.4), (-0.75, 8.8), (0.0, 7.1)]
            self.m.prism("stone", console, "x", x - 0.42, x + 0.42)
            self.band("wall", x - 0.5, x + 0.5, 4.9, 7.1, 0.05)
            self.band("ochre", x - 0.65, x + 0.65, FOOT, 4.9, 0.2)
            self.box("stone", x - 0.5, x + 0.5, -0.95, 0.1, 10.4, 11.35)
            cap = [(x - 0.55, 11.3), (x + 0.55, 11.3)] + [(x + u, z) for u, z in _bow(0.55, 0.35, 11.4)]  # noqa: E501  # fmt: skip
            self.m.prism("stone", cap, "y", -1.0, 0.1)
        self.box("stone", at - 1.95, at + 1.95, -0.85, -0.6, 10.4, 11.15)
        self.on("stone", arched(1.5, FOOT, 7.0, 10), at, 0.1 - LOW)
        self.on("glass", arched(1.05, FOOT, 7.0, 10), at, 0.14 - LOW)
        self.on("stone", rect(1.05, 6.6, 7.05), at, 0.2 - LOW)

    def one_order(self, at: float) -> None:
        """The tall flat columns on both sides of a pediment bay."""
        for side in (-1, 1):
            x = at + side * 2.2
            self.on("wall", rect(0.42, 10.4, 18.4), x, 0.2 - UP)
            self.on("stone", rect(0.5, 13.75, 14.0), x, 0.28 - UP)
            self.on("capital", [(-0.42, 18.3), (0.42, 18.3), (0.58, 19.35), (-0.58, 19.35)], x, 0.32 - UP)  # noqa: E501  # fmt: skip

    def one_cornice(self, x0: float, x1: float) -> None:
        self.band("stone", x0, x1, 19.35, 19.75, 0.22 - UP)
        self.band("wall", x0, x1, 19.75, 20.35, 0.1 - UP)
        self.brackets(x0, x1, 0.8, 19.9, 20.6, UP - 0.1, 0.42)
        self.m.prism("stone", [(1.2, 20.35), (-0.05, 20.4), (-0.5, 20.62), (-0.57, 20.95),
                               (0.6, 21.2), (1.2, 21.2)], "x", x0, x1)  # fmt: skip

    def one_side(self, end: float, bays: list[float], ends: tuple[float, float], piers: list[tuple[float, bool]], x0: float) -> None:  # noqa: E501  # fmt: skip
        """A long front of No. 1, from ``x0`` to ``end``."""
        lo, hi = ends
        self.band("ochre", x0, end, FOOT, 3.0, 0.1 - LOW)
        self.band("stone", x0, end, 9.2, 9.45, 0.1 - LOW)
        self.band("stone", x0, end, 10.05, 10.43, 0.27)
        self.band("stone", x0, end, 15.05, 15.3, 0.16 - UP)
        self.one_cornice(x0, end)
        for at in bays:
            self.one_upper(at, bowed=False)
            self.one_window(at)
        for at in ends:
            self.one_upper(at, bowed=True)
            self.one_porch(at)
            self.one_order(at)
            self.pediment(at, 3.15, 20.95, 1.97, 0.57, 2.6)
        self.box("stone", lo - 2.5, hi + 2.5, 0.75, 1.1, 21.0, 22.45)
        self.box("stone", lo - 2.5, hi + 2.5, 0.65, 1.3, 22.4, 22.66)
        for at, pots in piers:
            self.chimney(at, pots)


def _bodies(w: _Front) -> None:
    """The walls behind the fronts, up to just under the roofs."""
    lq, cq, two = "one lambton", "one customhouse", "two"
    for mat, back, z0, z1 in (("wall", LOW, FOOT, 10.3), ("wall", UP, 10.2, 20.2)):
        w.upright(mat, [_along(lq, 0.0, -back), _along(lq, 43.6, -back), _along(cq, -6.8, -back),
                        _along(cq, 33.9, -back), (-0.86, 4.07), (-8.4, 2.18)], z0, z1)  # fmt: skip
        w.upright(mat, [_along(two, 0.0, -back), _along(two, 26.3, -back), (-8.4, 2.18),
                        (-5.6, 15.3)], z0, min(z1, 20.9))  # fmt: skip
    w.upright("wall", [_along(two, 0.0, -UP), _along(two, 26.3, -UP), (-8.4, 2.18), (-5.6, 15.3)], 20.1, 21.0)  # noqa: E501  # fmt: skip
    w.upright("wall", [(-8.4, 2.18), (-0.86, 4.07), (2.39, 11.38), (-5.6, 15.2)], FOOT, 21.0)
    c, h = "three customhouse", "three hunter"
    for mat, back, z0, z1 in (("ochre", 0.45, FOOT, 7.9), ("wall", 0.75, 7.8, 17.9)):
        # the front to Customhouse Quay stands 0.2 m back from its line, the other 0.1 m out
        corner = _along(c, 27.32 + 0.1 - back, -back - 0.2)
        w.upright(mat, [(-0.86, 4.07), _along(c, 0.0, -back - 0.2), corner, (6.58, 12.17), (2.39, 10.6)], z0, z1)  # noqa: E501  # fmt: skip
        w.upright(mat, [(6.58, 12.17), corner, _along(h, 19.9, -back + 0.1), (8.2, 22.1)], z0, z1)
    # No. 4: a low part on the street, a sloping one and a taller, later one behind
    f = "four"
    w.upright("wall", [_along(f, 0.0, -0.4), _along(f, 9.75, -0.4), (0.93, 29.79), (-0.4, 26.7), (7.9, 22.9)], FOOT, 16.2)  # noqa: E501  # fmt: skip
    w.upright("wall", [(-2.2, 22.9), (7.3, 18.6), (9.98, 19.82), (7.99, 22.95), (-0.45, 26.75)], FOOT, 20.3)  # noqa: E501  # fmt: skip
    w.upright("wall", [(-5.53, 15.56), (2.39, 11.8), (6.5, 13.2), (7.6, 17.9), (-2.4, 22.2)], FOOT, 25.75)  # noqa: E501  # fmt: skip
    w.upright("wall", [(6.6, 12.4), (7.6, 12.2), (9.8, 19.6), (8.8, 20.1)], FOOT, 22.6)


def _roofs(w: _Front) -> None:
    w.mesh("roof", ONE, 20.1)
    w.mesh("roof", TWO, 20.8)
    w.mesh("roof", THREE, 17.7)
    w.mesh("roof", FOUR, 16.0)
    w.mesh("roof", FOUR_BEHIND, 20.2)
    w.mesh("glazing", COURT_GLASS, 20.0)
    w.mesh("white", COURT_ROOF, 20.0)
    w.mesh("white", COURT_BOX, 20.0)
    w.box("white", -5.0, -3.6, 5.5, 7.3, 21.0, 23.5)
    # the glazed lantern near the corner
    w.box("roof", -2.35, 0.75, -30.3, -25.7, 20.6, 22.0)
    w.box("glass", -2.25, 0.65, -30.2, -25.8, 22.0, 23.0)
    gable: Section = [(-2.6, 22.95), (0.99, 22.95), (0.99, 23.05), (-0.8, 23.95), (-2.6, 23.05)]
    w.m.prism("white", gable, "y", -30.5, -25.5)
    w.m.rod("white", (-1.25, -40.3, 21.5), (-1.25, -40.3, 28.35), 0.06, 0.04, 6)


def _number_one(w: _Front) -> None:
    f = _Front("lambton")
    f.one_side(43.7, [7.05, 11.5, 16.0, 20.5, 25.05, 29.6, 34.2], (2.62, 39.93),
               [(0.4, False), (4.8, False), (9.15, True), (13.65, True), (18.15, True),
                (22.6, True), (27.1, True), (31.6, True), (37.4, False), (42.6, False)],
               0.0)  # fmt: skip
    w.put(f, FRONTS["one lambton"][1], FRONTS["one lambton"][0])
    f = _Front("customhouse")
    f.one_side(33.7, [2.75, 7.3, 11.8, 16.25, 20.75, 25.3], (-3.35, 30.56),
               [(-5.9, False), (-0.8, False), (5.1, True), (9.6, True), (14.0, True),
                (18.5, True), (23.0, True), (28.3, False), (32.8, False)], -6.9)  # fmt: skip
    w.put(f, FRONTS["one customhouse"][1], FRONTS["one customhouse"][0])
    # the corner: a round ground floor, one bay over it, an attic
    f = _Front("corner")
    f.one_upper(2.95, bowed=True)
    f.one_cornice(0.5, 5.4)
    f.band("stone", 0.9, 5.0, 15.05, 15.3, 0.16 - UP)
    f.box("stone", 1.0, 4.9, 0.55, 2.0, 21.0, 21.85)
    f.box("wall", 1.2, 4.7, 0.8, 2.0, 21.85, 23.4)
    f.box("stone", 1.1, 4.8, 0.7, 2.0, 22.85, 23.05)
    f.on("stone", [(-1.75, 23.4), (1.75, 23.4), *_bow(1.75, 0.5, 23.42, 8)], 2.95, -0.65, 1.2)
    f.box("stone", 1.5, 4.4, 0.95, 2.3, 23.4, 24.12)
    for x in (0.7, 5.2):
        f.box("stone", x - 0.4, x + 0.4, 0.95, 2.4, 21.0, 23.1)
        f.box("stone", x - 0.52, x + 0.52, 0.85, 2.6, 22.95, 23.35)
    w.put(f, FRONTS["corner"][1], FRONTS["corner"][0])
    # the ground floor bows out between the two porches
    for mat, radius, half, z0, z1 in (
        ("ochre", 4.65, 2.6, FOOT, 4.6), ("ochre", 4.75, 2.65, 4.6, 4.9),
        ("wall", 4.2, 2.35, 4.9, 9.3), ("stone", 4.3, 2.45, 9.3, 10.0),
        ("stone", 4.5, 2.8, 10.0, 10.43), ("stone", 4.3, 2.45, 10.4, 11.3),
    ):  # fmt: skip
        full = math.asin(half / radius)
        bow = [(radius * math.sin(a), -radius * math.cos(a))
               for a in (full * (k / 6 - 1) for k in range(13))]  # fmt: skip
        back = 2.9 if z0 < 10.4 else 3.55
        w.upright(mat, [(x - 1.05, y - 38.45) for x, y in [*bow, (half, -back), (-half, -back)]], z0, z1)  # noqa: E501  # fmt: skip


def _number_two(w: _Front) -> None:
    """Four storeys, the same to the left and right of the middle."""
    f, mid, end = _Front("two"), 12.96, 26.2
    for mat, z0, z1, out in (("ochre", FOOT, 2.9, 0.1 - LOW), ("stone", 9.2, 9.9, 0.15),
                             ("stone", 13.0, 13.2, 0.14 - UP), ("stone", 16.9, 17.3, 0.2 - UP),
                             ("stone", 17.9, 18.35, 0.35),
                             ("stone", 21.2, 21.5, 0.1 - UP)):  # fmt: skip
        f.band(mat, 0.05, end, z0, z1, out)
    f.band("wall", 0.05, end, 20.9, 22.1, -UP, 1.6)
    f.brackets(0.1, end, 0.95, 21.55, 22.1, UP, 0.4)
    f.m.prism("stone", [(1.3, 22.0), (0.0, 22.05), (-0.45, 22.15), (-0.55, 22.45), (0.4, 22.5),
                        (1.3, 22.5)], "x", 0.05, end)  # fmt: skip
    f.box("stone", 0.05, end, 0.45, 0.85, 22.4, 23.25)
    f.box("stone", 0.05, end, 0.2, 1.3, 23.2, 23.47)
    f.pediment(2.74, 1.9, 22.45, 0.78, 0.55, 1.6)
    f.pediment(23.13, 1.9, 22.45, 0.78, 0.55, 1.6)
    f.pediment(mid, 4.6, 22.45, 1.55, 0.55, 2.2)
    f.box("stone", 11.8, 14.1, 0.6, 2.5, 22.5, 25.6)
    f.m.prism("stone", [(11.6, 25.5), (14.3, 25.5), *[(mid + u, z) for u, z in _bow(1.35, 0.4, 25.7)]], "y", 0.4, 2.7)  # noqa: E501  # fmt: skip
    for x in (0.5, mid - 7.15, mid - 3.2, mid + 3.2, mid + 7.15, 25.75):  # the giant order
        f.on("wall", rect(0.42, 9.9, 16.2), x, 0.3 - UP)
        f.on("stone", [(-0.42, 16.1), (0.42, 16.1), (0.56, 16.95), (-0.56, 16.95)], x, 0.4 - UP)
        f.on("stone", rect(0.4, 18.3, 21.3), x, 0.16 - UP)
    for at, wide, bowed in ((2.95, True, True), (7.78, False, False), (mid, True, True),
                            (18.14, False, False), (22.97, True, True)):  # fmt: skip
        f.hood(at, 1.45, 13.25, 0.6, bowed, 0.6 - UP)
        spread = 2.2 if at == mid else 1.75
        lights = [(at, 0.62)] + ([(at - spread, 0.42), (at + spread, 0.42)] if wide else [])
        for x, half in lights:
            f.on("stone", rect(half + 0.28, 9.95, 13.05), x, 0.1 - UP)
            f.sash(x, half, 10.3, 12.6, 0.12 - UP)
            f.on("stone", rect(half + 0.28, 14.0, 16.8), x, 0.1 - UP)
            f.sash(x, half, 14.3, 16.45, 0.12 - UP)
            f.on("stone", rect(half + 0.2, 18.75, 21.1), x, 0.08 - UP)
            f.sash(x, half, 18.95, 20.85, 0.1 - UP)
            if at != mid:
                f.on("stone", arched(half + 0.25, 3.0, 6.9, 6), x, 0.06 - LOW)
                f.on("glass", arched(half, 3.1, 6.9, 6), x, 0.1 - LOW)
    # the main door, under a pediment
    f.on("glass", rect(1.2, FOOT, 6.6), mid, 0.12 - LOW)
    for side in (-1, 1):
        f.band("stone", mid + side * 1.7 - 0.35, mid + side * 1.7 + 0.35, FOOT, 7.2, 0.25)
    f.band("stone", mid - 2.4, mid + 2.4, 7.2, 7.7, 0.55)
    f.hood(mid, 2.4, 7.8, 0.9, False, 0.55)
    w.put(f, FRONTS["two"][1], FRONTS["two"][0])


def _number_three(w: _Front) -> None:
    for name, end, mid, bays, piers, shift in (
        ("three customhouse", 27.6, 13.16, [2.0, 5.35, 8.65, 17.8, 20.85, 24.3], [0.35, 3.7, 7.0, 19.2, 22.5, 26.1], -0.2),  # noqa: E501
        ("three hunter", 19.9, 10.91, [3.05, 6.6, 15.25, 18.45], [1.2, 4.9, 16.9, 19.5], 0.1),
    ):  # fmt: skip
        f = _Front(name)
        f.band("stone", 0.0, end, 7.2, 7.6, -0.2)
        f.band("stone", 0.0, end, 7.6, 8.02, 0.05)
        f.band("ochre", 0.0, end, FOOT, 2.7, -0.15)
        f.band("stone", 0.0, end, 13.2, 13.75, -0.45)
        f.band("stone", 0.0, end, 13.75, 14.1, -0.2)
        f.band("stone", 0.0, end, 17.0, 17.4, -0.45)
        f.brackets(0.0, end, 0.95, 17.6, 18.3, 0.6, 0.0)
        f.band("stone", 0.0, end, 18.3, 18.7, 0.02, 1.4)
        f.box("stone", 0.0, end, 0.6, 0.9, 18.6, 20.0)
        f.box("stone", 0.0, end, 0.45, 1.05, 19.95, 20.2)
        for x in piers:
            f.box("stone", x - 0.4, x + 0.4, 0.35, 1.4, 18.6, 20.8)
            f.box("stone", x - 0.55, x + 0.55, 0.25, 1.6, 20.75, 21.12)
        for at in [*bays, mid]:
            bowed = at == mid or [*bays, mid].index(at) % 2 == 1
            f.sash(at, 0.58, 9.1, 11.65, -0.55)
            for side in (-1, 1):
                x = at + side * 0.92
                f.on("stone", rect(0.16, 8.9, 11.8), x, -0.4)
                f.on("glass", arched(0.29, 14.35, 16.05, 4), at + side * 0.55, -0.46)
            f.band("stone", at - 1.15, at + 1.15, 11.75, 12.15, -0.3)
            f.on("stone", rect(1.05, 14.1, 16.6), at, -0.5)
            f.hood(at, 1.25, 12.25, 0.62, bowed, -0.15)
            if at != mid:
                f.on("stone", arched(0.95, 3.3, 6.1, 6), at, -0.3)
                f.on("glass", arched(0.7, 3.4, 6.1, 6), at, -0.27)
        for x in [p for p in piers if 0.4 < p < end - 0.45] + [mid - 1.75, mid + 1.75]:
            f.on("stone", rect(0.33, 8.0, 13.2), x, -0.5)
            f.on("stone", rect(0.3, 14.1, 17.0), x, -0.5)
        # the middle bay stands a little forward, with a small gable between two chimneys
        f.on("glass", arched(1.0, FOOT, 5.9), mid, -0.24)
        for side in (-1, 1):
            f.band("ochre", mid + side * 1.6 - 0.4, mid + side * 1.6 + 0.4, FOOT, 7.2, 0.0)
        f.band("stone", mid - 2.6, mid + 2.6, 7.6, 8.02, 0.3)
        f.band("stone", mid - 2.6, mid + 2.6, 18.3, 18.7, 0.2, 1.4)
        f.box("stone", mid - 1.65, mid + 1.65, 0.6, 1.5, 18.6, 20.95)
        f.m.prism("stone", [(mid - 1.75, 20.93), (mid + 1.75, 20.93), (mid, 21.73)], "y", 0.45, 1.9)
        for side in (-1, 1):
            a = mid + side * 2.45
            f.box("stone", a - 0.85, a + 0.85, 0.4, 3.0, 18.5, 20.97)
            f.box("stone", a - 0.5, a + 0.5, 0.9, 2.6, 20.9, 22.5)
            f.box("stone", a - 0.68, a + 0.68, 0.7, 2.8, 22.45, 22.72)
        (x0, y0), deg = FRONTS[name]
        a = math.radians(deg)
        w.put(f, deg, (x0 + shift * math.sin(a), y0 - shift * math.cos(a)))


def _number_four(w: _Front) -> None:
    f = _Front("four")
    f.band("ochre", 0.0, 9.75, FOOT, 3.0, -0.2)
    for z0, z1, out in ((7.9, 8.4, 0.25), (11.9, 12.32, 0.22), (16.7, 17.35, 0.3)):
        f.band("stone", 0.0, 9.75, z0, z1, out)
    f.box("stone", 0.0, 9.75, 0.15, 0.55, 17.3, 18.5)
    for x in (2.5, 8.4):
        f.box("stone", x - 0.95, x + 0.95, 0.05, 0.75, 17.3, 18.95)
        f.on("stone", [(-0.95, 18.9), (0.95, 18.9), *_bow(0.95, 0.5, 18.95)], x, -0.05, 0.7)
    w.put(f, FRONTS["four"][1], FRONTS["four"][0])


def build() -> Model:
    """The building on the map grid, with the anchor at height 0."""
    w = _Front("old_bank_arcade_wellington")
    _bodies(w)
    _roofs(w)
    _number_one(w)
    _number_two(w)
    _number_three(w)
    _number_four(w)
    return w.m.placed(0.0, (0.0, 0.0), DATUM)
