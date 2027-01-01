"""The Landing Service Building, Timaru (three bays, 1870 to 1876).

Sizes: the roofs, the coping and the ground come from LiDAR of 2020, and the walls from three
photographs of 2026 whose cameras were worked out from it. Heights are above NZVD2016. The plan's
x axis runs along George Street, to the right as seen from it, and y goes into the building. The
three bays lie side by side behind the front on George Street. The third one is askew.

The signs, the lettering and the glass conference centre at the south end are left out. The walls
of the small block at the south are plain: no open photograph shows them (ADR 0156)."""

from __future__ import annotations

import itertools
import math

from three_dgeo_tiles.buildings.models.mesh import Model, Point
from three_dgeo_tiles.buildings.models.walls import Boarded, Section, rect

MATERIALS: dict[str, tuple[str, float]] = {
    "sandstone": ("#a2947c", 0.9),
    "dressed": ("#b0a188", 0.9),
    "basalt": ("#6b6864", 0.9),
    "brick": ("#9a5a45", 0.9),
    "white": ("#e6e6e2", 0.6),
    "glass": ("#2f363c", 0.25),
    "board": ("#a3b1c9", 0.8),
    "wood": ("#4f392c", 0.7),
    "roof": ("#6d7076", 0.5),
    "gutter": ("#34353a", 0.5),
}

DATUM = 5.2
TURN = 122.1
CENTRE = (0.0, 0.0)
FOOT = 4.7

FRONT_Y, NORTH_X = -18.55, 14.58
CORNERS = ((-10.1, 3.3), (17.4, 3.3), (19.75, 10.3), (-5.2, 17.35))  # the walls of the third bay

UPPER = ((-9.36, 0.565, 9.25), (-6.2, 0.435, 9.78), (-3.21, 0.435, 9.78), (0.0, 0.575, 9.32), (3.17, 0.435, 9.78), (6.22, 0.43, 9.78), (9.37, 0.575, 9.25))  # noqa: E501  # fmt: skip
ARCHES = ((-9.42, 1.36, 0.65), (0.0, 1.21, 0.8), (9.34, 1.3, 0.72))
SMALL = (-5.73, -3.62, 3.55, 5.68)


def _arc(half: float, rise: float, spring: float, steps: int) -> Section:
    """The left half of a round or flattened arch, from its foot to its crown."""
    turns = [math.pi / 2 * k / steps for k in range(steps + 1)]
    return [(-half * math.cos(a), spring + rise * math.sin(a)) for a in turns]


class _Wall(Boarded):
    """A piece of a wall in its own axes, with openings that go back into it."""

    def flat(self, material: str, section: Section, at: float, out: float, deep: float = 0.3) -> None:  # noqa: E501  # fmt: skip
        super().flat(material, section, at, out, max(deep, 0.2 - out))

    def round(self, material: str, t: float, half: float, x0: float, x1: float, foot: float, arc: Section, z1: float, out: float, deep: float = 0.45) -> None:  # noqa: E501  # fmt: skip
        """The wall round an opening, from ``x0`` to ``x1`` and up to ``z1``, in two halves."""
        for s, far in ((1, t - x0), (-1, x1 - t)):
            part = [(-far, z1), (-far, foot), (-half, foot), *arc, (0.0, z1)]
            self.on(material, [(s * u, z) for u, z in part], t, out, out + deep)

    def voussoirs(self, material: str, t: float, arc: Section, spring: float, width: float, out: float) -> None:  # noqa: E501  # fmt: skip
        """A flat ring over an arch."""
        outer = [(u * (1 + width / abs(arc[0][0])), spring + (z - spring) * (1 + width / (arc[-1][1] - spring))) for u, z in arc]  # noqa: E501  # fmt: skip
        for s in (1, -1):
            for (a, b), (c, d) in zip(itertools.pairwise(arc), itertools.pairwise(outer), strict=True):  # noqa: E501  # fmt: skip
                quad = [(s * u, z) for u, z in (a, b, d, c)]
                self.flat(material, quad if s > 0 else quad[::-1], t, out)

    def sash(self, at: float, half: float, z0: float, z1: float, out: float) -> None:
        """A white sash window with three panes across and four up."""
        self.strip("glass", at - half, at + half, z0, z1, out)
        mid, bar = (z0 + z1) / 2, 0.025
        for x in (at - half / 3, at + half / 3):
            self.strip("white", x - bar / 2, x + bar / 2, z0, z1, out + 0.02)
        for z in ((z0 + mid) / 2, (mid + z1) / 2):
            self.strip("white", at - half, at + half, z - bar / 2, z + bar / 2, out + 0.025)
        for a, b, c, d in ((at - half, at + half, z0, z0 + 0.09), (at - half, at + half, z1 - 0.07, z1), (at - half, at + half, mid - 0.04, mid + 0.04), (at - half, at - half + 0.06, z0, z1), (at + half - 0.06, at + half, z0, z1)):  # noqa: E501  # fmt: skip
            self.strip("white", a, b, c, d, out + 0.035)


