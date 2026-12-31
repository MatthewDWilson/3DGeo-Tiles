# SPDX-License-Identifier: AGPL-3.0-or-later
"""Riccarton House, Christchurch (1856, enlarged in 1874 and 1900), the home of the Deans family.
The record beside this file (``riccarton_house.json``) gives the sources, the rights and the
position.

Built in the house's own axes: x runs along the front, to the right (west) as seen from the
drive, from the middle of the front. y runs back (south) from the ridge of the main roof. Heights
are those of the LiDAR until the last step.

**Measured** in open LiDAR (January 2021): every roof, the chimneys and the balcony floor.

**Measured in photographs** (2008 to 2026), with their cameras worked out from LiDAR: the
verandah, balcony, gables, windows and doors of the front, the old range at its east end, the
front of the east wing, and the west side.

**Taken by likeness:** the doors behind the east half of the verandah, from those of the west half.

**Not seen in any open photograph:** the south and east backs, which are plain walls here, and the
front of the south-west wing behind the garden, whose openings are only roughly placed.

**Simplified or left out:** the weatherboards, the turned shape of the balusters, the round holes
of the verandah brackets, the trefoils in the gables (drawn as three small discs), the curtains,
gutters, lamps, vents, aerials and garden walls.
"""

from __future__ import annotations

from collections.abc import Sequence

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: The drive in front of the verandah, which is height 0 in the finished model. The ground at the
#: back is 0.4 m lower.
DATUM = 11.35
FOOT = 10.6
#: The way the front runs (degrees from east, anticlockwise).
TURN = 179.54

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "board": ("#ede3c6", 0.75),
    "red": ("#9c2a20", 0.6),
    "shingle": ("#77716a", 0.9),
    "brick": ("#9c5749", 0.85),
    "pot": ("#5b4138", 0.7),
    "deck": ("#7a6452", 0.8),
    "concrete": ("#c9c4b6", 0.9),
    "sash": ("#efe8d6", 0.6),
    "glass": ("#2b333a", 0.2),
}

#: Top of the verandah floor and of the balcony floor.
DECK, FLOOR = 11.95, 15.65
#: The red board between the two floors.
BELT = 15.45
#: The main block: ridge, slope, its front, back and west walls.
RIDGE, SLOPE, MAIN_N, MAIN_S, MAIN_W = 22.62, 0.855, -3.94, 3.96, 6.95
#: The two front gables: distance from the middle, ridge, slope, half a roof's width, face.
GABLE, GABLE_TOP, GABLE_SLOPE, GABLE_EDGE, GABLE_FACE = 4.6, 21.63, 1.1, 2.6, -6.35
#: The line of the verandah's posts.
POSTS = -6.24
#: The bay on the west side: how far out it stands and half its width.
BAY_OUT, BAY = 8.22, 2.12


