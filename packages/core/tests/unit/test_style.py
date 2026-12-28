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
    assert s.ref == "default@1.17.0"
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

    out = tone_rgba((160, 110, 80, 255), {"lightness": 0.72, "saturation": 1.2})
    assert out[3] == 255
    _, l0, s0 = colorsys.rgb_to_hls(160 / 255, 110 / 255, 80 / 255)
    _, l1, s1 = colorsys.rgb_to_hls(*(v / 255 for v in out[:3]))
    assert l1 == pytest.approx(l0 * 0.72, abs=0.005)
    assert s1 == pytest.approx(min(s0 * 1.2, 1.0), abs=0.01)
    assert tone_rgba((10, 20, 30, 255), {}) == (10, 20, 30, 255)


def _chroma(rgb: tuple[int, ...]) -> int:
    return max(rgb[:3]) - min(rgb[:3])


@pytest.mark.parametrize(
    "rgba",
    [(245, 242, 234, 255), (249, 249, 247, 255), (253, 253, 251, 255), (251, 180, 155, 255)],
)
def test_tone_rgba_never_adds_chroma_to_light_roofs(rgba: tuple[int, ...]) -> None:
    """Hub #32: a white roof (North City, ortho median 245/242/234) toned khaki #bfa560.
    The toned chroma stays within the measured chroma x saturation (+1 for rounding)."""
    from three_dgeo_tiles.style import tone_rgba

    tone = {"lightness": 0.6, "saturation": 1.2}
    out = tone_rgba(rgba, tone)
    assert _chroma(out) <= _chroma(rgba) * 1.2 + 1
    assert sum(out[:3]) < sum(rgba[:3])  # still darkened


def test_tone_rgba_white_roof_reads_grey_not_yellow() -> None:
    from three_dgeo_tiles.style import tone_rgba

    out = tone_rgba((245, 242, 234, 255), {"lightness": 0.6, "saturation": 1.2})
    assert out[:3] == (150, 147, 137)  # was (191, 165, 96), #bfa560


@pytest.mark.parametrize("rgb", [(160, 110, 80), (120, 60, 40), (90, 95, 100), (180, 150, 70)])
def test_tone_rgba_dark_and_mid_roofs_unchanged_by_the_cap(rgb: tuple[int, int, int]) -> None:
    """Below HLS lightness 1 / (1 + 0.6) the cap never binds: plain lightness/saturation."""
    import colorsys

    from three_dgeo_tiles.style import tone_rgba

    h, l0, s0 = colorsys.rgb_to_hls(*(v / 255 for v in rgb))
    assert l0 < 1 / 1.6
    want = colorsys.hls_to_rgb(h, l0 * 0.6, min(s0 * 1.2, 1.0))
    assert tone_rgba((*rgb, 255), {"lightness": 0.6, "saturation": 1.2})[:3] == tuple(
        round(v * 255) for v in want
    )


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


def _rule(**over: Any) -> dict[str, Any]:
    rule: dict[str, Any] = {
        "id": "adobe",
        "when": {"context": ["compact_lowrise"], "facade_group": ["residential"]},
        "building": {"facade_palette": {"residential": [{"colour": "#b9805c", "weight": 1}]}},
    }
    rule.update(over)
    return rule


def test_context_rules_select_and_merge(tmp_path: Path) -> None:
    """ADR 0072: the first rule matching the context label and facade group replaces its
    keys of the building section; other keys and other buildings keep the base."""
    doc = _doc()
    doc["context_rules"] = [
        _rule(),
        {"id": "any-lowrise", "when": {"context": ["compact_lowrise", "open_lowrise"]},
         "building": {"roof_tone": {"lightness": 0.5, "saturation": 1.0}}},
    ]  # fmt: skip
    style = load_style(_write(tmp_path, doc))
    sec, rule = style.building_section("compact_lowrise", "residential")
    assert rule == "adobe"
    assert sec["facade_palette"]["residential"] == [{"colour": "#b9805c", "weight": 1}]
    assert sec["facade_palette"]["other"] == doc["building"]["facade_palette"]["other"]
    assert sec["roof_fallback_palette"] == doc["building"]["roof_fallback_palette"]
    assert style.building_section("compact_lowrise", "commercial")[1] == "any-lowrise"
    assert style.building_section("open_lowrise", "residential")[1] == "any-lowrise"
    base, none = style.building_section("woodland", "residential")
    assert none is None and base == doc["building"]
    assert style.building_section(None, "residential")[1] is None


