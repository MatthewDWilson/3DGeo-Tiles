"""Car parks from Overture infrastructure and bay lines in the ground texture (issue #31)."""

from __future__ import annotations

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.features.stage import parking_class
from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.terrain.parking import bay_lines, paint, procedural_bays

SPEC = load_style().section("ground")["parking"]


def test_parking_class_keeps_ground_level_car_parks() -> None:
    assert parking_class({"class": "parking"}) == "parking"
    assert parking_class({"class": "parking_space", "level": 0}) == "parking_space"
    assert parking_class({"class": "parking", "surface": "gravel"}) == "parking_unpaved"
    assert parking_class({"class": "bicycle_parking"}) is None
    assert parking_class({"class": "parking", "level": 1}) is None
    assert parking_class({"class": "parking", "source_tags": {"parking": "multi-storey"}}) is None
    assert parking_class({"class": "parking", "source_tags": [("parking", "underground")]}) is None
    assert parking_class({"class": "parking", "height": 12.0}) is None


def test_procedural_bays_fill_the_lot_along_its_long_axis() -> None:
    lot = shapely.box(0, 0, 60, 30)  # long axis along x
    lines = procedural_bays(lot, shapely.Polygon(), SPEC)
    assert len(lines) > 40
    for ln in lines:
        (x0, y0), (x1, y1) = ln.coords
        assert x0 == pytest.approx(x1)  # separators run across the rows
        assert abs(y1 - y0) == pytest.approx(SPEC["bay_d_m"])
        assert lot.buffer(-SPEC["edge_m"] + 1e-6).contains(ln)
    xs = sorted({round(ln.coords[0][0], 6) for ln in lines})
    assert np.allclose(np.diff(xs), SPEC["bay_w_m"])


def test_procedural_bays_avoid_buildings_and_rotate() -> None:
    lot = shapely.box(0, 0, 60, 30)
    shop = shapely.box(20, 0, 40, 30)
    lines = procedural_bays(lot, shop.buffer(SPEC["obstacle_m"]), SPEC)
    assert lines and not any(ln.intersects(shop) for ln in lines)
    tilted = shapely.affinity.rotate(lot, 30, origin=(0, 0))
    rl = procedural_bays(tilted, shapely.Polygon(), SPEC)
    assert len(rl) == len(procedural_bays(lot, shapely.Polygon(), SPEC))


def test_mapped_bays_win_and_small_lots_get_none() -> None:
    lot = shapely.box(0, 0, 60, 30)
    space = shapely.box(1, 1, 3.5, 6)
    g = bay_lines([(lot, "parking"), (space, "parking_space")], shapely.Polygon(), SPEC)
    # Only the mapped bay's outline: no procedural rows in a lot with mapped bays.
    assert g.area == pytest.approx(space.length * SPEC["line_width_m"], rel=0.05)
    small = shapely.box(0, 0, 15, 15)  # 225 m2 < min_area_m2
    assert bay_lines([(small, "parking")], shapely.Polygon(), SPEC).is_empty


def test_paint_blends_by_coverage() -> None:
    rgb = np.full((10, 10, 3), 50, dtype=np.uint8)
    line = shapely.box(0, 4, 10, 5)  # one full pixel row (1 m pixels)
    out = paint(rgb, line, (0, 0, 10, 10), (250, 250, 250), 1.0)
    assert (out[5] == 250).all() and (out[0] == 50).all()
    # A third of a pixel row: one of the three supersampled rows.
    third = paint(rgb, shapely.box(0, 4, 10, 4.3), (0, 0, 10, 10), (250, 250, 250), 1.0)
    assert (third[5] == 117).all()
