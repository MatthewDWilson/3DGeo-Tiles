# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR 0150 part 2: a tree's model name, version and digest, and the manifest's list."""

from __future__ import annotations

import json

from three_dgeo_tiles.gltf.metadata import FEATURE_COLUMNS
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
    a, b = sorted(lock)[:2]
    got = models_manifest([b, a, b])
    assert [m["name"] for m in got] == [a, b]
    assert got[0] == {
        "name": a,
        "version": lock[a]["version"],
        "sha256": lock[a]["model_sha256"],
        "licence": lock[a]["licence"],
        "credit": lock[a]["credit"],
    }


def test_the_four_fields_are_in_the_tables_and_the_stage_rows() -> None:
    for name in ("species_source", *vs.MODEL_FIELDS):
        assert FEATURE_COLUMNS[name] == "STRING"
        assert name in vs.PROPERTY_KEYS
