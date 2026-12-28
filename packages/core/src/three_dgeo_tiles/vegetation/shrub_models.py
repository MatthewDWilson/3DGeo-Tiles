# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated garden shrubs and succulent rosettes (owner, hub #65, 28 Dec 2026), after the
small-plants agent's sourced reports. Two kinds of form:

- **card shrubs** (:class:`ShrubForm`): a few stems from the ground and a crown of leafy
  twig cards, set on a crown profile and facing out. A share of the cards sits deeper, so
  the crown is not see-through. Card normals follow the crown, not the card, so a shrub is
  lit as one rounded body; the cards are double-sided, and the few backs seen through a
  gap are dark, as the inside of a shrub is.
- **rosettes** (:class:`RosetteForm`): solid leaves with a thickness and a channel
  (:func:`succulent_leaf`), for agaves and aloes, whose thick leaves a card cannot show.

Leaf and flower cards are drawn here (:class:`Twig`), each with its species' own leaf
shape, spacing and colours, so no photo is needed. Flowers are ``flower_<id>`` parts, shown
in the window of the ``shrub-<id>`` phenology profile. Models are ``kind`` ``shrub``
(ADR 0132, amendment): no tree is ever drawn as one unless ``taxa.json`` says so.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import _directions

if TYPE_CHECKING:
    from PIL.Image import Image

    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
_GOLDEN = 2.399963
_CARD_UV = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]])  # v = 1 at the foot
_CARD_TRIS = np.array([[0, 1, 2], [0, 2, 3]])


# -- forms -------------------------------------------------------------------------------


@dataclass(frozen=True)
class ShrubForm:
    height_m: float
    width_m: float
    #: Crown radius as a share of half the width, at equal steps from the crown's foot to
    #: its top.
    profile: tuple[float, ...]
    #: Height of the lowest foliage, as a share of the height.
    foot: float
    stems: int
    stem_radius_m: float
    #: Leafy twig cards: how many, their length and width (m), and how far they point above
    #: the horizontal, in degrees, at the crown's foot and at its top.
    cards: int
    card_m: tuple[float, float]
    card_el: tuple[float, float]
    #: Share of the cards set deeper in the crown.
    inner: float = 0.3
    #: Outline noise: how far a card's tip may fall short of or pass the profile (share).
    rough: float = 0.12
    #: Long shoots standing out of the crown: how many, and their length (m).
    canes: int = 0
    cane_m: tuple[float, float] = (0.0, 0.0)
    #: Flower cards: how many, their size (m), and the lowest share of the crown they are on.
    flowers: int = 0
    flower_m: tuple[float, float] = (0.0, 0.0)
    flower_from: float = 0.35
    #: One flower a card, bent into a shallow funnel and facing out (hibiscus).
    funnel: bool = False


@dataclass(frozen=True)
class RosetteForm:
    """Solid leaves round a centre; lengths in metres, angles in degrees."""

    leaves: int
    length_m: float
    width_m: float
    thick_m: tuple[float, float]  # at the foot, in the middle
    #: Leaf width as a share of ``width_m`` at 0, 25, 50, 75 and 100% of its length.
    profile: tuple[float, float, float, float, float]
    channel: float  # depth of the hollow above, as a share of the width
    el: tuple[float, float]  # innermost, outermost leaf above the horizontal
    sag: tuple[float, float]  # drop of the tip as a share of the length, inner to outer
    bend_from: float  # the leaf is straight up to here
    segments: int
    stem_m: float = 0.0
    stem_radius_m: float = 0.0


