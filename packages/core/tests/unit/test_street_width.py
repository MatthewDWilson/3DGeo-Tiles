"""Street width from the ground model: synthetic streets (workstream H research)."""

from __future__ import annotations

import numpy as np
import pytest
from affine import Affine
from shapely.geometry import LineString, MultiLineString

from three_dgeo_tiles import street_width as sw


def street(left: float, right: float, *, kerb: float = 0.12, crossfall: float = 0.025):
    """Height sampler of a crowned street along the x axis: falls to a gutter ``left`` m
    north and ``right`` m south of the centreline, then steps up a kerb."""

    def sample(x, y):
        y = np.asarray(y, dtype=float)
        edge = np.where(y >= 0, left, right)
        z = -crossfall * np.minimum(np.abs(y), edge)
        behind = np.abs(y) - edge
        return z + np.clip(behind / 0.5, 0, 1) * kerb + 0.0 * np.asarray(x)

    return sample


LINE = LineString([(0, 0), (80, 0)])


def test_measures_a_symmetric_street():
    m = sw.measure(LINE, street(6.5, 6.5))
    assert m is not None and (m.left_m, m.right_m) == (6.5, 6.5) and m.width_m == 13.0
    assert m.sections == 15  # every 5 m, none within 5 m of an end


def test_measures_each_side_on_its_own():
    m = sw.measure(LINE, street(7.5, 4.0))
    assert m is not None and (m.left_m, m.right_m) == (7.5, 4.0)
    back = sw.measure(LineString([(80, 0), (0, 0)]), street(7.5, 4.0))
    assert back is not None and (back.left_m, back.right_m) == (4.0, 7.5)


def test_a_longitudinal_grade_and_a_cross_slope_do_not_move_the_gutters():
    base = street(5.0, 5.0)
    m = sw.measure(LINE, lambda x, y: base(x, y) + 0.04 * np.asarray(x) + 0.02 * np.asarray(y))
    assert m is not None and (m.left_m, m.right_m) == (5.0, 5.0)


def test_no_width_where_the_gutters_do_not_show():
    flat = lambda x, y: np.zeros_like(np.asarray(y, dtype=float))  # noqa: E731
    assert sw.measure(LINE, flat) is None
    assert sw.measure(LINE, street(6.0, 6.0, kerb=0.0)) is None  # no rise behind
    steep = lambda x, y: street(6.0, 6.0)(x, y) + 0.1 * np.asarray(y)  # noqa: E731
    assert sw.measure(LINE, steep) is None
    assert sw.measure(LineString([(0, 0), (20, 0)]), street(6.0, 6.0)) is None  # 3 sections


def test_gaps_in_the_ground_model_drop_sections():
    base = street(6.0, 6.0)

    def gappy(x, y):
        z = base(x, y)
        z[np.asarray(x) > 42] = np.nan
        return z

    m = sw.measure(LINE, gappy)
    assert m is not None and m.sections == 8 and m.width_m == 12.0


def test_sections_that_disagree_give_no_width():
    wide, narrow = street(8.0, 8.0), street(4.0, 8.0)

    def mixed(x, y):
        odd = (np.round(np.asarray(x) / 5).astype(int) % 2) == 1
        return np.where(odd, wide(x, y), narrow(x, y))

    assert sw.measure(LINE, mixed) is None


def test_street_width_keeps_the_class_width_as_a_floor_and_caps_the_widening():
    assert sw.street_width(LINE, street(6.5, 6.5), 8.0) == 13.0
    assert sw.street_width(LINE, street(3.0, 3.0), 8.0) is None  # narrower: keep the class
    assert sw.street_width(LINE, street(9.0, 9.0), 6.0) == 15.0  # 2.5 times 6 m
    assert sw.street_width(LINE, street(9.0, 9.0), 6.0, {"max_widen": 2.0}) == 12.0


def test_grid_sampler_is_bilinear_and_nan_outside():
    z = np.add.outer(np.arange(4.0), np.arange(5.0))  # row + column
    sample = sw.grid_sampler(z, Affine(1.0, 0, 100.0, 0, -1.0, 50.0))
    got = sample(np.array([100.5, 102.0, 99.0, 104.4]), np.array([49.5, 48.25, 49.5, 46.6]))
    assert got[0] == 0.0 and got[1] == pytest.approx(1.5 + 1.25)
    assert np.isnan(got[2]) and got[3] == pytest.approx(3.9 + 2.9)
    assert np.isnan(sample(np.array([104.6]), np.array([49.5]))[0])


def test_measure_from_a_one_metre_grid():
    ys, xs = np.mgrid[0:60, 0:100]
    y = 29.5 - ys  # cell centres, north up
    z = street(6.5, 5.5)(xs + 0.5, y - 0.0)
    sample = sw.grid_sampler(z, Affine(1.0, 0, 0.0, 0, -1.0, 30.0))
    m = sw.measure(LineString([(5, 0), (95, 0)]), sample)
    assert m is not None
    assert m.left_m == pytest.approx(6.5, abs=0.5) and m.right_m == pytest.approx(5.5, abs=0.5)


