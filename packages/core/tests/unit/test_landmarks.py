# SPDX-License-Identifier: AGPL-3.0-or-later
"""Landmark looks from OSM tags (ADR 0133): ids, tag lookup, matching, the schema; and
the library's generic landmark looks (ADR 0136)."""

from __future__ import annotations

import copy
import json
from typing import Any

import pytest
from shapely.geometry import Point, box

from three_dgeo_tiles.buildings import landmarks, packs


def test_osm_ref_from_the_overture_sources() -> None:
    props = json.dumps([{"dataset": "OpenStreetMap", "record_id": "w992107421@1"}])
    assert landmarks.osm_ref(props) == ("w", 992107421)
    assert landmarks.osm_ref('[{"record_id": "r56"}]') == ("r", 56)
    assert landmarks.osm_ref('[{"record_id": "n5@2"}]') is None  # a node is no footprint
    assert landmarks.osm_ref(None) is None and landmarks.osm_ref("") is None
    two = json.dumps([{"record_id": "r7@1"}, {"record_id": "w8@2"}])
    assert landmarks.osm_refs(two) == [("r", 7), ("w", 8)]


def test_of_several_named_records_the_first_in_the_table_wins() -> None:
    """A record can name a relation that is not an area before its way."""
    props = json.dumps([{"record_id": "r7@1"}, {"record_id": "w8@2"}])
    areas = [("w", 8, '{"historic": "castle"}', box(0, 0, 1, 1))]
    got = landmarks.tags_for([("f", box(500, 500, 501, 501), props)], areas)
    assert got == {"f": {"historic": "castle"}}


def test_tags_by_id_then_the_smallest_containing_area() -> None:
    keep, bailey = box(0, 0, 10, 10), box(-50, -50, 50, 50)
    areas = [
        ("w", 1, '{"historic": "castle", "building": "castle"}', keep),
        ("r", 2, {"historic": "castle", "castle_type": "defensive"}, bailey),
        ("w", 3, '{"building": "house"}', box(100, 100, 110, 110)),
    ]
    props = json.dumps([{"record_id": "w3@7"}])
    got = landmarks.tags_for(
        [
            ("by-id", box(500, 500, 501, 501), props),  # named way, far from its outline
            ("in-keep", box(2, 2, 4, 4), None),  # inside both: the smaller wins
            ("in-bailey", box(30, 30, 32, 32), None),
            ("outside", box(200, 200, 201, 201), None),
        ],
        areas,
    )
    assert got == {
        "by-id": {"building": "house"},
        "in-keep": {"historic": "castle", "building": "castle"},
        "in-bailey": {"historic": "castle", "castle_type": "defensive"},
    }
    assert landmarks.tags_for([("a", Point(0, 0).buffer(1), None)], []) == {}
    # a line (a city wall) is never an area to stand in
    from shapely.geometry import LineString

    wall = ("w", 9, '{"barrier": "city_wall"}', LineString([(-5, 0.5), (5, 0.5)]))
    assert landmarks.tags_for([("a", box(0, 0, 1, 1), None)], [wall]) == {}


ENTRIES = [
    {"id": "a", "match": {"historic": ["castle"]}, "exclude": {"ruins": ["yes"]}},
    {"id": "b", "match": {"building": ["castle", "fort"]}},
]


def test_first_matching_entry_wins_and_exclude_vetoes() -> None:
    m = landmarks.match
    assert m(ENTRIES, {"historic": "castle", "building": "castle"}) == (0, ENTRIES[0])
    tags = {"historic": "castle", "ruins": "yes", "building": "fort"}
    assert m(ENTRIES, tags) == (1, ENTRIES[1])
    assert m(ENTRIES, {"historic": "castle", "ruins": "yes"}) is None
    assert m(ENTRIES, {"building": "house"}) is None
    assert m(ENTRIES, None) is None and m(ENTRIES, {}) is None


def _pack_with(entries: list[dict[str, Any]]) -> dict[str, Any]:
    pack = json.loads((packs.LIBRARY_DIR / "packs" / "nzl-canterbury.json").read_text())
    pack["landmark_looks"] = entries
    return pack


