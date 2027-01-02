# SPDX-License-Identifier: AGPL-3.0-or-later
"""The terrain scoring script (V5b) on synthetic rasters."""

from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest
import rasterio

from three_dgeo_tiles import crs
from three_dgeo_tiles.config import repo_root

SCRIPT = Path(str(repo_root())) / "scripts/evaluate/score_terrain.py"


def _load():
    spec = importlib.util.spec_from_file_location("score_terrain", SCRIPT)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules["score_terrain"] = module
    spec.loader.exec_module(module)
    return module


st = _load()


def _raster(path: Path, a: np.ndarray, x0=1_570_000.0, y1=5_200_000.0, res=1.0, scale=None):
    with rasterio.open(
        path, "w", driver="GTiff", width=a.shape[1], height=a.shape[0], count=1, dtype=a.dtype,
        crs="EPSG:2193", transform=rasterio.transform.from_origin(x0, y1, res, res),
        nodata=-9999,
    ) as dst:  # fmt: skip
        dst.write(a, 1)
        if scale:
            dst.scales = (scale,)
    return path


def test_candidate_options() -> None:
    c = st.parse_candidate("gedtm=/x/a.tif,scale=0.1")
    assert (c.name, c.path, c.heights, c.scale) == ("gedtm", Path("/x/a.tif"), "egm2008", 0.1)
    assert st.parse_candidate("b=b.tif,heights=region").heights == "region"
    for bad in ("a.tif", "a=a.tif,heights=navd88", "a=a.tif,colour=red"):
        with pytest.raises(argparse.ArgumentTypeError):
            st.parse_candidate(bad)


def test_a_height_system_does_not_change_the_grid() -> None:
    assert st.same_horizontal("EPSG:2193+7839", "EPSG:2193")
    assert not st.same_horizontal("EPSG:2193", "EPSG:32760")


def test_blocks_need_enough_ground() -> None:
    a = np.full((60, 60), 2.0)
    a[:30, :20] = np.nan  # the first block keeps a third of its cells
    a[30:, :10] = np.nan
    b = st.blocks(a, 30, 0.5)
    assert np.isnan(b[0, 0]) and np.allclose(b[[0, 1, 1], [1, 0, 1]], 2.0)


def test_errors_by_canopy_and_the_same_cells_for_all() -> None:
    ground = np.zeros((90, 90)) + 10.0
    surface = ground + 0.5
    surface[:, 60:] = 30.0  # forest in the last third
    high = ground + 3.0
    high[:, 60:] += 4.0
    holes = ground + 1.0
    holes[:30] = np.nan  # a hole in one candidate takes the cells from every candidate
    r = st.score({"high": high, "holes": holes}, ground, surface, 1.0)
    assert r["high"]["cells"]["all"]["n"] == r["holes"]["cells"]["all"]["n"] == 60 * 90
    assert r["high"]["cells"]["open"]["median"] == 3.0
    assert r["high"]["cells"]["forest"]["median"] == 7.0
    assert r["high"]["cells"]["forest"]["rmse_unbiased"] == 0.0
    assert r["high"]["blocks_30m"]["forest"]["n"] == 2
    # six blocks are left; the three beside the hole have no slope
    assert r["holes"]["blocks_30m"]["all"]["n"] == 6
    assert r["holes"]["blocks_30m"]["slope_0_5"]["n"] == 3


def test_the_spread_shows_vegetation_in_the_ground_class() -> None:
    rng = np.random.default_rng(1)
    bare = 10 + rng.normal(0, 0.1, (90, 90))
    mixed = np.where(rng.random((90, 90)) < 0.5, bare + 20, bare)
    assert st.ground_spread(bare, 1.0)["median_spread_m"] < 0.5
    assert st.ground_spread(mixed, 1.0)["median_spread_m"] > 19


def test_a_raster_keeps_its_own_scale(tmp_path: Path) -> None:
    like = _raster(tmp_path / "like.tif", np.zeros((40, 40), dtype=np.float32))
    deci = _raster(tmp_path / "deci.tif", np.full((200, 200), 125, dtype=np.int16),
                   1_569_900.0, 5_200_100.0, scale=0.1)  # fmt: skip
    grid = st.grid_of(like)
    assert np.allclose(st.warp(deci, grid), 12.5)
    assert np.allclose(st.warp(deci, grid, 1.0), 125.0)
    far = _raster(tmp_path / "far.tif", np.zeros((9, 9), dtype=np.float32), 1_000_000.0)
    with pytest.raises(ValueError, match="does not cover"):
        st.warp(far, grid)


@pytest.mark.parametrize(
    ("projected", "lon", "lat", "step"),
    [("EPSG:6347", -73.25, 44.5, 1.13), ("EPSG:2959", -75.68, 45.45, 1.11),
     ("EPSG:6339", -122.19, 44.22, 0.40), ("EPSG:2193", 172.6, -43.5, 0.0)],
)  # fmt: skip
def test_nad83_heights_are_above_the_global_ones(projected, lon, lat, step, monkeypatch) -> None:
    monkeypatch.setattr(crs, "horizontal_crs", lambda: projected)
    got = st.ellipsoid_step(np.array([lon]), np.array([lat]))
    assert got == pytest.approx(step, abs=0.05)


def test_a_missing_geoid_grid_stops_the_run(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(crs, "vertical_transformer", lambda: None)
    monkeypatch.setattr(crs, "register_grid_dir", lambda: tmp_path)
    with pytest.raises(crs.GeoidGridError, match="missing"):
        st.height_offset(np.array([1_570_000.0]), np.array([5_200_000.0]))
