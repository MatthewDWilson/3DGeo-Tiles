# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated stilt-root palms for the tree library: the walking palm and the huacrapona,
drawn after the M12 agent's sourced form report (``Forms_iconic/stiltpalms.md``, 25 Dec
2026). The morphology numbers are Henderson 1990 (Flora Neotropica 53) and, for
*Socratea*'s root cone, Goldsmith & Zahawi 2007, as that report gives them. Each
generator draws its palm's numbers per seed, uniformly within the report's value ± range
(clipped to its range where it gives one).

- ``socratea_palm``: *Socratea exorrhiza*:
  - stem 15 ± 4 m to the top of the crownshaft (10-22 m), 15 ± 2.5 cm across,
    cylindrical, smooth and grey, without spines (Henderson 1990; G&Z 2007 mean 14.2 m);
  - an open, loose cone of 17 ± 5 widely spaced, diagonal stilt roots (8-25;
    Henderson "to 25", G&Z 2007 means 16.2-16.8), leaving the stem up to 1.7 ± 0.4 m
    (G&Z 2007 means 1.54-1.83 m) and landing on a circle 1.4 ± 0.4 m across (derived
    in the report from G&Z's 4.3 m circumference), about 4 cm thick (derived; the outer
    roots thicker), straight to slightly bowed, each forking once near the ground
    (Henderson "branched near or below ground level"). The stem stops just below its
    lowest root, so it stands on the roots. In about one palm in five, one or two outer
    roots are broken off short, as root replacement would look (a judgement in the
    report; nothing moves: the "walking" is a myth, Radford 2009 as quoted there);
  - a crownshaft 1.2 ± 0.3 m long (Henderson "90-150 cm"), about 1.2 x the stem
    (judgement);
  - 7 ± 2 spreading fronds (Henderson "leaves 7"; the ± is a judgement), 2.5 ± 0.5 m
    long, leaving the crownshaft at 25-65 degrees above horizontal, arching up and out
    and drooping at the tips (angles a judgement), a crown about 4-5 m across (the
    report's derived figure), with 20 ± 5 wedge-shaped
    pinnae a side, up to 90 x 20 cm, their tips cut off jaggedly (praemorse), set in
    several planes on adults (Zuchowski 2007, via Wikipedia, as the report gives it), so
    the frond is plumose. Only adults are drawn: the flat-pinnae juvenile form (under
    about 5 m) is not.
- ``iriartea_palm``: *Iriartea deltoidea*:
  - stem 20 ± 5 m (14-30 m), 22 ± 5 cm across at the base and 18 ± 4 cm at the apex,
    smooth and grey (Henderson 1990);
  - "more or less ventricose" (Henderson): in some palms a long spindle-shaped swelling
    centred at 40-65% of the stem, near its full width over about a quarter of the stem
    (its length is a judgement), 1.6-2.5 x the base diameter (at most 70 cm), the rest
    cylindrical or barely swollen (1.0-1.2 x). Henderson says lowland populations are
    usually markedly swollen; the share drawn swollen here (60%) and the swelling's
    position are judgements: no study measures them;
  - a dense cone of many thin, near-vertical stilt roots (Henderson "to 100 ... nearly
    vertical, closely spaced and forming a dense cone ... to 2 m x 3.5 cm"): 50 ± 20
    roots (25-100; the typical value is unsourced), the cone 1.2 ± 0.4 m tall scaled with
    the stem's height (at most 2 m; typical unsourced), 0.9 ± 0.2 m across at the ground
    (secondary source), roots 2.5 ± 0.8 cm thick, 5-15 degrees from vertical
    (judgement from "nearly vertical"), half of them forking at the ground (Henderson
    "branched at or below ground level"; the share is a judgement). The stem's foot
    stops 0.2-0.35 m up, inside the cone, as *Socratea*'s does (a judgement for this
    species);
  - a crownshaft 1.1 ± 0.3 m (Henderson "60-150 cm"), slightly wider than the stem
    (judgement);
  - 5 ± 1 stiff fronds (Henderson "leaves 4-7, stiffly spreading"), 3.5 ± 0.7 m long
    (kept within Henderson's rachis of 2-4.3 m), leaving the crownshaft at 5-55 degrees
    above horizontal and arching only slightly (angles a judgement), a crown about
    6-7 m across; 20 ± 5 pinnae a side, each split into fan segments, the
    lowest one long and hanging, the others smaller and pointing up and away
    (Henderson), so the frond is ruffled.

The inflorescences (cream tassels on *Socratea*, horn-shaped buds on *Iriartea*) are left
out. Root spines (to 2 cm) are a texture matter. Both palms are evergreen.

Each model is an :class:`instancing.Model` in metres, the ground at y = 0 and y up (the
stem's foot is in the air above the roots' feet); the library normalises it to
``REF_HEIGHT_M``. Every root ends on the ground (y = 0), so nothing reaches below it.
Materials (``instancing.MATERIALS``): ``bark_palm`` (the stem), ``bark`` (the roots),
``bark_crownshaft`` and ``leaves_strap`` (the pinnae and rachis: each pinna's outline
comes from the geometry, on the plain strap texture). No new texture kinds.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.emergent_models import (
    bark_fallback,
    curve,
    draw,
    out,
    raw_top,
    renamed,
)
from three_dgeo_tiles.vegetation.rosette_models import _directions, _unit, arch, ribbon

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
STEM = "bark_palm"
ROOT = "bark"
SHAFT = "bark_crownshaft"
PINNA = "leaves_strap"


def _fan(b: Builder, base: F, d: F, across: F, length: float, width: float,
         teeth: int, notch: float) -> None:  # fmt: skip
    """A wedge-shaped leaf segment from ``base`` along ``d``: a fan of triangles to a tip
    edge ``width`` wide across ``across``, cut jaggedly (praemorse) into ``teeth`` teeth
    ``notch`` of the length deep."""
    d, s = _unit(d), _unit(across - d * vm.dot(across, d))
    n = _unit(np.cross(s, d))
    k = 2 * teeth + 1
    pos, uv = [base], [[0.5, 0.0]]
    for j in range(k):
        u = j / (k - 1)
        ln = length * (1.0 - notch * (j % 2))
        pos.append(base + d * ln + s * width * (u - 0.5))
        uv.append([u, 1.0 - notch * (j % 2)])
    tris = [[0, j + 1, j + 2] for j in range(k - 1)]
    b.add(PINNA, np.array(pos), np.tile(n, (len(pos), 1)), np.array(uv), np.array(tris))


def _root(b: Builder, top: F, foot: F, r: float, bow: float, rng: np.random.Generator,
          sides: int, fork: bool, broken: bool = False) -> None:  # fmt: skip
    """A stilt root from ``top`` (on the stem) to ``foot`` (on the ground), bowed outward
    by ``bow`` metres, forking once just above the ground; a ``broken`` one stops in the
    air at about half its length."""
    o = _unit((foot - top) * np.array([1.0, 0.0, 1.0]) + 1e-9)
    ctrl = (top + foot) / 2 + o * bow
    # the last short piece is vertical, so the end ring lies flat on the ground
    path = np.vstack([curve(top, ctrl, foot + UP * r * 2.5, 4), foot])
    if broken:
        path = curve(top, (top + ctrl) / 2, (top + 2 * ctrl + foot) / 4, 3)
        b.tube(ROOT, path, np.linspace(r, r * 0.8, len(path)), sides, v_scale=0.5)
        return
    b.tube(ROOT, path, np.linspace(r, r * 0.8, len(path)), sides, v_scale=0.5)
    if fork:  # a second foot, branching from the root just above the ground
        p = path[2]
        side = np.cross(o, UP) * rng.choice([-1.0, 1.0])
        foot2 = foot + side * rng.uniform(0.08, 0.2) + o * rng.uniform(0.0, 0.12)
        foot2[1] = 0.0
        b.tube(ROOT, np.array([p, (p + foot2) / 2 + UP * r, foot2 + UP * r * 1.5, foot2]),
               np.array([r * 0.7, r * 0.6, r * 0.55, r * 0.55]), sides, v_scale=0.5)  # fmt: skip


def _crownshaft(b: Builder, top: F, r: float, length: float) -> F:
    shaft = np.array([top + UP * t for t in np.linspace(-0.1, length, 5)])
    b.tube(SHAFT, shaft, r * np.array([1.0, 1.2, 1.22, 1.12, 0.75]), 10, v_scale=0.5)
    end: F = shaft[-1]
    return end


def _frond(b: Builder, rng: np.random.Generator, hub: F, d: F, length: float, sag: float,
           pinnae: int, max_len: float, max_w: float, split: bool,
           planes: tuple[float, ...]) -> float:  # fmt: skip
    """A pinnate frond from ``hub`` along ``d``: a thin rachis (a narrow ribbon) arching
    down by ``sag``, ``pinnae`` a side. Unsplit (*Socratea*): wedge pinnae up to
    ``max_len`` x ``max_w``, cycling through the elevations ``planes`` (degrees out of
    the frond's plane) so the frond is plumose. ``split`` (*Iriartea*): each pinna a fan
    of segments, the lowest long and hanging, the others shorter and pointing up.
    The rachis is scaled so that its drawn length is ``length`` (``arch`` alone draws
    it shorter when it rises and sags). Returns that drawn length."""

    def arc(p: F) -> float:
        return float(np.sum(vm.norm(np.diff(p, axis=0), axis=1)))

    k = length / arc(arch(np.zeros(3), d, length, sag, 10))
    pts = arch(hub, d, length * k, sag * k, 10)
    ribbon(b, PINNA, pts, np.linspace(0.06, 0.015, len(pts)), keel=0.3)
    tang = np.gradient(pts, axis=0)
    for k in range(pinnae):
        t = 0.08 + 0.9 * (k + 0.5) / pinnae
        i = t * (len(pts) - 1)
        j = min(int(i), len(pts) - 2)
        p = pts[j] + (pts[j + 1] - pts[j]) * (i - j)
        tt = _unit(tang[j])
        side = _unit(np.cross(tt, UP) + 1e-9)
        nn = _unit(np.cross(side, tt))
        prof = math.sin(math.pi * (0.12 + 0.82 * t))  # longest in the middle
        for sgn in (-1.0, 1.0):
            q = p + tt * rng.uniform(-0.02, 0.02)
            ln = max_len * prof * rng.uniform(0.85, 1.05)
            if not split:
                el = math.radians(planes[(k + (sgn > 0)) % len(planes)] + rng.uniform(-8, 8))
                dd = side * sgn * math.cos(el) + nn * math.sin(el) + tt * 0.45
                _fan(b, q, dd, tt, ln, max_w * (0.5 + 0.5 * prof), 2, 0.12)
                continue
            # the hanging segment, then two or three pointing up and away
            dd = side * sgn * 0.55 - nn * 0.8 + tt * 0.25
            _fan(b, q, dd, tt, ln, max_w * 0.5, 1, 0.1)
            for _ in range(int(rng.integers(2, 4))):
                el = math.radians(rng.uniform(20.0, 60.0))
                dd = side * sgn * math.cos(el) + nn * math.sin(el) + tt * 0.35
                _fan(b, q, dd, tt, ln * rng.uniform(0.45, 0.7), max_w * 0.3, 1, 0.1)
    return arc(pts)


def _socratea(seed: int) -> tuple[Model, dict[str, float]]:
    """The walking palm and the numbers the tests check (metres, before normalisation)."""
    rng = np.random.default_rng(seed)
    b = Builder()
    stem_h = draw(rng, 15.0, 4.0, 10.0, 22.0)
    r_s = draw(rng, 0.15, 0.025) / 2
    n_roots = round(draw(rng, 17.0, 5.0, 8.0, 25.0))
    cone = draw(rng, 1.7, 0.4, 1.0, 2.5)
    base_r = draw(rng, 1.4, 0.4) / 2
    shaft_len = draw(rng, 1.2, 0.3)
    n_fronds = round(draw(rng, 7.0, 2.0, 5.0, 9.0))
    frond_len = draw(rng, 2.5, 0.5)
    n_pinnae = round(draw(rng, 20.0, 5.0))
    broken = int(rng.integers(1, 3)) if rng.uniform() < 0.2 else 0
    lowest = cone * rng.uniform(0.2, 0.3)
    lean = out(rng.uniform(0, 2 * math.pi)) * rng.uniform(0.0, 0.03)
    # the stem, from just below its lowest root (rounded off) to the crownshaft
    y_foot = lowest - 0.12
    ys = np.linspace(y_foot, stem_h - shaft_len, 10)
    path = np.array([lean * (y - y_foot) ** 2 / stem_h + UP * y for y in ys])
    cap = [path[0] - UP * r_s * math.sin(a) for a in (0.9, 0.5)][::-1]
    b.tube(STEM, np.vstack([cap[0], cap[1], path]),
           np.r_[r_s * 0.35, r_s * 0.8, np.full(len(path), r_s)], 10, v_scale=0.5)  # fmt: skip
    # the stilt roots: an open cone, junctions spread up the stem, roots from higher up
    # landing farther out and thicker
    angles = []
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(n_roots):
        f = k / max(n_roots - 1, 1)
        az = az0 + k * 2.399963 + rng.uniform(-0.15, 0.15)
        o = out(az)
        y = lowest + (cone - lowest) * f**0.8
        top = lean * (y - y_foot) ** 2 / stem_h + UP * y + o * r_s * 0.7
        rf = r_s + (base_r - r_s) * (0.45 + 0.55 * f) * rng.uniform(0.85, 1.1)
        foot = o * rf
        angles.append(math.degrees(math.atan2(rf - r_s, y)))
        _root(b, top, foot, 0.012 + 0.02 * f * rng.uniform(0.8, 1.2), rng.uniform(0.0, 0.08),
              rng, 5, True, broken=k >= n_roots - broken)  # fmt: skip
    top = path[-1]
    hub = _crownshaft(b, top, r_s, shaft_len)
    drawn = []
    for d in _directions(rng, n_fronds, 65.0, 25.0):  # arching up and out
        ln = frond_len * rng.uniform(0.92, 1.08)
        drawn.append(_frond(b, rng, hub, d, ln, ln * rng.uniform(0.22, 0.32), n_pinnae,
                            0.9 * ln / 2.5, 0.2, False, (40.0, 5.0, -30.0)))  # fmt: skip
    m = b.model(
        "socratea_palm", f"three_dgeo_tiles.vegetation.stiltpalm_models.socratea(seed={seed})"
    )
    facts = {"top": raw_top(b), "stem_h": stem_h, "roots": float(n_roots), "cone": cone,
             "base_r": base_r, "fronds": float(n_fronds), "broken": float(broken),
             "root_angle": float(np.mean(angles)), "stem_r": r_s,
             "frond_min": min(drawn), "frond_max": max(drawn), "hub_y": float(hub[1])}  # fmt: skip
    return m, facts


def socratea(seed: int = 241) -> Model:
    """Walking palm (*Socratea exorrhiza*): a slender smooth stem standing on an open cone
    of about 17 widely spaced diagonal stilt roots, a crownshaft and about seven plumose
    fronds of jagged, wedge-shaped pinnae."""
    return renamed(_socratea(seed)[0], {STEM: "bark_stiltpalm"})


def _iriartea(seed: int) -> tuple[Model, dict[str, float]]:
    rng = np.random.default_rng(seed)
    b = Builder()
    stem_h = draw(rng, 20.0, 5.0, 14.0, 30.0)
    r_b = draw(rng, 0.22, 0.05) / 2
    r_a = min(r_b, draw(rng, 0.18, 0.04) / 2)
    swollen = rng.uniform() < 0.6
    bulge = rng.uniform(1.6, 2.5) if swollen else rng.uniform(1.0, 1.2)
    bulge = min(bulge, 0.35 / r_b)  # Henderson: at most 70 cm across the swelling
    at = rng.uniform(0.4, 0.65)
    n_roots = round(draw(rng, 50.0, 20.0, 25.0, 100.0))
    cone = min(2.0, draw(rng, 1.2, 0.4) * math.sqrt(stem_h / 20.0))
    base_r = draw(rng, 0.9, 0.2) / 2
    shaft_len = draw(rng, 1.1, 0.3)
    n_fronds = round(draw(rng, 5.0, 1.0, 4.0, 7.0))
    frond_len = draw(rng, 3.5, 0.7, 2.2, 3.9)
    n_pinnae = round(draw(rng, 20.0, 5.0))
    lowest = rng.uniform(0.25, 0.4)
    y_foot = lowest - 0.06
    ts = np.linspace(0.0, 1.0, 26)
    ys = y_foot + (stem_h - shaft_len - y_foot) * ts
    # a long spindle: near full width over its middle, about a quarter of the stem long
    half = rng.uniform(0.12, 0.17)
    radii = (r_b + (r_a - r_b) * ts) * (1.0 + (bulge - 1.0) * np.exp(-(((ts - at) / half) ** 4)))
    path = np.array([UP * y for y in ys])
    b.tube(STEM, np.vstack([path[0] - UP * r_b * 0.6, path]), np.r_[r_b * 0.5, radii], 10,
           v_scale=0.5)  # fmt: skip
    # the stilt roots: a dense cone of thin, near-vertical roots, the outermost landing on
    # the cone's base circle; lower roots at the same slope land closer in
    tilt = math.atan2(base_r - r_b, cone)
    tilt = min(math.radians(15.0), max(math.radians(5.0), tilt))
    angles = []
    az0 = rng.uniform(0, 2 * math.pi)
    for k in range(n_roots):
        f = k / max(n_roots - 1, 1)
        az = az0 + k * 2.399963 + rng.uniform(-0.1, 0.1)
        o = out(az)
        y = lowest + (cone - lowest) * f**0.7
        a = tilt * rng.uniform(0.75, 1.1)
        rf = r_b * 0.9 + y * math.tan(a)
        angles.append(math.degrees(math.atan2(rf - r_b * 0.9, y)))
        _root(b, UP * y + o * r_b * 0.8, o * rf, draw(rng, 0.025, 0.008, 0.012, 0.035) / 2,
              rng.uniform(0.0, 0.03), rng, 3, rng.uniform() < 0.5)  # fmt: skip
    hub = _crownshaft(b, path[-1], r_a, shaft_len)
    drawn = []
    for d in _directions(rng, n_fronds, 55.0, 5.0):  # stiff, rising up and out
        ln = frond_len * rng.uniform(0.92, 1.08)
        drawn.append(_frond(b, rng, hub, d, ln, ln * rng.uniform(0.08, 0.15), n_pinnae,
                            ln * 0.25, 0.25, True, ()))  # fmt: skip
    m = b.model(
        "iriartea_palm", f"three_dgeo_tiles.vegetation.stiltpalm_models.iriartea(seed={seed})"
    )
    facts = {"top": raw_top(b), "stem_h": stem_h, "roots": float(n_roots), "cone": cone,
             "base_r": base_r, "fronds": float(n_fronds), "swollen": float(swollen),
             "bulge": bulge, "bulge_at": at, "bulge_half": half, "stem_r": r_b,
             "root_angle": float(np.mean(angles)), "frond_min": min(drawn),
             "frond_max": max(drawn), "hub_y": float(hub[1])}  # fmt: skip
    return m, facts


def iriartea(seed: int = 251) -> Model:
    """Huacrapona (*Iriartea deltoidea*): a tall stem, swollen in mid-height in many
    palms, standing on a dense cone of many thin near-vertical stilt roots, under a
    crownshaft and four to seven stiff fronds of ruffled, split pinnae."""
    return renamed(_iriartea(seed)[0], {STEM: "bark_stiltpalm"})


#: Model name to a zero-argument maker, for the library's registration.
#: The stilt palms' stem (a Socratea photo texture, the M12 agent's batch 11).
MATERIALS: dict[str, dict[str, Any]] = {
    "bark_stiltpalm": {"texture": "bark_stiltpalm.png", "alpha": False, "color": [1, 1, 1, 1]},
}
TEXTURES: dict[str, Callable[[], bytes]] = {
    "bark_stiltpalm.png": bark_fallback((132, 130, 120), 24)
}

MODELS: dict[str, Callable[[], Model]] = {
    "socratea_palm": socratea,
    "iriartea_palm": iriartea,
}
