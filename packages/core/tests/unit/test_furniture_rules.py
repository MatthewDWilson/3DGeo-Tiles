# SPDX-License-Identifier: AGPL-3.0-or-later
"""Where street furniture goes (ADR 0112)."""

from __future__ import annotations

import itertools
import math
from dataclasses import replace

import pytest
import shapely
from shapely.geometry import LineString, Point, Polygon, box

from three_dgeo_tiles.furniture import rules
from three_dgeo_tiles.style import PRESETS

SPEC = {
    "classes": {
        "street_lamp": {"default": "street_lamp", "path": "path_lamp"},
        "bench": "bench",
        "bus_stop": {"default": "bus_stop", "shelter": "bus_shelter"},
    },
    "max_move_m": 6.0,
    "face_road_within_m": 15.0,
}
LAMPS = {
    "classes": ["residential"],
    "model": "street_lamp",
    "spacing_m": 45.0,
    "setback_m": 0.7,
    "mapped_clear_m": 60.0,
    "min_gap_m": 20.0,
}
AOI = box(-10, -100, 510, 100)
ROAD = LineString([(0, 0), (500, 0)])  # runs east; 8 m wide
STREETS = ROAD.buffer(4.0, cap_style="flat")


def _road(fid: str = "road:1", cls: str = "residential", **kw: object) -> dict:
    return {"feature_id": fid, "feature_type": "road", "subtype": "road", "class": cls,
            "width_m": 8.0, "geometry": ROAD, **kw}  # fmt: skip


def _rec(rid: str, cls: str, x: float, y: float, **tags: str) -> dict:
    return {"id": rid, "class": cls, "geometry": Point(x, y), "source_tags": tags}


def test_yaw_turns_the_front_to_the_facing() -> None:
    # the front is +z, which is south in the layer frame (x east, z south)
    for east, north in ((0, -1), (1, 0), (0, 1), (-1, 0), (0.6, 0.8)):
        yaw = rules.yaw_towards(east, north)
        front_east, front_north = math.sin(yaw), -math.cos(yaw)
        assert (front_east, front_north) == pytest.approx((east, north), abs=1e-9)


def test_mapped_items_face_the_road_and_keep_their_source() -> None:
    recs = [
        _rec("b1", "bench", 100, 10),  # north of the road: faces south
        _rec("b2", "bench", 100, 60),  # far from any road: a fixed direction by id
        _rec("b3", "bench", 200, 10, direction="90"),  # tagged: faces east
        _rec("g1", "gate", 100, 10),  # not a furniture class
        _rec("o1", "bench", 600, 10),  # outside
        {"id": "a1", "class": "bench", "geometry": Polygon([(0, 0), (1, 0), (1, 1)])},
    ]
    items = rules.mapped_items(recs, SPEC, AOI, STREETS, [ROAD])
    by = {it.source_record_id: it for it in items}
    assert set(by) == {"b1", "b2", "b3"}
    assert by["b1"].facing == pytest.approx((0.0, -1.0))
    assert by["b3"].facing == pytest.approx((1.0, 0.0))
    assert math.hypot(*by["b2"].facing) == pytest.approx(1.0)
    assert all(it.source == rules.MAPPED and it.model == "bench" for it in items)
    assert by["b1"].feature_id == "furniture:overture:b1"
    assert items == rules.mapped_items(recs[::-1], SPEC, AOI, STREETS, [ROAD])  # order-free


def test_a_point_on_the_carriageway_moves_to_its_edge() -> None:
    (it,) = rules.mapped_items([_rec("l1", "street_lamp", 100, 1)], SPEC, AOI, STREETS, [ROAD])
    assert it.x == pytest.approx(100) and 4.0 < it.y < 5.0
    assert not STREETS.contains(Point(it.x, it.y))
    wide = ROAD.buffer(30.0, cap_style="flat")  # the edge is too far: dropped
    assert rules.mapped_items([_rec("l1", "street_lamp", 100, 1)], SPEC, AOI, wide, [ROAD]) == []


