# SPDX-License-Identifier: AGPL-3.0-or-later
"""Parliament House, Wellington (John Campbell and Claude Paton, 1918 to 1922).

The record beside this file (``parliament_house_wellington.json``) gives the sources, the
rights and the position.

Built in the building's own axes and turned at the end: x runs towards the entrance front
(east), y north. Heights are metres above NZVD2016, lowered to the anchor at the end.

**Measured** in the open 2019 Wellington LiDAR: the outline of the main cornice, the
parapets, every roof, the boxes on the roofs, the courtyard, the entrance steps.

**Measured in photographs**, with the camera's place worked out from points that LiDAR also
measured: the entrance porch and the row of columns beside it, from three views, and the
whole west front, from an aerial view of 1992.

**Simplified or left out:** the carving (urns, garlands, the coat of arms, capitals), the
brackets under the cornice, joints in the stone. The upper storey behind the parapets, from
the 1990s, is a plain shape. The bridges to the buildings on either side are left out.
**Not seen in any open photograph:** the north and south sides. Their windows are guessed.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Section, Walls, arched, rect

#: Anticlockwise from east to the x axis.
TURN_DEG = -3.0
#: The ground in front of the building, which is height 0 in the finished model.
DATUM = 12.1
#: The walls go down to here: the ground is lowest on the west side.
FOOT = 9.6
#: The top of the basement, the underside of the beam over the columns, the main cornice.
BASE, BEAM, CORNICE = 17.15, 26.0, 27.32
#: How far the cornice stands out from the walls.
OUT = 1.02
#: The middle of the entrance porch, and of the arches in the north pavilions.
DOOR, ARCH = -20.42, 28.28
#: The eight columns north of the porch: the first one, and from one to the next.
FIRST, STEP = -7.0, 4.07

#: Material names to (sRGB colour, roughness). The colours are judged from photographs.
MATERIALS: dict[str, tuple[str, float]] = {
    "marble": ("#b3b0a6", 0.8),
    "column": ("#bfbcb2", 0.75),
    "granite": ("#93968f", 0.85),
    "roof": ("#8f9496", 0.7),
    "skylight": ("#6f7f88", 0.25),
    "glass": ("#39424a", 0.3),
    "dark": ("#3a302b", 0.8),
    "lamp": ("#eceae2", 0.4),
}


class _House(Walls):
    frame = "marble"

    def ledges(self, x0: float, x1: float, y0: float, y1: float, basement: bool = True) -> None:
        """A block of walls with its basement, its belts and the main cornice."""
        self.box("marble", x0, x1, y0, y1, FOOT, 27.0)
        rows = [
            (0.1, 25.95, 26.2, "marble"),
            (0.45, 26.5, 26.9, "marble"),
            (OUT, 26.9, CORNICE, "marble"),
        ]
        if basement:
            rows += [(0.12, FOOT, BASE - 0.3, "granite"), (0.28, BASE - 0.3, BASE, "granite")]
        for grow, z0, z1, mat in rows:
            self.box(mat, x0 - grow, x1 + grow, y0 - grow, y1 + grow, z0, z1)

    def pane(
        self,
        axis: str,
        at: float,
        face: float,
        out: int,
        half: float,
        z0: float,
        z1: float,
        bars: bool = False,
    ) -> None:
        self.plate("marble", rect(half + 0.2, z0 - 0.2, z1 + 0.15), axis, at, face, out, 0.08)
        self.plate("glass", rect(half, z0, z1), axis, at, face, out, 0.11)
        if bars:
            self.plate("dark", rect(0.04, z0, z1), axis, at, face, out, 0.13)

    def hood(
        self, axis: str, at: float, face: float, out: int, half: float, z: float, bowed: bool
    ) -> None:
        """The small gable, straight or bowed, over a main window."""
        top = [
            (half, z),
            (0.72 * half, z + 0.3),
            (0.38 * half, z + 0.5),
            (0.0, z + 0.57),
            (-0.38 * half, z + 0.5),
            (-0.72 * half, z + 0.3),
            (-half, z),
        ]
        shape = top if bowed else [(half, z), (0.0, z + 0.62), (-half, z)]
        self.plate(
            "marble", [(-half, z - 0.15), (half, z - 0.15), *shape], axis, at, face, out, 0.3
        )

    def bay(
        self, axis: str, at: float, face: float, out: int, bowed: bool, half: float = 0.63
    ) -> None:
        """The two upper windows of a bay."""
        self.pane(axis, at, face, out, half, 22.6, 25.0, True)
        self.pane(axis, at, face, out, half, 18.2, 21.2, True)
        self.hood(axis, at, face, out, half + 0.42, 21.5, bowed)

    def column(
        self, axis: str, at: float, face: float, z0: float, z1: float, radius: float = 0.51
    ) -> None:
        """A round column between ``z0`` and ``z1`` with an Ionic top, its scrolls towards
        the wall's front. ``axis`` is the way that the wall faces."""
        x, y = (face, at) if axis == "x" else (at, face)
        r = radius
        self.m.tapered("column", (x, y), [(r * 1.4, z0), (r * 1.4, z0 + 0.3)], 4)
        shaft = [
            (r * 1.25, z0 + 0.3),
            (r * 1.25, z0 + 0.5),
            (r, z0 + 0.65),
            (r * 0.98, z0 + 3.0),
            (r * 0.85, z1 - 0.5),
        ]
        self.m.tapered("column", (x, y), shaft, 10)
        self.m.tapered("column", (x, y), [(r * 1.25, z1 - 0.18), (r * 1.25, z1)], 4)
        for s in (-1, 1):
            d = 1.05 * r
            ends = [
                (x + k * d, y + s * d, z1 - 0.38)
                if axis == "x"
                else (x + s * d, y + k * d, z1 - 0.38)
                for k in (-1, 1)
            ]
            self.m.rod("column", ends[0], ends[1], 0.27, 0.27, 8)

    def gable(
        self,
        axis: str,
        eaves: tuple[float, float],
        ridge: float,
        low: tuple[float, float],
        top: float,
        lo: float,
        hi: float,
        material: str = "roof",
    ) -> None:
        """A low roof with two slopes, on the walls of the storey behind the parapets."""
        self.m.prism(
            material,
            [
                (eaves[0], 25.5),
                (eaves[1], 25.5),
                (eaves[1], low[1]),
                (ridge, top),
                (eaves[0], low[0]),
            ],
            axis,
            lo,
            hi,
        )


