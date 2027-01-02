# SPDX-License-Identifier: AGPL-3.0-or-later
"""More plants of the forest floor, for woods around the world (set 2 of the owner's request
on hub #65, 30 December 2026: "more forest ground cover would also be good"), besides the two
ferns of ``fern_models``:

- **woodland sedge** (*Carex*), a tuft of arching blades: the most recorded genus of northern
  woods. **Cottongrass** (*Eriophorum*), its cousin of bogs and tundra, with white heads.
- **bilberry** (*Vaccinium*) and **bramble** (*Rubus*): northern and mountain woods.
- **sword fern** (*Polystichum*): western North America, the eastern states, East Asia.
- **prayer plant** (*Goeppertia*, *Calathea* and other big-leaved herbs), **wild coffee**
  (*Psychotria*, *Palicourea* and other small shrubs with paired leaves), **understorey palm**
  (*Geonoma*, *Chamaedorea*, young rattans) and **vegetable fern** (*Diplazium*): tropical
  forest.

The prayer plant is an American one. In African and Asian forests it stands in for the
big-leaved herbs of its family there (Marantaceae), as the wild coffee does for other small
shrubs.

All are tufts of bent strips (``fern_models.add_fronds``), at most 120 triangles each, so that
many can stand under trees.

**From the sources**, all CC BY, CC0 or in the public domain (the owner's rule of 30 December
2026), read 31 December 2026 and named in ``catalogue.json``:

- *C. sylvatica*: 30-70 cm, blades 3-6 (9) mm wide; *C. pensylvanica*: 8-38 cm.
- *E. vaginatum*: 20-50 (70) cm; *E. angustifolium*: 30-61 cm, bright white bristles 2.5 cm.
- *V. myrtillus*: 30-50 cm, leaves 1-3 cm, falling in autumn.
- *R. ursinus*: more or less erect or trailing, canes to 5.5 m, leaflets 2-8 cm;
  *R. armeniacus* and *R. fruticosus*: to 3 m, canes 1-6 m.
- *P. munitum*: plants 0.4-1.5 m, fronds 20-81 cm, leaflets 4-6 cm; *P. acrostichoides*:
  25-80 cm, leaflets 2.5-7 cm.
- *G. reginae*: over 0.7 m tall, blades over 50 cm; *G. albobracteata*: 0.5-1.1 m, blades
  14-32 cm wide.
- *Psychotria*: leaves 6-15 cm; *Palicourea llanurensis*: 1.5-4 m, leaves 7-15 x 2.3-5 cm.
- *G. brongniartii*: 0.5-3 m, leaf stalks 14-90 cm, the leaf beyond 20-80 cm, up to 19
  leaflets a side, 16-54 cm long.
- *D. esculentum*: fronds to 1.3 m with a stalk of 50-70 cm, leaflets 8-10 x 1.5-2 cm.

**Judgements** (no open source gave a figure): the size drawn within each range, the numbers
of leaves, all colours, the length of the sedge's blades, the width of the cottongrass's heads
and of the leaves of bilberry, bramble and prayer plant, and the height of the vegetable fern.
Left out: flowers and fruit (except the cottongrass's heads), autumn colour, and the bare
winter stems of bilberry and bramble.
"""

from __future__ import annotations

from collections.abc import Callable
from functools import cache, partial
from typing import TYPE_CHECKING, Any

import numpy as np

from three_dgeo_tiles.vegetation.desert_models import Builder
from three_dgeo_tiles.vegetation.fern_models import HALO, STALK_PATCH, FernForm, add_fronds
from three_dgeo_tiles.vegetation.grass_models import _rgb, _stroke
from three_dgeo_tiles.vegetation.wetland_models import GAIN, Img, _curve, _finish

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

