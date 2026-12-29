# SPDX-License-Identifier: AGPL-3.0-or-later
"""Kerbside parking strips on measured streets (ADR 0129)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import jsonschema
import pandas as pd
import pytest
import shapely
from shapely.geometry import LineString

from three_dgeo_tiles import layout
from three_dgeo_tiles.pipeline.runner import load_pipeline_config
from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.transport import parking
from three_dgeo_tiles.transport.markings import marking_lines
from three_dgeo_tiles.transport.stage import PARKING_NOTE, TransportStage, style_config

ROOT = Path(__file__).resolve().parents[4]
ROAD = json.loads((ROOT / "styles/default.json").read_text())["road"]
SPEC = ROAD["markings"]
#: the transport stage's settings, as a build has them
CFG = style_config(load_pipeline_config()["transport"], load_style())
S = parking.settings(True)
assert S is not None
CLASSES = ["residential", "secondary", "tertiary", "unclassified"]
LINE = LineString([(0, 0), (100, 0)])


def plan(width: float, sides: Any = (6.0, 6.0), **rec: Any) -> tuple[str, float, tuple[bool, bool]]:
    return parking.strip_plan({"class": "residential", **rec}, width, sides, CLASSES, S)


def test_settings() -> None:
    assert parking.settings(None) is None and parking.settings(False) is None
    assert parking.settings(True) == parking.DEFAULTS
    assert parking.settings({"strip_m": 2.5})["strip_m"] == 2.5


def test_a_strip_needs_a_measured_street_with_room_on_evenly_placed_sides() -> None:
    assert plan(12.0, None)[0] == parking.NOT_MEASURED
    assert plan(10.0)[0] == parking.NARROW  # 1.75 m a side beside two 3.25 m lanes
    assert plan(10.5) == (parking.DRAWN, 2.0, (True, True))
    assert plan(13.0) == (parking.DRAWN, 2.2, (True, True))  # never wider than strip_m
    assert plan(13.0, (7.2, 5.8))[0] == parking.LOPSIDED
    assert plan(13.0, (7.0, 6.0))[0] == parking.DRAWN
    assert plan(13.0, **{"class": "service"})[0] == parking.UNMARKED_CLASS


def test_mapped_parking_wins() -> None:
    assert plan(13.0, parking_left="no") == (parking.DRAWN, 2.2, (False, True))
    assert plan(13.0, parking_left="no", parking_right="separate")[0] == parking.MAPPED_NONE
    assert plan(13.0, parking_left=float("nan"))[2] == (True, True)
    # mapped parking puts a strip on a class that gets none by rule, where there is room
    svc = {"class": "service", "parking_right": "lane"}
    assert plan(13.0, **svc)[0] == parking.DRAWN
    assert plan(9.0, **svc)[0] == parking.NARROW


def marks(**kw: Any) -> list[Any]:
    args: dict[str, Any] = {"bays": False, "line_width": 0.15, "kerb_inset": 0.35}
    return parking.strip_marks(LINE, 13.0, 2.2, kw.pop("on", (True, True)), S, **{**args, **kw})


def test_strip_lines_lie_a_strip_in_from_each_edge_and_stop_before_junctions() -> None:
    g = shapely.union_all(marks())
    x0, y0, x1, y1 = g.bounds
    assert y1 == pytest.approx(13.0 / 2 - 2.2 + 0.075) and y0 == pytest.approx(-y1)
    assert x0 >= 6.0 and x1 <= 94.0  # end_clear_m back from both ends
    dashed, solid = g.area, shapely.union_all(marks()).area
    solid = shapely.union_all(
        parking.strip_marks(
            LINE, 13.0, 2.2, (True, True), {**S, "line": "solid"},
            bays=False, line_width=0.15, kerb_inset=0.35,
        )
    ).area  # fmt: skip
    assert solid == pytest.approx(2 * 88 * 0.15) and 0.4 * solid < dashed < 0.6 * solid
    left_only = shapely.union_all(marks(on=(True, False)))
    assert left_only.bounds[1] > 0  # left of the direction of the line
    through = shapely.union_all(marks(at_junction=(False, False)))
    assert through.bounds[0] < 1.0 and through.bounds[2] > 99.0
    assert marks(on=(False, False)) == []
    assert parking.strip_marks(
        LineString([(0, 0), (15, 0)]), 13.0, 2.2, (True, True), S,
        bays=False, line_width=0.15, kerb_inset=0.35,
    ) == []  # fmt: skip


def test_bays_and_mouths() -> None:
    plain, bays = shapely.union_all(marks()), shapely.union_all(marks(bays=True))
    assert bays.area > plain.area
    # a bay mark reaches from the strip line to the edge line
    assert bays.bounds[3] == pytest.approx(13.0 / 2 - 0.35)
    ticks = shapely.difference(bays, plain.buffer(0.01))
    n = sum(1 for p in getattr(ticks, "geoms", [ticks]) if p.area > 0.05)
    assert n == 2 * (88 // 6 + 1)
    mouth = shapely.box(40, 0, 60, 10)
    cut = shapely.union_all(marks(bays=True, mouths=mouth))
    assert not cut.intersects(shapely.box(41, 1, 59, 9))
    assert cut.intersects(shapely.box(41, -9, 59, -1))  # the other side is untouched


def test_junction_ends() -> None:
    lines = {
        "a": LineString([(0, 0), (50, 0)]),
        "b": LineString([(50, 0), (100, 0)]),  # continues a
        "c": LineString([(100, 0), (150, 0)]),
        "d": LineString([(100, 0), (100, 50)]),  # three roads meet at (100, 0)
        "e": LineString([(25, -30), (25, 0)]),  # ends on the middle of a
    }
    ends = parking.junction_ends(lines)
    assert ends["a"] == (True, False)  # a dead end, then a plain continuation
    assert ends["b"] == (False, True)
    assert ends["c"][0] and ends["d"][0] and ends["e"] == (True, True)


def test_lane_lines_leave_the_strip_alone() -> None:
    row = {"class": "secondary"}
    plain = marking_lines(row, 15.0, SPEC)
    assert sum(k == "lane" for _, k in plain) == 2
    assert sum(k == "lane" for _, k in marking_lines(row, 15.0, SPEC, (2.2, 2.2))) == 0
    assert marking_lines(row, 15.0, SPEC, (0.0, 0.0)) == plain
    # a strip on the left only: the right side keeps its two lanes and its lane line
    one = [o for o, k in marking_lines(row, 15.0, SPEC, (2.2, 0.0)) if k == "lane"]
    assert one == [o for o, k in plain if k == "lane" and o < 0]


def roads(parking_spec: Any = True, sides: Any = None, **rec: Any) -> tuple[dict, dict]:
    from three_dgeo_tiles.transport.markings import Road

    cfg = {"markings": {**SPEC, **({"parking": parking_spec} if parking_spec else {})}}
    rows = {"r1": {"class": "tertiary", **rec}, "r2": {"class": "residential"}}
    rs = [Road("r1", LINE, 13.0, 0), Road("r2", LineString([(0, 50), (100, 50)]), 7.0, 1)]
    stats: dict[str, Any] = {}
    out = TransportStage._parking_strips(rows, rs, cfg, {}, sides, stats)
    return out, stats


def test_stage_draws_strips_only_when_the_style_asks_and_counts_them() -> None:
    assert roads(None, {"r1": (6.5, 6.5)}) == ({}, {})
    out, stats = roads(True, {"r1": (6.5, 6.5)})
    assert list(out) == ["r1"] and out["r1"][0] == (2.2, 2.2) and stats["roads"] == 1
    assert stats["length_m"] == {"drawn": 100.0, "not_measured": 100.0}
    assert stats["lopsided_share"] == 0.0
    out, stats = roads(True, {"r1": (8.0, 5.0)})
    assert out == {} and stats["lopsided_share"] == 1.0
    assert roads(True, {"r1": (6.5, 6.5)}, is_bridge=True)[0] == {}
    one_side = roads(True, {"r1": (6.5, 6.5)}, parking_right="no")[0]
    assert one_side["r1"][0] == (2.2, 0.0)
    assert roads(True, None)[1]["lopsided_share"] is None


def test_markings_report_the_roads_with_strips() -> None:
    import shapely as sh

    rows = {
        "r1": {"feature_id": "r1", "class": "tertiary", "geometry": LINE, "width_m": 13.0},
        "r2": {
            "feature_id": "r2",
            "class": "residential",
            "geometry": LineString([(0, 50), (100, 50)]),
        },
    }
    halo = sh.box(-10, -10, 110, 60)

    def run(parking_spec: Any) -> tuple[dict[str, str], set[str]]:
        cfg = {**CFG, "markings": {**SPEC, **({"parking": parking_spec} if parking_spec else {})}}
        fids: set[str] = set()
        marks = TransportStage._markings(rows, cfg, halo, (), None, {"r1": (6.5, 6.5)}, {}, fids)
        return marks, fids

    off, none = run(None)
    on, fids = run(True)
    assert none == set() and fids == {"r1"}
    # the product's metadata rows say so too, on the roads with strips only
    placed = {f: [("cell", sh.box(0, 0, 1, 1))] for f in rows}
    grid = SimpleNamespace(tile_id=lambda cell: "t0")
    comp = {
        r["feature_id"]: r["reconstruction_method"]
        for r in TransportStage._companion(
            rows, placed, {}, {}, CFG, grid, strip_fids=frozenset(fids)
        )
    }
    assert comp["r1"].endswith(PARKING_NOTE) and PARKING_NOTE not in comp["r2"]
    assert off["r2"] == on["r2"]  # a street without strips is untouched
    area = lambda w: sh.from_wkb(bytes.fromhex(w)).area  # noqa: E731
    assert area(on["r1"]) > area(off["r1"])


def test_street_sides_reads_new_files_and_tolerates_old_ones(tmp_path: Path) -> None:
    def terrain(frame: pd.DataFrame) -> SimpleNamespace:
        frame.to_parquet(tmp_path / "street_widths.parquet", index=False)
        return SimpleNamespace(dir=tmp_path, outputs={"street_widths": "street_widths.parquet"})

    old = pd.DataFrame({"feature_id": ["a"], "width_m": [12.0]})
    assert layout.street_sides(terrain(old)) == {}
    new = old.assign(left_m=[6.5], right_m=[5.5])
    assert layout.street_sides(terrain(new)) == {"a": (6.5, 5.5)}
    assert layout.street_sides(SimpleNamespace(dir=tmp_path, outputs={})) == {}
    assert layout.street_sides(None) == {}


def test_schema_takes_the_key_and_no_shipped_style_sets_it() -> None:
    schema = json.loads((ROOT / "styles/schema.json").read_text())
    for value in (True, {"strip_m": 2.4, "line": "solid", "bay_classes": ["tertiary"]}):
        style = json.loads((ROOT / "styles/default.json").read_text())
        style["road"]["markings"]["parking"] = value
        jsonschema.validate(style, schema)
    style["road"]["markings"]["parking"] = {"width": 2}
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(style, schema)
    for path in sorted((ROOT / "styles").glob("*.json")):
        if path.name != "schema.json":
            assert "parking" not in (
                json.loads(path.read_text()).get("road", {}).get("markings") or {}
            )


def test_strips_stop_either_side_of_a_marked_crossing() -> None:
    import shapely as sh

    from three_dgeo_tiles.transport.markings import Road

    cfg = {"markings": {**SPEC, "parking": True}}
    rows = {"r1": {"class": "tertiary"}}
    rs = [Road("r1", LINE, 13.0, 0)]
    crossing = sh.box(48, -6.5, 52, 6.5)  # a crossing's rectangle, 4 m deep, mid-road

    def marks(crossings: Any) -> Any:
        out = TransportStage._parking_strips(rows, rs, cfg, {}, {"r1": (6.5, 6.5)}, {}, crossings)
        return sh.union_all(out["r1"][1])

    plain, cut = marks(None), marks({"r1": [crossing]})
    # end_clear_m either side, less half a line width: a bay mark may end the strip
    clear = sh.box(48 - 6 + 0.1, -6.5, 52 + 6 - 0.1, 6.5)
    assert plain.intersects(crossing) and not cut.intersects(clear)
    assert cut.area < plain.area  # the bays are set out again in each part


def test_strips_keep_clear_of_a_joining_street_and_of_a_bus_stop() -> None:
    """The review agent's finding (#305): strips and their bays ran up to the mouth of
    a side street that joins part-way along, and past bus stops."""
    s = parking.settings(True)
    side = LineString([(50, 0), (50, 80)])  # joins from the north (the left), 7 m wide
    clear = parking.keep_clear(LINE, 13.0, [(side, 7.0)], [], s)
    assert clear is not None
    # the left strip is clear from 6 m before the side street's edge to 6 m after it
    x0, y0, x1, y1 = clear.bounds
    assert (round(x0, 6), round(x1, 6)) == (40.5, 59.5) and y0 >= -1e-9 and y1 >= 6.5
    kw: dict[str, Any] = {"at_junction": (True, True), "mouths": clear}
    bays = parking.strip_bays(LINE, 13.0, 2.2, (True, True), s, **kw)
    left = [r for k, r, _ in bays if k[0] == "L"]
    right = [r for k, r, _ in bays if k[0] == "R"]
    assert len(right) == 14 and 0 < len(left) < 14
    for r in left:
        assert r.bounds[2] <= 40.5 + 1e-6 or r.bounds[0] >= 59.5 - 1e-6
    marks = shapely.union_all(
        parking.strip_marks(LINE, 13.0, 2.2, (True, False), s, bays=True, line_width=0.1,
                            kerb_inset=0.3, **kw)
    )  # fmt: skip
    assert not marks.intersects(shapely.box(40.6, 0, 59.4, 7))
    # a street that crosses clears both sides; a plain continuation clears nothing
    cross = LineString([(50, -80), (50, 80)])
    both = parking.keep_clear(LINE, 13.0, [(cross, 7.0)], [], s)
    assert both is not None and both.bounds[1] < -6 and both.bounds[3] > 6
    on = LineString([(100, 0), (200, 0)])
    assert parking.keep_clear(LINE, 13.0, [(on, 13.0)], [], s, (True, False)) is None
    # at an end that is a junction: 6 m from the joining street's edge, not from the node
    end = LineString([(100, -80), (100, 80)])
    at_end = parking.keep_clear(LINE, 13.0, [(end, 10.0)], [], s)
    assert at_end is not None and round(at_end.bounds[0], 6) == 89.0
    # a bus stop at the right kerb: 6 m either way, that side only; a far one: nothing
    stop = parking.keep_clear(LINE, 13.0, [], [(30.0, -8.0)], s)
    assert stop is not None and stop.bounds[3] <= 1e-9
    assert (round(stop.bounds[0], 6), round(stop.bounds[2], 6)) == (24.0, 36.0)
    assert parking.keep_clear(LINE, 13.0, [], [(30.0, -30.0)], s) is None
    # the keys are settings: 0 turns a clearance off
    off = {**s, "corner_clear_m": 0.0, "stop_clear_m": 0.0}
    narrow = parking.keep_clear(LINE, 13.0, [(side, 7.0)], [(30.0, -8.0)], off)
    assert narrow is not None and (narrow.bounds[0], narrow.bounds[2]) == (46.5, 53.5)


def test_the_stage_clears_strips_at_a_side_street_and_a_bus_stop() -> None:
    from three_dgeo_tiles.transport.markings import Road

    cfg = {"markings": {**SPEC, "parking": True}}
    rows = {"r1": {"class": "tertiary"}, "r2": {"class": "residential"}}
    rs = [Road("r1", LINE, 13.0, 0), Road("r2", LineString([(50, 0), (50, 80)]), 7.0, 1)]
    sides = {"r1": (6.5, 6.5)}

    def run(stops: Any = ()) -> list:
        bays: list = []
        TransportStage._parking_strips(rows, rs, cfg, {}, sides, None, None, bays, stops)
        return bays

    alone: list = []
    TransportStage._parking_strips(rows, rs[:1], cfg, {}, sides, None, None, alone)
    with_side = run()
    assert len(alone) == 28 and len(with_side) < 28
    assert all(not b[2].intersects(shapely.box(40.6, 0, 59.4, 7)) for b in with_side)
    with_stop = run([(30.0, -8.0)])
    assert len(with_stop) < len(with_side)
    assert all(b[2].distance(shapely.Point(30.0, -8.0)) >= 6.0 for b in with_stop)


def test_an_unmarked_side_street_clears_the_strip_and_a_driveway_does_not() -> None:
    """The Phase 2 agent's review: the joining street is often of a class that gets no
    markings, so it is taken from every at-grade road, not from the marked ones."""
    from three_dgeo_tiles.transport.markings import Road

    cfg = {**ROAD, "markings": {**SPEC, "parking": True}}
    side = LineString([(50, 0), (50, 80)])
    sides = {"r1": (6.5, 6.5)}

    def run(cls: str, **rec: Any) -> tuple[list, dict]:
        rows = {
            "r1": {"class": "tertiary", "geometry": LINE},
            "x": {"class": cls, "geometry": side, **rec},
        }
        bays: list = []
        stats: dict[str, Any] = {}
        TransportStage._parking_strips(
            rows, [Road("r1", LINE, 13.0, 0)], cfg, {}, sides, stats, None, bays
        )
        return bays, stats

    assert "living_street" not in SPEC["by_class"]  # a class with no markings
    street, stats = run("living_street", width_m=6.0)
    assert 0 < len(street) < 28 and stats["cleared_m"] == 18.0  # 6 + 6 + 6 m
    assert all(not b[2].intersects(shapely.box(41.1, 0, 58.9, 7)) for b in street)
    for cls in ("service", "footway", "driveway", "track", "path"):
        plain, stats = run(cls)
        assert len(plain) == 28 and stats["cleared_m"] == 0.0, cls
    assert len(run("living_street", is_bridge=True)[0]) == 28
