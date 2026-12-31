# SPDX-License-Identifier: AGPL-3.0-or-later
"""The former Chief Post Office, Auckland (John Campbell and Claude Paton, 1912), now the
entrance of Waitematā station. The record beside this file
(``auckland_chief_post_office.json``) gives the sources, the rights and the position.

Built in the building's own axes: x runs along the front on Te Komititanga (Queen Street), to the
right as seen from the square, with 0 at the middle door. y runs back from the wall of the end
pavilions.

**Measured** in open LiDAR (2024): the lines of the walls, cornices, ledges and parapets, the
towers and their domes, the canopies, and every roof.

**Measured in photographs** whose cameras were worked out from the LiDAR: the columns, windows,
arches and mouldings of the front, and the windows of the side on Tyler Street.

**Simplified or left out:** the carving (scrolls, garlands and shields are plain shapes), the bars
of the windows, half of the joints in the granite, signs, words and flags. No open photograph that
we found shows the back. LiDAR shows the same window ledges there as on the sides, so its windows
follow the sides'. The glass hall behind is another building and isn't here.
"""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model
from three_dgeo_tiles.buildings.models.walls import Front, Section, arched, bow, rect

#: The pavement before the front, which is height 0 in the finished model.
DATUM = 3.2
FOOT = 1.6
#: The way the front runs (degrees from east, anticlockwise), and the anchor in these axes.
TURN, ANCHOR = 250.6, (0.0, 21.0)

#: Material names to (sRGB colour, roughness). The colours are judged from photographs of 2025.
MATERIALS: dict[str, tuple[str, float]] = {
    "stone": ("#d2cbb9", 0.9),
    "wall": ("#c4bca8", 0.9),
    "granite": ("#8b8c8b", 0.85),
    "joint": ("#6c6d6d", 0.9),
    "paint": ("#d0b988", 0.9),
    "shade": ("#b7a274", 0.9),
    "roof": ("#a4a7a8", 0.6),
    "deck": ("#8f9394", 0.8),
    "skylight": ("#7f979f", 0.25),
    "iron": ("#1f2022", 0.5),
    "dial": ("#e8dfc4", 0.6),
    "glass": ("#262b2f", 0.2),
}

#: Heights: the course over the ground floor, the main cornice, the upper cornice, the parapet.
LOW, HIGH, TOP, RAIL = 11.15, 20.1, 24.15, 25.05
#: The sills and heads of the two upper floors.
FIRST, SECOND = (11.3, 14.0), (15.75, 18.05)
#: The outer walls: the pavilions', the sides', the wing's line and the back.
EDGE, SIDE, WING, BACK = 27.2, 26.6, 1.05, 42.4
#: The middle of a pavilion and its tower, from the middle of the front and from its wall.
PAV, DEEP = 22.25, 4.9
#: The bays: along the front, and along the sides.
BAYS = (-14.15, -9.43, -4.72, 0.0, 4.72, 9.43, 14.15)
FLANK = tuple(12.25 + 6.62 * k for k in range(5))
REAR = (-22.2, -14.5, -7.0, 0.0, 7.0, 14.5, 22.2)


