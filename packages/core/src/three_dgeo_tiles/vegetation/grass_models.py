# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated grass and tussock tufts for close views (owner, hub #47, 26 Dec 2026: "Can we
generate some grasses for use in very close views?"; species approved 21:46Z).

The forms follow the M12 agent's target-form table (``Grasses/target_forms.md``, from its
sourced reports ``nz_tussocks.md`` and ``world_grasses.md``). As agreed on hub #47, a tuft
is a few alpha-cut cards, not modelled blade by blade:

- ``crossed``: ``cards`` vertical cards through the centre at equal angles (two cross at
  90°, three at 60°), each leaning a little about its own width so the clump opens.
- ``star``: ``cards`` cards set edge-on from the centre outwards, plus optionally one
  horizontal card on top: a low dome (*Triodia*) seen from above reads as a mound, not
  as a thin cross.
- ``fan``: strap leaves (harakeke) as bent strips of three segments on a small ring,
  each tilted out and its upper third drooping.

Leaves are on ``leaves_grass_<id>`` (tinted per instance like tree leaves). Heads,
plumes and flower stalks are separate cards on a ``flower_<id>`` part, so they are not
tinted and are drawn only in their window (the flower node, §5.4 amendment); a species
whose heads appear only on some clumps (red tussock in mast years, toetoe, kōrari,
alang-alang) has a ``<id>_flowering`` model beside its foliage-only one, and placement
chooses the share. Sizes are in metres; the library normalises to ``REF_HEIGHT_M`` and
placement scales each tuft to its own height.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.tiered_models import _CARD_TRIS

if TYPE_CHECKING:
    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
_QUAD = np.array([[0, 1, 2], [0, 2, 3]])


@dataclass(frozen=True)
class TuftForm:
    """One species' tuft (``target_forms.md``): the leaf clump and, optionally, heads.

    ``height_m`` × ``width_m`` is the leaf clump; heads (``heads`` cards, crossed in
    pairs) reach ``head_height_m`` and are ``head_width_m`` wide."""

    layout: str  # crossed | star | fan
    height_m: float
    width_m: float
    cards: int
    lean_deg: float = 10.0
    droop: float = 0.0  # fan: the tip's drop, as a share of the leaf's length
    top_card: bool = False  # star: one horizontal card over the dome
    heads: int = 0
    head_height_m: float = 0.0
    head_width_m: float = 0.1
    #: True: heads on the ``flower_<id>`` part, drawn in the species' window; False: on
    #: ``heads_grass_<id>``, drawn all year (alang-alang, Triodia's seed stems, the kōrari
    #: stalk). Neither is tinted (only ``leaves*`` parts are).
    seasonal: bool = True
    #: Seasonal flower cards at the top of an all-year stalk (kōrari: ``flower_<id>``).
    flower_cards: int = 0


#: The ten approved species (``target_forms.md``, 27 Dec 2026), plus the flowering
#: variants of the four whose heads appear on only some clumps.
FORMS: dict[str, TuftForm] = {
    "tussock_red": TuftForm("crossed", 1.0, 1.1, 3, lean_deg=14.0),
    "tussock_red_flowering": TuftForm(
        "crossed", 1.0, 1.1, 3, lean_deg=14.0, heads=4, head_height_m=1.5, head_width_m=0.35
    ),
    "tussock_silver": TuftForm(
        "crossed", 0.6, 0.7, 2, lean_deg=8.0, heads=2, head_height_m=0.68, head_width_m=0.3
    ),
    "toetoe": TuftForm("crossed", 1.8, 2.0, 3, lean_deg=16.0),  # leaves in the lower 60%
    "toetoe_flowering": TuftForm(
        "crossed", 1.8, 2.0, 3, lean_deg=16.0, heads=6, head_height_m=3.0, head_width_m=0.3
    ),
    "harakeke": TuftForm("fan", 2.0, 0.5, 7, lean_deg=18.0, droop=0.22),
    "harakeke_flowering": TuftForm(
        "fan",
        2.0,
        0.5,
        7,
        lean_deg=18.0,
        droop=0.22,
        heads=2,
        head_height_m=3.5,
        head_width_m=0.5,
        seasonal=False,
        flower_cards=4,
    ),
    "grass_rough": TuftForm(
        "crossed", 0.6, 0.6, 3, lean_deg=12.0, heads=4, head_height_m=0.9, head_width_m=0.18
    ),
    "marram": TuftForm(
        "crossed", 1.1, 1.0, 3, lean_deg=10.0, heads=6, head_height_m=1.1, head_width_m=0.08
    ),
    "triodia_hummock": TuftForm("star", 0.45, 1.5, 4, lean_deg=55.0, top_card=True),
    "triodia_hummock_flowering": TuftForm(
        "star",
        0.45,
        1.5,
        4,
        lean_deg=55.0,
        top_card=True,
        heads=4,
        head_height_m=0.7,
        head_width_m=0.6,
        seasonal=False,
    ),
    "pampas": TuftForm(
        "crossed", 2.0, 2.4, 3, lean_deg=16.0, heads=12, head_height_m=3.0, head_width_m=0.3
    ),
    "bluestem_little": TuftForm(
        "crossed", 0.9, 0.6, 3, lean_deg=6.0, heads=4, head_height_m=0.9, head_width_m=0.12
    ),
    "alang_alang": TuftForm("crossed", 0.9, 0.7, 3, lean_deg=8.0),
    "alang_alang_flowering": TuftForm(
        "crossed",
        0.9,
        0.7,
        3,
        lean_deg=8.0,
        heads=5,
        head_height_m=1.0,
        head_width_m=0.1,
        seasonal=False,
    ),
}

