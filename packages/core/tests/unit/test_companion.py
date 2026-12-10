"""Companion field dictionary (plan §5.6)."""

from __future__ import annotations

from three_dgeo_tiles.companion import FIELDS, fields_markdown, undocumented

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
