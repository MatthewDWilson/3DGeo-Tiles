# SPDX-License-Identifier: AGPL-3.0-or-later
"""Highwic, Epsom, Auckland (from 1862, enlarged in 1873 and by 1885), now a house museum.
The record beside this file (``highwic.json``) gives the sources, the rights and the position.

Built in the house's own axes: x runs along the entrance front, to the right (west) as seen from
the lawn, from near the middle of the entrance. y runs back (south). Heights are those of the
LiDAR until the last step.

**Measured** in open LiDAR (2024): every roof, the bays, the entrance porches, the corridor along
the yard and the chimneys.

**Measured in photographs** of 2009 and 2025, with their cameras worked out from LiDAR: the
entrance front, the east side, the bays, the hoods, the parapets and the yard's openings.

**Simplified or left out:** the pierced parapets have plain crosses, the scallops of the
bargeboards aren't pierced, and the lamps, the pipes, the cables and the weathervane are left out.
No open photograph shows the south side, the west side or the wall over the east porch, so they
have no windows. The lean-to west of the brick wing is left out: the LiDAR of 2024 has it, but a
photograph of September 2025 doesn't.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect, span

#: The gravel in front of the entrance, which is height 0 in the finished model. The ground on
#: the south side is up to 0.7 m lower.
DATUM = 74.35
FOOT = 73.5
#: The way the entrance front runs (degrees from east, anticlockwise).
TURN = 176.4

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e4c998", 0.75),
    "batten": ("#ecd6aa", 0.75),
    "trim": ("#bb8071", 0.7),
    "awning": ("#c48a7b", 0.6),
    "white": ("#ebe6dc", 0.65),
    "shade": ("#7d6a5c", 0.85),
    "glass": ("#2b2d33", 0.2),
    "slate": ("#5e5972", 0.7),
    "old slate": ("#8c8a95", 0.75),
    "lead": ("#9aa0ab", 0.6),
    "brick": ("#a4674f", 0.85),
    "cap": ("#857466", 0.85),
    "pot": ("#b07a50", 0.8),
    "door": ("#30201f", 0.6),
    "stone": ("#57585e", 0.9),
}

#: The ridges of the roofs: centre, height, rise per metre, half the width at the eaves.
Roof = tuple[float, float, float, float]
EAST: Roof = (-6.60, 83.38, 1.216, 3.40)
WEST: Roof = (5.98, 82.20, 1.290, 3.22)
MIDDLE: Roof = (6.65, 83.27, 1.170, 3.75)
LINK: Roof = (-1.50, 81.75, 1.255, 2.25)
SOUTH: Roof = (20.45, 83.07, 1.285, 3.20)
PORCH: Roof = (6.47, 81.77, 1.200, 2.05)
BRICK: Roof = (14.55, 81.70, 1.210, 2.90)
#: The lower south end of the brick wing. A tree hides its west slope from the LiDAR.
ANNEXE: Roof = (14.72, 80.60, 1.150, 2.65)
#: The walls: the entrance front, its middle part, the east side, the back of the east block,
#: the east end of the south block, the east end of the entrance block.
FRONT, RECESS, SIDE, BACK, GABLE, DOORWALL = 0.0, 0.2, -9.61, 12.85, -4.90, -11.58
#: The skirting board: its foot and top. The parapets: cornice foot, top.
SKIRT, CORNICE, PARAPET = (74.44, 74.76), 78.0, 78.86


class _House(Front):
    """Adds the parts of this house. Every piece of a wall stands on its line y = 0."""

    def flat(self, material: str, section: Section, at: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        """A thin board or pane on a wall, ``out`` in front of it. Only its face is seen, so its
        edges run back to one point inside the wall. ``section`` is convex and anticlockwise."""
        n = len(section)
        u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
        v: list[Point] = [(at + a, -out, b) for a, b in section] + [(at + u, deep, z)]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        self.m.add(material, v, [*tris, *(((k + 1) % n, k, n) for k in range(n))])

    def strip(self, material: str, x0: float, x1: float, z0: float, z1: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        self.flat(material, rect((x1 - x0) / 2, z0, z1), (x0 + x1) / 2, out, deep)

    def bar(self, material: str, a: tuple[float, float], b: tuple[float, float], half: float, out: float, deep: float = 0.1) -> None:  # noqa: E501  # fmt: skip
        """A slanting strip from ``a`` to ``b`` on the wall."""
        d = math.hypot(b[0] - a[0], b[1] - a[1])
        x, z = -(b[1] - a[1]) / d * half, (b[0] - a[0]) / d * half
        self.flat(material, [(a[0] - x, a[1] - z), (b[0] - x, b[1] - z), (b[0] + x, b[1] + z), (a[0] + x, a[1] + z)], 0.0, out, deep)  # noqa: E501  # fmt: skip

    def boards(self, x0: float, x1: float, z0: float, z1: float, roof: Roof | None = None) -> None:
        """The upright battens over the joints of the wall's boards, up to ``z1`` or a gable."""
        n = max(1, round((x1 - x0) / 0.36))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            top = z1 if roof is None else roof[1] - roof[2] * abs(x - roof[0]) - 0.2
            self.strip("batten", x - 0.03, x + 0.03, z0, top, 0.03, 0.05)

    def skirting(self, x0: float, x1: float, stone: bool = True) -> None:
        """The skirting board, and the stone footing under it if there is one."""
        self.strip("trim", x0, x1, SKIRT[0] if stone else FOOT, SKIRT[1], 0.06)
        if not stone:
            return
        self.strip("stone", x0, x1, FOOT, SKIRT[0], 0.05)

    # -- windows ------------------------------------------------------------------------

    def lattice(self, x: float, half: float, z0: float, z1: float, out: float) -> None:
        """A light with diamond panes."""
        self.strip("white", x - half, x + half, z0, z1, out)
        a, b, lo, hi = x - half + 0.05, x + half - 0.05, z0 + 0.06, z1 - 0.05
        self.strip("glass", a, b, lo, hi, out + 0.015)
        n = max(2, round((hi - lo) / (b - a) / 1.15))
        for k in range(n):
            p, q = lo + (hi - lo) * k / n, lo + (hi - lo) * (k + 1) / n
            self.bar("white", (a, p), (b, q), 0.012, out + 0.03)
            self.bar("white", (a, q), (b, p), 0.012, out + 0.03)

    def sash(self, at: float, half: float, z0: float, z1: float, out: float) -> None:
        """A sash window: two panes in a white frame."""
        self.strip("white", at - half, at + half, z0, z1, out)
        mid = (z0 + z1) / 2
        for a, b in ((z0 + 0.09, mid - 0.025), (mid + 0.025, z1 - 0.05)):
            self.strip("glass", at - half + 0.05, at + half - 0.05, a, b, out + 0.015)

    def framed(self, x: float, half: float, z0: float, z1: float, label: bool = True) -> None:
        """A sash window in a broad frame, under a square label with two small drops."""
        self.strip("trim", x - half - 0.19, x + half + 0.19, z0 - 0.07, z1 + 0.18, 0.05)
        self.sash(x, half, z0, z1, 0.065)
        if label:
            self.label(x, half + 0.3, z1 + 0.27, z1 - 0.05)

    def label(self, x: float, half: float, top: float, foot: float) -> None:
        """A square hood mould that turns down at both ends."""
        self.strip("trim", x - half, x + half, top - 0.09, top, 0.12)
        for s in (-1, 1):
            self.strip("trim", *span(x + s * half, x + s * (half - 0.08)), foot, top - 0.04, 0.1)
            self.knob(x + s * (half - 0.02), foot)

    def knob(self, x: float, z: float) -> None:
        """The small block at the foot of a hood mould."""
        v = [(x - 0.07, -0.13, z + 0.03), (x + 0.07, -0.13, z + 0.03), (x, 0.05, z + 0.03), (x, -0.03, z - 0.12)]  # noqa: E501  # fmt: skip
        self.m.add("trim", v, [(0, 1, 2), (0, 2, 3), (1, 3, 2), (0, 3, 1)])

    def triple(self, x: float, z0: float, low: float, high: float, plain: bool = False) -> None:
        """Three lights in a gable, the middle one higher, under a stepped hood mould."""
        self.strip("trim", x - 0.92, x + 0.92, z0 - 0.02, low + 0.1, 0.045)
        self.strip("trim", x - 0.36, x + 0.36, low, high + 0.12, 0.045)
        light = self.sash if plain else self.lattice
        for u, half, top in ((-0.58, 0.21, low), (0.0, 0.225, high), (0.58, 0.21, low)):
            light(x + u, half, z0 + 0.04, top, 0.06)
        self.strip("trim", x - 0.97, x + 0.97, z0 - 0.1, z0, 0.11)
        self.strip("trim", x - 0.52, x + 0.52, high + 0.2, high + 0.29, 0.12)
        for s in (-1, 1):
            for a, b, p, q in ((0.44, 0.52, low + 0.24, high + 0.25), (0.44, 1.08, low + 0.24, low + 0.33), (1.0, 1.08, low - 0.45, low + 0.3)):  # noqa: E501  # fmt: skip
                self.strip("trim", *span(x + s * a, x + s * b), p, q, 0.115)
            self.knob(x + s * 1.04, low - 0.45)

    def pointed(self, x: float, half: float, z0: float, z1: float) -> None:
        """A sash window with a slightly bowed head, under a pointed hood mould."""
        self.flat("trim", [(-half - 0.17, z0 - 0.05), (half + 0.17, z0 - 0.05), (half + 0.17, z1), (0.0, z1 + 0.2), (-half - 0.17, z1)], x, 0.05)  # noqa: E501  # fmt: skip
        self.sash(x, half, z0, z1, 0.065)
        self.strip("trim", x - half - 0.25, x + half + 0.25, z0 - 0.13, z0 - 0.05, 0.1)
        e = half + 0.32
        for s in (-1, 1):
            a, b = (x + s * e, z1 + 0.08), (x, z1 + 0.29)
            self.bar("trim", *((a, b) if s < 0 else (b, a)), 0.045, 0.13)
            self.strip("trim", *span(x + s * e, x + s * (e - 0.07)), z1 - 0.32, z1 + 0.1, 0.11)
            self.strip("trim", *span(x + s * e, x + s * (e + 0.1)), z1 - 0.38, z1 - 0.3, 0.11)

    # -- parapets, bays and gables --------------------------------------------------------

    def parapet(self, x0: float, x1: float, foot: float = CORNICE, top: float = PARAPET, cell: float = 0.27, posts: int = 1) -> None:  # noqa: E501  # fmt: skip
        """A cornice and a pierced parapet over it. The holes are dark crosses."""
        self.box("trim", x0 - 0.04, x1 + 0.04, -0.16, 0.05, foot, foot + 0.16)
        self.box("trim", x0, x1, -0.05, 0.05, foot + 0.12, top - 0.08)
        self.box("trim", x0 - 0.03, x1 + 0.03, -0.12, 0.09, top - 0.1, top)
        lo, hi = foot + 0.22, top - 0.14
        for k in range(posts):
            a = x0 + (x1 - x0) * k / posts + 0.12
            b = x0 + (x1 - x0) * (k + 1) / posts - 0.12
            self.strip("white", a, b, lo, hi, 0.065, 0.0)
            n = max(1, round((b - a) / cell))
            r, c = min((b - a) / n, hi - lo) * 0.36, (lo + hi) / 2
            for j in range(n):
                u = a + (j + 0.5) * (b - a) / n
                for s in (-1, 1):
                    self.flat("shade", [(-r, c - s * r), (0.3 * r, c - s * 0.3 * r), (r, c + s * r), (-0.3 * r, c + s * 0.3 * r)] if s > 0 else [(-r, c + r), (-0.3 * r, c - 0.3 * r), (r, c - r), (0.3 * r, c + 0.3 * r)], u, 0.075, 0.0)  # noqa: E501  # fmt: skip

    def bay(self, half: float, front: float, out: float, z0: float, z1: float, lights: str, awning: bool, footing: str = "stone") -> None:  # noqa: E501  # fmt: skip
        """A canted bay window about x = 0, with three faces and a parapet on top."""
        plan = [(-half, 0.3), (-half, 0.0), (-front, -out), (front, -out), (half, 0.0), (half, 0.3)]
        crown = 77.62 if awning else 77.45
        self.upright("wall", plan, FOOT, crown + 0.05)
        wide = [(x * 1.03, y * 1.04) for x, y in plan]
        self.upright(footing, [(x * 1.02, y * 1.03) for x, y in plan], FOOT, SKIRT[0])
        self.upright("trim", wide, *SKIRT)
        self.upright("trim", wide, z0 - 0.17, z0 - 0.05)
        side = math.hypot(half - front, out)
        lean = math.degrees(math.atan2(out, half - front))
        for turn, at, w in ((-lean, (-half, 0.0), side), (0.0, (-front, -out), 2 * front), (lean, (front, -out), side)):  # noqa: E501  # fmt: skip
            f = _House("face")
            f.parapet(0.0, w, crown, crown + 0.7)
            middle = turn == 0.0
            n = 2 if middle and lights == "lattice" else 1
            for k in range(n):
                c, h = w * (k + 0.5) / n, w / n / 2 - (0.1 if middle else 0.14)
                f.strip("trim", c - h - 0.1, c + h + 0.1, z0 - 0.06, z1 + 0.12, 0.03)
                if lights == "lattice":
                    f.lattice(c, h, z0, z1, 0.045)
                else:
                    f.sash(c, h, z0, z1, 0.045)
            if middle and lights == "sash":
                f.strip("white", w / 2 - 0.02, w / 2 + 0.02, z0 + 0.05, z1, 0.075)
            f.boards(0.03, w - 0.03, SKIRT[1], z0 - 0.17)
            self.put(f, turn, at)
        self.upright("lead", [(x * 0.95, y * 0.95) for x, y in plan], crown, crown + 0.2)
        if awning:
            top, foot = 77.62, 76.92
            a, b, c, d, e, g = 1.6, 0.95, 0.86, 2.18, 1.35, 1.55
            points: dict[str, Point] = {
                "p": (-a, 0.02, top), "q": (-b, -c, top), "r": (b, -c, top), "s": (a, 0.02, top),
                "t": (-d, 0.02, foot), "u": (-e, -g, foot), "v": (e, -g, foot),
                "w": (d, 0.02, foot), "x": (0.0, 0.02, top),
            }  # fmt: skip
            self.mesh("awning", (points, "t u q,t q p,u v r,u r q,v w s,v s r,p q x,q r x,r s x"), foot - 0.05)  # noqa: E501  # fmt: skip
            for k in range(7):
                x = -0.9 + 0.3 * k
                self.m.prism("trim", [(-c, top + 0.02), (-g, foot + 0.02), (-g, foot - 0.02), (-c, top - 0.02)], "x", x * 0.98 - 0.012, x * 0.98 + 0.012)  # noqa: E501  # fmt: skip

    def verge(self, roof: Roof, over: float, tip: float = 0.0, scallops: int = 0, lace: float = 0.2, deep: float = 0.31) -> None:  # noqa: E501  # fmt: skip
        """The boards along a gable's edges, ``over`` in front of the wall: a plain one ``deep``
        high, a scalloped one below it, and a finial whose tip is at height ``tip``."""
        c, ridge, rise, half = roof
        low = ridge - rise * half
        slant = math.hypot(1.0, rise)
        for s in (-1, 1):
            self.m.prism("trim", [(c + s * half, low - 0.05), (c, ridge - 0.05), (c, ridge - 0.05 - deep), (c + s * (half - 0.25 * deep), low - 0.72 * deep)], "y", -over - 0.03, -over + 0.12)  # noqa: E501  # fmt: skip
            if not scallops:
                continue

            def at(along: float, down: float, s: int = s) -> tuple[float, float]:
                """A point under the board: along the slope from the ridge, and square to it."""
                u = (along - down * rise) / slant
                return s * u, ridge - deep - rise * u - down * slant

            first, last = 0.3 * slant * deep / 0.31, (half - 0.55 * deep) * slant
            band = [at(first, -0.03), at(last, -0.03), at(last, 0.5 * lace), at(first, 0.5 * lace)]
            self.flat("white", band[::-s], c, over + 0.01, 0.05 - over)
            for k in range(scallops):
                p = first + (last - first) * k / scallops
                q = (last - first) / scallops
                arc = [at(p, 0.4 * lace), at(p + q, 0.4 * lace), at(p + 0.9 * q, 0.85 * lace), at(p + 0.5 * q, 1.12 * lace), at(p + 0.1 * q, 0.85 * lace)]  # noqa: E501  # fmt: skip
                self.flat("white", arc[::-s], c, over + 0.02, 0.05 - over)
        if tip:
            self.box("white", c - 0.08, c + 0.08, -over - 0.12, -over + 0.04, ridge - 1.0, ridge + 0.14)  # noqa: E501  # fmt: skip
            top = Model("finial")
            top.tapered("white", (0.0, 0.0), [(0.05, ridge - 1.22), (0.11, ridge - 0.98), (0.11, ridge - 0.86)], 4)  # noqa: E501  # fmt: skip
            top.tapered("white", (0.0, 0.0), [(0.13, ridge + 0.08), (0.13, ridge + 0.16), (0.045, tip - 0.3)], 4)  # noqa: E501  # fmt: skip
            top.turned("white", [(0.04, tip - 0.32), (0.11, tip - 0.2), (0.05, tip - 0.12), (0.0, tip)], 5)  # noqa: E501  # fmt: skip
            self.put_model(top, 0.0, (c, -over - 0.04))

    def roof(self, material: str, axis: str, roof: Roof, lo: float, hi: float) -> None:
        """The two slopes of a gabled roof and the lead on its ridge."""
        c, ridge, rise, half = roof
        low = ridge - rise * half
        for s in (-1, 1):
            self.m.prism(material, [(c, ridge), (c + s * half, low), (c + s * half, low - 0.1), (c, ridge - 0.16)], axis, lo, hi)  # noqa: E501  # fmt: skip
            # The painted boards under it, which show at the eaves.
            self.m.prism("batten", [(c, ridge - 0.12), (c + s * half * 0.99, low - 0.08), (c + s * half * 0.99, low - 0.13), (c, ridge - 0.19)], axis, lo + 0.02, hi - 0.02)  # noqa: E501  # fmt: skip
            a, b = span(c + s * half, c + s * (half + 0.09))
            self.m.prism("trim", rect((b - a) / 2, low - 0.13, low - 0.01, (a + b) / 2), axis, lo + 0.03, hi - 0.03)  # noqa: E501  # fmt: skip
        self.m.prism("lead", [(c - 0.11, ridge - 0.1), (c + 0.11, ridge - 0.1), (c, ridge + 0.045)], axis, lo + 0.05, hi - 0.05)  # noqa: E501  # fmt: skip

    def block(self, material: str, axis: str, roof: Roof, walls: tuple[float, float], lo: float, hi: float) -> None:  # noqa: E501  # fmt: skip
        """The walls and gables of a block under ``roof``, in two convex parts."""
        c, ridge, rise, _ = roof
        a, b = walls
        for e in walls:
            z = ridge - rise * abs(e - c) - 0.14
            self.m.prism(material, [(c, FOOT), (e, FOOT), (e, z), (c, ridge - 0.14)], axis, lo, hi)
        assert a < c < b

    def chimney(self, x0: float, x1: float, y0: float, y1: float, foot: float, top: float, pots: tuple[tuple[float, float, float], ...] = ()) -> None:  # noqa: E501  # fmt: skip
        """A brick stack with a stone cap, and its pots as (x, y, top)."""
        self.box("brick", x0, x1, y0, y1, foot, top - 0.3)
        self.box("cap", x0 - 0.07, x1 + 0.07, y0 - 0.07, y1 + 0.07, top - 0.3, top - 0.12)
        self.box("cap", x0 + 0.02, x1 - 0.02, y0 + 0.02, y1 - 0.02, top - 0.14, top)
        for x, y, z in pots:
            pot = Model("pot")
            pot.turned("pot", [(0.17, top - 0.05), (0.13, top + 0.15), (0.12, z - 0.16), (0.18, z - 0.1), (0.15, z)], 8)  # noqa: E501  # fmt: skip
            self.put_model(pot, 0.0, (x, y))


