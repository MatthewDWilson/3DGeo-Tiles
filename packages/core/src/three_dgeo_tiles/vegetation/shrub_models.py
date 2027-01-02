# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated garden shrubs and succulent rosettes (owner, hub #65, 28 Dec 2026), after the
small-plants agent's sourced reports. Two kinds of form:

- **card shrubs** (:class:`ShrubForm`): a few stems from the ground and a crown of leafy
  twig cards, set on a crown profile and facing out. A share of the cards sits deeper, so
  the crown is not see-through. Card normals follow the crown, not the card, so a shrub is
  lit as one rounded body; the cards are double-sided, and the few backs seen through a
  gap are dark, as the inside of a shrub is.
- **rosettes** (:class:`RosetteForm`): solid leaves with a thickness and a channel
  (:func:`succulent_leaf`), for agaves and aloes, whose thick leaves a card cannot show.

Leaf and flower cards are drawn here (:class:`Twig`), each with its species' own leaf
shape, spacing and colours, so no photo is needed. Flowers are ``flower_<id>`` parts, shown
in the window of the ``shrub-<id>`` phenology profile. Models are ``kind`` ``shrub``
(ADR 0132, amendment): no tree is ever drawn as one unless ``taxa.json`` says so.
"""

from __future__ import annotations

import math
from collections.abc import Callable
from dataclasses import dataclass, replace
from functools import cache
from typing import TYPE_CHECKING, Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.vegetation import vecmath as vm
from three_dgeo_tiles.vegetation.desert_models import UP, Builder
from three_dgeo_tiles.vegetation.rosette_models import _directions

if TYPE_CHECKING:
    from PIL.Image import Image

    from three_dgeo_tiles.vegetation.instancing import Model

F = npt.NDArray[np.float64]
_GOLDEN = 2.399963
# v = 1 at the foot; the tip stops short of the image's top (``grass_models.TIP_INSET``)
_CARD_UV = np.array([[0.0, 1.0], [1.0, 1.0], [1.0, 0.02], [0.0, 0.02]])
_CARD_TRIS = np.array([[0, 1, 2], [0, 2, 3]])


# -- forms -------------------------------------------------------------------------------


@dataclass(frozen=True)
class ShrubForm:
    height_m: float
    width_m: float
    #: Crown radius as a share of half the width, at equal steps from the crown's foot to
    #: its top.
    profile: tuple[float, ...]
    #: Height of the lowest foliage, as a share of the height.
    foot: float
    stems: int
    stem_radius_m: float
    #: Leafy twig cards: how many, their length and width (m), and how far they point above
    #: the horizontal, in degrees, at the crown's foot and at its top.
    cards: int
    card_m: tuple[float, float]
    card_el: tuple[float, float]
    #: Share of the cards set deeper in the crown.
    inner: float = 0.4
    #: Outline noise: how far a card's tip may fall short of or pass the profile (share).
    rough: float = 0.12
    #: Long shoots standing out of the crown: how many, and their length (m).
    canes: int = 0
    cane_m: tuple[float, float] = (0.0, 0.0)
    #: Flower cards: how many, their size (m), and the lowest share of the crown they are on.
    flowers: int = 0
    flower_m: tuple[float, float] = (0.0, 0.0)
    flower_from: float = 0.35
    #: What a flower is made of: ``card``, one card lying on the twig; ``funnel``, one open
    #: flower bent into a shallow funnel; ``dome``, a flattened dome (a hydrangea head);
    #: ``button``, the same as a cheap cone; ``cap``, a flat cluster facing out and up;
    #: ``cross``, two crossed cards along the twig (a cone or a ball); ``fan``, bundles of
    #: flower stems standing out of the whole mound (lavender); ``shoot``, one card standing
    #: up from the twig's tip (red young shoots, flower spikes).
    head: str = "card"
    #: Radius of the dark leafy core, as a share of the crown's: it stops the view through
    #: the middle. 0: none (an open bush).
    core: float = 0.66
    #: Twig cards with back twins (see :func:`_card`): for a bush with no core only. A core
    #: hides the far side, and twins then add nothing in the viewer.
    backs: bool = False
    #: Clipped: the cards lie along the crown's surface instead of standing out of it.
    clipped: bool = False
    #: Cards of bare twigs (a deciduous shrub only): they stay when the ``leaves`` parts
    #: fall, so the winter bush is more than its few stems. In leaf the crown hides them.
    wood: int = 0
    #: How far out they reach, as a share of the crown's radius. Dead flower heads stay
    #: inside the core, so that they do not show in summer.
    wood_reach: tuple[float, float] = (0.72, 0.88)
    #: How high they reach, as a share of the crown.
    wood_top: float = 0.88
    #: How far each flower is drawn in from its twig's tip towards the heart of the crown, as
    #: a share of that distance: a leaf card that faces away from the viewer is not drawn, and
    #: a flower at its tip would hang in the air.
    flower_in: float = 0.0
    #: Outer cards above this share of the crown get a back twin (:func:`_card`). Without one
    #: a card on the far side is not drawn, and the crown of a bush standing alone is thin
    #: against the sky. 1: none.
    back_from: float = 1.0
    #: Unevenness of the core, as a share of its radius: a smooth one shows as a barrel.
    core_rough: float = 0.0


@dataclass(frozen=True)
class RosetteForm:
    """Solid leaves round a centre; lengths in metres, angles in degrees."""

    #: The plant's height, as built.
    height_m: float
    leaves: int
    length_m: float
    width_m: float
    thick_m: tuple[float, float]  # at the foot, in the middle
    #: Leaf width as a share of ``width_m`` at 0, 25, 50, 75 and 100% of its length.
    profile: tuple[float, float, float, float, float]
    channel: float  # depth of the hollow above, as a share of the width
    el: tuple[float, float]  # innermost, outermost leaf above the horizontal
    sag: tuple[float, float]  # drop of the tip as a share of the length, inner to outer
    bend_from: float  # the leaf is straight up to here
    segments: int
    stem_m: float = 0.0
    stem_radius_m: float = 0.0


SHRUBS: dict[str, ShrubForm] = {
    # oleander (Nerium oleander): upswept, spiky outline, widest at 60% of the height
    "oleander": ShrubForm(
        2.6, 2.4, (0.45, 0.78, 0.96, 1.0, 0.86, 0.45), 0.06, 9, 0.022,
        cards=230, card_m=(0.46, 0.34), card_el=(28.0, 72.0), rough=0.16,
        flowers=60, flower_m=(0.17, 0.17), flower_from=0.4,
        back_from=0.2, core_rough=0.16, core=0.56, flower_in=0.05,
    ),
    # bougainvillea, free-standing: a flat dome of arching canes, bracts on the outside
    "bougainvillea": ShrubForm(
        1.6, 2.6, (0.86, 1.0, 0.98, 0.86, 0.62, 0.25), 0.02, 6, 0.028,
        cards=210, card_m=(0.40, 0.30), card_el=(-18.0, 55.0), rough=0.14,
        canes=10, cane_m=(0.4, 0.8), flowers=120, flower_m=(0.30, 0.24), flower_from=0.25,
        back_from=0.2, core_rough=0.16, core=0.58, flower_in=0.05,
    ),
    # hibiscus (Hibiscus rosa-sinensis): an upright egg, glossy leaves, single flowers
    "hibiscus": ShrubForm(
        2.2, 1.8, (0.62, 0.92, 1.0, 0.94, 0.74, 0.36), 0.08, 5, 0.024,
        cards=220, card_m=(0.36, 0.28), card_el=(0.0, 60.0), rough=0.1,
        flowers=22, flower_m=(0.14, 0.14), flower_from=0.25, head="funnel",
        back_from=0.2, core_rough=0.16, core=0.58, flower_in=0.05,
    ),
    # bush rose, floribunda: stiff canes, an open centre, clusters at the top
    "rose_bush": ShrubForm(
        1.0, 0.85, (0.55, 0.8, 1.0, 1.0, 0.8, 0.45), 0.26, 6, 0.012,
        cards=64, card_m=(0.32, 0.26), card_el=(10.0, 62.0), rough=0.2,
        flowers=40, flower_m=(0.095, 0.095), flower_from=0.45, head="funnel", core=0.0, backs=True,
        wood=12,
    ),
    # Rosa rugosa: a dense suckering dome, single flowers sitting in the leaves
    "rose_rugosa": ShrubForm(
        1.4, 1.6, (0.86, 1.0, 1.0, 0.9, 0.7, 0.35), 0.05, 12, 0.009,
        cards=170, card_m=(0.29, 0.25), card_el=(5.0, 62.0), rough=0.12,
        flowers=26, flower_m=(0.085, 0.085), flower_from=0.25, head="funnel", wood=18,
        back_from=0.5, core_rough=0.16, core=0.6, flower_in=0.04,
    ),
    # mophead hydrangea (Hydrangea macrophylla): big flat leaves, a head on each shoot
    "hydrangea": ShrubForm(
        1.3, 1.5, (0.8, 0.98, 1.0, 0.92, 0.72, 0.4), 0.06, 13, 0.008,
        cards=110, card_m=(0.34, 0.34), card_el=(0.0, 48.0), rough=0.08,
        flowers=32, flower_m=(0.19, 0.12), flower_from=0.35, head="dome", wood=16,
        wood_reach=(0.3, 0.46), wood_top=0.66, back_from=0.45, core_rough=0.16,
        core=0.62, flower_in=0.04,
    ),
    # panicle hydrangea (H. paniculata): a vase, blunt white cones at the shoot ends
    "hydrangea_paniculata": ShrubForm(
        1.8, 1.7, (0.45, 0.72, 0.95, 1.0, 0.86, 0.5), 0.16, 7, 0.013,
        cards=120, card_m=(0.36, 0.27), card_el=(8.0, 62.0), rough=0.16,
        flowers=26, flower_m=(0.27, 0.20), flower_from=0.4, head="cross", core=0.52, wood=14,
        wood_reach=(0.24, 0.38), wood_top=0.62, flower_in=0.06,
        back_from=0.4, core_rough=0.16,
    ),
    # lavender: a grey-green cushion, bare stems, then a haze of violet
    "lavender": ShrubForm(
        0.32, 0.62, (1.0, 1.0, 0.92, 0.78, 0.55, 0.22), 0.0, 1, 0.012,
        cards=88, card_m=(0.17, 0.18), card_el=(34.0, 86.0), rough=0.1,
        flowers=26, flower_m=(0.32, 0.19), head="fan", core=0.5, inner=0.25,
    ),
    "lavender_large": ShrubForm(
        0.45, 0.85, (1.0, 1.0, 0.92, 0.78, 0.55, 0.22), 0.0, 1, 0.016,
        cards=84, card_m=(0.24, 0.25), card_el=(34.0, 86.0), rough=0.1,
        flowers=30, flower_m=(0.55, 0.30), head="fan", core=0.5, inner=0.25,
    ),
    # laurustinus (Viburnum tinus): evergreen, leafy to the ground, flat pinkish heads
    "viburnum_tinus": ShrubForm(
        2.2, 2.1, (0.88, 1.0, 1.0, 0.95, 0.76, 0.38), 0.02, 7, 0.02,
        cards=250, card_m=(0.32, 0.27), card_el=(5.0, 62.0), rough=0.08,
        flowers=100, flower_m=(0.085, 0.085), flower_from=0.12, head="cap", core=0.62,
        back_from=0.2, core_rough=0.16, flower_in=0.06,
    ),
    # snowball tree (Viburnum opulus 'Roseum'): arching stems, white balls in pairs
    "viburnum_opulus": ShrubForm(
        2.8, 2.6, (0.5, 0.78, 0.98, 1.0, 0.85, 0.45), 0.08, 11, 0.018,
        cards=210, card_m=(0.40, 0.36), card_el=(-12.0, 55.0), rough=0.15,
        flowers=90, flower_m=(0.10, 0.10), flower_from=0.25, head="cross", core=0.54, wood=20,
        flower_in=0.06, back_from=0.15, core_rough=0.18,
    ),
    # kohuhu (Pittosporum tenuifolium): an upright oval, small wavy pale leaves, dark twigs
    "pittosporum_kohuhu": ShrubForm(
        2.4, 1.6, (0.6, 0.86, 1.0, 0.98, 0.78, 0.4), 0.06, 4, 0.02,
        cards=260, card_m=(0.35, 0.31), card_el=(18.0, 66.0), inner=0.3, rough=0.13,
        back_from=0.2, core_rough=0.16, core=0.58,
    ),
    # its dwarf ball ('Golf Ball'): a neat, bright green globe
    "pittosporum_ball": ShrubForm(
        0.75, 0.7, (0.62, 0.9, 1.0, 0.98, 0.84, 0.5), 0.02, 3, 0.012,
        cards=96, card_m=(0.22, 0.21), card_el=(10.0, 70.0), inner=0.08, rough=0.03,
        core=0.86, clipped=True,
    ),
    # tobira (Pittosporum tobira): a low wide mound of whorled, spoon-shaped, glossy leaves
    "pittosporum_tobira": ShrubForm(
        1.6, 2.1, (0.86, 1.0, 1.0, 0.92, 0.72, 0.36), 0.02, 6, 0.022,
        cards=200, card_m=(0.33, 0.33), card_el=(8.0, 62.0), inner=0.3, rough=0.09,
        flowers=60, flower_m=(0.085, 0.085), flower_from=0.25, head="cap", core=0.63,
        back_from=0.2, core_rough=0.16, flower_in=0.06,
    ),
    # broad-leaved hebe (Veronica x franciscana and kin): a loose dome, two-toned spikes
    "hebe": ShrubForm(
        1.0, 1.25, (0.82, 1.0, 1.0, 0.92, 0.72, 0.36), 0.04, 6, 0.012,
        cards=140, card_m=(0.24, 0.21), card_el=(18.0, 74.0), rough=0.1,
        flowers=54, flower_m=(0.11, 0.05), flower_from=0.3, head="shoot",
        back_from=0.2, core_rough=0.16, core=0.58, flower_in=0.04,
    ),
    # box-leaved hebe (V. topiaria): a tight blue-grey dome, small white heads
    "hebe_box": ShrubForm(
        0.65, 0.95, (0.9, 1.0, 0.98, 0.88, 0.68, 0.32), 0.0, 5, 0.01,
        cards=170, card_m=(0.18, 0.165), card_el=(20.0, 78.0), inner=0.2, rough=0.05,
        flowers=44, flower_m=(0.075, 0.075), flower_from=0.3, head="cap", core=0.7,
        back_from=0.2, core_rough=0.16, flower_in=0.05,
    ),
    # croton (Codiaeum variegatum): stiff upright stems, large leathery leaves of all colours
    "croton": ShrubForm(
        1.4, 1.15, (0.62, 0.9, 1.0, 0.96, 0.8, 0.45), 0.08, 6, 0.013,
        cards=110, card_m=(0.42, 0.36), card_el=(18.0, 72.0), rough=0.14,
        back_from=0.2, core_rough=0.16, core=0.55,
    ),
    # ixora (Ixora coccinea): a dense dome, a ball of scarlet flowers on each shoot
    "ixora": ShrubForm(
        1.2, 1.2, (0.84, 1.0, 1.0, 0.92, 0.72, 0.36), 0.03, 7, 0.011,
        cards=165, card_m=(0.32, 0.29), card_el=(8.0, 66.0), rough=0.12,
        flowers=48, flower_m=(0.10, 0.10), flower_from=0.25, head="cap",
        back_from=0.1, core_rough=0.26, core=0.62, flower_in=0.09,
    ),
    # rosemary (Salvia rosmarinus): upright, needle-leaved shoots, small pale blue flowers
    "rosemary": ShrubForm(
        1.0, 1.0, (0.82, 1.0, 1.0, 0.9, 0.7, 0.36), 0.0, 6, 0.012,
        cards=170, card_m=(0.28, 0.19), card_el=(38.0, 84.0), inner=0.25, rough=0.14,
        flowers=80, flower_m=(0.10, 0.055), flower_from=0.25, head="shoot",
        back_from=0.1, core_rough=0.24, core=0.6, flower_in=0.09,
    ),
    # lantana (Lantana camara): a loose sprawling mound, small flat heads of two colours
    "lantana": ShrubForm(
        1.0, 1.4, (0.86, 1.0, 0.98, 0.88, 0.66, 0.3), 0.02, 9, 0.009,
        cards=150, card_m=(0.31, 0.27), card_el=(-6.0, 62.0), rough=0.16,
        flowers=100, flower_m=(0.05, 0.05), flower_from=0.15, head="cap",
        back_from=0.2, core_rough=0.18, core=0.58, flower_in=0.04,
    ),
    # evergreen azalea (Rhododendron indicum, R. simsii, R. obtusum): low, wide, twiggy,
    # hidden by its flowers in spring
    "azalea": ShrubForm(
        1.0, 1.35, (0.86, 1.0, 1.0, 0.9, 0.7, 0.34), 0.03, 8, 0.012,
        cards=180, card_m=(0.27, 0.26), card_el=(6.0, 66.0), rough=0.10,
        flowers=120, flower_m=(0.10, 0.10), flower_from=0.12, head="cap",
        back_from=0.1, core_rough=0.26, core=0.64, flower_in=0.04,
    ),
    # camellia (Camellia japonica): an upright, dense, glossy egg, single flowers
    "camellia": ShrubForm(
        2.4, 1.8, (0.7, 0.94, 1.0, 0.94, 0.74, 0.36), 0.06, 4, 0.024,
        cards=240, card_m=(0.42, 0.37), card_el=(4.0, 62.0), rough=0.12,
        flowers=34, flower_m=(0.10, 0.10), flower_from=0.15, head="funnel",
        back_from=0.1, core_rough=0.26, core=0.62, flower_in=0.05,
    ),
    # box (Buxus sempervirens), unclipped: broadly rounded, dense, small dark leaves
    "buxus": ShrubForm(
        1.5, 1.6, (0.82, 0.98, 1.0, 0.95, 0.76, 0.38), 0.01, 6, 0.014,
        cards=260, card_m=(0.26, 0.24), card_el=(12.0, 70.0), inner=0.3, rough=0.1, core=0.65,
        back_from=0.2, core_rough=0.16,
    ),
    # a clipped box ball, 0.5 m across
    "buxus_ball": ShrubForm(
        0.5, 0.45, (0.58, 0.88, 1.0, 0.99, 0.85, 0.5), 0.01, 3, 0.008,
        cards=96, card_m=(0.15, 0.145), card_el=(10.0, 70.0), inner=0.08, rough=0.02,
        core=0.88, clipped=True,
    ),
    # red robin (Photinia x fraseri): an upright oval; red young shoots stand up from it
    "photinia": ShrubForm(
        2.4, 1.9, (0.6, 0.86, 1.0, 0.98, 0.8, 0.42), 0.07, 5, 0.022,
        cards=200, card_m=(0.38, 0.32), card_el=(8.0, 60.0), rough=0.12,
        flowers=150, flower_m=(0.30, 0.29), flower_from=0.2, head="shoot",
        back_from=0.2, core_rough=0.16, core=0.58, flower_in=0.05,
    ),
    # -- desert shrubs (hub #65, 30 Dec 2026; sources in the catalogue) -------------------
    # big sagebrush (Artemisia tridentata) and other grey desert shrubs: an uneven dome
    "sagebrush": ShrubForm(
        1.1, 1.3, (0.72, 0.94, 1.0, 0.94, 0.76, 0.40), 0.03, 6, 0.022,
        cards=200, card_m=(0.29, 0.28), card_el=(8.0, 66.0), rough=0.15,
        flowers=30, flower_m=(0.30, 0.16), flower_from=0.5, head="shoot",
        back_from=0.2, core_rough=0.2, core=0.60, flower_in=0.12,
    ),
    # brittlebush (Encelia farinosa): a low silver dome, daisies on stalks above it
    "brittlebush": ShrubForm(
        0.75, 1.0, (0.86, 1.0, 1.0, 0.90, 0.70, 0.34), 0.02, 6, 0.011,
        cards=150, card_m=(0.22, 0.22), card_el=(8.0, 64.0), rough=0.10,
        flowers=30, flower_m=(0.30, 0.22), flower_from=0.35, head="shoot",
        back_from=0.2, core_rough=0.18, core=0.54, flower_in=0.12,
    ),
    # spiny Karoo shrublets (Ruschia spinosa): a stiff grey-green cushion, purple flowers
    "ruschia": ShrubForm(
        0.6, 0.8, (0.84, 1.0, 1.0, 0.92, 0.74, 0.40), 0.02, 6, 0.007,
        cards=170, card_m=(0.15, 0.15), card_el=(6.0, 66.0), rough=0.10,
        flowers=44, flower_m=(0.055, 0.055), flower_from=0.25, head="cap",
        back_from=0.2, core_rough=0.18, core=0.64, flower_in=0.04,
    ),
    # Sodom apple, a milkweed (Calotropis procera): few stems, big pale leaves, an open crown
    "calotropis": ShrubForm(
        2.1, 1.9, (0.50, 0.80, 0.98, 1.0, 0.86, 0.48), 0.10, 6, 0.028,
        cards=170, card_m=(0.44, 0.40), card_el=(8.0, 64.0), rough=0.14,
        flowers=40, flower_m=(0.13, 0.13), flower_from=0.4, head="cap",
        back_from=0.0, core_rough=0.22, core=0.48, flower_in=0.03,
    ),
    # saltcedar (Tamarix ramosissima): arching stems, feathery sprays, pink plumes
    "tamarisk": ShrubForm(
        4.0, 3.8, (0.30, 0.60, 0.86, 1.0, 0.94, 0.58), 0.13, 12, 0.04,
        cards=600, card_m=(0.80, 0.56), card_el=(-14.0, 58.0), rough=0.20,
        flowers=110, flower_m=(0.60, 0.22), flower_from=0.35,
        head="shoot", wood=34, wood_reach=(0.70, 0.94), back_from=0.3, core_rough=0.3,
        core=0.34, flower_in=0.10,
    ),
}  # fmt: skip

ROSETTES: dict[str, RosetteForm] = {
    # foxtail agave (Agave attenuata): soft pale leaves in an even backward arch
    "agave_attenuata": RosetteForm(
        0.62, 32, 0.60, 0.14, (0.04, 0.011), (0.45, 0.8, 1.0, 0.75, 0.0), 0.08,
        el=(88.0, 2.0), sag=(0.0, 0.22), bend_from=0.0, segments=5,
        stem_m=0.10, stem_radius_m=0.05,
    ),
    # century plant (Agave americana): stiff blue-grey swords, some outer ones bent over
    "agave_americana": RosetteForm(
        1.2, 28, 1.15, 0.18, (0.06, 0.022), (0.75, 0.85, 1.0, 0.7, 0.0), 0.15,
        el=(85.0, 12.0), sag=(0.0, 0.05), bend_from=0.55, segments=5,
    ),
    # soap aloe (Aloe maculata): a low spotted rosette, widest at the leaf's foot
    "aloe_maculata": RosetteForm(
        0.25, 16, 0.30, 0.085, (0.012, 0.005), (1.0, 0.9, 0.7, 0.4, 0.0), 0.10,
        el=(80.0, 8.0), sag=(0.05, 0.30), bend_from=0.5, segments=4,
    ),
}  # fmt: skip

#: Fixed seeds: a new model takes the next number, so adding one never changes another.
SEEDS: dict[str, int] = {
    "oleander": 1000,
    "bougainvillea": 1001,
    "hibiscus": 1002,
    "agave_attenuata": 1003,
    "agave_americana": 1004,
    "aloe_maculata": 1005,
    "rose_bush": 1006,
    "rose_rugosa": 1007,
    "hydrangea": 1008,
    "hydrangea_paniculata": 1009,
    "lavender": 1010,
    "lavender_large": 1011,
    "viburnum_tinus": 1012,
    "viburnum_opulus": 1013,
    "pittosporum_kohuhu": 1014,
    "pittosporum_ball": 1015,
    "pittosporum_tobira": 1016,
    "hebe": 1017,
    "hebe_box": 1018,
    "buxus": 1019,
    "buxus_ball": 1020,
    "photinia": 1021,
    "sagebrush": 1022,
    "brittlebush": 1023,
    "ruschia": 1024,
    "calotropis": 1025,
    "tamarisk": 1026,
    "croton": 1027,
    "ixora": 1028,
    "rosemary": 1029,
    "lantana": 1030,
    "azalea": 1031,
    "camellia": 1032,
}
#: Drawn as a tree: tinted by its crown colour, so its cards are neutral, and with no low
#: version (a tree has its mid-range twin).
TREES: frozenset[str] = frozenset({"tamarisk"})


# -- card shrubs -------------------------------------------------------------------------


def _unit(v: F) -> F:
    n = float(vm.norm(v))
    return v / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])


def _out(az: float) -> F:
    return np.array([math.cos(az), 0.0, math.sin(az)])


def _cross(a: F, b: F) -> F:
    return np.array(
        [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    )


def _radius(f: ShrubForm, t: float) -> float:
    """The crown's radius (m) at share ``t`` of its own height."""
    k = min(max(t, 0.0), 1.0) * (len(f.profile) - 1)
    i = min(int(k), len(f.profile) - 2)
    return (f.profile[i] + (f.profile[i + 1] - f.profile[i]) * (k - i)) * f.width_m / 2


