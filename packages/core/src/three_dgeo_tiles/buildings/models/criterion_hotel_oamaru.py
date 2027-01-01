"""The Criterion Hotel, Oamaru (Thomas Forrester and John Lemon, 1877).

Sizes: the roofs, the parapet, the cornice and the ground come from LiDAR of 2021, and the
fronts from three photographs of 2008, 2013 and 2019 whose cameras were worked out from it.
Heights are above NZVD2016. The plan's x axis runs along Tyne Street, to the right as seen from
it, and y goes into the building. The corner is cut off, and the third front stands on Harbour
Street. Each front is built in its own axes: its line is the middle of the parapet.

The signs, the lettering, the small teeth of the lower cornice and the leaves of the capitals are
left out. The walls to the yard are plain: no open photograph shows them (ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect

MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#e2d7ba", 0.85),
    "shade": ("#cabc98", 0.9),
    "plain": ("#d3cab4", 0.9),
    "wood": ("#6b2420", 0.6),
    "glass": ("#2b3238", 0.25),
    "roof": ("#8d908e", 0.6),
    "iron": ("#2c302f", 0.6),
}

DATUM = 6.1
TURN = -99.7
CENTRE = (0.0, 0.0)
FOOT = 5.4

WALL, PILASTER = 0.1, 0.25
TYNE_Y = -7.215
CORNER, CORNER_TURN = (-10.883, -6.67), -59.79
HARBOUR, HARBOUR_TURN = (-12.062, -3.539), -125.95
MITRE_A, MITRE_B = 0.575, 0.6514  # how fast a band grows at the two corners
PARTY = 7.05

TYNE = (-10.18, -6.81, -3.41, 0.47, 3.8, 7.05)
CUT = (-2.63, 0.2)
HARBOUR_ST = (-16.56, -13.1, -9.72, -6.37, -3.08, 0.21)

Plane = tuple[float, float, float]


def _arc(half: float, rise: float, spring: float, steps: int) -> Section:
    """The left half of an arch, from its foot to its crown."""
    r = (half * half + rise * rise) / (2 * rise)
    top = math.asin(min(1.0, half / r))
    return [(-r * math.sin(top * (1 - k / steps)), spring + rise - r + r * math.cos(top * (1 - k / steps))) for k in range(steps + 1)]  # noqa: E501  # fmt: skip


class _Street(Boarded):
    """One front. Bands turn the corners with a slanting end; ``left`` and ``right`` are
    (place, growth with the distance from the front's line)."""

    def __init__(self, name: str, left: tuple[float, float], right: tuple[float, float]) -> None:
        super().__init__(name)
        self.left, self.right = left, right

    def course(self, material: str, z0: float, z1: float, out: float, back: float = 0.3) -> None:
        (a, p), (b, q) = self.left, self.right
        self.upright(material, [(a - p * out, -out), (b + q * out, -out), (b - q * back, back), (a + p * back, back)], z0, z1)  # noqa: E501  # fmt: skip

    def side(self, t: float, half: float, x0: float, x1: float, foot: float, arc: Section, z1: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        """The wall round an opening, from ``x0`` to ``x1``, in two halves."""
        for s, far in ((1, t - x0), (-1, x1 - t)):
            half_wall = [(-far, z1), (-far, foot), (-half, foot), *arc, (0.0, z1)]
            self.on("stone", [(s * u, z) for u, z in half_wall], t, out, out + deep)

    def archivolt(self, t: float, half: float, spring: float, width: float, out: float, steps: int = 5) -> None:  # noqa: E501  # fmt: skip
        """A round band over an arch, with a three-sided section: its back is in the wall."""
        v: list[Point] = []
        for k in range(steps + 1):
            a = math.pi * k / steps
            for q, y in ((half, -out), (half + width, -out), (half + width / 2, 0.1)):
                v.append((t + q * math.cos(a), y, spring + q * math.sin(a)))
        tris: list[tuple[int, int, int]] = [(0, 2, 1)]
        for k in range(steps):
            p, q_ = 3 * k, 3 * k + 3
            for i in range(3):
                j = (i + 1) % 3
                tris += [(p + i, p + j, q_ + j), (p + i, q_ + j, q_ + i)]
        e = 3 * steps
        self.m.add("stone", v, [*tris, (e, e + 1, e + 2)])

    def sashes(self, t: float, half: float, sill: float, arc: Section, back: float = 0.05) -> None:
        """Red frame and two panes, behind the wall."""
        whole = [(-half, sill), (half, sill), *((-u, z) for u, z in arc), *reversed(arc[:-1])]
        self.flat("wood", whole, t, -back)
        h, mid = half - 0.06, sill + 0.53 * (arc[-1][1] - sill)
        self.strip("glass", t - h, t + h, sill + 0.1, mid - 0.03, 0.02 - back)
        low = [(u * h / half, z - 0.06) for u, z in arc]
        self.flat("glass", [(-h, mid + 0.03), (h, mid + 0.03), *((-u, z) for u, z in low), *reversed(low[:-1])], t, 0.02 - back)  # noqa: E501  # fmt: skip

    # -- the ground floor

    def pillar(self, t: float, more: float, cut: bool = False) -> None:
        """A pilaster of both floors, with its bands, and the pedestal on the parapet."""

        def block(half: float, z0: float, z1: float, out: float, material: str = "stone") -> None:
            self.box(material, t - half, t if cut else t + half, -out - more, 0.0, z0, z1)

        for half, z0, z1, out in (
            (0.37, FOOT, 6.68, 0.38), (0.31, 6.68, 9.94, 0.27), (0.35, 7.01, 7.3, 0.33), (0.35, 7.63, 7.93, 0.33), (0.35, 8.25, 8.56, 0.33), (0.35, 8.88, 9.18, 0.33), (0.41, 9.96, 10.23, 0.39),  # noqa: E501
            (0.33, 11.0, 11.5, 0.35), (0.41, 11.5, 11.66, 0.44), (0.36, 11.66, 11.86, 0.33), (0.27, 11.86, 14.05, PILASTER), (0.37, 14.32, 14.43, 0.37),  # noqa: E501
            (0.27, 15.1, 15.9, PILASTER), (0.35, 15.9, 16.06, 0.33),
        ):  # fmt: skip
            block(half, z0, z1, out)
        if more:  # the long bands step forward only at the corner and round the middle bay
            for half, z0, z1, out in ((0.34, 10.23, 10.83, 0.3), (0.42, 10.86, 11.0, 0.66), (0.33, 14.43, 14.78, 0.3), (0.43, 14.97, 15.15, 0.7)):  # noqa: E501  # fmt: skip
                block(half, z0, z1, out)
        front = PILASTER + more
        for z0, z1, h0, h1 in ((14.08, 14.32, 0.27, 0.35),):
            q = [(-h0, z0), (0.0 if cut else h0, z0), (0.0 if cut else h1, z1), (-h1, z1)]
            self.on("shade", q, t, front + 0.06, front + 0.06)
        if not cut:
            self.strip("shade", t - 0.15, t + 0.15, 12.1, 13.85, front + 0.012)
            self.flat("stone", [(-0.11, 13.72), (0.0, 13.2), (0.11, 13.72), (0.0, 13.8)], t, front + 0.07)  # noqa: E501  # fmt: skip
            o = 0.27 + more
            v: list[Point] = [(t + a, -o + 0.02, 9.49 + b) for a, b in rect(0.16, -0.16, 0.16)]
            self.m.add("stone", [*v, (t, -o - 0.08, 9.49)], [(0, 2, 1), (0, 3, 2), *((k, (k + 1) % 4, 4) for k in range(4))])  # noqa: E501  # fmt: skip
            self.strip("shade", t - 0.13, t + 0.13, 15.42, 15.78, front + 0.012)

    def pair(self, t: float, x0: float, x1: float) -> None:
        """Two round-arched windows side by side on the ground floor."""
        arc, d = _arc(0.42, 0.42, 9.48, 3), 0.63
        for s, a, b in ((-1, x0, t), (1, t, x1)):
            c = t + s * d
            self.side(c, 0.42, a, b, 7.18, arc, 10.24, 0.16)
            self.archivolt(c, 0.42, 9.48, 0.2, 0.25)
            self.on("stone", [(-0.07, 9.86), (0.07, 9.86), (0.12, 10.2), (-0.12, 10.2)], c, 0.3)
            self.sashes(c, 0.42, 7.18, arc)
        for a, b in ((t - 1.33, t - d - 0.38), (t - 0.27, t + 0.27), (t + d + 0.38, t + 1.33)):
            self.band("stone", a, b, 9.26, 9.48, 0.26, 0.1)
        self.band("stone", x0, x1, 7.02, 7.18, 0.3)
        self.band("stone", x0, x1, FOOT, 7.02, 0.17)

    def door(self, t: float, half: float, spring: float, sill: float, width: float) -> None:
        """The leaves and the round light over them, behind the wall."""
        arc = _arc(half, half, spring, 5)
        self.archivolt(t, half, spring, width, 0.27, 7)
        whole = [(-half, sill), (half, sill), *((-u, z) for u, z in arc), *reversed(arc[:-1])]
        self.flat("wood", whole, t, -0.14)
        h = half - 0.07
        fan = [(u * h / half, z - 0.03) for u, z in arc]
        self.flat("glass", [*((-u, z) for u, z in fan), *reversed(fan[:-1])], t, -0.12)
        for s in (-1, 1):
            u = t + s * half * 0.45
            stuff, foot, head, out = ("glass", 1.0, 0.35, -0.12) if half > 0.6 else ("wood", 0.9, 0.3, -0.11)  # noqa: E501  # fmt: skip
            self.strip(stuff, u - half * 0.3, u + half * 0.3, sill + foot, spring - head, out)

    # -- the upper floor

    def upper(self, t: float, x0: float, x1: float) -> None:
        """A flat-arched window in its eared surround."""
        arc = _arc(0.49, 0.17, 13.83, 3)
        self.side(t, 0.49, x0, x1, 11.74, arc, 14.43, WALL)
        for s in (-1, 1):
            self.flat("stone", rect(0.07, 11.74, 13.62), t + s * 0.56, 0.2, 0.2)
            head = [(-0.79, 14.12), (-0.79, 13.6), (-0.49, 13.6), *arc, (0.0, 14.3)]
            self.on("stone", [(-s * u, z) for u, z in head], t, 0.2, 0.25)
            ring = [(0.15 * math.cos(math.pi * k / 3), 11.85 + 0.15 * math.sin(math.pi * k / 3)) for k in range(6)]  # noqa: E501  # fmt: skip
            self.flat("stone", ring, t + s * 0.76, 0.24)
        shield = [(-0.1, 14.08), (0.1, 14.08), (0.24, 14.45), (0.0, 14.68), (-0.24, 14.45)]
        self.on("stone", shield, t, 0.3, 0.4)
        self.sashes(t, 0.49, 11.74, arc)

    # -- the top

    def teeth(self, x0: float, x1: float, out: float) -> None:
        n = round((x1 - x0) / 0.24)
        w = (x1 - x0) / n
        for k in range(n):
            self.strip("stone", x0 + (k + 0.2) * w, x0 + (k + 0.8) * w, 14.8, 14.96, out)

    def balusters(self, x0: float, x1: float, n: int) -> None:
        self.band("stone", x0, x1, 15.1, 15.28, 0.15, 0.15)
        self.band("stone", x0, x1, 15.82, 16.02, 0.2, 0.2)
        for k in range(n):
            part = Model("baluster")
            part.turned("stone", [(0.05, 15.26), (0.1, 15.47), (0.055, 15.84)], 4)
            self.put_model(part, 0, (x0 + (k + 0.5) * (x1 - x0) / n, 0.0))

    def urn(self, t: float, top: float = 17.32, foot: float = 16.06, half: float = 0.25) -> None:
        part = Model("urn")
        base = [(half, foot), (half, top - 1.06), (0.16, top - 0.96)]
        part.tapered("stone", (0, 0), base)
        part.turned("stone", [(0.11, top - 0.98), (0.07, top - 0.9), (0.24, top - 0.68), (0.27, top - 0.56), (0.24, top - 0.45), (0.08, top - 0.28), (0.0, top)], 6)  # noqa: E501  # fmt: skip
        self.put_model(part, 0, (t, 0.0))

    def courses(self) -> None:
        """Everything that runs along the whole front."""
        for material, z0, z1, out in (
            ("stone", 10.24, 10.38, 0.3), ("stone", 10.38, 10.83, 0.2), ("shade", 10.83, 10.9, 0.44), ("shade", 10.9, 11.0, 0.56), ("stone", 11.0, 11.5, 0.24), ("stone", 11.5, 11.6, 0.3), ("stone", 11.6, 11.74, 0.34),  # noqa: E501
            ("stone", 14.43, 14.58, 0.22), ("stone", 14.58, 14.97, 0.16), ("stone", 14.97, 15.06, 0.55), ("shade", 15.06, 15.15, 0.62),  # noqa: E501
        ):  # fmt: skip
            self.course(material, z0, z1, out)


def _tyne() -> _Street:
    w = _Street("tyne", (-10.566, MITRE_A), (PARTY, 0.0))
    w.courses()
    for k, t in enumerate(TYNE):
        mid = k in (2, 3)
        w.pillar(t, 0.12 if mid else 0.0, cut=k == 5)
        if mid:
            w.urn(t, 17.54, 16.06, 0.27)
            w.on("shade", [(-0.3, 10.3), (0.3, 10.3), (0.33, 10.75), (-0.33, 10.75)], t, 0.55)
        else:
            w.urn(t)
    for a, b in itertools.pairwise(TYNE):
        c = (a + b) / 2
        if a == TYNE[2]:
            _middle(w, c)
            continue
        w.pair(c, a if a != TYNE[0] else -10.62, b)
        w.upper(c, a if a != TYNE[0] else -10.62, b)
        w.teeth(a + 0.34, b - (0.34 if b != PARTY else 0.0), 0.42)
        w.balusters(a + 0.27, b - 0.27, 11)
    return w


def _middle(w: _Street, c: float) -> None:
    """The bay with the side door, the three narrow windows and the round gable."""
    a, b = TYNE[2], TYNE[3]
    for z0, z1, out in ((10.24, 10.38, 0.42), (10.38, 10.83, 0.3), (10.83, 11.0, 0.68), (11.0, 11.08, 0.34), (11.4, 11.74, 0.44), (14.43, 14.58, 0.34), (14.58, 14.97, 0.28), (14.97, 15.06, 0.67), (15.06, 15.15, 0.74)):  # noqa: E501  # fmt: skip
        w.band("stone", a - 0.3, b + 0.3, z0, z1, out)
    w.teeth(a + 0.3, b - 0.3, 0.54)
    # the ground floor: the door between two pillars, with a slit window on each side
    arc = _arc(0.5, 0.5, 8.96, 4)
    w.side(c, 0.5, c - 0.63, c + 0.63, 6.25, arc, 10.24, 0.24, 0.4)
    w.door(c, 0.5, 8.96, 6.25, 0.2)
    w.on("stone", [(-0.12, 9.43), (0.12, 9.43), (0.2, 10.0), (-0.2, 10.0)], c, 0.36)
    w.band("stone", c - 0.5, c + 0.5, FOOT, 6.25, 0.3)
    for s in (-1, 1):
        for half, z0, z1, out in ((0.28, FOOT, 6.68, 0.42), (0.22, 6.68, 10.04, 0.34), (0.29, 10.0, 10.24, 0.42), (0.27, 8.9, 9.08, 0.42)):  # noqa: E501  # fmt: skip
            w.band("stone", c + s * 0.86 - half, c + s * 0.86 + half, z0, z1, out, 0.1)
        x = c + s * 1.33
        for z0, z1 in ((FOOT, 7.2), (8.72, 9.14), (9.85, 10.24)):
            w.band("stone", x - 0.26, x + 0.26, z0, z1, 0.24)
        for u in (-0.2, 0.2):
            w.band("stone", x + u - 0.06, x + u + 0.06, 7.2, 9.85, 0.24)
        w.strip("glass", x - 0.15, x + 0.15, 7.1, 9.9, -0.05)
    # the upper floor
    top = _arc(0.36, 0.36, 13.56, 3)
    for k in (-1, 0, 1):
        x = c + 1.07 * k
        w.side(x, 0.36, x - 0.535 if k > -1 else a, x + 0.535 if k < 1 else b, 11.74, top, 14.43, 0.22, 0.4)  # noqa: E501  # fmt: skip
        w.archivolt(x, 0.36, 13.56, 0.17, 0.3)
        w.sashes(x, 0.36, 11.74, top, -0.03)
        w.on("stone", [(-0.1, 13.9), (0.1, 13.9), (0.16, 14.43), (-0.16, 14.43)], x, 0.42)
        w.strip("shade", x - 0.34, x + 0.34, 11.1, 11.38, 0.25)
        for j in range(5):
            u = x + (j - 2) * 0.13
            w.flat("stone", [(u - x, 11.08), (u - x + 0.045, 11.2), (u - x, 11.4), (u - x - 0.045, 11.2)], x, 0.32)  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        w.band("stone", c + s * 0.535 - 0.24, c + s * 0.535 + 0.24, 13.42, 13.56, 0.34, 0.1)
    # the gable: a wall with a round top, its deep hood and the shield
    face = [(-1.5 + 0.0, 16.6), *[(1.5 * u / 1.68, z - 0.16) for u, z in _arc(1.68, 0.88, 17.07, 5)]]  # noqa: E501  # fmt: skip
    for s in (-1, 1):
        w.on("stone", [(-s * u, z) for u, z in [(0.0, 15.1), (-1.67, 15.1), (-1.67, 16.3), *face]], c, 0.2, 0.5)  # noqa: E501  # fmt: skip
    hood = _arc(1.68, 0.88, 17.07, 6)
    line = [*hood, *((-u, z) for u, z in reversed(hood[:-1]))]
    v: list[Point] = [(c + u * f, y, z - d) for u, z in line for f, d, y in ((0.97, 0.17, 0.45), (0.97, 0.17, -0.38), (1.0, 0.0, -0.38), (1.0, 0.0, 0.45))]  # noqa: E501  # fmt: skip
    tris: list[tuple[int, int, int]] = [(0, 1, 2), (0, 2, 3)]
    for k in range(len(line) - 1):
        p, q = 4 * k, 4 * k + 4
        for i in range(4):
            j = (i + 1) % 4
            tris += [(p + i, q + i, q + j), (p + i, q + j, p + j)]
    e = 4 * len(line) - 4
    w.m.add("stone", v, [*tris, (e, e + 2, e + 1), (e, e + 3, e + 2)])
    w.on("stone", [(-0.12, 16.95), (0.12, 16.95), (0.3, 17.5), (0.16, 18.0), (-0.16, 18.0), (-0.3, 17.5)], c, 0.44, 0.84)  # noqa: E501  # fmt: skip
    w.on("stone", [(-0.15, 17.98), (0.15, 17.98), (0.24, 18.36), (-0.24, 18.36)], c, 0.46, 0.86)


def _corner() -> _Street:
    """The narrow front across the corner, with the main door and its lamp."""
    w = _Street("corner", (-3.053, MITRE_B), (0.6305, MITRE_A))
    w.courses()
    a, b = CUT
    c = (a + b) / 2
    for t in CUT:
        w.pillar(t, 0.03)
        w.urn(t)
    arc = _arc(0.88, 0.88, 9.1, 6)
    w.side(c, 0.88, -3.12, 0.69, 6.3, arc, 10.24, 0.16)
    w.door(c, 0.88, 9.1, 6.3, 0.18)
    w.band("stone", c - 0.88, c + 0.88, FOOT, 6.3, 0.25)
    for s in (-1, 1):
        w.band("stone", c + s * 1.0 - 0.13, c + s * 1.0 + 0.13, 8.95, 9.1, 0.3, 0.1)
        w.band("wood", c + s * 0.84 - 0.03, c + s * 0.84 + 0.03, 6.3, 8.85, 0.12, 0.1)
    w.band("wood", c - 0.88, c + 0.88, 8.85, 9.08, 0.0, 0.2)
    w.upper(c, -3.12, 0.69)
    w.teeth(a + 0.34, b - 0.34, 0.42)
    w.course("stone", 15.1, 15.86, 0.12, 0.2)
    w.course("stone", 15.86, 16.04, 0.24, 0.2)
    w.strip("shade", c - 0.92, c + 0.92, 15.4, 15.72, 0.135)
    for s in (-1, 1):
        side = [(0.0, 16.02), (-0.62, 16.02), (-0.62, 16.16), (-0.4, 16.42), (-0.33, 16.5), (-0.2, 16.68), (0.0, 16.76)]  # noqa: E501  # fmt: skip
        w.on("stone", [(-s * u, z) for u, z in side], c, 0.14, 0.24)
        w.flat("stone", [(-0.12, 16.02), (0.12, 16.02), (0.1, 16.2), (-0.1, 16.2)], c + s * 0.78, 0.12)  # noqa: E501  # fmt: skip
    lamp = Model("lamp")
    lamp.turned("iron", [(0.05, 9.52), (0.17, 9.64), (0.27, 10.24)], 6)
    lamp.turned("iron", [(0.38, 10.24), (0.16, 10.56), (0.1, 10.8), (0.0, 11.05)], 6)
    w.put_model(lamp, 0, (c, -1.53))
    for s in (-1, 1):
        w.m.rod("iron", (c + s * 0.95, -0.16, 10.0), (c + s * 0.25, -1.45, 10.22), 0.02, 0.02, 4)
    return w


def _harbour() -> _Street:
    w = _Street("harbour", (-16.85, 0.0), (0.608, MITRE_B))
    w.courses()
    for t in HARBOUR_ST:
        w.pillar(t, 0.0)
        w.urn(t)
    for k, (a, b) in enumerate(itertools.pairwise(HARBOUR_ST)):
        c = (a + b) / 2
        x0, x1 = (-16.85 if k == 0 else a), (0.67 if k == 4 else b)
        w.upper(c, x0, x1)
        w.teeth(a + 0.34, b - 0.34, 0.42)
        w.balusters(a + 0.27, b - 0.27, 11)
        if k != 2:
            w.pair(c, x0, x1)
            continue
        arc = _arc(0.5, 0.5, 8.96, 4)
        w.side(c, 0.5, a, b, 6.05, arc, 10.24, 0.16)
        w.door(c, 0.5, 8.96, 6.05, 0.2)
        w.band("stone", a, b, FOOT, 6.05, 0.2)
        w.on("stone", [(-0.08, 9.43), (0.08, 9.43), (0.14, 9.9), (-0.14, 9.9)], c, 0.33)
        for s in (-1, 1):
            w.band("stone", c + s * 0.85 - 0.35, c + s * 0.85 + 0.35, 8.85, 9.02, 0.24, 0.1)
    return w


# -- the roofs and the plain walls

Line = tuple[float, float, float]


def _cut(plan: Section, line: Line) -> Section:
    """The part of a convex plan where a*x + b*y + c is not below 0."""
    a, b, c = line
    out: Section = []
    for p, q in zip(plan, [*plan[1:], plan[0]], strict=True):
        u, v = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if u >= 0:
            out.append(p)
        if (u > 1e-9 and v < -1e-9) or (u < -1e-9 and v > 1e-9):
            f = u / (u - v)
            out.append((p[0] + f * (q[0] - p[0]), p[1] + f * (q[1] - p[1])))
    return out


def _roof(w: Boarded, material: str, plan: Section, planes: list[Plane], z0: float) -> None:
    """A solid on a convex plan under the lowest of some planes z = a*x + b*y + c."""
    points: dict[str, Point] = {}
    names: list[str] = []
    for i, (a, b, c) in enumerate(planes):
        piece = plan
        for j, (d, e, f) in enumerate(planes):
            if j != i and piece:
                piece = _cut(piece, (d - a, e - b, f - c))
        keys: list[str] = []
        for x, y in piece:
            x, y = round(x, 3) + 0.0, round(y, 3) + 0.0
            key = next((k for k, p in points.items() if math.hypot(p[0] - x, p[1] - y) < 0.01), f"{x}_{y}")  # noqa: E501  # fmt: skip
            points.setdefault(key, (x, y, a * x + b * y + c))
            if key not in keys:
                keys.append(key)
        names += [f"{keys[0]} {p} {q}" for p, q in itertools.pairwise(keys[1:])]
    w.mesh(material, (points, ",".join(names)), z0)


SQUARE: Section = [(-20.0, -20.0), (20.0, -20.0), (20.0, 20.0), (-20.0, 20.0)]


def _edge(origin: tuple[float, float], turn: float, out: float) -> Line:
    """Keeps what lies behind a front, ``out`` in front of its line."""
    nx, ny = math.sin(math.radians(turn)), -math.cos(math.radians(turn))
    return (-nx, -ny, nx * origin[0] + ny * origin[1] + out)


def _body(w: Boarded) -> None:
    fronts = ((0.0, TYNE_Y), 0.0), (CORNER, CORNER_TURN), (HARBOUR, HARBOUR_TURN)

    def plan(out: float, *more: Line) -> Section:
        p = SQUARE
        for line in (*(_edge(o, t, out) for o, t in fronts), *more):
            p = _cut(p, line)
        return p

    u = (math.cos(math.radians(HARBOUR_TURN)), math.sin(math.radians(HARBOUR_TURN)))
    end: Line = (*u, 16.85 - u[0] * HARBOUR[0] - u[1] * HARBOUR[1])
    east, south = (-1.0, 0.0, PARTY), (0.0, -1.0, 0.6)
    yard: Line = (-1.0, 0.0, 0.7)
    outer: list[Plane] = [(0.0, 0.487, 18.12), (0.405, -0.29, 18.29), (0.31, 0.157, 19.08)]
    for limits, planes in (
        ((east, south), [*outer, (0.0, -0.482, 14.89), (-0.492, 0.0, 18.05)]),
        ((end, yard), [*outer, (-0.371, 0.273, 14.84), (-0.373, -0.441, 18.37), (-1.3, 0.0, 15.35)]),  # noqa: E501
    ):  # fmt: skip
        w.upright("plain", plan(-0.2, *limits), FOOT, 14.8)
        w.upright("roof", plan(-0.2, *limits), 14.8, 14.86)
        _roof(w, "roof", plan(-0.45, *limits), planes, 14.5)
    w.box("plain", 3.35, 4.3, -0.3, 0.75, 14.5, 16.65)
    # the lower roofs round the yard
    _roof(w, "roof", [(0.6, 0.5), (6.95, 0.5), (6.95, 8.35), (0.6, 8.35)], [(-0.135, 0.0, 11.89)], FOOT)  # noqa: E501  # fmt: skip
    w.box("plain", 2.6, 4.95, 2.7, 5.9, 11.0, 12.7)
    w.box("glass", 2.7, 4.85, 2.8, 5.8, 12.7, 12.83)
    low = SQUARE
    for line in (_edge(HARBOUR, HARBOUR_TURN, 0.0), (-end[0], -end[1], -end[2]), (0.0, 1.0, -8.0), (0.0, -1.0, 14.3), (-1.0, 0.0, 6.95)):  # noqa: E501  # fmt: skip
        low = _cut(low, line)
    _roof(w, "plain", low, [(0.0, -0.171, 11.72)], FOOT)
    _roof(w, "roof", [(x, y) for x, y in _cut(low, _edge(HARBOUR, HARBOUR_TURN, -0.25))], [(0.0, -0.171, 11.77)], 9.0)  # noqa: E501  # fmt: skip
    w.box("plain", 3.6, 6.95, 14.2, 15.2, FOOT, 8.8)
    w.box("plain", 6.75, PARTY, 0.5, 14.9, FOOT, 11.42)  # the wall to the next building


def build() -> Model:
    w = Boarded("criterion_hotel_oamaru")
    _body(w)
    w.put(_tyne(), 0.0, (0.0, TYNE_Y))
    w.put(_corner(), CORNER_TURN, CORNER)
    w.put(_harbour(), HARBOUR_TURN, HARBOUR)
    return w.m.placed(TURN, CENTRE, DATUM)
