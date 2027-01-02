# SPDX-License-Identifier: AGPL-3.0-or-later
"""St James Church, Franz Josef, on the West Coast (Turnbull and Rule, 1931).

Sizes: the roofs come from LiDAR of the West Coast, and the walls, the openings and the timbers from
photographs of 2020 whose cameras were worked out from it. In this file, heights count from just
below the ground. The front is the end with the tower, which looks north. The plan's x axis runs to
the right as seen from there, from the ridge of the nave, and y goes into the building
(ADR 0156)."""

from __future__ import annotations

from collections.abc import Callable
from functools import partial
from itertools import pairwise

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, span

MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#e6e6e1", 0.75),
    "timber": ("#303934", 0.7),
    "roof": ("#76767b", 0.5),
    "cap": ("#8b8b91", 0.45),
    "door": ("#232a27", 0.6),
    "slat": ("#3d4843", 0.7),
    "glass": ("#39424a", 0.2),
    "stone": ("#67645b", 0.95),
    "concrete": ("#98938a", 0.9),
    "plaque": ("#cfc5a5", 0.8),
}

DATUM = 156.65
TURN = 177.957
CENTRE = (0.433, 0.0)
FOOT = -0.3  # the bottom of the model

BOARDS = 0.58  # the foot of the boards, on stones
DADO = (1.48, 1.61)
RIDGE, PITCH, NAVE, EAVE = 7.39, 1.105, 3.16, 3.72
NORTH, SOUTH, VERGE_N, VERGE_S = -7.36, 3.55, -7.83, 3.92
ARM, ARM_EAVE, ARM_N, ARM_S = 5.17, 5.66, -1.66, 1.36
ARM_Y, ARM_RIDGE, ARM_PITCH, ARM_HALF = -0.15, 5.28, 1.009, 2.04
APSE: Section = [(-2.17, 3.4), (2.17, 3.4), (2.17, 4.86), (1.16, 5.94), (-1.16, 5.94), (-2.17, 4.86)]  # noqa: E501  # fmt: skip
TOWER, TOWER_N, TOWER_S = (-1.63, 1.39), -10.42, -7.35
TOWER_LOW = 5.0  # where the boards of its south side start, above the nave's roof
BAND = (4.72, 4.86)
PORCH, PORCH_RIDGE, PORCH_PITCH = 8.91, 4.29, 0.9

Top = Callable[[float], float]


class _Wall(Boarded):
    """A wall in its own axes: x to the right as seen from outside."""

    def board(self, at: float, z0: float, z1: float, half: float = 0.033) -> None:
        self.strip("timber", at - half, at + half, z0, z1, 0.025)

    def rail(self, a: float, b: float, zs: tuple[float, float] = DADO, out: float = 0.045) -> None:
        self.box("timber", a, b, -out, 0.02, *zs)

    def boards(self, ats: list[float], top: Top, gaps: list[tuple[float, float, float, float]]) -> None:  # noqa: E501  # fmt: skip
        """Battens from the stones to ``top``, cut by the openings in ``gaps``: from, to, sill and
        head."""
        for at in ats:
            cuts = [(z0, z1) for a, b, z0, z1 in gaps if a < at < b]
            low = BOARDS
            for z0, z1 in [*sorted(cuts), (top(at), 0.0)]:
                if z0 - low > 0.05:
                    self.board(at, low, z0)
                low = z1

    def casement(self, at: float, sill: float, peak: float, rows: int) -> None:
        """A window of two leaves with a low pointed head, in a white surround."""
        spring = peak - 0.14
        self.strip("wall", at - 0.46, at + 0.46, DADO[1], peak + 0.05, 0.03)
        for s in (-1, 1):

            def leaf(d: float, lift: float, s: int = s) -> Section:
                q = [(0.03 + d, sill + d), (0.4 - d, sill + d), (0.4 - d, spring - d), (0.25, peak - 0.035 - d * 1.1), (0.03 + d, peak - d * 1.1)]  # noqa: E501  # fmt: skip
                return [(s * u, z + lift) for u, z in (q if s > 0 else q[::-1])]

            self.flat("timber", leaf(0.0, 0.0), at, 0.045)
            self.flat("glass", leaf(0.045, 0.0), at, 0.052)
            u = at + s * 0.215
            self.strip("timber", u - 0.009, u + 0.009, sill + 0.04, peak - 0.07, 0.06)
            for k in range(1, rows):
                z = sill + k * (spring - sill) / rows
                self.strip("timber", at + min(s * 0.07, s * 0.36), at + max(s * 0.07, s * 0.36), z - 0.009, z + 0.009, 0.06)  # noqa: E501  # fmt: skip

    def louvre(self, at: float, half: float, z0: float, z1: float) -> None:
        """The opening of the bell stage: seven slats either side of a post."""
        self.strip("door", at - half, at + half, z0, z1, 0.03)
        step = (z1 - z0 - 0.1) / 7
        for k in range(7):
            z = z0 + 0.05 + k * step
            self.m.prism("slat", [(0.02, z + step), (-0.03, z + step), (-0.1, z + 0.03), (0.02, z + 0.03)], "x", at - half + 0.03, at + half - 0.03)  # noqa: E501  # fmt: skip
        self.strip("timber", at - 0.025, at + 0.025, z0, z1, 0.115)

    def brace(self, a: tuple[float, float], b: tuple[float, float], half: float = 0.035, out: float = 0.03) -> None:  # noqa: E501  # fmt: skip
        self.bar("timber", a, b, half, out)


