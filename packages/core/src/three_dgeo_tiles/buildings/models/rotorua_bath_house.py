# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Bath House, Rotorua (B. S. Corlett and A. S. Wohlmann, 1906 to 1908), now the Rotorua Museum.
The record beside this file (``rotorua_bath_house.json``) gives the sources, the rights and the
position.

The building is shown as it stood from 2011, when its last wing was finished, until the
strengthening work of 2024 to 2026.

Built in the building's own axes: x runs along the front, to the right (south) as seen from the
garden, from the middle of the tall block. y runs back from the garden (east). Heights are those of
the LiDAR until the last step.

**Measured** in open LiDAR (2018 to 2022): every roof, the turrets, the viewing platforms and the
verandah roofs, for each half of the building by itself.

**Measured in photographs** (2007 to 2016), with their cameras worked out from LiDAR: the walls,
windows, doors, dormers, timbers, balcony and verandah posts of the front, of the south end and of
the south half of the back, and the shape of the turrets.

**Taken by likeness:** the north end, as the mirror of the south end, and the north half of the
back, as the mirror of the south half.

**Not seen in any open photograph:** the back walls of the links behind their verandahs.

**Simplified or left out:** the carving of the gable boards, the small curved timbers, the rings of
the upper lattice (drawn as crosses), the bars and colours of the small panes, the ridge tiles, the
drain pipes, lamps and signs.
"""

from __future__ import annotations

import math
from collections.abc import Sequence
from dataclasses import dataclass

from three_dgeo_tiles.buildings.models.mesh import Model, Point, Solid
from three_dgeo_tiles.buildings.models.walls import Front, Section, rect

#: The paving in front of the entrance, which is height 0 in the finished model. The ground at the
#: back is 2 to 3 m lower.
DATUM = 284.75
FOOT = 280.9
#: The way the front runs (degrees from east, anticlockwise).
TURN = -91.67

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "render": ("#e6d5a0", 0.9),
    "timber": ("#3a2a25", 0.7),
    "tile": ("#c4573a", 0.8),
    "white": ("#d9e3dc", 0.6),
    "lead": ("#73777a", 0.6),
    "iron": ("#8d9090", 0.55),
    "door": ("#1f5a45", 0.6),
    "pane": ("#aeb59c", 0.4),
    "glass": ("#2b363c", 0.2),
}

#: Top of the plastered base, and the two rails that run round the walls above it.
BASE, RAIL_1, RAIL_2, EAVE = 286.9, 288.7, 290.4, 291.6
#: The tall block: half its width, its front and back walls, ridge, and the ridge that crosses it.
HALL, HALL_Y, HALL_TOP, CROSS_Y, CROSS_TOP = 7.4, 12.6, 305.8, 1.25, 304.17
#: The front and back walls of the links, and their two ridges.
LINK_FRONT, LINK_BACK, LINK_TOP = -10.64, 7.35, 295.17
#: Half a gable's width at its walls and at the edge of its roof, its front and back walls, ridge.
GABLE, GABLE_EDGE, GABLE_FRONT, GABLE_BACK, GABLE_TOP = 3.15, 3.75, -19.7, 12.3, 295.0


@dataclass(frozen=True)
class _Wing:
    """What differs between the two halves of the building. Distances are from the middle."""

    gables: tuple[float, float]
    ridges: tuple[float, float]
    top: float
    end: float
    turrets_x: tuple[float, float]
    turrets_y: tuple[float, float]
    deck: float
    back_turrets: float
    end_turret: float
    porch_roof: float


SOUTH = _Wing((27.1, 36.2), (-6.66, 3.47), 296.37, 50.6, (28.5, 34.9), (-6.42, 3.15), 296.8, 10.1, 45.6, 289.7)  # noqa: E501  # fmt: skip
NORTH = _Wing(
    (27.1, 36.2), (-6.1, 2.76), 296.12, 50.6, (28.6, 35.1), (-5.7, 2.1), 297.0, 8.5, 45.9, 290.3
)


class _House(Front):
    """Adds the parts of this building. Every piece of a wall stands on its line y = 0."""

    def flat(self, material: str, section: Section, at: float, out: float) -> None:
        """A thin board or pane on a wall, ``out`` in front of it. Only its face is seen, so its
        edges run back to one point inside the wall. ``section`` is convex and anticlockwise."""
        n = len(section)
        u, z = sum(p[0] for p in section) / n, sum(p[1] for p in section) / n
        v: list[Point] = [(at + a, -out, b) for a, b in section] + [(at + u, 0.9, z)]
        tris = [(0, k, k + 1) for k in range(1, n - 1)]
        self.m.add(material, v, [*tris, *(((k + 1) % n, k, n) for k in range(n))])

    def thin(self, material: str, at: tuple[float, float], z0: float, z1: float, wide: float) -> None:  # noqa: E501  # fmt: skip
        """A very thin upright, of four triangles: an edge at its foot and one across its top."""
        (x, y), h = at, wide / 2
        v: list[Point] = [(x - h, y - h, z0), (x + h, y + h, z0), (x - h, y + h, z1), (x + h, y - h, z1)]  # noqa: E501  # fmt: skip
        self.m.add(material, v, [(0, 1, 3), (1, 0, 2), (2, 3, 1), (3, 2, 0)], 1.0)

    def bar(self, x: float, z0: float, z1: float, out: float = 0.06, half: float = 0.1) -> None:
        """An upright timber."""
        self.flat("timber", rect(half, z0, z1), x, out)

    def rail(self, x0: float, x1: float, z: float, out: float = 0.07, half: float = 0.09) -> None:
        self.flat("timber", rect((x1 - x0) / 2, z - half, z + half), (x0 + x1) / 2, out)

    def studs(self, x0: float, x1: float, z0: float, z1: float, bars: int, windows: Sequence[float] = ()) -> None:  # noqa: E501  # fmt: skip
        """Upright timbers at even distances, the first and last at the ends, but none across
        ``windows``."""
        for k in range(bars + 1):
            x = x0 + 0.1 + (x1 - x0 - 0.2) * k / bars
            if all(abs(x - w) > 0.55 for w in windows):
                self.bar(x, z0, z1)

    def lattice(self, x0: float, x1: float, z0: float, z1: float, cells: int) -> None:
        """Crossed timbers between two rails."""
        w, t = (x1 - x0) / cells, 0.11
        for k in range(cells):
            a, b = x0 + k * w, x0 + (k + 1) * w
            self.flat("timber", [(a, z0), (a + t, z0), (b, z1), (b - t, z1)], 0.0, 0.055)
            self.flat("timber", [(b - t, z0), (b, z0), (a + t, z1), (a, z1)], 0.0, 0.045)
        self.rail(x0, x1, z0)
        self.rail(x0, x1, z1)

    def window(self, x: float, half: float, z0: float, z1: float, split: float, lights: int = 2) -> None:  # type: ignore[override]  # noqa: E501  # fmt: skip
        """Tall panes under small ones, in a white frame, with timbers between the lights."""
        self.flat("white", rect(half, z0, z1), x, 0.075)
        self.flat("glass", rect(half - 0.08, z0 + 0.08, split - 0.05), x, 0.09)
        self.flat("pane", rect(half - 0.08, split + 0.05, z1 - 0.07), x, 0.09)
        for k in range(1, lights):
            self.bar(x - half + 2 * half * k / lights, z0, z1, 0.11, 0.06)

    def finial(self, x: float, y: float, z: float, tall: float, r: float = 0.1) -> None:
        self.m.solids += _moved(_spike(tall, r), x, y, z)

    def gable(self, half: float, edge: float, top: float, out: float, plain: bool, slope: float) -> None:  # noqa: E501  # fmt: skip
        """The end of a roof: its wall over the eaves, the roof standing ``out`` in front, the
        boards on its edge and the timbers."""
        low, at = top - slope * edge, top - slope * half
        wall: Section = [(half, at - 0.75), (half, at - 0.1), (0, top - 0.25), (-half, at - 0.1), (-half, at - 0.75)]  # noqa: E501  # fmt: skip
        self.flat("render", wall, 0.0, 0.0)
        self.m.prism("tile", _tent(half, at, top, 0.2), "y", -out, 0.35)
        self.m.prism("timber", _tent(edge, low - 0.06, top - 0.06, 0.4 if plain else 0.6), "y", -out + 0.02, -out + 0.14)  # noqa: E501  # fmt: skip
        self.finial(0.0, -out + 0.12, top - 0.2, 1.15 if edge < 5 else 1.5)
        self.rail(0.15 - half, half - 0.15, at - 0.1, 0.12, 0.13)
        z = at + (0.7 if edge < 5 else 1.35)
        self.rail(-(top - z) / slope + 0.2, (top - z) / slope - 0.2, z, 0.06, 0.07)
        n = 5 if edge > 5 else 2 if plain else 3
        for k in range(-n, n + 1):
            x = k * half / (n + 0.8)
            self.bar(x, at, top - slope * (abs(x) + 0.1) - 0.3, 0.05, 0.08)

    def brackets_under(self, z: float) -> None:
        """The brackets that carry the tall block's gable, which stands out from its wall."""
        for k in range(6):
            x = -HALL + 0.3 + (2 * HALL - 0.6) * k / 5
            self.m.prism("timber", [(0.0, z), (-0.35, z), (0.0, z - 0.75)], "x", x - 0.08, x + 0.08)

    def dormer(self, x: float, sill: float, top: float, half: float, back: float, lights: int = 2) -> None:  # noqa: E501  # fmt: skip
        """A window that breaks through the edge of the roof under a small gable of its own."""
        wide = half + 0.42
        low = top - 1.15 * wide
        self.flat("render", rect(half, sill - 0.05, low + 0.1), x, 0.02)
        self.window(x, half - 0.06, sill + 0.05, low + 0.04, low - 0.6, lights)
        self.peak(x, wide, low, top, -0.42, back)
        self.flat("render", [(-half * 0.6, low + 0.12), (half * 0.6, low + 0.12), (0, low + 0.12 + half * 0.7)], x, 0.5)  # noqa: E501  # fmt: skip
        self.finial(x, -0.45, top - 0.1, 0.7, 0.09)

    def peak(self, x: float, half: float, low: float, top: float, front: float, back: float) -> None:  # noqa: E501  # fmt: skip
        """A small tiled gable roof with a dark board across its front."""
        self.m.prism("tile", [(x - half, low), (x + half, low), (x, top)], "y", front, back)
        self.m.prism("timber", [(x - half - 0.03, low - 0.06), (x + half + 0.03, low - 0.06), (x, top - 0.02)], "y", front - 0.06, front + 0.1)  # noqa: E501  # fmt: skip

    def eaves(self, x0: float, x1: float, gaps: list[tuple[float, float]], high: float, low: float, out: float) -> None:  # noqa: E501  # fmt: skip
        """The edge of a roof in front of a wall, which stops on both sides of each dormer.
        ``high`` is the height of the roof over the wall, ``low`` that of its edge."""
        ends = [x0, *(v for a, b in gaps for v in (a - b, a + b)), x1]
        for a, b in zip(ends[::2], ends[1::2], strict=True):
            self.m.prism("tile", [(0.05, high), (-out, low), (-out, low - 0.16), (0.05, high - 0.35)], "x", a, b)  # noqa: E501  # fmt: skip

    def turret(self, x: float, y: float, ridge: float) -> None:
        """A small eight-sided ventilator astride a ridge."""
        t = _House("turret")
        m = t.m
        m.tapered("tile", (0, 0), [(0.98, ridge - 1.1), (0.7, ridge + 0.62)], 8)
        m.turned("timber", [(0.82, ridge + 0.58), (0.0, ridge + 0.95)], 8)
        m.tapered("timber", (0, 0), [(0.2, ridge + 0.82), (0.2, ridge + 1.95)], 3)
        for k in range(8):
            a = math.pi / 4 * (k + 0.5)
            at = (0.7 * math.cos(a), 0.7 * math.sin(a))
            t.thin("timber", at, ridge + 0.65, ridge + 1.95, 0.11)
        m.turned("timber", [(0.93, ridge + 1.76), (0.0, ridge + 2.3)], 8)
        m.turned("tile", [(0.55, ridge + 1.98), (0.0, ridge + 3.35)], 8)
        t.thin("timber", (0.0, 0.0), ridge + 3.1, ridge + 3.7, 0.12)
        t.m.prism("timber", [(-0.07, ridge + 3.42), (0.07, ridge + 3.42), (0, ridge + 3.56)], "y", -0.17, 0.17)  # noqa: E501  # fmt: skip
        self.put(t, 0.0, (x, y))

    def pavilion(self, x: float, y: float, deck: float) -> None:
        """One of the four open turrets on the corners of a viewing platform."""
        p = _House("pavilion")
        p.m.tapered("tile", (0, 0), [(1.55, deck - 1.7), (0.78, deck + 0.05)])
        p.box("timber", -0.68, 0.68, -0.68, 0.68, deck, deck + 0.25)
        for u, v in ((-1.0, -1.0), (1.0, -1.0), (1.0, 1.0), (-1.0, 1.0)):
            p.m.tapered("timber", (0.54 * u, 0.54 * v), [(0.08, deck), (0.07, deck + 2.4)])
        _crossed(p, 0.76, deck + 2.15, deck + 3.4, 0.82)
        for u, v in ((0.0, -0.84), (0.84, 0.0), (0.0, 0.84), (-0.84, 0.0)):
            p.finial(u, v, deck + 3.3, 0.45, 0.07)
        for s in (-0.56, 0.56):
            rail: Section = [(s - 0.06, deck + 0.85), (s + 0.06, deck + 0.85), (s, deck + 0.98)]
            p.m.prism("timber", rail, "x", -0.6, 0.6)
            p.m.prism("timber", rail, "y", -0.6, 0.6)
        p.m.turned("tile", [(0.75, deck + 2.3), (0.66, deck + 3.4), (0.0, deck + 4.05)], 6)
        p.finial(0.0, 0.0, deck + 3.95, 0.5, 0.09)
        self.put(p, 0.0, (x, y))

    def post(self, x: float, y: float, z0: float, z1: float, along: str) -> None:
        """A white verandah post with its two brackets, which reach ``along`` x or y."""
        self.m.tapered("white", (x, y), [(0.05, z0), (0.045, z1)], 3)
        c, at = (x, y) if along == "x" else (y, x)
        self.m.prism("white", [(c - 0.85, z1), (c + 0.85, z1), (c, z1 - 0.95)], "y" if along == "x" else "x", at - 0.03, at + 0.03)  # noqa: E501  # fmt: skip