def _card(b: Builder, mat: str, foot: F, along: F, face: F, size: tuple[float, float],
          normal: F, back: bool = False, front: bool = True) -> None:  # fmt: skip
    """One quad from ``foot`` along ``along``, turned as far towards ``face`` as it can be,
    lit with ``normal``. The viewer lights the back of a double-sided card with its normal
    turned away, nearly black, so leaf cards are single-sided, and one that may be seen from
    behind gets a ``back`` twin of its own, lit from above as the crown is."""
    a = _unit(along)
    side = _unit(_cross(a, face))
    h = side * size[1] / 2
    tip = foot + a * size[0]
    pos = np.array([foot - h, foot + h, tip + h, tip - h])
    pos[:, 1] = np.maximum(pos[:, 1], 0.0)  # a card lies on the ground, never under it
    if front:
        n = np.tile(_unit(normal), (4, 1))
        b.add(mat, pos, n, _CARD_UV.copy(), _CARD_TRIS.copy())
    if back:
        ahead = _unit(_cross(side, a))
        lit = _unit(normal) * 0.4 + UP * 0.6
        lit = lit - ahead * (float(vm.dot(lit, ahead)) + 0.25)  # on the back's own side
        n = np.tile(_unit(lit), (4, 1))
        b.add(mat, pos - ahead * 0.004, n, _CARD_UV.copy(), _CARD_TRIS[:, ::-1].copy())