def build() -> Model:
    w = _House("highwic")
    _blocks(w)
    _entrance_front(w)
    _entrance(w)
    _east_side(w)
    _east_porch(w)
    _south_block(w)
    _yard(w)
    _brick_wing(w)
    _chimneys(w)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)


def _blocks(w: _House) -> None:
    """The walls and roofs of the gabled blocks. They run into one another."""
    w.block("wall", "y", EAST, (SIDE, -3.55), FRONT, BACK)
    w.block("wall", "y", WEST, (3.05, 8.92), FRONT, 12.1)
    w.block("wall", "x", MIDDLE, (3.25, 10.05), -6.6, 3.15)
    w.block("wall", "y", LINK, (-3.6, 0.62), 8.0, 20.0)
    w.block("wall", "x", SOUTH, (17.5, 23.4), GABLE, 7.75)
    w.block("wall", "x", PORCH, (4.82, 8.13), DOORWALL, -8.0)
    w.block("brick", "y", BRICK, (12.0, 17.25), 8.7, 23.25)
    w.block("brick", "y", ANNEXE, (12.35, 17.1), 23.0, 26.95)
    w.roof("slate", "y", EAST, -0.38, 13.6)
    w.roof("slate", "y", WEST, -0.38, 12.45)
    w.roof("slate", "x", MIDDLE, -6.6, 3.36)
    w.roof("slate", "x", PORCH, -12.12, -7.9)
    w.roof("old slate", "y", LINK, 6.8, 20.3)
    w.roof("old slate", "x", SOUTH, -5.2, 8.05)
    w.roof("slate", "y", BRICK, 8.33, 23.4)
    w.roof("slate", "y", ANNEXE, 23.2, 27.25)
    # The nearly flat roof behind the parapets of the entrance front.
    w.box("wall", -3.6, 3.1, RECESS, 3.4, FOOT, 78.1)
    w.m.prism("lead", [(RECESS + 0.05, 78.05), (3.2, 78.05), (3.2, 79.0), (RECESS + 0.05, 78.17)], "x", -3.6, 3.1)  # noqa: E501  # fmt: skip
    # A small gabled dormer on the east slope of the link.
    w.m.prism("wall", [(13.95, 79.0), (14.85, 79.0), (14.85, 80.05), (14.4, 80.6), (13.95, 80.05)], "x", -3.02, -2.1)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        w.m.prism("old slate", [(14.4, 80.72), (14.4 + s * 0.6, 79.98), (14.4 + s * 0.6, 79.9), (14.4, 80.62)], "x", -3.14, -2.1)  # noqa: E501  # fmt: skip