class _Post(Front):
    """Adds the parts of this building. Every part of a front stands on its line y = 0."""

    def cornice(self, material: str, x0: float, x1: float, tip: float, out: float, back: float = 0.5, thick: float = 0.5) -> None:  # noqa: E501  # fmt: skip
        """A cornice whose edge is at height ``tip``, with its sloping top."""
        section = [(-out, tip - 0.2), (-out, tip), (back, tip + 0.28), (back, tip - thick),
                   (-out * 0.35, tip - thick)]  # fmt: skip
        self.m.prism(material, section, "x", x0, x1)

    def arcade(self, x0: float, x1: float, arches: list[tuple[float, float, float]], material: str, deep: float = 0.7, courses: int = 4) -> None:  # noqa: E501  # fmt: skip
        """The ground floor's wall with its deep joints. ``arches`` are openings: the middle,
        half the width, and the height where the curve starts."""
        joint = "joint" if material == "granite" else "shade"
        crown = 9.75
        edges = [x0, *(e for at, half, _ in arches for e in (at - half, at + half)), x1]
        for a, b in zip(edges[::2], edges[1::2], strict=True):
            self.box(joint, a + 0.01, b - 0.01, 0.05, deep, FOOT, crown)
            self.box("granite", a - 0.02, b + 0.02, -0.1, 0.3, FOOT, 4.9)
            high = (crown - 4.96) / courses
            for k in range(courses):
                z = 4.96 + k * high
                self.box(material, a, b, 0.0, 0.4, z, z + high - 0.06)
        for at, half, spring in arches:
            ring = [math.pi / 2 * k / 4 for k in range(5)]
            arc = [(half * math.cos(t), spring + half * math.sin(t)) for t in ring]
            for s in (-1, 1):
                piece = [(s * half, crown), *((s * u, z) for u, z in arc), (0.0, crown)]
                self.on(material, piece, at, 0.0, deep)
            key = [(-0.26, spring + half - 0.1), (0.26, spring + half - 0.1), (0.36, 10.7),
                   (-0.36, 10.7)]  # fmt: skip
            self.on("stone" if material == "granite" else material, key, at, 0.3, 0.6)
        self.box(material, x0, x1, 0.0, deep, crown, 10.72)
        self.box(material, x0 - 0.02, x1 + 0.02, -0.2, deep, 10.72, LOW)

    def light(self, at: float, half: float, sill: float, spring: float, y: float = -0.6) -> None:
        """The glass of an arch, set back in it."""
        self.on("glass", arched(half + 0.05, sill, spring, 6), at, y, 0.2)

    def ledge(self, at: float, material: str = "granite", door: bool = False) -> None:
        """The deep sill under an arched window at the sides, over a door or a blank."""
        self.box(material, at - 1.8, at + 1.8, -0.45, 0.65, 5.7, 5.92)
        self.box("glass" if door else "joint", at - 1.42, at + 1.42, 0.35, 0.68, FOOT, 5.75)

    def pane(self, at: float, half: float, z: tuple[float, float], out: float = 0.0, frame: str = "stone") -> None:  # noqa: E501  # fmt: skip
        if frame:
            self.on(frame, rect(half + 0.2, z[0] - 0.05, z[1] + 0.22), at, out + 0.08)
        self.on("glass", rect(half, *z), at, out + 0.1)

    def gable(self, at: float, half: float, bowed: bool = False, out: float = 0.35) -> None:
        """The little pediment over a first-floor window: a level edge with a raised middle."""
        self.on("stone", rect(half, 14.58, 14.78), at, out, 0.5)
        if bowed:
            self.on("stone", bow(0.62, 0.55, 14.75, 5), at, out, 0.5)
            self.on("wall", bow(0.48, 0.42, 14.7, 4), at, out + 0.02, 0.4)
        else:
            self.on("stone", [(-0.62, 14.75), (0.62, 14.75), (0.0, 15.32)], at, out, 0.5)
            self.on("wall", [(-0.45, 14.7), (0.45, 14.7), (0.0, 15.12)], at, out + 0.02, 0.4)

    def sill(self, at: float, half: float, material: str = "stone") -> None:
        self.on(material, rect(half, 15.48, 15.66), at, 0.3, 0.4)

    def column(self, x: float, y: float) -> None:
        """An Ionic column, from its base to its scrolls."""
        part = Model("column")
        part.turned("stone", [(0.44, 11.55), (0.38, 11.85), (0.33, 18.1)], 7)
        self.put_model(part, 0.0, (x, y))
        self.box("stone", x - 0.5, x + 0.5, y - 0.4, y + 0.36, 18.08, 18.42)
        self.box("stone", x - 0.38, x + 0.38, y - 0.36, y + 0.36, 18.4, 18.58)

    def dormer(self, at: float, material: str = "stone", out: float = 0.0) -> None:
        """A window of the top floor, with its flat arch and long keystone."""
        opening = [(-1.2, 20.35), (1.2, 20.35), *bow(1.2, 0.46, 22.36, 4)]
        self.on("glass", opening, at, out + 0.1)
        self.on(material, [(-0.17, 22.75), (0.17, 22.75), (0.24, 23.75), (-0.24, 23.75)], at, out + 0.16)  # noqa: E501  # fmt: skip

    def shield(self, at: float, z: float, half: float, high: float, material: str) -> None:
        """A carved shield, as a plate. The big ones have a round boss."""
        plate = [(half * math.cos(a), z + high * math.sin(a))
                 for a in (math.pi * (k + 0.5) / 4 for k in range(8))]  # fmt: skip
        self.on(material, plate, at, 0.16)
        if material == "stone":
            return
        boss = [(half * 0.5 * math.cos(a), z + high * 0.42 * math.sin(a))
                for a in (math.pi * k / 3 for k in range(6))]  # fmt: skip
        self.on(material, boss, at, 0.3, 0.3)