def _funnel(b: Builder, mat: str, centre: F, d: F, size: float, turn: float,
            rim: float = 0.22) -> None:  # fmt: skip
    """One open flower facing ``d``: a six-sided disc whose rim stands forward of its
    centre by ``rim`` of its size, so it reads as a funnel from the side too (6 triangles).
    A negative ``rim`` turns it back: a rounded button."""
    s = _unit(_cross(d, UP) + np.array([1e-6, 0.0, 0.0]))
    u = _unit(_cross(s, d))
    pos, uv = [centre], [[0.5, 0.5]]
    for k in range(6):
        a = turn + 2 * math.pi * k / 6
        c, q = math.cos(a), math.sin(a)
        pos.append(centre + (s * c + u * q) * size / 2 + d * size * rim)
        uv.append([0.5 + 0.5 * c, 0.5 - 0.5 * q])
    tris = np.array([[0, 1 + k, 1 + (k + 1) % 6] for k in range(6)])
    b.add(mat, np.array(pos), np.tile(d, (7, 1)), np.array(uv), tris)


def _named(b: Builder, kind: str, name: str, low: bool) -> Model:
    call = f"{kind}({name!r}, low=True)" if low else f"{kind}({name!r})"
    return b.model(
        f"{name}_low" if low else name, f"three_dgeo_tiles.vegetation.shrub_models.{call}"
    )


def _dome(b: Builder, mat: str, base: F, d: F, size: tuple[float, float], turn: float) -> None:
    """A flattened dome facing ``d``: a crown point, a ring at two thirds and a rim turned
    down behind it (18 triangles), so it is round from above and from the side."""
    s = _unit(_cross(d, UP) + np.array([1e-6, 0.0, 0.0]))
    u = _unit(_cross(s, d))
    pos, nrm, uv = [base + d * size[1]], [d], [[0.5, 0.5]]
    for r, h, q in ((0.72, 0.72, 0.30), (1.0, 0.12, 0.49)):
        for k in range(6):
            a = turn + 2 * math.pi * k / 6
            e = s * math.cos(a) + u * math.sin(a)
            pos.append(base + e * r * size[0] / 2 + d * h * size[1])
            nrm.append(_unit(e * r + d * (1.15 - r)))
            uv.append([0.5 + q * math.cos(a), 0.5 - q * math.sin(a)])
    tris = [[0, 1 + k, 1 + (k + 1) % 6] for k in range(6)]
    for k in range(6):
        i, j = 1 + k, 1 + (k + 1) % 6
        tris += [[i, i + 6, j + 6], [i, j + 6, j]]
    b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def _core(b: Builder, mat: str, f: ShrubForm, y0: float, crown: float, leaf_m: float) -> None:
    """The dark leafy core: the crown's own profile, drawn in, seven sides. Its skin
    repeats so that a leaf on it is about ``leaf_m`` long, as on the twig cards."""
    sides, rows = 7, 4
    tile = leaf_m / _SKIN_LEAF  # the size of one repeat (m)
    around = max(2, round(math.pi * f.width_m * f.core / tile))
    up = max(1.0, crown * 0.9 / tile)
    tall = min(1.0, 0.25 + 0.75 * f.core / 0.66)  # a thinner core is lower too
    pos, nrm, uv = [], [], []
    bumps = np.random.default_rng([round(f.width_m * 1000), 53]).uniform(-1, 1, (rows + 1, sides))
    for i in range(rows + 1):
        t = (0.02, 0.32, 0.60, 0.80, 0.90)[i]  # closer towards the top, for a round one
        r = _radius(f, t) * f.core * (0.02 if i == rows else 1.0)  # closed at the top
        for k in range(sides + 1):
            a = 2 * math.pi * k / sides
            bump = 1.0 + f.core_rough * float(bumps[i, k % sides])
            pos.append(_out(a) * r * bump + UP * (y0 + crown * t * tall))
            # an uneven core is lit as the crown round it is, not as a shaded wall
            nrm.append(_unit(_out(a) + UP * (0.25 + 1.1 * t if f.core_rough else t - 0.3)))
            uv.append([around * k / sides, up * (1 - t)])
    tris = []
    for i in range(rows):
        for k in range(sides):
            a0, c0 = i * (sides + 1) + k, (i + 1) * (sides + 1) + k
            tris += [[a0, a0 + 1, c0 + 1], [a0, c0 + 1, c0]]
    b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


#: Length of a leaf on the core's skin, as a share of the skin (:func:`_core_skin`).
_SKIN_LEAF = 0.1
#: The models with a low version (``<name>_low``, at most ``instancing.LOW_MODEL_TRIANGLES``);
#: the lavenders are under that already.
LOW: tuple[str, ...] = tuple(
    n
    for n in SEEDS
    if n not in ("lavender", "lavender_large", "pittosporum_ball", "buxus_ball", *TREES)
)


