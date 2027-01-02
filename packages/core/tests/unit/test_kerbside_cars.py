# SPDX-License-Identifier: AGPL-3.0-or-later
"""Parked cars in kerbside parking strips (ADR 0134)."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import pyarrow.parquet as pq
import shapely
from shapely.geometry import LineString

from three_dgeo_tiles.furniture import cars
from three_dgeo_tiles.furniture.stage import FurnitureStage
from three_dgeo_tiles.pipeline import runner
from three_dgeo_tiles.transport import parking
from three_dgeo_tiles.transport.stage import _write_bays

S = parking.settings(True)
LINE = LineString([(0, 0), (100, 0)])  # heading east: its left side is north


def _bays(**kw: Any) -> list[tuple[str, Any, tuple[float, float]]]:
    return parking.strip_bays(LINE, 13.0, 2.2, (True, True), S, **kw)


def test_bays_fill_each_strip_between_its_line_and_the_road_edge() -> None:
    bays = _bays()
    # 100 m less 6 m clear at each end: 14 bays of 6 m a side
    assert [k for k, _, _ in bays] == [f"L:{i}" for i in range(14)] + [f"R:{i}" for i in range(14)]
    for key, rect, _ in bays:
        x0, y0, x1, y1 = rect.bounds
        assert round(x1 - x0, 6) == 6.0 and round(y1 - y0, 6) == 2.2
        assert (round(y0, 6), round(y1, 6)) == ((4.3, 6.5) if key[0] == "L" else (-6.5, -4.3))
        assert x0 >= 6.0 and x1 <= 94.0
    left = shapely.union_all([r for k, r, _ in bays if k[0] == "L"])
    assert round(left.area, 3) == round(14 * 6 * 2.2, 3)  # they do not overlap
    # the bay marks that are drawn stand at the ends of these bays
    marks = shapely.union_all(
        parking.strip_marks(LINE, 13.0, 2.2, (True, True), S, bays=True, line_width=0.15,
                            kerb_inset=0.35)
    )  # fmt: skip
    assert marks.intersects(shapely.Point(bays[0][1].bounds[0], 5.0).buffer(0.1))


def test_cars_face_the_way_the_traffic_beside_them_goes() -> None:
    facing = {k: f for k, _, f in _bays()}
    assert facing["L:0"] == (1.0, 0.0) and facing["R:0"] == (-1.0, -0.0)
    right = {k: f for k, _, f in _bays(traffic_side="right")}
    assert right["L:0"] == (-1.0, -0.0) and right["R:0"] == (1.0, 0.0)


def test_one_side_and_keep_out_areas() -> None:
    assert {k[0] for k, _, _ in parking.strip_bays(LINE, 13.0, 2.2, (False, True), S)} == {"R"}
    cut = _bays(mouths=shapely.box(40, -7, 60, 7))
    assert len(cut) < len(_bays())
    assert not shapely.union_all([r for _, r, _ in cut]).intersects(shapely.box(41, -7, 59, 7))
    assert parking.strip_bays(LineString([(0, 0), (15, 0)]), 13.0, 2.2, (True, True), S) == []


def _kerbside(n: int = 28) -> list[cars.Bay]:
    return [(f"road:x:{k}", rect, cars.KERBSIDE, f) for k, rect, f in _bays()][:n]


def test_kerbside_bays_take_their_own_share_and_cars_point_along_the_kerb() -> None:
    within = shapely.box(-10, -10, 110, 10)
    items, kinds = cars.parked_cars(_kerbside(), {"occupancy": 0.0, "kerbside": 1.0}, within)
    assert len(items) == 28 and set(kinds.values()) == {"kerbside"}
    for it in items:
        north = it.y > 0
        assert abs(abs(it.y) - 5.4) <= 0.13  # in the strip, a little off its centre line
        assert (it.facing[0] > 0.99) is north and abs(it.facing[1]) < 0.04
    none, _ = cars.parked_cars(_kerbside(), {"occupancy": 1.0, "kerbside": 0.0}, within)
    assert none == []
    some, _ = cars.parked_cars(_kerbside(), {"occupancy": 0.0, "kerbside": 0.5}, within)
    assert 5 < len(some) < 23
    again, _ = cars.parked_cars(_kerbside(), {"occupancy": 0.0, "kerbside": 0.5}, within)
    assert some == again  # the same cars every time


def test_the_bay_table_round_trips_sorted(tmp_path: Path) -> None:
    rows = [(f"road:x:{k}", "road:x", rect, f) for k, rect, f in _bays()]
    path = tmp_path / "_parking_bays.parquet"
    _write_bays(rows[::-1], path)
    t = pq.read_table(path)
    assert t.column_names == ["bay", "road", "facing_x", "facing_y", "geometry"]
    assert t.column("bay").to_pylist() == sorted(r[0] for r in rows)
    first = path.read_bytes()
    _write_bays(rows, path)
    assert path.read_bytes() == first

    res = SimpleNamespace(dir=tmp_path, outputs={"parking_bays": {"file": path.name}})
    got, road_of = FurnitureStage._kerbside_bays(res)
    assert len(got) == 28 and got[0][2] == cars.KERBSIDE and len(got[0]) == 4
    assert set(road_of) == {b[0] for b in got} and len(set(road_of.values())) == 1
    assert FurnitureStage._kerbside_bays(None) == ([], {})
    assert FurnitureStage._kerbside_bays(SimpleNamespace(dir=tmp_path, outputs={})) == ([], {})


def test_the_fingerprint_counts_the_table_by_content_and_only_when_it_exists(
    tmp_path: Path,
) -> None:
    stage = SimpleNamespace(optional_upstream_outputs={"transport": "parking_bays"})
    plain = SimpleNamespace(optional_upstream_outputs={})
    without = {"transport": SimpleNamespace(dir=tmp_path, outputs={"tileset": "tileset.json"})}
    # no table: nothing is added, so the fingerprint is what it was before ADR 0134
    assert (
        runner._side_tables(stage, None, without) == {} == runner._side_tables(plain, None, without)
    )
    assert runner._side_tables(stage, None, {}) == {}

    path = tmp_path / "_parking_bays.parquet"
    rows = [(f"road:x:{k}", "road:x", rect, f) for k, rect, f in _bays()]
    _write_bays(rows, path)
    having = {
        "transport": SimpleNamespace(dir=tmp_path, outputs={"parking_bays": {"file": path.name}})
    }
    a = runner._side_tables(stage, None, having)
    assert list(a["side_tables"]) == ["transport.parking_bays"]
    assert runner._side_tables(stage, None, having) == a  # the same bays, the same fingerprint
    _write_bays(rows[:-1], path)
    assert runner._side_tables(stage, None, having) != a  # it follows the bays' bytes
    assert FurnitureStage.optional_upstream_outputs == {"transport": "parking_bays"}
    # a stage that does not want the table for this build: nothing, though it exists
    off = SimpleNamespace(
        optional_upstream_outputs={"transport": "parking_bays"},
        side_tables_wanted=lambda ctx: False,
    )
    assert runner._side_tables(off, None, having) == {}
    on = SimpleNamespace(
        optional_upstream_outputs={"transport": "parking_bays"},
        side_tables_wanted=lambda ctx: True,
    )
    assert runner._side_tables(on, None, having) == runner._side_tables(stage, None, having)


def test_the_furniture_stage_wants_the_bays_only_with_the_kerbside_key(
    monkeypatch: Any,
) -> None:
    from three_dgeo_tiles.furniture import stage as fstage

    def style(section: Any) -> Any:
        return lambda ctx: SimpleNamespace(section=lambda name: section)

    monkeypatch.setattr(fstage, "enabled", lambda ctx: True)
    for section, want in (
        ({"parked_cars": {"occupancy": 0.5, "kerbside": 0.6}}, True),
        ({"parked_cars": {"occupancy": 0.5, "kerbside": 0.0}}, True),
        ({"parked_cars": {"occupancy": 0.5}}, False),
        ({}, False),
    ):
        monkeypatch.setattr(fstage, "style_of", style(section))
        assert FurnitureStage().side_tables_wanted(None) is want
    monkeypatch.setattr(fstage, "enabled", lambda ctx: False)
    assert FurnitureStage().side_tables_wanted(None) is False


def test_no_kerbside_car_at_a_corner_or_a_bus_stop() -> None:
    """The review agent's finding (#305): cars stood in bays where a side street joins
    and at bus stops."""
    kerb: list[cars.Bay] = [(f"r1:{k}", rect, cars.KERBSIDE, f) for k, rect, f in _bays()]
    road_of = {b[0]: "r1" for b in kerb}
    main = LINE.buffer(6.5, cap_style="flat")
    # the same street carries on under another feature id: not a corner
    on = LineString([(100, 0), (200, 0)]).buffer(6.5, cap_style="flat")
    # a side street joins from the north at x = 50, 6 m wide
    side = LineString([(50, 6.5), (50, 80)]).buffer(3.0, cap_style="flat")
    streets = [("r1", "High Street", main), ("r2", "High Street", on), ("r3", "Mill Lane", side)]
    kept = cars.kerbside_clear(kerb, road_of, streets, [])
    gone = {b[0] for b in kerb} - {b[0] for b in kept}
    # only bays on the north side, within 6 m of the side street (x from 47 to 53)
    assert gone and all(k.startswith("r1:L") for k in gone)
    for b in kerb:
        x0, _, x1, _ = b[1].bounds
        near = b[0].startswith("r1:L") and x1 > 41.0 and x0 < 59.0
        assert (b[0] in gone) == near
    # a street with no name counts by its feature id
    close = LineString([(97, 0), (200, 0)]).buffer(6.5, cap_style="flat")
    assert (
        cars.kerbside_clear(kerb, road_of, [streets[0], ("r2", "High Street", close)], []) == kerb
    )
    unnamed = cars.kerbside_clear(kerb, road_of, [("r1", None, main), ("r2", None, close)], [])
    assert len(unnamed) == len(kerb) - 2  # the last bay on each side
    # a bus stop on the south side clears the bays within 6 m of it
    at_stop = cars.kerbside_clear(kerb, road_of, streets[:1], [(20.0, -7.0)])
    lost = {b[0] for b in kerb} - {b[0] for b in at_stop}
    assert lost and all(k.startswith("r1:R") for k in lost)
    assert all(b[1].distance(shapely.Point(20.0, -7.0)) >= cars.KERB_STOP_M for b in at_stop)
    # nothing near: nothing changes, in the same order
    assert cars.kerbside_clear(kerb, road_of, streets[:2], []) == kerb
    assert cars.kerbside_clear([], {}, streets, []) == []
