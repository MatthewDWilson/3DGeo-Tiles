# SPDX-License-Identifier: AGPL-3.0-or-later
"""Old Government House, Auckland (William Mason, 1856), now part of the University of Auckland.
The record beside this file (``old_government_house_auckland.json``) gives the sources, the rights
and the position.

Built in the house's own axes: x runs along the front, to the right (north-west) as seen from the
lawn, from the middle of the bay. y runs back (south-west) from the front wall. Heights are those
of the LiDAR until the last step.

**Measured** in open LiDAR (2024): every roof, the chimneys, the parapets and the porch.

**Measured in photographs** (the 1860s, 1913, 2005 and 2008), with their cameras worked out from
LiDAR: the front, the terraces at its two ends, the front of the left wing and the side of the
right wing.

**As they were in 1913 or before:** the openings in the side of the right wing and the door of its
porch. Trees hide that side in the newer photographs.

**Not seen in any open photograph:** the side of the left wing, the courtyard and the whole back,
which are plain walls here.

**Simplified or left out:** the weatherboards and the joints cut in the timber front, the turned
shape of the balusters, the joints of the fan-shaped window heads, the fire escape, the flagpole,
lamps, gutters, vents and garden walls.
"""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, bow, rect, span

#: The drive in front of the house, which is height 0 in the finished model. The ground at the
#: back of the left end is 1 m lower.
DATUM = 38.1
FOOT = 36.6
#: The way the front runs (degrees from east, anticlockwise).
TURN = 125.95

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e6e8de", 0.75),
    "trim": ("#cdb98f", 0.7),
    "shade": ("#8a7a5a", 0.85),
    "sash": ("#f3f3ee", 0.6),
    "glass": ("#2f3940", 0.2),
    "roof": ("#dde1e1", 0.55),
    "low": ("#b9bcbb", 0.7),
}

#: The main block: half its length, its front wall, the bay's half width and front.
MAIN, FACE, BAY, BAY_FACE = 15.77, -0.1, 3.15, -0.72
#: The top of the main cornice, and how far it stands out from the walls.
CORNICE, OUT = 48.25, 0.64
#: The top and bottom of the sill band between the floors, and the cornice below it.
SILL, SILL_FOOT, BELT = 43.78, 43.56, 42.88
#: The two wings: outer wall and front wall. Their eaves stand about 1 m out.
WING, WING_FACE, EAVE = 22.62, 2.65, 47.32
#: The terraces: outer wall, front wall, floor.
TERRACE, TERRACE_FACE, FLOOR = 22.4, 0.5, 41.88
#: The windows of the front: distance from the middle.
BAYS = (5.82, 9.4, 12.97)


