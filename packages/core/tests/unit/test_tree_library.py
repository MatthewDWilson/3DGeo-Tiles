# SPDX-License-Identifier: AGPL-3.0-or-later
"""The tree library's folder (ADR 0111): version, lock, catalogue and budgets."""

from __future__ import annotations

import hashlib
import json

import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import stage, taxa

LIB = inst.LIBRARY_DIR


def _json(name: str) -> dict:
    return json.loads((LIB / name).read_text(encoding="utf-8"))


def test_folder_holds_the_library() -> None:
    for name in (
        "VERSION",
        "README.md",
        "CHANGELOG.md",
        "LICENCE.md",
        "models.json",
        "taxa.json",
        "catalogue.json",
        "library.lock",
    ):
        assert (LIB / name).is_file(), name
    assert stage.MODELS_PATH == inst.MODELS_PATH
    assert taxa.TAXA_PATH == LIB / "taxa.json"


def test_version_lock_and_changelog_agree() -> None:
    lock = _json("library.lock")
    assert lock["library"] == inst.LIBRARY_ID
    assert lock["version"] == inst.LIBRARY_VERSION
    assert f"## [{inst.LIBRARY_VERSION}]" in (LIB / "CHANGELOG.md").read_text(encoding="utf-8")


def test_generated_models_rebuild_to_the_locked_bytes() -> None:
    """Every generated model's buffer is the one in library.lock, so a code change that
    alters a model cannot pass without a new VERSION and new hashes."""
    files = _json("library.lock")["files"]
    for name, make in sorted(inst.GENERATED_MODELS.items()):
        lm = inst.library_model(make())
        assert files.get(lm.bin_name) == hashlib.sha256(lm.blob).hexdigest(), name


def test_every_model_is_locked() -> None:
    files = _json("library.lock")["files"]
    for m in stage.TREE_MODELS:
        assert f"{m['name']}.bin" in files, m["name"]


def test_catalogue_is_valid() -> None:
    names = {m["name"] for m in stage.TREE_MODELS}
    assert inst.check_catalogue(_json("catalogue.json"), names) == []


def test_catalogue_check_reports_problems() -> None:
    cat = {
        "models": {
            "nope": {"genus": "Acer"},
            "oak_medium": {
                "genus": "Quercus",
                "family": "Fagaceae",
                "form": "round_broadleaf",
                "size": "huge",
                "source": "ez-tree",
                "licence": "CC-BY-NC-4.0",
                "added_in": "1.5.0",
                "status": "own",
                "season": ["leaf_on", "winter"],
            },
        }
    }
    problems = inst.check_catalogue(cat, {"oak_medium"})
    text = "\n".join(problems)
    assert "nope: not in models.json" in text
    assert "nope: family missing" in text
    assert "size 'huge'" in text
    assert "licence 'CC-BY-NC-4.0'" in text
    assert "season ['winter']" in text


@pytest.mark.parametrize(
    ("triangles", "size", "want"),
    [
        (17_999, "large", "ok"),
        (18_000, "large", "warn"),
        (20_001, "large", "over"),
        (12_000, "small", "warn"),
        (8_001, "palm", "over"),
        (700, "mid", "warn"),
        (100, "mid", "ok"),
    ],
)
def test_budget_status(triangles: int, size: str, want: str) -> None:
    assert inst.budget_status(triangles, size) == want


def test_generated_models_are_cc_by() -> None:
    """Library 1.5.0 (ADR 0111; the owner on hub #47): models made here are CC BY 4.0."""
    assert inst.MODEL_LICENCE.startswith("CC-BY-4.0")
    for name, make in sorted(inst.GENERATED_MODELS.items()):
        assert make().licence == inst.MODEL_LICENCE, name
