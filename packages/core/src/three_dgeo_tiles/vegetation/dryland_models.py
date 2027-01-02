# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated dryland icons for the tree library: Socotra's dragon's blood tree and the
umbrella thorn (its flat-crowned and its rounded subspecies), drawn after the M12 agent's
sourced form report (``Forms_iconic/drylands.md``, 25 Dec 2026; sources there:
Hubálková 2017, Al-Okaishi 2020, Bauerová 2023, Adolt & Pavliš 2004, Adolt 2012, Brenan
1983 (FAO), ICRAF Agroforestree, SANBI PlantZAfrica, *Flora of Zimbabwe*, Loth 2005,
Aneseyee 2021 and, marked secondary, LLIFLE and Wikipedia, as that report gives them).
Each generator draws its tree's numbers per seed, uniformly within the report's proposed
value ± range (clipped to its range where it gives one).

- ``dragon_blood``: *Dracaena cinnabari*:
  - 5.5 m tall (3-9 m; Al-Okaishi 2020: mean 5.2 m, 2.9-8.9 m; Hubálková 2017 "up to
    10 m"), drawn as 5.5 ± 2.5 m;
  - "a large, single-trunked tree ... and smooth grey bark" (Hubálková 2017): DBH
    0.38 m (0.15-0.80 m; Al-Okaishi 2020: mean 37.9 cm), drawn as 0.38 ± 0.2 m and at
    most 0.12 x the height (a judgement), clear to the first fork at 2.0 m (1.3-3.5 m;
    the report's unsourced value), drawn as 2.0 ± 0.7 m and at most half the height (a
    judgement). Bark: ``bark_cabbage``, the grey bark of its relative
    *Cordyline* (the closest library texture);
  - "Branches with sausage-shaped sections form an umbrella-shaped crown" (Hubálková
    2017), "one 'sausage' represented one branch order" (Bauerová 2023): a self-similar
    fork tree, each fork splitting into 2 (now and then 3, rarely 4) daughters (the
    report: 2-3 typical, 2-4 range, unsourced; "dichotomous" in the sources); each
    segment a short, swollen, slightly tapering tube curving upward. The trees have 12
    orders (6-20, old trees to 30; A&P 2004, Adolt 2012), but 12 binary orders would be
    4,096 rosettes; the report's note proposes 8-9 effective orders "with some
    abortion" for the budget, so 125-180 tips are drawn, which comes to 7-8 orders;
  - the crown 1.3 x the height across (0.9-1.8 x; the report's estimate, from a
    secondary 12 m crown on a 9 m tree), a dense, upturned umbrella with a flat to
    shallowly domed top (Hubálková 2017; the report): the tips end on that surface,
    whose edge curves down 45-60 % of the way from the top to the first fork (a
    judgement), so the underside shows the forks like an umbrella's ribs;
  - one rosette at every tip, "well-separated rosettes directed upward" (Al-Okaishi
    2020): 10 stiff, tough, strap-like leaves (``leaves_strap`` cards; the count a budget
    judgement, Hubálková "densely tufted"), 45 ± 15 cm long and 3 ± 1 cm wide
    (Hubálková 2017 "up to 60 cm long and up to 4 cm wide"; LLIFLE 30-60 x 2-3 cm),
    spreading upward and outward at 35-85 degrees above horizontal.
  The resin-tapping wounds and the rare flowering panicles are left out.
- ``umbrella_thorn_flat``: *Vachellia tortilis* subsp. *spirocarpa* and *heteracantha*
  (Brenan 1983: "Tree 2-21 m high, with flattened spreading crown"; "Tree up to 15 m
  high, with flattened spreading crown"), the classic umbrella:
  - 9 ± 4 m tall (the report: 9 m, 5-15 m);
  - 1-3 boles (ICRAF "well-developed multiple boles"), often forking low (the report),
    drawn as one bole in 40 % of trees, two in 40 % and three in 20 % (judgement), the
    forks 0.4-1.5 m up (judgement), DBH 0.06 x the height (a judgement: the report has
    no typical DBH); rough, fissured, dark bark (Brenan: "rough and fissured, grey to
    black or dark brown"): ``bark``;
  - main limbs ascending at 30-50 degrees from vertical, then spreading horizontally at
    the top (the report, unsourced): the boles of a forked tree lean out at 30-50
    degrees, a single bole at 5-15 (judgement); from the bole tops the limbs fork out
    (:func:`fork_to`) to 60-84 foliage sprays spread evenly over the crown (the count a
    judgement), the first limb segments coming out at about 30-50 degrees from vertical
    (a tree's median; they follow from the crown's shape), each fork turning further
    out towards the flat top;
  - the crown 2.0 x the height across (1.5-3.0 x; the report's estimate from SANBI's
    8-13 m spread on 3-5 m trees and Loth 2005's "over 30 m"), drawn as 2.0 ± 0.5 x,
    and only 0.25 x the height deep (the report, unsourced): a flat, slightly domed top
    of thin, horizontal, layered sprays of very fine bipinnate foliage (Brenan: leaflets
    0.5-2.5 mm): ``leaves_fine`` cards held within 12 degrees of horizontal.
- ``umbrella_thorn_round``: subsp. *raddiana* (Brenan 1983: "Tree 1.2-10 m high, with
  more or less rounded crown"; "crown irregularly rounded"):
  - 6 ± 3 m tall (the report: 6 m, 3-10 m), 1-2 boles (the report: two in 40 % of trees,
    a judgement);
  - the crown 1.2 x the height across (0.9-1.6 x; the report, unsourced), drawn as
    1.25 ± 0.35 x, and 0.5 x the height deep (the report, unsourced; Abbas 2021: *raddiana*
    has deeper crowns), irregularly rounded, on more upright limbs (the report): the
    boles of a forked tree lean out at 15-35 degrees (judgement) and the first limb
    segments come out at about 25-42 degrees from vertical (a tree's median), the fine
    foliage in loose three-dimensional clouds (:func:`emergent_models.spray`) set at
    different depths in the crown.
  The coiled pods, the white spines and the flowers are left out.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``):
``bark_cabbage`` and ``leaves_strap`` (dragon's blood), ``bark`` and ``leaves_fine``
(umbrella thorns). No new materials or textures. Bark is built with ``Builder.tube``.

:func:`fork_to` (a branch splitting 2-4 ways at each fork until it reaches every target
tip) is also used by ``pandanus_models``.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import curve, draw, out, raw_top, spray
from three_dgeo_tiles.vegetation.rosette_models import _unit
from three_dgeo_tiles.vegetation.tiered_models import card

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
SMOOTH = "bark_cabbage"
BARK = "bark"
STRAP = "leaves_strap"
FINE = "leaves_fine"

#: A drawn branch segment: its path, its radius at the start and at the end, and its
#: fork order (0 for the first segment above the trunk).
Segment = tuple[F, float, float, int]


def _split(start: F, d: F, targets: list[F], k: int) -> list[list[F]]:
    """``targets`` split into ``k`` groups of near-equal size, contiguous in their
    direction round the branch's heading ``d`` from ``start``, cut at the widest gap."""
    side = _unit(np.cross(d, UP)) if abs(vm.dot(d, UP)) < 0.95 else np.array([1.0, 0.0, 0.0])
    other = _unit(np.cross(side, d))
    c = np.mean(targets, axis=0)
    angs = []
    for t in targets:
        v = t - c
        v = v - d * vm.dot(v, d)
        if float(vm.norm(v)) < 1e-9:
            v = t - start - d * vm.dot(t - start, d)
        # rounded so that ties (symmetric targets) are exact on every machine: the last
        # bit of a float differs between CPUs, and would reorder them
        angs.append(round(math.atan2(vm.dot(v, other), vm.dot(v, side)), 9))
    order = sorted(range(len(targets)), key=lambda i: (angs[i], i))
    a = [angs[i] for i in order]
    gaps = [round((a[(j + 1) % len(a)] - a[j]) % (2 * math.pi), 9) for j in range(len(a))]
    s0 = (int(np.argmax(gaps)) + 1) % len(a)
    order = order[s0:] + order[:s0]
    bounds = np.linspace(0, len(order), k + 1).round().astype(int)
    return [[targets[i] for i in order[bounds[j] : bounds[j + 1]]] for j in range(k)]


def fork_to(b: Builder, rng: np.random.Generator, start: F, d: F, targets: list[F], r: float,
            *, mat: str, arity: Callable[[int, int], int], r_min: float, thin: float,
            swell: float, sides: Callable[[float], int], segs: list[Segment],
            order: int = 0, tip_up: float = 0.0) -> None:  # fmt: skip
    """Branch from ``start`` (heading ``d``, radius ``r``) to every point of ``targets``:
    a last segment to a single target, or else a fork into ``arity(n, order)`` daughters
    (2-4), the targets split by direction round the branch (:func:`_split`), each
    daughter reaching a fork point part-way to its group's centroid, so the segments of
    one branch line are about equally long (one segment per order). Each daughter is
    ``thin`` x as thick per daughter (``r * k ** -thin``, at least ``r_min``), and each
    segment swells by ``swell`` in its middle (a "sausage"). With ``tip_up`` the last
    segments turn that far towards vertical at their tips."""
    n = len(targets)
    if n == 1:
        t = targets[0]
        dist = float(vm.norm(t - start))
        ctrl = start + d * dist * 0.4
        if tip_up:
            ctrl = ctrl * (1 - tip_up) + (t - UP * dist * 0.5) * tip_up
        path = curve(start, ctrl, t, 3)
        r1 = max(r * 0.85, r_min)
        b.tube(mat, path, np.array([r, (r + r1) / 2 * (1 + swell), r1]), sides(r), v_scale=0.5)
        segs.append((path, r, r1, order))
        return
    k = min(arity(n, order), n)
    for group in _split(start, d, targets, k):
        if len(group) == 1:
            r1 = max(r * k**-thin, r_min)
            fork_to(b, rng, start, d, group, r1, mat=mat, arity=arity, r_min=r_min, thin=thin,
                    swell=swell, sides=sides, segs=segs, order=order, tip_up=tip_up)  # fmt: skip
            continue
        g = np.mean(group, axis=0)
        levels = math.ceil(math.log2(len(group))) + 1
        f = start + (g - start) * rng.uniform(0.85, 1.15) / (levels + 0.4)
        dist = float(vm.norm(f - start))
        path = curve(start, start + d * dist * 0.45, f, 3)
        r1 = max(r * k**-thin, r_min)
        b.tube(mat, path, np.array([r, (r + r1) / 2 * (1 + swell), r1]), sides(r), v_scale=0.5)
        segs.append((path, r, r1, order))
        fork_to(b, rng, f, _unit(f - path[-2]), group, r1, mat=mat, arity=arity, r_min=r_min,
                thin=thin, swell=swell, sides=sides, segs=segs, order=order + 1,
                tip_up=tip_up)  # fmt: skip


def arities(segs: list[Segment]) -> list[int]:
    """The number of daughters at each fork: the segments leaving each start point."""
    count: dict[tuple[float, ...], int] = {}
    for path, _, _, _ in segs:
        key = tuple(np.round(path[0], 6).tolist())
        count[key] = count.get(key, 0) + 1
    return sorted(count.values())


def disk(rng: np.random.Generator, n: int, radius: float, jitter: float = 0.3) -> list[F]:
    """``n`` points spread evenly over a horizontal disk (a sunflower spiral, jittered by
    ``jitter`` of the spacing), y = 0."""
    pts = []
    sp = radius / math.sqrt(n)
    for i in range(n):
        rr = radius * math.sqrt((i + 0.5) / n)
        a = i * 2.399963
        p = out(a) * rr + out(rng.uniform(0, 2 * math.pi)) * sp * jitter * rng.uniform()
        pts.append(p)
    return pts


# --- dragon's blood tree -----------------------------------------------------------------


def _rosette(b: Builder, rng: np.random.Generator, tip: F, n: int, length: float,
             width: float) -> None:  # fmt: skip
    """A rosette of ``n`` stiff strap leaves from ``tip``, directed upward and outward."""
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(n):
        az = az0 + k * 2.399963
        el = math.radians(85.0 - 50.0 * k / max(n - 1, 1) + rng.uniform(-5.0, 5.0))
        d = out(az) * math.cos(el) + UP * math.sin(el)
        across = out(az + math.pi / 2)
        card(b, STRAP, tip - d * 0.03, d, across, length * rng.uniform(0.85, 1.1), width)


def _dragon(seed: int) -> tuple[Model, dict[str, Any]]:
    """The dragon's blood tree and the numbers the tests check (metres, before
    normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 5.5, 2.5, 3.0, 9.0)
    dbh = min(draw(rng, 0.38, 0.2, 0.15, 0.8), 0.12 * h)
    clear = min(draw(rng, 2.0, 0.7, 1.3, 3.5), 0.5 * h)
    crown_d = h * draw(rng, 1.3, 0.4, 0.9, 1.8)
    leaf_len = draw(rng, 0.45, 0.15)
    leaf_w = draw(rng, 0.03, 0.01)
    n_tips = int(rng.integers(125, 181))
    n_leaves = 10
    r = dbh / 2
    ys = np.linspace(0.0, clear, 6)
    b.tube(SMOOTH, np.array([UP * y for y in ys]), r * (1.0 + 0.18 * np.exp(-ys / 0.3)), 12,
           v_scale=0.4)  # fmt: skip
    # the crown surface: a flat to shallowly domed top, curving down at the edge
    R = crown_d / 2 - leaf_len * 0.5
    top = h - leaf_len * 0.85
    y_edge = clear + (top - clear) * rng.uniform(0.45, 0.6)
    p = rng.uniform(2.5, 4.0)
    tips = []
    for q in disk(rng, n_tips, R * 0.97):
        rr = float(np.hypot(q[0], q[2])) / R
        q[1] = top - (top - y_edge) * rr**p
        tips.append(q)

    def arity(n: int, order: int) -> int:
        if order == 0:
            return int(rng.choice([2, 3, 4], p=[0.4, 0.4, 0.2]))
        return int(rng.choice([2, 3], p=[0.85, 0.15]))

    segs: list[Segment] = []
    fork_to(b, rng, UP * clear, UP, tips, r * 0.9, mat=SMOOTH, arity=arity, r_min=0.035,
            thin=0.4, swell=0.12, sides=lambda rr: 8 if rr > 0.1 else (5 if rr > 0.05 else 4),
            segs=segs)  # fmt: skip
    for t in tips:
        _rosette(b, rng, t, n_leaves, leaf_len, leaf_w)
    m = b.model("dragon_blood", f"three_dgeo_tiles.vegetation.dryland_models.dragon(seed={seed})")
    facts: dict[str, Any] = {
        "top": raw_top(b), "height": h, "dbh": dbh, "clear": clear, "crown_d": crown_d,
        "leaf_len": leaf_len, "leaf_w": leaf_w, "tips": tips,
        "orders": float(max(s[3] for s in segs) + 1), "segments": float(len(segs)),
        "arities": arities(segs),
    }  # fmt: skip
    return m, facts


def dragon(seed: int = 431) -> Model:
    """Dragon's blood tree (*Dracaena cinnabari*): a single smooth grey trunk under a
    dense, upturned umbrella of repeatedly forking "sausage" branches, a rosette of
    stiff upward strap leaves at every tip."""
    return _dragon(seed)[0]


# --- umbrella thorn ------------------------------------------------------------------------


def _flat_spray(b: Builder, rng: np.random.Generator, c: F, r: float, n: int) -> None:
    """A thin, horizontal spray of ``n`` fine-leaf cards about ``c``, ``r`` across."""
    for _ in range(n):
        az = rng.uniform(0, 2 * math.pi)
        base = c + out(az) * r * math.sqrt(rng.uniform()) * 0.5 + UP * rng.uniform(-0.08, 0.08)
        el = math.radians(rng.uniform(-12.0, 12.0))
        along = out(az + rng.uniform(-0.6, 0.6)) * math.cos(el) + UP * math.sin(el)
        side = _unit(np.cross(along, UP))
        across = _unit(side * math.cos(0.2) + _unit(np.cross(side, along)) * math.sin(0.2))
        card(b, FINE, base, along, across, r * rng.uniform(0.6, 0.9), r * rng.uniform(0.45, 0.6))


def _thorn(seed: int, flat: bool) -> tuple[Model, dict[str, Any]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    if flat:
        h = draw(rng, 9.0, 4.0, 5.0, 15.0)
        crown_d = h * draw(rng, 2.0, 0.5, 1.5, 3.0)
        depth = h * 0.25
        n_boles = int(rng.choice([1, 2, 3], p=[0.4, 0.4, 0.2]))
        lean = (30.0, 50.0)
    else:
        h = draw(rng, 6.0, 3.0, 3.0, 10.0)
        crown_d = h * draw(rng, 1.25, 0.35, 0.9, 1.6)
        depth = h * 0.5
        n_boles = int(rng.choice([1, 2], p=[0.6, 0.4]))
        lean = (15.0, 35.0)
    R = crown_d / 2
    dbh = min(0.9, 0.06 * h * rng.uniform(0.8, 1.2))  # a judgement: no source for DBH
    r = dbh / 2
    fork_y = rng.uniform(0.4, 1.5) if n_boles > 1 else 0.0
    # the crown's top surface and its base: flat or rounded
    y_top = h - (0.15 if flat else 0.3)
    y_base = h - depth

    def surface(rr: float) -> float:
        q = min(1.0, rr / R)
        if flat:
            return float(y_top - depth * 0.35 * q**2.5)  # flat, slightly domed
        return float(y_base + depth * 0.15 + (y_top - y_base - depth * 0.15) * (1 - q**2) ** 0.5)

    # the trunk to the fork (or the single bole's base), then the boles
    ys = np.linspace(0.0, max(fork_y, 0.3), 3)
    r_low = r * (1.0 + 0.25 * (n_boles - 1))
    b.tube(BARK, np.array([UP * y for y in ys]), r_low * (1 + 0.2 * np.exp(-ys / 0.3)), 10,
           v_scale=0.4)  # fmt: skip
    az0 = rng.uniform(0, 2 * math.pi)
    n_tips = int(rng.integers(60, 85)) if flat else int(rng.integers(45, 65))
    all_tips = disk(rng, n_tips, R * 0.88)
    segs: list[Segment] = []
    bole_tops = []
    for i in range(n_boles):
        az = az0 + 2 * math.pi * i / n_boles + rng.uniform(-0.3, 0.3)
        rb = r if n_boles == 1 else r * (0.8 if n_boles == 2 else 0.68)
        tilt = math.radians(rng.uniform(5.0, 15.0) if n_boles == 1 else rng.uniform(*lean))
        bole_len = (y_base - fork_y) * rng.uniform(0.25, 0.45) / math.cos(tilt)
        o = out(az)
        d = o * math.sin(tilt) + UP * math.cos(tilt)
        p0 = UP * max(fork_y, 0.3) - UP * 0.1
        p1 = p0 + d * bole_len
        b.tube(BARK, np.array([p0, (p0 + p1) / 2, p1]), np.array([rb, rb * 0.92, rb * 0.85]), 9,
               v_scale=0.4)  # fmt: skip
        bole_tops.append((p1, d, rb * 0.85, az))
    # each bole takes the tips in its sector
    for i, (p1, d, rb, _az) in enumerate(bole_tops):
        mine = []
        for t in all_tips:
            if n_boles == 1:
                mine.append(t)
                continue
            ang = math.atan2(t[2], t[0])
            best = min(range(n_boles), key=lambda j: abs(((ang - bole_tops[j][3] + math.pi)
                                                           % (2 * math.pi)) - math.pi))  # fmt: skip
            if best == i:
                mine.append(t)
        tips = []
        for t in mine:
            q = t.copy()
            rr = float(np.hypot(q[0], q[2]))
            q[1] = surface(rr) - (0.25 if flat else rng.uniform(0.1, 0.75) * depth * 0.6)
            tips.append(q)
        if not tips:
            continue

        def arity(n: int, order: int) -> int:
            if order == 0:
                return int(rng.integers(3, 6)) if n_boles == 1 else int(rng.integers(2, 4))
            return int(rng.choice([2, 3], p=[0.7, 0.3]))

        fork_to(b, rng, p1, d, tips, rb, mat=BARK, arity=arity, r_min=0.025, thin=0.5,
                swell=0.0, sides=lambda rr: 7 if rr > 0.08 else (5 if rr > 0.04 else 4),
                segs=segs)  # fmt: skip
        for t in tips:
            if flat:
                _flat_spray(b, rng, t + UP * 0.12, R * rng.uniform(0.2, 0.26), 9)
            else:
                spray(b, rng, t + UP * 0.1, R * rng.uniform(0.22, 0.3), 0.7, 9, FINE)
    name = "umbrella_thorn_flat" if flat else "umbrella_thorn_round"
    fn = "thorn_flat" if flat else "thorn_round"
    m = b.model(name, f"three_dgeo_tiles.vegetation.dryland_models.{fn}(seed={seed})")
    limb_tilts = []
    for path, _, _, o_ in segs:
        if o_ == 0:
            v = path[-1] - path[0]
            limb_tilts.append(math.degrees(math.atan2(float(np.hypot(v[0], v[2])), float(v[1]))))
    facts: dict[str, Any] = {
        "top": raw_top(b), "height": h, "crown_d": crown_d, "depth": depth,
        "boles": float(n_boles), "fork_y": fork_y, "dbh": dbh,
        "limb_tilt_median": float(np.median(limb_tilts)),
    }  # fmt: skip
    return m, facts


def _thorn_flat(seed: int) -> tuple[Model, dict[str, Any]]:
    return _thorn(seed, True)


def _thorn_round(seed: int) -> tuple[Model, dict[str, Any]]:
    return _thorn(seed, False)


def thorn_flat(seed: int = 441) -> Model:
    """Umbrella thorn (*Vachellia tortilis* subsp. *spirocarpa* or *heteracantha*): one to
    three short, dark boles, limbs ascending then spreading, under a wide, thin, flat
    top of fine foliage about twice as wide as the tree is tall."""
    return _thorn_flat(seed)[0]


def thorn_round(seed: int = 451) -> Model:
    """Umbrella thorn, subsp. *raddiana*: a smaller tree with one or two boles and an
    irregularly rounded crown of fine foliage, a little wider than tall."""
    return _thorn_round(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "dragon_blood": dragon,
    "umbrella_thorn_flat": thorn_flat,
    "umbrella_thorn_round": thorn_round,
}