def low_shrub(f: ShrubForm) -> ShrubForm:
    """The cheap version of a form: under half of the twig cards, nearly all on the outside and
    each larger by as much as keeps the crown covered; two stems; fewer, larger flowers. A
    round head keeps its roundness (``button``, ``cross``); the rest are one flat card."""
    head = {"dome": "button", "funnel": "cap"}.get(f.head, f.head)
    flowers = min(f.flowers, {"button": 20, "cross": 20}.get(head, 24))
    bloom = min(1.8, math.sqrt(f.flowers / flowers)) if flowers else 1.0
    # what the core (56 triangles), the two stems (32) and the flowers leave of 300
    wood = min(f.wood, 8)
    spare = 210 - flowers * {"button": 6, "cross": 4}.get(head, 2) - 2 * wood
    cards = min(round(f.cards * 0.45), spare // 2)
    grow = min(1.7, math.sqrt(f.cards / cards))
    return replace(
        f,
        # a wider card stands further out of the crown
        height_m=f.height_m - 0.4 * (grow - 1.0) * f.card_m[1],
        width_m=f.width_m - 0.6 * (grow - 1.0) * f.card_m[1],
        stems=2,
        cards=cards,
        card_m=(f.card_m[0] * grow, f.card_m[1] * grow),
        inner=0.12,
        back_from=1.0,  # no triangles to spare
        core=f.core * (0.88 if f.core_rough else 1.0),  # so less of the core shows
        canes=0,
        flowers=flowers,
        flower_m=(f.flower_m[0] * bloom, f.flower_m[1] * bloom),
        head=head,
        wood=wood,
    )


def low_rosette(f: RosetteForm) -> RosetteForm:
    """The cheap version of a rosette: at most 21 leaves, a little wider, bent once."""
    n = min(21, f.leaves)
    grow = min(1.3, math.sqrt(f.leaves / n))
    return replace(f, leaves=n, width_m=f.width_m * grow, length_m=f.length_m * 0.96, segments=2)


def shrub(name: str, low: bool = False) -> Model:
    """The card shrub ``name`` of :data:`SHRUBS`, or its low version."""
    f = low_shrub(SHRUBS[name]) if low else SHRUBS[name]
    rng = np.random.default_rng(SEEDS[name])
    b = Builder()
    leaf, flower = f"leaves_shrub_{LEAF_OF.get(name, name)}", f"flower_{name}"
    y0 = f.height_m * f.foot
    crown = f.height_m - y0
    if f.clipped:  # the top cards lie on the crown and reach above it
        crown -= 0.4 * f.card_m[0]
    heart = UP * (y0 + crown * 0.45)
    if f.core:
        tw = TWIGS[LEAF_OF.get(name, name)]
        leaf_m = sum(tw.leaf_len) / 2 * SHRUBS[name].card_m[0] * (0.4 if tw.leaflets else 1.0)
        _core(b, f"leaves_shrub_{CORE_OF[name]}", f, y0, crown, max(leaf_m, 0.03))

    for k in range(f.stems):  # from the ground to about 0.7 of the crown
        az = k * _GOLDEN + rng.uniform(-0.3, 0.3)
        t = rng.uniform(0.55, 0.8)
        end = _out(az) * _radius(f, t) * rng.uniform(0.35, 0.75) + UP * (y0 + crown * t)
        start = _out(az) * f.width_m * 0.05 * rng.uniform(0.3, 1.0)
        mid = start + (end - start) * 0.5 - _out(az) * f.width_m * 0.05
        r = f.stem_radius_m * rng.uniform(0.75, 1.1)
        b.tube(
            STEM_OF.get(name, "bark"),
            np.array([start, mid, end]),
            np.array([r, r * 0.8, r * 0.35]),
            4,
        )

    twigs = np.random.default_rng([SEEDS[name], 41])  # its own draws: the rest stays as it was
    for k in range(f.wood):  # fans of bare twigs, from low in the bush to inside its outline
        az = k * _GOLDEN + twigs.uniform(-0.3, 0.3)
        t = 0.30 + (f.wood_top - 0.30) * ((k * 0.618) % 1.0)
        foot = _out(az) * f.width_m * 0.07 + UP * f.height_m * twigs.uniform(0.04, 0.2)
        tip = _out(az) * _radius(f, t) * twigs.uniform(*f.wood_reach) + UP * (y0 + crown * t * 0.97)
        length = float(vm.norm(tip - foot))
        face = _unit(_out(az + twigs.uniform(-0.9, 0.9)) + UP * 0.2)
        size = (length, length * 0.8)
        _card(b, f"twigs_shrub_{name}", foot, tip - foot, face, size, _unit(_out(az) + UP * 0.6))

    twins: list[tuple[F, F, F, tuple[float, float], F]] = []

    def set_card(t: float, az: float, depth: float, twin: bool = False) -> tuple[F, F, F]:
        """A twig card whose tip is at ``depth`` of the crown's radius: tip, direction and
        crown normal. ``twin``: it gets a back, added after all the cards."""
        el = math.radians(f.card_el[0] + (f.card_el[1] - f.card_el[0]) * t)
        el += math.radians(rng.uniform(-14.0, 14.0))
        # a twig leaves the crown at a slant: one pointing straight at the viewer would
        # show only its edge, and the gap beside it
        turn = az + rng.uniform(0.35, 1.25) * (1.0 if rng.uniform() < 0.5 else -1.0)
        along = _out(turn) * math.cos(el) + UP * math.sin(el)
        tip = _out(az) * _radius(f, t) * depth + UP * (y0 + crown * t)
        normal = _unit((tip - heart) * np.array([1.0, 1.25, 1.0]) + UP * 0.25 * f.height_m)
        # rolled off the outward direction, so that no two neighbours are parallel
        face = _unit(_out(az + rng.uniform(-0.6, 0.6)) + UP * rng.uniform(0.1, 0.7))
        length = f.card_m[0] * rng.uniform(0.85, 1.15)
        if f.clipped:  # flat on the surface, its middle on the crown's outline
            up = _unit(_cross(_cross(normal, UP), normal) + normal * 0.12)
            sway = _unit(_cross(normal, UP) + np.array([1e-6, 0.0, 0.0]))
            along = _unit(up + sway * rng.uniform(-4.0, 4.0))
            face = _unit(normal + _out(rng.uniform(0, 2 * math.pi)) * 0.22)
            tip = tip + along * length / 2
        foot = tip - along * length
        foot[1] = max(foot[1], 0.0)
        size = (length, f.card_m[1] * rng.uniform(0.9, 1.1))
        _card(b, leaf, foot, along, face, size, normal, f.backs)
        if twin:
            twins.append((foot, along, face, size, normal))
        return tip, along, normal

    n_in = int(f.cards * f.inner)
    n_out = f.cards - n_in
    tips: list[tuple[float, F, F, F]] = []
    # heights are spread by the crown's surface, so the wide middle gets its share
    steps = 64
    ring = [
        _radius(f, (i + 0.5) / steps) + 0.12 * f.width_m * (i > 0.8 * steps) for i in range(steps)
    ]
    total = sum(ring)

    def height_of(q: float) -> float:
        acc = 0.0
        for i, r in enumerate(ring):
            if acc + r >= q * total:
                return (i + (q * total - acc) / r) / steps
            acc += r
        return 1.0

    for k in range(n_out):
        t = height_of((k + 0.5) / n_out)
        depth = 1.0 + rng.uniform(-f.rough, f.rough)
        tip, along, normal = set_card(t, k * _GOLDEN, depth, t > f.back_from)
        tips.append((t, tip, along, normal))
    for k in range(n_in):
        depth = rng.uniform(f.core + 0.12, max(f.core + 0.16, 0.86))
        set_card(height_of((k + 0.5) / n_in) * 0.92, k * _GOLDEN + 1.0, depth)
    for foot, along, face, size, normal in twins:
        _card(b, leaf, foot, along, face, size, normal, back=True, front=False)
    for k in range(f.canes):  # long shoots: two or three cards end to end, falling over
        az = k * _GOLDEN + rng.uniform(-0.4, 0.4)
        t = rng.uniform(0.45, 0.95)
        p = _out(az) * _radius(f, t) * 0.9 + UP * (y0 + crown * t)
        length = rng.uniform(*f.cane_m)
        n = max(2, round(length / (f.card_m[0] * 0.75)))
        el = rng.uniform(25.0, 50.0)
        for i in range(n):
            e = math.radians(el - 38.0 * i)
            along = _out(az) * math.cos(e) + UP * math.sin(e)
            face = _unit(_out(az + rng.uniform(-0.6, 0.6)) + UP)
            normal = _unit(_out(az) + UP)
            _card(b, leaf, p, along, face, (f.card_m[0], f.card_m[1] * 0.8), normal, f.backs)
            p = p + along * f.card_m[0] * 0.75
            tips.append((t, p, along, normal))

    if f.flowers and f.head == "fan":
        for k in range(f.flowers):  # upright in the middle, 55 degrees out at the rim
            q = math.sqrt((k + 0.5) / f.flowers)
            az, lean = k * _GOLDEN, math.radians(55.0) * q + rng.uniform(-0.08, 0.08)
            along = _out(az) * math.sin(lean) + UP * math.cos(lean)
            foot = _out(az) * q * f.width_m * 0.24 + UP * f.height_m * 0.3
            face = _out(az + rng.uniform(-0.5, 0.5) + (math.pi / 2 if k % 3 == 0 else 0.0))
            length = f.flower_m[0] * rng.uniform(0.88, 1.12)
            normal = _unit(along + UP * 0.4)
            _card(b, flower, foot, along, face, (length, f.flower_m[1]), normal)
    elif f.flowers:
        spots = [s for s in tips if s[0] >= f.flower_from]
        order = rng.permutation(len(spots))
        for k in range(f.flowers):
            _, tip, along, normal = spots[int(order[k % len(spots)])]
            g = rng.uniform(0.85, 1.12)
            size = (f.flower_m[0] * g, f.flower_m[1] * g)
            # the drawn twig ends a little short of its card's tip
            at = tip - along * f.card_m[0] * 0.14
            at = at + (heart - at) * f.flower_in
            if k >= len(spots):  # a second one on the same twig goes beside the first
                at = at + _unit(_cross(along, normal)) * size[1] * 0.7
            d = _unit(normal + _out(rng.uniform(0, 2 * math.pi)) * 0.3)
            turn = rng.uniform(0.0, 1.0)
            if f.head == "funnel":
                _funnel(b, flower, at + normal * 0.02, d, size[0], turn)
            elif f.head == "shoot":
                rise = _unit(UP + normal * 0.45 + _out(rng.uniform(0, 2 * math.pi)) * 0.15)
                foot = at - rise * size[0] * 0.2 + normal * 0.02
                foot[1] = max(foot[1], 0.02)
                face = _unit(normal + _out(rng.uniform(0, 2 * math.pi)) * 0.6 + UP * 0.05)
                lit = _unit(normal + _unit(_cross(rise, _cross(face, rise))) * 0.8)
                _card(b, flower, foot, rise, face, size, lit)
            elif f.head == "button":
                up = _unit(d + UP * 0.35)
                _funnel(b, flower, at + up * size[1], up, size[0], turn, rim=-size[1] / size[0])
            elif f.head == "dome":
                _dome(b, flower, at, _unit(d + UP * 0.35), size, turn)
            elif f.head == "cross":
                hang = _unit(along + UP * rng.uniform(-0.5, 0.2))
                foot = at - hang * size[0] * 0.25
                for face in (normal, _cross(hang, normal)):
                    # lit as the crown is, but a little towards its own front
                    _card(b, flower, foot, hang, face, size, _unit(normal + _unit(face) * 0.2))
            elif f.head == "cap":  # a flat cluster facing out and up
                face = _unit(d + UP * 0.45)
                side = _unit(_cross(face, UP) + np.array([1e-6, 0.0, 0.0]))
                rise = _unit(_cross(side, face))
                foot = at + face * 0.02 - rise * size[0] / 2
                _card(b, flower, foot, rise, face, size, _unit(normal + UP * 0.3))
            else:
                foot = at - along * size[0] * rng.uniform(0.35, 0.7) + normal * 0.035
                foot[1] = max(foot[1], 0.02)
                _card(b, flower, foot, along, normal, size, normal)
    return _named(b, "shrub", name, low)


# -- rosettes ----------------------------------------------------------------------------


def succulent_leaf(b: Builder, mat: str, base: F, d: F, f: RosetteForm, scale: float,
                   sag: float) -> None:  # fmt: skip
    """A solid leaf from ``base`` along ``d``: four points a section (left edge, the hollow
    of the upper face, right edge, the keel below), closed to a point at the tip. The upper
    and lower faces have their own normals, so the edge stays crisp. UV: u across, v from 1
    at the foot to 0 at the tip; both faces use the whole width."""
    length, n = f.length_m * scale, f.segments
    side = _cross(d, UP)
    side = _unit(side) if float(vm.norm(side)) > 1e-3 else np.array([1.0, 0.0, 0.0])
    ts = [i / n for i in range(n + 1)]
    mid = []
    for t in ts:
        s = max(0.0, t - f.bend_from) / max(1e-6, 1.0 - f.bend_from)
        mid.append(base + d * length * t - UP * sag * length * s * s)
    up_pos, up_nrm, lo_pos, lo_nrm, uv = [], [], [], [], []
    for i, t in enumerate(ts):
        tang = _unit(mid[min(i + 1, n)] - mid[max(i - 1, 0)])
        above = _unit(_cross(side, tang))
        if above[1] < 0:
            above = -above
        q = min(t * 4, 3.999)
        j = int(q)
        w = (f.profile[j] + (f.profile[j + 1] - f.profile[j]) * (q - j)) * f.width_m * scale / 2
        foot_t, mid_t = f.thick_m
        thick = (foot_t + (mid_t - foot_t) * min(1.0, 2 * t)) * scale
        thick *= min(1.0, 4 * (1 - t))
        hollow = f.channel * 2 * w
        left, right = mid[i] - side * w, mid[i] + side * w
        up_pos += [left, mid[i] - above * hollow, right]
        tilt = 2 * f.channel
        up_nrm += [_unit(above + side * tilt), above, _unit(above - side * tilt)]
        lo_pos += [left, mid[i] - above * (hollow + thick), right]
        lo_nrm += [_unit(-above - side * 0.6), -above, _unit(-above + side * 0.6)]
        uv += [[0.0, 1.0 - t], [0.5, 1.0 - t], [1.0, 1.0 - t]]
    tris = []
    for i in range(n):
        a, c = 3 * i, 3 * i + 3
        for j in range(2):
            tris.append([a + j, a + j + 1, c + j + 1])
            if i < n - 1:  # the last segment ends in a point
                tris.append([a + j, c + j + 1, c + j])
    for pos, nrm in ((up_pos, up_nrm), (lo_pos, lo_nrm)):
        b.add(mat, np.array(pos), np.array(nrm), np.array(uv), np.array(tris))


def rosette(name: str, low: bool = False) -> Model:
    """The rosette ``name`` of :data:`ROSETTES`, or its low version."""
    f = low_rosette(ROSETTES[name]) if low else ROSETTES[name]
    rng = np.random.default_rng(SEEDS[name])
    b = Builder()
    mat = f"leaves_shrub_{name}"
    top = UP * f.stem_m
    if f.stem_m:
        path = np.array([UP * 0.0, UP * f.stem_m * 0.5, UP * f.stem_m])
        b.tube("bark", path, f.stem_radius_m, 7)
    dirs = _directions(rng, f.leaves, *f.el)
    for k, d in enumerate(dirs):
        q = k / max(1, f.leaves - 1)
        # the innermost leaves are about half as long; full length from a third outwards
        scale = (0.55 + 0.45 * min(1.0, 3 * q)) * rng.uniform(0.88, 1.12)
        sag = f.sag[0] + (f.sag[1] - f.sag[0]) * q
        if f.bend_from > 0.5 and q > 0.5 and rng.uniform() < 0.35:
            sag += 0.22  # an outer leaf bent over from above its middle
        rise = f.stem_radius_m if f.stem_m else f.width_m * 0.15
        base = top + d * f.width_m * 0.12 + UP * rise * (1 - q)
        # an outer leaf rests on the ground, it does not go through it
        tip_y = f.length_m * scale * (d[1] - sag) + base[1]
        if tip_y < 0.01:
            sag = max(0.0, sag + (tip_y - 0.01) / (f.length_m * scale))
        succulent_leaf(b, mat, base, d, f, scale, sag)
    return _named(b, "rosette", name, low)


# -- drawn cards -------------------------------------------------------------------------


@dataclass(frozen=True)
class Twig:
    """A leafy twig card. Lengths are shares of the card's height, angles in degrees."""

    leaf_len: tuple[float, float]
    #: Leaf width as a share of its length, and where it is widest (0 foot, 1 tip).
    leaf_width: float
    widest: float
    #: Leaves at one node, nodes on the main stem, and the angle a leaf leaves the stem at,
    #: at the twig's foot and at its tip.
    whorl: int
    nodes: int
    angle: tuple[float, float]
    colours: tuple[tuple[str, float], ...]
    midrib: str
    stem: str
    #: Side twigs, each a smaller copy of the main one.
    sides: int = 2
    #: Highlight on one half of each leaf: 0 matt, 0.4 glossy.
    gloss: float = 0.12
    #: Leaflets of a feather-like compound leaf (roses), or 0; lobes of a maple-like leaf.
    leaflets: int = 0
    lobes: int = 0
    #: A clipped surface: this many leaves lying every way in a round patch, no twig. 0: none.
    mosaic: int = 0
    #: How wide the side twigs open, in degrees.
    open: tuple[float, float] = (26.0, 42.0)


TWIGS: dict[str, Twig] = {
    "croton": Twig(
        (0.38, 0.50), 0.36, 0.52, 3, 5, (66.0, 20.0),
        (("#4f6b2e", 3), ("#8a9a3a", 1.6), ("#d9b43c", 1.7), ("#c9702e", 1.3), ("#a03a30", 1.6),
         ("#6e2a34", 1)),
        "#d8a04a", "#7a6f58", sides=1, gloss=0.4,
    ),
    "ixora": Twig(
        (0.22, 0.31), 0.50, 0.48, 2, 7, (64.0, 34.0),
        (("#4b7439", 4), ("#3d622f", 2), ("#628c48", 2), ("#8a6a42", 0.3)),
        "#8fa562", "#7b6a4c", sides=4, gloss=0.38,
    ),
    "rosemary": Twig(
        (0.11, 0.16), 0.17, 0.5, 4, 20, (56.0, 26.0),
        (("#71865f", 4), ("#607654", 2.5), ("#8e9f7c", 2), ("#afb9a2", 0.8)),
        "#93a186", "#8a7d66", sides=14, gloss=0.12, open=(8.0, 52.0),
    ),
    "lantana": Twig(
        (0.17, 0.27), 0.60, 0.36, 2, 6, (66.0, 36.0),
        (("#567a38", 4), ("#47692e", 2), ("#6e9148", 2)),
        "#8aa860", "#7f8652", sides=4, gloss=0.08,
    ),
    "azalea": Twig(
        (0.12, 0.19), 0.36, 0.56, 4, 6, (72.0, 34.0),
        (("#517539", 4), ("#43632f", 2), ("#688c47", 2), ("#8a6a3c", 0.3)),
        "#86a05c", "#6f5a46", sides=7, gloss=0.16, open=(16.0, 52.0),
    ),
    "camellia": Twig(
        (0.20, 0.29), 0.50, 0.50, 1, 10, (66.0, 34.0),
        (("#40663a", 4), ("#345630", 3), ("#527d45", 2), ("#7f9f55", 0.3)),
        "#6d8a4a", "#7d715c", sides=4, gloss=0.45,
    ),
    "sagebrush": Twig(
        (0.13, 0.18), 0.42, 0.72, 2, 14, (52.0, 24.0),
        (("#a3b09a", 4), ("#929f8a", 2.5), ("#b9c3af", 1.5), ("#87927c", 1)),
        "#bdc6b1", "#a39a84", sides=7, gloss=0.05, open=(14.0, 48.0),
    ),
    "brittlebush": Twig(
        (0.24, 0.34), 0.50, 0.36, 1, 9, (62.0, 28.0),
        (("#b0baa3", 4), ("#9fab92", 2.5), ("#c3cab6", 1.5)),
        "#c9cfbc", "#a39f86", sides=4, gloss=0.05,
    ),
    "ruschia": Twig(
        (0.14, 0.19), 0.36, 0.5, 2, 13, (56.0, 24.0),
        (("#93a58c", 4), ("#82957c", 2.5), ("#a8b69f", 1.5), ("#a5917d", 0.3)),
        "#aab7a1", "#c2b9a6", sides=7, gloss=0.08, open=(14.0, 48.0),
    ),
    "calotropis": Twig(
        (0.27, 0.33), 0.60, 0.55, 2, 4, (74.0, 42.0),
        (("#8fa877", 4), ("#7f9969", 2.5), ("#a6ba8c", 1.5)),
        "#dde3cc", "#a7ad8e", sides=2, gloss=0.10,
    ),
    "tamarisk": Twig(
        (0.05, 0.075), 0.24, 0.5, 2, 40, (30.0, 14.0),
        (("#8b9f78", 4), ("#7b906a", 2.5), ("#a0b18c", 1.5)),
        "#98aa84", "#8a7a5c", sides=18, gloss=0.03, open=(12.0, 46.0),
    ),
    "oleander": Twig(
        (0.30, 0.42), 0.15, 0.5, 3, 9, (52.0, 22.0),
        (("#4f6b3a", 4), ("#415a30", 2), ("#647f48", 2), ("#8fa65a", 0.5)),
        "#b9c48a", "#7d8a4c", sides=2, gloss=0.1,
    ),
    "bougainvillea": Twig(
        (0.15, 0.22), 0.62, 0.36, 1, 13, (62.0, 40.0),
        (("#5d8040", 4), ("#4c6d35", 2), ("#7a9a50", 2), ("#8a7a48", 0.4)),
        "#93ab68", "#6e7a3c", sides=4, gloss=0.16,
    ),
    "hibiscus": Twig(
        (0.19, 0.27), 0.62, 0.34, 1, 12, (66.0, 34.0),
        (("#3f6b2c", 4), ("#335a25", 3), ("#5a8238", 1.5), ("#86a84a", 0.4)),
        "#7f9a55", "#7c7a4a", sides=3, gloss=0.4,
    ),
    "rose_bush": Twig(
        (0.34, 0.44), 0.62, 0.45, 1, 6, (58.0, 30.0),
        (("#3b5a2c", 4), ("#4a6d36", 2), ("#2f4a24", 2), ("#7a3b33", 0.5)),
        "#6c7f4c", "#6e8b45", sides=2, gloss=0.3, leaflets=5,
    ),
    "rose_rugosa": Twig(
        (0.32, 0.42), 0.55, 0.45, 1, 8, (62.0, 32.0),
        (("#3a5426", 4), ("#4a6a30", 2), ("#2f4720", 2), ("#7fa33a", 0.6)),
        "#7d9050", "#7c8a55", sides=3, gloss=0.12, leaflets=7,
    ),
    "hydrangea": Twig(
        (0.36, 0.48), 0.68, 0.42, 2, 4, (74.0, 40.0),
        (("#4a7030", 4), ("#3f631d", 2), ("#5f8a3a", 2), ("#8db04e", 0.6)),
        "#8faa74", "#7e9a4e", sides=1, gloss=0.2,
    ),
    "hydrangea_paniculata": Twig(
        (0.28, 0.38), 0.5, 0.42, 2, 5, (62.0, 34.0),
        (("#4f7434", 4), ("#41632a", 2), ("#658a44", 1.5)),
        "#8faa74", "#7d6b5c", sides=2, gloss=0.08,
    ),
    "lavender": Twig(
        (0.19, 0.27), 0.12, 0.5, 4, 12, (46.0, 14.0),
        (("#7c8b6c", 4), ("#9ba68f", 2), ("#6a7a5c", 2)),
        "#a3ad97", "#8a9b6e", sides=11, gloss=0.06, open=(6.0, 46.0),
    ),
    "viburnum_tinus": Twig(
        (0.19, 0.26), 0.52, 0.45, 2, 7, (62.0, 34.0),
        (("#34502c", 4), ("#2b4425", 2), ("#466838", 2), ("#5f8040", 0.7)),
        "#6f8250", "#7a3f3a", sides=4, gloss=0.35,
    ),
    "viburnum_opulus": Twig(
        (0.24, 0.31), 0.9, 0.55, 2, 4, (70.0, 38.0),
        (("#4c7034", 4), ("#3f5f2b", 2), ("#648a46", 2), ("#86a84e", 0.6)),
        "#8ca072", "#8a7258", sides=3, gloss=0.12, lobes=3,
    ),
    "pittosporum_kohuhu": Twig(
        (0.13, 0.19), 0.44, 0.5, 1, 15, (62.0, 34.0),
        (("#7f9a5a", 4), ("#6b8a4a", 2), ("#95ab70", 2), ("#b3c47e", 0.6)),
        "#b7c48e", "#2e2622", sides=6, gloss=0.22,
    ),
    "pittosporum_ball": Twig(
        (0.13, 0.18), 0.44, 0.5, 1, 13, (66.0, 40.0),
        (("#7d9c4c", 4), ("#6a8a3e", 2), ("#98b460", 2), ("#b3c47e", 0.8)),
        "#bccb8c", "#3a3026", mosaic=240, gloss=0.22,
    ),
    "pittosporum_tobira": Twig(
        (0.20, 0.27), 0.44, 0.68, 4, 5, (84.0, 34.0),
        (("#4f631c", 4), ("#3f5214", 2), ("#66792a", 2), ("#9fb556", 0.5)),
        "#a8b46a", "#6f665a", sides=4, gloss=0.35, open=(34.0, 58.0),
    ),
    "hebe": Twig(
        (0.22, 0.30), 0.36, 0.5, 2, 7, (66.0, 28.0),
        (("#44602f", 4), ("#385226", 2), ("#587840", 2), ("#6f8a45", 0.8)),
        "#8a9c6b", "#6b5a3e", sides=4, gloss=0.25,
    ),
    "hebe_box": Twig(
        (0.12, 0.16), 0.5, 0.5, 2, 13, (58.0, 30.0),
        (("#8a9c86", 4), ("#788b76", 2), ("#9bab97", 2), ("#a7b79a", 0.8)),
        "#aab8a4", "#7b7160", sides=7, gloss=0.08, open=(14.0, 48.0),
    ),
    "buxus": Twig(
        (0.10, 0.14), 0.54, 0.48, 2, 13, (62.0, 34.0),
        (("#3f5a2e", 4), ("#33492a", 2), ("#55723a", 2), ("#8fae4a", 0.4)),
        "#7d9150", "#8d8064", sides=8, gloss=0.3, open=(18.0, 56.0),
    ),
    "buxus_ball": Twig(
        (0.12, 0.155), 0.54, 0.48, 2, 10, (66.0, 40.0),
        (("#45632f", 4), ("#385029", 2), ("#5c7a3c", 2), ("#8fae4a", 0.8)),
        "#7d9150", "#8d8064", mosaic=260, gloss=0.3,
    ),
    "photinia": Twig(
        (0.22, 0.29), 0.42, 0.54, 1, 10, (66.0, 32.0),
        (("#4a6937", 4), ("#38532a", 3), ("#5d7f48", 2), ("#7a5a35", 0.3)),
        "#93aa78", "#6e5f50", sides=3, gloss=0.35,
    ),
}  # fmt: skip


#: The skin of each shrub's core.
CORE_OF: dict[str, str] = {
    "lavender": "core_grey",
    "lavender_large": "core_grey",
    "buxus_ball": "core_box",
    "pittosporum_ball": "core_bright",
} | {
    # in its own leaves' colours: a darker one shows as a blob behind them
    n: f"core_{n}"
    for n, f in SHRUBS.items()
    if f.core_rough
}
#: Shrubs that wear another one's leaf card.
LEAF_OF: dict[str, str] = {"lavender_large": "lavender"}


def _rgb(colour: str) -> tuple[int, int, int]:
    c = colour.lstrip("#")
    return int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16)


