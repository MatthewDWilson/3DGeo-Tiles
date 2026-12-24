# SPDX-License-Identifier: AGPL-3.0-or-later
"""A generated screw pine for the tree library: *Pandanus tectorius*, drawn after the M12
agent's sourced form report (``Forms_iconic/tropics_asia_pacific.md``, 25 Dec 2026;
sources there: Thomson et al. 2006 (Species Profiles for Pacific Island Agroforestry),
Ash 1987 (abstract), PROSEA, NParks Flora & Fauna Web and the FAO Maldives tree guide, as
that report gives them). The generator draws its tree's numbers per seed, uniformly
within the report's proposed value ± range (clipped to its range where it gives one).

- ``pandanus``: the mature wild-type (seedling-derived) tree:
  - 8 ± 3 m tall (4-14 m; Thomson et al. "(2-) 4-14 (-18) m ... in height, with about
    the same canopy spread"), the crown the height x 0.9-1.1 across;
  - "a single bole or trunk for 4-8 m ... before forking" on wild seedling-derived
    plants (Thomson et al.): the trunk unbranched for 4 ± 1.5 m (2-8 m; at most 0.6 x the
    height, a judgement), 18 ± 5 cm across (12-25 cm; Thomson "Maximum stem diameter is
    12-25 cm"), almost without taper, with grey-brown ring scars (``bark_palm``; Thomson
    "characteristic undulating leaf scars");
  - prop roots from the lower part of the trunk (Thomson: "thick, slightly spreading prop
    roots originating from the lower part (1-1.5 m ...)"; PROSEA "up to 1 m long"):
    8 ± 4 roots (the report: "numerous", the count unsourced), each leaving the trunk
    0.5-1.5 m up and reaching the ground 0.4-1.0 m from the trunk at 20-40 degrees from
    vertical (the report's derived and unsourced values), 4 ± 1.5 cm thick (from the
    *P. utilis* range) with a slightly swollen foot (``bark``); the trunk below the
    highest root narrower (the report: "may be thinner", unsourced);
  - dichotomous or trichotomous branching (FAO Maldives, for *P. odoratissimus*), each
    arm 10-30 % thinner (Thomson), curving up from about 45 degrees to near vertical at
    the tips (the report, unsourced), an open, candelabra-like dome: half the trees are
    female with 15 ± 5 branch tips, half male with 25 ± 8 (Thomson: up to about 15 and
    30 branches; the sex ratio unsourced). That comes to 3-4 forking levels on females
    and 4-5 on males (the report proposes 3-4; a male's 25 tips need a fifth level);
  - on one tree in five, 1-3 thin aerial roots hanging from the lower branches (Thomson
    "In some plants"; the share unsourced; their length a judgement);
  - one rosette at each tip, its leaves in a three-ranked spiral (Thomson "spirally-
    arranged in three rows"), 30 ± 10 leaves (unsourced), at most 600 on a tree (a budget
    judgement), each a ``leaves_strap`` ribbon with a V section, 1.4 ± 0.3 m long and
    7 ± 2 cm wide (PROSEA 1-1.7 m x 6-8 cm; NParks 80-180 x 4-8 cm), tapering to a long
    point; the lower two thirds rising at 30-60 degrees from the stem's axis and the top
    third bent down (Thomson: "the midrib is bent, and the upper third (or so) of the
    leaf hangs down, giving pandanus plants their characteristic drooping appearance");
  - on female trees, 3 ± 2 fruit heads hanging from rosette centres on short stalks
    (the report; the stalks 0.1-0.25 m, unsourced), each a faceted ball 20 ± 5 cm long and
    15 ± 3 cm across (Thomson 8-30 x 4-20 cm; PROSEA "about 17 cm x 14 cm"), in their own
    part ``fruit_pandanus`` (the saguaro-skin texture's ribs as the phalanges, tinted
    yellow-green: "green with brown markings at maturity, turning yellow with age",
    Thomson), so they can be hidden out of season.

The model is an :class:`instancing.Model` in metres, the ground at y = 0 and y up; the
library normalises it to ``REF_HEIGHT_M``. Every prop root ends on the ground. Materials
(``instancing.MATERIALS``): ``bark_palm`` (trunk and branches), ``bark`` (roots),
``leaves_strap`` and the new ``fruit_pandanus`` (:data:`MATERIALS`). No new textures.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.dryland_models import Segment, arities, disk, fork_to
from three_dgeo_tiles.vegetation.emergent_models import curve, draw, out, raw_top
from three_dgeo_tiles.vegetation.rosette_models import ribbon

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
STEM = "bark_palm"
ROOT = "bark"
STRAP = "leaves_strap"
FRUIT = "fruit_pandanus"

#: Materials this model adds (merged into ``instancing.MATERIALS`` at registration): the
#: fruit heads, the saguaro-skin texture (its ribs read as the phalanges) tinted
#: yellow-green, as ``fruit_kigelia`` tints ``bark.png`` (the tint a judgement).
MATERIALS: dict[str, dict[str, Any]] = {
    FRUIT: {"texture": "leaf_succulent.png", "alpha": False, "color": [0.8, 0.78, 0.32, 1.0]},
}

#: Vertices per leaf: four points along it, three across (the V section).
LEAF_POINTS = 4


def _leaf(b: Builder, base: F, az: float, el: float, length: float, width: float,
          droop: float) -> None:  # fmt: skip
    """A strap leaf from ``base`` heading out at azimuth ``az``: its lower two thirds
    rising at ``el`` above horizontal, its top third bent down ``droop`` below it."""
    o = out(az)
    d1 = o * math.cos(el) + UP * math.sin(el)
    d2 = o * math.cos(droop) - UP * math.sin(droop)
    p1 = base + d1 * length * 0.34
    p2 = base + d1 * length * 0.64 + UP * length * 0.02
    p3 = p2 + d2 * length * 0.36
    pts = np.array([base, p1, p2, p3])
    ribbon(b, STRAP, pts, np.array([width * 0.8, width, width * 0.8, width * 0.12]), keel=0.4)


def _pandanus(seed: int) -> tuple[Model, dict[str, Any]]:
    """The pandanus and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    h = draw(rng, 8.0, 3.0, 4.0, 14.0)
    crown_d = h * rng.uniform(0.9, 1.1)
    bole = min(draw(rng, 4.0, 1.5, 2.0, 8.0), 0.6 * h)
    r = draw(rng, 0.18, 0.05) / 2
    female = rng.uniform() < 0.5
    n_tips = round(draw(rng, 15.0, 5.0) if female else draw(rng, 25.0, 8.0))
    n_roots = round(draw(rng, 8.0, 4.0))
    leaf_len = draw(rng, 1.4, 0.3, 0.8, 2.0)
    leaf_w = draw(rng, 0.07, 0.02)
    per = min(round(draw(rng, 30.0, 10.0)), 600 // n_tips)
    # the prop roots: from the lower trunk to the ground
    roots = []
    az0 = rng.uniform(0, 2 * math.pi)
    for i in range(n_roots):
        az = az0 + 2 * math.pi * (i + rng.uniform(-0.3, 0.3)) / n_roots
        y0 = rng.uniform(0.5, 1.5)
        a = math.radians(rng.uniform(20.0, 40.0))
        dist = min(1.0, max(0.4, r + y0 * math.tan(a)))
        rr = draw(rng, 0.04, 0.015) / 2
        top = out(az) * r * 0.6 + UP * y0
        foot = out(az) * dist
        ctrl = (top + foot) / 2 + out(az) * 0.06
        path = np.vstack([curve(top, ctrl, foot + UP * rr * 3, 5), foot])
        b.tube(ROOT, path, np.array([rr, rr, rr, rr * 1.05, rr * 1.3, rr * 1.3]), 6, v_scale=0.5)
        roots.append((y0, dist, float(math.degrees(math.atan2(dist - r * 0.6, y0)))))
    y_hi = max(q[0] for q in roots)
    # the trunk: narrower below the highest root, then almost without taper
    ys = np.r_[0.0, y_hi * 0.5, y_hi, np.linspace(y_hi + 0.3, bole, 5)]
    rad = np.array([0.7, 0.75, 0.95, 1.0, 0.98, 0.96, 0.94, 0.92]) * r
    lean = out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.06)
    trunk = np.array([lean * y + UP * y for y in ys])
    b.tube(STEM, trunk, rad, 10, v_scale=0.5)
    # the tips: on an open dome, inside the leaves' reach
    reach = leaf_len * 0.75
    R = max(crown_d / 2 - reach, 0.6)
    y_tip_top = h - leaf_len * 0.45
    y_tip_low = bole + (y_tip_top - bole) * rng.uniform(0.5, 0.65)
    tips = []
    for q in disk(rng, n_tips, R, 0.4):
        f = float(np.hypot(q[0], q[2])) / R
        q[1] = y_tip_top - (y_tip_top - y_tip_low) * f**2 + rng.uniform(-0.15, 0.15)
        tips.append(q + trunk[-1] * np.array([1.0, 0.0, 1.0]))

    def arity(n: int, order: int) -> int:
        return 3 if n >= 3 and rng.uniform() < 0.2 else 2

    segs: list[Segment] = []
    fork_to(b, rng, trunk[-1], UP, tips, rad[-1], mat=STEM, arity=arity, r_min=0.03,
            thin=0.3, swell=0.0, sides=lambda rr: 8 if rr > 0.06 else 6, segs=segs,
            tip_up=0.7)  # fmt: skip
    # the rosettes: a three-ranked spiral of drooping strap leaves at each tip
    n_leaves = 0
    for t in tips:
        twist = rng.uniform(0.2, 0.35)
        a0 = rng.uniform(0, 2 * math.pi)
        for k in range(per):
            f = k / max(per - 1, 1)  # 0 the oldest (lowest, flattest), 1 the youngest
            az = a0 + (k % 3) * 2 * math.pi / 3 + (k // 3) * twist + rng.uniform(-0.1, 0.1)
            el = math.radians(30.0 + 30.0 * f + rng.uniform(-4.0, 4.0))
            ln = leaf_len * rng.uniform(0.85, 1.1) * (0.6 + 0.4 * (1 - f**3))
            base = t - UP * 0.15 * (1 - f)
            _leaf(b, base, az, el, ln, leaf_w * rng.uniform(0.85, 1.1),
                  math.radians(rng.uniform(35.0, 70.0)))  # fmt: skip
            n_leaves += 1
    # aerial roots on one tree in five, from the lower branches
    aerial = 0
    if rng.uniform() < 0.2:
        low = sorted((s for s in segs if s[3] <= 1), key=lambda s: float(s[0][1][1]))
        for s in low[: int(rng.integers(1, 4))]:
            p = s[0][1]
            ln = min(float(p[1]) - 0.3, rng.uniform(0.6, 2.0))
            b.tube(ROOT, np.array([p, p - UP * ln * 0.5, p - UP * ln]),
                   np.array([0.012, 0.011, 0.01]), 4, v_scale=0.5)  # fmt: skip
            aerial += 1
    # the fruit heads on female trees, hanging from rosette centres
    fruits = []
    if female:
        n_fruit = round(draw(rng, 3.0, 2.0))
        for i in rng.choice(len(tips), size=min(n_fruit, len(tips)), replace=False):
            t = tips[int(i)]
            stalk = rng.uniform(0.1, 0.25)
            ln = draw(rng, 0.20, 0.05)
            dia = draw(rng, 0.15, 0.03)
            c = t - UP * (0.12 + stalk + ln / 2)
            b.tube(FRUIT, np.array([t - UP * 0.1, c + UP * ln * 0.4]), 0.015, 4, v_scale=0.5)
            lobe(b, c, (dia / 2, ln / 2, dia / 2), 8, 6, FRUIT)
            fruits.append((float(c[0]), float(c[1]), float(c[2]), ln, dia))
    m = b.model("pandanus", f"three_dgeo_tiles.vegetation.pandanus_models.pandanus(seed={seed})")
    first_fork = min(float(s[0][0][1]) for s in segs)
    facts: dict[str, Any] = {
        "top": raw_top(b), "height": h, "crown_d": crown_d, "bole": bole, "trunk_d": 2 * r,
        "female": female, "tips": float(n_tips), "roots": roots, "per": float(per),
        "leaves": float(n_leaves), "leaf_len": leaf_len, "leaf_w": leaf_w, "fruits": fruits,
        "aerial": float(aerial), "first_fork": first_fork,
        "orders": float(max(s[3] for s in segs) + 1), "trunk_top": trunk[-1],
        "arities": arities(segs),
    }  # fmt: skip
    return m, facts


def pandanus(seed: int = 465) -> Model:
    """Screw pine (*Pandanus tectorius*): a slim ringed trunk on a cone of prop roots,
    forking two or three ways into an open candelabra of branches, each ending in a
    spiral rosette of long strap leaves whose top third hangs down; fruit heads hang
    under some rosettes of female trees."""
    return _pandanus(seed)[0]


#: Model name to a zero-argument maker, for the library's registration.
MODELS: dict[str, Callable[[], Model]] = {"pandanus": pandanus}