def _pavilion(lo: float, hi: float, columns: bool) -> _Post:
    """One street side of an end pavilion, about the middle of its tower. The wall runs from
    ``lo`` to ``hi``. The front has two columns in a recess, and a shop door."""
    w = _Post("pavilion")
    half, spring = (1.6, 7.9) if columns else (1.42, 7.98)
    w.arcade(lo, hi, [(0.0, half, spring)], "granite", deep=0.95)
    if columns:
        w.light(0.0, half, 6.6, spring, -0.8)
        w.box("glass", -half, half, 0.7, 0.9, FOOT, 6.4)
        w.box("roof", -2.3, 2.3, -1.45, 0.6, 6.32, 6.56)
        for s in (-1, 1):
            w.shield(s * 3.2, 9.0, 0.82, 1.2, "granite")
            x0, x1 = (lo, -2.9) if s < 0 else (2.9, hi)
            w.box("stone", x0, x1, 0.0, 1.0, LOW, 18.6)
            w.box("stone", s * 2.42 - 0.5, s * 2.42 + 0.5, 0.0, 1.0, LOW, 11.55)
            w.column(s * 2.42, 0.46)
        inner = _Post("recess")
        w.box("wall", -3.0, 3.0, 0.92, 1.2, LOW, 18.6)
    else:
        w.light(0.0, half, 5.9, spring)
        w.ledge(0.0)
        inner = _Post("wall")
        w.box("stone", lo, hi, 0.0, 1.0, LOW, 18.6)
    for s in (-1, 1):
        for z in (FIRST, SECOND):
            inner.pane(s * 0.92, 0.53, z)
        inner.gable(s * 0.92, 0.95)
        inner.sill(s * 0.92, 0.8)
    w.put(inner, 0.0, (0.0, 0.92 if columns else 0.0))
    w.box("stone", lo, hi, 0.0, 1.0, 18.6, 19.65)
    w.box("stone", lo - 0.04, hi + 0.04, -0.08, 1.0, 18.62, 18.8)
    w.brackets(lo + 0.1, hi - 0.1, 0.95, 19.45, 19.75, 0.1, 0.6)
    # The top floor: a round window under a gable that breaks the upper cornice.
    w.box("stone", lo, hi, 0.0, 1.0, 19.6, TOP - 0.2)
    w.on("glass", arched(1.45, 20.35, 21.3, 8), 0.0, 0.07)
    w.on("stone", [(-0.22, 22.7), (0.22, 22.7), (0.3, 23.7), (-0.3, 23.7)], 0.0, 0.25)
    w.on("stone", [(-2.0, 23.9), (2.0, 23.9), (0.0, 25.25)], 0.0, 0.0, 0.6)
    for s in (-1, 1):
        rake = [(s * 2.35, 23.72), (s * 2.35, 24.18), (0.0, 25.7), (0.0, 25.2)]
        w.on("stone", rake, 0.0, 0.52, 0.9)
        w.shield(s * 3.35, 22.4, 0.44, 0.78, "stone")
        x0, x1 = (lo, -2.2) if s < 0 else (2.2, hi)
        w.cornice("stone", x0, x1, TOP, 0.4)
    return w