def _nave_top(u: float) -> float:
    return RIDGE - 0.09 - PITCH * (abs(u) + 0.03)


def _arm_top(u: float, centre: float) -> float:
    return ARM_RIDGE - 0.09 - ARM_PITCH * (abs(u - centre) + 0.03)


def _slopes(w: _Wall, axis: str, centre: float, ridge: float, pitch: float, half: float, ends: tuple[float, float], inner: float = 0.0) -> None:  # noqa: E501  # fmt: skip
    """The two slopes of a gabled roof, 7 cm thick, from ``inner`` to ``half`` from the ridge."""
    for s in (-1, 1):
        top = [(centre + s * d, ridge - pitch * d) for d in (inner, half)]
        w.m.prism("roof", [*top, *((a, z - 0.07) for a, z in reversed(top))], axis, *ends)


def _barge(w: _Wall, axis: str, centre: float, ridge: float, pitch: float, half: float, ends: tuple[float, float], inner: float = 0.0, deep: float = 0.26) -> None:  # noqa: E501  # fmt: skip
    """The boards along the edge of a gable, cut level at the foot."""
    top, foot = ridge - 0.03, ridge - 0.03 - pitch * half
    for s in (-1, 1):
        w.m.prism("timber", [(centre + s * inner, top - pitch * inner), (centre + s * half, foot), (centre + s * (half - deep / pitch), foot), (centre + s * inner, top - pitch * inner - deep)], axis, *ends)  # noqa: E501  # fmt: skip


