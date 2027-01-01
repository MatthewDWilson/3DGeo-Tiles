# SPDX-License-Identifier: AGPL-3.0-or-later
"""Pah Homestead, Hillsborough, Auckland (Edward Mahoney, 1877 to 1879), now an arts centre.
The record beside this file (``pah_homestead.json``) gives the sources, the rights and the
position.

Built in the house's own axes: x runs along the entrance front, to the right (south-south-east)
as seen from the drive, from the middle of the entrance hall's end of the front. y runs back to
the garden. Heights are those of the LiDAR until the last step.

**Measured** in open LiDAR (2024): every roof, the verandah and its two bows, the tower, the
chimneys and the low buildings at the north end.

**Measured in photographs** of 2014, 2022 and 2026, with their cameras worked out from LiDAR: the
entrance front, the garden front, the tower, the porch and the verandah's posts.

**Measured in older photographs** (1913 and 1978): the upper windows of the south end and the
openings of the north side.

**Simplified or left out:** the pierced boards of the verandah are plain with dark lozenges, the
capitals are plain blocks, and the clear blinds, the gates, the pipes, the lamps and the machines
in the yards are left out. The low buildings at the north end are plain shapes.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point, Solid
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, bow, rect, span

#: The paving in front of the entrance porch, which is height 0 in the finished model. The ground
#: at the far north end is 1.2 m lower.
DATUM = 85.75
FOOT = 84.4
#: The way the entrance front runs (degrees from east, anticlockwise).
TURN = -73.1

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#eee2bd", 0.75),
    "trim": ("#f4ebcd", 0.7),
    "shade": ("#a3987a", 0.85),
    "white": ("#e4e8f1", 0.6),
    "sash": ("#a9b4d3", 0.6),
    "glass": ("#2f3940", 0.2),
    "slate": ("#50505c", 0.7),
    "iron": ("#b4c3cc", 0.5),
    "pot": ("#b98a52", 0.8),
    "stone": ("#73757a", 0.85),
    "door": ("#4a2a2a", 0.6),
}

#: The main block's walls: left, right, front; the front bay's line and its right end.
LEFT, RIGHT, FACE, BAY_FACE, BAY_END = -9.95, 8.74, 1.70, 1.27, -2.73
#: The garden side: the right bay's wall and end, the left bay's wall.
GARDEN_R, END_R, GARDEN_L = 21.45, 10.93, 23.35
#: The tower: centre, half its width, wall top, tip of its eaves.
TX, TY, THALF, TOP, TEAVE = -0.56, 20.9, 2.69, 102.56, 3.33
#: The eaves of the main block and of the wing: the underside and the tip of the slates.
EAVE_FOOT, EAVE, SLOPE = 94.85, 95.10, 0.64
WING_FOOT, WING_EAVE, WING_SLOPE = 93.60, 93.86, 0.622
#: The wing: left, right, front, back; the link's front and back walls.
WL, WR, WF, WB, LF, LB = -23.75, -16.0, 1.55, 13.95, 3.9, 10.0
#: The band between the floors of the main block and of the wing.
BELT, WING_BELT = (90.72, 90.96), (90.28, 90.50)
#: The verandah: its floor and gutter; the outer line of its eaves.
FLOOR, GUTTER = 86.08, 89.90
#: The bow in the garden front and the one at the south end: centre; radius of the eaves.
BOW_G, BOW_S, BOW_R = (-6.21, 22.26), (9.9, 17.7), 6.28
#: How the verandah's curved roof rises, as (distance in from its edge, height).
RISE = ((0.0, 89.90), (1.2, 90.13), (2.3, 90.48), (3.3, 91.0))


class _House(Front):
    """Adds the parts of this house. Every piece of a wall stands on its line y = 0."""

    def flat(self, material: str, section: Section, at: float, out: float, deep: float = 0.35) -> None:  # noqa: E501  # fmt: skip
        """A thin board or pane on a wall, ``out`` in front of it. Only its face is seen, so its
        edges run back to one point inside the wall. ``section`` is convex and anticlockwise."""
        n = len(section)
        u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
        v: list[Point] = [(at + a, -out, b) for a, b in section] + [(at + u, deep, z)]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        self.m.add(material, v, [*tris, *(((k + 1) % n, k, n) for k in range(n))])

    def strip(self, material: str, x0: float, x1: float, z0: float, z1: float, out: float) -> None:
        self.flat(material, rect((x1 - x0) / 2, z0, z1), (x0 + x1) / 2, out)

    def block(self, x: float, half: float, top: float, foot: float, out: float) -> None:
        """A small bracket: a wedge that runs down to a point on the wall."""
        v = [(x - half, -out, top), (x + half, -out, top), (x, 0.08, top), (x, 0.08, foot)]
        self.m.add("trim", v, [(0, 1, 2), (0, 3, 1), (1, 3, 2), (0, 2, 3)])

    def corbel(self, x: float, top: float, out: float) -> None:
        """A bracket under the eaves."""
        v = [(x - 0.09, -out, top + 0.05), (x + 0.09, -out, top + 0.05), (x + 0.09, 0.05, top - 0.42), (x - 0.09, 0.05, top - 0.42), (x, 0.05, top + 0.05)]  # noqa: E501  # fmt: skip
        self.m.add("trim", v, [(0, 2, 1), (0, 3, 2), (0, 1, 4), (1, 2, 4), (3, 0, 4), (2, 3, 4)])

    def corbels(self, x0: float, x1: float, top: float, out: float, step: float = 0.77) -> None:
        n = max(1, round((x1 - x0) / step))
        for k in range(n + 1):
            self.corbel(x0 + k * (x1 - x0) / n, top, out)

    def quoins(self, x: float, side: int, z0: float, z1: float, wide: float = 0.62) -> None:
        """The corner stones at ``x``: a raised strip with joints."""
        a, b = span(x, x + side * wide)
        self.strip("trim", a, b, z0, z1, 0.04)
        n = round((z1 - z0) / 0.7)
        for k in range(1, n):
            z = z0 + (z1 - z0) * k / n
            self.flat("shade", [(a, z - 0.02), (b, z - 0.02), ((a + b) / 2, z + 0.03)], 0.0, 0.045)

    def panes(self, x: float, half: float, z0: float, z1: float, out: float, split: float) -> None:
        """The two halves of a sash window with a straight top."""
        self.strip("sash", x - half, x + half, z0, z1, out)
        mid = z0 + (z1 - z0) * split
        for a, b in ((z0 + 0.12, mid - 0.03), (mid + 0.03, z1 - 0.06)):
            self.strip("glass", x - half + 0.06, x + half - 0.06, a, b, out + 0.02)

    def light(self, x: float, half: float, sill: float, top: float, edge: float = 0.2, key: bool = True) -> None:  # noqa: E501  # fmt: skip
        """A round-headed sash window with a moulded arch on two small blocks."""
        spring = top - half
        n = 6 if half > 0.3 else 4
        self.flat("trim", arched(half + edge, sill, spring, n), x, 0.07)
        self.flat("sash", arched(half, sill, spring, n), x, 0.09)
        mid = sill + (top - sill) * 0.5
        self.strip("glass", x - half + 0.06, x + half - 0.06, sill + 0.14, mid - 0.03, 0.11)
        self.flat("glass", arched(half - 0.06, mid + 0.03, spring, n), x, 0.11)
        for s in (-1, 1):
            c = x + s * (half + edge / 2 + 0.02)
            self.block(c, edge / 2 + 0.02, spring + 0.02, spring - 0.45, 0.16)
        if key:
            self.block(x, 0.1, top + edge + 0.12, top - 0.02, 0.17)

    def sill(self, x: float, half: float, z: float, blocks: tuple[float, ...]) -> None:
        """The shelf under a window, on brackets."""
        self.band("trim", x - half, x + half, z - 0.16, z, 0.17, 0.05)
        for b in blocks:
            for s in (-1, 1):
                self.block(x + s * b, 0.09, z - 0.15, z - 0.62, 0.14)

    def upper(self, x: float, z: float = 0.0) -> None:
        """An upper window of the main block."""
        self.light(x, 0.45, 91.68 + z, 94.13 + z)
        self.sill(x, 0.84, 91.64 + z, (0.62,))

    def lower(self, x: float, half: float, z0: float, z1: float, sill: bool = True) -> None:
        """A straight window in a moulded frame."""
        self.strip("trim", x - half - 0.17, x + half + 0.17, z0 - 0.1, z1 + 0.2, 0.06)
        self.panes(x, half, z0, z1, 0.08, 0.52)
        if sill:
            self.sill(x, half + 0.27, z0 - 0.02, ())

    def segment(self, x: float, half: float, z0: float, z1: float) -> None:
        """An upper window of the wing, with a slightly bowed head."""
        head = [(u, z) for u, z in bow(half, 0.16, z1 - 0.16, 4)]
        edge = [(u, z) for u, z in bow(half + 0.17, 0.2, z1 - 0.03, 4)]
        self.flat("trim", [(-half - 0.17, z0), (half + 0.17, z0), *edge], x, 0.06)
        self.flat("sash", [(-half, z0), (half, z0), *head], x, 0.08)
        mid = (z0 + z1) / 2 + 0.05
        self.strip("glass", x - half + 0.06, x + half - 0.06, z0 + 0.12, mid - 0.03, 0.1)
        self.strip("glass", x - half + 0.06, x + half - 0.06, mid + 0.03, z1 - 0.2, 0.1)
        self.block(x, 0.09, z1 + 0.3, z1, 0.14)
        self.sill(x, half + 0.34, z0 - 0.03, (half + 0.12,))

    def triple(self, x: float, door: bool = False) -> None:
        """Three round-headed lights in a bay, the middle one higher."""
        for s in (-1, 1):
            self.light(x + s * 1.27, 0.2, 91.70, 93.90, 0.17)
        self.light(x, 0.45, 91.5 if door else 91.70, 94.17, 0.19)
        if not door:
            self.sill(x, 1.83, 91.66, (1.57, 0.72))

    def triple_low(self, x: float, z0: float = 87.05, z1: float = 89.71) -> None:
        """Three straight windows side by side, in one frame."""
        self.strip("trim", x - 1.67, x + 1.67, z0 - 0.1, z1 + 0.2, 0.06)
        for u, half in ((-1.27, 0.2), (0.0, 0.5), (1.27, 0.2)):
            self.panes(x + u, half, z0, z1, 0.08, 0.52)
        self.sill(x, 1.8, z0 - 0.03, (1.5, 0.75))

    def holes(self, x0: float, x1: float) -> None:
        """The holes of a pierced board: dark spots on its outer face."""
        n = max(1, round((x1 - x0) / 0.44))
        for k in range(n):
            u = x0 + (k + 0.5) * (x1 - x0) / n
            self.flat("shade", [(u - 0.08, 89.38), (u + 0.08, 89.38), (u, 89.51)], 0.0, 0.055, 0.0)

    def balusters(self, a: tuple[float, float], b: tuple[float, float], z0: float, z1: float, step: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        """A row of balusters from ``a`` to ``b``, each a spindle on three sides."""
        n = max(1, round(math.hypot(b[0] - a[0], b[1] - a[1]) / step))
        for k in range(n):
            t = (k + 0.5) / n
            one = Model("baluster")
            one.turned("trim", [(0.0, z0 - 0.12), (0.1, z0 + (z1 - z0) * 0.4), (0.0, z1 + 0.13)], 3)
            self.put_model(one, 0.0, (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t))

    def hip(self, x0: float, x1: float, y0: float, y1: float, eave: float, slope: float, foot: float, fascia: str = "trim") -> None:  # noqa: E501  # fmt: skip
        """A hipped roof of slates over a rectangle, with a pale board under its edge."""
        half = min(x1 - x0, y1 - y0) / 2
        top = eave + slope * half
        if x1 - x0 > y1 - y0:
            ridge = [(x0 + half, y0 + half, top), (x1 - half, y0 + half, top)]
            sides = [(0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 4), (2, 4, 5), (3, 0, 4)]
        else:
            ridge = [(x0 + half, y0 + half, top), (x0 + half, y1 - half, top)]
            sides = [(0, 1, 4), (1, 2, 5), (1, 5, 4), (2, 3, 5), (3, 0, 4), (3, 4, 5)]
        base = [(x0, y0, eave), (x1, y0, eave), (x1, y1, eave), (x0, y1, eave)]
        self.m.add("slate", [*base, *ridge], [(0, 2, 1), (0, 3, 2), *sides])
        self.box(fascia, x0 + 0.03, x1 - 0.03, y0 + 0.03, y1 - 0.03, foot, eave - 0.01)

    def bay_roof(self, x0: float, x1: float, y0: float, y1: float, c: float, clear: float) -> None:
        """A hipped roof whose front eaves, at ``y0``, are broken by a gable at ``c``.
        The front eaves start at ``clear``, beside the tower."""
        lip, deep, valley = 1.77, 0.72, 1.152
        half, mid = (x1 - x0) / 2, (x0 + x1) / 2
        top, z = EAVE + SLOPE * half, EAVE + SLOPE * deep
        points: dict[str, Point] = {
            "p": (x0, y0 + 0.5, EAVE), "q": (clear, y0 + 0.5, EAVE + SLOPE * 0.5),
            "a": (clear, y0, EAVE), "b": (c - lip, y0, EAVE), "c": (c - valley, y0 + deep, z),
            "d": (c + valley, y0 + deep, z), "e": (c + lip, y0, EAVE), "f": (x1, y0, EAVE),
            "g": (x1, y1, EAVE), "h": (x0, y1, EAVE),
            "r": (mid, y0 + half, top), "s": (mid, y1 - half, top),
        }  # fmt: skip
        self.mesh("slate", (points, "p q r,q a r,a b c,a c r,c d r,d f r,d e f,f g s,f s r,g h s,h p r,h r s"), EAVE - 0.03)  # noqa: E501  # fmt: skip
        self.box("trim", x0 + 0.03, x1 - 0.03, y0 + deep, y1 - 0.03, EAVE_FOOT, EAVE - 0.02)
        self.box("trim", clear + 0.03, c - lip, y0 + 0.03, y0 + deep, EAVE_FOOT, EAVE - 0.02)
        self.box("trim", c + lip, x1 - 0.03, y0 + 0.03, y0 + deep, EAVE_FOOT, EAVE - 0.02)
        peak = 96.42
        for s in (-1, 1):
            e = c + s * lip
            self.m.prism("slate", [(e, EAVE), (c, peak), (c, peak - 0.1), (e, EAVE - 0.1)], "y", y0 + 0.02, y0 + 2.05)  # noqa: E501  # fmt: skip
            foot = c + s * 0.62 * lip
            self.m.prism("trim", [(e, EAVE - 0.05), (c, peak - 0.05), (c, peak - 0.27), (foot, 95.33), (foot, EAVE - 0.06), (e, EAVE - 0.25)], "y", y0 - 0.02, y0 + deep)  # noqa: E501  # fmt: skip
            for u in (0.35, 0.78):
                at, under = c + s * lip * u, peak - (peak - EAVE) * u - 0.24
                self.m.prism("trim", [(y0 + deep + 0.02, under - 0.42), (y0 + deep + 0.02, under), (y0 + 0.1, under)], "x", at - 0.08, at + 0.08)  # noqa: E501  # fmt: skip
        self.m.prism("wall", [(c - lip, EAVE_FOOT - 0.05), (c + lip, EAVE_FOOT - 0.05), (c + lip, EAVE - 0.06), (c, peak - 0.06), (c - lip, EAVE - 0.06)], "y", y0 + deep - 0.01, y0 + deep + 0.6)  # noqa: E501  # fmt: skip

    def corner(self, turn: float, x: float, y: float) -> None:
        """An outer corner of the verandah's curved roof. Unturned, its edges face -x and -y."""
        r = RISE[-1][0]
        points: dict[str, Point] = {}
        for k, (d, z) in enumerate(RISE[:-1]):
            points |= {f"e{k}": (d, d, z), f"f{k}": (r, d, z), f"g{k}": (d, r, z)}
        points["t"] = (r, r, RISE[-1][1])
        faces = "e0 f0 f1,e0 f1 e1,e1 f1 f2,e1 f2 e2,e2 f2 t,e0 e1 g1,e0 g1 g0,e1 e2 g2,e1 g2 g1,e2 t g2"  # noqa: E501
        part = _House("corner")
        part.mesh("iron", (points, faces), GUTTER - 0.06)
        self.put(part, turn, (x, y))

    def skirt(self, x0: float, x1: float, y: float) -> None:
        """The curved iron roof of a straight piece of verandah whose edge is at ``y`` = 0 and
        whose wall is behind it. In the part's own axes y runs in towards the wall."""
        for (a, p), (b, q) in pairwise(RISE):
            self.m.prism("iron", [(y + a, p), (y + b, q), (y + b, q - 0.08), (y + a, p - 0.08)], "x", x0, x1)  # noqa: E501  # fmt: skip


