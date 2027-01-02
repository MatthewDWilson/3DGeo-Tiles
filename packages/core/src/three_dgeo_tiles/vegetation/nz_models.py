# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated *Metrosideros* trees for the tree library (New Zealand and Hawaiʻi).

- ``pohutukawa``: *Metrosideros excelsa* (and *M. robusta*, northern rātā), as an
  open-grown tree. Each claim was checked against sources by the M12 agent (25 Dec 2026;
  Bergin & Hosking 2006, *Pohutukawa: ecology, establishment, growth, and management*,
  NZ Indigenous Tree Bulletin 4; Allan 1961, *Flora of New Zealand* I; NZPCN; the
  Manaaki Whenua NZ Myrtaceae key; ten NZ Tree Register trees):

  - a broad dome about 15 m tall and 25 m across: NZPCN "up to 20 m tall with canopy
    spread of 10-50 m"; register trees' spread / height median 1.6 (1.0-3.7);
  - usually several trunks from the base (NZPCN "typically multi-trunked from base";
    B&H "some trees have single trunks"): drawn as one short trunk forking into three to
    five stems (15%), two to five trunks (60%) or six to ten (25%). Their outward lean
    (32-55 degrees) is a modelling choice: no source measures it;
  - branches "spreading, and often arching, sometimes looping over ground" (NZPCN): the
    crown's edge falls to about 1.5 m, the lowest limbs sag towards the ground, and in
    about one tree in three one limb rests on it (B&H: limbs loop over and take root);
  - "'brooms' of aerial adventitious roots" (NZPCN), "reddish aerial roots frequent" (the
    key): tufts hang from trunks and limbs, from none to full beards per tree;
  - "a dense outer crown of foliage and twiggy, leafless lower crown" (B&H): a lumpy
    shell of leaf clusters, open inside with bare twigs;
  - the flowers are terminal, protruding beyond the leaves (B&H; Allan: terminal cymes),
    so flower cards sit on that shell.

- ``ohia``: *Metrosideros polymorpha* (ʻōhiʻa lehua, Hawaiʻi), as the lowland wet-forest
  and town tree near Hilo. After the M12 agent's sourced form report (27 Dec 2026; USDA
  Silvics of North America, Little & Skolmen 1989, *Common Forest Trees of Hawaii*; TTI;
  values marked "est" are its estimates):

  - 12-25 m tall (default 18 m), so drawn 18 m; the crown 0.55-0.85 of the height across
    (0.4-0.6 in forest, 0.7-0.95 open-grown, est), much narrower than the pōhutukawa;
  - one upright, straight to twisted trunk in about 80% of trees, two or three stems in
    about 20% (est); DBH about 50 cm;
  - the crown's base at 0.15-0.4 of the height (est), with a few dead lower branches
    left on the trunk, and no limbs resting on the ground;
  - stiff, ascending limbs that fork often, with no arching sag;
  - an irregular, open crown, with the foliage in tufts at the forked tips and gaps
    between them: sparser than the pōhutukawa's outer shell;
  - hanging aerial roots on about a quarter of mature trees, lighter than the
    pōhutukawa's (est).

Each model is an :class:`instancing.Model` in metres, with the trunk base at the origin
and y up; the library normalises it to ``REF_HEIGHT_M``. Materials
(``instancing.MATERIALS``): ``bark`` for the trunks, limbs and aerial roots, and
``leaves_broadleaf`` (low-poly lobes, with leaf cards at their tips) for the foliage. No
new texture kinds. Bark surfaces are built only with ``Builder.tube``.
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
from three_dgeo_tiles.vegetation.tiered_models import card

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
BARK = "bark"
LEAF = "leaves_broadleaf"
GOLDEN = 2.399963