def _walls(w: _House) -> None:
    # the west front: the middle, the south part and the north-west pavilion
    w.ledges(-34.7, -20.0, -10.0, 22.0)
    w.ledges(-35.4, -21.0, -35.5, -9.9)
    w.ledges(-36.5, -23.0, 21.9, 35.1)
    w.ledges(-37.2, -30.0, 24.5, 32.4)
    # the north side, and the north-east pavilion
    w.ledges(-24.0, 25.0, 25.0, 34.0)
    w.ledges(-33.5, -25.5, 30.0, 36.2)
    w.ledges(24.0, 37.7, 22.35, 35.0)
    w.ledges(30.0, 38.5, 24.4, 32.15)
    w.ledges(27.0, 35.0, 30.0, 36.0)
    # the south side
    w.ledges(-22.0, 19.0, -34.3, -26.0)
    w.ledges(-31.0, -23.0, -36.8, -30.0)
    w.ledges(17.5, 33.0, -35.6, -26.0)
    w.ledges(20.5, 27.5, -36.9, -30.0)
    # the piers either side of the porch, and the walls behind the columns
    for y0, y1 in ((-33.2, -27.45), (-13.4, -7.6)):
        w.ledges(30.0, 38.05, y0, y1)
    w.box("marble", 28.0, 34.1, -28.0, 23.0, FOOT, 27.0)
    # inside: everything below the roofs, round the one courtyard
    for x0, x1, y0, y1 in (
        (-33.2, 9.0, -33.0, 33.0),
        (18.5, 33.2, -33.0, 33.0),
        (8.9, 18.6, -33.0, -13.3),
        (8.9, 18.6, -9.5, 33.0),
    ):
        w.box("roof", x0, x1, y0, y1, FOOT, 26.15)
    w.box("roof", 8.9, 18.6, -13.4, -9.4, FOOT, 20.05)