def build() -> Model:
    w = _House("pah_homestead")
    _bodies(w)
    _roofs(w)
    _entrance_front(w)
    _garden_front(w)
    _ends(w)
    _tower(w)
    _porch(w)
    _verandah(w)
    _bows(w)
    _wing(w)
    _chimneys(w)
    _north_end(w)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)


def _bodies(w: _House) -> None:
    """The walls of the main block, the tower, the wing and the link between them."""
    w.box("wall", LEFT, RIGHT, FACE, 20.0, FOOT, EAVE_FOOT + 0.05)
    w.box("wall", LEFT, BAY_END, BAY_FACE, 3.0, FOOT, EAVE_FOOT + 0.05)
    w.box("wall", LEFT, BAY_END, 19.0, GARDEN_L, FOOT, EAVE_FOOT + 0.05)
    w.box("wall", 1.5, END_R, 13.98, GARDEN_R, FOOT, EAVE_FOOT + 0.05)
    w.box("wall", TX - THALF, TX + THALF, TY - THALF, TY + THALF, FOOT, TOP + 0.05)
    w.box("wall", WL, WR, WF, WB, FOOT, WING_FOOT + 0.05)
    w.box("wall", WR - 0.5, LEFT + 0.5, LF, LB, FOOT, WING_FOOT + 0.05)