def test_appearance_records_context_and_rule(tmp_path: Path) -> None:
    doc = _doc()
    doc["context_rules"] = [_rule()]
    style = load_style(_write(tmp_path, doc))
    rgba = (100, 100, 100, 255)
    _, _, ch = appearance(style, "bldg:x", "residential", rgba, True, "compact_lowrise")
    assert ch["context"] == "compact_lowrise" and ch["context_rule"] == "adobe"
    assert ch["facade_palette_colour"] == "#b9805c"
    # no rule: the same draws as without context, so styles without rules are unchanged
    plain = appearance(load_style(), "bldg:x", "residential", rgba, True)
    ctx = appearance(load_style(), "bldg:x", "residential", rgba, True, "open_lowrise")
    assert plain[0] == ctx[0] and ctx[2]["context"] == "open_lowrise"
    assert "context_rule" not in ctx[2]


@pytest.mark.parametrize(
    ("rule", "match"),
    [
        (_rule(building={"facade_palette": {"residential": [{"colour": "#123456", "weight": 0}]}}),
         "weights must not all be zero"),
        (_rule(when={"context": ["desert"]}), "context_rules"),
        (_rule(building={"facade_texture": {}}), "context_rules"),
    ],
)  # fmt: skip
def test_context_rules_are_validated(tmp_path: Path, rule: dict[str, Any], match: str) -> None:
    doc = _doc()
    doc["context_rules"] = [rule]
    with pytest.raises(StyleError, match=match):
        load_style(_write(tmp_path, doc))


def test_context_rule_ids_are_unique(tmp_path: Path) -> None:
    doc = _doc()
    doc["context_rules"] = [_rule(), _rule()]
    with pytest.raises(StyleError, match="unique"):
        load_style(_write(tmp_path, doc))


def test_schema_context_enum_matches_labels() -> None:
    from three_dgeo_tiles.context.labels import LABELS

    schema = json.loads((default_style_path().parent / "schema.json").read_text("utf-8"))
    items = schema["properties"]["context_rules"]["items"]
    enum = items["properties"]["when"]["properties"]["context"]["items"]["enum"]
    assert set(enum) == {*LABELS, "unknown"}


def _tree_rule(**over: Any) -> dict[str, Any]:
    rule: dict[str, Any] = {
        "id": "belts",
        "when": {"vegetation_context": ["shelterbelt"]},
        "tree": {"archetype_weights": {"inf": {"conifer": 1.0}}},
    }
    rule.update(over)
    return rule


def test_tree_context_rules_select_and_merge(tmp_path: Path) -> None:
    """ADR 0074: the first tree rule matching the vegetation context and label replaces
    the archetype weights whole and crown palettes per archetype."""
    doc = _doc()
    base = doc["tree"]
    base["crown_palette_by_archetype"] = {
        "conifer": [{"colour": "#223322", "weight": 1}],
        "round_broadleaf": [{"colour": "#558855", "weight": 1}],
    }
    doc["tree"]["context_rules"] = [
        _tree_rule(
            id="farm-belts",
            when={"vegetation_context": ["shelterbelt"], "context": ["agricultural"]},
            tree={
                "archetype_weights": {"inf": {"conifer": 1.0}},
                "crown_palette_by_archetype": {"conifer": [{"colour": "#112211", "weight": 1}]},
            },
        ),
        _tree_rule(id="other-belts"),
    ]
    style = load_style(_write(tmp_path, doc))
    sec, rule = style.tree_section("shelterbelt", "agricultural")
    assert rule == "farm-belts"
    assert sec["archetype_weights"] == {"inf": {"conifer": 1.0}}  # bands replaced whole
    assert sec["crown_palette_by_archetype"]["conifer"][0]["colour"] == "#112211"
    assert sec["crown_palette_by_archetype"]["round_broadleaf"][0]["colour"] == "#558855"
    assert sec["trunk_colour"] == base["trunk_colour"] and "context_rules" not in sec
    assert style.tree_section("shelterbelt", "sparse_built")[1] == "other-belts"
    sec, rule = style.tree_section("garden", "open_lowrise")
    assert rule is None and sec is style.doc["tree"]
    assert style.tree_section(None, None)[1] is None


@pytest.mark.parametrize(
    ("tree", "match"),
    [
        ({"archetype_weights": {"10": {"conifer": 1.0}}}, "'inf' band"),
        ({"archetype_weights": {"inf": {"conifer": 0.0}}}, "inf: weights must not all be zero"),
        ({"trunk_colour": "#000000"}, "Additional properties"),
        ({"crown_palette": [{"colour": "#000000", "weight": 0}]}, "crown_palette: weights must"),
    ],
)
def test_tree_context_rules_are_validated(tmp_path: Path, tree: dict[str, Any], match: str) -> None:
    doc = _doc()
    doc["tree"]["context_rules"] = [_tree_rule(tree=tree)]
    with pytest.raises(StyleError, match=match):
        load_style(_write(tmp_path, doc))


