# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated South-East Asian emergents for the tree library: the tualang and the keruing,
drawn after the M12 agent's sourced form report (``Forms_iconic/sea_emergents.md``, 25 Dec
2026; sources there: Flora Malesiana (Hou 1996; Ashton 1982), PROSEA, NParks, Starr et al.
1987 and the Tree Flora of Sabah and Sarawak (Ashton 2004), as that report gives them).
Each generator draws its tree's numbers per seed, uniformly within the report's proposed
value ± range (clipped to its range where it gives one).

- ``tualang``: *Koompassia excelsa*, the forest emergent (solitary relic trees keep the
  same form):
  - 65 ± 10 m tall (50-86 m; FM 1996 "up to 75(-88) m", Guinness 85.76 m);
  - a straight, smooth, cylindrical bole (FM 1996) with very little taper, DBH above the
    buttresses 1.5 ± 0.5 m (1.0-2.7 m), clear for 28 ± 6 m (NParks "branching at only
    around 30m"; Starr 1987 "none had branches lower than 15m"), no low branches;
  - steep, thick buttresses (FM 1996 "steep, thick and up to 12 m high"): 6 ± 3 m high
    (at most 12 m), reaching 2 ± 1 m from the trunk (estimate), with a steep, almost
    vertical outer edge; 4-7 of them (5 typical): the count is a judgement, no source
    gives one;
  - a shallow dome or "mushroom" crown (NParks) of many sub-crowns (secondary: "made up
    of many small sub-crowns with gnarly branches") on 3-5 gnarled main limbs leaving the
    bole at 40-60 degrees from vertical: crown 30 ± 8 m across and about 20% of the
    height deep, the limb count and angles judgements (the report's estimates);
  - light, feathery foliage of small pinnate leaves (leaflets 3-4 cm, FM 1996), airy
    enough to show the limbs in places: 12-16 dense clouds of fine-leaf cards a limb,
    some dropped into the crown's depth (sub-crowns), so the dome reads as a "mushroom";
  - the giant honey bee's combs (*Apis dorsata*): Starr 1987 found "groups of 1-7 nests
    per tree", "widely dispersed amongst the lower branches", hung from "the underside of
    the lofty branches" (Wallace, quoted there): 1-7 combs a tree, each a half-ellipse
    slab 1.0 ± 0.3 m wide and 0.6 ± 0.2 m deep (EDIS and FAO via the report), hanging
    under the lower main limbs, in their own dark-brown part ``nest_apis`` (the colour of
    the bee curtain is the report's estimate) so they can be hidden out of
    season (about December-April in the Malay Peninsula).
  The pale, hooped bark is a texture matter.
- ``keruing``: *Dipterocarpus*, the Bornean emergent (genus model, *D. grandiflorus*-like):
  - 45 ± 8 m tall (35-65 m; PROSEA 1993 "up to 65 m", TFSS 2004);
  - a straight bole "with little taper" (PROSEA), DBH 1.2 ± 0.4 m, branchless for
    22 ± 6 m (the report's estimate; PROSEA "as much as 35 m", the cap here);
  - "buttresses stout, generally low, concave" (TFSS 2004): 1.8 ± 1 m high (at most
    3.5 m), reaching 1.2 ± 0.6 m, with a concave (scooped) outer face; 3-7 of them (5
    typical): the count is a judgement, no source gives one;
  - "irregular crowns arising from a few large twisted ascending branches" (TFSS),
    "relatively narrow ... dome-shaped" (PROSEA), "dense, dark" (TFSS, *D. grandiflorus*):
    crown 18 ± 6 m across and 30% of the height deep (the report's estimates), on 3-5
    thick, twisted limbs leaving the bole at 25-45 degrees from vertical (judgement:
    "steeply ascending"), dense clumps of large leaves at the twig ends.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark``
for trunks, buttresses and limbs; ``leaves_fine`` (tualang) or ``leaves_broadleaf``
(keruing) for the foliage; and the new ``nest_apis`` (:data:`MATERIALS`: the bark
texture, tinted) for the bee combs. No new textures.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import buttress, draw, raw_top
from three_dgeo_tiles.vegetation.nzforest_models import cap_crown
from three_dgeo_tiles.vegetation.rosette_models import _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"
FINE = "leaves_fine"
NEST = "nest_apis"

#: Materials these models add (merged into ``instancing.MATERIALS`` at registration): the
#: bee combs, the generic bark texture tinted dark brown (as ``skirt_cabbage`` tints the
#: strap texture; the tree library has no untextured materials).
MATERIALS: dict[str, dict[str, Any]] = {
    NEST: {"texture": "bark.png", "alpha": False, "color": [0.32, 0.24, 0.16, 1.0]},
}


def _bole(b: Builder, r: float, bole: float, taper: float, flare: float) -> float:
    """A cylindrical bole ``bole`` tall, thinning to ``taper`` x ``r`` at its top, with a
    flare among the buttresses; returns the top radius."""
    ys = np.r_[np.linspace(0.0, 4.0, 4), np.linspace(6.0, bole, 6)]
    radii = r * (1.0 + (taper - 1.0) * ys / bole) + r * flare * np.exp(-ys / 1.5)
    b.tube(BARK, np.array([UP * y for y in ys]), radii, 12, v_scale=0.4)
    top_r = float(radii[-1])
    lobe(b, UP * bole, (top_r, top_r * 0.5, top_r), 10, 3, BARK)
    return top_r


def _comb(b: Builder, top: F, along: F, width: float, depth: float) -> None:
    """A bee comb hanging from ``top`` (the underside of a limb): a half-ellipse slab
    ``width`` wide along ``along`` and ``depth`` deep, 0.12 m thick, flat on top."""
    tmp = Builder()
    lobe(tmp, np.zeros(3), (width / 2, depth, 0.06), 8, 4, NEST)
    pos, nrm, uv, tris = (np.concatenate(x) for x in tmp.parts[NEST])
    pos[:, 1] = np.minimum(pos[:, 1], 0.0)  # the upper half folded flat: a half-ellipse
    a = _unit(along * np.array([1.0, 0.0, 1.0]) + np.array([1e-6, 0.0, 0.0]))
    s = np.cross(a, UP)
    rot = np.stack([a, UP, s], axis=1)  # lobe x along the limb, z across
    b.add(NEST, vm.matmul(pos, rot.T) + top, vm.matmul(nrm, rot.T), uv, tris)


def _tualang(seed: int) -> tuple[Model, dict[str, Any]]:
    """The tualang and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 65.0, 10.0, 50.0, 86.0)
    r = draw(rng, 1.5, 0.5, 1.0, 2.7) / 2
    crown_r = draw(rng, 30.0, 8.0) / 2
    depth = 0.2 * h
    bole = min(draw(rng, 28.0, 6.0), h - depth - 4.0)
    n_b = int(np.clip(round(rng.normal(5.0, 1.0)), 4, 7))
    b_h = draw(rng, 6.0, 3.0, 3.0, 12.0)
    reach = draw(rng, 2.0, 1.0)
    n_limbs = int(rng.integers(3, 6))
    n_combs = int(rng.integers(1, 8))
    az0 = rng.uniform(0, 2 * math.pi)
    heights = []
    for k in range(n_b):  # steep, thick buttresses
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n_b
        hk = min(12.0, b_h * rng.uniform(0.8, 1.15))
        heights.append(hk)
        buttress(b, rng, az, r, hk, reach * rng.uniform(0.8, 1.15), rng.uniform(0.5, 0.8),
                 rng.uniform(1.5, 3.0), rng.uniform(0.3, 0.5), 0.4, sinuous=0.2,
                 concave=0.5)  # fmt: skip
    top_r = _bole(b, r, bole, rng.uniform(0.85, 0.95), 0.15)
    y_edge = h - depth

    def dome(rr: float) -> float:  # a shallow dome, "mushroom"
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.4)

    segs, deps, _ = cap_crown(
        b, rng, UP * (bole - top_r * 0.2), n_limbs, (30.0, 50.0), crown_r, dome,
        top_r * rng.uniform(0.4, 0.5), (12, 16), (crown_r * 0.19, crown_r * 0.24), 0.55, 0,
        leaf=FINE, fine=True, bare=0.55, layer=depth * 0.6, layer_share=0.4,
        climb=(0.25, 0.45), limb_taper=0.8, taper=0.75, gnarl=0.06, cards=44,
    )  # fmt: skip
    # the bee combs: under the lower main limbs, widely dispersed
    combs = []
    for k in range(n_combs):
        path, r0, r1 = segs[k % n_limbs]
        t = rng.uniform(0.3, 0.75)
        i = t * (len(path) - 1)
        j = min(int(i), len(path) - 2)
        p = path[j] + (path[j + 1] - path[j]) * (i - j)
        rr = r0 + (r1 - r0) * t
        w, d = draw(rng, 1.0, 0.3), draw(rng, 0.6, 0.2)
        top = p - UP * rr * 0.8
        _comb(b, top, path[j + 1] - path[j], w, d)
        combs.append((float(top[1]), w, d))
    m = b.model("tualang", f"three_dgeo_tiles.vegetation.sea_models.tualang(seed={seed})")
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole,
                             "crown_r": crown_r, "depth": depth, "buttresses": float(n_b),
                             "buttress_h": max(heights), "limbs": float(n_limbs),
                             "limb_el_min": min(deps), "limb_el_max": max(deps),
                             "combs": combs}  # fmt: skip
    return m, facts


def tualang(seed: int = 381) -> Model:
    """Tualang (*Koompassia excelsa*): a very tall, smooth, bare bole on steep, thick
    buttresses under a shallow dome of feathery sub-crowns on a few gnarled limbs, with
    giant honey bee combs hanging under the lower limbs."""
    return _tualang(seed)[0]


def _keruing(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 45.0, 8.0, 35.0, 65.0)
    r = draw(rng, 1.2, 0.4) / 2
    crown_r = draw(rng, 18.0, 6.0) / 2
    depth = 0.3 * h
    bole = min(draw(rng, 22.0, 6.0), 35.0, h - depth - 3.0)
    n_b = int(np.clip(round(rng.normal(5.0, 1.2)), 3, 7))
    b_h = draw(rng, 1.8, 1.0, 0.8, 3.5)
    reach = draw(rng, 1.2, 0.6)
    n_limbs = int(rng.integers(3, 6))
    az0 = rng.uniform(0, 2 * math.pi)
    heights = []
    for k in range(n_b):  # stout, low, concave buttresses
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n_b
        hk = min(3.5, b_h * rng.uniform(0.8, 1.15))
        heights.append(hk)
        buttress(b, rng, az, r, hk, reach * rng.uniform(0.8, 1.15), rng.uniform(0.4, 0.6),
                 rng.uniform(1.0, 2.0), rng.uniform(0.2, 0.35), 0.35, sinuous=0.15,
                 concave=2.2)  # fmt: skip
    top_r = _bole(b, r, bole, rng.uniform(0.85, 0.95), 0.1)
    y_edge = h - depth

    def dome(rr: float) -> float:  # narrow, dome-shaped, irregular
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.55)

    _, deps, _ = cap_crown(
        b, rng, UP * (bole - top_r * 0.2), n_limbs, (45.0, 65.0), crown_r, dome,
        top_r * rng.uniform(0.4, 0.55), (6, 9), (crown_r * 0.2, crown_r * 0.26), 0.6, 3,
        bare=0.45, layer=depth * 0.35, climb=(0.35, 0.6), limb_taper=0.8, taper=0.75,
        gnarl=0.08,
    )  # fmt: skip
    m = b.model("keruing", f"three_dgeo_tiles.vegetation.sea_models.keruing(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole, "crown_r": crown_r,
             "depth": depth, "buttresses": float(n_b), "buttress_h": max(heights),
             "limbs": float(n_limbs), "limb_el_min": min(deps),
             "limb_el_max": max(deps)}  # fmt: skip
    return m, facts


def keruing(seed: int = 391) -> Model:
    """Keruing (*Dipterocarpus*): a long, little-tapered bole on low, stout, concave
    buttresses under a narrow, irregular, dense crown on a few twisted, steeply rising
    limbs."""
    return _keruing(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "tualang": tualang,
    "keruing": keruing,
}