def _a_look() -> dict[str, Any]:
    looks = packs.load_pack("nzl-canterbury")["looks"]  # shared looks resolved
    look = copy.deepcopy(next(lk for group in looks.values() for lk in group))
    look.pop("shared", None)  # added by the resolver, not a pack field
    return dict(look)


def _validate(pack: dict[str, Any]) -> None:
    import jsonschema

    schema = json.loads((packs.LIBRARY_DIR / "pack.schema.json").read_text())
    jsonschema.validate(pack, schema)
    pack["looks"] = packs.resolve_looks(pack, packs.load_shared(packs.LIBRARY_DIR, "nzl"))
    packs.check_pack(pack, packs.load_materials())  # as load_pack does


def test_schema_accepts_a_landmark_look_and_checks_it() -> None:
    look = {**_a_look(), "parapet": {"form": "crenellated", "height_m": 1.2,
                                     "thickness_m": 0.6, "max_roof_slope_deg": 10}}  # fmt: skip
    entry = {"id": "fortified-masonry", "match": {"historic": ["castle"]},
             "exclude": {"ruins": ["yes"]}, "look": look}  # fmt: skip
    _validate(_pack_with([entry]))
    import jsonschema

    bad_parapet = copy.deepcopy(entry)
    bad_parapet["look"]["parapet"]["height_m"] = 9.0
    with pytest.raises(jsonschema.ValidationError):
        _validate(_pack_with([bad_parapet]))
    bad_form = copy.deepcopy(entry)
    bad_form["look"]["parapet"]["form"] = "machicolated"
    with pytest.raises(jsonschema.ValidationError):
        _validate(_pack_with([bad_form]))
    with pytest.raises(jsonschema.ValidationError):
        _validate(_pack_with([{**entry, "match": {}}]))
    with pytest.raises(packs.PackError, match="unique"):
        _validate(_pack_with([entry, entry]))
    wrong_mat = copy.deepcopy(entry)
    wrong_mat["look"]["wall"]["material"] = "no-such-material"
    with pytest.raises(jsonschema.ValidationError):  # the schema lists the materials
        _validate(_pack_with([wrong_mat]))


SHIPPED_LANDMARKS = {
    "alb-country": ["mosque-ottoman"],
    "bfa-country": ["mosque-sahel"],
    "bgr-country": ["mosque-ottoman"],
    "bih-country": ["mosque-ottoman"],
    "chn-country": ["temple-east-asia"],
    "chn-north-east": ["temple-east-asia"],
    "chn-north-west": ["temple-east-asia"],
    "chn-north": ["temple-east-asia"],
    "chn-south-coast": ["temple-east-asia"],
    "chn-south-west": ["temple-east-asia"],
    "chn-tibet": ["temple-himalayan"],
    "chn-yangtze": ["temple-east-asia"],
    "gbr-northern-england": ["fortified-masonry"],
    "grc-country": ["church-greek"],
    "grc-south-aegean": ["church-cycladic"],
    "idn-country": ["mosque-tajug"],
    "ind-central": ["temple-south-asia"],
    "ind-country": ["temple-south-asia"],
    "ind-east": ["temple-south-asia"],
    "ind-gangetic": ["temple-south-asia"],
    "ind-himalaya": ["temple-himalayan"],
    "ind-north-east": ["temple-south-asia"],
    "ind-north": ["temple-south-asia"],
    "ind-south": ["temple-south-asia"],
    "ind-west": ["temple-south-asia"],
    "jpn-country": ["temple-east-asia"],
    "khm-country": ["temple-theravada"],
    "kor-country": ["temple-east-asia"],
    "lao-country": ["temple-theravada"],
    "lka-country": ["temple-theravada"],
    "mkd-country": ["mosque-ottoman"],
    "mli-country": ["mosque-sahel"],
    "mmr-country": ["temple-theravada"],
    "mys-country": ["mosque-tajug"],
    "npl-country": ["temple-south-asia"],
    "tha-country": ["temple-theravada"],
    "tur-country": ["mosque-ottoman"],
    "twn-country": ["temple-east-asia"],
    "vnm-country": ["temple-east-asia"],
}


