# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Public Trust Building, Wellington (John Campbell and Llewelyn Richards, 1909).

The record beside this file (``public_trust_wellington.json``) gives the sources, the
rights and the position.

Built in the building's own axes and turned at the end: x runs along Stout Street, away
from the tower, and the Stout Street front faces -y. Heights are metres above NZVD2016,
lowered to the anchor at the end.

**Measured** in the open 2019 Wellington LiDAR: the lines of both fronts, the cornices and
ledges, the round gables, the tower's radius at each height, the dome, every roof, the low
roofs at the back.

**Measured in the architect's elevation to Stout Street**, published in 1907 and scaled to
the LiDAR: every window of that front and the tower, the columns, the dormers.

**From photographs of 2011 and later:** the curved balconies under the gables, which the
elevation doesn't have, the entrance, the colours. The front to Lambton Quay is one bay of
the same design as the two on Stout Street, and is built from the same parts.

**Simplified or left out:** all carving, lettering and signs, the joints in the stone. **Not
seen in any open photograph:** the back. Its walls are plain.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import disc
from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Section, Walls, arched, rect

#: Anticlockwise from east to the x axis.
TURN_DEG = 34.3
#: The pavement at the entrance, which is height 0 in the finished model.
DATUM = 1.9
FOOT = 1.4
#: The ground floor's face to Stout Street, and how far the walls above stand behind it.
FACE, BACK = -7.93, 0.45
#: The far end, against the next building, and the wall of the light well.
END, REAR = 22.07, 3.25
#: The middle of the round tower, and the way its entrance faces (degrees from x).
TOWER, AXIS = (-20.62, -3.55), -150.5
#: The middles of the two gabled bays on Stout Street. Where the plan was scaled: metres
#: to a pixel of the elevation, and the first gable's pixel.
GABLES = (-14.03, 9.46)
PIXEL, GABLE_PX = 0.05003, 253.5
#: The north end of the front to Lambton Quay, the way it runs, and the middle of its bay.
QUAY, QUAY_DEG, QUAY_BAY = (-18.53, 8.62), -121.0, 4.7
#: Tops of the ground floor's ledge, the main cornice and the parapet.
LEDGE, CORNICE, PARAPET = 9.45, 21.75, 22.55

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#b8a78c", 0.85),
    "ashlar": ("#aea188", 0.9),
    "brick": ("#8a3f33", 0.85),
    "render": ("#a8a398", 0.9),
    "slate": ("#50565b", 0.7),
    "roof": ("#8c908f", 0.7),
    "copper": ("#6f9d8b", 0.6),
    "porphyry": ("#6b453d", 0.5),
    "glass": ("#2c353b", 0.25),
    "white": ("#dcdad2", 0.6),
}

Plan = list[tuple[float, float]]


def _x(px: float) -> float:
    """Along Stout Street, from a pixel of the elevation."""
    return GABLES[0] + (px - GABLE_PX) * PIXEL


def _quay(s: float, out: float) -> tuple[float, float]:
    """A point ``s`` along the front to Lambton Quay and ``out`` in front of it."""
    a = math.radians(QUAY_DEG)
    return (QUAY[0] + s * math.cos(a) + out * math.sin(a),
            QUAY[1] + s * math.sin(a) - out * math.cos(a))  # fmt: skip


def _bow(half: float, rise: float, z: float, steps: int = 6) -> Section:
    """The top of a flat arch, from right to left."""
    return [(half * math.cos(math.pi * k / steps), z + rise * math.sin(math.pi * k / steps))
            for k in range(steps + 1)]  # fmt: skip


