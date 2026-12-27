# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated rainforest emergents for the tree library: kapok, angelim vermelho and
shihuahuaco, drawn after the M12 agent's sourced form report (``Forms_iconic/
emergents.md``, 25 Dec 2026). Each generator draws its tree's numbers per seed within the
report's proposed value and ± range (uniformly, clipped to the report's range where it
gives one), so a stand of one species varies as the report says it should.

- ``ceiba_emergent``: *Ceiba pentandra*, the forest-emergent form (var. *caribaea*):
  - top 50 ± 8 m (40-60 m; PROTA, Gibbs & Semir 2003, Lum Young 2003);
  - a straight, cylindrical, unforked bole, DBH 1.6 ± 0.5 m (PROTA "bole branchless for
    up to 35 m, straight, usually cylindrical");
  - 4-9 large plank buttresses (6 typical; Lum Young 2003 counted nine on the Moruga
    tree), mostly 3-5 m high where they meet the trunk, reaching 2.5 ± 1 m from it at the
    ground (PROTA "large plank-like buttresses up to 3(-8) m high"), with a gently
    concave top edge, each running on as a surface root for several metres. One tree in
    five has one plank 6-8 m high and one in 20 a giant of 10-13 m (Moruga's tallest is
    13 m); those shares are judgements. The plank thickness (0.2-0.32 m) is within the
    report's estimate (0.2-0.4 m), not a sourced figure;
  - branches in whorls of 3, horizontal or ascending (PROTA, PROSEA): 3-5 tiers of
    3-limb whorls; each limb leaves at 70-90 degrees from vertical and rises towards
    its tip (the angles are read from "horizontal or ascending", not measured);
  - a flat, spreading umbrella crown (PROTA), 0.5-0.7 x the height across (the
    report's reading of the Barro Colorado allometry, Martínez Cano 2019) and 12 ± 4 m
    deep (estimate), its foliage open ("light crown", ICRAF) and clumped at the limb ends.
  The clear bole is derived so the lowest whorl sits 2-7 m below the crown's foliage,
  clipped to the report's 18-35 m (25 ± 7 m): a modelling choice that keeps the limbs
  near horizontal at the trunk. Bark spines (1-1.5 cm) matter only close up and are not
  drawn.
- ``dinizia_emergent``: *Dinizia excelsa*, the typical emergent (not the 75-88 m Jari
  giants):
  - top 55 ± 7 m (45-65 m; Lewis 2017 "(15-)30-60 m+", Embrapa 2004);
  - a cylindrical bole 20 ± 4 m (15-25 m; Lewis 2017 "bole of larger specimens
    15-22.5 m"), DBH 1.5 ± 0.4 m (0.8-2.0 m);
  - a fluted base ("always fluted ... never plank roots", Embrapa 2004): the trunk's foot
    is grooved, and 4-8 thick, round-topped buttresses (5 typical; the count is the
    report's estimate) 4.5 ± 1 m tall (Lewis 2017 "to 4-5 m tall") reaching 1.5 ± 0.7 m
    (estimate) run on as raised, laterally compressed surface roots up to 0.8 m high
    for several metres (Lewis 2017, after Zarucchi et al. 2936);
  - a ring of shed bark plates on the ground at the base (Embrapa 2004; Lorenzi via
    Useful Tropical Plants);
  - a spreading, open crown (Lewis 2017; Lorenzi): a broad, flattish dome on 3-5 very
    thick main limbs that leave the bole top at 35-60 degrees from vertical. The crown's
    width (about 0.5 x the height), depth (15 ± 5 m), the limb count and angles are the
    report's estimates: no measured crown exists;
  - fine, feathery bipinnate foliage (Lewis 2017: leaflets 12-25 mm), still open with
    sky gaps: three-dimensional clouds of fine-leaf cards at the twig ends and part-way
    along the twigs, about one tip cloud in eight skipped.
  The pale bark with brick-red plate scars is a texture matter, not drawn here.
- ``dipteryx_emergent``: *Dipteryx micrantha* (shihuahuaco), species in the broad sense:
  - top 42 ± 6 m (32-50 m; Aldana 2016 to 40 m; press reports near 50 m);
  - a cylindrical bole with basal buttresses (Honorio 2018, Aldana 2016 "fuste
    cilíndrico con aletas basales"), DBH 1.3 ± 0.4 m (0.8-2.0 m), clear bole 18 ± 5 m
    (estimate);
  - 3-7 modest, thick buttresses (5 typical, estimate), 2.5 ± 1 m high (to 4 m) reaching
    1.5 ± 0.7 m (estimate): smaller than the kapok's;
  - a broad, hemispherical to flattened dome about 0.7 x the height across (the report's
    estimate from a press figure and the *D. oleifera* allometry of Martínez Cano 2019),
    on 3-5 heavy limbs at 30-50 degrees from vertical (estimate; Mongabay 2024: a fallen
    trunk "se ramifica en cuatro brazos"), with dense foliage.

Each model is an :class:`instancing.Model` in metres, trunk base at the origin, y up; the
library normalises it to ``REF_HEIGHT_M``. Materials (``instancing.MATERIALS``): ``bark``
for trunks, buttresses and limbs; ``leaves_broadleaf`` (kapok, shihuahuaco) or
``leaves_fine`` (angelim) for the foliage, so a leaf-habit profile can hide it. No new
texture kinds. Seasonal leaf loss (the kapok's 10-14 leafless weeks) is the phenology
profiles' business: these are the in-leaf models.

Bark is built with ``Builder.tube`` and, where the section is not round (buttress fins,
the fluted foot), with :func:`loft`, which keeps the tube's winding and normals.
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
from three_dgeo_tiles.vegetation.rosette_models import _unit
from three_dgeo_tiles.vegetation.tiered_models import card

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"
FINE = "leaves_fine"


# --- shared helpers (also used by stiltpalm_models and baobab_models) --------------------


def draw(rng: np.random.Generator, centre: float, spread: float, lo: float | None = None,
         hi: float | None = None) -> float:  # fmt: skip
    """A per-tree value: uniform in ``centre`` ± ``spread``, clipped to ``[lo, hi]``."""
    v = float(rng.uniform(centre - spread, centre + spread))
    if lo is not None:
        v = max(lo, v)
    if hi is not None:
        v = min(hi, v)
    return v


def out(az: float) -> F:
    """The horizontal unit vector at azimuth ``az``."""
    return np.array([math.cos(az), 0.0, math.sin(az)])


def curve(p0: F, p1: F, p2: F, n: int) -> F:
    """A quadratic Bézier curve from ``p0`` through the control point ``p1`` to ``p2``."""
    t = np.linspace(0.0, 1.0, n)[:, None]
    c: F = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
    return c


def loft(b: Builder, mat: str, rows: F, v_scale: float = 0.5) -> None:
    """A closed surface through ``rows`` (n x k x 3): row ``i`` is a closed loop of ``k``
    points, the rows run along the surface. Triangles and normals follow
    ``Builder.tube`` (the stored normal points out, against the triangles' own winding,
    as bark is one-sided and the library's axes mirror the winding). UV: u round the
    loop, v the distance along the rows."""
    rows = np.asarray(rows, dtype=np.float64)

    def geo(r: F) -> F:
        d_i = np.gradient(r, axis=0)
        d_k = (np.roll(r, -1, axis=1) - np.roll(r, 1, axis=1)) / 2
        g: F = np.cross(d_i, d_k)
        return g

    g = geo(rows)
    centre = rows.mean(axis=1, keepdims=True)
    if float(np.sum(g * (rows - centre))) > 0:  # the winding's normal must point in
        rows = rows[:, ::-1]
        g = geo(rows)
    n, k, _ = rows.shape
    nrm = -g
    ln = vm.norm(nrm, axis=2, keepdims=True)
    fallback = rows - centre
    fallback /= np.maximum(vm.norm(fallback, axis=2, keepdims=True), 1e-9)
    nrm = np.where(ln > 1e-12, nrm / np.maximum(ln, 1e-12), fallback)
    pos = np.concatenate([rows, rows[:, :1]], axis=1)
    nrm = np.concatenate([nrm, nrm[:, :1]], axis=1)
    mid = rows.mean(axis=1)
    dist = np.r_[0.0, np.cumsum(vm.norm(np.diff(mid, axis=0), axis=1))]
    uu, vv = np.meshgrid(np.arange(k + 1) / k, dist * v_scale)
    uv = np.stack([uu, vv], axis=-1)
    tris = []
    for i in range(n - 1):
        for j in range(k):
            a0 = i * (k + 1) + j
            b0 = a0 + k + 1
            tris += [[a0, b0, a0 + 1], [a0 + 1, b0, b0 + 1]]
    b.add(mat, pos.reshape(-1, 3), nrm.reshape(-1, 3), uv.reshape(-1, 2), np.array(tris))


def _fin_section(t: float, h: float, round_top: float) -> list[tuple[float, float]]:
    """A buttress's cross-section, ``t`` thick and ``h`` tall, as (across, up) points:
    straight sides, a top rounded over ``round_top`` of the height, closed along the
    ground."""
    s = h * (1.0 - round_top)
    pts = [(-t / 2, 0.0), (-t / 2, s)]
    for a in (150.0, 120.0, 90.0, 60.0, 30.0):
        r = math.radians(a)
        pts.append((t / 2 * math.cos(r), s + h * round_top * math.sin(r)))
    pts += [(t / 2, s), (t / 2, 0.0), (0.0, 0.0)]
    return pts


def buttress(b: Builder, rng: np.random.Generator, az: float, r_trunk: float, height: float,
             reach: float, thick: float, root_len: float, root_h: float,
             round_top: float = 0.2, sinuous: float = 0.0, concave: float = 1.8) -> F:  # fmt: skip
    """One buttress at azimuth ``az``: a fin from inside the trunk (radius ``r_trunk``),
    ``height`` tall where it meets the trunk, its top edge falling in a concave curve to
    ``root_h`` at ``reach`` beyond the trunk's surface, then running on as a surface root
    ``root_len`` long, ``root_h`` high and sinking into the ground. ``thick`` is its
    thickness at the trunk (two thirds of that at the foot); ``round_top`` how rounded its
    top is (a thin plank about 0.2, a fluted ridge 0.5); ``sinuous`` a sideways wander in
    metres; ``concave`` how fast the top edge falls near the trunk (1 is straight, higher
    falls faster). Returns the foot (where the root ends)."""
    o = out(az)
    side = np.cross(o, UP)
    wob = rng.uniform(-1.0, 1.0) * sinuous
    rows = []
    n_b, n_r = 8, 4
    s0, s1 = r_trunk * 0.55, r_trunk + reach
    span = s1 + root_len - s0
    for i in range(n_b + n_r):
        if i < n_b:
            u = i / (n_b - 1)
            s = s0 + (s1 - s0) * u
            q = min(1.0, max(0.0, (s - r_trunk) / reach))
            h = root_h + (height - root_h) * (1.0 - q) ** concave  # the concave top edge
            t = thick * (1.0 - 0.35 * q)
        else:
            u = (i - n_b + 1) / n_r
            s = s1 + root_len * u
            h = root_h * (1.0 - u**3) + 0.04 * u**3  # high for most of its length
            t = thick * 0.65 * (1.0 - 0.6 * u)
        h, t = max(h, 0.04), max(t, 0.04)
        bend = side * wob * math.sin(math.pi * (s - s0) / span)
        c = o * s + bend
        rows.append([c + side * x + UP * y for x, y in _fin_section(t, h, round_top)])
    loft(b, BARK, np.array(rows), v_scale=0.3)
    foot: F = o * (s1 + root_len)
    return foot


def fluted_trunk(b: Builder, height: float, radius: Callable[[float], float], flutes: int,
                 depth: Callable[[float], float], sides: int = 4, rows: int = 10,
                 phase: float = 0.0) -> None:  # fmt: skip
    """A trunk ``height`` tall with ``radius(y)`` and ``flutes`` grooves whose relative
    depth is ``depth(y)`` (0 = round): a loft, ``sides`` points per flute."""
    k = flutes * sides
    out_rows = []
    for y in np.linspace(0.0, height, rows):
        r, d = radius(float(y)), depth(float(y))
        ring = []
        for j in range(k):
            a = phase + 2 * math.pi * j / k
            g = 1.0 - d * (0.5 - 0.5 * math.cos(flutes * (a - phase)))
            ring.append(np.array([math.cos(a) * r * g, y, math.sin(a) * r * g]))
        out_rows.append(ring)
    loft(b, BARK, np.array(out_rows), v_scale=0.4)


def raw_top(b: Builder) -> float:
    """The highest point of everything built so far, before normalisation."""
    return max(float(np.concatenate(p[0])[:, 1].max()) for p in b.parts.values())


def clump(b: Builder, rng: np.random.Generator, c: F, r: float, flat: float, n: int,
          mat: str = LEAF) -> None:  # fmt: skip
    """A clump of ``n`` flattened foliage lobes about ``c``, each about ``r`` across
    (half-width) and ``flat`` x that tall."""
    for k in range(n):
        off = out(rng.uniform(0, 2 * math.pi)) * r * (0.0 if k == 0 else rng.uniform(0.4, 0.8))
        rr = r * rng.uniform(0.75, 1.0)
        radii = (rr, rr * flat * rng.uniform(0.85, 1.15), rr * rng.uniform(0.8, 1.0))
        lobe(b, c + off + UP * rng.uniform(-0.2, 0.3) * r * flat, radii, 8, 4, mat)


def spray(b: Builder, rng: np.random.Generator, c: F, r: float, flat: float, n: int,
          mat: str = FINE) -> None:  # fmt: skip
    """A three-dimensional cloud of ``n`` fine-leaf cards about ``c``, filling an
    ellipsoid ``r`` across (half-width) and ``flat`` x that tall: each card points out
    from the centre, tilted within 40 degrees of horizontal and rolled about its own axis,
    so the cloud reads as feathery foliage from any side (the alpha-cut texture carries
    the small leaflets)."""
    for _ in range(n):
        az = rng.uniform(0, 2 * math.pi)
        rad = r * math.sqrt(rng.uniform(0.0, 1.0)) * 0.6
        base = c + out(az) * rad + UP * rng.uniform(-0.5, 0.5) * r * flat
        el = math.radians(rng.uniform(-25.0, 40.0))
        along = out(az + rng.uniform(-0.6, 0.6)) * math.cos(el) + UP * math.sin(el)
        roll = rng.uniform(-1.0, 1.0)
        flat_side = np.cross(along, UP)
        flat_side = _unit(flat_side) if vm.norm(flat_side) > 1e-6 else out(az + 1.6)
        across = _unit(
            flat_side * math.cos(roll) + _unit(np.cross(flat_side, along)) * math.sin(roll)
        )
        card(b, mat, base, along, across, r * rng.uniform(0.6, 0.95), r * rng.uniform(0.4, 0.6))


def _limb(b: Builder, path: F, r0: float, r1: float, sides: int) -> None:
    b.tube(BARK, path, np.linspace(r0, r1, len(path)), sides, v_scale=0.5)


# --- kapok -------------------------------------------------------------------------------


def _ceiba(seed: int) -> tuple[Model, dict[str, float]]:
    """The kapok and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 50.0, 8.0, 40.0, 60.0)
    r = draw(rng, 1.6, 0.5, 1.0, 2.4) / 2
    depth = draw(rng, 12.0, 4.0)
    crown_r = h * rng.uniform(0.5, 0.7) / 2
    bole = min(35.0, max(18.0, h - depth - rng.uniform(2.0, 7.0)))
    n_b = int(np.clip(round(rng.normal(6.0, 1.3)), 4, 9))
    # plank heights: mostly 3-5 m; one tree in five has one plank 6-8 m high, one in 20 a
    # giant of 10-13 m (PROTA "up to 3(-8) m"; Moruga's tallest 13 m)
    tall = rng.uniform()
    tallest = rng.uniform(10.0, 13.0) if tall < 0.05 else rng.uniform(6.0, 8.0)
    reach = draw(rng, 2.5, 1.0, 1.0, 4.0)
    tiers = int(rng.integers(3, 6))
    # the buttresses: thin planks, evenly spread round the trunk with some wander
    az0 = rng.uniform(0, 2 * math.pi)
    heights = []
    for k in range(n_b):
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.22, 0.22)) / n_b
        hk = tallest if (k == 0 and tall < 0.2) else draw(rng, 4.0, 1.0)
        heights.append(hk)
        rk = reach * rng.uniform(0.8, 1.15) * (1.3 if hk > 5.5 else 1.0)
        buttress(b, rng, az, r, hk, rk, rng.uniform(0.2, 0.32), rng.uniform(3.0, 6.0),
                 rng.uniform(0.25, 0.45), 0.1, sinuous=0.35, concave=1.15)  # fmt: skip
    # the bole: cylindrical, little taper, a slight flare among the buttresses
    ys = np.linspace(0.0, bole, 9)
    b.tube(BARK, np.array([UP * y for y in ys]),
           r * (0.82 + 0.18 * (1 - ys / bole)) + r * 0.25 * np.exp(-ys / 1.5), 12,
           v_scale=0.4)  # fmt: skip
    # the leader above the bole, carrying the whorls
    y_last = h - depth * 0.55
    tier_y = [bole + (y_last - bole) * (k / (tiers - 1)) ** 0.9 for k in range(tiers)]
    lead = np.array([UP * y for y in np.linspace(bole - 0.5, y_last + 1.5, 6)])
    _limb(b, lead, r * 0.82, r * 0.25, 10)
    lobe(b, UP * (y_last + 2.2), (crown_r * 0.22, 1.2, crown_r * 0.22), 9, 4)
    limbs = 0
    taz = rng.uniform(0, 2 * math.pi)
    for k, y0 in enumerate(tier_y):
        f = k / (tiers - 1)
        taz += math.pi / 3 + rng.uniform(-0.3, 0.3)  # each whorl turned from the last
        for j in range(3):  # a whorl of three limbs
            az = taz + 2 * math.pi * j / 3 + rng.uniform(-0.2, 0.2)
            o, side = out(az), np.cross(out(az), UP)
            ln = crown_r * (0.92 - 0.45 * f) * rng.uniform(0.85, 1.0)
            tip_y = h - 2.5 - depth * 0.22 * (1 - f) * rng.uniform(0.5, 1.0)
            rise = max(0.5, tip_y - y0)
            a = rng.uniform(0.0, 0.3)  # 0: leaves horizontal; 0.3: about 75 degrees
            wob = rng.uniform(-1.0, 1.0) * ln * 0.06
            ts = np.linspace(0.0, 1.0, 8)
            path = np.array([o * (r * 0.5 + ln * t) + side * wob * math.sin(math.pi * t)
                             + UP * (y0 + rise * (a * t + (1 - a) * t * t))
                             for t in ts])  # fmt: skip
            r0 = r * 0.42 * (1 - 0.4 * f)
            _limb(b, path, r0, 0.12, 7)
            limbs += 1
            clump(b, rng, path[-1] + UP * 0.9, rng.uniform(2.8, 3.6), 0.38, 2)
            for _ in range(int(rng.integers(2, 4))):  # secondary limbs, foliage at the ends
                t = rng.uniform(0.45, 0.85)
                p = path[int(t * (len(path) - 1))]
                d = _unit(o * rng.uniform(0.4, 0.9) + side * rng.choice([-1.0, 1.0])
                          * rng.uniform(0.5, 1.0))  # fmt: skip
                ln2 = ln * rng.uniform(0.25, 0.4)
                end = p + d * ln2 + UP * min(rng.uniform(1.0, 3.0), max(0.3, tip_y - p[1]))
                _limb(b, curve(p, (p + end) / 2 + UP * 0.6, end, 4), r0 * 0.4, 0.06, 4)
                clump(b, rng, end + UP * 0.8, rng.uniform(2.2, 3.0), 0.4, 2)
    m = b.model("ceiba_emergent", f"three_dgeo_tiles.vegetation.emergent_models.ceiba(seed={seed})")
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole, "depth": depth,
             "crown_r": crown_r, "buttresses": float(n_b), "buttress_h": max(heights),
             "buttress_median": float(np.median(heights)),
             "reach": reach, "tiers": float(tiers), "limbs": float(limbs)}  # fmt: skip
    return m, facts


def renamed(model: Model, names: dict[str, str]) -> Model:
    """``model`` with its parts' materials renamed by ``names`` (a species' own bark and
    leaf materials over the shared ones the builders draw with)."""
    import dataclasses

    parts = tuple(dataclasses.replace(q, name=names.get(q.name, q.name)) for q in model.parts)
    return dataclasses.replace(model, parts=parts)


def bark_fallback(base: tuple[int, int, int], seed: int) -> Callable[[], bytes]:
    """A generated bark texture, made when called. The import waits until then: these
    are built at module level, and ``instancing`` imports the form modules itself."""

    def make() -> bytes:
        from three_dgeo_tiles.vegetation.instancing import bark_texture

        return bark_texture(seed=seed, base=base)

    return make


def leaf_fallback(kind: str, seed: int) -> Callable[[], bytes]:
    """A generated leaf texture, made when called (see :func:`bark_fallback`)."""

    def make() -> bytes:
        from three_dgeo_tiles.vegetation.instancing import leaf_texture

        return leaf_texture(kind, seed=seed)

    return make


def ceiba(seed: int = 211) -> Model:
    """Kapok (*Ceiba pentandra*), forest emergent: plank buttresses, a long clear
    cylindrical bole and a flat umbrella crown on tiers of three-limb whorls."""
    return renamed(_ceiba(seed)[0], {BARK: "bark_ceiba", LEAF: "leaves_ceiba"})


# --- dome crowns (angelim vermelho, shihuahuaco) ------------------------------------------


def _dome_crown(b: Builder, rng: np.random.Generator, base: F, n_main: int,
                angles: tuple[float, float], crown_r: float, dome: Callable[[float], float],
                main_r: float, leaf: str, lobe_r: tuple[float, float], flat: float,
                per_tip: int, gap: float, layer: float,
                fork_r: tuple[float, float] = (0.2, 0.6), cards: bool = False) -> int:  # fmt: skip
    """A crown of ``n_main`` heavy limbs leaving ``base`` (the bole top) at ``angles``
    (degrees from vertical), each forking into two or three secondary limbs that end in
    twigs under the crown's surface ``dome(radius)``; foliage clumps sit at the twig ends,
    ``gap`` of them skipped (sky gaps) and some dropped up to ``layer`` metres into the
    crown. The forks sit between ``fork_r`` of the crown's radius from the axis. With
    ``cards``, each clump is a cloud of fine-leaf cards (:func:`spray`) in place of
    lobes, another cloud sits half-way along most twigs, and a twig into the crown's
    middle is drawn only where it rises less than 8 m from its fork, so no long bare pole
    stands up from a low fork (the angelim's open crown). Returns the number of main limbs."""
    az0 = rng.uniform(0, 2 * math.pi)
    for i in range(n_main):
        az = az0 + 2 * math.pi * (i + rng.uniform(-0.2, 0.2)) / n_main
        o = out(az)
        a = math.radians(rng.uniform(*angles))
        # the limb climbs about half-way to the crown's lower edge at its angle
        climb = (dome(crown_r * 0.6) - base[1]) * rng.uniform(0.45, 0.65)
        rf = min(crown_r * fork_r[1], max(crown_r * fork_r[0], climb * math.tan(a)))
        fork = base + o * rf + UP * (rf / math.tan(a))
        fork[1] = min(fork[1], dome(rf) - 4.0)
        start = base - UP * 1.5
        _limb(b, curve(start, (start + fork) / 2 - UP * rf * 0.1, fork, 6), main_r,
              main_r * 0.7, 9)  # fmt: skip
        # one twig up into the middle of the crown, so its top is not hollow
        ends: list[F] = []
        mids: list[F] = []
        ra = rf * rng.uniform(0.3, 0.7)  # inward of the fork, near straight up
        mid_end = (
            base * np.array([1.0, 0.0, 1.0]) + o * ra + UP * (dome(ra) - lobe_r[1] * flat * 1.2)
        )
        if not cards or mid_end[1] - fork[1] < 8.0:
            ends.append(mid_end)
            _limb(b, curve(fork, (fork + mid_end) / 2 + UP * 1.0, mid_end, 4),
                  main_r * 0.35, 0.08, 5)  # fmt: skip
        for _ in range(int(rng.integers(2, 4))):
            saz = az + rng.uniform(-0.6, 0.6)
            rs = max(rf + 2.0, crown_r * rng.uniform(0.55, 0.78))
            sp = base * np.array([1.0, 0.0, 1.0]) + out(saz) * rs
            sp[1] = fork[1] + (dome(rs) - fork[1]) * rng.uniform(0.4, 0.55)
            _limb(b, curve(fork, (fork + sp) / 2 + UP * 1.2, sp, 5), main_r * 0.55,
                  main_r * 0.3, 6)  # fmt: skip
            for _ in range(int(rng.integers(5, 8) if cards else rng.integers(3, 5))):
                taz = saz + rng.uniform(-0.45, 0.45)
                rt = min(crown_r * 0.88, rs * rng.uniform(0.7, 1.4))
                tip = base + out(taz) * rt
                tip[1] = dome(rt) - lobe_r[1] * flat * rng.uniform(0.9, 1.3)
                if rng.uniform() < 0.3:
                    tip[1] -= rng.uniform(0.0, layer)  # an inner layer
                twig = curve(sp, (sp + tip) / 2 + UP * 0.8, tip, 4)
                _limb(b, twig, main_r * 0.25, 0.05, 4)
                ends.append(tip)
                mids.append((twig[1] + twig[2]) / 2)
        for e in ends:
            if rng.uniform() < gap:
                continue
            if cards:
                spray(b, rng, e + UP * 0.3, rng.uniform(*lobe_r), flat, per_tip, leaf)
            else:
                clump(b, rng, e + UP * 0.3, rng.uniform(*lobe_r), flat, per_tip, leaf)
        if cards:
            for e in mids:
                if rng.uniform() < 0.85:
                    spray(b, rng, e + UP * 0.4, lobe_r[0] * 0.75, flat, max(4, per_tip // 2),
                          leaf)  # fmt: skip
    return n_main


def _dinizia(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 55.0, 7.0, 45.0, 65.0)
    r = draw(rng, 1.5, 0.4, 0.8, 2.0) / 2
    bole = draw(rng, 20.0, 4.0, 15.0, 25.0)
    depth = draw(rng, 15.0, 5.0)
    crown_r = h * rng.uniform(0.5, 0.62) / 2
    n_b = int(np.clip(round(rng.normal(5.0, 1.2)), 4, 8))
    b_h = draw(rng, 4.5, 1.0)
    reach = draw(rng, 1.5, 0.7, 0.6, 2.4)
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(n_b):  # thick, round-topped buttresses running on as raised roots
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n_b
        buttress(b, rng, az, r, b_h * rng.uniform(0.8, 1.05), reach * rng.uniform(0.75, 1.2),
                 rng.uniform(0.6, 0.9), rng.uniform(4.0, 8.0), rng.uniform(0.5, 0.8), 0.5,
                 sinuous=0.6)  # fmt: skip
    # the fluted foot fading into a smooth cylinder
    flutes = 2 * n_b + int(rng.integers(0, 3))
    fluted_trunk(b, b_h * 1.6, lambda y: r * (1.0 + 0.35 * math.exp(-y / 1.2)), flutes,
                 lambda y: 0.22 * max(0.0, 1.0 - y / (b_h * 1.6)), rows=8,
                 phase=az0)  # fmt: skip
    ys = np.linspace(b_h * 1.5, bole + 1.0, 7)
    b.tube(BARK, np.array([UP * y for y in ys]), r * (1.0 - 0.15 * (ys - ys[0]) / (ys[-1] - ys[0])),
           12, v_scale=0.4)  # fmt: skip
    # shed bark plates heaped round the base
    for _ in range(int(rng.integers(10, 15))):
        az = rng.uniform(0, 2 * math.pi)
        c = out(az) * (r + rng.uniform(0.3, 2.2))
        w = rng.uniform(0.25, 0.5)
        lobe(b, c + UP * 0.07, (w, 0.07, w * rng.uniform(0.5, 0.8)), 6, 3, BARK)
    y0 = h - depth

    def dome(rr: float) -> float:
        q = min(1.0, rr / crown_r)
        return float(y0 + (h - y0) * (1.0 - q**2.2) ** 0.45)

    n_main = int(rng.integers(3, 6))
    _dome_crown(b, rng, UP * bole, n_main, (35.0, 60.0), crown_r, dome, r * 0.55, FINE,
                (2.4, 3.2), 0.5, 16, 0.12, depth * 0.35, fork_r=(0.35, 0.7),
                cards=True)  # fmt: skip
    m = b.model(
        "dinizia_emergent", f"three_dgeo_tiles.vegetation.emergent_models.dinizia(seed={seed})"
    )
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole, "depth": depth,
             "crown_r": crown_r, "buttresses": float(n_b), "buttress_h": b_h, "reach": reach,
             "main_limbs": float(n_main)}  # fmt: skip
    return m, facts


def dinizia(seed: int = 221) -> Model:
    """Angelim vermelho (*Dinizia excelsa*): a smooth cylindrical bole on a fluted base
    with thick buttresses and raised surface roots, under a broad, open dome of fine,
    feathery foliage on a few huge limbs."""
    return renamed(_dinizia(seed)[0], {BARK: "bark_dinizia"})


def _dipteryx(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 42.0, 6.0, 32.0, 50.0)
    r = draw(rng, 1.3, 0.4, 0.8, 2.0) / 2
    bole = draw(rng, 18.0, 5.0)
    crown_r = h * draw(rng, 0.7, 0.12) / 2
    n_b = int(np.clip(round(rng.normal(5.0, 1.2)), 3, 7))
    b_h = draw(rng, 2.5, 1.0, 1.5, 4.0)
    reach = draw(rng, 1.5, 0.7, 0.6, 2.4)
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(n_b):  # modest, thick buttresses
        az = az0 + 2 * math.pi * (k + rng.uniform(-0.2, 0.2)) / n_b
        buttress(b, rng, az, r, b_h * rng.uniform(0.75, 1.05), reach * rng.uniform(0.75, 1.15),
                 rng.uniform(0.7, 1.2), rng.uniform(2.0, 4.0), rng.uniform(0.3, 0.5), 0.4,
                 sinuous=0.3)  # fmt: skip
    ys = np.linspace(0.0, bole + 1.0, 9)
    b.tube(BARK, np.array([UP * y for y in ys]),
           r * (1.0 - 0.15 * ys / ys[-1]) + r * 0.2 * np.exp(-ys / 1.2), 12,
           v_scale=0.4)  # fmt: skip
    y0 = bole + 0.25 * (h - bole)
    e = rng.uniform(0.3, 0.5)  # 0.5 a hemisphere, 0.3 a flattened dome

    def dome(rr: float) -> float:
        q = min(1.0, rr / crown_r)
        return float(y0 + (h - y0) * (1.0 - q**2) ** e)

    n_main = int(rng.integers(3, 6))
    _dome_crown(b, rng, UP * bole, n_main, (30.0, 50.0), crown_r, dome, r * 0.55, LEAF,
                (2.8, 3.6), 0.55, 2, 0.0, (h - y0) * 0.3)  # fmt: skip
    m = b.model(
        "dipteryx_emergent", f"three_dgeo_tiles.vegetation.emergent_models.dipteryx(seed={seed})"
    )
    facts = {"top": raw_top(b), "height": h, "dbh": 2 * r, "bole": bole, "crown_r": crown_r,
             "buttresses": float(n_b), "buttress_h": b_h, "main_limbs": float(n_main)}  # fmt: skip
    return m, facts


def dipteryx(seed: int = 231) -> Model:
    """Shihuahuaco (*Dipteryx micrantha*): a cylindrical bole on modest, thick buttresses
    under a broad, dense dome on three to five heavy limbs."""
    return renamed(_dipteryx(seed)[0], {BARK: "bark_dipteryx", LEAF: "leaves_dipteryx"})


#: Model name to a zero-argument maker, for the library's registration.
#: Species bark and leaf materials (photo textures in the library build, the M12 agent's
#: batch 11; the generated fallbacks below in their typical colours).
MATERIALS: dict[str, dict[str, Any]] = {
    "bark_ceiba": {"texture": "bark_ceiba.png", "alpha": False, "color": [1, 1, 1, 1]},
    "leaves_ceiba": {"texture": "leaf_ceiba.png", "alpha": True, "color": [1, 1, 1, 1]},
    "bark_dinizia": {"texture": "bark_dinizia.png", "alpha": False, "color": [1, 1, 1, 1]},
    "bark_dipteryx": {"texture": "bark_dipteryx.png", "alpha": False, "color": [1, 1, 1, 1]},
    "leaves_dipteryx": {"texture": "leaf_dipteryx.png", "alpha": True, "color": [1, 1, 1, 1]},
}
TEXTURES: dict[str, Callable[[], bytes]] = {
    "bark_ceiba.png": bark_fallback((150, 150, 140), 21),  # smooth pale grey
    "leaf_ceiba.png": leaf_fallback("broadleaf", 21),
    "bark_dinizia.png": bark_fallback((176, 166, 150), 22),  # pale, shedding
    "bark_dipteryx.png": bark_fallback((166, 112, 86), 23),  # salmon
    "leaf_dipteryx.png": leaf_fallback("broadleaf", 23),
}

MODELS: dict[str, Callable[[], Model]] = {
    "ceiba_emergent": ceiba,
    "dinizia_emergent": dinizia,
    "dipteryx_emergent": dipteryx,
}