class _House(Front):
    """Adds the parts of this house. Every piece of a wall stands on its line y = 0."""

    def flat(self, material: str, section: Section, at: float, out: float) -> None:
        """A thin board or pane on a wall, ``out`` in front of it. Only its face is seen, so its
        edges run back to one point inside the wall. ``section`` is convex and anticlockwise."""
        n = len(section)
        u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
        v: list[Point] = [(at + a, -out, b) for a, b in section] + [(at + u, 0.35, z)]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        self.m.add(material, v, [*tris, *(((k + 1) % n, k, n) for k in range(n))])

    def strip(self, x0: float, x1: float, z0: float, z1: float, out: float = 0.05) -> None:
        """A pale brown board on a wall."""
        self.flat("trim", rect((x1 - x0) / 2, z0, z1), (x0 + x1) / 2, out)

    def sashes(self, x: float, half: float, z0: float, z1: float, out: float, split: float = 0.5, wide: int = 2) -> None:  # noqa: E501  # fmt: skip
        """A sash window: a white frame and ``wide`` panes in each of its two halves."""
        self.flat("sash", rect(half, z0, z1), x, out)
        mid, pane = z0 + (z1 - z0) * split, (2 * half - 0.1) / wide
        for a, b in ((z0 + 0.08, mid - 0.03), (mid + 0.03, z1 - 0.05)):
            for k in range(wide):
                self.flat("glass", rect(pane / 2 - 0.02, a, b), x + pane * (k + 0.5 - wide / 2), out + 0.02)  # noqa: E501  # fmt: skip

    def framed(self, x: float, half: float, z0: float, z1: float, edge: float = 0.15, wide: int = 2) -> None:  # noqa: E501  # fmt: skip
        """A plain window of the wings, in a board frame."""
        self.strip(x - half - edge, x + half + edge, z0 - edge, z1 + edge)
        self.sashes(x, half, z0, z1, 0.07, 0.5, wide)

    def quoins(self, x: float, side: int, z0: float, z1: float, wide: float = 0.44) -> None:
        """The corner boards at ``x``, with long and short blocks. ``side`` points inwards."""
        self.strip(*span(x, x + side * wide / 2), z0, z1, 0.03)
        n = round((z1 - z0) / 0.755)
        step = (z1 - z0) / n
        for k in range(n):
            self.strip(*span(x, x + side * wide), z0 + step * k, z0 + step * (k + 0.5), 0.045)

    def modillions(self, x0: float, x1: float, step: float = 0.735) -> None:
        """The blocks under the main cornice."""
        n = max(1, round((x1 - x0) / step))
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.m.prism("trim", [(0.0, 47.8), (0.0, 48.05), (-0.5, 48.05), (-0.5, 47.95)], "x", x - 0.09, x + 0.09)  # noqa: E501  # fmt: skip

    def bracket(self, x: float) -> None:
        """A curved bracket under the wide eaves of the wings."""
        self.m.prism("trim", [(0.0, 47.1), (-0.88, 47.1), (-0.88, 46.98), (-0.3, 46.8), (-0.1, 46.55), (0.0, 46.2)], "x", x - 0.055, x + 0.055)  # noqa: E501  # fmt: skip

    def balusters(self, x0: float, x1: float, z0: float, z1: float, y: float = 0.0) -> None:
        """A row of white balusters, wider near the foot."""
        n = max(1, round((x1 - x0) / 0.175))
        for k in range(n):
            one = Model("baluster")
            one.turned("sash", [(0.05, z0 - 0.02), (0.075, z0 + (z1 - z0) * 0.32), (0.035, z1 + 0.02)], 3)  # noqa: E501  # fmt: skip
            self.put_model(one, 0.0, (x0 + (x1 - x0) * (k + 0.5) / n, y))

    def hip(self, material: str, x0: float, x1: float, y0: float, y1: float, eave: float, ridge: tuple[Point, Point], thick: float = 0.12) -> None:  # noqa: E501  # fmt: skip
        """A roof over a rectangle, up to a ridge between two points. The ridge runs along the
        longer way and its first point is the one with the lower x or y."""
        (ax, ay, _), (bx, by, _) = ridge
        base = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        v: list[Point] = [(x, y, z) for z in (eave - thick, eave) for x, y in base]
        v += list(ridge)
        tris = [(0, 2, 1), (0, 3, 2)]
        for k in range(4):
            j = (k + 1) % 4
            tris += [(k, j, 4 + j), (k, 4 + j, 4 + k)]
        if by - ay > bx - ax:
            tris += [(4, 5, 8), (5, 6, 9), (5, 9, 8), (6, 7, 9), (7, 4, 8), (7, 8, 9)]
        else:
            tris += [(7, 4, 8), (4, 5, 9), (4, 9, 8), (5, 6, 9), (6, 7, 8), (6, 8, 9)]
        self.m.add(material, v, tris)

    def vault(self, material: str, r0: float, r1: float, zc: float, half: float, y0: float, y1: float, steps: int = 12) -> None:  # noqa: E501  # fmt: skip
        """A curved band over the bay, between two radii about the height ``zc``."""
        ang = [math.radians(half) * (2 * k / steps - 1) for k in range(steps + 1)]
        v: list[Point] = [(r * math.sin(a), y, zc + r * math.cos(a)) for a in ang for r, y in ((r0, y0), (r1, y0), (r1, y1), (r0, y1))]  # noqa: E501  # fmt: skip
        tris = [(0, 1, 2), (0, 2, 3)]
        for k in range(steps):
            p, q = 4 * k, 4 * k + 4
            for i in range(4):
                j = (i + 1) % 4
                tris += [(p + i, q + i, q + j), (p + i, q + j, p + j)]
        e = 4 * steps
        self.m.add(material, v, [*tris, (e, e + 2, e + 1), (e, e + 3, e + 2)])

    def room(self, x0: float, x1: float, y0: float, y1: float, top: list[tuple[float, float]], axis: str = "x", inset: float = 0.15) -> None:  # noqa: E501  # fmt: skip
        """A low building at the back. ``top`` is the line of its roof across the given axis."""
        lo, hi = (x0, x1) if axis == "x" else (y0, y1)
        last = len(top) - 2
        for k, ((p, a), (q, b)) in enumerate(pairwise(top)):
            self.m.prism("low", [(p, a), (q, b), (q, b - 0.12), (p, a - 0.12)], axis, lo, hi)
            u, v = p + inset * (k == 0), q - inset * (k == last)
            self.m.prism("wall", [(u, FOOT), (v, FOOT), (v, b - 0.06), (u, a - 0.06)], axis, lo + inset, hi - inset)  # noqa: E501  # fmt: skip