def _tent(edge: float, low: float, top: float, thick: float) -> Section:
    """The section of a sloping roof with two sides, open below."""
    return [(0.0, top - thick), (-edge, low - thick), (-edge, low), (0.0, top), (edge, low), (edge, low - thick)]  # noqa: E501  # fmt: skip


def _crossed(w: _House, half: float, low: float, top: float, reach: float) -> None:
    """Two small tiled roofs that cross, with a dark board at each of their four ends."""
    for axis in ("x", "y"):
        w.m.prism("tile", [(-half, low), (half, low), (0.0, top)], axis, -reach, reach)
        w.m.prism("timber", [(-half, low - 0.07), (half, low - 0.07), (0.0, top - 0.07)], axis, -reach - 0.06, reach + 0.06)  # noqa: E501  # fmt: skip


def _spike(tall: float, r: float) -> Model:
    """A turned wooden point."""
    m = Model("spike")
    if tall < 0.9:
        _tetra(m, r, tall)
    else:
        m.turned("timber", [(r, 0.0), (r * 1.3, tall * 0.55), (0.0, tall)], 3)
    return m


def _tetra(m: Model, r: float, tall: float) -> None:
    ring = [2 * math.pi * k / 3 for k in range(3)]
    v: list[Point] = [(1.4 * r * math.cos(a), 1.4 * r * math.sin(a), 0.0) for a in ring]
    m.add("timber", [*v, (0.0, 0.0, tall)], [(0, 2, 1), (0, 1, 3), (1, 2, 3), (2, 0, 3)])