def _street() -> Model:
    """The front on George Street. Its line is the face of the wall."""
    w = _Wall("street")
    edge = [-11.5, *((a[0] + b[0]) / 2 for a, b in itertools.pairwise(UPPER)), 11.55]
    for (t, half, sill), x0, x1 in zip(UPPER, edge, edge[1:], strict=False):
        flat = [(-half, 11.42), (0.0, 11.42)]
        if t == 0.0:
            flat = _arc(half, 0.13, 11.21, 3)
        w.round("sandstone", t, half, x0, x1, sill, flat, 11.55, 0.0)
        w.band("sandstone", x0, x1, 9.15, sill, 0.0)
        w.on("dressed", rect(half + 0.13, 11.42, 11.56), t, 0.03)
        if t == 0.0:
            w.strip("wood", t - half, t + half, sill, 11.4, -0.3)
            w.band("white", t - half - 0.03, t + half + 0.03, 9.23, 9.33, 0.05)
            continue
        if sill < 9.5:
            w.strip("wood", t - half, t + half, sill, 9.94, -0.2)
        else:
            w.band("dressed", t - half - 0.2, t + half + 0.2, sill - 0.14, sill, 0.1)
        w.sash(t, half, max(sill, 9.93), 11.42, -0.2)
    w.band("basalt", -11.5, 11.55, 11.55, 12.56, 0.01)
    w.band("dressed", -11.6, 11.65, 12.56, 12.76, 0.17)
    w.band("dressed", -11.53, 11.58, 8.97, 9.2, 0.13)
    w.box("wood", -0.22, 0.11, -0.9, 0.4, 12.05, 12.35)  # the beam of the hoist

    for (t, half, rise), (x0, x1) in zip(ARCHES, ((-11.57, -7.27), (-2.0, 2.0), (7.25, 11.62)), strict=True):  # noqa: E501  # fmt: skip
        arc = _arc(half, rise, 8.38 - rise, 6)
        w.round("sandstone", t, half, x0, x1, FOOT, arc, 9.0, 0.08, 0.6)
        w.voussoirs("dressed", t, arc, 8.38 - rise, 0.42, 0.13)
        if t < -5:
            w.strip("sandstone", x0 + 0.1, x1 - 0.1, FOOT, 8.6, 0.0)  # filled in with stone
        else:
            w.strip("board", x0 + 0.3, x1 - 0.3, 5.4, 8.6, -0.35)
            w.band("basalt", t - half, t + half, FOOT, 5.4, -0.2)
        for k in range(1, 9):  # the joints between the large blocks
            z = 5.2 + 0.4 * k
            if z < 7.6:
                for a, b in ((x0, t - half), (t + half, x1)):
                    w.band("dressed", a + 0.03, b - 0.03, z - 0.33, z, 0.13)
    for x0, mid, x1, a, b in ((-7.27, -4.67, -2.0, *SMALL[:2]), (2.0, 4.62, 7.25, *SMALL[2:])):
        for t, p, q in ((a, x0, mid), (b, mid, x1)):
            arc = _arc(0.48, 0.48, 7.76, 5)
            w.round("sandstone", t, 0.48, p, q, 6.23, arc, 9.0, 0.0)
            w.band("sandstone", p, q, FOOT, 6.23, 0.0)
            w.voussoirs("dressed", t, arc, 7.76, 0.34, 0.05)
            w.on("dressed", [(-0.13, 8.2), (0.13, 8.2), (0.2, 8.62), (-0.2, 8.62)], t, 0.1)
            w.band("dressed", t - 0.65, t + 0.65, 6.07, 6.23, 0.1)
            w.strip("board", t - 0.6, t + 0.6, 6.2, 8.3, -0.2)
    return w.m