def build() -> Model:
    w = _House("old_government_house_auckland")
    _main(w)
    _front(w)
    _bay(w)
    _porch(w)
    _parapet(w)
    for s in (-1, 1):
        _terrace(w, s)
    _wings(w)
    _side_porch(w)
    _chimneys(w)
    _back(w)
    return w.m.placed(TURN, (0.0, 0.0), DATUM)


def _main(w: _House) -> None:
    """The main block, its roof and its cornice."""
    w.box("wall", -MAIN, MAIN, FACE, 8.4, FOOT, 48.1)
    w.hip("roof", -15.5, 15.5, 0.3, 8.75, 48.3, ((-11.1, 4.23, 50.21), (11.1, 4.23, 50.21)))
    w.box("trim", -MAIN - OUT, MAIN + OUT, FACE - OUT, 0.35, 48.05, CORNICE)
    w.box("wall", -3.15, 3.15, BAY_FACE, 0.2, FOOT, 48.1)
    w.box("trim", -3.8, 3.8, BAY_FACE - OUT, 0.0, 48.04, CORNICE + 0.01)
    for s in (-1, 1):
        x0, x1 = span(s * (MAIN - 0.4), s * (MAIN + OUT))
        w.box("trim", x0, x1, 0.3, 4.4, 48.05, CORNICE)
        # In the side's own axis, ``s`` times the distance from the front.
        side = _House("side")
        side.modillions(*span(s * 0.15, s * 4.3))
        side.strip(*span(s * FACE, s * 4.4), 47.72, 48.05)
        side.quoins(s * FACE, s, SILL, 47.7)
        side.quoins(s * FACE, s, 38.6, 42.5)
        y0, y1 = span(s * FACE, s * (TERRACE_FACE + 0.1))
        side.band("trim", y0, y1, SILL_FOOT, SILL, 0.08, 0.1)
        side.band("wall", y0, y1, 42.6, BELT, 0.22, 0.1)
        w.put(side, 90.0 * s, (s * MAIN, 0.0))


def _front(w: _House) -> None:
    """The two halves of the front, beside the bay."""
    f = _House("front")
    for s in (-1, 1):
        a, b = span(s * BAY, s * MAIN)
        f.modillions(a + 0.05, b - 0.05)
        f.strip(a, b, 47.72, 48.05)
        f.band("trim", a - 0.08 * (s < 0), b + 0.08 * (s > 0), SILL_FOOT, SILL, 0.08, 0.1)
        f.strip(a, b, 42.86, 43.0)
        f.band("wall", a - 0.22 * (s < 0), b + 0.22 * (s > 0), 42.6, BELT, 0.22, 0.1)
        for z0, z1 in ((SILL, 47.7), (38.6, 42.5)):
            f.quoins(s * MAIN, -s, z0, z1)
            f.quoins(s * BAY, s, z0, z1, 0.3)
        for k, x in enumerate(BAYS):
            _upper_window(f, s * x, bowed=k == 1)
            _lower_window(f, s * x)
    w.put(f, 0.0, (0.0, FACE))


def _upper_window(f: _House, x: float, bowed: bool) -> None:
    """A tall window under a small pediment, pointed or round, on two consoles."""
    f.strip(x - 0.87, x + 0.87, SILL, 46.42, 0.06)
    f.sashes(x, 0.64, 43.82, 46.1, 0.08)
    f.band("trim", x - 1.05, x + 1.05, 46.42, 46.58, 0.34, 0.05)
    top: Section = bow(1.05, 0.45, 46.58, 6) if bowed else [(1.05, 46.58), (0.0, 47.04), (-1.05, 46.58)]  # noqa: E501  # fmt: skip
    f.on("trim", top, x, 0.33, 0.4)
    inner: Section = bow(0.68, 0.24, 46.63, 6) if bowed else [(0.62, 46.63), (0.0, 46.9), (-0.62, 46.63)]  # noqa: E501  # fmt: skip
    f.flat("shade", inner, x, 0.345)
    for s in (-1, 1):
        c = x + s * 0.79
        f.m.prism("trim", [(0.0, 46.42), (-0.3, 46.42), (-0.27, 46.2), (-0.1, 45.5), (0.0, 45.5)], "x", c - 0.08, c + 0.08)  # noqa: E501  # fmt: skip