def _moved(model: Model, x: float, y: float, z: float) -> list[Solid]:
    return model.placed(0, (-x, -y), -z).solids


def _mirrored(model: Model) -> Model:
    """The model seen in a mirror that stands across the front."""
    out = Model(model.name)
    for s in model.solids:
        v = s.vertices.copy()
        v[:, 0] = -v[:, 0] + 0.0
        out.solids.append(Solid(s.material, v, s.triangles[:, ::-1].copy(), s.smooth_deg))
    return out


def _steps(w: Front, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """Steps that go down from ``y0``, height ``z0``, to ``y1``, height ``z1``."""
    n = 6
    foot = z1 - 0.8
    flight: Section = [(y0, foot), (y0, z0)]
    for k in range(n):
        y, z = y0 + (y1 - y0) * (k + 1) / n, z0 - (z0 - z1) * (k + 1) / n
        flight += [(y, flight[-1][1]), (y, z)]
    w.m.prism("timber", [*flight[:-1], (y1, foot)], "x", x0, x1)
    d = math.copysign(0.1, y1 - y0)
    for x in (x0 - 0.05, x1 + 0.05):
        w.m.prism("white", [(y0, z0 + 0.8), (y0, z0 + 0.95), (y1, z1 + 0.95), (y1, z1 + 0.8)], "x", x - 0.05, x + 0.05)  # noqa: E501  # fmt: skip
        w.m.tapered("white", (x, y1 + d), [(0.09, z1 - 0.4), (0.09, z1 + 1.15)], 3)


def _hall_front(back: bool) -> _House:
    """The gable of the tall block, with its bay window. At the back there are more windows under
    those of the bay, and plain timbers in place of the crossed ones."""
    w = _House("hall front")
    low = HALL_TOP - 1.11 * HALL
    w.gable(HALL, 8.95, HALL_TOP, 1.05, back, 1.11)
    w.rail(-6.95, 6.95, low + 0.12, 0.35, 0.2)
    w.rail(-4.2, 4.2, 301.0, 0.14, 0.13)
    w.window(0.0, 1.57, 298.95, 300.35, 299.75, 4)
    w.brackets_under(low)
    foot = FOOT if back else 289.0
    for s in (-1, 1):
        x0, x1 = (-HALL, -3.45) if s < 0 else (3.45, HALL)
        w.studs(x0, x1, BASE if back else 291.1, 297.4, 4)
        if back:
            for z in (BASE, 288.5, 290.2, 292.0, 293.8, 295.6):
                w.rail(x0, x1, z)
        else:
            w.lattice(x0, x1, 295.05, 296.6, 3)
            w.lattice(x0, x1, 289.75, 291.1, 3)
            w.rail(x0, x1, 292.9)
            w.window(4.85 * s, 0.72, 291.25, 294.95, 293.35)
    plan: Section = [(-3.4, 0.2), (-3.4, 0.0), (-2.4, -2.0), (2.4, -2.0), (3.4, 0.0), (3.4, 0.2)]
    w.upright("render", plan, foot, 296.0)
    side = math.hypot(1.0, 2.0)
    turn = math.degrees(math.atan2(2, 1))
    for angle, at, half in ((0.0, (0.0, -2.0), 2.4), (-turn, (-2.9, -1.0), side / 2), (turn, (2.9, -1.0), side / 2)):  # noqa: E501  # fmt: skip
        f = _House("face")
        n = 5 if angle == 0 else 2
        f.window(0.0, half - 0.12, 290.6, 294.9, 293.2, n)
        f.rail(-half, half, 294.05, 0.13, 0.05)
        f.rail(-half, half, 295.05, 0.12, 0.1)
        f.band("timber", -half - 0.08, half + 0.08, 295.8, 296.5, 0.25, 0.0)
        for k in range(n + 1):
            f.bar(-half + (k + 0.5) * 2 * half / (n + 1), 295.1, 295.85, 0.16, 0.08)
        for x in (0.06 - half, half - 0.06):
            f.bar(x, max(foot, BASE), 295.0, 0.14, 0.09)
        f.rail(-half, half, 290.45, 0.12, 0.1)
        if back:
            f.window(0.0, half - 0.12, 287.4, 289.7, 289.0, n)
            f.rail(-half, half, BASE)
        w.put(f, angle, at)
    return w


def _balcony(w: _House) -> None:
    """The balcony over the entrance, on its four columns, and the doors behind them."""
    y, back = -16.5, -HALL_Y
    w.box("timber", -4.1, 4.1, y, back, 288.85, 289.7)
    w.box("timber", -4.2, 4.2, y - 0.1, back, 289.55, 289.75)
    w.box("timber", -4.1, 4.1, y - 0.02, y + 0.12, 290.3, 290.5)
    for s in (-1, 1):
        w.box("timber", 4.1 * s - 0.07, 4.1 * s + 0.07, y, back, 290.3, 290.5)
        w.box("timber", 4.1 * s - 0.12, 4.1 * s + 0.12, y - 0.07, y + 0.17, 289.7, 290.85)
        for k in range(1, 4):
            w.thin("timber", (4.1 * s, y + 0.97 * k), 289.7, 290.35, 0.12)
    for k in range(1, 9):
        x = -4.1 + 8.2 * k / 9
        w.thin("timber", (x, y + 0.05), 289.7, 290.35, 0.12)
    for x in (-3.35, -1.4, 1.4, 3.35):
        at = (x, y + 0.55)
        w.m.tapered("timber", at, [(0.36, DATUM - 0.3), (0.36, 285.85), (0.22, 286.1)])
        w.m.tapered("timber", at, [(0.2, 286.0), (0.18, 287.95), (0.32, 288.3)], 8)
        w.m.prism("timber", [(x - 0.75, 288.9), (x + 0.75, 288.9), (x, 288.1)], "y", y + 0.4, y + 0.7)  # noqa: E501  # fmt: skip


def _hall(w: _House) -> None:
    """The tall block: walls, the two roofs that cross, its gables and the flèche."""
    w.box("render", -HALL, HALL, -HALL_Y, HALL_Y, FOOT, HALL_TOP - 1.11 * HALL - 0.15)
    w.box("render", -HALL - 0.12, HALL + 0.12, -HALL_Y - 0.12, HALL_Y + 0.12, FOOT, 286.6)
    k = HALL_TOP - 1.11 * HALL
    w.m.prism("tile", [(0.0, HALL_TOP), (HALL, k), (HALL, 296.2), (-HALL, 296.2), (-HALL, k)], "y", 0.3 - HALL_Y, HALL_Y - 0.3)  # noqa: E501  # fmt: skip
    low = CROSS_TOP - 1.09 * 6.6
    w.m.prism("tile", [(CROSS_Y - 6.6, low), (CROSS_Y + 6.6, low), (CROSS_Y, CROSS_TOP)], "x", 0.3 - HALL, HALL - 0.3)  # noqa: E501  # fmt: skip
    for side, s in ((-90.0, -1), (90.0, 1)):
        g = _House("cross gable")
        g.gable(5.9, 6.6, CROSS_TOP, 1.1, False, 1.09)
        g.rail(-3.0, 3.0, 300.4, 0.12, 0.12)
        g.window(0.0, 0.8, 298.7, 300.2, 299.6)
        w.put(g, side, (HALL * s, CROSS_Y))
        f = _House("side")
        f.studs(-HALL_Y, HALL_Y, 291.5, 297.4, 15)
        f.rail(-HALL_Y, HALL_Y, 293.1)
        f.rail(-HALL_Y, HALL_Y, 295.0)
        f.rail(-HALL_Y, HALL_Y, 296.5)
        f.bar(s * (HALL_Y - 0.1), BASE, 291.5)
        f.bar(s * (HALL_Y - 1.2), BASE, 291.5)
        f.eaves(-HALL_Y - 1.03, HALL_Y + 1.03, [], k, 296.35, 1.5)
        w.put(f, side, (HALL * s, 0.0))
    w.put(_hall_front(False), 0.0, (0.0, -HALL_Y))
    w.put(_hall_front(True), 180.0, (0.0, HALL_Y))
    _balcony(w)
    d = _House("doors")
    d.flat("white", rect(1.45, DATUM, 288.5), 0.0, 0.1)
    d.flat("door", rect(0.85, DATUM, 287.0), 0.0, 0.13)
    d.flat("pane", rect(0.8, 287.2, 288.4), 0.0, 0.13)
    d.rail(-1.45, 1.45, 287.1, 0.15, 0.06)
    for s in (-1, 1):
        d.flat("glass", rect(0.17, 285.6, 286.9), 1.15 * s, 0.13)
        d.window(5.2 * s, 0.75, 286.5, 288.8, 288.1)
        for x in (1.55, 2.6, 3.6, 6.5, 7.3):
            d.bar(x * s, 286.6 if x > 2 else DATUM, 289.2)
    d.rail(-HALL, HALL, 286.5)
    w.put(d, 0.0, (0.0, -HALL_Y))
    m = Model("fleche")
    m.turned("tile", [(1.75, 303.0), (1.42, 306.6)], 8)
    m.turned("timber", [(1.62, 306.6), (1.62, 306.95)], 8)
    m.turned("timber", [(0.35, 306.95), (0.35, 309.4)], 4)
    for k in range(8):
        a = math.pi / 4 * k
        m.tapered(
            "timber", (1.25 * math.cos(a), 1.25 * math.sin(a)), [(0.07, 306.95), (0.07, 310.6)], 3
        )
    m.ring("timber", [(1.2, 307.75), (1.3, 307.75), (1.25, 307.9)], 8)
    m.turned("timber", [(1.4, 310.1), (1.4, 310.6)], 8)
    m.turned("tile", [(1.75, 310.5), (1.75, 310.6), (1.0, 311.7), (0.28, 314.5), (0.0, 315.3)], 8)
    w.put_model(m, 22.5, (0.0, CROSS_Y))
    g = _House("gablets")
    _crossed(g, 0.75, 310.5, 311.75, 1.85)
    for u, v in ((0.0, -1.85), (1.85, 0.0), (0.0, 1.85), (-1.85, 0.0)):
        g.finial(u, v, 311.65, 0.5, 0.08)
    w.put(g, 0.0, (0.0, CROSS_Y))
    w.finial(0.0, CROSS_Y, 315.0, 1.4, 0.09)


def _gable_front(fancy: bool) -> _House:
    """The end wall of one of the four long gabled roofs, over its base."""
    w = _House("gable front")
    w.gable(GABLE, GABLE_EDGE, GABLE_TOP, 0.75, not fancy, 1.08)
    w.studs(-GABLE, GABLE, BASE, 291.5, 8, (-1.35, 1.35))
    w.rail(-GABLE, GABLE, RAIL_2)
    if fancy:
        w.rail(-GABLE, GABLE, BASE)
        w.window(0.0, 0.62, 292.45, 293.45, 293.1)
        w.rail(-1.1, 1.1, 293.6, 0.12, 0.08)
    for s in (-1, 1):
        w.window(1.3 * s, 0.6, BASE + 0.05, 290.5, RAIL_1)
    return w


def _porch(w: _House, wing: _Wing) -> None:
    """The door between the two front gables, its tiled hood and the flat roof behind it."""
    a, b = wing.gables[0] + GABLE, wing.gables[1] - GABLE
    c, y = (a + b) / 2, GABLE_FRONT + 1.1
    top, back = wing.porch_roof, GABLE_BACK - 0.6
    w.box("render", a - 0.2, b + 0.2, y, back, FOOT, top - 0.05)
    roof: list[Point] = [(a - 0.1, y, top), (b + 0.1, y, top), (b + 0.1, back, top), (a - 0.1, back, top)]  # noqa: E501  # fmt: skip
    w.m.add("lead", [*roof, (c, 0.0, top - 1.0)], [(0, 1, 2), (0, 2, 3), *(((k + 1) % 4, k, 4) for k in range(4))])  # noqa: E501  # fmt: skip
    p = _House("porch")
    half = (b - a) / 2
    p.on("timber", rect(half, 288.7, 291.3), 0.0, 0.05)
    p.flat("white", rect(half - 0.15, 288.95, 290.0), 0.0, 0.08)
    for k in range(4):
        p.flat("pane", rect(0.24, 289.02, 289.93), (k - 1.5) * 0.6, 0.1)
    p.flat("white", rect(half - 0.1, DATUM - 0.2, 287.6), 0.0, 0.05)
    p.flat("door", rect(0.68, 285.2, 287.35), 0.0, 0.08)
    p.m.prism("tile", [(0.0, 288.75), (-1.35, 287.95), (-1.35, 287.8), (0.0, 287.8)], "x", -half - 0.2, half + 0.2)  # noqa: E501  # fmt: skip
    w.put(p, 0.0, (c, y))


def _platform(w: _House, wing: _Wing) -> None:
    """The viewing platform where the roofs meet: its sloping sides, rails and corner turrets."""
    (x0, x1), (y0, y1), z = wing.turrets_x, wing.turrets_y, wing.deck
    drop, out = 5.4, 5.0
    top = [(x0 - 0.1, y0 - 0.1), (x1 + 0.1, y0 - 0.1), (x1 + 0.1, y1 + 0.1), (x0 - 0.1, y1 + 0.1)]
    low = [(x0 - out, y0 - out), (x1 + out, y0 - out), (x1 + out, y1 + out), (x0 - out, y1 + out)]
    v: list[Point] = [(x, y, z - drop) for x, y in low] + [(x, y, z) for x, y in top]
    tris = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7)]
    for k in range(4):
        j = (k + 1) % 4
        tris += [(k, j, 4 + j), (k, 4 + j, 4 + k)]
    w.m.add("tile", v, tris)
    w.box("lead", x0, x1, y0, y1, z - 0.2, z + 0.03)
    for x in (x0, x1):
        for y in (y0, y1):
            w.pavilion(x, y, z)
    for x in (x0, x1):
        w.box("timber", x - 0.07, x + 0.07, y0, y1, z + 0.85, z + 0.98)
        for k in range(1, 5):
            y = y0 + 0.7 + (y1 - y0 - 1.4) * k / 5
            w.thin("timber", (x, y), z, z + 0.9, 0.12)
    for y in (y0, y1):
        w.box("timber", x0, x1, y - 0.07, y + 0.07, z + 0.85, z + 0.98)
        for k in range(1, 3):
            x = x0 + 0.7 + (x1 - x0 - 1.4) * k / 3
            w.thin("timber", (x, y), z, z + 0.9, 0.12)