def _roofs(w: _House) -> None:
    """The slate roofs: hipped ranges that run into one another, with gutters between."""
    for x0, x1, y0, y1 in ((0.54, 9.40, 1.12, 22.0), (-10.65, 8.83, 8.42, 14.94)):
        w.hip(x0, x1, y0, y1, EAVE, SLOPE, EAVE_FOOT)
    # The front range starts inside the roof of the front bay.
    top = EAVE + SLOPE * 4.405
    z = EAVE + SLOPE * 0.23
    w.mesh("slate", ({"a": (-6.35, 1.35, z), "b": (-4.4, 1.35, z), "c": (-4.4, 1.12, EAVE), "d": (9.4, 1.12, EAVE), "e": (9.4, 9.93, EAVE), "f": (-6.35, 9.93, EAVE), "r": (-6.35, 5.525, top), "s": (4.995, 5.525, top)}, "a b r,b c d,b d s,b s r,d e s,e f r,e r s"), EAVE - 0.03)  # noqa: E501  # fmt: skip
    w.box("trim", -4.4, 9.37, 1.15, 9.9, EAVE_FOOT, EAVE - 0.02)
    # The three bays, each with a small gable that breaks its eaves. In their own axes.
    for turn, x0, x1, y0, y1, c, clear in ((0.0, -10.77, -1.92, 0.55, 9.98, -6.27, -10.72), (90.0, 13.28, 22.1, -11.6, -1.15, 17.7, 13.33), (180.0, 1.70, 10.67, -24.0, -13.42, 6.2, 3.2)):  # noqa: E501  # fmt: skip
        bay = _House("bay roof")
        bay.bay_roof(x0, x1, y0, y1, c, clear)
        w.put(bay, turn, (0.0, 0.0))
    w.m.prism("slate", [(13.3, EAVE), (17.69, 97.92), (22.08, EAVE)], "x", -6.18, 7.2)
    w.hip(-24.25, -15.42, 0.92, 14.58, WING_EAVE, WING_SLOPE, WING_FOOT)
    w.m.prism("slate", [(3.33, WING_EAVE), (6.97, 96.1), (10.61, WING_EAVE)], "x", -19.8, -9.0)
    w.box("trim", -15.6, LEFT, 3.36, 10.58, WING_FOOT, WING_EAVE - 0.01)
    # The skylight over the stairs, and two small roof windows.
    for y0, y1, z0, z1 in ((11.55, 13.25, 97.1, 96.16), (11.55, 10.05, 97.1, 96.15)):
        a, b = span(y0, y1)
        za, zb = (z0, z1) if y0 < y1 else (z1, z0)
        w.m.prism("white", [(a, za - 0.1), (b, zb - 0.1), (b, zb + 0.2), (a, za + 0.2)], "x", -2.05, 0.85)  # noqa: E501  # fmt: skip
        for k in range(3):
            x = -1.92 + 0.9 * k
            w.m.prism("glass", [(a + 0.1, za), (b - 0.1, zb), (b - 0.1, zb + 0.28), (a + 0.1, za + 0.2)] if y0 < y1 else [(a + 0.1, za), (b - 0.1, zb), (b - 0.1, zb + 0.2), (a + 0.1, za + 0.28)], "x", x, x + 0.82)  # noqa: E501  # fmt: skip
    for x, y0, y1, za, zb in ((-0.35, 16.53, 17.55, 97.18, 97.83), (-6.45, 8.0, 9.0, 96.33, 95.69)):
        w.m.prism("white", [(y0, za - 0.1), (y1, zb - 0.1), (y1, zb + 0.14), (y0, za + 0.14)], "x", x - 0.5, x + 0.5)  # noqa: E501  # fmt: skip
        w.m.prism("glass", [(y0 + 0.12, za), (y1 - 0.12, zb), (y1 - 0.12, zb + 0.2), (y0 + 0.12, za + 0.2)], "x", x - 0.38, x + 0.38)  # noqa: E501  # fmt: skip