def _roofs(w: _House) -> None:
    w.gable("y", (-33.2, -18.4), -24.5, (30.0, 30.06), 30.98, -10.6, 26.0)
    w.gable("y", (15.4, 33.0), 23.0, (29.95, 30.15), 30.9, -9.0, 26.0)
    w.gable("x", (18.6, 33.0), 23.2, (30.2, 30.07), 30.93, -24.5, 23.0)
    w.gable("x", (-34.4, -15.4), -27.2, (30.05, 30.1), 30.95, -13.0, 19.0)
    w.box("roof", -13.0, 8.8, -18.0, -9.6, 25.5, 30.55)
    w.box("roof", -35.0, -32.9, -33.0, -10.5, 25.5, 30.22)
    w.box("roof", -33.0, -31.4, -33.0, -10.5, 25.5, 30.75)
    w.box("roof", -33.0, -12.5, -36.0, -26.2, 25.5, 30.85)
    w.gable("x", (-15.3, -9.7), -11.2, (29.9, 30.65), 30.9, -31.4, -12.9)
    w.box("roof", 18.6, 37.0, -33.2, -8.6, 26.3, 30.55)
    w.box("roof", 18.6, 33.0, -35.0, -26.0, 25.5, 30.5)
    # glass: the debating chamber, the two long lean-to roofs, the edges over the parapets
    w.gable("x", (-26.2, -15.2), -20.5, (26.85, 27.15), 30.1, -31.5, -12.9, "skylight")
    w.m.prism(
        "skylight", [(-18.5, 25.5), (-13.3, 25.5), (-13.3, 27.68), (-18.5, 30.3)], "y", -7.0, 22.0
    )
    w.m.prism("skylight", [(8.5, 25.5), (15.5, 25.5), (15.5, 30.15), (8.5, 26.95)], "y", -6.5, 22.3)
    w.m.prism(
        "skylight", [(32.9, 26.25), (34.3, 26.25), (34.3, 29.45), (32.9, 30.1)], "y", -7.7, 21.9
    )
    # the hall in the middle, hipped, with a lower roof to the north and a lean-to south of it
    w.m.prism(
        "skylight", [(-9.7, 25.5), (-6.4, 25.5), (-6.4, 28.25), (-9.7, 29.72)], "x", -6.6, 4.2
    )
    x0, x1, y0, y1, low, top, mid = -9.0, 6.0, -6.4, 15.0, 26.75, 30.86, -1.7
    v = [(x, y, z) for z in (25.5, low) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]
    v += [(mid, -1.85, top), (mid, 10.15, top)]
    t = [(0, 2, 1), (0, 3, 2)]
    for k in range(4):
        j = (k + 1) % 4
        t += [(k, j, 4 + j), (k, 4 + j, 4 + k)]
    t += [(4, 5, 8), (5, 6, 9), (5, 9, 8), (6, 7, 9), (7, 4, 8), (7, 8, 9)]
    w.m.add("skylight", v, t)
    w.gable("y", (-7.4, 3.9), mid, (26.2, 26.2), 29.42, 12.0, 18.8)
    for a0, a1 in ((-12.8, -10.9), (6.9, 8.6)):
        w.box("roof", a0, a1, -6.0, 18.7, 25.5, 27.15)