def test_variants_follow_the_tags_and_the_setting() -> None:
    recs = [
        _rec("l1", "street_lamp", 100, 6),
        _rec("l2", "street_lamp", 100, 80),  # away from roads: the path lamp
        _rec("s1", "bus_stop", 200, 6),
        _rec("s2", "bus_stop", 300, 6, shelter="yes"),
    ]
    by = {
        it.source_record_id: it.model for it in rules.mapped_items(recs, SPEC, AOI, STREETS, [ROAD])
    }
    assert by == {"l1": "street_lamp", "l2": "path_lamp", "s1": "bus_stop", "s2": "bus_shelter"}
    # source_tags may come as a list of pairs
    rec = {**recs[3], "source_tags": [("shelter", "yes")]}
    (it,) = rules.mapped_items([rec], SPEC, AOI, STREETS, [ROAD])
    assert it.model == "bus_shelter"


def test_street_lines_are_the_public_at_grade_streets() -> None:
    rows = [
        _road("road:1"),
        _road("road:2", cls="footway"),
        _road("road:3", is_bridge=True),
        _road("road:4", width_m=None, cls="primary"),
        {**_road("rail:1"), "feature_type": "rail"},
    ]
    got = rules.street_lines(rows, {"primary": 12.0}, 6.0)
    assert [(rid, cls, w) for rid, cls, w, _ in got] == [
        ("road:1#0", "residential", 8.0),
        ("road:4#0", "primary", 12.0),
    ]


def test_rule_lamps_stand_beside_the_road_at_the_spacing() -> None:
    streets = rules.street_lines([_road()], {}, 6.0)
    lamps = rules.rule_lamps(streets, LAMPS, AOI, [], STREETS)
    assert 10 <= len(lamps) <= 12  # 500 m at 45 m
    ys = {round(it.y, 3) for it in lamps}
    assert ys in ({4.7}, {-4.7})  # one side, 0.7 m behind the edge
    xs = sorted(it.x for it in lamps)
    assert all(b - a == pytest.approx(45.0) for a, b in itertools.pairwise(xs))
    for it in lamps:
        assert it.source == rules.RULE and it.model == "street_lamp" and it.road_id == "road:1"
        # the arm points at the road
        assert it.facing == pytest.approx((0.0, -math.copysign(1.0, it.y)))
    assert lamps == rules.rule_lamps(streets, LAMPS, AOI, [], STREETS)  # deterministic
    assert len({it.feature_id for it in lamps}) == len(lamps)


def test_rule_lamps_keep_clear_of_mapped_lamps_obstacles_and_the_edge() -> None:
    streets = rules.street_lines([_road()], {}, 6.0)
    free = rules.rule_lamps(streets, LAMPS, AOI, [], STREETS)
    near = rules.rule_lamps(streets, LAMPS, AOI, [(250.0, 5.0)], STREETS)
    assert 0 < len(near) < len(free)
    assert all(math.hypot(it.x - 250, it.y - 5) >= 60 for it in near)
    house = box(0, -20, 250, 20)  # covers both sides of the first half
    blocked = rules.rule_lamps(streets, LAMPS, AOI, [], shapely.union(STREETS, house))
    assert blocked and all(it.x > 250 for it in blocked)
    small = rules.rule_lamps(streets, LAMPS, box(0, -100, 100, 100), [], STREETS)
    assert small and all(it.x <= 100 for it in small)
    # other classes get none
    assert rules.rule_lamps(rules.street_lines([_road(cls="service")], {}, 6.0),
                            LAMPS, AOI, [], STREETS) == []  # fmt: skip


