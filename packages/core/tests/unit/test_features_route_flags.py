"""Route flags (ADR 0152): abandoned, unbuilt and indoor routes are left out."""

from __future__ import annotations

import json

import pytest
from shapely.geometry import LineString, MultiLineString

from three_dgeo_tiles.features import overture as ov
from three_dgeo_tiles.features.stage import RouteCount, route_rows

OUT = frozenset(ov.LEAVE_OUT_FLAGS)


def row(rules: list[dict], kind: str = "road") -> dict:
    return {
        "feature_id": f"{kind}:overture:x",
        "feature_type": kind,
        "is_bridge": any("is_bridge" in r["values"] for r in rules),
        "is_tunnel": False,
        "linear_ranges": json.dumps(ov.linear_ranges(None, rules)),
    }


LINE = LineString([(0, 0), (100, 0)])


def test_a_plain_road_is_untouched() -> None:
    count = RouteCount()
    (r,) = route_rows(row([{"values": ["is_bridge"], "between": [0.2, 0.4]}]), LINE, OUT, count)
    assert r["geometry"] == LINE and r["length_m"] == 100.0 and r["feature_id"] == "road:overture:x"
    assert count.summary(sorted(OUT))["left_out"] == {}


@pytest.mark.parametrize("flag", ov.LEAVE_OUT_FLAGS)
def test_a_wholly_flagged_route_is_left_out(flag: str) -> None:
    count = RouteCount()
    assert route_rows(row([{"values": [flag]}]), LINE, OUT, count) == []
    assert count.summary([])["left_out"] == {f"road/{flag}": {"segments": 1, "length_m": 100.0}}
    # the setting can turn the rule off
    assert len(route_rows(row([{"values": [flag]}]), LINE, frozenset(), RouteCount())) == 1


def test_a_road_unbuilt_at_one_end_keeps_its_built_part() -> None:
    count = RouteCount()
    rules = [
        {"values": ["is_under_construction"], "between": [0.6, 1.0]},
        {"values": ["is_bridge"], "between": [0.3, 0.6]},
    ]
    (r,) = route_rows(row(rules), LINE, OUT, count)
    assert list(r["geometry"].coords) == [(0.0, 0.0), (60.0, 0.0)] and r["length_m"] == 60.0
    ranges = json.loads(r["linear_ranges"])
    assert [(x["from"], x["to"], x["flags"]) for x in ranges] == [
        (0.0, 0.5, []),
        (0.5, 1.0, ["is_bridge"]),
    ]
    assert r["is_bridge"] is True and r["feature_id"] == "road:overture:x"
    assert count.left_out[("road", "is_under_construction")] == [1, pytest.approx(40.0)]


def test_a_segment_flagged_in_the_middle_is_kept_whole_and_counted() -> None:
    """Two rows would need a new form of feature id (plan §5.5)."""
    count = RouteCount()
    (r,) = route_rows(row([{"values": ["is_indoor"], "between": [0.25, 0.5]}]), LINE, OUT, count)
    assert r["geometry"] == LINE and r["feature_id"] == "road:overture:x"
    assert len(json.loads(r["linear_ranges"])) == 3
    q = count.summary([])
    assert q["kept_mid_flag"] == {"segments": 1, "length_m": 25.0} and q["left_out"] == {}


def test_a_disused_railway_is_drawn_and_counted() -> None:
    count = RouteCount()
    (r,) = route_rows(row([{"values": ["is_disused"]}], "rail"), LINE, OUT, count)
    assert r["geometry"] == LINE
    assert count.summary([])["disused_rail_drawn"] == {"segments": 1, "length_m": 100.0}
    # an abandoned railway has no track left
    assert route_rows(row([{"values": ["is_abandoned"]}], "rail"), LINE, OUT, count) == []


def test_a_multi_line_is_cut_only_when_all_of_it_is_flagged() -> None:
    multi = MultiLineString([[(0, 0), (40, 0)], [(60, 0), (100, 0)]])
    count = RouteCount()
    part = [{"values": ["is_abandoned"], "between": [0.0, 0.5]}]
    (r,) = route_rows(row(part), multi, OUT, count)
    assert r["geometry"] == multi and count.left_out == {}
    assert route_rows(row([{"values": ["is_abandoned"]}]), multi, OUT, count) == []
