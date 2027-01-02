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
- ``mat``: a low blanket (kikuyu): ``cards`` cards spread over the footprint, each leaning
  well over in its own direction, so that they cover the ground seen from above.

The second set (owner, hub #65, 28 Dec 2026: native dune plants, deergrass and the
North Island verge grasses) follows the small-plants agent's sourced report. Its leaf and
head cards are drawn here (:class:`Blades`, ``_*_head``), each to its species' own blade
width, curl, colours and share of dead leaves.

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
from functools import cache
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

    layout: str  # crossed | star | fan | mat | dome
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
    #: How far the head stalks lean, in degrees [least, most]; (0, 0): nearly upright.
    head_lean_deg: tuple[float, float] = (0.0, 0.0)
    #: Heads that are a globe of spines (female spinifex): ``heads`` globes of three cards
    #: at right angles, ``head_width_m`` across, centred up to ``head_height_m``.
    burst: bool = False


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
    "harakeke": TuftForm("fan", 2.0, 0.5, 7, lean_deg=18.0, droop=0.14),
    "harakeke_flowering": TuftForm(
        "fan",
        2.0,
        0.5,
        7,
        lean_deg=18.0,
        droop=0.14,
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
    "triodia_hummock": TuftForm("dome", 0.45, 1.5, 5, lean_deg=32.0),
    "triodia_hummock_flowering": TuftForm(
        "dome",
        0.45,
        1.5,
        5,
        lean_deg=32.0,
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
    # -- the second set (hub #65, 28 Dec 2026) ------------------------------------------
    # pingao, golden sand sedge (Ficinia spiralis): stiff leaves, the outer third curling
    # over, over a grey dead skirt; dark spiral spikes on some tufts
    "pingao": TuftForm("crossed", 0.6, 0.7, 3, lean_deg=14.0),
    "pingao_flowering": TuftForm(
        "crossed", 0.6, 0.7, 3, lean_deg=14.0, heads=6, head_height_m=0.8, head_width_m=0.075
    ),
    # kowhangatara (Spinifex sericeus): an open silver fan; the spiny globes are on female
    # plants only, which grow in patches of one sex
    "spinifex": TuftForm("crossed", 0.4, 0.65, 3, lean_deg=20.0),
    "spinifex_flowering": TuftForm(
        "crossed",
        0.4,
        0.65,
        3,
        lean_deg=20.0,
        heads=2,
        head_height_m=0.42,
        head_width_m=0.22,
        burst=True,
    ),
    # deergrass (Muhlenbergia rigens): a dense half-dome to the ground, sprays of thin spikes
    "deergrass": TuftForm(
        "crossed",
        0.9,
        1.3,
        4,
        lean_deg=18.0,
        heads=6,
        head_height_m=1.5,
        head_width_m=0.5,
        head_lean_deg=(0.0, 14.0),
    ),
    # kikuyu (Cenchrus clandestinus), unmown: a soft lumpy mat with no visible heads
    "kikuyu": TuftForm("mat", 0.25, 1.0, 16, lean_deg=50.0),
    # paspalum (Paspalum dilatatum): a splayed rosette, leaning stalks with fingered heads
    "paspalum": TuftForm(
        "star",
        0.3,
        0.8,
        5,
        lean_deg=50.0,
        heads=6,
        head_height_m=0.8,
        head_width_m=0.18,
        head_lean_deg=(10.0, 30.0),
    ),
    # desert bunchgrasses (Stipagrostis, Aristida; hub #65, 30 Dec 2026): a small stiff tuft
    # of thread-thin blades, half of them dry, under a haze of feathery awns
    "desert_bunchgrass": TuftForm(
        "crossed",
        0.30,
        0.42,
        3,
        lean_deg=16.0,
        heads=6,
        head_height_m=0.55,
        head_width_m=0.28,
        head_lean_deg=(2.0, 12.0),
    ),
}

#: The species of each model (its flowering variant shares the species' materials).
SPECIES: dict[str, str] = {name: name.removesuffix("_flowering") for name in FORMS}
#: Tall grasses (2-5 m): placed on the finest tiles first; marked so that placement may
#: later also put them one level up (``target_forms.md`` point 2).
TALL: frozenset[str] = frozenset({"toetoe", "harakeke", "pampas"})
#: Seeds of the second set. Each new model is given its own number here, so that adding
#: one never changes another.
_LATER_SEEDS: dict[str, int] = {
    "pingao": 915,
    "pingao_flowering": 916,
    "spinifex": 917,
    "spinifex_flowering": 918,
    "deergrass": 919,
    "kikuyu": 920,
    "paspalum": 921,
    "desert_bunchgrass": 922,
}
#: Fixed seeds: one model per name (the first fifteen in name order).
SEEDS: dict[str, int] = {
    name: 900 + i for i, name in enumerate(sorted(set(FORMS) - set(_LATER_SEEDS)))
} | _LATER_SEEDS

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
#: and the grass cards (the photo cards and :func:`_blade_card`) have their base at the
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
    elif f.layout == "dome":
        # full-width cards through the middle, leaning to either side: a low mound from the
        # side and from above alike
        for k in range(f.cards):
            az = az0 + k * math.pi / f.cards + rng.uniform(-0.06, 0.06)
            lean = math.radians(f.lean_deg) * rng.uniform(0.8, 1.15) * (1.0 if k % 2 else -1.0)
            out = _horizontal(az + math.pi / 2) * math.sin(lean)
            along = _unit(UP * math.cos(lean) + out)
            length = h / math.cos(lean) * (1.0 if k == 0 else rng.uniform(0.85, 1.0))
            card(b, mat, -out * h * 0.3, along, _horizontal(az), length, w)
    elif f.layout == "fan":
        ring = 0.06 * w
        for k in range(f.cards):
            az = az0 + 2 * math.pi * k / f.cards + rng.uniform(-0.15, 0.15)
            out = _horizontal(az)
            tilt = math.radians(f.lean_deg) * rng.uniform(0.35, 1.5)  # 6-27 degrees
            length = h * rng.uniform(0.8, 1.1)
            d = _unit(UP * math.cos(tilt) + out * math.sin(tilt))
            base = out * ring
            # stiff below, then bending outwards more and more, with no one hard kink
            ts = np.array([0.0, 0.4, 0.72, 1.0])
            sag = np.clip((ts - 0.15) / 0.85, 0.0, None) ** 2 * f.droop * length
            path = np.array([base + d * length * t - UP * s + out * s * 0.6
                             for t, s in zip(ts, sag, strict=True)])  # fmt: skip
            _strip(b, mat, path, w * rng.uniform(0.85, 1.05), _horizontal(az + math.pi / 2))
    elif f.layout == "mat":
        # cards on a jittered square lattice over the footprint; neighbours lean different
        # ways, and each is long enough to reach over the next one's foot
        side = math.ceil(math.sqrt(f.cards))
        cell = w / side
        for k in range(f.cards):
            gx, gz = (k % side + 0.5) * cell - w / 2, (k // side + 0.5) * cell - w / 2
            az = az0 + k * 2.399963 + rng.uniform(-0.4, 0.4)  # the golden angle
            out = _horizontal(az)
            lean = math.radians(f.lean_deg) * rng.uniform(0.75, 1.2)
            top = h * (1.0 if k == f.cards // 2 else rng.uniform(0.6, 1.0))
            length = top / math.cos(lean)
            jit = cell * 0.2
            foot = np.array([gx + rng.uniform(-jit, jit), 0.0, gz + rng.uniform(-jit, jit)])
            along = _unit(UP * math.cos(lean) + out * math.sin(lean))
            base = foot - out * length * math.sin(lean) / 2  # its middle over the cell
            card(b, mat, base, along, _horizontal(az + math.pi / 2), length, cell * 2.4)
    else:
        raise ValueError(f"tuft layout {f.layout!r}: crossed, star, fan, mat or dome")


def _heads(b: Builder, rng: np.random.Generator, f: TuftForm, mat: str) -> None:
    """Head cards, crossed in pairs, from near the centre to ``head_height_m``; or, for a
    ``burst``, globes of three cards at right angles."""
    if f.burst:
        r = f.head_width_m / 2
        for k in range(f.heads):
            az = 2 * math.pi * (k + rng.uniform(0.0, 0.6)) / f.heads
            y = f.head_height_m * rng.uniform(0.82, 1.0)
            centre = _horizontal(az) * f.width_m * rng.uniform(0.12, 0.28) + UP * y
            turn = rng.uniform(0.0, 2 * math.pi)
            tilt = math.radians(rng.uniform(8.0, 25.0))
            x, z = _horizontal(turn), _horizontal(turn + math.pi / 2)
            up = _unit(UP * math.cos(tilt) + x * math.sin(tilt))
            side = _unit(x * math.cos(tilt) - UP * math.sin(tilt))
            for along, across in ((up, side), (up, z), (-side, z)):  # each ends above its foot
                card(b, mat, centre - along * r, along, across, 2 * r, 2 * r)
        return
    for _ in range(f.heads // 2 if f.heads > 1 else 1):
        az = rng.uniform(0.0, 2 * math.pi)
        base = _horizontal(az) * f.width_m * 0.15 * math.sqrt(rng.uniform())
        top = f.head_height_m * rng.uniform(0.88, 1.05)
        if f.head_lean_deg[1] > 0:
            slope = math.tan(math.radians(rng.uniform(*f.head_lean_deg)))
            top *= math.sqrt(1.0 + slope * slope)  # the lean does not lower the head
        else:
            slope = rng.uniform(0.0, 0.12)
        along = _unit(UP + _horizontal(az) * slope)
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


# -- the second set's cards ---------------------------------------------------------------


@dataclass(frozen=True)
class Blades:
    """How a leaf card of the second set is drawn: many arching blades from a band at the
    foot of the image. Lengths and reaches are shares of the card."""

    count: int
    #: Width of the band the blades rise from, as a share of the card's width.
    foot: float
    #: How far to the side a blade's tip ends, at most (0.5: the card's edge).
    reach: float
    #: Blade height: least and most, as a share of the card's height.
    rise: tuple[float, float]
    #: How far the tip of a blade at full reach falls below its highest point (1: to the
    #: foot); a blade nearer the middle falls less.
    droop: float
    #: Blade width at the foot, least and most, in texels.
    width: tuple[float, float]
    #: Living leaf colours with their weights.
    colours: tuple[tuple[str, float], ...]
    #: The dead skirt: its colour, its share of the blades and its height.
    dead: str = "#8a8070"
    dead_share: float = 0.0
    dead_rise: float = 0.5
    #: Width (texels) of a faint border round every blade (:func:`_halo`), so that thin tips
    #: are still drawn from a distance.
    halo: int = 4
    #: Where along a blade its tapering starts. 0: from the foot (grass). A sword leaf keeps
    #: its width to here, then comes to a point.
    shoulder: float = 0.0
    #: A mound of stiff needles pointing every way out from its middle (Triodia).
    dome: bool = False


#: Blade shapes, widths and colours from the small-plants agent's report (29 Dec 2026;
#: colours are ESTIMATES read off openly licensed photos).
BLADES: dict[str, Blades] = {
    "pingao": Blades(
        120, 0.16, 0.46, (0.55, 1.0), 0.62, (4.0, 6.5),
        (("#a8773a", 4), ("#b9824a", 2), ("#8a6d4f", 1.5), ("#79542e", 1.5), ("#7a8440", 1.6)),
        dead="#968a7a", dead_share=0.3, dead_rise=0.55,
    ),
    "spinifex": Blades(
        46, 0.20, 0.47, (0.5, 1.0), 0.18, (5.0, 8.0),
        (("#8d9266", 4), ("#a5aa80", 2.5), ("#bdc198", 1), ("#747150", 1.5)),
        dead="#b5a27c", dead_share=0.12, dead_rise=0.45, halo=7,
    ),
    "deergrass": Blades(
        230, 0.34, 0.49, (0.62, 1.0), 0.9, (3.0, 4.5),
        (("#7f8f62", 4), ("#768d7d", 0.8), ("#8f9a6c", 2.4), ("#a39c70", 1.6)),
        dead="#b9b3a2", dead_share=0.16, dead_rise=0.75,
    ),
    "kikuyu": Blades(
        170, 0.92, 0.2, (0.45, 1.0), 0.45, (6.0, 10.0),
        (("#7c9f45", 4), ("#8ba465", 2.5), ("#6b833e", 2), ("#a6bf87", 0.8)),
        dead="#b5a274", dead_share=0.1, dead_rise=0.35,
    ),
    "paspalum": Blades(
        34, 0.22, 0.46, (0.6, 1.0), 0.3, (13.0, 20.0),
        (("#73a048", 4), ("#5f8638", 2), ("#8ebe66", 1), ("#4d6d28", 1)),
        dead="#a89c66", dead_share=0.1, dead_rise=0.5,
    ),
    "desert_bunchgrass": Blades(
        90, 0.26, 0.46, (0.6, 1.0), 0.25, (6.0, 9.0),
        (("#b0a874", 4), ("#9aa06c", 2.5), ("#c6b98a", 2)),
        dead="#c9b991", dead_share=0.35, dead_rise=0.7,
    ),
    # -- the first ten, drawn blade by blade from 1 January 2027: until then they had a
    # placeholder, a thin bundle that shrank to a stump a few metres away. Their main
    # colours are those of the table (ESTIMATE from photos), with darker and paler ones. --
    "tussock_red": Blades(
        190, 0.20, 0.47, (0.6, 1.0), 0.55, (4.0, 6.0),
        (("#8b7157", 4), ("#a3825a", 2.2), ("#6f5a44", 1.6), ("#7d7a4c", 1.4)),
        dead="#8f8068", dead_share=0.12, dead_rise=0.6, halo=5,
    ),
    "tussock_silver": Blades(
        190, 0.22, 0.47, (0.6, 1.0), 0.45, (4.0, 6.0),
        (("#8a8256", 4), ("#a39a6c", 2.4), ("#73704a", 1.6), ("#b5ad84", 1)),
        dead="#958b6c", dead_share=0.14, dead_rise=0.6, halo=5,
    ),
    "toetoe": Blades(
        170, 0.20, 0.48, (0.6, 1.0), 0.8, (4.5, 7.0),
        (("#4f6e40", 4), ("#61804c", 2.4), ("#3e5834", 1.8), ("#7f9360", 0.8)),
        dead="#857a58", dead_share=0.1, dead_rise=0.5, halo=5,
    ),
    "harakeke": Blades(
        10, 0.50, 0.29, (0.62, 0.98), 0.04, (40.0, 58.0),
        (("#4a6b40", 4), ("#5b7c4a", 2), ("#3d5836", 2), ("#7b8a55", 0.15)),
        dead="#8a7a58", dead_share=0.12, dead_rise=0.6, halo=3, shoulder=0.5,
    ),
    "grass_rough": Blades(
        130, 0.40, 0.44, (0.5, 1.0), 0.45, (5.0, 8.0),
        (("#607a40", 4), ("#75904e", 2.4), ("#4f6636", 1.6), ("#9aa468", 1)),
        dead="#968c64", dead_share=0.12, dead_rise=0.6, halo=5,
    ),
    "marram": Blades(
        170, 0.24, 0.46, (0.6, 1.0), 0.35, (4.0, 6.0),
        (("#808c70", 4), ("#96a184", 2.4), ("#69755a", 1.6), ("#b0b08a", 0.8)),
        dead="#9c9070", dead_share=0.12, dead_rise=0.6, halo=5,
    ),
    "triodia_hummock": Blades(
        620, 0.60, 0.40, (0.55, 1.0), 0.05, (2.6, 4.0),
        (("#8c9268", 4), ("#a3a57a", 2.4), ("#747b54", 1.6), ("#c0b684", 1)),
        dead="#b3a67e", dead_share=0.2, dead_rise=0.6, halo=5, dome=True,
    ),
    "pampas": Blades(
        190, 0.20, 0.48, (0.6, 1.0), 0.85, (4.0, 6.0),
        (("#627c70", 4), ("#789182", 2.4), ("#4f675c", 1.6), ("#93a17e", 0.8)),
        dead="#948864", dead_share=0.12, dead_rise=0.5, halo=5,
    ),
    "bluestem_little": Blades(
        120, 0.26, 0.34, (0.6, 1.0), 0.15, (5.0, 7.5),
        (("#7fa389", 4), ("#94b096", 2), ("#698a72", 1.8), ("#a08a68", 1)),
        dead="#a98a62", dead_share=0.12, dead_rise=0.5, halo=5,
    ),
    "alang_alang": Blades(
        64, 0.34, 0.42, (0.55, 1.0), 0.18, (9.0, 14.0),
        (("#96aa46", 4), ("#a9bb5e", 2.2), ("#7d9038", 1.8), ("#b7a468", 0.8)),
        dead="#b89a68", dead_share=0.14, dead_rise=0.5,
    ),
}  # fmt: skip


def _rgb(colour: str) -> tuple[int, int, int]:
    c = colour.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _stroke(
    img: npt.NDArray[np.uint8],
    pts: tuple[tuple[float, float], ...],
    w0: float,
    w1: float,
    rgb: tuple[int, int, int],
    shade0: float,
    shade1: float,
    shoulder: float = 0.0,
) -> None:
    """A tapering stroke along a quadratic curve ``pts`` (three points, in texels, x right
    and y down), ``w0`` texels wide at its start and up to ``shoulder``, and ``w1`` at its
    end, its colour scaled from ``shade0`` to ``shade1``. Plain float arithmetic, so the
    bytes are the same on every CPU."""
    (x0, y0), (x1, y1), (x2, y2) = pts
    h, w = img.shape[:2]
    n = max(2, int(1.3 * (abs(x1 - x0) + abs(y1 - y0) + abs(x2 - x1) + abs(y2 - y1))))
    for k in range(n + 1):
        t = k / n
        u = 1.0 - t
        x = u * u * x0 + 2 * u * t * x1 + t * t * x2
        y = u * u * y0 + 2 * u * t * y1 + t * t * y2
        r = (w0 + (w1 - w0) * max(0.0, t - shoulder) / (1.0 - shoulder)) / 2
        i0, i1 = max(0, int(x - r + 0.5)), min(w, int(x + r + 0.5) + (1 if r < 0.5 else 0))
        j0, j1 = max(0, int(y - r + 0.5)), min(h, int(y + r + 0.5) + (1 if r < 0.5 else 0))
        if i0 >= i1 or j0 >= j1:
            continue
        g = shade0 + (shade1 - shade0) * t
        img[j0:j1, i0:i1, 0] = min(255, int(rgb[0] * g))
        img[j0:j1, i0:i1, 1] = min(255, int(rgb[1] * g))
        img[j0:j1, i0:i1, 2] = min(255, int(rgb[2] * g))
        img[j0:j1, i0:i1, 3] = 255


@cache
def _blade_card(sp: str, size: int = 512) -> bytes:
    """The leaf card of a species in :data:`BLADES`: the dead skirt first, then the living
    blades, the outer ones before the middle ones. A blade is darker at its foot, where
    the clump shades itself. A mound has its own card (:func:`_dome_card`)."""
    from three_dgeo_tiles.vegetation.instancing import _png

    f = BLADES[sp]
    if f.dome:
        return _dome_card(sp)
    rng = np.random.default_rng([SEEDS[sp], 11])
    img = np.zeros((size, size, 4), dtype=np.uint8)
    total = sum(c[1] for c in f.colours)
    n_dead = int(f.count * f.dead_share)
    for k in range(f.count):
        dead = k < n_dead
        # the living blades run from the full reach (drawn first) in to the middle
        out = 1.0 if dead else 1.0 - (k - n_dead) / max(1, f.count - n_dead)
        sign = 1.0 if rng.uniform() < 0.5 else -1.0
        reach = sign * f.reach * (rng.uniform(0.35, 1.0) if dead else out * rng.uniform(0.75, 1.0))
        rel = abs(reach) / f.reach
        rise = rng.uniform(*f.rise) * (f.dead_rise if dead else 1.0)
        x0 = 0.5 + f.foot * (rng.uniform(-0.5, 0.5) * 0.7 + 0.15 * sign * rel)
        if f.foot > 0.5:  # a mat: shorter blades towards the card's sides, so no edge shows
            rise *= 1.0 - 0.7 * (2 * abs(x0 - 0.5)) ** 2
        rise *= 1.0 - 0.25 * rel * f.droop  # an arching blade does not stand as high
        x2 = min(0.99, max(0.01, x0 + reach))
        drop = f.droop * rel * rng.uniform(0.7, 1.0)
        # a mat's blades start at ragged heights, so its card shows no straight foot
        low = rng.uniform(0.0, 0.16) if f.foot > 0.5 else 0.0
        # the control point stands above the curve's highest point: a blade that falls
        # needs more of it to reach the same height
        peak = rise * (1.0 + 0.45 * drop)
        middle = (x0 + reach * 0.42, min(1.45, peak))
        if f.shoulder:  # a sword leaf is nearly straight: the strip it is drawn on bends
            middle = (x0 + reach * 0.36, rise * 0.55)
        pts = tuple(
            (x * (size - 1), (size - 1) * (1.0 - y))
            for x, y in ((x0, low), middle, (x2, rise * (1 - drop)))
        )
        if dead:
            rgb = _rgb(f.dead)
        else:
            pick, acc = rng.uniform(0.0, total), 0.0
            rgb = _rgb(f.colours[-1][0])
            for colour, weight in f.colours:
                acc += weight
                if pick < acc:
                    rgb = _rgb(colour)
                    break
        g = rng.uniform(0.82, 1.12)
        wide = rng.uniform(*f.width)
        _stroke(img, pts, wide, 1.2, rgb, 0.55 * g, 1.05 * g, f.shoulder)
        if f.shoulder:  # the fold along its middle
            _stroke(img, pts, wide * 0.12, 1.0, rgb, 0.4 * g, 0.75 * g, f.shoulder)
    img = _at_colour(img, f)
    return _png(_halo(img, f.halo))


def _dome_card(sp: str, w: int = 768, h: int = 256) -> bytes:
    """A mound as wide as the card and as high: needles on an arch, each pointing straight
    out from the middle, the outer ones over the inner."""
    from three_dgeo_tiles.vegetation.instancing import _png

    f = BLADES[sp]
    rng = np.random.default_rng([SEEDS[sp], 11])
    img = np.zeros((h, w, 4), dtype=np.uint8)
    total = sum(c[1] for c in f.colours)
    for k in range(f.count):
        q = k / (f.count - 1)
        a = math.pi * rng.uniform(0.0, 1.0)
        r1 = (0.30 + 0.68 * math.sqrt(q)) * rng.uniform(0.86, 1.0)  # of the way to the rim
        r0 = max(0.0, r1 - rng.uniform(0.24, 0.42))
        lean = a + rng.uniform(-0.22, 0.22)  # needles cross a little
        ends = [
            (0.5 + 0.49 * rr * math.cos(t), rr * math.sin(t) * 0.97)
            for rr, t in ((r0, a), ((r0 + r1) / 2, (a + lean) / 2), (r1, lean))
        ]
        pts = tuple(((x * (w - 1)), (h - 1) * (1.0 - max(0.0, y))) for x, y in ends)
        if rng.uniform() < f.dead_share:
            rgb = _rgb(f.dead)
        else:
            pick, acc = rng.uniform(0.0, total), 0.0
            rgb = _rgb(f.colours[-1][0])
            for colour, weight in f.colours:
                acc += weight
                if pick < acc:
                    rgb = _rgb(colour)
                    break
        g = rng.uniform(0.82, 1.12) * (0.62 + 0.38 * q)  # the mound shades its own middle
        _stroke(img, pts, rng.uniform(*f.width), 1.4, rgb, 0.7 * g, 1.1 * g)
    return _png(_halo(_at_colour(img, f), f.halo))


#: Alpha of a border texel: just under the cut-off (0.5), so it is never seen up close.
HALO_ALPHA = 108


def _halo(img: npt.NDArray[np.uint8], width: int) -> npt.NDArray[np.uint8]:
    """The card with its colours carried out into the clear texels, the nearest ``width``
    of them half clear. The graphics card's smaller copies average a tip with what is
    round it: with nothing there, tips fall under the cut-off and their edges go black."""
    out = img.copy()
    have = img[..., 3] > 0
    for step in range(max(width, 24)):
        colour = out[..., :3].astype(np.int64) * have[..., None]
        total, count = np.zeros_like(colour), np.zeros(have.shape, dtype=np.int64)
        for axis, by in ((0, 1), (0, -1), (1, 1), (1, -1)):
            edge = [slice(None), slice(None)]
            edge[axis] = slice(0, 1) if by > 0 else slice(-1, None)
            c, n = np.roll(colour, by, axis), np.roll(have, by, axis).astype(np.int64)
            c[tuple(edge)], n[tuple(edge)] = 0, 0  # nothing comes round from the other side
            total, count = total + c, count + n
        new = (count > 0) & ~have
        out[new, :3] = (total[new] // count[new][:, None]).astype(np.uint8)
        if step < width:
            out[new, 3] = HALO_ALPHA
        have |= new
    return out


def _at_colour(img: npt.NDArray[np.uint8], f: Blades) -> npt.NDArray[np.uint8]:
    """The card with its mean brightness brought up to that of its reported colours: they
    are read off photos, where the plant already shades itself, and the shading drawn
    above would darken it a second time."""
    dead = round(100 * f.dead_share)
    total = sum(w for _, w in f.colours)
    want = sum(sum(_rgb(c)) * w for c, w in f.colours) / total * (100 - dead)
    want = (want + sum(_rgb(f.dead)) * dead) / 100
    on = img[..., 3] > 0
    gain = want / (int(img[on][:, :3].astype(np.int64).sum()) / int(on.sum()))
    out = img.copy()
    out[on, :3] = np.minimum(255.0, img[on][:, :3] * gain).astype(np.uint8)
    return out


def _head_canvas(w: int, h: int, sp: str) -> tuple[npt.NDArray[np.uint8], np.random.Generator]:
    return np.zeros((h, w, 4), dtype=np.uint8), np.random.default_rng([SEEDS[sp], 13])


@cache
def _pingao_head() -> bytes:
    """A pingao stalk with its dark spiral spike (15-30 cm on a 0.8 m card) and the long
    leafy bracts that stick out of it."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 128, 512
    img, rng = _head_canvas(w, h, "pingao")
    c = w / 2
    _stroke(img, ((c, h - 1), (c, h / 2), (c, h * 0.1)), 15, 11, _rgb("#8d8a48"), 0.9, 1.1)
    for k in range(5):  # bracts
        y = h * (0.12 + 0.05 * k)
        d = (1 if k % 2 else -1) * w * rng.uniform(0.28, 0.46)
        _stroke(img, ((c, y), (c + d * 0.4, y - h * 0.09), (c + d, y - h * rng.uniform(0.0, 0.06))),
                4, 1.2, _rgb("#a8773a"), 0.85, 1.1)  # fmt: skip
    for k in range(230):  # spikelets, denser clusters winding up the stalk
        t = k / 229
        y = h * (0.34 - 0.30 * t)
        turn = math.sin(t * 9 * math.pi)
        r = w * (0.11 - 0.05 * t)
        x = c + turn * r * 0.55 + rng.uniform(-1.0, 1.0) * r * 0.8
        _stroke(img, ((x, y), (x, y - 5), (x + turn * 3, y - 10)), 7, 4, _rgb("#5d3c26"),
                rng.uniform(0.75, 1.0), rng.uniform(1.0, 1.45))  # fmt: skip
    return _png(img)


@cache
def _spinifex_head() -> bytes:
    """A female spinifex head: a globe of straight spines from one centre."""
    from three_dgeo_tiles.vegetation.instancing import _png

    s = 256
    img, rng = _head_canvas(s, s, "spinifex")
    c = s / 2
    for k in range(76):
        a = 2 * math.pi * (k + rng.uniform(-0.4, 0.4)) / 76
        r = s * rng.uniform(0.32, 0.495)
        tip = (c + math.cos(a) * r, c + math.sin(a) * r)
        colour = ("#8a8b5d", "#bbbf92", "#c9b684")[int(rng.integers(0, 3))]
        mid = (c + math.cos(a) * r / 2, c + math.sin(a) * r / 2)
        _stroke(img, ((c, c), mid, tip), 4.5, 1.6, _rgb(colour), 0.75, 1.1)
    return _png(img)


@cache
def _deergrass_head() -> bytes:
    """A spray of a dozen pencil-thin spikes on bare stalks (0.5 m x 1.5 m)."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 512, 1024
    img, rng = _head_canvas(w, h, "deergrass")
    n = 13
    for k in range(n):
        x0 = w * (0.5 + rng.uniform(-0.06, 0.06))
        x2 = w * (0.06 + 0.88 * (k + rng.uniform(0.2, 0.8)) / n)
        y2 = h * (0.02 + 0.5 * abs(x2 / w - 0.5) ** 1.6 + rng.uniform(0.0, 0.14))
        x1, y1 = x0 + (x2 - x0) * 0.35, h * 0.42
        _stroke(img, ((x0, h - 1), (x1, y1), (x2, y2)), 4, 3, _rgb("#c9b27a"), 0.7, 1.0)
        # the spike: the upper part of the same curve, thicker and paler
        t0 = rng.uniform(0.62, 0.72)
        u = 1 - t0
        sx = u * u * x0 + 2 * u * t0 * x1 + t0 * t0 * x2
        sy = u * u * (h - 1) + 2 * u * t0 * y1 + t0 * t0 * y2
        cx, cy = u * x1 + t0 * x2, u * y1 + t0 * y2
        colour = "#bdb084" if rng.uniform() < 0.6 else "#a9a27c"
        _stroke(img, ((sx, sy), (cx, cy), (x2, y2)), 9, 4, _rgb(colour), 0.9, 1.1)
    return _png(img)


@cache
def _paspalum_head() -> bytes:
    """A paspalum stalk (0.18 m x 0.8 m) with a nodding head of five well-separated
    fingers, green with dark purple anthers."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 256, 1024
    img, rng = _head_canvas(w, h, "paspalum")
    c = w / 2
    _stroke(
        img, ((c, h - 1), (c * 0.96, h * 0.5), (c, h * 0.06)), 11, 8, _rgb("#7f9a56"), 0.9, 1.05
    )
    tips = ((0.10, 0.16), (0.88, 0.13), (0.14, 0.07), (0.84, 0.05), (0.56, 0.005))
    for k, (tx, ty) in enumerate(tips):
        y0 = h * (0.2 - 0.035 * k)
        x2, y2 = tx * w, ty * h
        x1, y1 = c + (x2 - c) * 0.55, y0 + (y2 - y0) * 0.75
        _stroke(img, ((c, y0), (x1, y1), (x2, y2)), 12, 8, _rgb("#6f8440"), 0.75, 1.15)
        for _ in range(16):  # anthers and stigmas along both edges
            t = rng.uniform(0.05, 1.0)
            u = 1 - t
            x = u * u * c + 2 * u * t * x1 + t * t * x2 + rng.uniform(-9, 9)
            y = u * u * y0 + 2 * u * t * y1 + t * t * y2 + rng.uniform(-9, 9)
            _stroke(img, ((x, y), (x + 1, y + 1), (x + 2, y + 2)), 3, 3, _rgb("#2a1a2c"), 1.0, 1.0)
    return _png(img)


@cache
def _desert_bunchgrass_head() -> bytes:
    """Five thin stalks, each an open spray of awns: pale feathers with a warm foot."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 256, 512
    img, rng = _head_canvas(w, h, "desert_bunchgrass")
    for k in range(5):
        t = (k + 0.5) / 5 - 0.5
        x0, x1 = w * (0.5 + 0.22 * t), w * (0.5 + 0.74 * t)
        y1 = h * (0.08 + 0.45 * abs(t) + rng.uniform(0.0, 0.08))
        _stroke(img, ((x0, h - 1), ((x0 + x1) / 2, h * 0.5), (x1, y1)), 10, 6, _rgb("#c4b183"),
                0.8, 1.05)  # fmt: skip
        for _ in range(26):
            u = rng.uniform(0.0, 0.42)
            x, y = x1 + (x0 - x1) * u, y1 + (h - y1) * u
            a = rng.uniform(-0.9, 0.9)
            ln = h * rng.uniform(0.05, 0.10)
            tip = (x + math.sin(a) * ln, y - math.cos(a) * ln)
            colour = ("#e8dfc2", "#dccfa8", "#cdb795")[int(rng.integers(0, 3))]
            mid = ((x + tip[0]) / 2, (y + tip[1]) / 2)
            _stroke(img, ((x, y), mid, tip), 6.0, 3.5, _rgb(colour), 0.85, 1.08)
    return _png(img)


def _spread(rng: np.random.Generator, n: int, w: int) -> list[float]:
    """``n`` stalk tops across a card, jittered, none at its edge."""
    return [w * (0.16 + 0.68 * (k + rng.uniform(0.25, 0.75)) / n) for k in range(n)]


@cache
def _cocksfoot_head() -> bytes:
    """Two stiff stalks (0.9 m x 0.18 m), each with dense clusters to one side of its top
    0.15 m, the lowest on a bare branch (Flora of New Zealand: 7-20 cm, secund)."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 128, 640
    img, rng = _head_canvas(w, h, "grass_rough")
    for k, x in enumerate(_spread(rng, 2, w)):
        top = h * (0.03 + 0.10 * k + rng.uniform(0.0, 0.03))
        foot = w * (0.5 + rng.uniform(-0.08, 0.08))
        _stroke(img, ((foot, h - 1), (foot, h * 0.5), (x, top)), 5, 3.5, _rgb("#a59a62"), 0.8, 1.05)
        side = 1.0 if x < w / 2 else -1.0
        for c, (down, out, size) in enumerate(
            ((0.0, 1, 6), (0.03, 5, 8), (0.06, 9, 9), (0.14, 17, 8))
        ):
            cx, cy = x + side * out, top + h * down
            if c == 3:
                _stroke(img, ((x, cy + 22), (x + side * 8, cy + 16), (cx, cy + 6)), 3, 3,
                        _rgb("#a59a62"), 0.9, 1.0)  # fmt: skip
            for _ in range(20):
                px, py = cx + rng.uniform(-0.7, 0.7) * size, cy + rng.uniform(-1.1, 1.1) * size
                tip = (px + side * rng.uniform(1, 5), py - rng.uniform(6, 11))
                colour = ("#c2ad7a", "#b39f6c", "#a8a070")[int(rng.integers(0, 3))]
                _stroke(img, ((px, py), (px, py - 4), tip), 5, 2, _rgb(colour), 0.78, 1.12)
    return _png(_halo(img, 4))


def _panicles(sp: str, n: int, w: int, h: int, head: float, wide: float,
              stalk: str, grains: tuple[str, ...]) -> bytes:  # fmt: skip
    """``n`` slender stalks with open heads: thin branches, bare below, small spikelets at
    their ends. ``head`` and ``wide`` are a head's height and half width as shares of the
    card."""
    from three_dgeo_tiles.vegetation.instancing import _png

    img, rng = _head_canvas(w, h, sp)
    for k, x in enumerate(_spread(rng, n, w)):
        top = h * (0.02 + 0.13 * abs(k / max(1, n - 1) - 0.4) + rng.uniform(0.0, 0.03))
        foot = w * (0.5 + 0.12 * (x / w - 0.5))
        _stroke(img, ((foot, h - 1), (foot, h * 0.45), (x, top)), 4.5, 2.5, _rgb(stalk), 0.8, 1.05)
        for c in range(13):
            t = c / 12  # down the head
            y = top + h * head * t
            reach = w * wide * (0.25 + 0.75 * math.sin(math.pi * min(1.0, 0.2 + 0.7 * t)))
            side = 1.0 if c % 2 else -1.0
            bx = min(w - 3.0, max(3.0, x + side * reach * rng.uniform(0.6, 1.0)))
            by = y - h * head * rng.uniform(0.10, 0.26)
            _stroke(img, ((x, y), ((x + bx) / 2, (y + by) / 2 - 2), (bx, by)), 2.4, 1.8,
                    _rgb(stalk), 0.9, 1.05)  # fmt: skip
            for _ in range(5):
                u = rng.uniform(0.45, 1.0)
                px, py = x + (bx - x) * u, y + (by - y) * u + rng.uniform(-3, 3)
                colour = grains[int(rng.integers(0, len(grains)))]
                _stroke(img, ((px, py), (px + side, py - 5), (px + side * 2.5, py - 10)), 4, 2,
                        _rgb(colour), 0.85, 1.12)  # fmt: skip
    return _png(_halo(img, 4))


@cache
def _silver_tussock_head() -> bytes:
    """Four stalks (0.68 m x 0.3 m) with open heads of about 0.15 m (Flora of New Zealand:
    10-20 cm, branches naked below)."""
    return _panicles("tussock_silver", 4, 256, 576, 0.22, 0.13, "#a39a68",
                     ("#9a915a", "#aba26c", "#b5a679"))  # fmt: skip


@cache
def _red_tussock_head() -> bytes:
    """Three stalks (1.5 m x 0.35 m) with open straw heads; their shape is an ESTIMATE."""
    return _panicles("tussock_red", 3, 192, 768, 0.17, 0.15, "#b8a67c",
                     ("#d3c29c", "#c4b189", "#b7a276"))  # fmt: skip


@cache
def _marram_head() -> bytes:
    """One stalk (1.1 m x 0.08 m) with a dense spike of about 0.22 m, tapering above
    (Flora of New Zealand: 15-25 cm, spike-like, cylindric)."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 64, 768
    img, rng = _head_canvas(w, h, "marram")
    c = w / 2
    _stroke(img, ((c, h - 1), (c, h * 0.5), (c, h * 0.1)), 5, 4, _rgb("#a8a578"), 0.8, 1.05)
    for k in range(260):
        t = k / 259  # up the spike
        y = h * (0.23 - 0.20 * t)
        r = 8.5 * math.sqrt(max(0.05, math.sin(math.pi * (0.10 + 0.84 * t))))
        x = c + rng.uniform(-1.0, 1.0) * r
        colour = ("#d8c8a0", "#c8b88e", "#bdb388")[int(rng.integers(0, 3))]
        _stroke(img, ((x, y), (x, y - 5), (x + (x - c) * 0.15, y - 11)), 4, 1.6, _rgb(colour),
                0.76, 1.1)  # fmt: skip
    return _png(_halo(img, 4))


@cache
def _little_bluestem_head() -> bytes:
    """Three slender stalks (0.9 m x 0.12 m), their upper half set with small white-haired
    spikes; the shape is an ESTIMATE."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 96, 640
    img, rng = _head_canvas(w, h, "bluestem_little")
    for k, x in enumerate(_spread(rng, 3, w)):
        top = h * (0.02 + 0.07 * k)
        foot = w * (0.5 + rng.uniform(-0.1, 0.1))
        _stroke(img, ((foot, h - 1), (foot, h * 0.5), (x, top)), 4, 3, _rgb("#a37a56"), 0.85, 1.05)
        for c in range(12):
            u = 1.0 - 0.48 * c / 11  # along the stalk, from its tip down
            v = 1.0 - u
            px = v * v * foot + 2 * u * v * foot + u * u * x
            py = v * v * (h - 1) + 2 * u * v * h * 0.5 + u * u * top
            side = 1.0 if c % 2 else -1.0
            tip = (px + side * rng.uniform(5, 9), py - rng.uniform(14, 22))
            _stroke(
                img, ((px, py), (px + side * 2, py - 8), tip), 3.5, 2, _rgb("#b08a6a"), 0.9, 1.1
            )
            for _ in range(5):
                q = rng.uniform(0.35, 1.0)
                hx, hy = px + (tip[0] - px) * q, py + (tip[1] - py) * q
                _stroke(img, ((hx, hy), (hx + side * 2, hy - 2), (hx + side * 4, hy - 4)), 2.2, 1.6,
                        _rgb("#e2d6c6"), 0.95, 1.08)  # fmt: skip
    return _png(_halo(img, 4))


#: The seasonal head cards drawn here, in place of the generic flower card.
_HEAD_CARDS: dict[str, Callable[[], bytes]] = {
    "grass_rough": _cocksfoot_head,
    "tussock_silver": _silver_tussock_head,
    "tussock_red": _red_tussock_head,
    "marram": _marram_head,
    "bluestem_little": _little_bluestem_head,
    "pingao": _pingao_head,
    "spinifex": _spinifex_head,
    "deergrass": _deergrass_head,
    "paspalum": _paspalum_head,
    "desert_bunchgrass": _desert_bunchgrass_head,
}


def _fallback(sp: str) -> Callable[[], bytes]:
    return lambda: _blade_card(sp)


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
TEXTURES |= {f"flower_{sp}.png": make for sp, make in sorted(_HEAD_CARDS.items())}
MODELS: dict[str, Callable[[], Model]] = {name: (lambda n=name: tuft(n)) for name in sorted(FORMS)}  # type: ignore[misc]
