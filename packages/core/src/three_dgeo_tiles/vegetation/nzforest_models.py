# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated New Zealand forest icons for the tree library: the kauri (mature and
"ricker") and the nīkau, drawn after the M12 agent's sourced form report
(``Forms_iconic/nz_chile.md``, 25 Dec 2026; sources there: Allan 1961, Moore & Edgar
1970, the NZPCN fact sheets, Earle's Gymnosperm Database, the NZ Tree Register, DOC and
Enright 1985, as that report gives them). Each generator draws its tree's numbers per
seed, uniformly within the report's proposed value ± range (clipped to its range where it
gives one).

- ``kauri_mature``: *Agathis australis*, the mature emergent:
  - 40 ± 8 m tall (30-53 m; Allan "up to 30 m. or rarely up to 60 m.", Earle 30-50 m);
  - a remarkably cylindrical bole "with almost no visible taper, often 15 m or more to the
    first branch" (Earle), self-pruned ("basal branches are progressively abscissed",
    NZPCN): DBH 1.8 ± 0.8 m (1.0-4.0 m), clear for 15 ± 5 m (10-30 m), its diameter at
    the first limb 0.85-0.95 x the DBH and a short flare to about 1.2 x over the bottom
    1-2 m (both the report's estimates). The bole is kept at least 3 m below the crown's
    lower edge, so a short tree does not get a bole into its crown (a judgement);
  - no branches below the crown;
  - a broad, flat to domed cap (Earle "globular or flat-topped"), 22 ± 8 m across (the
    report's estimate; the measured giants, 30-38 m, are its top), 1/3-2/5 of the height
    deep (estimate);
  - 5 ± 2 massive primary limbs (3-7) from the top of the bole, leaving it at 30-60
    degrees above horizontal, 0.3-0.5 x the bole's diameter at their base (the count,
    angles and size are the report's estimates), forking two to three times and ending
    in separate rounded clumps of foliage (NZPCN: leaves "mostly towards the ends of
    the branches"), so the cap is lumpy: the emergent "cauliflower" crown.
- ``kauri_ricker``: the juvenile ("ricker") form, which persists "for fifty years or
  more" (Earle):
  - 15 ± 5 m tall, DBH 0.35 ± 0.15 m (both the report's estimates: no source gives ricker
    sizes);
  - a narrow conical to columnar crown (DOC "a distinctive narrow conical crown", NZPCN
    "columnar growth form with trunk scarcely free of branches"), 0.25-0.35 x the height
    across, its base at 15-25% of the height (estimates);
  - short, horizontal, slightly upturned branches in whorls (Earle "whorls"; the report's
    estimate of their shape); four or five branches a whorl, whorls 0.6-1.0 m apart and
    turned from each other (judgements); small clumps of foliage along each branch.
- ``nikau_palm``: *Rhopalostylis sapida*:
  - 7 ± 3 m to the top of the crownshaft (2-15 m; NZPCN "Trunk up to 15 m", DOC
    "usually ... 10-15 m"), the stem 0.25 ± 0.05 m across (M&E "c. 10 m. x 25 cm."),
    nearly cylindrical with a slight swelling at the base (estimate);
  - green between grey leaf-scar rings (NZPCN "covered in grey-green leaf scars,
    otherwise green"; M&E "green between rather closely spaced lf-scars"), the rings
    3-8 cm apart (the report's calculation; drawn as slightly proud grey bands, at most
    150 of them: on a taller stem every second or third scar is drawn, a budget
    judgement);
  - a short, smooth, bulging crownshaft (M&E "to 60 cm. long, smooth and green,
    slightly bulging"; NZPCN "0.6-(1) m"), 0.7 ± 0.15 m long and 1.4-1.6 x the stem at
    mid-length (the bulge an estimate), narrowing to a short neck into the leaf bases;
  - 10 ± 3 fronds (7-13; the count is the report's estimate, no botanical source), each
    2.5 ± 0.5 m long (NZPCN "up to 3 m"), held stiffly up and out at 60 down to 15
    degrees above horizontal, the youngest steepest and the oldest near horizontal, with
    little droop (the report: 30-60 degrees, the oldest near horizontal), so the crown is
    an upright "shuttlecock". The drawn rachis length is the drawn frond length: the
    rachis is measured and rescaled so its bending does not shorten it;
  - 45 ± 10 leaflets a side (the report: about 40-60), up to 0.9 m (NZPCN "leaflets to
    1 m"), "closely set and ascending sharply" (M&E): each raised 45-65 degrees out of
    the frond's plane (a judgement for "sharply"), so a frond is V-shaped in section.
  The inflorescences and red fruit below the crownshaft are left out.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark``
for the kauri's wood, ``leaves_broadleaf`` for its foliage (low-poly lobes); for the
nīkau, ``bark_crownshaft`` (the green stem and the crownshaft), ``bark_palm`` (the grey
scar rings) and ``leaves_strap`` (rachis and leaflets). No new texture kinds. Bark is
built with ``Builder.tube``.

:func:`cap_crown` (a crown grown from its bole top to foliage clumps set on a dome) and
:func:`pinnate_frond` are also used by ``africa_models``, ``samerica_models`` and
``sea_models``.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import clump, curve, draw, out, raw_top, spray
from three_dgeo_tiles.vegetation.rosette_models import _directions, _unit, arch, ribbon
from three_dgeo_tiles.vegetation.tiered_models import card

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"
STRAP = "leaves_strap"
GREEN = "bark_crownshaft"
SCAR = "bark_palm"

#: A branch segment as drawn: its path and its radius at the start and the end.
Segment = tuple[F, float, float]


# --- shared helpers (also used by africa_models, samerica_models and sea_models) ---------


def _arc(p: F) -> float:
    return float(np.sum(np.linalg.norm(np.diff(p, axis=0), axis=1)))


def _grow(b: Builder, rng: np.random.Generator, start: F, d: F, targets: list[F], r: float,
          taper: float, segs: list[Segment], forks: list[int], depth: int = 0) -> None:  # fmt: skip
    """Branch from ``start`` (heading ``d``) to every point of ``targets``: a twig to a
    single target, or else a fork, the targets split in two by their direction round the
    branch, each half reached from a fork point part-way to its centroid."""
    if len(targets) == 1:
        t = targets[0]
        dist = float(np.linalg.norm(t - start))
        path = curve(start, start + d * dist * 0.4, t, 4)
        b.tube(BARK, path, np.linspace(r, max(r * taper, 0.03), 4), 5, v_scale=0.5)
        segs.append((path, r, max(r * taper, 0.03)))
        forks.append(depth)
        return
    # split by azimuth about the branch's heading (in the horizontal)
    c = np.mean(targets, axis=0)
    side = _unit(np.cross(d, UP) + 1e-9)
    order = sorted(targets, key=lambda p: float((p - c) @ side))
    half = len(order) // 2
    for group in (order[:half], order[half:]):
        g = np.mean(group, axis=0)
        f = start + (g - start) * (rng.uniform(0.35, 0.5) if len(group) > 1 else 1.0)
        if len(group) == 1:
            _grow(b, rng, start, d, group, r * taper, taper, segs, forks, depth + 1)
            continue
        dist = float(np.linalg.norm(f - start))
        path = curve(start, start + d * dist * 0.4, f, 4)
        r1 = r * taper
        b.tube(BARK, path, np.linspace(r, r1, 4), 6, v_scale=0.5)
        segs.append((path, r, r1))
        _grow(b, rng, f, _unit(f - path[-2]), group, r1, taper, segs, forks, depth + 1)


def cap_crown(b: Builder, rng: np.random.Generator, base: F, n_limbs: int,
              angles: tuple[float, float], crown_r: float, dome: Callable[[float], float],
              limb_r: float, per_limb: tuple[int, int], clump_r: tuple[float, float],
              flat: float, lobes: int, *, leaf: str = LEAF, fine: bool = False,
              bare: float = 0.55, layer: float = 0.0, taper: float = 0.72,
              wander: float = 0.25, climb: tuple[float, float] = (0.55, 0.8),
              limb_taper: float = 0.7, gap: float = 0.0, gnarl: float = 0.0,
              cards: int = 14) -> tuple[list[Segment], list[float], list[int]]:  # fmt: skip
    """A crown of ``n_limbs`` limbs from ``base`` (the bole's top), each leaving it at
    ``angles`` (degrees above horizontal) and climbing to a first fork at most ``bare``
    of the crown's radius out, then forking (:func:`_grow`) to ``per_limb`` foliage
    clumps set under the crown's surface ``dome(radius)`` in its own sector (some dropped
    up to ``layer`` metres into the crown). The first fork is ``climb`` of the way up
    from the base to the clumps' lowest; the limb thins to ``limb_taper`` there and each
    fork by ``taper``; with ``gnarl`` each limb is kinked by up to that share of its
    length (a gnarled or twisted limb). A share ``gap`` of the clumps is left out (sky
    gaps). Each clump is ``lobes`` lobes about ``clump_r`` across and ``flat`` x that
    tall (:func:`emergent_models.clump`), or with ``fine`` a cloud of ``cards`` fine-leaf
    cards (:func:`emergent_models.spray`). Returns the drawn segments (the limbs first),
    the limbs' departure angles and each twig's fork depth."""
    segs: list[Segment] = []
    deps: list[float] = []
    forks: list[int] = []
    az0 = rng.uniform(0, 2 * math.pi)
    sector = 2 * math.pi / n_limbs
    for i in range(n_limbs):
        az = az0 + sector * (i + rng.uniform(-wander, wander))
        o = out(az)
        el = rng.uniform(*angles)
        deps.append(el)
        d = o * math.cos(math.radians(el)) + UP * math.sin(math.radians(el))
        # the clumps this limb carries: in its sector, under the dome
        targets = []
        for _ in range(int(rng.integers(per_limb[0], per_limb[1] + 1))):
            ta = az + sector * rng.uniform(-0.5, 0.5)
            rt = crown_r * math.sqrt(rng.uniform(0.08, 1.0)) * 0.86
            cr = rng.uniform(*clump_r)
            t = base * np.array([1.0, 0.0, 1.0]) + out(ta) * rt
            t[1] = dome(rt) - cr * flat * rng.uniform(0.9, 1.3)
            if layer and rng.uniform() < 0.3:
                t[1] -= rng.uniform(0.0, layer)
            targets.append(t)
        # the limb's first fork: along its departure line, up to the crown's lower part,
        # curving up where the line would run out past ``bare`` of the radius
        y_lo = min(float(min(t[1] for t in targets)), dome(crown_r * 0.6))
        rise = max(1.0, (y_lo - base[1]) * rng.uniform(*climb))
        reach = min(rise / max(math.tan(math.radians(el)), 1e-3), crown_r * bare)
        fork = base + o * reach + UP * rise
        ctrl = base + d * min(reach / max(math.cos(math.radians(el)), 1e-3), rise) * 0.45
        path = curve(base, ctrl, fork, 7)
        if gnarl:
            ln = _arc(path)
            for j in range(1, 6):
                path[j] += rng.normal(0.0, gnarl * ln / 2, 3) * math.sin(math.pi * j / 6)
        r1 = limb_r * limb_taper
        b.tube(BARK, path, np.linspace(limb_r, r1, 7), 9, v_scale=0.5)
        segs.append((path, limb_r, r1))
        _grow(b, rng, fork, _unit(fork - path[-2]), targets, r1, taper, segs, forks, 1)
        for t in targets:
            if gap and rng.uniform() < gap:
                continue
            cr = rng.uniform(*clump_r)
            if fine:
                spray(b, rng, t + UP * 0.2, cr, flat, cards, leaf)
            else:
                clump(b, rng, t + UP * 0.2, cr, flat, lobes, leaf)
    return segs, deps, forks


def pinnate_frond(b: Builder, rng: np.random.Generator, hub: F, d: F, length: float,
                  sag: float, pinnae: int, max_len: float, width: float,
                  pinna: Callable[[F, F, F, float], F],
                  mat: str = STRAP) -> tuple[float, F]:  # fmt: skip
    """A pinnate frond from ``hub`` along ``d``: a narrow ribbon rachis arching down by
    ``sag``, rescaled so its drawn length is ``length`` (``arch`` alone draws a rising,
    sagging frond short), with ``pinnae`` leaflet cards a side, up to ``max_len`` long and
    ``width`` wide, longest in the middle. ``pinna(tangent, side, normal, sign)`` gives
    each leaflet's direction. Returns the drawn rachis length and its tip."""
    k = length / _arc(arch(np.zeros(3), d, length, sag, 10))
    pts = arch(hub, d, length * k, sag * k, 10)
    ribbon(b, mat, pts, np.linspace(0.05, 0.012, len(pts)), keel=0.3)
    tang = np.gradient(pts, axis=0)
    for j in range(pinnae):
        t = 0.06 + 0.92 * (j + 0.5) / pinnae
        i = t * (len(pts) - 1)
        m = min(int(i), len(pts) - 2)
        p = pts[m] + (pts[m + 1] - pts[m]) * (i - m)
        tt = _unit(tang[m])
        side = _unit(np.cross(tt, UP) + 1e-9)
        nn = _unit(np.cross(side, tt))
        prof = math.sin(math.pi * (0.1 + 0.85 * t))
        for sgn in (-1.0, 1.0):
            dd = _unit(pinna(tt, side, nn, sgn))
            ln = max_len * prof * rng.uniform(0.85, 1.05)
            card(b, mat, p, dd, tt, ln, width * (0.6 + 0.4 * prof))
    tip: F = pts[-1]
    return _arc(pts), tip


# --- kauri -------------------------------------------------------------------------------


def _kauri(seed: int) -> tuple[Model, dict[str, float]]:
    """The mature kauri and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 40.0, 8.0, 30.0, 53.0)
    r = draw(rng, 1.8, 0.8, 1.0, 4.0) / 2
    crown_r = draw(rng, 22.0, 8.0) / 2
    depth = h * rng.uniform(1 / 3, 0.4)
    bole = min(draw(rng, 15.0, 5.0, 10.0, 30.0), h - depth - 3.0)
    top_ratio = rng.uniform(0.85, 0.95)
    flare = rng.uniform(1.0, 2.0)
    n_limbs = round(draw(rng, 5.0, 2.0, 3.0, 7.0))
    ys = np.r_[np.linspace(0.0, 2.0, 4), np.linspace(3.0, bole, 6)]
    radii = r * (1.0 + (top_ratio - 1.0) * ys / bole) * (1.0 + 0.2 * np.exp(-ys / (flare / 2.3)))
    b.tube(BARK, np.array([UP * y for y in ys]), radii, 14, v_scale=0.4)
    top_r = float(radii[-1])
    lobe(b, UP * bole, (top_r, top_r * 0.5, top_r), 10, 3, BARK)  # the closed top
    y_edge = h - depth
    p = rng.uniform(2.0, 4.0)  # higher: flatter on top

    def dome(rr: float) -> float:
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**p))

    _segs, deps, forks = cap_crown(
        b, rng, UP * (bole - top_r * 0.2), n_limbs, (30.0, 60.0), crown_r, dome,
        top_r * rng.uniform(0.3, 0.5), (5, 8), (crown_r * 0.19, crown_r * 0.25), 0.6, 3,
        bare=0.65, layer=depth * 0.25, climb=(0.35, 0.6), limb_taper=0.85, taper=0.78,
    )  # fmt: skip
    m = b.model("kauri_mature", f"three_dgeo_tiles.vegetation.nzforest_models.kauri(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole, "crown_r": crown_r,
             "depth": depth, "top_ratio": top_ratio, "limbs": float(n_limbs),
             "limb_el_min": min(deps), "limb_el_max": max(deps),
             "forks_min": float(min(forks)), "forks_max": float(max(forks))}  # fmt: skip
    return m, facts


def kauri(seed: int = 312) -> Model:
    """Kauri (*Agathis australis*), mature emergent: a huge, almost untapered clear bole
    under a broad, flat to domed cap of a few massive forking limbs, the foliage in
    rounded clumps at their tips."""
    return _kauri(seed)[0]


def _ricker(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 15.0, 5.0)
    r = draw(rng, 0.35, 0.15) / 2
    width = h * rng.uniform(0.25, 0.35)
    base = h * rng.uniform(0.15, 0.25)
    ys = np.linspace(0.0, h - 0.4, 8)
    b.tube(BARK, np.array([UP * y for y in ys]), r * (1.0 - 0.85 * ys / h) + 0.02, 8, v_scale=0.5)
    lobe(b, UP * (h - 0.5), (0.25, 0.5, 0.25), 6, 3, LEAF)  # the leader's tip
    whorls = []
    y = base
    while y < h - 1.0:
        whorls.append(y)
        y += rng.uniform(0.6, 1.0)
    az0 = rng.uniform(0, 2 * math.pi)
    lengths = []
    for k, yw in enumerate(whorls):
        f = (yw - base) / max(h - base, 1e-6)
        # narrow cone to column: near full width low, narrowing in the top third
        # the tip tufts (0.45 x the branch) stay within the crown's width
        reach = width / 2 / 1.45 * min(1.0, 1.6 * (1.0 - f) ** 0.8) * rng.uniform(0.8, 1.0)
        n = int(rng.integers(4, 6))
        for j in range(n):
            az = az0 + k * 0.7 + 2 * math.pi * (j + rng.uniform(-0.15, 0.15)) / n
            o = out(az)
            r_t = r * (1.0 - 0.85 * yw / h)
            p0 = UP * yw + o * r_t * 0.5
            p1 = p0 + o * reach + UP * reach * rng.uniform(0.08, 0.2)  # slightly upturned
            path = curve(p0, p0 + o * reach * 0.55, p1, 3)
            b.tube(BARK, path, np.linspace(0.025 + 0.4 * r_t * 0.3, 0.015, 3), 4, v_scale=0.5)
            lengths.append(reach)
            for t, k_r in ((0.5, 0.3), (1.0, 0.45)):  # a tuft at the tip, a smaller one inside
                c = p0 + (p1 - p0) * t
                rr = max(0.2, reach * k_r)
                lobe(b, c, (rr, rr * 0.75, rr), 6, 3, LEAF)
    m = b.model("kauri_ricker", f"three_dgeo_tiles.vegetation.nzforest_models.ricker(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "width": width, "crown_base": base,
             "whorls": float(len(whorls)), "branch_max": max(lengths)}  # fmt: skip
    return m, facts


def ricker(seed: int = 311) -> Model:
    """Kauri ricker (juvenile *Agathis australis*): a tall thin trunk with a narrow cone of
    short, near-horizontal whorled branches from low on the trunk."""
    return _ricker(seed)[0]


# --- nīkau -------------------------------------------------------------------------------


def _nikau(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    top_h = draw(rng, 7.0, 3.0, 2.0, 15.0)
    r_s = draw(rng, 0.25, 0.05) / 2
    shaft_len = draw(rng, 0.7, 0.15)
    bulge = rng.uniform(1.4, 1.6)
    n_fronds = round(draw(rng, 10.0, 3.0, 7.0, 13.0))
    frond_len = draw(rng, 2.5, 0.5)
    n_pinnae = round(draw(rng, 45.0, 10.0))
    spacing = rng.uniform(0.03, 0.08)
    stem_h = top_h - shaft_len
    lean = out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.03)
    ts = np.linspace(0.0, 1.0, 12)
    path = np.array([lean * stem_h * t * t + UP * stem_h * t for t in ts])
    radii = r_s * (1.0 + 0.25 * np.exp(-ts * stem_h / 0.4))  # a slight swelling at the foot
    b.tube(GREEN, path, radii, 10, v_scale=0.5)
    # the leaf-scar rings, slightly proud grey bands; at most 150 (every k-th scar)
    n_scars = int(stem_h / spacing)
    stride = max(1, math.ceil(n_scars / 150))
    rings = 0
    for i in range(1, n_scars, stride):
        y = i * spacing
        if y > stem_h - 0.05:
            break
        t = y / stem_h
        c = lean * stem_h * t * t + UP * y
        rr = r_s * (1.0 + 0.25 * math.exp(-y / 0.4)) * 1.04
        b.tube(SCAR, np.array([c - UP * 0.007, c + UP * 0.007]), rr, 6, v_scale=0.5)
        rings += 1
    top = path[-1]
    # the crownshaft: short and bulging, then a short neck into the leaf bases
    us = np.linspace(0.0, 1.0, 7)
    shaft = np.array([top + UP * shaft_len * u for u in us])
    prof = r_s * (1.0 + (bulge - 1.0) * np.sin(np.pi * np.clip(us * 1.1, 0.0, 1.0)) ** 1.5)
    prof[-1] = r_s * 0.8
    b.tube(GREEN, shaft, prof, 10, v_scale=0.5)
    hub = shaft[-1] + UP * 0.08
    b.tube(GREEN, np.array([shaft[-1], hub]), np.array([r_s * 0.8, r_s * 0.6]), 8)
    drawn, tips = [], []

    def ascending(tt: F, side: F, nn: F, sgn: float) -> F:
        el = math.radians(rng.uniform(45.0, 65.0))  # "ascending sharply": a V in section
        return side * sgn * math.cos(el) + nn * math.sin(el) + tt * 0.35

    for d in _directions(rng, n_fronds, 60.0, 15.0):  # stiff, up and out; the oldest low
        ln = min(3.0, frond_len * rng.uniform(0.95, 1.05))  # NZPCN "up to 3 m"
        drawn_len, tip = pinnate_frond(
            b,
            rng,
            hub,
            d,
            ln,
            ln * rng.uniform(0.04, 0.1),
            n_pinnae,
            0.9 * min(1.0, ln / 2.5),
            0.07,
            ascending,
        )
        drawn.append(drawn_len)
        tips.append(float(tip[1] - hub[1]))
    m = b.model("nikau_palm", f"three_dgeo_tiles.vegetation.nzforest_models.nikau(seed={seed})")
    facts = {"top": raw_top(b), "top_h": top_h, "stem_r": r_s, "shaft_len": shaft_len,
             "bulge": bulge, "fronds": float(n_fronds), "pinnae": float(n_pinnae),
             "frond_min": min(drawn), "frond_max": max(drawn), "tip_rise_min": min(tips),
             "hub_y": float(hub[1]), "rings": float(rings), "spacing": spacing,
             "stride": float(stride)}  # fmt: skip
    return m, facts


def nikau(seed: int = 321) -> Model:
    """Nīkau (*Rhopalostylis sapida*): a slim green stem ringed with grey leaf scars, a
    short bulging crownshaft and a stiff, upright "shuttlecock" of about ten fronds with
    sharply ascending leaflets."""
    return _nikau(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "kauri_mature": kauri,
    "kauri_ricker": ricker,
    "nikau_palm": nikau,
}
