# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Catholic Church of St John the Baptist in Parnell, Auckland (1861, enlarged in 1898).

Sizes: the roofs and most walls come from LiDAR of Auckland, and the openings and timbers from
photographs of 2025 whose cameras were worked out from it. In this file, heights count from
40 m. The plan's x axis runs to the right as seen from Parnell Road, from the ridge of the nave,
and y goes from the front to the back (ADR 0156)."""

from __future__ import annotations

import math
from collections.abc import Callable
from itertools import pairwise

from three_dgeo_tiles.buildings.models.church import pointed
from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#ece9e1", 0.75),
    "trim": ("#d8d1c4", 0.65),
    "sash": ("#f5f3ee", 0.5),
    "roof": ("#5d806b", 0.5),
    "cap": ("#3d5a4c", 0.5),
    "clad": ("#bcc0c3", 0.5),
    "glass": ("#3a3e43", 0.2),
    "door": ("#cbc3bd", 0.6),
    "wood": ("#8b5d38", 0.6),
    "dark": ("#35322f", 0.8),
    "plinth": ("#b8ad98", 0.85),
    "brick": ("#a86b50", 0.85),
    "iron": ("#4c5157", 0.5),
}

DATUM = 40.0
TURN = -65.226
CENTRE = (1.16, 0.0)
FOOT, BOARDS = -1.0, 1.48  # the bottom of the model, and where the boards begin

NAVE, NAVE_EAVE, NAVE_RIDGE, NAVE_PITCH = 3.83, 4.25, 10.0, 1.004
FRONT, NAVE_TIP = -13.95, -14.18
REAR, REAR_EAVE, REAR_RIDGE, REAR_PITCH = 5.02, 5.35, 11.18, 1.015
REAR_X, REAR_FRONT, REAR_TIP, BACK, BACK_TIP = -0.045, 1.3, 1.16, 14.13, 14.4
TOWER, TOWER_EAVE, TOWER_RIDGE, TOWER_PITCH = 1.665, 2.2, 13.24, 1.1
TOWER_X, TOWER_TIP, TOWER_BACK, TOWER_END = 0.05, -14.33, -10.57, -10.19
PORCH_Y, PORCH_TOP, PORCH_PITCH, PORCH_EAVE = -10.14, 5.23, 0.986, 1.6  # the one at the side
SIDE_WINDOWS = (-8.27, -4.84, -1.35)
REAR_WINDOWS = (4.4, 8.15, 11.6)


def _gable(centre: float, top: float, pitch: float, half: float) -> Callable[[float], tuple[float, float]]:  # noqa: E501  # fmt: skip
    """How wide a gabled wall is at a height."""

    def wide(z: float) -> tuple[float, float]:
        d = min(half, max(0.0, (top - 0.12 - z) / pitch))
        return centre - d, centre + d

    return wide


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def boards(self, a: float, b: float, z0: float, z1: float, wide: Callable[[float], tuple[float, float]] | None = None, beside: Callable[[float], float] | None = None) -> None:  # noqa: E501  # fmt: skip
        """Weatherboards, each leaning out a little at its foot. ``wide`` gives their ends at a
        height; ``beside`` leaves out the middle, up to that far from 0."""
        n = max(1, round((z1 - z0) / 0.195))
        h = (z1 - z0) / n
        for z in (z0 + k * h for k in range(n)):
            p, q = wide(z + h) if wide else (a, b)
            p, q = max(a, p), min(b, q)
            gap = beside(z) if beside else 0.0
            for lo, hi in ((p, -gap), (gap, q)) if gap > 0 else ((p, q),):
                if hi - lo > 0.1:
                    self.m.prism("wall", [(0.02, z), (0.02, z + h), (0.0, z + h), (-0.025, z)], "x", lo, hi)  # noqa: E501  # fmt: skip

    def upstand(self, at: float, z0: float, z1: float, half: float = 0.05) -> None:
        self.strip("trim", at - half, at + half, z0, z1, 0.04)

    def curve(self, material: str, line: Section, half: float, out: float, deep: float) -> None:
        """Short strips along a bent line."""
        for p, q in pairwise(line):
            a, b = sorted((p, q))
            self.bar(material, a, b, half, out, deep)

    def tracery(self, at: float, half: float, spring: float, out: float, lights: int) -> None:
        """Bars that rise from the mullions and cross, each on the curve of the arch."""
        r = 2 * half
        for k in range(1, lights):
            u = -half + 2 * half * k / lights
            for s in (-1, 1):
                line = [(u, spring)]
                for deg in (12, 24, 36, 48):
                    a = math.radians(deg)
                    x, z = u + s * r * (1 - math.cos(a)), spring + r * math.sin(a)
                    if abs(x) > half or (abs(x) + half) ** 2 + (z - spring) ** 2 > r * r:
                        break
                    line.append((x, z))
                self.curve("sash", [(at + x, z) for x, z in line], 0.02, out + 0.02, 0.05)

    def lancet(self, at: float, half: float, sill: float, top: float, side: float = 0.17, lights: int = 1, rails: tuple[float, ...] = (), foot: bool = True) -> None:  # noqa: E501  # fmt: skip
        """A pointed window between its boards: ``half`` and ``top`` are those of the glass."""
        rise = half * math.sqrt(3)
        spring = top - rise
        wide = half + side
        self.flat("trim", pointed(wide, wide * math.sqrt(3), spring, sill - 0.08, 4), at, 0.05)
        self.flat("sash", pointed(half + 0.06, (half + 0.06) * math.sqrt(3), spring, sill - 0.05, 4), at, 0.06)  # noqa: E501  # fmt: skip
        self.flat("glass", pointed(half, rise, spring, sill, 4), at, 0.07)
        for k in range(1, lights):
            u = at - half + 2 * half * k / lights
            self.strip("sash", u - 0.025, u + 0.025, sill, spring, 0.09)
        self.tracery(at, half, spring, 0.07, lights)
        for z in rails:
            self.strip("sash", at - half, at + half, z - 0.025, z + 0.025, 0.09)
        if foot:
            self.box("trim", at - wide - 0.04, at + wide + 0.04, -0.12, 0.02, sill - 0.16, sill - 0.07)  # noqa: E501  # fmt: skip

    def doorway(self, at: float, half: float, sill: float, head: float, top: float, leaf: str, lights: int = 3) -> None:  # noqa: E501  # fmt: skip
        """A door with a pointed light over it, in one frame."""
        self.flat("trim", pointed(half + 0.16, top + 0.27 - head, head, sill, 4), at, 0.05)
        self.strip(leaf, at - half, at + half, sill, head, 0.06)
        self.strip("sash", at - half, at + half, head, head + 0.1, 0.075)
        rise = min(top - head - 0.1, (half - 0.02) * math.sqrt(3))
        self.flat("glass", pointed(half - 0.02, rise, head + 0.1, head + 0.04, 4), at, 0.065)
        self.tracery(at, half - 0.02, head + 0.1, 0.065, lights)


def _roof(w: _Wall, axis: str, centre: float, ridge: float, pitch: float, half: float, ends: tuple[float, float]) -> None:  # noqa: E501  # fmt: skip
    """The two slopes of a gabled roof, 9 cm thick and pale below, and its ridge."""
    for s in (-1, 1):
        top = [(centre + s * d, ridge - pitch * d) for d in (0.0, half)]
        w.m.prism("roof", [*top, *((a, z - 0.05) for a, z in reversed(top))], axis, *ends)
        under = [(a, z - 0.045) for a, z in top]
        w.m.prism("trim", [*under, *((a, z - 0.04) for a, z in reversed(under))], axis, *ends)
    w.m.prism("cap", [(centre - 0.12, ridge - 0.11), (centre + 0.12, ridge - 0.11), (centre, ridge + 0.03)], axis, *ends)  # noqa: E501  # fmt: skip


def _barge(w: _Wall, axis: str, centre: float, ridge: float, pitch: float, half: float, at: float, deep: float) -> None:  # noqa: E501  # fmt: skip
    """The boards along the edge of a gable, cut upright at the foot."""
    for s in (-1, 1):
        foot = ridge - 0.02 - pitch * half
        w.m.prism("trim", [(centre, ridge - 0.02), (centre + s * half, foot), (centre + s * half, foot - deep), (centre, ridge - 0.02 - deep)], axis, at - 0.03, at + 0.03)  # noqa: E501  # fmt: skip


def _king(part: _Wall, top: float, tie: float, half: float, foot: float, arm: tuple[float, float]) -> None:  # noqa: E501  # fmt: skip
    """The post, the tie and the two curved arms in the point of a gable."""
    part.strip("trim", -0.05, 0.05, foot + 0.12, top, 0.05, 0.0)
    part.flat("trim", [(0.0, foot), (0.045, foot + 0.14), (-0.045, foot + 0.14)], 0.0, 0.05, 0.0)
    part.strip("trim", -half, half, tie - 0.035, tie + 0.035, 0.03, 0.0)
    u, z = arm
    for s in (-1, 1):
        line = [(0.0, tie + 0.06), (s * u * 0.55, tie + 0.35 * (z - tie)), (s * u, z)]
        part.curve("trim", line, 0.035, 0.04, 0.0)


def _nave(w: _Wall) -> None:
    under = NAVE_RIDGE - 0.06
    for mat, x, z0, z1 in (("plinth", NAVE + 0.02, FOOT, BOARDS), ("wall", NAVE, BOARDS, 0.0)):
        if z1:
            w.box(mat, -x, x, FRONT - 0.02, REAR_FRONT + 0.3, z0, z1)
            continue
        low = under - NAVE_PITCH * x
        w.m.prism(mat, [(-x, z0), (x, z0), (x, low), (0.0, under), (-x, low)], "y", FRONT, REAR_FRONT + 0.3)  # noqa: E501  # fmt: skip
    _roof(w, "y", 0.0, NAVE_RIDGE, NAVE_PITCH, NAVE_EAVE, (NAVE_TIP, REAR_FRONT + 0.1))
    _barge(w, "y", 0.0, NAVE_RIDGE, NAVE_PITCH, NAVE_EAVE - 0.03, NAVE_TIP, 0.4)
    eave = NAVE_RIDGE - NAVE_PITCH * NAVE_EAVE
    for s in (-1, 1):
        w.box("trim", *span(s * (NAVE_EAVE - 0.04), s * (NAVE_EAVE + 0.08)), NAVE_TIP + 0.03, REAR_FRONT, eave - 0.12, eave - 0.01)  # noqa: E501  # fmt: skip
        w.box("trim", *span(s * NAVE, s * (NAVE_EAVE - 0.03)), NAVE_TIP + 0.03, REAR_FRONT, eave - 0.22, eave - 0.16)  # noqa: E501  # fmt: skip

        side = _Wall("side")
        a, b = span(s * FRONT, s * REAR_FRONT)
        side.boards(a, b, BOARDS, eave - 0.16)
        for y in SIDE_WINDOWS:
            side.lancet(s * y, 0.4, 2.42, 5.33, 0.18, rails=(3.72,))
        side.doorway(s * -12.3, 0.56, 1.5, 3.5, 4.52, "door")
        for y in (FRONT + 0.05, -10.75, REAR_FRONT - 0.1):
            side.upstand(s * y, BOARDS, eave - 0.16)
        w.put(side, s * 90, (s * NAVE, 0.0))
    w.box("brick", -4.4, -NAVE, -13.5, -11.3, FOOT, 1.3)
    w.box("brick", -4.15, -NAVE, -13.1, -11.5, FOOT, 1.48)


def _front(w: _Wall) -> None:
    f = _Wall("front")
    f.boards(-NAVE, NAVE, 1.5, 6.21, _gable(0.0, NAVE_RIDGE, NAVE_PITCH, NAVE))
    f.boards(-NAVE, NAVE, 6.33, NAVE_RIDGE - 0.15, _gable(0.0, NAVE_RIDGE, NAVE_PITCH, NAVE))
    f.strip("trim", -3.55, 3.55, 6.21, 6.33, 0.06)
    for s in (-1, 1):
        f.upstand(s * (NAVE - 0.06), 1.5, 5.9, 0.07)
        f.upstand(s * 1.68, 1.5, 6.21)
        f.upstand(s * 1.68, 6.33, 8.1)
    for at in (-2.4, 2.3):
        f.lancet(at, 0.38, 2.33, 4.59, 0.17, 2)
    f.lancet(-0.04, 0.4, 6.72, 9.0, 0.16, 2)
    f.doorway(-0.09, 0.58, 1.48, 3.55, 4.58, "dark")
    for a, b in ((-1.28, -0.69), (0.51, 1.1)):  # the two leaves, open against the wall
        f.box("door", a, b, -0.1, 0.02, 1.55, 3.55)
        for z0, z1 in ((1.65, 2.25), (2.45, 3.45)):
            f.strip("trim", a + 0.1, b - 0.1, z0, z1, 0.11)
    w.put(f, 0, (0.0, FRONT))
    w.box("brick", -0.8, 0.6, FRONT - 0.35, FRONT, FOOT, 1.45)

    # The hood over the door, on two brackets
    x, top, half, tip = 0.03, 5.72, 1.81, -15.53
    _roof(w, "y", x, top, 1.0, half, (tip, FRONT))
    _barge(w, "y", x, top, 1.0, half - 0.04, tip, 0.27)
    for s in (-1, 1):
        u = x + s * 1.62
        w.box("trim", u - 0.05, u + 0.05, tip + 0.1, FRONT, 3.92, 4.02)
        w.box("trim", u - 0.05, u + 0.05, FRONT - 0.09, FRONT, 1.5, 3.95)
        w.m.prism("trim", [(FRONT - 0.05, 2.75), (FRONT - 0.05, 2.9), (FRONT - 0.5, 3.45), (-15.05, 3.95), (-15.2, 3.95), (FRONT - 0.58, 3.34)], "x", u - 0.04, u + 0.04)  # noqa: E501  # fmt: skip
    king = _Wall("king")
    _king(king, 6.05, 4.91, 0.72, 4.55, (0.36, 5.2))
    w.put(king, 0, (x, tip))


def _tower(w: _Wall) -> None:
    under = TOWER_RIDGE - 0.06
    low = under - TOWER_PITCH * (TOWER + 0.05)
    w.m.prism("wall", [(-TOWER, 7.9), (TOWER, 7.9), (TOWER, low), (TOWER_X, under), (-TOWER, low)], "y", FRONT + 0.005, TOWER_BACK)  # noqa: E501  # fmt: skip
    _roof(w, "y", TOWER_X, TOWER_RIDGE, TOWER_PITCH, TOWER_EAVE, (TOWER_TIP, TOWER_END))
    for y in (TOWER_TIP, TOWER_END):
        _barge(w, "y", TOWER_X, TOWER_RIDGE, TOWER_PITCH, TOWER_EAVE - 0.12, y, 0.4)

    def roof(z: float) -> float:
        return (NAVE_RIDGE + 0.02 - z) / NAVE_PITCH if z < NAVE_RIDGE else 0.0

    foot = NAVE_RIDGE - NAVE_PITCH * TOWER
    eave = TOWER_RIDGE - TOWER_PITCH * TOWER_EAVE
    for turn, y, mid in ((0, FRONT, TOWER_X), (180, TOWER_BACK, -TOWER_X)):
        face = _Wall("face")
        face.boards(-TOWER, TOWER, foot, TOWER_RIDGE - 0.15, _gable(mid, TOWER_RIDGE, TOWER_PITCH, TOWER), roof)  # noqa: E501  # fmt: skip
        for s in (-1, 1):
            face.upstand(s * (TOWER - 0.05), foot + 0.05, 10.9)
        w.put(face, turn, (0.0, y))
    for s in (-1, 1):
        side = _Wall("side")
        a, b = span(s * FRONT, s * TOWER_BACK)
        side.boards(a, b, foot, 10.95)
        side.lancet(s * -12.2, 0.41, 8.58, 9.93, 0.16, 2, (9.1,))
        for y in (FRONT + 0.05, TOWER_BACK - 0.05):
            side.upstand(s * y, foot, 10.95)
        for k in range(6):
            at = s * (-13.72 + 0.49 * k)
            side.m.prism("trim", [(0.0, 10.3), (0.0, 10.68), (-0.4, 10.68), (-0.4, 10.56), (-0.15, 10.5), (-0.09, 10.3)], "x", at - 0.045, at + 0.045)  # noqa: E501  # fmt: skip
        w.put(side, s * 90, (s * TOWER, 0.0))
        x = TOWER_X + s * TOWER_EAVE
        w.box("trim", *span(s * TOWER, x - s * 0.06), TOWER_TIP + 0.03, TOWER_END - 0.03, 10.68, 10.74)  # noqa: E501  # fmt: skip
        w.box("trim", *span(x - s * 0.05, x + s * 0.06), TOWER_TIP + 0.06, TOWER_END - 0.06, eave - 0.11, eave - 0.01)  # noqa: E501  # fmt: skip

    king = _Wall("king")
    _king(king, 12.9, 11.92, 0.86, 11.5, (0.42, 12.41))
    w.put(king, 0, (TOWER_X, TOWER_TIP))

    # The iron cross: a ring behind its arms
    x, y, z = TOWER_X, TOWER_TIP + 0.06, 14.3
    w.box("cap", x - 0.05, x + 0.05, y - 0.05, y + 0.05, 13.15, 13.47)
    w.box("iron", x - 0.035, x + 0.035, y - 0.02, y + 0.02, 13.4, 14.69)
    w.box("iron", x - 0.37, x + 0.37, y - 0.02, y + 0.02, z - 0.035, z + 0.035)
    ring = [(x + 0.23 * math.cos(math.pi * k / 6), y, z + 0.23 * math.sin(math.pi * k / 6)) for k in range(13)]  # noqa: E501  # fmt: skip
    for p, q in pairwise(ring):
        w.m.rod("iron", p, q, 0.015, 0.015, 4)


def _rear(w: _Wall) -> None:
    """The higher and wider part at the back, added in 1898."""
    under = REAR_RIDGE - 0.06
    left, right = REAR_X - REAR, REAR_X + REAR
    low = under - REAR_PITCH * REAR
    w.box("plinth", left - 0.02, right + 0.02, REAR_FRONT - 0.02, BACK + 0.02, FOOT, BOARDS)
    w.m.prism("wall", [(left, BOARDS), (right, BOARDS), (right, low), (REAR_X, under), (left, low)], "y", REAR_FRONT, BACK)  # noqa: E501  # fmt: skip
    _roof(w, "y", REAR_X, REAR_RIDGE, REAR_PITCH, REAR_EAVE, (REAR_TIP, BACK_TIP))
    for y in (REAR_TIP, BACK_TIP):
        _barge(w, "y", REAR_X, REAR_RIDGE, REAR_PITCH, REAR_EAVE - 0.03, y, 0.4)
    eave = REAR_RIDGE - REAR_PITCH * REAR_EAVE
    for s in (-1, 1):
        x = REAR_X + s * REAR_EAVE
        w.box("trim", *span(x - s * 0.04, x + s * 0.08), REAR_TIP + 0.03, BACK_TIP - 0.03, eave - 0.12, eave - 0.01)  # noqa: E501  # fmt: skip
        side = _Wall("side")
        side.boards(*span(s * REAR_FRONT, s * BACK), BOARDS, eave - 0.05)
        for y in REAR_WINDOWS if s < 0 else (4.12,):
            side.lancet(s * y, 0.38, 2.42, 5.28, 0.19, rails=(3.72, 4.5))
        for y in (REAR_FRONT + 0.07, BACK - 0.07):
            side.upstand(s * y, BOARDS, eave - 0.05, 0.07)
        if s > 0:
            side.strip("trim", 1.55, 2.72, 1.44, 3.52, 0.045)
            side.strip("wood", 1.66, 2.61, 1.46, 3.4, 0.055)
            for z0, z1 in ((1.62, 2.2), (2.4, 3.25)):
                side.strip("dark", 1.8, 2.47, z0, z1, 0.06)
                side.strip("wood", 1.83, 2.44, z0 + 0.03, z1 - 0.03, 0.065)
        w.put(side, s * 90, (REAR_X + s * REAR, 0.0))

    front = _Wall("front")
    for s in (-1, 1):
        a, b = span(s * NAVE, REAR_X + s * REAR)
        front.boards(a, b, BOARDS, 5.75)
        front.upstand(REAR_X + s * (REAR - 0.07), BOARDS, 5.75, 0.07)
    # ribbed sheets in the strip of gable above the roof of the nave
    for s in (-1, 1):
        for k in range(28):
            u = s * (0.02 + 0.18 * k)
            z0 = max(5.75, NAVE_RIDGE - NAVE_PITCH * abs(u) - 0.05)
            z1 = REAR_RIDGE - 0.1 - REAR_PITCH * (abs(u) + 0.12)
            if z1 - z0 > 0.1:
                front.strip("clad", *span(u, u + s * 0.13), z0, z1, 0.03)
    front.flat("trim", pointed(0.5, 0.85, 2.9, 0.4, 4), -4.45, 0.05)
    front.flat("door", pointed(0.39, 0.66, 2.9, 0.4, 4), -4.45, 0.06)
    w.put(front, 0, (0.0, REAR_FRONT))
    # the hood over that door
    w.m.prism("roof", [(-NAVE, 4.97), (-NAVE, 4.9), (-5.1, 3.64), (-5.1, 3.71)], "y", 0.3, REAR_FRONT)  # noqa: E501  # fmt: skip
    w.m.prism("trim", [(-NAVE, 4.95), (-NAVE, 4.75), (-5.06, 3.5), (-5.06, 3.7)], "y", 0.27, 0.33)
    w.m.prism("trim", [(-NAVE, 3.15), (-NAVE, 3.28), (-4.55, 4.03), (-4.65, 3.95)], "y", 0.27, 0.35)

    back = _Wall("back")
    back.boards(-REAR, REAR, BOARDS, REAR_RIDGE - 0.15, _gable(0.0, REAR_RIDGE, REAR_PITCH, REAR))
    for s in (-1, 1):
        back.upstand(s * (REAR - 0.07), BOARDS, eave - 0.05, 0.07)
    w.put(back, 180, (REAR_X, BACK))


def _side_porch(w: _Wall) -> None:
    x0, x1, tip, half = NAVE, 6.1, 6.28, 1.36
    under = PORCH_TOP - 0.06
    low = under - PORCH_PITCH * half
    w.box("plinth", x0, x1 + 0.02, PORCH_Y - half - 0.02, PORCH_Y + half + 0.02, FOOT, 1.6)
    w.m.prism("wall", [(PORCH_Y - half, 1.5), (PORCH_Y + half, 1.5), (PORCH_Y + half, low), (PORCH_Y, under), (PORCH_Y - half, low)], "x", x0, x1)  # noqa: E501  # fmt: skip
    _roof(w, "x", PORCH_Y, PORCH_TOP, PORCH_PITCH, PORCH_EAVE, (x0, tip))
    _barge(w, "x", PORCH_Y, PORCH_TOP, PORCH_PITCH, PORCH_EAVE - 0.03, tip, 0.24)
    gable = _Wall("gable")
    gable.boards(-half, half, 1.6, PORCH_TOP - 0.15, _gable(0.0, PORCH_TOP, PORCH_PITCH, half))
    gable.lancet(-0.05, 0.28, 2.45, 4.28, 0.19, 2)
    for s in (-1, 1):
        gable.upstand(s * (half - 0.05), 1.6, low)
    w.put(gable, 90, (x1, PORCH_Y))
    king = _Wall("king")
    _king(king, PORCH_TOP, 4.72, 0.42, 4.5, (0.2, 4.85))
    w.put(king, 90, (tip, PORCH_Y))
    w.m.rod("trim", (tip, PORCH_Y, PORCH_TOP - 0.1), (tip, PORCH_Y, 5.8), 0.05, 0.015, 6)
    for s in (-1, 1):
        side = _Wall("side")
        side.boards(0.0, x1 - x0, 1.6, low)
        at = 4.81 - x0 if s < 0 else x1 - 4.81
        if s < 0:
            side.strip("trim", at - 0.42, at + 0.42, 1.5, 3.5, 0.045)
            side.strip("door", at - 0.33, at + 0.33, 1.52, 3.42, 0.055)
        w.put(side, 0 if s < 0 else 180, (x0 if s < 0 else x1, PORCH_Y + s * half))


def _lean(x: float) -> float:
    """The low roof at the back right, in the middle of its length."""
    return 6.92 - 0.287 * x


def _annexe(w: _Wall) -> None:
    x0, x1, x2, y0, y1, y2 = REAR_X + REAR - 0.1, 10.19, 11.1, 7.2, 10.0, BACK - 0.03
    for a, b, c, d in ((x0, x1, y0, y2), (x1 - 0.05, x2, y0, y1)):
        w.box("plinth", a, b + 0.02, c - 0.02, d + 0.02, FOOT, 1.4)
        w.m.prism("wall", [(a, 1.4), (b, 1.4), (b, _lean(b) - 0.06), (a, _lean(a) - 0.06)], "y", c, d)  # noqa: E501  # fmt: skip
    for b, c, d in ((x2 + 0.2, y0 - 0.14, y1 + 0.1), (x1 + 0.13, y1, y2 + 0.2)):
        w.m.prism("roof", [(x0, _lean(x0)), (b, _lean(b)), (b, _lean(b) - 0.06), (x0, _lean(x0) - 0.06)], "y", c, d)  # noqa: E501  # fmt: skip
        w.box("trim", b - 0.03, b + 0.07, c, d, _lean(b) - 0.13, _lean(b) - 0.02)
    b = x2 + 0.17
    w.m.prism("trim", [(x0, _lean(x0) - 0.02), (x0, _lean(x0) - 0.25), (b, _lean(b) - 0.25), (b, _lean(b) - 0.02)], "y", y0 - 0.16, y0 - 0.1)  # noqa: E501  # fmt: skip

    front = _Wall("front")
    front.boards(x0, x2, 1.45, 5.2, lambda z: (x0, (6.8 - z) / 0.287))
    front.upstand(5.93, 1.45, 4.9, 0.1)
    front.strip("trim", 6.41, 7.47, 1.45, 3.55, 0.045)
    front.strip("dark", 6.51, 7.37, 1.45, 3.45, 0.055)
    w.put(front, 0, (0.0, y0))
    for turn, at, long, top in (
        (90, (x2, y0), y1 - y0, _lean(x2)),
        (90, (x1, y1), y2 - y1, _lean(x1)),
        (180, (x2, y1), x2 - x1, _lean(x2)),
    ):
        side = _Wall("side")
        side.boards(0.0, long, 1.45, top - 0.1)
        for u in (0.05, long - 0.05):
            side.upstand(u, 1.45, top - 0.1)
        w.put(side, turn, at)
    back = _Wall("back")
    back.boards(0.0, x1 - x0, 1.45, 5.2, lambda z: (x1 - (6.8 - z) / 0.287, x1 - x0))
    w.put(back, 180, (x1, y2))

    # The verandah in front of it
    f0, f1 = 5.25, x2 + 0.2
    w.m.prism("roof", [(5.15, 3.71), (7.2, 4.15), (7.2, 4.09), (5.15, 3.65)], "x", f0, f1)
    w.box("trim", f0 - 0.02, f1, 5.07, 5.19, 3.59, 3.7)
    w.box("trim", 5.45, x2, 5.25, 5.36, 3.44, 3.6)
    w.box("plinth", 5.45, x2, 5.2, y0, FOOT, 1.38)
    posts = (5.77, 7.6, 9.3, 11.03)
    for x in posts:
        w.box("sash", x - 0.05, x + 0.05, 5.25, 5.35, 1.38, 3.45)
        w.box("sash", x - 0.08, x + 0.08, 5.22, 5.38, 3.07, 3.16)
        arch = _Wall("arch")
        for s in (-1, 1):
            line = [(s * 0.05, 3.17), (s * 0.12, 3.33), (s * 0.24, 3.41), (s * 0.42, 3.44)]
            arch.curve("sash", line, 0.02, 0.02, 0.0)
        w.put(arch, 0, (x, 5.3))
    for a, b in pairwise(posts[1:]):
        w.box("sash", a, b, 5.27, 5.33, 2.07, 2.13)
        w.box("sash", a, b, 5.28, 5.32, 1.47, 1.51)
        n = round((b - a) / 0.13)
        for k in range(1, n):
            x = a + (b - a) * k / n
            w.box("sash", x - 0.014, x + 0.014, 5.286, 5.314, 1.5, 2.08)


def build() -> Model:
    w = _Wall("st_john_parnell")
    _nave(w)
    _front(w)
    _tower(w)
    _rear(w)
    _side_porch(w)
    _annexe(w)
    return w.m.placed(TURN, CENTRE)