def _tops(w: _House) -> None:
    """What stands on the cornice: parapets, the attics of the pavilions, roof boxes."""
    w.box("marble", 35.55, 37.0, -7.7, 22.4, 25.9, 28.12)
    w.box("marble", -34.65, -33.65, -10.0, 22.0, 26.5, 28.25)
    w.box("marble", -35.45, -34.6, -35.0, -9.9, 26.5, 28.2)
    for x0, x1, y0, y1, z in (
        (31.55, 32.3, -7.7, 22.4, 31.05),
        (-31.75, -31.05, -9.9, 22.0, 30.7),
        (-22.0, 24.0, 31.55, 32.3, 30.95),
        (-13.0, 19.0, -33.95, -33.2, 30.6),
        (19.5, 31.0, -26.6, -14.3, 31.0),
        (20.0, 32.0, -31.4, -30.6, 31.1),
        (-19.0, -15.5, 19.4, 25.4, 34.15),
        (-8.5, -3.5, -15.0, -10.2, 32.85),
        (19.2, 24.3, -18.2, -11.0, 32.85),
        (18.9, 23.2, 17.9, 22.9, 32.3),
        (-25.0, -22.9, 19.8, 22.2, 31.45),
        (-24.4, -21.3, -11.6, -6.6, 31.95),
        (6.6, 8.8, -13.4, -9.7, 31.25),
        (33.0, 35.5, -33.3, -32.3, 31.5),
        (33.0, 35.5, -8.6, -7.7, 31.5),
        (8.7, 18.7, -15.6, -14.05, 30.05),
        (-22.0, -12.9, -34.4, -33.0, 29.95),
        (19.5, 33.0, -35.5, -34.6, 31.5),
        (-35.4, -32.9, -35.0, -26.0, 30.75),
    ):
        w.box("roof", x0, x1, y0, y1, 26.5, z)
    # north-east pavilion: its parapet goes all the way round
    _rim(w, 24.2, 37.65, 22.35, 34.55, 31.35, 31.0)
    _rim(w, -36.9, -23.3, 22.2, 35.4, 30.95, 30.5)
    w.box("marble", 30.0, 38.3, ARCH - 4.0, ARCH + 4.0, 26.9, 31.7)
    w.box("marble", -37.3, -35.4, ARCH - 3.9, ARCH + 3.9, 26.9, 31.35)
    w.box("marble", -33.4, -25.6, 34.0, 35.9, 26.9, 31.1)
    w.box("marble", 27.1, 34.9, 34.0, 35.4, 26.9, 31.7)
    w.box("marble", 19.7, 30.0, -36.6, -35.1, 26.9, 31.2)
    w.box("marble", -31.2, -22.8, -36.9, -35.3, 26.9, 30.95)
    # over the porch: two piers with a parapet between them
    w.box("marble", 36.95, 37.75, -28.0, -12.8, 26.9, 31.1)
    w.box("marble", 36.95, 38.0, -28.0, -12.8, 30.1, 30.3)
    for s in (-1, 1):
        y = DOOR + s * 9.98
        w.box("marble", 34.9, 37.9, y - 2.75, y + 2.75, 26.9, 31.3)
        w.box("marble", 34.9, 38.1, y - 1.15, y + 1.15, 26.9, 31.6)
        w.box("marble", 34.7, 38.35, y - 2.95, y + 2.95, 30.0, 30.25)
        _shield(w, "x", y, 38.1, 1, 29.1)
    for d in (-4.4, 0.0, 4.4):
        w.pane("x", DOOR + d, 37.75, 1, 0.86, 28.15, 29.65, True)
        w.plate("marble", rect(0.65, 29.8, 30.75), "x", DOOR + d, 37.75, 1, 0.35)
    # a glass dome behind it
    dome = Model("dome")
    dome.turned("skylight", [(3.4, 30.5), (3.3, 31.2), (2.5, 31.85), (1.3, 32.25), (0.0, 32.4)], 16)
    v = [(x + 24.7, y - 20.0, z) for x, y, z in dome.solids[0].vertices.tolist()]
    w.m.add("skylight", v, [tuple(f) for f in dome.solids[0].triangles.tolist()])


def _rim(w: _House, x0: float, x1: float, y0: float, y1: float, top: float, roof: float) -> None:
    w.box("roof", x0 + 0.5, x1 - 0.5, y0 + 0.5, y1 - 0.5, 26.0, roof)
    for a0, a1, b0, b1 in (
        (x0, x1, y0, y0 + 0.9),
        (x0, x1, y1 - 0.9, y1),
        (x0, x0 + 0.9, y0, y1),
        (x1 - 0.9, x1, y0, y1),
    ):
        w.box("marble", a0, a1, b0, b1, 26.9, top)


