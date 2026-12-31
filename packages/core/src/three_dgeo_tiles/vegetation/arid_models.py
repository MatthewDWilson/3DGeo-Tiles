# SPDX-License-Identifier: AGPL-3.0-or-later
"""Plants of the world's deserts (the owner, hub #65, 30 December 2026: "arid zone plants,
like succulents and cacti"). Each is a shape that serves several related species:

- **barrel cactus** (*Ferocactus*, *Echinocactus*): one ribbed barrel under a web of spines;
- **hedgehog cactus** (*Echinocereus*, *Copiapoa*): a clump of short spiny stems;
- **organ pipe cactus** (*Stenocereus*, *Lophocereus*, *Eulychnia*): many columns from the
  ground;
- **candelabra euphorbia** (*Euphorbia ingens* and kin): a trunk under a balloon of upright
  ridged branches;
- **cushion euphorbia** (*E. resinifera*): a mound of short, close, four-angled stems;
- **sotol** (*Dasylirion*): a ball of narrow toothed leaves, and a tall plume in season;
- **soaptree yucca** (*Yucca*): heads of stiff narrow leaves on a sparsely branched trunk.

The shrubs and the bunchgrass of the set are in ``shrub_models`` and ``grass_models``.

**Built** as solid bodies whose ribs and spines are drawn on the skin (a modelled rib costs
two sides), and as bent strips of drawn leaves, front and back, as the ferns' fronds.

**From the sources**, all CC BY, CC0 or in the public domain (the owner's rule of 30 December
2026), read 31 December 2026 and named in ``catalogue.json``:

- barrel (*F. wislizeni*): to 2 m or more, often 25 ribs;
- hedgehog (*E. engelmannii*): large clumps, stems 10-30 cm by 5-6 cm, 11-14 ribs;
- organ pipe (*S. thurberi*): 5-20 stems or more from the base, 3-7 m, 15-20 cm thick, 12-17
  ribs;
- *E. candelabrum*: 7.6 m, a short trunk, a dome of crowded branches 6.1-7.6 m across;
  *E. cooperi*: branches 8-12 cm thick or more;
- *E. resinifera*: 30-50 cm in cultivation, to 2 m in the wild;
- sotol (*D. wheeleri*): leaves to 1 m, inflorescence 3-5 m;
- *Y. elata*: 0.9-4.6 m, sometimes 7 m; leaves 51-76 cm by 3-10 mm; flowers May to July.

**Judgements** (no open source gave a figure): the size drawn within each range, the number of
stems, branches and leaves, the tree euphorbia's trunk and the thickness of its limbs, the
width of the cushion euphorbia and of the sotol's ball of leaves, and all colours.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from functools import cache
from typing import TYPE_CHECKING, Any

import numpy as np

from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.fern_models import _frond
from three_dgeo_tiles.vegetation.grass_models import F, _cross, _horizontal, _rgb, _stroke, _unit
from three_dgeo_tiles.vegetation.shrub_models import _finish, _funnel, _petal, _shade
from three_dgeo_tiles.vegetation.wetland_models import Img
from three_dgeo_tiles.vegetation.wetland_models import _finish as _fringed

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

_GOLDEN = 2.399963
#: One seed a model: a new one takes the next number.
SEEDS: dict[str, int] = {
    "barrel_cactus": 950,
    "hedgehog_cactus": 951,
    "organ_pipe_cactus": 952,
    "candelabra_euphorbia": 953,
    "cushion_euphorbia": 954,
    "sotol": 955,
    "yucca_soaptree": 956,
}
#: Height as built, without the flower stalks (m).
HEIGHT_M: dict[str, float] = {
    "barrel_cactus": 1.1,
    "hedgehog_cactus": 0.3,
    "organ_pipe_cactus": 4.2,
    "candelabra_euphorbia": 7.0,
    "cushion_euphorbia": 0.5,
    "sotol": 1.1,
    "yucca_soaptree": 3.0,
}


#: The candelabra euphorbia's crown radius (m): *E. candelabrum* is given as 7.6 m tall
#: with a crown 6.1-7.6 m across.
CROWN_M = 3.0


# -- solid bodies --------------------------------------------------------------------------


def _body(b: Builder, mat: str, path: F, radii: F, sides: int, ribs: float,
          tile_m: float, turn: float = 0.0) -> None:  # fmt: skip
    """A round body along ``path`` with a radius at each point, lit along its true slope.
    The skin holds four ribs: it repeats ``ribs / 4`` times around, and every ``tile_m``
    along."""
    n = len(path)
    seg = [math.sqrt(float(((path[i + 1] - path[i]) ** 2).sum())) for i in range(n - 1)]
    run = [0.0]
    for s in seg:
        run.append(run[-1] + s)
    pos, nrm, uv = [], [], []
    for i in range(n):
        j, k = max(i - 1, 0), min(i + 1, n - 1)
        along = _unit(path[k] - path[j])
        slope = (radii[k] - radii[j]) / max(run[k] - run[j], 1e-9)
        ref = np.array([1.0, 0.0, 0.0]) if abs(along[0]) < 0.8 else UP
        u = _unit(_cross(along, ref))
        v = _cross(along, u)
        for q in range(sides + 1):
            a = turn + math.tau * q / sides
            d = u * math.cos(a) + v * math.sin(a)
            pos.append(path[i] + d * radii[i])
            nrm.append(_unit(d - along * slope))
            uv.append([ribs / 4 * q / sides, -run[i] / tile_m])
    tris = []
    for i in range(n - 1):
        for q in range(sides):
            a0, c0 = i * (sides + 1) + q, (i + 1) * (sides + 1) + q
            tris += [[a0, a0 + 1, c0 + 1], [a0, c0 + 1, c0]]
    b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def _domed(path: list[F], radius: float, steps: int, squash: float = 1.0) -> tuple[F, F]:
    """``path`` with its last point rounded off into a dome of ``radius``."""
    along = _unit(path[-1] - path[-2])
    pts, rad = list(path), [radius] * len(path)
    for k in range(1, steps + 1):
        a = math.pi / 2 * k / steps
        pts.append(path[-1] + along * radius * squash * math.sin(a))
        rad.append(radius * max(math.cos(a), 0.03))
    return np.array(pts), np.array(rad)


def barrel_cactus() -> Model:
    """One barrel, a little narrower at the foot, its flowers in a ring on the crown."""
    name = "barrel_cactus"
    rng = np.random.default_rng([SEEDS[name], 31])
    b = Builder()
    h, r = HEIGHT_M[name], 0.33
    ys = (0.0, 0.10, 0.28, 0.52, 0.74, 0.88, 0.97, 1.0)
    rs = (0.80, 0.92, 1.0, 1.0, 0.93, 0.74, 0.40, 0.03)
    path = np.array([UP * h * y for y in ys])
    _body(b, f"leaves_{name}", path, np.array(rs) * r, 16, 20, 0.30)
    for k in range(9):
        az = math.tau * k / 9 + rng.uniform(-0.15, 0.15)
        d = _unit(UP + _horizontal(az) * 0.7)
        at = _horizontal(az) * r * 0.47 + UP * h * 0.965
        _funnel(b, f"flower_{name}", at, d, 0.075, rng.uniform(0, 1))
    return b.model(name, "generated (arid_models)")


def hedgehog_cactus() -> Model:
    """Eighteen close stems from a common foot, the outer ones leaning out."""
    name = "hedgehog_cactus"
    rng = np.random.default_rng([SEEDS[name], 31])
    b = Builder()
    n = 18
    for k in range(n):
        q = math.sqrt((k + 0.3) / n)
        out = _horizontal(k * _GOLDEN)
        length = 0.32 * (1.0 - 0.38 * q) * rng.uniform(0.88, 1.0)
        lean = math.radians(24.0) * q
        axis = UP * math.cos(lean) + out * math.sin(lean)
        r = rng.uniform(0.038, 0.044)
        foot = out * 0.19 * q
        pts, rad = _domed([foot, foot + axis * (length - r)], r, 2, 1.0)
        _body(b, f"leaves_{name}", pts, rad, 5, 10, 0.16, rng.uniform(0, 1))
        if k % 3 == 0:
            side = _unit(out + UP * 0.6)
            at = foot + axis * length * 0.86 + side * r * 0.9
            _funnel(b, f"flower_{name}", at, side, 0.085, rng.uniform(0, 1), rim=0.35)
    return b.model(name, "generated (arid_models)")


def _pipes() -> list[tuple[list[F], float, float]]:
    """The organ pipe cactus's sixteen columns, which leave a short common foot outwards and
    turn upright: each one's path, its radius and the turn of its skin."""
    name = "organ_pipe_cactus"
    rng = np.random.default_rng([SEEDS[name], 31])
    pipes = []
    n = 16
    for k in range(n):
        q = math.sqrt((k + 0.2) / n)
        out = _horizontal(k * _GOLDEN + rng.uniform(-0.2, 0.2))
        top = HEIGHT_M[name] * (1.0 if k == 0 else rng.uniform(0.62, 0.97) - 0.12 * q)
        r = 0.083 * rng.uniform(0.92, 1.06)
        reach = 1.45 * q
        path = []
        for t in (0.0, 0.35, 0.7, 1.0):  # the bend: a quarter of an ellipse
            a = t * math.pi / 2
            path.append(
                out * (0.10 + reach * math.sin(a))
                + UP * reach * (0.45 * t + 0.55 * (1 - math.cos(a)))
            )
        lean = out * rng.uniform(0.0, 0.05)
        low = path[-1]
        for t in (0.5, 1.0):
            path.append(low + (UP + lean) * (top - r - low[1]) * t)
        pipes.append((path, r, rng.uniform(0, 1)))
    return pipes