def _entrance_front(w: _House) -> None:
    f = _House("east gable")
    f.boards(SIDE + 0.05, -3.6, SKIRT[1], 0.0, EAST)
    f.skirting(SIDE - 0.03, -3.55)
    f.triple(-6.66, 78.8, 80.25, 80.7)
    f.verge(EAST, 0.38, 84.5, 9)
    w.put(f, 0.0, (0.0, FRONT))
    b = _House("east bay")
    b.bay(1.5, 0.92, 0.75, 75.5, 76.95, "lattice", True)
    w.put(b, 0.0, (-6.72, FRONT))
    f = _House("west gable")
    f.boards(3.1, 8.87, SKIRT[1], 0.0, WEST)
    f.skirting(2.98, 8.98, stone=False)
    f.strip("trim", 5.75, 6.21, 79.18, 80.15, 0.05)
    f.strip("trim", 5.7, 6.26, 79.12, 79.2, 0.1)
    f.strip("white", 5.84, 6.12, 79.25, 80.08, 0.07)
    for k in range(6):
        f.strip("shade", 5.86, 6.1, 79.3 + 0.13 * k, 79.35 + 0.13 * k, 0.08)
    f.label(5.98, 0.4, 80.32, 79.85)
    f.verge(WEST, 0.38, 83.37, 8)
    w.put(f, 0.0, (0.0, FRONT))
    b = _House("west bay")
    b.bay(1.5, 0.92, 0.75, 75.5, 76.95, "sash", True, "trim")
    w.put(b, 0.0, (6.0, FRONT))