def _ridge(w: _House, x0: float, x1: float, y: float, top: float, front: float, back: float) -> None:  # noqa: E501  # fmt: skip
    """A roof that runs along the building, between ``front`` and ``back``."""
    z = top - 1.1 * max(y - front, back - y) - 0.4
    ends = (top - 1.1 * (y - front), top - 1.1 * (back - y))
    w.m.prism("tile", [(y, top), (front, ends[0]), (front, z), (back, z), (back, ends[1])], "x", x0, x1)  # noqa: E501  # fmt: skip


def _link(w: _House, wing: _Wing) -> None:
    """The low range between the tall block and the gables, with its two ridges and verandahs."""
    x0, x1 = HALL, wing.gables[0] - GABLE
    w.box("render", x0 - 0.2, x1 + 0.2, LINK_FRONT, LINK_BACK, FOOT, 290.9)
    _ridge(w, x0 - 0.2, x1 + 3.0, -6.98, LINK_TOP, LINK_FRONT + 0.05, -3.5)
    _ridge(w, x0 - 0.2, x1 + 3.0, 3.52, LINK_TOP, -0.1, LINK_BACK - 0.05)
    w.turret(15.6, -6.98, LINK_TOP)
    w.turret(15.6, 3.52, LINK_TOP)
    f = _House("link front")
    n = 13
    f.studs(x0, x1, 286.0, 290.8, n, (10.3, 16.0, 21.0))
    f.rail(x0, x1, 286.0)
    f.rail(x0, x1, 290.0)
    dormers = [(10.3, 0.68), (16.0, 1.02), (21.0, 0.68)]
    f.eaves(x0, x1, dormers, 291.2, 290.85, 0.52)
    for x, half in dormers:
        f.dormer(x, 289.75, 292.75 + half * 0.35, half, 2.4, 3 if half > 1 else 2)
        f.window(x, 0.7, 286.1, 288.7, 288.0)
    w.put(f, 0.0, (0.0, LINK_FRONT))
    r = _House("link back")
    r.studs(-x1, -x0, BASE - 0.9, 290.8, n, (-10.3, -16.0))
    r.rail(-x1, -x0, 290.0)
    r.eaves(-x1, -x0, [], 291.0, 290.6, 0.55)
    for x in (10.3, 16.0):
        r.window(-x, 0.7, 286.2, 288.6, 288.0)
    w.put(r, 180.0, (0.0, LINK_BACK))
    w.m.prism("iron", [(LINK_FRONT, 289.45), (-15.1, 288.95), (-15.1, 288.8), (LINK_FRONT, 289.25)], "x", x0, x1)  # noqa: E501  # fmt: skip
    w.box("timber", x0, x1, -15.15, -15.0, 288.72, 288.98)
    for k in range(5):
        x = 7.25 + 3.39 * k if k else 7.55
        w.post(x, -14.5, 285.2, 288.85, "x")
        w.m.tapered("render", (x, -14.5), [(0.17, DATUM - 0.4), (0.17, 285.2)])