def test_rule_lamps_do_not_crowd_at_a_junction() -> None:
    cross = {**_road("road:2"), "geometry": LineString([(250, -90), (250, 90)])}
    streets = rules.street_lines([_road(), cross], {}, 6.0)
    surf = shapely.union_all([g.buffer(4.0, cap_style="flat") for *_, g in streets])
    lamps = rules.rule_lamps(streets, LAMPS, AOI, [], surf)
    pts = [(it.x, it.y) for it in lamps]
    for i, a in enumerate(pts):
        for b in pts[i + 1 :]:
            assert math.hypot(a[0] - b[0], a[1] - b[1]) >= 20.0
    assert all(not surf.contains(Point(p)) for p in pts)


SIGNS = {
    "classes": {"give_way": "give_way_sign", "stop": "stop_sign"},
    "setback_m": 0.6,
}


def test_signs_stand_beside_the_road_and_face_their_drivers() -> None:
    """ADR 0121: the mapped point is on the centreline; the sign is on the drivers'
    side of the road and faces them."""
    streets = rules.street_lines([_road()], {}, 6.0)
    recs = [
        _rec("g1", "give_way", 490, 0, direction="forward"),  # drivers going east
        _rec("g2", "give_way", 10, 0, direction="backward"),  # drivers going west
        _rec("s1", "stop", 480, 0.5),  # no tag: the nearer end is the east one
        _rec("s2", "stop", 20, 0),  # no tag: the west end
        _rec("far", "stop", 250, 30),  # not on a street
        _rec("b1", "bench", 100, 0),  # not a sign
    ]
    by = {it.source_record_id: it for it in rules.sign_items(recs, SIGNS, AOI, streets)}
    assert set(by) == {"g1", "g2", "s1", "s2"}
    # going east, the left of the road is north; the sign faces west, towards the driver
    assert (by["g1"].x, by["g1"].y) == pytest.approx((490, 4.6))
    assert by["g1"].facing == pytest.approx((-1, 0)) and by["g1"].model == "give_way_sign"
    assert (by["g2"].x, by["g2"].y) == pytest.approx((10, -4.6))
    assert by["g2"].facing == pytest.approx((1, 0))
    assert (by["s1"].x, by["s1"].y) == pytest.approx((480, 4.6)) and by["s1"].model == "stop_sign"
    assert (by["s2"].x, by["s2"].y) == pytest.approx((20, -4.6))
    assert all(it.source == rules.MAPPED and it.road_id == "road:1" for it in by.values())
    # where drivers keep right, the sign is on the other side
    right = rules.sign_items(recs[:1], SIGNS, AOI, streets, "right")[0]
    assert (right.x, right.y) == pytest.approx((490, -4.6)) and right.facing == pytest.approx(
        (-1, 0)
    )
    # a place outside the area is left out, and so is everything without streets
    assert rules.sign_items(recs[:1], SIGNS, box(0, -4, 500, 4), streets) == []
    assert rules.sign_items(recs, SIGNS, AOI, []) == []
    # the same order whatever the input order
    assert rules.sign_items(recs[::-1], SIGNS, AOI, streets) == list(
        sorted(by.values(), key=lambda it: it.feature_id)
    )


def test_bicycle_parking_takes_one_stand_for_a_small_capacity() -> None:
    spec = {
        **SPEC,
        "classes": {"bicycle_parking": {"default": "bike_rack", "single": "bike_stand"}},
    }
    recs = [
        _rec("p1", "bicycle_parking", 100, 6, capacity="2"),
        _rec("p2", "bicycle_parking", 110, 6, capacity="10"),
        _rec("p3", "bicycle_parking", 120, 6),
        _rec("p4", "bicycle_parking", 130, 6, capacity="some"),
    ]
    by = {
        it.source_record_id: it.model for it in rules.mapped_items(recs, spec, AOI, STREETS, [ROAD])
    }
    assert by == {"p1": "bike_stand", "p2": "bike_rack", "p3": "bike_rack", "p4": "bike_rack"}
    plain = {**SPEC, "classes": {"bicycle_parking": "bike_rack"}}
    assert {it.model for it in rules.mapped_items(recs, plain, AOI, STREETS, [ROAD])} == {
        "bike_rack"
    }