def organ_pipe_cactus() -> Model:
    """Sixteen round-tipped columns from one foot (:func:`_pipes`)."""
    name = "organ_pipe_cactus"
    b = Builder()
    for path, r, turn in _pipes():
        pts, rad = _domed(path, r, 3, 1.3)
        _body(b, f"leaves_{name}", pts, rad, 8, 16, 0.34, turn)
    return b.model(name, "generated (arid_models)")


def _organ_pipe_twin() -> Builder:
    """Every second column, nearly twice as thick, so that they still show from a few hundred
    metres; the default twin is one ball."""
    b = Builder()
    for path, r, _ in _pipes()[::2]:
        pts = np.array([path[0], path[2], path[-1] + UP * r * 1.3])
        b.tube("leaves_mid", pts, np.array([r * 1.6, r * 1.8, r * 1.5]), 4)
    return b


def candelabra_euphorbia() -> Model:
    """A short stout trunk; nine thick limbs that curve up from its top. Each divides below the
    crown's dome into four jointed branches that end on it, and the outer ones also carry
    three lower down: about fifty tips."""
    name = "candelabra_euphorbia"
    rng = np.random.default_rng([SEEDS[name], 31])
    b = Builder()
    mat, h = f"leaves_{name}", HEIGHT_M[name]
    trunk = 1.6
    b.tube("stems_shrub_pale",
           np.array([UP * 0.0, UP * 0.25, UP * 1.0, UP * trunk, UP * (trunk + 0.12)]),
           np.array([0.34, 0.27, 0.23, 0.17, 0.02]), 9)  # fmt: skip

    def crown_top(q: float) -> float:
        """The crown's height at share ``q`` of its radius."""
        return h * (0.42 + 0.58 * math.sqrt(max(0.0, 1.0 - q * q)))

    def limb(start: F, node: F, r: float) -> list[F]:
        """Out from the trunk, then curving up to ``node``; its points."""
        over = np.array([node[0], start[1] + 0.12 * (node[1] - start[1]), node[2]])
        ts = (0.0, 0.25, 0.5, 0.75, 1.0)
        path = [start * (1 - t) ** 2 + over * 2 * t * (1 - t) + node * t * t for t in ts]
        _body(b, mat, np.array(path), np.array([r, r, r, r * 0.95, r * 0.8]), 5, 5, 0.40,
              rng.uniform(0, 1))  # fmt: skip
        return path

    def branch(node: F, out: F, reach: float, lean: float, top: float, r: float) -> None:
        """Out from ``node``, then up to ``top`` in swelling joints, leaning out a little."""
        path = [node, node + out * reach * 0.7 + UP * reach * 0.25, node + out * reach + UP * reach]
        rad = [r * 0.8, r, r]
        rise = max(top - 1.4 * r - path[-1][1], 0.3)
        way, low = UP + out * lean, path[-1]
        joints = max(1, round(rise / 0.45))
        for i in range(joints):  # each narrows where the next one begins
            path += [low + way * rise * (i + 0.55) / joints, low + way * rise * (i + 1) / joints]
            rad += [r * 1.12, r * 0.76]
        path.append(path[-1] + way * 1.4 * r)
        rad.append(r * 0.1)
        _body(b, mat, np.array(path), np.array(rad), 5, 5, 0.40, rng.uniform(0, 1))

    limbs = 9
    for k in range(limbs):
        q = 0.94 * math.sqrt((k + 0.15) / limbs)
        az = k * _GOLDEN + rng.uniform(-0.15, 0.15)
        start = UP * (trunk - 0.35 * q + rng.uniform(-0.03, 0.03))
        reach = CROWN_M * q * 0.80
        deep = rng.uniform(1.35, 1.75)
        node = _horizontal(az) * reach + UP * max(crown_top(q * 0.80) - deep, trunk + 0.35)
        path = limb(start, node, 0.078)
        for j in range(4):
            out = _horizontal(az + math.tau * (j + 0.5) / 4 + rng.uniform(-0.3, 0.3))
            r2 = rng.uniform(0.16, 0.52)
            end = node + out * r2
            far = min(math.sqrt(end[0] ** 2 + end[2] ** 2) / CROWN_M, 1.0)
            branch(node, out, r2, rng.uniform(0.04, 0.12), crown_top(far) * rng.uniform(0.93, 1.0),
                   0.062)  # fmt: skip
        for j in range(3 if k > 2 else 0):
            out = _horizontal(az + 1.15 * (j - 1) + rng.uniform(-0.25, 0.25))
            at, r2 = path[2 if j % 2 else 3], rng.uniform(0.30, 0.55)
            end = at + out * r2
            far = min(math.sqrt(end[0] ** 2 + end[2] ** 2) / CROWN_M, 1.0)
            top = min(at[1] + rng.uniform(1.5, 2.1), crown_top(far))
            branch(at, out, r2, rng.uniform(0.04, 0.12), top, 0.062)
    return b.model(name, "generated (arid_models)")


