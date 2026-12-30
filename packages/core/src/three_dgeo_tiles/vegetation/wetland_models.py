# SPDX-License-Identifier: AGPL-3.0-or-later
"""Wetland plants of New Zealand for the ground cover (V1-PLAN V3s, ADR 0151 section 5):
raupō, wīwī (a rush), oioi (jointed wire rush), pūrei (a sedge on a trunk) and kuawa (a tall
club-rush).

Each is a few alpha-cut cards, as the tufts of ``grass_models``, whose lighting and back
cards it uses. Raupō, oioi and kuawa grow in wide stands, so their model is a patch of a
stand: its cards stand apart instead of crossing at one centre, and patches side by side
close up. Wīwī and pūrei are single tussocks.

**From the sources** (NZPCN's species pages, read 30 Dec 2026, named in ``catalogue.json``):

- raupō (*Typha orientalis*): to 3 m; leaves 10-30 mm wide, dull green to grey-green;
  flower spike 300-500 mm long, its female part to 25 mm thick, its stalk usually shorter
  than the leaves; flowers December to February, fruit March to June.
- wīwī (*Juncus edgariae*): 0.6-2.5 m; stems 1-3 mm, bright to dark green; the flower head
  appears to come from the side of the stem, brown when ripe.
- oioi (*Apodasmia similis*): stems grey-green, yellow-green or red-green, with a dark sheath
  every 70-90 mm at the base and every 10-60 mm higher up. The page gives the stems as
  "0.5-2.6 x 1.5-2.5 mm", read here as metres by millimetres.
- pūrei (*Carex secta*): tussock "up to 1.5 x 0.8 m", read as height by width; leaves 1.5-7
  mm wide, light green to yellow-green, drooping; a trunk-like base when mature.
- kuawa (*Schoenoplectus tabernaemontani*): stems 0.6-3 m by 3-10 mm, leafless; the flower
  head appears to come from the side.

**Judgements:** the height drawn within each range, the width of a patch or tussock, the
size of pūrei's trunk, how many stems there are, how far the heads sit below the tips, and
every colour. Stems thinner than about 4 mm are drawn up to three times too thick, or they
would vanish a few metres away.

Raupō dies back in winter ("summer green"); the model keeps its leaves all year, with some
dead ones among them.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache, partial
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.grass_models import (
    TIP_INSET,
    _horizontal,
    _rgb,
    _stroke,
    _unit,
    card,
)

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

Img = npt.NDArray[np.uint8]
F = npt.NDArray[np.float64]


@dataclass(frozen=True)
class WetForm:
    """One model: ``cards`` cards of ``card_m`` (width, height), their feet spread over a
    disc of ``spread_m`` radius, leaning outwards by up to ``lean_deg``."""

    species: str
    height_m: float
    card_m: tuple[float, float]
    cards: int
    spread_m: float
    lean_deg: float
    seed: int
    #: Flower stalks, each two crossed cards on the ``flower_<species>`` part.
    heads: int = 0
    #: A trunk under the leaves: height and radius.
    trunk_m: tuple[float, float] = (0.0, 0.0)


FORMS: dict[str, WetForm] = {
    "raupo": WetForm("raupo", 2.2, (0.75, 2.25), 9, 0.42, 5.0, 930),
    "raupo_flowering": WetForm("raupo", 2.2, (0.75, 2.25), 9, 0.42, 5.0, 931, heads=5),
    "wiwi": WetForm("wiwi", 1.1, (0.8, 1.12), 5, 0.05, 9.0, 932),
    "oioi": WetForm("oioi", 1.1, (0.7, 1.12), 9, 0.38, 7.0, 933),
    "purei": WetForm("purei", 1.4, (1.25, 1.25), 6, 0.04, 9.0, 934, trunk_m=(0.42, 0.13)),
    "kuawa": WetForm("kuawa", 1.7, (0.6, 1.75), 9, 0.4, 4.0, 935),
}


#: How far up pūrei's card its leaves start; the outer ones hang below that, over the trunk.
PUREI_HANG = 0.24


def _trunk(b: Builder, height: float, radius: float, sides: int = 9) -> None:
    """A short column, widest at the foot."""
    ang = [2 * math.pi * k / sides for k in range(sides + 1)]
    pos, nrm, uv = [], [], []
    for y, r, v in ((0.0, radius * 1.15, 1.0), (height, radius * 0.9, 0.0)):
        for k, a in enumerate(ang):
            pos.append(_horizontal(a) * r + UP * y)
            nrm.append(_unit(_horizontal(a) * 0.6 + UP * 0.4))  # lit as the leaves are
            uv.append([2.0 * k / sides, v])
    n = sides + 1
    tris = [t for k in range(sides) for t in ([k, k + 1, n + k + 1], [k, n + k + 1, n + k])]
    b.add("bark_purei", np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def plant(name: str) -> Model:
    """The model ``name`` of :data:`FORMS`."""
    f = FORMS[name]
    rng = np.random.default_rng([f.seed, 31])
    b = Builder()
    foot = UP * max(0.0, f.trunk_m[0] - PUREI_HANG * f.card_m[1])
    if f.trunk_m[0]:
        _trunk(b, *f.trunk_m)
    width, tall = f.card_m
    az0 = rng.uniform(0.0, math.pi)
    for k in range(f.cards):
        # the golden angle fills the disc evenly; the cards of a tussock turn evenly too
        az = az0 + (k * 2.399963 if f.spread_m > 0.1 else k * math.pi / f.cards)
        at = _horizontal(az) * f.spread_m * math.sqrt((k + 0.3) / f.cards)
        turn = az + math.pi / 2 + rng.uniform(-0.6, 0.6) if f.spread_m > 0.1 else az
        lean = math.radians(f.lean_deg) * rng.uniform(0.3, 1.0) * (1 if k % 2 else -1)
        out = _horizontal(az) if f.spread_m > 0.1 else _horizontal(az + math.pi / 2)
        along = _unit(UP * math.cos(lean) + out * math.sin(abs(lean) if f.spread_m > 0.1 else lean))
        length = tall * (1.0 if k == 0 else rng.uniform(0.86, 1.0))
        mat = f"leaves_wet_{f.species}"
        card(b, mat, foot + at, along, _horizontal(turn), length, width)
    for k in range(f.heads):
        az = az0 + 1.1 + k * 2.399963
        at = _horizontal(az) * f.spread_m * math.sqrt((k + 0.6) / f.heads)
        along = _unit(UP + _horizontal(az) * rng.uniform(0.0, 0.07))
        top = f.height_m * rng.uniform(0.82, 0.98)  # the stalk is shorter than the leaves
        for roll in (0.0, math.pi / 2):
            card(b, f"flower_{f.species}", at, along, _horizontal(az + roll), top, 0.14)
    for part in b.parts.values():
        part[2][:] = [np.maximum(uv, [0.0, TIP_INSET]) for uv in part[2]]
    return b.model(name, "generated (wetland_models)")


# -- the cards -----------------------------------------------------------------------------


@dataclass(frozen=True)
class Stems:
    """How a stand's card is drawn; widths are in millimetres."""

    count: int
    #: Width at the foot, least and most, as drawn.
    width_mm: tuple[float, float]
    #: The tip's width, as a share of the foot's.
    taper: float
    #: How far a tip leans to the side, at most, as a share of the card's width.
    reach: float
    #: How far a tip bends over, as a share of the stem's height.
    droop: float
    #: Heights, as shares of the card's.
    rise: tuple[float, float]
    #: The band the stems rise from, as a share of the card's width.
    foot: float
    colours: tuple[str, ...]
    dead: str
    dead_share: float