def _lower_window(f: _House, x: float) -> None:
    """A window with blocks at its sides and a stepped, fan-shaped head."""
    f.strip(x - 0.96, x + 0.96, 38.65, 41.5, 0.03)
    for k in range(4):
        f.strip(x - 1.17, x + 1.17, 38.65 + 0.755 * k, 39.03 + 0.755 * k, 0.045)
    for half, z0, z1 in ((1.17, 41.45, 41.9), (0.96, 41.9, 42.28), (0.57, 42.28, 42.5)):
        f.strip(x - half, x + half, z0, z1, 0.05)
    f.sashes(x, 0.64, 38.85, 41.4, 0.07)
    f.band("trim", x - 0.8, x + 0.8, 38.7, 38.84, 0.14, 0.1)


def _bay(w: _House) -> None:
    """The bay in the middle, with its round-headed windows and the arched gable."""
    f = _House("bay")
    f.modillions(-BAY - 0.3, BAY + 0.3)
    f.strip(-BAY, BAY, 47.72, 48.05)
    for s in (-1, 1):
        for z0, z1 in ((SILL, 47.7), (38.6, 42.5)):
            f.quoins(s * BAY, -s, z0, z1)
    f.band("trim", -BAY - 0.08, BAY + 0.08, SILL_FOOT, SILL, 0.08, 0.1)
    f.band("wall", -BAY - 0.22, BAY + 0.22, 42.6, BELT, 0.22, 0.1)
    # The three lights.
    for x, half, spring, edge in ((0.0, 0.62, 46.6, 0.2), (-1.38, 0.29, 46.38, 0.19), (1.38, 0.29, 46.38, 0.19)):  # noqa: E501  # fmt: skip
        f.flat("trim", arched(half + edge, SILL, spring, 8), x, 0.06)
        f.flat("sash", arched(half, 43.86, spring, 8), x, 0.08)
        n = 2 if x == 0.0 else 1
        pane = (2 * half - 0.08) / n
        for k in range(n):
            c = x + pane * (k + 0.5 - n / 2)
            for a, b in ((43.95, 44.55), (44.6, 45.2), (45.28, 45.9), (45.95, spring)):
                f.flat("glass", rect(pane / 2 - 0.025, a, b), c, 0.1)
        f.flat("glass", [(half * 0.88 * math.cos(math.pi * k / 6), spring + 0.03 + half * 0.88 * math.sin(math.pi * k / 6)) for k in range(7)], x, 0.1)  # noqa: E501  # fmt: skip
    # The small balustrade under them.
    f.band("trim", -2.1, 2.1, BELT, SILL_FOOT + 0.02, 0.18, 0.1)
    for a, b in ((-1.78, -0.92), (-0.62, 0.62), (0.92, 1.78)):
        f.flat("shade", rect((b - a) / 2, 43.05, 43.5), (a + b) / 2, 0.19)
        f.balusters(a, b, 43.05, 43.5, -0.2)
    # The front door between two side lights.
    for x in (-2.0, -0.83, 0.83, 2.0):
        f.band("trim", x - 0.17, x + 0.17, 38.2, 41.68, 0.14, 0.1)
    f.band("trim", -2.3, 2.3, 41.66, 41.95, 0.2, 0.1)
    for x in (-1.41, 1.41):
        f.strip(x - 0.4, x + 0.4, 38.7, 41.66, 0.03)
        f.sashes(x, 0.29, 38.85, 41.3, 0.06, 0.72, 1)
    f.flat("sash", rect(0.66, 38.2, 41.3), 0.0, 0.05)
    f.flat("glass", rect(0.55, 40.72, 41.22), 0.0, 0.07)
    for x in (-0.3, 0.3):
        f.flat("glass", rect(0.21, 38.75, 40.55), x, 0.07)
    w.put(f, 0.0, (0.0, BAY_FACE))
    for s in (-1, 1):
        cheek = _House("cheek")
        for z0, z1 in ((SILL, 47.7), (38.6, 42.5)):
            cheek.quoins(s * BAY_FACE, s, z0, z1, 0.4)
        w.put(cheek, 90.0 * s, (s * BAY, 0.0))
    # The arched gable: a barrel roof with a deep rim, the wall set back under it.
    centre, r = 45.77, 4.58
    front = BAY_FACE - OUT
    w.vault("wall", r - 0.3, r - 0.02, centre, 57.3, front, front + 0.16)
    w.vault("roof", r - 0.12, r, centre, 57.3, front + 0.03, 0.35)
    seg = [math.radians(56.0) * (1 - 2 * k / 12) for k in range(13)]
    w.m.prism("wall", [((r - 0.1) * math.sin(a), centre + (r - 0.1) * math.cos(a)) for a in seg], "y", BAY_FACE, 0.3)  # noqa: E501  # fmt: skip
    for k in range(11):
        a = math.radians(9.6 * (k - 5))
        d = 0.02
        w.m.prism("trim", [(q * math.sin(a + e), centre + q * math.cos(a + e)) for q, e in ((r - 0.3, -d), (r - 0.3, d), (r - 0.1, d), (r - 0.1, -d))], "y", front + 0.14, BAY_FACE)  # noqa: E501  # fmt: skip
    w.m.prism("roof", [(-3.3, 48.12), (3.3, 48.12), (0.0, 49.57)], "y", 0.3, 4.3)


