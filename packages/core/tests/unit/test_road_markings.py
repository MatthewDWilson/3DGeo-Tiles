"""Road markings (ADR 0032)."""

from __future__ import annotations

import shapely

from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.transport.markings import marking_lines, road_markings

SPEC = load_style().section("road")["markings"]
LINE = shapely.LineString([(0, 0), (100, 0)])


def test_schemes() -> None:
    assert marking_lines({"class": "service"}, 6.0, SPEC) == []
    assert marking_lines({"class": "residential"}, 4.0, SPEC) == []  # too narrow
    assert marking_lines({"class": "residential"}, 7.0, SPEC) == [(0.0, "dashed")]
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
    g = road_markings(LINE, {"class": "residential"}, 7.0, SPEC)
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