def _storey(f: _House, x0: float, x1: float, out: float, low: bool = True) -> None:
    """The boards along a wall of the main block: under the eaves and between the floors."""
    f.strip("trim", x0, x1, 94.46, 94.7, 0.05)
    if low:
        f.strip("trim", x0, x1, *BELT, 0.07)
    f.corbels(x0 + 0.15, x1 - 0.15, EAVE_FOOT, out)


def _entrance_front(w: _House) -> None:
    f = _House("entrance front")
    _storey(f, BAY_END, RIGHT, 0.52)
    f.quoins(RIGHT, -1, 85.9, 94.46)
    for x in (-0.585, 2.785, 6.06):
        f.upper(x)
    for x in (2.785, 6.075):
        f.lower(x, 0.5, 86.83, 89.65)
    f.strip("trim", BAY_END, RIGHT, 85.4, 86.25, 0.06)
    # The entrance: a wide door between two side lights and four columns, under a round fanlight.
    c = -0.68
    f.flat("trim", [(1.22 * math.cos(math.pi * k / 8), 89.1 + 1.12 * math.sin(math.pi * k / 8)) for k in range(9)], c, 0.05)  # noqa: E501  # fmt: skip
    f.flat("glass", [(0.95 * math.cos(math.pi * k / 8), 89.1 + 0.86 * math.sin(math.pi * k / 8)) for k in range(9)], c, 0.07)  # noqa: E501  # fmt: skip
    f.strip("door", c - 0.62, c + 0.62, 86.22, 88.81, 0.04)
    f.strip("glass", c - 0.5, c + 0.5, 87.5, 88.7, 0.06)
    for s in (-1, 1):
        f.strip("door", *span(c + s * 1.02, c + s * 1.3), 86.22, 88.81, 0.04)
        f.strip("glass", *span(c + s * 1.06, c + s * 1.26), 87.2, 88.7, 0.06)
        for u, r in ((0.86, 0.12), (1.55, 0.1)):
            f.box("white", c + s * u - r, c + s * u + r, -0.3, 0.05, 86.22, 88.82)
        f.box("trim", c + s * 2.3 - 0.1, c + s * 2.3 + 0.1, -0.12, 0.05, 86.22, 89.95)
    f.box("trim", c - 1.8, c + 1.8, -0.36, 0.05, 88.81, 89.12)
    w.put(f, 0.0, (0.0, FACE))
    b = _House("front bay")
    _storey(b, LEFT, -8.1, 0.52)
    _storey(b, -4.45, BAY_END, 0.52)
    b.strip("trim", -8.1, -4.45, *BELT, 0.07)
    b.quoins(LEFT, 1, 85.9, 94.46)
    b.quoins(BAY_END, -1, 85.9, 94.46)
    b.triple(-6.39)
    b.triple_low(-6.39)
    b.strip("trim", LEFT, BAY_END, 85.4, 86.25, 0.06)
    w.put(b, 0.0, (0.0, BAY_FACE))
    # The bay's short return.
    side = _House("return")
    side.strip("trim", BAY_FACE, FACE, 85.9, 94.46, 0.04)
    w.put(side, 90.0, (BAY_END, 0.0))


def _garden_front(w: _House) -> None:
    """The garden side. In its parts, x runs the other way."""
    f = _House("garden right")
    _storey(f, -END_R, -2.3, 0.55, low=False)
    f.quoins(-END_R, 1, 86.1, 94.46)
    for x in (8.805, 6.18, 3.58):
        f.upper(-x, 0.04)
    f.triple_low(-6.1, 86.85, 89.6)
    w.put(f, 180.0, (0.0, GARDEN_R))
    f = _House("garden left")
    _storey(f, 3.3, 4.4, 0.55, low=False)
    _storey(f, 8.05, -LEFT, 0.55, low=False)
    f.quoins(-LEFT, -1, 86.1, 94.46)
    f.triple(6.21, door=True)
    w.put(f, 180.0, (0.0, GARDEN_L))


def _ends(w: _House) -> None:
    """The south end, whose x is the house's y, and the north side, whose x is minus y."""
    f = _House("south end")
    _storey(f, FACE, 13.2, 0.55, low=False)
    f.quoins(FACE, 1, 90.9, 94.46)
    for y in (3.4, 7.4, 11.4):
        f.upper(y, 0.04)
    w.put(f, 90.0, (RIGHT, 0.0))
    f = _House("south bay")
    _storey(f, 13.98, 15.85, 0.55, low=False)
    _storey(f, 19.55, GARDEN_R, 0.55, low=False)
    f.quoins(13.98, 1, 86.1, 94.46)
    f.quoins(GARDEN_R, -1, 86.1, 94.46)
    f.triple(17.7, door=True)
    w.put(f, 90.0, (END_R, 0.0))
    f = _House("north side")
    _storey(f, -GARDEN_L, -11.2, 0.55, low=False)
    f.quoins(-GARDEN_L, 1, 86.1, 94.46)
    for y in (21.15, 17.35):
        f.upper(-y, 0.04)
        f.lower(-y, 0.45, 86.9, 89.65, sill=False)
    f.flat("trim", arched(0.95, 90.95, 93.3, 8), -13.2, 0.06)
    f.flat("sash", arched(0.77, 91.0, 93.3, 8), -13.2, 0.08)
    for u in (-0.36, 0.36):
        f.strip("glass", -13.2 + u - 0.32, -13.2 + u + 0.32, 91.1, 93.2, 0.1)
    f.flat("glass", [(0.68 * math.cos(math.pi * k / 6), 93.34 + 0.6 * math.sin(math.pi * k / 6)) for k in range(7)], -13.2, 0.1)  # noqa: E501  # fmt: skip
    f.lower(-13.0, 0.38, 87.3, 89.3)
    w.put(f, -90.0, (LEFT, 0.0))
    f = _House("north return")
    _storey(f, BAY_FACE, LF - 0.2, 0.5, low=False)
    f.strip("trim", BAY_FACE, LF, *BELT, 0.07)
    w.put_model(f.m.placed(180.0, (0.0, 0.0)), 90.0, (LEFT, BAY_FACE + LF))


