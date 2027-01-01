# SPDX-License-Identifier: AGPL-3.0-or-later
"""Building style packs in a style (ADR 0115 step 2): ``building.pack``, the look list,
the hook in ``appearance()``, the measured-first roof order, the fingerprint, and the
pinned byte-identity of styles without a pack."""

from __future__ import annotations

import copy
import hashlib
import json
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pytest

from three_dgeo_tiles import style as style_mod
from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import door as door_mod
from three_dgeo_tiles.buildings import packs
from three_dgeo_tiles.buildings import stage as stage_mod
from three_dgeo_tiles.buildings.door import DOOR_VERSION
from three_dgeo_tiles.buildings.parapet import MAX_TRIANGLES as PARAPET_MAX_TRIANGLES
from three_dgeo_tiles.buildings.parapet import PARAPET_VERSION
from three_dgeo_tiles.buildings.stage import (
    ROOF_NORMAL_PX,
    TEMPLATE_MAX_OVERHANG,
    TEMPLATE_VERSION,
    BuildingsStage,
    appearance,
)
from three_dgeo_tiles.buildings.templates import MIN_RECTANGULARITY
from three_dgeo_tiles.buildings.walls import WALLS_VERSION
from three_dgeo_tiles.style import (
    PACK_MIN_CONFIDENCE,
    PRESETS,
    Style,
    StyleError,
    default_style_path,
    jitter_colour,
    load_style,
    pick_colour,
    tone_rgba,
)
from three_dgeo_tiles.surfaces import hex_rgba

STYLES = default_style_path().parent

# ------------------------------------------------------------ the pinned style (no pack)

#: A fixed building section, so the pins below move only when appearance() does.
PIN_BUILDING: dict[str, Any] = {
    "facade_palette": {
        "residential": [
            {"colour": "#e8e2d4", "weight": 0.5},
            {"colour": "#c9b79c", "weight": 0.3},
            {"colour": "#8a9a8c", "weight": 0.2},
        ],
        "commercial": [{"colour": "#d8d8d4", "weight": 0.6}, {"colour": "#9aa3ab", "weight": 0.4}],
        "industrial": [{"colour": "#b8bcbf", "weight": 1.0}],
        "other": [{"colour": "#d6d0c4", "weight": 0.7}, {"colour": "#a49b8c", "weight": 0.3}],
    },
    "facade_group_from_archetype": {
        "map": {"detached_house": "residential", "shop_office_lowrise": "commercial"},
        "min_confidence": 0.5,
    },
    "roof_fallback_palette": [
        {"colour": "#5a5f61", "weight": 0.6},
        {"colour": "#7a3b2e", "weight": 0.4},
    ],
    "facade_jitter": {"lightness": 0.08, "saturation": 0.06, "hue_deg": 10},
    "door": {
        "width_m": 1.0,
        "height_m": 2.1,
        "offset_m": 0.05,
        "street_reach_m": 40.0,
        "palette": [{"colour": "#2f3133", "weight": 0.5}, {"colour": "#6b4a32", "weight": 0.5}],
    },
    "roof_tone": {"lightness": 0.6, "saturation": 1.2},
    "roof_roughness": 0.8,
    "facade_roughness": 0.85,
    "facade_texture": {
        "seed": 0,
        "bay_m": 3.0,
        "storey_m": 3.0,
        "window": 0.57,
        "contrast": 0.5,
        "variants": [
            {"weight": 0.5},
            {"weight": 0.3, "bay_m": 3.6},
            {"weight": 0.2, "window": 0.42},
        ],
    },
}
PIN_RULES = [
    {
        "id": "sheds",
        "when": {"archetype": ["industrial_shed"]},
        "building": {"facade_palette": {"other": [{"colour": "#7d8285", "weight": 1}]}},
    }
]
HOUSE = ("detached_house", 0.9, "land_use")
SHED = ("industrial_shed", 0.8, "class")
#: (feature id, group, roof rgba, roof observed, context, archetype): the branches of
#: appearance(): observed and fallback roofs, context, a context rule, ADR 0077 groups.
PIN_CASES: list[tuple[str, str, tuple[int, ...], bool, str | None, Any]] = [
    ("bldg:pin:1", "residential", (120, 60, 50, 255), True, None, None),
    ("bldg:pin:2", "residential", (120, 60, 50, 255), False, "open_lowrise", HOUSE),
    ("bldg:pin:3", "other", (90, 90, 90, 255), False, "compact_lowrise", HOUSE),
    ("bldg:pin:4", "other", (90, 90, 90, 255), True, None, ("shop_office_lowrise", 0.4, "size")),
    ("bldg:pin:5", "industrial", (200, 200, 200, 255), False, "large_lowrise", SHED),
    ("bldg:pin:6", "other", (40, 40, 40, 255), False, None, SHED),
    ("bldg:pin:7", "commercial", (60, 70, 80, 255), True, "compact_midrise",
     ("commercial_midrise", 0.95, "register")),
    ("bldg:pin:8", "other", (60, 70, 80, 255), False, None, ("unknown", 0.2, "none")),
]  # fmt: skip
#: sha256 of ``[[facade rgba], [roof rgba], style_choices JSON]`` for PIN_CASES (compact
#: JSON), computed with the code before ADR 0115 step 2 (0.152.0).
PINNED_SHA256 = "92cfb6c246555fa2a792bf64837cb92da1aa84e11df04909cd348def0d8ad17c"
#: The first two in full, so that a failure is readable.
PINNED_FIRST = [
    (
        (240, 236, 226, 255),
        (76, 33, 26, 255),
        {
            "door_colour": "#6b4a32",
            "facade_colour": "#f0ece2",
            "facade_group": "residential",
            "facade_palette_colour": "#e8e2d4",
            "facade_variant": 1,
        },
    ),
    (
        (226, 221, 197, 255),
        (122, 59, 46, 255),
        {
            "archetype": "detached_house",
            "archetype_confidence": 0.9,
            "archetype_evidence": "land_use",
            "context": "open_lowrise",
            "door_colour": "#2f3133",
            "facade_colour": "#e2ddc5",
            "facade_group": "residential",
            "facade_palette_colour": "#e8e2d4",
            "facade_variant": 1,
            "roof_fallback_colour": "#7a3b2e",
        },
    ),
]