class _Front(Walls):
    """A piece of a front in its own axes: the ground floor's face is y = 0 and looks to -y."""

    def __init__(self, name: str) -> None:
        super().__init__(Model(name))

    def on(self, material: str, section: Section, at: float, z: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        """A flat shape at ``at``, raised by ``z``, from ``deep`` behind to ``out`` in front."""
        self.m.prism(material, [(at + u, z + v) for u, v in section], "y", -out, deep - out)

    def sash(self, at: float, half: float, z0: float, z1: float, face: float) -> None:
        self.on("glass", rect(half, z0, z1), at, 0, face + 0.03, 0.2)
        self.on("white", rect(half, z0 + 0.52 * (z1 - z0), z0 + 0.52 * (z1 - z0) + 0.07), at, 0, face + 0.05, 0.1)  # noqa: E501  # fmt: skip

    def arch(self, at: float, half: float = 0.78, sill: float = 4.05, spring: float = 6.33) -> None:
        """A round-headed opening of the ground floor."""
        self.on("stone", arched(half + 0.17, sill - 0.12, spring), at, 0, 0.06)
        self.on("glass", arched(half, sill, spring), at, 0, 0.09)
        self.on("white", rect(half, spring - 0.12, spring), at, 0, 0.11, 0.1)
        self.on("ashlar", [(-0.2, 7.05), (0.2, 7.05), (0.34, 8.75), (-0.34, 8.75)], at, 0, 0.14)

    def low(self, at: float, bowed: bool, face: float = -BACK) -> None:
        """A first-floor window: a stone frame and a small gable, pointed or bowed."""
        self.on("stone", rect(0.93, LEDGE, 12.7), at, 0, face + 0.09)
        self.sash(at, 0.55, 9.73, 11.95, face + 0.1)
        top = _bow(1.05, 0.62, 12.7, 6) if bowed else [(1.05, 12.7), (0.0, 13.35), (-1.05, 12.7)]
        self.on("stone", [(-1.05, 12.5), (1.05, 12.5), *top], at, 0, face + 0.4, 0.6)

    def high(self, at: float, face: float = -BACK, half: float = 0.55) -> None:
        """A second-floor window."""
        self.on("stone", rect(half + 0.36, 13.75, 17.0), at, 0, face + 0.09)
        self.on("stone", rect(half + 0.5, 13.55, 13.8), at, 0, face + 0.3, 0.5)
        self.sash(at, half, 14.05, 16.15, face + 0.1)

    def dormer(self, at: float, bowed: bool) -> None:
        """``y`` runs back from the parapet into the slope of the roof."""
        top = _bow(0.85, 0.4, 24.6, 6) if bowed else [(0.85, 24.6), (0.0, 25.05), (-0.85, 24.6)]
        self.on("copper", rect(0.72, 22.3, 24.6), at, 0, -1.05, 2.6)
        self.on("copper", [(-0.85, 24.5), (0.85, 24.5), *top], at, 0, -0.95, 3.0)
        self.sash(at, 0.48, 22.75, 24.3, -1.05)

    def ledges(self, x0: float, x1: float) -> None:
        """The bands of stone that run along a front between its bays."""
        up = BACK
        for z0, z1, out, mat in (
            (FOOT, 3.75, 0.12, "ashlar"),
            (3.6, 3.85, 0.2, "stone"),
            (8.85, 9.1, 0.2, "stone"),
            (9.1, LEDGE, 0.43, "stone"),
            (12.0, 12.7, 0.03 - up, "stone"),
            (13.6, 13.85, 0.08 - up, "stone"),
            (16.2, 17.0, 0.04 - up, "stone"),
            (16.95, 17.15, 0.25 - up, "stone"),
            (17.85, 18.1, 0.3 - up, "stone"),
            (18.1, 20.3, 0.02 - up, "stone"),
            (20.3, 21.25, 0.22 - up, "stone"),
            (21.25, CORNICE, 0.32, "stone"),
            (CORNICE, PARAPET, 0.02 - up, "stone"),
        ):
            self.box(mat, x0, x1, -out, BACK + 0.35, z0, z1)

    def column(self, at: float, out: float, z0: float, z1: float, r: float, material: str = "stone") -> None:  # noqa: E501  # fmt: skip
        self.m.rod(material, (at, -out, z0), (at, -out, z1), r, 0.87 * r, 10)
        self.box("stone", at - 1.3 * r, at + 1.3 * r, -out - 1.3 * r, -out + 1.3 * r, z0, z0 + 0.6 * r)  # noqa: E501  # fmt: skip
        self.box("stone", at - 1.35 * r, at + 1.35 * r, -out - 1.35 * r, -out + 1.35 * r, z1 - 0.4, z1)  # noqa: E501  # fmt: skip

    def gable(self) -> None:
        """A bay with two pairs of columns under a round gable, 9.8 m wide, middle at 0."""
        self.box("ashlar", -4.9, 4.9, -0.12, 0.8, FOOT, 3.75)
        for z0, z1, out in ((3.6, 3.85, 0.2), (8.85, 9.1, 0.2), (9.1, LEDGE, 0.43)):
            self.box("stone", -4.9, 4.9, -out, 0.8, z0, z1)
        self.arch(-1.5)
        self.arch(1.5)
        # first floor: three windows between stone piers, a balcony over them
        self.box("stone", -2.7, 2.7, BACK - 0.02, 1.0, LEDGE, 13.0)
        for at, half in ((-1.57, 0.47), (0.0, 0.55), (1.57, 0.47)):
            self.sash(at, half, 9.73, 11.95, 0.02 - BACK)
        for at in (-0.82, 0.82):
            self.column(at, 0.17 - BACK, LEDGE, 12.05, 0.2)
        ring: list[tuple[float, float]] = [(2.5 * math.cos(math.pi * k / 8), -0.05 - 0.75 * math.sin(math.pi * k / 8)) for k in range(9)]  # noqa: E501  # fmt: skip
        plan = [*reversed(ring), (2.5, 0.8), (-2.5, 0.8)]
        self.upright("stone", plan, 12.35, 13.65)
        for side in (-1, 1):
            a, b = sorted((side * 2.65, side * 4.6))
            self.box("stone", a, b, -0.12, 0.9, LEDGE, 13.4)
            self.box("stone", a - 0.05, b + 0.05, -0.62, 0.9, 13.3, 14.25)
            for at in (side * 3.05, side * 4.15):  # the carved brackets, as plain blocks
                self.m.prism("stone", [(0.0, 12.0), (0.0, 13.35), (-0.55, 13.35), (-0.55, 12.9)],
                             "x", at - 0.38, at + 0.38)  # fmt: skip
            self.box("brick", a, b, 0.1, 0.9, 14.25, 20.2)
            for at in (side * 2.96, side * 3.87):
                self.column(at, 0.22, 14.25, 20.2, 0.34)
            self.box("stone", a - 0.05, b + 0.05, -0.5, 0.9, 20.2, 21.3)
            self.box("stone", a - 0.2, b + 0.3 * (side > 0), -0.62, 0.9, 21.3, CORNICE)
        # second floor and the great window
        self.high(-1.0, half=0.49)
        self.high(1.0, half=0.49)
        self.box("stone", -2.65, 2.65, BACK - 0.2, 1.0, 16.95, 17.15)
        self.box("stone", -1.95, 1.95, BACK - 0.05, 1.0, 17.15, 17.85)
        self.box("stone", -2.65, 2.65, BACK - 0.25, 1.0, 17.85, 18.1)
        self.on("stone", arched(1.85, 18.1, 19.3), 0, 0, 0.1 - BACK)
        self.on("glass", arched(1.42, 18.25, 19.3, 10), 0, 0, 0.14 - BACK)
        for at in (-0.5, 0.5):
            self.on("white", rect(0.05, 18.25, 20.5), at, 0, 0.17 - BACK, 0.1)
        self.on("white", rect(1.42, 19.28, 19.4), 0, 0, 0.17 - BACK, 0.1)
        self.box("stone", -2.65, 2.65, BACK - 0.03, 1.0, 20.2, CORNICE)
        # the round gable: a hood in front, the vault behind it
        r, mid = 5.93, 18.93
        full = math.acos((CORNICE - mid) / r)
        arc = [(r * math.sin(full - 2 * full * k / 16), mid + r * math.cos(full - 2 * full * k / 16)) for k in range(17)]  # noqa: E501  # fmt: skip
        self.on("stone", [(u * 0.955, max(CORNICE, z - 0.32)) for u, z in arc], 0, 0, -0.35, 1.2)
        inner = [(0.93 * u, mid + 0.93 * (z - mid)) for u, z in arc]
        for k in range(16):
            piece = [inner[k], arc[k], arc[k + 1], inner[k + 1]]
            self.m.prism("stone", piece, "y", -0.82, 1.35)
        self.on("roof", [(u * 0.93, max(CORNICE, z - 0.5)) for u, z in arc], 0, 0, -1.3, 3.0)
        self.on("stone", [(1.35 * u, 1.35 * v) for u, v in disc(0.5, 0.0)], 0, 22.9, -0.28)
        self.on("glass", disc(0.5, 0.0), 0, 22.9, -0.25)

    def upright(self, material: str, plan: Plan, z0: float, z1: float, top: Plan | None = None) -> None:  # noqa: E501  # fmt: skip
        """A solid on a convex plan, anticlockwise from above. ``top`` is the plan at the
        top, if it differs."""
        n = len(plan)
        v: list[Point] = [(x, y, z0) for x, y in plan] + [(x, y, z1) for x, y in top or plan]
        tris = [(0, k + 1, k) for k in range(1, n - 1)]
        tris += [(n, n + k, n + k + 1) for k in range(1, n - 1)]
        for k in range(n):
            j = (k + 1) % n
            tris += [(k, j, n + j), (k, n + j, n + k)]
        self.m.add(material, v, tris)

    def put(self, part: _Front, turn_deg: float, at: tuple[float, float]) -> None:
        """Adds ``part``, turned about its own origin and moved to ``at``."""
        self.m.solids += part.m.placed(turn_deg, (0, 0)).placed(0, (-at[0], -at[1])).solids


def _body(w: _Front) -> None:
    """The walls that carry the fronts, and the back."""
    up = FACE + BACK
    w.box("ashlar", -16.0, END, FACE, -6.0, FOOT, 9.2)
    w.box("brick", -16.0, END, up, -6.0, 9.2, 22.0)
    w.box("render", -16.0, END, -6.05, REAR, FOOT, 22.2)
    w.upright("ashlar", [_quay(11.5, 0), (-16, FACE), (-16, 8.4), _quay(0.0, 0)], FOOT, 9.2)
    w.upright("brick", [_quay(11.5, -BACK), (-16, up), (-16, 8.4), _quay(0.1, -BACK)], 9.2, 22.2)
    w.box("render", -16.05, -10.3, 0.0, 8.4, FOOT, 22.2)
    # low roofs in the light well
    w.box("render", -10.35, 9.6, 3.2, 4.25, FOOT, 9.5)
    w.m.prism("render", [(4.2, FOOT), (4.2, 8.4), (5.6, 8.4), (7.4, 6.95), (7.4, FOOT)], "x",
              -10.35, 9.6)  # fmt: skip
    w.m.prism("render", [(7.35, FOOT), (7.35, 6.95), (8.4, 8.1), (8.4, FOOT)], "x", -10.35, -0.3)
    w.box("render", -0.35, 9.6, 7.35, 8.4, FOOT, 7.2)
    w.box("render", 9.55, 12.35, 3.2, 8.4, FOOT, 8.6)
    w.box("render", 10.4, 12.35, 5.8, 7.7, 8.0, 12.05)
    # the wing at the far end
    w.box("render", 12.3, END, 3.2, 5.3, FOOT, 20.3)
    w.box("render", 12.3, 15.75, 5.25, 8.2, FOOT, 17.9)
    w.box("render", 15.7, 18.1, 5.25, 7.6, FOOT, 22.1)
    w.box("render", 18.05, END, 5.25, 6.3, FOOT, 19.7)
    w.box("render", 15.7, END, 6.2, 8.4, FOOT, 9.0)


def _roofs(w: _Front) -> None:
    slope: Section = [(-6.5, 22.0), (-6.4, 22.35), (-4.3, 25.5), (-2.1, 25.72), (0.2, 25.5),
                      (REAR, 22.9), (REAR, 22.0)]  # fmt: skip
    w.m.prism("slate", slope, "x", -12.0, END)
    w.m.prism("slate", [(3.0, 20.1), (3.0, 21.95), (5.4, 20.7), (5.4, 20.1)], "x", 12.25, 15.9)
    w.m.prism("slate", [(3.0, 19.5), (3.0, 21.95), (6.4, 20.1), (6.4, 19.5)], "x", 18.0, END)
    # over the corner: sloping on both streets, flat on top
    low = [_quay(11.0, -1.0), (-17.5, -6.4), (-10.2, -6.4), (-10.2, 8.4), _quay(0.55, -1.0)]
    top = [_quay(9.6, -3.05), (-17.0, -4.3), (-11.6, -4.3), (-11.6, 8.4), _quay(1.75, -3.05)]
    w.upright("slate", low, 22.1, 25.6, top)
    w.box("render", -19.1, -12.95, -1.6, 3.2, 25.0, 29.0)
    w.box("render", -12.95, -11.1, -0.7, 1.7, 25.0, 26.4)
    w.box("render", 14.9, 16.6, -1.2, 1.45, 25.0, 26.05)
    for x in (-7.0, 3.45, 15.35):  # the roof vents
        w.m.tapered("copper", (x, -2.1), [(0.42, 25.4), (0.42, 26.75)], 8)
        w.m.tapered("copper", (x, -2.1), [(0.62, 26.75), (0.6, 26.9), (0.4, 27.25), (0.08, 27.5)], 8)  # noqa: E501  # fmt: skip


def _stout_street(w: _Front) -> None:
    f = _Front("stout_street")
    for mid in GABLES:
        g = _Front("gable")
        g.gable()
        f.put(g, 0, (mid, 0))
    for x0, x1 in ((GABLES[0] + 4.65, GABLES[1] - 4.65), (GABLES[1] + 4.65, END)):
        f.ledges(x0, x1)
    for k, px in enumerate((369.3, 429.3, 487.3, 545.0, 604.3)):
        f.low(_x(px), k % 2 == 0)
        f.high(_x(px))
        if k == 2:  # now a door, with steps
            f.arch(_x(px), sill=2.55)
            f.box("stone", _x(px) - 1.0, _x(px) + 1.0, -0.75, 0.1, FOOT, 2.25)
            f.box("stone", _x(px) - 1.0, _x(px) + 1.0, -0.4, 0.1, FOOT, 2.55)
        else:
            f.arch(_x(px))
    f.arch(_x(838.3))
    f.on("stone", arched(0.45, 4.95, 6.6), _x(890.7), 0, 0.06)
    f.on("glass", arched(0.3, 5.1, 6.6), _x(890.7), 0, 0.09)
    f.arch(_x(941.7), sill=2.1)
    for k, px in enumerate((835.0, 890.0, 942.0)):
        f.low(_x(px), k % 2 == 0)
        f.high(_x(px))
    for spots, posts in (
        ((372.0, 408.0, 439.0, 472.5, 508.0, 538.5, 572.5, 605.0),
         (355.0, 390.0, 424.0, 456.0, 491.0, 523.0, 556.0, 589.0, 621.5)),
        ((843.0, 877.0, 911.0, 942.0), (827.0, 860.0, 893.5, 926.5, 957.0)),
    ):  # fmt: skip
        for px in spots:
            f.sash(_x(px), 0.47, 18.25, 20.2, 0.03 - BACK)
        for px in posts:
            f.column(_x(px), 0.12 - BACK, 18.1, 20.3, 0.24)
    for k, px in enumerate((360.0, 422.0, 487.0, 555.0, 617.0)):
        f.dormer(_x(px), k % 2 == 1)
    for k, px in enumerate((831.0, 891.0, 951.0)):
        f.dormer(_x(px), k % 2 == 1)
    w.put(f, 0, (0, FACE))


def _lambton_quay(w: _Front) -> None:
    g = _Front("gable")
    g.gable()
    w.put(g, QUAY_DEG, _quay(QUAY_BAY, 0))


def _tower(w: _Front) -> None:
    t = _Front("tower")
    n = 36
    t.m.turned("ashlar", [(4.62, FOOT), (4.62, 3.6)], n)
    t.m.turned("stone", [(4.7, 3.6), (4.7, 3.85)], n)
    t.m.turned("ashlar", [(4.5, 3.85), (4.5, 8.9)], n)
    t.m.turned("stone", [(4.62, 8.85), (4.68, 9.1), (4.9, 9.2), (4.9, LEDGE)], n)
    t.m.turned("brick", [(4.0, LEDGE), (4.0, 17.9)], n)
    for z0, z1, r in ((12.0, 12.7, 4.03), (13.6, 13.85, 4.1), (16.2, 17.0, 4.04),
                      (16.95, 17.15, 4.35), (17.85, 18.1, 4.35), (20.3, 21.2, 4.2)):  # fmt: skip
        t.m.turned("stone", [(r, z0), (r, z1)], n)
    t.m.turned("roof", [(4.06, 17.15), (4.06, 17.85)], n)  # where the building's name is
    t.m.turned("stone", [(3.8, 18.1), (3.8, 20.3)], n)
    t.m.turned("stone", [(4.2, 21.1), (4.6, 21.4), (4.68, CORNICE)], n)
    t.m.turned("stone", [(3.85, 21.7), (3.85, 22.6), (3.72, 22.6), (3.72, 25.2), (3.95, 25.3),
                         (4.4, 25.65), (4.45, 26.0)], n)  # fmt: skip
    t.m.turned("stone", [(3.78, 25.9), (3.78, 26.65)], n)
    t.m.turned("copper", [(3.6, 26.6), (3.55, 26.85), (3.42, 27.5), (3.12, 28.2), (2.7, 28.85),
                          (2.1, 29.4), (1.45, 29.8), (0.95, 30.0)], n)  # fmt: skip
    for k in range(8):  # the dome's broad ribs
        a = AXIS + 22.5 + 45 * k
        t.m.panel("copper", [(3.3, 26.8), (3.62, 26.85), (3.5, 27.5), (3.2, 28.22), (2.76, 28.91),
                             (2.14, 29.47), (1.2, 29.97), (1.0, 29.7), (2.6, 28.4)],
                  a, 0.32)  # fmt: skip
    t.m.turned("white", [(0.98, 29.9), (0.98, 30.3), (0.7, 30.75), (0.42, 31.0), (0.45, 32.0),
                         (0.3, 32.2), (0.46, 32.55), (0.46, 32.85), (0.25, 33.15), (0.07, 33.25),
                         (0.05, 36.4)], 14)  # fmt: skip

    def at(phi: float, make: str, *args: float | bool) -> None:
        """A part of a flat front, set on the tower ``phi`` degrees round from the entrance."""
        part = _Front(make)
        getattr(part, make)(*args)
        a = math.radians(AXIS + phi)
        r = {"arch": 4.5, "low": 4.42, "high": 4.42}[make]
        t.put(part, AXIS + phi + 90, (r * math.cos(a), r * math.sin(a)))

    for side in (-1, 1):
        at(72.0 * side, "arch", 0)
        at(24.0 * side, "low", 0, False)
        at(72.0 * side, "low", 0, True)
        at(24.0 * side, "high", 0)
        at(72.0 * side, "high", 0)

    def flat(phi: float, r: float, half: float, z0: float, z1: float, frame: float) -> None:
        part = _Front("flat")
        part.on("stone", rect(half + frame, z0 - 0.12, z1 + 0.12), 0, 0, 0.05)
        part.sash(0, half, z0, z1, 0.06)
        a = math.radians(AXIS + phi)
        t.put(part, AXIS + phi + 90, (r * math.cos(a), r * math.sin(a)))

    for phi in (-72.5, -47.5, -22.5, 22.5, 47.5, 72.5):
        flat(phi, 3.76, 0.5, 18.3, 20.2, 0.08)
    for phi in (-84.0, -59.5, -34.0, -5.0, 5.0, 34.0, 59.5, 84.0):
        a = math.radians(AXIS + phi)
        x, y = 3.96 * math.cos(a), 3.96 * math.sin(a)
        t.m.rod("stone", (x, y, 18.05), (x, y, 20.35), 0.22, 0.19, 8)
    for phi in (-60.0, 0.0, 60.0):
        flat(phi, 3.7, 0.5, 22.9, 24.65, 0.3)
        t.m.arc("stone", 3.6, 4.05, 22.55, 22.8, AXIS + phi, 14, 3)
    door = _Front("door")
    _entrance(door)
    a = math.radians(AXIS)
    t.put(door, AXIS + 90, (4.5 * math.cos(a), 4.5 * math.sin(a)))
    w.put(t, 0, TOWER)


def _entrance(d: _Front) -> None:
    """The porch at the foot of the tower. y = 0 is the tower's face."""
    d.box("ashlar", -2.3, 2.3, -0.3, 1.2, FOOT, 8.4)
    d.on("glass", arched(1.1, 3.35, 6.35), 0, 0, 0.34)
    d.on("stone", rect(1.1, 5.55, 6.1), 0, 0, 0.4, 0.2)
    for side in (-1, 1):
        a, b = sorted((side * 1.3, side * 2.35))
        d.box("ashlar", a, b, -0.95, 0.3, FOOT, 4.05)
        d.column(side * 1.83, 0.58, 4.05, 7.3, 0.33, "porphyry")
        d.box("stone", a, b, -0.9, 0.3, 7.3, 8.1)
        d.box("stone", a - 0.12, b + 0.12, -1.05, 0.3, 8.1, 8.45)
    ring = _bow(2.35, 1.3, 8.4, 10)
    inner = _bow(1.95, 0.98, 8.4, 10)
    for k in range(10):
        d.m.prism("stone", [inner[k], ring[k], ring[k + 1], inner[k + 1]], "y", -1.0, 0.6)
    d.on("stone", [(-1.95, 8.3), (1.95, 8.3), *inner], 0, 0, 0.35, 0.9)
    for k in range(6):
        half, z = 2.25 - 0.17 * k, 1.9 + 0.24 * (k + 1)
        d.box("stone", -half, half, -2.05 + 0.27 * k, 0.0, FOOT, z)


def build() -> Model:
    """The building on the map grid, with the anchor at height 0."""
    w = _Front("public_trust_wellington")
    _body(w)
    _roofs(w)
    _stout_street(w)
    _lambton_quay(w)
    _tower(w)
    return w.m.placed(TURN_DEG, (0.0, 0.0), DATUM)
