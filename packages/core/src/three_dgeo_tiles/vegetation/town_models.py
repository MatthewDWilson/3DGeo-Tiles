# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bold-leaved plants of gardens and streets, drawn in code (owner, hub #65, 30 December
2026: "both urban areas and natural"). The garden shrubs of the same set are in
``shrub_models``.

- **bird of paradise** (*Strelitzia reginae*): a clump of paddle leaves on long stalks, with
  orange and blue flowers like a crane's head;
- **sago cycad** (*Cycas revoluta*): a stout trunk under a stiff crown of dark, comb-like
  leaves;
- **snake plant** (*Dracaena trifasciata*): upright sword leaves, banded, with yellow edges;
- **agapanthus** (*Agapanthus praecox* and kin): a fountain of strap leaves under blue balls
  of flowers on bare stems.

**From the sources** (read 31 December 2026, named in ``catalogue.json``):

- *Strelitzia reginae*: 0.9-1.5 m; blade 25-46 x 10-15 cm on a stalk two to three times as
  long; a horizontal sheath 15-20 cm long, orange sepals 7.5-10 cm, a dark blue tongue.
- *Cycas revoluta*: trunk usually under 1 m, nearly 0.3 m thick; leaves 0.5-2 m; leaflets
  8-23 cm long, 3-7 mm wide.
- *Dracaena trifasciata*: leaves 0.3-1.5 m high and 4-7 cm wide, striped golden yellow.
- *Agapanthus*: leaves about 0.6 m; stems 0.6-0.9 m; 10-60 flowers a head, each 2.5-5 cm.

**Judgements:** the number of leaves, the width of the agapanthus's leaves and flower heads,
and all colours.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from functools import cache
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.fern_models import (
    HALO,
    FernForm,
    _frond,
    _stalk,
    add_fronds,
)
from three_dgeo_tiles.vegetation.floor_models import _canvas, _done, _leaf, _pick
from three_dgeo_tiles.vegetation.grass_models import _horizontal, _rgb
from three_dgeo_tiles.vegetation.shrub_models import RosetteForm, succulent_leaf
from three_dgeo_tiles.vegetation.wetland_models import GAIN, _finish

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
_GOLDEN = 2.399963

FORMS: dict[str, FernForm] = {
    "bird_of_paradise": FernForm(1.2, 11, (0.135, 1.26), 0.11, (2, 26), (16, 58), 3, (16, 46),
                                 963, stalk=0.64, smallest=0.66, stalk_r=0.009),
    "agapanthus": FernForm(0.4, 13, (0.17, 0.66), 0.05, (8, 46), (74, 128), 3, (4, 16), 964,
                           smallest=0.72),
}  # fmt: skip
#: Flower stems: how many, height (m), spread of their feet (m), radius (m), and the lean (deg).
STEMS: dict[str, tuple[int, float, float, float, float]] = {
    "bird_of_paradise": (4, 1.12, 0.10, 0.006, 14.0),
    "agapanthus": (6, 0.82, 0.05, 0.005, 12.0),
}
#: Size of a flower head's card (m): width, height, and how much of it is above the stem's top.
HEADS: dict[str, tuple[float, float, float]] = {
    "bird_of_paradise": (0.24, 0.17, 0.68),
    "agapanthus": (0.19, 0.17, 0.62),
}
SWORD = RosetteForm(
    0.8, 11, 0.82, 0.064, (0.010, 0.007), (0.62, 0.92, 1.0, 0.82, 0.0), 0.16, (89.0, 74.0),
    (0.0, 0.0), 0.9, 3,
)  # fmt: skip
SWORD_SEED = 965
#: The cycad: trunk height and radius, leaves, a leaf's width and length (m), seed.
CYCAD = (0.45, 0.135, 34, (0.21, 1.0), 966)
#: Height of the leaves (m): a model is scaled by its leaves, and flowers may stand above them
#: (the agapanthus's to 0.9 m).
HEIGHT_M = {"bird_of_paradise": 1.11, "sago_cycad": 1.19, "snake_plant": 0.8, "agapanthus": 0.38}