FORMS: dict[str, FernForm] = {
    "bilberry": FernForm(0.36, 12, (0.20, 0.36), 0.17, (0, 24), (12, 48), 2, (4, 26), 950,
                         smallest=0.7),
    "bramble": FernForm(0.8, 10, (0.50, 1.55), 0.26, (4, 34), (104, 138), 3, (12, 32), 951,
                        smallest=0.62),
    "cottongrass": FernForm(0.42, 7, (0.13, 0.30), 0.05, (4, 26), (30, 74), 2, (4, 20), 952),
    "prayer_plant": FernForm(0.85, 8, (0.23, 1.14), 0.07, (4, 24), (50, 92), 3, (8, 26), 953,
                             stalk=0.48, smallest=0.62, stalk_r=0.009),
    "sword_fern": FernForm(0.65, 10, (0.15, 1.00), 0.05, (10, 34), (60, 102), 3, (8, 20), 954),
    "understorey_palm": FernForm(1.0, 8, (0.62, 1.40), 0.05, (2, 24), (60, 104), 3, (6, 20), 955,
                                 stalk=0.45, smallest=0.62, stalk_r=0.008),
    "vegetable_fern": FernForm(0.92, 7, (0.52, 1.30), 0.06, (6, 26), (62, 100), 3, (8, 24), 956,
                               stalk=0.42, smallest=0.66, stalk_r=0.007),
    "wild_coffee": FernForm(1.2, 11, (0.44, 1.25), 0.10, (0, 20), (8, 46), 2, (4, 30), 957,
                            smallest=0.6),
    "woodland_sedge": FernForm(0.3, 9, (0.18, 0.58), 0.03, (8, 38), (76, 124), 3, (5, 18), 958),
}  # fmt: skip

#: The cottongrass's stems with their white heads.
COTTON_STEMS = FernForm(0.42, 6, (0.042, 0.42), 0.06, (0, 12), (4, 22), 2, (4, 16), 962,
                        stalk=0.88, stalk_r=0.002)  # fmt: skip


def floor_plant(name: str) -> Model:
    """The model ``name`` of :data:`FORMS`."""
    b = Builder()
    add_fronds(b, f"leaves_{name}", FORMS[name])
    if name == "cottongrass":
        add_fronds(b, "heads_cottongrass", COTTON_STEMS)
    return b.model(name, "generated (floor_models)")


# -- the cards -----------------------------------------------------------------------------


def _canvas(f: FernForm, h: int) -> tuple[Img, float, int, np.random.Generator]:
    """An empty card ``h`` texels tall with square texels: the image, the size of a texel in
    mm, the row where the leaf starts (a stalk patch is below it) and the random numbers."""
    foot = round(h * (1.0 - STALK_PATCH)) if f.stalk else h
    mm = 1000 * f.frond_m[1] * (1.0 - f.stalk) / foot
    w = max(16, 8 * round(1000 * f.frond_m[0] / mm / 8))
    return np.zeros((h, w, 4), dtype=np.uint8), mm, foot, np.random.default_rng([f.seed, 11])


def _done(img: Img, f: FernForm, foot: int, stem: str) -> bytes:
    if f.stalk:
        img[foot + 8 :] = (*(round(c * 0.85) for c in _rgb(stem)), 255)
    return _finish(img, GAIN, HALO)