def _entrance(w: _House) -> None:
    """The low middle of the front: two windows, a canted bay and the gabled porch before it."""
    c, half, front, out = -0.34, 1.58, 0.98, 0.72
    f = _House("middle")
    for x in (-2.75, 2.13):
        f.pointed(x, 0.35, 75.65, 77.2)
    for x0, x1 in ((-3.5, c - half), (c + half, 3.05)):
        f.boards(x0, x1, SKIRT[1], CORNICE)
        f.skirting(x0, x1, stone=False)
        f.parapet(x0, x1)
    w.put(f, 0.0, (0.0, RECESS))
    plan = [(-half, 0.3), (-half, 0.0), (-front, -out), (front, -out), (half, 0.0), (half, 0.3)]
    b = _House("middle bay")
    b.upright("wall", plan, FOOT, 78.1)
    b.upright("trim", [(x * 1.03, y * 1.05) for x, y in plan], FOOT, SKIRT[1])
    b.upright("lead", [(x * 0.96, y * 0.96) for x, y in plan], 78.05, 78.2)
    side = math.hypot(half - front, out)
    lean = math.degrees(math.atan2(out, half - front))
    for turn, at, length in ((-lean, (-half, 0.0), side), (0.0, (-front, -out), 2 * front), (lean, (front, -out), side)):  # noqa: E501  # fmt: skip
        g = _House("face")
        g.parapet(0.0, length, CORNICE, PARAPET + 0.04)
        if turn:
            g.pointed(length / 2, 0.24, 75.65, 77.2)
        else:
            g.boards(0.0, length, 77.0, CORNICE)
        b.put(g, turn, at)
    w.put(b, 0.0, (c, RECESS))
    # The porch.
    p, y0 = -0.285, -2.75
    roof: Roof = (p, 78.0, 0.89, 1.25)
    w.block("wall", "y", roof, (p - 0.965, p + 0.965), y0, -0.4)
    w.roof("slate", "y", roof, y0 - 0.2, -0.45)
    f = _House("porch")
    f.boards(p - 0.9, p + 0.9, 76.85, 0.0, roof)
    f.strip("trim", p - 0.97, p + 0.97, 76.74, 76.84, 0.05)
    f.strip("white", p - 0.54, p + 0.54, 74.4, 76.74, 0.02)
    f.flat("door", [(-0.46, 74.4), (0.46, 74.4), (0.46, 76.38), (0.3, 76.62), (0.0, 76.7), (-0.3, 76.62), (-0.46, 76.38)], p, 0.04)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        a, b_ = span(p + s * 0.62, p + s * 0.92)
        f.strip("white", a, b_, 75.6, 76.72, 0.03)
        for k in range(4):
            z = 75.63 + 0.27 * k
            f.bar("shade", (a + 0.03, z), (b_ - 0.03, z + 0.25), 0.02, 0.04)
            f.bar("shade", (a + 0.03, z + 0.25), (b_ - 0.03, z), 0.02, 0.04)
        f.strip("trim", a - 0.04, b_ + 0.04, 75.53, 75.6, 0.05)
        f.strip("trim", *span(p + s * 0.93, p + s * 1.0), 74.4, 76.8, 0.05)
    f.verge(roof, 0.2, 0.0, 6, 0.13, 0.17)
    w.put(f, 0.0, (0.0, y0))


