# SPDX-License-Identifier: AGPL-3.0-or-later
"""St Gerard's Church (1908) and Monastery (1932), Wellington.

Sizes: the roofs, the parapets and the faces of the walls come from LiDAR of 2019 to 2020, and the
openings from a photograph of 2016 whose camera was worked out from it. Heights are above NZVD2016.
The plan's x axis runs to the right as seen from the harbour, and y goes into the building: the
monastery stands at the left, the church at the right and the cloister wing between them.

Only the side towards the harbour is known from open photographs. The other walls are plain
(ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect

MATERIALS: dict[str, tuple[str, float]] = {
    "red": ("#a84d33", 0.9),
    "cream": ("#ded7c2", 0.85),
    "slate": ("#73737b", 0.7),
    "glass": ("#2b3238", 0.25),
    "shade": ("#2a2422", 0.95),
    "frame": ("#bd9487", 0.7),
    "timber": ("#9c6f5e", 0.8),
    "lead": ("#4d4d55", 0.6),
    "gutter": ("#303138", 0.5),
}

DATUM = 51.7
TURN = 205.15
CENTRE = (0.0, 0.0)
FOOT = 48.4

MID = -17.3  # the middle of the monastery's gable
AXIS = 14.42  # the ridge of the church
BAY = 3.46  # one bay of the cloister wing
BAYS = [-9.8 + BAY * k for k in range(6)]


def _arc(half: float, rise: float, spring: float, steps: int = 4) -> Section:
    """The left half of an arch, from its foot to its crown: pointed where it is higher than half
    its width, and flat where it is lower."""
    if rise <= half:
        turns = [math.pi / 2 * k / steps for k in range(steps + 1)]
        return [(-half * math.cos(a), spring + rise * math.sin(a)) for a in turns]
    c = (rise * rise - half * half) / (2 * half)
    end = math.atan2(rise, c)
    turns = [end * k / steps for k in range(steps)]
    return [*((c - (half + c) * math.cos(a), spring + (half + c) * math.sin(a)) for a in turns), (0.0, spring + rise)]  # noqa: E501  # fmt: skip


def _ring(r: float, n: int) -> Section:
    return [(r * math.cos(2 * math.pi * k / n), r * math.sin(2 * math.pi * k / n)) for k in range(n)]  # noqa: E501  # fmt: skip


class _Wall(Boarded):
    """A piece of a wall in its own axes."""

    def flat(self, material: str, section: Section, at: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        super().flat(material, section, at, out, max(deep, 0.2 - out))

    def round(self, material: str, t: float, half: float, x0: float, x1: float, foot: float, arc: Section, z1: float, out: float, deep: float = 0.45) -> None:  # noqa: E501  # fmt: skip
        """The wall round an opening, from ``x0`` to ``x1`` and up to ``z1``, in two halves."""
        for s, far in ((1, t - x0), (-1, x1 - t)):
            part = [(-far, z1), (-far, foot), (-half, foot), *arc, (0.0, z1)]
            self.on(material, [(s * u, z) for u, z in part], t, out, out + deep)

    def voussoirs(self, material: str, t: float, arc: Section, width: float, out: float) -> None:
        """A flat ring over an arch."""
        half, spring = -arc[0][0], arc[0][1]
        tall = 1 + width / (arc[-1][1] - spring)
        outer = [(u * (1 + width / half), spring + (z - spring) * tall) for u, z in arc]
        for s in (1, -1):
            for (a, b), (c, d) in zip(itertools.pairwise(arc), itertools.pairwise(outer), strict=True):  # noqa: E501  # fmt: skip
                quad = [(s * u, z) for u, z in (a, b, d, c)]
                self.flat(material, quad if s > 0 else quad[::-1], t, out)

    def pane(self, material: str, t: float, half: float, sill: float, arc: Section, out: float) -> None:  # noqa: E501  # fmt: skip
        """A pane that fills an opening with an arch."""
        right = [(-u, z) for u, z in arc]
        self.flat(material, [(-half, sill), (half, sill), *right, *arc[-2::-1]], t, out)

    def lancet(self, t: float, half: float, sill: float, spring: float, apex: float, width: float = 0.26) -> None:  # noqa: E501  # fmt: skip
        """A pointed window of the church in its cream surround."""
        arc = _arc(half, apex - spring, spring)
        self.pane("glass", t, half, sill, arc, 0.02)
        self.voussoirs("cream", t, arc, width, 0.1)
        for s in (-1, 1):
            a, b = sorted((t + s * half, t + s * (half + width)))
            self.strip("cream", a, b, sill, spring, 0.1)
        self.band("cream", t - half - width - 0.05, t + half + width + 0.05, sill - 0.18, sill, 0.14, 0.2)  # noqa: E501  # fmt: skip

    def casement(self, t: float, half: float, z0: float, z1: float, out: float, panes: int = 3) -> None:  # noqa: E501  # fmt: skip
        """A straight window with a frame and glazing bars."""
        self.strip("glass", t - half, t + half, z0, z1, out)
        for k in range(panes + 1):
            x = t - half + 2 * half * k / panes
            w = 0.05 if k in (0, panes) else 0.025
            self.strip("frame", x - w, x + w, z0, z1, out + 0.03)
        for z, w in ((z0 + 0.04, 0.05), ((z0 + z1) / 2, 0.04), (z1 - 0.04, 0.05)):
            self.strip("frame", t - half, t + half, z - w, z + w, out + 0.04)

    def coping(self, a: tuple[float, float], b: tuple[float, float], thick: float, out: float, back: float) -> None:  # noqa: E501  # fmt: skip
        """A cream coping on the slope of a gable, from ``a`` up or down to ``b``."""
        self.on("cream", [(a[0], a[1] - thick), (b[0], b[1] - thick), b, a], 0.0, out, back + out)

    def gablet(self, x0: float, x1: float, z0: float, z1: float, top: float, out: float, back: float, material: str = "cream") -> None:  # noqa: E501  # fmt: skip
        """A small block with a pointed top."""
        m = (x0 + x1) / 2
        self.on(material, [(m, top), (x0, z1), (x0, z0), (x1, z0), (x1, z1)], 0.0, out, back + out)

    def buttress(self, x0: float, x1: float, stages: tuple[tuple[float, float], ...], foot: float, back: float = 0.3, body: str = "cream") -> None:  # noqa: E501  # fmt: skip
        """A cream buttress. Each stage is (how far it stands out, its top), from the bottom up."""
        for out, top in stages:
            low = top - 0.35
            self.m.prism(body, [(back, foot), (-out, foot), (-out, low), (back, top)], "x", x0, x1)
            if body != "cream":  # a cream slab on each slope
                cap = [(-out - 0.05, low - 0.25), (-out - 0.05, low + 0.02), (0.02, top), (0.02, low)]  # noqa: E501  # fmt: skip
                self.m.prism("cream", cap, "x", x0 - 0.02, x1 + 0.02)
            foot = top - 0.3


def _oriel(w: _Wall, t: float) -> None:
    """A bay window on the monastery's front, with slanted sides."""
    o = _Wall("oriel")

    def plan(s: float, grow: float = 0.0) -> Section:
        a, b, d = 1.95 * s + grow, 1.08 * s + grow, 1.35 * s + grow
        return [(-a, 0.1), (-b, -d), (b, -d), (a, 0.1)]

    for s, z0, z1 in ((0.35, 55.85, 56.2), (0.62, 56.2, 56.5), (0.9, 56.5, 56.78)):
        o.upright("cream", plan(s), z0, z1)
    o.upright("cream", plan(1.0), 56.78, 57.45)
    o.upright("glass", plan(1.0, -0.08), 57.45, 60.36)
    o.upright("cream", plan(1.0, 0.1), 60.34, 60.6)
    for x, y in ((-1.06, -1.33), (-0.36, -1.33), (0.36, -1.33), (1.06, -1.33), (1.9, -0.03), (-1.9, -0.03), (1.49, -0.68), (-1.49, -0.68)):  # noqa: E501  # fmt: skip
        r = 0.05 if abs(x) < 0.5 or abs(x) == 1.49 else 0.1
        o.box("cream", x - r, x + r, y - r + 0.03, y + r + 0.03, 57.4, 60.4)
    for x0, x1 in ((-0.95, -0.1), (0.1, 0.95)):
        o.strip("red", x0, x1, 56.95, 57.25, 1.38)
    roof: dict[str, Point] = {
        "a": (-2.1, 0.1, 60.6), "b": (-1.2, -1.47, 60.6), "c": (1.2, -1.47, 60.6),
        "d": (2.1, 0.1, 60.6), "r": (-1.0, 0.1, 61.55), "s": (1.0, 0.1, 61.55),
    }  # fmt: skip
    o.mesh("cream", (roof, "a b r,b c r,c s r,c d s"), 60.5)
    w.put(o, 0.0, (t, 0.0))


