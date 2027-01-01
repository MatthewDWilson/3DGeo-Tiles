# SPDX-License-Identifier: AGPL-3.0-or-later
"""The Sign of the Kiwi, a rest house on the Port Hills of Christchurch (Samuel Hurst Seager, 1916
to 1917).

Sizes: the roofs and the chimney come from LiDAR of 2020 and 2021, and the front from photographs of
about 1920 to 2008 whose cameras were worked out from it. Heights are above NZVD2016. The plan's x
axis runs to the right as seen from the road in front (west), and y goes into the building
(ADR 0156)."""

from __future__ import annotations

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Boarded, span

MATERIALS: dict[str, tuple[str, float]] = {
    "iron": ("#737f70", 0.5),
    "stone": ("#877a6b", 0.95),
    "red stone": ("#8e7666", 0.95),
    "pale stone": ("#978975", 0.95),
    "timber": ("#4a3c37", 0.85),
    "trim": ("#7b8074", 0.7),
    "frame": ("#a59684", 0.75),
    "glass": ("#2e363a", 0.2),
}

DATUM = 336.45
TURN = 167.9
CENTRE = (0.0, 0.0)
FOOT = 335.4

RIDGE = 341.62  # all three ridges are level
MAIN, FALL = -1.53, 0.5  # the long roof
LEFT, RIGHT, EAVE, BACK = -8.95, 7.87, -5.3, 2.24
PORCH, PORCH_FALL, PORCH_HALF, TIP = -1.75, 0.405, 4.48, -7.75  # the front gable
REAR, REAR_FALL, REAR_HALF, END = 2.4, 0.38, 4.5, 6.05  # the back gable
WALL = -4.5  # the front wall on both sides of the porch
PILLARS = ((-5.37, -4.72), (1.32, 1.97))
FACE = -6.94  # the front of the pillars
FLOOR, SILL, BEAM = 337.57, 338.0, 339.69
STEPS = (-2.93, -0.49)


def _slope(w: Boarded, axis: str, at: float, side: int, fall: float, half: float, lo: float, hi: float) -> None:  # noqa: E501  # fmt: skip
    """One slope of a roof, as thick as its iron and rafters."""
    low = RIDGE - fall * half
    w.m.prism("iron", [(at, RIDGE), (at + side * half, low), (at + side * half, low - 0.1), (at, RIDGE - 0.12)], axis, lo, hi)  # noqa: E501  # fmt: skip


def _roofs(w: Boarded) -> None:
    for s in (-1, 1):
        _slope(w, "x", MAIN, s, FALL, 3.77, LEFT, RIGHT)
        _slope(w, "y", PORCH, s, PORCH_FALL, PORCH_HALF, TIP, MAIN)
        _slope(w, "y", REAR, s, REAR_FALL, REAR_HALF, MAIN, END)
        # the boards along the edges of the gables
        for at, fall, half, lo in ((PORCH, PORCH_FALL, PORCH_HALF, TIP - 0.03), (REAR, REAR_FALL, REAR_HALF, END - 0.02)):  # noqa: E501  # fmt: skip
            low = RIDGE - fall * half
            w.m.prism("trim", [(at, RIDGE - 0.02), (at + s * half, low - 0.02), (at + s * half, low - 0.22), (at, RIDGE - 0.22)], "y", lo, lo + 0.05)  # noqa: E501  # fmt: skip
        low = RIDGE - FALL * 3.77
        for lo in (LEFT - 0.03, RIGHT - 0.02):
            w.m.prism("trim", [(MAIN, RIDGE - 0.02), (MAIN + s * 3.77, low - 0.02), (MAIN + s * 3.77, low - 0.2), (MAIN, RIDGE - 0.2)], "x", lo, lo + 0.05)  # noqa: E501  # fmt: skip

    def rafter(x: float, y: float, z: float, axis: str, s: int) -> None:
        a, b = span(0.0, s * 0.75)
        if axis == "x":
            w.box("timber", x + a, x + b, y - 0.04, y + 0.04, z - 0.14, z)
        else:
            w.box("timber", x - 0.04, x + 0.04, y + a, y + b, z - 0.14, z)

    for k in range(40):
        x = LEFT + 0.2 + 0.42 * k
        if x < RIGHT and not -6.1 < x < 2.6:
            rafter(x, EAVE + 0.04, 339.68, "y", 1)
        if x < -2.3:
            rafter(x, BACK - 0.04, 339.68, "y", -1)
    for k in range(6):
        y = TIP + 0.25 + 0.42 * k
        rafter(PORCH - PORCH_HALF + 0.04, y, 339.74, "x", 1)
        rafter(PORCH + PORCH_HALF - 0.04, y, 339.74, "x", -1)
    w.box("red stone", 0.17, 1.22, -3.02, -1.28, 340.5, 342.55)
    w.box("pale stone", 0.1, 1.29, -3.09, -1.21, 342.55, 342.7)


