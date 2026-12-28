# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated trees with tiered (whorled) branching for the tree library (group A): forms
whose branches leave the trunk in distinct horizontal tiers with clear gaps between them.

- ``norfolk_pine``: *Araucaria heterophylla* (also *A. columnaris*): a straight, single
  trunk with regular whorls of 4-7 near-horizontal branches, upturned at the tips, the
  tiers shortening to a narrow pointed top. Foliage is two-ranked sprays of branchlets
  along each branch (``leaves_needle`` cards); the trunk shows between the tiers.
- ``terminalia``: *Terminalia catappa* (tropical almond): a single trunk carrying 3-5
  pagoda-like tiers of horizontal, forking branches, each tier a wide flat layer of
  broad leaves clustered at the branch tips (flattened ``leaves_broadleaf`` lobes and
  rosettes of leaf cards); the crown is wider than tall.

Each is a :class:`instancing.Model` in metres, trunk base at the origin, y up; the library
normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark_pine``
(the pine's trunk and branches), ``bark`` (terminalia), ``leaves_needle`` and
``leaves_broadleaf``. Everything is generated here; no new texture kinds.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
#: A card's texture coordinates, base to tip. glTF's v = 0 is the image's top row, and
#: the leaf images have their stem or base at the bottom, so the base is at v = 1.
_CARD_UV = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]])
_CARD_TRIS = np.array([[0, 1, 2], [0, 2, 3]])