def _arcade(w: _Wall, t: float, half: float, x0: float, x1: float, spring: float, apex: float, top: float) -> None:  # noqa: E501  # fmt: skip
    """One open arch of the ground floor, dark inside."""
    arc = _arc(half, apex - spring, spring, 5)
    w.round("red", t, half, x0, x1, FOOT, arc, top, 0.0, 0.85)
    w.voussoirs("red", t, arc, 0.3, 0.08)
    w.strip("shade", x0 + 0.05, x1 - 0.05, 51.0, top - 0.1, -0.8)
    for a, b in ((x0, t - half), (t + half, x1)):
        w.band("red", a, b, spring - 0.15, spring, 0.07)


def _monastery_front() -> Model:
    """The gable of the monastery towards the harbour, about its own middle."""
    w = _Wall("gable")
    for k in range(4):
        t = -4.05 + 2.7 * k
        x0, x1 = (-5.5 if k == 0 else t - 1.35), (5.5 if k == 3 else t + 1.35)
        _arcade(w, t, 0.92, x0, x1, 54.4, 55.8, 56.7)
    wall = [(-5.55, 56.6), (5.55, 56.6), (5.55, 65.3), (2.6, 68.0), (0.0, 70.15), (-2.6, 68.0), (-5.55, 65.3)]  # noqa: E501  # fmt: skip
    w.on("red", wall, 0.0, 0.0, 0.6)
    for z0, z1 in ((61.6, 61.95), (60.4, 60.75), (56.85, 57.2)):
        w.band("cream", -5.5, 5.5, z0, z1, 0.06, 0.2)
    for s in (-1, 1):
        a, b = sorted((s * 5.5, s * 6.2))
        w.band("cream", a, b, FOOT, 66.3, 0.25, 0.75)  # the corner piers
        w.band("cream", a - 0.05, b + 0.05, 66.3, 66.55, 0.3, 0.8)
        a, b = sorted((s * 1.98, s * 2.65))
        w.band("cream", a, b, 61.6, 69.1, 0.1, 0.6)
        w.gablet(a - 0.04, b + 0.04, 69.0, 69.5, 69.88, 0.14, 0.7)
        w.strip("red", a + 0.2, b - 0.2, 68.3, 69.3, 0.13)
        # the cream field of the gable, with its red slots
        out = [(s * 2.3, 65.28), (s * 5.5, 65.28), (s * 5.5, 65.45), (s * 2.3, 68.3)]
        w.flat("cream", out if s > 0 else out[::-1], 0.0, 0.04)
        inn = [(0.0, 66.3), (s * 2.3, 66.3), (s * 2.3, 68.5), (0.0, 70.1)]
        w.flat("cream", inn if s > 0 else inn[::-1], 0.0, 0.04)
        for k in range(5):
            x = s * (3.05 + 0.4 * k)
            w.strip("red", x - 0.1, x + 0.1, 65.55, 67.35 - 0.37 * k, 0.07)
        for k in range(4):
            x = s * (0.85 + 0.28 * k)
            w.strip("red", x - 0.08, x + 0.08, 66.55, 69.05 - 0.22 * k, 0.07)
        a2, b2 = ((s * 5.5, 65.6), (s * 2.6, 68.3)), ((s * 2.0, 68.9), (s * 0.45, 70.35))
        for p, q in (a2, b2):
            w.coping(p, q, 0.3, 0.2, 0.7)
        t = s * 4.05
        arc = _arc(0.24, 0.45, 63.5)
        w.pane("glass", t, 0.24, 62.0, arc, 0.02)
        w.voussoirs("red", t, _arc(0.36, 0.6, 63.5), 0.2, 0.1)
        _oriel(w, s * 2.68)
        w.strip("cream", s * 2.68 - 0.18, s * 2.68 + 0.18, 55.35, 55.85, 0.1)
    w.strip("cream", -0.2, 0.2, 55.9, 56.5, 0.1)
    w.gablet(-0.5, 0.5, 69.4, 70.75, 70.95, 0.25, 0.75)
    for x0, x1, z0, z1 in ((-0.05, 0.05, 70.8, 71.87), (-0.28, 0.28, 71.35, 71.45)):
        w.box("gutter", x0, x1, 0.2, 0.3, z0, z1)
    # the middle window
    arc = _arc(0.88, 1.35, 64.25, 5)
    w.pane("glass", 0.0, 0.88, 62.15, arc, 0.02)
    w.voussoirs("red", 0.0, arc, 0.3, 0.1)
    for x in (-0.3, 0.3):
        w.strip("frame", x - 0.03, x + 0.03, 62.15, 65.0, 0.05)
    for z in (62.8, 63.5, 64.25):
        w.strip("frame", -0.85, 0.85, z - 0.03, z + 0.03, 0.06)
    _niche(w, 0.0, 0.42, 67.45, 68.85, 69.45, 66.65)
    return w.m


