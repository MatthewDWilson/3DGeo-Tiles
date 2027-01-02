# SPDX-License-Identifier: AGPL-3.0-or-later
"""The kaiapoi_small real-data fixture is complete, intact and as described (plan §7 M3)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import duckdb
import numpy as np
import pdal
import pytest
import rasterio

from three_dgeo_tiles.aoi import load_aoi

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "kaiapoi_small"
MANIFEST = json.loads((FIX / "fixture.json").read_text())
WINDOW = tuple(MANIFEST["window_nztm"])


def test_files_match_manifest() -> None:
    names = {p.name for p in FIX.iterdir()} - {"fixture.json", "ATTRIBUTION.md"}
    assert names == set(MANIFEST["files"])
    for name, meta in MANIFEST["files"].items():
        data = (FIX / name).read_bytes()
        assert len(data) == meta["size"], name
        assert hashlib.sha256(data).hexdigest() == meta["sha256"], name


def test_attribution_covers_every_file_and_licence() -> None:
    text = (FIX / "ATTRIBUTION.md").read_text()
    for name in MANIFEST["files"]:
        assert f"`{name}`" in text, name
    for notice in (
        "CC BY 4.0",
        "ODbL",
        "OpenStreetMap contributors",
        "10.5069/G9Q23XF8",
        "Environment Canterbury",
        "Waimakariri District Council",
        "Esri",
    ):
        assert notice in text, notice


def test_window_geojson() -> None:
    aoi = load_aoi(FIX / "window.geojson", "kaiapoi-small")
    assert np.allclose(aoi.nztm.bounds, WINDOW, atol=0.01)
    assert aoi.nztm.area == pytest.approx(200 * 200, rel=1e-4)


@pytest.fixture(scope="module")
def points() -> np.ndarray:
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(FIX / "lidar.laz")}]))
    p.execute()
    return p.arrays[0]


def test_lidar(points: np.ndarray) -> None:
    assert len(points) == MANIFEST["lidar"]["points"]
    assert (FIX / "lidar.laz").stat().st_size <= 2 * 1024 * 1024
    xmin, ymin, xmax, ymax = WINDOW
    assert points["X"].min() >= xmin and points["X"].max() < xmax
    assert points["Y"].min() >= ymin and points["Y"].max() < ymax
    classes = set(np.unique(points["Classification"]).tolist())
    assert {2, 5, 6} <= classes  # ground, trees, buildings
    assert len(points) / 40000 > 5  # pts/m2


def test_rasters() -> None:
    for name in ("dem_1m.tif", "dsm_1m.tif"):
        with rasterio.open(FIX / name) as ds:
            assert ds.crs.to_epsg() == 2193
            assert ds.res == (1.0, 1.0) and (ds.width, ds.height) == (200, 200)
            assert np.allclose(tuple(ds.bounds), WINDOW)
    with rasterio.open(FIX / "dem_1m.tif") as dem, rasterio.open(FIX / "dsm_1m.tif") as dsm:
        d = dsm.read(1) - dem.read(1)
    assert np.median(d) >= 0 and d.max() > 5  # DSM sits on/above the DEM; roofs and trees
    with rasterio.open(FIX / "ortho_0.16m.tif") as ds:
        assert ds.count == 3 and ds.res == pytest.approx((0.16, 0.16))
        assert (ds.width, ds.height) == (1250, 1250)
        assert np.allclose(tuple(ds.bounds), WINDOW)


def test_overture_extracts() -> None:
    con = duckdb.connect()
    rows = MANIFEST["overture_rows"]
    for name, n in rows.items():
        assert con.sql(f"SELECT count(*) FROM '{FIX / name}'").fetchall()[0][0] == n
    assert rows["overture_buildings.parquet"] >= 50
    names = {
        r[0]
        for r in con.sql(f"SELECT names.primary FROM '{FIX / 'overture_water.parquet'}'").fetchall()
    }
    assert "Kaiapoi River" in names
    classes = {
        r[0] for r in con.sql(f"SELECT class FROM '{FIX / 'overture_segments.parquet'}'").fetchall()
    }
    assert classes & {"primary", "secondary", "tertiary", "residential"}