SHRUBS: dict[str, ShrubForm] = {
    # oleander (Nerium oleander): upswept, spiky outline, widest at 60% of the height
    "oleander": ShrubForm(
        2.6, 2.4, (0.45, 0.78, 0.96, 1.0, 0.86, 0.45), 0.06, 9, 0.022,
        cards=230, card_m=(0.46, 0.34), card_el=(28.0, 72.0), rough=0.16,
        flowers=60, flower_m=(0.17, 0.17), flower_from=0.4,
    ),
    # bougainvillea, free-standing: a flat dome of arching canes, bracts on the outside
    "bougainvillea": ShrubForm(
        1.6, 2.6, (0.86, 1.0, 0.98, 0.86, 0.62, 0.25), 0.02, 6, 0.028,
        cards=210, card_m=(0.40, 0.30), card_el=(-18.0, 55.0), rough=0.14,
        canes=10, cane_m=(0.4, 0.8), flowers=120, flower_m=(0.30, 0.24), flower_from=0.25,
    ),
    # hibiscus (Hibiscus rosa-sinensis): an upright egg, glossy leaves, single flowers
    "hibiscus": ShrubForm(
        2.2, 1.8, (0.62, 0.92, 1.0, 0.94, 0.74, 0.36), 0.08, 5, 0.024,
        cards=220, card_m=(0.36, 0.28), card_el=(0.0, 60.0), rough=0.1,
        flowers=22, flower_m=(0.14, 0.14), flower_from=0.25, funnel=True,
    ),
}  # fmt: skip

ROSETTES: dict[str, RosetteForm] = {
    # foxtail agave (Agave attenuata): soft pale leaves in an even backward arch
    "agave_attenuata": RosetteForm(
        32, 0.60, 0.14, (0.04, 0.011), (0.45, 0.8, 1.0, 0.75, 0.0), 0.08,
        el=(88.0, 12.0), sag=(0.0, 0.25), bend_from=0.0, segments=5,
        stem_m=0.25, stem_radius_m=0.07,
    ),
    # century plant (Agave americana): stiff blue-grey swords, some outer ones bent over
    "agave_americana": RosetteForm(
        28, 1.15, 0.18, (0.06, 0.022), (0.75, 0.85, 1.0, 0.7, 0.0), 0.15,
        el=(85.0, 12.0), sag=(0.0, 0.05), bend_from=0.55, segments=5,
    ),
    # soap aloe (Aloe maculata): a low spotted rosette, widest at the leaf's foot
    "aloe_maculata": RosetteForm(
        16, 0.26, 0.085, (0.012, 0.005), (1.0, 0.9, 0.7, 0.4, 0.0), 0.10,
        el=(70.0, 5.0), sag=(0.05, 0.30), bend_from=0.5, segments=4,
    ),
}  # fmt: skip

#: Fixed seeds: a new model takes the next number, so adding one never changes another.
SEEDS: dict[str, int] = {
    "oleander": 1000,
    "bougainvillea": 1001,
    "hibiscus": 1002,
    "agave_attenuata": 1003,
    "agave_americana": 1004,
    "aloe_maculata": 1005,
}


# -- card shrubs -------------------------------------------------------------------------


def _unit(v: F) -> F:
    n = float(vm.norm(v))
    return v / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])