def _niche(w: _Wall, t: float, half: float, sill: float, spring: float, apex: float, tip: float) -> None:  # noqa: E501  # fmt: skip
    """A niche with its bracket. A plain pillar stands for the statue."""
    arc = _arc(half, apex - spring, spring)
    w.pane("shade", t, half, sill, arc, 0.05)
    w.voussoirs("cream", t, arc, 0.22, 0.16)
    for s in (-1, 1):
        a, b = sorted((t + s * half, t + s * (half + 0.22)))
        w.band("cream", a, b, sill, spring, 0.16, 0.2)
    for r, z0, z1 in ((0.75, sill - 0.25, sill), (0.5, sill - 0.5, sill - 0.25), (0.22, tip, sill - 0.5)):  # noqa: E501  # fmt: skip
        plan = [(t - r, 0.1), (t - r * 0.7, -r), (t + r * 0.7, -r), (t + r, 0.1)]
        w.upright("cream", plan, z0, z1)
    pillar = Model("pillar")
    pillar.tapered("cream", (t, -0.14), [(0.2, sill), (0.19, spring - 0.3), (0.1, spring + 0.1)], 6)
    w.put_model(pillar, 0.0, (0.0, 0.0))


def _monastery_side() -> Model:
    """The short wall of the monastery beside the cloister wing: x runs along the plan's y."""
    w = _Wall("side")
    _arcade(w, -13.35, 0.95, -14.7, -9.5, 54.1, 55.75, 56.7)
    for t in (-13.65, -11.13):
        for z0, z1 in ((61.55, 63.65), (57.15, 59.9)):
            w.casement(t, 0.33, z0, z1, 0.02, 1)
            w.band("red", t - 0.42, t + 0.42, z0 - 0.15, z0, 0.1, 0.2)
    w.band("cream", -14.7, -9.5, 63.85, 64.08, 0.06, 0.2)
    w.box("gutter", -14.7, -10.4, -0.55, -0.1, 64.1, 64.35)
    w.gablet(-12.63, -12.07, 64.2, 65.3, 65.78, 0.0, 0.45)
    return w.m


