# SPDX-License-Identifier: AGPL-3.0-or-later
"""Crops trained along a row (owner, hub #65, 31 December 2026): grape vine, hop, kiwifruit.

Each model is one plant with its length of row, along x, so a row is the model repeated at
its spacing (:data:`SPACING_M`). Posts and wires belong to the row, not to the plant.

- **grape_vine** (*Vitis vinifera*), shoots trained upright: a trunk, two arms along the
  fruiting wire and a thin wall of leaves above it.
- **hop** (*Humulus lupulus*): one leafy column up a string. The bines are cut down at
  harvest, so all but the stubs at the foot are ``leaves`` parts, which winter removes.
- **kiwifruit** (*Actinidia*) on a pergola: a trunk, two leaders along the row, canes to
  both sides and a flat roof of leaves.

**From the sources** (CC BY; read 1 January 2027):

- vine: 1.52 m along rows 2.13 m apart, arms 0.96 m above the ground
  (doi:10.3389/fpls.2022.1015574); 1.20 m along rows 2.50 m apart (10.3390/plants15020243);
  leaf wall about 0.5 m thick (10.3390/s16122136).
- hop: trellis 5 to 8 m, rows 2.4 to 4.6 m apart, plants 0.9 to 1.5 m apart, one or two
  strings each (10.1186/1471-2156-15-22, 10.1186/1471-2164-14-360, 10.3390/foods9050541,
  10.1002/tpg2.70238, 10.3390/jof7060490).
- kiwifruit: roof 1.8 m high and 4 m wide over rows 4 m apart (10.3390/s23177570); roof at
  2 m, 3 m along rows 4 m apart (10.3390/plants14162580); trunk about 1.5 m with two leaders
  (10.3389/fpls.2023.1143525).

- vine: wire at 0.90 m, canopy to about 2.2 m (10.1038/s41598-023-44019-4); 6 to 16
  bunches a vine (10.3390/plants10081675, 10.3389/fpls.2024.1427366).
- hop cone: 3.5 cm long (10.3390/plants14223516).
- kiwifruit, 'Hayward': 66 x 54 x 46 mm (10.3390/s16071012).

**When the crop hangs** (northern days; for the season profiles): grapes coloured from
about 22 July and picked from 31 August to mid-September (10.3390/plants15172631,
10.3389/fpls.2026.1911234); hops cut from late August to early September
(10.3390/ph15080976, 10.17113/ftb.57.04.19.6269); kiwifruit on the vine from June to
October (10.1002/ps.8812).

**Judged by eye, no source yet:** the hop column's width, every leaf's size on its card, a
bunch of grapes' size (0.17 m), and how many cones and kiwifruit are drawn (fewer than a
real plant carries, to keep the models light).

The crop is a part of its own, drawn only in its season: ``fruit_grape``, ``fruit_kiwi``
and, as hop cones are flower heads, ``flower_hop``.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from functools import cache, partial
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.amazon_models import lobe
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.shrub_models import (
    Twig,
    _card,
    _draw_leaf,
    _finish,
    _out,
    _pick,
    _rgb,
    _shade,
    _unit,
)

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]

#: One plant's length of row, and the distance between rows (m).
SPACING_M: dict[str, tuple[float, float]] = {
    "grape_vine": (1.5, 2.4),
    "hop": (1.0, 3.0),
    "kiwifruit": (3.0, 4.0),
}
SEEDS = {"grape_vine": 1101, "hop": 1102, "kiwifruit": 1103}
_BARK = "stems_crop"


def _v(x: float, y: float, z: float) -> F:
    return np.array([x, y, z], dtype=np.float64)


def _sheet(b: Builder, mat: str, grid: F, normal: F, tile_m: float, flip: bool = False) -> None:
    """A bent sheet of ``grid`` (rows, columns, 3), lit with ``normal``; its texture repeats
    every ``tile_m``."""
    n, m = grid.shape[:2]
    pos = grid.reshape(-1, 3)
    along = np.r_[0.0, np.cumsum(vm.norm(np.diff(grid[0], axis=0), axis=1))]
    up = np.r_[0.0, np.cumsum(vm.norm(np.diff(grid[:, 0], axis=0), axis=1))]
    uv = np.stack(np.meshgrid(along, up), axis=-1).reshape(-1, 2) / tile_m
    tris = []
    for i in range(n - 1):
        for k in range(m - 1):
            a, c = i * m + k, (i + 1) * m + k
            tris += [[a, a + 1, c], [a + 1, c + 1, c]]
    t = np.array(tris)
    b.add(mat, pos, np.tile(_unit(normal), (len(pos), 1)), uv, t[:, ::-1] if flip else t)


def _bunch(b: Builder, top: F, length: float, sides: int) -> None:
    """A bunch of grapes hanging from ``top``: broad shoulders, narrowing to its tip."""
    down = np.array([0.0, 0.22, 0.62, 1.0]) * length
    wide = np.array([0.12, 0.34, 0.25, 0.03]) * length
    ring = [_out(2 * math.pi * k / sides) for k in range(sides + 1)]
    pos = np.array([top - UP * y + o * w for y, w in zip(down, wide, strict=True) for o in ring])
    tilt = np.array([0.9, 0.35, -0.3, -0.7])
    nrm = np.array([_unit(o + UP * t) for t in tilt for o in ring])
    uv = np.array([[2.0 * k / sides, y / length] for y in down for k in range(sides + 1)])
    tris = []
    for i in range(3):
        for k in range(sides):
            a0, b0 = i * (sides + 1) + k, (i + 1) * (sides + 1) + k
            tris += [[a0, b0, a0 + 1], [a0 + 1, b0, b0 + 1]]
    b.add("fruit_grape", pos, nrm, uv, np.array(tris))


def _named(b: Builder, name: str, low: bool) -> Model:
    call = f"{name}(low=True)" if low else f"{name}()"
    return b.model(
        f"{name}_low" if low else name, f"three_dgeo_tiles.vegetation.crop_models.{call}"
    )


def grape_vine(low: bool = False) -> Model:
    rng = np.random.default_rng([SEEDS["grape_vine"], 1])
    b = Builder()
    span, wire, top = SPACING_M["grape_vine"][0], 0.96, 2.0
    foot = np.array([[0.02, 0, 0.01], [-0.03, 0.35, -0.02], [0.03, 0.70, 0.02], [0, wire, 0]])
    thick = [0.036, 0.028, 0.026, 0.030]
    b.tube(_BARK, foot[::3] if low else foot, thick[::3] if low else thick, 3 if low else 5)
    for side in (-1.0, 1.0):
        arm = np.array(
            [
                [0, wire - 0.03, 0],
                [side * span * 0.25, wire + 0.02, 0.01],
                [side * span / 2, wire, 0],
            ]
        )
        thin = [0.024, 0.018, 0.012]
        b.tube(_BARK, arm[::2] if low else arm, thin[::2] if low else thin, 3 if low else 4)
    # upright canes: what is left of the wall in winter
    for x in np.linspace(-0.46, 0.46, 5 if low else 9) * span:
        lean, h = rng.uniform(-0.06, 0.06), rng.uniform(0.6, 0.95)
        path = np.array([[x, wire, 0], [x + lean, wire + h, rng.uniform(-0.05, 0.05)]])
        b.tube(_BARK, path, [0.009, 0.006] if low else [0.006, 0.004], 3)
    # the wall: a leafy sheet down the middle, seen from both sides, and cards standing off it
    xs = np.linspace(-span / 2, span / 2, 2 if low else 5)
    wide = 1.5 if low else 1.0  # fewer shoots, each larger
    ys = np.array([wire - 0.08, wire + 0.45, top - 0.16])
    for z in (-1.0, 1.0):
        half = np.array([0.05, 0.10, 0.05])
        grid = np.array([[_v(x, y, z * h) for x in xs] for y, h in zip(ys, half, strict=True)])
        _sheet(b, "leaves_grape_vine", grid, _v(0, 0.35, z * 0.94), 0.8, flip=z < 0)
        n = 4 if low else 10
        for i in range(2 * n):
            x = (i % n + 0.5 + rng.uniform(-0.3, 0.3)) / n * span - span / 2
            y = (wire if i < n else wire + 0.46) + rng.uniform(-0.12, 0.12)
            d = _v(rng.uniform(-0.35, 0.35), 1.0, z * rng.uniform(0.05, 0.42))
            size = rng.uniform(0.46, 0.58) * (1.15 if low else 1.0)
            at = _v(x, y, z * rng.uniform(0.07, 0.15))
            _card(
                b,
                "leaves_grape_vine_shoot",
                at,
                d,
                _v(0, 0.3, z),
                (size, size * wide),
                _v(0, 0.5, z),
            )
        n = 2 if low else 5
        for i in range(n):  # shoots that have outgrown the top wire
            x = (i + 0.5 + rng.uniform(-0.35, 0.35)) / n * span - span / 2
            at, s = _v(x, top - rng.uniform(0.34, 0.46), z * 0.03), rng.uniform(0.40, 0.56)
            d = _v(rng.uniform(-0.45, 0.45), 1.0, z * rng.uniform(0.0, 0.35))
            _card(b, "leaves_grape_vine_shoot", at, d, _v(0, 0.2, z), (s, s * wide), _v(0, 0.7, z))
    n = 4 if low else 10
    for i in range(n):  # bunches at the foot of the wall, both sides in turn
        x = (i + 0.5 + rng.uniform(-0.3, 0.3)) / n * span - span / 2
        z = (1 if i % 2 else -1) * rng.uniform(0.11, 0.18)
        size = rng.uniform(0.15, 0.19) * (1.3 if low else 1.0)
        _bunch(b, _v(x, wire + rng.uniform(-0.06, 0.06), z), size, 3 if low else 5)
    return _named(b, "grape_vine", low)


def _hop_radius(t: float) -> float:
    """The column's radius (m) at share ``t`` of its height: bare feet, full at the top."""
    return float(
        np.interp(t, [0.0, 0.08, 0.2, 0.55, 0.85, 1.0], [0.05, 0.14, 0.24, 0.34, 0.44, 0.2])
    )