def _pillar(w: Boarded, x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> None:
    """Rough blocks in courses: every other one stands out a little."""
    n = round((z1 - z0) / 0.3)
    for k in range(n):
        o = (0.0, 0.03, 0.01, 0.04, 0.015)[k % 5]
        a, b = z0 + (z1 - z0) * k / n, z0 + (z1 - z0) * (k + 1) / n
        w.box("red stone" if k % 5 in (1, 2, 4) else "stone", x0 - o, x1 + o, y0 - o, y1 + o, a, b)


def _walls(w: Boarded) -> None:
    """The long house and the wing behind it."""
    for a, b, front in ((-8.1, 4.5, WALL), (4.4, 7.2, -2.9)):
        w.m.prism("stone", [(front, FOOT), (1.5, FOOT), (1.5, 339.95), (MAIN + 0.3, 340.9), (MAIN - 0.3, 340.9), (front, 339.9)], "x", a, b)  # noqa: E501  # fmt: skip
    for x0, x1 in ((-8.15, -8.05), (7.15, 7.25)):  # the boards of the end gables
        w.m.prism("timber", [(-4.5, 339.7), (1.5, 339.7), (1.5, 340.0), (MAIN, 341.5), (-4.5, 340.0)], "x", x0, x1)  # noqa: E501  # fmt: skip
    a, b = REAR - 3.75, REAR + 3.75
    w.box("stone", a, b, 1.3, 5.4, FOOT, 339.7)
    w.m.prism("timber", [(a, 339.6), (b, 339.6), (b, 340.05), (REAR, 341.48), (a, 340.05)], "y", 1.0, 5.45)  # noqa: E501  # fmt: skip
    f = Boarded("front")
    for x0, x1, panes in ((-7.42, -6.25, 2), (2.55, 3.98, 3)):
        f.strip("pale stone", x0 - 0.12, x1 + 0.12, 337.97, 338.1, 0.09)
        f.strip("frame", x0, x1, 338.1, 339.5, 0.03)
        wide = (x1 - x0) / panes
        for k in range(panes):
            f.strip("glass", x0 + wide * k + 0.05, x0 + wide * (k + 1) - 0.05, 338.17, 339.44, 0.045)  # noqa: E501  # fmt: skip
    f.strip("timber", -8.1, 7.2, 339.55, 339.85, 0.04)
    w.put(f, 0, (0.0, WALL))
    # the small open porch on the right
    w.box("stone", 4.4, 7.2, WALL, -2.8, FOOT, FLOOR)
    w.box("timber", 4.4, 7.2, WALL, WALL + 0.2, 339.55, 339.85)
    _pillar(w, 4.0, 4.5, WALL - 0.1, WALL + 0.4, FOOT + 0.3, 339.55)
    _pillar(w, 6.68, 7.2, WALL - 0.05, WALL + 0.5, FOOT + 0.3, 339.55)


def _porch(w: Boarded) -> None:
    """The big porch under the front gable, now closed with windows and doors."""
    (a0, a1), (b0, b1) = PILLARS
    s0, s1 = STEPS
    back = WALL + 0.1
    w.box("stone", a0 + 0.05, b1 - 0.05, FACE + 0.02, back, FOOT, FLOOR)
    for x0, x1 in PILLARS:
        _pillar(w, x0, x1, FACE, FACE + 0.62, FOOT + 0.3, BEAM)
    for x0, x1 in ((a1 - 0.05, s0), (s1, b0 + 0.05)):
        w.box("stone", x0, x1, FACE + 0.03, FACE + 0.45, FLOOR - 0.1, SILL - 0.12)
        w.box("pale stone", x0, x1 + 0.0, FACE - 0.03, FACE + 0.5, SILL - 0.12, SILL)
    for x0, x1 in ((a0 + 0.08, a0 + 0.5), (b1 - 0.5, b1 - 0.08)):  # the low walls at the sides
        w.box("stone", x0, x1, FACE + 0.6, back, FLOOR - 0.1, SILL)
    # the glass
    at = FACE + 0.3
    w.box("glass", a0 + 0.25, b1 - 0.25, at, back, FLOOR - 0.05, BEAM + 0.1)
    f = Boarded("glazing")
    for x in (-2.89, -2.39, -0.95, -0.47):
        f.strip("frame", x - 0.05, x + 0.05, FLOOR, BEAM, 0.05)
    f.strip("frame", -1.71, -1.57, FLOOR, BEAM, 0.06)
    for x0, x1 in ((-2.84, -2.44), (-2.34, -1.71), (-1.57, -1.0), (-0.9, -0.52)):
        f.strip("frame", x0, x1, FLOOR, FLOOR + 0.3, 0.04)
        f.strip("frame", x0, x1, BEAM - 0.1, BEAM, 0.04)
        for z in (338.45, 339.02):
            f.strip("frame", x0, x1, z - 0.015, z + 0.015, 0.03)
    for x0, x1 in ((a1, -2.94), (-0.42, b0)):
        f.strip("frame", x0, x1, SILL, SILL + 0.07, 0.05)
        f.strip("frame", x0, x1, 339.05, 339.11, 0.04)
        for k in (1, 2):
            x = x0 + (x1 - x0) * k / 3
            f.strip("frame", x - 0.025, x + 0.025, SILL, BEAM, 0.04)
    w.put(f, 0, (0.0, at))
    # the beam, its ends, and the boards of the gable
    w.box("timber", a0 - 0.1, b1 + 0.1, FACE - 0.12, FACE + 0.3, BEAM, 339.96)
    w.box("timber", a0 + 0.15, b1 - 0.15, FACE - 0.16, FACE, 339.96, 340.02)
    for x in (a0 + 0.12, b1 - 0.12):
        w.box("timber", x - 0.14, x + 0.14, TIP + 0.1, FACE + 0.3, BEAM + 0.01, 339.94)
    half, low = PORCH_HALF - 0.75, 339.94
    w.m.prism("timber", [(PORCH - half, low), (PORCH + half, low), (PORCH, RIDGE - 0.1)], "y", FACE, FACE + 0.12)  # noqa: E501  # fmt: skip
    for k in range(-14, 15):
        x = PORCH + 0.245 * k
        top = RIDGE - 0.14 - PORCH_FALL * (abs(x - PORCH) + 0.03)
        if top > 340.1:
            w.box("timber", x - 0.03, x + 0.03, FACE - 0.07, FACE + 0.05, 340.0, top)
    # the steps between two sloping walls
    for k in range(6):
        z = FLOOR - 0.18 * k
        w.box("pale stone", s0 - 0.02, s1 + 0.02, FACE - 0.3 * k - 0.02, FACE + 0.1, z - 0.18, z)
    for x0, x1 in ((s0 - 0.36, s0), (s1, s1 + 0.36)):
        w.m.prism("stone", [(FACE + 0.05, FOOT + 0.3), (FACE + 0.05, SILL - 0.1), (-8.45, 336.98), (-8.45, FOOT + 0.3)], "x", x0, x1)  # noqa: E501  # fmt: skip


def build() -> Model:
    w = Boarded("sign_of_the_kiwi")
    _roofs(w)
    _walls(w)
    _porch(w)
    return w.m.placed(TURN, CENTRE, DATUM)