def _wing() -> _Post:
    """The middle of the front: seven bays with columns in pairs, and the three doors."""
    w = _Post("wing")
    w.arcade(-17.1, 17.1, [(x, 1.3, 8.2) for x in BAYS], "granite")
    w.box("wall", -17.1, 17.1, 0.8, 1.2, LOW, 18.6)
    back = _Post("windows")
    for k, x in enumerate(BAYS):
        for z in (FIRST, SECOND):
            back.pane(x, 0.72, z)
        back.gable(x, 1.25, k % 2 == 1)
        back.sill(x, 0.92)
        door = abs(x) < 5
        w.light(x, 1.3, 5.45 if door else 6.55, 8.2)
        if not door:
            w.box("granite", x - 1.32, x + 1.32, 0.1, 0.65, 5.45, 6.55)
            w.box("glass", x - 1.3, x + 1.3, 0.5, 0.66, FOOT, 5.5)
            w.box("iron", x - 1.35, x + 1.35, -3.8, 0.05, 6.2, 6.4)
        w.dormer(x, out=-0.1)
    w.put(back, 0.0, (0.0, 0.8))
    for k in range(8):
        x = 2.36 + 4.715 * (k - 4)
        w.box("stone", x - 1.05, x + 1.05, -0.06, 0.8, LOW, 11.55)
        for s in (-1, 1):
            w.column(x + s * 0.53, 0.42)
        w.box("stone", x - 0.85, x + 0.85, 0.0, 0.8, 20.2, TOP - 0.2)
        w.box("stone", x - 0.85, x + 0.85, 0.12, 0.92, TOP, 25.4)
    w.box("stone", -17.1, 17.1, 0.02, 1.2, 18.56, 19.65)
    w.box("stone", -17.1, 17.1, -0.06, 0.8, 18.6, 18.78)
    w.brackets(-17.0, 17.0, 0.95, 19.45, 19.75, 0.1, 0.45)
    w.cornice("stone", -17.2, 17.2, HIGH, 0.63, 0.6)
    w.box("stone", -17.1, 17.1, 0.1, 1.0, 19.6, TOP)
    w.cornice("stone", -17.2, 17.2, TOP, 0.4)
    w.box("stone", -17.1, 17.1, 0.2, 0.85, TOP, RAIL)
    # The raised middle with its pediment and flagpole.
    w.on("stone", [(-2.65, 24.1), (2.65, 24.1), (0.0, 25.8)], 0.0, 0.55, 1.0)
    w.on("wall", [(-1.6, 24.2), (1.6, 24.2), (0.0, 25.25)], 0.0, 0.57, 0.5)
    for x, z0, z1, y0 in ((3.15, 24.2, 25.4, 0.15), (2.9, 25.3, 26.45, 0.2),
                          (3.05, 26.05, 26.25, 0.1), (2.35, 26.3, 27.5, 0.25),
                          (2.55, 27.35, 27.6, 0.1), (1.5, 27.5, 28.05, 0.25)):  # fmt: skip
        w.box("stone", -x, x, y0, 1.15, z0, z1)
    w.m.rod("dial", (-0.1, 0.7, 28.0), (-0.1, 0.7, 34.1), 0.07, 0.04, 4)
    return w


def _doorsteps(w: _Post) -> None:
    """The three flights of steps, the lamps between them and the clock over the middle."""
    for x in (-4.72, 0.0, 4.72):
        for k in range(5):
            w.box("granite", x - 1.32, x + 1.32, -0.2 + 0.38 * k, 1.75, FOOT, 3.6 + 0.46 * k)
    for x in (-7.07, -2.36, 2.36, 7.07):
        w.box("granite", x - 1.04, x + 1.04, -0.22, 1.1, FOOT, 4.95)
        w.box("granite", x - 0.55, x + 0.55, -0.12, 0.9, 4.9, 5.5)
        lamp = [(0.36, 5.5), (0.3, 6.3), (0.14, 6.45), (0.09, 7.8)]
        w.m.tapered("iron", (x, 0.35), lamp)
        part = Model("globe")
        part.turned("dial", [(0.0, 7.78), (0.17, 7.95), (0.0, 8.13)], 5)
        w.put_model(part, 0.0, (x, 0.35))
    w.box("iron", -0.18, 0.18, -0.3, 1.6, 13.9, 14.25)
    w.box("iron", -0.18, 0.18, -0.3, 1.6, 11.2, 11.4)
    w.box("iron", -0.12, 0.12, 0.7, 0.95, 11.3, 14.0)
    w.m.rod("iron", (-0.2, -0.05, 12.65), (0.2, -0.05, 12.65), 0.78, 0.78, 10)
    w.m.rod("dial", (-0.22, -0.05, 12.65), (0.22, -0.05, 12.65), 0.64, 0.64, 10)


