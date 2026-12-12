"""Street surfaces guide buildings and trees (issue #31, ADR 0035)."""

from __future__ import annotations

import json

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.layout import (
    EDGE_CLEARANCE_M,
    off_street,
    street_share,
    street_surfaces,
)

WIDTHS = {"residential": 8.0, "primary": 12.0}


def _road(cls: str, line: shapely.LineString, **kw: object) -> dict[str, object]:
    return {"feature_type": "road", "subtype": "road", "class": cls, "geometry": line, **kw}


def test_street_surfaces_skip_minor_rail_and_structures() -> None:
    line = shapely.LineString([(0, 0), (100, 0)])
    ranges = json.dumps(
        [
            {"from": 0.0, "to": 0.5, "flags": [], "level": 0},
            {"from": 0.5, "to": 1.0, "flags": ["is_bridge"], "level": 1},
        ]
    )
    link = json.dumps(
        [{"from": 0.0, "to": 1.0, "flags": ["is_link", "is_under_construction"], "level": 0}]
    )
    rows = [
        _road("residential", line),
        _road("service", shapely.LineString([(0, 50), (100, 50)])),
        {"feature_type": "rail", "subtype": "rail", "class": "standard_gauge", "geometry": line},
        _road("primary", shapely.LineString([(0, 100), (100, 100)]), linear_ranges=ranges),
        _road("residential", shapely.LineString([(0, 200), (50, 200)]), linear_ranges=link),
    ]
    u = street_surfaces(rows, WIDTHS, 6.0)
    # residential 100 m x 8 m, the at-grade half of the primary (50 m x 12 m), and the
    # link under construction (50 m x 8 m): links and works are built as roads
    assert u.area == pytest.approx(800 + 600 + 400)
    assert not shapely.contains_xy(u, 50, 50)  # service road: never a street
    assert not shapely.contains_xy(u, 75, 100)  # bridge range left out


def test_street_share_of_footprints() -> None:
    streets = shapely.box(0, -4, 100, 4)
    on = shapely.box(10, -4, 20, 4)  # all on the street
    half = shapely.box(30, 0, 40, 8)  # half on it
    off = shapely.box(50, 10, 60, 20)
    np.testing.assert_allclose(street_share([on, half, off], streets), [1.0, 0.5, 0.0])
    np.testing.assert_allclose(street_share([on], shapely.Polygon()), [0.0])


def test_off_street_moves_trunks_beside_the_street_or_drops_them() -> None:
    streets = shapely.box(0, -4, 100, 4)
    assert off_street(50, 10, streets, 6.0) == (50, 10, 0.0)
    x, y, d = off_street(50, 3, streets, 6.0)  # type: ignore[misc]
    assert (x, y) == pytest.approx((50, 4 + EDGE_CLEARANCE_M))
    assert d == pytest.approx(1 + EDGE_CLEARANCE_M)
    assert not shapely.contains_xy(streets, x, y)
    assert off_street(50, 0, shapely.box(0, -20, 100, 20), 6.0) is None  # 20 m in