def _jambs(w: _Wall, t: float, half: float, z0: float, z1: float) -> None:
    """Brick round a small window in a wall of basalt."""
    for s in (-1, 1):
        a, b = sorted((t + s * half, t + s * (half + 0.3)))
        w.band("brick", a, b, z0 - 0.05, z1, 0.03)
    w.band("brick", t - half - 0.35, t + half + 0.35, z1, z1 + 0.25, 0.04)


def _brick_arch(w: _Wall, t: float, half: float, spring: float, width: float, out: float) -> None:
    arc = _arc(half, half, spring, 7)
    for s in (-1, 1):
        a, b = sorted((t + s * half, t + s * (half + width)))
        w.band("brick", a, b, FOOT, spring, out)
    w.voussoirs("brick", t, arc, spring, width, out)


def _north() -> Model:
    """The end of the second bay, with the brick arch: x runs along the plan's y."""
    w = _Wall("north")
    top, mid = 11.95, -4.45
    w.round("basalt", -2.07, 1.31, mid, 3.3, FOOT, _arc(1.31, 1.31, 7.36, 7), top, 0.0, 0.9)
    _brick_arch(w, -2.07, 1.31, 7.36, 0.52, 0.12)
    w.round("basalt", -5.6, 0.5, -7.95, mid, 7.26, [(-0.5, 8.63), (0.0, 8.63)], top, 0.0)
    w.band("basalt", -7.95, mid, FOOT, 7.26, 0.0)
    _jambs(w, -5.6, 0.5, 7.26, 8.63)
    w.strip("glass", -6.1, -5.1, 7.26, 8.63, -0.25)
    for x in (-5.95, -5.6, -5.25):
        w.strip("wood", x - 0.03, x + 0.03, 7.26, 8.63, -0.22)
    w.strip("glass", -3.5, -0.6, 5.2, 8.8, -0.55)
    for a, b, c, d in ((-2.75, -2.6, 5.2, 7.8), (-1.54, -1.39, 5.2, 7.8), (-2.15, -1.99, 5.2, 8.0), (-3.4, -0.7, 5.2, 5.5), (-2.7, -1.4, 6.2, 6.35), (-3.4, -0.7, 7.75, 7.9)):  # noqa: E501  # fmt: skip
        w.strip("wood", a, b, c, d, -0.5)
    return w.m


def _askew() -> Model:
    """The north end of the third bay."""
    w = _Wall("askew")
    length = math.dist(CORNERS[1], CORNERS[2])
    w.round("basalt", 3.67, 0.57, 0.0, length, 7.24, [(-0.57, 8.82), (0.0, 8.82)], 11.95, 0.0)
    w.band("basalt", 0.0, length, FOOT, 7.24, 0.0)
    _jambs(w, 3.67, 0.57, 7.24, 8.82)
    w.strip("glass", 3.1, 4.24, 7.24, 8.82, -0.25)
    for x in (3.14, 3.48, 3.86, 4.2):
        w.strip("wood", x - 0.03, x + 0.03, 7.24, 8.82, -0.22)
    return w.m


def _side() -> Model:
    """The short piece of the third bay's wall beside the second bay, with a narrow door."""
    w = _Wall("side")
    w.round("basalt", 15.6, 0.72, 14.4, 17.4, FOOT, _arc(0.72, 0.72, 7.78, 6), 11.95, 0.0, 0.8)
    _brick_arch(w, 15.6, 0.72, 7.78, 0.27, 0.04)
    w.strip("glass", 14.8, 16.4, 5.2, 8.6, -0.5)
    w.band("wood", 14.88, 16.32, FOOT, 5.3, -0.3)
    return w.m


