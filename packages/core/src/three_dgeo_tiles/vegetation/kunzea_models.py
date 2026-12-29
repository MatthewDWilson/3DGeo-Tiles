# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated kānuka and mānuka for the tree library, the two small-leaved trees of New
Zealand's regenerating scrub.

They are tree models, not shrubs: a tree found by LiDAR (from 3 m) is only ever drawn as a
model of kind ``tree`` (ADR 0132, amendment).

**Sources**, read on 30 December 2026: NZPCN's pages on *Kunzea robusta* (K) and
*Leptospermum scoparium* var. *scoparium* (M), the NZ Myrtaceae Key (Manaaki Whenua; KM),
the Flora of New Zealand series (F) and Tāne's Tree Trust on *K. ericoides* (T).

- ``kanuka``: *Kunzea*, 12 m as drawn. "Trees 8-30 m tall", "trunk 1-6, 0.10-1.0 m d.b.h.",
  branches "initially erect, soon arching outwards and spreading" (K); "broad spreading
  canopies" (KM); up to 15 m and 0.6 m, "multi-stemmed from the ground" (T).
- ``kanuka_young``: the same tree under about 6.5 m, slimmer and leafy lower down. No source
  measures the young form: it is a judgement.
- ``manuka``: *Leptospermum scoparium*, 4 m as drawn. "Up to 5 m" (M), "a tree up to c. 4 m
  high" (F); branches "numerous erect, spreading [...], arising from base" (M).

**Leaves:** kānuka 8-20 x 1-3 mm (KM), mānuka 10-15 x 2-5 mm with a sharp tip (M). The
leaves are drawn at about their true size (kānuka's up to twice as long), in neutral
greys, because the crown's colour is the instance tint. **Flowers:** kānuka 4-12 mm across
in clusters of up to 30 (K, KM); mānuka 10-20 mm, single along the twigs (M, KM); white with
a red centre. **Bark:** strips
(K, KM); mānuka "light grey to charcoal grey" (M). No source gives kānuka's bark colour.

**Judgements**, with no source: crown widths and depths, how open the crowns are, the
lean of the stems, the height where the leaves begin, and the bark colour of kānuka. One
listed tree in Auckland was 11.0 m wide at 13.4 m tall (NZ Notable Trees register, AR/1316).
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from functools import cache
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import _unit

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
_GOLDEN = 2.399963


@dataclass(frozen=True)
class Form:
    """One tree. Lengths in metres; ``base``, ``widest`` as shares of the height."""

    height: float
    #: Crown radius at its widest, where the leaves begin, and the height of the widest part.
    radius: float
    base: float
    widest: float
    #: How flat the crown's top is: 2 a dome, higher flatter, 1 a cone.
    blunt: float
    stems: int
    stem_r: float
    #: The angle the stems leave the ground at, from upright, in degrees.
    lean: tuple[float, float]
    #: Clumps of sprays, sprays in each, and the clump's half width.
    clumps: int
    sprays: int
    clump_m: float
    #: A spray's length and width.
    spray_m: tuple[float, float]
    #: How much a spray points up (1) rather than out from its clump (0).
    erect: float
    flowers: int
    flower_m: float
    #: Which kind of leaves, bark and flowers it wears.
    kind: str


FORMS: dict[str, Form] = {
    "kanuka": Form(
        12.0, 4.5, 0.42, 0.68, 2.3, 4, 0.13, (5.0, 17.0), 150, 17, 0.8, (0.72, 0.5), 0.5,
        900, 0.42, "kanuka",
    ),
    "kanuka_young": Form(
        5.0, 1.25, 0.14, 0.42, 1.45, 2, 0.05, (2.0, 8.0), 105, 16, 0.32, (0.4, 0.27), 0.7,
        380, 0.36, "kanuka",
    ),
    "manuka": Form(
        4.0, 1.3, 0.16, 0.55, 1.9, 5, 0.04, (6.0, 20.0), 105, 16, 0.33, (0.35, 0.24), 0.65,
        420, 0.2, "manuka",
    ),
}  # fmt: skip
#: Flower widths in millimetres: the true range (K; M), and the mean as drawn at the form's
#: own height. The owner's limit is 1.5 times life size (hub #65, 29 December 2026).
FLOWER_MM: dict[str, tuple[float, float]] = {"kanuka": (4.3, 12.0), "manuka": (10.0, 20.0)}
FLOWER_DRAWN_MM: dict[str, float] = {"kanuka": 12.0, "manuka": 22.0}
#: How much a card, and a flower on it, may differ from the mean.
FLOWER_SPREAD = (0.2, 0.12)
SEEDS: dict[str, int] = {"kanuka": 611, "kanuka_young": 612, "manuka": 613}


def _out(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def _far(p: F, q: F) -> float:
    d = p - q
    return max(1e-6, float(vm.norm(d)))


def _envelope(f: Form, y: float) -> float:
    """The crown's radius at height ``y``."""
    lo, mid = f.base * f.height, f.widest * f.height
    if y <= lo or y >= f.height:
        return 0.0
    if y < mid:
        return float(f.radius * max(0.0, 1.0 - ((mid - y) / (mid - lo)) ** 2) ** 0.4)
    t = (y - mid) / (f.height - mid)
    return float(f.radius * (1.0 - t**f.blunt) ** (0.5 if f.blunt >= 2 else 0.8))


def _spray(b: Builder, mat: str, foot: F, along: F, across: F, size: tuple[float, float],
           normal: F) -> None:  # fmt: skip
    """A card with a face each way, lit by the crown's ``normal``. A double-sided card would
    show a nearly black back in the viewer (ADR 0132), so the back is a twin with a normal of
    its own: the crown's, turned just past the card's edge to the back's side (the builder
    winds each triangle to its normal)."""
    a, s = _unit(along), _unit(across)
    h, tip = s * size[1] / 2, foot + a * size[0]
    pos = np.array([foot - h, foot + h, tip + h, tip - h])
    # stops 2% short of the image's top, which repeats its foot
    uv = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.02], [0.0, 0.02]])
    ahead = _unit(np.cross(s, a))
    for side in (ahead, -ahead):
        lit = _unit(normal + side * max(0.0, 0.03 - float(vm.dot(normal, side))))
        b.add(mat, pos, np.tile(lit, (4, 1)), uv, np.array([[0, 1, 2], [0, 2, 3]]))