def test_style_schema_checks_signs_and_no_style_sets_them() -> None:
    import json

    import jsonschema

    from three_dgeo_tiles.style import default_style_path

    styles = default_style_path().parent
    schema = json.loads((styles / "schema.json").read_text())
    # ADR 0155: the detailed preset turns the street detail on, so it is left out
    for path in sorted(p for p in styles.glob("*.json") if p.stem not in PRESETS):
        if path.name != "schema.json":
            furn = json.loads(path.read_text()).get("furniture", {})
            assert "signs" not in furn, path.name
            assert not {"give_way", "stop", "bicycle_parking"} & set(furn.get("classes", {}))
    doc = json.loads(default_style_path().read_text())
    doc["furniture"] = {
        "roughness": 0.7,
        "classes": {"bicycle_parking": {"default": "bike_rack", "single": "bike_stand"}},
        "max_move_m": 6.0,
        "face_road_within_m": 15.0,
        "signs": SIGNS,
    }
    jsonschema.validate(doc, schema)
    for bad in (
        {**SIGNS, "side": "left"},
        {**SIGNS, "classes": {}},
        {**SIGNS, "classes": {"bench": "bench"}},
        {k: v for k, v in SIGNS.items() if k != "setback_m"},
        {**SIGNS, "x": 1},
    ):
        doc["furniture"]["signs"] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)


SIGNALS = {"setback_m": 0.5}
CROSS = LineString([(250, -200), (250, 0)])  # meets ROAD's middle from the south; 6 m wide


def _signal_streets() -> list:
    west = {**_road("road:w"), "geometry": LineString([(0, 0), (250, 0)])}
    east = {**_road("road:e"), "geometry": LineString([(250, 0), (500, 0)])}
    south = {**_road("road:s"), "geometry": CROSS, "width_m": 6.0}
    return rules.street_lines([west, east, south], {}, 6.0)


def test_a_signal_with_a_direction_stands_at_its_stop_line() -> None:
    """ADR 0122: as a sign, beside the road on the drivers' side, facing them."""
    streets = _signal_streets()
    tall = box(-10, -300, 510, 100)
    recs = [
        _rec("t1", "traffic_signals", 240, 0, **{"traffic_signals:direction": "forward"}),
        _rec("t2", "traffic_signals", 260, 0, direction="backward"),
        _rec("t3", "traffic_signals", 100, 0, **{"traffic_signals:direction": "both"}),
        _rec("far", "traffic_signals", 100, 50),
        _rec("g1", "give_way", 120, 0, direction="forward"),
    ]
    items = rules.signal_items(recs, SIGNALS, tall, streets, "traffic_signal")
    by = {it.feature_id.split("overture:")[1]: it for it in items}
    assert set(by) == {"t1", "t2", "t3:0", "t3:1"}
    assert (by["t1"].x, by["t1"].y) == pytest.approx((240, 4.5))  # going east: north side
    assert by["t1"].facing == pytest.approx((-1, 0)) and by["t1"].model == "traffic_signal"
    assert (by["t2"].x, by["t2"].y) == pytest.approx((260, -4.5))
    assert by["t2"].facing == pytest.approx((1, 0))
    assert {(round(by[k].y, 1), by[k].facing[0]) for k in ("t3:0", "t3:1")} == {
        (4.5, -1),
        (-4.5, 1),
    }
    assert all(it.cls == "traffic_signals" and it.source == rules.MAPPED for it in items)
    assert {it.source_record_id for it in items} == {"t1", "t2", "t3"}
    # where traffic keeps right the pole is on the other side
    (right,) = rules.signal_items(recs[:1], SIGNALS, tall, streets, "traffic_signal_us", "right")
    assert (right.x, right.y) == pytest.approx((240, -4.5)) and right.model == "traffic_signal_us"
    assert rules.signal_items(recs, SIGNALS, tall, [], "traffic_signal") == []