def _porch(w: _House) -> None:
    """The open porch in front of the door."""
    at, half, top, eave, y0 = 0.1, 2.6, 42.5, 42.02, -5.98
    w.box("low", at - 2.3, at + 2.3, y0 + 0.2, BAY_FACE, FOOT, 38.2)
    w.m.prism("low", [(at - half, eave - 0.08), (at - half, eave), (at, top), (at + half, eave), (at + half, eave - 0.08), (at, top - 0.1)], "y", y0, BAY_FACE)  # noqa: E501  # fmt: skip
    w.m.prism("wall", [(at - half + 0.2, 41.9), (at + half - 0.2, 41.9), (at, top - 0.09)], "y", y0 + 0.12, y0 + 0.3)  # noqa: E501  # fmt: skip
    w.box("wall", at - half + 0.15, at + half - 0.15, y0 + 0.12, BAY_FACE, 41.86, 41.95)
    w.box("trim", at - half + 0.1, at + half - 0.1, y0 + 0.14, y0 + 0.34, 41.5, 41.87)
    for s in (-1, 1):
        x = at + s * (half - 0.25)
        w.box("trim", x - 0.1, x + 0.1, y0 + 0.3, BAY_FACE, 41.45, 41.87)
        w.box("sash", x - 0.06, x + 0.06, y0 + 0.18, y0 + 0.3, 38.15, 41.55)
        c = x - 0.1 * s
        w.m.prism("trim", [(c, 41.52), (c - 1.1 * s, 41.52), (c - 0.35 * s, 41.3), (c, 40.75)], "y", y0 + 0.2, y0 + 0.28)  # noqa: E501  # fmt: skip


def _parapet(w: _House) -> None:
    """The balustrade over the cornice, with its piers and four urns."""
    y0, y1 = -0.1, 0.3
    for s in (-1, 1):
        for a, b in ((3.8, 4.5), (7.32, 7.88), (10.84, 11.4), (14.43, 15.88)):
            x0, x1 = span(s * a, s * b)
            w.box("trim", x0, x1, y0 - 0.03, y1 + 0.05, 48.2, 49.38)
        x0, x1 = span(s * 4.4, s * 14.5)
        w.box("trim", x0, x1, y0, y1, 48.2, 48.52)
        w.box("trim", x0, x1, y0, y1, 49.16, 49.33)
        for a, b in ((4.5, 7.32), (7.88, 10.84), (11.4, 14.43)):
            q0, q1 = span(s * a, s * b)
            w.balusters(q0, q1, 48.52, 49.16, 0.1)
        # The short return along the side, to the pier in front of the chimney.
        x0, x1 = span(s * 15.45, s * 15.86)
        w.box("trim", x0, x1, 2.68, 3.35, 48.2, 49.36)
        w.box("trim", x0, x1, 0.3, 2.7, 48.2, 48.52)
        w.box("trim", x0, x1, 0.3, 2.7, 49.16, 49.33)
        r = _House("return")
        r.balusters(0.4, 2.68, 48.52, 49.16)
        w.put(r, 90.0, (s * 15.65, 0.0))
        for x in (7.6, 11.12):
            u = Model("urn")
            u.turned("sash", [(0.16, 49.36), (0.16, 49.46), (0.07, 49.58), (0.17, 49.7), (0.17, 50.0), (0.24, 50.12), (0.2, 50.18)], 8)  # noqa: E501  # fmt: skip
            w.put_model(u, 0.0, (s * x, 0.1))


