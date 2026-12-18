# SPDX-License-Identifier: AGPL-3.0-or-later
"""Vegetation contexts (ADR 0073) on synthetic trees."""

from __future__ import annotations

from typing import Any

import numpy as np
import shapely

from three_dgeo_tiles.vegetation import contexts as vc

CFG: dict[str, Any] = {
    "riparian_m": 15.0,
    "street_m": 6.0,
    "street_row_m": 12.0,
    "wet_cell_share": 0.5,
    "row_gap_m": 3.0,
    "row_min_trees": 5,
    "row_min_length_m": 50.0,
    "row_max_width_m": 12.0,
    "row_window_m": 25.0,
    "row_max_spread": 0.1,
    "row_min_height_m": 6.0,
}
ROW = {k[4:]: v for k, v in CFG.items() if k.startswith("row_") and k != "row_min_trees"}


def _row(n: int = 16, step: float = 5.0, y: float = 0.0) -> np.ndarray:
    return np.c_[np.arange(n) * step, np.full(n, y)]


def _rows(xy: np.ndarray, r: float = 3.0, h: float = 10.0) -> np.ndarray:
    n = len(xy)
    return vc.row_members(xy, np.full(n, r), np.full(n, h), min_trees=5, **ROW)


def test_straight_row_is_a_row() -> None:
    assert _rows(_row()).all()


def test_l_shaped_belt_is_a_row_but_a_clump_is_not() -> None:
    leg = _row(12)
    ell = np.r_[leg, np.c_[np.full(11, leg[-1, 0]), (np.arange(1, 12) * 5.0)]]
    # trees within row_window_m of the corner are not locally straight (ADR 0073)
    assert _rows(ell).mean() > 0.65
    gx, gy = np.meshgrid(np.arange(8) * 5.0, np.arange(8) * 5.0)
    assert not _rows(np.c_[gx.ravel(), gy.ravel()]).any()


def test_short_low_or_broken_rows_are_not_rows() -> None:
    assert not _rows(_row(6)).any()  # 6 trees, about 30 m
    assert not _rows(_row(), h=4.0).any()  # a hedge, not a windbreak
    assert not _rows(_row(16, step=12.0)).any()  # crowns 6 m apart edge to edge


def test_wiggly_chain_is_not_a_row() -> None:
    t = np.arange(40) * 0.35
    xy = np.c_[t * 12.0, np.sin(t * 1.3) * 25.0]  # a gully meander
    assert _rows(xy).mean() < 0.3


def test_mapped_areas_and_reaches() -> None:
    sq = shapely.box(0, 0, 10, 10)
    areas = vc.mapped_areas(
        [
            {"class": "pitch", "subtype": "recreation", "geometry": sq},
            {"class": "wood", "subtype": "forest", "geometry": shapely.box(20, 0, 30, 10)},
            {"class": "marsh", "subtype": "wetland", "geometry": shapely.box(40, 0, 50, 10)},
            {"class": "park", "subtype": "park", "geometry": shapely.Point(0, 0)},
        ]
    )
    assert areas["park"] is not None and areas["park"].equals(sq)
    assert areas["woodland"] is not None and areas["wetland"] is not None
    water = [
        {"class": "stream", "geometry": shapely.LineString([(0, 0), (100, 0)])},
        {"class": "swimming_pool", "geometry": shapely.box(0, 50, 10, 60)},
    ]
    reach = vc.water_reach(water, 15.0)
    assert reach is not None and reach.contains(shapely.Point(50, 14))
    assert not reach.contains(shapely.Point(5, 55))
    roads = [
        {"class": "residential", "geometry": shapely.box(0, 0, 100, 8)},
        {"class": "footway", "geometry": shapely.box(0, 50, 100, 52)},
    ]
    street = vc.street_reach(roads, 6.0)
    assert street is not None and street.contains(shapely.Point(50, 13))
    assert not street.contains(shapely.Point(50, 51))
    assert vc.mapped_areas([]) == {"park": None, "woodland": None, "wetland": None}


def test_classify_order_and_labels() -> None:
    # one tree per rule, far apart, each a lone tree except the shelterbelt row
    pts = {
        "mangrove": (0, 0),
        "wetland": (1000, 0),
        "riparian": (2000, 0),
        "park": (3000, 0),
        "woodland": (4000, 0),
        "street_tree": (5000, 0),
        "garden": (6000, 0),
        "other": (7000, 0),
    }
    belt = _row(16, y=8000.0)
    xy = np.r_[np.asarray(list(pts.values()), dtype=float), belt]
    labels = [
        "open_lowrise",  # mangrove beats everything
        "open_lowrise",
        "open_lowrise",
        "open_lowrise",
        "woodland",
        "open_lowrise",
        "sparse_built",
        "agricultural",
    ] + ["agricultural"] * len(belt)
    n = len(xy)
    disc = {k: shapely.Point(v).buffer(5) for k, v in pts.items()}
    out = vc.classify(
        xy,
        np.full(n, 3.0),
        np.full(n, 10.0),
        labels,
        mangrove=disc["mangrove"],
        areas={"park": disc["park"], "woodland": None, "wetland": None},
        riparian=shapely.union_all([disc["riparian"], disc["mangrove"]]),
        street=shapely.union_all([disc["street_tree"], disc["park"]]),
        street_row=None,
        wet_cell=np.asarray([i == 1 for i in range(n)]),
        cfg=CFG,
    )
    assert out[: len(pts)] == list(pts)
    assert set(out[len(pts) :]) == {"shelterbelt"}


def test_streets_need_built_ground_and_rows_near_roads_are_avenues() -> None:
    belt = _row(16)
    n = len(belt)
    near = shapely.box(-10, -20, 100, -9)  # 9 m from the row
    args: dict[str, Any] = {
        "mangrove": None,
        "areas": {},
        "riparian": None,
        "street": near.buffer(CFG["street_m"]),
        "street_row": near.buffer(CFG["street_row_m"]),
        "wet_cell": None,
        "cfg": CFG,
    }
    r, h = np.full(n, 3.0), np.full(n, 10.0)
    assert set(vc.classify(belt, r, h, ["open_lowrise"] * n, **args)) == {"street_tree"}
    # the same row on farmland is a shelterbelt, even beside the road
    assert set(vc.classify(belt, r, h, ["agricultural"] * n, **args)) == {"shelterbelt"}
    # lone trees 9 m from the road in a suburb are gardens
    lone = belt[::4]
    assert set(vc.classify(lone, r[::4], h[::4], ["open_lowrise"] * 4, **args)) == {"garden"}
    assert vc.classify(belt[:0], r[:0], h[:0], [], **args) == []


def test_contexts_are_unique_and_end_with_other() -> None:
    assert len(set(vc.CONTEXTS)) == len(vc.CONTEXTS) and vc.CONTEXTS[-1] == "other"
    assert "sparse_built" in vc.BUILT_LABELS and "sparse_built" in vc.RURAL_LABELS