def _out(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def _cross(a: F, b: F) -> F:
    return np.array(
        [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    )


def _radius(f: ShrubForm, t: float) -> float:
    """The crown's radius (m) at share ``t`` of its own height."""
    k = min(max(t, 0.0), 1.0) * (len(f.profile) - 1)
    i = min(int(k), len(f.profile) - 2)
    return (f.profile[i] + (f.profile[i + 1] - f.profile[i]) * (k - i)) * f.width_m / 2


def _card(b: Builder, mat: str, foot: F, along: F, face: F, size: tuple[float, float],
          normal: F) -> None:  # fmt: skip
    """One quad from ``foot`` along ``along``, turned as far towards ``face`` as it can be,
    lit with ``normal``."""
    a = _unit(along)
    side = _unit(_cross(a, face))
    h = side * size[1] / 2
    tip = foot + a * size[0]
    pos = np.array([foot - h, foot + h, tip + h, tip - h])
    n = np.tile(_unit(normal), (4, 1))
    b.add(mat, pos, n, _CARD_UV.copy(), _CARD_TRIS.copy())


def _funnel(b: Builder, mat: str, centre: F, d: F, size: float, turn: float) -> None:
    """One open flower facing ``d``: a six-sided disc whose rim stands forward of its
    centre, so it reads as a funnel from the side too (6 triangles)."""
    s = _unit(_cross(d, UP) + np.array([1e-6, 0.0, 0.0]))
    u = _unit(_cross(s, d))
    pos, uv = [centre], [[0.5, 0.5]]
    for k in range(6):
        a = turn + 2 * math.pi * k / 6
        c, q = math.cos(a), math.sin(a)
        pos.append(centre + (s * c + u * q) * size / 2 + d * size * 0.22)
        uv.append([0.5 + 0.5 * c, 0.5 - 0.5 * q])
    tris = np.array([[0, 1 + k, 1 + (k + 1) % 6] for k in range(6)])
    b.add(mat, np.array(pos), np.tile(d, (7, 1)), np.array(uv), tris)


def shrub(name: str) -> Model:
    """The card shrub ``name`` of :data:`SHRUBS`."""
    f = SHRUBS[name]
    rng = np.random.default_rng(SEEDS[name])
    b = Builder()
    leaf, flower = f"leaves_shrub_{name}", f"flower_{name}"
    y0 = f.height_m * f.foot
    crown = f.height_m - y0
    heart = UP * (y0 + crown * 0.45)

    for k in range(f.stems):  # from the ground to about 0.7 of the crown
        az = k * _GOLDEN + rng.uniform(-0.3, 0.3)
        t = rng.uniform(0.55, 0.8)
        end = _out(az) * _radius(f, t) * rng.uniform(0.35, 0.75) + UP * (y0 + crown * t)
        start = _out(az) * f.width_m * 0.05 * rng.uniform(0.3, 1.0)
        mid = start + (end - start) * 0.5 - _out(az) * f.width_m * 0.05
        r = f.stem_radius_m * rng.uniform(0.75, 1.1)
        b.tube("bark", np.array([start, mid, end]), np.array([r, r * 0.8, r * 0.35]), 4)

    def set_card(t: float, az: float, depth: float) -> tuple[F, F, F]:
        """A twig card whose tip is at ``depth`` of the crown's radius: tip, direction and
        crown normal."""
        el = math.radians(f.card_el[0] + (f.card_el[1] - f.card_el[0]) * t)
        el += math.radians(rng.uniform(-14.0, 14.0))
        turn = az + rng.uniform(-0.5, 0.5)
        along = _out(turn) * math.cos(el) + UP * math.sin(el)
        tip = _out(az) * _radius(f, t) * depth + UP * (y0 + crown * t)
        normal = _unit((tip - heart) * np.array([1.0, 1.25, 1.0]) + UP * 0.25 * f.height_m)
        # rolled off the outward direction, so that no two neighbours are parallel
        face = _unit(_out(az + rng.uniform(-0.9, 0.9)) + UP * rng.uniform(0.1, 0.9))
        length = f.card_m[0] * rng.uniform(0.85, 1.15)
        foot = tip - along * length
        foot[1] = max(foot[1], 0.0)
        _card(b, leaf, foot, along, face, (length, f.card_m[1] * rng.uniform(0.9, 1.1)), normal)
        return tip, along, normal

    n_in = int(f.cards * f.inner)
    n_out = f.cards - n_in
    tips: list[tuple[float, F, F, F]] = []
    # heights are spread by the crown's surface, so the wide middle gets its share
    steps = 64
    ring = [
        _radius(f, (i + 0.5) / steps) + 0.12 * f.width_m * (i > 0.8 * steps) for i in range(steps)
    ]
    total = sum(ring)

    def height_of(q: float) -> float:
        acc = 0.0
        for i, r in enumerate(ring):
            if acc + r >= q * total:
                return (i + (q * total - acc) / r) / steps
            acc += r
        return 1.0

    for k in range(n_out):
        t = height_of((k + 0.5) / n_out)
        tip, along, normal = set_card(t, k * _GOLDEN, 1.0 + rng.uniform(-f.rough, f.rough))
        tips.append((t, tip, along, normal))
    for k in range(n_in):
        set_card(height_of((k + 0.5) / n_in) * 0.92, k * _GOLDEN + 1.0, rng.uniform(0.5, 0.78))
    for k in range(f.canes):  # long shoots: two or three cards end to end, falling over
        az = k * _GOLDEN + rng.uniform(-0.4, 0.4)
        t = rng.uniform(0.45, 0.95)
        p = _out(az) * _radius(f, t) * 0.9 + UP * (y0 + crown * t)
        length = rng.uniform(*f.cane_m)
        n = max(2, round(length / (f.card_m[0] * 0.75)))
        el = rng.uniform(25.0, 50.0)
        for i in range(n):
            e = math.radians(el - 38.0 * i)
            along = _out(az) * math.cos(e) + UP * math.sin(e)
            face = _unit(_out(az + rng.uniform(-0.6, 0.6)) + UP)
            normal = _unit(_out(az) + UP)
            _card(b, leaf, p, along, face, (f.card_m[0], f.card_m[1] * 0.8), normal)
            p = p + along * f.card_m[0] * 0.75
            tips.append((t, p, along, normal))

    if f.flowers:
        spots = [s for s in tips if s[0] >= f.flower_from]
        order = rng.permutation(len(spots))
        for k in range(f.flowers):
            _, tip, along, normal = spots[int(order[k % len(spots)])]
            if f.funnel:
                d = _unit(normal + _out(rng.uniform(0, 2 * math.pi)) * 0.35 - UP * 0.15)
                _funnel(b, flower, tip + normal * 0.03, d, f.flower_m[0] * rng.uniform(0.85, 1.1),
                        rng.uniform(0, 1.0))  # fmt: skip
                continue
            size = (f.flower_m[0] * rng.uniform(0.8, 1.15), f.flower_m[1] * rng.uniform(0.85, 1.1))
            foot = tip - along * size[0] * rng.uniform(0.45, 0.8) + normal * 0.035
            if k >= len(spots):  # a second spray on the same twig goes beside the first
                foot = foot + _unit(_cross(along, normal)) * size[1] * 0.7
            foot[1] = max(foot[1], 0.02)
            _card(b, flower, foot, along, normal, size, normal)
    return b.model(name, f"three_dgeo_tiles.vegetation.shrub_models.shrub({name!r})")


# -- rosettes ----------------------------------------------------------------------------


def succulent_leaf(b: Builder, mat: str, base: F, d: F, f: RosetteForm, scale: float,
                   sag: float) -> None:  # fmt: skip
    """A solid leaf from ``base`` along ``d``: four points a section (left edge, the hollow
    of the upper face, right edge, the keel below), closed to a point at the tip. The upper
    and lower faces have their own normals, so the edge stays crisp. UV: u across, v from 1
    at the foot to 0 at the tip; both faces use the whole width."""
    length, n = f.length_m * scale, f.segments
    side = _cross(d, UP)
    side = _unit(side) if float(vm.norm(side)) > 1e-3 else np.array([1.0, 0.0, 0.0])
    ts = [i / n for i in range(n + 1)]
    mid = []
    for t in ts:
        s = max(0.0, t - f.bend_from) / max(1e-6, 1.0 - f.bend_from)
        mid.append(base + d * length * t - UP * sag * length * s * s)
    up_pos, up_nrm, lo_pos, lo_nrm, uv = [], [], [], [], []
    for i, t in enumerate(ts):
        tang = _unit(mid[min(i + 1, n)] - mid[max(i - 1, 0)])
        above = _unit(_cross(side, tang))
        if above[1] < 0:
            above = -above
        q = min(t * 4, 3.999)
        j = int(q)
        w = (f.profile[j] + (f.profile[j + 1] - f.profile[j]) * (q - j)) * f.width_m * scale / 2
        foot_t, mid_t = f.thick_m
        thick = (foot_t + (mid_t - foot_t) * min(1.0, 2 * t)) * scale
        thick *= min(1.0, 4 * (1 - t))
        hollow = f.channel * 2 * w
        left, right = mid[i] - side * w, mid[i] + side * w
        up_pos += [left, mid[i] - above * hollow, right]
        tilt = 2 * f.channel
        up_nrm += [_unit(above + side * tilt), above, _unit(above - side * tilt)]
        lo_pos += [left, mid[i] - above * (hollow + thick), right]
        lo_nrm += [_unit(-above - side * 0.6), -above, _unit(-above + side * 0.6)]
        uv += [[0.0, 1.0 - t], [0.5, 1.0 - t], [1.0, 1.0 - t]]
    tris = []
    for i in range(n):
        a, c = 3 * i, 3 * i + 3
        for j in range(2):
            tris.append([a + j, a + j + 1, c + j + 1])
            if i < n - 1:  # the last segment ends in a point
                tris.append([a + j, c + j + 1, c + j])
    for pos, nrm in ((up_pos, up_nrm), (lo_pos, lo_nrm)):
        b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def rosette(name: str) -> Model:
    """The rosette ``name`` of :data:`ROSETTES`."""
    f = ROSETTES[name]
    rng = np.random.default_rng(SEEDS[name])
    b = Builder()
    mat = f"leaves_shrub_{name}"
    top = UP * f.stem_m
    if f.stem_m:
        path = np.array([UP * 0.0, UP * f.stem_m * 0.5, UP * f.stem_m])
        b.tube("bark", path, f.stem_radius_m, 7)
    dirs = _directions(rng, f.leaves, *f.el)
    for k, d in enumerate(dirs):
        q = k / max(1, f.leaves - 1)
        # the innermost leaves are about half as long; full length from a third outwards
        scale = (0.55 + 0.45 * min(1.0, 3 * q)) * rng.uniform(0.88, 1.12)
        sag = f.sag[0] + (f.sag[1] - f.sag[0]) * q
        if f.bend_from > 0.5 and q > 0.5 and rng.uniform() < 0.35:
            sag += 0.22  # an outer leaf bent over from above its middle
        rise = f.stem_radius_m if f.stem_m else f.width_m * 0.15
        base = top + d * f.width_m * 0.12 + UP * rise * (1 - q)
        # an outer leaf rests on the ground, it does not go through it
        low = f.length_m * scale * (d[1] - sag) + base[1]
        if low < 0.01:
            sag = max(0.0, sag + (low - 0.01) / (f.length_m * scale))
        succulent_leaf(b, mat, base, d, f, scale, sag)
    return b.model(name, f"three_dgeo_tiles.vegetation.shrub_models.rosette({name!r})")


# -- drawn cards -------------------------------------------------------------------------


@dataclass(frozen=True)
class Twig:
    """A leafy twig card. Lengths are shares of the card's height, angles in degrees."""

    leaf_len: tuple[float, float]
    #: Leaf width as a share of its length, and where it is widest (0 foot, 1 tip).
    leaf_width: float
    widest: float
    #: Leaves at one node, nodes on the main stem, and the angle a leaf leaves the stem at,
    #: at the twig's foot and at its tip.
    whorl: int
    nodes: int
    angle: tuple[float, float]
    colours: tuple[tuple[str, float], ...]
    midrib: str
    stem: str
    #: Side twigs, each a smaller copy of the main one.
    sides: int = 2
    #: Highlight on one half of each leaf: 0 matt, 0.4 glossy.
    gloss: float = 0.12


TWIGS: dict[str, Twig] = {
    "oleander": Twig(
        (0.30, 0.42), 0.15, 0.5, 3, 9, (52.0, 22.0),
        (("#4f6b3a", 4), ("#415a30", 2), ("#647f48", 2), ("#8fa65a", 0.5)),
        "#b9c48a", "#7d8a4c", sides=2, gloss=0.1,
    ),
    "bougainvillea": Twig(
        (0.15, 0.22), 0.62, 0.36, 1, 13, (62.0, 40.0),
        (("#5d8040", 4), ("#4c6d35", 2), ("#7a9a50", 2), ("#8a7a48", 0.4)),
        "#93ab68", "#6e7a3c", sides=4, gloss=0.16,
    ),
    "hibiscus": Twig(
        (0.19, 0.27), 0.62, 0.34, 1, 12, (66.0, 34.0),
        (("#3f6b2c", 4), ("#335a25", 3), ("#5a8238", 1.5), ("#86a84a", 0.4)),
        "#7f9a55", "#7c7a4a", sides=3, gloss=0.4,
    ),
}  # fmt: skip


def _rgb(colour: str) -> tuple[int, int, int]:
    c = colour.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _shade(rgb: tuple[int, int, int], g: float) -> tuple[int, int, int, int]:
    return (*(max(0, min(255, int(c * g))) for c in rgb), 255)  # type: ignore[return-value]


def _pick(rng: np.random.Generator, colours: tuple[tuple[str, float], ...]) -> tuple[int, int, int]:
    at, acc = rng.uniform(0.0, sum(c[1] for c in colours)), 0.0
    for colour, weight in colours:
        acc += weight
        if at < acc:
            return _rgb(colour)
    return _rgb(colours[-1][0])


def _leaf_outline(
    length: float, width: float, widest: float, n: int = 9
) -> list[tuple[float, float]]:
    """(along, half width) from foot to tip: a smooth leaf widest at ``widest``."""
    out = []
    p = math.log(0.5) / math.log(widest)  # maps ``widest`` to the middle of a sine arch
    for k in range(n + 1):
        t = k / n
        out.append((t * length, width / 2 * math.sin(math.pi * t**p) ** 0.85 if 0 < t < 1 else 0.0))
    return out


def _draw_leaf(d: Any, x: float, y: float, a: float, length: float, tw: Twig,
               rgb: tuple[int, int, int], g: float) -> None:  # fmt: skip
    """One leaf from (x, y) at angle ``a`` (radians, 0 up, clockwise): two halves, one
    lighter, and the midrib."""
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = -uy, ux
    line = _leaf_outline(length, length * tw.leaf_width, tw.widest)
    spine = [(x + ux * s, y + uy * s) for s, _ in line]
    for sign, shade in ((-1.0, 0.86), (1.0, 1.02 + tw.gloss)):
        edge = [(x + ux * s + vx * h * sign, y + uy * s + vy * h * sign) for s, h in line]
        d.polygon([*spine, *reversed(edge)], fill=_shade(rgb, g * shade))
    w = max(1, round(length * 0.022))
    d.line([spine[0], spine[-2]], fill=_shade(_rgb(tw.midrib), g * 0.95), width=w)


@cache
def _twig_card(sp: str, size: int = 512) -> bytes:
    """The leafy twig card of ``sp``, drawn at twice its size and brought down."""
    from PIL import Image, ImageDraw

    tw = TWIGS[sp]
    rng = np.random.default_rng([SEEDS[sp], 21])
    s = size * 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def twig(x0: float, y0: float, a: float, length: float, k: float, depth: float) -> None:
        """A stem from (x0, y0) at angle ``a`` with its leaves; ``k`` scales the leaves."""
        nodes = max(3, round(tw.nodes * length / 0.72))
        x1, y1 = x0 + math.sin(a) * length * s, y0 - math.cos(a) * length * s
        d.line(
            [(x0, y0), (x1, y1)], fill=_shade(_rgb(tw.stem), depth), width=max(2, int(s * 0.009))
        )
        for i in range(nodes):  # from the foot up, so the young leaves lie on the old
            t = 0.1 + 0.9 * i / (nodes - 1)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            spread = tw.angle[0] + (tw.angle[1] - tw.angle[0]) * t
            for w in range(tw.whorl):
                # one leaf a node: left and right in turn; a whorl: spread across the card
                alone = 1.0 if i % 2 else -1.0
                sign = alone if tw.whorl == 1 else 2.0 * w / (tw.whorl - 1) - 1.0
                b = a + math.radians(sign * spread + rng.uniform(-11.0, 11.0))
                ln = rng.uniform(*tw.leaf_len) * k * s * (1.0 - 0.35 * t * t)
                g = depth * rng.uniform(0.84, 1.14)
                _draw_leaf(d, x, y, b, ln, tw, _pick(rng, tw.colours), g)
        g = depth * 1.08
        _draw_leaf(d, x1, y1, a, tw.leaf_len[0] * 0.8 * k * s, tw, _pick(rng, tw.colours), g)

    for i in range(tw.sides):  # behind the main stem, darker
        t = 0.08 + 0.5 * i / max(1, tw.sides)
        a = (1.0 if i % 2 else -1.0) * math.radians(rng.uniform(26.0, 42.0))
        twig(s / 2, s * (0.98 - 0.72 * t), a, rng.uniform(0.34, 0.46), 0.85, 0.8)
    twig(s / 2, float(s), 0.0, 0.72, 1.0, 1.0)
    return _finish(im, size, size)


def _finish(im: Image, w: int, h: int) -> bytes:
    """The drawing at its final size with a hard alpha cut."""
    from PIL import Image as PImage

    from three_dgeo_tiles.vegetation.instancing import _png

    out = np.asarray(im.resize((w, h), PImage.Resampling.BOX)).copy()
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
    out[out[..., 3] == 0, :3] = 0
    return _png(out)


def _petal(d: Any, x: float, y: float, a: float, length: float, width: float, widest: float,
           fill: tuple[int, int, int, int], n: int = 10) -> None:  # fmt: skip
    ux, uy = math.sin(a), -math.cos(a)
    line = _leaf_outline(length, width, widest, n)
    left = [(x + ux * s - uy * h, y + uy * s + ux * h) for s, h in line]
    right = [(x + ux * s + uy * h, y + uy * s - ux * h) for s, h in line]
    d.polygon([*left, *reversed(right)], fill=fill)


@cache
def _oleander_flowers() -> bytes:
    """A cluster of five-petalled pink flowers (about 0.17 m across)."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["oleander"], 22])
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(13):
        r = s * 0.30 * math.sqrt((13 - k) / 13)  # the middle flowers are drawn last
        a0 = k * _GOLDEN
        x, y = s / 2 + math.cos(a0) * r, s / 2 + math.sin(a0) * r
        g, turn = rng.uniform(0.86, 1.08), rng.uniform(0, 1.2)
        size = s * rng.uniform(0.13, 0.165)
        for p in range(5):
            a = turn + 2 * math.pi * p / 5
            c = _shade(_rgb("#e889a6"), g * (0.94 + 0.08 * (p % 2)))
            _petal(d, x, y, a, size, size * 0.78, 0.66, c)
        q = size * 0.2
        d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(_rgb("#c9486f"), g))
    return _finish(im, 256, 256)


@cache
def _bougainvillea_bracts() -> bytes:
    """A spray of three-bracted blooms, each with one small cream flower."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["bougainvillea"], 22])
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = 15
    for k in range(n):
        r = s * 0.37 * math.sqrt((n - k) / n)
        a0 = k * _GOLDEN
        x, y = s / 2 + math.cos(a0) * r, s / 2 + math.sin(a0) * r
        g, turn = rng.uniform(0.78, 1.12), rng.uniform(0, 2.1)
        size = s * rng.uniform(0.115, 0.145)
        for p in range(3):
            a = turn + 2 * math.pi * p / 3
            c = _shade(_rgb("#b5309a"), g * (0.88 + 0.1 * p))
            _petal(d, x, y, a, size, size * 0.85, 0.42, c)
            tip = (x + math.sin(a) * size * 0.8, y - math.cos(a) * size * 0.8)
            d.line([(x, y), tip], fill=_shade(_rgb("#8c2076"), g), width=2)
        q = size * 0.13
        d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(_rgb("#f3efdc"), 1.0))
    return _finish(im, 256, 256)


@cache
def _hibiscus_flower() -> bytes:
    """One red flower seen from the front: five broad petals, a dark eye and the column."""
    from PIL import Image, ImageDraw

    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    red = _rgb("#cf1f2b")
    for p in range(5):
        a = 0.3 + 2 * math.pi * p / 5
        _petal(d, s / 2, s / 2, a, s * 0.49, s * 0.44, 0.66, _shade(red, 0.9 + 0.05 * (p % 3)))
        for v in (-0.22, -0.08, 0.08, 0.22):  # veins
            e = a + v
            tip = (s / 2 + math.sin(e) * s * 0.4, s / 2 - math.cos(e) * s * 0.4)
            d.line([(s / 2, s / 2), tip], fill=_shade(red, 0.78), width=2)
    q = s * 0.075
    d.ellipse([s / 2 - q, s / 2 - q, s / 2 + q, s / 2 + q], fill=_shade(_rgb("#6e0f1c"), 1.0))
    end = (s * 0.60, s * 0.30)
    d.line([(s / 2, s / 2), end], fill=_shade(_rgb("#e2566a"), 1.0), width=int(s * 0.028))
    rng = np.random.default_rng([SEEDS["hibiscus"], 22])
    for _ in range(26):  # pollen along the column's outer half
        t = rng.uniform(0.45, 1.0)
        x = s / 2 + (end[0] - s / 2) * t + rng.uniform(-1, 1) * s * 0.028
        y = s / 2 + (end[1] - s / 2) * t + rng.uniform(-1, 1) * s * 0.028
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=_shade(_rgb("#eec02e"), 1.0))
    return _finish(im, 256, 256)