def _roofs(w: _Wall) -> None:
    nave = (0.0, RIDGE, PITCH, EAVE)
    verge = (0.0, RIDGE, PITCH, EAVE + 0.12)
    _slopes(w, "y", *nave, (TOWER_S - 0.03, VERGE_S))
    _slopes(w, "y", *nave, (VERGE_N, TOWER_S - 0.03), 1.3)
    _barge(w, "y", *verge, (VERGE_N - 0.03, VERGE_N + 0.03), 1.3)
    _barge(w, "y", *verge, (VERGE_S - 0.03, VERGE_S + 0.03))
    w.m.prism("cap", [(-0.13, RIDGE - 0.12), (0.13, RIDGE - 0.12), (0.0, RIDGE + 0.03)], "y", TOWER_S, VERGE_S)  # noqa: E501  # fmt: skip
    foot = RIDGE - PITCH * EAVE
    for s in (-1, 1):
        arm = (ARM_Y, ARM_RIDGE, ARM_PITCH, ARM_HALF)
        _slopes(w, "x", *arm, span(s * 1.7, s * ARM_EAVE))
        _barge(
            w,
            "x",
            *arm[:3],
            ARM_HALF + 0.1,
            span(s * (ARM_EAVE - 0.03), s * (ARM_EAVE + 0.03)),
            deep=0.24,
        )
        w.m.prism("cap", [(ARM_Y - 0.13, ARM_RIDGE - 0.11), (ARM_Y + 0.13, ARM_RIDGE - 0.11), (ARM_Y, ARM_RIDGE + 0.03)], "x", *span(s * 1.8, s * ARM_EAVE))  # noqa: E501  # fmt: skip
        gutter = ARM_RIDGE - ARM_PITCH * ARM_HALF
        for y, d in ((ARM_Y - ARM_HALF, -1), (ARM_Y + ARM_HALF, 1)):
            w.box("timber", *span(s * EAVE, s * (ARM_EAVE - 0.15)), *span(y - d * 0.03, y + d * 0.1), gutter - 0.13, gutter - 0.01)  # noqa: E501  # fmt: skip
        for y0, y1 in ((VERGE_N + 0.18, ARM_Y - ARM_HALF), (ARM_Y + ARM_HALF, VERGE_S - 0.12)):
            w.box("timber", *span(s * (EAVE - 0.03), s * (EAVE + 0.1)), y0, y1, foot - 0.13, foot - 0.01)  # noqa: E501  # fmt: skip

    eave, x, y0, y1 = 3.21, 2.6, 5.2, 6.46
    points: dict[str, Point] = {
        "a": (-x, 3.5, eave), "b": (-x, y0, eave), "c": (-1.4, y1, eave), "d": (1.4, y1, eave),
        "e": (x, y0, eave), "f": (x, 3.5, eave), "g": (0, 3.5, 6.06), "h": (0, 3.66, 6.06),
    }  # fmt: skip
    w.mesh("roof", (points, "a b h,a h g,b c h,c d h,d e h,e f h,f g h"), eave - 0.07)
    for k in "bcde":
        a, b = points[k], points["h"]
        w.m.rod("cap", (a[0], a[1], a[2] - 0.02), (b[0], b[1], b[2] - 0.02), 0.06, 0.06, 4)
    path: Section = [(x, 3.55), (x, y0), (1.4, y1), (-1.4, y1), (-x, y0), (-x, 3.55)]
    w.along("timber", path[::-1], 0.09, eave - 0.11, eave - 0.01, False, 0.03)