def _shade(rgb: tuple[int, int, int], g: float) -> tuple[int, int, int, int]:
    return (*(max(0, min(255, int(c * g))) for c in rgb), 255)  # type: ignore[return-value]


def _pick(rng: np.random.Generator, colours: tuple[tuple[str, float], ...]) -> tuple[int, int, int]:
    at, acc = rng.uniform(0.0, sum(c[1] for c in colours)), 0.0
    for colour, weight in colours:
        acc += weight
        if at < acc:
            return _rgb(colour)
    return _rgb(colours[-1][0])


def _leaf_outline(
    length: float, width: float, widest: float, n: int = 9
) -> list[tuple[float, float]]:
    """(along, half width) from foot to tip: a smooth leaf widest at ``widest``."""
    out = []
    p = math.log(0.5) / math.log(widest)  # maps ``widest`` to the middle of a sine arch
    for k in range(n + 1):
        t = k / n
        out.append((t * length, width / 2 * math.sin(math.pi * t**p) ** 0.85 if 0 < t < 1 else 0.0))
    return out


def _draw_leaf(d: Any, x: float, y: float, a: float, length: float, tw: Twig,
               rgb: tuple[int, int, int], g: float) -> None:  # fmt: skip
    """One leaf from (x, y) at angle ``a`` (radians, 0 up, clockwise): two halves, one
    lighter, and the midrib. A compound leaf is its leaflets on a stalk; a lobed one is
    three leaves from one foot."""
    if tw.leaflets or tw.lobes:
        one = replace(tw, leaflets=0, lobes=0)
        ux, uy = math.sin(a), -math.cos(a)
        if tw.lobes:
            one = replace(one, leaf_width=tw.leaf_width * 0.55)
            for turn, share in ((-0.75, 0.72), (0.75, 0.72), (0.0, 1.0)):
                _draw_leaf(d, x, y, a + turn, length * share, one, rgb, g)
            return
        pairs = tw.leaflets // 2
        end = (x + ux * length * 0.66, y + uy * length * 0.66)
        d.line([(x, y), end], fill=_shade(_rgb(tw.stem), g), width=max(2, int(length * 0.03)))
        for k in range(pairs):
            at = length * (0.30 + 0.34 * k / max(1, pairs - 1))
            for sign in (-1.0, 1.0):
                small = length * (0.36 if tw.leaflets < 7 else 0.31)
                _draw_leaf(d, x + ux * at, y + uy * at, a + sign * 1.0, small, one, rgb, g)
        _draw_leaf(d, *end, a, length * 0.38, one, rgb, g * 1.05)
        return
    ux, uy = math.sin(a), -math.cos(a)
    vx, vy = -uy, ux
    line = _leaf_outline(length, length * tw.leaf_width, tw.widest)
    spine = [(x + ux * s, y + uy * s) for s, _ in line]
    for sign, shade in ((-1.0, 0.86), (1.0, 1.02 + tw.gloss)):
        edge = [(x + ux * s + vx * h * sign, y + uy * s + vy * h * sign) for s, h in line]
        d.polygon([*spine, *reversed(edge)], fill=_shade(rgb, g * shade))
    w = max(1, round(length * 0.022))
    d.line([spine[0], spine[-2]], fill=_shade(_rgb(tw.midrib), g * 0.95), width=w)


