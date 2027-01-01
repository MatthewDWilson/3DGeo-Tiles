# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Customhouse, Auckland (Mahoney and Son, 1889). The record beside this file
(``auckland_customhouse.json``) gives the sources, the rights and the position.

Built in the building's own axes: x runs along the front on Customs Street West, to the right as
seen from the street, with 0 in the middle of the tower. y runs back from the edge of the front's
cornice.

**Measured** in open LiDAR (2024): the lines of the cornices, the walls of the two street fronts,
every roof, the tower's plan, its dome, the three steep roofs and the parapets.

**Measured in photographs** whose cameras were worked out from the LiDAR: the windows, pilasters,
bands, door and tower of the front, and the windows of the side on Albert Street.

**Simplified or left out:** the leaves of the capitals, the shells over the first-floor windows,
the pattern of the iron railings, joints in the plaster, lamps, plaques' words and the flag. The
back stands against a hotel, and no open photograph shows it or the lane side: they are plain.
"""

from __future__ import annotations

import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, arched, bow, rect

#: The pavement at the front door, which is height 0 in the finished model.
DATUM = 6.5
FOOT = 4.8
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN, ANCHOR = 160.34, (0.0, 13.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs of 2026.
MATERIALS: dict[str, tuple[str, float]] = {
    "wall": ("#dfdfdb", 0.9),
    "stone": ("#eeeeea", 0.85),
    "shade": ("#c4c5c3", 0.9),
    "slate": ("#50535a", 0.7),
    "deck": ("#a5a8a8", 0.7),
    "copper": ("#6a4f42", 0.6),
    "iron": ("#26272a", 0.6),
    "awning": ("#2b2d33", 0.95),
    "door": ("#1b2550", 0.5),
    "step": ("#8a4635", 0.85),
    "plaque": ("#6b5a44", 0.6),
    "glass": ("#262b2f", 0.2),
}

#: Heights: the three cornices, the tower's own, the sills and heads of the two upper floors.
LOW, MID, HIGH, CROWN = 13.2, 18.6, 23.1, 28.9
FIRST, SECOND = (14.2, 16.62), (19.3, 21.92)
#: The upper walls: the pavilions' and tower's, the wings', and the one on Albert Street.
FACE, WING, SIDE = 0.85, 1.77, 22.45
#: The middles of the end pavilions, and half their width between the outer pilasters.
PAV, HALF = 18.08, 4.72


class _House(Front):
    """Adds the parts of this building. Every part of a front stands on its line y = 0."""

    def pilaster(self, x: float, z0: float, z1: float, half: float = 0.23, out: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        rows = [(half, z0), (half, z1 - 0.42), (half + 0.1, z1)]
        self.m.tapered("stone", (x, half - out), rows)

    def cornices(self, half: float, at: float = 0.0, ends: float = 1.0, back: float = 1.0) -> None:
        """The three cornices of the street fronts, with the plain bands under them."""
        rows = [
            ("wall", 12.25, 13.0, 0.42), ("stone", 13.0, LOW, 0.85), ("wall", LOW, 14.15, 0.14),
            ("stone", 17.85, 18.3, 0.3), ("shade", 18.3, 18.42, 0.55), ("stone", 18.42, MID, 0.85),
            ("wall", MID, 19.1, 0.14), ("stone", 22.28, 22.5, 0.34), ("wall", 22.5, 22.9, 0.26),
            ("stone", 22.9, HIGH, 0.85),
        ]  # fmt: skip
        for material, z0, z1, out in rows:
            wide = half + ends * max(0.0, out - 0.36)
            self.band(material, at - wide, at + wide, z0, z1, out, back)
        self.brackets(at - half, at + half, 0.95, 22.45, 22.92, 0.2, 0.72)

    def upper(self, at: float, half: float = 0.53, lights: float = 0.0, blind: bool = False) -> None:  # noqa: E501  # fmt: skip
        """The windows of the two upper floors. ``lights`` is the distance to a narrow window
        on each side."""
        sill, top = SECOND
        pane = "wall" if blind else "glass"
        spring = top - 0.22
        wide = half + 0.27
        head = bow(wide, 0.36, spring + 0.12, 3)
        self.on("stone", [(-wide, sill - 0.1), (wide, sill - 0.1), *head], at, 0.12)
        self.on(pane, [(-half, sill), (half, sill), *bow(half, 0.22, spring, 3)], at, 0.17)
        self.on("stone", rect(half + 0.45, spring - 0.14, spring + 0.02), at, 0.15)
        sill, top = FIRST
        self.on("stone", rect(wide, sill - 0.05, top + 0.12), at, 0.12)
        self.on(pane, rect(half, sill, top), at, 0.17)
        self.on("stone", arched(half + 0.36, 16.9, 16.95, 4), at, 0.12)
        self.on("shade", arched(half + 0.08, 16.9, 16.95, 4), at, 0.17)
        reach = lights + 0.55 if lights else wide + 0.22
        self.on("stone", rect(reach, 16.72, 16.92), at, 0.24)
        for s in (-1, 1) if lights else ():
            x = at + s * lights
            self.on("glass", rect(0.14, FIRST[0], 16.6), x, 0.1)
            self.on("glass", rect(0.14, SECOND[0], 21.2), x, 0.1)
            for z0, z1 in ((FIRST[0], 16.72), (SECOND[0], 21.3)):
                self.on("stone", rect(0.1, z0, z1), at + s * (lights + 0.32), 0.16)

    def pier(self, x0: float, x1: float, z0: float = 7.9, out: float = 0.4) -> None:
        """A piece of the ground floor's wall, with its deep joints."""
        x0, x1 = min(x0, x1), max(x0, x1)
        self.box("wall", x0, x1, -out + 0.05, 0.1, z0, 12.3)
        for k in range(4):
            z = 8.6 + k * 0.9
            if z > z0 + 0.1:
                self.box("stone", x0 - 0.02, x1 + 0.02, -out, 0.0, z, z + 0.81)

    def shop(self, at: float, half: float, sill: float = 8.95, awning: float = 0.0) -> None:
        """A window of the ground floor. ``awning`` is half the width of the blind over it."""
        self.on("stone", rect(half + 0.2, sill - 0.1, 12.2), at, 0.1)
        self.on("glass", rect(half, sill, 11.9), at, 0.15)
        if awning:
            section = [(0.0, 12.05), (0.0, 11.9), (-1.25, 10.55), (-1.25, 10.9)]
            self.m.prism("awning", section, "x", at - awning, at + awning)

    def cellar(self, at: float) -> None:
        self.on("shade", [(-0.72, 6.0), (0.72, 6.0), *bow(0.72, 0.25, 7.42, 2)], at, 0.47)
        self.on("glass", [(-0.55, 6.0), (0.55, 6.0), *bow(0.55, 0.2, 7.27, 2)], at, 0.5)

    def rails(self, x0: float, x1: float, foot: float = HIGH, n: int = 4, out: float = 0.25) -> None:  # noqa: E501  # fmt: skip
        """A stretch of balustrade: its foot, its rail and the balusters between."""
        x0, x1 = min(x0, x1), max(x0, x1)
        self.box("stone", x0, x1, -out, 0.15, foot, foot + 0.55)
        self.box("stone", x0, x1, -out, 0.15, 24.28, 24.45)
        for k in range(n):
            x = x0 + (k + 0.5) * (x1 - x0) / n
            self.box("stone", x - 0.09, x + 0.09, -out + 0.1, 0.05, foot + 0.5, 24.3)

    def post(self, x: float, half: float = 0.23, top: float = 24.6, out: float = 0.3) -> None:
        rows = [(half, HIGH), (half, top - 0.16), (half + 0.06, top)]
        self.m.tapered("stone", (x, half - out), rows)

    def urn(self, x: float, y: float, z: float) -> None:
        part = Model("urn")
        part.turned("stone", [(0.07, z), (0.2, z + 0.28), (0.05, z + 0.5), (0.0, z + 0.85)], 5)
        self.put_model(part, 0.0, (x, y))

    def crest(self, at: float) -> None:
        """The round-topped piece in the middle of a pavilion's parapet, between two urns."""
        self.on("stone", arched(1.52, HIGH, 23.95, 7), at, 0.28, 0.45)
        self.on("shade", arched(1.2, 23.55, 23.95, 5), at, 0.3, 0.3)
        for s in (-1, 1):
            self.post(at + s * 1.78, 0.24)
            self.urn(at + s * 1.78, -0.05, 24.6)

    def railing(self, centre: tuple[float, float], hx: float, hy: float, z: float, high: float) -> None:  # noqa: E501  # fmt: skip
        cx, cy = centre
        for s in (-1, 1):
            z0, z1 = z + high - 0.13, z + high - 0.05
            self.box("iron", cx - hx, cx + hx, cy + s * hy - 0.025, cy + s * hy + 0.025, z0, z1)
            self.box("iron", cx + s * hx - 0.025, cx + s * hx + 0.025, cy - hy, cy + hy, z0, z1)
            for t in (-1, 1):
                self.m.tapered("iron", (cx + s * hx, cy + t * hy), [(0.05, z), (0.05, z + high), (0.01, z + high + 0.25)])  # noqa: E501  # fmt: skip
        for k in range(3):
            x = cx + (k - 1) * hx / 2
            for s in (-1, 1):
                self.box("iron", x - 0.02, x + 0.02, cy + s * hy - 0.02, cy + s * hy + 0.02, z, z + high)  # noqa: E501  # fmt: skip


