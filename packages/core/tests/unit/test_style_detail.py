# SPDX-License-Identifier: AGPL-3.0-or-later
"""``--detail``: the detailed preset's street detail on another style (row 64)."""

from __future__ import annotations

import json
from pathlib import Path

from three_dgeo_tiles import style

STYLES = Path(style.default_style_path()).parent


def _doc(name: str) -> dict:
    return json.loads((STYLES / f"{name}.json").read_text(encoding="utf-8"))


def test_default_with_detail_is_the_preset() -> None:
    got = style.with_detail(_doc("default"))
    preset = _doc("detailed")
    for k in ("id", "description"):
        got.pop(k), preset.pop(k)
    assert got == preset


def test_a_regional_style_keeps_its_own_values() -> None:
    sonoran = _doc("sonoran")
    got = style.with_detail(sonoran)
    assert got["id"] == "sonoran-detailed"
    # its own barriers, trees and ground colours stay exactly as they were
    for k in ("barrier", "tree", "building"):
        if k in sonoran:
            for key, value in sonoran[k].items():
                assert got[k][key] == value, (k, key)
    assert got["ground"]["materials"] == sonoran["ground"]["materials"]
    # and it gains the street detail it lacked
    assert "furniture" in got and "kerb" in got["road"] and "waves" in got["water"]
    assert got["building"]["pack"] == _doc("detailed")["building"]["pack"]


def test_every_shipped_style_validates_with_detail() -> None:
    for p in sorted(STYLES.glob("*.json")):
        if p.name == "schema.json":
            continue
        loaded = style.load_style(p, detail=True)
        assert loaded.doc["id"].endswith("detailed"), p.name


def test_detail_on_the_preset_changes_nothing() -> None:
    assert (
        style.load_style(Path("detailed"), detail=True).doc
        == style.load_style(Path("detailed")).doc
    )
