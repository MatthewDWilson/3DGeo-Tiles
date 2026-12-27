# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated Malaysian dipterocarps for the tree library: the lowland red meranti, the hill
seraya, the kapur, the chengal and the subcanopy merawan, drawn after the M12 agent's
sourced form report (``Forms_iconic/malaysia_dipterocarps.md``, 26 Dec 2026; sources
there: the Tree Flora of Sabah and Sarawak (TFSS 2004, Ashton), Flora Malesiana (FM 1982,
Ashton), PROSEA 5(1)/5(2), NParks, FRIM 2020, ICRAF and Shenkin et al. 2019, as that report
gives them). Each generator draws its tree's numbers per seed, uniformly within the
report's proposed value ± range (clipped to its range where it gives one).

**Heights.** The floras give only maxima; every typical height below is the report's
ESTIMATE (about 75-85% of the flora maximum), the maximum the top of the range. **Crown
widths** are the report's ESTIMATES (no crown of these species has been measured; its one
anchor is the yellow meranti "Menara", 40 m across on 100.8 m, Shenkin 2019): each is drawn
at the report's typical height and scaled with the tree's height (a judgement, so a short
tree does not get an emergent's crown); the foliage's outer edge, not the clump centres,
spans the drawn width. **Buttress counts**, **limb counts** and **branch
angles** are judgements or the report's estimates throughout: no source gives one.

- ``meranti_red_lowland``: *Shorea leprosula*, *S. parvifolia* (the red meranti group):
  - 50 ± 7 m tall (40-65 m; TFSS "to 60 m" and "to 65 m", PROSEA RM "up to 60(-70) m");
  - a straight, cylindrical bole (every account; the slight taper, top 0.88-0.95 x the
    DBH, is a judgement: no source gives one), DBH 1.2 ± 0.35 m (0.7-2 m; PROSEA "up to
    175 cm", "up to 190 cm"), clear for 26 ± 6 m (PROSEA "branchless for 18-30 m", "for
    up to 35 m"), clipped so the crown is 45 ± 8% of the height deep (the report's
    estimate: its crown base is the bole's top);
  - stout buttresses "more or less as wide as tall" (TFSS genus; *S. leprosula* "to 2 m
    tall, stout"): 2.2 ± 0.8 m (at most 4 m, *S. parvifolia*), reaching 0.85-1.15 x their
    height from the trunk, slightly concave; 4-7 of them (5 typical; the report's
    estimate);
  - a cauliflower dome (TFSS "diffuse, cauliflower-shaped", "immense, cauliflower-shaped")
    on 3-5 large limbs (the report's estimate, after FM 1982's "few and large" main
    branches, its reading a reconstruction) leaving the bole top at 30-50 degrees from
    vertical (estimate, "ascending"), each forking (``cap_crown``) into 5-8 big, rounded
    sub-domes of foliage, each about 0.5-0.65 x the crown's radius across (judgement, the
    report's "3-4 times into rounded sub-domes"), set under a hemispherical surface, so
    the outline is lumpy. The crown is 24 ± 6 m across at 50 m (estimate). One clump in
    ten is left out and about a third are dropped into the crown's depth: *S. leprosula*
    is "diffuse", so the limbs show through (the shares are judgements).
- ``seraya_hill``: *S. curtisii*, the same generator:
  - 52 ± 8 m (40-70 m; TFSS "to 70 m", PROSEA, NParks "up to 70 m");
  - DBH 1.3 ± 0.4 m (clipped to 0.7-2.2 m, PROSEA "up to 220 cm"), clear bole 23 ± 5 m
    (PROSEA "branchless for 18-28 m");
  - buttresses 1.8 ± 0.5 m ("to 1.8 m tall, stout", TFSS; "up to 2.5 m", PROSEA);
  - the same cauliflower dome ("huge hemispherical cauliflower-shaped crown", TFSS), a
    little denser: 6-9 clumps a limb and none left out (the report's estimate, unsourced).
  Seraya's signal is its colour: the crown is "sea-green from a distance" (TFSS), the
  leaves "pale pink to grey lepidote" below (TFSS, PROSEA) with a waxy bloom (Rimbun Dahan,
  secondary). That is for a leaf texture of its own (the M12 agent's), not geometry: here
  it uses ``leaves_broadleaf`` like the lowland meranti.
- ``kapur``: *Dryobalanops aromatica*:
  - 52 ± 7 m (40-67 m; TFSS "to 65 m", PROSEA "up to 60(-67) m", FRIM 2020 "60 m");
  - the longest clear bole: a "straight, columnar bole, often branchless for 30 m or more"
    (PROSEA Dryo.; "branchless for up to 40 m", species page), 30 ± 5 m, clipped so the
    crown is 40 ± 8% of the height deep (estimate), i.e. 52-68% of the height is bare;
    DBH 1.2 ± 0.35 m (0.7-2 m), almost no taper (top 0.9-0.96 x; judgement);
  - large, thin plank buttresses ("narrowly rounded, often large hardly branching plank",
    TFSS genus; "up to 5 m high", PROSEA): 3 ± 1 m (at most 5 m), reaching 2.2 ± 0.8 m
    (the report's figure from *D. lanceolata*'s "4 m high and 3 m long"), 0.22-0.32 m
    thick (judgement), with a nearly straight top edge; 4-6 of them (5 typical, estimate);
  - a crown of "a few large and twisted branches" (PROSEA Dryo.): 3-5 limbs (estimate),
    leaving the bole at 20-40 degrees from vertical (estimate, "rising"), kinked (twisted),
    that break up into separate **subcrownlets** with gaps between them (PROSEA Dryo.:
    "the development of many subcrownlets which subsequently develop mutual avoidance"):
    14-20 of them (the upper part of the report's 8-20 estimate, at the M12 agent's request
    after review), each 3-6 m across (estimate; about 4 m on average, 3-4 m, then 3 m, for
    the last few if the crown fills up), 0.5-1.0 m apart at least (the low half of the report's
    0.5-1.5 m estimate, as the foliage sits a little inside each subcrownlet's sphere; no
    gap has been measured). They fill a tall dome ("rather narrowly conical or
    dome-shaped", PROSEA; "immense", TFSS; "like a rising thunder cloud", *D.
    lanceolata*), 20 ± 5 m across at 52 m (estimate; scaled with the height but kept to
    15-25 m), widest half-way up the crown: the
    apex one, then a ring at the widest level (so the crown spans its width), then each
    next one set just its gap away from one already placed (a cluster), in the dome's
    outer part. Each subcrownlet is a dense bunch of foliage lobes ("branchlets numerous,
    crowded towards the ends") filling its own sphere, so
    the gaps are real in the geometry. Crown shyness *between* kapur trees (FRIM 2020) is a
    placement matter (the report proposes 0.5-2 m between neighbouring kapur crowns), not
    done here.
  The rust-brown, scroll-peeling bark and the small glossy leaves are texture matters.
- ``chengal``: *Neobalanocarpus heimii*:
  - 48 ± 7 m (35-65 m; PROSEA Neob. "sometimes over 60 m", ICRAF, NParks "up to 60 m");
  - a straight, cylindrical bole with an "average diameter of 90 cm" (PROSEA Neob.): DBH
    0.9 ± 0.3 m (0.6-1.5 m, the upper part the report's estimate), clear for 26 ± 6 m
    (the report's proposal; PROSEA's "unbranched for 30 m or more" is for good trees and
    is not guaranteed here), clipped so the crown is 40 ± 8% of the height deep (the
    report's 40% with the ± of the other species: a judgement);
  - "tall stout buttresses" (FM 1982 genus diagnosis; "prominently buttressed", PROSEA):
    no source gives a number; 2.5 ± 1 m reaching 1.8 ± 0.7 m (the report's estimates),
    4-7 of them (5 typical, estimate);
  - the crown is **inferred**: no source describes it (NParks only "Irregular"). From the
    genus's stated affinity with *Hopea* sect. *Hopea* (FM 1982, PROSEA Neob.), and large
    *Hopea*'s crown "hemispherical, with many small straight branches radiating from the
    bole apex" (PROSEA Hopea-m), the report proposes (judgement) an even hemispherical
    dome on 8-14 medium, straight branches leaving the bole top at 40-65 degrees from
    vertical, 18 ± 5 m across at 48 m, 40% of the height deep, dense foliage. Here the
    crown is a rounded ellipsoid from just under the bole's top to the tree's top (deeper
    than a hemisphere, so its lower foliage hides the limbs' bases from the side), its
    foliage clumps spread evenly over its shell (dart throwing); the limbs are straight
    from the bole's top to three quarters of the way to the crown's surface, with straight
    branchlets to the clumps (judgements; the side view and the straightness are tested).
    This is the weakest-supported form
    here; the report asks for it to be checked against photographs. Its dark green is
    for the leaf texture (no new material here).
  The report's 20% "irregular and low-branched" variant (clear bole 8-15 m; an estimate)
  is left out: every tree here has the long clear bole. The dark, scaly bark (the field
  cue) and the bronze flush are texture and phenology matters.
- ``hopea_subcanopy``: *Hopea nervosa* (merawan; the report's stand-in for giam and
  *Vatica* too):
  - 24 ± 5 m (15-35 m; TFSS and PROSEA "to 30 m", *H. beccariana* "to 45 m" the top);
  - a small bole "frequently crooked" (PROSEA), "usually tapering, frequently branching
    low" (PROSEA Hopea-m): DBH 0.45 ± 0.15 m, the crown from 8 ± 4 m (estimate; clipped
    to 4 m and half the height), a strong taper to a persistent leader, and a gentle bend
    in half the trees (the report's estimate), the top 2-5% of the height off the base's
    vertical (judgement);
  - the base: "flying buttresses to 2 m tall; stilt roots present" (TFSS): 4-6 thin
    flying buttresses (estimate), each a fin arching from the trunk 1.5 ± 0.5 m up (at
    most 2 m) down to the ground 1 ± 0.4 m out (the report's estimates), open underneath
    for most of its length; and 0-4 stilt roots 5-10 cm across (estimates) from 0.5-1.5 m
    up, landing 0.8-1.6 x their height out (judgement), between the buttresses;
  - a narrow lanceolate-conical crown on its leader ("crown in small trees lanceolate,
    monopodial with slender, more or less horizontal and pendant branches", PROSEA
    Hopea-m; "the crown remains lanceolate or conical", FM 1982, reconstruction): 0.35 ±
    0.08 x the height across at its base (estimate), slender branches in tiers every 1-2 m
    (estimate), 3-5 a tier (judgement), near horizontal (0-15 degrees above it; the
    report's 75-90 degrees from vertical), their tips drooping by 15-30% of their length
    (judgement for "pendant"), each with two or three flat foliage pads, so it reads as
    pagoda-like tiers. The canopy-reaching hemispherical variant (above about 30 m) is
    left out.
  The smooth, hoop-marked grey-brown bark and the white dammar are texture matters.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark``
for trunks, buttresses, roots and limbs and ``leaves_broadleaf`` for the foliage. No new
materials or textures: the species' bark and leaf colours (the report's sRGB estimates)
are for the M12 agent's textures. All are evergreen (NParks, PROSEA): in-leaf models.

A module of its own (not ``sea_models``): it follows its own report, as each module here
follows one, and it leaves ``sea_models`` (and its locked bytes) alone; it reuses that
module's bole and ``nzforest_models``' crown helpers.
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
from three_dgeo_tiles.vegetation.emergent_models import (
    buttress,
    clump,
    curve,
    draw,
    loft,
    out,
    raw_top,
)
from three_dgeo_tiles.vegetation.nzforest_models import Segment, _arc, _grow, cap_crown
from three_dgeo_tiles.vegetation.rosette_models import _unit
from three_dgeo_tiles.vegetation.sea_models import _bole

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"
SRC = "three_dgeo_tiles.vegetation.malaysia_models"


def _buttresses(b: Builder, rng: np.random.Generator, r: float, n: int, height: float,
                cap: float, reach: Callable[[float], float], thick: tuple[float, float],
                root_len: tuple[float, float], round_top: float, concave: float,
                sinuous: float) -> list[float]:  # fmt: skip
    """``n`` buttresses round a trunk of radius ``r``, each ``height`` x 0.85-1.15 tall
    (at most ``cap``) and reaching ``reach(its height)``; returns their heights."""
    az0 = rng.uniform(0, 2 * math.pi)
    heights = []
    for k in range(n):
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n
        hk = min(cap, height * rng.uniform(0.85, 1.15))
        heights.append(hk)
        buttress(b, rng, az, r, hk, reach(hk), rng.uniform(*thick), rng.uniform(*root_len),
                 rng.uniform(0.2, 0.3), round_top, sinuous=sinuous,
                 concave=concave)  # fmt: skip
    return heights


# --- meranti and seraya ------------------------------------------------------------------


def _shorea(seed: int, seraya: bool = False) -> tuple[Model, dict[str, Any]]:
    """The lowland red meranti (or with ``seraya`` the hill seraya) and the numbers the
    tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    if seraya:
        h = draw(rng, 52.0, 8.0, 40.0, 70.0)
        r = draw(rng, 1.3, 0.4, 0.7, 2.2) / 2
        bole = draw(rng, 23.0, 5.0)
        b_h = draw(rng, 1.8, 0.5)
        crown_r = draw(rng, 24.0, 6.0) * h / 52.0 / 2
    else:
        h = draw(rng, 50.0, 7.0, 40.0, 65.0)
        r = draw(rng, 1.2, 0.35, 0.7, 2.0) / 2
        bole = draw(rng, 26.0, 6.0)
        b_h = draw(rng, 2.2, 0.8, None, 4.0)
        crown_r = draw(rng, 24.0, 6.0) * h / 50.0 / 2
    bole = float(np.clip(bole, 0.47 * h, 0.63 * h))  # crown 45 ± 8% of the height deep
    depth = h - bole
    n_b = int(np.clip(round(rng.normal(5.0, 1.0)), 4, 7))
    n_limbs = int(rng.integers(3, 6))
    heights = _buttresses(b, rng, r, n_b, b_h, 4.0, lambda hk: hk * rng.uniform(0.85, 1.15),
                          (0.45, 0.65), (0.4, 1.0), 0.35, 1.4, 0.1)  # fmt: skip
    top_r = _bole(b, r, bole, rng.uniform(0.88, 0.95), 0.12)
    y_edge = bole + 0.3 * depth
    fit = crown_r / 1.17  # the clumps' outer edges, not their centres, span the crown

    def dome(rr: float) -> float:  # hemispherical
        q = min(1.0, rr / fit)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.5)

    _, deps, forks = cap_crown(
        b, rng, UP * (bole - top_r * 0.2), n_limbs, (40.0, 60.0), fit, dome,
        top_r * rng.uniform(0.5, 0.6), (6, 9) if seraya else (5, 8),
        (fit * 0.26, fit * 0.32), 0.75, 4, bare=0.5, layer=depth * 0.25,
        layer_share=0.35, climb=(0.3, 0.5), limb_taper=0.8, taper=0.75, gnarl=0.04,
        gap=0.0 if seraya else 0.1,
    )  # fmt: skip
    name = "seraya_hill" if seraya else "meranti_red_lowland"
    m = b.model(name, f"{SRC}.{name}(seed={seed})")
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole,
                             "crown_r": crown_r, "depth": depth, "buttresses": float(n_b),
                             "buttress_h": max(heights), "buttress_h_min": min(heights),
                             "limbs": float(n_limbs), "limb_el_min": min(deps),
                             "limb_el_max": max(deps), "forks_max": float(max(forks))}  # fmt: skip
    return m, facts


def meranti_red_lowland(seed: int = 472) -> Model:
    """Lowland red meranti (*Shorea leprosula*, *S. parvifolia*): a long, cylindrical bole
    on stout buttresses as wide as tall, under a diffuse cauliflower dome of rounded
    sub-domes on a few large ascending limbs."""
    return _shorea(seed)[0]


def seraya_hill(seed: int = 485) -> Model:
    """Hill seraya (*Shorea curtisii*): the meranti's form, a little shorter in the bole
    and denser in the crown; its sea-green crown colour is a leaf-texture matter."""
    return _shorea(seed, seraya=True)[0]


# --- kapur -------------------------------------------------------------------------------


def _subcrown(b: Builder, rng: np.random.Generator, c: F, sr: float) -> None:
    """A subcrownlet: a dense bunch of foliage lobes (twig bunches) about ``c``, all inside
    the sphere of radius ``sr`` and filling it out to its surface: a central lobe, a ring
    of six satellites round it (0-20 degrees up), three more at 50 degrees up, one on top
    and one under it."""
    r0 = 0.62 * sr
    lobe(b, c, (r0, r0 * 0.8, r0), 8, 4, LEAF)
    a0 = rng.uniform(0, 2 * math.pi)
    ring = [out(a0 + 2 * math.pi * (k + rng.uniform(-0.1, 0.1)) / 6)
            + UP * math.tan(math.radians(rng.uniform(0.0, 20.0))) for k in range(6)]  # fmt: skip
    upper = [out(a0 + 2 * math.pi * (k + 0.5) / 3) * 0.64 + UP * 0.77 for k in range(3)]
    for d in [*ring, *upper, UP, -UP * 0.6 + out(a0) * 0.3]:
        rho = sr * rng.uniform(0.38, 0.45)
        lobe(b, c + _unit(d) * (sr - rho), (rho, rho * 0.8, rho), 8, 4, LEAF)


def _limbs(b: Builder, rng: np.random.Generator, base: F, groups: list[list[F]],
           els: tuple[float, float], limb_r: float, reach_cap: float, rise: tuple[float, float],
           gnarl: float, sides: int = 9) -> tuple[list[float], list[int]]:  # fmt: skip
    """One limb from ``base`` per group of foliage targets: it leaves at ``els`` degrees
    above horizontal towards the group's azimuth, runs along that line to a first fork
    ``rise`` of the way up to the group's lowest target (at most ``reach_cap`` out), kinked
    by up to ``gnarl`` of its length (twisted; 0 is straight), then forks to every target
    (``nzforest_models._grow``). Returns the departure angles and each twig's fork depth."""
    deps: list[float] = []
    segs: list[Segment] = []
    forks: list[int] = []
    for targets in groups:
        g_c = np.mean(targets, axis=0)
        o = out(math.atan2(g_c[2], g_c[0]) + rng.uniform(-0.15, 0.15))
        el = rng.uniform(*els)
        deps.append(el)
        t_el = math.tan(math.radians(el))
        y_lo = float(min(t[1] for t in targets))
        up = max(1.0, (y_lo - base[1]) * rng.uniform(*rise))
        reach = min(up / t_el, reach_cap)
        fork = base + o * reach + UP * reach * t_el
        path = curve(base, (base + fork) / 2, fork, 7)
        if gnarl:
            ln = _arc(path)
            for j in range(1, 6):
                path[j] += rng.normal(0.0, gnarl * ln / 2, 3) * math.sin(math.pi * j / 6)
        r1 = limb_r * 0.75
        b.tube(BARK, path, np.linspace(limb_r, r1, 7), sides, v_scale=0.5)
        segs.append((path, limb_r, r1))
        _grow(b, rng, fork, _unit(fork - path[-2]), targets, r1, 0.72, segs, forks, 1)
    return deps, forks


def _by_azimuth(rng: np.random.Generator, pts: list[F], n: int) -> list[list[F]]:
    """``pts`` in azimuth order (from a random start), split into ``n`` runs."""
    order = sorted(pts, key=lambda p: math.atan2(p[2], p[0]))
    k0 = int(rng.integers(0, len(order)))
    order = order[k0:] + order[:k0]
    return [[order[j] for j in run] for run in np.array_split(np.arange(len(order)), n)]


def _kapur(seed: int) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 52.0, 7.0, 40.0, 67.0)
    r = draw(rng, 1.2, 0.35, 0.7, 2.0) / 2
    bole = float(np.clip(draw(rng, 30.0, 5.0), 0.52 * h, 0.68 * h))  # crown 40 ± 8% deep
    depth = h - bole
    crown_r = float(np.clip(draw(rng, 20.0, 5.0) * h / 52.0, 15.0, 25.0)) / 2  # 20 ± 5 m
    n_b = int(np.clip(round(rng.normal(5.0, 0.8)), 4, 6))
    b_h = draw(rng, 3.0, 1.0, None, 5.0)
    reach = draw(rng, 2.2, 0.8)
    n_limbs = int(rng.integers(3, 6))
    n_sub = int(rng.integers(14, 21))
    heights = _buttresses(b, rng, r, n_b, b_h, 5.0, lambda hk: reach * rng.uniform(0.85, 1.15),
                          (0.22, 0.32), (1.0, 2.0), 0.2, 1.15, 0.15)  # fmt: skip
    top_r = _bole(b, r, bole, rng.uniform(0.9, 0.96), 0.1)
    # the subcrownlets, inside a tall dome (an ellipsoid ``crown_r`` across, widest half-way
    # up the crown), each clear of every other by its own gap (half-gaps 0.25-0.75 m, so
    # 0.5-1.5 m between two): the apex one first, then a ring at the widest level (so the
    # crown spans its width), then each next one set just its gap away from one already
    # placed (so they pack as a cluster), kept if it lies in the dome's outer part
    yc = bole + 0.5 * depth
    ax_v = h - yc
    subs: list[tuple[F, float, float]] = []  # centre, radius, half the gap it keeps

    def size(late: int = 0) -> float:  # 3-6 m across; 3-4 m, then 3 m, as the dome fills
        return float(rng.uniform(1.5, (3.0, 2.0, 1.55)[late]))

    def fits(c: F, sr: float, g: float) -> bool:
        return all(float(vm.norm(c - p)) >= sr + rp + g + gp for p, rp, gp in subs)

    sr = size()
    subs.append((np.array([0.0, h - sr, 0.0]), sr, rng.uniform(0.25, 0.5)))
    ring = int(min(max(3, n_sub // 2), 2 * math.pi * max(crown_r - 2.25, 1.0) // 5.5))
    a0 = rng.uniform(0, 2 * math.pi)
    for k in range(ring):
        sr, g = size(), rng.uniform(0.25, 0.5)
        c = out(a0 + 2 * math.pi * (k + rng.uniform(-0.08, 0.08)) / ring) * max(crown_r - sr, 0.5)
        c = c + UP * (yc + rng.uniform(-0.1, 0.1) * ax_v)
        if len(subs) < n_sub and fits(c, sr, g):
            subs.append((c, sr, g))
    tries = 0
    while len(subs) < n_sub and tries < 10000:
        tries += 1
        sr = size((tries > 3000) + (tries > 6000))
        g = rng.uniform(0.25, 0.5) if tries <= 6000 else 0.25
        q, rq, gq = subs[int(rng.integers(0, len(subs)))]
        c = q + _unit(rng.normal(0.0, 1.0, 3)) * (sr + rq + g + gq + 0.02)
        e = math.hypot(math.hypot(c[0], c[2]) / max(crown_r - sr, 0.5), (c[1] - yc) / (ax_v - sr))
        if 0.2 <= e <= 1.0 and c[1] - sr >= bole + 0.1 * depth and fits(c, sr, g):
            subs.append((c, sr, g))
    # the limbs: the subcrownlets in azimuth order, split into ``n_limbs`` runs, the apex
    # one with one of them; twig ends a little under each subcrownlet's centre
    groups = _by_azimuth(rng, [c - UP * s_ * 0.3 for c, s_, _ in subs[1:]], n_limbs)
    groups[int(rng.integers(0, n_limbs))].append(subs[0][0] - UP * subs[0][1] * 0.3)
    deps, _ = _limbs(b, rng, UP * (bole - top_r * 0.2), groups, (50.0, 70.0),
                     top_r * rng.uniform(0.45, 0.55), crown_r * 0.45, (0.4, 0.6), 0.12)  # fmt: skip
    for c, sr_k, _ in subs:
        _subcrown(b, rng, c, sr_k)
    m = b.model("kapur", f"{SRC}.kapur(seed={seed})")
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole,
                             "crown_r": crown_r, "depth": depth, "buttresses": float(n_b),
                             "buttress_h": max(heights), "reach": reach,
                             "limbs": float(n_limbs), "limb_el_min": min(deps),
                             "limb_el_max": max(deps),
                             "subcrowns": [(c, s_) for c, s_, _ in subs],
                             "subcrowns_drawn": len(subs), "subcrowns_asked": n_sub}  # fmt: skip
    return m, facts


def kapur(seed: int = 492) -> Model:
    """Kapur (*Dryobalanops aromatica*): the longest bare column, on thin plank buttresses,
    under a tall crown of a few twisted limbs broken up into separate subcrownlets with
    gaps between them."""
    return _kapur(seed)[0]


# --- chengal -----------------------------------------------------------------------------


def _chengal(seed: int) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 48.0, 7.0, 35.0, 65.0)
    r = draw(rng, 0.9, 0.3, 0.6, 1.5) / 2
    bole = float(np.clip(draw(rng, 26.0, 6.0), 0.52 * h, 0.68 * h))
    depth = h - bole
    crown_r = draw(rng, 18.0, 5.0) * h / 48.0 / 2
    n_b = int(np.clip(round(rng.normal(5.0, 1.0)), 4, 7))
    b_h = draw(rng, 2.5, 1.0)
    reach = draw(rng, 1.8, 0.7)
    n_limbs = int(rng.integers(8, 15))
    heights = _buttresses(b, rng, r, n_b, b_h, 4.0, lambda hk: reach * rng.uniform(0.85, 1.15),
                          (0.4, 0.55), (0.6, 1.4), 0.3, 1.5, 0.1)  # fmt: skip
    top_r = _bole(b, r, bole, rng.uniform(0.85, 0.93), 0.12)
    # the crown: an ellipsoid ``crown_r`` across from just under the bole's top to the
    # tree's top (40 ± 8% of the height deep), so its lower foliage hangs down to the crown
    # base (the bole's top) and hides the limbs' bases from the side (the shape and fill
    # are judgements: no source describes the crown)
    cr = 0.22 * crown_r  # foliage clump (half-width; its lobes reach about 1.6 x that)
    y_base = bole - 1.0  # the lowest foliage wraps the bole's top and the limbs' bases
    yc, ax_v = (y_base + h) / 2, (h - y_base) / 2
    rr0 = crown_r - 1.5 * cr

    def shell(th: float, ph: float, inset: float) -> F:  # th from the top, 0-pi
        vv = ax_v - (1.2 if th < math.pi / 2 else 0.6) * cr
        p: F = np.array([math.sin(th) * math.cos(ph) * rr0 * inset,
                         yc + math.cos(th) * vv * inset,
                         math.sin(th) * math.sin(ph) * rr0 * inset])  # fmt: skip
        return p

    # clump centres spread evenly over the crown's shell (dart throwing, at least 1.4 x a
    # clump's half-width apart, up to 15% inside it)
    clumps: list[F] = [shell(0.0, 0.0, 1.0)]
    for _ in range(3000):
        th = math.acos(rng.uniform(-1.0, 1.0))
        p = shell(th, rng.uniform(0, 2 * math.pi), rng.uniform(0.85, 1.0))
        if all(float(vm.norm(p - q)) >= 1.25 * cr for q in clumps):
            clumps.append(p)
    groups = _by_azimuth(rng, [q for q in clumps if math.hypot(q[0], q[2]) > 0.3 * crown_r],
                         n_limbs)  # fmt: skip
    for q in clumps:  # the clumps over the bole go with the nearest limb's run
        if math.hypot(q[0], q[2]) <= 0.3 * crown_r:
            az = math.atan2(q[2], q[0])
            k = min(range(n_limbs), key=lambda i: abs(math.remainder(
                az - math.atan2(*np.mean(groups[i], axis=0)[[2, 0]]), 2 * math.pi)))  # fmt: skip
            groups[k].append(q)
    # the limbs: straight, from the bole's top at 40-65 degrees from vertical towards their
    # run of clumps, out to three quarters of the way to the crown's surface; straight
    # branchlets from the limb's outer part to each clump
    base = UP * (bole - top_r * 0.2)
    limb_r = top_r * rng.uniform(0.28, 0.36)
    deps: list[float] = []
    limbs: list[F] = []
    s_all = np.linspace(0.0, 3.0 * max(crown_r, ax_v), 400)
    for grp in groups:
        g_c = np.mean(grp, axis=0)
        o = out(math.atan2(g_c[2], g_c[0]) + rng.uniform(-0.1, 0.1))
        el = rng.uniform(25.0, 50.0)
        deps.append(el)
        d = o * math.cos(math.radians(el)) + UP * math.sin(math.radians(el))
        e = np.hypot(s_all * math.cos(math.radians(el)) / crown_r,
                     (base[1] + s_all * math.sin(math.radians(el)) - yc) / ax_v)  # fmt: skip
        inside = np.flatnonzero(e <= 0.75)
        ln = float(s_all[inside[-1]] if len(inside) else s_all[int(np.argmin(e))])
        path = np.array([base + d * ln * t for t in (0.0, 0.35, 0.7, 1.0)])
        b.tube(BARK, path, np.linspace(limb_r, limb_r * 0.45, 4), 7, v_scale=0.5)
        limbs.append(path)
        for q in grp:
            t = float(np.clip(vm.dot(q - base, d) / ln, 0.4, 1.0))
            p0 = base + d * ln * t
            r0 = max(0.03, limb_r * (1.0 - 0.55 * t) * 0.5)
            b.tube(BARK, np.array([p0, q]), [r0, 0.03], 5, v_scale=0.5)
    for q in clumps:
        clump(b, rng, q, cr * rng.uniform(0.9, 1.1), 0.75, 3, LEAF)
    m = b.model("chengal", f"{SRC}.chengal(seed={seed})")
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole,
                             "crown_r": crown_r, "depth": depth, "buttresses": float(n_b),
                             "buttress_h": max(heights), "reach": reach,
                             "limbs": float(n_limbs), "limb_el_min": min(deps),
                             "limb_el_max": max(deps), "clumps": len(clumps),
                             "crown_base": bole, "limb_paths": limbs}  # fmt: skip
    return m, facts


def chengal(seed: int = 509) -> Model:
    """Chengal (*Neobalanocarpus heimii*): a long, straight bole on tall, stout buttresses
    under an even, dense, rounded crown of many straight radiating branches (the crown
    inferred from the genus's affinity with *Hopea*)."""
    return _chengal(seed)[0]


# --- hopea -------------------------------------------------------------------------------


def _hopea(seed: int) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 24.0, 5.0, 15.0, 35.0)
    r = draw(rng, 0.45, 0.15) / 2
    bole = float(np.clip(draw(rng, 8.0, 4.0), 4.0, 0.5 * h))
    crown_w = h * draw(rng, 0.35, 0.08)
    bent = bool(rng.uniform() < 0.5)
    off = h * rng.uniform(0.02, 0.05) if bent else 0.0
    o_b = out(rng.uniform(0, 2 * math.pi))

    def axis(y: float) -> F:
        a: F = UP * y + o_b * off * (y / h) ** 1.5
        return a

    def rad(y: float) -> float:  # a strong taper to the leader's tip
        return max(0.03, r * (1.0 - 0.85 * y / h) * (1.0 + 0.25 * math.exp(-y / 0.6)))

    ys = np.r_[np.linspace(0.0, 1.5, 3), np.linspace(2.5, h - 0.4, 9)]
    b.tube(BARK, np.array([axis(float(y)) for y in ys]), [rad(float(y)) for y in ys], 8,
           v_scale=0.5)  # fmt: skip
    # the base: thin flying buttresses arching out to the ground, stilt roots between
    n_fb = int(rng.integers(4, 7))
    n_st = int(rng.integers(0, 5))
    az0 = rng.uniform(0, 2 * math.pi)
    fly = []
    for k in range(n_fb):
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.15, 0.15)) / n_fb
        hk = min(2.0, draw(rng, 1.5, 0.5))
        rk = draw(rng, 1.0, 0.4)
        o, side = out(az), np.cross(out(az), UP)
        t, dh0 = rng.uniform(0.06, 0.1), rng.uniform(0.25, 0.4)
        rows = []
        for u in np.linspace(0.0, 1.0, 10):
            s = 0.6 * r + (0.4 * r + rk) * u
            dh = dh0 * (1.0 - 0.4 * u)
            yc = dh / 2 + (hk - dh / 2) * (1.0 - u**1.6) ** 0.8  # a convex arch, open below
            c = o * s + UP * yc
            rows.append([c + side * (t / 2) * math.cos(a) + UP * (dh / 2) * math.sin(a)
                         for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)])  # fmt: skip
        loft(b, BARK, np.array(rows), v_scale=0.3)
        fly.append((az, hk, rk, dh0))
    stilts = []
    for k in range(n_st):
        az = az0 + 2 * math.pi * (k + 0.5 + rng.uniform(-0.1, 0.1)) / n_fb
        hs = rng.uniform(0.5, 1.5)
        rs = rng.uniform(0.025, 0.05)
        land = hs * rng.uniform(0.8, 1.6)
        o = out(az)
        foot = rs * 0.8  # resting on the ground
        path = np.array([o * (r * 0.85 + land * u)
                         + UP * (foot + (hs - foot) * (1.0 - u**1.8) ** 0.7)
                         for u in np.linspace(0.0, 1.0, 7)])  # fmt: skip
        b.tube(BARK, path, np.linspace(rs, foot, 7), 5, v_scale=0.5)
        stilts.append((az, hs, rs, land))
    # the crown: tiers of slender, near-horizontal branches with drooping tips
    tiers = []
    y = bole
    k_t = 0
    while y < h - 1.2:
        n = int(rng.integers(3, 6))
        az_t = rng.uniform(0, 2 * math.pi)
        q = (h - y) / (h - bole)
        reach_t = crown_w / 2 * q**0.9
        for j in range(n):
            az = az_t + 2 * math.pi * (j + rng.uniform(-0.2, 0.2)) / n
            o = out(az)
            ln = max(0.6, reach_t * 0.8 * rng.uniform(0.85, 1.05))
            el = math.radians(rng.uniform(0.0, 15.0))
            droop = ln * rng.uniform(0.15, 0.3)
            p0 = axis(y) + o * rad(y) * 0.8
            tip = p0 + o * ln + UP * (ln * math.sin(el) * 0.5 - droop)
            path = curve(p0, p0 + (o * math.cos(el) + UP * math.sin(el)) * ln * 0.6, tip, 5)
            b.tube(BARK, path, np.linspace(max(0.025, rad(y) * 0.35), 0.015, 5), 5,
                   v_scale=0.5)  # fmt: skip
            rho = max(0.3, reach_t * 0.27) * rng.uniform(0.85, 1.1)
            for tt in (0.55, 0.8, 1.0) if ln > 1.2 else (0.7, 1.0):
                i = tt * (len(path) - 1)
                m_ = min(int(i), len(path) - 2)
                p = path[m_] + (path[m_ + 1] - path[m_]) * (i - m_)
                lobe(b, p - UP * rho * 0.15, (rho, rho * 0.35, rho * 0.9), 6, 3, LEAF)
            tiers.append((y, float(tip[1]), ln))
        k_t += 1
        y += rng.uniform(1.0, 2.0)
    lobe(b, axis(h - 0.7), (0.45, 0.8, 0.45), 6, 3, LEAF)  # the leader's tuft
    m = b.model("hopea_subcanopy", f"{SRC}.hopea_subcanopy(seed={seed})")
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole,
                             "crown_w": crown_w, "bent": bent, "lean": off,
                             "lean_dir": o_b, "flying": fly, "stilts": stilts,
                             "tiers": k_t, "branches": tiers}  # fmt: skip
    return m, facts


def hopea_subcanopy(seed: int = 526) -> Model:
    """Merawan (*Hopea nervosa*), subcanopy: a small, tapering, often bent bole on thin
    flying buttresses and stilt roots, under a narrow conical crown of near-horizontal
    tiers with drooping tips on a persistent leader."""
    return _hopea(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "meranti_red_lowland": meranti_red_lowland,
    "seraya_hill": seraya_hill,
    "kapur": kapur,
    "chengal": chengal,
    "hopea_subcanopy": hopea_subcanopy,
}
