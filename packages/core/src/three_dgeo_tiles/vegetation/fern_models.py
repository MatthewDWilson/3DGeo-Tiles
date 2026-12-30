# SPDX-License-Identifier: AGPL-3.0-or-later
"""Two ferns for the forest floor (ADR 0151 section 5; the owner, hub #65, 30 December 2026:
"just a few", since it won't often be seen):

- **crown fern:** a crown of arching fronds from one centre. Drawn as New Zealand's piupiu
  (*Lomaria discolor*), it also stands in for the crown-forming ferns of northern woods, such
  as male fern (*Dryopteris filix-mas*, fronds 30-120 x 10-30 cm).
- **bracken** (*Pteridium*): a patch of single fronds on tall stalks, for open forest and
  scrub in most of the world.

Each frond is one bent strip with a back twin, as the cards of ``grass_models``, but lit
smoothly along its length: with one normal per piece, each bend showed as a dark band.
Bracken's bare stalk is a thin three-sided tube below its strip. Drawn on the strip, it fell
below the alpha cut-off a few metres away, and the fronds floated.

**From the sources** (read 30 December 2026, named in ``catalogue.json``):

- piupiu: fronds 175-1400 mm long, arching upwards or outwards; stalk 40-250 mm, red-brown
  below and yellow-brown above; blade 125-1160 x 44-175 mm, with 20-62 pairs of leaflets, the
  longest 24-90 x 6-16 mm; dark green above, paler below.
- bracken (*P. esculentum*): stalk and midrib 0.2-1.3 m or more, 3-8 mm thick; blade 0.25-1.5
  by 0.2-1.0 m, divided three or four times; dark green above, paler below.

**Judgements:** the size drawn within each range, the number of fronds, how far they arch,
how many times bracken is divided (twice here), its stalk drawn 12 mm thick so that it shows,
and the greens. Left out: piupiu's narrow
fertile fronds, its short trunk, and bracken's dead winter fronds.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache, partial
from typing import TYPE_CHECKING, Any

import numpy as np

from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.grass_models import (
    BACK_OFFSET,
    TIP_INSET,
    F,
    _cross,
    _horizontal,
    _rgb,
    _stroke,
    _unit,
)
from three_dgeo_tiles.vegetation.wetland_models import GAIN, Img, _curve, _finish

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model


@dataclass(frozen=True)
class FernForm:
    """One model: ``fronds`` strips of ``frond_m`` (width, length with the stalk), their feet
    on a disc of ``spread_m`` radius. A frond leaves the ground ``start_deg`` from upright
    and has turned to ``end_deg`` at its tip, in ``segments`` straight pieces."""

    height_m: float
    fronds: int
    frond_m: tuple[float, float]
    spread_m: float
    start_deg: tuple[float, float]
    end_deg: tuple[float, float]
    segments: int
    #: How far a frond is tilted to one side, or it vanishes when seen edge-on.
    roll_deg: tuple[float, float]
    seed: int
    #: The share of a frond that is bare stalk, drawn as a tube (0: drawn on the strip).
    stalk: float = 0.0
    #: The shortest frond's length as a share of ``frond_m``.
    smallest: float = 0.78
    #: The stalk's radius at its foot (m), when it is a tube.
    stalk_r: float = 0.006


FORMS: dict[str, FernForm] = {
    "crown_fern": FernForm(0.6, 9, (0.17, 0.95), 0.03, (8, 26), (66, 110), 3, (8, 20), 940),
    "bracken": FernForm(
        1.1, 7, (0.8, 1.42), 0.42, (0, 7), (58, 92), 3, (18, 32), 941, stalk=0.29, smallest=0.55
    ),
}


#: How far around a leaflet the empty texels keep some alpha (``wetland_models._finish``):
#: 3 closed the gaps between leaflets, 1 darkened the fronds at a distance.
HALO = 2

#: How far a frond's normals lean towards up.
UP_LEAN = 0.75

#: The share of a card, at its foot, that is plain stalk colour for a stalk drawn as a tube.
STALK_PATCH = 0.0625


def _frond(b: Builder, mat: str, path: F, width: float, level: F, roll: float,
           on_stalk: bool = False) -> None:  # fmt: skip
    """A strip along ``path``, front and back, sharing its normals where the pieces meet.
    v runs from 1 at the foot to 0 at the tip. ``level`` points across the frond; from the
    first bend on it is tilted by ``roll``, and at the foot it stays level, on the ground,
    unless it is ``on_stalk``: then its foot is in the air and above the card's stalk patch."""
    n = len(path)
    foot = 1.0 - (STALK_PATCH if on_stalk else 0.0)
    pos, face, uv = [], [], []
    for i in range(n):
        side = level * math.cos(roll) + UP * math.sin(roll) if i or on_stalk else level
        along = _unit(path[min(i + 1, n - 1)] - path[max(i - 1, 0)])
        for way in (-1.0, 1.0):
            pos.append(path[i] + side * way * width / 2)
            face.append(_unit(_cross(side, along)))
            uv.append([(way + 1) / 2, max(TIP_INSET, foot * (1.0 - i / (n - 1)))])
    p, f = np.array(pos), np.array(face)
    tris = [t for i in range(0, 2 * n - 2, 2) for t in ([i, i + 1, i + 3], [i, i + 3, i + 2])]
    for way in (1.0, -1.0):
        lit = np.array([_unit(v * way * (1.0 - UP_LEAN) + UP * UP_LEAN) for v in f])
        order = np.array(tris) if way > 0 else np.array(tris)[:, ::-1].copy()
        b.add(mat, p - f * (0.0 if way > 0 else BACK_OFFSET), lit, np.array(uv), order)