#: The species of each model (its flowering variant shares the species' materials).
SPECIES: dict[str, str] = {name: name.removesuffix("_flowering") for name in FORMS}
#: Tall grasses (2-5 m): placed on the finest tiles first; marked so that placement may
#: later also put them one level up (``target_forms.md`` point 2).
TALL: frozenset[str] = frozenset({"toetoe", "harakeke", "pampas"})
#: Fixed seeds: one model per name.
SEEDS: dict[str, int] = {name: 900 + i for i, name in enumerate(sorted(FORMS))}

#: Rough colours for the generated fallback cards (before the M12 agent's photo cards):
#: the leaf colour per species from the table (ESTIMATE from photos).
LEAF_RGB: dict[str, tuple[int, int, int]] = {
    "tussock_red": (139, 113, 87),
    "tussock_silver": (138, 130, 86),
    "toetoe": (62, 88, 52),
    "harakeke": (52, 78, 46),
    "grass_rough": (96, 122, 64),
    "marram": (128, 140, 112),
    "triodia_hummock": (140, 146, 104),
    "pampas": (98, 124, 112),
    "bluestem_little": (127, 163, 137),
    "alang_alang": (150, 170, 70),
}


#: All-year heads' colours (fallback cards): the kōrari stalk after flowering,
#: Triodia's straw seed stems, alang-alang's white silky heads (``target_forms.md``).
HEAD_RGB: dict[str, tuple[int, int, int]] = {
    "harakeke": (58, 50, 38),
    "triodia_hummock": (201, 185, 138),
    "alang_alang": (242, 240, 234),
}


def _horizontal(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def _unit(v: F) -> F:
    """``v`` scaled to length 1, in plain float arithmetic. ``np.linalg.norm`` goes
    through BLAS, whose kernels differ by CPU in the last bit, and the library lock
    hashes these bytes, so the tufts avoid it (CI runners differ)."""
    x, y, z = (float(c) for c in v)
    n = math.sqrt(x * x + y * y + z * z)
    return np.array([x / n, y / n, z / n]) if n > 1e-9 else np.array([1.0, 0.0, 0.0])


def _cross(a: F, b: F) -> F:
    """The cross product in plain float arithmetic (see :func:`_unit`)."""
    ax, ay, az = (float(c) for c in a)
    bx, by, bz = (float(c) for c in b)
    return np.array([ay * bz - az * by, az * bx - ax * bz, ax * by - ay * bx])


#: A card's texture coordinates, base then tip: glTF puts v = 0 at the image's top row,
#: and the grass cards (the photo cards and :func:`_blades`) have their base at the
#: bottom of the image and the tips at the top, so the base is v = 1 and the tip v = 0.
_CARD_UV_UP = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]])


#: Every card stops this share short of the image's top. Textures repeat, so at the very
#: top the viewer blends in the image's bottom row, the opaque foot, and small prints of
#: it hang above the plant like dashes.
TIP_INSET = 0.02


#: How far a leaf card's normals lean towards up (glTF +y), and how far behind the front
#: its back card sits: 2 cm, in the tuft's own metres before the library's normalisation.
UP_LEAN = 0.6
BACK_OFFSET = 0.02


def _up_lit(n: F) -> F:
    return _unit(n * (1.0 - UP_LEAN) + UP * UP_LEAN)


def _add_quad(b: Builder, mat: str, pos: F, n: F, uv: F, tris: npt.NDArray[np.int64]) -> None:
    """A quad; a leaf quad gets a back card too (the owner's lighting choice (b), hub #47,
    27 Dec 2026). The viewer lights the back of a double-sided card with its normal
    turned away, so half of a tuft's vertical cards read nearly black. The leaf
    materials are single-sided instead (``instancing``: ``double_sided`` false for the
    grass leaf kinds), and each card has a back twin a hair behind it, with the same
    texture and alpha cut, both lit as leaning up."""
    if not mat.startswith("leaves_"):
        b.add(mat, pos, np.tile(n, (4, 1)), uv, tris)
        return
    b.add(mat, pos, np.tile(_up_lit(n), (4, 1)), uv, tris)
    b.add(mat, pos - n * BACK_OFFSET, np.tile(_up_lit(-n), (4, 1)), uv, tris[:, ::-1].copy())


