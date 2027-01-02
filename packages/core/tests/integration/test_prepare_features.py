# SPDX-License-Identifier: AGPL-3.0-or-later
"""prepare and features stages on the kaiapoi_small fixture (plan §7 M4)."""

from __future__ import annotations

import dataclasses
import hashlib
import json
import os
import signal
import subprocess
import sys
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pdal
import pyarrow.parquet as pq
import pytest
import rasterio
import shapely
from fixture_ctx import FIX, fixture_context, fixture_lock
from pyproj import CRS

from three_dgeo_tiles.features.schema import check_file
from three_dgeo_tiles.features.stage import FeaturesStage, keep_parts
from three_dgeo_tiles.pipeline.build import default_pipeline
from three_dgeo_tiles.pipeline.runner import StageResult, run_stage
from three_dgeo_tiles.prepare.rasters import NODATA
from three_dgeo_tiles.prepare.stage import NodataError, PrepareStage


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, StageResult]:
    ctx = fixture_context(tmp_path_factory.mktemp("build"))
    return default_pipeline().run(ctx)


def _stage_meta(r: StageResult) -> dict[str, Any]:
    return json.loads((r.dir / "_stage.json").read_text())


# --- prepare -----------------------------------------------------------------


def test_dem_grid_alignment_and_vertical_tag(built: dict[str, StageResult]) -> None:
    for name in ("dem_1m.tif", "dsm_1m.tif"):
        with rasterio.open(built["prepare"].dir / name) as ds:
            t = ds.transform
            assert (t.a, t.e) == (1.0, -1.0)
            assert float(t.c).is_integer() and float(t.f).is_integer()
            crs = CRS.from_wkt(ds.crs.to_wkt())
            assert crs.is_compound
            assert crs.sub_crs_list[0].to_epsg() == 2193
            assert crs.sub_crs_list[1].to_epsg() == 7839
            assert ds.nodata == NODATA and ds.profile["compress"].lower() == "lzw"
    out = built["prepare"].outputs
    assert out["dem"]["nodata_share_aoi"] == 0.0


def test_ortho_output(built: dict[str, StageResult]) -> None:
    with rasterio.open(built["prepare"].dir / "ortho.tif") as ds:
        assert ds.count == 3 and ds.res == pytest.approx((0.16, 0.16))
        assert ds.profile["compress"].lower() == "jpeg"
        assert all(v % 4 == 0 for v in ds.bounds)
        assert ds.read(1).mean() > 20  # not empty


def test_reclassification_histogram(built: dict[str, StageResult]) -> None:
    h = json.loads((built["prepare"].dir / "class_histogram.json").read_text())
    before, after = h["before_aoi"], h["after_aoi"]
    assert sum(before.values()) == sum(after.values()) == h["points_in_aoi"]
    for cls in set(before) | set(after):
        if cls not in ("1", "6"):
            assert before.get(cls) == after.get(cls), cls  # only 1 and 6 change
    gained = after["6"] - before["6"]
    assert gained == before["1"] - after["1"] > 0
    assert h["reclassified"] >= gained


def test_reclassified_laz(built: dict[str, StageResult]) -> None:
    d = built["prepare"].dir
    laz = d / "lidar" / "lidar.laz"
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(laz)}]))
    p.execute()
    a = p.arrays[0]
    assert "HeightAboveGround" in a.dtype.names
    import geopandas as gpd

    fp = shapely.union_all(gpd.read_file(d / "footprints_buffered.fgb").geometry.values)
    inside = shapely.contains_xy(fp, a["X"], a["Y"])
    left = inside & (a["Classification"] == 1) & (a["HeightAboveGround"] > 2.0)
    assert int(left.sum()) == 0  # every elevated class-1 point on a footprint is now 6
    ground = a["Classification"] == 2
    assert abs(float(np.median(a["HeightAboveGround"][ground]))) < 0.3