def _nave(w: _Wall) -> None:
    for grow, mat, low, high in ((0.03, "stone", FOOT, BOARDS), (0.0, "wall", BOARDS, 0.0)):
        x, y0, y1 = NAVE + grow, NORTH - grow, SOUTH + grow
        a, b0, b1 = ARM + grow, ARM_N - grow, ARM_S + grow
        if high:
            w.box(mat, -x, x, y0, y1, low, high)
            w.box(mat, -a, a, b0, b1, low, high)
            continue
        w.m.prism(mat, [(-x, low), (x, low), (x, RIDGE - 0.05 - PITCH * x), (0, RIDGE - 0.05), (-x, RIDGE - 0.05 - PITCH * x)], "y", y0, y1)  # noqa: E501  # fmt: skip
        ends = [(y, ARM_RIDGE - 0.05 - ARM_PITCH * abs(y - ARM_Y)) for y in (b1, ARM_Y, b0)]
        w.m.prism(mat, [(b0, low), (b1, low), *ends], "x", -a, a)

    for s in (-1, 1):
        side = _Wall("side")
        length = span(s * NORTH, s * ARM_N)
        windows = [s * -2.97, s * -5.69]
        side.boards([s * -(1.83 + 0.307 * k) for k in range(18)], lambda _: 3.25, [(at - 0.42, at + 0.42, DADO[1], 2.88) for at in windows])  # noqa: E501  # fmt: skip
        side.rail(*length)
        for at in windows:
            side.casement(at, 1.68, 2.83, 4)
        side.board(s * (NORTH + 0.07), BOARDS, 3.25, 0.07)
        side.boards([s * y for y in (1.7, 2.03, 2.36, 2.69, 3.02)], lambda _: 3.25, [])
        side.rail(*span(s * ARM_S, s * SOUTH))
        side.board(s * (SOUTH - 0.06), BOARDS, 3.25, 0.06)
        if s < 0:
            side.strip("plaque", 6.33, 7.08, 0.28, 0.56, 0.06)
        w.put(side, s * 90, (s * NAVE, 0))

        centre = s * ARM_Y
        gable = _Wall("gable")
        grid = [s * (1.0 - 0.313 * k) for k in range(8)]
        gable.boards(grid, partial(_arm_top, centre=centre), [(centre - 0.42, centre + 0.42, DADO[1], 3.33)])  # noqa: E501  # fmt: skip
        gable.rail(*span(s * ARM_N, s * ARM_S))
        gable.rail(*span(s * ARM_N, s * ARM_S), (3.33, 3.47))
        for d in (-1, 1):
            gable.brace((centre - d * 0.45, 3.5), (centre + d * 0.42, 4.38))
        gable.casement(centre, 1.68, 3.26, 5)
        for y in (ARM_N + 0.055, ARM_S - 0.04):
            gable.board(s * y, BOARDS, 3.33, 0.055)
        w.put(gable, s * 90, (s * ARM, 0))

        north = _Wall("north")
        if s < 0:
            north.boards([-4.66, -4.35, -3.75, -3.47, -3.2], lambda _: 3.25, [(-4.97, -4.0, 0.5, 2.87)])  # noqa: E501  # fmt: skip
            north.rail(-4.0, -NAVE)
            _vestry_door(north)
        else:
            north.boards([s * (4.84 - 0.3 * k) for k in range(6)], lambda _: 3.25, [])
            north.rail(NAVE, ARM)
        north.board(s * (ARM - 0.055), BOARDS, 3.25, 0.055)
        w.put(north, 0, (0, ARM_N))

        south = _Wall("south")
        south.boards([-s * (4.88 - 0.295 * k) for k in range(6)], lambda _: 3.25, [])
        south.rail(*span(-s * NAVE, -s * ARM))
        south.board(-s * (ARM - 0.055), BOARDS, 3.25, 0.055)
        w.put(south, 180, (0, ARM_S))

        front = _Wall("front")
        front.boards([s * x for x in (1.83, 2.15, 2.48, 2.8)], _nave_top, [])
        front.rail(*span(s * 1.5, s * NAVE))
        front.board(s * (NAVE - 0.07), BOARDS, _nave_top(NAVE), 0.07)
        w.put(front, 0, (0, NORTH))

    back = _Wall("back")
    for k in range(-9, 10):
        u = 0.31 * k
        back.board(u, 3.3 if abs(u) > 2.6 else 5.95 - 1.096 * abs(u), _nave_top(u))
        if abs(u) > 2.2:
            back.board(u, BOARDS, 3.3)
    for s in (-1, 1):
        back.rail(*span(s * 2.1, s * NAVE))
        back.rail(*span(s * 2.1, s * NAVE), (3.3, 3.45))
        back.board(s * (NAVE - 0.06), BOARDS, 3.3, 0.06)
    w.put(back, 180, (0, SOUTH))


def _vestry_door(f: _Wall) -> None:
    f.strip("door", -4.95, -4.03, 0.82, 2.85, 0.03)
    f.strip("timber", -4.99, -4.93, 0.82, 2.87, 0.045)
    f.strip("timber", -4.05, -3.99, 0.82, 2.87, 0.045)
    f.box("timber", -5.0, -3.9, -0.09, 0.02, 0.76, 0.82)
    for u, head in ((-4.74, 2.55), (-4.49, 2.7), (-4.24, 2.55)):
        f.strip("slat", u - 0.1, u + 0.1, 1.0, head, 0.037)
    for k, z in enumerate((0.64, 0.45, 0.25)):
        f.box("concrete", -5.0, -3.8, -0.33 - 0.25 * k, 0.02, FOOT, z)


def _apse(w: _Wall) -> None:
    w.upright("wall", APSE, BOARDS, 3.25)
    w.upright("stone", [(x * 1.015, y + (0.03 if y > 4 else 0)) for x, y in APSE], FOOT, BOARDS)

    def side(half: float, glass: float, n: int) -> _Wall:
        part = _Wall("apse")
        for k in range(1, n):
            u = half * (2 * k / n - 1)
            part.board(u, BOARDS, 1.95)
            part.board(u, 3.06, 3.2)
        part.rail(-half, half)
        part.rail(-half, half, (1.94, 2.0), 0.03)
        part.strip("wall", -glass - 0.05, glass + 0.05, 2.0, 3.08, 0.03)
        part.strip("timber", -glass, glass, 2.05, 3.03, 0.04)
        part.strip("glass", -glass + 0.07, glass - 0.07, 2.12, 2.97, 0.05)
        for s in (-1, 1):
            part.board(s * (half - 0.055), BOARDS, 3.2, 0.055)
        return part

    w.put(side(1.16, 1.0, 8), 180, (0, 5.94))
    for s in (-1, 1):
        w.put(side(0.739, 0.58, 5), 180 - s * 46.9, (s * 1.665, 5.4))
        flank = _Wall("flank")
        flank.boards([s * y for y in (3.85, 4.15, 4.45)], lambda _: 3.2, [])
        flank.rail(*span(s * SOUTH, s * 4.86))
        flank.board(s * 4.81, BOARDS, 3.2, 0.05)
        w.put(flank, s * 90, (s * 2.17, 0))