def cushion_euphorbia() -> Model:
    """A mound of close upright stems: a dome with the stems' ends drawn on it, and strips
    of stems standing out of it, so its outline is not smooth."""
    name = "cushion_euphorbia"
    rng = np.random.default_rng([SEEDS[name], 31])
    b = Builder()
    h, r = HEIGHT_M[name] * 0.86, 0.72
    pos, nrm, uv = [], [], []
    rings, sides = 4, 14
    bump = rng.uniform(0.90, 1.06, (rings + 1, sides))
    for i in range(rings + 1):
        a = math.pi / 2 * i / rings
        for k in range(sides + 1):
            d = _horizontal(math.tau * k / sides)
            g = float(bump[i, k % sides]) if i < rings else 1.0
            p = d * r * math.cos(a) * g + UP * h * math.sin(a) * g
            pos.append(p)
            nrm.append(_unit(d * math.cos(a) / r + UP * (math.sin(a) + 0.25) / h))
            run = math.pi / 2 - a  # the way down from the top, so the sides are not stretched
            uv.append([d[0] * run * 0.62 / 0.3, d[2] * run * 0.62 / 0.3])
    tris = []
    for i in range(rings):
        for k in range(sides):
            a0, c0 = i * (sides + 1) + k, (i + 1) * (sides + 1) + k
            tris += [[a0, a0 + 1, c0 + 1], [a0, c0 + 1, c0]]
    b.add("leaves_cushion_top", np.array(pos), np.array(nrm), np.array(uv), np.array(tris))
    for k in range(46):
        q = math.sqrt((k + 0.5) / 46)
        out = _horizontal(k * _GOLDEN)
        y = h * math.sqrt(max(0.0, 1.0 - q * q))
        foot = out * r * q * 0.97 + UP * max(y - 0.10, 0.0)
        along = _unit(UP + out * 0.55 * q)
        path = np.array([foot, foot + along * rng.uniform(0.11, 0.16)])
        level = _horizontal(k * _GOLDEN + math.pi / 2 + rng.uniform(-0.7, 0.7))
        _frond(b, f"leaves_{name}", path, 0.22, level, 0.0)
    return b.model(name, "generated (arid_models)")


