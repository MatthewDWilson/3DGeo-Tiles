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

**From the sources** (read 30 December 2026, named in ``catalogue.json``):

- piupiu: fronds 175-1400 mm long, arching upwards or outwards; stalk 40-250 mm, red-brown
  below and yellow-brown above; blade 125-1160 x 44-175 mm, with 20-62 pairs of leaflets, the
  longest 24-90 x 6-16 mm; dark green above, paler below.
- bracken (*P. esculentum*): stalk and midrib 0.2-1.3 m or more, 3-8 mm thick; blade 0.25-1.5
  by 0.2-1.0 m, divided three or four times; dark green above, paler below.

**Judgements:** the size drawn within each range, the number of fronds, how far they arch,
how many times bracken is divided (twice here), and the greens. Left out: piupiu's narrow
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


FORMS: dict[str, FernForm] = {
    "crown_fern": FernForm(0.6, 9, (0.19, 0.95), 0.03, (8, 26), (66, 110), 3, (8, 20), 940),
    "bracken": FernForm(1.1, 6, (0.8, 1.35), 0.42, (0, 7), (58, 92), 3, (18, 32), 941),
}


#: How far around a leaflet the empty texels keep some alpha (``wetland_models._finish``):
#: 3 closed the gaps between leaflets, 1 darkened the fronds at a distance.
HALO = 2

#: How far a frond's normals lean towards up.
UP_LEAN = 0.75


def _frond(b: Builder, mat: str, path: F, width: float, level: F,
           roll: float) -> None:  # fmt: skip
    """A strip along ``path``, front and back, sharing its normals where the pieces meet.
    v runs from 1 at the foot to 0 at the tip. ``level`` points across the frond; from the
    first bend on it is tilted by ``roll``, and at the foot it stays level, on the ground."""
    n = len(path)
    pos, face, uv = [], [], []
    for i in range(n):
        side = level * math.cos(roll) + UP * math.sin(roll) if i else level
        along = _unit(path[min(i + 1, n - 1)] - path[max(i - 1, 0)])
        for way in (-1.0, 1.0):
            pos.append(path[i] + side * way * width / 2)
            face.append(_unit(_cross(side, along)))
            uv.append([(way + 1) / 2, max(TIP_INSET, 1.0 - i / (n - 1))])
    p, f = np.array(pos), np.array(face)
    tris = [t for i in range(0, 2 * n - 2, 2) for t in ([i, i + 1, i + 3], [i, i + 3, i + 2])]
    for way in (1.0, -1.0):
        lit = np.array([_unit(v * way * (1.0 - UP_LEAN) + UP * UP_LEAN) for v in f])
        order = np.array(tris) if way > 0 else np.array(tris)[:, ::-1].copy()
        b.add(mat, p - f * (0.0 if way > 0 else BACK_OFFSET), lit, np.array(uv), order)


def fern(name: str) -> Model:
    """The model ``name`` of :data:`FORMS`."""
    f = FORMS[name]
    rng = np.random.default_rng([f.seed, 31])
    b = Builder()
    width, length = f.frond_m
    az0 = rng.uniform(0.0, math.tau)
    for k in range(f.fronds):
        az = az0 + k * 2.399963  # the golden angle: no two fronds one above the other
        out = _horizontal(az)
        size = rng.uniform(0.78, 1.0)
        a0 = math.radians(rng.uniform(*f.start_deg))
        a1 = math.radians(rng.uniform(*f.end_deg))
        path = [out * f.spread_m * math.sqrt((k + 0.4) / f.fronds)]
        for i in range(f.segments):
            a = a0 + (a1 - a0) * i / (f.segments - 1)
            step = (UP * math.cos(a) + out * math.sin(a)) * length * size / f.segments
            path.append(path[-1] + step)
        roll = math.radians(rng.uniform(*f.roll_deg)) * (1 if k % 2 else -1)
        _frond(b, f"leaves_{name}", np.array(path), width * size, _horizontal(az + math.pi / 2),
               roll)  # fmt: skip
    return b.model(name, "generated (fern_models)")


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
    """Bracken's frond on its stalk: a triangle of side branches in pairs, each with its own
    leaflets."""
    form = FORMS["bracken"]
    w, h = 608, 1024
    mm = 1000 * form.frond_m[1] / h
    rng = np.random.default_rng([form.seed, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    greens = ("#5b8438", "#678f40", "#507633", "#739a48")
    stem = _rgb("#8a8a48")
    spine = ((w * 0.5, h - 1.0), (w * 0.5, h * 0.5), (w * 0.5, 4.0))
    pairs, stalk = 10, 0.4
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