def _tower(w: _House) -> None:
    x0, x1, y0, y1 = TX - THALF, TX + THALF, TY - THALF, TY + THALF
    for out, z0, z1 in ((0.28, 94.95, 95.18), (0.08, 98.0, 98.23)):
        w.box("trim", x0 - out, x1 + out, y0 + (0.3 if z0 < 96 else -out), y1 + out, z0, z1)
    e = TEAVE
    w.box("trim", TX - e, TX + e, TY - e, TY + e, TOP, 102.80)
    # The roof, cut off under the small lantern.
    m = Model("tower roof")
    m.tapered("slate", (TX, TY), [(e + 0.03, 102.80), (0.72, 104.34)])
    m.tapered("trim", (TX, TY), [(0.74, 104.25), (0.72, 104.6), (0.95, 104.95)])
    m.tapered("trim", (TX, TY), [(1.1, 104.93), (1.12, 105.08)])
    m.tapered("iron", (TX, TY), [(1.13, 105.08), (0.02, 105.75)])
    w.m.solids += m.solids
    w.m.rod("white", (TX, TY, 105.7), (TX, TY, 106.85), 0.07, 0.008, 4)
    for turn, at in ((0.0, (TX, y0)), (90.0, (x1, TY)), (180.0, (TX, y1)), (-90.0, (x0, TY))):
        f = _House("tower side")
        f.corbels(-THALF + 0.15, THALF - 0.15, TOP, 0.52, 0.6)
        for s in (-1, 1):
            f.quoins(s * THALF, -s, 98.25 if turn != 180.0 else 95.2, TOP - 0.25)
        for u in (-1.36, 0.0, 1.36):
            f.light(u, 0.385, 99.04, 101.62, 0.17, key=False)
        f.band("trim", -1.95, 1.95, 98.9, 99.02, 0.14, 0.05)
        for u in (-1.95, -0.68, 0.68, 1.95):
            f.block(u, 0.09, 98.9, 98.3, 0.12)
        for u in (-1.32, 1.32):
            f.strip("shade", u - 0.4, u + 0.4, 98.45, 98.72, 0.03)
        if turn == 180.0:
            _tower_garden(f)
        w.put(f, turn, at)


def _tower_garden(f: _House) -> None:
    """The small balcony, the round window and the window below them."""
    f.band("trim", -0.98, 0.98, 98.0, 98.23, 0.62, 0.1)
    f.band("trim", -0.78, 0.78, 98.2, 99.02, 0.5, 0.1)
    f.strip("shade", -0.42, 0.42, 98.5, 98.78, 0.51)
    for s in (-1, 1):
        f.block(s * 0.68, 0.13, 98.02, 97.45, 0.5)
    ring = [(math.cos(2 * math.pi * k / 14), math.sin(2 * math.pi * k / 14)) for k in range(14)]
    for material, r, out in (("trim", 0.81, 0.08), ("sash", 0.58, 0.1), ("glass", 0.52, 0.12)):
        f.flat(material, [(r * u, 96.7 + r * v) for u, v in ring], 0.0, out)
    f.block(0.0, 0.1, 97.75, 97.35, 0.15)
    f.band("trim", -1.0, 1.0, 95.76, 95.88, 0.14, 0.05)
    f.quoins(-THALF, 1, 86.1, 94.7)
    f.quoins(THALF, -1, 86.1, 94.7)
    f.strip("trim", -THALF, THALF, 94.46, 94.7, 0.05)
    f.light(0.0, 0.5, 91.70, 94.22)
    f.sill(0.0, 0.84, 91.66, (0.65,))
    f.triple_low(0.0, 87.05, 89.6)


def _porch(w: _House) -> None:
    """The entrance porch on its groups of columns, with a balustrade above."""
    x0, x1, y0 = -3.31, 1.71, -4.66
    w.box("trim", x0, x1, y0, FACE, 89.95, 90.56)
    w.box("trim", x0 - 0.12, x1 + 0.12, y0 - 0.12, FACE, 90.5, 90.6)
    w.box("trim", x0 - 0.25, x1 + 0.25, y0 - 0.25, FACE, 90.58, 90.72)
    # The parapet: foot, piers, balusters and rail on three sides, and a low slate roof inside.
    a, b, c, d = x0 + 0.02, x1 - 0.02, y0 + 0.02, 1.2
    for u0, u1, v0, v1 in ((a, b, c, c + 0.28), (a, a + 0.28, c, FACE), (b - 0.28, b, c, FACE)):
        w.box("trim", u0, u1, v0, v1, 90.7, 91.0)
        w.box("trim", u0 - 0.03, u1 + 0.03, v0 - 0.03, v1 + (0.0 if v1 == FACE else 0.03), 91.47, 91.62)  # noqa: E501  # fmt: skip
    for u0, u1, v0, v1 in ((a, a + 0.9, c, c + 0.28), (b - 0.9, b, c, c + 0.28), (a, a + 0.28, c, c + 0.65), (b - 0.28, b, c, c + 0.65), (a, a + 0.28, 0.1, FACE), (b - 0.28, b, 0.1, FACE)):  # noqa: E501  # fmt: skip
        w.box("trim", u0, u1, v0, v1, 90.95, 91.5)
    w.balusters((a + 0.9, c + 0.14), (b - 0.9, c + 0.14), 91.0, 91.47)
    for u in (a + 0.14, b - 0.14):
        w.balusters((u, c + 0.65), (u, 0.1), 91.0, 91.47)
    w.hip(a + 0.35, b - 0.35, c + 0.35, d, 90.85, 0.32, 90.6)
    # The columns.
    for s, x in ((-1, -3.09), (1, 1.48)):
        inner = x - s * 0.56
        lo, hi = span(x + s * 0.27, inner - s * 0.27)
        w.box("stone", lo, hi, -4.75, -4.13, FOOT, 86.27)
        w.box("stone", *span(x + s * 0.27, x - s * 0.27), -4.2, -3.55, FOOT, 86.27)
        w.box("stone", *span(x + s * 0.27, x - s * 0.27), 0.2, FACE, FOOT, 86.12)
        for cx, cy, z in ((x, -4.44, 86.27), (inner, -4.44, 86.27), (x, -3.84, 86.27), (x, 0.5, 86.12)):  # noqa: E501  # fmt: skip
            col = Model("column")
            col.tapered("white", (cx, cy), [(0.21, z - 0.02), (0.155, z + 0.2), (0.14, 89.66)], 6)
            w.m.solids += col.solids
            w.box("white", cx - 0.25, cx + 0.25, cy - 0.18, cy + 0.18, 89.64, 89.96)
    for k in range(3):
        w.box("stone", -1.95, 0.75, 0.62 + 0.33 * k, FACE, FOOT, 85.90 + 0.16 * k)