def _cloister() -> Model:
    """The wing between the monastery and the church, towards the harbour."""
    w = _Wall("cloister")
    for k, t in enumerate(BAYS):
        x0, x1 = t - BAY / 2, t + BAY / 2
        _arcade(w, t, 1.15, x0, x1, 54.3, 56.0, 56.62)
        arc = _arc(1.27, 0.45, 63.18, 4)  # the wide window of the top floor
        w.pane("glass", t, 1.27, 61.7, arc, 0.02)
        w.voussoirs("red", t, arc, 0.2, 0.08)
        for j in range(6):
            x = t - 1.24 + 2.48 * j / 5
            w.strip("frame", x - 0.04, x + 0.04, 61.7, 63.2 + (0.38 if 0 < j < 5 else 0.0), 0.05)
        for z in (61.75, 62.95):
            w.strip("frame", t - 1.27, t + 1.27, z - 0.05, z + 0.05, 0.06)
        for s in (-1, 1):  # the pair of pointed windows below it
            c = t + s * 0.69
            arc = _arc(0.46, 0.74, 59.12)
            w.pane("glass", c, 0.46, 57.45, arc, 0.02)
            w.voussoirs("red", c, arc, 0.17, 0.09)
            for a, b in ((c - 0.46, c - 0.36), (c + 0.36, c + 0.46), (c - 0.03, c + 0.03)):
                w.strip("frame", a, b, 57.45, 59.2, 0.05)
            for z in (57.5, 58.9):
                w.strip("frame", c - 0.46, c + 0.46, z - 0.05, z + 0.05, 0.06)
        for z0, z1, p, q in ((60.55, 61.68, 60.95, 61.34), (56.62, 57.4, 56.75, 57.08)):
            w.band("cream", x0, x1, z0, z1, 0.06, 0.2)
            for s in (-1, 1):
                w.strip("red", t + s * 0.69 - 0.55, t + s * 0.69 + 0.55, p, q, 0.09)
            w.band("cream", x0, x1, z1 - 0.14, z1, 0.12, 0.2)
        if k:
            w.band("cream", x0 - 0.27, x0 + 0.27, FOOT, 64.0, 0.17, 0.2)
            w.gablet(x0 - 0.18, x0 + 0.38, 64.2, 65.3, 65.78, 0.0, 0.45)
    w.band("cream", -11.5, -11.1, FOOT, 64.0, 0.17, 0.2)
    w.band("cream", 8.75, 9.25, FOOT, 64.0, 0.17, 0.2)
    for x in (-11.35, 9.0):
        w.gablet(x - 0.28, x + 0.28, 64.2, 65.3, 65.78, 0.0, 0.45)
    w.band("cream", -11.4, 9.2, 63.85, 64.12, 0.2, 0.2)
    w.box("gutter", -11.4, 9.75, -0.52, -0.3, 64.05, 64.3)
    return w.m


