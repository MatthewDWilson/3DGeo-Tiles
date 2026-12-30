# SPDX-License-Identifier: AGPL-3.0-or-later
"""The digest of one library model (ADR 0149): what changes it, and what doesn't."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import library_digest as ld
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

ENTRY: dict[str, Any] = {
    "name": "toy", "source": "generated", "leaf": "broadleaf", "bark": "broadleaf",
    "shapes": ["round_broadleaf"], "species": ["Toya ludens"], "height_m": [0, 9],
}  # fmt: skip
TEXTURES = {"bark.png": "a" * 64, "leaf_broadleaf.png": "b" * 64, "leaf_other.png": "c" * 64}


def _toy(top: float = 10.0, names: tuple[str, str] = ("bark", "leaves_broadleaf")) -> inst.Model:
    p = np.array([[0, 0, 0], [1, 0, 0], [0, top, 0]], dtype=np.float32)
    n = np.tile(np.array([0, 0, 1], dtype=np.float32), (3, 1))
    parts = [inst.Part(x, p, n, p[:, :2], np.arange(3, dtype=np.uint32)) for x in names]
    return inst.Model("toy", tuple(parts), licence="CC-BY-4.0", source="toy()")


def _digest(d: Path, entry: dict[str, Any] | None = None, **textures: str) -> str:
    return ld.model_sha256(d, entry or ENTRY, {**TEXTURES, **textures})


@pytest.fixture
def toy(tmp_path: Path) -> Path:
    ld.write_generated(_toy(), tmp_path)
    return tmp_path


def test_the_same_model_has_the_same_digest(toy: Path, tmp_path: Path) -> None:
    ld.write_generated(_toy(), tmp_path / "again")
    assert _digest(tmp_path / "again") == _digest(toy)
    # pinned: a change here changes every published digest, and needs a new DIGEST_VERSION
    assert _digest(toy) == "e4695d16103584e825c4abb1fd190dc60915252c3cdd544bfd3379d04f097bfc"


def test_a_texture_alone_changes_it_and_only_one_the_model_draws(toy: Path) -> None:
    before = _digest(toy)
    assert _digest(toy, **{"leaf_broadleaf.png": "d" * 64}) != before
    assert _digest(toy, **{"leaf_other.png": "d" * 64}) == before


def test_any_file_of_the_model_changes_it(toy: Path) -> None:
    before = _digest(toy)
    for name in ld.model_files(toy, "toy"):
        raw = (toy / name).read_bytes()
        changed = raw + b"\n" if name.endswith(".json") else bytes([raw[0] ^ 1]) + raw[1:]
        (toy / name).write_bytes(changed)
        assert _digest(toy) != before, name
        (toy / name).write_bytes(raw)
    assert _digest(toy) == before


def test_drawing_fields_change_it_and_the_others_dont(toy: Path) -> None:
    before = _digest(toy)
    assert _digest(toy, {**ENTRY, "crown_gain": 0.7}) != before
    assert _digest(toy, {**ENTRY, "base": "trunk"}) != before
    assert _digest(toy, {**ENTRY, "species": [], "height_m": [0, 30], "group": "toys"}) == before


@pytest.mark.parametrize(
    ("field", "part"), [("flower", "flower_cassia"), ("fruit", "fruit_durian")]
)
def test_a_flower_or_fruit_texture_alone_changes_it(tmp_path: Path, field: str, part: str) -> None:
    ld.write_generated(_toy(names=("bark", part)), tmp_path)
    entry = {**ENTRY, field: {"part": part, "profile": "toy"}}
    texture = str(inst.MATERIALS[part]["texture"])
    before = _digest(tmp_path, entry, **{texture: "d" * 64})
    assert _digest(tmp_path, entry, **{texture: "e" * 64}) != before


def test_a_blossom_card_brings_its_texture(toy: Path) -> None:
    entry = {**ENTRY, "blossom_card": "jacaranda"}
    assert "leaf_jacaranda_blossom.png" in ld.model_textures(toy, entry)
    with pytest.raises(ValueError, match="no sha256 for leaf_jacaranda_blossom"):
        _digest(toy, entry)


def test_every_catalogue_field_is_drawn_or_marked() -> None:
    assert not set(ld.DRAWING_FIELDS) & set(ld.NOT_DRAWN)
    for entry in TREE_MODELS:
        ld.drawing_fields(entry)
    with pytest.raises(ValueError, match="toy: hat: say in"):
        ld.drawing_fields({**ENTRY, "hat": True})


def test_bad_models_are_refused(toy: Path) -> None:
    with pytest.raises(ValueError, match="two parts named"):
        ld.write_generated(_toy(names=("bark", "bark")), toy / "two")
    ld.write_generated(_toy(names=("bark", "leaves_nowhere")), toy / "odd")
    with pytest.raises(ValueError, match="no such material: leaves_nowhere"):
        _digest(toy / "odd")
    meta = json.loads((toy / "toy.json").read_text(encoding="utf-8"))
    meta["parts"]["bark"]["files"]["uv"] = "../toy.bin"
    (toy / "toy.json").write_text(json.dumps(meta), encoding="utf-8")
    with pytest.raises(ValueError, match="not a plain file name"):
        _digest(toy)


def test_an_exported_model_names_its_bark_and_leaves_by_the_entry(toy: Path) -> None:
    meta = json.loads((toy / "toy.json").read_text(encoding="utf-8"))
    parts = meta["parts"]
    meta["parts"] = {"branches": parts["bark"], "leaves": parts["leaves_broadleaf"]}
    (toy / "toy.json").write_text(json.dumps(meta), encoding="utf-8")
    assert ld.model_textures(toy, ENTRY) == ["bark.png", "leaf_broadleaf.png"]
    assert ld.model_textures(toy, {**ENTRY, "leaf": "oak"})[1] != "leaf_broadleaf.png"


def test_a_generated_library_model_gives_its_digest(tmp_path: Path) -> None:
    name = "ohia"
    entry = next(m for m in TREE_MODELS if m["name"] == name)
    model = inst.GENERATED_MODELS[name]()
    ld.write_generated(model, tmp_path)
    back = np.fromfile(tmp_path / "ohia.bark.position.bin", dtype="<f4").reshape(-1, 3)
    assert np.array_equal(back, next(p for p in model.parts if p.name == "bark").positions)
    # it flowers on a card of its own
    assert len(_digest(tmp_path, entry, **{"leaf_ohia_blossom.png": "e" * 64})) == 64