def _terrace(w: _House, s: int) -> None:
    """The low part at one end of the front: a wall with arches under an open terrace."""
    x0, x1 = span(s * (MAIN - 0.1), s * TERRACE)
    w.box("wall", x0, x1, TERRACE_FACE, WING_FACE + 0.1, FOOT, FLOOR)
    f = _House("terrace")
    f.band("wall", x0, x1, 41.7, BELT, 0.0, 0.3)
    a, b = span(s * MAIN, s * (TERRACE + 0.24))
    f.band("wall", a, b, 42.6, 42.95, 0.23, 0.3)
    f.strip(x0, x1, 41.58, 41.68, 0.04)
    f.band("trim", x0, x1, 42.95, 43.2, 0.0, 0.3)
    f.band("trim", x0, x1, 43.68, 43.84, 0.03, 0.3)
    for p, q in ((15.8, 16.38), (17.5, 18.28), (19.92, 20.64), (21.9, TERRACE)):
        c, d = span(s * p, s * q)
        f.band("trim", c, d, 43.0, 43.87, 0.03, 0.3)
    for p, q in ((16.38, 17.5), (18.28, 19.92), (20.64, 21.9)):
        c, d = span(s * p, s * q)
        f.balusters(c, d, 43.2, 43.68, 0.14)
    for p in (16.0, 17.95, 20.25, 22.13):
        f.strip(s * p - 0.27, s * p + 0.27, 38.3, 41.35, 0.1)
        f.band("trim", s * p - 0.38, s * p + 0.38, 41.32, 41.55, 0.17, 0.1)
    for p, half, spring in ((17.1, 0.5, 39.95), (19.12, 0.66, 40.45), (21.4, 0.45, 39.95)):
        _arch(f, s * p, half, spring)
    w.put(f, 0.0, (0.0, TERRACE_FACE))
    # The end of the terrace. In the part's own axis, ``t`` is the distance from the front wall.
    g = _House("end")
    t0, t1 = span(s * TERRACE_FACE, s * WING_FACE)
    g.band("wall", t0, t1, 41.7, BELT, 0.0, 0.3)
    g.band("wall", t0, t1, 42.6, 42.95, 0.23, 0.3)
    g.band("trim", t0, t1, 42.95, 43.2, 0.0, 0.3)
    g.band("trim", t0, t1, 43.68, 43.84, 0.03, 0.3)
    c, d = span(s * 0.5, s * 1.1)
    g.band("trim", c, d, 43.0, 43.87, 0.03, 0.3)
    c, d = span(s * 1.1, s * 2.45)
    g.balusters(c, d, 43.2, 43.68, 0.14)
    for p in (0.78, 2.6):
        g.strip(s * p - 0.24, s * p + 0.24, 38.3, 41.35, 0.1)
        g.band("trim", s * p - 0.32, s * p + 0.32, 41.32, 41.55, 0.17, 0.1)
    _arch(g, s * 1.7, 0.45, 39.9)
    w.put(g, 90.0 * s, (s * TERRACE, 0.0))


def _arch(f: _House, x: float, half: float, spring: float) -> None:
    """A round-headed opening with a keystone, glazed behind."""
    f.flat("trim", arched(half + 0.13, 38.4, spring, 8), x, 0.05)
    f.flat("shade", arched(half, 38.4, spring, 8), x, 0.06)
    f.sashes(x, half * 0.72, 38.6, spring + 0.2 * half, 0.07)
    f.strip(x - 0.08, x + 0.08, spring + half - 0.02, spring + half + 0.33, 0.12)