def _shield(w: _House, axis: str, at: float, face: float, out: int, z: float) -> None:
    """The place of a carved ornament: a plain eight-sided boss under a block."""
    ring: Section = [
        (0.72 * math.cos(math.pi * (k + 0.5) / 4), z + 0.95 * math.sin(math.pi * (k + 0.5) / 4))
        for k in range(8)
    ]
    w.plate("marble", ring, axis, at, face, out, 0.28)
    w.plate("marble", rect(0.55, z + 0.85, z + 1.35), axis, at, face, out, 0.4)


def _pavilion(
    w: _House, axis: str, mid: float, face: float, out: int, low: float, attic: bool
) -> None:
    """The front of a pavilion: a tall arch between two columns."""
    f = face
    for s in (-1, 1):
        w.column(axis, mid + s * 3.3, f + 0.3 * out, BASE, BEAM - 0.05)
        w.plate("granite", rect(0.8, low - 1.5, BASE), axis, mid + s * 3.3, f, out, 0.95)
        w.pane(axis, mid + s * 4.87, f - 0.72 * out, out, 0.42, 21.5, 24.0)
        w.pane(axis, mid + s * 4.87, f - 0.72 * out, out, 0.42, 17.5, 19.95)
        w.pane(axis, mid + s * 0.95, f + 0.12 * out, out, 0.6, low, low + 2.1)
    w.plate("marble", arched(2.15, BASE, 21.9, 10), axis, mid, f, out, 0.16)
    w.plate("glass", arched(1.6, 21.3, 21.9, 10), axis, mid, f, out, 0.2)
    w.plate("marble", rect(1.85, 20.2, 21.3), axis, mid, f, out, 0.34)
    w.plate("marble", rect(1.5, BASE, 20.25), axis, mid, f, out, 0.22)
    w.plate("glass", rect(1.02, 17.4, 19.8), axis, mid, f, out, 0.26)
    w.plate(
        "marble",
        [(-0.35, 23.3), (0.35, 23.3), (0.55, 25.9), (-0.55, 25.9)],
        axis,
        mid,
        f,
        out,
        0.45,
    )
    if attic:
        top = f - 0.2 * out
        w.pane(axis, mid, top, out, 0.88, 28.0, 30.0, True)
        w.plate(
            "marble",
            [(-0.6, 30.0), (0.6, 30.0), (0.8, 31.5), (-0.8, 31.5)],
            axis,
            mid,
            top,
            out,
            0.35,
        )
        for s in (-1, 1):
            w.plate("marble", rect(1.1, 27.3, 30.4), axis, mid + s * 2.75, top, out, 0.25)
            _shield(w, axis, mid + s * 2.75, top + 0.2 * out, out, 29.0)
    else:
        for d in (-2.2, 0.0, 2.2):
            w.plate("marble", rect(0.75, 27.7, 29.9), axis, mid + d, f - 0.1 * out, out, 0.25)


