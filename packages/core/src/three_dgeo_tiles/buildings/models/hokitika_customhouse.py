# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former customhouse in Hokitika, on the West Coast (John Campbell, 1897).

Sizes: the roofs come from LiDAR of the West Coast, and the walls, the openings and the trim from
photographs of 1993 and 2021 whose cameras were worked out from it. In this file, heights count
from just below the ground at the front. The plan's x axis runs to the right as seen from Gibson
Quay, and y goes into the building (ADR 0156)."""

from __future__ import annotations

import math
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e9e3d0", 0.75),
    "white": ("#efeee8", 0.6),
    "roof": ("#476d62", 0.5),
    "cap": ("#8ba59b", 0.5),
    "gable": ("#3b5540", 0.7),
    "base": ("#24493c", 0.7),
    "scale": ("#7e3430", 0.7),
    "gap": ("#4c1f20", 0.8),
    "bracket": ("#273243", 0.6),
    "door": ("#e6e5de", 0.6),
    "moulding": ("#4d6177", 0.6),
    "glass": ("#2f383c", 0.2),
}

DATUM = 3.0
TURN = 166.11
CENTRE = (0.42, 0.0)
FOOT = -0.4  # the bottom of the model

SIDE, FRONT, BACK = 4.97, -5.11, 2.27  # the walls
PORCH, PORCH_FRONT = 1.075, -6.33
SILL, SOFFIT = 0.75, 4.1  # the foot and the top of the weatherboards
EAVE, GUTTER = 4.38, 4.35  # the edge of the roof, and the top of the gutter
RIDGE, HALF_RIDGE, MID = 6.3, 1.37, -1.425
GABLE, PITCH = 5.45, 0.7
FENCE, FENCE_Y, RAIL = 4.91, -8.2, 0.93
LEFT, RIGHT = (-2.5, -0.33), (-3.0, 0.28)  # the windows in the side walls, along y


def _arch(half: float, foot: float, spring: float, rise: float) -> Section:
    """An opening with a low round head."""
    r = (half * half + rise * rise) / (2 * rise)
    top = [(u, spring + rise - r + math.sqrt(r * r - u * u)) for u in (half * (1 - k / 3) for k in range(7))]  # noqa: E501  # fmt: skip
    return [(-half, foot), (half, foot), *top]


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def boards(self, material: str, a: float, b: float, z0: float, z1: float) -> None:
        """Weatherboards, each leaning out a little at its foot."""
        n = round((z1 - z0) / 0.22)
        h = (z1 - z0) / n
        for z in (z0 + k * h for k in range(n)):
            self.m.prism(material, [(0.02, z), (0.02, z + h), (0.0, z + h), (-0.025, z)], "x", a, b)

    def upright_board(self, at: float, half: float, z0: float = SILL) -> None:
        self.strip("white", at - half, at + half, z0, SOFFIT, 0.05)

    def bracket(self, at: float) -> None:
        """A curved bracket under the eaves."""
        curve = [(-0.4, 4.03), (-0.25, 3.98), (-0.14, 3.9), (-0.1, 3.78), (0.0, 3.76)]
        self.m.prism("bracket", [(0.02, SOFFIT + 0.01), (-0.4, SOFFIT + 0.01), *curve, (0.02, 3.76)], "x", at - 0.035, at + 0.035)  # noqa: E501  # fmt: skip

    def head(self, at: float, half: float, low: float, top: float) -> None:
        """The scalloped boards between an arched head and the eaves."""
        self.strip("gap", at - half, at + half, low, SOFFIT, 0.03)
        w = half / 5
        for row, foot in enumerate((3.68, 3.82, 3.96)):
            if foot + 0.12 < top:
                continue
            for k in range(5 + row % 2):
                u = at + w * (2 * k - 4 - row % 2)
                a = -0.93 * w if u > at - half + 0.01 else 0.0
                b = 0.93 * w if u < at + half - 0.01 else 0.0
                up = foot + 0.13
                left = [(a, foot + 0.05), (a * 0.5, foot)] if a < 0 else [(a, foot)]
                right = [(b * 0.5, foot), (b, foot + 0.05)] if b > 0 else [(b, foot)]
                self.flat("scale", [(a, up), *left, *right, (b, up)], u, 0.037)  # fmt: skip

    def sashes(self, at: float, low: float) -> None:
        """A tall sash window with a low arched head, under scalloped boards. The boards at its
        sides start at ``low``."""
        half, foot, rail = 0.395, 1.82, 2.74
        self.head(at, 0.45, 3.5, 3.7)
        self.flat("white", _arch(0.45, 1.66, 3.53, 0.17), at, 0.045)
        self.strip("glass", at - half, at + half, foot, rail - 0.03, 0.05)
        self.flat("glass", _arch(half, rail + 0.03, 3.36, 0.15), at, 0.055)  # fmt: skip
        for k in (-1, 0, 1):
            u = at + 0.2 * k
            self.strip("white", u - 0.012, u + 0.012, rail, 3.5 - 0.03 * abs(k), 0.065)
        for z in (3.0, 3.26):
            self.strip("white", at - half, at + half, z - 0.012, z + 0.012, 0.065)
        for s in (-1, 1):
            self.upright_board(at + s * 0.515, 0.07, low)
            self.bracket(at + s * 0.515)
        self.box("base", at - 0.61, at + 0.61, -0.13, 0.02, 1.59, 1.67)
        for s in (-1, 1):
            self.box("base", *span(at + s * 0.35, at + s * 0.56), -0.07, 0.02, 1.45, 1.6)
        self.box("base", at - 0.4, at + 0.4, -0.065, 0.02, 1.52, 1.6)

    def entrance(self) -> None:
        """Two doors of three panels, and an arched light over them."""
        self.head(0.0, 0.58, 3.6, 3.86)
        self.flat("white", _arch(0.58, 0.78, 3.68, 0.18), 0.0, 0.045)
        self.flat("glass", _arch(0.53, 3.27, 3.53, 0.17), 0.0, 0.055)
        self.box("white", -0.56, 0.56, -0.1, 0.02, 3.1, 3.2)
        for s in (-1, 1):
            self.strip("door", *span(s * 0.008, s * 0.55), 0.81, 3.08, 0.055)
            for z0, z1 in ((1.07, 1.51), (1.77, 2.51), (2.63, 2.98)):
                self.strip("moulding", *span(s * 0.09, s * 0.46), z0, z1, 0.065)
                self.strip("door", *span(s * 0.125, s * 0.425), z0 + 0.035, z1 - 0.035, 0.072)
            for at, half in ((0.665, 0.085), (1.005, 0.07)):
                self.upright_board(s * at, half)
                self.bracket(s * at)


def _cap(m: Model, a: Point, b: Point, sides: tuple[Point, Point]) -> None:
    """The metal strip over a ridge or a hip from ``a`` to ``b``. ``sides`` point up out of the
    two slopes that meet there."""
    line = tuple(q - p for p, q in zip(a, b, strict=True))
    down = []
    for n in sides:
        d = [n[1] * line[2] - n[2] * line[1], n[2] * line[0] - n[0] * line[2], n[0] * line[1] - n[1] * line[0]]  # noqa: E501  # fmt: skip
        long = math.copysign(math.hypot(*d), -d[2])
        down.append([0.17 * c / long for c in d])
    offs = [(0.0, 0.0, 0.03), *((d[0], d[1], d[2] + 0.015) for d in down)]
    v: list[Point] = [(p[0] + o[0], p[1] + o[1], p[2] + o[2]) for p in (a, b) for o in offs]
    tris = [(0, 2, 1), (3, 4, 5), *(t for k in range(3) for j in ((k + 1) % 3,) for t in ((k, j, 3 + j), (k, 3 + j, 3 + k)))]  # noqa: E501  # fmt: skip
    inside = sum(c * d for c, d in zip(line, _normal(v[0], v[1], v[2]), strict=True)) < 0
    m.add("cap", v, [(i, k, j) for i, j, k in tris] if inside else tris)


def _normal(a: Point, b: Point, c: Point) -> Point:
    p, q = ([t - s for s, t in zip(a, e, strict=True)] for e in (b, c))
    return p[1] * q[2] - p[2] * q[1], p[2] * q[0] - p[0] * q[2], p[0] * q[1] - p[1] * q[0]


def _roofs(w: _Wall) -> None:
    x, y0, y1 = 5.47, -5.57, 2.72
    plan = [(-x, y0), (x, y0), (x, y1), (-x, y1)]
    v: list[Point] = [(*p, z) for z in (EAVE - 0.1, EAVE) for p in plan]
    v += [(-HALF_RIDGE, MID, RIDGE), (HALF_RIDGE, MID, RIDGE)]
    sides = [t for k in range(4) for t in ((k, (k + 1) % 4, 4 + (k + 1) % 4), (k, 4 + (k + 1) % 4, 4 + k))]  # noqa: E501  # fmt: skip
    top = [(4, 5, 9), (4, 9, 8), (5, 6, 9), (6, 7, 8), (6, 8, 9), (7, 4, 8)]
    w.m.add("roof", v, [(0, 2, 1), (0, 3, 2), *sides, *top])
    rise = RIDGE - EAVE
    for s in (-1, 1):
        end = (s * rise / (x - HALF_RIDGE), 0.0, 1.0)
        for y in (y0, y1):
            slope = (0.0, rise / (y - MID), 1.0)
            _cap(w.m, (s * HALF_RIDGE, MID, RIDGE), (s * x, y, EAVE), (end, slope))
    along = rise / (y1 - MID)
    _cap(w.m, (-HALF_RIDGE, MID, RIDGE), (HALF_RIDGE, MID, RIDGE), ((0, along, 1), (0, -along, 1)))

    half, ends = 1.53, (-6.81, -3.2)
    _cap(w.m, (0, ends[0], GABLE - 0.02), (0, ends[1], GABLE - 0.02), ((PITCH, 0, 1), (-PITCH, 0, 1)))  # noqa: E501  # fmt: skip
    foot = GUTTER - 0.03
    wide = (GABLE - 0.1 - foot) / PITCH
    w.m.prism("gable", [(-wide, foot), (wide, foot), (0.0, GABLE - 0.1)], "y", -6.66, FRONT)
    for s in (-1, 1):
        low = GABLE - PITCH * half
        w.m.prism("roof", [(0.0, GABLE), (s * half, low), (s * half, low - 0.05), (0.0, GABLE - 0.05)], "y", *ends)  # noqa: E501  # fmt: skip
        for d0, d1, y in ((0.03, 0.16, -6.83), (0.15, 0.28, -6.76)):
            outer = (GABLE - d0 - foot) / PITCH
            w.m.prism("white", [(0.0, GABLE - d0), (s * outer, foot), (s * (GABLE - d1 - foot) / PITCH, foot), (0.0, GABLE - d1)], "y", y, -6.6)  # noqa: E501  # fmt: skip

    w.box("white", -5.4, 5.4, -5.5, 2.65, SOFFIT, EAVE - 0.08)
    w.box("white", -1.46, 1.46, -6.72, FRONT, SOFFIT, GUTTER - 0.02)
    eaves: Section = [(-5.4, -5.5), (-1.46, -5.5), (-1.46, -6.72), (1.46, -6.72), (1.46, -5.5), (5.4, -5.5), (5.4, 2.65), (-5.4, 2.65)]  # noqa: E501  # fmt: skip
    w.along("white", eaves, 0.15, 4.25, GUTTER)
    w.along("white", eaves, 0.1, 4.21, 4.26)


def _fence(w: _Wall) -> None:
    """The fence across the front, the steps and their sloping rails."""

    def run(a: Point, b: Point, gaps: int) -> None:
        for up, half in ((-0.03, 0.06), (-0.72, 0.045)):
            w.m.rod("white", (a[0], a[1], a[2] + up), (b[0], b[1], b[2] + up), half, half, 4)
        for k in range(1, gaps):
            x, y, z = (p + (q - p) * k / gaps for p, q in zip(a, b, strict=True))
            w.box("white", x - 0.022, x + 0.022, y - 0.022, y + 0.022, z - 0.73, z - 0.03)

    gate, door = 1.65, 1.0
    for s in (-1, 1):
        corner, post = (s * FENCE, FENCE_Y, RAIL), (s * gate, FENCE_Y, RAIL)
        run(corner, post, 21)
        run(corner, (s * FENCE, FRONT, RAIL), 20)
        run(post, (s * door, PORCH_FRONT, 1.58), 12)
        for x, y, _ in (corner, post):
            w.box("white", x - 0.055, x + 0.055, y - 0.055, y + 0.055, -0.1, RAIL + 0.01)
    for k, z in enumerate((0.17, 0.33, 0.48, 0.62)):
        y = -8.14 + 0.32 * k
        a, b = (gate - 0.07 - (gate - door) * (v - FENCE_Y) / (PORCH_FRONT - FENCE_Y) for v in (y, PORCH_FRONT))  # noqa: E501  # fmt: skip
        plan: Section = [(-a, y), (a, y), (b, PORCH_FRONT + 0.05), (-b, PORCH_FRONT + 0.05)]
        w.upright("white", plan, FOOT, z)


def build() -> Model:
    w = _Wall("hokitika_customhouse")
    for mat, z0, z1, d in (("base", FOOT, SILL, 0.02), ("wall", SILL, SOFFIT + 0.05, 0.0)):
        w.box(mat, -SIDE + d, SIDE - d, FRONT + d, BACK - d, z0, z1)
        w.box(mat, -PORCH + d, PORCH - d, PORCH_FRONT + d, FRONT + 0.1, z0, z1)
    _roofs(w)
    _fence(w)

    def wall(a: float, b: float) -> _Wall:
        part = _Wall("wall")
        part.boards("wall", a, b, SILL, SOFFIT)
        part.boards("base", a + 0.01, b - 0.01, 0.09, SILL)
        return part

    porch = wall(-PORCH, PORCH)
    porch.entrance()
    w.put(porch, 0, (0, PORCH_FRONT))
    for s in (-1, 1):
        f = wall(*span(s * PORCH, s * SIDE))
        f.sashes(s * 2.89, SILL)
        for at in (4.9, 4.555):
            f.upright_board(s * at, 0.075)
            f.bracket(s * at)
        w.put(f, 0, (0, FRONT))
        side = wall(*span(s * FRONT, s * BACK))
        for y in LEFT if s < 0 else RIGHT:
            side.sashes(s * y, 1.6)
        for y in (FRONT + 0.05, BACK - 0.05):
            side.upright_board(s * y, 0.07)
        side.bracket(s * (FRONT + 0.07))
        w.put(side, s * 90, (s * SIDE, 0))
        small = wall(*span(s * PORCH_FRONT, s * FRONT))
        small.upright_board(s * (PORCH_FRONT + 0.05), 0.07)
        small.bracket(s * (PORCH_FRONT + 0.07))
        w.put(small, s * 90, (s * PORCH, 0))
        pipe: list[Point] = [(s * 5.47, -4.72, 4.24), (s * 5.05, -4.9, 3.88), (s * 5.05, -4.9, 0.3)]
        w.m.rod("white", pipe[0], pipe[1], 0.04, 0.04, 8)
        w.m.rod("white", pipe[1], pipe[2], 0.04, 0.04, 8)
    w.put(wall(-SIDE, SIDE), 180, (0, BACK))

    vent: list[Point] = [(-5.03, -1.2, 0.55), (-5.03, -1.2, 3.55), (-5.61, -1.15, 4.1), (-5.61, -1.15, 4.85)]  # noqa: E501  # fmt: skip
    for a, b in pairwise(vent):
        w.m.rod("white", a, b, 0.05, 0.05, 8)
    # The flagpole leans forward a little.
    w.m.rod("white", (0.0, -6.9, 4.33), (0.0, -7.03, 7.65), 0.055, 0.03, 8)
    return w.m.placed(TURN, CENTRE)