def _pin_doc(**building: Any) -> dict[str, Any]:
    doc: dict[str, Any] = json.loads((STYLES / "default.json").read_text(encoding="utf-8"))
    doc.update(id="pin", version="1.0.0", global_seed=7, context_rules=copy.deepcopy(PIN_RULES))
    doc["building"] = {**copy.deepcopy(PIN_BUILDING), **building}
    return doc


def _write(tmp_path: Path, doc: dict[str, Any], name: str = "style.json") -> Path:
    (tmp_path / "schema.json").write_text((STYLES / "schema.json").read_text(encoding="utf-8"))
    p = tmp_path / name
    p.write_text(json.dumps(doc))
    return p


def _run(style: Style, case: tuple[Any, ...]) -> tuple[Any, ...]:
    fid, group, roof, observed, context, arch = case
    return appearance(style, fid, group, roof, observed, context, arch)


def test_style_without_a_pack_is_byte_identical(tmp_path: Path) -> None:
    """ADR 0115 section 6: without ``building.pack`` appearance() gives exactly what it
    gave before step 2 (pinned values from 0.152.0)."""
    style = load_style(_write(tmp_path, _pin_doc()))
    assert style.pack_id is None
    assert style.pack_looks(HOUSE, "other", None) == []
    got = []
    for case in PIN_CASES:
        f, r, ch = _run(style, case)
        got.append([list(f), list(r), json.dumps(ch, sort_keys=True)])
    for (f, r, ch), (pf, pr, pch) in zip(got, PINNED_FIRST, strict=False):
        assert (tuple(f), tuple(r), json.loads(ch)) == (pf, pr, pch)
    blob = json.dumps(got, separators=(",", ":")).encode()
    assert hashlib.sha256(blob).hexdigest() == PINNED_SHA256


def test_fingerprint_without_a_pack_is_unchanged() -> None:
    """Every shipped style (none names a pack): the buildings stage's extra fingerprint
    has nothing from the packs. It holds the roof-relief entry (ADR 0118) where the style
    has relief, and the door renderer's version where the style draws doors on a facade
    texture: the owner asked for doors clear of the windows in every product (hub #65,
    28 December 2026; ADR 0143 amendment). A facade texture also brings the version of its
    fit to the walls (ADR 0078 amendment: shared walls and thin storeys, V1-PLAN)."""
    stage = BuildingsStage()
    # ADR 0155: the detailed preset turns the street detail on, so it is left out
    for path in sorted(p for p in STYLES.glob("*.json") if p.stem not in PRESETS):
        if path.name == "schema.json":
            continue
        style = load_style(path)
        assert style.pack_id is None, path.name
        ctx = SimpleNamespace(style=style, config={"buildings": {}})
        extra = stage.extra_fingerprint(ctx) or {}  # type: ignore[arg-type]
        building = style.section("building")
        want = set()
        if (building.get("roof_texture") or {}).get("relief"):
            want |= {"roof_normal", "roof_normal_px"}
            assert extra["roof_normal_px"] == dict(ROOF_NORMAL_PX)
        if building.get("facade_texture"):
            want.add("walls")
            assert extra["walls"] == WALLS_VERSION
        if building.get("door") and building.get("facade_texture"):
            want.add("door")
            assert extra["door"] == DOOR_VERSION
        elif building.get("door"):
            # no facade texture: only the door's colour depends on the door code (#327)
            want.add("door_colour")
            assert extra["door_colour"] == door_mod.DOOR_COLOUR_VERSION
        assert set(extra) == want, path.name


def test_fingerprint_with_a_pack_carries_its_id_and_hash(tmp_path: Path) -> None:
    style = load_style(_write(tmp_path, _pin_doc(pack={"id": "nzl-canterbury"})))
    ctx = SimpleNamespace(style=style, config={"buildings": {}})
    extra = BuildingsStage().extra_fingerprint(ctx)  # type: ignore[arg-type]
    # ADR 0137, 0139: the parapet and balcony renderers enter only where the pack (or a
    # generic landmark look) has such a look; nzl-canterbury has balconies.
    assert style.pack_has_balcony
    assert extra.pop("balcony") == {
        "version": balcony_mod.BALCONY_VERSION,
        "max_triangles": balcony_mod.MAX_TRIANGLES,
        "fallback_shade": 0.72,
        "reach_m": 2.0,
        "overlap_m": 0.3,
    }
    assert style.pack_has_porch  # ADR 0143: likewise for porches
    assert extra.pop("porch") == {
        "version": "7",
        "reach_m": 6.5,
        "overlap_m": 0.3,
        "trim_default": 0.25,
    }
    assert extra == {
        "building_pack": {"id": "nzl-canterbury", "sha256": packs.pack_sha256("nzl-canterbury")},
        "building_templates": {  # ADR 0115 step 3
            "version": TEMPLATE_VERSION,
            "max_overhang": TEMPLATE_MAX_OVERHANG,
            "min_rectangularity": MIN_RECTANGULARITY,
        },
        # ADR 0148: a look's base band
        "plinth": {"version": "2", "max_triangles": 480, "default_lightness": -0.12},
        # ADR 0147: soffit and fascia under a template's overhang
        "eaves": {"version": "2", "fascia_m": 0.18, "trim_default": 0.25},
        # ADR 0137: the library's generic castle look (ADR 0136) has a parapet, and it
        # can apply under any pack
        "parapet": {"version": PARAPET_VERSION, "max_triangles": PARAPET_MAX_TRIANGLES},
        "gable": "7",  # ADR 0146: gable ends and cut wall tops, with a pack
        "look_of": "2",  # landmark looks found again for drawing (church windows)
        "look_windows": "1",  # ADR 0157: a landmark look's own windows as a texture
        "walls": WALLS_VERSION,  # ADR 0078: the fit and shared walls
        "door": DOOR_VERSION,  # the pinned style draws doors on a facade texture
    }
    other = load_style(_write(tmp_path, _pin_doc(pack={"id": "nzl-otago-southland"}), "b.json"))
    assert other.pack_sha256 != style.pack_sha256
    # the content hash, not the id alone: it is the lock entries of the files a build reads
    entries = packs.lock_entries()
    assert entries["packs/nzl-canterbury.json"] != entries["packs/nzl-otago-southland.json"]