def _back() -> Model:
    """The long wall at the back of the third bay."""
    w = _Wall("back")
    length = math.dist(CORNERS[2], CORNERS[3])
    w.band("basalt", 0.0, 12.0, FOOT, 9.7, 0.0)
    w.round("basalt", 9.2, 0.45, 0.0, 12.0, 9.7, [(-0.45, 11.35), (0.0, 11.35)], 11.95, 0.0)
    _jambs(w, 9.2, 0.45, 9.7, 11.35)
    w.sash(9.2, 0.45, 9.7, 11.35, -0.2)
    w.round("basalt", 16.05, 1.05, 12.0, length, FOOT, _arc(1.05, 1.05, 7.25, 6), 11.95, 0.0, 0.8)
    _brick_arch(w, 16.05, 1.05, 7.25, 0.3, 0.05)
    w.strip("glass", 14.9, 17.2, 5.2, 8.4, -0.5)
    return w.m


def _lantern() -> Model:
    """The glazed box on the ridge of the third bay, about its own middle."""
    w = _Wall("lantern")
    a, b = 3.35, 1.55
    w.box("glass", -a + 0.05, a - 0.05, -b + 0.05, b - 0.05, 13.0, 15.95)
    for y in (-b, b - 0.1):
        w.box("white", -a, a, y, y + 0.1, 12.6, 14.75)
        w.box("white", -a, a, y, y + 0.1, 15.82, 16.0)
        for k in range(6):
            x = -a + 0.06 + k * (2 * a - 0.12) / 5
            w.box("white", x - 0.06, x + 0.06, y, y + 0.1, 14.7, 15.9)
    for x in (-a, a - 0.1):
        w.box("white", x, x + 0.1, -b, b, 12.6, 14.9)
        for k in range(5):
            y = -b + 0.06 + k * (2 * b - 0.12) / 4
            w.box("white", x, x + 0.1, y - 0.05, y + 0.05, 14.8, 16.05)
    gable = [(-b - 0.2, 15.95), (b + 0.2, 15.95), (b + 0.2, 16.06), (0.0, 16.24), (-b - 0.2, 16.06)]
    w.m.prism("roof", gable, "x", -a - 0.25, a + 0.25)
    return w.m


def _roofs(w: Boarded) -> None:
    eave = 11.83
    first: dict[str, Point] = {
        "a": (-11.95, -17.1, 12.0), "b": (-10.4, -17.1, 12.72), "c": (10.5, -17.1, 12.72),
        "d": (11.8, -17.1, 12.23), "e": (11.8, -8.2, 12.12), "f": (10.93, -8.2, 12.53),
        "g": (-10.37, -8.2, 12.53), "h": (-11.95, -8.2, 12.0),
        "r": (-6.14, -12.9, 14.89), "s": (6.09, -12.9, 14.89),
    }  # fmt: skip
    w.mesh("roof", (first, "a b r,b c s,b s r,c d s,d e s,e f s,f g r,f r s,g h r,h a r"), 11.96)
    second: dict[str, Point] = {
        "a": (-12.0, -7.4, 11.87), "b": (-10.25, -7.4, 12.52), "c": (13.91, -7.4, 12.52),
        "d": (14.88, -8.25, 12.0), "e": (14.88, 3.2, 11.99), "f": (13.94, 3.2, 12.5),
        "g": (-9.9, 3.2, 12.5), "h": (-11.0, 3.2, 11.95),
        "r": (-4.4, -2.2, 15.54), "s": (8.37, -2.2, 15.54),
        "m": (11.85, -7.4, 12.52), "n": (11.85, -8.25, 12.02),
    }  # fmt: skip
    w.mesh(
        "roof",
        (second, "a b r,b m s,m c s,m n d,m d c,b s r,c d s,d e s,e f s,f g r,f r s,g h r,h a r"),
        eave,
    )
    third: dict[str, Point] = {
        "a": (-10.35, 3.4, 12.0), "b": (4.0, 3.4, 12.32), "c": (17.68, 3.05, 12.25),
        "d": (19.98, 10.45, 12.02), "e": (8.0, 13.85, 12.1), "f": (-6.1, 17.55, 11.95),
        "r": (-1.57, 9.47, 14.86), "s": (4.0, 8.9, 14.82), "t": (14.85, 7.42, 14.8),
        "k": (3.5, 6.0, 13.42), "l": (13.5, 3.65, 12.53),
    }  # fmt: skip
    front = "a b k,a k r,r k s,b l k,b c l,c t l,k l t,k t s"
    w.mesh("roof", (third, front + ",c d t,d e t,e s t,e f r,e r s,f a r"), eave)
    block: dict[str, Point] = {
        "a": (-18.2, -8.35, 11.68), "b": (-12.4, -8.35, 11.68), "c": (-10.7, 4.5, 11.65),
        "d": (-18.2, 4.5, 11.65), "r": (-15.1, -5.4, 13.35), "s": (-14.7, 0.8, 13.5),
    }  # fmt: skip
    w.mesh("roof", (block, "a b r,b c s,b s r,c d s,d a r,d r s"), 11.5)
    w.box("roof", -5.6, 8.8, 3.85, 3.95, 12.3, 14.12)
    w.m.prism("roof", [(-1.3, 12.6), (3.95, 12.6), (3.95, 14.13), (-1.3, 14.87)], "x", -5.6, 8.8)
    w.box("roof", -0.6, 2.1, 2.3, 4.0, 12.3, 16.62)
    # what stands on the roofs and only LiDAR shows
    w.box("roof", -7.5, -3.3, 1.5, 3.9, 12.3, 15.18)
    w.box("roof", -11.6, -10.55, -2.0, 2.4, 11.9, 13.15)
    w.box("roof", -6.1, -5.25, 13.4, 14.3, 11.9, 13.8)
    for x0, x1 in ((-3.9, -3.1), (-0.6, 0.2), (3.7, 4.8)):
        w.box("roof", x0, x1, -8.15, -7.3, 12.2, 13.83)
    w.box("roof", -11.4, 11.6, -18.2, -17.0, 12.3, 12.7)  # the flat strip behind the coping
    w.box("roof", -10.4, 11.6, -8.3, -7.3, 12.0, 12.52)  # the gutters between the bays
    w.box("roof", -10.2, 14.4, 3.1, 3.5, 12.0, 12.5)