def _out(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def _curve(p0: F, p1: F, p2: F, n: int) -> F:
    """A quadratic Bézier curve from ``p0`` through the control point ``p1`` to ``p2``."""
    t = np.linspace(0.0, 1.0, n)[:, None]
    out: F = (1 - t) ** 2 * p0 + 2 * (1 - t) * t * p1 + t**2 * p2
    return out


def _cluster(b: Builder, rng: np.random.Generator, c: F, normal: F, r: float) -> None:
    """A clump of leaves on the crown's surface: a low-poly lobe flattened along the
    surface ``normal``, with five leaf cards fanning out over it. Pōhutukawa leaves are
    held in dense rosettes at the twig tips, so the crown's skin is lumpy rather than
    smooth."""
    flat = 0.55 + 0.25 * abs(float(normal[1]))  # flatter on top than on the sides
    lobe(b, c, (r, r * (1.0 - 0.45 * flat), r), 8, 4)
    t1 = _unit(np.cross(normal, UP if abs(normal[1]) < 0.95 else np.array([1.0, 0, 0])))
    t2 = np.cross(normal, t1)
    for k in range(5):
        a = 2 * math.pi * k / 5 + rng.uniform(-0.4, 0.4)
        d = _unit(t1 * math.cos(a) + t2 * math.sin(a) + normal * rng.uniform(0.25, 0.6))
        base = c + normal * r * 0.25 + d * r * 0.2
        card(b, LEAF, base, d, np.cross(normal, d), r * rng.uniform(0.8, 1.0), r * 0.62)


def _roots(b: Builder, rng: np.random.Generator, top: F, n: int, reach: float) -> None:
    """A tuft of ``n`` fine aerial roots hanging from ``top``, each down to between a
    third of ``reach`` and all of it, swaying slightly."""
    for _ in range(n):
        ln = reach * rng.uniform(0.35, 1.0)
        sway = _out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.05, 0.25)
        p0 = top + _out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.15)
        path = np.array([p0 + sway * math.sin(math.pi * t) - UP * ln * t
                         for t in np.linspace(0.0, 1.0, 4)])  # fmt: skip
        b.tube(BARK, path, np.linspace(rng.uniform(0.02, 0.035), 0.008, 4), 3, v_scale=0.5)


