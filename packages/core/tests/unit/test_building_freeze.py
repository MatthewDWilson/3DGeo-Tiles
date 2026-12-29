# SPDX-License-Identifier: AGPL-3.0-or-later
"""The building style freeze record (v1.0 plan) matches the library."""

from __future__ import annotations

import csv
import importlib.util
import io
from pathlib import Path

REPO = Path(__file__).resolve().parents[4]
RECORD = REPO / "docs" / "reference" / "building-styles" / "freeze" / "packs.csv"


def _module():  # type: ignore[no-untyped-def]
    path = REPO / "scripts" / "catalogue" / "building_freeze.py"
    spec = importlib.util.spec_from_file_location("building_freeze", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_freeze_record_is_up_to_date() -> None:
    """Changing a pack means regenerating the record in the same change."""
    assert RECORD.read_text(encoding="utf-8") == _module().render(), (
        "run: pixi run python scripts/catalogue/building_freeze.py"
    )


def test_freeze_record_covers_every_pack_once() -> None:
    rows = list(csv.DictReader(io.StringIO(RECORD.read_text(encoding="utf-8"))))
    packs = sorted(
        p.stem
        for p in (REPO / "packages/core/src/three_dgeo_tiles/buildings/library/packs").glob(
            "*.json"
        )
    )
    assert sorted(r["pack"] for r in rows) == packs
    for r in rows:
        for note in filter(None, r["photo_check"].split(";")):
            assert (REPO / "docs/reference/building-styles/photos" / note).is_file(), note
