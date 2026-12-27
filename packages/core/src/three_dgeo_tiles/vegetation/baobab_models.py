# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated baobabs for the tree library, the three model forms of the M12 agent's
sourced form report (``Forms_iconic/baobabs.md``, 25 Dec 2026; main source Baum 1995, *A
systematic revision of Adansonia*, as that report gives it). Each generator draws its
tree's numbers per seed, uniformly within the report's value ± range (clipped to its range
where it gives one). The other *Adansonia* species map onto these three forms (the
report's section 4); that mapping belongs to the taxa table, not here.

- ``baobab_digitata``: *Adansonia digitata*, form D, the mature open-savanna tree:
  - 16 ± 4 m tall (10-25 m; Baum "reaching 25 m", ICRAF "10-25 m"), its crown 0.8-1.4 x
    as wide as tall (the report's ratio about 1.1, range 0.7-1.8; Lisao 2018; PROTA:
    "spreading, rounded crowns", Baum), 9-35 m across;
  - a massive, broad trunk, DBH 3.0 ± 1.0 m (the report calls a typical mature size
    unsourced; PROTA's bottle phase 2.8-5.5 m), never under 0.19 x the height (up to 4 m), so the
    slimmer trunks go only with shorter trees (a judgement), with shallow vertical flutes
    ("cylindrical
    or fluted, often buttressed", Baum) and a flare to about 1.2 x at the ground
    (unsourced), a bole of 25-40% of the height (3-8 m; ICRAF "a bole of 3-10 m");
  - 5-9 massive primary limbs (Baum "massive"; Abere 2023 a mean of seven branches)
    starting abruptly at the bole top, at 40-70 degrees from vertical, crooked and
    tapering fast with stubby secondary branches: the angles and the crookedness are
    the report's judgements, no source measures them;
  - a broad, rounded to flattened dome, fairly open in leaf (unsourced).
  The giant ring of fused stems (Patrut 2018) and the hanging fruit are left out.
- ``baobab_grandidieri``: *A. grandidieri*, form G, the slim "Avenue" tree of Morondava:
  - 25 ± 4 m tall (18-30 m; Baum "up to 25 m", Patrut 2021 "up to 25-30 m"), DBH
    3.0 ± 0.6 m;
  - a near-cylindrical column (Baum "usually single, cylindrical trunks"), its top about
    0.75-0.88 x the base's width (unsourced), clear for 75-85% of the height (unsourced;
    from the form descriptions);
  - a flat crown (Baum "flat-topped crowns; primary branches regularly distributed,
    mainly horizontal") of 6-12 near-horizontal limbs radiating in a short whorl at the
    top, with short upturned secondary branches; crown depth 10-20% of the height and
    width 12 ± 3 m (both unsourced: no canopy of a slim Avenue tree is measured).
  The corpulent Andombiry giants and the coastal dwarfs are other variants, not drawn.
- ``baobab_gregorii``: *A. gregorii*, the boab, form B:
  - 9 ± 3 m tall (5-15 m; FloraBase "5-15 m high", Baum "rarely over 10 m");
  - a bottle-shaped trunk (FloraBase), widest (2.0 ± 0.8 m) at 30-45% of the trunk's
    height and narrowing to a neck 0.5-0.6 x that just below the branches (Baum "a
    marked constriction beneath the branches"); the trunk is 50-60% of the height. These
    proportions are unsourced, as is the foot (0.75-0.9 x the widest);
  - "often with multiple trunks" (Baum): half the trees single, the rest two to four
    swollen stems fused at the base (the split is unsourced);
  - an irregular crown, "primary branches ascending, horizontal or descending" (Baum):
    stout crooked limbs from the neck at -20 to +60 degrees, the crown about as wide as
    tall (9 ± 3 m; unsourced).

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark``
for trunks and limbs, ``leaves_broadleaf`` (low-poly lobes) for the foliage, so a
leaf-habit profile can hide it: baobabs are leafless for months in the dry season, which
the phenology profiles handle; these are the in-leaf models. No new texture kinds. Bark
is built with ``Builder.tube`` and, for the fluted trunk, ``emergent_models.loft``.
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
    bark_fallback,
    clump,
    curve,
    draw,
    fluted_trunk,
    leaf_fallback,
    out,
    raw_top,
    renamed,
    spray,
)
from three_dgeo_tiles.vegetation.rosette_models import _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"


def _crooked(rng: np.random.Generator, p0: F, p1: F, ctrl: F, n: int, amp: float) -> F:
    """A crooked limb: a Bézier curve from ``p0`` through ``ctrl`` to ``p1``, kinked by up
    to ``amp`` metres at its inner points."""
    path = curve(p0, ctrl, p1, n)
    for i in range(1, n - 1):
        path[i] += rng.normal(0.0, amp / 2, 3) * math.sin(math.pi * i / (n - 1))
    return path


def _capped(path: F, radii: F, cap: float) -> tuple[F, F]:
    """``path`` and ``radii`` with a rounded cap on the end, ``cap`` of the end radius
    high, so the trunk's top is closed."""
    head = _unit(path[-1] - path[-2])
    r1 = float(radii[-1])
    ext = [path[-1] + head * r1 * cap * math.sin(a) for a in (0.6, 1.1, 1.5)]
    rr = [max(r1 * math.cos(a), r1 * 0.05) for a in (0.6, 1.1, 1.5)]
    return np.vstack([path, ext]), np.r_[radii, rr]


def _limb(b: Builder, path: F, r0: float, r1: float, sides: int, fast: float = 0.5) -> None:
    """A limb tapering from ``r0`` to ``r1``, faster near its base as ``fast`` falls
    below 1 (the radius goes with the distance along to the power ``fast``)."""
    t = np.linspace(0.0, 1.0, len(path))
    b.tube(BARK, path, r0 + (r1 - r0) * t**fast, sides, v_scale=0.5)


def _twigs(b: Builder, rng: np.random.Generator, limb: F, r0: float, crown_r: float,
           dome: Callable[[float], float], n: int, length: tuple[float, float],
           lobe_r: tuple[float, float], flat: float, per: int = 2) -> list[F]:  # fmt: skip
    """``n`` stubby secondary branches from the outer part of ``limb``, ascending to the
    crown's surface ``dome(radius)``, each with a foliage clump; plus one at the limb's
    tip. Returns the tips."""
    tips = []
    ends = [limb[-1]]
    for _ in range(n):
        i = int(rng.integers(len(limb) // 3, len(limb)))
        p = limb[i]
        d = _unit(np.array([p[0], 0.0, p[2]]) + 1e-6)
        d = _unit(d + out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.4, 1.0))
        ln = rng.uniform(*length)
        q = p + d * ln
        rq = min(float(np.hypot(q[0], q[2])), crown_r * 0.92)
        q[1] = max(p[1] + 0.4, dome(rq) - lobe_r[1] * flat * rng.uniform(1.0, 1.6))
        r_t = r0 * rng.uniform(0.2, 0.32)
        _limb(b, curve(p, (p + q) / 2 + UP * 0.3, q, 4), r_t, 0.05, 5)
        ends.append(q)
    for e in ends:
        foliage(b, rng, e + UP * 0.2, rng.uniform(*lobe_r), flat, per)
        tips.append(e)
    return tips


#: Leaf-card size in the crowns (half-width of each small spray, metres; judgement): the
#: leaf texture is one digitate leaf, so a card much bigger than this reads as one huge
#: leaf (the first gallery render, lobes 2-5 m across).
LEAF_SPRAY_M = 0.55


def foliage(b: Builder, rng: np.random.Generator, c: F, r: float, flat: float, n: int) -> None:
    """Foliage filling the volume :func:`clump` would (``n`` lobes about ``r`` across and
    ``flat`` x that tall about ``c``), drawn as many small sprays of leaf cards."""
    # the leaves draw from a jumped copy of the stream, and the stream itself advances
    # exactly as clump's lobes advanced it: trunks and limbs stay as they were per seed
    sub = np.random.Generator(rng.bit_generator.jumped())  # type: ignore[attr-defined]
    clump(Builder(), rng, c, r, flat, n)
    rng = sub
    count = max(6, round(n * (r / 1.6) ** 2 * 10))
    for _ in range(count):
        d = rng.normal(size=3)
        d *= rng.uniform(0.0, 1.0) ** (1 / 3) / max(float(vm.norm(d)), 1e-9)
        # kept inside the lobes' volume: the cards' own reach (about one spray size) is
        # taken off the height, so the crown keeps its sourced top and thickness
        p = c + np.array([d[0] * r, d[1] * max(r * flat - LEAF_SPRAY_M, 0.1), d[2] * r])
        spray(b, rng, p, LEAF_SPRAY_M * rng.uniform(0.8, 1.2), 0.5, 4, mat=LEAF)


# --- African baobab ----------------------------------------------------------------------


def _digitata(seed: int) -> tuple[Model, dict[str, float]]:
    """The African baobab and the numbers the tests check (metres, before
    normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 16.0, 4.0, 10.0, 25.0)
    crown_r = min(35.0, max(9.0, h * draw(rng, 1.1, 0.3))) / 2
    # DBH 3.0 ± 1.0 m, the lower values only on shorter trees: at least 0.19 x the height
    r = min(4.0, max(draw(rng, 3.0, 1.0), 0.19 * h)) / 2
    bole = min(8.0, max(3.0, h * draw(rng, 0.32, 0.07)))
    n_limbs = int(rng.integers(5, 10))
    flutes = int(rng.integers(6, 11))
    shoulder = bole + r * 0.6

    def radius(y: float) -> float:  # the flared foot, then a broad, slightly waisted bole
        return r * (1.0 + 0.2 * math.exp(-y / 0.8) - 0.08 * math.sin(math.pi * min(1.0, y / bole))
                    - 0.25 * max(0.0, (y - bole) / (shoulder - bole)) ** 2)  # fmt: skip

    fluted_trunk(b, shoulder, radius, flutes, lambda y: 0.07, sides=4, rows=10,
                 phase=rng.uniform(0, 2 * math.pi))  # fmt: skip
    top_r = radius(shoulder)
    lobe(b, UP * shoulder, (top_r, top_r * 0.45, top_r), 10, 4, BARK)  # the closed top
    y_edge = bole + (h - bole) * 0.3

    def dome(rr: float) -> float:
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.55)

    az0 = rng.uniform(0, 2 * math.pi)
    angles, tips = [], []
    for k in range(n_limbs):
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.25, 0.25)) / n_limbs
        o = out(az)
        a = math.radians(rng.uniform(40.0, 70.0))
        angles.append(math.degrees(a))
        reach = crown_r * rng.uniform(0.5, 0.78) - r * 0.5
        ln = reach / math.sin(a)
        p0 = o * r * 0.45 + UP * (bole + r * 0.25)
        d = o * math.sin(a) + UP * math.cos(a)
        p1 = p0 + d * ln
        rr = float(np.hypot(p1[0], p1[2]))
        p1[1] = min(p1[1], dome(rr) - 1.5)
        ctrl = p0 + d * ln * 0.45  # leaves at its angle, ascending a little at the end
        path = _crooked(rng, p0, p1, ctrl, 7, ln * 0.12)
        r0 = r * rng.uniform(0.4, 0.5)
        _limb(b, path, r0, 0.12, 9, 0.75)
        tips += _twigs(b, rng, path, r0, crown_r, dome, int(rng.integers(3, 5)), (1.5, 3.5),
                       (1.5, 2.1), 0.6, 1)  # fmt: skip
    # a few twigs up into the middle, so the dome is not hollow on top
    for _ in range(3):
        p = UP * shoulder + out(rng.uniform(0, 2 * math.pi)) * top_r * 0.3
        q = p * np.array([1.0, 0.0, 1.0]) * 2.5 + out(rng.uniform(0, 2 * math.pi)) * 1.5
        q[1] = dome(float(np.hypot(q[0], q[2]))) - 1.5
        _limb(b, curve(p, (p + q) / 2, q, 4), r * 0.15, 0.06, 5)
        foliage(b, rng, q + UP * 0.2, rng.uniform(2.0, 2.6), 0.6, 2)
    m = b.model(
        "baobab_digitata", f"three_dgeo_tiles.vegetation.baobab_models.digitata(seed={seed})"
    )
    facts = {"top": raw_top(b), "height": h, "crown_r": crown_r, "dbh": 2 * r, "bole": bole,
             "limbs": float(n_limbs), "limb_angle_min": min(angles),
             "limb_angle_max": max(angles)}  # fmt: skip
    return m, facts


def digitata(seed: int = 261) -> Model:
    """African baobab (*Adansonia digitata*): a massive, broad, fluted trunk with five to
    nine crooked, fast-tapering limbs under a broad, rounded crown."""
    return renamed(_digitata(seed)[0], {BARK: "bark_adansonia", LEAF: "leaves_adansonia"})


# --- Grandidier's baobab ---------------------------------------------------------------


def _grandidieri(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 25.0, 4.0, 18.0, 30.0)
    r = draw(rng, 3.0, 0.6) / 2
    taper = rng.uniform(0.75, 0.88)
    col = h * rng.uniform(0.75, 0.85)
    crown_r = draw(rng, 12.0, 3.0) / 2
    n_limbs = int(rng.integers(6, 13))
    ts = np.linspace(0.0, 1.0, 10)
    path = np.array([UP * col * t for t in ts])
    radii = r * (1.0 + (taper - 1.0) * ts + 0.06 * np.exp(-ts * col / 0.8))
    path, radii = _capped(path, radii, 0.45)
    b.tube(BARK, path, radii, 16, v_scale=0.4)
    top_r = r * taper
    crown_top = h

    def dome(rr: float) -> float:  # a thin, flat crown
        q = min(1.0, rr / crown_r)
        return crown_top - 0.6 * (h - col) * q**4

    az0 = rng.uniform(0, 2 * math.pi)
    elev = []
    for k in range(n_limbs):  # a short whorl of near-horizontal limbs at the top
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n_limbs
        o = out(az)
        y0 = col - rng.uniform(0.0, 0.8)
        p0 = o * top_r * 0.6 + UP * y0
        reach = max(1.5, crown_r * rng.uniform(0.75, 0.95) - top_r * 0.6)
        rise = rng.uniform(-0.05, 0.18) * reach
        p1 = p0 + o * reach + UP * rise
        elev.append(math.degrees(math.atan2(rise, reach)))
        path_l = _crooked(rng, p0, p1, (p0 + p1) / 2 + UP * 0.2, 5, 0.25)
        r0 = top_r * rng.uniform(0.18, 0.28)
        _limb(b, path_l, r0, 0.08, 7)
        # short upturned secondaries carrying the thin, flat layer of foliage
        for t in (0.45, 0.75, 1.0):
            p = path_l[int(t * (len(path_l) - 1))]
            q = p + out(az + rng.uniform(-0.6, 0.6)) * rng.uniform(0.4, 1.0)
            q[1] = max(p[1] + 0.5, dome(float(np.hypot(q[0], q[2]))) - rng.uniform(0.8, 1.2))
            _limb(b, curve(p, p + (q - p) * np.array([0.3, 0.0, 0.3]), q, 4), r0 * 0.35, 0.04, 5)
            foliage(b, rng, q + UP * 0.15, rng.uniform(1.0, 1.5), 0.5, 2)
    for _ in range(3):  # tufts over the column's top
        q = out(rng.uniform(0, 2 * math.pi)) * top_r * rng.uniform(0.0, 0.7)
        q[1] = dome(float(np.hypot(q[0], q[2]))) - 1.0
        p = q * np.array([0.5, 0.0, 0.5]) + UP * (col + top_r * 0.3)
        _limb(b, np.array([p, (p + q) / 2, q]), top_r * 0.12, 0.04, 5)
        foliage(b, rng, q + UP * 0.15, rng.uniform(1.2, 1.6), 0.5, 2)
    m = b.model(
        "baobab_grandidieri",
        f"three_dgeo_tiles.vegetation.baobab_models.grandidieri(seed={seed})",
    )
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "taper": taper, "column": col,
             "crown_r": crown_r, "limbs": float(n_limbs), "limb_elev_min": min(elev),
             "limb_elev_max": max(elev)}  # fmt: skip
    return m, facts


def grandidieri(seed: int = 271) -> Model:
    """Grandidier's baobab (*Adansonia grandidieri*): a tall, near-cylindrical column
    with a thin, flat crown of near-horizontal limbs radiating from its top."""
    return renamed(_grandidieri(seed)[0], {BARK: "bark_grandidieri", LEAF: "leaves_adansonia"})


# --- boab ------------------------------------------------------------------------------


def _bottle(y: float, t_h: float, r_max: float, at: float, neck: float, foot: float) -> float:
    """The bottle's radius at height ``y`` of a trunk ``t_h`` tall: ``foot`` x ``r_max``
    at the ground, ``r_max`` at ``at`` of the height, ``neck`` x ``r_max`` at the top."""
    u = y / t_h
    if u <= at:
        s = 0.5 - 0.5 * math.cos(math.pi * u / at)
        return r_max * (foot + (1.0 - foot) * s)
    s = 0.5 - 0.5 * math.cos(math.pi * min(1.0, (u - at) / (1.0 - at)))
    return r_max * (1.0 - (1.0 - neck) * s)


def _gregorii(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 9.0, 3.0, 5.0, 15.0)
    t_h = h * rng.uniform(0.5, 0.6)
    r_max = draw(rng, 2.0, 0.8) / 2
    at = rng.uniform(0.3, 0.45)
    neck = rng.uniform(0.5, 0.6)
    foot = rng.uniform(0.75, 0.9)
    crown_r = draw(rng, 9.0, 3.0) * min(1.3, max(0.7, h / 9.0)) / 2
    habit = rng.uniform()
    n_stems = 1 if habit < 0.5 else int(rng.integers(2, 5))
    y_edge = t_h + (h - t_h) * 0.2

    def dome(rr: float) -> float:  # irregular: the clumps wander about this surface
        q = min(1.0, rr / crown_r)
        return float(y_edge + (h - y_edge) * (1.0 - q**2) ** 0.5)

    az0 = rng.uniform(0, 2 * math.pi)
    necks = []
    for k in range(n_stems):
        if n_stems == 1:
            base, lean, rm_k, th_k = np.zeros(3), np.zeros(3), r_max, t_h
        else:  # swollen stems fused at the base, parting as they rise
            az = az0 + 2 * math.pi * (k + rng.uniform(-0.15, 0.15)) / n_stems
            rm_k = r_max * rng.uniform(0.6, 0.78)
            base = out(az) * rm_k * rng.uniform(0.45, 0.7)
            lean = out(az) * math.tan(math.radians(rng.uniform(4.0, 12.0)))
            th_k = t_h * rng.uniform(0.85, 1.05)
        ys = np.linspace(0.0, th_k, 12)
        path = np.array([base + lean * y + UP * y for y in ys])
        radii = np.array([_bottle(float(y), th_k, rm_k, at, neck, foot) for y in ys])
        b.tube(BARK, path, radii, 16, v_scale=0.4)
        top = path[-1]
        r_n = radii[-1]
        necks.append(r_n / rm_k)
        n_l = int(rng.integers(5, 9)) if n_stems == 1 else int(rng.integers(3, 6))
        laz = rng.uniform(0, 2 * math.pi)
        hub = top + UP * r_n * 0.6
        b.tube(BARK, np.array([top - UP * 0.05, hub]), np.array([r_n, r_n * 0.85]), 12)
        for j in range(n_l):  # stout crooked limbs at mixed angles
            az = laz + 2 * math.pi * (j + rng.uniform(-0.3, 0.3)) / n_l
            o = out(az)
            el = math.radians(rng.uniform(-20.0, 60.0))
            p0 = hub + o * r_n * 0.4 - UP * r_n * 0.3
            reach = max(1.0, crown_r * rng.uniform(0.45, 0.85) - float(np.hypot(p0[0], p0[2])))
            ln = reach / math.cos(el)
            p1 = p0 + (o * math.cos(el) + UP * math.sin(el)) * ln
            p1[1] = min(p1[1], h - 1.2)
            ctrl = p0 + (o * math.cos(el) + UP * math.sin(el)) * ln * 0.5
            path_l = _crooked(rng, p0, p1, ctrl, 6, ln * 0.15)
            r0 = r_n * rng.uniform(0.35, 0.5)
            _limb(b, path_l, r0, 0.06, 7)
            _twigs(b, rng, path_l, r0, crown_r, lambda rr: dome(rr) + rng.uniform(-1.0, 0.5),
                   int(rng.integers(1, 4)), (0.8, 2.0), (1.0, 1.7), 0.7)  # fmt: skip
    m = b.model(
        "baobab_gregorii", f"three_dgeo_tiles.vegetation.baobab_models.gregorii(seed={seed})"
    )
    facts = {"top": raw_top(b), "height": h, "trunk_h": t_h, "r_max": r_max, "bulge_at": at,
             "neck": neck, "foot": foot, "stems": float(n_stems), "habit": habit,
             "crown_r": crown_r}  # fmt: skip
    return m, facts


def gregorii(seed: int = 281) -> Model:
    """Boab (*Adansonia gregorii*): a bottle-shaped trunk swelling low and narrowing to a
    neck under the branches, often several stems fused at the base, with an irregular
    crown of stout limbs at mixed angles."""
    return renamed(_gregorii(seed)[0], {BARK: "bark_adansonia", LEAF: "leaves_adansonia"})


#: Model name to a zero-argument maker, for the library's registration.
#: Baobab bark and leaves (photo textures from A. digitata, the M12 agent's batch 11;
#: one texture for all three, A. grandidieri's redder bark by a warmer material colour).
MATERIALS: dict[str, dict[str, Any]] = {
    "bark_adansonia": {"texture": "bark_adansonia.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_grandidieri": {
        "texture": "bark_adansonia.png",
        "alpha": False,
        "color": [1.0, 0.88, 0.8, 1],
    },
    "leaves_adansonia": {"texture": "leaf_adansonia.png", "alpha": True, "color": [1, 1, 1, 1]},
}
TEXTURES: dict[str, Callable[[], bytes]] = {
    "bark_adansonia.png": bark_fallback((150, 128, 116), 26),  # smooth grey-red
    "leaf_adansonia.png": leaf_fallback("broadleaf", 26),
}

MODELS: dict[str, Callable[[], Model]] = {
    "baobab_digitata": digitata,
    "baobab_grandidieri": grandidieri,
    "baobab_gregorii": gregorii,
}