def _pohutukawa(seed: int) -> tuple[Model, dict[str, float]]:
    """The pōhutukawa model and the numbers the tests check, in metres before the
    library's normalisation: ``crown_r``, ``top``, ``low`` (the crown's edge height) and
    ``trunks``."""
    rng = np.random.default_rng(seed)
    b = Builder()
    top, low, crown_r = 15.0, 1.5, 12.5

    def dome(r: float) -> float:
        """Height of the crown's outer surface at radius ``r``: a broad dome whose
        edge falls to ``low``."""
        q = min(1.0, r / crown_r)
        return float(low + (top - low) * (1.0 - q**2) ** 0.6)

    # the trunks: one short trunk forking into 3-5 stems (15%), 2-5 trunks (60%) or 6-10
    # (25%), parting from a short base and leaning outwards
    habit = rng.uniform()
    if habit < 0.15:
        n_trunks, base_h, r_scale, n_limbs = int(rng.integers(3, 6)), rng.uniform(1.5, 2.5), 0.9, 3
    elif habit < 0.75:
        n_trunks, base_h, r_scale, n_limbs = int(rng.integers(2, 6)), rng.uniform(0.5, 0.9), 1.0, 3
    else:
        n_trunks, base_h, r_scale, n_limbs = int(rng.integers(6, 11)), rng.uniform(0.3, 0.6), 0.7, 2
    b.tube(BARK, np.array([np.zeros(3), UP * base_h * 0.5, UP * base_h]),
           np.array([1.05, 0.85, 0.75]), 14, v_scale=0.4)  # fmt: skip
    az0 = rng.uniform(0, 2 * math.pi)
    tips: list[tuple[F, F]] = []  # (limb end, its outward direction)
    forks: list[F] = []
    for k in range(n_trunks):
        az = az0 + 2 * math.pi * k / n_trunks + rng.uniform(-0.35, 0.35)
        out = _out(az)
        lean = math.radians(rng.uniform(32.0, 55.0))
        length = rng.uniform(5.5, 7.5)
        d = UP * math.cos(lean) + out * math.sin(lean)
        side = np.cross(out, UP) * rng.uniform(-0.8, 0.8)  # sinuous
        p0 = UP * base_h * 0.8 + out * 0.25
        p2 = p0 + d * length
        stem = _curve(p0, (p0 + p2) / 2 + side + UP * 0.3, p2, 8)
        r0 = rng.uniform(0.42, 0.55) * r_scale
        b.tube(BARK, stem, np.linspace(r0, r0 * 0.62, 8), 10, v_scale=0.4)
        forks.append(p2)
        # each trunk forks into limbs climbing out to the crown's skin
        for _ in range(int(rng.integers(n_limbs - 1, n_limbs + 1))):
            la = az + rng.uniform(-0.75, 0.75)
            lo = _out(la)
            reach = crown_r * rng.uniform(0.55, 0.82)
            end = p2 + lo * max(2.5, reach - float(np.hypot(p2[0], p2[2])))
            r_end = float(np.hypot(end[0], end[2]))
            end[1] = dome(min(r_end, crown_r * 0.9)) - rng.uniform(1.4, 2.2)
            ctrl = (
                (p2 + end) / 2
                + UP * rng.uniform(-0.6, 0.8)
                + np.cross(lo, UP) * rng.uniform(-1.0, 1.0)
            )
            limb = _curve(p2, ctrl, end, 7)
            b.tube(BARK, limb, np.linspace(r0 * 0.55, 0.07, 7), 7, v_scale=0.5)
            # a bare twig into the open lower crown ("twiggy, leafless lower crown")
            p = limb[2]
            tw = _unit(
                lo * 0.6 - UP * rng.uniform(0.1, 0.5) + np.cross(lo, UP) * rng.uniform(-1, 1)
            )
            b.tube(BARK, np.array([p, p + tw * 0.9, p + tw * 1.6 + UP * 0.1]),
                   np.array([0.05, 0.03, 0.015]), 3)  # fmt: skip
            # twigs: two short branches from the limb's outer half up into the skin
            for t in (0.55, 0.8):
                p = limb[int(t * (len(limb) - 1))]
                tw = _unit(lo + UP * rng.uniform(0.8, 1.4) + np.cross(lo, UP) * rng.uniform(-1, 1))
                q = p + tw * rng.uniform(1.6, 2.6)
                rr = float(np.hypot(q[0], q[2]))
                q[1] = min(q[1], dome(rr) - 1.2)
                b.tube(BARK, np.array([p, (p + q) / 2, q]), np.array([0.07, 0.05, 0.03]), 4)
                tips.append((q, _unit(np.array([q[0], 0.0, q[2]]) + 1e-6)))
    # two or three low limbs arching out and sagging towards the ground; in about one tree
    # in three, one rests on it, with a tuft of roots where it touches
    n_low = int(rng.integers(2, 4))
    grounded = rng.uniform() < 1 / 3
    for j in range(n_low):
        az = rng.uniform(0, 2 * math.pi)
        out = _out(az)
        y0 = rng.uniform(0.8, 2.0)
        reach = crown_r * rng.uniform(0.82, 0.95)
        p0 = UP * y0 + out * 0.5
        touch = grounded and j == 0
        tip_y = 0.05 if touch else rng.uniform(0.3, 1.5)
        end = out * reach + UP * tip_y
        ctrl = (
            out * reach * 0.5
            + UP * (y0 + rng.uniform(0.2, 0.8))  # arching up a little, then sagging
            + np.cross(out, UP) * (rng.uniform(-1.5, 1.5))
        )
        limb = _curve(p0, ctrl, end, 9)
        b.tube(BARK, limb, np.linspace(0.34, 0.06, 9), 8, v_scale=0.4)
        tips.append((end, out))
        if touch:  # rooting where it rests on the ground
            for k in range(5):
                a = 2 * math.pi * k / 5
                q = end + _out(a) * 0.25
                b.tube(BARK, np.array([end + UP * 0.3, q + UP * 0.1, q]),
                       np.array([0.03, 0.02, 0.01]), 3)  # fmt: skip
        for t in (0.4, 0.65, 0.85):  # leaf clumps along the limb's upper side
            p = limb[int(t * (len(limb) - 1))]
            _cluster(b, rng, p + UP * 0.6, _unit(UP + out * 0.3), rng.uniform(1.0, 1.4))
    # aerial roots: from none to full beards, per tree; tufts from the trunk forks and
    # under the limbs
    beard = rng.uniform(0.0, 1.0)
    for f in forks:
        n = round(beard * int(rng.integers(4, 9)))
        if n:
            _roots(b, rng, f - UP * 0.4, n, min(f[1] - 0.3, 3.2))
    for end, _lo in tips[:: max(1, len(tips) // 6)]:
        hang = end - UP * 0.3
        n = round(beard * int(rng.integers(2, 6)))
        if n and hang[1] > 3.0:
            _roots(b, rng, hang, n, 1.8)
    # the crown's skin: leaf clumps over the dome, spaced evenly by area (a sunflower
    # spiral), and a skirt of clumps round the edge falling to ``low``
    n_top = 74
    for i in range(n_top):
        u = (i + 0.5) / n_top
        rad = crown_r * 0.92 * math.sqrt(u)
        c = _out(i * GOLDEN + rng.uniform(-0.1, 0.1)) * rad * rng.uniform(0.95, 1.05)
        rr = float(np.hypot(c[0], c[2]))
        y = dome(rr)
        slope = (dome(min(rr + 0.5, crown_r)) - dome(max(rr - 0.5, 0.0))) / 1.0
        normal = _unit(UP - _out(math.atan2(c[2], c[0])) * slope)
        r = rng.uniform(1.9, 2.5)
        _cluster(b, rng, np.array([c[0], y - r * 0.55, c[2]]), normal, r)
    n_skirt = 24
    for j in range(n_skirt):
        out = _out(2 * math.pi * j / n_skirt + rng.uniform(-0.1, 0.1))
        rr = crown_r * 0.97 * rng.uniform(0.96, 1.02)
        y = min(low + 0.9 + rng.uniform(-0.4, 0.4), dome(rr) - 0.6)
        _cluster(b, rng, out * rr + UP * y, _unit(out + UP * 0.25), rng.uniform(1.7, 2.1))
    # a few inner clumps at the twig ends, so the crown is not hollow from below, but
    # most of the inside stays open
    for end, lo in tips[::3]:
        _cluster(b, rng, end + UP * 0.4, _unit(UP + lo * 0.4), rng.uniform(1.1, 1.5))
    m = b.model("pohutukawa_dome", f"three_dgeo_tiles.vegetation.nz_models.pohutukawa(seed={seed})")
    facts = {"crown_r": crown_r, "top": top, "low": low, "trunks": float(n_trunks),
             "habit": habit, "grounded": float(grounded), "beard": beard}  # fmt: skip
    return m, facts


def pohutukawa(seed: int = 105) -> Model:
    """Pōhutukawa (*Metrosideros excelsa*): about 15 m tall and 25 m across, a broad
    dome on several outward-leaning trunks, with low limbs arching towards the ground,
    tufts of hanging aerial roots and a dense, lumpy shell of leaf clusters."""
    return _pohutukawa(seed)[0]


def _ohia(seed: int) -> tuple[Model, dict[str, float]]:
    """The ʻōhiʻa model and the numbers the tests check, in metres before the library's
    normalisation: ``top``, ``crown_r``, ``crown_base``, ``trunks``, ``roots`` (0 or 1)
    and the tip count ``tips``."""
    rng = np.random.default_rng(seed)
    b = Builder()
    top = 18.0
    # one upright stem (80%), or two or three parting low down, with a wider top
    n_trunks = 1 if rng.uniform() < 0.8 else int(rng.integers(2, 4))
    crown_r = top * (rng.uniform(0.55, 0.85) if n_trunks == 1 else rng.uniform(0.6, 0.85)) / 2
    crown_base = top * rng.uniform(0.15, 0.4)
    centre_y = crown_base + 0.55 * (top - crown_base)

    def envelope(y: float) -> float:
        """The crown's radius at height ``y``: rounded, widest a little above the middle."""
        t = (y - crown_base) / (top - crown_base)
        if t <= 0.0 or t >= 1.0:
            return 0.0
        return float(crown_r * math.sin(math.pi * t**0.85) ** 0.7)

    def inside(p: F, margin: float) -> F:
        """``p`` moved in, if need be, to ``margin`` inside the crown."""
        q = p.copy()
        q[1] = min(max(q[1], crown_base + 0.5), top - margin)
        r = float(np.hypot(q[0], q[2]))
        lim = max(0.3, envelope(q[1]) - margin)
        if r > lim:
            q[0], q[2] = q[0] * lim / r, q[2] * lim / r
        return q

    # the stems: straight to twisted, so each gently wanders
    fork_y = crown_base + rng.uniform(0.5, 2.0)
    r0 = 0.27 if n_trunks == 1 else 0.2
    az0 = rng.uniform(0, 2 * math.pi)
    heads: list[tuple[F, F, float, float]] = []  # (stem top, direction, radius, azimuth)
    for k in range(n_trunks):
        az = az0 + 2 * math.pi * k / n_trunks
        lean = 0.0 if n_trunks == 1 else math.radians(rng.uniform(8.0, 18.0))
        d = _unit(UP * math.cos(lean) + _out(az) * math.sin(lean))
        p0 = np.zeros(3) if n_trunks == 1 else UP * rng.uniform(0.3, 1.2)
        p2 = p0 + d * (fork_y - float(p0[1])) / max(float(d[1]), 0.5)
        n = 7
        path = np.array([p0 + (p2 - p0) * t for t in np.linspace(0.0, 1.0, n)])
        twist = rng.uniform(0.05, 0.35)
        for i in range(1, n - 1):
            path[i] += _out(rng.uniform(0, 2 * math.pi)) * twist
        radii = np.linspace(r0 * 1.25, r0 * 0.8, n)
        b.tube(BARK, path, radii, 12, v_scale=0.4)
        heads.append((p2, d, r0 * 0.8, az))
    if n_trunks > 1:  # a short common base where the stems part
        b.tube(BARK, np.array([np.zeros(3), UP * 0.6, UP * 1.2]),
               np.array([0.42, 0.36, 0.3]), 12, v_scale=0.4)  # fmt: skip
    # a few dead lower branches below the crown: short, bare, scraggly stubs
    for _ in range(int(rng.integers(2, 5))):
        y = rng.uniform(0.45, 0.95) * crown_base
        out = _out(rng.uniform(0, 2 * math.pi))
        p = UP * y + out * r0 * 0.8
        tip = p + _unit(out + UP * rng.uniform(-0.2, 0.5)) * rng.uniform(0.6, 1.8)
        b.tube(BARK, np.array([p, (p + tip) / 2, tip]), np.array([0.06, 0.04, 0.015]), 4)
    # stiff ascending limbs that fork often: three levels from each stem top, each
    # fork spreading a little wider, the ends kept inside the crown
    tips: list[F] = []
    inner: list[F] = []
    lengths = (0.0, 0.26, 0.18, 0.12)  # level 0 runs to its target
    n_main = int(rng.integers(4, 7))  # main limbs, shared out between the stems
    per_stem = [n_main // n_trunks + (k < n_main % n_trunks) for k in range(n_trunks)]

    span = top - crown_base

    def grow(p: F, d: F, r: float, level: int, n_first: int = 0, az_head: float = 0.0) -> None:
        if level == len(lengths):
            tips.append(p)
            return
        if level == 0:
            n_sub = n_first
        elif level == len(lengths) - 1:
            n_sub = 2
        else:
            n_sub = int(rng.integers(2, 4))
        az0 = rng.uniform(0, 2 * math.pi)
        for j in range(n_sub):
            if level == 0:
                # a main limb climbs to a point in the crown's lower to middle part, so
                # the forks beyond it fill the whole rounded crown, not only its top
                # each stem's main limbs share out its own sector of the crown
                sector = 2 * math.pi / n_trunks
                az = (az_head + sector * ((j + 0.5) / n_sub - 0.5)
                      + rng.uniform(-0.3, 0.3) * sector / n_sub)  # fmt: skip
                y = crown_base + span * rng.uniform(0.25, 0.55)
                target = UP * y + _out(az) * envelope(y) * rng.uniform(0.55, 0.8)
                q = target
                nd = _unit(q - p)
            else:
                # the finer forks spread from their parent, stiffly and never drooping
                spread = math.radians(rng.uniform(25.0, 50.0))
                side = _out(az0 + 2 * math.pi * j / n_sub + rng.uniform(-0.4, 0.4))
                nd = _unit(d * math.cos(spread) + side * math.sin(spread))
                # and lean outwards, so the crown rounds out instead of narrowing upwards
                radial = np.array([p[0], 0.0, p[2]])
                if float(np.hypot(p[0], p[2])) > 1e-6:
                    nd = _unit(nd + _unit(radial) * 0.5)
                if nd[1] < 0.1:
                    nd = _unit(nd + UP * (0.2 - float(nd[1])))
                q = inside(p + nd * span * lengths[level] * rng.uniform(0.8, 1.15), 0.6)
            mid = (p + q) / 2 + np.cross(nd, UP) * rng.uniform(-0.25, 0.25)
            rr = r * 0.62
            b.tube(BARK, np.array([p, mid, q]), np.array([r, (r + rr) / 2, rr]),
                   max(3, 9 - 2 * level), v_scale=0.5)  # fmt: skip
            # leaf tufts along the outer half of each limb and at every fork, not only at
            # the tips, so the crown is leafy from its base up
            if level == 0:
                inner.extend(p + (q - p) * t for t in (0.6, 0.85))
            if level < len(lengths) - 1:  # the last forks' ends get the tip tufts
                inner.append(q)
            grow(q, nd, rr, level + 1)

    for (p, d, r, az), n_first in zip(heads, per_stem, strict=True):
        grow(p, d, r, 0, n_first, az)
    # a leader up the middle from the first stem, so the centre is not left empty
    p, _d, r, _az = heads[0]
    q = inside(
        UP * (crown_base + span * rng.uniform(0.5, 0.65)) + _out(rng.uniform(0, 6.3)) * 0.6, 1.0
    )
    b.tube(BARK, np.array([p, (p + q) / 2, q]), np.array([r * 0.7, r * 0.55, r * 0.4]), 6)
    inner.append((p + q) / 2)
    grow(q, _unit(q - p), r * 0.4, 1)
    # foliage: a tuft at each forked tip, tilted out from the crown's centre; the gaps
    # between tufts are left open (an open crown)
    for t in tips:
        normal = _unit(t - UP * centre_y + UP * 0.6)
        _cluster(b, rng, t + normal * 0.3, normal, rng.uniform(0.85, 1.15))
    for t in inner:
        normal = _unit(t - UP * centre_y + UP * 0.3)
        _cluster(b, rng, t, normal, rng.uniform(0.75, 1.05))
    # aerial roots on about a quarter of trees, a few light tufts under the limb forks
    roots = rng.uniform() < 0.25
    if roots:
        for p, *_ in heads:
            _roots(b, rng, p - UP * 0.3, int(rng.integers(3, 7)), min(float(p[1]) - 0.5, 2.5))
    m = b.model("ohia", f"three_dgeo_tiles.vegetation.nz_models.ohia(seed={seed})")
    facts = {"top": top, "crown_r": crown_r, "crown_base": crown_base, "trunks": float(n_trunks),
             "roots": float(roots), "tips": float(len(tips))}  # fmt: skip
    return m, facts


def ohia(seed: int = 7) -> Model:
    """ʻŌhiʻa lehua (*Metrosideros polymorpha*): about 18 m tall and 10-15 m across, an
    irregular, open crown of leaf tufts on stiff, ascending, much-forked limbs, usually on
    one upright trunk."""
    return _ohia(seed)[0]


#: Model name to a zero-argument maker, for the library lead to register.
MODELS: dict[str, Callable[[], Model]] = {
    "pohutukawa_dome": pohutukawa,
    "ohia": ohia,
}