# -- leaf balls ----------------------------------------------------------------------------


def _ball(b: Builder, mat: str, centre: F, leaves: int, length: float, width: float,
          low_deg: float, sag: float, rng: np.random.Generator) -> None:  # fmt: skip
    """Strips of narrow leaves in every direction from ``centre``, from upright down to
    ``low_deg``, spread evenly over the ball. The lower ones hang a little."""
    y0 = math.sin(math.radians(low_deg))
    for k in range(leaves):
        y = 1.0 - (1.0 - y0) * (k + 0.4) / leaves
        az = k * _GOLDEN + rng.uniform(-0.12, 0.12)
        d = _horizontal(az) * math.sqrt(max(0.0, 1.0 - y * y)) + UP * y
        ln = length * rng.uniform(0.86, 1.0)
        drop = sag * ln * (1.0 - max(y, 0.0))
        path = np.array([centre, centre + d * ln * 0.5 - UP * drop * 0.2,
                         centre + d * ln - UP * drop])  # fmt: skip
        path[:, 1] = np.maximum(path[:, 1], 0.012)
        level = _horizontal(az + math.pi / 2)
        _frond(b, mat, path, width, level, math.radians(rng.uniform(12, 40)) * (1 if k % 2 else -1))


def _plume(b: Builder, name: str, foot: F, height: float, width: float) -> None:
    """The flower stalk: two crossed strips, front and back."""
    path = np.array([foot, foot + UP * height])
    for a in (0.4, 0.4 + math.pi / 2):
        _frond(b, f"flower_{name}", path, width, _horizontal(a), 0.0)


