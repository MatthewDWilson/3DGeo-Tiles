# SPDX-License-Identifier: AGPL-3.0-or-later
"""Knox Church, Dunedin (R. A. Lawson, opened in 1876).

The record beside this file (``knox_church_dunedin.json``) gives the sources, the rights and
the position.

Built in the church's own axes and turned at the end: x runs across the church, to the right
as seen from the front, from the middle of the nave; y runs along the nave towards the back
(north-north-east). Heights are metres above the anchor.

**Measured** in the open 2021 Dunedin LiDAR: the roofs, the outline, the tower, the spire and
the places and heights of the pinnacles.

**Measured from photographs:** the windows, the doors, the buttresses and the tips, in one
photograph of about 1906 and two of 2023. The cameras' places were worked out from points that
LiDAR also measured.

**Simplified or left out:** window tracery, carvings, crockets, the ridge ornaments, the steps,
lamps and fences. The small roof vents in the old photographs are left out, because the LiDAR
and the photographs of 2023 don't show them. The west side below the roofs is a copy of the
street side, and the back has plain walls. A low block with a flat roof behind the church is
left out: it is probably an extension of 2001, whose designer isn't named.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.church import Church, disc, pointed
from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Walls, span

#: The spire's axis, which is the anchor, in the church's own axes.
TOWER = (9.43, -13.2)
#: Anticlockwise from east to the x axis.
TURN_DEG = -19.7
#: The foot goes this far below the anchor, so that no gap shows on uneven ground.
FOOT = -1.0
#: The nave: its ridge, the slope of the roofs, half its width, and its two ends.
RIDGE, SLOPE, HALF, FRONT, BACK = 19.84, 1.28, 7.9, -13.1, 16.0
#: The transepts: their middle along the nave, half their width, their ridge and end walls.
CROSS_Y, CROSS_HALF, CROSS_RIDGE, CROSS_X = 5.55, 6.2, 17.97, 11.5
#: The street porch and the stair room: how far out their end walls stand.
PORCH, PORCH_Y, ROOM = 12.55, -8.65, -10.9

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#5d5a56", 0.95),
    "trim": ("#c8c1ae", 0.88),
    "spire": ("#a9a496", 0.9),
    "slate": ("#5b5a5a", 0.8),
    "glass": ("#363b42", 0.3),
    "louvre": ("#3f3d3a", 0.9),
    "door": ("#33413b", 0.7),
    "metal": ("#3a3a3a", 0.6),
}

#: A buttress step: how deep, its height in front and its height at the wall.
Steps = list[tuple[float, float, float]]
#: Round lights in the head of a window: place across, height and radius.
Rounds = tuple[tuple[float, float, float], ...]


class _Knox:
    def __init__(self, model: Model) -> None:
        self.m, self.k, self.w = model, Church(model, FOOT), Walls(model)

    def light(self, axis: str, at: float, face: float, out: int, half: float, sill: float, apex: float, material: str = "glass", rise: float = 0.0, frame: float = 0.22, bars: int = 1, rounds: Rounds | None = None) -> None:  # noqa: E501  # fmt: skip
        """A pointed window with a stone surround and upright bars."""
        rise = rise or 1.6 * half
        spring = apex - rise
        for mat, grow, deep in (("trim", frame, 0.08), (material, 0.0, 0.12)):
            section = pointed(half + grow, rise + grow * 1.2, spring, sill - grow)
            self.k.plate(mat, section, axis, at, face, out, deep)
        for i in range(1, bars + 1):
            u = -half + 2 * half * i / (bars + 1)
            top = spring + rise * (0.62 if rounds is None else 0.2) * (1 - abs(u) / half)
            bar = [(u - 0.05, sill), (u + 0.05, sill), (u + 0.05, top), (u - 0.05, top)]
            self.k.plate("trim", bar, axis, at, face, out, 0.17)
        for u, z, radius in rounds or ():  # the round lights in the head
            for mat, size, deep in (("trim", radius + 0.09, 0.16), (material, radius, 0.19)):
                ring = [(u + dx, dz) for dx, dz in disc(size, z)]
                self.k.plate(mat, ring, axis, at, face, out, deep)

    def band(self, axis: str, at: float, face: float, out: int, half: float, z: float, tall: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        section = [(-half, z), (half, z), (half, z + tall), (-half, z + tall)]
        self.k.plate("trim", section, axis, at, face, out, 0.1)

    def pier(self, axis: str, at: float, face: float, out: int, width: float, steps: Steps, material: str = "wall") -> None:  # noqa: E501  # fmt: skip
        """A buttress in steps, with pale sloping tops and pale corner stones."""
        along, half = "y" if axis == "x" else "x", width / 2
        low = FOOT if material == "wall" else 15.6
        for i, (deep, front, back) in enumerate(steps):
            wall, edge, lip = face - 0.1 * out, face + out * deep, face + out * (deep + 0.06)
            section = [(wall, low), (edge, low), (edge, front), (wall, back)]
            self.m.prism(material, section, along, at - half, at + half)
            inner = steps[i + 1][0] if i + 1 < len(steps) else 0.0
            z = front + (back - front) * (deep - inner) / deep
            step = face + out * inner
            cap = [(step, z), (lip, front - 0.05), (lip, front + 0.07), (step, z + 0.12)]
            self.m.prism("trim", cap, along, at - half - 0.05, at + half + 0.05)
            for u in (-half, half - 0.2) if material == "wall" else ():
                strip = [(u, low), (u + 0.2, low), (u + 0.2, front - 0.05), (u, front - 0.05)]
                self.k.plate("trim", strip, axis, at, face + out * deep, out, 0.03)
            low = front

    def gable(self, axis: str, at: float, face: float, out: int, half: float, eave: float, top: float, inner: float, material: str = "wall") -> None:  # noqa: E501  # fmt: skip
        """A small gable, with its roof running back to ``inner``."""
        rows = [(at - half, eave), (at + half, eave), (at, top)]
        self.m.prism(material, rows, axis, face - 0.35 * out, face)
        self.m.prism("slate", [(u, z - 0.12) for u, z in rows], axis, inner, face - 0.3 * out)
        self.k.coping(axis, at, half, eave, top, face - 0.35 * out, face + 0.08 * out, 0.1)

    def cross(self, x: float, y: float, foot: float, top: float, axis: str) -> None:
        self.m.tapered("trim", (x, y), [(0.3, foot), (0.12, foot + 0.75), (0.08, top)])
        c, at = (x, y) if axis == "y" else (y, x)
        z = top - 0.45
        self.m.prism("trim", [(c - 0.4, z - 0.12), (c + 0.4, z - 0.12), (c + 0.4, z + 0.12),
                              (c - 0.4, z + 0.12)], axis, at - 0.08, at + 0.08)  # fmt: skip

    def finial(self, x: float, y: float, top: float, material: str = "trim") -> None:
        self.m.tapered(material, (x, y), [(0.06, top - 0.9), (0.15, top - 0.5), (0.15, top - 0.38),
                                          (0.04, top)])  # fmt: skip


def _nave(s: _Knox) -> None:
    k, eave = s.k, RIDGE - SLOPE * HALF
    k.body("y", 0.0, HALF, eave, RIDGE, FRONT, BACK, 0.25)
    k.roof("y", 0.0, HALF, eave, RIDGE, FRONT + 0.3, BACK - 0.3)
    k.coping("y", 0.0, HALF, eave, RIDGE, FRONT + 0.4, FRONT - 0.05, 0.5)
    k.coping("y", 0.0, HALF, eave, RIDGE, BACK - 0.4, BACK + 0.05, 0.5)
    s.cross(0.0, FRONT + 0.25, RIDGE, 23.1, "y")
    s.m.tapered("trim", (0.0, BACK - 0.05), [(0.4, RIDGE - 0.6), (0.36, RIDGE + 1.8),
                                             (0.1, 22.5)])  # fmt: skip
    face = FRONT + 0.15
    s.light("y", 0.0, face, -1, 1.7, 7.0, 15.2, rise=3.2, frame=0.5, bars=5,
            rounds=((-0.75, 12.95, 0.5), (0.75, 12.95, 0.5), (0.0, 14.05, 0.42)))  # fmt: skip
    s.band("y", 0.0, face, -1, 2.1, 16.95)
    s.light("y", 0.0, face, -1, 0.55, 17.1, 18.5, "louvre", bars=2)
    for x in (-1, 1):
        s.band("y", x * 4.5, face, -1, 1.4, 11.9)
        s.light("y", x * 0.8, face, -1, 0.5, 1.6, 5.1)
        s.light("y", x * 4.9, face, -1, 0.75, 2.6, 9.9, rise=1.5, bars=2)
        s.pier("y", x * 2.65, face, -1, 0.75, [(0.75, 7.9, 8.6), (0.4, 12.0, 12.1)])
        s.gable("y", x * 2.65, face - 0.45, -1, 0.42, 12.0, 13.2, face + 0.1, "trim")


def _transepts(s: _Knox) -> None:
    k, eave = s.k, CROSS_RIDGE - SLOPE * CROSS_HALF
    k.body("x", CROSS_Y, CROSS_HALF, eave, CROSS_RIDGE, -CROSS_X, CROSS_X, 0.1)
    k.roof("x", CROSS_Y, CROSS_HALF, eave, CROSS_RIDGE, 0.3 - CROSS_X, CROSS_X - 0.3)
    for x in (-1, 1):
        face = x * (CROSS_X - 0.15)
        k.coping("x", CROSS_Y, CROSS_HALF, eave, CROSS_RIDGE, face - 0.4 * x, face + 0.05 * x, 0.3)
        s.cross(face - 0.15 * x, CROSS_Y, CROSS_RIDGE, 20.0, "x")
        s.light("x", CROSS_Y, face, x, 1.3, 2.7, 12.4, rise=2.6, frame=0.45, bars=4,
                rounds=((-0.6, 10.6, 0.38), (0.6, 10.6, 0.38), (0.0, 11.5, 0.3)))  # fmt: skip
        s.band("x", CROSS_Y, face, x, 2.75, 14.2)
        s.light("x", CROSS_Y, face, x, 0.5, 14.35, 15.6, "louvre", bars=2)
        for u in (-1, 1):
            at = CROSS_Y + u * 3.95
            s.light("x", at, face, x, 0.6, 2.7, 9.3, rise=1.2, frame=0.35)
            at = CROSS_Y + u * 2.3
            s.pier("x", at, face, x, 0.62, [(1.35, 4.6, 5.2), (0.95, 7.3, 8.1)])
            s.gable("x", at, face + 0.45 * x, x, 0.4, 9.7, 10.8, face - 0.1 * x, "trim")
            k.plate("trim", [(-0.3, 8.0), (0.3, 8.0), (0.3, 9.7), (-0.3, 9.7)], "x", at, face, x,
                    0.4)  # fmt: skip
            _turret(s, x * 11.2, CROSS_Y + u * 5.7, x, u)
            _corner(s, x, u)


def _corner(s: _Knox, x: int, u: int) -> None:
    """The small gable that stands slantwise between the nave and a transept."""
    part = _Knox(Model("corner"))
    part.w.box("wall", -1.25, 1.25, 0.0, 2.6, FOOT, 10.85)
    part.gable("y", 0.0, 0.0, -1, 1.3, 10.85, 12.5, 2.6)
    part.light("y", 0.0, 0.0, -1, 0.2, 10.9, 11.8, "louvre", frame=0.22, bars=0)
    part.finial(0.0, 0.15, 13.5)
    turned = part.m.placed(math.degrees(math.atan2(x, -u)), (0.0, 0.0))
    s.m.solids += turned.placed(0.0, (-8.45 * x, -CROSS_Y - 7.05 * u)).solids


def _turret(s: _Knox, x: float, y: float, sx: int, sy: int) -> None:
    """The pinnacle on a corner of a transept, over its two buttresses."""
    m, k = s.m, s.k
    steps: Steps = [(1.2, 4.6, 5.2), (0.85, 7.3, 8.1), (0.5, 9.9, 10.4)]
    s.pier("x", y, sx * (CROSS_X - 0.15), sx, 0.75, steps)
    s.pier("y", x, y + sy * 0.3, sy, 0.75, steps)
    m.tapered("trim", (x, y), [(0.45, 9.0), (0.45, 12.6), (0.34, 13.1), (0.34, 14.3),
                               (0.4, 14.35), (0.08, 15.75)])  # fmt: skip
    s.finial(x, y, 16.25)
    for axis, along, across in (("x", y, x), ("y", x, y)):
        for out in (-1, 1):
            k.coping(axis, along, 0.42, 12.2, 13.0, across + 0.35 * out, across + 0.55 * out, 0.05)


def _porch(s: _Knox) -> None:
    """The street door between the tower and the transept, with the low aisle beside it."""
    k, y = s.k, PORCH_Y
    k.body("x", y, 3.0, 6.55, 11.0, 6.0, PORCH, 0.2)
    k.roof("x", y, 3.0, 6.55, 11.0, 4.5, PORCH - 0.35)
    face = PORCH - 0.15
    k.coping("x", y, 3.0, 6.9, 11.0, face - 0.4, face + 0.05, 0.2)
    for half, grow, mat in ((1.95, 0.1, "trim"), (1.55, 0.14, "wall"), (1.4, 0.18, "trim")):
        k.plate(mat, pointed(half, half * 1.33, 5.2, 0.9), "x", y, face, 1, grow)
    k.plate("glass", pointed(0.8, 1.05, 5.0, 4.6), "x", y, face, 1, 0.22)
    k.plate("door", [(-0.8, 0.9), (0.8, 0.9), (0.8, 4.3), (-0.8, 4.3)], "x", y, face, 1, 0.22)
    s.band("x", y, face, 1, 2.0, 8.3)
    s.light("x", y, face, 1, 0.5, 8.6, 9.8, frame=0.35, bars=0)
    for u in (-1, 1):
        s.pier("x", y + u * 2.85, face, 1, 0.7, [(0.8, 2.6, 2.8), (0.65, 5.0, 5.05)])
        s.gable("x", y + u * 2.85, face + 0.7, 1, 0.42, 5.0, 6.2, face - 0.1, "trim")
    _aisle(s, 1, 11.7, -5.9, -0.5, 7.4)
    wall = 11.7
    for i in range(5):
        k.plate("louvre", pointed(0.33, 0.4, 5.75, 5.6), "x", -4.95 + 0.85 * i, wall + 0.03, 1, 0.1)
    s.light("x", -3.6, wall, 1, 0.75, 2.5, 4.9, rise=0.7, frame=0.3, bars=2)


def _aisle(s: _Knox, x: int, wall: float, y0: float, y1: float, top: float) -> None:
    """A low lean-to beside the nave, behind a parapet."""
    m, a, b = s.m, x * 7.0, x * wall
    m.prism("wall", [(a, FOOT), (b, FOOT), (b, 5.0), (a, top)], "y", y0, y1)
    m.prism("slate", [(a, top - 0.1), (b, 4.9), (b, 5.05), (a, top + 0.05)], "y", y0, y1)
    s.w.box("trim", *span(b - 0.3 * x, b + 0.08 * x), y0, y1, 4.9, 6.45)


def _room(s: _Knox) -> None:
    """The stair room on the uphill side of the front, with four gables."""
    k, x, y, half = s.k, -9.1, -9.85, 2.85
    front, back = -13.55, -6.3
    k.body("y", x, 1.65, 10.8, 12.8, front, back, 0.05)
    k.roof("y", x, 1.65, 10.8, 12.8, front + 0.3, back - 0.2)
    k.body("x", y, half, 10.5, 14.0, ROOM, -6.5, 0.05)
    k.roof("x", y, half, 10.5, 14.0, ROOM + 0.3, -4.7)
    face = front + 0.15
    k.coping("y", x, 1.65, 10.8, 12.8, face + 0.35, face - 0.05, 0.2)
    s.light("y", x, face, -1, 0.6, 7.3, 9.9, frame=0.3)
    s.band("y", x, face, -1, 1.6, 6.8)
    s.light("y", x, face, -1, 0.75, 0.6, 5.6, "door", frame=0.4, bars=0)
    west = ROOM + 0.15
    k.coping("x", y, half, 10.5, 14.0, west + 0.35, west - 0.05, 0.2)
    s.finial(west + 0.1, y, 14.9)
    s.light("x", y, west, -1, 0.75, 5.0, 8.9, frame=0.35)
    s.band("x", y, west, -1, 2.6, 4.2)
    s.band("x", y, west, -1, 1.4, 11.7)
    s.light("x", -3.4, -7.5, -1, 0.75, 4.5, 8.0, frame=0.3)


def _rear(s: _Knox) -> None:
    """The lower wing across the back."""
    k = s.k
    k.body("x", 17.5, 3.15, 6.0, 10.1, -10.1, 10.2, 0.1)
    k.roof("x", 17.5, 3.15, 6.0, 10.1, -9.8, 9.9)
    k.coping("x", 17.5, 3.15, 6.0, 10.1, -9.6, -10.0, 0.25)
    k.coping("x", 17.5, 3.15, 6.0, 10.1, 9.7, 10.1, 0.25)
    for x in (-1, 1):
        _aisle(s, x, 10.1, 11.5, 14.8, 7.2)
    s.light("x", 17.5, 10.05, 1, 0.75, 2.5, 6.8, frame=0.3)
    k.body("y", 0.1, 4.7, 9.4, 15.3, 15.0, 18.6, 0.1)
    k.roof("y", 0.1, 4.7, 9.4, 15.3, 15.0, 18.5)


def _tower(s: _Knox) -> None:
    m, k, (x0, y0) = s.m, s.k, TOWER
    m.tapered("trim", TOWER, [(3.0, FOOT), (3.0, 1.4), (2.5, 2.9), (2.5, 3.0)])
    m.tapered("wall", TOWER, [(2.45, FOOT), (2.45, 15.3)])
    m.tapered("trim", TOWER, [(2.6, 15.1), (2.6, 15.35), (2.2, 15.95)])
    m.tapered("trim", TOWER, [(2.2, 15.5), (2.2, 21.4), (2.5, 21.6), (2.5, 21.95), (2.0, 22.0)])
    for axis, along, across in (("x", y0, x0), ("y", x0, y0)):
        for out in (-1, 1):
            hidden = (axis, out) in {("y", 1), ("x", -1)}
            face = across + 2.45 * out
            for z in (3.0, 8.45):
                s.band(axis, along, face, out, 1.9, z, 0.2)
            if (axis, out) != ("y", 1):
                if not hidden:
                    s.light(axis, along, face, out, 0.95, 3.3, 7.4, rise=1.5, frame=0.3, bars=2,
                            rounds=((0.0, 6.65, 0.36),))  # fmt: skip
                s.light(axis, along, face, out, 0.65, 8.8, 12.4, rise=1.15, frame=0.42)
                k.coping(axis, along, 1.4, 11.9, 15.1, face - 0.1 * out, face + 0.25 * out, 0.1)
                x, y = (face + 0.1 * out, along) if axis == "x" else (along, face + 0.1 * out)
                s.finial(x, y, 16.6)
            for u in (-2.05, 2.05):
                s.pier(axis, along + u, face, out, 0.9,
                       [(0.95, 2.6, 3.2), (0.75, 8.2, 9.2), (0.45, 15.2, 15.6)])  # fmt: skip
            _belfry(s, axis, along, across + 2.2 * out, out)
            _lucarne(s, axis, along, across, out)
    for sx in (-1, 1):
        for sy in (-1, 1):
            _pinnacle(s, x0 + 2.12 * sx, y0 + 2.12 * sy)
    # the spire: a half width of 0.081 m for each metre below 47.9 m
    m.tapered("spire", TOWER, [(2.08, 21.9), (0.24, 44.7)], 8)
    m.tapered("trim", TOWER, [(0.22, 44.6), (0.36, 44.8), (0.36, 45.0), (0.1, 45.2)], 8)
    m.tapered("metal", TOWER, [(0.05, 45.1), (0.05, 47.0)])
    for turn in (0.0, math.pi / 2):
        dx, dy = 0.35 * math.cos(turn), 0.35 * math.sin(turn)
        lo, hi = (x0 - dx - 0.04, y0 - dy - 0.04), (x0 + dx + 0.04, y0 + dy + 0.04)
        s.w.box("metal", lo[0], hi[0], lo[1], hi[1], 45.8, 45.9)


def _belfry(s: _Knox, axis: str, along: float, face: float, out: int) -> None:
    """Three louvred openings under a row of small arches."""
    for u in (-0.85, 0.0, 0.85):
        s.light(axis, along + u, face, out, 0.33, 15.9, 19.25, "louvre", frame=0.1, bars=0)
    for i in range(5):
        section = pointed(0.2, 0.35, 21.0, 19.9)
        s.k.plate("wall", section, axis, along - 1.24 + 0.62 * i, face, out, 0.05)
    for u in (-2.05, 2.05):
        s.pier(axis, along + u, face, out, 0.8, [(0.3, 18.5, 19.5)], "trim")


def _lucarne(s: _Knox, axis: str, along: float, across: float, out: int) -> None:
    """A tall gabled window at the foot of the spire, and the small gable high above it."""
    m, k, face = s.m, s.k, across + 2.0 * out
    body = [(along - 0.62, 21.9), (along + 0.62, 21.9), (along + 0.62, 26.0), (along, 27.9),
            (along - 0.62, 26.0)]  # fmt: skip
    m.prism("spire", body, axis, across + 0.6 * out, face)
    k.coping(axis, along, 0.65, 26.0, 27.9, face - 0.3 * out, face + 0.08 * out, 0.1)
    s.light(axis, along, face, out, 0.27, 23.3, 26.7, "louvre", frame=0.1)
    x, y = (face - 0.1 * out, along) if axis == "x" else (along, face - 0.1 * out)
    m.tapered("trim", (x, y), [(0.15, 27.6), (0.1, 28.8)])
    s.finial(x, y, 29.6)
    high = across + 1.12 * out
    rows = [(along - 0.25, 34.0), (along + 0.25, 34.0), (along, 35.2)]
    m.prism("trim", rows, axis, across + 0.3 * out, high + 0.12 * out)


def _pinnacle(s: _Knox, x: float, y: float) -> None:
    m, k = s.m, s.k
    m.tapered("trim", (x, y), [(0.48, 15.5), (0.48, 22.4), (0.52, 22.45), (0.4, 22.6),
                               (0.4, 24.9), (0.52, 25.0), (0.1, 26.5)])  # fmt: skip
    s.finial(x, y, 27.1)
    for axis, along, across in (("x", y, x), ("y", x, y)):
        for out in (-1, 1):
            k.opening(axis, along, across + 0.4 * out, out, 0.16, 22.9, 24.1, "louvre", 0.05)


def build() -> Model:
    """The church on the map grid, with the spire's axis and the anchor height at 0."""
    s = _Knox(Model("knox_church_dunedin"))
    _nave(s)
    _transepts(s)
    _porch(s)
    _room(s)
    _rear(s)
    _tower(s)
    return s.m.placed(TURN_DEG, TOWER)
