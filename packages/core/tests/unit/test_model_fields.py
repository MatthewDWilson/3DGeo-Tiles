# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR 0150 part 2: a tree's model name, version and digest, and the manifest's list."""

from __future__ import annotations

import json
from pathlib import Path

from three_dgeo_tiles.gltf.metadata import FEATURE_COLUMNS
from three_dgeo_tiles.gltf.reader import read_property_table
from three_dgeo_tiles.vegetation import flora
from three_dgeo_tiles.vegetation import stage as vs
from three_dgeo_tiles.vegetation.model_fields import (
    CATALOGUE_PATH,
    model_record,
    models_manifest,
)


def test_a_released_model_takes_the_locks_version_and_digest() -> None:
    lock = flora.read_lock()["models"]
    name = sorted(lock)[0]
    assert model_record(name) == {
        "model_name": name,
        "model_version": lock[name]["version"],
        "model_sha256": lock[name]["model_sha256"],
    }


def test_a_model_not_yet_released_has_its_catalogue_version_and_no_digest() -> None:
    lock = flora.read_lock()["models"]
    cat = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["models"]
    unreleased = sorted(set(cat) - set(lock))
    if unreleased:
        name = unreleased[0]
        assert model_record(name) == {
            "model_name": name,
            "model_version": cat[name]["version"],
            "model_sha256": "",
        }
    assert model_record("no_such_model") == {
        "model_name": "no_such_model",
        "model_version": "",
        "model_sha256": "",
    }


def test_the_manifest_lists_each_model_once_sorted_with_licence_and_credit() -> None:
    lock = flora.read_lock()["models"]
    cat = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))["models"]
    a, b = sorted(lock)[:2]
    got = models_manifest([b, a, b])
    assert [m["name"] for m in got] == [a, b]
    assert got[0] == {
        "name": a,
        "scientific_name": cat[a].get("scientific_name") or "",
        "version": lock[a]["version"],
        "sha256": lock[a]["model_sha256"],
        "licence": lock[a]["licence"],
        "credit": lock[a]["credit"],
    }


def test_the_tile_tables_carry_name_and_version_but_not_the_digest() -> None:
    for name in ("species_source", "model_name", "model_version"):
        assert FEATURE_COLUMNS[name] == "STRING"
        assert name in vs.PROPERTY_KEYS
    assert "model_sha256" not in FEATURE_COLUMNS and "model_sha256" not in vs.PROPERTY_KEYS


def test_every_name_and_version_in_the_tiles_is_once_in_the_manifest(tmp_path: Path) -> None:
    """The tiles carry no digest, so the manifest's list must map each (name, version)
    pair the tiles use to exactly one entry (ADR 0150 note)."""
    import numpy as np

    from three_dgeo_tiles.vegetation import instancing as inst

    lock = flora.read_lock()["models"]
    names = sorted(lock)[:3]
    lib = inst.write_library([inst.cabbage_tree()], tmp_path / "assets", "9.9.9")
    pl = [
        inst.Placement("cabbage_tree", (float(k), 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k)
        for k in range(6)
    ]
    rows = [
        {"feature_id": f"tree:t:{k}", "feature_type": "tree", **_tile_fields(names[k % 3])}
        for k in range(6)
    ]
    inst.instanced_glb(tmp_path / "t.glb", pl, rows, lib, library_uri="../assets/")
    table = read_property_table(tmp_path / "t.glb")
    assert "model_sha256" not in table
    pairs = set(zip(table["model_name"], table["model_version"], strict=True))
    listed = [(m["name"], m["version"]) for m in models_manifest(table["model_name"])]
    assert len(listed) == len(set(listed)) and set(listed) == pairs
    assert np.all([m["sha256"] == lock[m["name"]]["model_sha256"] for m in models_manifest(names)])


def _tile_fields(name: str) -> dict[str, str]:
    rec = model_record(name)
    return {k: rec[k] for k in ("model_name", "model_version")}