def sotol() -> Model:
    """A ball of narrow leaves on the ground, and its tall plume in season."""
    name = "sotol"
    rng = np.random.default_rng([SEEDS[name], 31])
    b = Builder()
    _ball(b, f"leaves_{name}", UP * 0.28, 60, 0.82, 0.24, -14.0, 0.10, rng)
    _plume(b, name, UP * 0.4, 3.0, 0.24)
    return b.model(name, "generated (arid_models)")


#: The soaptree yucca's three stems: foot, bend and top (outwards and up, m), the radius, and
#: whether it flowers.
YUCCA_HEADS = (
    ((0.0, 0.0), (0.05, 1.1), (0.02, 2.3), 0.10, True),
    ((0.03, 0.12), (0.36, 0.5), (0.42, 1.45), 0.09, True),
    ((0.02, 0.75), (-0.30, 1.05), (-0.36, 1.85), 0.08, False),
)


def yucca_soaptree() -> Model:
    """A trunk that forks once near its foot and once higher, three heads of stiff leaves,
    a skirt of dead ones under each, and a flower stalk on two of them."""
    name = "yucca_soaptree"
    rng = np.random.default_rng([SEEDS[name], 31])
    b = Builder()
    for k, (p0, p1, p2, r, blooms) in enumerate(YUCCA_HEADS):
        az = _horizontal(0.7 if k < 2 else 1.9)  # the heads are not all in one plane
        path = np.array([az * x + UP * y for x, y in (p0, p1, p2)])
        b.tube("skirt_cabbage", path, np.array([r * 1.15, r, r * 1.25]), 7, v_scale=1.5)
        top = path[-1]
        _ball(b, f"leaves_{name}", top, 54, 0.66, 0.17, -28.0, 0.05, rng)
        for j in range(16):  # the dead leaves lie back on the trunk
            out = _horizontal(j * _GOLDEN + k)
            foot = top + out * r - UP * rng.uniform(0.0, 0.5)
            end = foot + out * 0.10 - UP * rng.uniform(0.34, 0.5)
            end[1] = max(end[1], 0.02)
            level = _horizontal(j * _GOLDEN + k + math.pi / 2)
            _frond(b, "skirt_yucca", np.array([foot, end]), 0.16, level, 0.0)
        if blooms:
            _plume(b, name, top, 1.35, 0.34)
    return b.model(name, "generated (arid_models)")


def _yucca_twin() -> Builder:
    """The three stems, each with a round head; the default twin is one ball on a trunk."""
    from three_dgeo_tiles.vegetation.amazon_models import lobe

    b = Builder()
    for k, (p0, p1, p2, r, _) in enumerate(YUCCA_HEADS):
        az = _horizontal(0.7 if k < 2 else 1.9)
        path = np.array([az * x + UP * y for x, y in (p0, p1, p2)])
        b.tube("bark", path, np.array([r * 1.15, r, r * 1.6]), 4)
        lobe(b, path[-1] + UP * 0.06, (0.46, 0.50, 0.46), nu=6, nv=3, mat="leaves_mid")
    return b


# -- drawn skins ---------------------------------------------------------------------------

Colour = tuple[int, int, int]


def neutral(png: bytes) -> bytes:
    """The texture with each channel's mean at ``instancing.LEAF_TEXTURE_MEAN``: a tree's
    ``leaves`` parts are multiplied by its crown colour, a small plant's are not."""
    from io import BytesIO

    from PIL import Image

    from three_dgeo_tiles.vegetation.instancing import LEAF_TEXTURE_MEAN, _png

    img = np.asarray(Image.open(BytesIO(png)).convert("RGBA")).copy()
    on = img[..., 3] > 0
    for c in range(3):
        mean = int(img[on][:, c].astype(np.int64).sum()) / int(on.sum())
        gain = 255 * LEAF_TEXTURE_MEAN / mean
        img[..., c] = np.minimum(255.0, img[..., c] * gain + 0.5).astype(np.uint8)
    return _png(img)


def _opaque(img: Any) -> bytes:
    from three_dgeo_tiles.vegetation.instancing import _png

    h, w = img.shape[:2]
    full = np.full((h, w, 1), 255, dtype=np.uint8)
    return _png(np.concatenate([np.clip(img, 0, 255).astype(np.uint8)[..., :3], full], axis=2))


