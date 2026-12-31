# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mapped pedestrian crossings as road markings (ADR 0119)."""

from __future__ import annotations

import copy
import itertools
import json
from pathlib import Path

import jsonschema
import pytest
import shapely

from three_dgeo_tiles.style import PRESETS
from three_dgeo_tiles.transport import crossings
from three_dgeo_tiles.transport.markings import Road

STYLES = Path(__file__).resolve().parents[4] / "styles"
SPEC = {"depth_m": 3.0, "bar_m": 0.5, "gap_m": 0.6, "edge_m": 0.3, "line_m": 0.3, "snap_m": 2.5}


def _road(fid: str = "r1", width: float = 8.0) -> Road:
    return Road(fid, shapely.LineString([(0, 0), (100, 0)]), width, 0)


@pytest.mark.parametrize(
    ("tags", "kind"),
    [
        ({"crossing:markings": "zebra"}, "zebra"),
        ({"crossing": "marked", "crossing:markings": "ladder"}, "zebra"),
        ({"crossing": "traffic_signals", "crossing:markings": "lines"}, "lines"),
        ({"crossing": "zebra"}, "zebra"),
        ({"crossing_ref": "zebra"}, "zebra"),
        ({"crossing": "zebra", "crossing:markings": "no"}, None),  # the newer tag wins
        ({"crossing": "marked", "crossing:markings": "yes"}, None),  # marked, but how?
        ({"crossing": "uncontrolled", "crossing:markings": "surface"}, None),
        ({"crossing": "unmarked"}, None),
        ({}, None),
    ],
)
def test_crossing_kind_from_tags(tags: dict[str, str], kind: str | None) -> None:
    assert crossings.crossing_kind(tags) == kind


def test_zebra_bars_lie_along_the_road_across_the_carriageway() -> None:
    marks = crossings.crossing_marks([("a", 40.0, 0.4, "zebra")], [_road()], SPEC)
    bars = marks["r1"]
    # 8 m road less 0.3 m at each side: 7.4 m, room for 7 bars of 0.5 m at 1.1 m
    assert len(bars) == 7
    for b in bars:
        x0, y0, x1, y1 = b.bounds
        assert x1 - x0 == pytest.approx(3.0) and y1 - y0 == pytest.approx(0.5)
        assert (x0 + x1) / 2 == pytest.approx(40.0)  # at the point, on the centreline
        assert y0 >= -3.7 - 1e-9 and y1 <= 3.7 + 1e-9
    ys = sorted((b.bounds[1] + b.bounds[3]) / 2 for b in bars)
    assert ys[3] == pytest.approx(0.0)  # centred
    assert [round(b - a, 6) for a, b in itertools.pairwise(ys)] == [1.1] * 6
    assert shapely.union_all(bars).area == pytest.approx(7 * 3.0 * 0.5)


def test_lines_are_two_bars_across_the_road() -> None:
    marks = crossings.crossing_marks([("a", 40.0, 0.0, "lines")], [_road()], SPEC)
    a, b = sorted(marks["r1"], key=lambda g: g.bounds[0])
    assert a.bounds == pytest.approx((38.5, -3.7, 38.8, 3.7))
    assert b.bounds == pytest.approx((41.2, -3.7, 41.5, 3.7))


def test_crossings_follow_a_diagonal_road() -> None:
    road = Road("d", shapely.LineString([(0, 0), (70, 70)]), 8.0, 0)
    (bar, *rest) = crossings.crossing_marks([("a", 35.0, 35.0, "zebra")], [road], SPEC)["d"]
    assert len(rest) == 6
    # the long side runs along the road
    ring = list(bar.exterior.coords)
    long_side = max(
        itertools.pairwise(ring),
        key=lambda e: shapely.Point(e[0]).distance(shapely.Point(e[1])),
    )
    dx, dy = long_side[1][0] - long_side[0][0], long_side[1][1] - long_side[0][1]
    assert abs(dx) == pytest.approx(abs(dy))