def _pavilion(cellars: bool) -> _House:
    """The front of an end pavilion, about its middle."""
    w = _House("pavilion")
    w.box("wall", -HALF, HALF, 0.0, 1.5, FOOT, 22.5)
    w.box("wall", -HALF - 0.1, HALF + 0.1, -0.45, 1.0, FOOT, 7.95)
    w.cornices(HALF, back=1.1)
    for s in (-1, 1):
        for x in (4.6, 4.0, 1.83):
            w.pilaster(s * x, 14.15, 17.85)
            w.pilaster(s * x, 19.05, 22.3)
        w.upper(s * 2.92)
        w.shop(s * 2.92, 0.52, awning=0.85)
        w.pier(s * (HALF + 0.1), s * 3.75)
        w.pier(s * 2.05, s * 1.55)
        if cellars:
            w.cellar(s * 2.95)
        for x in (4.55, 3.95):
            w.post(s * x)
        w.rails(s * 3.72, s * 2.02)
    w.upper(0.0, lights=1.13)
    w.shop(0.0, 0.52, awning=1.4)
    for s in (-1, 1):
        w.on("glass", rect(0.14, 8.95, 11.9), s * 1.13, 0.1)
    w.crest(0.0)
    return w


def _bays(step: float, half: float, awnings: bool, cellars: bool, low: float) -> _House:
    """Three bays between pavilions, with pairs of columns, about their middle."""
    w = _House("bays")
    w.cornices(half, ends=0.0)
    for x in (-half + 0.3, -step / 2 - 0.31, -step / 2 + 0.31):
        for s in (-1, 1):
            w.pilaster(s * x, 14.15, 17.85, 0.21, 0.27)
            w.pilaster(s * x, 19.05, 22.3, 0.21, 0.27)
    edge = [-half, -step / 2, step / 2, half]
    for k, x in enumerate((-step, 0.0, step)):
        w.upper(x, 0.57, blind=not awnings and k == 1)
        if awnings:
            w.shop(x, 0.56, awning=0.95)
        if cellars:
            w.cellar(x)
    for x in edge[1:3]:
        w.pier(x - 0.62, x + 0.62, low)
        for s in (-1, 1):
            w.post(x + s * 0.31, 0.22, 24.5)
    for s in (-1, 1):
        w.pier(s * half, s * (step + 0.95), low)
        w.post(s * (half - 0.25), 0.22, 24.5)
        w.rails(s * (half - 0.5), s * (step / 2 + 0.55), n=4)
    w.rails(-step / 2 + 0.55, step / 2 - 0.55, n=4)
    return w