def _verandah(w: _House, wing: _Wing) -> None:
    """The verandah round the back of the two gables, on its base, and the one behind the link."""
    link, x0, x1, y = 10.6, 20.2, wing.gables[1] + 5.95, 15.4
    side = wing.ridges[1] + 3.9
    deck, eave = 285.9, 288.25
    w.box("render", HALL, x0 + 0.1, LINK_BACK, link, FOOT, deck)
    w.box("render", x0, x1, LINK_BACK - 0.2, y, FOOT, deck)
    w.box("render", x1 - 2.9, x1, side, y, FOOT, deck)
    w.box("timber", x0 - 0.05, x1 + 0.05, y - 0.1, y + 0.06, deck - 0.1, deck + 0.12)
    w.box("timber", x1 - 0.1, x1 + 0.06, side, y, deck - 0.1, deck + 0.12)
    w.m.prism("iron", [(LINK_BACK, 289.1), (LINK_BACK, 288.9), (link + 0.6, 288.35), (link + 0.6, 288.5)], "x", HALL, wing.gables[0] - GABLE)  # noqa: E501  # fmt: skip
    a, b, c, d = x0 - 0.6, x1 - 2.8, x1 + 0.6, y + 0.6
    points = {
        "A": (a, GABLE_BACK, 289.3), "K": (b, GABLE_BACK, 289.3), "C": (c, d, 288.3),
        "D": (a, d, 288.3), "E": (c, side, 288.3), "F": (b, side, 289.3),
    }  # fmt: skip
    w.mesh("iron", (points, "A K C,A C D,K F E,K E C"), 288.2)
    w.box("timber", x0 - 0.6, x1 + 0.65, y + 0.55, y + 0.68, 288.1, 288.33)
    w.box("timber", x1 + 0.55, x1 + 0.68, side, y + 0.6, 288.1, 288.33)
    n = 7
    for k in range(n + 1):
        x = x0 + 0.15 + (x1 - x0 - 0.3) * k / n
        w.post(x, y - 0.15, deck, eave, "x")
    for k in range(2):
        w.post(x1 - 0.15, side + 0.3 + 4.0 * k, deck, eave, "y")
    for k in range(1, 4):
        w.post(HALL + 3.3 * k, link - 0.15, deck, eave, "x")
    s0, s1 = 29.0, 31.7
    for p, q in ((x0, s0), (s1, x1)):
        w.box("white", p, q, y - 0.2, y - 0.1, deck + 0.95, deck + 1.05)
    w.box("white", x1 - 0.2, x1 - 0.1, side, y, deck + 0.95, deck + 1.05)
    w.box("white", HALL, x0, link - 0.2, link - 0.1, deck + 0.95, deck + 1.05)
    for k in range(n):
        x = x0 + 0.15 + (x1 - x0 - 0.3) * (k + 0.5) / n
        if not s0 < x < s1:
            w.m.tapered("white", (x, y - 0.15), [(0.06, deck), (0.06, deck + 0.95)], 3)
    _steps(w, s0, s1, y, y + 5.2, deck, 281.9)