def hop(low: bool = False) -> Model:
    rng = np.random.default_rng([SEEDS["hop"], 1])
    b = Builder()
    height = 6.0
    for k in range(1 if low else 3):  # the stubs left at the foot
        a = 2.1 * k + 0.4
        b.tube(_BARK, np.array([[0, 0, 0], _out(a) * 0.05 + UP * 0.18]), [0.012, 0.008], 3)
    ts = np.array([0.0, 0.2, 0.86, 1.0] if low else [0.0, 0.08, 0.22, 0.4, 0.58, 0.76, 0.9, 1.0])
    sides = 5 if low else 6
    ring = [_out(2 * math.pi * k / sides) for k in range(sides + 1)]
    pos = np.array([o * 0.72 * _hop_radius(t) + UP * t * height for t in ts for o in ring])
    nrm = np.array([_unit(o * 0.9 + UP * 0.4) for _ in ts for o in ring])
    uv = np.array([[2.0 * k / sides, t * height / 0.9] for t in ts for k in range(sides + 1)])
    tris = []
    for i in range(len(ts) - 1):
        for k in range(sides):
            a0, b0 = i * (sides + 1) + k, (i + 1) * (sides + 1) + k
            tris += [[a0, b0, a0 + 1], [a0 + 1, b0, b0 + 1]]
    b.add("leaves_hop", pos, nrm, uv, np.array(tris))
    n = 22 if low else 64
    for i in range(n):
        t = 0.06 + 0.93 * (i + rng.uniform(0, 1)) / n
        az = i * 2.399963 + rng.uniform(-0.3, 0.3)
        r, o = _hop_radius(t), _out(az)
        size = float(np.interp(t, [0, 0.3, 1], [0.34, 0.55, 0.68])) * rng.uniform(0.85, 1.12)
        size *= 1.5 if low else 1.0  # fewer, each larger
        # side shoots lie along the column, up or hanging, their tips standing off it
        up = -1.0 if i % 3 == 0 else 1.0
        d = _v(-o[2], 0, o[0]) * rng.uniform(-0.6, 0.6) + UP * up + o * rng.uniform(0.15, 0.6)
        at = o * r * 0.62 + UP * (min(t, 0.95) * height - up * size * 0.4)
        _card(b, "leaves_hop_shoot", at, d, o, (size, size), o + UP * 0.45, back=i % 2 == 0)
    n = 12 if low else 30
    for i in range(n):  # cones on the side shoots, most of them high up
        t = 0.3 + 0.66 * ((i + rng.uniform(0, 1)) / n) ** 0.8
        o = _out(i * 2.399963 + rng.uniform(-0.3, 0.3))
        s = rng.uniform(0.38, 0.5) * (1.35 if low else 1.0)
        at = o * (_hop_radius(t) + 0.06) + UP * t * height
        d = -UP + o * 0.12 + _v(-o[2], 0, o[0]) * rng.uniform(-0.3, 0.3)
        _card(b, "flower_hop", at, d, o, (s, s), o + UP * 0.5)
    return _named(b, "hop", low)