# ------------------------------------------------------------------- a synthetic pack

PACK_ID = "tst-synthetic"


def _look(lid: str, weight: float, wall: list[str], roof: str, **extra: Any) -> dict[str, Any]:
    n = len(wall)
    return {
        "id": lid,
        "weight": weight,
        "wall": {
            "material": f"{lid}-wall",
            "palette": [{"colour": c, "weight": 1 / n} for c in wall],
        },
        "roof": {"materials": {"corrugated_metal": 1.0},
                 "fallback_palette": [{"colour": roof, "weight": 1.0}]},
        **extra,
    }  # fmt: skip


SYNTH_PACK: dict[str, Any] = {
    "id": PACK_ID,
    "looks": {
        "detached_house": [
            _look("villa", 0.6, ["#101010", "#202020"], "#a01010",
                  door={"palette": [{"colour": "#0000aa", "weight": 1.0}]}),
            _look("cottage", 0.4, ["#303030"], "#a02020",
                  when={"context": ["open_lowrise"]}),
        ],
        "residential": [_look("plain-house", 1.0, ["#404040"], "#a03030")],
        "industrial_shed": [
            _look("shed-a", 0.25, ["#505050"], "#a04040", when={"context": ["water"]}),
            _look("shed-b", 0.75, ["#606060"], "#a05050", when={"context": ["woodland"]}),
        ],
    },
}  # fmt: skip


SYNTH_SHA = "0" * 64