def _flower_heads(b: Builder, name: str, seed: int) -> None:
    """Flower heads on bare stems: two crossed cards each, with both sides drawn."""
    n, height, spread, radius, lean = STEMS[name]
    wide, tall, above = HEADS[name]
    mat, rng = f"flower_{name}", np.random.default_rng([seed, 32])
    for k in range(n):
        out = _horizontal(k * _GOLDEN + 0.7)
        a = math.radians(rng.uniform(0.25, 1.0) * lean)
        foot = out * spread * math.sqrt((k + 0.4) / n)
        d = UP * math.cos(a) + out * math.sin(a)
        top = foot + d * height * rng.uniform(0.84, 1.0)
        _stalk(b, mat, foot, top, radius)
        turn = rng.uniform(0.0, math.pi)
        lo, hi = top - UP * tall * (1.0 - above), top + UP * tall * above
        for q in range(2):
            side = _horizontal(turn + q * math.pi / 2)
            face = _horizontal(turn + (q + 1) * math.pi / 2)
            half = side * wide / 2
            pos = np.array([lo - half, lo + half, hi + half, hi - half])
            uv = np.array([[0.0, 0.93], [1.0, 0.93], [1.0, 0.02], [0.0, 0.02]])
            for way in (1.0, -1.0):
                nrm = np.tile((face * way + UP * 0.8) / math.sqrt(1.64), (4, 1))
                b.add(mat, pos, nrm, uv, np.array([[0, 1, 2], [0, 2, 3]]))


def clump(name: str) -> Model:
    """The bird of paradise or the agapanthus."""
    b = Builder()
    add_fronds(b, f"leaves_{name}", FORMS[name])
    _flower_heads(b, name, FORMS[name].seed)
    return b.model(name, "generated (town_models)")


def snake_plant() -> Model:
    """Stiff sword leaves from a small patch of ground."""
    b, rng = Builder(), np.random.default_rng([SWORD_SEED, 31])
    for k in range(SWORD.leaves):
        q = k / (SWORD.leaves - 1)
        out = _horizontal(k * _GOLDEN)
        el = math.radians(SWORD.el[0] + (SWORD.el[1] - SWORD.el[0]) * q)
        d = UP * math.sin(el) + out * math.cos(el)
        scale = (1.0 - 0.3 * q) * rng.uniform(0.86, 1.0) if k else 0.98
        succulent_leaf(b, "leaves_snake_plant", out * 0.085 * math.sqrt(q), d, SWORD, scale, 0.0)
    # upright faces get little light: lean their normals towards the sky, like the ferns'
    leaves = b.parts["leaves_snake_plant"]
    lean = [np.asarray(n) * 0.5 + UP * 0.5 for n in leaves[1]]
    leaves[1] = [n / vm.norm(n, axis=1, keepdims=True) for n in lean]
    return b.model("snake_plant", "generated (town_models)")


def sago_cycad() -> Model:
    """A trunk of old leaf bases and a crown of stiff arching leaves, the inner ones upright."""
    trunk, radius, n, (width, length), seed = CYCAD
    b, rng = Builder(), np.random.default_rng([seed, 31])
    path = np.array([UP * 0.0, UP * trunk * 0.5, UP * trunk, UP * (trunk + 0.08)])
    b.tube("stems_sago_cycad", path, np.array([1.08, 1.0, 0.96, 0.3]) * radius, 8, v_scale=2.0)
    for k in range(n):
        q = (k + 0.5) / n
        out = _horizontal(k * _GOLDEN)
        a0 = math.radians(6 + 76 * q + rng.uniform(-5, 5))
        a1 = a0 + math.radians(rng.uniform(26, 40))
        size = (0.78 + 0.22 * q) * rng.uniform(0.92, 1.0)
        pts = [UP * (trunk + 0.03) + out * radius * 0.55 * math.sqrt(q)]
        for i in range(3):
            a = a0 + (a1 - a0) * i / 2
            pts.append(pts[-1] + (UP * math.cos(a) + out * math.sin(a)) * length * size / 3)
        # the outer leaves are tilted most, or they vanish when seen edge-on
        roll = math.radians(rng.uniform(4, 14) + 20 * q) * (1 if k % 2 else -1)
        side = _horizontal(k * _GOLDEN + math.pi / 2)
        _frond(b, "leaves_sago_cycad", np.array(pts), width * size, side, roll)
    return b.model("sago_cycad", "generated (town_models)")


# -- the cards -----------------------------------------------------------------------------


