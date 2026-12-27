# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated iconic conifers for the tree library: the Great Basin bristlecone pine (the
ancient strip-bark tree and a younger whole-bark tree) and the Montezuma cypress, drawn
after the M12 agent's sourced form report (``Forms_iconic/conifers.md``, 25 Dec 2026;
sources there: Brunstein 2006, Schulman 1958, LaMarche 1969, Earle's Gymnosperm Database
(quoting Kral 1993 and Van Pelt 2001), NPS Great Basin, Rodríguez-Trejo & Vázquez Soto
(R-T & VS), Dorado 1996 and NC State Extension, as that report gives them). Each generator
draws its tree's numbers per seed, uniformly within the report's proposed value ± range
(clipped to its range where it gives one).

- ``bristlecone_strip``: *Pinus longaeva*, the ancient strip-bark tree (the iconic form):
  - 7 ± 3 m tall (2-12 m; Schulman 1958 "trunks, 10 to 30 feet high"), the crown 6 ± 3 m
    across (the report's estimate; at least 2 m and at most 1.3 x the height, a
    judgement), lopsided: longer on the leeward side (Brunstein 2006: windward branches
    shorter; the report's "flag-shaped");
  - a short trunk flattened into a slab (Brunstein 2006: 34 of 45 old trees "slab"),
    its cross-section 2 ± 0.5 : 1 and its long diameter 1.2 ± 0.6 m (both the report's
    estimates; at least 0.4 m and at most 0.3 m + 0.22 x the height, a judgement so a
    short tree is not all trunk), twisted counter-clockwise by 40-120 degrees up its
    length (Brunstein "counterclockwise spiral grain"; the amount a judgement) and
    leaning downslope 5-20 degrees (the report's estimate; Brunstein "lean downslope");
  - mostly bare, polished dead wood (Schulman 1958 "Erosion has polished the dead
    wood"), drawn in the new ``deadwood_pinus``: the pale grey generated bark texture
    tinted honey (the colour is the report's estimate);
  - one strip of living bark (``bark_pine``) covering 10 ± 5 % of the circumference
    (5-25 %; Brunstein: "usually only one bark strip covering as little as 5-10
    percent"), on the upslope side (Brunstein: 26 of 33 trees; the tree leans the other
    way), running from the ground up the twisted trunk to the 1-2 living limbs
    (Brunstein "usually only one or two living limbs"); in 15 % of trees a second strip
    on another side (Brunstein: 8 of 39 trees had 2 or 3), which then feeds the second
    limb. The lowest living limb leaves 2 ± 1 m up (Brunstein: average attachment 6 ft,
    range 1-16 ft);
  - a dead, erosion-sculpted pith spike at the top in every tree (Brunstein 2006), drawn
    as a kinked, tapering dead-wood spire from the trunk's top. In 14 of 22 trees the
    living branches are taller than the spike, from 10 ft above to 15 ft below it
    (Brunstein): drawn the same way per seed, the live top 0-3 m (at most 0.25 x the
    height) above the spike in 14 of 22 trees, else 0-4.6 m (at most 0.35 x) below it;
  - live foliage only on the living limbs: each sweeps out to the leeward side (at
    least 0.45 x as far out as it rises, clear of the spike; judgements) into one
    compact live crown, an ellipsoid 0.2 x the height tall (0.6-2 m) and up to 0.45 x
    the crown's radius wide (judgements; the second limb's smaller), filled by 3-4
    branches of 5-8 short, contorted shoots each, every shoot ending in a dense
    "bottlebrush" tuft of needles over its last 0.3-1 m (Earle "long bottlebrushes";
    the length the report's estimate): three crossed ``leaves_needle`` cards a tuft,
    curving up (Kral "upcurved" needles). The rest of the crown is 4-7 bare, contorted
    dead snags from the spike (Schulman's "eagle's aerie"; the count a judgement), a
    third of them broken short, all under the spike's top, so the live foliage is about
    30 ± 15 % of the crown outline (the report's estimate: no source measures it; the
    drawn trees' median is about 30 %).
- ``bristlecone_young``: the younger, whole-bark tree on a sheltered slope (under about
  500 years, the report: whole bark, conical then rounded crown, no dead spike):
  - 10 ± 3 m tall (4-16 m); a round trunk 0.13-0.41 m across (Brunstein 2006, Table 3:
    5-16 in at 80-500 years), thicker on taller trees (a judgement), with red-brown
    ``bark_pine`` (Kral "red-brown, fissured");
  - a crown 0.45-0.6 x the height across from 8-20 % of the height up (both judgements:
    no source gives young crown sizes), conical on some trees and rounded or somewhat
    flat on top on others (Brunstein: mature trees without dieback "have lost apical
    dominance ... rounded or somewhat flat on top"), drawn per seed as a blend between
    the two;
  - short, contorted, pendent branches (Earle "contorted, pendent") that dip and turn up
    at their tips, 2-3 at a time every 0.28-0.48 m up the trunk, each with 1-3 side
    shoots (judgements); the needles (15-35 mm, persisting 10-43 years; Kral) packed as
    "long bottlebrushes" (Earle) along the outer 50-65 % of each branch and 80 % of each
    side shoot: short tufts 0.22-0.28 m long end to end, each three narrow crossed
    ``leaves_needle`` cards 0.12-0.17 m across hugging the shoot (the card size a
    judgement: wider than the needles so the brush still reads at tree scale).
- ``montezuma_cypress``: *Taxodium mucronatum*, the typical riverside tree (not the Árbol
  del Tule, which the report treats as a one-off landmark):
  - 22 ± 7 m tall (10-38 m; Dorado 1996 "10-30 m tall", Earle to 37.8 m), its crown
    0.8 ± 0.25 x the height across (the report's estimate for old open-grown trees, from
    the Tule and La Huerta trees);
  - DBH 1.5 ± 0.8 m (0.5-5 m; the typical value the report's estimate, the range R-T &
    VS), scaled by the height over 22 m (between 0.6 and 1.4 x; a judgement so a 10 m
    tree is not 2 m thick);
  - "it often divides into two or three trunks, giving the impression of several trees
    joined at the base" (R-T & VS): 30 % of trees split into 2-3 stems below 3 m (the
    report's estimate from "con frecuencia"), the stems diverging at 12-25 degrees from
    vertical (a judgement);
  - the base fluted into 4-8 rounded lobes reaching 1-3 m up the trunk (the report's
    estimate; Earle "highly buttressed" for the Tule tree, FEIS "convoluted"; on a
    split tree they fade out by the split, where the joined base ends), flaring out at
    the foot; no knees (Earle "knees are rare");
  - red-brown bark that tears into long strips (R-T & VS): ``bark_pine``, the red-brown
    pine bark photo;
  - a broad dome on a few large spreading limbs (R-T & VS "[copa] amplia"; NC State "a
    broad crown of spreading branches with drooping twigs"): 3-5 limbs (2-3 a stem on
    a split tree) at 20-45 degrees above horizontal from a clear trunk 18-30 % of the
    height, on a split tree at least 2.5 m above the split (judgements),
    forking to clouds of fine ``leaves_needle`` cards (linear leaves 10-22 mm, R-T & VS);
  - pendulous branchlets (R-T & VS "ramillas ... colgantes"): from the outer and lower
    part of every foliage cloud, 6-11 curtains of hanging cards 0.5-2 m deep (the
    report's estimate; only the 10-15 cm branchlet length is sourced; the count a
    judgement).
  The semi-evergreen dry-season thinning is a phenology matter, not geometry.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``):
``bark_pine`` (living bark), ``leaves_needle`` (all foliage) and the new
``deadwood_pinus`` (:data:`MATERIALS`; the bristlecone's dead wood). Bark is built with
``Builder.tube`` and, for the slab trunk, the fluted base and the bark strip,
:func:`emergent_models.loft`. No new textures.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import curve, draw, loft, out, raw_top
from three_dgeo_tiles.vegetation.nzforest_models import cap_crown
from three_dgeo_tiles.vegetation.rosette_models import _unit
from three_dgeo_tiles.vegetation.tiered_models import card

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark_pine"
DEAD = "deadwood_pinus"
NEEDLE = "leaves_needle"

#: Materials these models add (merged into ``instancing.MATERIALS`` at registration): the
#: bristlecone's polished dead wood, the pale grey generated bark texture tinted honey (as
#: ``fruit_kigelia`` tints ``bark.png``; a tint can only darken, so the palest bark
#: texture is the base; the colour is the report's estimate, "silver-grey to honey").
MATERIALS: dict[str, dict[str, Any]] = {
    DEAD: {"texture": "bark_ocotillo.png", "alpha": False, "color": [1.0, 0.95, 0.84, 1.0]},
}


def _rotate(v: F, axis: F, angle: float) -> F:
    """``v`` turned ``angle`` radians about the unit ``axis`` (Rodrigues)."""
    c, s = math.cos(angle), math.sin(angle)
    r: F = v * c + np.cross(axis, v) * s + axis * vm.dot(axis, v) * (1 - c)
    return r


def _perp(d: F) -> F:
    """A unit vector at right angles to the unit ``d``."""
    return _unit(np.cross(d, UP) if abs(vm.dot(d, UP)) < 0.95 else np.cross(d, out(0.3)))


def _gnarled(rng: np.random.Generator, p0: F, d: F, length: float, rise: float, kink: float,
             n: int = 5) -> F:  # fmt: skip
    """A contorted shoot from ``p0`` along ``d``: bending up by ``rise`` of its length at
    the tip, each inner point kinked sideways by up to ``kink`` of the length."""
    ts = np.linspace(0.0, 1.0, n)
    path = np.array([p0 + d * length * t + UP * rise * length * t * t for t in ts])
    for j in range(1, n):
        path[j] += rng.normal(0.0, kink * length / 2, 3) * math.sin(math.pi * j / n)
    return path


def _brush(b: Builder, rng: np.random.Generator, path: F, length: float, width: float) -> None:
    """A bottlebrush tuft over the last ``length`` metres of the shoot ``path``: three
    needle cards crossed at 60 degrees round the shoot's end, curving up a little."""
    tip = path[-1]
    d = _unit(path[-1] - path[-2])
    d = _unit(d + UP * 0.25)  # "upcurved"
    base = tip - d * length * 0.85
    s = _perp(d)
    roll = rng.uniform(0.0, math.pi)
    for k in range(3):
        across = _rotate(s, d, roll + k * math.pi / 3)
        card(b, NEEDLE, base, d, across, length, width)


def _sleeve(b: Builder, rng: np.random.Generator, path: F, outer: float, step: float,
            width: float) -> int:  # fmt: skip
    """Bottlebrush foliage hugging the outer ``outer`` share of the shoot ``path``: short
    tufts ``step`` long, end to end along the shoot, each three narrow needle cards
    crossed round it (the needles stand out about ``width / 2`` all round). Returns the
    number of tufts."""
    seg = vm.norm(np.diff(path, axis=0), axis=1)
    arc = np.r_[0.0, np.cumsum(seg)]
    total = float(arc[-1])
    s0 = total * (1.0 - outer)
    n = max(1, round((total - s0) / step))
    ds = (total - s0) / n
    roll = rng.uniform(0.0, math.pi)
    for i in range(n):
        a, c = s0 + i * ds, s0 + (i + 1) * ds
        pa = np.array([np.interp(a, arc, path[:, k]) for k in range(3)])
        pc = np.array([np.interp(c, arc, path[:, k]) for k in range(3)])
        d = _unit(pc - pa)
        s = _perp(d)
        roll += 0.5
        for k in range(3):
            across = _rotate(s, d, roll + k * math.pi / 3)
            card(b, NEEDLE, pa - d * ds * 0.1, d, across, ds * 1.2, width)
    return n


def _live_limb(b: Builder, rng: np.random.Generator, p: F, centre: F, radii: tuple[float, float],
               r: float, tips: list[F]) -> None:  # fmt: skip
    """A living limb from ``p`` on the bark strip: a thick, contorted limb out to
    ``centre``, then 3-4 branches into the live crown about it (an ellipsoid with
    horizontal and vertical radii ``radii``), each forking into short shoots that end
    in bottlebrush tufts spread through it."""
    rx, ry = radii
    d0 = _unit(centre - p)
    ln = float(vm.norm(centre - p))
    path = _gnarled(rng, p, _unit(d0 - UP * 0.25), ln, 0.35, 0.1, 6)
    path[-1] = centre
    b.tube(BARK, path, np.linspace(r, r * 0.6, len(path)), 7, v_scale=0.5)
    n_br = int(rng.integers(3, 5))
    az0 = rng.uniform(0, 2 * math.pi)
    for i in range(n_br):
        az = az0 + 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n_br
        q = centre + out(az) * rx * rng.uniform(0.25, 0.45) + UP * ry * rng.uniform(-0.2, 0.35)
        br = curve(centre, (centre + q) / 2 + rng.normal(0.0, 0.1, 3), q, 4)
        b.tube(BARK, br, np.linspace(r * 0.5, r * 0.32, 4), 5, v_scale=0.5)
        for _ in range(int(rng.integers(5, 9))):
            # a shoot to a point in this branch's part of the crown, curving up
            a2 = az + rng.uniform(-1.0, 1.0)
            u = rng.uniform(0.45, 1.0)
            t = centre + out(a2) * rx * u + UP * ry * rng.uniform(-0.6, 0.85)
            sd = _unit(t - q)
            sl = float(vm.norm(t - q))
            sh = _gnarled(rng, q, sd, sl, 0.15, 0.12, 4)
            b.tube(BARK, sh, np.linspace(r * 0.3, 0.012, 4), 4, v_scale=0.5)
            _brush(b, rng, sh, min(1.0, max(0.3, sl * rng.uniform(0.6, 0.9))),
                   rng.uniform(0.3, 0.42))  # fmt: skip
            tips.append(sh[-1])


def _dead_snag(b: Builder, rng: np.random.Generator, p: F, d: F, r: float,
               length: float, fork: bool) -> F:  # fmt: skip
    """A bare, contorted dead branch from ``p``, forking once when ``fork``; returns its
    end."""
    path = _gnarled(rng, p, d, length, rng.uniform(-0.1, 0.3), 0.12)
    b.tube(DEAD, path, np.linspace(r, max(r * 0.3, 0.015), len(path)), 5, v_scale=0.5)
    if fork:
        q = path[2]
        cd = _unit(_rotate(d, _perp(d), rng.choice([-1.0, 1.0]) * rng.uniform(0.4, 0.8)))
        sub = _gnarled(rng, q, cd, length * rng.uniform(0.35, 0.55), 0.2, 0.2, 4)
        b.tube(DEAD, sub, np.linspace(r * 0.5, 0.012, len(sub)), 4, v_scale=0.5)
    end: F = path[-1]
    return end


# --- bristlecone pine, ancient strip-bark tree --------------------------------------------


def _slab_point(c: F, a: float, bb: float, theta: float, t: float) -> F:
    """The point at parameter ``t`` on the slab's elliptic section about ``c``: long
    semi-axis ``a`` at azimuth ``theta``, short ``bb``."""
    p: F = c + out(theta) * a * math.cos(t) + out(theta + math.pi / 2) * bb * math.sin(t)
    return p


def _bristlecone_strip(seed: int) -> tuple[Model, dict[str, Any]]:
    """The ancient strip-bark bristlecone and the numbers the tests check (metres,
    before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 7.0, 3.0, 2.0, 12.0)
    spread = min(max(draw(rng, 6.0, 3.0), 2.0), 1.3 * h)
    crown_r = spread / 2
    a0 = min(max(draw(rng, 1.2, 0.6), 0.4), 0.3 + 0.22 * h) / 2  # long semi-axis
    aspect = draw(rng, 2.0, 0.5)
    lean = math.radians(rng.uniform(5.0, 20.0))
    az_down = rng.uniform(0, 2 * math.pi)  # downslope: the tree leans this way
    az_lee = az_down + rng.uniform(-1.2, 1.2)  # the leeward side (judgement: near downslope)
    twist = math.radians(rng.uniform(40.0, 120.0))
    theta0 = rng.uniform(0, 2 * math.pi)
    share = draw(rng, 0.10, 0.05, 0.05, 0.25)
    n_strips = 2 if rng.uniform() < 0.15 else 1
    n_live = 2 if (n_strips == 2 or rng.uniform() < 0.5) else 1
    y_limb = min(draw(rng, 2.0, 1.0), 0.45 * h)
    live_above = rng.uniform() < 14 / 22
    gap = rng.uniform(0.0, min(3.0, 0.25 * h) if live_above else min(4.6, 0.35 * h))
    trunk_top = max(y_limb + 0.6, h * rng.uniform(0.3, 0.45))
    lean_v = out(az_down) * math.tan(lean)

    def centre(y: float) -> F:
        c: F = lean_v * y + UP * y
        return c

    def axes(y: float) -> tuple[float, float, float]:
        f = y / trunk_top
        a = a0 * (1.0 + 0.3 * math.exp(-y / 0.35)) * (1.0 - 0.4 * f)
        return a, a / aspect, theta0 + twist * f

    # the slab trunk: twisted elliptic rings, slightly eroded (fixed per-angle wobble)
    k = 16
    wob = 1.0 + 0.07 * np.sin(np.arange(k) * 2.4 + rng.uniform(0, 6)) * rng.uniform(0.5, 1.0)
    ys = np.r_[np.linspace(0.0, trunk_top, 8), trunk_top + 0.12]
    rows = []
    for i, y in enumerate(ys):
        a, bb, th = axes(min(y, trunk_top))
        s = 0.45 if i == len(ys) - 1 else 1.0  # a rounded-off top round the spike's foot
        c = centre(y)
        rows.append([_slab_point(c, a * s * wob[j], bb * s * wob[j], th, 2 * math.pi * j / k)
                     for j in range(k)])  # fmt: skip
    loft(b, DEAD, np.array(rows), v_scale=0.3)
    # the living strips: on the upslope side at the foot, turning with the twist
    t_up = None
    best = -2.0
    a, bb, th = axes(0.0)
    for j in range(64):
        t = 2 * math.pi * j / 64
        v = _unit(_slab_point(np.zeros(3), a, bb, th, t))
        if vm.dot(v, -out(az_down)) > best:
            best, t_up = vm.dot(v, -out(az_down)), t
    assert t_up is not None
    strip_ts = [t_up] + ([t_up + rng.uniform(1.6, 3.0)] if n_strips == 2 else [])
    half = math.pi * share  # half the strip's angular width
    limb_ys = [y_limb] + ([y_limb + rng.uniform(0.4, 1.5)] if n_live == 2 else [])
    limb_ys = [min(y, trunk_top - 0.3) for y in limb_ys]
    attach: list[tuple[F, F]] = []
    for si, tc in enumerate(strip_ts):
        top_y = max(limb_ys) if si == 0 else limb_ys[-1]
        srows = []
        for y in np.linspace(0.0, top_y + 0.25, 6):
            a, bb, th = axes(float(y))
            c = centre(float(y))
            ts = np.linspace(tc - half, tc + half, 4)
            outer = [_slab_point(c, a + 0.035, bb + 0.035, th, float(t)) for t in ts]
            inner = [_slab_point(c, a - 0.02, bb - 0.02, th, float(t)) for t in ts[::-1]]
            srows.append(outer + inner)
        loft(b, BARK, np.array(srows), v_scale=0.3)
    for li, y in enumerate(limb_ys):
        tc = strip_ts[min(li, len(strip_ts) - 1)]
        a, bb, th = axes(y)
        p = _slab_point(centre(y), a, bb, th, tc)
        o = _unit((p - centre(y)) * np.array([1.0, 0.0, 1.0]))
        attach.append((p, o))
    # the dead pith spike: from the trunk's top, kinked and tapering to a point
    a, bb, _ = axes(trunk_top)
    spike_base = centre(trunk_top - 0.2)
    # the live limbs: from the strip, out towards the leeward side and up
    tips: list[F] = []
    live_top_target = h if live_above else h - gap
    ry = min(max(0.2 * h, 0.6), 2.0)
    for li, (p, o) in enumerate(attach):
        # the live crown: out on the leeward side, its top at the live top
        rx = min(ry * rng.uniform(1.0, 1.5), 0.45 * crown_r) * (1.0 if li == 0 else 0.6)
        lee = _unit(o * 0.4 + out(az_lee) * 0.8)
        horiz = min(crown_r - rx * 0.6, rx * rng.uniform(1.0, 1.6)) if crown_r > rx else rx * 0.6
        cy = max(live_top_target - ry * (1.0 if li == 0 else 1.6), p[1] + 0.4)
        # a sweeping limb: out at least 0.45 x as far as it rises (a judgement)
        horiz = min(max(horiz, 0.5, 0.45 * (cy - p[1])), max(crown_r - rx * 0.5, 0.5))
        c = p + lee * horiz
        c[1] = cy
        # clear of the dead spike, which leans downslope over the trunk's top
        sx = lean_v * (trunk_top + 0.3)
        for _ in range(40):
            if float(np.hypot(c[0] - sx[0], c[2] - sx[2])) >= rx + 0.5:
                break
            c += lee * 0.15
        _live_limb(b, rng, p - o * 0.05, c, (rx, ry * (1.0 if li == 0 else 0.7)), 0.07 + 0.06 * a0,
                   tips)  # fmt: skip
    live_top = max(float(t[1]) for t in tips) + 0.3
    spike_y = live_top - gap if live_above else live_top + gap
    spike_y = max(spike_y, trunk_top + 0.8)
    n_sp = 6
    sp = np.array([spike_base + (UP * (spike_y - spike_base[1]) + lean_v * 0.5) * t
                   for t in np.linspace(0.0, 1.0, n_sp)])  # fmt: skip
    for j in range(1, n_sp - 1):
        sp[j] += rng.normal(0.0, 0.06 * (spike_y - trunk_top), 3) * np.array([1.0, 0.2, 1.0])
    b.tube(DEAD, sp, bb * 0.9 * (1.0 - np.linspace(0.0, 1.0, n_sp)) ** 0.7 + 0.02, 7,
           v_scale=0.4)  # fmt: skip
    # the dead snags: bare, contorted, longer on the leeward side
    n_dead = int(rng.integers(4, 8))
    for _ in range(n_dead):
        f = rng.uniform(0.15, 0.8)
        q = sp[0] + (sp[-1] - sp[0]) * f
        az = az_lee + rng.normal(0.0, 1.3)
        lee_w = 0.5 + 0.5 * math.cos(az - az_lee)  # 1 leeward, 0 windward
        length = crown_r * (0.35 + 0.6 * lee_w) * rng.uniform(0.6, 1.0)
        if rng.uniform() < 0.3:
            length *= 0.35  # broken off short
        # rising at most so far that the snag stays under the spike's top
        el_max = math.asin(min(1.0, max(-0.08, (sp[-1][1] - 0.8 - q[1]) / length - 0.35)))
        el = min(math.radians(rng.uniform(-5.0, 40.0)), el_max)
        d = out(az) * math.cos(el) + UP * math.sin(el)
        r = max(0.05, bb * (1.0 - f) * 0.4)
        _dead_snag(b, rng, q, d, r, length, rng.uniform() < 0.5)
    m = b.model(
        "bristlecone_strip", f"three_dgeo_tiles.vegetation.conifer2_models.strip(seed={seed})"
    )
    facts: dict[str, Any] = {
        "top": raw_top(b), "height": h, "crown_r": crown_r, "slab_long": 2 * a0,
        "aspect": aspect, "lean": math.degrees(lean), "share": share,
        "strips": float(n_strips), "live_limbs": float(n_live), "limb_y": y_limb,
        "spike_y": float(sp[-1][1]), "live_top": live_top, "live_above": live_above,
        "trunk_top": trunk_top, "az_down": az_down, "tips": float(len(tips)),
        "dead": float(n_dead),
    }  # fmt: skip
    return m, facts


def strip(seed: int = 403) -> Model:
    """Great Basin bristlecone pine (*Pinus longaeva*), the ancient strip-bark tree: a
    short, twisted, leaning slab trunk of polished dead wood with one living bark strip
    up to one or two living limbs of bottlebrush foliage, a dead pith spike and bare dead
    snags."""
    return _bristlecone_strip(seed)[0]


# --- bristlecone pine, younger whole-bark tree --------------------------------------------


def _young(seed: int) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 10.0, 3.0, 4.0, 16.0)
    dbh = (0.13 + 0.28 * min(1.0, max(0.0, (h - 4.0) / 12.0))) * rng.uniform(0.9, 1.1)
    dbh = min(0.41, max(0.13, dbh))
    width = h * rng.uniform(0.45, 0.6)
    base = h * rng.uniform(0.08, 0.2)
    mature = rng.uniform(0.0, 1.0)  # 0: conical, 1: rounded or flat on top
    p_top = 2.0 + 2.5 * mature  # the rounded crown's flatness on top
    lean = out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.04)

    def env(y: float) -> float:
        """The crown's radius at ``y``: a cone blended with a flat-topped round."""
        f = min(1.0, max(0.0, (y - base) / (h - base)))
        cone = (1.0 - f) ** 0.95
        rnd = max(0.0, 1.0 - abs((f - 0.4) / 0.6) ** p_top) ** (1 / p_top)
        return float(width / 2 * ((1.0 - mature) * cone + mature * rnd))

    lead_top = h - 0.3 - mature * 0.12 * h  # a rounded tree's leader stops lower
    ys = np.linspace(0.0, lead_top, 9)
    trunk = np.array([lean * y + UP * y for y in ys])
    b.tube(BARK, trunk, dbh / 2 * (1.0 - 0.85 * ys / h) + 0.015, 9, v_scale=0.4)
    y = base
    az = rng.uniform(0, 2 * math.pi)
    reach_max = 0.0
    while y < lead_top - 0.2:
        for _ in range(int(rng.integers(2, 4))):
            az += 2.399963 + rng.uniform(-0.3, 0.3)
            reach = env(y) * rng.uniform(0.75, 1.0)
            if reach < 0.35:
                continue
            reach_max = max(reach_max, reach)
            o = out(az)
            p0 = lean * y + UP * y
            dip = rng.uniform(0.08, 0.2) * (1.0 - mature * 0.5)
            ts = np.linspace(0.0, 1.0, 5)
            path = np.array([p0 + o * reach * t
                             + UP * reach * (-dip * math.sin(math.pi * t) + 0.25 * t**3)
                             for t in ts])  # fmt: skip
            for j in range(1, 4):
                path[j] += rng.normal(0.0, 0.05 * reach, 3)
            r0 = 0.018 + 0.012 * reach
            b.tube(BARK, path, np.linspace(r0, 0.01, 5), 4, v_scale=0.5)
            # needles packed along the outer part of the branch (Earle "long
            # bottlebrushes"), the tip turned up a little
            path[-1] += UP * 0.06
            _sleeve(b, rng, path, rng.uniform(0.5, 0.65), rng.uniform(0.22, 0.28),
                    rng.uniform(0.13, 0.17))  # fmt: skip
            for _ in range(int(rng.integers(1, 4))):  # side shoots, each with a brush
                t = rng.uniform(0.35, 0.7)
                q = path[int(t * 4)]
                sd = _unit(o * 0.6 + out(az + rng.choice([-1.0, 1.0]) * 1.4) * 0.6 + UP * 0.2)
                sub = _gnarled(rng, q, sd, reach * rng.uniform(0.3, 0.45), 0.3, 0.1, 3)
                b.tube(BARK, sub, np.linspace(0.012, 0.008, 3), 3, v_scale=0.5)
                _sleeve(b, rng, sub, 0.8, rng.uniform(0.22, 0.28), rng.uniform(0.12, 0.16))
        y += rng.uniform(0.28, 0.48)
    # the leader's own tufts, pointing up
    top = trunk[-1]
    _sleeve(b, rng, np.array([top - UP * 1.0, top - UP * 0.5, top + UP * 0.05]), 1.0, 0.2,
            0.14)  # fmt: skip
    m = b.model(
        "bristlecone_young", f"three_dgeo_tiles.vegetation.conifer2_models.young(seed={seed})"
    )
    facts: dict[str, Any] = {"top": raw_top(b), "height": h, "dbh": dbh, "width": width,
                             "crown_base": base, "mature": mature,
                             "reach_max": reach_max}  # fmt: skip
    return m, facts


def young(seed: int = 411) -> Model:
    """Great Basin bristlecone pine (*Pinus longaeva*), a younger whole-bark tree: a
    round red-brown trunk with short, contorted, pendent branches carrying bottlebrush
    tufts, the crown conical on some trees and rounded or flat-topped on others."""
    return _young(seed)[0]


# --- Montezuma cypress ---------------------------------------------------------------------


def _ends(segs: list[tuple[F, float, float]], skip: int) -> list[F]:
    """The twig ends of :func:`cap_crown`'s segments (after the first ``skip`` limbs):
    the ends no other segment starts from."""
    starts = [s[0][0] for s in segs]
    ends = []
    for path, _, _ in segs[skip:]:
        e = path[-1]
        if not any(float(vm.norm(e - s)) < 1e-6 for s in starts):
            ends.append(e)
    return ends


def _recolour(b: Builder, src: str, dst: str) -> None:
    """Move everything drawn in material ``src`` to ``dst``."""
    chunks = b.parts.pop(src, None)
    if chunks is None:
        return
    base = 0
    for pos, nrm, uv, tris in zip(*chunks, strict=True):
        b.add(dst, pos, nrm, uv, tris - base)
        base += len(pos)


def _montezuma(seed: int) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 22.0, 7.0, 10.0, 38.0)
    crown_r = h * draw(rng, 0.8, 0.25) / 2
    dbh = draw(rng, 1.5, 0.8, 0.5, 5.0) * min(1.4, max(0.6, h / 22.0))
    r = dbh / 2
    multi = rng.uniform() < 0.3
    n_stems = int(rng.integers(2, 4)) if multi else 1
    n_lobes = int(rng.integers(4, 9))
    lobe_h = rng.uniform(1.0, 3.0)
    split = rng.uniform(1.0, 3.0) if multi else 0.0
    bole = h * rng.uniform(0.18, 0.3)
    phase = rng.uniform(0, 2 * math.pi)
    # the fluted, lobed base: a loft up to the split (or past the lobes), flaring at the
    # foot; a split tree's base is wide enough to hold its stems
    r_base = r * (1.0 + 0.3 * (n_stems - 1)) if multi else r
    if multi:  # the joined base ends at the split; its lobes fade out by then
        lobe_h = min(lobe_h, split + 0.3)
    top_base = split + 0.3 if multi else lobe_h + 1.0
    bole = max(bole, top_base + 2.5)
    k = 8 * n_lobes
    rows = []
    for y in np.linspace(0.0, top_base, 8):
        depth = 0.32 * max(0.0, 1.0 - y / lobe_h) ** 0.8
        rr = r_base * (1.0 + 0.45 * math.exp(-y / 0.5))
        ring = []
        for j in range(k):
            ang = 2 * math.pi * j / k
            g = 1.0 + depth * (math.cos(n_lobes * (ang - phase)) - 0.3)
            ring.append(np.array([math.cos(ang) * rr * g, y, math.sin(ang) * rr * g]))
        rows.append(ring)
    loft(b, BARK, np.array(rows), v_scale=0.4)
    stems: list[tuple[F, F, float]] = []  # each stem's top, heading and radius
    az0 = rng.uniform(0, 2 * math.pi)
    for i in range(n_stems):
        if multi:
            az = az0 + 2 * math.pi * i / n_stems + rng.uniform(-0.3, 0.3)
            tilt = math.radians(rng.uniform(12.0, 25.0))
            rs = r * (0.78 if n_stems == 2 else 0.66)
            p0 = out(az) * r_base * 0.5 + UP * (top_base - 0.5)
            top_y = bole * rng.uniform(0.95, 1.1)
            ln = top_y - p0[1]
            p2 = p0 + out(az) * ln * math.tan(tilt) * 1.3 + UP * ln
            p1 = p0 + out(az) * ln * math.tan(tilt) * 0.9 + UP * ln * 0.5
        else:
            rs = r
            p0 = UP * (top_base - 0.6)
            p2 = UP * bole + out(az0) * rng.uniform(0.0, 0.4)
            p1 = (p0 + p2) / 2
        path = curve(p0, p1, p2, 6)
        b.tube(BARK, path, np.linspace(rs, rs * 0.75, 6), 12, v_scale=0.4)
        stems.append((p2, _unit(p2 - path[-2]), rs * 0.75))
    y_edge = bole + (h - bole) * rng.uniform(0.05, 0.15)
    p_dome = rng.uniform(1.6, 2.4)
    clouds: list[F] = []
    limb_els: list[float] = []
    sub_r = crown_r * (1.0 if n_stems == 1 else 0.8)
    for top, _, rs in stems:

        def dome(rr: float, top: F = top) -> float:  # a broad dome
            q = min(1.0, rr / sub_r)
            return float(y_edge + (h - y_edge) * (1.0 - q**p_dome) ** 0.6)

        n_limbs = int(rng.integers(3, 6)) if n_stems == 1 else int(rng.integers(2, 4))
        segs, deps, _ = cap_crown(
            b, rng, top, n_limbs, (20.0, 45.0), sub_r, dome, rs * 0.7, (9, 13),
            (sub_r * 0.19, sub_r * 0.25), 0.55, 0, leaf=NEEDLE, fine=True, bare=0.5,
            layer=(h - y_edge) * 0.5, layer_share=0.4, climb=(0.3, 0.5), limb_taper=0.75,
            taper=0.75, gnarl=0.05, cards=30,
        )  # fmt: skip
        limb_els += deps
        clouds += [e + UP * 0.2 for e in _ends(segs, n_limbs)]
    # the pendulous curtains: hanging cards from the outer and lower part of each cloud
    curtains: list[tuple[float, float, float, float, float]] = []
    cl_r = sub_r * 0.22
    for c in clouds:
        rr = float(np.hypot(c[0], c[2]))
        o = out(math.atan2(c[2], c[0])) if rr > 1e-6 else out(0.0)
        for _ in range(int(rng.integers(6, 12))):
            az = math.atan2(o[2], o[0]) + rng.uniform(-1.4, 1.4)
            q = c + out(az) * cl_r * rng.uniform(0.4, 0.9) - UP * cl_r * rng.uniform(0.0, 0.3)
            depth = rng.uniform(0.5, 2.0)
            d = _unit(-UP + out(az) * rng.uniform(0.0, 0.25))
            across = out(az + math.pi / 2)
            card(b, NEEDLE, q, d, across, depth, rng.uniform(0.6, 1.0))
            tip = q + d * depth
            curtains.append((float(q[0]), float(q[1]), float(q[2]), float(tip[1]), depth))
    _recolour(b, "bark", BARK)  # cap_crown draws its limbs in the generic bark
    m = b.model(
        "montezuma_cypress",
        f"three_dgeo_tiles.vegetation.conifer2_models.montezuma(seed={seed})",
    )
    facts: dict[str, Any] = {
        "top": raw_top(b), "height": h, "crown_r": crown_r, "dbh": dbh, "stems": float(n_stems),
        "split": split, "lobes": float(n_lobes), "lobe_h": lobe_h, "bole": bole,
        "base_r": r_base, "clouds": float(len(clouds)), "curtains": curtains,
        "limb_el_min": min(limb_els), "limb_el_max": max(limb_els),
    }  # fmt: skip
    return m, facts


def montezuma(seed: int = 422) -> Model:
    """Montezuma cypress (*Taxodium mucronatum*): a lobed, fluted base, often splitting
    into two or three trunks, under a broad dome of fine foliage on a few large spreading
    limbs, with curtains of pendulous branchlets."""
    return _montezuma(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "bristlecone_strip": strip,
    "bristlecone_young": young,
    "montezuma_cypress": montezuma,
}