def _stalk(b: Builder, mat: str, foot: F, top: F, radius: float) -> None:
    """A three-sided tube, lit like the fronds, in the card's plain stalk colour."""
    pos, nrm = [], []
    for k in range(3):
        d = _horizontal(math.tau * k / 3)
        for end, r in ((foot, radius), (top, radius * 0.7)):
            pos.append(end + d * r)
            nrm.append(_unit(d * (1.0 - UP_LEAN) + UP * UP_LEAN))
    tris = []
    for k in range(3):
        i, j = 2 * k, 2 * ((k + 1) % 3)
        for t in ([i, i + 1, j + 1], [i, j + 1, j]):
            p = [pos[q] for q in t]
            outward = _cross(p[1] - p[0], p[2] - p[0]) @ (nrm[i] + nrm[j] - UP * 2 * nrm[i][1])
            tris.append(t if outward > 0 else t[::-1])
    uv = np.tile([0.5, 1.0 - STALK_PATCH * 0.4], (6, 1))
    b.add(mat, np.array(pos), np.array(nrm), uv, np.array(tris))


def fern(name: str) -> Model:
    """The model ``name`` of :data:`FORMS`."""
    b = Builder()
    add_fronds(b, f"leaves_{name}", FORMS[name])
    return b.model(name, "generated (fern_models)")


def add_fronds(b: Builder, mat: str, f: FernForm) -> None:
    """The fronds of one form in the material ``mat``: also used for the other
    plants of the forest floor (``floor_models``)."""
    rng = np.random.default_rng([f.seed, 31])
    width, length = f.frond_m
    az0 = rng.uniform(0.0, math.tau)
    if f.stalk:
        shares = [f.stalk] + [(1.0 - f.stalk) / (f.segments - 1)] * (f.segments - 1)
    else:
        shares = [1.0 / f.segments] * f.segments
    stalks = []
    for k in range(f.fronds):
        az = az0 + k * 2.399963  # the golden angle: no two fronds one above the other
        out = _horizontal(az)
        size = rng.uniform(f.smallest, 1.0)
        a0 = math.radians(rng.uniform(*f.start_deg))
        a1 = math.radians(rng.uniform(*f.end_deg))
        path = [out * f.spread_m * math.sqrt((k + 0.4) / f.fronds)]
        for i in range(f.segments):
            a = a0 + (a1 - a0) * i / (f.segments - 1)
            step = (UP * math.cos(a) + out * math.sin(a)) * length * size * shares[i]
            path.append(path[-1] + step)
        roll = math.radians(rng.uniform(*f.roll_deg)) * (1 if k % 2 else -1)
        if f.stalk:
            stalks.append((path[0], path[1]))
        _frond(b, mat, np.array(path[1:] if f.stalk else path), width * size,
               _horizontal(az + math.pi / 2), roll, on_stalk=f.stalk > 0)  # fmt: skip
    for foot, top in stalks:
        _stalk(b, mat, foot, top, f.stalk_r)


# -- the fronds ----------------------------------------------------------------------------


def _leaflet(img: Img, x: float, y: float, dx: float, dy: float, width: float,
             rgb: tuple[int, int, int], g: float) -> None:  # fmt: skip
    """A leaflet from (x, y) to (x + dx, y + dy), bent a little towards the frond's tip."""
    mid = (x + dx * 0.55, y + dy * 0.3)
    _stroke(img, ((x, y), mid, (x + dx, y + dy)), width, width * 0.3, rgb, 0.82 * g, 1.1 * g)


