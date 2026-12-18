# SPDX-License-Identifier: AGPL-3.0-or-later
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
    tone_rgba,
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
    assert s.ref == "default@1.16.0"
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
            lambda d: d["tree"]["archetype_weights"]["6"].__setitem__("baobab", 1.0),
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
    # The measured colour is kept, toned darker (issue #31: ortho roofs read pale).
    tone = s.section("building")["roof_tone"]
    assert roof == tone_rgba((10, 20, 30, 255), tone) and "roof_fallback_colour" not in choices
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


def test_tone_rgba_darkens_and_saturates() -> None:
    """Issue #31: measured roof colours are darkened (HLS lightness x 0.72)."""
    import colorsys

    from three_dgeo_tiles.style import tone_rgba

    out = tone_rgba((200, 150, 120, 255), {"lightness": 0.72, "saturation": 1.2})
    assert out[3] == 255
    _, l0, s0 = colorsys.rgb_to_hls(200 / 255, 150 / 255, 120 / 255)
    _, l1, s1 = colorsys.rgb_to_hls(*(v / 255 for v in out[:3]))
    assert l1 == pytest.approx(l0 * 0.72, abs=0.005)
    assert s1 == pytest.approx(min(s0 * 1.2, 1.0), abs=0.01)
    assert tone_rgba((10, 20, 30, 255), {}) == (10, 20, 30, 255)


def test_default_style_feedback_palettes() -> None:
    """Issue #31: white and dark grey lead the residential palette; conifers are darker
    than round broadleaf crowns; residential windows are 50% wider than in 1.9.0."""
    import colorsys

    s = load_style()
    res = s.section("building")["facade_palette"]["residential"]
    top = [c["colour"] for c in sorted(res, key=lambda c: -c["weight"])[:2]]
    assert top == ["#e4e0d5", "#3b3d40"]

    def mean_l(pal: list[dict[str, object]]) -> float:
        ls = [
            colorsys.rgb_to_hls(*(int(str(c["colour"])[i : i + 2], 16) / 255 for i in (1, 3, 5)))[1]
            for c in pal
        ]
        return sum(ls) / len(ls)

    by = s.section("tree")["crown_palette_by_archetype"]
    assert mean_l(by["conifer"]) < mean_l(by["columnar"]) < mean_l(by["round_broadleaf"])
    assert s.section("building")["facade_texture"]["window"] == pytest.approx(0.38 * 1.5)


def test_regional_scopes_name_their_country() -> None:
    """The scope check compares the region's bare country code (``US``, ``CH``), so a
    regional profile must list it, not only a subdivision (``US-AZ``)."""
    styles = Path(__file__).resolve().parents[4] / "styles"
    for path in sorted(styles.glob("*.json")):
        if path.name == "schema.json":
            continue
        scope = json.loads(path.read_text(encoding="utf-8"))["scope"]
        if scope != "global":
            assert any(len(s) == 2 for s in scope), path.name