def _east_side(w: _House) -> None:
    """The long side of the east block, whose x is minus y, and its back gable."""
    f = _House("east side")
    for x0, x1 in ((-BACK, -8.2), (-4.75, 0.0)):
        f.boards(x0 + 0.05, x1 - 0.05, SKIRT[1], 79.05)
        f.skirting(x0 - 0.03, x1 + 0.03)
    c = -10.27
    f.strip("trim", c - 0.84, c + 0.84, 75.27, 77.4, 0.05)
    for s in (-1, 1):
        f.lattice(c + s * 0.37, 0.33, 75.35, 77.3, 0.065)
    f.strip("trim", c - 0.92, c + 0.92, 75.18, 75.28, 0.12)
    hood: Roof = (c, 78.3, 0.96, 1.15)
    for s in (-1, 1):
        f.m.prism("awning", [(c, 78.3), (c + s * 1.15, 77.2), (c + s * 1.15, 77.12), (c, 78.18)], "y", -0.6, 0.1)  # noqa: E501  # fmt: skip
        f.m.prism("white", [(0.02, 76.75), (0.02, 77.35), (-0.5, 77.35)], "x", c + s * 0.95 - 0.04, c + s * 0.95 + 0.04)  # noqa: E501  # fmt: skip
    f.verge(hood, 0.6, 0.0, 6, 0.13, 0.16)
    ball = Model("ball")
    ball.turned(
        "white", [(0.05, 78.2), (0.05, 78.42), (0.11, 78.52), (0.03, 78.66), (0.0, 78.75)], 6
    )
    f.put_model(ball, 0.0, (c, -0.52))
    w.put(f, -90.0, (SIDE, 0.0))
    f = _House("back gable")
    back: Roof = (-EAST[0], *EAST[1:])
    f.boards(3.6, -SIDE - 0.05, SKIRT[1], 0.0, back)
    f.skirting(3.55, -SIDE + 0.03)
    f.triple(6.62, 78.7, 80.1, 80.65)
    f.verge(back, 0.75, 84.5, 9)
    b = _House("back bay")
    b.bay(1.5, 0.95, 0.95, 75.3, 77.2, "lattice", False)
    f.put(b, 0.0, (6.72, 0.0))
    w.put(f, 180.0, (0.0, BACK))