def _end(w: _House, wing: _Wing) -> None:
    """The wing at the end of the building: two ridges, and the gables that look outwards."""
    x0, x1 = wing.gables[1] + GABLE - 0.3, wing.end
    y0, y1 = wing.ridges[0] - 3.98, wing.ridges[1] + 3.9
    mid = (wing.ridges[0] + wing.ridges[1]) / 2
    w.box("render", x0, x1, y0, y1, FOOT, 291.3)
    w.box("render", x0, x1 + 0.12, y0 - 0.12, y1 + 0.12, FOOT, 285.6)
    low = wing.top - 4.62
    for y in wing.ridges:
        inner = mid - 0.6 if y < mid else mid + 0.6
        wall = y0 + 0.05 if y < mid else y1 - 0.05
        _ridge(w, x0 - 4.0, x1 - 0.3, y, wing.top, min(wall, inner), max(wall, inner))
        g = _House("end gable")
        g.gable(3.95, 4.5, wing.top, 0.9, True, 1.1)
        g.studs(-3.9, 3.9, BASE, 291.9, 9, (-1.55, 1.55))
        for s in (-1, 1):
            g.window(1.55 * s, 0.7, BASE + 0.05, 290.45, RAIL_1)
        w.put(g, 90.0, (x1, y))
        w.turret(wing.end_turret, y, wing.top)
    e = _House("end")
    e.rail(y0, y1, BASE)
    e.rail(y0, y1, 289.4, 0.055)
    e.flat("timber", rect(1.15, BASE, 291.4), mid, 0.05)
    e.flat("white", rect(0.78, BASE + 0.05, 290.4), mid, 0.075)
    for k in range(3):
        e.flat("pane", rect(0.18, BASE + 0.12, 290.3), mid + 0.47 * (k - 1), 0.11)
    w.put(e, 90.0, (x1, 0.0))
    f = _House("end front")
    f.studs(x0 + 0.3, x1, BASE, 291.6, 12, (41.95, 45.2, 48.5))
    for z in (BASE, RAIL_1, RAIL_2):
        f.rail(x0, x1, z)
    c = 45.2
    f.eaves(x0, x1 + 0.88, [(c, 0.68)], wing.top - 4.35, low, 0.55)
    f.dormer(c, 290.55, 293.6, 0.68, 2.0)
    for x in (41.95, 48.5):
        f.window(x, 0.62, BASE + 0.05, 291.3, RAIL_1)
    f.flat("white", rect(1.1, 285.4, 287.6), c, 0.1)
    f.flat("door", rect(0.65, 285.4, 287.4), c, 0.13)
    f.m.prism("tile", [(0.0, 288.55), (-1.0, 287.95), (-1.0, 287.8), (0.0, 287.8)], "x", c - 1.35, c + 1.35)  # noqa: E501  # fmt: skip
    w.put(f, 0.0, (0.0, y0))
    _steps(w, c - 1.25, c + 1.25, y0, y0 - 3.4, 285.45, 283.3)
    b = _House("end back")
    b.studs(-x1, -x0 - 2.0, BASE, 291.6, 9, (-44.6, -48.2))
    for z in (BASE, RAIL_1, RAIL_2):
        b.rail(-x1, -x0 - 2.0, z)
    b.eaves(-x1 - 0.88, -x0, [], wing.top - 4.3, low, 0.6)
    for x in (44.6, 48.2):
        b.window(-x, 0.62, BASE + 0.05, 291.3, RAIL_1)
    w.put(b, 180.0, (0.0, y1))