def card(b: Builder, mat: str, base: F, along: F, across: F, length: float,
         width: float) -> None:  # fmt: skip
    """A leaf card (two triangles), as ``tiered_models.card`` but bit-stable across CPUs
    (:func:`_unit`)."""
    a, s = _unit(along), _unit(across)
    n = _unit(_cross(s, a))
    h = s * width / 2
    tip = base + a * length
    pos = np.array([base - h, base + h, tip + h, tip - h])
    _add_quad(b, mat, pos, n, _CARD_UV_UP.copy(), _CARD_TRIS.copy())


def _strip(b: Builder, mat: str, path: F, width: float, side: F) -> None:
    """A bent strap leaf along ``path``: one quad per segment, v running from 1 at the
    base to 0 at the tip (the image's bottom to its top, as :data:`_CARD_UV_UP`)."""
    h = _unit(side) * width / 2
    n_seg = len(path) - 1
    for i in range(n_seg):
        p0, p1 = path[i], path[i + 1]
        n = _unit(_cross(h, _unit(p1 - p0)))
        pos = np.array([p0 - h, p0 + h, p1 + h, p1 - h])
        v0, v1 = 1.0 - i / n_seg, 1.0 - (i + 1) / n_seg
        uv = np.array([[0.0, v0], [1.0, v0], [1.0, v1], [0.0, v1]])
        _add_quad(b, mat, pos, n, uv, _QUAD.copy())


def _leaves(b: Builder, rng: np.random.Generator, f: TuftForm, mat: str, az0: float) -> None:
    h, w = f.height_m, f.width_m
    if f.layout == "crossed":
        step = math.pi / f.cards
        for k in range(f.cards):
            az = az0 + k * step + rng.uniform(-0.08, 0.08)
            lean = math.radians(f.lean_deg) * rng.uniform(0.8, 1.2) * float(rng.choice([-1.0, 1.0]))
            across = _horizontal(az)
            # lean about the card's own width axis, so the card stays a full clump
            along = _unit(UP * math.cos(lean) + _horizontal(az + math.pi / 2) * math.sin(lean))
            card(b, mat, np.zeros(3), along, across, h, w)
    elif f.layout == "star":
        step = 2 * math.pi / f.cards
        for k in range(f.cards):
            az = az0 + k * step + rng.uniform(-0.1, 0.1)
            out = _horizontal(az)
            lean = math.radians(f.lean_deg) * rng.uniform(0.85, 1.15)
            along = _unit(UP * math.cos(lean) + out * math.sin(lean))
            length = h / math.cos(lean)
            card(b, mat, -out * w * 0.05, along, _horizontal(az + math.pi / 2), length, w * 0.45)
        if f.top_card:
            # one card over the dome at 80% of its height, facing up
            a, s = _horizontal(az0), _horizontal(az0 - math.pi / 2)
            card(b, mat, UP * h * 0.8 - a * w * 0.4, a, s, w * 0.8, w * 0.8)
    elif f.layout == "fan":
        ring = 0.06 * w
        for k in range(f.cards):
            az = az0 + 2 * math.pi * k / f.cards + rng.uniform(-0.15, 0.15)
            out = _horizontal(az)
            tilt = math.radians(f.lean_deg) * rng.uniform(0.55, 1.4)  # 10-25 degrees
            length = h * rng.uniform(0.8, 1.1)
            d = _unit(UP * math.cos(tilt) + out * math.sin(tilt))
            base = out * ring
            # stiff below, the upper third drooping outwards
            ts = np.array([0.0, 0.45, 0.72, 1.0])
            sag = np.clip((ts - 0.6) / 0.4, 0.0, None) ** 2 * f.droop * length
            path = np.array([base + d * length * t - UP * s + out * s * 0.6
                             for t, s in zip(ts, sag, strict=True)])  # fmt: skip
            _strip(b, mat, path, w * rng.uniform(0.85, 1.05), _horizontal(az + math.pi / 2))
    else:
        raise ValueError(f"tuft layout {f.layout!r}: crossed, star or fan")


