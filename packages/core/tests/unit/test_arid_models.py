# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cacti, euphorbias, sotol and yucca (``vegetation.arid_models``), and what the whole
desert set of library 1.47.0 must keep to."""

from __future__ import annotations

import io
import json

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import arid_models as am
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import taxa

NAMES = sorted(am.MODELS)
ENTRIES = {m["name"]: m for m in json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]}
CATALOGUE = json.loads((inst.LIBRARY_DIR / "catalogue.json").read_text(encoding="utf-8"))["models"]
DESERT = sorted(n for n, e in CATALOGUE.items() if e["added_in"] == "1.47.0")
TREES = [n for n in DESERT if ENTRIES[n].get("kind", "tree") == "tree"]


def built(name: str, monkeypatch: pytest.MonkeyPatch) -> inst.Model:
    """The model in its own metres, before the library scales it."""
    with monkeypatch.context() as m:
        m.setattr(inst, "_normalised", lambda parts: tuple(parts))
        return inst.GENERATED_MODELS[name]()


def test_the_set() -> None:
    assert set(NAMES) == set(inst.FORM_MODULES["arid_models"]) == set(am.SEEDS) == set(am.HEIGHT_M)
    assert len(set(am.SEEDS.values())) == len(NAMES)
    assert sorted(TREES) == [
        "candelabra_euphorbia", "organ_pipe_cactus", "tamarisk", "yucca_soaptree",
    ]  # fmt: skip
    assert len([n for n in DESERT if not n.endswith("_low")]) == 13


@pytest.mark.parametrize("name", NAMES)
def test_repeatable_and_finite(name: str) -> None:
    a, b = am.MODELS[name](), am.MODELS[name]()
    for pa, pb in zip(a.parts, b.parts, strict=True):
        assert pa.name in inst.MATERIALS and np.isfinite(pa.positions).all()
        assert np.array_equal(pa.positions, pb.positions)
        assert np.allclose(np.linalg.norm(pa.normals, axis=1), 1.0, atol=1e-3)


@pytest.mark.parametrize("name", DESERT)
def test_triangles(name: str) -> None:
    """A small plant stands in hundreds; a tall one keeps within its catalogue budget."""
    n = inst.GENERATED_MODELS[name]().triangles
    assert inst.budget_status(n, CATALOGUE[name]["size"]) == "ok"
    if name not in TREES:
        assert n <= 1000


@pytest.mark.parametrize("name", DESERT)
def test_the_catalogue_has_its_true_size(name: str, monkeypatch: pytest.MonkeyPatch) -> None:
    parts = [p for p in built(name, monkeypatch).parts if not p.name.startswith("flower_")]
    top = max(float(p.positions[:, 1].max()) for p in parts)
    foot = min(float(p.positions[:, 1].min()) for p in parts)
    assert -0.08 < foot < 0.01  # on the ground, not over it
    # the shrubs' outline is noisy: 8%, as in ``test_shrub_models``
    assert CATALOGUE[name]["height_m"] == pytest.approx(top - foot, rel=0.08)
    if name not in TREES:
        assert ENTRIES[name]["size_m"]["height"] == CATALOGUE[name]["height_m"]


def test_sizes_are_within_the_sources() -> None:
    """Heights in metres, from the pages the catalogue names."""
    ranges = {
        "barrel_cactus": (0.91, 1.83), "hedgehog_cactus": (0.1, 0.64),
        "organ_pipe_cactus": (2.0, 5.0), "candelabra_euphorbia": (6.0, 8.0),
        "cushion_euphorbia": (0.2, 0.61), "yucca_soaptree": (1.2, 4.5),
        "sagebrush": (0.5, 3.0), "brittlebush": (0.3, 1.5), "ruschia": (0.3, 0.7),
        "calotropis": (1.8, 2.4), "tamarisk": (2.0, 8.0),
    }  # fmt: skip
    for name, (low, high) in ranges.items():
        assert low <= CATALOGUE[name]["height_m"] <= high, name


@pytest.mark.parametrize("name", sorted(am._SOLID))
def test_skins_are_opaque_and_tile(name: str) -> None:
    """A skin repeats up and around: its opposite edges differ no more than neighbours do."""
    a = np.asarray(Image.open(io.BytesIO(am.TEXTURES[f"leaf_{name}.png"]()))).astype(float)
    assert (a[..., 3] == 255).all()
    around = np.abs(a[:, 0, :3] - a[:, -1, :3]).mean()
    assert around <= 1.5 * np.abs(np.diff(a[..., :3], axis=1)).mean() + 3.0


@pytest.mark.parametrize("name", TREES)
def test_a_trees_leaves_are_neutral(name: str) -> None:
    """The crown colour is multiplied in, so a coloured texture would be coloured twice."""
    for p in inst.GENERATED_MODELS[name]().parts:
        if not p.name.startswith("leaves"):
            continue
        png = inst.texture_files().files[str(inst.MATERIALS[p.name]["texture"])]
        a = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))
        mean = a[a[..., 3] > 0][:, :3].astype(float).mean(axis=0) / 255
        assert mean == pytest.approx([inst.LEAF_TEXTURE_MEAN] * 3, abs=0.06)


def test_flowers_have_a_window() -> None:
    for name in DESERT:
        if "flower" in ENTRIES[name]:
            window = ph.profile(ENTRIES[name]["flower"]["profile"])["blossom"]
            assert window["start"] < window["end"] and window["anchor"] == "solstice"
            assert ENTRIES[name]["flower"]["part"] in {
                p.name for p in inst.GENERATED_MODELS[name]().parts
            }


def test_a_bare_euphorbia_is_not_drawn_as_a_tree() -> None:
    """In a city inventory it is more often a poinsettia or a pencil cactus (the M12 agent,
    31 December 2026), so only the tree species are named."""
    table, index = taxa.load_table(), taxa.model_index(list(ENTRIES.values()))
    shapes = {n: e["shapes"] for n, e in ENTRIES.items()}

    def drawn(name: str) -> taxa.Resolution:
        return taxa.resolve(taxa.parse(name), table, index, shapes)

    ingens = drawn("Euphorbia ingens")
    assert (ingens.model, ingens.leaf) == ("candelabra_euphorbia", "E")
    for name in ("Euphorbia", "Euphorbia pulcherrima", "Euphorbia tirucalli"):
        assert drawn(name) == taxa.NONE, name


def test_cacti_with_a_trunk_stay_the_saguaro_and_tamarix_stays_a_round_tree() -> None:
    """The M12 agent's review, 31 December 2026: a cardón or a tree *Cereus* has a trunk with
    arms; and a mix draws only taxa of the tree's own archetype, which is round there."""
    table, index = taxa.load_table(), taxa.model_index(list(ENTRIES.values()))
    shapes = {n: e["shapes"] for n, e in ENTRIES.items()}

    def drawn(name: str) -> tuple[tuple[str, ...], str | None]:
        r = taxa.resolve(taxa.parse(name), table, index, shapes)
        return r.models, r.archetype

    for name in ("Pachycereus pringlei", "Cereus repandus"):
        assert drawn(name)[0] == ("saguaro",), name
    for name in ("Stenocereus thurberi", "Pachycereus marginatus"):
        assert drawn(name)[0] == ("organ_pipe_cactus",), name
    assert drawn("Tamarix") == (("tamarisk",), "round_broadleaf")


@pytest.mark.parametrize(
    "card", ["leaf_yucca_soaptree", "leaf_sotol", "leaf_sword_fern", "leaf_understorey_palm"]
)
def test_leaf_cards_neither_vanish_nor_clog_at_a_distance(card: str) -> None:
    """The viewer draws a far card from averaged copies of its texture and drops what is under
    half opaque. The yucca's heads were gone at 150 m, and the sword fern's leaflets ran
    together: down to a copy 6 texels wide, about as much stays as there is up close."""
    png = inst.texture_files(None).files[card + ".png"]
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"), dtype=np.float64)[..., 3] / 255
    near = float((a >= 0.5).mean())
    while a.shape[1] >= 12:
        h, w = a.shape[0] // 2, a.shape[1] // 2
        a = a[: h * 2, : w * 2].reshape(h, 2, w, 2).mean(axis=(1, 3))
        assert 0.7 < float((a >= 0.5).mean()) / near < 1.45, a.shape