STEMS: dict[str, Stems] = {
    "raupo": Stems(
        44, (17, 29), 0.42, 0.17, 0.12, (0.6, 1.0), 0.84,
        ("#6f8a4e", "#7d9659", "#64804c", "#8aa06a", "#5f7a50"), "#b39a68", 0.16,
    ),
    "wiwi": Stems(
        130, (4.2, 6.0), 0.4, 0.42, 0.04, (0.6, 1.0), 0.2,
        ("#5f8038", "#6d8c40", "#527232", "#7c944a", "#4b6a34"), "#a08a5a", 0.1,
    ),
    "oioi": Stems(
        88, (4.2, 5.8), 0.5, 0.16, 0.24, (0.62, 1.0), 0.86,
        ("#8fa04e", "#9dac58", "#84964a", "#b0a84c", "#b8964a"), "#a99672", 0.1,
    ),
    "kuawa": Stems(
        34, (7.0, 11.0), 0.35, 0.09, 0.03, (0.55, 1.0), 0.84,
        ("#5c7d44", "#6a8a4c", "#50703f", "#76925a"), "#a8925f", 0.12,
    ),
}  # fmt: skip


#: How much brighter than its colours a leaf card is drawn: the viewer's light on upright
#: cards, and the shading at the foot, darken it again (judged in the viewer).
GAIN = 1.3