def test_a_signal_at_a_junction_gives_each_approach_a_pole() -> None:
    streets = _signal_streets()
    tall = box(-10, -300, 510, 100)
    spec = {**SIGNALS, "stop_back_m": 3.0}
    items = rules.signal_items(
        [_rec("j1", "traffic_signals", 250, 0)], spec, tall, streets, "traffic_signal"
    )
    assert len(items) == 3 and len({it.feature_id for it in items}) == 3
    by = {it.road_id: it for it in items}
    # from the west: 3 m before the 8 m wide street's edge... the widest other street
    assert (by["road:w"].x, by["road:w"].y) == pytest.approx((243, 4.5))
    assert by["road:w"].facing == pytest.approx((-1, 0))
    assert (by["road:e"].x, by["road:e"].y) == pytest.approx((257, -4.5))
    assert by["road:e"].facing == pytest.approx((1, 0))
    # from the south, going north: the left is west; 3 m before the 8 m road's edge
    assert (by["road:s"].x, by["road:s"].y) == pytest.approx((246.5, -7))
    assert by["road:s"].facing == pytest.approx((0, -1))
    # stop_back_m defaults to 2
    default = rules.signal_items(
        [_rec("j1", "traffic_signals", 250, 0)], SIGNALS, tall, streets, "traffic_signal"
    )
    assert {round(it.x, 1) for it in default if it.road_id == "road:w"} == {244.0}
    # mid-street with no direction (a signal crossing): one pole for each way
    mid = rules.signal_items(
        [_rec("m1", "traffic_signals", 100, 0)], SIGNALS, tall, streets, "traffic_signal"
    )
    assert sorted((it.x, round(it.y, 1)) for it in mid) == [(100, -4.5), (100, 4.5)]


def test_style_schema_checks_signals_and_no_style_sets_them() -> None:
    import json

    import jsonschema

    from three_dgeo_tiles.style import default_style_path

    styles = default_style_path().parent
    schema = json.loads((styles / "schema.json").read_text())
    for path in sorted(styles.glob("*.json")):
        if path.name != "schema.json":
            furn = json.loads(path.read_text()).get("furniture", {})
            assert "signals" not in furn, path.name
    doc = json.loads(default_style_path().read_text())
    doc["furniture"] = {
        "roughness": 0.7,
        "classes": {"bench": "bench"},
        "max_move_m": 6.0,
        "face_road_within_m": 15.0,
        "signals": {"setback_m": 0.5, "stop_back_m": 2.0, "model": "traffic_signal_fr"},
    }
    jsonschema.validate(doc, schema)
    for bad in (
        {},
        {"setback_m": -1},
        {"setback_m": 0.5, "side": "left"},
        {"setback_m": 0.5, "model": 3},
    ):
        doc["furniture"]["signals"] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)


def test_no_shipped_style_names_the_small_object_classes() -> None:
    import json

    from three_dgeo_tiles.style import default_style_path

    new = {
        "fire_hydrant",
        "post_box",
        "drinking_water",
        "vending_machine",
        "information",
        "recycling",
        "waste_disposal",
        "charging_station",
        "street_cabinet",
        "utility_pole",
    }
    styles = default_style_path().parent
    for path in sorted(styles.glob("*.json")):
        if path.name != "schema.json":
            classes = json.loads(path.read_text()).get("furniture", {}).get("classes", {})
            assert not new & set(classes), path.name


GATES = {
    "classes": {
        "gate": {"default": "gate", "wide": "gate_wide"},
        "lift_gate": "lift_gate",
        "block": "barrier_block",
    }
}


