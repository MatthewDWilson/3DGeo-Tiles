# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated South American icons for the tree library: the Quindío wax palm, the ombú and
the silk floss tree, drawn after the M12 agent's sourced form report
(``Forms_iconic/aus_samerica.md``, 25 Dec 2026; sources there: Sanín & Galeano 2011,
Bernal & Sanín 2013, ICRAF, Muñoz, Ross & Cracco 1993 via Museo Figari 2016, the NZ Tree
Register, Gibbs & Semir 2003 and Carvalho 2003, as that report gives them). Each generator
draws its tree's numbers per seed, uniformly within the report's proposed value ± range
(clipped to its range where it gives one).

- ``wax_palm``: *Ceroxylon quindiuense*, the Cocora pasture palm:
  - 38 ± 8 m tall (20-55 m; S&G 2011 "Stem (13-)20-45(-60) m tall", B&S 2013 palms over
    48 m), the stem 0.32 ± 0.06 m across (S&G "25-40 cm diam."), a straight cylindrical
    white column (S&G "white, with prominent leaf scars, covered with a very thick layer
    of wax") with a slight flare at the base only. No narrowing below the crown: the
    report finds no source for it. The leaf-scar rings (about 3 cm apart) are a texture
    matter;
  - no crownshaft (S&G: the sheath "not arranged in a crownshaft"): the stem runs
    straight into a short collar of brown leaf bases, no wider than 1.15 x the stem (a
    judgement);
  - 17 ± 3 fronds (S&G "Leaves 14-20, in a dense, hemispheric crown"), 4.2 ± 0.8 m long
    (the report's sum of S&G's leaf parts), leaving the top at 65 down to -20 degrees
    (a judgement for "hemispheric"), the rachis arching (a sag of 0.5-0.75 of the
    length, judgement) and rescaled so its drawn length is the drawn frond length;
  - pinnae "regularly arranged in one plane, completely pendulous" (S&G), up to 1.2 m
    (S&G's middle pinnae 70-154 cm): each side drawn as 34 hanging leaflet cards,
    each standing for about three of the 70-128 pinnae a side (a budget judgement), so
    the crown is about 7 ± 1.5 m across (the report's sum).
  The infructescences are left out.
- ``ombu``: *Phytolacca dioica*, the isolated mature tree:
  - 13 ± 3 m tall, a dense, rounded, low and broad dome 18 ± 5 m across (MRC 1993
    "copa globosa"; ICRAF "domed crown"; NZTR 20.5-22.5 m on 14.8 m trees), 1.0-1.6 x
    the height (the report);
  - a stout trunk 1.5 ± 0.5 m across at 1.5 m, "uniquely swollen at the base ... so that
    the tree appears to be standing on a mound" (ICRAF): the base swells from about 1 m
    down into a low, lumpy mound 3.5 ± 1.5 m across at the ground (2-7 m; ICRAF 4 m,
    MRC 7 m), kept within 2-3 x the trunk (the report);
  - 4-8 thick surface roots (MRC "raíces superficiales y muy destacadas"; the count and
    length the report's estimates) running 1-3 m out past the mound and dipping into the
    ground. No plank buttresses: no source describes them (Figari 2016 contrasts them
    with *Ficus macrophylla*'s);
  - the trunk splitting at 2-4 m (estimate) into several thick, spreading limbs (4-6 at
    25-50 degrees above horizontal: judgements).
- ``silk_floss``: *Ceiba speciosa*, the open-grown tree:
  - 15 ± 4 m tall, DBH 0.6 ± 0.2 m, a bole of 4-8 m (Carvalho 2003, G&S 2003);
  - "sometimes rather pot-bellied and bottle-shaped" (Carvalho): two trees in three get a
    belly at 1-3 m up, 1.0-1.6 x the diameter above it (the report: up to 1.3, range
    1.0-1.6, the amount an estimate), one in three stays nearly cylindrical (the report),
    with a reinforced base (a slight flare);
  - "thorns perpendicular to bark surface, perfectly conical, 8-15 mm" (G&S quoting
    Ravenna) scattered along the trunk: drawn at that size, as three-sided cones, one
    every 10-20 cm (the report's estimate) over the bole; at tile distances they are too
    small to see, but they are where the source puts them;
  - a broad crown about as wide as tall (1.0 ± 0.25 x the height: the report's estimate),
    on 3-5 ascending main limbs at 40-60 degrees from vertical (estimate), branching
    dichotomously and irregularly (Carvalho "Ramificação: dicotômica, racemosa e
    irregular"); its shape is a judgement, as no source gives one: a domed, rounded to
    spreading outline, deep and varying between trees, its clumps at mixed heights
    (half of them dropped up to 55% of the crown's depth), one clump in seven left out
    for an open texture (the report: "copa paucifoliada"; the share a judgement).
  The pink flowers and the pods are left out; the tree is drawn in leaf.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``):
``bark_palm`` (the wax palm's stem), ``bark`` (its leaf bases, and the ombú's and silk
floss tree's wood and spines), ``leaves_strap`` (the wax palm's rachis and pinnae),
``leaves_broadleaf`` (the two trees' foliage). No new texture kinds.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import curve, draw, loft, out, raw_top
from three_dgeo_tiles.vegetation.nzforest_models import cap_crown, pinnate_frond
from three_dgeo_tiles.vegetation.rosette_models import _directions, _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
STEM = "bark_palm"
LEAF = "leaves_broadleaf"
STRAP = "leaves_strap"


# --- wax palm ----------------------------------------------------------------------------


def _waxpalm(seed: int) -> tuple[Model, dict[str, float]]:
    """The wax palm and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 38.0, 8.0, 20.0, 55.0)
    r = draw(rng, 0.32, 0.06) / 2
    n_fronds = round(draw(rng, 17.0, 3.0, 14.0, 20.0))
    frond_len = draw(rng, 4.2, 0.8)
    lean = out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.01)
    stem_h = h - 2.0  # the crown rises about 2 m above the stem's top
    ts = np.linspace(0.0, 1.0, 14)
    path = np.array([lean * stem_h * t * t + UP * stem_h * t for t in ts])
    radii = r * (1.0 + 0.2 * np.exp(-ts * stem_h / 0.6))  # a slight flare at the base only
    b.tube(STEM, path, radii, 10, v_scale=0.5)
    top = path[-1]
    # no crownshaft: a short collar of brown leaf bases, barely wider than the stem
    collar = np.array([top - UP * 0.6, top, top + UP * 0.35])
    b.tube(BARK, collar, np.array([r * 1.02, r * 1.15, r * 0.7]), 10, v_scale=0.5)
    hub = top + UP * 0.25
    drawn = []

    def hanging(tt: F, side: F, nn: F, sgn: float) -> F:  # "completely pendulous"
        d: F = side * sgn * 0.05 - UP + tt * 0.05
        return d

    for d in _directions(rng, n_fronds, 65.0, -20.0):
        ln = frond_len * rng.uniform(0.93, 1.07)
        sag = ln * rng.uniform(0.5, 0.75)
        dl, _ = pinnate_frond(b, rng, hub, d, ln, sag, 34, 1.2 * min(1.0, ln / 4.2), 0.11,
                              hanging)  # fmt: skip
        drawn.append(dl)
    m = b.model("wax_palm", f"three_dgeo_tiles.vegetation.samerica_models.waxpalm(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "stem_h": stem_h, "stem_r": r,
             "fronds": float(n_fronds), "frond_min": min(drawn), "frond_max": max(drawn),
             "hub_y": float(hub[1])}  # fmt: skip
    return m, facts


def waxpalm(seed: int = 351) -> Model:
    """Quindío wax palm (*Ceroxylon quindiuense*): a very tall, slim, white waxy stem
    without a crownshaft, under a dense hemispheric crown of arching fronds with
    hanging pinnae."""
    return _waxpalm(seed)[0]


# --- ombú --------------------------------------------------------------------------------


def _ombu(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 13.0, 3.0)
    crown_r = min(1.6 * h, max(1.0 * h, draw(rng, 18.0, 5.0))) / 2
    r = draw(rng, 1.5, 0.5) / 2
    mound_r = min(3.0 * r, max(2.0 * r, draw(rng, 3.5, 1.5, 2.0, 7.0) / 2))
    mound_r = min(3.5, max(1.0, mound_r))
    split = draw(rng, 3.0, 1.0)
    n_roots = int(rng.integers(4, 9))
    n_limbs = int(rng.integers(4, 7))
    lumps = int(rng.integers(5, 9))
    phase = rng.uniform(0, 2 * math.pi)
    amp = [rng.uniform(0.06, 0.16) for _ in range(3)]
    # the trunk and its mound: a loft, swelling from about 1 m down, lumpy round
    k = 32
    rows = []
    for y in np.r_[np.linspace(0.0, 1.2, 8) ** 1.3 / 1.2**0.3, np.linspace(1.6, split, 3)]:
        # a rounded mound: 1 at the ground, 0 from about 1.2 m up
        s = math.sqrt(max(0.0, 1.0 - (y / 1.2) ** 1.5))
        rr = r + (mound_r - r) * s
        ring = []
        for j in range(k):
            a = 2 * math.pi * j / k
            g = 1.0 + s * (amp[0] * math.sin(lumps * a + phase) + amp[1] * math.sin(
                (lumps - 2) * a + 2 * phase) + amp[2] * math.cos(3 * a))  # fmt: skip
            ring.append(np.array([math.cos(a) * rr * g, y, math.sin(a) * rr * g]))
        rows.append(ring)
    loft(b, BARK, np.array(rows), v_scale=0.4)
    lobe(b, UP * split, (r, r * 0.5, r), 10, 3, BARK)
    # the surface roots: out from the mound, dipping into the ground
    az0 = rng.uniform(0, 2 * math.pi)
    reach = []
    for i in range(n_roots):
        az = az0 + 2 * math.pi * (i + rng.uniform(-0.25, 0.25)) / n_roots
        o = out(az)
        ln = rng.uniform(1.0, 3.0)
        rt = rng.uniform(0.12, 0.22)
        p0 = o * mound_r * 0.75 + UP * rt
        p1 = o * (mound_r + ln) + UP * 0.02
        ctrl = o * (mound_r + ln * 0.45) + UP * rt * 1.1
        b.tube(BARK, curve(p0, ctrl, p1, 5), np.linspace(rt, 0.03, 5), 6, v_scale=0.5)
        reach.append(ln)
    y_edge = split + (h - split) * rng.uniform(0.15, 0.25)

    def dome(rr: float) -> float:  # dense, rounded, low and broad
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.6)

    _, _deps, _ = cap_crown(
        b, rng, UP * (split - 0.3), n_limbs, (25.0, 50.0), crown_r, dome, r * 0.42, (8, 12),
        (crown_r * 0.2, crown_r * 0.26), 0.6, 3, bare=0.5, layer=(h - y_edge) * 0.3,
        climb=(0.3, 0.5), limb_taper=0.75, taper=0.75,
    )  # fmt: skip
    m = b.model("ombu", f"three_dgeo_tiles.vegetation.samerica_models.ombu(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "crown_r": crown_r, "trunk_d": 2 * r,
             "mound_d": 2 * mound_r, "split": split, "roots": float(n_roots),
             "root_min": min(reach), "root_max": max(reach), "limbs": float(n_limbs)}  # fmt: skip
    return m, facts


def ombu(seed: int = 361) -> Model:
    """Ombú (*Phytolacca dioica*): a stout trunk standing on a swollen, lumpy mound with
    thick surface roots, splitting low into spreading limbs under a broad, dense dome."""
    return _ombu(seed)[0]


# --- silk floss tree ---------------------------------------------------------------------


def _spine(b: Builder, base: F, n: F, length: float) -> None:
    """A conical spine: three triangles from a small base on the bark to a point along
    the outward normal ``n``."""
    t = _unit(np.cross(n, UP) + np.array([1e-6, 0.0, 0.0]))
    u = _unit(np.cross(n, t))
    w = length * 0.45
    ring = [base + (t * math.cos(a) + u * math.sin(a)) * w for a in (0.0, 2.09, 4.19)]
    tip = base + n * length
    pos, nrm = [], []
    for i in range(3):
        a, c = ring[i], ring[(i + 1) % 3]
        f = _unit(np.cross(c - a, tip - a))
        if vm.dot(f, n) < 0:
            f = -f
        pos += [a, c, tip]
        nrm += [f, f, f]
    uv = np.tile(np.array([[0.0, 0.0], [1.0, 0.0], [0.5, 1.0]]), (3, 1)) * 0.05
    tris = np.array([[0, 2, 1], [3, 5, 4], [6, 8, 7]])
    b.add(BARK, np.array(pos), np.array(nrm), uv, tris)


def _silkfloss(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 15.0, 4.0)
    r = draw(rng, 0.6, 0.2) / 2
    bole = draw(rng, 6.0, 2.0)
    crown_r = h * draw(rng, 1.0, 0.25) / 2
    bellied = rng.uniform() < 2 / 3
    belly = rng.uniform(1.15, 1.6) if bellied else rng.uniform(1.0, 1.08)
    belly_y = draw(rng, 2.0, 1.0)
    n_limbs = int(rng.integers(3, 6))
    spacing = rng.uniform(0.1, 0.2)

    def radius(y: float) -> float:  # the reference diameter above the belly; a flared foot
        s = math.exp(-(((y - belly_y) / max(belly_y * 0.8, 0.9)) ** 2))
        return r * (1.0 + (belly - 1.0) * s) * (1.0 - 0.12 * y / bole) * (
            1.0 + 0.18 * math.exp(-y / 0.35))  # fmt: skip

    ys = np.linspace(0.0, bole, 14)
    b.tube(BARK, np.array([UP * y for y in ys]), [radius(float(y)) for y in ys], 14,
           v_scale=0.4)  # fmt: skip
    top_r = radius(bole)
    lobe(b, UP * bole, (top_r, top_r * 0.5, top_r), 10, 3, BARK)
    # the spines: perfectly conical, 8-15 mm, perpendicular to the bark, every 10-20 cm
    n_sp = 0
    lens = []
    y = 0.3
    while y < bole - 0.2:
        rr = radius(y)
        for _ in range(max(1, int(2 * math.pi * rr / spacing))):
            a = rng.uniform(0, 2 * math.pi)
            yy = y + rng.uniform(-spacing / 2, spacing / 2)
            n = out(a)
            lens.append(rng.uniform(0.008, 0.015))
            _spine(b, n * (radius(yy) * 0.98) + UP * yy, n, lens[-1])
            n_sp += 1
        y += spacing
    # a broad, irregular, rounded to spreading crown (the shape a judgement): a deep,
    # domed outline, clumps at mixed heights, the limbs forking early
    y_edge = bole + (h - bole) * rng.uniform(0.05, 0.2)
    e = rng.uniform(0.6, 1.1)  # 1: a round dome; lower: fuller shoulders

    def dome(rr: float) -> float:
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** e)

    _, deps, _forks = cap_crown(
        b, rng, UP * (bole - 0.2), n_limbs, (30.0, 50.0), crown_r, dome, top_r * 0.55, (6, 11),
        (crown_r * 0.17, crown_r * 0.24), 0.65, 3, bare=0.45, layer=(h - y_edge) * 0.55,
        layer_share=0.5, climb=(0.2, 0.4), gap=1 / 7, wander=0.35,
    )  # fmt: skip
    m = b.model("silk_floss", f"three_dgeo_tiles.vegetation.samerica_models.silkfloss(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole, "crown_r": crown_r,
             "bellied": float(bellied), "belly": belly, "belly_y": belly_y,
             "spines": float(n_sp), "spacing": spacing, "spine_min": min(lens),
             "spine_max": max(lens), "limbs": float(n_limbs),
             "limb_el_min": min(deps), "limb_el_max": max(deps)}  # fmt: skip
    return m, facts


def silkfloss(seed: int = 390) -> Model:
    """Silk floss tree (*Ceiba speciosa*): a spiny trunk, pot-bellied in many trees,
    under a broad, rounded, open crown on a few ascending limbs."""
    return _silkfloss(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {
    "wax_palm": waxpalm,
    "ombu": ombu,
    "silk_floss": silkfloss,
}