def _tower(w: _Wall) -> None:
    (x0, x1), y0, y1 = TOWER, TOWER_N, TOWER_S
    w.box("stone", x0 - 0.03, x1 + 0.03, y0 - 0.03, y1, FOOT, BOARDS)
    w.box("wall", x0, x1, y0, y1, BOARDS, 7.1)
    # Its roof falls towards the nave.
    w.m.prism("roof", [(y0 + 0.02, 7.05), (y1 - 0.02, 7.05), (y1 - 0.02, 7.17), (y0 + 0.02, 7.64)], "x", x0 + 0.02, x1 - 0.02)  # noqa: E501  # fmt: skip
    path: Section = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    w.along("timber", path, 0.1, 7.33, 7.4)
    w.along("timber", path, 0.06, 7.4, 7.45)
    w.along("wall", path, 0.0, 7.05, 7.6, deep=0.1)
    w.along("timber", path, 0.045, *BAND)
    across, along = (x0 + x1) / 2, (y0 + y1) / 2
    for turn, at, half in ((0, (across, y0), (x1 - x0) / 2), (180, (across, y1), (x1 - x0) / 2), (-90, (x0, along), (y1 - y0) / 2), (90, (x1, along), (y1 - y0) / 2)):  # noqa: E501  # fmt: skip
        top = _Wall("top")
        for a, b in ((-half, -0.6), (-0.34, 0.34), (0.6, half)):
            top.box("wall", a, b, 0.0, 0.1, 7.59, 7.9)
            top.box("timber", a - 0.01, b + 0.01, -0.02, 0.12, 7.9, 7.93)
        low = TOWER_LOW if turn == 180 else BOARDS
        bell = turn != 180
        step = half / 4.5
        for k in range(-4, 5):
            u = (k + (0.5 if turn else 0.0)) * step
            if abs(u) > half - 0.1:
                continue
            opening = bell and abs(u) < 0.6
            if opening:
                top.board(u, 6.78, 7.33)
            elif turn == 180:
                top.board(u, max(low, _nave_top(u + across)), 7.33)
            else:
                top.board(u, BAND[1], 7.33)
            if bell and not (turn == 0 and -0.65 < u + 0.13 < 0.5):
                top.board(u, 4.15 if turn == -90 and -0.6 < u < 0.6 else BOARDS, BAND[0])
            elif bell:
                top.board(u, 2.77, BAND[0])
                top.board(u, BOARDS, DADO[0])
        if bell:
            top.louvre(0.0, 0.58, 4.88, 6.78)
            if turn == -90:  # the door stands between the two
                top.rail(-half, -0.56)
                top.rail(0.52, half)
            else:
                top.rail(-half, half)
            top.rail(-half, half, (0.58, 0.8), 0.04)
            for s in (-1, 1):
                top.board(s * (half - 0.05), 0.8, 7.33, 0.05)
        if turn == 0:
            top.strip("wall", -0.66, 0.42, DADO[1], 2.68, 0.035)
            for a in (-0.6, -0.1):
                top.strip("glass", a + 0.03, a + 0.44, 1.72, 2.62, 0.045)
                top.strip("wall", a + 0.225, a + 0.245, 1.72, 2.62, 0.055)
                for z in (2.02, 2.32):
                    top.strip("wall", a + 0.03, a + 0.44, z - 0.01, z + 0.01, 0.055)
            top.box("timber", -0.7, 0.45, -0.13, 0.02, 2.66, 2.77)
        w.put(top, turn, at)