def _middle() -> _House:
    """The tower's front below the main cornice, with the door."""
    w = _House("middle")
    half = 2.96
    w.box("wall", -half, half, 0.0, 1.5, FOOT, 22.5)
    w.box("wall", -half - 0.08, half + 0.08, -0.45, 1.0, FOOT, 7.95)
    w.cornices(half, back=1.1)
    for s in (-1, 1):
        for x in (2.81, 2.2):
            w.pilaster(s * x, 14.15, 17.85, 0.24)
            w.pilaster(s * x, 19.05, 22.3, 0.24)
        w.pier(s * (half + 0.08), s * 1.95)
        w.on("plaque", [(0.27 * math.cos(a), 9.4 + 0.45 * math.sin(a))
                        for a in (math.pi * k / 4 for k in range(8))], s * 2.4, 0.44)  # fmt: skip
        w.on("stone", rect(0.3, 7.4, 11.1), s * 1.55, 0.5)
        w.on("stone", rect(0.17, 21.3, 22.3), s * 1.05, 0.3)
        w.on("stone", rect(0.17, 16.6, 17.85), s * 1.05, 0.3)
    w.upper(0.0, 0.63, lights=1.55)
    w.on("stone", rect(1.95, 11.05, 11.45), 0.0, 0.62)
    w.on("door", rect(1.2, 7.4, 11.1), 0.0, 0.32, 0.4)
    for k in range(4):
        w.band("step", -1.35, 1.35, FOOT, 7.42 - 0.22 * k, 0.5 + 0.22 * k)
    for z in (LOW, MID):
        w.hood(0.0, 1.6, z + 0.15, 0.6, False, 0.75)
    return w