def _wings(w: _House) -> None:
    """The two wings, set back behind the terraces, under wide eaves on brackets."""
    for s, back, r0, r1 in ((-1, 16.2, 6.65, 12.3), (1, 16.65, 6.95, 12.7)):
        x0, x1 = span(s * 14.6, s * WING)
        w.box("wall", x0, x1, WING_FACE, back, FOOT, 47.15)
        x0, x1 = span(s * 14.25, s * 23.6)
        y1 = 16.8 if s < 0 else 17.15
        mid = s * 18.93
        w.hip("roof", x0, x1, 1.79, y1, EAVE, ((mid, r0, 49.05), (mid, r1, 49.05)), 0.03)
        w.box("trim", x0 + 0.03, x1 - 0.03, 1.82, y1 - 0.03, 47.12, EAVE - 0.02)
        w.box("wall", x0 + 0.1, x1 - 0.1, 1.9, y1 - 0.1, 47.08, 47.2)
        # The small ridge that joins this roof to the main one.
        x0, x1 = span(s * 12.0, s * 18.9)
        w.m.prism("roof", [(1.85, 47.3), (6.6, 49.04), (8.55, 48.12), (8.55, 47.3)], "x", x0, x1)
        side = _House("side")
        n = 16
        for k in range(n):
            side.bracket(s * (WING_FACE + 0.1 + (back - WING_FACE - 0.2) * k / (n - 1)))
        if s > 0:
            side.framed(5.45, 0.53, 38.95, 40.95)
            side.framed(5.42, 0.5, 42.6, 44.65, 0.15, 3)
            side.framed(9.72, 0.5, 43.05, 44.65, 0.15, 3)
            side.framed(13.95, 0.5, 43.68, 44.72, 0.15, 3)
            side.framed(9.65, 0.38, 45.79, 46.72)
            side.framed(14.12, 0.4, 45.79, 46.8)
        w.put(side, 90.0 * s, (s * WING, 0.0))
    left, right = _House("left"), _House("right")
    for x in (-22.5, -21.95, -20.13, -18.45, -17.6, -15.95):
        left.bracket(x)
    for x in (-21.35, -19.2, -17.1):
        left.framed(x, 0.34, 45.42, 46.87, 0.13, 3)
        left.framed(x - 0.05, 0.47, 43.1, 44.66, 0.17, 3)
    for k in range(8):
        right.bracket(15.95 + 0.86 * k + 0.07 * (k == 7) * 7.6)
    for x in (17.13, 21.38):
        right.framed(x, 0.42, 43.6, 44.68, 0.13, 3)
    right.framed(19.27, 0.5, 43.1, 45.6, 0.15, 3)
    w.put(left, 0.0, (0.0, WING_FACE))
    w.put(right, 0.0, (0.0, WING_FACE))


def _side_porch(w: _House) -> None:
    """The entrance on the right side."""
    x, y0, y1 = 25.2, 7.55, 11.95
    w.box("wall", WING - 0.2, x, y0, y1, FOOT, 42.6)
    w.box("wall", WING - 0.2, x + 0.26, y0 - 0.24, y1 + 0.24, 42.58, 42.84)
    f = _House("porch")
    for p in (y0 + 0.24, 8.36, 10.56, y1 - 0.24):
        f.strip(p - 0.2, p + 0.2, 38.3, 41.4, 0.1)
        f.band("trim", p - 0.28, p + 0.28, 41.38, 41.6, 0.17, 0.1)
    f.strip(y0, y1, 41.6, 41.7, 0.05)
    f.flat("trim", arched(0.8, 38.25, 40.55, 8), 9.46, 0.05)
    f.flat("glass", [(0.62 * math.cos(math.pi * k / 8), 40.62 + 0.62 * math.sin(math.pi * k / 8)) for k in range(9)], 9.46, 0.07)  # noqa: E501  # fmt: skip
    f.flat("shade", rect(0.62, 38.25, 40.5), 9.46, 0.07)
    f.strip(9.38, 9.54, 41.2, 41.6, 0.1)
    w.put(f, 90.0, (x, 0.0))


