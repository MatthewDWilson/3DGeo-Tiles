# SPDX-License-Identifier: AGPL-3.0-or-later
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


def _sides(poly: shapely.Polygon) -> tuple[float, float]:
    p = np.asarray(poly.exterior.coords)[:3]
    s = sorted([float(np.hypot(*(p[1] - p[0]))), float(np.hypot(*(p[2] - p[1])))])
    return s[1], s[0]


def test_mapped_spaces_are_straight_and_at_most_6m() -> None:
    """#43: never curved; a 12 m one-bay-wide space is two spaces end to end; a mapped
    row of 10 m x 5 m is four bays side by side."""
    from shapely import affinity

    from three_dgeo_tiles.terrain.parking import regular_spaces

    single = affinity.rotate(shapely.box(0, 0, 5.0, 2.5), 30, origin=(0, 0))
    assert len(regular_spaces(single, 2.5)) == 1
    double = affinity.rotate(shapely.box(0, 0, 12.0, 2.5), 30, origin=(0, 0))
    parts = regular_spaces(double, 2.5)
    assert len(parts) == 2 and all(abs(_sides(q)[0] - 6.0) < 1e-6 for q in parts)
    row = shapely.box(0, 0, 10.0, 5.0)
    parts = regular_spaces(row, 2.5)
    assert len(parts) == 4 and all(abs(_sides(q)[1] - 2.5) < 1e-6 for q in parts)
    # A curved outline (an arc-ended stall) becomes a rectangle: four straight sides.
    curvy = shapely.box(0, 0, 5.0, 2.5).union(shapely.Point(5.0, 1.25).buffer(1.25))
    (r,) = regular_spaces(curvy, 2.5)
    assert len(r.exterior.coords) == 5
    assert abs(shapely.area(shapely.union_all(parts)) - row.area) < 1e-6


def test_large_vehicle_spaces_are_not_split() -> None:
    """The human on #43: skip the split where OSM tags the space for large vehicles."""
    import json

    from shapely.geometry import box

    from three_dgeo_tiles.terrain.parking import large_vehicle, regular_spaces

    def props(**tags: str) -> str:
        return json.dumps({"source_tags": tags})

    assert large_vehicle(props(parking_space="bus"))
    assert large_vehicle(props(parking_space="hgv"))
    assert large_vehicle(props(hgv="designated"))
    assert not large_vehicle(props(parking_space="normal"))
    assert not large_vehicle(None) and not large_vehicle("not json")
    bay = box(0, 0, 3.5, 13.0)  # a 13 m bus bay
    assert len(regular_spaces(bay, 2.5)) == 3
    (whole,) = regular_spaces(bay, 2.5, large=True)
    assert abs(whole.area - bay.area) < 1e-6


def _curved_row(n: int = 8, r_in: float = 20.0, depth: float = 5.0, w_in: float = 2.4):
    """Mapped bays around a curve: wedges between radii r_in and r_in + depth, each
    w_in wide on the inner arc (so wider on the outer one), sharing their side edges."""
    step = w_in / r_in
    out = []
    for i in range(n):
        a0, a1 = i * step, (i + 1) * step
        r_out = r_in + depth
        out.append(
            shapely.Polygon(
                [
                    (r_in * np.cos(a0), r_in * np.sin(a0)),
                    (r_out * np.cos(a0), r_out * np.sin(a0)),
                    (r_out * np.cos(a1), r_out * np.sin(a1)),
                    (r_in * np.cos(a1), r_in * np.sin(a1)),
                ]
            )
        )
    return out


def test_bays_on_a_curve_never_overlap_and_join_on_the_inner_curve() -> None:
    from three_dgeo_tiles.terrain.parking import mapped_bays, regular_spaces

    row = _curved_row()
    w = SPEC["bay_w_m"]
    before = [regular_spaces(g, w)[0] for g in row]
    # The old rectangles overlap their neighbours (the reported bug).
    assert max(before[i].intersection(before[i + 1]).area for i in range(len(row) - 1)) > 0.05
    after = mapped_bays([(g, False) for g in row], w)
    assert len(after) == len(row)
    for i, (g, b) in enumerate(zip(row, after, strict=True)):
        assert g.buffer(1e-6).covers(b)  # inside its mapped bay
        assert b.area > 0.8 * 2.4 * 5.0
        for j in range(i + 1, len(after)):
            assert b.intersection(after[j]).area < 1e-6  # never overlap
    # Neighbours meet on the inner curve and leave a gap on the outer one.
    for i in range(len(row) - 1):
        gap = after[i].distance(after[i + 1])
        assert gap < 1e-6
        ang = (i + 1) * 2.4 / 20.0
        inner_pt = shapely.Point(20.0 * np.cos(ang), 20.0 * np.sin(ang))
        assert after[i].distance(inner_pt) < 0.05 and after[i + 1].distance(inner_pt) < 0.05
        outer_pt = shapely.Point(25.0 * np.cos(ang), 25.0 * np.sin(ang))
        assert after[i].distance(outer_pt) > 0.2


def test_straight_rows_of_mapped_bays_are_unchanged() -> None:
    from three_dgeo_tiles.terrain.parking import mapped_bays, regular_spaces

    row = [shapely.box(2.5 * i, 0, 2.5 * (i + 1), 5) for i in range(6)]
    w = SPEC["bay_w_m"]
    after = mapped_bays([(g, False) for g in row], w)
    before = [r for g in row for r in regular_spaces(g, w)]
    assert all(a.equals(b) for a, b in zip(after, before, strict=True))
    lines = bay_lines([(g, "parking_space") for g in row], shapely.Polygon(), SPEC)
    # Shared edges are drawn once: the union is no larger than the distinct edges.
    edges = shapely.union_all([shapely.boundary(g) for g in row])
    assert lines.area == pytest.approx(edges.length * SPEC["line_width_m"], rel=0.05)


def test_angled_bays_keep_their_mapped_parallelogram() -> None:
    from three_dgeo_tiles.terrain.parking import inner_anchored, regular_spaces

    # An echelon bay is a parallelogram; when its rectangle overlaps a neighbour's, the
    # replacement is the mapped parallelogram itself, not a sliver across its diagonal.
    for shear in (1.0, 2.5, 4.0):
        g = shapely.Polygon([(0, 0), (3.0, 0), (3.0 + shear, 4.5), (shear, 4.5)])
        b = inner_anchored(g, regular_spaces(g, SPEC["bay_w_m"])[0])
        assert b.symmetric_difference(g).area < 0.02