def _crown() -> _House:
    """One side of the tower above the main cornice, about its middle."""
    w = _House("crown")
    for s in (-1, 1):
        x = s * 2.45
        w.box("stone", x - 0.68, x + 0.68, -0.2, 0.3, HIGH, 24.9)
        w.box("stone", x - 0.72, x + 0.72, -0.26, 0.3, 24.8, 24.95)
        for u in (2.74, 2.14):
            w.pilaster(s * u, 24.95, 28.22, 0.21, 0.13)
        w.on("stone", rect(0.13, 23.2, 27.75), s * 0.97, 0.12)
        w.box("stone", x - 0.6, x + 0.6, -0.1, 0.5, CROWN, 30.02)
        scroll = [(0.0, 29.9), (s * 0.5, 29.9), (s * 0.12, 30.6), (0.0, 31.3)]
        w.on("stone", scroll, s * 1.04, -0.02, 0.2)
    w.box("stone", -1.95, 1.95, -0.05, 0.4, CROWN, 29.9)
    w.on("stone", arched(0.86, 24.95, 26.78, 5), 0.0, 0.1)
    w.on("glass", arched(0.62, 25.0, 26.76, 6), 0.0, 0.15)
    w.on("stone", [*bow(0.95, 0.5, 27.68, 6)], 0.0, 0.24)
    w.band("stone", -3.0, 3.0, 28.22, 28.4, 0.14)
    w.brackets(-2.9, 2.9, 0.97, 28.36, 28.72, 0.0, 0.42)
    w.band("stone", -3.47, 3.47, 28.7, CROWN, 0.55, 3.0)
    # the round window under its own small gable
    w.box("stone", -1.08, 1.08, -0.12, 1.4, CROWN, 31.5)
    w.box("stone", -1.3, 1.3, -0.3, 1.4, 31.5, 31.78)
    w.m.prism("stone", [(-1.38, 31.78), (1.38, 31.78), (0.0, 32.28)], "y", -0.34, 1.6)
    ring = [math.pi * k / 5 for k in range(10)]
    for material, r, out in (("stone", 0.84, 0.2), ("glass", 0.61, 0.25)):
        w.on(material, [(r * math.cos(a), 30.28 + r * math.sin(a)) for a in ring], 0.0, out)
    w.urn(0.0, -0.05, 32.22)
    return w


def _tower(w: _House) -> None:
    centre = (0.0, 3.5)
    w.m.tapered("wall", centre, [(2.95, 22.9), (2.95, 28.8)])
    dome = [(2.75, 28.85), (2.75, 31.2), (2.62, 32.0), (2.36, 32.6), (2.0, 33.25), (1.68, 33.8)]
    w.m.tapered("slate", centre, [*dome, (1.36, 34.35), (0.88, 35.05)])
    w.m.tapered("copper", centre, [(0.86, 35.0), (0.9, 35.2), (1.1, 35.4), (1.1, 35.58)])
    w.railing(centre, 1.0, 1.0, 35.58, 0.5)
    w.m.rod("stone", (0.0, 3.5, 35.5), (0.0, 3.5, 41.75), 0.07, 0.045, 6)
    side = _crown()
    for turn, at in ((0, (0.0, 0.55)), (90, (2.95, 3.5)), (180, (0.0, 6.45)), (270, (-2.95, 3.5))):
        w.put(side, turn, at)