def _leaf(img: Img, base: tuple[float, float], tip: tuple[float, float], width: float,
          rgb: tuple[int, int, int], g: float, veins: int = 0, blunt: float = 0.0,
          rib: float = 1.3) -> None:  # fmt: skip
    """A flat leaf from ``base`` to ``tip`` (texels), widest near its middle: one half lighter
    than the other, a pale midrib and ``veins`` side veins. ``blunt`` rounds the ends. Plain
    arithmetic only, so the bytes are the same on every CPU."""
    dx, dy = tip[0] - base[0], tip[1] - base[1]
    ln2 = dx * dx + dy * dy
    ln = float(np.sqrt(ln2))
    if ln < 1.0:
        return
    h, w = img.shape[:2]
    pad = width / 2 + 1
    x0, x1 = int(max(0, min(base[0], tip[0]) - pad)), int(min(w, max(base[0], tip[0]) + pad + 1))
    y0, y1 = int(max(0, min(base[1], tip[1]) - pad)), int(min(h, max(base[1], tip[1]) + pad + 1))
    if x0 >= x1 or y0 >= y1:
        return
    yy, xx = np.mgrid[y0:y1, x0:x1].astype(np.float64)
    px, py = xx + 0.5 - base[0], yy + 0.5 - base[1]
    t = (px * dx + py * dy) / ln2
    s = (px * dy - py * dx) / ln
    lens = np.clip(4.0 * t * (1.0 - t), 0.0, 1.0)
    half = width / 2 * ((1.0 - blunt) * lens + blunt * np.sqrt(lens))
    on = (t > 0.0) & (t < 1.0) & (np.abs(s) <= np.maximum(half, 0.6))
    shade = np.where(s > 0, 1.06, 0.92) * (0.92 + 0.16 * t)
    if veins:
        at = (t * veins - np.abs(s) / width * veins * 0.35) % 1.0
        shade = np.where(at < 0.16, shade * 0.86, shade)
    shade = np.where(np.abs(s) < rib * (1.0 - 0.6 * t), shade * 1.28, shade) * g
    patch = img[y0:y1, x0:x1]
    for c in range(3):
        patch[..., c] = np.where(on, np.minimum(255.0, rgb[c] * shade), patch[..., c])
    patch[..., 3] = np.where(on, 255, patch[..., 3])


def _pick(rng: np.random.Generator, greens: tuple[str, ...]) -> tuple[tuple[int, int, int], float]:
    return _rgb(greens[int(rng.integers(0, len(greens)))]), rng.uniform(0.88, 1.10)


def _blades(f: FernForm, h: int, n: int, wide_mm: tuple[float, float],
            greens: tuple[str, ...]) -> bytes:  # fmt: skip
    """A fan of grass blades from the middle of the card's foot."""
    img, mm, _, rng = _canvas(f, h)
    w = img.shape[1]
    for k in rng.permutation(n):
        u = (k + 0.5) / n - 0.5
        x0, x1 = w * (0.5 + 0.30 * u), w * (0.5 + 0.92 * u)
        y1 = h * (0.02 + 0.55 * abs(u) + rng.uniform(0.0, 0.16))
        rgb, g = _pick(rng, greens)
        _stroke(img, ((x0, h - 1.0), ((x0 + x1) / 2 - u * w * 0.12, h * 0.5), (x1, y1)),
                rng.uniform(*wide_mm) / mm, 1.6, rgb, 0.68 * g, 1.10 * g)  # fmt: skip
    return _finish(img, GAIN, HALO)


@cache
def _sedge() -> bytes:
    greens = ("#5f8a3a", "#6d9844", "#527a34", "#83a653")
    return _blades(FORMS["woodland_sedge"], 512, 11, (4.5, 6.5), greens)


@cache
def _cotton_leaves() -> bytes:
    greens = ("#6d8748", "#7d9455", "#8f9a5e", "#a4975f")
    return _blades(FORMS["cottongrass"], 384, 11, (4.0, 5.5), greens)


@cache
def _cotton_heads() -> bytes:
    """The white tuft of bristles; its stem is a tube, or it is lost a few metres away."""
    f = COTTON_STEMS
    img, mm, foot, rng = _canvas(f, 256)
    w = img.shape[1]
    cx, cy = w * 0.5, foot * 0.58
    for k in range(260):  # bristles all round, longer upwards
        ux, uy = rng.uniform(-1.0, 1.0), rng.uniform(-1.0, 1.0)
        if ux * ux + uy * uy > 1.0:
            continue
        x1, y1 = cx + ux * 19.0 / mm, cy + uy * (24.0 if uy < 0 else 17.0) / mm
        c = _rgb(("#f4eedb", "#e6dfc8", "#fbf6e6")[k % 3])
        low = 0.92 - 0.10 * max(0.0, uy)
        _stroke(img, ((cx, foot - 2.0), ((cx + x1) / 2, (cy + y1) / 2), (x1, y1)), 5.0, 3.4, c,
                low, low + 0.08)  # fmt: skip
    img[foot + 3 :] = (*_rgb("#7f8f50"), 255)
    return _finish(img, 1.0, HALO)