def kiwifruit(low: bool = False) -> Model:
    rng = np.random.default_rng([SEEDS["kiwifruit"], 1])
    b = Builder()
    (span, wide), roof = SPACING_M["kiwifruit"], 1.8
    trunk = np.array([[0, 0, 0], [0.04, 0.6, 0.03], [-0.02, 1.2, -0.02], [0, roof - 0.12, 0]])
    thick = [0.075, 0.058, 0.055, 0.05]
    b.tube(_BARK, trunk[::3] if low else trunk, thick[::3] if low else thick, 4 if low else 6)
    for side in (-1.0, 1.0):
        lead = np.array(
            [[0, roof - 0.14, 0], [side * span * 0.2, roof, 0.03], [side * span / 2, roof, 0]]
        )
        thin = [0.042, 0.034, 0.024]
        b.tube(_BARK, lead[::2] if low else lead, thin[::2] if low else thin, 3 if low else 5)
    for i, x in enumerate(
        np.linspace(-0.46, 0.46, 4 if low else 9) * span
    ):  # canes tied across the wires
        for side in (-1.0, 1.0):
            reach = wide * rng.uniform(0.38, 0.49)
            end = x + rng.uniform(-0.12, 0.12) + 0.08 * (i % 2)
            cane = np.array([[x, roof, 0], [(x + end) / 2, roof + 0.05, side * reach / 2],
                             [end, roof, side * reach]])  # fmt: skip
            fine = [0.014, 0.012, 0.009] if low else [0.010, 0.008, 0.006]
            b.tube(_BARK, cane[::2] if low else cane, fine[::2] if low else fine, 3)
    xs = np.linspace(-span / 2, span / 2, 3 if low else 6)
    zs = np.linspace(-wide / 2, wide / 2, 5 if low else 9) * (1.04 if low else 1.0)
    wave = rng.uniform(-0.05, 0.05, size=(len(zs), len(xs)))
    wave[:, -1] = wave[:, 0]  # the next plant's roof carries on from this one's
    for up, y in ((1.0, roof + 0.16), (-1.0, roof + 0.02)):
        # a single-sided sheet each way: the roof from above, its shade from below
        grid = np.array(
            [[_v(x, y + wave[i, k] - 0.10 * (2 * abs(z) / wide) ** 4, z) for k, x in enumerate(xs)]
             for i, z in enumerate(zs)]
        )  # fmt: skip
        _sheet(b, "leaves_kiwifruit", grid, _v(0, up, 0), 1.0, flip=up > 0)
    for _ in range(18 if low else 46):  # shoots standing up from the roof
        at = _v(rng.uniform(-0.5, 0.5) * span, roof + 0.1, rng.uniform(-0.48, 0.48) * wide)
        a = rng.uniform(0, 2 * math.pi)
        d = _out(a) + UP * rng.uniform(0.15, 0.7)
        s = rng.uniform(0.5, 0.72) * (1.25 if low else 1.0)
        _card(b, "leaves_kiwifruit_shoot", at, d, UP, (s, s), UP + _out(a) * 0.35)
    for side in (-1.0, 1.0):  # and hanging over the edge into the alley
        n = 4 if low else 8
        for k in range(n):
            at = _v(
                (k + rng.uniform(0.2, 0.8)) / n * span - span / 2,
                roof + 0.12,
                side * wide * (0.45 if low else 0.47),
            )
            d = _v(rng.uniform(-0.3, 0.3), -rng.uniform(0.5, 1.1), side * 0.5)
            s = rng.uniform(0.45, 0.65)
            across = s * (1.6 if low else 1.0)
            _card(
                b,
                "leaves_kiwifruit_shoot",
                at,
                d,
                _v(0, 0.3, side),
                (s, across),
                _v(0, 0.6, side),
                back=True,
            )
    n = 6 if low else 24
    for i in range(n):  # fruit hanging under the roof, each side of the leaders
        x = ((i // 2 + rng.uniform(0.1, 0.9)) / (n / 2) - 0.5) * span
        z = (1 if i % 2 else -1) * rng.uniform(0.12, 0.44) * wide
        fat = 1.6 if low else 1.15  # a few flat faces fill less than an egg
        at = _v(x, roof - rng.uniform(0.07, 0.2), z)
        lobe(b, at, (0.025 * fat, 0.033 * fat, 0.025 * fat), nu=4, nv=3, mat="fruit_kiwi")
    return _named(b, "kiwifruit", low)


# -- the cards -----------------------------------------------------------------------------

#: Leaf length as a share of the card, leaf shape and colours. The stem colour is the stalk's.
LEAVES: dict[str, tuple[int, Twig]] = {
    "grape_vine": (105, Twig((0.17, 0.25), 1.30, 0.42, 1, 6, (60.0, 30.0),
        (("#5c8138", 4), ("#4b6e2f", 2.5), ("#769a49", 2), ("#86a252", 0.3)),
        "#a3b56c", "#8a8f4e", gloss=0.10)),
    "hop": (130, Twig((0.15, 0.24), 1.05, 0.40, 1, 6, (60.0, 30.0),
        (("#54793a", 4), ("#446531", 2.5), ("#6d9148", 2), ("#84a158", 0.4)),
        "#94ab66", "#8b7a4c", gloss=0.06)),
    "kiwifruit": (76, Twig((0.20, 0.29), 0.94, 0.50, 1, 6, (60.0, 30.0),
        (("#4f7439", 4), ("#40622f", 2.5), ("#668b46", 2), ("#7d9a56", 0.3)),
        "#a2b57c", "#8c6a48", gloss=0.14)),
}  # fmt: skip


#: Outline of a broad lobed leaf: angle from the tip (degrees) and reach (share of its length).
PALMATE: dict[str, tuple[tuple[float, float], ...]] = {
    "grape_vine": ((0, 1.0), (12, 0.82), (24, 0.66), (31, 0.60), (42, 0.80), (52, 0.88), (62, 0.74),
                   (78, 0.56), (92, 0.62), (108, 0.66), (126, 0.54), (150, 0.44), (172, 0.20)),
    "hop": ((0, 1.0), (10, 0.80), (20, 0.58), (28, 0.42), (40, 0.66), (50, 0.84), (60, 0.68),
            (76, 0.50), (96, 0.46), (120, 0.42), (150, 0.36), (172, 0.16)),
}  # fmt: skip


def _leaf(d: Any, sp: str, x: float, y: float, a: float, length: float, tw: Twig,
          rgb: tuple[int, int, int], g: float) -> None:  # fmt: skip
    """One leaf of ``sp`` from (x, y) at angle ``a`` (0 up, clockwise)."""
    if sp not in PALMATE:
        _draw_leaf(d, x, y, a, length, tw, rgb, g)
        return
    size = length * 0.72  # the blade reaches back past its stalk
    cx, cy = x + math.sin(a) * length * 0.28, y - math.cos(a) * length * 0.28
    vein = _shade(_rgb(tw.midrib), g * 0.92)
    for sign, shade in ((-1.0, 0.88), (1.0, 1.02 + tw.gloss)):
        edge = [
            (cx + math.sin(a + sign * math.radians(t)) * r * size,
             cy - math.cos(a + sign * math.radians(t)) * r * size)
            for t, r in PALMATE[sp]
        ]  # fmt: skip
        d.polygon([(cx, cy), *edge], fill=_shade(rgb, g * shade))
        for t, r in ((50.0, 0.74), (106.0, 0.5)):
            b = a + sign * math.radians(t)
            end = (cx + math.sin(b) * r * size, cy - math.cos(b) * r * size)
            d.line([(cx, cy), end], fill=vein, width=max(1, round(length * 0.014)))
    end = (cx + math.sin(a) * 0.9 * size, cy - math.cos(a) * 0.9 * size)
    d.line([(cx, cy), end], fill=vein, width=max(1, round(length * 0.02)))


@cache
def _leaf_card(sp: str, size: int = 512) -> bytes:
    """Leaves over one another, every way but mostly hanging, repeating at all four edges."""
    from PIL import Image, ImageDraw

    count, tw = LEAVES[sp]
    rng = np.random.default_rng([SEEDS[sp], 21])
    s = size * 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(count):
        q = k / (count - 1)  # from the shade out
        x, y = rng.uniform(0, s), rng.uniform(0, s)
        a = math.pi + rng.normal(0.0, 0.9)
        ln, rgb, g = rng.uniform(*tw.leaf_len) * s, _pick(rng, tw.colours), 0.66 + 0.42 * q
        for dx in (-s, 0, s):
            for dy in (-s, 0, s):
                _leaf(d, sp, x + dx, y + dy, a, ln, tw, rgb, g)
    return _finish(im, size, size)


@cache
def _shoot_card(sp: str, size: int = 512) -> bytes:
    """A leafy shoot with a loose edge, foot at the bottom: large leaves low, small at the tip."""
    from PIL import Image, ImageDraw

    count, tw = LEAVES[sp]
    rng = np.random.default_rng([SEEDS[sp], 22])
    s = size * 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = count // 2
    for k in range(n):
        q = k / (n - 1)
        t = rng.uniform(0.0, 1.0)  # up the shoot
        half = 0.27 * math.sin(math.pi * (0.2 + 0.72 * t)) ** 0.7
        across = rng.uniform(-1.0, 1.0)
        ln = rng.uniform(*tw.leaf_len) * s * (1.0 - 0.35 * t)
        # leaves point away from the shoot's middle line, upwards at its tip
        a = across * (1.9 - 1.1 * t) + rng.normal(0.0, 0.35)
        x = s * (0.5 + across * half * 0.8) - math.sin(a) * ln * 0.35
        y = s * (0.88 - 0.70 * t) + math.cos(a) * ln * 0.35
        _leaf(d, sp, x, y, a, ln, tw, _pick(rng, tw.colours), 0.70 + 0.40 * q)
    return _finish(im, size, size)


def _bark() -> bytes:
    """Grey-brown bark that peels in strips."""
    from three_dgeo_tiles.vegetation.instancing import _png

    rng = np.random.default_rng([1100, 47])
    streak = rng.uniform(0.72, 1.2, size=(1, 64, 1)) * rng.uniform(0.92, 1.08, size=(64, 1, 1))
    rgb = np.clip(np.array(_shade(_rgb("#75614e"), 1.0)[:3], dtype=float) * streak, 0, 255)
    return _png(np.concatenate([rgb, np.full((64, 64, 1), 255.0)], axis=2).astype(np.uint8))


@cache
def _grapes(size: int = 128) -> bytes:
    """Dark berries with their bloom, packed close; repeats at all four edges."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["grape_vine"], 23])
    s, n = size * 4, 6
    im = Image.new("RGBA", (s, s), (24, 17, 30, 255))
    d = ImageDraw.Draw(im)
    step = s / n
    for j in range(n):
        for i in range(n):
            x = (i + 0.5 * (j % 2) + rng.uniform(-0.1, 0.1)) * step
            y = (j + 0.5 + rng.uniform(-0.1, 0.1)) * step
            c = _rgb(("#3f2f55", "#4a3560", "#35294b", "#54365c")[int(rng.integers(4))])
            for dx in (-s, 0, s):
                for dy in (-s, 0, s):
                    for q, g, off in ((0.56, 0.8, 0.0), (0.44, 1.05, 0.05), (0.2, 1.5, 0.17)):
                        r0, cx, cy = q * step, x + dx - off * step, y + dy - off * step
                        d.ellipse([cx - r0, cy - r0, cx + r0, cy + r0], fill=_shade(c, g))
    return _finish(im, size, size)


@cache
def _hop_cones(size: int = 512) -> bytes:
    """Hop cones hanging in loose bunches from a shoot at the top of the card."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["hop"], 24])
    s = size * 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(34):
        x = s * (0.5 + rng.uniform(-0.36, 0.36))
        y = s * rng.uniform(0.06, 0.84)
        ln = s * rng.uniform(0.070, 0.092)  # 3.5 cm on a card of about 0.44 m
        c = _rgb(("#a9b866", "#b6c274", "#9aae5c")[int(rng.integers(3))])
        g = 0.82 + 0.26 * k / 33
        d.line([(x, y - ln * 0.7), (x, y)], fill=_shade(_rgb("#7f9350"), 0.9), width=4)
        for j in range(5):  # overlapping scales, from the tip up so the top ones cover
            t = 1.0 - j / 4
            w = ln * 0.34 * math.sin(math.pi * (0.2 + 0.68 * (1 - t))) + 2
            cy = y + ln * (0.14 + 0.72 * t)
            for sign in (-1, 1):
                box = [x + sign * w * 0.45 - w * 0.62, cy - ln * 0.2,
                       x + sign * w * 0.45 + w * 0.62, cy + ln * 0.14]  # fmt: skip
                d.ellipse(box, fill=_shade(c, g * (0.86 if sign < 0 else 1.04)))
    return _finish(im, size, size)


def _kiwi_skin() -> bytes:
    """Brown, finely haired skin."""
    from three_dgeo_tiles.vegetation.instancing import fruit_texture

    return fruit_texture("#7a6038", seed=1103)


_OTHER: dict[str, Callable[[], bytes]] = {
    "stem_crop.png": _bark,
    "fruit_grape.png": _grapes,
    "fruit_kiwi.png": _kiwi_skin,
    "flower_hop.png": _hop_cones,
}
TEXTURES: dict[str, Callable[[], bytes]] = (
    {f"leaf_{sp}.png": partial(_leaf_card, sp) for sp in LEAVES}
    | {f"leaf_{sp}_shoot.png": partial(_shoot_card, sp) for sp in LEAVES}
    | _OTHER
)
MATERIALS: dict[str, dict[str, Any]] = {
    f"leaves_{sp}{part}": {
        "texture": f"leaf_{sp}{part}.png",
        "alpha": True,
        "double_sided": False,
        "color": [1, 1, 1, 1],
    }
    for sp in LEAVES
    for part in ("", "_shoot")
} | {
    _BARK: {"texture": "stem_crop.png", "alpha": False, "color": [1, 1, 1, 1]},
    "fruit_grape": {"texture": "fruit_grape.png", "alpha": False, "color": [1, 1, 1, 1]},
    "fruit_kiwi": {"texture": "fruit_kiwi.png", "alpha": False, "color": [1, 1, 1, 1]},
    "flower_hop": {"texture": "flower_hop.png", "alpha": True, "double_sided": True,
                   "color": [1, 1, 1, 1]},
}  # fmt: skip
MODELS: dict[str, Callable[[], Model]] = {
    "grape_vine": grape_vine,
    "hop": hop,
    "kiwifruit": kiwifruit,
}
#: The low versions, for rows further off (``<name>_low``).
MODELS |= {
    "grape_vine_low": partial(grape_vine, low=True),
    "hop_low": partial(hop, low=True),
    "kiwifruit_low": partial(kiwifruit, low=True),
}