def _long(x0: float, x1: float, bays: tuple[float, ...], ground: tuple[bool, ...], courses: int = 3) -> _Post:  # noqa: E501  # fmt: skip
    """A painted wall of the sides or the back, with two windows in every bay."""
    w = _Post("long")
    arches = [(x, 1.42, 7.98) for x, on in zip(bays, ground, strict=True) if on]
    w.arcade(x0, x1, arches, "paint", courses=courses)
    for x, _, spring in arches:
        w.light(x, 1.42, 5.9, spring)
        w.ledge(x, door=True)
    w.box("shade", x0, x1, 0.25, 0.7, LOW, 19.0)
    for x in bays:
        for s in (-1, 1):
            for z in (FIRST, SECOND):
                w.pane(x + s * 0.9, 0.5, z, -0.25, "")
        w.sill(x, 1.75, "paint")
        w.dormer(x, "paint", -0.05)
    ends = [x0, *((a + b) / 2 for a, b in itertools.pairwise(bays)), x1]
    for x in ends:
        a, b = max(x0, x - 0.95), min(x1, x + 0.95)
        w.box("paint", a, b, -0.02, 0.5, LOW, TOP - 0.2)
    w.box("paint", x0, x1, 0.0, 0.7, 18.6, 19.65)
    w.cornice("paint", x0, x1, HIGH, 0.8, 0.6, 0.7)
    w.box("paint", x0, x1, 0.05, 0.7, 19.6, TOP)
    w.cornice("paint", x0, x1, TOP, 0.38)
    w.box("paint", x0, x1, 0.12, 0.65, TOP, 24.95)
    return w


def _tower(w: _Post, cx: float) -> None:
    """A tower on an end pavilion: four faces with a gable, four canted corners, and a dome."""
    t = _Post("tower")

    def star(material: str, z0: float, z1: float, more: float) -> None:
        a, b, c, d = 3.6 + more, 2.25, 2.75 + more * 0.35, 4.45 + more
        t.box(material, -a, a, -a, a, z0, z1)
        for k in range(4):
            part = _Post("corner")
            plan: Section = [(b, -a + 0.3), (c, -d), (d, -c), (a - 0.3, -b), (2.0, -2.0)]
            part.upright(material, plan, z0, z1)
            t.put(part, 90.0 * k, (0.0, 0.0))

    star("stone", 23.2, 28.8, 0.0)
    star("stone", 28.8, 29.35, 0.4)
    for k in range(4):
        f = _Post("face")
        for s in (-1, 1):
            f.pane(s * 0.72, 0.36, (26.2, 28.15), frame="")
            f.on("stone", [(-0.13, 28.15), (0.13, 28.15), (0.2, 28.8), (-0.2, 28.8)], s * 0.72, 0.16)  # noqa: E501  # fmt: skip
        f.on("stone", [(-1.55, 29.2), (1.55, 29.2), (0.0, 30.6)], 0.0, 0.42, 1.6)
        f.on("wall", [(-0.95, 29.3), (0.95, 29.3), (0.0, 30.15)], 0.0, 0.44, 0.4)
        t.put(f, 90.0 * k, (3.6 * math.sin(math.pi / 2 * k), -3.6 * math.cos(math.pi / 2 * k)))
        c = _Post("scroll")
        c.m.rod("stone", (-0.95, -4.35, 29.95), (0.95, -4.35, 29.95), 0.45, 0.45, 7)
        c.box("stone", -0.8, 0.8, -4.3, -3.0, 29.3, 30.0)
        t.put(c, 45.0 + 90.0 * k, (0.0, 0.0))
    t.m.tapered("stone", (0.0, 0.0), [(3.6, 29.3), (3.2, 30.0), (3.05, 31.0)], 8)
    dome = [(3.05 * math.cos(a), 31.0 + 2.72 * math.sin(a))
            for a in (math.pi / 2 * k / 5 for k in range(6))]  # fmt: skip
    dome[-1] = (0.0, 33.72)
    t.m.turned("stone", dome, 14)
    w.put(t, 0.0, (cx, DEEP))