def _east_porch(w: _House) -> None:
    """The entrance block on the east side, its open porch and the balcony on top."""
    f = _House("entrance wall")
    f.verge((-PORCH[0], *PORCH[1:]), 0.54, 0.0, 6, 0.2)
    f.boards(-8.1, -4.85, 78.2, 0.0, (-PORCH[0], *PORCH[1:]))
    f.boards(-8.1, -4.85, SKIRT[1], 77.5)
    d = -6.31
    f.strip("trim", d - 0.98, d + 1.08, 74.75, 76.85, 0.045)
    f.strip("door", d - 0.47, d + 0.47, 74.75, 76.72, 0.06)
    f.flat(
        "trim", [(-0.55, 76.72), (0.55, 76.72), (0.5, 77.05), (0.0, 77.24), (-0.5, 77.05)], d, 0.05
    )
    f.flat(
        "glass", [(-0.42, 76.82), (0.42, 76.82), (0.4, 77.0), (0.0, 77.14), (-0.4, 77.0)], d, 0.07
    )
    for x in (d - 0.74, d + 0.82):
        f.lattice(x, 0.17, 75.45, 76.7, 0.06)
    w.put(f, -90.0, (DOORWALL, 0.0))
    # Its two narrow windows, in the north and south walls.
    f = _House("north window")
    f.boards(DOORWALL, SIDE, SKIRT[1], 79.0)
    f.skirting(DOORWALL, SIDE)
    f.framed(-10.7, 0.24, 75.35, 77.3, label=False)
    w.put(f, 0.0, (0.0, 4.82))
    f = _House("south window")
    f.boards(-SIDE, -DOORWALL, SKIRT[1], 79.0)
    f.skirting(-SIDE, -DOORWALL)
    f.strip("trim", 10.91 - 0.42, 10.91 + 0.42, 75.3, 77.22, 0.05)
    f.lattice(10.91, 0.26, 75.4, 77.05, 0.065)
    f.strip("trim", 10.91 - 0.46, 10.91 + 0.46, 75.22, 75.32, 0.1)
    w.put(f, 180.0, (0.0, 8.13))
    # The porch: a stone floor with a step round it, posts, arched boards and a flat roof.
    x0, y0, y1 = -13.95, 4.95, 8.02
    w.box("stone", x0 - 0.65, DOORWALL, y0 - 0.6, y1 + 0.6, FOOT, 74.52)
    w.box("stone", x0 - 0.3, DOORWALL, y0 - 0.25, y1 + 0.25, FOOT, 74.72)
    w.box("trim", x0 - 0.1, DOORWALL, y0 - 0.1, y1 + 0.1, 77.6, 77.8)
    w.box("trim", x0 - 0.22, DOORWALL, y0 - 0.22, y1 + 0.22, 77.76, 77.95)
    w.box("lead", x0, DOORWALL, y0, y1, 77.9, 78.1)
    for x in (x0, DOORWALL - 0.09):
        for y in (y0, y1):
            w.box("trim", x - 0.085, x + 0.085, y - 0.085, y + 0.085, 74.7, 77.62)
            w.box("trim", x - 0.1, x + 0.1, y - 0.1, y + 0.1, 77.9, 78.95)
            w.pyramid("trim", [(x - 0.13, y - 0.13), (x + 0.13, y - 0.13), (x + 0.13, y + 0.13), (x - 0.13, y + 0.13)], 78.95, (x, y, 79.1))  # noqa: E501  # fmt: skip
    # In each part of the porch, x runs along the side and y = 0 is the line of its posts.
    for turn, at, length in ((0.0, (x0, y0), -x0 + DOORWALL), (-90.0, (x0, y1), y1 - y0), (180.0, (DOORWALL, y1), -x0 + DOORWALL)):  # noqa: E501  # fmt: skip
        s = _House("side")
        s.parapet(0.1, length - 0.1, 77.95, 78.78, 0.5)
        n = 6
        arch = [(length * k / n, 77.42 - 0.42 * (2 * k / n - 1) ** 2) for k in range(n + 1)]
        for (a, p), (b, q) in pairwise(arch):
            s.m.prism("white", [(a, 77.62), (b, 77.62), (b, q), (a, p)], "y", -0.025, 0.025)
        w.put(s, turn, at)