def _steep(w: _House, at: tuple[float, float]) -> None:
    """One of the three tall roofs with a railing on top."""
    x, y = at
    rows = [(3.8, 23.9), (3.36, 25.25), (2.7, 26.75), (1.97, 28.25), (1.3, 30.1)]
    v = [(x + a * (r), y + b * (r - 0.52), z) for r, z in rows
         for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]  # fmt: skip
    tris = [(0, 2, 1), (0, 3, 2)]
    n = len(rows)
    for i in range(n - 1):
        for k in range(4):
            a, b = 4 * i + k, 4 * i + (k + 1) % 4
            tris += [(a, b, b + 4), (a, b + 4, a + 4)]
    t = 4 * (n - 1)
    w.m.add("slate", v, [*tris, (t, t + 1, t + 2), (t, t + 2, t + 3)])
    w.box("copper", x - 1.38, x + 1.38, y - 0.86, y + 0.86, 30.05, 30.22)
    w.railing((x, y), 1.28, 0.76, 30.22, 0.62)


def _side() -> _House:
    """The front on Albert Street. Here x runs up the street from the corner."""
    w = _House("side")
    end = 25.5
    middle = 12.95
    w.box("wall", 0.5, end, 0.18, 1.0, FOOT, 22.5)
    w.box("wall", 0.5, middle - 5.1, 0.0, 0.5, FOOT, 22.5)
    w.box("wall", middle + 5.1, end, 0.0, 0.5, FOOT, 22.5)
    for s in (-1, 1):
        part = _House("side pavilion")
        part.cornices(3.62, back=0.9, ends=0.0)
        for x in (3.4, 2.78):
            for z0, z1 in ((14.15, 17.85), (19.05, 22.3)):
                part.pilaster(x, z0, z1)
                part.pilaster(-x, z0, z1)
        part.upper(0.0, lights=1.13)
        part.crest(0.0)
        for t in (-1, 1):
            part.post(t * 3.4)
            part.rails(t * 3.1, t * 2.05, n=4)
            part.pier(t * 3.62, t * 2.3, 9.0 if s > 0 else 7.9)
        if s < 0:
            part.box("wall", -3.7, 3.62, -0.45, 0.5, FOOT, 8.5)
            part.shop(0.0, 0.52, 9.1, 2.05)
            for t in (-1, 1):
                part.on("glass", rect(0.14, 9.1, 11.9), t * 1.13, 0.1)
        else:
            part.on("stone", rect(1.5, 9.0, 12.2), 0.0, 0.15)
            part.on("door", rect(1.15, 9.0, 11.7), 0.0, 0.2)
        w.put(part, 0.0, (middle + s * 8.95, 0.0))
    bays = _bays(3.35, 5.1, False, False, 8.9)
    bays.box("wall", -5.1, 5.1, -0.42, 0.5, FOOT, 8.5)
    for x in (-3.35, 3.35):
        bays.on("stone", rect(0.75, 8.3, 12.2), x, 0.12)
        bays.on("door", rect(0.5, 8.3, 11.8), x, 0.17)
    bays.m.prism("awning", [(0.0, 12.05), (0.0, 11.9), (-1.1, 10.75), (-1.1, 11.0)], "x", -4.15, -2.55)  # noqa: E501  # fmt: skip
    bays.pier(-1.7, 1.7, 8.5)
    for x in (-4.65, -1.67):
        bays.on("plaque", [(0.38 * math.cos(a), 10.55 + 0.55 * math.sin(a))
                           for a in (math.pi * k / 4 for k in range(8))], x, 0.44)  # fmt: skip
    w.put(bays, 0.0, (middle, 0.2))
    return w