#: How far around a stem the texels get that alpha: less for the plants with fine stems,
#: which would close up into broad leaves.
HALO = 3
FINE_HALO = 1


def _finish(img: Img, gain: float = 1.0, halo: int = HALO) -> bytes:
    """The PNG, with the empty texels in the plant's mean colour. A browser loses the colour
    of a texel with no alpha, and thin stems then turn black in the smaller copies the
    viewer makes; so the texels next to a stem get an alpha just under the cut-off."""
    from PIL import Image, ImageFilter

    from three_dgeo_tiles.vegetation.instancing import _png

    on = img[..., 3] > 0
    img[on, :3] = np.minimum(255.0, img[on][:, :3] * gain).astype(np.uint8)
    total = img[on][:, :3].astype(np.int64).sum(axis=0)
    img[~on, :3] = (total // max(1, int(on.sum()))).astype(np.uint8)
    near = Image.fromarray(img[..., 3]).filter(ImageFilter.MaxFilter(2 * halo + 1))
    img[~on, 3] = np.where(np.asarray(near)[~on] > 0, 108, 0)
    return _png(img)


def _curve(pts: tuple[tuple[float, float], ...], t: float) -> tuple[float, float]:
    (x0, y0), (x1, y1), (x2, y2) = pts
    u = 1.0 - t
    return u * u * x0 + 2 * u * t * x1 + t * t * x2, u * u * y0 + 2 * u * t * y1 + t * t * y2


def _side_head(img: Img, rng: np.random.Generator, x: float, y: float, mm: float,
               size_mm: float) -> None:  # fmt: skip
    """A small brown flower head beside a stem: a loose bunch of blunt spikelets, the outer
    ones hanging."""
    side = 1.0 if rng.uniform() < 0.5 else -1.0
    size = size_mm / mm
    for _ in range(14):
        out = rng.uniform(0.05, 1.0)
        dx, dy = side * out * size * 0.7, (out * out - 0.45) * size * rng.uniform(0.3, 1.1)
        c = _rgb(("#6b4a2a", "#7d5a34", "#5a4028")[int(rng.integers(0, 3))])
        cx, cy = x + dx, y + dy
        r = max(2.6, 4.5 / mm)
        _stroke(img, ((cx, cy), (cx + side, cy + r * 0.8), (cx + side, cy + r * 1.6)), r, r * 0.7,
                c, 0.9, 1.15)  # fmt: skip


@cache
def _stand_card(sp: str) -> bytes:
    """A stand's card at its true size: the dead stems first, then the living ones."""
    f = STEMS[sp]
    form = FORMS[sp]
    w = 512
    h = 1024 if form.card_m[1] / form.card_m[0] > 2 else 768
    mm_x, mm_y = 1000 * form.card_m[0] / w, 1000 * form.card_m[1] / h
    rng = np.random.default_rng([form.seed, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    n_dead = int(f.count * f.dead_share)
    for k in range(f.count):
        dead = k < n_dead
        off = rng.uniform(-0.5, 0.5)
        x0 = 0.5 + f.foot * off
        # a tussock opens like a fan; a stand's stems lean either way
        way = 2 * off if f.foot < 0.5 else rng.uniform(-1.0, 1.0)
        rise = rng.uniform(*f.rise) * (rng.uniform(0.45, 0.85) if dead else 1.0)
        if f.foot >= 0.5:
            rise *= 1.0 - 0.18 * (2 * abs(off)) ** 3  # no straight edge at the card's sides
        else:
            rise *= 1.0 - 0.22 * abs(way)
        x2 = min(0.985, max(0.015, x0 + f.reach * way * (1.6 if dead else 1.0)))
        bend = f.droop * rng.uniform(0.2, 1.0) * (2.0 if dead else 1.0)
        x1 = x0 + (x2 - x0) * 0.35
        pts = tuple(
            (x * (w - 1), (h - 1) * (1.0 - y))
            for x, y in (
                (x0, 0.0),
                (x1, min(1.2, rise * (0.62 + bend))),
                (x2, rise * (1 - bend / 3)),
            )
        )
        rgb = _rgb(f.dead) if dead else _rgb(f.colours[int(rng.integers(0, len(f.colours)))])
        g = rng.uniform(0.86, 1.1)
        width = rng.uniform(*f.width_mm) / mm_x
        _stroke(img, pts, width, width * f.taper, rgb, 0.62 * g, 1.06 * g)
        if dead:
            continue
        if sp == "raupo":  # the leaf's midrib, a paler line
            _stroke(img, pts, width * 0.25, 1.0, rgb, 0.78 * g, 1.2 * g)
        elif sp == "oioi":  # a dark sheath at each joint, closer together higher up
            y_mm, top = rng.uniform(20.0, 90.0), rise * 1000 * form.card_m[1]
            while y_mm < top * 0.92:
                t = y_mm / top
                x, y = _curve(pts, t)
                _stroke(img, ((x, y), (x, y - 2 / mm_y), (x, y - 4 / mm_y)), width, width,
                        _rgb("#7c6236"), 1.0, 1.0)  # fmt: skip
                y_mm += rng.uniform(70, 90) if t < 0.4 else rng.uniform(38, 60)
        elif sp == "wiwi" and rng.uniform() < 0.4:
            _side_head(img, rng, *_curve(pts, rng.uniform(0.78, 0.9)), mm_x, 22.0)
        elif sp == "kuawa" and rng.uniform() < 0.6:
            _side_head(img, rng, *_curve(pts, rng.uniform(0.93, 0.97)), mm_x, 38.0)
    return _finish(img, GAIN, HALO if sp == "raupo" else FINE_HALO)


@cache
def _purei_card() -> bytes:
    """Pūrei's fountain: long narrow leaves that rise from the trunk's top and hang over,
    with drooping pale-brown flower stalks among them."""
    form = FORMS["purei"]
    w, h = 768, 768
    rng = np.random.default_rng([form.seed, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    colours = ("#8a9c4c", "#9aa858", "#7b8e44", "#a8b066", "#6f833f")
    n = 280
    for k in range(n):
        dead, stalk = k < 60, k % 16 == 5
        out = 1.0 - max(0, k - 60) / (n - 60)  # the outer leaves first
        side = 1.0 if rng.uniform() < 0.5 else -1.0
        reach = side * (0.12 + 0.36 * out) * rng.uniform(0.7, 1.0)
        if dead:  # a skirt over the trunk
            reach = side * rng.uniform(0.05, 0.3)
        top = 1.0 - PUREI_HANG
        rise = top * (0.98 - 0.36 * out) * rng.uniform(0.72, 1.0) * (0.4 if dead else 1.0)
        fall = (
            rng.uniform(1.2, 1.9) if dead else rng.uniform(0.35, 1.35) * out
        )  # how far the tip hangs, as a share of the rise
        x0 = 0.5 + 0.2 * rng.uniform(-0.5, 0.5) + 0.02 * side
        foot = PUREI_HANG + rng.uniform(-0.05, 0.02)
        tip = max(0.03, PUREI_HANG + rise * (1.0 - fall))
        x2 = min(0.99, max(0.01, x0 + reach))
        pts = tuple(
            (x * (w - 1), (h - 1) * (1.0 - y))
            for x, y in (
                (x0, foot),
                (x0 + reach * 0.45, min(1.6, PUREI_HANG + rise * (1 + 0.6 * fall))),
                (x2, tip),
            )
        )
        rgb = _rgb("#a08c5c" if dead else "#a5814e" if stalk else colours[int(rng.integers(0, 5))])
        g = rng.uniform(0.85, 1.1)
        _stroke(img, pts, rng.uniform(3.2, 4.8), 1.6, rgb, 0.55 * g, 1.08 * g)
        if stalk and not dead:  # the panicle: small brown spikes along the hanging end
            for _ in range(26):
                x, y = _curve(pts, rng.uniform(0.55, 1.0))
                _stroke(img, ((x, y), (x + side * 2, y + 4), (x + side * 3, y + 8)), 3.4, 2.0,
                        _rgb("#9a7444"), 0.9, 1.15)  # fmt: skip
    return _finish(img, GAIN)


@cache
def _purei_trunk() -> bytes:
    """The trunk: old leaf bases and roots, matted, dark brown."""
    from three_dgeo_tiles.vegetation.instancing import _png

    s = 256
    rng = np.random.default_rng([FORMS["purei"].seed, 17])
    img = np.zeros((s, s, 4), dtype=np.uint8)
    img[...] = (*_rgb("#6b5640"), 255)
    for _ in range(620):
        x, y = rng.uniform(0, s), rng.uniform(0, s)
        ln, dx = rng.uniform(18, 60), rng.uniform(-9, 9)
        c = _rgb(("#8a7050", "#a08660", "#75603f", "#b89c74")[int(rng.integers(0, 4))])
        for sx in (-s, 0, s):  # the texture repeats
            for sy in (0, s):
                a = ((x + sx, y + sy), (x + sx + dx, y + sy - ln / 2),
                     (x + sx + dx * 1.5, y + sy - ln))  # fmt: skip
                _stroke(img, a, 3.2, 1.6, c, 0.7, 1.1)
    return _png(img)


@cache
def _raupo_head() -> bytes:
    """A raupō stalk with its spike at the top: the thick brown female part, a short gap,
    and the thin male part above it."""
    w, h = 64, 1024  # 0.14 m x about 2 m
    img = np.zeros((h, w, 4), dtype=np.uint8)
    rng = np.random.default_rng([FORMS["raupo"].seed, 13])
    c = w / 2
    _stroke(img, ((c, h - 1), (c, h * 0.6), (c, h * 0.24)), 5.5, 4.5, _rgb("#8a9a62"), 0.8, 1.0)
    y0, y1 = h * 0.235, h * 0.125  # 0.22 m long and 25 mm thick
    for k in range(700):
        t = k / 699
        y = y0 + (y1 - y0) * t
        r = 5.7 * min(1.0, 0.75 + 2.5 * t, 0.75 + 2.5 * (1 - t))
        x = c + rng.uniform(-1.0, 1.0) * r
        _stroke(img, ((c - r, y), (c, y), (c + r, y)), 2.4, 2.4, _rgb("#6a4326"), 0.92, 1.0)
        _stroke(img, ((x, y), (x, y - 1), (x, y - 2)), 1.6, 1.6, _rgb("#7f5533"),
                rng.uniform(0.8, 1.2), 1.0)  # fmt: skip
    _stroke(
        img, ((c, y1 - 2), (c, h * 0.07), (c, h * 0.022)), 4.5, 2.2, _rgb("#b99f6a"), 0.85, 1.05
    )
    return _finish(img)


_SPECIES = sorted({f.species for f in FORMS.values()})
MATERIALS: dict[str, dict[str, Any]] = {
    # single-sided: each leaf card draws its own back (``grass_models``)
    f"leaves_wet_{sp}": {
        "texture": f"leaf_wet_{sp}.png",
        "alpha": True,
        "color": [1, 1, 1, 1],
        "double_sided": False,
    }
    for sp in _SPECIES
} | {"bark_purei": {"texture": "bark_purei.png", "alpha": False, "color": [1, 1, 1, 1]}}
TEXTURES: dict[str, Callable[[], bytes]] = {
    f"leaf_wet_{sp}.png": partial(_stand_card, sp) for sp in _SPECIES if sp in STEMS
}
TEXTURES |= {
    "leaf_wet_purei.png": _purei_card,
    "bark_purei.png": _purei_trunk,
    "flower_raupo.png": _raupo_head,
}
MODELS: dict[str, Callable[[], Model]] = {n: partial(plant, n) for n in sorted(FORMS)}
