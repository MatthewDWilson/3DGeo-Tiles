# SPDX-License-Identifier: AGPL-3.0-or-later
"""GEDTM30 (ADR 0153): the descriptor, the check on the file's type, nodata and scale tag
before a download, raw values kept by the extract, and the NAD83 step on a global-geoid
height."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from three_dgeo_tiles import crs
from three_dgeo_tiles.prepare import stage as prepare_stage
from three_dgeo_tiles.sources import url_cog
from three_dgeo_tiles.sources.base import CoverageError
from three_dgeo_tiles.sources.config import SourceDescriptor, load_descriptors

ROOT = Path(__file__).resolve().parents[4]
EXPECT = {"dtype": "float32", "nodata": 3.4028234663852886e38, "scale": 0.1}


def _tagged(path: Path, scale: float = 0.1, dtype: str = "float32") -> Path:
    import rasterio
    from rasterio.transform import from_origin

    with rasterio.open(
        path, "w", driver="GTiff", width=4, height=4, count=1, dtype=dtype,
        crs="EPSG:4326", transform=from_origin(170.0, -43.0, 0.001, 0.001),
        nodata=EXPECT["nodata"] if dtype == "float32" else None,
    ) as dst:  # fmt: skip
        dst.write(np.full((1, 4, 4), 12.5, dtype=dtype))
        dst.scales = (scale,)
    return path


def test_the_descriptor_records_the_file() -> None:
    d = SourceDescriptor(**load_descriptors()["opengeohub.gedtm30_v1_2"])
    assert (d.adapter, d.role, d.required) == ("url_cog", "dem", False)
    assert (d.crs, d.vertical_crs, d.licence) == ("EPSG:4326", "EPSG:3855", "CC-BY-4.0")
    assert d.params["url"].endswith("_v1.2.tif") and d.params["expect"] == EXPECT


def test_the_file_check_passes_on_the_recorded_file(tmp_path: Path) -> None:
    url_cog.check_file(str(_tagged(tmp_path / "a.tif")), EXPECT, "t")


@pytest.mark.parametrize(("scale", "dtype", "what"), [(1.0, "float32", "scale"),
                                                      (0.1, "int16", "dtype")])  # fmt: skip
def test_the_file_check_stops_on_a_change(
    tmp_path: Path, scale: float, dtype: str, what: str
) -> None:
    with pytest.raises(CoverageError, match=what):
        url_cog.check_file(str(_tagged(tmp_path / "a.tif", scale, dtype)), EXPECT, "t")


def test_the_extract_keeps_raw_values(tmp_path: Path) -> None:
    """The 0.1 scale tag is wrong: the window must hold the stored metres, unscaled."""
    import rasterio

    src = _tagged(tmp_path / "a.tif")
    dest = tmp_path / "w.tif"
    url_cog.extract_window(str(src), (170.0, -43.004, 170.004, -43.0), dest)
    with rasterio.open(dest) as w:
        assert np.allclose(w.read(1), 12.5)


def _ctx() -> SimpleNamespace:
    return SimpleNamespace(aoi=SimpleNamespace(nztm=SimpleNamespace(
        centroid=SimpleNamespace(x=642000.0, y=4924000.0))))  # fmt: skip


def test_a_global_geoid_height_gets_the_nad83_step(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(crs, "horizontal_crs", lambda: "EPSG:6589")
    monkeypatch.setattr(crs, "ellipsoid_step", lambda lon, lat: np.array([1.12345]))
    gedtm = SimpleNamespace(vertical_crs="EPSG:3855")
    assert prepare_stage.global_height_step(gedtm, _ctx()) == 1.1235


def test_other_heights_get_no_step(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(crs, "ellipsoid_step", lambda lon, lat: np.array([1.0]))
    lidar = SimpleNamespace(vertical_crs="EPSG:6360")
    assert prepare_stage.global_height_step(lidar, _ctx()) == 0.0


def test_warp_elevation_adds_the_step_to_valid_cells_only(tmp_path: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles.prepare.rasters import NODATA, warp_elevation

    src = tmp_path / "s.tif"
    a = np.full((1, 20, 20), 10.0, dtype="float32")
    a[0, :, :10] = NODATA
    with rasterio.open(
        src, "w", driver="GTiff", width=20, height=20, count=1, dtype="float32",
        crs=crs.horizontal_crs(), transform=from_origin(1000.0, 2000.0, 1.0, 1.0),
        nodata=NODATA,
    ) as dst:  # fmt: skip
        dst.write(a)
    dest = tmp_path / "d.tif"
    warp_elevation([str(src)], dest, (1000.0, 1980.0, 1020.0, 2000.0), 1.0, add_m=1.25)
    with rasterio.open(dest) as d:
        b = d.read(1)
    assert np.allclose(b[:, 12:], 11.25) and np.all(b[:, :8] == NODATA)