class _House(Front):
    """Adds the parts of this house. Every piece of a wall stands on its line y = 0."""

    def flat(self, material: str, section: Section, at: float, out: float) -> None:
        """A thin board or pane on a wall, ``out`` in front of it. Only its face is seen, so its
        edges run back to one point inside the wall. ``section`` is convex and anticlockwise."""
        n = len(section)
        u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
        v: list[Point] = [(at + a, -out, b) for a, b in section] + [(at + u, 0.6, z)]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        self.m.add(material, v, [*tris, *(((k + 1) % n, k, n) for k in range(n))])

    def strip(self, x0: float, x1: float, z0: float, z1: float, out: float = 0.05) -> None:
        """A red board on a wall."""
        self.flat("red", rect((x1 - x0) / 2, z0, z1), (x0 + x1) / 2, out)

    def thin(self, material: str, at: tuple[float, float], z0: float, z1: float, wide: float) -> None:  # noqa: E501  # fmt: skip
        """A very thin upright, of four triangles: an edge at its foot and one across its top."""
        (x, y), h = at, wide / 2
        v: list[Point] = [(x - h, y - h, z0), (x + h, y + h, z0), (x - h, y + h, z1), (x + h, y - h, z1)]  # noqa: E501  # fmt: skip
        self.m.add(material, v, [(0, 1, 3), (1, 0, 2), (2, 3, 1), (3, 2, 0)], 1.0)

    def light(self, x: float, half: float, z0: float, z1: float, split: float = 0.5, out: float = 0.05) -> None:  # noqa: E501  # fmt: skip
        """A sash window in a pale frame. The lower pane takes ``split`` of the height; with 0 there
        is only one."""
        self.flat("sash", rect(half, z0, z1), x, out + 0.02)
        mid = z0 + (z1 - z0) * split
        if split > 0.1:
            self.flat("glass", rect(half - 0.07, z0 + 0.1, mid - 0.03), x, out + 0.035)
        self.flat("glass", rect(half - 0.07, mid + 0.03, z1 - 0.07), x, out + 0.035)

    def window(self, x: float, half: float, z0: float, z1: float, lights: int = 1, split: float = 0.5) -> None:  # type: ignore[override]  # noqa: E501  # fmt: skip
        """Sash windows side by side in one red frame, with a sill."""
        self.strip(x - half, x + half, z0 - 0.1, z1 + 0.12)
        self.band("red", x - half - 0.08, x + half + 0.08, z0 - 0.18, z0 - 0.06, 0.12, 0.1)
        w = 2 * half / lights
        for k in range(lights):
            self.light(x - half + w * (k + 0.5), w / 2 - 0.09, z0, z1, split)

    def french(self, x: float, half: float, z0: float, z1: float) -> None:
        """A pair of glazed doors under a light, in a red frame."""
        self.strip(x - half, x + half, z0, z1 + 0.12)
        self.light(x, half - 0.12, z1 - 0.55, z1, 0.0)
        for s in (-1, 1):
            w = (half - 0.12) / 2
            self.flat("sash", rect(w - 0.02, z0 + 0.03, z1 - 0.6), x + s * w, 0.07)
            self.flat("glass", rect(w - 0.12, z0 + 0.75, z1 - 0.72), x + s * w, 0.085)

    def body(self, axis: str, at: float, left: float, right: float, eave: tuple[float, float], top: float, lo: float, hi: float) -> None:  # noqa: E501  # fmt: skip
        """The walls of a range, up into its roof. ``at`` is where its ridge runs, ``left`` and
        ``right`` its walls and ``eave`` their heights."""
        self.m.prism("board", [(left, FOOT), (right, FOOT), (right, eave[1]), (at, top), (left, eave[0])], axis, lo, hi)  # noqa: E501  # fmt: skip

    def roof(self, axis: str, at: float, top: float, slope: float, left: float, right: float, lo: float, hi: float, thick: float = 0.16, edge: bool = True) -> None:  # noqa: E501  # fmt: skip
        """Two sloping sides, open below, that reach ``left`` and ``right`` of the ridge."""
        a, b = top - slope * left, top - slope * right
        self.m.prism("shingle", [(at, top - thick), (at - left, a - thick), (at - left, a), (at, top), (at + right, b), (at + right, b - thick)], axis, lo, hi)  # noqa: E501  # fmt: skip
        if edge:
            for x, z, d in ((at - left, a, -0.03), (at + right, b, 0.03)):
                self.m.prism("red", [(x - d, z - 0.2), (x + d, z - 0.2), (x + d, z - 0.03), (x - d, z - 0.03)], axis, lo + 0.02, hi - 0.02)  # noqa: E501  # fmt: skip

    def lean(self, axis: str, line: Sequence[tuple[float, float]], lo: float, hi: float, foot: float = FOOT, wall: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        """A low room under a roof whose top follows ``line``, high side first. The walls stand
        ``wall`` inside the roof's edges."""
        x0, (x1, z1) = line[0][0], line[-1]
        s = 1.0 if x1 > x0 else -1.0
        self.m.prism("shingle", [*line, (x1, z1 - 0.14), *((x, z - 0.14) for x, z in reversed(line[:-1]))], axis, lo, hi)  # noqa: E501  # fmt: skip
        inner = [(x, z - 0.1) for x, z in line[:-1]]
        self.m.prism("board", [(x0, foot), *inner, (x1 - s * wall, z1 - 0.1), (x1 - s * wall, foot)], axis, lo + wall, hi - wall)  # noqa: E501  # fmt: skip
        self.m.prism("red", [(x1 - 0.02 * s, z1 - 0.22), (x1 - 0.02 * s, z1 - 0.02), (x1 + 0.04 * s, z1 - 0.02), (x1 + 0.04 * s, z1 - 0.22)], axis, lo, hi)  # noqa: E501  # fmt: skip

    def barge(self, half: float, top: float, slope: float, deep: float, out: float, low: float = 0.0) -> None:  # noqa: E501  # fmt: skip
        """The red boards under the edge of a gable, on the line y = 0. They run from the ridge, or
        from ``low`` either side of it, to ``half``."""
        for s in (-1, 1):
            q: Section = [(s * low, top - slope * low), (s * half, top - slope * half), (s * half, top - slope * half - deep), (s * low, top - slope * low - deep)]  # noqa: E501  # fmt: skip
            self.m.prism("red", q, "y", -out, 0.06)

    def corner(self, x: float, y: float, z1: float, z0: float = FOOT) -> None:
        """The red board on both sides of a corner of the walls."""
        self.box("red", x - 0.11, x + 0.11, y - 0.11, y + 0.11, z0, z1)

    def finial(self, x: float, y: float, z: float, tall: float = 0.75) -> None:
        self.thin("red", (x, y), z - 0.15, z + tall, 0.09)
        for w, h in ((0.14, 0.45), (0.09, 0.62)):
            self.m.prism("red", [(x - w, z + tall * h), (x, z + tall * h - 0.05), (x + w, z + tall * h), (x, z + tall * h + 0.05)], "y", y - 0.02, y + 0.02)  # noqa: E501  # fmt: skip

    def eaves(self, x0: float, x1: float, z: float, out: float = 0.4, step: float = 0.62) -> None:
        """The brackets under the edge of a roof, and the red board they stand on."""
        self.strip(x0, x1, z - 0.62, z - 0.5, 0.04)
        n = max(1, round((x1 - x0) / step))
        for k in range(n + 1):
            x = x0 + 0.05 + (x1 - x0 - 0.1) * k / n
            self.m.prism("red", [(0.0, z - 0.12), (-out, z - 0.12), (0.0, z - 0.5)], "x", x - 0.045, x + 0.045)  # noqa: E501  # fmt: skip

    def chimney(self, x: float, y: float, foot: float, top: float, half: float, pots: int) -> None:
        """A brick stack with stepped courses near its top, and its pots."""
        cap = top - (0.85 if pots else 0.0)
        self.m.tapered("brick", (x, y), [(half, foot), (half, cap - 0.75), (half + 0.1, cap - 0.65), (half + 0.1, cap - 0.45), (half + 0.03, cap - 0.4), (half + 0.03, cap - 0.25), (half + 0.13, cap - 0.18), (half + 0.13, cap - 0.06), (half, cap)])  # noqa: E501  # fmt: skip
        for k in range(pots):
            u, v = (k % 2 - 0.5) * half, (k // 2 - 0.5) * half
            p = Model("pot")
            p.turned("pot", [(0.15, cap - 0.05), (0.12, cap + 0.3), (0.16, cap + 0.7), (0.12, cap + 0.85)], 6)  # noqa: E501  # fmt: skip
            self.put_model(p, 0.0, (x + u, y + v))

    def post(self, x: float, y: float, z0: float, z1: float) -> None:
        """A red post on a square base, with a small capital."""
        self.m.tapered("red", (x, y), [(0.12, z0), (0.12, z0 + 0.45), (0.07, z0 + 0.6), (0.06, z1 - 0.65), (0.11, z1 - 0.55), (0.11, z1 - 0.48), (0.07, z1 - 0.44), (0.07, z1)])  # noqa: E501  # fmt: skip

    def bracket(self, x: float, y: float, z: float, wide: float, axis: str) -> None:
        """A pale curved bracket beside the top of a post. ``wide`` has the sign of its side."""
        c, at = (x, y) if axis == "y" else (y, x)
        self.m.prism("sash", [(c, z), (c, z - 0.55), (c + 0.35 * wide, z - 0.16), (c + wide, z)], axis, at - 0.03, at + 0.03)  # noqa: E501  # fmt: skip

    def balusters(self, x0: float, x1: float, y0: float, y1: float) -> None:
        """A row of pale balusters under a red rail."""
        long = max(abs(x1 - x0), abs(y1 - y0))
        n = max(1, round(long / 0.17))
        for k in range(n):
            t = (k + 0.5) / n
            self.thin("sash", (x0 + (x1 - x0) * t, y0 + (y1 - y0) * t), FLOOR + 0.12, FLOOR + 0.78, 0.09)  # noqa: E501  # fmt: skip
        a, b = (x0, x1) if x1 != x0 else (y0, y1)
        axis, at = ("x", y0) if x1 != x0 else ("y", x0)
        for z0, z1 in ((FLOOR + 0.06, FLOOR + 0.14), (FLOOR + 0.76, FLOOR + 0.86)):
            self.m.prism("red", rect(0.05, z0, z1, at), axis, a, b)


def build() -> Model:
    w = _House("riccarton_house")
    _main(w)
    _verandah(w)
    for s in (-1, 1):
        g = _House("gable")
        _front_gable(g)
        w.put(g, 0.0, (s * GABLE, 0.0))
    _middle(w)
    _west(w)
    _old_range(w)
    _east_wing(w)
    _back(w)
    _south_west_wing(w)
    for x, y, foot, top, half, pots in (
        (-2.97, 3.47, 19.0, 23.88, 0.38, 4), (1.9, 3.46, 19.0, 23.9, 0.38, 4),
        (2.76, 12.26, 20.0, 23.95, 0.38, 4), (-5.04, 12.24, 20.0, 23.88, 0.38, 4),
        (-9.78, -1.02, 18.5, 22.35, 0.42, 4), (-13.85, 9.2, 18.0, 22.4, 0.38, 2),
        (17.3, 18.95, 14.0, 17.7, 0.38, 0),
    ):  # fmt: skip
        w.chimney(x, y, foot, top, half, pots)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)


def _main(w: _House) -> None:
    """The main block with its ridge along the front, and the wall behind the verandah."""
    w.body("x", 0.0, MAIN_N, MAIN_S, (19.1, 19.1), RIDGE - 0.12, -7.4, MAIN_W)
    w.roof("x", 0.0, RIDGE, SLOPE, 4.3, 4.3, -8.0, 7.55)
    n = _House("north")
    n.french(0.3, 0.72, DECK, 14.85)
    n.french(4.85, 0.88, DECK, 14.85)
    # The front door between two side lights.
    n.strip(-5.75, -2.7, DECK, 15.0)
    n.flat("sash", rect(0.5, DECK + 0.05, 14.15), -4.2, 0.07)
    n.flat("glass", rect(0.36, 13.0, 14.0), -4.2, 0.085)
    n.flat("red", rect(0.36, 12.2, 12.8), -4.2, 0.085)
    for x, half in ((-5.2, 0.35), (-3.2, 0.35)):
        n.light(x, half, 13.0, 14.15, 0.0)
    n.light(-4.2, 1.35, 14.3, 14.85, 0.0)
    for x in (-4.4, 4.4):
        n.french(x, 0.72, FLOOR, 18.45)
    n.window(0.0, 0.75, 16.65, 18.1, 2)
    w.put(n, 0.0, (0.0, MAIN_N))
    for y in (MAIN_N + 0.07, MAIN_S - 0.07):
        w.corner(MAIN_W - 0.07, y, 18.9)


def _verandah(w: _House) -> None:
    """The verandah, the balcony over it and their posts."""
    x0, x1 = -6.85, 6.75
    w.box("concrete", x0, x1 + 0.1, POSTS - 0.42, MAIN_N + 0.1, FOOT, DECK - 0.12)
    w.box("deck", x0, x1 + 0.15, POSTS - 0.47, MAIN_N + 0.1, DECK - 0.12, DECK)
    for k in range(2):
        w.box("concrete", -4.4, -0.6, POSTS - 1.1 + 0.32 * k, POSTS - 0.4, FOOT, DECK - 0.4 + 0.2 * k)  # noqa: E501  # fmt: skip
    # The balcony: a red cornice under a pale board, a little further out under the gables.
    w.box("board", x0, x1, POSTS - 0.05, MAIN_N + 0.1, 15.1, FLOOR - 0.02)
    for a, b, o in ((x0, -2.35, 0.36), (-2.35, 2.35, 0.2), (2.35, x1 + 0.3, 0.36)):
        w.box("board", a, b, POSTS - o, MAIN_N, 15.38, FLOOR)
        w.box("red", a, b + (0.06 if b > 6 else 0.0), POSTS - o - 0.12, MAIN_N, 15.2, 15.38)
    w.box("red", x0, x1, POSTS - 0.08, POSTS + 0.08, 14.76, 14.9)
    w.box("red", x1 - 0.45, x1 - 0.29, POSTS, MAIN_N, 14.76, 14.9)
    for k in range(25):
        x = x0 + 0.2 + 0.55 * k
        w.m.prism("red", [(POSTS, 15.2), (POSTS - 0.38, 15.2), (POSTS, 14.92)], "x", x - 0.045, x + 0.045)  # noqa: E501  # fmt: skip
    for x in (-6.45, -5.83, -3.35, -2.73, -1.27, 1.27, 2.73, 3.35, 5.83, 6.45):
        w.post(x, POSTS, DECK, 14.78)
    for x, wide in ((-5.83, 0.55), (-3.35, -0.55), (-2.73, 0.4), (-1.27, -0.4), (-1.27, 0.6), (1.27, -0.6), (1.27, 0.4), (2.73, -0.4), (3.35, 0.55), (5.83, -0.55), (-6.45, 0.31), (-5.83, -0.31), (-3.35, 0.31), (-2.73, -0.31), (2.73, 0.31), (3.35, -0.31), (5.83, 0.31), (6.45, -0.31)):  # noqa: E501  # fmt: skip
        w.bracket(x, POSTS, 14.76, wide, "y")
        if abs(x) > 2 and abs(wide) != 0.4:
            w.bracket(x, POSTS, 18.05, wide, "y")
    for x in (-6.45, -5.83, -3.35, -2.73, 2.73, 3.35, 5.83, 6.45):
        w.post(x, POSTS, FLOOR, 18.08)
    for z in (14.76, 18.05):
        w.bracket(6.45, POSTS, z, 0.55, "x")
        w.bracket(6.45, MAIN_N, z, -0.45, "x")
    for x in (-1.27, 1.27):
        w.box("red", x - 0.07, x + 0.07, POSTS - 0.07, POSTS + 0.07, FLOOR, FLOOR + 0.95)
    for a, b in ((-6.8, -6.45), (-6.45, -5.83), (-5.83, -3.35), (-3.35, -2.73), (-2.73, -1.27), (-1.27, 1.27), (1.27, 2.73), (2.73, 3.35), (3.35, 5.83), (5.83, 6.45)):  # noqa: E501  # fmt: skip
        w.balusters(a, b, POSTS, POSTS)
    w.balusters(6.45, 6.45, POSTS, MAIN_N)


def _front_gable(g: _House) -> None:
    """One of the two gables that stand over the balcony."""
    side = 2.05
    low = GABLE_TOP - GABLE_SLOPE * GABLE_EDGE
    g.m.prism("board", [(-side, 18.2), (side, 18.2), (side, 19.05), (0.0, GABLE_TOP - 0.2), (-side, 19.05)], "y", GABLE_FACE, -1.0)  # noqa: E501  # fmt: skip
    g.box("red", -side - 0.03, side + 0.03, GABLE_FACE - 0.03, GABLE_FACE + 0.12, 18.05, 18.2)
    for s in (-side, side):
        g.box("red", s - 0.07, s + 0.07, GABLE_FACE, MAIN_N, 18.05, 18.2)
    # The cornice across the foot of the gable, on its brackets.
    g.box("red", -2.52, 2.52, GABLE_FACE - 0.45, GABLE_FACE + 0.1, 18.78, 18.98)
    f = _House("face")
    f.eaves(-side, side, 18.9, 0.38)
    f.flat("red", [(-1.35, 19.9), (1.35, 19.9), (1.28, 20.0), (-1.28, 20.0)], 0.0, 0.06)
    # The hollow under the point of the gable, with its ribs, and the board with a trefoil.
    f.m.prism("board", [(0.2, 19.95), (-0.25, 20.1), (-0.5, 20.45), (0.2, 20.45)], "x", -1.05, 1.05)
    for k in range(-2, 3):
        f.m.prism("red", [(-0.05, 19.95), (-0.32, 20.08), (-0.56, 20.45), (0.0, 20.5)], "x", 0.42 * k - 0.035, 0.42 * k + 0.035)  # noqa: E501  # fmt: skip
    g.put(f, 0.0, (0.0, GABLE_FACE))
    t = _House("tip")
    t.flat("red", [(-1.05, 20.42), (1.05, 20.42), (0.0, 21.5)], 0.0, 0.02)
    for x, z in ((-0.14, 20.66), (0.14, 20.66), (0.0, 20.89)):
        t.flat("sash", [(x + 0.15 * u, z + 0.15 * v) for u, v in ((-1, 0), (-0.5, -0.87), (0.5, -0.87), (1, 0), (0.5, 0.87), (-0.5, 0.87))], 0.0, 0.05)  # noqa: E501  # fmt: skip
    t.barge(1.18, GABLE_TOP - 0.03, GABLE_SLOPE, 0.26, 0.08)
    t.finial(0.0, 0.0, GABLE_TOP)
    g.put(t, 0.0, (0.0, -6.98))
    b = _House("boards")
    b.barge(GABLE_EDGE, GABLE_TOP - 0.03, GABLE_SLOPE, 0.26, 0.05, 1.1)
    g.put(b, 0.0, (0.0, -6.72))
    g.roof("y", 0.0, GABLE_TOP, GABLE_SLOPE, 1.2, 1.2, -7.05, -6.5, edge=False)
    g.roof("y", 0.0, GABLE_TOP, GABLE_SLOPE, GABLE_EDGE, GABLE_EDGE, -6.75, -1.1)
    for s, turn in ((1, 90.0), (-1, -90.0)):
        e = _House("eave")
        e.eaves(*((GABLE_FACE + 0.1, MAIN_N - 0.4) if s > 0 else (0.4 - MAIN_N, -GABLE_FACE - 0.1)), low + 0.06, 0.42)  # noqa: E501  # fmt: skip
        g.put(e, turn, (s * side, 0.0))


def _middle(w: _House) -> None:
    """The small gable between them, which stands out from the wall on brackets."""
    top, slope, face = 20.9, 1.08, -4.85
    w.m.prism("board", [(-1.2, 18.35), (1.2, 18.35), (1.2, 19.4), (0.0, top - 0.2), (-1.2, 19.4)], "y", face, -1.8)  # noqa: E501  # fmt: skip
    w.box("red", -1.28, 1.28, face - 0.08, MAIN_N, 18.25, 18.4)
    w.roof("y", 0.0, top, slope, 1.55, 1.55, -5.1, -1.9)
    f = _House("middle")
    f.barge(1.55, top - 0.03, slope, 0.24, 0.05)
    f.finial(0.0, 0.0, top, 0.6)
    w.put(f, 0.0, (0.0, -5.06))
    for x in (-1.1, 1.1):
        w.m.prism("red", [(MAIN_N, 18.25), (face, 18.25), (MAIN_N - 0.25, 17.9), (MAIN_N, 17.3)], "x", x - 0.07, x + 0.07)  # noqa: E501  # fmt: skip


def _west(w: _House) -> None:
    """The west end: a bay of two floors under the main gable."""
    w.box("board", MAIN_W - 0.3, BAY_OUT, -BAY, BAY, FOOT, 18.9)
    w.box("red", MAIN_W - 0.3, BAY_OUT + 0.68, -BAY - 0.5, BAY + 0.5, 18.86, 19.06)
    w.m.prism("shingle", [(MAIN_W, 19.25), (BAY_OUT + 0.62, 19.06), (MAIN_W, 19.0)], "y", -BAY - 0.45, BAY + 0.45)  # noqa: E501  # fmt: skip
    m = _House("main gable")
    m.barge(4.32, RIDGE - 0.03, SLOPE, 0.26, 0.05, 1.7)
    for a, b in ((MAIN_N, -BAY), (BAY, MAIN_S)):
        t = _House("wall")
        north = a < 0
        t.band("red", a - 0.35 * north, b + 0.35 * (not north), 18.86, 19.02, 0.45, 0.1)
        t.eaves(a, b, 18.95, 0.4)
        t.strip(a, b, BELT - 0.15, BELT + 0.15)
        near = b - 0.12 if north else a
        t.strip(near, near + 0.12, FOOT, 18.5)
        w.put(t, 90.0, (MAIN_W, 0.0))
    w.put(m, 90.0, (7.5, 0.0))
    g = _House("gable")
    g.window(0.07, 1.2, 19.75, 20.55, 3, 0.0)
    g.flat("red", [(-1.95, 20.72), (1.95, 20.72), (1.85, 20.84), (-1.85, 20.84)], 0.0, 0.05)
    g.m.prism("board", [(0.2, 20.8), (-0.2, 20.9), (-0.45, 21.25), (0.2, 21.25)], "x", -1.5, 1.5)
    for k in range(-3, 4):
        g.m.prism("red", [(-0.05, 20.8), (-0.27, 20.88), (-0.5, 21.25), (0.0, 21.3)], "x", 0.45 * k - 0.035, 0.45 * k + 0.035)  # noqa: E501  # fmt: skip
    w.put(g, 90.0, (MAIN_W, 0.0))
    # The point of the gable stands further out, with a post and two struts in it.
    p = _House("point")
    p.flat("board", [(-1.45, 21.27), (1.45, 21.27), (0.0, 22.45)], 0.0, 0.0)
    p.strip(-1.5, 1.5, 21.2, 21.34, 0.1)
    p.strip(-0.07, 0.07, 21.3, 22.3, 0.08)
    for s in (-1, 1):
        q: Section = [(s * 0.02, 21.36), (s * 0.18, 21.36), (s * 0.68, 21.86), (s * 0.58, 21.94)]
        p.flat("red", q if s > 0 else q[::-1], 0.0, 0.07)
    p.barge(1.75, RIDGE - 0.03, SLOPE, 0.28, 0.42)
    p.finial(0.0, -0.3, RIDGE, 0.6)
    w.put(p, 90.0, (7.5, 0.0))
    w.roof("x", 0.0, RIDGE, SLOPE, 1.75, 1.75, 7.5, 7.98, edge=False)
    # The bay's three faces.
    f = _House("bay")
    f.eaves(-BAY, BAY, 18.98, 0.42)
    f.strip(-BAY, BAY, BELT - 0.17, BELT + 0.17, 0.07)
    f.window(0.06, 1.5, 16.35, 18.35, 3)
    for x in (-1.35, -0.45, 0.55, 1.45):
        f.strip(x - 0.07, x + 0.07, BELT, 16.3)
    f.window(-0.05, 1.5, 12.35, 14.75, 3, 0.62)
    f.m.prism("shingle", [(0.0, 15.32), (-0.95, 14.95), (-0.95, 14.85), (0.0, 15.2)], "x", -1.95, 2.2)  # noqa: E501  # fmt: skip
    f.box("red", -1.95, 2.2, -1.0, -0.94, 14.74, 14.95)
    for x in (-1.8, -0.55, 0.65, 2.0):
        f.m.prism("red", [(0.0, 14.75), (-0.85, 14.87), (0.0, 14.1)], "x", x - 0.03, x + 0.03)
    w.put(f, 90.0, (BAY_OUT, 0.0))
    for y in (-BAY + 0.07, BAY - 0.07):
        w.corner(BAY_OUT - 0.07, y, 18.86)
    for turn, y in ((0.0, -BAY), (180.0, BAY)):
        c = _House("cheek")
        mid = (MAIN_W + BAY_OUT) / 2 * (1.0 if turn == 0.0 else -1.0)
        c.window(mid, 0.42, 16.35, 18.25)
        c.window(mid, 0.42, 12.3, 15.0, 1, 0.62)
        c.strip(mid - 0.63, mid + 0.63, BELT - 0.17, BELT + 0.17, 0.07)
        c.eaves(mid - 0.6, mid + 0.6, 18.98, 0.42, 0.55)
        w.put(c, turn, (0.0, y))


def _old_range(w: _House) -> None:
    """The oldest part, whose gable faces the drive at the east end of the front."""
    at, top, slope, left, right, front = -9.7, 19.9, 0.95, -12.25, -6.95, -6.0
    w.body("y", at, left, right, (17.4, 17.1), top - 0.13, front, 5.0)
    w.roof("y", at, top, slope, 2.95, 2.85, -6.7, 6.0)
    b = _House("boards")
    b.barge(2.95, top - 0.03, slope, 0.26, 0.05)
    b.finial(0.0, 0.0, top)
    w.put(b, 0.0, (at, -6.66))
    f = _House("front")
    f.strip(left, right, 14.8, 14.95)
    f.strip(left, right, 11.44, 11.52, 0.04)
    w.corner(left + 0.08, front + 0.08, 17.35)
    w.corner(right - 0.08, front + 0.08, 17.0)
    # The French window: twelve panes.
    x, half = -9.68, 0.62
    f.strip(x - half - 0.1, x + half + 0.1, 11.5, 14.03)
    f.flat("sash", rect(half, 11.75, 13.93), x, 0.07)
    for i in range(2):
        for k in range(3):
            z = 11.82 + 0.69 * k
            f.flat("glass", rect(half / 2 - 0.06, z, z + 0.63), x + (i - 0.5) * half, 0.085)
    w.put(f, 0.0, (0.0, front))
    _oriel(w, 0.0, (-9.87, front), 1.4, 0.5, 15.4, 16.95)
    e = _House("east side")
    e.strip(5.05, 6.0, 14.8, 14.95)
    e.eaves(-1.4, 6.0, 17.38, 0.3, 1.2)
    w.put(e, -90.0, (left, 0.0))
    # A box window and a wider oriel over the drive's side, and the bay below them.
    w.box("red", left - 0.35, left, -4.72, -3.98, 15.35, 16.95)
    n = _House("box window")
    n.light(0.0, 0.29, 15.6, 16.85, 0.5, 0.0)
    w.put(n, -90.0, (left - 0.35, -4.35))
    _oriel(w, -90.0, (left, 0.05), 0.92, 0.55, 15.2, 16.85)
    plan: Section = [(-1.55, 0.0), (-1.55, -0.25), (-0.55, -1.3), (0.55, -1.3), (1.55, -0.25), (1.55, 0.0)]  # noqa: E501  # fmt: skip
    bay = _House("bay")
    bay.upright("board", plan, FOOT, 14.3)
    for grow, z0, z1 in ((1.03, 11.42, 11.55), (1.03, 12.15, 12.32), (1.02, 14.1, 14.3), (1.1, 14.28, 14.42)):  # noqa: E501  # fmt: skip
        bay.upright("red", [(x * grow, y * grow) for x, y in plan], z0, z1)
    v: list[Point] = [(x * 1.09, y * 1.09, 14.4) for x, y in plan]
    bay.m.add("shingle", [*v, (0.0, 0.0, 15.3)], [*((0, k + 1, k) for k in range(1, 5)), *((k, (k + 1) % 6, 6) for k in range(6))])  # noqa: E501  # fmt: skip
    for turn, half, x, y in ((0.0, 0.55, 0.0, -1.3), (46.4, 0.72, 1.05, -0.775), (-46.4, 0.72, -1.05, -0.775)):  # noqa: E501  # fmt: skip
        s = _House("sashes")
        s.strip(-half, half, 11.45, 14.3, 0.02)
        s.light(0.0, half - 0.12, 12.35, 14.05, 0.55, 0.02)
        s.flat("board", rect(half - 0.1, 11.6, 12.1), 0.0, 0.05)
        bay.put(s, turn, (x, y))
    w.put(bay, -90.0, (left, -3.45))


def _oriel(w: _House, turn: float, at: tuple[float, float], half: float, out: float, z0: float, z1: float) -> None:  # noqa: E501  # fmt: skip
    """A window of three faces that stands out from an upper wall on small brackets."""
    o = _House("oriel")
    inner = half - out * 0.75
    plan: Section = [(-half, 0.0), (-inner, -out), (inner, -out), (half, 0.0)]
    o.upright("red", plan, z0, z1)
    o.upright("red", [(x * 1.07, y * 1.18) for x, y in plan], z1 - 0.02, z1 + 0.12)
    o.upright("red", [(x * 1.04, y * 1.1) for x, y in plan], z0 - 0.06, z0 + 0.06)
    f = _House("faces")
    n = 2 if inner > 0.7 else 1
    for k in range(n):
        c = inner / n
        f.light(-inner + c * (2 * k + 1), c - 0.05, z0 + 0.14, z1 - 0.12, 0.66, 0.0)
    o.put(f, 0.0, (0.0, -out))
    for s in (-1, 1):
        g = _House("cheek")
        g.light(0.0, out * 0.5, z0 + 0.14, z1 - 0.12, 0.66, 0.0)
        o.put(g, 53.13 * s, (s * (half + inner) / 2, -out / 2))
        o.m.prism("red", [(0.0, z0 - 0.05), (-out * 0.8, z0 - 0.05), (0.0, z0 - 0.3)], "x", s * inner * 0.6 - 0.05, s * inner * 0.6 + 0.05)  # noqa: E501  # fmt: skip
    w.put(o, turn, at)


def _east_wing(w: _House) -> None:
    """The wing that runs back from the old range to the east."""
    top, slope, end = 20.2, 0.97, -16.5
    w.body("x", 6.1, 3.0, 8.75, (17.0, 17.4), top - 0.13, end, -7.0)
    w.m.prism("board", [(3.9, 17.9), (8.3, 17.9), (6.1, top - 0.13)], "x", end - 1.0, end)
    w.roof("x", 6.1, top, slope, 2.9, 2.95, end - 1.4, -6.5)
    w.box("board", end, -12.1, 1.95, 3.6, FOOT, 17.5)
    w.box("shingle", end - 1.0, -12.1, 1.45, 3.45, 17.5, 17.68)
    f = _House("front")
    f.band("red", end - 0.4, -12.2, 17.36, 17.6, 0.5, 0.05)
    f.window(-14.43, 0.5, 15.6, 17.15)
    f.strip(end, -12.25, 14.32, 14.56)
    for x, half in ((-15.76, 0.63), (-12.98, 0.6)):
        f.strip(x - half, x + half, 12.52, 12.62)
        f.flat("sash", rect(half, 12.62, 14.3), x, 0.05)
        for i in range(3):
            for k in range(3):
                g = half / 3
                f.flat("glass", rect(g - 0.03, 12.68 + 0.54 * k, 13.17 + 0.54 * k), x - half + g * (2 * i + 1), 0.06)  # noqa: E501  # fmt: skip
    f.strip(-15.1, -13.6, 11.55, 14.35, 0.04)
    f.french(-14.35, 0.55, 11.8, 13.7)
    w.box("concrete", -15.1, -13.6, 1.3, 2.0, FOOT, 11.6)
    w.put(f, 0.0, (0.0, 1.95))
    w.corner(end + 0.08, 2.03, 17.4)
    # The end wall, with a bay of two floors.
    w.box("board", end - 0.8, end + 0.1, 4.5, 7.7, FOOT, 17.8)
    w.box("shingle", end - 1.6, end + 0.1, 4.3, 7.9, 17.8, 17.97)
    w.box("red", end - 0.85, end + 0.1, 4.45, 7.75, 14.3, 14.55)
    b = _House("bay")
    for z0, z1 in ((12.4, 14.0), (15.5, 17.2)):
        b.window(end - 0.36, 0.28, z0, z1)
    w.put(b, 0.0, (0.0, 4.5))
    # The back gable, and the low roofs behind it.
    w.body("y", -13.85, -15.55, -12.15, (17.9, 17.9), 20.0, 8.0, 10.2)
    w.roof("y", -13.85, 20.13, 1.2, 2.05, 2.05, 7.0, 10.55)
    w.lean("x", [(8.6, 12.95), (11.15, 12.05)], -15.6, -10.3)


def _back(w: _House) -> None:
    """The two ranges side by side behind the main block, and what stands against them."""
    end, top, slope = 22.9, 21.65, 0.8
    w.body("y", 2.05, -1.0, 5.1, (19.1, 19.05), top - 0.13, 2.5, end - 0.25)
    w.body("y", -4.18, -7.55, -1.0, (18.85, 19.1), top - 0.13, 2.5, end - 0.25)
    w.roof("y", 2.05, top, slope, 3.05, 3.45, 1.0, end)
    w.roof("y", -4.18, top, slope, 3.75, 3.18, 1.0, end)
    # A window's gable in the east eave.
    w.m.prism("board", [(13.6, 18.0), (16.2, 18.0), (16.2, 19.3), (14.9, 20.55), (13.6, 19.3)], "x", -8.4, -5.5)  # noqa: E501  # fmt: skip
    w.roof("x", 14.9, 20.72, 1.05, 1.7, 1.7, -8.75, -5.3)
    # Two smaller gables at the far end.
    w.body("y", -4.2, -6.85, -1.65, (18.5, 18.5), 20.65, end - 0.5, 25.4)
    w.roof("y", -4.2, 20.85, 0.8, 2.95, 2.95, end - 0.4, 25.7)
    w.body("y", 2.0, 1.1, 2.95, (20.55, 20.55), 20.7, end - 0.5, 25.4)
    w.roof("y", 2.0, 20.88, 0.15, 1.2, 1.2, end - 0.4, 25.7, edge=False)
    f = _House("west side")
    f.eaves(MAIN_S + 0.2, end - 0.3, 18.98, 0.4, 0.75)
    f.strip(MAIN_S, end - 0.25, 15.3, 15.48)
    f.window(6.55, 0.42, 15.55, 18.05, 1, 0.4)
    for x, half, n in ((8.7, 0.42, 1), (10.2, 0.6, 1), (13.6, 0.88, 2), (17.9, 0.58, 1), (21.0, 0.58, 1)):  # noqa: E501  # fmt: skip
        f.window(x, half, 16.1 if half > 0.5 else 16.35, 18.0, n)
    f.strip(end - 0.38, end - 0.25, FOOT, 18.5)
    w.put(f, 90.0, (5.1, 0.0))
    # Low rooms along the west side, with a small gable over their far door.
    w.lean("y", [(5.0, 14.98), (7.3, 14.95), (9.75, 13.72)], 4.3, 10.0)
    w.lean("y", [(6.9, 14.98), (7.3, 14.95), (9.75, 13.72)], 2.6, 4.6)
    s = _House("lean windows")
    for x, half in ((3.95, 0.66), (7.8, 0.78)):
        s.window(x, half, 13.05, 13.5, 2, 0.0)
    w.put(s, 90.0, (9.5, 0.0))
    w.body("x", 12.6, 11.3, 13.9, (14.1, 14.1), 14.75, 5.0, 9.3)
    w.roof("x", 12.6, 14.92, 0.5, 1.55, 1.55, 5.0, 9.6)
    # The long low room along the east side, and the low roofs at the far end.
    w.lean("y", [(-7.4, 15.42), (-10.15, 14.68)], 9.1, 22.7)
    w.lean("y", [(-6.7, 13.55), (-9.4, 13.0)], 22.6, 25.2)
    w.lean("x", [(22.6, 14.75), (24.8, 14.15)], -1.5, 1.0)


def _south_west_wing(w: _House) -> None:
    """The single-storey wing that runs west from the far end."""
    top, slope = 16.35, 0.76
    w.body("x", 20.05, 17.9, 22.3, (14.6, 14.55), top - 0.13, 5.0, 20.0)
    w.roof("x", 20.05, top, slope, 2.65, 2.65, 5.0, 20.3)
    # Its gable towards the garden, and the longer one behind.
    w.body("y", 15.33, 13.5, 17.15, (14.75, 14.75), 16.2, 15.75, 19.0)
    w.roof("y", 15.33, 16.38, 0.81, 2.35, 2.3, 15.1, 20.0)
    b = _House("boards")
    b.barge(2.33, 16.35, 0.81, 0.24, 0.05)
    w.put(b, 0.0, (15.33, 15.13))
    f = _House("gable")
    f.window(14.55, 0.6, 12.3, 13.95, 2)
    f.window(16.1, 0.6, 12.3, 13.95, 2)
    f.strip(13.5, 17.15, 14.1, 14.25)
    for x in (13.5, 17.02):
        f.strip(x, x + 0.13, FOOT, 14.6)
    w.put(f, 0.0, (0.0, 15.75))
    n = _House("north")
    n.eaves(8.3, 13.4, 14.5, 0.38, 0.6)
    n.window(11.1, 1.25, 12.3, 13.75, 3)
    w.put(n, 0.0, (0.0, 17.9))
    w.body("y", 7.1, 5.3, 9.1, (14.7, 14.55), 16.15, 20.0, 26.3)
    w.roof("y", 7.1, 16.31, 0.77, 2.55, 2.4, 20.0, 26.7)
    w.lean("x", [(18.0, 14.55), (15.4, 14.1)], 5.0, 8.3)