def test_parts_keeps_the_long_lines():
    g = MultiLineString([[(0, 0), (40, 0)], [(0, 5), (10, 5)]])
    assert [p.length for p in sw.parts(g)] == [40.0]
    assert sw.parts(LineString([(0, 0), (29, 0)])) == []


ROAD = {"width_by_class": {"residential": 7.0, "service": 4.0}, "default_width_m": 4.0}


def rec(fid: str, line: LineString, **kw):
    return {
        "feature_id": fid,
        "feature_type": "road",
        "class": "residential",
        "geometry": line,
        **kw,
    }


def test_measure_streets_one_width_a_street():
    road = ROAD
    two = MultiLineString([[(0, 0), (80, 0)], [(100, 0), (180, 0)]])
    records = [
        rec("road:b", LINE),
        rec("road:a", two),
        rec("road:mapped", LINE, width_m=9.0),  # a mapped width wins
        rec("road:service", LINE, **{"class": "service"}),  # not a public street
        rec("road:bridge", LINE, is_bridge=True),
        rec("road:short", LineString([(0, 0), (25, 0)])),
        {**rec("rail:1", LINE), "feature_type": "rail"},
    ]

    def sampler_for(part):  # the second part of road:a is a wider street
        return street(8.0, 8.0) if part.bounds[0] >= 100 else street(5.0, 5.0)

    rows, summary = sw.measure_streets(records, sampler_for, road)
    assert [(r["feature_id"], r["width_m"], r["parts"]) for r in rows] == [
        ("road:a", 13.0, 2),  # the median of 10 m and 16 m
        ("road:b", 10.0, 1),
    ]
    assert rows[0]["class_width_m"] == 7.0 and rows[0]["sections"] == 30
    # the gutter offsets either side of the centreline are kept for the parking strips
    assert rows[0]["left_m"] + rows[0]["right_m"] == pytest.approx(rows[0]["width_m"])
    assert summary == {
        "streets": 4,
        "measured": 2,
        "length_m": 240.0,
        "measured_length_m": 240.0,
        "median_widening_m": 4.5,
    }
    narrow, _ = sw.measure_streets(records[:1], lambda p: street(3.0, 3.0), road)
    assert narrow == []  # narrower than the class width: the class width stays


def test_measured_widths_are_on_unless_the_style_says_no():
    off = {**ROAD, "measured_width": False}
    assert sw.settings_of(off) is None and sw.fingerprint(off) is None
    assert sw.settings_of(ROAD) == sw.DEFAULTS  # the owner's decision: on by default
    on = sw.fingerprint(ROAD)
    assert on is not None and on == sw.fingerprint({**ROAD, "measured_width": True})
    assert on["version"] == sw.VERSION and on["settings"] == sw.DEFAULTS
    assert on["width_by_class"] == ROAD["width_by_class"]
    assert on["corridor_margin_m"] == sw.CORRIDOR_MARGIN_M
    tuned = sw.fingerprint({**ROAD, "measured_width": {"agree_m": 0.5}})
    assert tuned is not None and tuned["settings"]["agree_m"] == 0.5 and tuned != on
    wider = sw.fingerprint({**ROAD, "width_by_class": {"residential": 8.0}})
    assert wider != on  # the class width is the floor


def test_terrain_fingerprint_has_the_widths_only_where_they_are_measured():
    from types import SimpleNamespace

    from three_dgeo_tiles.terrain.stage import TerrainStage

    def extra(road, dem="linz.elevation.dem_1m", res=None):
        style = SimpleNamespace(section=lambda name: road if name == "road" else {})
        entry = SimpleNamespace(source_id=dem, native_res_m=res) if dem else None
        ctx = SimpleNamespace(
            style=style, entries_by_role=lambda role, required=True: [entry] if entry else []
        )
        return TerrainStage().extra_fingerprint(ctx)  # type: ignore[arg-type]

    assert extra(ROAD) == {"street_widths": sw.fingerprint(ROAD)}
    assert extra({**ROAD, "measured_width": False}) == {}  # the opt-out
    assert extra(ROAD, dem="model.tap_a03_dtm") == {}  # a 30 m ground model
    assert extra(ROAD, dem="user.some_dem") == {}  # no native_res_m: not measured
    assert extra(ROAD, dem=None) == {}
    # the lock entry's own value wins over the descriptor's
    assert extra(ROAD, dem="model.tap_a03_dtm", res=1.0) != {}
    assert extra(ROAD, res=30.0) == {}


def test_every_shipped_ground_model_source_says_its_native_grid():
    from three_dgeo_tiles.sources.config import load_descriptors

    dems = {sid: d for sid, d in load_descriptors().items() if d["role"] == "dem"}
    assert len(dems) >= 14
    assert all(d.get("native_res_m", 0) > 0 for d in dems.values()), dems.keys()
    assert sw.native_res_m("swisstopo.swissalti3d") == 0.5
    assert sw.native_res_m("model.mam_eba1012_dtm") == 30.0
    assert sw.MEASURE_MAX_PIXEL_M == 1.0


