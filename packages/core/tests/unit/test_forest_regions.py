# SPDX-License-Identifier: AGPL-3.0-or-later
"""The regions of the forest sites (v1.0 plan V4): southern Norway, Oregon and Sabah."""

from __future__ import annotations

import pytest
import shapely

from three_dgeo_tiles import crs


@pytest.mark.parametrize(
    ("region", "codes", "separation", "around"),
    [
        ("no-utm32", ("EPSG:25832", "EPSG:5941"), 39.56, (10.55, 59.98, 10.75, 60.10)),
        ("us-utm10", ("EPSG:6339", "EPSG:5703"), -22.14, (-122.27, 44.19, -122.10, 44.29)),
        ("my-utm50", ("EPSG:32650", "EPSG:3855"), 56.32, (117.70, 4.90, 117.85, 5.00)),
    ],
)
def test_heights_and_place(region, codes, separation, around, monkeypatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, region)
    reg = crs.region()
    assert (reg.horizontal_crs, reg.vertical_crs) == codes
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip(f"{reg.geoid_grid} not fetched (pixi run fetch-geoid --region {region})")
    lon, lat, h = crs.vertical_transformer().transform(*reg.check_point, 0.0)
    assert reg.separation_range[0] < h < reg.separation_range[1]
    assert h == pytest.approx(separation, abs=0.05)
    assert shapely.Point(lon, lat).within(shapely.box(*around))