def tree(name: str) -> Model:
    f = FORMS[name]
    rng = np.random.default_rng(SEEDS[name])
    b = Builder()
    bark, leaf = f"bark_{f.kind}", f"leaves_{f.kind}"
    lo, top = f.base * f.height, f.height
    core = UP * (lo + 0.35 * (top - lo))

    # stems: erect at first, then arching out to the crown's inner half
    az0 = rng.uniform(0, 2 * math.pi)
    heads: list[F] = []
    for k in range(f.stems):
        az = az0 + 2 * math.pi * k / f.stems + rng.uniform(-0.35, 0.35)
        lean = math.tan(math.radians(rng.uniform(*f.lean)))
        y1 = lo + (top - lo) * rng.uniform(0.18, 0.42)
        foot = _out(az) * f.stem_r * (0.9 if f.stems > 1 else 0.0)
        reach = min(y1 * lean, 0.55 * f.radius)
        ts = np.linspace(0.0, 1.0, 7)
        sway = np.cross(UP, _out(az)) * rng.uniform(-0.02, 0.02) * f.height
        path = np.array(
            [foot + UP * y1 * t + _out(az) * reach * t**1.6 + sway * math.sin(5.0 * t) for t in ts]
        )
        r = f.stem_r * rng.uniform(0.75, 1.1)
        b.tube(bark, path, np.linspace(r * 1.15, r * 0.55, len(ts)), 7, v_scale=0.6)
        heads.append(path[-1])

    # clump places: spread evenly over the crown's outer part, a third of them deeper in
    places: list[F] = []
    for k in range(f.clumps):
        u = (k + 0.5) / f.clumps
        y = lo + (top - lo) * (0.05 + 0.9 * u**0.85)
        deep = rng.uniform(0.25, 0.65) if k % 3 == 2 else rng.uniform(0.74, 0.92)
        q = UP * y + _out(k * _GOLDEN + rng.uniform(-0.3, 0.3)) * _envelope(f, y) * deep
        places.append(q)

    # limbs: each clump hangs on the nearest stem head or nearer clump, the way that keeps the
    # whole path short, so the branches fork instead of leaving a head like spokes
    nodes: list[F] = [*heads]
    parent: list[int] = [-1] * len(heads)
    path_m: list[float] = [0.0] * len(heads)
    order = sorted(range(len(places)), key=lambda i: min(_far(places[i], h) for h in heads))
    for i in order:
        q = places[i]
        cost = [
            _far(q, n) * (1.0 + 1.5 * max(0.0, float(n[1] - q[1])) / _far(q, n)) + 0.45 * path_m[k]
            for k, n in enumerate(nodes)
        ]
        k = int(np.argmin(cost))
        nodes.append(q)
        parent.append(k)
        path_m.append(path_m[k] + _far(q, nodes[k]))
    carried = [1.0] * len(nodes)
    for i in range(len(nodes) - 1, len(heads) - 1, -1):
        carried[parent[i]] += carried[i]
    for i in range(len(heads), len(nodes)):
        start, q = nodes[parent[i]], nodes[i]
        d = q - start
        mid = (start + q) / 2 + UP * 0.1 * math.hypot(float(d[0]), float(d[2]))
        r0 = min(0.5, 0.13 * math.sqrt(carried[i])) * f.stem_r
        r1 = r0 * (0.75 if carried[i] > 1.0 else 0.35)
        limb = np.array([start, mid, q])
        b.tube(bark, limb, np.array([r0, (r0 + r1) / 2, r1]), 4, v_scale=0.6)

    # sprays: fans of fine twigs, up and out of each clump
    spots: list[tuple[F, F, F]] = []
    for q in places:
        out = _unit(q - core + UP * 0.2)
        size = f.clump_m * rng.uniform(0.8, 1.2)
        for _ in range(f.sprays):
            v = _unit(rng.normal(size=3))
            p = q + v * (size, size * 0.5, size) * rng.uniform(0.2, 1.0)
            along = _unit(v * (1.0 - f.erect) + UP * f.erect + out * 0.45)
            across = _unit(np.cross(along, _unit(rng.normal(size=3))))
            big = rng.uniform(0.8, 1.15)
            foot = p - along * f.spray_m[0] * 0.4 * big
            # lit mostly from above, as one rounded body: light comes through an open crown
            normal = _unit(_unit(p - core) * 0.55 + UP * 0.8 + v * 0.12)
            _spray(b, leaf, foot, along, across, (f.spray_m[0] * big, f.spray_m[1] * big), normal)
            spots.append((foot + along * f.spray_m[0] * 0.62 * big, along, normal))

    # flowers: on the outer sprays, facing out and up
    def outer(i: int) -> float:
        q = spots[i][0]
        return float(np.hypot(q[0], q[2])) / max(0.3, _envelope(f, float(q[1])))

    far = sorted(range(len(spots)), key=lambda i: (-outer(i), i))[: 3 * f.flowers]
    picked = rng.permutation(len(far))[: f.flowers]
    for i in sorted(far[int(j)] for j in picked):
        p, along, normal = spots[i]
        face = _unit(p - core + _unit(rng.normal(size=3)) * 0.6 * f.radius)
        across = _unit(np.cross(face, along))
        up = np.cross(across, face)
        s = f.flower_m * rng.uniform(1.0 - FLOWER_SPREAD[0], 1.0 + FLOWER_SPREAD[0])
        _spray(
            b, f"flower_{f.kind}", p - up * s / 2 + normal * 0.25 * s, up, across, (s, s), normal
        )

    made = f"three_dgeo_tiles.vegetation.kunzea_models.tree({name!r}) seed={SEEDS[name]}"
    return b.model(name, made)