def _south_block(w: _House) -> None:
    """The east end of the south block with its square bay, the entry beside it, the south bay."""
    f = _House("south block, east end")
    gable: Roof = (-SOUTH[0], *SOUTH[1:])
    f.boards(-23.35, -17.55, SKIRT[1], 0.0, gable)
    f.skirting(-23.43, -17.47)
    f.triple(-20.42, 79.42, 80.6, 81.0, plain=True)
    f.verge(gable, 0.3, 84.35, 6)
    w.put(f, -90.0, (GABLE, 0.0))
    x0, y0, y1 = -7.5, 18.4, 22.4
    w.box("wall", x0, GABLE, y0, y1, FOOT, 78.05)
    w.box("stone", x0 - 0.08, GABLE, y0 - 0.08, y1 + 0.08, FOOT, 74.5)
    w.box("lead", x0, GABLE, y0, y1, 78.0, 78.25)
    for turn, at, length, windows, posts in ((0.0, (x0, y0), GABLE - x0, ((1.2, 0.39),), 1), (-90.0, (x0, y1), y1 - y0, ((1.18, 0.38), (2.82, 0.38)), 2), (180.0, (GABLE, y1), GABLE - x0, ((1.4, 0.42),), 1)):  # noqa: E501  # fmt: skip
        s = _House("side")
        s.boards(0.03, length - 0.03, SKIRT[1], 77.95)
        s.skirting(-0.03, length)
        s.strip("trim", -0.03, length, 75.2, 75.32, 0.08)
        for x, half in windows:
            s.framed(x, half, 75.43, 77.42)
        s.parapet(0.0, length, 77.95, 78.82, 0.42, posts)
        w.put(s, turn, at)
    # The low entry between the south block and the east block.
    w.box("wall", -4.6, -3.4, BACK - 0.3, 17.6, FOOT, 77.75)
    w.box("lead", -4.6, -3.4, BACK, 17.5, 77.7, 77.85)
    f = _House("south block, north side")
    f.skirting(GABLE - 0.06, -4.6)
    w.put(f, 0.0, (0.0, 17.5))
    f = _House("entry")
    f.boards(-17.45, -BACK, SKIRT[1], 77.5)
    f.skirting(-17.45, -BACK)
    f.parapet(-17.45, -BACK, 77.5, 78.25)
    f.strip("trim", -16.7, -15.2, 74.75, 77.08, 0.06)
    f.strip("door", -16.5, -15.4, 74.75, 76.92, 0.08)
    for x in (-16.22, -15.68):
        f.strip("glass", x - 0.19, x + 0.19, 75.5, 76.85, 0.09)
    f.label(-15.95, 0.95, 77.25, 76.95)
    f.box("stone", -16.75, -15.15, -0.75, 0.1, FOOT, 74.52)
    f.box("stone", -16.75, -15.15, -0.4, 0.1, FOOT, 74.7)
    w.put(f, -90.0, (-4.6, 0.0))
    # The canted bay on the south side. Its windows aren't in any open photograph.
    b = _House("south bay")
    half, front, out = 1.75, 0.95, 2.35
    plan = [(-half, 0.3), (-half, -out + 0.8), (-front, -out), (front, -out), (half, -out + 0.8), (half, 0.3)]  # noqa: E501  # fmt: skip
    b.upright("wall", plan, FOOT, 78.0)
    b.upright("stone", [(x * 1.03, y * 1.02) for x, y in plan], FOOT, SKIRT[0])
    b.upright("trim", [(x * 1.04, y * 1.03) for x, y in plan], *SKIRT)
    b.upright("lead", [(x * 0.97, y * 0.98) for x, y in plan], 77.95, 78.12)
    side = math.hypot(half - front, 0.8)
    for turn, at, length in ((-90.0, (-half, 0.0), out - 0.8), (-45.0, (-half, -out + 0.8), side), (0.0, (-front, -out), 2 * front), (45.0, (front, -out), side), (90.0, (half, -out + 0.8), out - 0.8)):  # noqa: E501  # fmt: skip
        s = _House("face")
        s.parapet(0.0, length, 77.95, 78.7, 0.42)
        s.boards(0.0, length, SKIRT[1], 77.95)
        b.put(s, turn, at)
    w.put(b, 180.0, (0.13, 23.4))
    f = _House("south wall")
    f.boards(-7.7, 4.85, SKIRT[1], 78.8)
    f.skirting(-7.75, 4.9)
    w.put(f, 180.0, (0.0, 23.4))


