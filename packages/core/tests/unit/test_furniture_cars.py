# SPDX-License-Identifier: AGPL-3.0-or-later
"""Parked cars in car-park bays (ADR 0116)."""

from __future__ import annotations

import math

import pytest
import shapely
import shapely.affinity
from shapely.geometry import box

from three_dgeo_tiles.furniture import cars
from three_dgeo_tiles.furniture import models as fm

SPEC = {"occupancy": 0.6}
AOI = box(-100, -100, 300, 300)
NONE = shapely.Polygon()


def _row_of_spaces(n: int = 20) -> list[cars.Lot]:
    """``n`` mapped bays 2.5 m by 5 m side by side, inside one car park."""
    lots: list[cars.Lot] = [("lot", box(-5, -5, 2.5 * n + 5, 15), "parking", False)]
    lots += [
        (f"s{k:02d}", box(2.5 * k, 0, 2.5 * k + 2.5, 5), "parking_space", False) for k in range(n)
    ]
    return lots


def test_mapped_bays_and_no_generated_ones_where_spaces_are_mapped() -> None:
    lots = _row_of_spaces()
    lots.append(("bus", box(0, 30, 3.2, 42), "parking_space", True))  # a bus bay
    got = cars.bays(lots, NONE, SPEC, generated=True)
    assert len(got) == 20 and {k for _, _, k in got} == {"mapped"}
    assert all(r.area == pytest.approx(12.5, rel=0.01) for _, r, _ in got)


def test_generated_bays_only_when_asked_and_where_none_is_mapped() -> None:
    lot: list[cars.Lot] = [("big", box(0, 0, 60, 40), "parking", False)]
    assert cars.bays(lot, NONE, SPEC, generated=False) == []
    got = cars.bays(lot, NONE, SPEC, generated=True)
    assert len(got) > 40 and {k for _, _, k in got} == {"generated"}
    for _, r, _ in got:
        assert r.area == pytest.approx(12.5, rel=0.01) and box(0, 0, 60, 40).contains(r)
    # a small or unpaved car park gets none
    assert cars.bays([("s", box(0, 0, 10, 10), "parking", False)], NONE, SPEC, True) == []
    assert cars.bays([("u", box(0, 0, 60, 40), "parking_unpaved", False)], NONE, SPEC, True) == []


def test_cars_fill_a_share_of_the_bays_and_sit_inside_them() -> None:
    got = cars.bays(_row_of_spaces(200), NONE, SPEC, generated=False)
    items, kinds = cars.parked_cars(got, SPEC, AOI.buffer(1000))
    assert 0.5 < len(items) / 200 < 0.7
    assert set(kinds.values()) == {"mapped"} and set(kinds) == {i.feature_id for i in items}
    rects = {f"furniture:rule:car:{k}": r for k, r, _ in got}
    table = fm.model_table()
    for it in items:
        assert it.cls == "parked_car" and it.source == "rule"
        assert table[it.model]["class"] == "parked_car"
        shape = it.model.split("_")[1]
        d = fm.CAR_SHAPES[shape]
        assert math.hypot(*it.facing) == pytest.approx(1.0)
        assert abs(it.facing[1]) > 0.99  # along the bay (north-south here)
        fx, fy = it.facing
        car = shapely.Polygon(
            [
                (it.x + sx * fx * d["l"] / 2 - sy * fy * d["w"] / 2,
                 it.y + sx * fy * d["l"] / 2 + sy * fx * d["w"] / 2)
                for sx, sy in ((1, 1), (1, -1), (-1, -1), (-1, 1))
            ]
        )  # fmt: skip
        # across the bay a car stays inside; a long one may stick out of an end a little
        assert rects[it.feature_id].buffer(cars.OVERHANG_M / 2 + 0.1).contains(car), it
        assert d["l"] <= 5.0 + cars.OVERHANG_M
    # the same bays give the same cars; more shapes and colours than one
    again, _ = cars.parked_cars(list(reversed(got)), SPEC, AOI.buffer(1000))
    assert again == items
    assert len({i.model for i in items}) > 10
    assert {i.facing[1] > 0 for i in items} == {True, False}


def test_weights_limits_and_the_area() -> None:
    got = cars.bays(_row_of_spaces(60), NONE, SPEC, generated=False)
    spec = {"occupancy": 1.0, "shapes": {"van": 1}, "colours": {"red": 1}}
    items, _ = cars.parked_cars(got, spec, AOI)
    assert {i.model for i in items} == {"car_van_red"}
    short = [(k, shapely.affinity.scale(r, yfact=0.9), kind) for k, r, kind in got]
    items, _ = cars.parked_cars(short, spec, AOI)
    assert {i.model for i in items} == {"car_hatch_red"}  # a 5.0 m van does not fit 4.5 m
    assert cars.parked_cars(got, {"occupancy": 0.0}, AOI)[0] == []
    assert (
        cars.parked_cars(got, spec, box(0, 0, 25, 5))[0]
        and len(cars.parked_cars(got, spec, box(0, 0, 25, 5))[0]) == 10
    )
    narrow = [("n:0", box(0, 0, 1.8, 5), "mapped"), ("m:0", box(0, 0, 2.5, 3.5), "mapped")]
    assert cars.parked_cars(narrow, spec, AOI)[0] == []