def _posts(w: _House, x: float, y: float, across: float, count: int = 2) -> None:
    """A group of thin columns in a row along the direction ``across`` (degrees), on one foot."""
    p = _House("posts")
    half = 0.115 + 0.17 * (count - 1)
    p.box("white", -half, half, -0.1, 0.1, FLOOR - 0.02, 86.28)
    p.box("trim", -half, half, -0.09, 0.09, 88.92, GUTTER - 0.1)
    for k in range(count):
        u = 0.34 * (k - (count - 1) / 2)
        p.m.tapered("white", (u, 0.0), [(0.075, 86.26), (0.06, 88.94)])
    w.put_model(p.m, across, (x, y))


def _board(w: _House, p: tuple[float, float], q: tuple[float, float]) -> None:
    """The pierced board between two groups of posts, with rounded ends to its opening."""
    long = math.hypot(q[0] - p[0], q[1] - p[1])
    f = _House("board")
    f.box("white", 0.0, long, -0.04, 0.04, 89.27, GUTTER - 0.08)
    for x, s in ((0.25, 1), (long - 0.25, -1)):
        f.m.prism("white", [(x, 88.86), (x, 89.29), (x + s * 0.42, 89.29), (x + s * 0.12, 89.17)], "y", -0.035, 0.035)  # noqa: E501  # fmt: skip
    f.holes(0.3, long - 0.3)
    w.put(f, math.degrees(math.atan2(q[1] - p[1], q[0] - p[0])), p)


def _on(bow_at: tuple[float, float], r: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    return bow_at[0] + r * math.cos(a), bow_at[1] + r * math.sin(a)


def _verandah(w: _House) -> None:
    """The straight parts of the verandah: floor, posts, boards and iron roof."""
    for x0, x1, y0, y1 in ((-13.05, 5.3, 20.0, 26.65), (-13.05, -9.0, 10.6, 26.65), (2.0, 13.95, 20.0, 24.45), (8.0, 13.95, 10.9, 24.45), (8.0, 11.75, FACE, 12.0)):  # noqa: E501  # fmt: skip
        w.box("trim", x0, x1, y0, y1, FOOT, FLOOR)
    for k in range(2):  # the steps to the garden
        w.box("trim", 5.7, 8.3, 24.0, 25.6 - 0.45 * k, FOOT, 85.68 + 0.2 * k)
    # The roofs. A part's x runs along the eaves and its y in towards the wall.
    for x, y, turn, a, b, a0, b0 in ((0.0, 26.95, 180.0, -2.25, 10.05, -5.55, 13.35), (0.0, 24.75, 180.0, -10.9, -2.1, -14.2, -5.6), (-13.35, 0.0, -90.0, -23.65, -10.55, -26.95, -10.55), (14.2, 0.0, 90.0, 14.15, 21.45, 10.85, 24.75), (12.0, 0.0, 90.0, 4.75, 13.2, 1.45, 10.9)):  # noqa: E501  # fmt: skip
        f = _House("skirt")
        f.skirt(a, b, 0.0)
        f.strip("trim", a0, b0, GUTTER - 0.24, GUTTER - 0.02, 0.03)
        w.put(f, turn, (x, y))
    for turn, x, y in ((90.0, 12.0, 1.45), (90.0, 14.2, 10.85), (180.0, 14.2, 24.75), (180.0, 5.55, 26.95), (-90.0, -13.35, 26.95)):  # noqa: E501  # fmt: skip
        w.corner(turn, x, y)
    # Posts and boards, on the line 0.45 m in from the eaves.
    g = [(4.95, 26.4), (1.45, 26.4), (-2.2, 26.4)]
    r = [(13.75, 24.2), (11.08, 24.2), (8.18, 24.2), (4.95, 24.2)]
    n = [(-12.8, y) for y in (26.4, 23.1, 19.9, 16.65, 13.15, 10.8)]
    s = [(13.75, 11.15), (11.55, 11.15), (11.55, 7.2), (11.55, 1.95)]
    for line, turn in ((g, 180.0), (r, 180.0), ([(-10.25, 26.4), (-12.8, 26.4)], 180.0), (n, -90.0), (s[:0:-1], 90.0), ([s[0], (13.75, 13.0)], 90.0), ([(13.75, 22.35), (13.75, 24.2)], 90.0), ([s[0], s[1]], 180.0), ([(8.8, 1.95), (11.55, 1.95)], 0.0)):  # noqa: E501  # fmt: skip
        for p, q in pairwise(line):
            _board(w, p, q)
        for p in line[1:-1]:
            _posts(w, *p, turn)
    for x, y in ((-2.2, 26.4), (-10.25, 26.4), (4.95, 26.4), (13.75, 24.2), (-12.8, 26.4)):
        _posts(w, x, y, 0.0, 3)
    for x, y in ((13.75, 22.35), (13.75, 13.0), (13.75, 11.15), (11.55, 11.15), (-12.8, 10.8)):
        _posts(w, x, y, 90.0)
    _posts(w, 11.4, 1.95, 0.0, 2)
    _posts(w, 9.0, 1.95, 0.0, 2)
    # The glazed end by the drive.
    for x, y, turn, a, b in ((0.0, 1.95, 0.0, 9.3, 11.1), (11.55, 0.0, 90.0, 2.3, 6.85), (11.55, 0.0, 90.0, 7.55, 10.8)):  # noqa: E501  # fmt: skip
        f = _House("glazing")
        f.box("trim", a - 0.2, b + 0.2, -0.05, 0.1, FLOOR, 86.8)
        f.box("sash", a - 0.2, b + 0.2, -0.06, 0.06, 86.8, 89.3)
        c = 2 if b - a < 2.5 else 4
        for k in range(c):
            u0, u1 = a + (b - a) * k / c + 0.05, a + (b - a) * (k + 1) / c - 0.05
            for z0, z1 in ((86.95, 88.1), (88.16, 89.15)):
                f.strip("glass", u0, u1, z0, z1, 0.08)
        w.put(f, turn, (x, y))


def _bows(w: _House) -> None:
    """The two bows: a curved verandah round a curved bay, with a balcony on top."""
    for (cx, cy), turn, half in ((BOW_G, 90.0, 41.5), (BOW_S, 0.0, 47.0)):
        m = _House("bow")
        steps = 8
        m.m.arc("trim", 1.0, 5.98, FOOT, FLOOR + 0.01, turn, half, steps)
        for (a, za), (b, zb) in pairwise(RISE):
            _cone(m, BOW_R - b, BOW_R - a, zb, za, turn, half + 3.0, steps)
        m.m.arc("trim", BOW_R - 0.03, BOW_R + 0.02, GUTTER - 0.24, GUTTER - 0.02, turn, half, steps)
        m.m.arc("iron", 1.0, 3.05, 90.6, 91.05, turn, 80.0, 6)
        # The bay itself, with three curved windows.
        m.m.arc("wall", 0.5, 2.35, FOOT, 90.7, turn, 80.0, 9)
        for k in (-1, 0, 1):
            t, h = turn + 43.0 * k, 11.5
            m.m.arc("sash", 2.2, 2.39, 87.0, 89.65, t, h, 1)
            for z0, z1 in ((87.12, 88.35), (88.41, 89.58)):
                m.m.arc("glass", 2.2, 2.41, z0, z1, t, h - 2.0, 1)
        for part in (-1.5, -0.5, 0.5, 1.5):
            p = _on((0.0, 0.0), 2.38, turn + 43.0 * part)
            col = Model("column")
            col.tapered("white", p, [(0.1, 87.0), (0.08, 89.7)], 6)
            m.m.solids += col.solids
        m.m.arc("trim", 2.2, 2.52, 86.85, 87.0, turn, 78.0, 7)
        # The balcony: rail, piers and balusters.
        m.m.arc("trim", 2.3, 2.64, 91.56, 91.72, turn, 65.0, 7)
        for k in range(5):
            m.m.arc("trim", 2.34, 2.58, 91.0, 91.58, turn - 60.0 + 30.0 * k, 4.0 if 0 < k < 4 else 5.0, 1)  # noqa: E501  # fmt: skip
        for k in range(4):
            for j in range(4):
                p = _on((0.0, 0.0), 2.46, turn - 60.0 + 30.0 * k + 6.6 + 5.6 * j)
                m.balusters(p, (p[0] + 0.01, p[1]), 91.12, 91.56)
        w.put_model(m.m, 0.0, (cx, cy))
        ends = 44.0 if turn == 90.0 else 49.5
        pts = [_on((cx, cy), 5.84, turn + d) for d in (-ends, -14.2, 14.2, ends)]
        for p, q in pairwise(pts):
            _curved_board(w, (cx, cy), p, q)
        for d in (14.2, -14.2):
            _posts(w, *_on((cx, cy), 5.84, turn + d), turn + d + 90.0)


def _curved_board(w: _House, c: tuple[float, float], p: tuple[float, float], q: tuple[float, float]) -> None:  # noqa: E501  # fmt: skip
    """The pierced board of a bow, in two straight halves."""
    a, b = (math.degrees(math.atan2(u[1] - c[1], u[0] - c[0])) for u in (p, q))
    mid = _on(c, 5.84, (a + b) / 2)
    for u, v in ((p, mid), (mid, q)):
        long = math.hypot(v[0] - u[0], v[1] - u[1])
        f = _House("board")
        f.box("white", 0.0, long, -0.04, 0.04, 89.27, GUTTER - 0.08)
        f.holes(0.0, long)
        w.put(f, math.degrees(math.atan2(v[1] - u[1], v[0] - u[0])), u)


def _cone(w: _House, r0: float, r1: float, z0: float, z1: float, turn: float, half: float, steps: int) -> None:  # noqa: E501  # fmt: skip
    """A curved strip of sloping roof, ``z0`` high at its inner and ``z1`` at its outer edge."""
    v: list[Point] = []
    for k in range(steps + 1):
        a = math.radians(turn - half + 2 * half * k / steps)
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in ((r0, z0 - 0.08), (r1, z1 - 0.08), (r1, z1), (r0, z0))]  # noqa: E501  # fmt: skip
    tris = [(0, 1, 2), (0, 2, 3)]
    for k in range(steps):
        p, q = 4 * k, 4 * k + 4
        for i in range(4):
            j = (i + 1) % 4
            tris += [(p + i, q + i, q + j), (p + i, q + j, p + j)]
    e = 4 * steps
    w.m.add("iron", v, [*tris, (e, e + 2, e + 1), (e, e + 3, e + 2)])