def _roofs(w: _Post) -> None:
    """The roofs behind the parapets, all from LiDAR."""
    w.box("wall", -25.7, 25.7, 2.0, 41.5, FOOT, 23.1)
    w.box("deck", -26.2, 26.2, 1.8, 42.0, 23.1, 23.28)
    for s in (-1, 1):
        a, b = sorted((s * 11.7, s * 18.2))
        w.box("deck", a, b, 1.8, 10.2, 23.2, 23.88)
        a, b = sorted((s * 17.95, s * EDGE))
        w.box("wall", a, b, 1.0, 9.3, LOW, 23.3)
        a, b = sorted((s * 18.0, s * 27.05))
        w.box("stone", a, b, 0.2, 9.25, 23.2, 25.1)
        w.box("deck", a, b, 0.15, 9.3, 25.1, 25.28)
    front = [(15.0, 23.2), (15.0, 25.65), (22.35, 27.48), (29.35, 25.75), (29.35, 23.2)]
    back = [(29.3, 23.2), (29.3, 25.75), (35.4, 27.55), (40.65, 26.2), (40.65, 23.2)]
    w.m.prism("roof", front, "x", -18.42, -9.8)
    w.m.prism("skylight", front, "x", -9.8, 9.8)
    w.m.prism("roof", front, "x", 9.8, 10.9)
    w.m.prism("roof", [(15.0, 23.2), (15.0, 25.65), (22.4, 27.48), (22.4, 23.2)], "x", 10.9, 18.42)
    w.m.prism("roof", [(27.9, 23.2), (27.9, 26.1), (29.35, 25.75), (29.35, 23.2)], "x", 10.9, 18.42)
    w.box("deck", 11.5, 17.6, 22.6, 26.6, 23.2, 24.6)
    w.m.prism("roof", back, "x", -18.42, -5.0)
    w.m.prism("roof", back, "x", 5.5, 18.42)
    w.m.prism("roof", [(35.6, 23.2), (35.6, 27.5), (40.65, 26.2), (40.65, 23.2)], "x", -5.0, 5.5)
    w.box("deck", -2.4, 3.3, 32.0, 35.0, 23.2, 26.35)
    w.box("deck", -6.8, -2.45, 5.05, 9.4, 26.2, 26.68)
    w.box("wall", -6.5, -2.7, 5.4, 9.1, 23.2, 26.3)
    w.box("deck", -1.8, 1.2, 6.0, 9.0, 23.2, 26.0)
    w.box("deck", 2.4, 7.6, 5.2, 9.0, 23.2, 24.1)


def build() -> Model:
    w = _Post("auckland_chief_post_office")
    _roofs(w)
    w.put(_wing(), 0.0, (0.0, WING))
    _doorsteps(w)
    outer, inner = EDGE - PAV, PAV - 17.95
    for s in (-1, 1):
        lo, hi = (-outer, inner) if s < 0 else (-inner, outer)
        w.put(_pavilion(lo, hi, True), 0.0, (s * PAV, 0.0))
        # The side of the pavilion, then the long painted wall behind it.
        lo, hi = (DEEP - 9.3, DEEP) if s < 0 else (-DEEP, 9.3 - DEEP)
        w.put(_pavilion(lo, hi, False), s * 90.0, (s * EDGE, DEEP))
        a, b = sorted((s * 9.3, s * BACK))
        bays = tuple(sorted(s * y for y in FLANK))
        w.put(_long(a, b, bays, (True,) * 5), s * 90.0, (s * SIDE, 0.0))
        # The setback between the pavilion and the wing.
        a, b = sorted((s * 17.05, s * 18.0))
        w.box("granite", a, b, 0.4, 1.3, FOOT, LOW)
        w.box("stone", a, b, 0.4, 1.3, LOW, TOP)
        for z, out in ((HIGH, 0.8), (TOP, 0.45)):
            a, b = sorted((s * (17.95 - out), s * (EDGE + out)))
            w.box("stone", a, b, -out, 9.3 + 0.3, z - 0.2, z)
        _tower(w, s * PAV)
        for y in (15.56, 22.18, 28.8, 35.42):
            a, b = sorted((s * 25.95, s * 26.55))
            w.box("paint", a, b, y - 0.85, y + 0.85, 24.1, 25.42)
    rear = _long(-SIDE, SIDE, REAR, (True, True, False, False, False, True, True), 1)
    w.put(rear, 180.0, (0.0, BACK))
    return w.m.placed(TURN, ANCHOR, DATUM)