def _wrapped(img: Img, x: float, y: float, dx: float, dy: float, w0: float, rgb: Colour,
             g: float) -> None:  # fmt: skip
    """A spine from (x, y), drawn again across each edge so that the skin tiles."""
    h, w = img.shape[:2]
    for ox in (-w, 0, w):
        for oy in (-h, 0, h):
            p = (x + ox, y + oy)
            if -60 < p[0] < w + 60 and -60 < p[1] < h + 60:
                mid, tip = (p[0] + dx / 2, p[1] + dy / 2), (p[0] + dx, p[1] + dy)
                _stroke(img, (p, mid, tip), w0, w0 * 0.55, rgb, g, g)


def _skin(seed: int, crest: str, valley: str, spine: tuple[str, ...], rows: int, spines: int,
          reach: float, thick: float, felt: str = "", sharp: float = 1.0) -> bytes:  # fmt: skip
    """Four ribs, tiling both ways: light crests, dark valleys, and on each crest ``rows``
    cushions with ``spines`` spines ``reach`` texels long. ``sharp`` > 1: narrow ridges."""
    s = 256
    rng = np.random.default_rng([seed, 11])
    hi, lo = np.array(_rgb(crest), dtype=float), np.array(_rgb(valley), dtype=float)
    img = np.zeros((s, s, 4), dtype=np.uint8)
    noise = rng.uniform(0.95, 1.05, (s, 1))
    for x in range(s):
        at = (x + 0.5) / 64 % 1.0
        up = (1.0 - abs(2 * at - 1.0)) ** sharp  # 1 on the crest, 0 in the valley
        shade = lo + (hi - lo) * (up * (2.0 - up) if sharp <= 1.0 else up)
        img[:, x, :3] = np.clip(shade[None, :] * noise, 0, 255)
    img[..., 3] = 255
    for rib in range(4):
        for k in range(rows):
            x = 64 * rib + 32
            y = s * (k + 0.5 * (rib % 2) + 0.25) / rows
            if felt:
                _wrapped(img, x, y - 2, 0, 4, 7, _rgb(felt), 1.0)
            for j in range(spines):
                a = math.tau * (j + rng.uniform(-0.25, 0.25)) / spines
                ln = reach * rng.uniform(0.75, 1.1)
                rgb = _rgb(spine[int(rng.integers(0, len(spine)))])
                _wrapped(img, x, y, ln * math.cos(a), ln * math.sin(a), thick, rgb,
                         rng.uniform(0.85, 1.1))  # fmt: skip
    return _opaque(img)


@cache
def _barrel_skin() -> bytes:
    return _skin(950, "#8fa371", "#4a5c3c", ("#d3b79c", "#c79a82", "#e2d4bc"), 6, 11, 29, 3.4,
                 felt="#cbbfa0")  # fmt: skip


@cache
def _hedgehog_skin() -> bytes:
    spines = ("#e2d6b4", "#cdb98c", "#b49a72", "#efe8d2")
    return _skin(951, "#8a9c6c", "#5c6e4a", spines, 7, 15, 30, 4.2)


@cache
def _organ_pipe_skin() -> bytes:
    skin = _skin(952, "#8a9c74", "#4d6148", ("#5a5048", "#8b8278"), 8, 6, 11, 2.4, felt="#6b5a48")
    return neutral(skin)


@cache
def _candelabra_skin() -> bytes:
    return neutral(_skin(953, "#7e9a5e", "#4e6b41", ("#5b4a38",), 12, 2, 6, 2.4, sharp=1.6))


@cache
def _cushion_top() -> bytes:
    """The mound from above: pale four-angled stem ends, close together, on their shade."""
    s = 256
    rng = np.random.default_rng([954, 12])
    img = np.zeros((s, s, 4), dtype=np.uint8)
    img[...] = (*_rgb("#5c7050"), 255)
    for j in range(10):
        for i in range(10):
            x = (i + 0.5 * (j % 2) + rng.uniform(-0.18, 0.18)) * s / 10
            y = (j + 0.5 + rng.uniform(-0.18, 0.18)) * s / 10
            a, g = rng.uniform(0, math.pi / 2), rng.uniform(0.86, 1.1)
            for q in range(4):
                b = a + q * math.pi / 2
                _wrapped(img, x, y, 11 * math.cos(b), 11 * math.sin(b), 9, _rgb("#8ea67e"), g)
            for q in range(4):
                b = a + q * math.pi / 2
                _wrapped(img, x, y, 10 * math.cos(b), 10 * math.sin(b), 2, _rgb("#b9ad8c"), g)
    return _opaque(img)


def _cut(img: Img) -> bytes:
    """The card with its empty texels in its own mean colour, so that no dark rim shows."""
    from three_dgeo_tiles.vegetation.instancing import _png

    on = img[..., 3] > 0
    out = img.copy()
    count = int(on.sum())
    for c in range(3):
        out[~on, c] = int(img[on][:, c].astype(np.int64).sum()) // count
    return _png(out)