def _gables(w: _House, wing: _Wing) -> None:
    """The two long roofs that run from front to back, and the walls under them."""
    for i, x in enumerate(wing.gables):
        w.box("render", x - GABLE, x + GABLE, GABLE_FRONT, GABLE_BACK, FOOT, 291.5)
        w.box("render", x - GABLE - 0.12, x + GABLE + 0.12, GABLE_FRONT - 0.12, 0.0, FOOT, 285.6)
        half, k = GABLE - 0.05, GABLE_TOP - 1.08 * (GABLE - 0.05)
        w.m.prism("tile", [(x, GABLE_TOP), (x + half, k), (x + half, 291.0), (x - half, 291.0), (x - half, k)], "y", GABLE_FRONT + 0.3, GABLE_BACK - 0.3)  # noqa: E501  # fmt: skip
        w.put(_gable_front(True), 0.0, (x, GABLE_FRONT))
        w.put(_gable_front(False), 180.0, (x, GABLE_BACK))
        w.turret(x, -15.15, GABLE_TOP)
        w.turret(x, wing.back_turrets, GABLE_TOP)
        # the long side that looks towards the tall block, or towards the end of the building
        turn, s = (-90.0, -1) if i == 0 else (90.0, 1)
        f = _House("gable side")
        a, b = (-LINK_FRONT, -GABLE_FRONT) if i == 0 else (GABLE_FRONT, LINK_FRONT)
        f.studs(a, b, BASE, 291.3, 9, [y * -s for y in (17.4, 12.65)])
        for z in (BASE, RAIL_1, RAIL_2):
            f.rail(a, b, z)
        gaps = sorted((y * -s, 0.66) for y in (17.4, 12.65))
        ends = (a, b + 0.73) if i == 0 else (a - 0.73, b)
        f.eaves(*ends, gaps, k, 291.1, 0.6)
        for y in (17.4, 12.65):
            f.dormer(y * -s, 289.8, 293.55, 0.66, 2.2)
            f.window(y * -s, 0.6, BASE + 0.05, 289.75, RAIL_1)
        w.put(f, turn, (x + GABLE * s, 0.0))
        r = _House("gable side at the back")
        a, b = (-GABLE_BACK, -LINK_BACK) if i == 0 else (LINK_BACK, GABLE_BACK)
        r.studs(a, b, BASE - 0.9, 291.3, 6, [-9.9 if i == 0 else 9.9])
        r.rail(a, b, 289.6)
        c = -9.9 if i == 0 else 9.9
        ends = (a - 0.73, b) if i == 0 else (a, b + 0.73)
        r.eaves(*ends, [(c, 0.66)], k, 291.1, 0.6)
        r.dormer(c, 289.7, 293.4, 0.66, 2.2)
        w.put(r, turn, (x + GABLE * s, 0.0))
        # the edges of the roof on the other side, over the porch
        q = _House("inner edge")
        for a, b in ((GABLE_FRONT - 0.73, -11.0), (8.0, GABLE_BACK + 0.73)):
            q.eaves(*((a, b) if i == 0 else (-b, -a)), [], k, 291.1, 0.6)
        w.put(q, -turn, (x - GABLE * s, 0.0))


def _half(wing: _Wing) -> Model:
    """All that lies to the right of the tall block."""
    w = _House("half")
    _link(w, wing)
    _gables(w, wing)
    _porch(w, wing)
    _platform(w, wing)
    _verandah(w, wing)
    _end(w, wing)
    return w.m


def build() -> Model:
    w = _House("rotorua_bath_house")
    _hall(w)
    w.m.solids += _half(SOUTH).solids
    w.m.solids += _mirrored(_half(NORTH)).solids
    return w.m.placed(TURN, (0.0, 0.0), DATUM)
