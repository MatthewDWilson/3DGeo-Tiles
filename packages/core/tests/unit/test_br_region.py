# SPDX-License-Identifier: AGPL-3.0-or-later
"""The br-utm21 region (ADR 0097): SIRGAS 2000 / UTM 21S with EGM2008 heights."""

from __future__ import annotations

import pytest
import shapely

from three_dgeo_tiles import crs


def test_tapajos_heights_use_egm2008_in_zone_21s(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "br-utm21")
    reg = crs.region()
    assert reg.horizontal_crs == "EPSG:31981" and reg.vertical_crs == "EPSG:3855"
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip("EGM2008 grid not fetched (pixi run fetch-geoid --region br-utm21)")
    lon, lat, h = crs.vertical_transformer().transform(*reg.check_point, 0.0)
    assert reg.separation_range[0] < h < reg.separation_range[1]
    assert h == pytest.approx(-17.81, abs=0.05)  # EGM2008 at TAP_A03 (ADR 0097)
    assert shapely.Point(lon, lat).within(shapely.box(-54.962, -3.137, -54.946, -3.112))