#: Rosette skins: colour, colour at the foot, edge, tip (the spine).
SKINS: dict[str, tuple[str, str, str, str]] = {
    "agave_attenuata": ("#7f9f74", "#a9bd98", "#9db594", "#8fa67c"),
    "agave_americana": ("#7f978c", "#9aada0", "#5c6f66", "#4a3a30"),
    "aloe_maculata": ("#6b8a52", "#8ea36c", "#7a4a30", "#8a5a3a"),
}


@cache
def _skin(sp: str) -> bytes:
    """A succulent leaf's opaque skin: u across, the foot at the bottom of the image."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 128, 512
    rng = np.random.default_rng([SEEDS[sp], 23])
    body, foot, edge, tip = (np.array(_rgb(c), dtype=np.float64) for c in SKINS[sp])
    v = (np.arange(h) + 0.5)[:, None] / h  # 0 at the tip, 1 at the foot
    u = np.abs((np.arange(w) + 0.5)[None, :] / w - 0.5) * 2  # 0 at the midrib, 1 at the edge
    mix = np.clip((v - 0.72) / 0.28, 0.0, 1.0) * np.ones((1, w))
    img = body + (foot - body) * mix[..., None]
    # fine streaks along the leaf, and a slightly darker middle
    streak = 1.0 + 0.05 * (rng.uniform(size=w) - 0.5)[None, :] * 2
    img = img * (streak * (0.95 + 0.07 * u))[..., None]
    if sp == "aloe_maculata":  # pale spots in irregular cross bands
        spot = np.array(_rgb("#c8d4ac"), dtype=np.float64)
        for band in range(17):
            y0 = 40 + band * 27 + rng.uniform(-5, 5)
            for _ in range(8):
                x, y = rng.uniform(6, w - 6), y0 + rng.uniform(-6, 6)
                rx, ry = rng.uniform(2.5, 5.0), rng.uniform(5.0, 9.0)
                yy, xx = np.ogrid[0:h, 0:w]
                img[((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1.0] = spot
    img = np.where((u > 0.955)[..., None], edge, img)
    if sp != "agave_attenuata":  # dark teeth along the edge
        every = 18 if sp == "agave_americana" else 13
        rows = (np.arange(h) % every < 4)[:, None]
        img = np.where((rows & (u > 0.89))[..., None], tip, img)
        img = np.where((v < 0.035)[..., None], tip, img)
    rgba = np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.full((h, w), 255, np.uint8)])
    return _png(rgba)


def _twig(sp: str) -> Callable[[], bytes]:
    return lambda: _twig_card(sp)


def _skin_of(sp: str) -> Callable[[], bytes]:
    return lambda: _skin(sp)


MATERIALS: dict[str, dict[str, Any]] = {
    f"leaves_shrub_{sp}": {"texture": f"leaf_shrub_{sp}.png", "alpha": True, "color": [1, 1, 1, 1]}
    for sp in SHRUBS
} | {
    f"leaves_shrub_{sp}": {"texture": f"leaf_shrub_{sp}.png", "alpha": False, "color": [1, 1, 1, 1]}
    for sp in ROSETTES
}
TEXTURES: dict[str, Callable[[], bytes]] = (
    {f"leaf_shrub_{sp}.png": _twig(sp) for sp in SHRUBS}
    | {f"leaf_shrub_{sp}.png": _skin_of(sp) for sp in ROSETTES}
    | {
        "flower_oleander.png": _oleander_flowers,
        "flower_bougainvillea.png": _bougainvillea_bracts,
        "flower_hibiscus.png": _hibiscus_flower,
    }
)


def _make(name: str) -> Callable[[], Model]:
    return lambda: shrub(name) if name in SHRUBS else rosette(name)


MODELS: dict[str, Callable[[], Model]] = {name: _make(name) for name in SEEDS}