@pytest.fixture
def synth(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> SimpleNamespace:
    """The pinned style with and without the synthetic pack (inserted in the pack cache,
    so it needs no library file)."""
    from three_dgeo_tiles.buildings import packs

    real_ids, real_sha = packs.pack_ids, packs.pack_sha256
    monkeypatch.setattr(packs, "pack_ids", lambda *a: [*real_ids(*a), PACK_ID])
    monkeypatch.setattr(
        packs, "pack_sha256", lambda pid: SYNTH_SHA if pid == PACK_ID else real_sha(pid)
    )
    monkeypatch.setitem(style_mod._PACKS, (PACK_ID, SYNTH_SHA), SYNTH_PACK)
    return SimpleNamespace(
        plain=load_style(_write(tmp_path, _pin_doc(), "plain.json")),
        pack=load_style(_write(tmp_path, _pin_doc(pack={"id": PACK_ID}), "pack.json")),
        tmp=tmp_path,
    )


def _ids(looks: list[tuple[Any, float]]) -> list[tuple[str, float]]:
    return [(lk["id"], round(w, 9)) for lk, w in looks]


def test_look_list_by_archetype_then_group(synth: SimpleNamespace) -> None:
    """ADR 0115 section 3: the archetype's list when its confidence reaches the style's
    min_confidence (ADR 0077's, here 0.5); else the facade group's; else nothing."""
    s = synth.pack
    assert s.pack_min_confidence == 0.5
    house = ("detached_house", 0.9, "land_use")
    assert _ids(s.pack_looks(house, "residential", "open_lowrise")) == [
        ("villa", 0.6), ("cottage", 0.4)
    ]  # fmt: skip
    # below min_confidence: the facade group's list
    weak = ("detached_house", 0.4, "size")
    assert _ids(s.pack_looks(weak, "residential", "open_lowrise")) == [("plain-house", 1.0)]
    # exactly at min_confidence reaches it
    assert (
        _ids(s.pack_looks(("detached_house", 0.5, "x"), "residential", "open_lowrise"))[0][0]
        == "villa"
    )
    # an archetype the pack has no list for: the group's
    assert _ids(s.pack_looks(("tower", 0.95, "r"), "residential", None)) == [("plain-house", 1.0)]
    # no archetype list and no group list: nothing, the style's section applies
    assert s.pack_looks(("tower", 0.95, "r"), "commercial", None) == []
    assert s.pack_looks(None, "commercial", None) == []
    assert s.pack_looks(None, "residential", None)[0][0]["id"] == "plain-house"


def test_pack_min_confidence_without_the_adr_0077_option(
    synth: SimpleNamespace, tmp_path: Path
) -> None:
    doc = _pin_doc(pack={"id": PACK_ID})
    del doc["building"]["facade_group_from_archetype"]
    s = load_style(_write(tmp_path, doc, "nofga.json"))
    assert s.pack_min_confidence == PACK_MIN_CONFIDENCE == 0.5
    doc["building"]["facade_group_from_archetype"] = {"map": {"tower": "commercial"}}
    s0 = load_style(_write(tmp_path, doc, "fga0.json"))
    assert s0.pack_min_confidence == 0.0  # ADR 0077's default
    assert (
        _ids(s0.pack_looks(("detached_house", 0.1, "x"), "other", "open_lowrise"))[0][0] == "villa"
    )


def test_pack_min_confidence_of_the_pack_wins(synth: SimpleNamespace, tmp_path: Path) -> None:
    """ADR 0115 section 6: ``building.pack.min_confidence`` first, over ADR 0077's."""
    s = load_style(
        _write(tmp_path, _pin_doc(pack={"id": PACK_ID, "min_confidence": 0.8}), "m.json")
    )
    assert s.pack_min_confidence == 0.8
    house = ("detached_house", 0.7, "land_use")  # reaches ADR 0077's 0.5, not the pack's 0.8
    assert _ids(s.pack_looks(house, "residential", None)) == [("plain-house", 1.0)]
    assert synth.pack.pack_looks(house, "residential", None)[0][0]["id"] == "villa"
    s0 = load_style(_write(tmp_path, _pin_doc(pack={"id": PACK_ID, "min_confidence": 0}), "z.json"))
    assert s0.pack_min_confidence == 0.0
    assert s0.pack_looks(("detached_house", 0.0, "x"), "other", None)[0][0]["id"] == "villa"


def test_when_filter_renormalises_and_falls_back_to_the_whole_list(
    synth: SimpleNamespace,
) -> None:
    s = synth.pack
    house = ("detached_house", 0.9, "land_use")
    # 'cottage' is only for open_lowrise: the rest renormalised to 1
    assert _ids(s.pack_looks(house, "residential", "compact_lowrise")) == [("villa", 1.0)]
    assert _ids(s.pack_looks(house, "residential", None)) == [("villa", 1.0)]
    shed = ("industrial_shed", 0.8, "class")
    assert _ids(s.pack_looks(shed, "industrial", "water")) == [("shed-a", 1.0)]
    # nothing matches: the whole list, its weights normalised
    assert _ids(s.pack_looks(shed, "industrial", "agricultural")) == [
        ("shed-a", 0.25), ("shed-b", 0.75)
    ]  # fmt: skip


def test_unknown_or_malformed_pack_fails_style_loading(tmp_path: Path) -> None:
    with pytest.raises(StyleError, match="unknown building style pack 'zzz-nowhere'"):
        load_style(_write(tmp_path, _pin_doc(pack={"id": "zzz-nowhere"})))
    with pytest.raises(StyleError, match="building/pack"):
        load_style(_write(tmp_path, _pin_doc(pack={"id": "Canterbury"})))
    with pytest.raises(StyleError, match="building/pack"):
        load_style(_write(tmp_path, _pin_doc(pack="nzl-canterbury")))  # the object form only
    with pytest.raises(StyleError, match="building/pack"):
        load_style(_write(tmp_path, _pin_doc(pack={"id": "nzl-canterbury", "weight": 1})))
    with pytest.raises(StyleError, match="building/pack"):
        load_style(_write(tmp_path, _pin_doc(pack={"id": "nzl-canterbury", "min_confidence": 2})))
    with pytest.raises(StyleError, match="building/pack"):
        load_style(_write(tmp_path, _pin_doc(pack={"min_confidence": 0.5})))


def test_a_context_rule_cannot_name_a_pack(tmp_path: Path) -> None:
    doc = _pin_doc()
    doc["context_rules"][0]["building"]["pack"] = {"id": "nzl-canterbury"}
    with pytest.raises(StyleError):
        load_style(_write(tmp_path, doc))


def test_real_pack_loads_with_the_style(tmp_path: Path) -> None:
    style = load_style(_write(tmp_path, _pin_doc(pack={"id": "nzl-canterbury"})))
    ids = {lk["id"] for lk in packs.load_pack("nzl-canterbury")["looks"]["detached_house"]}
    _, _, ch = appearance(style, "bldg:x:1", "other", (90, 90, 90, 255), False, None,
                          ("detached_house", 0.9, "land_use"))  # fmt: skip
    assert ch["pack"] == "nzl-canterbury" and ch["look"] in ids
    # ADR 0149: the building records the exact pack version too
    assert ch["pack_version"] == packs.load_pack("nzl-canterbury")["version"]


# --------------------------------------------------------------- appearance() hook


def test_pack_look_choices_and_own_streams(synth: SimpleNamespace) -> None:
    """A covered building: the look and its colours come from the named streams; the
    section's draws (the facade variant) stay as without the pack."""
    fid, house = "bldg:t:1", ("detached_house", 0.9, "land_use")
    _, _, ch0 = appearance(
        synth.plain, fid, "other", (90, 90, 90, 255), False, "compact_lowrise", house
    )
    f1, r1, ch1 = appearance(
        synth.pack, fid, "other", (90, 90, 90, 255), False, "compact_lowrise", house
    )
    assert ch1["pack"] == PACK_ID and ch1["look"] == "villa"
    assert ch1["wall_material"] == "villa-wall"
    assert set(ch1) - set(ch0) == {"pack", "pack_version", "look", "wall_material"}
    assert ch1["facade_variant"] == ch0["facade_variant"]
    s = synth.pack
    wrng = s.rng(f"{fid}/pack-wall")
    palette = SYNTH_PACK["looks"]["detached_house"][0]["wall"]["palette"]
    colour = pick_colour(wrng, palette)
    assert ch1["facade_palette_colour"] == colour
    assert ch1["facade_colour"] == jitter_colour(wrng, colour, PIN_BUILDING["facade_jitter"])
    assert f1 == hex_rgba(ch1["facade_colour"])
    assert ch1["door_colour"] == "#0000aa"  # the look's door palette
    assert ch1["roof_fallback_colour"] == "#a01010" and r1 == hex_rgba("#a01010")
    # same feature, same look and colours; the order of draws is fixed
    assert appearance(s, fid, "other", (90, 90, 90, 255), False, "compact_lowrise", house) == (
        f1, r1, ch1
    )  # fmt: skip


def test_look_draw_follows_the_weights(synth: SimpleNamespace) -> None:
    house = ("detached_house", 0.9, "land_use")
    n = 2000
    counts = Counter(
        appearance(synth.pack, f"bldg:w:{i}", "other", (9, 9, 9, 255), True, "open_lowrise",
                   house)[2]["look"]
        for i in range(n)
    )  # fmt: skip
    assert abs(counts["villa"] / n - 0.6) < 0.04 and abs(counts["cottage"] / n - 0.4) < 0.04


def test_uncovered_buildings_keep_every_draw(synth: SimpleNamespace) -> None:
    """ADR 0115 section 3, seeding: a building the pack has no list for draws exactly as
    without the pack, whatever the pack holds."""
    for i in range(50):
        for group, arch in (("commercial", None), ("commercial", ("tower", 0.9, "r")),
                            ("industrial", ("civic", 0.9, "c"))):  # fmt: skip
            args = (f"bldg:u:{i}", group, (90, 80, 70, 255), i % 2 == 0, "compact_midrise", arch)
            assert appearance(synth.pack, *args) == appearance(synth.plain, *args)


def test_look_without_door_palette_keeps_the_style_door(synth: SimpleNamespace) -> None:
    args = ("bldg:d:1", "residential", (90, 90, 90, 255), True, None, None)
    _, _, plain = appearance(synth.plain, *args)
    _, _, pack = appearance(synth.pack, *args)
    assert pack["look"] == "plain-house"
    # the same pick from the style's palette; each is then held clear of its own wall
    doors = synth.plain.section("building")["door"]["palette"]
    walls = [
        f"#{''.join(f'{v:02x}' for v in appearance(st, *args)[0][:3])}"
        for st in (synth.plain, synth.pack)
    ]
    assert plain["door_colour"] in {d["colour"] for d in doors}
    for ch, wall in zip((plain, pack), walls, strict=True):
        assert door_mod.colour_clear_of_wall(ch["door_colour"], wall, doors) == ch["door_colour"]


def test_no_door_in_the_style_means_no_door_colour(synth: SimpleNamespace, tmp_path: Path) -> None:
    doc = _pin_doc(pack={"id": PACK_ID})
    del doc["building"]["door"]
    s = load_style(_write(tmp_path, doc, "nodoor.json"))
    _, _, ch = appearance(
        s, "bldg:d:2", "other", (9, 9, 9, 255), True, None, ("detached_house", 0.9, "x")
    )
    assert ch["look"] == "villa" and "door_colour" not in ch


def test_without_jitter_the_look_colour_is_used_as_drawn(
    synth: SimpleNamespace, tmp_path: Path
) -> None:
    doc = _pin_doc(pack={"id": PACK_ID})
    del doc["building"]["facade_jitter"]
    s = load_style(_write(tmp_path, doc, "nojitter.json"))
    _, _, ch = appearance(s, "bldg:j:1", "residential", (9, 9, 9, 255), True, None, None)
    assert ch["facade_colour"] == "#404040" and "facade_palette_colour" not in ch


# ---------------------------------------------------- ADR 0115 section 4: measured first


def test_roof_observed_colour_wins(synth: SimpleNamespace) -> None:
    """1. The orthophoto colour, toned as before; no fallback is drawn."""
    args = ("bldg:r:1", "other", (150, 60, 40, 255), True, None, ("detached_house", 0.9, "x"))
    _, roof, ch = appearance(synth.pack, *args)
    assert ch["look"] == "villa" and "roof_fallback_colour" not in ch
    assert roof == tone_rgba((150, 60, 40, 255), PIN_BUILDING["roof_tone"])
    assert roof == appearance(synth.plain, *args)[1]


def _calibrated(tmp_path: Path, **building: Any) -> Style:
    doc = _pin_doc(pack={"id": PACK_ID}, **building)
    doc["evidence"] = json.loads((STYLES / "canterbury.json").read_text(encoding="utf-8"))[
        "evidence"
    ]
    assert style_mod.MEASURED_ROOF_PALETTE in doc["evidence"]["measured"]
    return load_style(_write(tmp_path, doc, "calibrated.json"))


def test_roof_calibrated_palette_beats_the_pack_fallback(
    synth: SimpleNamespace, tmp_path: Path
) -> None:
    """2. A calibrated profile's measured palette (ADR 0083) beats the look's prior."""
    s = _calibrated(tmp_path)
    args = ("bldg:r:2", "other", (90, 90, 90, 255), False, None, ("detached_house", 0.9, "x"))
    _, roof, ch = appearance(s, *args)
    _, roof0, ch0 = appearance(synth.plain, *args)  # the same palette, the same draw
    assert ch["look"] == "villa"
    assert ch["roof_fallback_colour"] == ch0["roof_fallback_colour"] and roof == roof0
    assert ch["roof_fallback_colour"] in {
        p["colour"] for p in PIN_BUILDING["roof_fallback_palette"]
    }


def test_roof_palette_replaced_by_a_context_rule_is_not_measured(
    synth: SimpleNamespace, tmp_path: Path
) -> None:
    s = _calibrated(tmp_path)
    doc = dict(s.doc)
    red = {"roof_fallback_palette": [{"colour": "#ff0000", "weight": 1}]}
    doc["context_rules"] = [{"id": "red", "when": {"context": ["open_lowrise"]}, "building": red}]
    s2 = load_style(_write(tmp_path, doc, "rule.json"))
    b, _ = s2.building_section("open_lowrise", "residential")
    assert not s2.roof_palette_measured(b)
    assert s2.roof_palette_measured(s2.building_section(None, "residential")[0])
    _, _, ch = appearance(
        s2, "bldg:r:5", "residential", (9, 9, 9, 255), False, "open_lowrise", None
    )
    assert ch["roof_fallback_colour"] == "#a03030"  # the look's prior beats the rule's palette


def test_roof_pack_fallback_beats_the_style_palette(synth: SimpleNamespace) -> None:
    """3. Not calibrated: the look's fallback_palette, from the pack-roof stream."""
    args = ("bldg:r:3", "residential", (90, 90, 90, 255), False, None, None)
    _, roof, ch = appearance(synth.pack, *args)
    assert ch["look"] == "plain-house"
    assert ch["roof_fallback_colour"] == "#a03030" and roof == hex_rgba("#a03030")
    assert not synth.pack.roof_palette_measured(synth.pack.section("building"))


def test_roof_without_a_look_takes_the_style_palette(synth: SimpleNamespace) -> None:
    """4. No look (no list for the building) or no pack: the style's base palette."""
    args = ("bldg:r:4", "commercial", (90, 90, 90, 255), False, None, None)
    _, roof, ch = appearance(synth.pack, *args)
    assert "pack" not in ch
    assert ch["roof_fallback_colour"] in {
        p["colour"] for p in PIN_BUILDING["roof_fallback_palette"]
    }
    assert (roof, ch) == appearance(synth.plain, *args)[1:]


def test_pack_edit_in_a_live_process_reloads(
    monkeypatch: pytest.MonkeyPatch, tmp_path: Path
) -> None:
    """Review on #202: the pack cache is keyed by content hash, so a pack edited while a
    process lives (the API, the EDDIE worker) gives a new style its new looks, under the
    new hash, never stale looks under a new fingerprint."""
    from three_dgeo_tiles.buildings import packs

    edited = json.loads(json.dumps(SYNTH_PACK))
    edited["looks"]["residential"][0]["id"] = "edited-house"
    loads: list[str] = []
    state = {"sha": "1" * 64, "pack": SYNTH_PACK}

    def fake_load(pid: str) -> Any:
        loads.append(pid)
        return state["pack"]

    monkeypatch.setattr(packs, "pack_ids", lambda *a: [PACK_ID])
    monkeypatch.setattr(packs, "pack_sha256", lambda pid: state["sha"])
    monkeypatch.setattr(packs, "load_pack", fake_load)
    monkeypatch.setattr(style_mod, "_PACKS", {})
    doc = _pin_doc(pack={"id": PACK_ID})
    first = load_style(_write(tmp_path, doc, "a.json"))
    looks = first.pack_looks(None, "residential", None)
    assert [lk["id"] for lk, _ in looks] == ["plain-house"]
    assert first.pack_sha256 == "1" * 64
    state["sha"], state["pack"] = "2" * 64, edited  # the pack file is edited
    second = load_style(_write(tmp_path, doc, "b.json"))
    assert second.pack_sha256 == "2" * 64
    assert [lk["id"] for lk, _ in second.pack_looks(None, "residential", None)] == ["edited-house"]
    # the first style keeps the looks that match its own (old) fingerprint
    assert [lk["id"] for lk, _ in first.pack_looks(None, "residential", None)] == ["plain-house"]
    assert loads == [PACK_ID, PACK_ID]


# --------------------------------------------------------------- landmark looks (ADR 0133)

CASTLE = {
    "id": "fortified-masonry",
    "match": {"building": ["castle"], "historic": ["castle"]},
    "exclude": {"ruins": ["yes"], "castle_type": ["stately", "manor", "palace"]},
    "look": _look("keep", 1.0, ["#8a3b2e"], "#5a5a5a",
                  parapet={"form": "crenellated", "height_m": 1.2, "thickness_m": 0.6}),
}  # fmt: skip


def test_glass_roof_look_keeps_its_own_colour(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A look whose largest roof share is ``glass`` records that roof material and takes
    its roof colour from its own palette even where the photo gave one; any other look
    keeps the observed colour and records no roof material."""
    house = {
        "id": "glasshouse",
        "match": {"building": ["greenhouse"]},
        "look": _look("glass", 1.0, ["#cfdcd8"], "#dfe6e4"),
    }
    house["look"]["roof"]["materials"] = {"glass": 0.8, "slate": 0.2}
    monkeypatch.setitem(
        style_mod._PACKS, (PACK_ID, SYNTH_SHA), {**SYNTH_PACK, "landmark_looks": [house, CASTLE]}
    )
    s = synth.pack
    seen = (9, 9, 9, 255)
    _, r, ch = appearance(
        s, "bldg:g:1", "industrial", seen, True, None, None, {"building": "greenhouse"}
    )
    assert ch["roof_material"] == "glass" and ch["roof_fallback_colour"] == "#dfe6e4"
    assert not stage_mod.roof_colour_seen(True, ch)  # the photo is not its source
    assert r == (0xDF, 0xE6, 0xE4, 255)
    _, r, ch = appearance(
        s, "bldg:c:1", "industrial", seen, True, None, None, {"historic": "castle"}
    )
    assert "roof_material" not in ch and "roof_fallback_colour" not in ch
    assert stage_mod.roof_colour_seen(True, ch) and not stage_mod.roof_colour_seen(False, ch)
    assert (
        stage_mod.look_roof_pattern({"roof": {"materials": {"glass": 0.4, "slate": 0.6}}}) is None
    )
    assert stage_mod.look_roof_pattern({"roof": {"materials": {"glass": 1.0}}}) == "glass"
    assert stage_mod.look_roof_pattern({}) is None


def test_landmark_look_by_tags_before_the_class_draw(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0133: a footprint whose OSM tags match takes the entry's look with no draw,
    whatever its class list; excluded tags and other footprints keep every draw."""
    monkeypatch.setitem(
        style_mod._PACKS, (PACK_ID, SYNTH_SHA), {**SYNTH_PACK, "landmark_looks": [CASTLE]}
    )
    s, fid = synth.pack, "bldg:c:1"
    args = (fid, "industrial", (9, 9, 9, 255), False, None, None)  # no class list covers it
    f, r, ch = appearance(s, *args, {"historic": "castle"})
    assert ch["look"] == "keep" and ch["look_by"] == "landmark" and ch["landmark_index"] == 0
    assert ch["landmark_id"] == "fortified-masonry" and ch["wall_material"] == "keep-wall"
    assert ch["landmark_source"] == "pack"
    assert ch["parapet"] == {"form": "crenellated", "height_m": 1.2, "thickness_m": 0.6}
    assert f == (0x8A, 0x3B, 0x2E, 255) or "facade_palette_colour" in ch  # jitter allowed
    assert r == (0x5A, 0x5A, 0x5A, 255)
    # a stately home tagged historic=castle, and no tags at all: as without the entry
    for tags in ({"historic": "castle", "castle_type": "stately"}, None, {}):
        assert appearance(s, *args, tags) == appearance(s, *args)
    # a house with matching tags: the landmark look, not its class draw
    _, _, house = appearance(s, "bldg:c:2", "residential", (9, 9, 9, 255), False, None, None,
                             {"building": "castle"})  # fmt: skip
    assert house["look"] == "keep"
    # without a pack the tags change nothing
    assert appearance(synth.plain, *args, {"historic": "castle"}) == appearance(synth.plain, *args)


def test_generic_landmark_looks_after_the_packs_own(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0136: the library's generic list is tried after the pack's own entries; the
    first match wins, recorded with its source and its index within that source."""
    church = {"id": "church", "match": {"building": ["church", "chapel"]},
              "look": _look("nave", 1.0, ["#8c8a84"], "#4a4f55")}  # fmt: skip
    generic_castle = {**CASTLE, "id": "castle",
                      "look": _look("grey-keep", 1.0, ["#8e8e86"], "#55585c")}  # fmt: skip
    monkeypatch.setitem(
        style_mod._PACKS,
        (PACK_ID, SYNTH_SHA),
        {**SYNTH_PACK, "landmark_looks": [CASTLE], "generic_landmarks": [church, generic_castle]},
    )
    s = synth.pack
    assert s.pack_has_landmarks()
    args = ("bldg:g:1", "industrial", (9, 9, 9, 255), False, None, None)
    _, _, ch = appearance(s, *args, {"historic": "castle"})  # the pack's own wins
    assert (ch["landmark_source"], ch["landmark_index"], ch["look"]) == ("pack", 0, "keep")
    _, _, ch = appearance(s, *args, {"building": "chapel"})  # only the generic list has it
    assert (ch["landmark_source"], ch["landmark_index"], ch["landmark_id"]) == (
        "generic",
        0,
        "church",
    )
    assert ch["look"] == "nave" and ch["look_by"] == "landmark"
    for tags in ({"building": "house"}, None):  # no match: the class draw, as before
        assert appearance(s, *args, tags) == appearance(s, *args)


def test_a_landmark_look_is_found_again_for_drawing(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A building with a landmark look (the pack's own or a generic one) finds that look
    again when its walls are drawn, so its ``windows`` and eaves are the look's, not the
    facade group's: the Grossmünster drew office windows (hub #65, 30 Dec)."""
    from three_dgeo_tiles.buildings.stage import _look_of, look_eaves_m, look_windows

    lancets = {"bay_m": 4.5, "storey_m": 8.0, "shape": "lancet"}
    roof = {
        "materials": {"slate": 1.0},
        "eaves_m": 0.4,
        "fallback_palette": [{"colour": "#4a4f55", "weight": 1.0}],
    }
    look = {**_look("nave", 1.0, ["#8c8a84"], "#4a4f55", windows=lancets), "roof": roof}
    church = {"id": "church", "match": {"building": ["church", "chapel"]}, "look": look}
    monkeypatch.setitem(
        style_mod._PACKS,
        (PACK_ID, SYNTH_SHA),
        {**SYNTH_PACK, "landmark_looks": [CASTLE], "generic_landmarks": [church]},
    )
    s = synth.pack
    args = ("bldg:w:1", "industrial", (9, 9, 9, 255), False, None, None)
    _, _, ch = appearance(s, *args, {"building": "church"})
    assert look_windows(s, ch) == lancets and look_eaves_m(s, ch) == 0.4
    _, _, keep = appearance(s, *args, {"historic": "castle"})  # the pack's own entry
    assert (_look_of(s, keep) or {})["id"] == "keep" and look_windows(s, keep) is None
    # a stale record (the entry at that index is another look) finds nothing
    assert _look_of(s, {**ch, "landmark_index": 5}) is None
    assert _look_of(s, {**ch, "landmark_source": "pack"}) is None
    # a class look is found by id, as before
    _, _, house = appearance(s, "bldg:w:2", "residential", (9, 9, 9, 255), False, None, None)
    if "look" in house:
        assert (_look_of(s, house) or {})["id"] == house["look"]


def test_no_landmark_lookup_without_entries_or_a_pack(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setitem(style_mod._PACKS, (PACK_ID, SYNTH_SHA), dict(SYNTH_PACK))
    assert not synth.pack.pack_has_landmarks()
    assert synth.pack.pack_landmark({"historic": "castle"}) is None
    monkeypatch.setitem(
        style_mod._PACKS, (PACK_ID, SYNTH_SHA), {**SYNTH_PACK, "generic_landmarks": [CASTLE]}
    )
    assert synth.pack.pack_has_landmarks()


def test_balcony_is_drawn_on_its_own_stream(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0139: a look's ``balcony.share`` is the share of its buildings that have
    balconies. The draw uses ``<fid>/pack-balcony`` only, so every other choice of every
    building is as it was without the field."""
    import copy

    from three_dgeo_tiles.buildings.stage import BALCONY_FALLBACK_SHADE, balcony_fallback_colour

    house = ("detached_house", 0.9, "land_use")
    fids = [f"bldg:test:{i}" for i in range(200)]

    def run(pack: dict[str, Any]) -> list[dict[str, Any]]:
        monkeypatch.setitem(style_mod._PACKS, (PACK_ID, SYNTH_SHA), pack)
        return [
            appearance(synth.pack, f, "residential", (9, 9, 9, 255), False, None, house)[2]
            for f in fids
        ]

    before = run(SYNTH_PACK)
    assert not any("balcony" in c for c in before)

    def with_balcony(spec: dict[str, Any]) -> dict[str, Any]:
        pack = copy.deepcopy(SYNTH_PACK)
        pack["looks"]["detached_house"][0]["balcony"] = spec  # the villa
        return pack

    half = run(with_balcony({"share": 0.5, "kind": "over the door"}))
    villas = [c for c in half if c["look"] == "villa"]
    got = [c for c in villas if "balcony" in c]
    assert 0.35 * len(villas) < len(got) < 0.65 * len(villas)
    assert not any("balcony" in c for c in half if c["look"] != "villa")
    for c in got:  # absent form is open; absent palette is the wall colour darkened
        assert c["balcony"] == {
            "form": "open",
            "colour": balcony_fallback_colour(c["facade_colour"]),
        }
    assert balcony_fallback_colour("#646464") == "#484848" and BALCONY_FALLBACK_SHADE == 0.72
    # nothing else moved
    assert [{k: v for k, v in c.items() if k != "balcony"} for c in half] == before

    every = run(
        with_balcony(
            {
                "share": 1.0,
                "form": "enclosed",
                "palette": [
                    {"colour": "#2f5d3a", "weight": 0.5},
                    {"colour": "#6b1f2a", "weight": 0.5},
                ],
            }
        )
    )
    villas = [c for c in every if c["look"] == "villa"]
    assert all(c["balcony"]["form"] == "enclosed" for c in villas)
    assert {c["balcony"]["colour"] for c in villas} == {"#2f5d3a", "#6b1f2a"}
    assert not any("balcony" in c for c in run(with_balcony({"share": 0.0})))
    assert run(with_balcony({"share": 0.5})) == half  # the same buildings every time


def test_balcony_fingerprint_flag(synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch) -> None:
    import copy

    assert synth.plain.pack_has_balcony is False
    assert synth.pack.pack_has_balcony is False
    pack = copy.deepcopy(SYNTH_PACK)
    pack["looks"]["residential"][0]["balcony"] = {"share": 0.2}
    monkeypatch.setitem(style_mod._PACKS, (PACK_ID, SYNTH_SHA), pack)
    fresh = load_style(_write(synth.tmp, _pin_doc(pack={"id": PACK_ID}), "pack2.json"))
    assert fresh.pack_has_balcony is True
    pack["looks"]["residential"][0]["balcony"] = {"share": 0.0}
    pack["generic_landmarks"] = [{"id": "g", "look": {"balcony": {"share": 0.4}}}]
    again = load_style(_write(synth.tmp, _pin_doc(pack={"id": PACK_ID}), "pack3.json"))
    assert again.pack_has_balcony is True


def test_porch_is_recorded_without_a_draw(
    synth: SimpleNamespace, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0143: every building of a look with a drawn kind of ``porch`` records it, with
    no draw, so every other choice is as it was; ``stoop`` and ``recessed`` are not
    recorded, and the fingerprint flag follows."""
    house = ("detached_house", 0.9, "land_use")
    fids = [f"bldg:test:{i}" for i in range(60)]

    def run(pack: dict[str, Any]) -> list[dict[str, Any]]:
        monkeypatch.setitem(style_mod._PACKS, (PACK_ID, SYNTH_SHA), pack)
        return [
            appearance(synth.pack, f, "residential", (9, 9, 9, 255), False, None, house)[2]
            for f in fids
        ]

    before = run(SYNTH_PACK)
    assert not any("porch" in c for c in before) and synth.pack.pack_has_porch is False

    def with_porch(spec: dict[str, Any]) -> dict[str, Any]:
        pack = copy.deepcopy(SYNTH_PACK)
        pack["looks"]["detached_house"][0]["porch"] = spec  # the villa
        return pack

    got = run(with_porch({"kind": "veranda", "depth_m": 1.8, "width_share": 1.0}))
    villas = [c for c in got if c["look"] == "villa"]
    assert villas and all(c["porch"]["kind"] == "veranda" for c in villas)
    assert all(c["porch"]["depth_m"] == 1.8 and c["porch"]["width_share"] == 1.0 for c in villas)
    assert all(len(c["porch"]["slab"]) == 7 and len(c["porch"]["post"]) == 7 for c in villas)
    assert not any("porch" in c for c in got if c["look"] != "villa")
    assert [{k: v for k, v in c.items() if k != "porch"} for c in got] == before
    assert not any("porch" in c for c in run(with_porch({"kind": "stoop"})))
    fresh = load_style(_write(synth.tmp, _pin_doc(pack={"id": PACK_ID}), "porch.json"))
    assert fresh.pack_has_porch is False  # a stoop is not drawn
    monkeypatch.setitem(style_mod._PACKS, (PACK_ID, SYNTH_SHA), with_porch({"kind": "canopy"}))
    again = load_style(_write(synth.tmp, _pin_doc(pack={"id": PACK_ID}), "porch2.json"))
    assert again.pack_has_porch is True