@cache
def _paddle_card() -> bytes:
    """A paddle blade: grey-green, with a pale midrib and fine side veins."""
    f = FORMS["bird_of_paradise"]
    img, _, foot, _ = _canvas(f, 512)
    w = img.shape[1]
    _leaf(img, (w / 2, foot + 4), (w / 2, 3), w * 0.94, _rgb("#5f7f52"), 1.0, veins=22,
          blunt=0.55, rib=w * 0.035)  # fmt: skip
    return _done(img, f, foot, "#7d9160")


@cache
def _strap_card() -> bytes:
    """Three strap leaves side by side, spreading from the foot."""
    f = FORMS["agapanthus"]
    img, mm, foot, rng = _canvas(f, 512)
    w = img.shape[1]
    for k, (x0, x1, top) in enumerate(((0.36, 0.15, 0.10), (0.64, 0.86, 0.06), (0.5, 0.52, 0.0))):
        rgb, g = _pick(rng, ("#43692f", "#4d7637", "#3b5f2b"))
        _leaf(img, (w * x0, foot + 40), (w * x1, foot * top + 3), 34.0 / mm, rgb,
              g * (0.94 + 0.05 * k), blunt=0.8, rib=2.5)  # fmt: skip
    return _done(img, f, foot, "#4d7637")


@cache
def _comb_card() -> bytes:
    """A cycad's leaf: a comb of narrow, stiff, glossy leaflets on both sides of the rib."""
    width, length = CYCAD[3]
    h = 1024
    w = 8 * round(h * width / length / 8)
    mm = 1000 * length / h
    rng = np.random.default_rng([CYCAD[4], 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    pairs = 44
    for k in range(pairs):
        s = k / (pairs - 1)
        y = h * (0.90 - 0.875 * s)
        reach = w * 0.485 * min(1.0, 0.35 + 3.0 * s) * min(1.0, 0.22 + 2.6 * (1.0 - s))
        for way in (-1.0, 1.0):
            rgb, g = _pick(rng, ("#3d6433", "#48723b", "#34572c"))
            tip = (w / 2 + way * reach, y - reach * (0.42 + 0.5 * s))
            _leaf(img, (w / 2, y), tip, 11.0 / mm, rgb, g, blunt=0.7, rib=1.6)
    _leaf(img, (w / 2, h + 60), (w / 2, h * 0.01), 13.0 / mm, _rgb("#7d8a4a"), 1.0, blunt=0.6)
    return _finish(img, GAIN, HALO)


@cache
def _sword_skin() -> bytes:
    """Dark green with paler, wavy cross-bands and a golden edge; opaque."""
    from three_dgeo_tiles.vegetation.instancing import _png

    h, w = 512, 64
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    rng = np.random.default_rng([SWORD_SEED, 11])
    wave = np.zeros((h, w))
    for period, size in ((61.0, 1.0), (37.0, 0.7), (19.0, 0.45)):
        shift = rng.uniform(0.0, period)
        zig = np.abs(((xx * 0.5 + shift) % 16.0) - 8.0) * 0.8  # bands with a ragged edge
        at = ((yy + zig + shift) % period) / period
        wave += size * (1.0 - np.abs(2.0 * at - 1.0))
    pale = np.clip((wave - 1.05) * 1.6, 0.0, 1.0)[..., None]
    rgb = np.array(_rgb("#4d7446")) * (1 - pale) + np.array(_rgb("#a9c09c")) * pale
    edge = np.minimum(xx, w - 1 - xx) < 9
    rgb = np.where(edge[..., None], np.array(_rgb("#e6d878")), rgb)
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), np.full((h, w), 255, np.uint8)])
    return _png(out)


@cache
def _trunk_skin() -> bytes:
    """Overlapping old leaf bases in rows, brown with a dark gap below each; opaque and
    repeating in both directions."""
    from three_dgeo_tiles.vegetation.instancing import _png

    s = 256
    yy, xx = np.mgrid[0:s, 0:s].astype(np.float64)
    row = np.floor(yy / 32.0)
    x = (xx + 32.0 * (row % 2)) % 64.0 / 64.0 - 0.5
    y = (yy % 32.0) / 32.0
    lip = np.clip(1.0 - y - 1.6 * x * x, 0.0, 1.0)
    shade = 0.55 + 0.6 * lip - 0.25 * (np.abs(x) > 0.44)
    rgb = np.array(_rgb("#96795a")) * shade[..., None]
    out = np.dstack([np.clip(rgb, 0, 255).astype(np.uint8), np.full((s, s), 255, np.uint8)])
    return _png(out)