def test_gates_lie_across_the_way_they_close() -> None:
    """ADR 0125: the point stays on the centreline; the front faces along the way."""
    from shapely.geometry import LineString

    ways = [
        ("road:foot#0", "footway", LineString([(0, 0), (0, 50)])),
        ("road:svc#0", "service", LineString([(0, 0), (100, 0)])),
    ]
    tall = Polygon([(-10, -10), (110, -10), (110, 60), (-10, 60)])
    recs = [
        _rec("g1", "gate", 40.3, 0.2),  # on the service road
        _rec("g2", "gate", 0.1, 30),  # on the footway
        _rec("g3", "gate", 50, 20),  # on no way
        _rec("l1", "lift_gate", 80, 0),
        _rec("b1", "block", 0, 45),
        _rec("x1", "bench", 20, 0),  # not a gate class
        _rec("g4", "gate", 200, 0),  # outside
    ]
    items = {it.source_record_id: it for it in rules.gate_items(recs, GATES, tall, ways)}
    assert sorted(items) == ["b1", "g1", "g2", "l1"]
    g1, g2 = items["g1"], items["g2"]
    assert (g1.model, round(g1.x, 1), g1.y) == ("gate_wide", 40.3, 0.0)
    assert g1.facing == pytest.approx((1.0, 0.0)) and g1.road_id == "road:svc"
    assert (g2.model, g2.x, g2.y) == ("gate", 0.0, 30.0)
    assert g2.facing == pytest.approx((0.0, 1.0))
    assert items["l1"].model == "lift_gate" and items["b1"].model == "barrier_block"
    # a wider snap takes nothing more here; a narrower one drops the offset gate
    tight = rules.gate_items(recs, {**GATES, "snap_m": 0.1}, tall, ways)
    assert "g1" not in {it.source_record_id for it in tight}
    assert rules.gate_items(recs, GATES, tall, []) == []
    # at a junction both ways are as near: the first by id is taken, whatever the order
    at_node = [_rec("j1", "gate", 0, 0)]
    for order in (ways, ways[::-1]):
        (it,) = rules.gate_items(at_node, GATES, tall, order)
        assert (it.road_id, it.model) == ("road:foot", "gate")


def test_way_lines_keep_the_minor_classes() -> None:
    from shapely.geometry import LineString

    rows = [
        {"feature_type": "road", "feature_id": "road:b", "class": "service",
         "geometry": LineString([(0, 0), (10, 0)])},
        {"feature_type": "road", "feature_id": "road:a", "class": "footway",
         "geometry": LineString([(0, 5), (10, 5)])},
        {"feature_type": "water", "feature_id": "water:1", "class": "river",
         "geometry": LineString([(0, 9), (10, 9)])},
    ]  # fmt: skip
    got = rules.way_lines(rows)
    assert [(rid, cls) for rid, cls, _ in got] == [("road:a#0", "footway"), ("road:b#0", "service")]


def test_style_schema_checks_gates_and_no_style_sets_them() -> None:
    import json

    import jsonschema

    from three_dgeo_tiles.style import default_style_path

    styles = default_style_path().parent
    schema = json.loads((styles / "schema.json").read_text())
    for path in sorted(styles.glob("*.json")):
        if path.name != "schema.json":
            furn = json.loads(path.read_text()).get("furniture", {})
            assert "gates" not in furn, path.name
    doc = json.loads(default_style_path().read_text())
    doc["furniture"] = {
        "roughness": 0.7,
        "classes": {"bench": "bench"},
        "max_move_m": 6.0,
        "face_road_within_m": 15.0,
        "gates": {**GATES, "snap_m": 1.0},
    }
    jsonschema.validate(doc, schema)
    for bad in ({}, {"classes": {}}, {"classes": {"bench": "bench"}}, {**GATES, "snap_m": 9}):
        doc["furniture"]["gates"] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)


