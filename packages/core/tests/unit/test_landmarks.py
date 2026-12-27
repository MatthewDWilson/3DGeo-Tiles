# SPDX-License-Identifier: AGPL-3.0-or-later
"""Landmark looks from OSM tags (ADR 0133): ids, tag lookup, matching, the schema."""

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


SHIPPED_LANDMARKS = {"gbr-northern-england": ["fortified-masonry"]}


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