def test_wide_measured_streets_get_a_wider_terrain_corridor(tmp_path):
    from types import SimpleNamespace

    import geopandas as gpd
    from shapely.geometry import box

    from three_dgeo_tiles.terrain.stage import street_corridors

    gpd.GeoDataFrame(
        {"feature_id": ["road:a", "road:b"]},
        geometry=[LINE, LineString([(0, 50), (80, 50)])],
        crs="EPSG:2193",
    ).to_parquet(tmp_path / "t.parquet")
    feats = SimpleNamespace(dir=tmp_path, outputs={"transport": {"file": "t.parquet"}})
    aoi = box(-20, -20, 100, 70)
    cfg = {"enabled": True, "road_buffer_m": 8.0}
    # 13 m: 7.5 m a side with the margin, inside the fixed 8 m corridor
    assert street_corridors(feats, {"road:a": 13.0}, cfg, aoi).is_empty
    got = street_corridors(feats, {"road:a": 13.0, "road:b": 18.0}, cfg, aoi)
    assert got.bounds[1] == pytest.approx(40.0) and got.bounds[3] == pytest.approx(60.0)
    assert street_corridors(feats, {"road:b": 18.0}, {"enabled": False}, aoi).is_empty


def test_apply_street_widths_fills_only_roads_without_a_width(tmp_path):
    from types import SimpleNamespace

    import pandas as pd

    from three_dgeo_tiles import layout

    frame = pd.DataFrame(
        {"feature_id": ["road:a", "road:b", "road:c"], "width_m": [None, 9.0, None]}
    ).astype({"width_m": "float64"})
    assert layout.apply_street_widths(frame, {}) is frame
    out = layout.apply_street_widths(frame, {"road:a": 12.5, "road:b": 20.0})
    assert out["width_m"].tolist()[:2] == [12.5, 9.0] and pd.isna(out["width_m"][2])
    assert pd.isna(frame["width_m"][0])  # the input is not changed

    assert layout.street_widths(SimpleNamespace(outputs={}, dir=tmp_path)) == {}
    pd.DataFrame({"feature_id": ["road:a"], "width_m": [12.5]}).to_parquet(
        tmp_path / sw.FILE, index=False
    )
    res = SimpleNamespace(outputs={sw.OUTPUT: sw.FILE}, dir=tmp_path)
    assert layout.street_widths(res) == {"road:a": 12.5}


def test_style_schema_checks_measured_width_and_no_shipped_style_sets_it():
    import json
    from pathlib import Path

    import jsonschema

    root = Path(__file__).resolve().parents[4] / "styles"
    schema = json.loads((root / "schema.json").read_text())
    doc = json.loads((root / "default.json").read_text())
    for value in (True, False, {"agree_m": 0.5, "min_sections": 6}):
        jsonschema.validate({**doc, "road": {**doc["road"], "measured_width": value}}, schema)
    with pytest.raises(jsonschema.ValidationError):
        bad = {**doc["road"], "measured_width": {"reach": 3}}
        jsonschema.validate({**doc, "road": bad}, schema)
    for path in sorted(root.rglob("*.json")):
        text = path.read_text()
        if path.name != "schema.json":
            assert "measured_width" not in text, path.name


def test_native_res_m_in_the_lock_moves_no_dump_and_no_fingerprint():
    from types import SimpleNamespace

    from three_dgeo_tiles.pipeline.runner import _lock_inputs
    from three_dgeo_tiles.sources.lock import LockEntry, SourceLock

    def lock(**extra):
        entry = LockEntry(
            source_id="linz.elevation.dem_1m",
            adapter="local_file",
            role="dem",
            version={"collection_id": "x"},
            licence="CC-BY-4.0",
            attribution="a",
            retrieved_at="2026-01-01T00:00:00Z",
            assets=[],
            **extra,
        )
        return SourceLock(
            aoi_id="a",
            aoi_sha256="0" * 64,
            halo_m=50.0,
            profile="p",
            generator="t",
            entries=[entry],
        )

    old, new = lock(), lock(native_res_m=1.0)
    assert "native_res_m" not in old.dumps()  # a lock without it dumps as before
    assert '"native_res_m": 1.0' in new.dumps()
    assert SourceLock.model_validate_json(new.dumps()).entries[0].native_res_m == 1.0
    inputs = [_lock_inputs(SimpleNamespace(lock=k), ("dem",)) for k in (old, new)]  # type: ignore[arg-type]
    assert inputs[0] == inputs[1] and "native_res_m" not in inputs[0][0]


def test_widths_need_every_ground_model_fine_with_an_observed_one_over_a_fallback() -> None:
    """ADR 0145: widths on a 30 m fallback would be noise, so none are measured."""
    from types import SimpleNamespace

    from three_dgeo_tiles import street_width as sw

    fine = SimpleNamespace(source_id="a.lidar", native_res_m=0.5)
    coarse = SimpleNamespace(source_id="b.model", native_res_m=30.0)
    assert sw.measurable(SimpleNamespace(entries_by_role=lambda r, required=True: [fine]))
    two = SimpleNamespace(entries_by_role=lambda r, required=True: [fine, coarse])
    assert not sw.measurable(two)