@cache
def _bilberry_card() -> bytes:
    """A green forked twig with small alternate leaves."""
    img, mm, _, rng = _canvas(FORMS["bilberry"], 640)
    h, w = img.shape[:2]
    greens = ("#6b9a42", "#7aa84c", "#5d8a3a", "#8bb45c")
    stem = _rgb("#6f8a45")
    forks = [((0.5, 1.0), (0.48, 0.5), (0.52, 0.05))]
    for y, x1, y1 in (
        (0.80, 0.14, 0.34),
        (0.74, 0.86, 0.26),
        (0.55, 0.24, 0.10),
        (0.48, 0.78, 0.07),
    ):
        forks.append(((0.5, y), (0.5 + (x1 - 0.5) * 0.6, y - 0.08), (x1, y1)))
    for f in forks:
        line = tuple((w * x, h * y) for x, y in f)
        _stroke(img, line, 3.6 / mm, 2.4 / mm, stem, 0.75, 1.05)
        n = 21 if f[0][1] == 1.0 else 13
        for k in range(n):
            t = 0.10 + 0.90 * (k + 0.5) / n
            x, y = _curve(line, t)
            way = 1.0 if k % 2 else -1.0
            ln = rng.uniform(23.0, 30.0) / mm
            rgb, g = _pick(rng, greens)
            _leaf(img, (x, y), (x + way * ln * 0.78, y - ln * rng.uniform(0.35, 0.75)), ln * 0.68,
                  rgb, g, blunt=0.4, rib=0.8)  # fmt: skip
        x, y = line[2]
        rgb, g = _pick(rng, greens)
        _leaf(img, (x, y + 4), (x, y - 20 / mm), 13 / mm, rgb, g, blunt=0.4, rib=0.8)
    return _finish(img, GAIN, HALO)


@cache
def _bramble_card() -> bytes:
    """A cane with alternate leaves of three or five leaflets."""
    img, mm, _, rng = _canvas(FORMS["bramble"], 1024)
    h, w = img.shape[:2]
    greens = ("#4f7a38", "#5c8840", "#466d33", "#6b954a")
    cane = ((w * 0.5, h - 1.0), (w * 0.44, h * 0.5), (w * 0.5, 10.0))
    n = 26
    for k in range(n):
        t = 0.07 + 0.90 * k / (n - 1)
        x, y = _curve(cane, t)
        way = 1.0 if k % 2 else -1.0
        size = (1.0 - 0.35 * t) * rng.uniform(0.92, 1.05)
        ax, ay = x + way * (62 if k % 4 < 2 else 118) * size / mm, y - 34 * size / mm
        _stroke(img, ((x, y), ((x + ax) / 2, y - 6 / mm), (ax, ay)), 4 / mm, 3 / mm,
                _rgb("#7c8a4e"), 0.8, 1.0)  # fmt: skip
        fans: tuple[tuple[float, float], ...] = ((0.0, 1.0), (-1.15, 0.86), (1.15, 0.86))
        if k % 3 == 0:
            fans = (*fans, (-2.0, 0.66), (2.0, 0.66))
        for turn, share in fans[::-1]:
            ln = 112 * size * share / mm
            c = 1.0 - 0.45 * turn * turn + 0.03 * turn**4
            s = turn * (1.0 - 0.155 * turn * turn)
            ux, uy = way * 0.86, -0.51
            tip = (ax + ln * (ux * c - uy * s), ay + ln * (uy * c + ux * s))
            rgb, g = _pick(rng, greens)
            _leaf(img, (ax, ay), tip, ln * 0.70, rgb, g, veins=6, blunt=0.35, rib=0.9)
    _stroke(img, cane, 10 / mm, 5 / mm, _rgb("#8a6a4a"), 0.8, 1.05)
    return _finish(img, GAIN, HALO)