@cache
def _twig_card(sp: str, size: int = 512) -> bytes:
    """The leafy twig card of ``sp``, drawn at twice its size and brought down."""
    from PIL import Image, ImageDraw

    tw = TWIGS[sp]
    rng = np.random.default_rng([SEEDS[sp], 21])
    s = size * 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)

    def twig(x0: float, y0: float, a: float, length: float, k: float, depth: float) -> None:
        """A stem from (x0, y0) at angle ``a`` with its leaves; ``k`` scales the leaves."""
        nodes = max(3, round(tw.nodes * length / 0.72))
        x1, y1 = x0 + math.sin(a) * length * s, y0 - math.cos(a) * length * s
        d.line(
            [(x0, y0), (x1, y1)], fill=_shade(_rgb(tw.stem), depth), width=max(2, int(s * 0.009))
        )
        for i in range(nodes):  # from the foot up, so the young leaves lie on the old
            t = 0.1 + 0.9 * i / (nodes - 1)
            x, y = x0 + (x1 - x0) * t, y0 + (y1 - y0) * t
            spread = tw.angle[0] + (tw.angle[1] - tw.angle[0]) * t
            for w in range(tw.whorl):
                # one leaf a node: left and right in turn; a whorl: spread across the card
                alone = 1.0 if i % 2 else -1.0
                sign = alone if tw.whorl == 1 else 2.0 * w / (tw.whorl - 1) - 1.0
                b = a + math.radians(sign * spread + rng.uniform(-11.0, 11.0))
                ln = rng.uniform(*tw.leaf_len) * k * s * (1.0 - 0.35 * t * t)
                g = depth * rng.uniform(0.84, 1.14)
                _draw_leaf(d, x, y, b, ln, tw, _pick(rng, tw.colours), g)
        g = depth * 1.08
        _draw_leaf(d, x1, y1, a, tw.leaf_len[0] * 0.8 * k * s, tw, _pick(rng, tw.colours), g)

    if tw.mosaic:
        for k in range(tw.mosaic):  # from the rim in and from the shade out
            q = k / (tw.mosaic - 1)
            r = 0.40 * s * math.sqrt(rng.uniform(0.0, 1.0)) * (1.0 - 0.15 * q)
            b = rng.uniform(0, 2 * math.pi)
            # pointing outwards at the rim, every way in the middle
            a = b + rng.uniform(-1.0, 1.0) * (1.0 + 2.2 * (1.0 - r / (0.40 * s)))
            ln = rng.uniform(*tw.leaf_len) * s
            x = s / 2 + math.sin(b) * r - math.sin(a) * ln / 2
            y = s / 2 - math.cos(b) * r + math.cos(a) * ln / 2
            _draw_leaf(d, x, y, a, ln, tw, _pick(rng, tw.colours), 0.84 + 0.2 * q)
        return _finish(im, size, size)
    for i in range(tw.sides):  # behind the main stem, darker
        t = 0.08 + 0.5 * i / max(1, tw.sides)
        a = (1.0 if i % 2 else -1.0) * math.radians(rng.uniform(*tw.open))
        twig(s / 2, s * (0.98 - 0.72 * t), a, rng.uniform(0.34, 0.46), 0.85, 0.8)
    twig(s / 2, float(s), 0.0, 0.72, 1.0, 1.0)
    return _finish(im, size, size)


#: Bare twigs in winter: stem and twig colour, forks on the main stem, and what a twig
#: ends in: ``""`` nothing, ``dome`` or ``cone`` a dead flower head, in its two browns.
WOOD: dict[str, tuple[str, str, int, str, str, str]] = {
    "rose_bush": ("#6b6440", "#66763f", 4, "", "", ""),
    "rose_rugosa": ("#6e5a48", "#8a6f58", 6, "", "", ""),
    "hydrangea": ("#a58a67", "#a58a67", 4, "dome", "#a98a63", "#7a5f42"),
    "hydrangea_paniculata": ("#7d6b5c", "#8d7a68", 5, "cone", "#b8966b", "#8a6c4a"),
    "viburnum_opulus": ("#8e8576", "#8a7258", 7, "", "", ""),
    "tamarisk": ("#7a4f42", "#8d5a4a", 7, "", "", ""),
}


#: Shrubs whose stems are pale: the shared bark is a dark brown.
STEM_OF: dict[str, str] = {
    n: "stems_shrub_pale"
    for n in (
        "hydrangea",
        "hydrangea_paniculata",
        "viburnum_opulus",
        "brittlebush",
        "calotropis",
        "ruschia",
        "sagebrush",
    )
}


def _pale_stem() -> bytes:
    """Tan bark with fine lengthwise streaks."""
    from three_dgeo_tiles.vegetation.instancing import _png

    rng = np.random.default_rng([SEEDS["hydrangea"], 47])
    streak = rng.uniform(0.82, 1.12, size=(1, 64, 1)) * rng.uniform(0.94, 1.06, size=(64, 1, 1))
    rgb = np.clip(np.array(_rgb("#9a8468"), dtype=float) * streak, 0, 255)
    alpha = np.full((64, 64, 1), 255.0)
    return _png(np.concatenate([rgb, alpha], axis=2).astype(np.uint8))


@cache
def _wood_card(sp: str, size: int = 512) -> bytes:
    """A bare branch of ``sp``: a stem that forks, twigs that fork again. The thinnest line
    is about 6 texels, or it would be lost at a few metres."""
    from PIL import Image, ImageDraw

    stem, twig, forks, head, light, dark = WOOD[sp]
    rng = np.random.default_rng([SEEDS[sp], 43])
    s = size * 2
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    ends: list[tuple[float, float, float]] = []

    def branch(x: float, y: float, a: float, length: float, width: float, deep: int) -> None:
        n = forks if deep == 0 else 2
        colour, g = _rgb(stem if deep == 0 else twig), rng.uniform(0.85, 1.12)
        side = 1.0 if rng.uniform() < 0.5 else -1.0
        for i in range(n):  # one piece to each fork, turning a little at each
            step = length / n
            x1, y1 = x + math.sin(a) * step * s, y - math.cos(a) * step * s
            w = width * (1.0 - 0.5 * i / n)
            d.line([(x, y), (x1, y1)], fill=_shade(colour, g), width=max(11, int(w * s)))
            x, y = x1, y1
            if deep < 2 and i < n - 1:
                turn = side * math.radians(rng.uniform(24.0, 44.0))
                short = length * (0.62 - 0.36 * i / n) if deep == 0 else length * 0.5
                branch(x, y, a + turn, short, w * 0.6, deep + 1)
                side = -side
            a += math.radians(rng.uniform(-9.0, 9.0))
        if deep < 2:
            ends.append((x, y, a))

    branch(s / 2, float(s), 0.0, 0.86, 0.02, 0)
    if head:
        for x, y, a in ends:
            rx, ry = (0.075, 0.05) if head == "dome" else (0.05, 0.085)
            for _ in range(70):
                q, b = math.sqrt(rng.uniform()), rng.uniform(0, 2 * math.pi)
                u, v = q * math.cos(b) * rx * s, q * math.sin(b) * ry * s
                if head == "cone":  # narrower towards the tip
                    u *= 0.75 - 0.45 * math.sin(b) * q
                px, py = (
                    x + u * math.cos(a) + v * math.sin(a),
                    y + u * math.sin(a) - v * math.cos(a),
                )
                f = rng.uniform(0.010, 0.016) * s
                c = _rgb(light if rng.uniform() < 0.65 else dark)
                d.ellipse([px - f, py - f, px + f, py + f], fill=_shade(c, rng.uniform(0.85, 1.1)))
    return _finish(im, size, size)


def _wood(sp: str) -> Callable[[], bytes]:
    return lambda: _wood_card(sp)


def _finish(im: Image, w: int, h: int) -> bytes:
    """The drawing at its final size with a hard alpha cut."""
    from PIL import Image as PImage

    from three_dgeo_tiles.vegetation.instancing import _png

    out = np.asarray(im.resize((w, h), PImage.Resampling.BOX)).copy()
    out[..., 3] = np.where(out[..., 3] >= 128, 255, 0)
    out[out[..., 3] == 0, :3] = 0
    return _png(out)


def _petal(d: Any, x: float, y: float, a: float, length: float, width: float, widest: float,
           fill: tuple[int, int, int, int], n: int = 10) -> None:  # fmt: skip
    ux, uy = math.sin(a), -math.cos(a)
    line = _leaf_outline(length, width, widest, n)
    left = [(x + ux * s - uy * h, y + uy * s + ux * h) for s, h in line]
    right = [(x + ux * s + uy * h, y + uy * s - ux * h) for s, h in line]
    d.polygon([*left, *reversed(right)], fill=fill)


@cache
def _oleander_flowers() -> bytes:
    """A cluster of five-petalled pink flowers (about 0.17 m across)."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["oleander"], 22])
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(13):
        r = s * 0.30 * math.sqrt((13 - k) / 13)  # the middle flowers are drawn last
        a0 = k * _GOLDEN
        x, y = s / 2 + math.cos(a0) * r, s / 2 + math.sin(a0) * r
        g, turn = rng.uniform(0.86, 1.08), rng.uniform(0, 1.2)
        size = s * rng.uniform(0.13, 0.165)
        for p in range(5):
            a = turn + 2 * math.pi * p / 5
            c = _shade(_rgb("#e889a6"), g * (0.94 + 0.08 * (p % 2)))
            _petal(d, x, y, a, size, size * 0.78, 0.66, c)
        q = size * 0.2
        d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(_rgb("#c9486f"), g))
    return _finish(im, 256, 256)


@cache
def _bougainvillea_bracts() -> bytes:
    """A spray of three-bracted blooms, each with one small cream flower."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["bougainvillea"], 22])
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = 15
    for k in range(n):
        r = s * 0.37 * math.sqrt((n - k) / n)
        a0 = k * _GOLDEN
        x, y = s / 2 + math.cos(a0) * r, s / 2 + math.sin(a0) * r
        g, turn = rng.uniform(0.78, 1.12), rng.uniform(0, 2.1)
        size = s * rng.uniform(0.115, 0.145)
        for p in range(3):
            a = turn + 2 * math.pi * p / 3
            c = _shade(_rgb("#b5309a"), g * (0.88 + 0.1 * p))
            _petal(d, x, y, a, size, size * 0.85, 0.42, c)
            tip = (x + math.sin(a) * size * 0.8, y - math.cos(a) * size * 0.8)
            d.line([(x, y), tip], fill=_shade(_rgb("#8c2076"), g), width=2)
        q = size * 0.13
        d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(_rgb("#f3efdc"), 1.0))
    return _finish(im, 256, 256)