def test_only_the_listed_packs_ship_landmark_looks() -> None:
    for pid in packs.pack_ids():
        entries = packs.load_pack(pid).get("landmark_looks", [])
        assert [e["id"] for e in entries] == SHIPPED_LANDMARKS.get(pid, []), pid


def test_gbr_castle_look_skips_ruins_mounds_and_country_houses() -> None:
    (entry,) = packs.load_pack("gbr-northern-england")["landmark_looks"]
    assert entry["exclude"]["ruins"] == ["yes"]
    assert set(entry["exclude"]["castle_type"]) == {
        "motte",
        "earthworks",
        "ringwork",
        "stately",
        "manor",
        "palace",
    }
    assert entry["look"]["parapet"]["form"] == "crenellated"


def test_a_landmark_look_credits_the_osm_tags_source() -> None:
    """A building whose look the OSM tags chose lists that source in its licence_refs;
    other buildings do not."""
    from types import SimpleNamespace

    from three_dgeo_tiles import provenance
    from three_dgeo_tiles.buildings.stage import _licence_refs

    entry = SimpleNamespace
    lock = SimpleNamespace(
        entries=[entry(source_id="dem.x", role="dem"),
                 entry(source_id="osm.way_tags", role="osm_tags")]
    )  # fmt: skip
    base = {"licence_refs": provenance.refs(["fp.y"]), "height_source": "official"}
    plain = provenance.parse(_licence_refs({**base, "style_choices": '{"look_by": "class"}'}, lock))
    marked = provenance.parse(
        _licence_refs({**base, "style_choices": '{"look_by": "landmark"}'}, lock)
    )
    assert "osm.way_tags" not in plain and "osm.way_tags" in marked
    assert provenance.parse(_licence_refs(base, lock)) == plain


# ------------------------------------------------- generic landmark looks (ADR 0136)


def _library_with(tmp_path: Any, doc: dict[str, Any] | None) -> Any:
    import shutil

    lib = tmp_path / "library"
    shutil.copytree(packs.LIBRARY_DIR, lib)
    (lib / packs.LANDMARKS_FILE).unlink(missing_ok=True)
    if doc is not None:
        (lib / packs.LANDMARKS_FILE).write_text(json.dumps(doc), encoding="utf-8")
    return lib


def _generic(*entries: dict[str, Any]) -> dict[str, Any]:
    return {"format": 1, "version": "1.0.0", "looks": list(entries)}


def test_generic_landmarks_load_check_and_join_every_pack(tmp_path: Any) -> None:
    entry = {"id": "church", "match": {"building": ["church"]},
             "exclude": {"ruins": ["yes"]}, "look": _a_look()}  # fmt: skip
    lib = _library_with(tmp_path, _generic(entry))
    assert [e["id"] for e in packs.load_landmarks(lib)] == ["church"]
    assert [e["id"] for e in packs.load_pack("nzl-canterbury", lib)["generic_landmarks"]] == [
        "church"
    ]
    # the same rules as a pack's own entries: the schema (by reference) and the checks
    for bad, err in (
        (_generic({**entry, "match": {}}), "match"),
        (_generic(*[{**entry, "id": f"e{i}"} for i in range(33)]), "looks"),
        ({**_generic(entry), "version": "one"}, "version"),
        (_generic(entry, entry), "unique"),
    ):
        with pytest.raises(packs.PackError, match=err):
            packs.load_landmarks(_library_with(tmp_path / err, bad))
    unsummed = copy.deepcopy(entry)
    unsummed["look"]["wall"]["palette"][0]["weight"] = 7.0
    with pytest.raises(packs.PackError):
        packs.load_landmarks(_library_with(tmp_path / "sum", _generic(unsummed)))