def _wing(w: _House) -> None:
    """The service wing and the link between it and the main block."""
    f = _House("wing front")
    _wing_face(f, WL, WR, (-23.15, -21.17, -20.67, -19.02, -18.52, -16.55))
    for x in (-21.94, -19.8, -17.66):
        f.segment(x, 0.44, 91.19, 93.22)
    for x in (-21.99, -19.83):
        f.lower(x, 0.5, 87.29, 89.41)
    f.strip("trim", -18.33, -17.07, 85.9, 89.6, 0.06)
    f.strip("door", -18.16, -17.24, 85.95, 88.4, 0.08)
    f.strip("glass", -18.16, -17.24, 88.5, 89.4, 0.08)
    f.box("stone", -18.4, -17.0, -1.1, 0.0, FOOT, 85.95)
    w.put(f, 0.0, (0.0, WF))
    f = _House("wing back")
    _wing_face(f, -WR, -WL, (16.55, 18.52, 19.02, 20.67, 21.17, 23.15))
    for x in (17.53, 19.81, 22.03):
        f.segment(x, 0.42, 91.13, 93.22)
        f.lower(x, 0.5, 87.15, 89.33)
    w.put(f, 180.0, (0.0, WB))
    f = _House("wing north")
    _wing_face(f, -WB, -WF, (-13.2, -10.3, -9.8, -6.9, -6.4, -3.3, -2.3))
    f.segment(-7.6, 0.42, 91.13, 93.1)
    w.put(f, -90.0, (WL, 0.0))
    f = _House("wing south")
    f.quoins(WF, 1, 85.9, 93.4)
    f.quoins(WB, -1, 85.9, 93.4)
    f.strip("trim", 10.0, WB, *WING_BELT, 0.07)
    for y in (2.6, 11.4, 13.2):
        f.corbel(y, WING_FOOT, 0.5)
    w.put(f, 90.0, (WR, 0.0))
    for y, turn, xs in ((LF, 0.0, (-14.49, -11.51)), (LB, 180.0, (14.39, 11.6))):
        f = _House("link")
        x0, x1 = (WR, LEFT) if turn == 0.0 else (-LEFT, -WR)
        f.strip("trim", x0, x1, *WING_BELT, 0.07)
        for x in xs:
            f.segment(x, 0.43, 91.13, 93.18)
            if turn == 0.0:
                f.lower(x, 0.5, 87.2, 89.4)
        for k in range(5):
            f.corbel(x0 + 0.5 + 1.25 * k, WING_FOOT, 0.45)
        w.put(f, turn, (0.0, y))


def _wing_face(f: _House, x0: float, x1: float, corbels: tuple[float, ...]) -> None:
    f.quoins(x0, 1, 85.9, 93.4, 0.6)
    f.quoins(x1, -1, 85.9, 93.4, 0.6)
    f.strip("trim", x0, x1, *WING_BELT, 0.07)
    f.strip("trim", x0, x1, 85.0, 86.1, 0.05)
    for x in corbels:
        f.corbel(x, WING_FOOT, 0.5)


def _stack(w: _House, x: float, y: float, hx: float, hy: float, foot: float, waist: float, cap: float) -> None:  # noqa: E501  # fmt: skip
    """A chimney: a thicker foot, a panelled shaft and a wide cap on small blocks."""
    w.box("trim", x - hx - 0.03, x + hx + 0.03, y - hy - 0.03, y + hy + 0.03, foot, waist)
    w.box("wall", x - hx, x + hx, y - hy, y + hy, waist, cap - 0.2)
    for turn, half, at in ((0.0, hx, (x, y - hy)), (180.0, hx, (x, y + hy)), (90.0, hy, (x + hx, y)), (-90.0, hy, (x - hx, y))):  # noqa: E501  # fmt: skip
        f = _House("shaft")
        n = 2 if half > 0.55 else 1
        for k in range(n):
            u = half * (2 * k + 1 - n) / n
            if cap - waist > 0.7:
                f.strip("shade", u - half / n + 0.14, u + half / n - 0.14, waist + 0.12, cap - 0.52, 0.015)  # noqa: E501  # fmt: skip
        f.m.prism("trim", [(0.05, cap - 0.42), (0.05, cap - 0.15), (-0.17, cap - 0.15)], "x", -half - 0.1, half + 0.1)  # noqa: E501  # fmt: skip
        w.put(f, turn, at)
    w.box("trim", x - hx - 0.2, x + hx + 0.2, y - hy - 0.2, y + hy + 0.2, cap - 0.17, cap)