def _church_front() -> Model:
    """The gable of the church towards the harbour, about the ridge."""
    w = _Wall("church")
    w.on("red", [(-5.1, 56.3), (5.1, 56.3), (5.1, 64.3), (4.6, 64.3), (0.0, 69.95), (-4.6, 64.3), (-5.1, 64.3)], 0.0, 0.0, 0.5)  # noqa: E501  # fmt: skip
    w.band("cream", -5.1, 5.1, FOOT, 56.3, 0.05, 0.5)
    w.band("cream", -4.4, 4.4, 56.3, 56.45, 0.12, 0.2)
    w.band("cream", -4.4, 4.4, 58.95, 59.15, 0.12, 0.2)
    w.band("cream", -3.35, 3.35, 65.7, 65.95, 0.12, 0.2)
    for s in (-1, 1):
        w.coping((s * 4.5, 64.9), (0.0, 70.4), 0.5, 0.25, 0.55)
        a, b = sorted((s * 4.45, s * 5.25))
        w.band("cream", a, b, 64.1, 64.78, 0.25, 0.6)
        a, b = sorted((s * 4.43, s * 5.15))
        w.buttress(a, b, ((0.62, 56.5), (0.5, 59.9), (0.38, 62.2), (0.25, 64.2)), FOOT)
    w.strip("cream", -0.32, 0.32, 59.73, 64.36, 0.06)
    w.strip("cream", -1.25, 1.25, 62.5, 63.13, 0.065)
    _niche(w, 0.0, 0.55, 65.97, 67.5, 68.2, 65.05)
    for t in (-1.75, 2.0):
        w.casement(t, 0.5, 52.98, 54.94, 0.07)
    w.strip("timber", -0.35, 0.35, 50.0, 52.24, 0.08)
    return w.m


def _church_side() -> Model:
    """The side of the church towards the city: x runs along the plan's y."""
    w = _Wall("nave")
    w.lancet(-8.1, 0.36, 59.65, 61.5, 62.26)
    for t in (-5.8, -3.32):
        w.flat("glass", [(x, z + 62.36) for x, z in _ring(0.37, 10)], t, 0.03)
        for (a, b), (c, d) in itertools.pairwise([*_ring(1.0, 10), (1.0, 0.0)]):
            quad = [(0.37 * a, 0.37 * b), (0.58 * a, 0.58 * b), (0.58 * c, 0.58 * d), (0.37 * c, 0.37 * d)]  # noqa: E501  # fmt: skip
            w.flat("cream", [(x, z + 62.36) for x, z in quad], t, 0.1)
    w.lancet(10.55, 0.36, 58.0, 61.5, 62.26)
    w.buttress(11.1, 11.72, ((0.75, 59.0), (0.6, 61.6)), 53.4, 0.3, "red")
    w.band("cream", -8.9, 15.4, 62.75, 63.1, 0.1)
    return w.m


def _chapel(w: _Wall) -> None:
    """The flat-roofed chapel at the corner of the church."""
    x0, x1, y0, y1 = 19.0, 26.1, -7.1, -1.3
    w.box("cream", x0, x1 + 0.05, y0 - 0.05, y1, FOOT, 56.35)
    w.box("red", x0, x1, y0, y1, 56.3, 60.5)
    w.box("cream", x0, x1 + 0.1, y0 - 0.1, y1, 56.3, 56.48)
    w.box("cream", x0, x1 + 0.08, y0 - 0.08, y1, 60.45, 61.5)
    w.box("cream", x0, x1 + 0.2, y0 - 0.2, y1, 61.5, 61.64)
    w.box("slate", x0, x1 + 0.1, y0 - 0.1, y1, 61.6, 61.72)
    f = _Wall("chapel front")
    for t in (21.3, 24.18):
        f.lancet(t, 0.34, 57.83, 59.4, 59.97)
    f.casement(22.68, 0.55, 53.09, 54.93, 0.07)
    _zigzag(f, 19.9, 26.0)
    w.put(f, 0.0, (0.0, y0))
    g = _Wall("chapel side")
    for t in (-5.1, -3.2):
        g.lancet(t, 0.31, 57.83, 59.45, 60.05)
    g.casement(-4.1, 0.52, 53.08, 54.9, 0.07)
    _zigzag(g, -7.0, -1.5)
    w.put(g, 90.0, (x1, 0.0))


def _zigzag(w: _Wall, x0: float, x1: float) -> None:
    """The pattern on the chapel's parapet."""
    n = round((x1 - x0) / 0.45)
    for k in range(n):
        a, b = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        z0, z1 = (60.72, 61.25) if k % 2 else (61.25, 60.72)
        w.bar("cream", (a, z0), (b, z1), 0.05, 0.13)


def _wheel_cross(w: _Wall, z: float, r: float) -> None:
    """A stone cross in a ring on a gable, in the plane of the wall."""
    w.on("cream", [(a, b + z) for a, b in _ring(r, 10)], 0.0, 0.05, 0.12)
    w.on("cream", rect(0.1, z - r - 0.35, z + r + 0.05), 0.0, 0.1, 0.2)
    w.on("cream", rect(r + 0.04, z - 0.08, z + 0.08), 0.0, 0.1, 0.2)