def test_far_duplicate_narrow_and_unknown_crossings_are_left_out() -> None:
    roads = [_road(), Road("lane", shapely.LineString([(0, 50), (100, 50)]), 1.4, 1)]
    points = [
        ("a", 40.0, 3.0, "zebra"),  # 3 m from the centreline: beyond snap_m
        ("b", 60.0, 0.0, "zebra"),
        ("c", 61.0, 0.0, "zebra"),  # the same crossing mapped twice
        ("d", 80.0, 0.0, "surface"),  # not a marking this module draws
        ("e", 50.0, 50.0, "zebra"),  # a lane too narrow for one bar with its margins
    ]
    marks = crossings.crossing_marks(points, roads, SPEC)
    assert list(marks) == ["r1"] and len(marks["r1"]) == 7
    assert crossings.crossing_marks(points, [], SPEC) == {}
    # the nearest road takes the crossing, and the result does not depend on the order
    again = crossings.crossing_marks(points[::-1], roads[::-1], SPEC)
    assert [g.wkt for g in again["r1"]] == [g.wkt for g in marks["r1"]]


def test_kinds_limit_what_is_drawn_and_mapped_crossings_reads_the_tags() -> None:
    only = {**SPEC, "kinds": ["zebra"]}
    assert crossings.crossing_marks([("a", 40.0, 0.0, "lines")], [_road()], only) == {}
    box = shapely.box(0, -10, 100, 10)
    records = [
        {"id": "n2", "class": "crossing", "geometry": shapely.Point(20, 0),
         "source_tags": {"crossing:markings": "zebra"}},
        {"id": "n1", "class": "crossing", "geometry": shapely.Point(10, 0),
         "source_tags": [("crossing", "traffic_signals"), ("crossing:markings", "lines")]},
        {"id": "n3", "class": "crossing", "geometry": shapely.Point(30, 0),
         "source_tags": {"crossing": "unmarked"}},
        {"id": "n4", "class": "crossing", "geometry": shapely.Point(500, 0),
         "source_tags": {"crossing": "zebra"}},  # outside
        {"id": "n5", "class": "bench", "geometry": shapely.Point(40, 0), "source_tags": {}},
        {"id": "n6", "class": "crossing", "geometry": None, "source_tags": {}},
    ]  # fmt: skip
    assert crossings.mapped_crossings(records, box) == [
        ("n1", 10.0, 0.0, "lines"),
        ("n2", 20.0, 0.0, "zebra"),
    ]


def test_areas_give_each_crossing_its_whole_rectangle() -> None:
    areas: dict[str, list[shapely.Geometry]] = {}
    points = [("a", 40.0, 0.0, "zebra"), ("b", 70.0, 0.0, "lines")]
    marks = crossings.crossing_marks(points, [_road()], SPEC, areas)
    a, b = sorted(areas["r1"], key=lambda g: g.bounds[0])
    assert a.bounds == pytest.approx((38.5, -3.7, 41.5, 3.7))
    assert b.bounds == pytest.approx((68.5, -3.7, 71.5, 3.7))
    assert shapely.union_all(marks["r1"]).within(shapely.union_all([a, b]).buffer(1e-6))


def test_style_schema_checks_crossings_and_no_style_sets_them() -> None:
    schema = json.loads((STYLES / "schema.json").read_text())
    base = json.loads((STYLES / "default.json").read_text())
    # ADR 0155: the detailed preset turns the street detail on, so it is left out
    for path in sorted(p for p in STYLES.glob("*.json") if p.stem not in PRESETS):
        if path.name != "schema.json":  # opt-in only, until the H review
            doc = json.loads(path.read_text())
            assert "crossings" not in (doc.get("road", {}).get("markings") or {}), path.name

    def with_crossings(value: dict[str, object]) -> dict[str, object]:
        doc = copy.deepcopy(base)
        doc["road"]["markings"]["crossings"] = value
        return doc

    good = {"kinds": ["zebra", "lines"], "depth_m": 3.0, "bar_m": 0.5, "gap_m": 0.6}
    jsonschema.validate(with_crossings(good), schema)
    for bad in (
        {**good, "kinds": []},
        {**good, "kinds": ["zebra", "zebra"]},
        {**good, "kinds": ["pelican"]},
        {**good, "bar_m": 2.0},
        {**good, "colour": "#ffffff"},
        {k: v for k, v in good.items() if k != "depth_m"},
    ):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(with_crossings(bad), schema)