def test_a_sign_or_signal_near_a_junction_never_stands_in_the_crossing_road() -> None:
    """The review agent's finding (#305): a sign is set back from its own road only, so
    near a junction it could land in the road that crosses it. It moves back along its
    own road until it is clear, keeping its side and its facing."""
    streets = _signal_streets()
    tall = box(-10, -300, 510, 100)
    # the south arm (6 m wide) meets the east-west road (8 m wide, so its south edge is
    # at y = -4); drivers on it go north, and their side (left) is west: x = 246.4
    surfaces = shapely.union_all([g.buffer(w / 2, cap_style="flat") for _, _, w, g in streets])
    stop = _rec("s1", "stop", 250, -1.0)  # mapped 1 m from the junction: in the main road
    (plain,) = rules.sign_items([stop], SIGNS, tall, streets)
    assert (plain.x, plain.y) == pytest.approx((246.4, -1.0)) and surfaces.contains(
        Point(plain.x, plain.y)
    )
    (moved,) = rules.sign_items([stop], SIGNS, tall, streets, surfaces=surfaces)
    assert moved.x == pytest.approx(246.4) and moved.facing == plain.facing
    assert -5.0 <= moved.y <= -4.3 and surfaces.distance(Point(moved.x, moved.y)) >= 0.3 - 1e-9
    # a sign already clear stays where it was
    clear = _rec("s2", "stop", 250, -30.0)
    assert rules.sign_items([clear], SIGNS, tall, streets, surfaces=surfaces) == rules.sign_items(
        [clear], SIGNS, tall, streets
    )
    # a signal with a direction, the same
    sig = _rec("t1", "traffic_signals", 250, -2.0, direction="forward")
    (before,) = rules.signal_items([sig], SIGNALS, tall, streets, "traffic_signal")
    (after,) = rules.signal_items(
        [sig], SIGNALS, tall, streets, "traffic_signal", surfaces=surfaces
    )
    assert surfaces.contains(Point(before.x, before.y))
    assert after.x == pytest.approx(before.x) and after.facing == before.facing
    assert after.y < -4.2 and surfaces.distance(Point(after.x, after.y)) >= 0.25 - 1e-9
    # nowhere clear within reach (the whole area is carriageway): left out
    assert rules.sign_items([stop], SIGNS, tall, streets, surfaces=tall) == []


def test_a_rule_lamp_keeps_to_the_road_side_of_a_footpath() -> None:
    """The review agent's finding (#305): lamps stood in the middle of footpaths."""
    streets = rules.street_lines([_road()], {}, 6.0)
    spec = {**LAMPS, "setback_m": 2.5}
    lamps = rules.rule_lamps(streets, spec, AOI, [], Polygon())
    off = abs(lamps[0].y)
    assert off == pytest.approx(6.5)
    # a 2 m path on each side of the road, its middle where the lamps would stand
    paths = shapely.union_all(
        [LineString([(0, s * off), (500, s * off)]).buffer(1.0, cap_style="flat") for s in (1, -1)]
    )
    moved = rules.rule_lamps(streets, spec, AOI, [], Polygon(), paths)
    assert len(moved) == len(lamps)
    for a, b in zip(lamps, moved, strict=True):
        assert b.x == pytest.approx(a.x) and b.facing == a.facing and b.feature_id == a.feature_id
        # between the kerb (4 m) and the path's road edge (5.5 m)
        assert not paths.contains(Point(b.x, b.y)) and 5.0 <= abs(b.y) <= 5.5 + 1e-9
    # a path that runs to the kerb: the lamp stands at the path's road side
    wide = ROAD.buffer(12.0, cap_style="flat").difference(STREETS)
    at_kerb = rules.rule_lamps(streets, spec, AOI, [], Polygon(), wide)
    assert len(at_kerb) == len(lamps)
    assert all(abs(it.y) == pytest.approx(4.0 + rules.LAMP_KERB_M) for it in at_kerb)
    # no footpath there: nothing changes
    assert rules.rule_lamps(streets, spec, AOI, [], Polygon(), box(0, 50, 500, 60)) == lamps
    # the surfaces come from the mapped foot classes, at their own or their class's width
    foot = {
        **_road("road:f", "footway"),
        "geometry": LineString([(0, 10), (100, 10)]),
        "width_m": None,
    }
    surf = rules.foot_surfaces([_road(), foot], {"footway": 2.0}, 6.0)
    assert surf.bounds == pytest.approx((0, 9, 100, 11))