def _arm_gable(windows: bool) -> Model:
    """The gable at the end of one of the church's short arms, about its middle."""
    w = _Wall("arm")
    w.on("red", [(-2.95, 56.4), (2.95, 56.4), (2.95, 61.6), (2.5, 61.6), (0.0, 65.1), (-2.5, 61.6), (-2.95, 61.6)], 0.0, 0.0, 0.45)  # noqa: E501  # fmt: skip
    w.band("cream", -2.95, 2.95, FOOT, 56.4, 0.05, 0.45)
    w.band("cream", -2.95, 2.95, 56.4, 56.56, 0.12, 0.2)
    for s in (-1, 1):
        w.coping((s * 2.5, 61.95), (0.0, 65.55), 0.45, 0.2, 0.5)
        a, b = sorted((s * 2.45, s * 3.0))
        w.band("cream", a, b, 61.5, 61.92, 0.2, 0.5)
    _wheel_cross(w, 66.0, 0.38)
    if not windows:
        return w.m
    w.lancet(0.0, 0.4, 58.33, 61.3, 62.26, 0.24)
    for s in (-1, 1):
        w.lancet(s * 1.13, 0.27, 58.33, 60.3, 60.97, 0.22)
    w.flat("cream", [(x, z + 63.9) for x, z in _ring(0.34, 10)], 0.0, 0.04)
    w.flat("red", [(x, z + 63.9) for x, z in _ring(0.27, 10)], 0.0, 0.06)
    w.strip("cream", -0.04, 0.04, 63.63, 64.17, 0.08)
    w.strip("cream", -0.27, 0.27, 63.86, 63.94, 0.085)
    w.buttress(2.35, 2.95, ((0.5, 59.3), (0.38, 61.2)), 56.5, 0.3, "red")
    w.casement(0.1, 0.55, 53.8, 56.0, 0.07)
    return w.m


def _porch_gable() -> Model:
    """The gable of one of the two porches near Hawker Street, about its middle."""
    w = _Wall("porch")
    w.on("red", [(-2.1, 53.5), (2.1, 53.5), (2.1, 60.3), (0.0, 62.3), (-2.1, 60.3)], 0.0, 0.0, 0.4)
    for s in (-1, 1):
        w.coping((s * 1.75, 60.8), (0.0, 62.6), 0.35, 0.18, 0.45)
        a, b = sorted((s * 1.6, s * 2.2))
        w.band("cream", a, b, 59.4, 61.2, 0.22, 0.5)
        w.gablet(a - 0.05, b + 0.05, 61.15, 61.4, 61.65, 0.27, 0.55)
        w.band("red", a, b, 53.5, 59.45, 0.2, 0.5)
    arc = _arc(0.66, 1.05, 59.75)
    w.pane("glass", 0.15, 0.66, 58.3, arc, 0.02)
    w.voussoirs("cream", 0.15, arc, 0.26, 0.1)
    for a, b in ((-0.77, -0.51), (0.81, 1.07), (0.11, 0.19)):
        w.strip("cream", a, b, 58.3, 59.75, 0.1)
    w.on("cream", rect(0.08, 62.4, 63.9), 0.0, 0.0, 0.16)
    w.on("cream", rect(0.28, 63.35, 63.5), 0.0, 0.0, 0.16)
    return w.m


def _fleche() -> Model:
    """The small spire on the church's ridge, about its own middle."""
    m = Model("fleche")
    m.tapered("timber", (0.0, 0.0), [(0.92, 67.0), (0.92, 69.9)], 8)
    m.tapered("timber", (0.0, 0.0), [(1.02, 69.9), (1.02, 70.03)], 8)
    m.tapered("shade", (0.0, 0.0), [(0.4, 70.0), (0.4, 71.9)], 8)
    for k in range(8):
        a = math.pi / 8 + k * math.pi / 4
        x, y = 0.9 * math.cos(a), 0.9 * math.sin(a)
        m.tapered("timber", (x, y), [(0.11, 70.0), (0.11, 71.15), (0.17, 71.2), (0.17, 71.7)], 4)
    m.tapered("timber", (0.0, 0.0), [(0.95, 71.6), (0.95, 71.9), (1.15, 72.08)], 8)
    spire = [(1.22, 72.05), (1.0, 72.4), (0.76, 72.9), (0.54, 73.8), (0.23, 75.0), (0.07, 75.7)]
    m.tapered("lead", (0.0, 0.0), spire, 8)
    m.rod("lead", (0.0, 0.0, 75.6), (0.0, 0.0, 76.9), 0.05, 0.05, 6)
    m.rod("lead", (-0.28, 0.0, 76.57), (0.28, 0.0, 76.57), 0.04, 0.04, 6)
    return m


