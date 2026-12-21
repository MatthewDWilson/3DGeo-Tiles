"""The vegetation detail distance (ADR 0101)."""

import math

import pytest

from three_dgeo_tiles.vegetation.stage import detail_l3_error, distance_to_error


def test_distance_to_error_matches_cesium_refinement() -> None:
    # CesiumJS refines when error * height / (distance * 2 tan(fov/2)) > max SSE
    e = distance_to_error(1000.0)
    sse = e * 1080 / (1000.0 * 2 * math.tan(math.radians(30)))
    assert sse == pytest.approx(16.0, rel=1e-3)
    assert distance_to_error(117.0) == pytest.approx(2.0, abs=0.01)  # today's l3_error


def test_the_setting_overrides_l3_error_and_null_keeps_it() -> None:
    assert detail_l3_error({"l3_error": 2.0, "detail_distance_m": None}) == 2.0
    assert detail_l3_error({"l3_error": 2.0}) == 2.0
    assert detail_l3_error({"l3_error": 2.0, "detail_distance_m": 1000}) == pytest.approx(
        17.1, abs=0.05
    )