def _gutters(w: Boarded) -> None:
    """The dark gutters, just outside the edges of the roofs."""
    z0, z1 = 11.81, 11.95
    w.box("gutter", 11.5, 11.83, -17.3, -7.9, 11.94, 12.07)
    w.box("gutter", 14.5, 14.95, -8.1, 3.3, z0, z1)
    w.box("gutter", 11.6, 14.95, -8.3, -7.3, z0, z1)
    x = 0.22
    ring = [(14.9, 3.0), (17.72, 3.0), (20.05, 10.47), (-5.5, 17.68)]
    for (a, b), (c, d) in itertools.pairwise(ring):
        n = math.hypot(c - a, d - b)
        p, q = (b - d) / n * x, (c - a) / n * x
        w.upright("gutter", [(a, b), (c, d), (c + p, d + q), (a + p, b + q)], z0, z1)


def build() -> Model:
    w = Boarded("landing_service_building_timaru")
    top = 11.9
    w.box("basalt", -11.45, 11.55, FRONT_Y + 0.55, -7.9, FOOT, top + 0.4)
    w.box("basalt", -11.1, NORTH_X - 0.85, -7.95, 3.4, FOOT, top + 0.05)
    lines = [(-10.1, 3.35), (16.6, 4.15), (18.75, 9.7), (-5.0, 16.5)]
    w.upright("basalt", lines, FOOT, top + 0.05)
    w.box("basalt", -17.9, -11.05, -7.5, 4.5, FOOT, 11.6)
    w.box("basalt", 11.5, NORTH_X - 0.02, -7.97, -7.3, FOOT, top)
    w.put_model(_street(), 0, (0.0, FRONT_Y))
    w.put_model(_north(), 90, (NORTH_X, 0.0))
    w.put_model(_side(), 0, (0.0, CORNERS[1][1]))
    for part, (a, b) in ((_askew(), CORNERS[1:3]), (_back(), CORNERS[2:4])):
        w.put_model(part, math.degrees(math.atan2(b[1] - a[1], b[0] - a[0])), a)
    w.upright("basalt", [(-10.1, 3.3), (-9.3, 3.3), (-4.4, 17.12), (-5.2, 17.35)], FOOT, top)
    w.put_model(_lantern(), -8.5, (4.8, 8.68))
    _roofs(w)
    _gutters(w)
    return w.m.placed(TURN, CENTRE, DATUM)
