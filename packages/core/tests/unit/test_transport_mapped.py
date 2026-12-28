# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mapped lane counts and kerbside parking on roads (ADR 0131, feeding ADR 0129)."""

from __future__ import annotations

import json
from typing import Any

from three_dgeo_tiles.transport import mapped, parking

S = parking.settings(True)
CLASSES = ["residential", "tertiary"]


def _sp(*refs: str) -> str:
    return json.dumps({"sources": [{"record_id": r} for r in refs]}, separators=(",", ":"))


def test_derive_reads_lanes_and_each_side() -> None:
    assert mapped.derive({"lanes": "4", "parking:both": "lane"}) == {
        "lanes": 4,
        "parking_left": "lane",
        "parking_right": "lane",
    }
    # a side's own value wins over ``both``
    got = mapped.derive({"parking:both": "lane", "parking:right": "no"})
    assert got == {"parking_left": "lane", "parking_right": "no"}
    for bad in ("", "2;3", "two", "0", "1.5"):
        assert "lanes" not in mapped.derive({"lanes": bad})
    assert mapped.derive({"highway": "residential"}) == {}


def test_apply_sets_fields_by_way_id_and_counts() -> None:
    rows: dict[str, dict[str, Any]] = {
        "road:a": {"source_properties": _sp("r9@1", "w7@3")},  # a route relation first
        "road:b": {"source_properties": _sp("w8@1")},  # four lanes mapped on 6 m
        "road:c": {"source_properties": _sp("w99@1")},  # not fetched
        "road:d": {"source_properties": None},
        "rail:e": {"source_properties": _sp("w7@3")},
    }
    tags = {
        ("w", 7): json.dumps({"lanes": "2", "parking:both": "no"}),
        ("w", 8): json.dumps({"lanes": "4", "parking:left": "lane"}),
    }
    stats, changed = mapped.apply(rows, tags, {"road:a": 13.0, "road:b": 6.0})
    assert changed == {"road:a", "road:b"}
    assert rows["road:a"] == {
        "source_properties": _sp("r9@1", "w7@3"),
        "lanes": 2,
        "parking_left": "no",
        "parking_right": "no",
    }
    # the width is kept; the lane count that does not fit it is set aside and counted
    assert "lanes" not in rows["road:b"] and rows["road:b"]["parking_left"] == "lane"
    assert (
        set(rows["road:c"]) == set(rows["road:d"]) == set(rows["rail:e"]) == {"source_properties"}
    )
    assert stats == {
        "roads": 4,
        "with_tags": 2,
        "lanes": 1,
        "lanes_too_many": 1,
        "parking_left": 2,
        "parking_right": 1,
    }


def test_mapped_tags_change_the_strip_rule() -> None:
    sides = (6.5, 6.5)
    rule = parking.strip_plan({"class": "tertiary"}, 13.0, sides, CLASSES, S)
    assert rule[0] == parking.DRAWN and rule[2] == (True, True)
    # mapped "no" on both sides removes the strips; on one side keeps the other
    none = parking.strip_plan(
        {"class": "tertiary", "parking_left": "no", "parking_right": "no"}, 13.0, sides, CLASSES, S
    )
    assert none[0] == parking.MAPPED_NONE
    one = parking.strip_plan({"class": "tertiary", "parking_right": "no"}, 13.0, sides, CLASSES, S)
    assert one[0] == parking.DRAWN and one[2] == (True, False)
    # four mapped lanes leave no room on 13 m; two mapped lanes are the assumption
    four = parking.strip_plan({"class": "tertiary", "lanes": 4}, 13.0, sides, CLASSES, S)
    assert four[0] == parking.NARROW
    assert parking.strip_plan({"class": "tertiary", "lanes": 2}, 13.0, sides, CLASSES, S) == rule
    assert (
        parking.strip_plan({"class": "tertiary", "lanes": float("nan")}, 13.0, sides, CLASSES, S)
        == rule
    )
    # a one-lane street 8 m wide has room for strips that the two-lane assumption denies
    assert (
        parking.strip_plan({"class": "residential"}, 8.0, (4, 4), CLASSES, S)[0] == parking.NARROW
    )
    one_lane = parking.strip_plan({"class": "residential", "lanes": 1}, 8.0, (4, 4), CLASSES, S)
    assert one_lane[0] == parking.DRAWN


def test_the_note_says_whether_parking_is_mapped() -> None:
    from three_dgeo_tiles.transport.stage import PARKING_NOTE, PARKING_NOTE_MAPPED, parking_note

    assert parking_note({"class": "tertiary"}) == PARKING_NOTE
    assert parking_note({"parking_left": "no", "lanes": 2}) == PARKING_NOTE
    assert parking_note({"parking_right": "lane"}) == PARKING_NOTE_MAPPED