# --- drawn textures -----------------------------------------------------------------------


def _done(im: Any, halo: int = 0) -> bytes:
    """The card at 512 texels. Its empty texels take the drawing's mean colour: black ones
    darken every edge in the smaller copies of the image. The texels within ``halo`` of the
    drawing get an alpha just under the viewer's cut (0.5): still not drawn close up, but
    they hold up the average in the smaller copies, so a thin spray doesn't fade away."""
    from PIL import Image, ImageFilter

    from three_dgeo_tiles.vegetation.instancing import _png

    a = np.asarray(im.resize((512, 512), Image.Resampling.BOX)).copy()
    solid = a[..., 3] >= 250
    keep = a[..., 3] >= 128
    a[~keep, :3] = np.round(a[solid][:, :3].mean(axis=0)).astype(np.uint8)
    empty = np.zeros(keep.shape, dtype=np.uint8)
    if halo:
        near = Image.fromarray(np.where(keep, 255, 0).astype(np.uint8))
        grown = np.asarray(near.filter(ImageFilter.MaxFilter(2 * halo + 1)))
        empty = np.where(grown > 0, 108, 0).astype(np.uint8)
    a[..., 3] = np.where(keep, 255, empty)
    return _png(a)


@cache
def _leaf_card(kind: str) -> bytes:
    """A fan of fine twigs with their small leaves, in neutral greys (the tint colours it)."""
    from PIL import Image, ImageDraw

    from three_dgeo_tiles.vegetation.shrub_models import _petal

    fine = kind == "kanuka"
    rng = np.random.default_rng([611 if fine else 613, 21])
    s = 1024
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def shoot(x: float, y: float, a: float, length: float, g: float) -> tuple[float, float]:
        """A shoot thick with leaves, about 80 texels wide. Returns its tip."""
        x1, y1 = x + math.sin(a) * length, y - math.cos(a) * length
        c = int(88 * g)
        d.line([(x, y), (x1, y1)], fill=(c, c, c, 255), width=9)
        step = 5.5 if fine else 7.5
        for i in range(int(length / step)):
            t = (i + rng.uniform(0.2, 0.8)) * step / length
            b = a + (1.0 if i % 2 else -1.0) * math.radians(rng.uniform(22.0, 66.0))
            ln = rng.uniform(40.0, 60.0) * (1.0 - 0.3 * t)
            # shaded towards the foot, as deeper in the crown: the library brightens leaf
            # cards for a shaded interior (ADR 0101), which these crown normals do not give
            v = int(rng.uniform(128.0, 186.0) * g * (0.74 + 0.36 * t))
            _petal(d, x + (x1 - x) * t, y + (y1 - y) * t, b, ln,
                   ln * (0.26 if fine else 0.36), 0.5, (v, v, v, 255), 6)  # fmt: skip
        return x1, y1

    # one stem with side shoots set far enough apart that the gaps between them outlast the
    # smaller copies of the image: a card whose gaps close looks like one big leaf
    foot, tip_y = (s * 0.5, float(s)), s * 0.03
    for i in range(8):
        t = 0.08 + 0.095 * i
        side = 1.0 if i % 2 else -1.0
        reach = s * (0.62 - 0.32 * t) * rng.uniform(0.85, 1.12)
        a = side * math.radians(rng.uniform(30.0, 44.0))
        y = foot[1] + (tip_y - foot[1]) * t
        x, y = shoot(foot[0], y, a, reach, rng.uniform(0.84, 0.96))
        if i < 5:  # a fork near the end
            back = 0.45 * reach
            shoot(x - math.sin(a) * back, y + math.cos(a) * back, a * 0.1, 0.4 * reach, 0.9)
    shoot(*foot, 0.0, foot[1] - tip_y, 1.0)
    return _done(im, halo=7)