def _heads(b: Builder, rng: np.random.Generator, f: TuftForm, mat: str) -> None:
    """Head cards, crossed in pairs, from near the centre to ``head_height_m``."""
    for _ in range(f.heads // 2 if f.heads > 1 else 1):
        az = rng.uniform(0.0, 2 * math.pi)
        base = _horizontal(az) * f.width_m * 0.15 * math.sqrt(rng.uniform())
        top = f.head_height_m * rng.uniform(0.88, 1.05)
        along = _unit(UP + _horizontal(az) * rng.uniform(0.0, 0.12))
        for roll in (0.0, math.pi / 2):
            card(b, mat, base, along, _horizontal(az + roll), top, f.head_width_m)


def tuft(name: str, seed: int | None = None) -> Model:
    """The model ``name`` of :data:`FORMS`."""
    f = FORMS[name]
    sp = SPECIES[name]
    rng = np.random.default_rng([SEEDS[name] if seed is None else seed, 31])
    b = Builder()
    _leaves(b, rng, f, f"leaves_grass_{sp}", rng.uniform(0.0, math.pi))
    if f.heads:
        _heads(b, rng, f, f"flower_{sp}" if f.seasonal else f"heads_grass_{sp}")
    for _ in range(f.flower_cards):  # flowers along the top fifth of the stalks
        az = rng.uniform(0.0, 2 * math.pi)
        y = f.head_height_m * rng.uniform(0.78, 0.95)
        d = _unit(_horizontal(az) + UP * 0.3)
        card(b, f"flower_{sp}", UP * y, d, _horizontal(az + math.pi / 2), 0.25, 0.12)
    for part in b.parts.values():
        part[2][:] = [np.maximum(uv, [0.0, TIP_INSET]) for uv in part[2]]
    return b.model(name, "generated (grass_models)")


def _blades(rgb: tuple[int, int, int], seed: int, w: int = 256, h: int = 512) -> bytes:
    """A fallback leaf card: arching blades from the bottom centre, alpha-cut, until the
    M12 agent's photo card replaces it."""
    from three_dgeo_tiles.vegetation.instancing import _png

    rng = np.random.default_rng([seed, 5])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    for _ in range(70):
        x0 = w / 2 + rng.normal(0.0, w * 0.06)
        lean = rng.uniform(-0.45, 0.45)
        length = h * rng.uniform(0.55, 1.0)
        shade = rng.uniform(0.75, 1.15)
        col = np.clip(np.asarray(rgb) * shade, 0, 255).astype(np.uint8)
        for t in np.linspace(0.0, 1.0, int(length)):
            y = int(h - 1 - t * length)
            x = int(x0 + lean * w * 0.6 * t**1.6)
            half = max(0, int(2.5 * (1 - t)))
            if 0 <= y < h:
                img[y, max(0, x - half) : min(w, x + half + 1), :3] = col
                img[y, max(0, x - half) : min(w, x + half + 1), 3] = 255
    return _png(img)


def _plume(rgb: tuple[int, int, int], seed: int, w: int = 128, h: int = 256) -> bytes:
    """A fallback all-year head card: a thin stem up the middle with a soft plume in its
    upper third, alpha-cut."""
    from three_dgeo_tiles.vegetation.instancing import _png

    rng = np.random.default_rng([seed, 7])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    img[:, w // 2 - 1 : w // 2 + 1, :3] = np.asarray(rgb) * 0.8
    img[:, w // 2 - 1 : w // 2 + 1, 3] = 255
    for _ in range(900):
        y = int(rng.uniform(0.0, h / 3))
        x = int(w / 2 + rng.normal(0.0, w * 0.12 * (1 - y / h)))
        if 0 <= x < w:
            img[y, x, :3] = np.clip(np.asarray(rgb) * rng.uniform(0.85, 1.1), 0, 255)
            img[y, x, 3] = 255
    return _png(img)


def _fallback(sp: str) -> Callable[[], bytes]:
    return lambda: _blades(LEAF_RGB[sp], SEEDS[sp])


def _head_fallback(sp: str) -> Callable[[], bytes]:
    return lambda: _plume(HEAD_RGB[sp], SEEDS[sp])


MATERIALS: dict[str, dict[str, Any]] = {
    # single-sided: each leaf card draws its own back (:func:`_add_quad`)
    f"leaves_grass_{sp}": {
        "texture": f"leaf_grass_{sp}.png",
        "alpha": True,
        "color": [1, 1, 1, 1],
        "double_sided": False,
    }
    for sp in sorted(set(SPECIES.values()))
}
MATERIALS |= {
    f"heads_grass_{sp}": {"texture": f"heads_grass_{sp}.png", "alpha": True, "color": [1, 1, 1, 1]}
    for sp in sorted(HEAD_RGB)
}
TEXTURES: dict[str, Callable[[], bytes]] = {
    f"leaf_grass_{sp}.png": _fallback(sp) for sp in sorted(set(SPECIES.values()))
} | {f"heads_grass_{sp}.png": _head_fallback(sp) for sp in sorted(HEAD_RGB)}
MODELS: dict[str, Callable[[], Model]] = {name: (lambda n=name: tuft(n)) for name in sorted(FORMS)}  # type: ignore[misc]