def test_generic_landmarks_enter_the_pack_hash_only_when_present(tmp_path: Any) -> None:
    """Without the file every pack's hash is as before ADR 0136; with it, every pack's
    hash changes, so builds that use a pack rebuild and builds without one do not."""
    without = _library_with(tmp_path / "a", None)
    entry = {"id": "church", "match": {"building": ["church"]}, "look": _a_look()}
    with_ = _library_with(tmp_path / "b", _generic(entry))
    pid = "nzl-canterbury"

    def old_hash(lib: Any) -> str:
        import hashlib

        e = packs.lock_entries(lib)
        parts = e[f"packs/{pid}.json"] + e["materials.json"] + e.get("shared.json", "")
        return hashlib.sha256((parts + e.get(f"national/{pid[:3]}.json", "")).encode()).hexdigest()

    assert packs.lock_entries(without).get(packs.LANDMARKS_FILE) is None
    assert packs.load_landmarks(without) == []
    assert packs.pack_sha256(pid, without) == old_hash(without)
    assert packs.lock_entries(with_).get(packs.LANDMARKS_FILE)
    assert old_hash(without) == old_hash(with_)  # the other inputs are the same
    assert packs.pack_sha256(pid, with_) != packs.pack_sha256(pid, without)


# ---------------------------------------- the shipped generic landmark looks (ADR 0136)

SHIPPED_GENERIC = [
    "castle", "japanese-castle", "country-house", "church", "church-modern", "mosque", "temple",
    "stadium", "glasshouse", "water-tower", "silo", "hangar",
]  # fmt: skip


def test_the_library_ships_the_listed_generic_looks() -> None:
    assert [e["id"] for e in packs.load_landmarks()] == SHIPPED_GENERIC


def _generic_hit(tags: dict[str, str]) -> str | None:
    hit = landmarks.match(packs.load_landmarks(), tags)
    return None if hit is None else str(hit[1]["id"])


@pytest.mark.parametrize(
    ("tags", "want"),
    [
        ({"historic": "castle"}, "castle"),
        ({"building": "castle"}, "castle"),
        ({"building": "yes", "historic": "city_gate"}, "castle"),
        ({"historic": "castle", "ruins": "yes"}, None),
        ({"historic": "castle", "castle_type": "stately"}, None),
        ({"historic": "castle", "castle_type": "motte"}, None),
        ({"historic": "castle", "castle_type": "shiro"}, "japanese-castle"),
        ({"historic": "castle", "castle_type": "chateau"}, "country-house"),
        ({"historic": "castle", "castle_type": "mansion"}, "country-house"),
        ({"historic": "castle", "castle_type": "stately"}, None),
        ({"historic": "castle", "castle_type": "fortress"}, "castle"),
        ({"building": "chapel"}, "church"),
        ({"building": "cathedral"}, "church"),
        ({"building": "church", "ruins": "yes"}, None),
        ({"building": "mosque"}, "mosque"),
        ({"building": "shrine"}, "temple"),
        ({"building": "grandstand"}, "stadium"),
        ({"building": "greenhouse"}, "glasshouse"),
        ({"building": "conservatory"}, "glasshouse"),
        ({"building": "storage_tank"}, "silo"),
        ({"building": "yes", "man_made": "storage_tank"}, "silo"),
        ({"building": "industrial", "man_made": "silo"}, "silo"),
        ({"building": "yes", "man_made": "water_tower"}, "water-tower"),
        ({"building": "water_tower"}, "water-tower"),
        ({"building": "storage_tank", "man_made": "water_tower"}, "water-tower"),
        ({"building": "yes", "man_made": "chimney"}, None),
        ({"building": "hangar"}, "hangar"),
        ({"building": "house"}, None),
        ({"building": "yes", "name": "Castle Street Shops"}, None),
    ],
)
def test_generic_looks_match_by_type(tags: dict[str, str], want: str | None) -> None:
    assert _generic_hit(tags) == want


def test_a_pack_landmark_comes_before_the_generic_castle() -> None:
    """Carlisle keeps the red sandstone of the GBR pack's own entry."""
    pack = packs.load_pack("gbr-northern-england")
    tags = {"historic": "castle"}
    assert landmarks.match(pack["landmark_looks"], tags) is not None
    assert [e["id"] for e in pack["generic_landmarks"]] == SHIPPED_GENERIC


def test_the_generic_castle_has_the_parapet_and_flat_roofs() -> None:
    castle = packs.load_landmarks()[0]["look"]
    assert castle["parapet"]["form"] == "crenellated"
    assert castle["typical"]["roof_form"] == "flat" and "pitch_deg" not in castle["typical"]