def _horizontal(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def card(b: Builder, mat: str, base: F, along: F, across: F, length: float,
         width: float) -> None:  # fmt: skip
    """A leaf card (two triangles): from ``base`` for ``length`` along ``along``,
    ``width`` across (centred on the axis). The image's bottom is at the base, its top at
    the tip (:data:`_CARD_UV`)."""
    a, s = _unit(along), _unit(across)
    n = _unit(np.cross(s, a))
    h = s * width / 2
    tip = base + a * length
    pos = np.array([base - h, base + h, tip + h, tip - h])
    b.add(mat, pos, np.tile(n, (4, 1)), _CARD_UV.copy(), _CARD_TRIS.copy())


# --- Norfolk Island pine ---------------------------------------------------------------


def _pine_branch(b: Builder, rng: np.random.Generator, start: F, out: F, length: float,
                 droop: float) -> None:  # fmt: skip
    """One whorl branch: out near horizontally, sagging by ``droop`` of its length in the
    middle and turning up at the tip, with two ranks of branchlet sprays."""
    ts = np.linspace(0.0, 1.0, 6)
    path = np.array([start + out * length * t
                     + UP * length * (-droop * math.sin(math.pi * t) * 0.8 + 0.1 * t**3)
                     for t in ts])  # fmt: skip
    r0 = 0.03 + 0.022 * length
    b.tube("bark_pine", path, np.linspace(r0, 0.02, len(ts)), 5, v_scale=0.5)
    side = _unit(np.cross(UP, out))
    n_sprays = max(int(length / 0.22), 4)
    for k in range(n_sprays):
        t = 0.12 + 0.86 * k / max(n_sprays - 1, 1)
        i = min(int(t * (len(ts) - 1)), len(ts) - 2)
        f = t * (len(ts) - 1) - i
        p = path[i] * (1 - f) + path[i + 1] * f
        tang = _unit(path[i + 1] - path[i])
        ln = (1.1 - 0.55 * t) * min(1.0, 0.45 + length / 6.0) * rng.uniform(0.85, 1.1)
        for sgn in (-1.0, 1.0):
            # branchlets swept forward, held in the branch's plane, drooping a little
            d = _unit(sgn * side * 0.8 + tang * 0.55 - UP * rng.uniform(0.0, 0.12))
            roll = rng.uniform(-0.4, 0.4)
            across = _unit(tang * math.cos(roll) + UP * math.sin(roll))
            card(b, "leaves_needle", p, d, across, ln, 0.42)
    tip, tang = path[-1], _unit(path[-1] - path[-2])
    for roll in (0.0, math.pi / 2):  # a crossed tuft at the branch tip
        across = side * math.cos(roll) + UP * math.sin(roll)
        card(b, "leaves_needle", tip - tang * 0.15, tang, across, 0.5, 0.3)


def norfolk_pine(seed: int = 91) -> Model:
    """*Araucaria heterophylla* (Norfolk Island pine; also *A. columnaris*): 30 m tall,
    a straight trunk with 14 regular tiers of 4-7 near-horizontal branches from 0.2 of
    the height, the lower tiers sagging slightly, every branch upturned at its tip and
    clothed in two ranks of needle sprays. Branch length falls towards the top, so the
    crown is a narrow cone (about 9 m across) ending in a pointed leader."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = 30.0
    ys = np.linspace(0.0, h, 14)
    b.tube("bark_pine", np.c_[np.zeros_like(ys), ys, np.zeros_like(ys)],
           0.04 + 0.46 * (1 - ys / h) ** 1.2, 10, v_scale=0.5)  # fmt: skip
    y0, y1, n_tiers = 0.2 * h, 0.9 * h, 14
    l_max = 5.2
    az0 = rng.uniform(0, 2 * math.pi)
    for j in range(n_tiers):
        y = y0 + (y1 - y0) * j / (n_tiers - 1) + rng.uniform(-0.08, 0.08)
        f = (h - y) / (h - y0)  # 1 at the lowest tier, towards 0 at the top
        length = l_max * (0.15 + 0.85 * f**0.9) * rng.uniform(0.93, 1.05)
        droop = 0.02 + 0.05 * f**2
        n = int(rng.integers(4, 8))
        az0 += 2.399963  # each whorl turned from the one below
        r_trunk = 0.04 + 0.46 * (1 - y / h) ** 1.2
        for k in range(n):
            out = _horizontal(az0 + 2 * math.pi * k / n + rng.uniform(-0.15, 0.15))
            _pine_branch(b, rng, UP * y + out * r_trunk * 0.8, out,
                         length * rng.uniform(0.92, 1.05), droop)  # fmt: skip
    # the leader: sprays round the top few metres, shortening to a point
    for k in range(12):
        t = k / 11
        y = y1 + 0.3 + (h - 0.25 - y1 - 0.3) * t
        out = _horizontal(az0 + k * 2.399963)
        ln = 0.9 * (1 - t) + 0.25
        card(b, "leaves_needle", UP * y, _unit(out + UP * 1.2), _unit(np.cross(UP, out)), ln, 0.3)
    return b.model(
        "norfolk_pine", f"three_dgeo_tiles.vegetation.tiered_models.norfolk_pine(seed={seed})"
    )


# --- tropical almond -------------------------------------------------------------------


def _leaf_cluster(b: Builder, rng: np.random.Generator, c: F, out: F, r: float) -> None:
    """A flat cluster of broad leaves at a twig tip: a flattened lobe and a rosette of
    leaf cards spreading out nearly horizontally around it."""
    lobe(b, c, (r, r * 0.38, r), 8, 4)
    for k in range(6):
        d = _horizontal(math.atan2(out[2], out[0]) + 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3))
        d = _unit(d + UP * rng.uniform(0.05, 0.25))
        card(b, "leaves_broadleaf", c + d * r * 0.35, d, np.cross(UP, d), r * 0.95, r * 0.6)


def terminalia(seed: int = 92) -> Model:
    """*Terminalia catappa* (tropical almond): 14 m tall, a single trunk with 4 or 5
    pagoda tiers of horizontal branches (sympodial whorls of 4-6), each branch forking
    into two or three twigs that turn slightly up, with flat clusters of broad leaves
    at the twig tips. The lowest tier is widest (about 17 m across), so each tier reads
    as a separate flat layer and the crown is wider than tall."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = 14.0
    n_tiers = int(rng.integers(4, 6))
    tier_y = np.linspace(4.6, 12.6, n_tiers)
    top = tier_y[-1] + 0.6
    ys = np.linspace(0.0, top, 12)
    lean = _horizontal(rng.uniform(0, 2 * math.pi)) * 0.25
    path = np.array([lean * (y / top) ** 2 + UP * y for y in ys])
    b.tube("bark", path, 0.07 + 0.33 * (1 - ys / top) ** 1.3, 10, v_scale=0.5)
    az0 = rng.uniform(0, 2 * math.pi)
    for j, y in enumerate(tier_y):
        f = 1 - j / max(n_tiers - 1, 1)  # 1 at the lowest tier
        length = 2.6 + 5.8 * f
        centre = lean * (y / top) ** 2 + UP * y
        n = int(rng.integers(4, 7))
        az0 += 2.399963
        r_leaf = 0.75 + 0.55 * f
        for k in range(n):
            az = az0 + 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
            out = _horizontal(az)
            ln = length * rng.uniform(0.85, 1.05)
            fork = centre + out * ln * 0.5 + UP * ln * 0.04
            r0 = 0.06 + 0.02 * ln
            mid = (centre + fork) / 2 + UP * 0.05
            b.tube("bark", np.array([centre, mid, fork]), np.array([r0, r0 * 0.8, r0 * 0.6]),
                   6, v_scale=0.5)  # fmt: skip
            n_tw = int(rng.integers(2, 4))
            for m in range(n_tw):
                a = az + (m - (n_tw - 1) / 2) * 0.55 + rng.uniform(-0.12, 0.12)
                tw = _horizontal(a)
                tl = ln * rng.uniform(0.42, 0.55)
                tip = fork + tw * tl + UP * tl * rng.uniform(0.06, 0.12)
                b.tube("bark", np.array([fork, (fork + tip) / 2, tip]),
                       np.array([r0 * 0.5, r0 * 0.35, 0.025]), 4, v_scale=0.5)  # fmt: skip
                _leaf_cluster(b, rng, tip + UP * 0.15, tw, r_leaf * rng.uniform(0.9, 1.15))
                inner = fork + tw * tl * 0.45 + UP * 0.12  # leaves along the twig too
                _leaf_cluster(b, rng, inner, tw, r_leaf * rng.uniform(0.7, 0.85))
            _leaf_cluster(b, rng, fork + UP * 0.1, out, r_leaf * 0.75)
        # the tier's centre, filled over the trunk
        _leaf_cluster(b, rng, centre + UP * 0.25, _horizontal(az0), r_leaf * (0.9 + 0.5 * f))
    # a small leader rosette above the top tier
    _leaf_cluster(b, rng, UP * (h - 0.3) + lean, _horizontal(az0), 0.8)
    b.tube("bark", np.array([path[-1], UP * (h - 0.3) + lean]), np.array([0.07, 0.03]), 5)
    return b.model(
        "terminalia", f"three_dgeo_tiles.vegetation.tiered_models.terminalia(seed={seed})"
    )


#: Model name to a zero-argument maker, for the library lead to register.
MODELS: dict[str, Callable[[], Model]] = {
    "norfolk_pine": norfolk_pine,
    "terminalia": terminalia,
}