def test_tree_context_rule_ids_are_unique(tmp_path: Path) -> None:
    doc = _doc()
    doc["tree"]["context_rules"] = [_tree_rule(), _tree_rule()]
    with pytest.raises(StyleError, match="unique"):
        load_style(_write(tmp_path, doc))


def test_schema_vegetation_context_enum_matches_contexts() -> None:
    from three_dgeo_tiles.vegetation.contexts import CONTEXTS

    schema = json.loads((default_style_path().parent / "schema.json").read_text("utf-8"))
    tree = schema["properties"]["tree"]["properties"]["context_rules"]["items"]["properties"]
    assert tree["when"]["properties"]["vegetation_context"]["items"]["enum"] == list(CONTEXTS)
    ctx = tree["when"]["properties"]["context"]["items"]["enum"]
    top = schema["properties"]["context_rules"]["items"]["properties"]["when"]["properties"]
    assert ctx == top["context"]["items"]["enum"]


def test_canterbury_shelterbelts_are_conifers() -> None:
    style = load_style(default_style_path().parent / "canterbury.json")
    sec, rule = style.tree_section("shelterbelt", "agricultural")
    assert rule == "shelterbelt-conifers"
    assert set(sec["archetype_weights"]["inf"]) == {"conifer", "columnar"}
    assert style.tree_section("garden", "open_lowrise")[1] is None


def test_facade_group_from_archetype_is_opt_in(tmp_path: Path) -> None:
    """ADR 0077: without the option the group is the mapped class's; with it, buildings
    without a group take the archetype's, above min_confidence, and record it."""
    shop = ("commercial_midrise", 0.95, "register")
    plain = load_style()
    assert plain.facade_group("other", shop) == "other"
    doc = _doc()
    doc["building"]["facade_group_from_archetype"] = {
        "map": {"commercial_midrise": "commercial", "detached_house": "residential"},
        "min_confidence": 0.5,
    }
    style = load_style(_write(tmp_path, doc))
    assert style.facade_group("other", shop) == "commercial"
    assert style.facade_group("industrial", shop) == "industrial"  # a mapped class wins
    assert style.facade_group("other", ("detached_house", 0.2, "none")) == "other"  # too weak
    assert style.facade_group("other", ("civic", 0.9, "class")) == "other"  # not mapped
    assert style.facade_group("other", None) == "other"
    _, _, choices = appearance(style, "bldg:x:1", "other", (90, 90, 90, 255), True, None, shop)
    assert choices["facade_group"] == "commercial"


def test_facade_group_from_archetype_is_validated(tmp_path: Path) -> None:
    doc = _doc()
    doc["building"]["facade_group_from_archetype"] = {"map": {"castle": "commercial"}}
    with pytest.raises(StyleError):
        load_style(_write(tmp_path, doc))
    doc["building"]["facade_group_from_archetype"] = {"map": {"tower": "offices"}}
    with pytest.raises(StyleError):
        load_style(_write(tmp_path, doc))


def test_regional_styles_take_the_facade_group_from_the_archetype() -> None:
    for name in ("switzerland.json", "canterbury.json"):
        style = load_style(default_style_path().parent / name)
        assert style.facade_group("other", ("tower", 0.95, "register")) == "commercial"


def test_a_section_hash_moves_with_the_profiles_id_version_and_seed() -> None:
    """Stages that hash only their sections still draw from Style.seed, which uses the
    profile's ref and global_seed: a version bump must change their fingerprint."""
    from three_dgeo_tiles.style import Style

    base = {"id": "s", "version": "1.0.0", "global_seed": 1, "groundcover": {"a": 1}, "x": 0}
    h = Style(base, "t").section_sha256(("groundcover",))
    assert Style({**base, "x": 1}, "t").section_sha256(("groundcover",)) == h
    for k, v in (("version", "1.0.1"), ("global_seed", 2), ("id", "t")):
        assert Style({**base, k: v}, "t").section_sha256(("groundcover",)) != h


def test_an_unseeded_section_hash_ignores_the_version() -> None:
    """The terrain (``style_seeded = False``) keeps its mesh across a style version bump."""
    from three_dgeo_tiles.style import Style
    from three_dgeo_tiles.terrain.stage import TerrainStage

    base = {"id": "s", "version": "1.0.0", "global_seed": 1, "ground": {"seed": 3}}
    h = Style(base, "t").section_sha256(("ground",), seeded=False)
    assert Style({**base, "version": "1.0.1"}, "t").section_sha256(("ground",), seeded=False) == h
    assert TerrainStage.style_seeded is False