def _roof(w: _Wall, axis: str, ridge: tuple[float, float], eaves: tuple[tuple[float, float], tuple[float, float]], lo: float, hi: float) -> None:  # noqa: E501  # fmt: skip
    """A slate roof with two slopes along ``axis``, 0.3 m thick at the eaves."""
    (a, za), (b, zb) = eaves
    low = min(za, zb) - 0.12
    w.m.prism("slate", [ridge, (a, za), (a, low), (b, low), (b, zb)], axis, lo, hi)


def _monastery(w: _Wall) -> None:
    w.box("red", -22.9, -12.25, -14.1, 14.4, FOOT, 56.65)
    w.box("red", -12.3, -11.4, -9.6, 14.4, FOOT, 56.65)
    w.box("red", -22.9, -11.4, -14.9, 14.4, 56.6, 64.35)
    _roof(w, "y", (MID + 0.06, 70.2), ((-23.2, 64.32), (-11.3, 64.22)), -14.6, 14.0)
    for z0, z1 in ((60.4, 60.72), (56.8, 57.12)):
        w.box("cream", -23.25, -22.8, -14.8, 14.3, z0, z1)
    w.box("gutter", -23.55, -23.1, -14.5, 14.0, 64.1, 64.33)
    back = [(-22.9, 60.0), (-11.4, 60.0), (-11.4, 65.2), (MID, 70.6), (-22.9, 65.2)]
    w.m.prism("red", back, "y", 13.95, 14.5)
    for s in (-1, 1):
        x = MID + s * 5.7
        section = [(MID, 71.0), (MID, 70.4), (x, 65.1), (x, 65.75)]
        w.m.prism("cream", section, "y", 13.8, 14.65)
        a, b = sorted((MID + s * 5.45, MID + s * 6.1))
        w.box("cream", a, b, 13.7, 14.75, FOOT, 66.5)
    w.box("cream", MID - 0.1, MID + 0.1, 14.1, 14.3, 70.6, 71.25)
    # the short wing at the back, from LiDAR only
    w.box("red", -11.5, -6.75, 10.1, 14.4, 51.5, 63.4)
    _roof(w, "x", (12.28, 65.38), ((9.95, 63.32), (14.55, 63.3)), -13.5, -6.65)
    for y0, y1 in ((9.55, 10.45), (14.1, 15.0)):
        w.box("cream", -7.5, -6.6, y0, y1, 63.1, 64.04)
    w.box("slate", -11.45, -5.9, 2.5, 5.95, 51.5, 56.52)


def _link(w: _Wall) -> None:
    """The cloister wing: its body, its roof and the low parts behind it."""
    w.box("red", -11.5, 9.4, -9.1, -1.1, FOOT, 56.65)
    w.box("red", -11.5, 9.4, -9.95, -1.1, 56.6, 64.25)
    w.box("red", -11.5, -1.1, -1.2, 2.55, FOOT, 64.25)
    ridge = (-3.71, 69.33)
    _roof(w, "x", ridge, ((-10.42, 64.12), (2.8, 64.38)), -16.35, -1.1)
    _roof(w, "x", ridge, ((-10.42, 64.12), (-1.1, 64.45)), -1.15, 9.15)
    _roof(w, "x", ridge, ((-9.2, 65.05), (-1.1, 64.45)), 9.1, 14.2)
    w.box("slate", -1.15, 1.65, -1.2, 0.95, FOOT, 64.58)
    w.box("slate", 3.85, 9.5, -1.95, -0.2, FOOT, 64.4)
    w.box("red", -5.35, -4.45, 1.7, 2.9, 64.3, 65.78)
    w.box("gutter", -11.3, -1.1, 2.6, 3.1, 64.25, 64.45)
    w.box("red", 3.95, 5.3, -1.95, -1.05, 64.3, 67.53)
    # the block in the court behind, from LiDAR only
    w.box("red", -6.1, 5.65, 4.0, 9.55, 51.5, 59.25)
    w.box("slate", -6.0, 1.5, 2.55, 4.6, 51.5, 59.92)
    w.box("slate", 1.45, 4.0, 2.75, 4.1, 51.5, 59.3)
    w.box("slate", 1.45, 5.6, 4.0, 4.6, 51.5, 59.9)
    w.box("slate", -1.15, 1.65, 0.9, 2.6, 51.5, 59.92)
    for a, b in ((-6.1, -5.35), (5.05, 5.65)):
        w.box("red", a, b, 4.5, 9.5, 59.2, 59.8)
    _roof(w, "x", (6.84, 62.05), ((4.4, 59.9), (9.8, 59.33)), -5.4, 5.1)
    w.box("red", -2.45, 2.05, 9.3, 11.7, 51.5, 59.0)
    hip: dict[str, Point] = {
        "a": (-2.65, 9.0, 59.05), "b": (2.25, 9.0, 59.05), "c": (2.25, 11.85, 58.95),
        "d": (-2.65, 11.85, 58.95), "r": (-0.2, 9.0, 61.1), "s": (-0.2, 9.55, 61.0),
    }  # fmt: skip
    w.mesh("slate", (hip, "c d s,b c s,b s r,d a r,d r s"), 58.85)


