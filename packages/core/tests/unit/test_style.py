"""Style profile (plan §5.10, §7 M9): schema and rule validation, seeds, choices."""

from __future__ import annotations

import copy
import json
from collections import Counter
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.buildings.stage import appearance, facade_group
from three_dgeo_tiles.style import (
    StyleError,
    default_style_path,
    load_style,
    pick_colour,
    pick_weighted,
)
from three_dgeo_tiles.surfaces import hex_rgba


def _doc() -> dict[str, Any]:
    doc: dict[str, Any] = json.loads(default_style_path().read_text(encoding="utf-8"))
    return doc


def _write(tmp_path: Path, doc: dict[str, Any]) -> Path:
    (tmp_path / "schema.json").write_text(
        (default_style_path().parent / "schema.json").read_text(encoding="utf-8")
    )
    p = tmp_path / "style.json"
    p.write_text(json.dumps(doc))
    return p


def test_default_profile_is_valid_generic_and_global() -> None:
    s = load_style()
    assert s.ref == "default@1.8.0"
    assert s.doc["scope"] == "global" and s.doc["provisional"] is False
    assert len(s.sha256) == 64


@pytest.mark.parametrize(
    ("mutate", "message"),
    [
        (lambda d: d["water"].__setitem__("colour", "#12345"), "water/colour"),
        (lambda d: d["water"].__setitem__("alpha", 1.5), "water/alpha"),
        (lambda d: d["building"].pop("facade_palette"), "facade_palette"),
        (lambda d: d.__setitem__("extra", 1), "Additional properties"),
        (
            lambda d: [p.__setitem__("weight", 0) for p in d["tree"]["crown_palette"]],
            "tree.crown_palette: weights must not all be zero",
        ),
        (lambda d: d["tree"]["archetype_weights"].pop("inf"), "needs an 'inf' band"),
        (
            lambda d: d["tree"]["archetype_weights"]["6"].__setitem__("palm", 1.0),
            "archetype_weights",
        ),
    ],
)
def test_invalid_profiles_are_rejected(tmp_path: Path, mutate: Any, message: str) -> None:
    doc = copy.deepcopy(_doc())
    mutate(doc)
    with pytest.raises(StyleError, match=message):
        load_style(_write(tmp_path, doc))


def test_scope_is_advisory(tmp_path: Path) -> None:
    doc = copy.deepcopy(_doc())
    doc["scope"] = ["AU"]
    s = load_style(_write(tmp_path, doc), country="NZ")  # warns, never blocks
    assert s.doc["scope"] == ["AU"]


def test_seeds_reproduce_choices_and_depend_on_profile(tmp_path: Path) -> None:
    s = load_style()
    pal = s.section("tree")["crown_palette"]
    ids = [f"tree:x:{i}.0_0.0" for i in range(200)]
    a = [pick_colour(s.rng(f), pal) for f in ids]
    b = [pick_colour(load_style().rng(f), pal) for f in ids]
    assert a == b
    doc = copy.deepcopy(_doc())
    doc["global_seed"] = 1
    other = load_style(_write(tmp_path, doc))
    assert other.sha256 != s.sha256
    assert [pick_colour(other.rng(f), pal) for f in ids] != a


def test_weighted_choice_follows_weights() -> None:
    s = load_style()
    counts = Counter(
        pick_weighted(s.rng(f"f{i}"), {"a": 3.0, "b": 1.0, "c": 0.0}) for i in range(4000)
    )
    assert counts["c"] == 0
    assert 0.70 < counts["a"] / 4000 < 0.80


def test_building_appearance_is_measured_first() -> None:
    """§5.10: an observed roof colour is kept; only unobserved roofs get a fallback."""
    s = load_style()
    facade, roof, choices = appearance(s, "bldg:x", "residential", (10, 20, 30, 255), True)
    assert roof == (10, 20, 30, 255) and "roof_fallback_colour" not in choices
    palette = {p["colour"] for p in s.section("building")["facade_palette"]["residential"]}
    # Issue #31: the palette colour is jittered per building; both are recorded.
    assert choices["facade_palette_colour"] in palette and facade[3] == 255
    assert hex_rgba(choices["facade_colour"]) == facade
    _, roof2, choices2 = appearance(s, "bldg:x", "residential", (10, 20, 30, 255), False)
    fallbacks = {p["colour"] for p in s.section("building")["roof_fallback_palette"]}
    assert choices2["roof_fallback_colour"] in fallbacks and roof2 != (10, 20, 30, 255)
    assert appearance(s, "bldg:x", "residential", (0, 0, 0, 255), False) == appearance(
        s, "bldg:x", "residential", (0, 0, 0, 255), False
    )


def test_facade_groups() -> None:
    assert facade_group("residential", None) == "residential"
    assert facade_group(None, "retail") == "commercial"
    assert facade_group("education", "school") == "other"
    assert facade_group(None, None) == "other"