def test_old_churches_have_round_headed_windows() -> None:
    """ADR 0157: round heads about twice as common as pointed in open photographs, so the
    generic church and the two Greek churches say `arched`; the post-war church keeps flat
    heads."""
    generic = {e["id"]: e["look"] for e in packs.load_landmarks()}
    assert generic["church"]["windows"]["shape"] == "arched"
    assert generic["church-modern"]["windows"]["shape"] == "portrait"
    for pid in ("grc-country", "grc-south-aegean"):
        look = packs.load_pack(pid)["landmark_looks"][0]["look"]
        assert look["windows"]["shape"] == "arched"


def test_a_building_way_takes_landmark_keys_from_its_enclosure() -> None:
    """Carlisle: the castle is a curtain-wall ring (historic=castle, no building); the
    keep and barracks inside are building=yes ways of their own (styles, after #234)."""
    ring = box(-100, -100, 100, 100)
    areas = [
        ("w", 1, {"barrier": "city_wall", "historic": "castle", "castle_type": "defensive"},
         ring),
        ("w", 2, {"building": "yes"}, box(0, 0, 20, 20)),  # the keep
        ("w", 3, {"building": "yes", "historic": "city_gate"}, box(-95, 0, -85, 10)),
        ("w", 4, {"building": "house"}, box(50, 50, 60, 60)),  # its own kind: kept
        ("w", 5, {"building": "yes"}, box(300, 300, 310, 310)),  # outside
        ("r", 6, {"historic": "castle", "ruins": "yes"}, box(1000, 0, 1100, 100)),
        ("w", 7, {"building": "yes"}, box(1010, 10, 1020, 20)),  # inside a ruin
    ]  # fmt: skip

    def named(i: int) -> str:
        return json.dumps([{"record_id": f"w{i}@1"}])

    got = landmarks.tags_for([(f"f{i}", areas[i - 1][3], named(i)) for i in (2, 3, 4, 5, 7)], areas)
    assert got["f2"] == {"building": "yes", "historic": "castle", "castle_type": "defensive"}
    assert got["f3"] == {"building": "yes", "historic": "city_gate", "castle_type": "defensive"}
    assert got["f4"] == {"building": "house"}
    assert got["f5"] == {"building": "yes"}
    assert got["f7"] == {"building": "yes", "historic": "castle", "ruins": "yes"}
    castle = {"id": "c", "match": {"historic": ["castle"]}, "exclude": {"ruins": ["yes"]}}
    hits = {f: landmarks.match([castle], t) for f, t in got.items()}
    assert [f for f, h in hits.items() if h] == ["f2"]


@pytest.mark.parametrize(
    ("pid", "tags", "want"),
    [
        ("jpn-country", {"building": "shrine"}, "temple-east-asia"),
        ("tha-country", {"building": "temple"}, "temple-theravada"),
        ("ind-south", {"building": "temple"}, "temple-south-asia"),
        ("chn-tibet", {"building": "monastery"}, "temple-himalayan"),
        ("tur-country", {"building": "mosque"}, "mosque-ottoman"),
        ("idn-country", {"building": "mosque"}, "mosque-tajug"),
        ("mli-country", {"building": "mosque"}, "mosque-sahel"),
        ("grc-country", {"building": "church"}, "church-greek"),
        ("grc-south-aegean", {"building": "chapel"}, "church-cycladic"),
    ],
)
def test_country_packs_override_the_generic_look(pid: str, tags: dict[str, str], want: str) -> None:
    pack = packs.load_pack(pid)
    hit = landmarks.match(pack["landmark_looks"], tags)
    assert hit is not None and hit[1]["id"] == want


def test_greek_churches_mainland_and_islands() -> None:
    """The white and blue church belongs to the South Aegean islands (hub #41, 27 December
    2026); the Greece pack's church is the mainland Byzantine look."""
    mainland = packs.load_pack("grc-country")["landmark_looks"][0]["look"]
    islands = packs.load_pack("grc-south-aegean")["landmark_looks"][0]["look"]
    assert mainland["roof"]["fallback_palette"][0]["colour"] == "#9a5a44"
    assert islands["roof"]["fallback_palette"][0]["colour"] == "#1a5bb5"
    assert islands["wall"]["palette"][0]["colour"] == "#f4f2ec"