@cache
def _flower_card(kind: str) -> bytes:
    """White five-petalled flowers with a red centre: kānuka's small ones in clusters of up
    to 30, mānuka's larger ones singly along the twigs. At most 1.5 times life size on the tree
    (:data:`FLOWER_DRAWN_MM`), and many, so that they still show from a few metres."""
    from PIL import Image, ImageDraw

    from three_dgeo_tiles.vegetation.shrub_models import _petal

    many = kind == "kanuka"
    rng = np.random.default_rng([611 if many else 613, 22])
    s = 1024
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    spots: list[tuple[float, float]] = []
    if many:
        for k in range(24):
            r, a = 0.41 * s * math.sqrt((k + 0.5) / 24), k * _GOLDEN
            x, y = s / 2 + r * math.cos(a), s / 2 + r * math.sin(a)
            for i in range(28):  # a cluster is flat and nearly closed
                q, b = 62.0 * math.sqrt((i + 0.5) / 28), i * _GOLDEN
                j = rng.normal(size=2) * 6.0
                spots.append((x + q * math.cos(b) + float(j[0]), y + q * math.sin(b) + float(j[1])))
    else:  # one to a leaf axil, close together along five twigs that spread from the foot
        for a, length in ((-0.62, 0.72), (-0.3, 0.86), (0.02, 0.9), (0.34, 0.84), (0.66, 0.7)):
            for i in range(13):
                t = (0.2 + 0.8 * i / 12) * length * s
                side = (26.0 if i % 2 else -26.0) + rng.normal() * 9.0
                x = s / 2 + math.sin(a) * t + math.cos(a) * side
                spots.append((x, 0.95 * s - math.cos(a) * t + math.sin(a) * side))
    # half a flower's width in texels of the drawing
    size = FLOWER_DRAWN_MM[kind] / 2000.0 / FORMS[kind].flower_m * s
    for x, y in spots:
        a0, big = rng.uniform(0, 6.3), rng.uniform(1.0 - FLOWER_SPREAD[1], 1.0 + FLOWER_SPREAD[1])
        v = int(rng.uniform(232, 252))
        for p in range(5):
            _petal(d, x, y, a0 + p * 2 * math.pi / 5, size * big, size * 0.86 * big, 0.62,
                   (v, v, v - 6, 255), 8)  # fmt: skip
        e = size * 0.27 * big
        d.ellipse([x - e, y - e, x + e, y + e], fill=(150, 62, 66, 255))
    return _done(im)