def _entrance(w: _House) -> None:
    # the beam, the columns before it and those against the wall
    w.box("marble", 34.0, 37.65, -27.6, -13.2, BEAM, 27.0)
    w.box("marble", 34.0, 38.6, -27.6, -13.2, 26.9, CORNICE)
    w.box("marble", 34.0, 38.05, -27.6, -13.2, 26.5, 26.92)
    for d in (2.5, 6.48):
        for s in (-1, 1):
            w.column("x", DOOR + s * d, 37.4, BASE - 0.1, BEAM)
    for d in (2.0, 6.1):
        for s in (-1, 1):
            w.m.tapered("column", (34.65, DOOR + s * d), [(0.48, BASE - 0.1), (0.4, BEAM)], 8)
    # the wall behind them
    w.plate("marble", rect(1.75, BASE - 0.1, 21.2), "x", DOOR, 34.1, 1, 0.12)
    w.plate("dark", rect(1.4, BASE - 0.1, 20.85), "x", DOOR, 34.1, 1, 0.16)
    w.box("marble", 34.0, 34.6, -26.9, -13.95, 22.25, 22.6)
    w.plate("marble", rect(1.15, 21.35, 22.75), "x", DOOR, 34.1, 1, 0.6)
    w.plate("glass", arched(0.8, 22.65, 23.1), "x", DOOR, 34.1, 1, 0.12)
    for s in (-1, 1):
        w.pane("x", DOOR + s * 4.25, 34.1, 1, 1.07, 18.05, 20.8, True)
        ring = [
            (0.68 * math.cos(math.pi * k / 6), 23.3 + 0.68 * math.sin(math.pi * k / 6))
            for k in range(12)
        ]
        w.plate("glass", ring, "x", DOOR + s * 4.15, 34.1, 1, 0.12)
        y = DOOR + s * 9.98
        w.pane("x", y, 38.05, 1, 0.72, 22.6, 25.0, True)
        w.pane("x", y, 38.05, 1, 0.77, 18.2, 21.2, True)
        w.plate("marble", rect(0.5, 21.2, 22.1), "x", y, 38.05, 1, 0.25)
        w.plate("marble", rect(0.5, 25.1, 25.8), "x", y, 38.05, 1, 0.25)
    _steps(w)


def _steps(w: _House) -> None:
    w.box("granite", 33.5, 37.95, -27.6, -13.2, FOOT, BASE - 0.1)
    rise = 0.35
    n = 7
    for k in range(n):  # down to the landing half-way
        z = 16.8 - rise * k
        w.box("granite", 37.5, 38.35 + 0.83 * k * 0.8, -28.1, -12.75, FOOT, z)
    w.box("granite", 37.5, 44.2, -28.1, -12.75, FOOT, 14.68)
    for k in range(8):
        wide = max(0.0, 0.9 * (k - 4))
        w.box("granite", 37.5, 45.0 + 0.8 * k, -28.1 - wide, -12.75 + wide, FOOT, 14.33 - rise * k)
    for s in (-1, 1):
        a, b = DOOR + s * 7.6, DOOR + s * 8.85
        w.m.prism(
            "granite",
            [(37.9, FOOT), (46.0, FOOT), (46.0, 15.6), (43.0, 15.6), (39.6, 17.15), (37.9, 17.15)],
            "y",
            a,
            b,
        )
        w.box("granite", 45.2, 46.9, min(a, b) - 0.1, max(a, b) + 0.1, FOOT, 15.75)
        w.box("granite", 45.05, 47.05, min(a, b) - 0.25, max(a, b) + 0.25, 15.45, 15.7)
        w.box("granite", 38.4, 39.5, min(a, b), max(a, b), FOOT, 17.7)
        for x, z in ((46.05, 15.7), (38.95, 17.6)):
            y = (a + b) / 2
            w.m.tapered("dark", (x, y), [(0.32, z), (0.16, z + 0.9), (0.1, z + 2.4)], 6)
            w.box("dark", x - 0.04, x + 0.04, y - 0.7, y + 0.7, z + 2.1, z + 2.2)
            for d, up in ((-0.68, 2.2), (0.0, 2.5), (0.68, 2.2)):
                w.m.tapered(
                    "lamp",
                    (x, y + d),
                    [(0.12, z + up), (0.27, z + up + 0.2), (0.12, z + up + 0.45)],
                    6,
                )


