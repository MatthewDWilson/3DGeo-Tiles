# SPDX-License-Identifier: AGPL-3.0-or-later
"""ADR 0153 §1: the terrain QA compares the ground and surface models' medians in the AOI,
and fails a ground model far above the surface or far below it (a wrong unit or datum)."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
from shapely.geometry import box

from three_dgeo_tiles.qa import report
from three_dgeo_tiles.terrain.stage import ground_vs_surface


def _raster(path: Path, value: float) -> Path:
    import rasterio
    from rasterio.transform import from_origin

    a = np.full((1, 20, 20), value, dtype="float32")
    a[0, 0, 0] = -9999.0  # nodata is ignored
    with rasterio.open(
        path, "w", driver="GTiff", width=20, height=20, count=1, dtype="float32",
        crs="EPSG:2193", transform=from_origin(1000.0, 2000.0, 1.0, 1.0), nodata=-9999.0,
    ) as dst:  # fmt: skip
        dst.write(a)
    return path


def test_medians_inside_the_aoi(tmp_path: Path) -> None:
    q = ground_vs_surface(
        _raster(tmp_path / "dem.tif", 12.0),
        _raster(tmp_path / "dsm.tif", 17.5),
        box(1002.0, 1982.0, 1018.0, 1998.0),
    )
    assert q == {"dem_median_m": 12.0, "dsm_median_m": 17.5, "dem_above_dsm_m": -5.5}


@pytest.mark.parametrize(
    ("d", "above", "below"),
    [(-5.5, "pass", "pass"), (-90.0, "pass", "fail"), (25.0, "fail", "pass")],
)
def test_both_sides_are_checked(d: float, above: str, below: str) -> None:
    got = {t["id"]: t["status"] for t in report.ground_surface_thresholds({"dem_above_dsm_m": d})}
    assert got == {"terrain.ground_above_surface": above, "terrain.ground_below_surface": below}


def test_no_surface_model_no_check() -> None:
    assert report.ground_surface_thresholds({}) == []