def _yard(w: _House) -> None:
    """The corridor along the north of the yard, the yard's walls, and the parts on its west."""
    # The corridor, with a row of windows onto the yard. Its roof falls to the south.
    w.m.prism("wall", [(10.0, FOOT), (13.7, FOOT), (13.7, 76.72), (12.2, 77.05), (12.2, 77.35), (10.0, 78.0)], "x", 0.6, 3.1)  # noqa: E501  # fmt: skip
    w.m.prism("lead", [(10.3, 78.12), (12.25, 77.48), (12.25, 77.36), (10.3, 78.0)], "x", 0.8, 3.2)
    w.m.prism("wall", [(12.05, FOOT), (13.7, FOOT), (13.7, 76.72), (12.05, 77.05)], "x", 3.0, 12.0)
    w.m.prism("lead", [(12.05, 77.18), (13.92, 76.8), (13.92, 76.7), (12.05, 77.08)], "x", 0.85, 12.0)  # noqa: E501  # fmt: skip
    f = _House("corridor")
    for k in range(8):
        x = -10.9 + 1.2 * k
        f.strip("trim", x - 0.56, x + 0.56, 75.5, 76.62, 0.04)
        for s in (-1, 1):
            f.sash(x + s * 0.27, 0.24, 75.58, 76.56, 0.055)
    w.put(f, 180.0, (0.0, 13.7))
    f = _House("yard, east wall")
    f.boards(13.75, 17.45, 74.6, 78.75)
    for y, z0, z1 in ((14.65, 75.6, 76.95), (16.3, 75.6, 76.95), (14.75, 77.5, 78.42)):
        f.framed(y, 0.25, z0, z1, label=False)
    w.put(f, 90.0, (0.62, 0.0))
    f = _House("yard, south wall")
    f.boards(0.65, 4.1, 74.6, 78.75)
    f.boards(4.1, 7.75, 76.6, 78.75)
    f.framed(2.3, 0.22, 75.76, 77.6, label=False)
    f.strip("brick", 4.12, 7.75, 74.0, 76.6, 0.05)
    f.strip("door", 5.1, 5.85, 74.75, 76.6, 0.07)
    f.strip("trim", 5.0, 5.55, 77.85, 78.68, 0.05)
    f.strip("white", 5.08, 5.47, 77.92, 78.62, 0.07)
    for k in range(5):
        f.strip("shade", 5.1, 5.45, 77.97 + 0.13 * k, 78.02 + 0.13 * k, 0.08)
    w.put(f, 180.0 - 180.0, (0.0, 17.5))
    # Two low roofs between the south block and the brick wing.
    w.m.prism("wall", [(17.4, FOOT), (19.2, FOOT), (19.2, 77.2), (17.4, 76.7)], "x", 7.7, 12.05)
    w.m.prism("lead", [(17.25, 76.8), (19.2, 77.38), (19.2, 77.26), (17.25, 76.68)], "x", 8.0, 12.0)
    w.m.prism("wall", [(19.2, FOOT), (23.4, FOOT), (23.4, 78.25), (19.2, 79.5)], "x", 7.7, 12.4)
    w.m.prism("old slate", [(19.05, 79.68), (23.75, 78.28), (23.75, 78.16), (19.05, 79.56)], "x", 7.9, 12.4)  # noqa: E501  # fmt: skip


def _brick_wing(w: _House) -> None:
    f = _House("brick gable")
    for x in (13.63, 15.63):
        f.strip("cap", x - 0.42, x + 0.42, 77.22, 77.5, 0.02)
        f.sash(x, 0.33, 75.5, 77.22, 0.03)
        f.strip("white", x - 0.015, x + 0.015, 75.55, 77.2, 0.06)
    f.strip("white", 14.52, 14.72, 79.6, 80.2, 0.03)
    for k in range(4):
        f.strip("shade", 14.53, 14.71, 79.65 + 0.14 * k, 79.7 + 0.14 * k, 0.04)
    f.verge(BRICK, 0.35)
    c, ridge, rise, half = BRICK
    for s in (-1, 1):
        low = ridge - rise * half
        f.m.prism("white", [(c + s * (half - 0.08), low - 0.24), (c, ridge - 0.33), (c, ridge - 0.52), (c + s * (half - 0.2), low - 0.24)], "y", -0.33, -0.25)  # noqa: E501  # fmt: skip
    w.put(f, 0.0, (0.0, 8.7))
    # The plain boards on the gables that no photograph shows.
    for roof, over, at in ((WEST, 0.35, 12.1), (BRICK, 0.1, 23.25), (ANNEXE, 0.3, 26.95)):
        g = _House("back boards")
        g.verge((-roof[0], *roof[1:]), over)
        w.put(g, 180.0, (0.0, at))
    g = _House("west boards")
    g.verge(SOUTH, 0.3)
    w.put(g, 90.0, (7.75, 0.0))


def _chimneys(w: _House) -> None:
    w.chimney(-4.36, -3.86, 2.45, 3.10, 79.0, 83.70, ((-4.08, 2.78, 84.63),))
    w.chimney(2.98, 3.64, 5.85, 7.40, FOOT, 84.15, ((3.42, 6.62, 85.08),))
    w.chimney(
        -4.50, -3.72, 10.10, 11.02, 79.0, 83.95, ((-4.05, 10.32, 84.62), (-4.12, 10.76, 84.62))
    )
    w.chimney(4.25, 5.05, 19.80, 21.10, 81.0, 84.38)
    w.chimney(13.95, 15.10, 17.10, 17.80, 80.0, 82.55)
    w.chimney(17.08, 17.66, 13.90, 14.55, 77.5, 82.25)
    cowl = Model("cowl")
    cowl.turned("stone", [(0.24, 82.2), (0.17, 82.85)], 8)
    w.put_model(cowl, 0.0, (17.36, 14.22))