def test_a_shelter_across_a_raised_footpath_edge_moves_off_the_path() -> None:
    """The review agent's finding (#305): the raised footpath ran through the shelter."""
    path = LineString([(0, 6), (500, 6)]).buffer(1.0, cap_style="flat")  # y from 5 to 7
    blocked = STREETS  # the road, y from -4 to 4
    shelter = rules.Item("f:s", "bus_stop", "bus_shelter", 100.0, 7.5, (0.0, -1.0), rules.MAPPED)
    pole = rules.Item("f:p", "bus_stop", "bus_stop", 120.0, 6.0, (0.0, -1.0), rules.MAPPED)
    moved, same = rules.off_raised_paths([shelter, pole], path, blocked)
    assert same == pole  # a pole can stand on the path
    # straight back, away from the road it faces: its front edge clear of the path
    assert moved.x == 100.0 and moved.facing == shelter.facing and moved.feature_id == "f:s"
    assert 7.95 <= moved.y <= 8.25
    # a building behind it: it moves forwards, between the road and the path
    wall = box(0, 8.6, 500, 20)
    narrow = LineString([(0, 7.5), (500, 7.5)]).buffer(0.5, cap_style="flat")  # y from 7 to 8
    (fwd,) = rules.off_raised_paths([shelter], narrow, shapely.union_all([blocked, wall]))
    assert fwd.x == 100.0 and 4.95 <= fwd.y <= 6.05
    # nowhere to go: it stays; already clear: it stays; no raised path: nothing changes
    assert rules.off_raised_paths([shelter], path, box(-10, -100, 510, 100)) == [shelter]
    clear = replace(shelter, y=12.0)
    assert rules.off_raised_paths([clear], path, blocked) == [clear]
    assert rules.off_raised_paths([shelter], Polygon(), blocked) == [shelter]
    # never onto another item (the review agent, #307: a shelter moved onto a cycle
    # rack): with a rack behind it and the road in front, it stays for its pad
    rack = rules.Item("f:r", "bicycle_parking", "bike_rack", 100.5, 9.2, (0.0, -1.0), rules.MAPPED)
    stay, same = rules.off_raised_paths([shelter, rack], path, blocked)
    assert stay == shelter and same == rack
    # a rack well to the side is no obstacle
    aside = replace(rack, x=110.0)
    moved2, _ = rules.off_raised_paths([shelter, aside], path, blocked)
    assert moved2 == moved


def test_a_sign_on_a_short_street_part_moves_outwards() -> None:
    """Kaiapoi, 29 December 2026: 6 of 17 signals were left out, because the short
    street part between two junctions ended before a place back along it was clear."""
    line = LineString([(0, 0), (6, 0)])  # a 6 m part, 7 m wide, running east
    # a slip road beside it covers the first place and every place back along it
    slip = LineString([(-5, 5), (11, 5)]).buffer(2.0, cap_style="flat")
    surfaces = shapely.union_all([line.buffer(3.5, cap_style="flat"), slip])
    first = rules._beside(line, 5.0, True, 7.0, 1.0, 1.0)
    assert first is not None and first[:2] == pytest.approx((5.0, 4.5))
    x, y, way = rules._beside_clear(line, 5.0, True, 7.0, 1.0, 1.0, surfaces)  # type: ignore[misc]
    assert (x, way) == (pytest.approx(5.0), (1.0, 0.0))
    assert y == pytest.approx(7.5)  # the first place 0.5 m beyond the slip road's far edge
    assert shapely.distance(surfaces, Point(x, y)) >= 0.5 - 1e-9
    # with roads everywhere it is still left out
    assert rules._beside_clear(line, 5.0, True, 7.0, 1.0, 1.0, box(-50, -50, 50, 50)) is None
