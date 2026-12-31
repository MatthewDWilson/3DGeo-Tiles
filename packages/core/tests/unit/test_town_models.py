# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bold-leaved plants of gardens and streets (``vegetation.town_models``)."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import taxa
from three_dgeo_tiles.vegetation import town_models as tm
from three_dgeo_tiles.vegetation.desert_models import Builder
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

NAMES = sorted(tm.MODELS)
ENTRIES = {m["name"]: m for m in TREE_MODELS}


@pytest.mark.parametrize("name", NAMES)
def test_cheap_and_repeatable(name: str) -> None:
    a, b = tm.MODELS[name](), tm.MODELS[name]()
    assert 150 <= a.triangles <= (460 if name == "sago_cycad" else inst.LOW_MODEL_TRIANGLES)
    for pa, pb in zip(a.parts, b.parts, strict=True):
        assert pa.name in inst.MATERIALS and np.isfinite(pa.positions).all()
        assert np.array_equal(pa.positions, pb.positions)


@pytest.mark.parametrize("name", NAMES)
def test_drawn_at_its_true_size(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    """The stated height is that of the leaves, which the model is scaled by; flowers may
    stand higher, and stay in proportion."""
    top: dict[str, float] = {}
    model = Builder.model

    def measured(self: Builder, *args: str) -> inst.Model:
        for part, q in self.parts.items():
            y = np.concatenate(q[0])[:, 1]
            assert y.min() > -0.03, part
            kind = "flower" if part.startswith("flower_") else "leaves"
            top[kind] = max(top.get(kind, 0.0), float(y.max()))
        return model(self, *args)

    monkeypatch.setattr(Builder, "model", measured)
    m, size = tm.MODELS[name](), ENTRIES[name]["size_m"]
    assert size["height"] == tm.HEIGHT_M[name] == pytest.approx(top["leaves"], rel=0.05)
    assert size["radius"] == pytest.approx(
        m.crown_radius_m * size["height"] / inst.REF_HEIGHT_M, abs=0.011
    )
    if name in tm.STEMS:  # the sources: 0.9-1.5 m, and stems of 0.6-0.9 m
        low, high = {"agapanthus": (0.6, 1.0), "bird_of_paradise": (0.9, 1.5)}[name]
        assert low <= top["flower"] <= high and top["flower"] > top["leaves"]


@pytest.mark.parametrize("name", sorted(tm.STEMS))
def test_flowers_are_a_seasonal_part_with_a_window(name: str) -> None:
    assert name in inst.FLOWER_KINDS
    profile = ENTRIES[name]["flower"]["profile"]
    b = ph.profile(profile)["blossom"]
    assert b["anchor"] == "solstice" and b["tint"] == "none" and b["start"] < b["end"]


@pytest.mark.parametrize("texture", sorted(tm.TEXTURES))
def test_cards_are_cut_out_and_solid_parts_are_opaque(texture: str) -> None:
    a = np.asarray(Image.open(io.BytesIO(tm.TEXTURES[texture]())).convert("RGBA"))[..., 3]
    if texture in ("leaf_snake_plant.png", "stem_sago_cycad.png"):
        assert (a == 255).all()
        return
    assert 0.2 < (a == 255).mean() < 0.85
    rows = a[: int(a.shape[0] * 0.9)] == 255  # above the plain patch the stalks use
    assert max(rows[:, 0].mean(), rows[:, -1].mean()) < 0.05, "nothing is cut off at the sides"


def test_a_giant_strelitzia_stays_a_tree() -> None:
    """*Strelitzia nicolai* is a tree of several metres: only *S. reginae* is this plant."""
    plants = taxa.load_table().plants
    assert plants["Strelitzia reginae"] == "bird_of_paradise" and "Strelitzia" not in plants
    assert set(NAMES) <= set(plants.values())