@cache
def _sword_card() -> bytes:
    """One comb of narrow pointed leaflets."""
    img, mm, _, rng = _canvas(FORMS["sword_fern"], 1024)
    h, w = img.shape[:2]
    greens = ("#3f6e30", "#4a7b37", "#386429", "#55873f")
    spine = ((w * 0.5, h - 1.0), (w * 0.5, h * 0.5), (w * 0.5, 4.0))
    pairs = 32
    for k in range(pairs):
        s = k / (pairs - 1)
        t = 0.18 + 0.805 * s
        reach = min(1.0, 0.62 + 2.2 * s) * min(1.0, 1.75 * (1.0 - s) + 0.05)
        for way in (-1.0, 1.0):
            x, y = _curve(spine, t)
            ln = reach * w * 0.48 * rng.uniform(0.94, 1.0)
            rgb, g = _pick(rng, greens)
            _leaf(img, (x, y), (x + way * ln, y - ln * 0.24), 13.5 / mm, rgb, g, blunt=0.5, rib=0.6)
    _stroke(img, spine, 7.0 / mm, 3.0 / mm, _rgb("#7d8a46"), 0.75, 1.1)
    return _finish(img, GAIN, HALO)


@cache
def _prayer_card() -> bytes:
    """One big oval leaf with close side veins."""
    f = FORMS["prayer_plant"]
    img, mm, foot, _ = _canvas(f, 512)
    w = img.shape[1]
    _leaf(img, (w * 0.5, foot - 1.0), (w * 0.5, 4.0), w * 0.97, _rgb("#4f8a40"), 1.0, veins=17,
          blunt=0.75, rib=5.0 / mm)  # fmt: skip
    return _done(img, f, foot, "#4d6a30")


@cache
def _palm_card() -> bytes:
    """A feather leaf: long narrow leaflets in pairs, the last ones pointing forward."""
    f = FORMS["understorey_palm"]
    img, mm, foot, rng = _canvas(f, 768)
    w = img.shape[1]
    greens = ("#4b7f3a", "#588d42", "#417032", "#66994c")
    spine = ((w * 0.5, foot - 1.0), (w * 0.5, foot * 0.5), (w * 0.5, foot * 0.16))
    pairs = 14
    for k in range(pairs):
        s = k / (pairs - 1)
        x, y = _curve(spine, 0.02 + 0.98 * s)
        for way in (-1.0, 1.0):
            ln = w * 0.485 * (1.0 - 0.22 * s) * rng.uniform(0.93, 1.0)
            out = 0.98 - 0.72 * s * s
            up = 0.30 + 0.62 * s
            rgb, g = _pick(rng, greens)
            tip = (x + way * ln * out, max(3.0, y - ln * up))
            _leaf(img, (x, y), tip, 34.0 / mm, rgb, g, blunt=0.45, rib=1.0)
    _stroke(img, spine, 8.0 / mm, 4.0 / mm, _rgb("#8a9a55"), 0.8, 1.05)
    return _done(img, f, foot, "#7a8a4c")


@cache
def _vegetable_card() -> bytes:
    """A twice-divided frond: side branches with leaflets about 8 x 2 cm."""
    f = FORMS["vegetable_fern"]
    img, mm, foot, rng = _canvas(f, 768)
    w = img.shape[1]
    greens = ("#5a9240", "#69a14a", "#4e8438", "#7bae58")
    stem = _rgb("#8a8550")
    spine = ((w * 0.5, foot - 1.0), (w * 0.5, foot * 0.5), (w * 0.5, 46 / mm))
    pairs = 9
    for k in range(pairs):
        s = k / (pairs - 1)
        for way in (-1.0, 1.0):
            x, y = _curve(spine, 0.04 + 0.93 * s + rng.uniform(-0.008, 0.008))
            ln = w * 0.485 * (1.0 - s * s) ** 1 * rng.uniform(0.93, 1.0) + 30 / mm
            ln = min(ln, w * 0.485)
            branch = ((x, y), (x + way * ln * 0.5, y - ln * 0.20), (x + way * ln, y - ln * 0.46))
            n = max(2, int(ln * mm / 27))
            for j in range(n):
                u = (j + 0.4) / n
                bx, by = _curve(branch, u)
                small = min(78.0, 0.34 * ln * mm) * (1.0 - 0.6 * u) / mm
                for up in (-1.0, 0.8):
                    rgb, g = _pick(rng, greens)
                    _leaf(img, (bx, by), (bx + way * small * 0.5, by + small * up * 0.85),
                          max(5.0, small * 0.34), rgb, g, blunt=0.3, rib=0.7)  # fmt: skip
            rgb, g = _pick(rng, greens)
            ex, ey = branch[2]
            _leaf(img, _curve(branch, 0.9), (ex, ey), 16 / mm, rgb, g, blunt=0.3, rib=0.7)
            _stroke(img, branch, 4.0 / mm, 2.5 / mm, stem, 0.85, 1.05)
    rgb, g = _pick(rng, greens)
    _leaf(img, (w * 0.5, 60 / mm), (w * 0.5, 3.0), 26 / mm, rgb, g, blunt=0.3)
    _stroke(img, spine, 8.0 / mm, 4.0 / mm, stem, 0.75, 1.05)
    return _done(img, f, foot, "#7a6f48")