def _church(w: _Wall) -> None:
    w.box("red", 9.25, 19.6, -9.0, 15.9, FOOT, 62.95)
    w.box("cream", 9.2, 19.65, -9.05, 11.0, FOOT, 56.35)
    w.box("cream", 9.2, 19.8, -9.05, 11.0, 56.1, 56.3)
    _roof(w, "y", (AXIS, 69.48), ((8.95, 62.84), (19.9, 62.86)), -9.0, 15.5)
    for y0, y1, x0, x1 in ((-8.6, 15.2, 19.85, 20.0), (4.5, 15.2, 8.85, 9.0)):
        w.box("gutter", x0, x1, y0, y1, 62.72, 62.9)
    w.put_model(_church_front(), 0.0, (AXIS, -9.4))
    w.put_model(_church_side(), 90.0, (19.6, 0.0))
    # from LiDAR: the buttresses on both sides, and low ledges behind the short arms
    for side, turned, x in ((1, 90.0, 19.6), (-1, -90.0, 9.25)):
        part = _Wall("buttresses")
        for y, stages in ((6.62, ((0.8, 56.3), (0.72, 59.5))), (9.42, ((0.82, 56.3), (0.72, 59.5), (0.55, 61.4)))):  # noqa: E501  # fmt: skip
            part.buttress(side * y - 0.42, side * y + 0.42, stages, 53.4, 0.3, "red")
        w.put(part, turned, (x, 0.0))
    w.box("red", 20.2, 23.3, 4.1, 5.35, 52.0, 58.97)
    w.box("red", 4.7, 8.6, 4.1, 5.3, 53.0, 58.93)
    w.box("red", 7.45, 9.3, 10.9, 12.0, 53.5, 58.54)
    _chapel(w)
    # the two short arms
    for x0, x1, lo, hi in ((19.0, 24.5, 12.5, 24.5), (4.3, 9.6, 4.3, 16.0)):
        w.box("red", x0, x1, -1.9, 4.1, 56.3, 60.95)
        w.box("cream", x0, x1, -1.95, 4.15, FOOT, 56.4)
        _roof(w, "x", (1.08, 64.22), ((-1.6, 61.3), (4.5, 60.45)), lo, hi)
    w.put_model(_arm_gable(True), 90.0, (24.75, 1.12))
    w.put_model(_arm_gable(False), -90.0, (4.05, 1.12))
    # the end towards Hawker Street: its shape is from LiDAR, and its front is plain
    gable = [(9.3, FOOT), (19.55, FOOT), (19.55, 64.3), (AXIS + 4.6, 64.3), (AXIS, 69.95), (AXIS - 4.6, 64.3), (9.3, 64.3)]  # noqa: E501  # fmt: skip
    w.m.prism("red", gable, "y", 15.45, 16.0)
    for s in (-1, 1):
        a = AXIS + s * 4.55
        w.m.prism("cream", [(AXIS, 70.5), (AXIS, 69.45), (a, 63.9), (a, 64.95)], "y", 15.35, 16.15)
        a, b = sorted((AXIS + s * 4.45, AXIS + s * 5.4))
        w.box("cream", a, b, 15.2, 16.25, 62.9, 64.5)
    top = _Wall("cross")
    _wheel_cross(top, 71.3, 0.38)
    w.put(top, 0.0, (AXIS, 15.7))
    for s, turn in ((1, 90.0), (-1, -90.0)):
        a, b = sorted((AXIS + s * 4.9, AXIS + s * 7.4))
        w.box("red", a, b, 12.1, 15.95, 53.5, 59.75)
        _roof(w, "x", (14.0, 62.3), ((11.95, 59.7), (16.1, 59.72)), a, b)
        w.put_model(_porch_gable(), turn, (AXIS + s * 7.6, 13.9))
    w.put_model(_fleche(), 0.0, (AXIS, -7.9))


def build() -> Model:
    w = _Wall("st_gerards_wellington")
    _monastery(w)
    w.put_model(_monastery_front(), 0.0, (MID, -15.1))
    w.put_model(_monastery_side(), 90.0, (-11.4, 0.0))
    _link(w)
    w.put_model(_cloister(), 0.0, (0.0, -9.95))
    _church(w)
    return w.m.placed(TURN, CENTRE, DATUM)