def _chimneys(w: _House) -> None:
    _stack(w, -9.56, 4.5, 0.36, 0.72, 95.0, 96.71, 98.55)
    _stack(w, 5.05, 9.6, 0.76, 0.42, 96.5, 97.95, 99.43)
    _stack(w, 5.0, 14.55, 0.76, 0.42, 96.5, 97.95, 99.43)
    _stack(w, -3.05, 15.05, 0.38, 0.82, 95.5, 97.6, 99.0)
    _stack(w, -23.25, 11.15, 0.37, 0.42, 93.9, 95.5, 97.43)
    _stack(w, -23.25, 5.72, 0.37, 0.42, 93.9, 95.5, 97.43)
    pots = [(-9.56, 4.5 + 0.42 * k, 98.5, 100.1) for k in (-1, 0, 1)]
    pots += [(4.73 + 0.38 * k, 9.6, 99.4, 100.93) for k in range(3)]
    pots += [(4.83, 14.55, 99.4, 100.5), (5.29, 14.55, 99.4, 100.5)]
    pots += [(-3.05, 15.05 + 0.45 * k, 98.95, 100.55) for k in (-1, 0, 1)]
    for x, y, z0, z1 in pots:
        pot = Model("pot")
        pot.tapered("pot", (x, y), [(0.16, z0), (0.11, z1 - 0.25), (0.15, z1)], 5)
        w.m.solids += pot.solids


def _north_end(w: _House) -> None:
    """The kitchen, the long low range and the newer stores, which are plain shapes."""
    w.box("wall", -32.56, WL + 0.3, 2.15, 8.4, FOOT, 89.45)
    ridge = 91.96
    v: list[Point] = [(-33.0, 1.65, 89.59), (-23.8, 1.65, 89.59), (-23.8, 8.73, 89.59), (-33.0, 8.73, 89.59), (-29.4, 5.19, ridge), (-23.8, 5.19, ridge)]  # noqa: E501  # fmt: skip
    w.m.add("slate", v, [(0, 2, 1), (0, 3, 2), (0, 1, 5), (0, 5, 4), (1, 2, 5), (2, 3, 4), (2, 4, 5), (3, 0, 4)])  # noqa: E501  # fmt: skip
    w.box("trim", -32.97, -23.8, 1.68, 8.7, 89.38, 89.58)
    f = _House("kitchen")
    for x in (-30.95, -28.25, -25.22):
        f.panes(x, 0.41, 86.68, 88.87, 0.05, 0.5)
        f.sill(x, 0.55, 86.66, ())
    w.put(f, 0.0, (0.0, 2.15))
    w.box("wall", -40.7, WL + 0.3, 8.25, 13.85, FOOT, 88.2)
    w.m.prism("iron", [(7.9, 88.18), (10.99, 89.9), (14.15, 88.15)], "x", -40.8, WL + 0.1)
    w.m.prism(
        "iron", [(-34.6, 88.85), (-32.6, 89.15), (-32.6, 89.25), (-34.6, 88.95)], "y", 2.1, 8.4
    )
    w.box("wall", -34.45, -34.25, 2.2, 8.4, FOOT, 88.9)
    # The stores, one of them of 2010, behind a wall with a curved end.
    w.box("wall", -59.2, -47.3, 2.25, 14.1, FOOT, 89.42)
    z = 89.43
    w.mesh("iron", ({"a": (-59.0, 2.35, z), "b": (-47.6, 2.35, z), "c": (-47.6, 14.0, z), "d": (-59.0, 14.0, z), "r": (-53.9, 7.9, 89.75), "s": (-47.6, 7.9, 89.75)}, "a b s,a s r,c d r,c r s,d a r"), 89.35)  # noqa: E501  # fmt: skip
    w.box("trim", -59.3, -59.0, 2.2, 14.2, FOOT, 89.55)
    w.box("wall", -47.4, -40.75, 2.6, 13.9, FOOT, 88.5)
    w.m.prism("iron", [(-47.4, 88.4), (-40.8, 88.4), (-40.8, 88.56), (-43.4, 88.58), (-45.6, 89.45), (-47.4, 89.5)], "y", 2.6, 13.7)  # noqa: E501  # fmt: skip
    curve = [(-44.4 + 1.5 * math.sin(math.pi * k / 10), 90.0 - 1.4 * (1 - math.cos(math.pi * k / 10))) for k in range(6)]  # noqa: E501  # fmt: skip
    for y0, y1, low in ((2.2, 2.5, 88.1), (13.65, 13.95, 88.5)):
        w.box("wall", -47.7, -44.4, y0, y1, FOOT, 90.0)
        for (xa, za), (xb, zb) in pairwise(curve):
            w.m.prism("wall", [(xa, FOOT), (xb, FOOT), (xb, max(zb, low)), (xa, max(za, low))], "y", y0, y1)  # noqa: E501  # fmt: skip
        w.box("trim", -47.75, -44.35, y0 - 0.05, y1 + 0.05, 89.95, 90.07)
    w.box("wall", -42.9, -40.4, 2.2, 2.5, FOOT, 88.0)
    w.box("trim", -42.9, -40.4, 2.12, 2.58, 87.95, 88.12)
    w.box("wall", -35.9, -32.5, 2.2, 2.5, FOOT, 88.0)
    w.box("trim", -35.9, -32.5, 2.12, 2.58, 87.95, 88.12)
    for x in (-40.1, -36.2):
        w.box("wall", x - 0.4, x + 0.4, 1.95, 2.75, FOOT, 88.25)
        w.box("trim", x - 0.58, x + 0.58, 1.77, 2.93, 88.23, 88.42)
        w.m.solids += _ball(x, 2.35, 88.42)
    w.box("wall", -57.3, -49.6, -1.15, 2.3, FOOT, 88.7)
    w.box("iron", -57.1, -49.8, -0.95, 2.25, 88.6, 88.84)
    w.m.prism("iron", [(-57.0, 87.75), (-50.5, 87.75), (-50.5, 87.9), (-57.0, 87.9)], "y", -4.0, -1.1)  # noqa: E501  # fmt: skip
    w.box("trim", -54.9, -42.6, 14.1, 16.6, FOOT, 87.6)
    w.box("shade", -54.7, -42.8, 14.15, 16.4, 87.5, 87.62)


def _ball(x: float, y: float, z: float) -> list[Solid]:
    b = _House("ball")
    one = Model("ball")
    one.turned("trim", [(0.12, z - 0.02), (0.34, z + 0.2), (0.34, z + 0.42), (0.0, z + 0.64)], 8)
    b.put_model(one, 0.0, (x, y))
    return b.m.solids