@cache
def _coffee_card() -> bytes:
    """A branch with glossy leaves in opposite pairs, and two side twigs."""
    img, mm, _, rng = _canvas(FORMS["wild_coffee"], 896)
    h, w = img.shape[:2]
    greens = ("#47793a", "#548843", "#3d6b32", "#64964f")
    bark = _rgb("#7b7a50")
    twigs = [((0.5, 1.0), (0.48, 0.5), (0.5, 0.10))]
    for y, x1, y1 in ((0.72, 0.30, 0.42), (0.62, 0.70, 0.30)):
        twigs.append(((0.5, y), (0.5 + (x1 - 0.5) * 0.7, y - 0.10), (x1, y1)))
    for tw in twigs:
        line = tuple((w * x, h * y) for x, y in tw)
        main = tw[0][1] == 1.0
        _stroke(img, line, (11 if main else 7) / mm, 4 / mm, bark, 0.8, 1.05)
        n = 7 if main else 4
        for k in range(n):
            t = (0.36 if main else 0.30) + (0.62 if main else 0.68) * k / (n - 1)
            x, y = _curve(line, t)
            for way in (-1.0, 1.0):
                ln = rng.uniform(95.0, 145.0) / mm
                rise = 0.10 + 0.55 * t + rng.uniform(-0.12, 0.12)
                rgb, g = _pick(rng, greens)
                _leaf(img, (x, y), (x + way * ln * 0.88, y - ln * rise), 44 / mm, rgb, g, veins=8,
                      blunt=0.25)  # fmt: skip
        x, y = line[2]
        for way in (-1.0, 1.0):
            rgb, g = _pick(rng, greens)
            _leaf(
                img, (x, y), (x + way * 34 / mm, y - 100 / mm), 36 / mm, rgb, g, veins=7, blunt=0.2
            )
    return _finish(img, GAIN, HALO)


_CARDS: dict[str, Callable[[], bytes]] = {
    "leaf_bilberry.png": _bilberry_card,
    "leaf_bramble.png": _bramble_card,
    "leaf_cottongrass.png": _cotton_leaves,
    "leaf_prayer_plant.png": _prayer_card,
    "leaf_sword_fern.png": _sword_card,
    "leaf_understorey_palm.png": _palm_card,
    "leaf_vegetable_fern.png": _vegetable_card,
    "leaf_wild_coffee.png": _coffee_card,
    "leaf_woodland_sedge.png": _sedge,
    "heads_cottongrass.png": _cotton_heads,
}
MATERIALS: dict[str, dict[str, Any]] = {
    # single-sided: each strip draws its own back (``fern_models``)
    t.removesuffix(".png").replace("leaf_", "leaves_"): {
        "texture": t,
        "alpha": True,
        "color": [1, 1, 1, 1],
        "double_sided": False,
    }
    for t in _CARDS
}
TEXTURES: dict[str, Callable[[], bytes]] = dict(_CARDS)
MODELS: dict[str, Callable[[], Model]] = {n: partial(floor_plant, n) for n in sorted(FORMS)}