def test_nodata_check_fails(tmp_path: Path) -> None:
    ctx = fixture_context(tmp_path)
    dem = ctx.cache_root / "dem" / "dem_1m.tif"
    with rasterio.open(dem, "r+") as ds:
        data = ds.read(1)
        data[:, : data.shape[1] // 3] = ds.nodata
        ds.write(data, 1)
    with pytest.raises(NodataError, match="dem: nodata covers"):
        run_stage(PrepareStage(), ctx, {})


# --- features ------------------------------------------------------------------


def test_canonical_geoparquet_schema(built: dict[str, StageResult]) -> None:
    for kind in ("buildings", "transport", "water"):
        table = check_file(kind, str(built["features"].dir / f"{kind}.parquet"))
        assert table.num_rows == built["features"].outputs[kind]["count"] > 0


def test_overture_field_mapping(built: dict[str, StageResult]) -> None:
    con = duckdb.connect()
    raw = {
        r[0]: r
        for r in con.sql(
            f"SELECT id, names.primary, sources[1].dataset, class, height "
            f"FROM '{FIX / 'overture_buildings.parquet'}'"
        ).fetchall()
    }
    rows = pq.read_table(built["features"].dir / "buildings.parquet").to_pylist()
    for row in rows:
        rid = row["source_record_id"]
        assert row["feature_id"] == f"bldg:overture:{rid}"
        _, name, dataset, cls, height = raw[rid]
        assert (row["name"], row["source_dataset"], row["class"]) == (name, dataset, cls)
        assert row["height_m"] == height
        assert json.loads(row["source_properties"])["id"] == rid
        assert row["source_release"] == "2026-11-18.0"
        # licence_refs name the lock source; the record's own licence stays in its sources
        assert json.loads(row["licence_refs"]) == ["overture.buildings"]
        upstream = {s.get("license") for s in json.loads(row["source_properties"])["sources"]}
        assert "ODbL-1.0" in upstream or dataset != "OpenStreetMap"
        assert row["area_m2"] >= 4.0
    datasets = {r["source_dataset"] for r in rows}
    assert datasets == {"OpenStreetMap", "Esri Community Maps"}
    water = pq.read_table(built["features"].dir / "water.parquet").to_pylist()
    river = [w for w in water if w["name"] == "Kaiapoi River"]
    assert river and {w["geometry_kind"] for w in river} >= {"polygon"}
    roads = pq.read_table(built["features"].dir / "transport.parquet").to_pylist()
    assert all(r["feature_id"].startswith("road:overture:") for r in roads)
    assert {r["class"] for r in roads} & {"primary", "secondary", "residential", "tertiary"}
    assert all(r["length_m"] > 0 for r in roads)


def test_keep_parts_repairs() -> None:
    bowtie = shapely.Polygon([(0, 0), (10, 10), (10, 0), (0, 10), (0, 0)])
    assert not bowtie.is_valid
    fixed, repaired = keep_parts(bowtie, ("Polygon",))
    assert repaired and fixed is not None and fixed.is_valid
    assert fixed.geom_type == "MultiPolygon" and fixed.area == pytest.approx(50)
    ok = shapely.box(0, 0, 5, 5)
    assert keep_parts(ok, ("Polygon",)) == (ok, False)
    line = shapely.LineString([(0, 0), (1, 1)])
    assert keep_parts(line, ("Polygon",)) == (None, False)


def test_features_repair_and_drops(tmp_path: Path) -> None:
    """A tiny building is dropped and recorded; a bow-tie is repaired."""
    ctx = fixture_context(tmp_path)
    c = ctx.aoi.crs84.centroid
    dx, dy = 1.9e-5, 1.4e-5  # ~1.5 m
    tiny = shapely.box(c.x, c.y, c.x + dx, c.y + dy).wkt
    bx, by = c.x + 0.0003, c.y
    ring = [(bx, by), (bx + 10 * dx, by + 10 * dy), (bx + 10 * dx, by), (bx, by + 10 * dy)]
    bow = shapely.Polygon(ring).wkt  # self-intersecting
    path = ctx.cache_root / "buildings" / "overture_buildings.parquet"
    con = duckdb.connect()
    con.install_extension("spatial")
    con.load_extension("spatial")
    rows = []
    for rid, wkt in (("tiny-1", tiny), ("bow-1", bow)):
        rows.append(
            f"SELECT '{rid}' AS id, {{'primary': NULL}} AS names, "
            f"[{{'dataset': 'OpenStreetMap', 'license': 'ODbL-1.0'}}] AS sources, "
            f"NULL::DOUBLE AS height, ST_GeomFromText('{wkt}') AS geometry, "
            f"{{'xmin': 0.0, 'xmax': 0.0, 'ymin': 0.0, 'ymax': 0.0}} AS bbox"
        )
    con.execute(f"COPY ({' UNION ALL '.join(rows)}) TO '{path}' (FORMAT parquet)")
    # The lock must name the file now in the cache (stages check its sha256).
    sha = hashlib.sha256(path.read_bytes()).hexdigest()
    entries = [
        e.model_copy(update={"assets": [e.assets[0].model_copy(update={"sha256": sha})]})
        if e.role == "buildings" else e
        for e in ctx.lock.entries
    ]  # fmt: skip
    ctx = dataclasses.replace(ctx, lock=ctx.lock.model_copy(update={"entries": entries}))
    res = run_stage(FeaturesStage(), ctx, {})
    drops = json.loads((res.dir / "drops.json").read_text())
    assert drops == [
        {"area_m2": drops[0]["area_m2"], "feature_id": "bldg:overture:tiny-1",
         "reason": "area below minimum"}
    ]  # fmt: skip
    assert drops[0]["area_m2"] < 4
    b = pq.read_table(res.dir / "buildings.parquet").to_pylist()
    assert [r["feature_id"] for r in b] == ["bldg:overture:bow-1"]
    assert b[0]["repaired"] is True
    assert shapely.from_wkb(b[0]["geometry"]).is_valid


# --- determinism and restarts ---------------------------------------------------


def test_two_runs_identical(built: dict[str, StageResult], tmp_path: Path) -> None:
    again = default_pipeline().run(fixture_context(tmp_path))
    for name in ("prepare", "features"):
        assert again[name].fp == built[name].fp
        assert _stage_meta(again[name])["files"] == _stage_meta(built[name])["files"], name
    ids1 = pq.read_table(built["features"].dir / "buildings.parquet").column("feature_id")
    ids2 = pq.read_table(again["features"].dir / "buildings.parquet").column("feature_id")
    assert ids1.to_pylist() == ids2.to_pylist()


def _cli(args: list[str], env: dict[str, str]) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, "-m", "three_dgeo_tiles.cli", *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )


def test_kill_during_prepare_then_resume(tmp_path: Path) -> None:
    data = tmp_path / "data"
    lock = fixture_lock(data / "sources")
    lock_path = tmp_path / "source_lock.json"
    lock.write(lock_path)
    env = {**os.environ, "THREEDGEO_DATA_DIR": str(data)}
    args = ["build", "--aoi", str(FIX / "window.geojson"), "--lock", str(lock_path)]

    killed = _cli(
        [*args, "--until", "prepare"], {**env, "THREEDGEO_KILL_AFTER_STEP": "prepare:dsm"}
    )
    assert killed.returncode == -signal.SIGKILL, killed.stderr[-2000:]
    stage_root = data / "work" / "kaiapoi-small" / "prepare"
    partials = list(stage_root.glob(".partial-*"))
    assert len(partials) == 1 and not (partials[0] / "_stage.json").exists()

    done = _cli([*args, "--until", "features"], env)
    assert done.returncode == 0, done.stderr[-2000:]
    meta = json.loads(next(stage_root.glob("*/_stage.json")).read_text())
    assert meta["resumed_from_partial"] is True
    resumed = {k for k, v in meta["steps"].items() if v["resumed"]}
    assert resumed == {"dem", "dsm"}  # finished before the kill: not redone
    assert {"ortho", "footprints", "lidar/lidar.laz"} <= set(meta["steps"]) - resumed
    assert not list(stage_root.glob(".partial-*"))

    rerun = _cli([*args, "--until", "features"], env)
    assert rerun.returncode == 0
    assert "prepare" in rerun.stdout and rerun.stdout.count("up to date") == 2