def _annex() -> _House:
    """The plain piece on the lane at the left."""
    w = _House("annex")
    w.box("wall", -27.0, -22.8, 0.0, 9.0, FOOT, 22.3)
    w.m.prism("deck", [(0.1, 22.0), (0.1, 23.08), (8.8, 22.33), (8.8, 22.0)], "x", -26.9, -22.4)
    for z0, z1, out in ((22.3, 22.45, 0.1), (23.0, 23.2, 0.12), (18.15, 18.3, 0.1),
                        (17.3, 17.42, 0.08), (13.2, 13.35, 0.1), (12.3, 12.42, 0.08), (8.5, 8.64, 0.08)):  # noqa: E501  # fmt: skip
        w.box("stone", -27.0 - out, -22.9, -out, 0.3, z0, z1)
    w.box("wall", -27.0, -22.9, 0.0, 0.3, 22.9, 23.5)
    w.box("wall", -27.0, -26.75, 0.0, 9.0, 22.2, 23.5)
    for x in (-25.98, -24.52):
        for z0, z1 in ((14.03, 16.38), (19.17, 21.2)):
            w.on("glass", rect(0.4, z0, z1), x, 0.03)
            w.on("stone", rect(0.55, z0 - 0.18, z0 - 0.03), x, 0.12)
    w.on("glass", rect(0.4, 9.68, 11.63), -25.35, 0.03)
    w.on("door", rect(0.55, 5.2, 8.1), -25.65, 0.05)
    return w


def _roofs(w: _House) -> None:
    """The roofs behind the parapets, all from LiDAR."""
    w.box("wall", -22.4, 22.3, 2.6, 25.8, FOOT, 23.2)
    w.m.prism("deck", [(1.95, 23.1), (6.45, 26.2), (7.95, 24.95), (7.95, 23.1)], "x", -18.1, 18.0)
    west = [(16.6, 23.0), (16.6, 24.95), (18.0, 26.0), (22.2, 23.1), (22.2, 23.0)]
    w.m.prism("deck", west, "y", 5.0, 23.0)
    w.m.prism("deck", [(-22.7, 23.0), (-22.7, 23.3), (-18.1, 26.15), (-16.6, 24.95), (-16.6, 23.0)],
              "y", 5.0, 10.2)  # fmt: skip
    w.m.prism("deck", [(-19.6, 24.0), (-19.6, 25.0), (-18.1, 26.15), (-16.6, 24.95), (-16.6, 24.0)],
              "y", 10.0, 18.0)  # fmt: skip
    w.m.prism("deck", [(7.9, 23.1), (7.9, 24.98), (12.9, 24.5), (12.9, 23.1)], "x", -16.7, 16.7)
    w.m.prism("deck", [(12.8, 23.1), (12.8, 24.6), (15.0, 26.27), (19.2, 26.2), (22.3, 24.45),
                       (22.3, 23.1)], "x", -13.0, 13.0)  # fmt: skip
    w.box("deck", -17.0, -12.9, 14.6, 27.2, FOOT, 25.9)
    w.box("deck", -16.7, 16.7, 12.8, 14.7, 23.0, 24.9)
    w.box("deck", 12.9, 18.2, 14.6, 23.6, 23.0, 25.92)
    w.box("wall", -7.0, 7.0, 15.7, 18.3, 26.0, 27.25)
    w.box("wall", -13.0, 13.5, 22.6, 26.8, FOOT, 25.95)
    w.box("wall", 13.4, 22.3, 25.2, 25.8, FOOT, 25.4)
    w.box("wall", -25.4, -16.9, 18.0, 23.0, FOOT, 26.2)
    w.box("wall", -25.4, -16.9, 22.9, 27.5, FOOT, 25.95)
    w.box("wall", -27.0, -19.5, 10.3, 13.9, FOOT, 25.08)
    w.box("wall", -22.9, -19.5, 13.8, 18.1, FOOT, 24.95)
    w.box("wall", -27.0, -22.8, 13.8, 16.5, FOOT, 26.2)
    w.box("stone", -22.9, -22.45, 0.9, 8.2, 22.9, 24.4)


def build() -> Model:
    w = _House("auckland_customhouse")
    _roofs(w)
    for s in (-1, 1):
        w.put(_pavilion(s < 0), 0.0, (s * PAV, FACE))
        wing = _bays(3.2, 4.87, True, s < 0, 7.9)
        wing.box("wall", -4.9, 4.9, 0.0, 1.2, FOOT, 22.5)
        wing.box("wall", -4.9, 4.9, -0.42, 0.5, FOOT, 7.95)
        w.put(wing, 0.0, (s * 8.12, WING))
    w.put(_middle(), 0.0, (0.0, FACE))
    w.put(_side(), 90.0, (SIDE, 0.0))
    w.put(_annex(), 0.0, (0.0, 1.6))
    _tower(w)
    for at in ((-17.9, 4.45), (17.9, 4.2), (17.95, 21.8)):
        _steep(w, at)
    return w.m.placed(TURN, ANCHOR, DATUM)
