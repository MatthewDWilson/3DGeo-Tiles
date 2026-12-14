# SPDX-License-Identifier: AGPL-3.0-or-later
"""Road markings (ADR 0032)."""

from __future__ import annotations

import shapely

from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.transport.markings import Road, junction_marks, marking_lines, road_markings

SPEC = load_style().section("road")["markings"]
LINE = shapely.LineString([(0, 0), (100, 0)])


def test_schemes() -> None:
    assert marking_lines({"class": "service"}, 6.0, SPEC) == []
    assert marking_lines({"class": "residential"}, 4.0, SPEC) == []  # too narrow
    # Issue #31: local roads get edge lines too.
    assert sorted(k for _, k in marking_lines({"class": "residential"}, 7.0, SPEC)) == [
        "dashed",
        "solid",
        "solid",
    ]
    no_edges = {k: v for k, v in SPEC.items() if k != "local_edges_min_m"}
    assert marking_lines({"class": "residential"}, 7.0, no_edges) == [(0.0, "dashed")]
    col = marking_lines({"class": "tertiary"}, 10.0, SPEC)
    assert sorted(k for _, k in col) == ["dashed", "solid", "solid"]
    art = marking_lines({"class": "primary"}, 16.0, SPEC)
    assert sum(k == "lane" for _, k in art) == 2  # two lanes each way
    mot = marking_lines({"class": "motorway"}, 14.0, SPEC)
    assert sum(k == "solid" for _, k in mot) == 2 and sum(k == "lane" for _, k in mot) >= 2
    assert all(abs(o) < 7.0 for o, _ in mot)
    link = marking_lines({"class": "primary", "subclass": "link"}, 8.0, SPEC)
    assert [k for _, k in link] == ["solid", "solid"]


def test_dashed_centre_line_geometry() -> None:
    centre_only = {k: v for k, v in SPEC.items() if k != "local_edges_min_m"}
    g = road_markings(LINE, {"class": "residential"}, 7.0, centre_only)
    period = SPEC["dash_m"] + SPEC["gap_m"]
    assert len(getattr(g, "geoms", [g])) == int((100 - SPEC["dash_m"]) // period) + 1
    assert abs(g.area - len(g.geoms) * SPEC["dash_m"] * SPEC["line_width_m"]) < 1e-6
    minx, miny, maxx, _ = g.bounds
    assert abs(miny + SPEC["line_width_m"] / 2) < 1e-9 and minx > 0 and maxx < 100
    # Pattern is centred: equal margins at both ends.
    assert abs(minx - (100 - maxx)) < 1e-6


def test_edges_inside_the_road() -> None:
    road = LINE.buffer(5.0, cap_style="flat")
    g = road_markings(LINE, {"class": "tertiary"}, 10.0, SPEC)
    assert road.contains(g)
    assert g.area > 2 * 100 * SPEC["line_width_m"] * 0.99


def test_t_junction_mouth_and_give_way() -> None:
    """Issue #31: a side road ending at a main road: the main road's edge line on that
    side is cut at the mouth, and the side road gives way across its left half."""
    main = Road("main", shapely.LineString([(-100, 0), (100, 0)]), 12.0, 3)
    side = Road("side", shapely.LineString([(0, 60), (0, 0)]), 8.0, 6)  # driving south
    mouths, give = junction_marks([main, side], SPEC)
    assert set(give) == {"side"}
    gw = give["side"][0]
    minx, miny, maxx, maxy = gw.bounds
    # Before the main road's edge (y = 6), within the side road, on its left (east,
    # driving south) half.
    assert miny > 6.0 and maxy < 6.0 + SPEC["junctions"]["give_way"]["setback_m"] + 0.5
    assert minx >= -0.01 and maxx <= 4.0
    g = road_markings(main.line, {"class": "secondary"}, 12.0, SPEC, mouths.get("main"))
    north_edge = shapely.LineString([(-100, 5.65), (100, 5.65)]).buffer(0.1)
    south_edge = shapely.LineString([(-100, -5.65), (100, -5.65)]).buffer(0.1)
    assert not g.intersection(north_edge).intersects(shapely.Point(0, 5.65))
    assert g.intersection(south_edge).intersects(shapely.Point(0, -5.65))
    assert g.intersection(north_edge).intersects(shapely.Point(30, 5.65))


def test_continuation_is_not_a_junction() -> None:
    a = Road("a", shapely.LineString([(0, 0), (50, 0)]), 8.0, 6)
    b = Road("b", shapely.LineString([(50, 0), (100, 0)]), 8.0, 6)
    assert junction_marks([a, b], SPEC) == ({}, {})


def test_equal_t_split_at_the_node() -> None:
    """Three equal roads at a T, the through road split at the node: the stem gives way."""
    w = Road("w", shapely.LineString([(-50, 0), (0, 0)]), 8.0, 6)
    e = Road("e", shapely.LineString([(0, 0), (50, 0)]), 8.0, 6)
    s = Road("s", shapely.LineString([(0, -50), (0, 0)]), 8.0, 6)
    _, give = junction_marks([w, e, s], SPEC)
    assert set(give) == {"s"}


def test_give_way_on_the_right_where_traffic_keeps_right() -> None:
    """Zurich and Luxembourg (``traffic_side: right``): the give-way line covers the
    right half of the approach (west, driving south). METHODS review."""
    from three_dgeo_tiles import crs

    main = Road("main", shapely.LineString([(-100, 0), (100, 0)]), 12.0, 3)
    side = Road("side", shapely.LineString([(0, 60), (0, 0)]), 8.0, 6)
    before = crs.region().id
    try:
        assert crs.set_region("ch").traffic_side == "right"
        _, give = junction_marks([main, side], SPEC)
    finally:
        crs.set_region(before)
    minx, _, maxx, _ = give["side"][0].bounds
    assert minx >= -4.0 and maxx <= 0.01