@cache
def _cushion_stems() -> bytes:
    """A row of upright stems, two faces of each seen, with paired spines on the edges."""
    w, h = 256, 192
    rng = np.random.default_rng([954, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    for k in range(9):
        x, top = w * (k + 0.5) / 9 + rng.uniform(-3, 3), h * rng.uniform(0.03, 0.34)
        g = rng.uniform(0.88, 1.08)
        for dx, shade in ((-5.0, 0.86), (5.0, 1.1)):
            line = ((x + dx, h - 1.0), (x + dx, (h + top) / 2), (x + dx * 0.7, top))
            _stroke(img, line, 11, 10, _rgb("#8aa379"), 0.72 * shade * g, shade * g)
        for y in range(int(top) + 6, h, 11):
            _stroke(img, ((x - 3, y), (x, y), (x + 3, y)), 2, 2, _rgb("#a8987a"), 1.0, 1.0)
    return _cut(img)


def _blades(seed: int, size: tuple[int, int], blades: int, foot: float, width: float,
            colours: tuple[str, ...], edge: str) -> bytes:  # fmt: skip
    """Narrow stiff leaves side by side, fanning a little from the foot of the card to
    points at uneven heights; ``edge``: the colour of the toothed or thready margin.

    About half of the card is leaf, and the texels beside a leaf keep some alpha: with 37%
    leaf and none, the whole head fell below the alpha cut-off at about 150 m, where a card
    is a pixel or two wide, and only the yucca's stems were left."""
    w, h = size
    rng = np.random.default_rng([seed, 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    order = sorted(range(blades), key=lambda k: -abs(k - (blades - 1) / 2))
    for k in order:  # the middle ones lie on top
        t = k / (blades - 1) - 0.5
        x0, x2 = w * (0.5 + t * foot), w * (0.5 + t * 0.94) + rng.uniform(-4, 4)
        y2 = h * (0.01 + 0.5 * abs(t) ** 1.5 + rng.uniform(0.0, 0.10))
        x1 = x0 + (x2 - x0) * 0.42
        rgb, g = _rgb(colours[int(rng.integers(0, len(colours)))]), rng.uniform(0.88, 1.1)
        line = ((x0, h - 1.0), (x1, h * 0.5), (x2, y2))
        _stroke(img, line, width * 1.35, 4.0, _rgb(edge), 0.6 * g, 1.0 * g)
        _stroke(img, line, width, 2.0, rgb, 0.62 * g, 1.08 * g)
    return _fringed(img, 1.0, 1)


@cache
def _sotol_leaves() -> bytes:
    greens = ("#8fa085", "#9dac92", "#82957c")
    return _blades(955, (256, 512), 14, 0.34, 18.0, greens, "#b9a878")


@cache
def _yucca_leaves() -> bytes:
    greens = ("#8a9c70", "#99a97c", "#7b9068")
    return neutral(_blades(956, (192, 512), 14, 0.45, 10.5, greens, "#d6d2b4"))


@cache
def _yucca_skirt() -> bytes:
    return _blades(957, (192, 384), 10, 0.6, 14.0, ("#b09c78", "#9c8a6a", "#c2b08c"), "#8a795c")


@cache
def _sotol_plume() -> bytes:
    """A bare stalk below, a long narrow straw-coloured plume above."""
    w, h = 96, 1024
    rng = np.random.default_rng([955, 13])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    c = w / 2
    _stroke(img, ((c, h - 1.0), (c, h / 2), (c, 6.0)), 11, 5, _rgb("#a8966a"), 0.85, 1.05)
    for k in range(260):
        t = k / 259
        y = h * (0.56 - 0.55 * t)
        out = w * 0.42 * min(1.0, 0.35 + 3 * t) * min(1.0, 3.2 * (1 - t) + 0.12)
        dx = (1 if k % 2 else -1) * out * rng.uniform(0.4, 1.0)
        rgb = _rgb(("#d9c890", "#c9b47a", "#e6dcb0")[int(rng.integers(0, 3))])
        line = ((c, y), (c + dx * 0.6, y - 9), (c + dx, y - rng.uniform(10, 26)))
        _stroke(img, line, 8, 5, rgb, rng.uniform(0.8, 0.95), rng.uniform(0.95, 1.1))
    return _cut(img)


@cache
def _yucca_flowers() -> bytes:
    """A stalk with a wide cluster of hanging cream bells over its upper half."""
    w, h = 256, 1024
    rng = np.random.default_rng([956, 13])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    c = w / 2
    _stroke(img, ((c, h - 1.0), (c, h / 2), (c, 10.0)), 20, 8, _rgb("#8c9466"), 0.85, 1.05)
    for k in range(150):
        t = k / 149
        y = h * (0.62 - 0.60 * t)
        out = w * 0.42 * min(1.0, 0.45 + 2.2 * t) * min(1.0, 2.2 * (1 - t) + 0.12)
        dx = (1 if k % 2 else -1) * out * rng.uniform(0.15, 1.0)
        rgb = _rgb(("#f0ead2", "#e4ddbe", "#f6f2e2")[int(rng.integers(0, 3))])
        g = rng.uniform(0.86, 1.04)
        _stroke(img, ((c + dx, y), (c + dx, y + 14), (c + dx * 1.04, y + 27)), 13, 24, rgb, g, g)
    return _cut(img)


def _flower(seed: int, petal: tuple[str, ...], eye: str) -> bytes:
    """One open flower: two rings of pointed petals round a small eye."""
    from PIL import Image, ImageDraw

    s = 256
    rng = np.random.default_rng([seed, 13])
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for ring, reach in ((0, 0.49), (1, 0.36)):
        for k in range(14):
            a = math.tau * (k + 0.5 * ring) / 14
            rgb = _rgb(petal[int(rng.integers(0, len(petal)))])
            fill = _shade(rgb, rng.uniform(0.86, 1.0) + 0.08 * ring)
            _petal(d, s / 2, s / 2, a, s * reach, s * 0.13, 0.66, fill)
    q = s * 0.09
    d.ellipse([s / 2 - q, s / 2 - q, s / 2 + q, s / 2 + q], fill=_shade(_rgb(eye), 1.0))
    return _finish(im, s // 2, s // 2)


@cache
def _barrel_flower() -> bytes:
    return _flower(950, ("#e8a13a", "#e0872c", "#ecb850"), "#c8582a")


@cache
def _hedgehog_flower() -> bytes:
    return _flower(951, ("#cf3d92", "#c22f86", "#dc5aa6"), "#d8cf6a")


def _mat(texture: str, alpha: bool) -> dict[str, Any]:
    out: dict[str, Any] = {"texture": texture, "alpha": alpha, "color": [1, 1, 1, 1]}
    # the strips draw their own backs (``fern_models._frond``)
    return out | ({"double_sided": False} if alpha else {})


_SOLID: dict[str, Callable[[], bytes]] = {
    "barrel_cactus": _barrel_skin,
    "hedgehog_cactus": _hedgehog_skin,
    "organ_pipe_cactus": _organ_pipe_skin,
    "candelabra_euphorbia": _candelabra_skin,
    "cushion_top": _cushion_top,
}
_LEAFY: dict[str, Callable[[], bytes]] = {
    "cushion_euphorbia": _cushion_stems,
    "sotol": _sotol_leaves,
    "yucca_soaptree": _yucca_leaves,
}
MATERIALS: dict[str, dict[str, Any]] = (
    {f"leaves_{n}": _mat(f"leaf_{n}.png", False) for n in _SOLID}
    | {f"leaves_{n}": _mat(f"leaf_{n}.png", True) for n in _LEAFY}
    | {"skirt_yucca": _mat("skirt_yucca.png", True)}
)
TEXTURES: dict[str, Callable[[], bytes]] = {
    f"leaf_{n}.png": make for n, make in (_SOLID | _LEAFY).items()
} | {
    "skirt_yucca.png": _yucca_skirt,
    "flower_barrel_cactus.png": _barrel_flower,
    "flower_hedgehog_cactus.png": _hedgehog_flower,
    "flower_sotol.png": _sotol_plume,
    "flower_yucca_soaptree.png": _yucca_flowers,
}
#: Mid-range twins drawn here instead of by ``instancing.mid_model``'s general rule.
MID_TWINS: dict[str, Callable[[], Builder]] = {
    "organ_pipe_cactus": _organ_pipe_twin,
    "yucca_soaptree": _yucca_twin,
}
#: Half the crowns' lift: at 150 m the columns were 7% brighter than the full model with all of
#: it, and 28% darker with none.
MID_LIFTS: dict[str, float] = {"organ_pipe_cactus": 0.5}
MODELS: dict[str, Callable[[], Model]] = {
    "barrel_cactus": barrel_cactus,
    "candelabra_euphorbia": candelabra_euphorbia,
    "cushion_euphorbia": cushion_euphorbia,
    "hedgehog_cactus": hedgehog_cactus,
    "organ_pipe_cactus": organ_pipe_cactus,
    "sotol": sotol,
    "yucca_soaptree": yucca_soaptree,
}