def _stack(w: _House, x: float, y: float, hx: float, hy: float, foot: float, cap: float, top: float) -> None:  # noqa: E501  # fmt: skip
    """A painted brick chimney that spreads out under its cap. ``hx`` and ``hy`` are half the
    size of the cap."""
    grow = [(-0.48, foot), (-0.48, cap - 1.1), (-0.4, cap - 0.95), (-0.36, cap - 0.7), (-0.2, cap - 0.5), (-0.03, cap - 0.3), (0.0, cap - 0.1), (0.0, cap)]  # noqa: E501  # fmt: skip
    v: list[Point] = [(x + sx * (hx + g), y + sy * (hy + g), z) for g, z in grow for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # noqa: E501  # fmt: skip
    n = 4 * (len(grow) - 1)
    tris = [(0, 2, 1), (0, 3, 2), (n, n + 1, n + 2), (n, n + 2, n + 3)]
    for k in range(0, n, 4):
        for i in range(4):
            j = (i + 1) % 4
            tris += [(k + i, k + j, k + 4 + j), (k + i, k + 4 + j, k + 4 + i)]
    w.m.add("wall", v, tris)
    if top > cap:
        w.box("wall", x - hx * 0.4, x + hx * 0.4, y - hy * 0.4, y + hy * 0.4, cap - 0.05, top)


def _chimneys(w: _House) -> None:
    _stack(w, -15.24, 4.08, 0.87, 1.36, 48.0, 51.24, 51.63)
    _stack(w, 15.24, 4.33, 0.87, 1.36, 48.0, 51.3, 51.67)
    _stack(w, -0.58, 7.97, 0.55, 0.55, 48.0, 51.05, 51.4)
    _stack(w, -19.48, 10.8, 0.68, 0.45, 48.5, 50.3, 50.3)
    _stack(w, 18.32, 11.65, 0.68, 0.42, 48.5, 50.36, 50.36)


def _back(w: _House) -> None:
    """Everything behind the main block: a wing, the low rooms round the yard, and the long hall."""
    w.box("wall", -3.0, 3.0, 8.0, 13.9, FOOT, 48.05)
    w.hip("roof", -3.45, 3.45, 4.0, 14.3, 48.15, ((0.0, 4.2, 49.68), (0.0, 10.96, 49.68)))
    w.room(-14.6, -7.9, 8.3, 10.3, [(8.3, 47.32), (10.3, 46.52)])
    w.room(7.8, 14.6, 8.3, 12.4, [(8.3, 46.74), (12.4, 46.46)])
    w.room(-5.5, -2.9, 8.3, 13.7, [(-5.5, 46.8), (-2.9, 47.2)], "y")
    w.room(2.9, 5.45, 8.3, 13.2, [(2.9, 46.7), (5.45, 45.9)], "y")
    w.room(-14.5, -5.4, 10.2, 14.7, [(10.2, 42.82), (14.7, 41.38)])
    w.room(-7.9, -5.4, 8.3, 10.3, [(8.3, 43.4), (10.3, 42.8)])
    w.room(5.4, 14.6, 8.3, 14.1, [(8.3, 43.45), (12.2, 42.1), (14.1, 41.1)])
    w.room(-2.4, 14.5, 13.8, 19.7, [(-2.4, 41.05), (9.9, 41.2), (12.4, 42.75), (14.6, 42.88)], "y")
    w.box("wall", 13.3, 14.7, 12.3, 17.7, FOOT, 44.5)
    w.room(-14.4, -10.3, 15.4, 21.6, [(-14.4, 42.15), (-13.1, 42.65), (-10.3, 41.35)], "y")
    w.room(-10.3, -7.7, 13.6, 32.5, [(-10.3, 41.2), (-8.95, 41.95), (-7.7, 41.35)], "y")
    w.room(-7.7, -2.4, 13.6, 19.8, [(-7.7, 41.2), (-5.4, 41.85), (-4.2, 41.15), (-2.4, 40.4)], "y")
    # The long hall across the back, and the lower part at its right end.
    w.room(-7.05, 16.0, 19.5, 32.45, [(19.5, 43.02), (26.05, 46.94), (32.45, 43.22)])
    for x in (-2.15, 4.0, 10.0):
        w.m.tapered("low", (x, 26.0), [(0.4, 46.6), (0.4, 47.9), (0.1, 48.1)], 8)
    w.room(15.9, 22.25, 21.2, 32.35, [(21.2, 41.9), (22.2, 42.0), (25.8, 44.06), (29.0, 42.0), (32.35, 41.35)])  # noqa: E501  # fmt: skip
    w.box("wall", 14.75, 23.1, 16.5, 21.25, FOOT, 45.05)
    w.m.prism("low", [(16.6, 45.42), (21.2, 45.08), (21.2, 45.0), (16.6, 45.0)], "x", 14.8, 23.05)
    w.box("wall", 22.95, 23.15, 16.6, 21.3, 44.9, 45.6)
    w.box("wall", 17.8, 23.1, 21.1, 21.3, 44.9, 45.52)
    # The low rooms at the left end.
    w.hip("low", -34.0, -14.5, 9.6, 16.0, 40.64, ((-31.0, 12.8, 42.0), (-14.8, 12.8, 42.0)))
    w.box("wall", -33.8, -14.6, 9.8, 15.7, FOOT, 40.6)
    w.hip("low", -27.45, -22.0, 3.8, 10.4, 40.75, ((-24.6, 7.1, 42.1), (-22.1, 7.1, 42.1)))
    w.box("wall", -27.2, -22.3, 4.0, 10.2, FOOT, 40.7)
    w.box("low", -36.7, -33.9, 7.05, 15.65, FOOT + 0.1, 40.4)
    w.box("low", -34.0, -27.3, 7.05, 9.75, FOOT + 0.1, 40.35)