def _head_canvas(name: str, w: int) -> npt.NDArray[np.uint8]:
    wide, tall, _ = HEADS[name]
    return np.zeros((8 * round(w * tall / wide / 0.91 / 8), w, 4), dtype=np.uint8)


@cache
def _crane_card() -> bytes:
    """A crane's head: a long green beak, orange sepals standing up, a blue tongue."""
    img = _head_canvas("bird_of_paradise", 256)
    h, w = img.shape[:2]
    x, y = w * 0.40, h * 0.60
    for tip, g in (((0.24, 0.05), 0.94), ((0.42, 0.01), 1.06), ((0.60, 0.07), 1.0),
                   ((0.76, 0.20), 0.92)):  # fmt: skip
        _leaf(img, (x, y), (w * tip[0], h * tip[1]), w * 0.115, _rgb("#ef8a1d"), g, blunt=0.3)
    _leaf(img, (x, y), (w * 0.86, h * 0.34), w * 0.07, _rgb("#2f3f9e"), 1.05, blunt=0.3)
    _leaf(img, (w * 0.20, h * 0.68), (w * 0.99, h * 0.52), h * 0.15, _rgb("#6f7f5a"), 1.0,
          blunt=0.3)  # fmt: skip
    _leaf(img, (w * 0.5, h * 0.94), (w * 0.36, h * 0.55), w * 0.08, _rgb("#6b8452"), 1.0, blunt=1.0)
    img[round(h * 0.94) :] = (*_rgb("#6b8452"), 255)
    return _finish(img, 1.0, HALO)


@cache
def _umbel_card() -> bytes:
    """A ball of blue trumpets on short stalks."""
    img = _head_canvas("agapanthus", 256)
    h, w = img.shape[:2]
    rng = np.random.default_rng([964, 12])
    cx, cy, n = w / 2, h * 0.47, 60
    _leaf(img, (cx, h * 0.95), (cx, cy), 14.0, _rgb("#6f8a4f"), 1.0, blunt=1.0)
    for k in reversed(range(n)):  # the outer flowers first, the nearest ones over them
        a, r = k * _GOLDEN, math.sqrt((k + 0.5) / n)
        dx, dy = math.cos(a) * r, math.sin(a) * r
        rgb, g = _pick(rng, ("#6f83d6", "#8194e0", "#5c70c8", "#95a5e8"))
        base = (cx + dx * w * 0.27, cy + dy * h * 0.25)
        tip = (cx + dx * w * 0.485, cy + dy * h * 0.45)
        if r > 0.6:
            _leaf(img, (cx, cy), base, 6.0, _rgb("#7d9160"), 1.0, blunt=1.0)
            _leaf(img, base, tip, w * 0.10, rgb, g, blunt=0.7, rib=1.6)
            continue
        for p in range(5):  # facing the viewer: an open star
            q = a + math.tau * p / 5
            end = (tip[0] + math.cos(q) * w * 0.065, tip[1] + math.sin(q) * w * 0.065)
            _leaf(img, tip, end, w * 0.045, rgb, g * (1.08 - 0.2 * r), blunt=0.6, rib=1.4)
    img[round(h * 0.94) :] = (*_rgb("#6f8a4f"), 255)
    return _finish(img, 1.0, HALO)


TEXTURES: dict[str, Callable[[], bytes]] = {
    "leaf_bird_of_paradise.png": _paddle_card,
    "leaf_agapanthus.png": _strap_card,
    "leaf_sago_cycad.png": _comb_card,
    "leaf_snake_plant.png": _sword_skin,
    "stem_sago_cycad.png": _trunk_skin,
    "flower_bird_of_paradise.png": _crane_card,
    "flower_agapanthus.png": _umbel_card,
}
MATERIALS: dict[str, dict[str, Any]] = {
    f"leaves_{n}": {
        "texture": f"leaf_{n}.png",
        "alpha": n != "snake_plant",
        "color": [1, 1, 1, 1],
        "double_sided": False,
    }
    for n in HEIGHT_M
} | {
    "stems_sago_cycad": {
        "texture": "stem_sago_cycad.png",
        "alpha": False,
        "color": [1, 1, 1, 1],
    }
}
MODELS: dict[str, Callable[[], Model]] = {
    "agapanthus": lambda: clump("agapanthus"),
    "bird_of_paradise": lambda: clump("bird_of_paradise"),
    "sago_cycad": sago_cycad,
    "snake_plant": snake_plant,
}
