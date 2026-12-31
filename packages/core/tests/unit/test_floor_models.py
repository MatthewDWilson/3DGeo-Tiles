# SPDX-License-Identifier: AGPL-3.0-or-later
"""The other plants of the forest floor (``vegetation.floor_models``; ADR 0151 section 5)."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import fern_models, taxa
from three_dgeo_tiles.vegetation import floor_models as fm
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation.desert_models import Builder
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

NAMES = sorted(fm.FORMS)
ENTRIES = {m["name"]: m for m in TREE_MODELS}
#: Each form that draws its stalk as a tube, with its card.
TUBES = {f"leaf_{n}.png": f for n, f in fm.FORMS.items() if f.stalk} | {
    "heads_cottongrass.png": fm.COTTON_STEMS
}


def _alpha(texture: str) -> np.ndarray:
    return np.asarray(Image.open(io.BytesIO(fm.TEXTURES[texture]())))[..., 3]


@pytest.mark.parametrize("name", NAMES)
def test_cheap_and_repeatable(name: str) -> None:
    """At most 120 triangles, so that many can stand under trees."""
    a, b = fm.floor_plant(name), fm.floor_plant(name)
    assert 60 <= a.triangles <= 120
    for pa, pb in zip(a.parts, b.parts, strict=True):
        assert pa.name in inst.MATERIALS and np.isfinite(pa.positions).all()
        assert np.array_equal(pa.positions, pb.positions)
        assert (pa.normals[:, 1] > 0.4).all(), "lit from above, like the ferns"


@pytest.mark.parametrize("name", NAMES)
def test_drawn_at_its_true_size(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The stated height is the shape's own to 5%, so that a leaf keeps its size in metres."""
    top = []
    model = Builder.model

    def measured(self: Builder, *args: str) -> inst.Model:
        p = np.concatenate([np.concatenate(q[0]) for q in self.parts.values()])
        top.append(float(p[:, 1].max()))
        assert p[:, 1].min() > -0.03
        return model(self, *args)

    monkeypatch.setattr(Builder, "model", measured)
    m, f, size = fm.floor_plant(name), fm.FORMS[name], ENTRIES[name]["size_m"]
    assert top[0] == pytest.approx(f.height_m, rel=0.05)
    assert size["height"] == f.height_m
    assert size["radius"] == pytest.approx(
        m.crown_radius_m * f.height_m / inst.REF_HEIGHT_M, abs=0.011
    )


def test_heights_are_within_the_sources() -> None:
    """The ranges of the pages named in the module, in metres."""
    ranges = {
        "bilberry": (0.10, 0.51),
        "bramble": (0.6, 1.5),
        "cottongrass": (0.15, 0.60),
        "understorey_palm": (0.6, 2.3),
        "wild_coffee": (1.0, 3.1),
        "woodland_sedge": (0.15, 0.60),
    }
    for name, (low, high) in ranges.items():
        assert low <= fm.FORMS[name].height_m <= high, name
    for name, (low, high) in {"sword_fern": (0.5, 1.8), "vegetable_fern": (0.5, 1.5)}.items():
        f = fm.FORMS[name]
        assert low <= f.frond_m[1] * f.smallest < f.frond_m[1] <= high, name


@pytest.mark.parametrize("texture", sorted(TUBES))
def test_stalks_stay_solid_when_the_card_is_shrunk(texture: str) -> None:
    """A stalk drawn on a card fell below the alpha cut-off a few metres away (#401)."""
    a = _alpha(texture).astype(np.float64)
    for level in range(4):
        k = 2**level
        h, w = a.shape[0] // k, a.shape[1] // k
        small = a[: h * k, : w * k].reshape(h, k, w, k).mean(axis=(1, 3))
        row = int((1.0 - fern_models.STALK_PATCH * 0.4) * h)
        assert small[row].min() == 255, level


@pytest.mark.parametrize("texture", sorted(fm.TEXTURES))
def test_cards_are_leaves_and_not_blocks(texture: str) -> None:
    a = _alpha(texture)
    assert set(np.unique(a)) == {0, 108, 255}
    if texture in TUBES:
        a = a[: int(a.shape[0] * (1 - fern_models.STALK_PATCH))]
    assert 0.08 < (a == 255).mean() < 0.80
    # nothing is cut off at the card's sides, or a leaf ends in a straight line
    solid = a == 255
    assert max(solid[:, 0].mean(), solid[:, -1].mean()) < 0.04


def test_records_draw_them_and_not_other_plants() -> None:
    """A sedge genus is the woodland sedge, but New Zealand's pūrei keeps its own model, and
    a blueberry bush (*Vaccinium* of 1-2 m) is no bilberry."""
    plants = taxa.load_table().plants
    assert plants["Carex"] == "woodland_sedge" and plants["Carex secta"] == "purei"
    assert plants["Vaccinium myrtillus"] == "bilberry" and "Vaccinium" not in plants
    assert set(NAMES) <= set(plants.values())
