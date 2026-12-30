# SPDX-License-Identifier: AGPL-3.0-or-later
"""The wetland plants (``vegetation.wetland_models``; ADR 0151 section 5)."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import wetland_models as wm
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

NAMES = sorted(wm.FORMS)
ENTRIES = {m["name"]: m for m in TREE_MODELS}


def _card(sp: str) -> np.ndarray:
    return np.asarray(Image.open(io.BytesIO(wm.TEXTURES[f"leaf_wet_{sp}.png"]())))


@pytest.mark.parametrize("name", NAMES)
def test_a_few_cards_each_and_repeatable(name: str) -> None:
    a, b = wm.plant(name), wm.plant(name)
    assert 8 <= a.triangles <= 60
    for pa, pb in zip(a.parts, b.parts, strict=True):
        assert pa.name in inst.MATERIALS and np.isfinite(pa.positions).all()
        assert np.array_equal(pa.positions, pb.positions)


@pytest.mark.parametrize("name", NAMES)
def test_leaf_cards_have_up_lit_backs(name: str) -> None:
    """Every card has a twin facing the other way, and both are lit from above."""
    leaves = next(p for p in wm.plant(name).parts if p.name.startswith("leaves_"))
    assert (leaves.normals[:, 1] > 0.4).all()
    flat = leaves.normals[:, [0, 2]].astype(np.float64).reshape(-1, 2, 4, 2)[:, :, 0]
    assert ((flat[:, 0] * flat[:, 1]).sum(axis=1) < 0).all()  # front and back, card by card


@pytest.mark.parametrize("name", NAMES)
def test_the_catalogue_has_its_true_size(name: str) -> None:
    f, entry = wm.FORMS[name], ENTRIES[name]
    assert entry["size_m"]["height"] == f.height_m
    radius = wm.plant(name).crown_radius_m * f.height_m / inst.REF_HEIGHT_M
    assert entry["size_m"]["radius"] == pytest.approx(radius, abs=0.011)


def test_heights_and_widths_are_within_the_sources() -> None:
    """The ranges of NZPCN's species pages, in metres and millimetres."""
    heights = {"raupo": (1, 3), "wiwi": (0.6, 2.5), "oioi": (0.5, 2.6), "purei": (0, 1.5),
               "kuawa": (0.6, 3)}  # fmt: skip
    for f in wm.FORMS.values():
        low, high = heights[f.species]
        assert low <= f.height_m <= high
    assert wm.STEMS["raupo"].width_mm[0] >= 10 and wm.STEMS["raupo"].width_mm[1] <= 30
    # the thinnest stems are drawn at most three times too thick
    assert wm.STEMS["wiwi"].width_mm[0] <= 3 * 3 and wm.STEMS["oioi"].width_mm[1] <= 3 * 2.5


def test_only_the_flowering_raupo_has_spikes_and_they_have_a_window() -> None:
    for name in NAMES:
        has = any(p.name.startswith(inst.FLOWER_PREFIX) for p in wm.plant(name).parts)
        assert has == (name == "raupo_flowering") == ("flower" in ENTRIES[name])
    window = ph.profile("grass-raupo")["blossom"]
    assert window["anchor"] == "solstice" and window["tint"] == "none"
    assert window["start"] < 0 < 180 < window["end"]  # December to June


def test_empty_texels_keep_the_plants_colour() -> None:
    """Thin stems turned black at a distance: a browser drops the colour of a texel with no
    alpha. Those beside a stem have some, below the cut-off, in the plant's mean colour."""
    for sp in sorted({f.species for f in wm.FORMS.values()}):
        a = _card(sp)
        solid = a[..., 3] == 255
        halo = a[..., 3] == 108
        assert halo.sum() > 0.05 * solid.sum(), sp
        assert set(np.unique(a[..., 3])) == {0, 108, 255}
        mean = a[solid][:, :3].mean(axis=0)
        assert np.abs(a[~solid][:, :3].mean(axis=0) - mean).max() < 2, sp


def test_the_colours_are_told_apart() -> None:
    mean = {sp: _card(sp)[_card(sp)[..., 3] == 255][:, :3].mean(axis=0) for sp in ("wiwi", "oioi")}
    assert mean["wiwi"][1] > 1.15 * mean["wiwi"][0]  # green
    assert abs(mean["oioi"][0] - mean["oioi"][1]) < 0.12 * mean["oioi"][1]  # olive to orange