def _colonnade(w: _House) -> None:
    lo, hi = -7.7, 22.4
    w.box("granite", 33.5, 38.0, lo, hi, FOOT, BASE - 0.3)
    w.box("granite", 33.5, 38.2, lo, hi, BASE - 0.3, BASE)
    w.box("granite", 33.5, 38.15, lo, hi, FOOT, 14.0)
    w.box("marble", 34.0, 37.05, lo, hi, BEAM, 26.3)
    w.box("marble", 35.5, 37.05, lo, hi, 26.2, 27.0)
    w.box("marble", 35.5, 37.5, lo, hi, 26.5, 26.9)
    w.box("marble", 35.5, 38.05, lo, hi, 26.9, CORNICE)
    for k in range(8):
        w.column("x", FIRST + STEP * k, 36.8, BASE, BEAM)
    for k in range(7):
        y = FIRST + STEP * (k + 0.5)
        w.bay("x", y, 34.1, 1, k % 2 == 1)
        w.pane("x", y, 38.0, 1, 0.85, 14.5, 16.55, True)
        # the balustrade between the columns
        for z0, z1 in ((BASE, BASE + 0.2), (BASE + 0.75, BASE + 0.95)):
            w.box("marble", 37.0, 37.35, y - 1.4, y + 1.4, z0, z1)
        for j in range(7):
            w.m.tapered(
                "marble", (37.18, y - 1.2 + 0.4 * j), [(0.09, BASE + 0.15), (0.09, BASE + 0.8)], 4
            )


def _west(w: _House) -> None:
    f = -34.7
    for k, y in enumerate((20.2, 17.0, 13.75, 10.5, 5.9, 1.35, -1.85, -5.1, -8.35)):
        w.bay("x", y, f, -1, k % 2 == 1)
        if y == 5.9:  # the wide window in the middle
            for d in (-1.57, 1.57):
                w.pane("x", y + d, f, -1, 0.36, 22.6, 25.0)
                w.pane("x", y + d, f, -1, 0.36, 18.2, 21.2)
            w.plate("marble", rect(2.5, 17.5, 17.85), "x", y, f, -1, 0.6)
        w.pane("x", y, f - 0.12, -1, 0.6, 14.0, 16.0)
        w.pane("x", y, f - 0.12, -1, 0.6, 10.9, 12.5)
    w.box("granite", f - 0.25, f + 1, -9.9, 22, 13.15, 13.4)
    f = -35.4
    for k, y in enumerate((-12.55, -27.6, -30.9)):
        w.bay("x", y, f, -1, k == 1)
        w.pane("x", y, f - 0.12, -1, 0.6, 14.0, 16.0)
    for y in (-16.85, -19.95, -22.95):  # between four columns
        w.pane("x", y, f, -1, 0.72, 22.6, 24.9)
        w.pane("x", y, f, -1, 0.72, 18.0, 21.0)
        w.pane("x", y, f - 0.12, -1, 0.6, 14.0, 16.0)
    for y in (-15.3, -18.4, -21.45, -24.45):
        w.column("x", y, f - 0.35, BASE, 25.95, 0.45)
        w.box("granite", f - 1.0, f, y - 0.65, y + 0.65, FOOT, BASE)
    w.box("granite", f - 0.25, f + 1, -35.6, -9.9, 13.15, 13.4)


def _sides(w: _House) -> None:
    """The north and south sides, which no open photograph shows: plain windows."""
    for face, out, spots in (
        (34.0, 1, [-20.4 + 3.95 * k for k in range(11)]),
        (-34.3, -1, [-19.2 + 3.95 * k for k in range(9)]),
    ):
        for x in spots:
            for z0, z1 in ((22.6, 25.0), (18.2, 21.2)):
                w.pane("y", x, face, out, 0.63, z0, z1)
    for x, face, out in ((-29.5, 36.2, 1), (31.0, 36.0, 1), (-27.0, -36.8, -1), (24.0, -36.9, -1)):
        for d in (-2.6, 0.0, 2.6):
            for z0, z1 in ((22.6, 25.0), (18.2, 21.2)):
                w.pane("y", x + d, face, out, 0.63, z0, z1)


def build() -> Model:
    """The building on the map grid, with the anchor at height 0."""
    w = _House(Model("parliament_house_wellington"))
    _walls(w)
    _roofs(w)
    _tops(w)
    _entrance(w)
    _colonnade(w)
    _pavilion(w, "x", ARCH, 38.5, 1, 14.45, True)
    _pavilion(w, "x", ARCH, -37.2, -1, 12.6, False)
    _west(w)
    _sides(w)
    return w.m.placed(TURN_DEG, (0.0, 0.0), DATUM)
