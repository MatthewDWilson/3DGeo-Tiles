# SPDX-License-Identifier: AGPL-3.0-or-later
"""Companion field dictionary (plan §5.6)."""

from __future__ import annotations

import json
from pathlib import Path

from three_dgeo_tiles.companion import FIELDS, _grid_id, _tile_id, fields_markdown, undocumented

#: §5.6 names every one of these explicitly.
PLAN_COLUMNS = {
    "geometry",
    "tile_ids",
    "ground_elev_m",
    "roof_elev_max_m",
    "vertical_datum",
    "source_release",
    "source_properties",
    "licence_refs",
    "reconstruction_params",
    "algorithm_version",
    "style_seed",
    "style_choices",
    "fallback_reason",
}


def test_dictionary_covers_plan_columns() -> None:
    assert set(FIELDS) >= PLAN_COLUMNS
    assert any(c.startswith("confidence_") for c in FIELDS)


def test_markdown_lists_every_field_once() -> None:
    md = fields_markdown()
    for name in FIELDS:
        assert md.count(f"| `{name}` |") == 1, name


def test_undocumented() -> None:
    assert undocumented(["feature_id", "zzz_new", "geometry"]) == ["zzz_new"]


def test_tile_ids_follow_the_product_grid(tmp_path: Path) -> None:
    """Tile IDs take the grid ID from the manifest (``ch-lv95-q`` in Zurich, ADR 0040)."""
    glb = tmp_path / "layers" / "terrain" / "tiles" / "3" / "10482_4871.glb"
    assert _tile_id(tmp_path, glb) == "nztm-q/3/10482/4871"
    assert _grid_id(tmp_path) == "nztm-q"  # no manifest: the NZ grid
    (tmp_path / "manifest.json").write_text(json.dumps({"grid": {"id": "ch-lv95-q"}}))
    assert _tile_id(tmp_path, glb, _grid_id(tmp_path)) == "ch-lv95-q/3/10482/4871"
