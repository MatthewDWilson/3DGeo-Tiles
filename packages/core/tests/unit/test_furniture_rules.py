# SPDX-License-Identifier: AGPL-3.0-or-later
"""Where street furniture goes (ADR 0112)."""

from __future__ import annotations

import itertools
import math

import pytest
import shapely
from shapely.geometry import LineString, Point, Polygon, box

from three_dgeo_tiles.furniture import rules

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
    "side": "left",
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
    right = rules.sign_items(recs[:1], {**SIGNS, "side": "right"}, AOI, streets)[0]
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
    for path in sorted(styles.glob("*.json")):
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
        {**SIGNS, "side": "middle"},
        {**SIGNS, "classes": {}},
        {**SIGNS, "classes": {"bench": "bench"}},
        {k: v for k, v in SIGNS.items() if k != "setback_m"},
        {**SIGNS, "x": 1},
    ):
        doc["furniture"]["signs"] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)