@cache
def _bark(kind: str) -> bytes:
    """Bark in long strips, lengthwise on the stem, tiling both ways."""
    from three_dgeo_tiles.vegetation.instancing import _png

    base = (134, 116, 98) if kind == "kanuka" else (112, 106, 101)
    rng = np.random.default_rng([611 if kind == "kanuka" else 613, 47])
    s = 256
    strip = np.repeat(rng.uniform(0.72, 1.2, size=(1, 32, 1)), s // 32, axis=1)
    fine = rng.uniform(0.9, 1.1, size=(1, s, 1))
    y = np.arange(s)[:, None, None] / s
    wave = 1.0 + 0.1 * np.sin(2 * math.pi * (2 * y + rng.uniform(0, 1, size=(1, s, 1))))
    rgb = np.clip(np.array(base, dtype=float) * strip * fine * wave, 0, 255)
    return _png(np.dstack([rgb, np.full((s, s), 255.0)]).astype(np.uint8))


_KINDS = ("kanuka", "manuka")


def _leaf(kind: str) -> Callable[[], bytes]:
    return lambda: _leaf_card(kind)


def _flower(kind: str) -> Callable[[], bytes]:
    return lambda: _flower_card(kind)


def _strips(kind: str) -> Callable[[], bytes]:
    return lambda: _bark(kind)


MATERIALS: dict[str, dict[str, Any]] = {
    f"leaves_{k}": {
        "texture": f"leaf_{k}.png",
        "alpha": True,
        "double_sided": False,
        "color": [1, 1, 1, 1],
    }
    for k in _KINDS
} | {
    f"bark_{k}": {"texture": f"bark_{k}.png", "alpha": False, "color": [1, 1, 1, 1]} for k in _KINDS
}
TEXTURES: dict[str, Callable[[], bytes]] = (
    {f"leaf_{k}.png": _leaf(k) for k in _KINDS}
    | {f"flower_{k}.png": _flower(k) for k in _KINDS}
    | {f"bark_{k}.png": _strips(k) for k in _KINDS}
)


def _make(name: str) -> Callable[[], Model]:
    return lambda: tree(name)


MODELS: dict[str, Callable[[], Model]] = {name: _make(name) for name in FORMS}