@cache
def _crown_frond() -> bytes:
    """Piupiu's frond: a comb of narrow leaflets, widest past the middle, the lower ones
    dwindling down the stalk."""
    form = FORMS["crown_fern"]
    w, h = 208, 1024
    mm = 1000 * form.frond_m[1] / h
    rng = np.random.default_rng([form.seed, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    greens = ("#4f7d34", "#5a8a3b", "#46722f", "#64933f")
    spine = ((w * 0.5, h - 1.0), (w * 0.5, h * 0.5), (w * 0.5, 4.0))
    pairs, stalk = 30, 0.12
    for k in range(pairs):
        t = stalk + (0.985 - stalk) * k / (pairs - 1)
        s = (t - stalk) / (1.0 - stalk)
        reach = min(1.0, 0.16 + 1.75 * s) * min(1.0, 2.4 * (1.0 - s) + 0.07)
        for way in (-1.0, 1.0):
            ln = reach * w * 0.475 * rng.uniform(0.93, 1.0)
            x, y = _curve(spine, t)
            rgb = _rgb(greens[int(rng.integers(0, 4))])
            _leaflet(img, x, y, way * ln, -ln * 0.3, 15.0 / mm, rgb, rng.uniform(0.9, 1.08))
    _stroke(img, spine, 6.5 / mm, 2.5 / mm, _rgb("#8d7a3e"), 0.75, 1.1)
    return _finish(img, GAIN, HALO)


@cache
def _bracken_frond() -> bytes:
    """Bracken's frond above its bare stalk: a triangle of side branches in pairs, each with
    its own leaflets. The foot of the card is plain stalk colour, for the tube."""
    form = FORMS["bracken"]
    w, h = 608, 768
    blade = round(h * (1.0 - STALK_PATCH))
    mm = 1000 * form.frond_m[1] * (1.0 - form.stalk) / blade
    rng = np.random.default_rng([form.seed, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    greens = ("#5b8438", "#678f40", "#507633", "#739a48")
    stem = _rgb("#8a8a48")
    spine = ((w * 0.5, blade - 1.0), (w * 0.5, blade * 0.5), (w * 0.5, 4.0))
    pairs, stalk = 12, 0.05
    for k in range(pairs):
        s = k / (pairs - 1)
        t = stalk + (0.97 - stalk) * s**0.85
        for way in (-1.0, 1.0):
            x, y = _curve(spine, t + rng.uniform(-0.006, 0.006))
            ln = w * 0.485 * (1.0 - s) ** 0.85 * rng.uniform(0.92, 1.0) + 10
            branch = ((x, y), (x + way * ln * 0.5, y - ln * 0.16), (x + way * ln, y - ln * 0.42))
            n = max(4, int(ln / 17))
            for j in range(n):
                u = 0.02 + 0.96 * j / (n - 1)
                bx, by = _curve(branch, u)
                small = (ln * 0.17 * (1.0 - u) ** 0.7 + 8) * min(1.0, 0.45 + 2.5 * u)
                rgb = _rgb(greens[int(rng.integers(0, 4))])
                g = rng.uniform(0.88, 1.08)
                _leaflet(img, bx, by, way * small * 0.45, -small, 11.0 / mm, rgb, g)
                _leaflet(img, bx, by, way * small * 0.55, small * 0.8, 11.0 / mm, rgb, g)
            _stroke(img, branch, 4.0 / mm, 2.0 / mm, stem, 0.85, 1.05)
    _stroke(img, spine, 9.0 / mm, 3.0 / mm, stem, 0.7, 1.05)
    img[blade + 8 :] = (*(round(c * 0.85) for c in stem), 255)
    return _finish(img, GAIN, HALO)


_CARDS: dict[str, Callable[[], bytes]] = {"crown_fern": _crown_frond, "bracken": _bracken_frond}
MATERIALS: dict[str, dict[str, Any]] = {
    # single-sided: each frond draws its own back (``grass_models``)
    f"leaves_{n}": {
        "texture": f"leaf_{n}.png",
        "alpha": True,
        "color": [1, 1, 1, 1],
        "double_sided": False,
    }
    for n in _CARDS
}
TEXTURES: dict[str, Callable[[], bytes]] = {f"leaf_{n}.png": c for n, c in _CARDS.items()}
MODELS: dict[str, Callable[[], Model]] = {n: partial(fern, n) for n in sorted(FORMS)}
