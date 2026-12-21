# SPDX-License-Identifier: AGPL-3.0-or-later
"""``surfaces.clamped_window`` (ADR 0097): a road can run far outside a prepared raster;
sampling it reads the nearest edge instead of failing on an empty window."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin
from rasterio.windows import Window

from three_dgeo_tiles.surfaces import DemSampler, clamped_window
from three_dgeo_tiles.transport.bridges import RasterProbe


def _dem(path: Path) -> Path:
    a = np.tile(np.arange(100, dtype="float32"), (100, 1))  # height = column index
    with rasterio.open(
        path, "w", driver="GTiff", width=100, height=100, count=1, dtype="float32",
        crs="EPSG:31981", transform=from_origin(1000.0, 2000.0, 1.0, 1.0),
    ) as dst:  # fmt: skip
        dst.write(a, 1)
    return path


def test_overlapping_windows_are_the_intersection(tmp_path: Path) -> None:
    with rasterio.open(_dem(tmp_path / "d.tif")) as ds:
        assert clamped_window(ds, (990.0, 1950.0, 1010.0, 1960.0), 2.0) == Window(0, 38, 12, 14)


def test_windows_outside_read_the_nearest_edge(tmp_path: Path) -> None:
    path = _dem(tmp_path / "d.tif")
    with rasterio.open(path) as ds:
        w = clamped_window(ds, (300.0, 1950.0, 314.0, 1960.0), 2.0)  # 700 m west
        assert w.width == 1 and w.col_off == 0
    west = DemSampler(path, (300.0, 1950.0, 314.0, 1960.0))
    assert np.allclose(west(np.array([305.0]), np.array([1955.0])), 0.0)  # the west edge
    probe = RasterProbe(path, (300.0, 1950.0, 314.0, 1960.0))
    assert np.isnan(probe(np.array([305.0]), np.array([1955.0]))).all()  # outside: NaN


def test_a_window_in_the_nodata_pad_fills_from_the_whole_raster(tmp_path: Path) -> None:
    a = np.full((100, 100), -9999.0, dtype="float32")
    a[:, 30:] = 50.0  # the west 30 columns are a nodata pad, as in a prepared DEM
    path = tmp_path / "pad.tif"
    with rasterio.open(
        path, "w", driver="GTiff", width=100, height=100, count=1, dtype="float32",
        crs="EPSG:31981", transform=from_origin(1000.0, 2000.0, 1.0, 1.0), nodata=-9999.0,
    ) as dst:  # fmt: skip
        dst.write(a, 1)
    west = DemSampler(path, (300.0, 1950.0, 314.0, 1960.0))
    assert np.allclose(west(np.array([305.0]), np.array([1955.0])), 50.0)