def _porch(w: _Wall) -> None:
    """The porch before the door, on the east side of the tower."""
    f = _Wall("porch")
    c, foot = PORCH, 2.6
    edge = PORCH_RIDGE - 0.07 - PORCH_PITCH * 1.5
    f.m.prism("wall", [(c - 1.5, foot), (c + 1.5, foot), (c + 1.5, edge), (c, PORCH_RIDGE - 0.07), (c - 1.5, edge)], "y", 0.0, 0.08)  # noqa: E501  # fmt: skip
    f.box("timber", 7.3, 10.45, -0.04, 0.1, 2.5, 2.62)
    f.strip("timber", c - 0.04, c + 0.04, 2.6, 4.1, 0.03)
    for s in (-1, 1):
        f.brace((c, 2.64), (c + s * 0.66, 3.4), 0.035)
        f.brace((c + s * 0.69, 2.62), (c + s * 0.69, 3.45), 0.033)
        f.brace((c + s * 0.69, 2.64), (c + s * 1.06, 3.05), 0.033)
    f.box("timber", 10.27, 10.37, -0.03, 0.07, 0.1, 2.5)
    w.put(f, -90, (-3.3, 0))
    _slopes(w, "x", -c, PORCH_RIDGE, PORCH_PITCH, 1.58, (-3.4, TOWER[0] + 0.02))
    _barge(w, "x", -c, PORCH_RIDGE, PORCH_PITCH, 1.62, (-3.43, -3.37), deep=0.2)
    w.box("timber", -3.35, TOWER[0], -10.37, -10.27, 2.5, 2.62)
    low = PORCH_RIDGE - PORCH_PITCH * 1.58
    w.box("timber", -3.36, -1.35, -c - 1.67, -c - 1.55, low - 0.12, low - 0.01)

    door = _Wall("door")
    door.strip("door", 8.32, 9.4, 0.85, 2.62, 0.03)
    for u in (8.58, 8.86, 9.14):
        door.strip("slat", u - 0.11, u + 0.11, 1.05, 2.45, 0.037)
    for u in (8.28, 9.44):
        door.board(u, 0.8, 2.66, 0.045)
    door.box("timber", 8.24, 9.5, -0.1, 0.02, 0.68, 0.85)
    for k, z in enumerate((0.5, 0.3)):
        door.box("concrete", 8.15, 9.5, -0.45 - 0.32 * k, 0.02, FOOT, z)
    w.put(door, -90, (TOWER[0], 0))


def _small_parts(w: _Wall) -> None:
    """Downpipes, a bench against the west arm and a tank on a stand against the east one."""
    for path in (
        [(-5.45, -2.26, 3.1), (-5.3, -1.76, 2.95), (-5.3, -1.76, 0.2)],
        [(-1.45, -10.52, 2.77), (-1.45, -10.48, 2.5), (-1.45, -10.48, 0.55)],
        [(2.66, 5.0, 3.12), (2.24, 4.0, 2.85), (2.24, 4.0, 0.3)],
        [(5.45, 1.97, 3.1), (5.25, 1.44, 2.8), (5.25, 1.44, 0.3)],
    ):
        for a, b in pairwise(path):
            w.m.rod("wall", a, b, 0.04, 0.04, 8)
    w.box("timber", 3.3, 5.15, 1.42, 1.48, 0.88, 1.06)
    w.box("timber", 3.3, 5.2, 1.5, 1.9, 0.57, 0.62)
    for x in (3.45, 4.95):
        w.box("stone", x - 0.1, x + 0.1, 1.5, 1.85, FOOT, 0.57)
    w.box("timber", -4.55, -3.8, 1.38, 1.95, 2.5, 2.56)
    w.m.rod("timber", (-4.18, 1.68, 2.55), (-4.18, 1.68, 3.02), 0.27, 0.27, 12)
    w.m.rod("timber", (-4.18, 1.4, 1.75), (-4.18, 1.9, 2.52), 0.035, 0.035, 4)


def build() -> Model:
    w = _Wall("st_james_franz_josef")
    _nave(w)
    _apse(w)
    _tower(w)
    _roofs(w)
    _porch(w)
    _small_parts(w)
    return w.m.placed(TURN, CENTRE)