@cache
def _hibiscus_flower() -> bytes:
    """One red flower seen from the front: five broad petals, a dark eye and the column."""
    from PIL import Image, ImageDraw

    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    red = _rgb("#cf1f2b")
    for p in range(5):
        a = 0.3 + 2 * math.pi * p / 5
        _petal(d, s / 2, s / 2, a, s * 0.49, s * 0.44, 0.66, _shade(red, 0.9 + 0.05 * (p % 3)))
        for v in (-0.22, -0.08, 0.08, 0.22):  # veins
            e = a + v
            tip = (s / 2 + math.sin(e) * s * 0.4, s / 2 - math.cos(e) * s * 0.4)
            d.line([(s / 2, s / 2), tip], fill=_shade(red, 0.78), width=2)
    q = s * 0.075
    d.ellipse([s / 2 - q, s / 2 - q, s / 2 + q, s / 2 + q], fill=_shade(_rgb("#6e0f1c"), 1.0))
    end = (s * 0.60, s * 0.30)
    d.line([(s / 2, s / 2), end], fill=_shade(_rgb("#e2566a"), 1.0), width=int(s * 0.028))
    rng = np.random.default_rng([SEEDS["hibiscus"], 22])
    for _ in range(26):  # pollen along the column's outer half
        t = rng.uniform(0.45, 1.0)
        x = s / 2 + (end[0] - s / 2) * t + rng.uniform(-1, 1) * s * 0.028
        y = s / 2 + (end[1] - s / 2) * t + rng.uniform(-1, 1) * s * 0.028
        d.ellipse([x - 5, y - 5, x + 5, y + 5], fill=_shade(_rgb("#eec02e"), 1.0))
    return _finish(im, 256, 256)


def _cluster(sp: str, colours: tuple[str, ...], petals: int, n: int, spread: float,
             size: tuple[float, float], petal: tuple[float, float], eye: str,
             eye_size: float = 0.16, tall: float = 1.0) -> bytes:  # fmt: skip
    """A card of ``n`` flowers in a disc (``tall`` > 1: a cone, wide at the foot), the
    middle ones last. ``size`` and ``spread`` are shares of the card, ``petal`` its width
    as a share of its length and where it is widest."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS[sp], 22])
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(n):
        r = s * spread * math.sqrt((n - k) / n)
        a0 = k * _GOLDEN
        x, y = s / 2 + math.cos(a0) * r, s / 2 + math.sin(a0) * r
        if tall > 1.0:  # narrower towards the tip
            x = s / 2 + (x - s / 2) * (0.35 + 0.65 * y / s)
        out = r / (s * spread) if spread else 0.0
        g, turn = rng.uniform(0.88, 1.08) * (1.05 - 0.2 * out), rng.uniform(0, 2.0)
        ln = s * rng.uniform(*size)
        colour = _rgb(colours[int(rng.integers(0, len(colours)))])
        for p in range(petals):
            a = turn + 2 * math.pi * p / petals
            c = _shade(colour, g * (0.93 + 0.09 * (p % 2)))
            _petal(d, x, y, a, ln, ln * petal[0], petal[1], c)
        q = ln * eye_size
        d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(_rgb(eye), g))
    return _finish(im, 256, 256)


@cache
def _rose_flowers() -> bytes:
    """One full rose: rings of petals, darker towards the heart."""
    from PIL import Image, ImageDraw

    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for ring in range(5):
        r = s * 0.49 * (1.0 - 0.19 * ring)
        n = 7 - ring // 2
        for p in range(n):
            a = ring * 0.45 + 2 * math.pi * p / n
            g = (1.08 - 0.10 * ring) * (0.92 + 0.12 * (p % 2))
            _petal(d, s / 2, s / 2, a, r, r * 0.95, 0.68, _shade(_rgb("#e58aa5"), g))
    return _finish(im, 256, 256)


@cache
def _photinia_shoots() -> bytes:
    """Red young shoots standing up side by side: narrow, half-folded, glossy leaves."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["photinia"], 22])
    s = 512
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    reds = ("#8c2a28", "#8c2a28", "#701c19", "#a03c3a", "#7f3a28")
    for x0, x1, top in ((0.44, 0.17, 0.42), (0.56, 0.84, 0.46), (0.5, 0.5, 0.30)):
        foot, end = (x0 * s, float(s)), (x1 * s, top * s)
        lean = math.atan2(end[0] - foot[0], foot[1] - end[1])
        d.line([foot, end], fill=_shade(_rgb("#8a2f28"), 1.0), width=9)
        for k in range(9):  # the lower leaves open wide, the upper ones stand up
            t = 0.35 + 0.65 * k / 8
            x, y = foot[0] + (end[0] - foot[0]) * t, foot[1] + (end[1] - foot[1]) * t
            sign = 1.0 if k % 2 else -1.0
            a = lean * 0.6 + sign * math.radians(52.0 - 40.0 * k / 8 + rng.uniform(-6, 6))
            ln = s * rng.uniform(0.21, 0.27) * (1.0 - 0.15 * k / 8)
            red, g = _rgb(reds[int(rng.integers(0, len(reds)))]), rng.uniform(0.88, 1.1)
            _petal(d, x, y, a, ln, ln * 0.30, 0.5, _shade(red, g))
            _petal(d, x, y, a + 0.07 * sign, ln * 0.97, ln * 0.12, 0.5, _shade(red, g * 1.3))
    return _finish(im, 256, 256)


@cache
def _hebe_spike() -> bytes:
    """One flower spike: violet at the tip, faded to nearly white where it opened first."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["hebe"], 22])
    w, h = 256, 512
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(w / 2, h), (w / 2, h * 0.1)], fill=_shade(_rgb("#6f7a4a"), 1.0), width=12)
    old, new = np.array(_rgb("#a996cc")), np.array(_rgb("#553c92"))
    for k in range(26):
        t = k / 25  # 0 at the foot of the spike
        y = h * (0.80 - 0.74 * t)
        half = w * 0.33 * (1.0 - 0.72 * t**1.5) * min(1.0, 0.6 + 3 * t)
        c = old + (new - old) * min(1.0, 1.5 * t)
        rgb = (int(c[0]), int(c[1]), int(c[2]))
        for i in range(5):
            x = w / 2 + half * (i / 2 - 1.0) * rng.uniform(0.85, 1.0)
            q = w * rng.uniform(0.07, 0.10) * (1.0 - 0.3 * t)
            d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(rgb, rng.uniform(0.84, 1.1)))
    return _finish(im, 128, 256)


@cache
def _lavender_flowers(sp: str) -> bytes:
    """A bundle of thin stems, bare below, each with a violet spike at its top."""
    from PIL import Image, ImageDraw

    large = sp == "lavender_large"
    rng = np.random.default_rng([SEEDS[sp], 22])
    s = 1024
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    n = 11
    body, calyx = ("#6a55a8", "#4d3d80") if large else ("#5a44a0", "#3f2c66")
    share = 0.17 if large else 0.22  # spike length on the card
    for k in range(n):
        x0 = s * (0.5 + 0.10 * (k - (n - 1) / 2) / n)
        x1 = s * (0.07 + 0.86 * (k + rng.uniform(0.3, 0.7)) / n)
        y1 = s * (0.02 + rng.uniform(0.0, 0.2) + 0.10 * abs(2 * x1 / s - 1))
        d.line([(x0, s), (x1, y1)], fill=_shade(_rgb("#8a9b6e"), rng.uniform(0.8, 1.05)), width=7)
        ux, uy = (x0 - x1) / s, (s - y1) / s
        for i in range(9):  # whorls of flowers, the lowest one apart
            t = share * (i / 8) * (1.0 if i < 8 else 1.25)
            x, y = x1 + ux * t * s, y1 + uy * t * s
            w = s * 0.024 * (0.55 + 0.45 * min(1.0, i / 3))
            c = _shade(_rgb(body if i % 2 else calyx), rng.uniform(0.9, 1.25))
            d.ellipse([x - w, y - w * 0.75, x + w, y + w * 0.75], fill=c)
            d.ellipse([x - w * 1.1, y - 4, x - w * 0.3, y + 6], fill=_shade(_rgb("#8d7bd0"), 1.0))
            d.ellipse([x + w * 0.3, y - 4, x + w * 1.1, y + 6], fill=_shade(_rgb("#8d7bd0"), 0.95))
    return _finish(im, 512, 512)


@cache
def _spray(sp: str, stalk: str, heads: int, kind: str) -> bytes:
    """Flowers on their stalks, standing up from the foot of the card: ``daisy``, a few
    open heads; ``plume``, sprays of tiny flowers along each branch."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS[sp], 22])
    s = 1024
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    petals = {
        "brittlebush": ("#f0c22e", "#e6b322", "#f6d04a"),
        "sagebrush": ("#c2b56c", "#aeb07a"),
    }[sp]
    for k in range(heads):
        t = (k + 0.5) / heads - 0.5
        x1, y1 = s * (0.5 + t * 0.78), s * (0.10 + 0.55 * abs(t) + rng.uniform(0.0, 0.10))
        x0 = s * (0.5 + t * 0.12)
        d.line([(x0, s), ((x0 + x1) / 2 + s * t * 0.1, (s + y1) / 2), (x1, y1)],
               fill=_shade(_rgb(stalk), rng.uniform(0.9, 1.1)), width=34)  # fmt: skip
        if kind == "daisy":
            r = s * rng.uniform(0.10, 0.12)
            for p in range(13):
                a = 2 * math.pi * p / 13 + rng.uniform(-0.08, 0.08)
                c = _shade(_rgb(petals[int(rng.integers(0, 3))]), rng.uniform(0.9, 1.08))
                _petal(d, x1, y1, a, r, r * 0.42, 0.62, c)
            q = r * 0.36
            d.ellipse([x1 - q, y1 - q, x1 + q, y1 + q], fill=_shade(_rgb("#a8741e"), 1.0))
        else:
            for _ in range(150):
                u = rng.uniform(0.0, 0.72)
                x = x1 + (x0 - x1) * u + rng.normal(0.0, s * 0.026 * (0.5 + u))
                y = y1 + (s - y1) * u + rng.uniform(-14, 14)
                q = s * rng.uniform(0.010, 0.017)
                dot = _rgb(petals[int(rng.integers(0, len(petals)))])
                d.ellipse([x - q, y - q, x + q, y + q], fill=_shade(dot, rng.uniform(0.85, 1.1)))
    return _finish(im, 256, 256)


def _plume(sp: str, stalk: str) -> bytes:
    """A loose feather of flowers: short drooping side sprays all along one stalk."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS[sp], 23])
    s = 1024
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    petals = ("#e3a9b8", "#d893a6", "#efc3cd")
    d.line([(s / 2, s), (s / 2, s * 0.14)], fill=_shade(_rgb(stalk), 1.0), width=30)
    for k in range(26):
        t = k / 25  # 0 at the foot, 1 at the tip
        x0, y0 = s / 2, s * (0.88 - 0.74 * t)
        side = 1.0 if k % 2 else -1.0
        reach = s * 0.40 * (1.0 - 0.72 * t) * min(1.0, 0.55 + 2.0 * t) * rng.uniform(0.75, 1.1)
        for q in range(34):
            u = q / 33
            x = x0 + side * reach * u + rng.normal(0.0, s * 0.012)
            y = y0 - s * (0.16 * u - 0.10 * u * u) + rng.normal(0.0, s * 0.014)
            r = s * rng.uniform(0.012, 0.020) * (1.0 - 0.4 * u)
            c = _shade(_rgb(petals[int(rng.integers(0, 3))]), rng.uniform(0.85, 1.1))
            d.ellipse([x - r, y - r, x + r, y + r], fill=c)
    return _finish(im, 256, 256)


@cache
def _rosemary_flowers() -> bytes:
    """Small two-lipped flowers in the upper leaf axils of a shoot."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["rosemary"], 22])
    w, h = 256, 512
    im = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.line([(w / 2, h), (w / 2, h * 0.08)], fill=_shade(_rgb("#6b7d5c"), 1.0), width=16)
    for k in range(22):
        y, side = h * (0.10 + 0.80 * k / 22), 1 if k % 2 else -1
        x = w / 2 + side * w * rng.uniform(0.10, 0.24)
        c = _rgb(("#9fb0e0", "#b3c0e8", "#8c9dd6")[int(rng.integers(0, 3))])
        for a in (-1.2, -0.4, 0.5, 1.3):
            turn = a + (0.0 if side > 0 else math.pi)
            _petal(d, x, y, turn, w * 0.17, w * 0.10, 0.6, _shade(c, rng.uniform(0.92, 1.08)))
    return _finish(im, 128, 256)


@cache
def _lantana_head() -> bytes:
    """A flat head: the open flowers outside orange-red, the young ones inside yellow."""
    from PIL import Image, ImageDraw

    rng = np.random.default_rng([SEEDS["lantana"], 22])
    s, n = 512, 34
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    for k in range(n):
        out = math.sqrt((n - k) / n)
        x, y = (s / 2 + f(k * _GOLDEN) * s * 0.39 * out for f in (math.cos, math.sin))
        c = _rgb("#e0602c" if out > 0.72 else "#ee9a34" if out > 0.45 else "#f4cf48")
        for p in range(5):
            a = k + 2 * math.pi * p / 5
            _petal(d, x, y, a, s * 0.085, s * 0.08, 0.62, _shade(c, rng.uniform(0.9, 1.08)))
    return _finish(im, 256, 256)


def _untinted(make: Callable[[], bytes]) -> Callable[[], bytes]:
    """A tree's card is neutral: the crown colour is multiplied in."""

    def card() -> bytes:
        from three_dgeo_tiles.vegetation.arid_models import neutral

        return neutral(make())

    return card


@cache
def _core_skin(ground: tuple[int, int, int], leaf: tuple[int, int, int]) -> bytes:
    """The inside of a shrub: dark leaves in shade, tiling in both directions."""
    from PIL import Image, ImageDraw

    from three_dgeo_tiles.vegetation.instancing import _png

    s = 256
    rng = np.random.default_rng([1000, 24])
    im = Image.new("RGB", (s, s), ground)
    d = ImageDraw.Draw(im)
    for _ in range(420):
        x, y, a = rng.uniform(0, s), rng.uniform(0, s), rng.uniform(0, 2 * math.pi)
        c = _shade(leaf, rng.uniform(0.7, 1.2))
        for dx in (-s, 0, s):
            for dy in (-s, 0, s):
                _petal(d, x + dx, y + dy, a, 26, 11, 0.45, c, 5)
    rgba = np.dstack([np.asarray(im), np.full((s, s), 255, np.uint8)])
    return _png(rgba)


#: Rosette skins: colour, colour at the foot, edge, tip (the spine).
SKINS: dict[str, tuple[str, str, str, str]] = {
    "agave_attenuata": ("#7f9f74", "#a9bd98", "#9db594", "#8fa67c"),
    "agave_americana": ("#7f978c", "#9aada0", "#5c6f66", "#4a3a30"),
    "aloe_maculata": ("#6b8a52", "#8ea36c", "#7a4a30", "#8a5a3a"),
}


@cache
def _skin(sp: str) -> bytes:
    """A succulent leaf's opaque skin: u across, the foot at the bottom of the image."""
    from three_dgeo_tiles.vegetation.instancing import _png

    w, h = 128, 512
    rng = np.random.default_rng([SEEDS[sp], 23])
    body, foot, edge, tip = (np.array(_rgb(c), dtype=np.float64) for c in SKINS[sp])
    v = (np.arange(h) + 0.5)[:, None] / h  # 0 at the tip, 1 at the foot
    u = np.abs((np.arange(w) + 0.5)[None, :] / w - 0.5) * 2  # 0 at the midrib, 1 at the edge
    mix = np.clip((v - 0.72) / 0.28, 0.0, 1.0) * np.ones((1, w))
    img = body + (foot - body) * mix[..., None]
    # fine streaks along the leaf, and a slightly darker middle
    streak = 1.0 + 0.05 * (rng.uniform(size=w) - 0.5)[None, :] * 2
    img = img * (streak * (0.95 + 0.07 * u))[..., None]
    if sp == "aloe_maculata":  # pale spots in irregular cross bands
        spot = np.array(_rgb("#c8d4ac"), dtype=np.float64)
        for band in range(17):
            y0 = 40 + band * 27 + rng.uniform(-5, 5)
            for _ in range(8):
                x, y = rng.uniform(6, w - 6), y0 + rng.uniform(-6, 6)
                rx, ry = rng.uniform(2.5, 5.0), rng.uniform(5.0, 9.0)
                yy, xx = np.ogrid[0:h, 0:w]
                img[((xx - x) / rx) ** 2 + ((yy - y) / ry) ** 2 <= 1.0] = spot
    img = np.where((u > 0.955)[..., None], edge, img)
    if sp != "agave_attenuata":  # dark teeth along the edge
        every = 18 if sp == "agave_americana" else 13
        rows = (np.arange(h) % every < 4)[:, None]
        img = np.where((rows & (u > 0.89))[..., None], tip, img)
        img = np.where((v < 0.035)[..., None], tip, img)
    rgba = np.dstack([np.clip(img, 0, 255).astype(np.uint8), np.full((h, w), 255, np.uint8)])
    return _png(rgba)


def _core_of(sp: str) -> Callable[[], bytes]:
    """The core's skin in the shrub's own leaf colours, a little shaded, on a darker ground."""
    colours = TWIGS[sp].colours
    total = sum(k for _, k in colours)
    mean = [sum(_rgb(c)[i] * k for c, k in colours) / total for i in range(3)]
    ground, leaf = (tuple(round(v * g) for v in mean) for g in (0.6, 0.92))
    return lambda: _core_skin((ground[0], ground[1], ground[2]), (leaf[0], leaf[1], leaf[2]))


def _twig(sp: str) -> Callable[[], bytes]:
    # the two lavenders share a leaf card
    return lambda: _twig_card(LEAF_OF.get(sp, sp))


def _skin_of(sp: str) -> Callable[[], bytes]:
    return lambda: _skin(sp)


MATERIALS: dict[str, dict[str, Any]] = {
    f"leaves_shrub_{sp}": {
        "texture": f"leaf_shrub_{sp}.png",
        "alpha": True,
        "double_sided": False,
        "color": [1, 1, 1, 1],
    }
    for sp in SHRUBS
    if sp not in LEAF_OF
} | {
    f"leaves_shrub_{sp}": {"texture": f"leaf_shrub_{sp}.png", "alpha": False, "color": [1, 1, 1, 1]}
    for sp in ROSETTES
}
TEXTURES: dict[str, Callable[[], bytes]] = (
    {f"leaf_shrub_{sp}.png": _twig(sp) for sp in SHRUBS if sp not in LEAF_OF}
    | {f"leaf_shrub_{sp}.png": _skin_of(sp) for sp in ROSETTES}
    | {
        # a clipped ball's core shows between its cards, in nearly the leaves' own colour
        "leaf_shrub_core_box.png": lambda: _core_skin((44, 62, 30), (74, 102, 50)),
        "leaf_shrub_core_bright.png": lambda: _core_skin((84, 106, 52), (128, 156, 82)),
        "flower_photinia.png": _photinia_shoots,
        "flower_hebe.png": _hebe_spike,
        "flower_hebe_box.png": lambda: _cluster(
            "hebe_box",
            ("#f4f1ec", "#f4f1ec", "#e6e2dc"),
            4,
            34,
            0.40,
            (0.075, 0.095),
            (0.8, 0.62),
            "#c9b6bd",
            0.2,
        ),
        "flower_pittosporum_tobira.png": lambda: _cluster(
            "pittosporum_tobira",
            ("#f0eed9", "#f0eed9", "#d9d196"),
            5,
            20,
            0.36,
            (0.12, 0.145),
            (0.6, 0.64),
            "#cfc987",
            0.18,
        ),
        "leaf_shrub_core_grey.png": lambda: _core_skin((62, 70, 54), (118, 133, 103)),
        "flower_rose_bush.png": _rose_flowers,
        "flower_rose_rugosa.png": lambda: _cluster(
            "rose_rugosa", ("#d0509f",), 5, 1, 0.0, (0.47, 0.48), (0.95, 0.68), "#d9b04a", 0.2
        ),
        "flower_hydrangea.png": lambda: _cluster(
            "hydrangea",
            ("#6c8fd0", "#7f9ddb", "#8a8fd0"),
            4,
            90,
            0.44,
            (0.06, 0.075),
            (0.95, 0.6),
            "#dfe6f4",
            0.12,
        ),
        "flower_hydrangea_paniculata.png": lambda: _cluster(
            "hydrangea_paniculata",
            ("#f4f2e0", "#ebe8cf", "#e2e6c0"),
            4,
            110,
            0.44,
            (0.055, 0.07),
            (0.9, 0.6),
            "#d5dba8",
            0.14,
            tall=1.5,
        ),
        "flower_lavender.png": lambda: _lavender_flowers("lavender"),
        "flower_lavender_large.png": lambda: _lavender_flowers("lavender_large"),
        "flower_viburnum_tinus.png": lambda: _cluster(
            "viburnum_tinus",
            ("#f4f1ea", "#f4f1ea", "#ebcfcd", "#d88a95"),
            5,
            42,
            0.41,
            (0.07, 0.085),
            (0.8, 0.65),
            "#e9e2b8",
            0.2,
        ),
        "flower_viburnum_opulus.png": lambda: _cluster(
            "viburnum_opulus",
            ("#f6f6ee", "#eef0dc"),
            5,
            46,
            0.40,
            (0.09, 0.11),
            (0.85, 0.65),
            "#dbe2b0",
            0.14,
        ),
        "flower_oleander.png": _oleander_flowers,
        "flower_bougainvillea.png": _bougainvillea_bracts,
        "flower_hibiscus.png": _hibiscus_flower,
    }
)


def _make(name: str, low: bool = False) -> Callable[[], Model]:
    return lambda: shrub(name, low) if name in SHRUBS else rosette(name, low)


MATERIALS |= {
    f"leaves_shrub_{c}": {"texture": f"leaf_shrub_{c}.png", "alpha": False, "color": [1, 1, 1, 1]}
    for c in sorted(set(CORE_OF.values()))
}
TEXTURES |= {f"leaf_shrub_core_{sp}.png": _core_of(sp) for sp, f in SHRUBS.items() if f.core_rough}

MATERIALS |= {
    f"twigs_shrub_{sp}": {
        "texture": f"twigs_shrub_{sp}.png",
        "alpha": True,
        "double_sided": False,
        "color": [1, 1, 1, 1],
    }
    for sp in WOOD
} | {
    "stems_shrub_pale": {
        "texture": "stem_shrub_pale.png",
        "alpha": False,
        "color": [1, 1, 1, 1],
    }
}
TEXTURES |= {"stem_shrub_pale.png": _pale_stem}
TEXTURES |= {
    "flower_sagebrush.png": lambda: _spray("sagebrush", "#b4b898", 4, "plume"),
    "flower_brittlebush.png": lambda: _spray("brittlebush", "#b3b78c", 4, "daisy"),
    "flower_tamarisk.png": lambda: _plume("tamarisk", "#b98a7c"),
    "flower_ruschia.png": lambda: _cluster(
        "ruschia", ("#b04a9c", "#c25cae"), 18, 1, 0.0, (0.44, 0.46), (0.2, 0.6), "#e8dcc0", 0.2
    ),
    "flower_ixora.png": lambda: _cluster(
        "ixora",
        ("#d8321f", "#e2432a", "#c92a1c"),
        4,
        46,
        0.41,
        (0.085, 0.10),
        (0.5, 0.55),
        "#f0a03c",
        0.14,
    ),
    "flower_rosemary.png": _rosemary_flowers,
    "flower_lantana.png": _lantana_head,
    "flower_azalea.png": lambda: _cluster(
        "azalea",
        ("#d9558f", "#e06a9e", "#cf4683"),
        5,
        4,
        0.25,
        (0.25, 0.28),
        (0.72, 0.62),
        "#b03068",
        0.13,
    ),
    "flower_camellia.png": lambda: _cluster(
        "camellia",
        ("#c22f3e",),
        6,
        1,
        0.0,
        (0.47, 0.48),
        (0.92, 0.66),
        "#e9c55a",
        0.24,
    ),
    "flower_calotropis.png": lambda: _cluster(
        "calotropis",
        ("#e9e2ea", "#d9cfe0"),
        5,
        11,
        0.32,
        (0.13, 0.16),
        (0.62, 0.5),
        "#6d3f78",
        0.42,
    ),
}
TEXTURES |= {
    f: _untinted(TEXTURES[f])
    for n in sorted(TREES)
    for f in (f"leaf_shrub_{n}.png", f"leaf_shrub_core_{n}.png")
}
TEXTURES |= {f"twigs_shrub_{sp}.png": _wood(sp) for sp in WOOD}

MODELS: dict[str, Callable[[], Model]] = {name: _make(name) for name in SEEDS} | {
    f"{name}_low": _make(name, low=True) for name in LOW
}
