# SPDX-License-Identifier: AGPL-3.0-or-later
"""North American products at their true place on the globe (ADR 0153 §4, #347)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles import crs


class _Fixed:
    """A vertical transformer that returns one place: lon, lat and h + H."""

    def __init__(self, lon: float, lat: float, h: float) -> None:
        self.lon, self.lat, self.h = lon, lat, h

    def transform(self, x: Any, y: Any, z: Any, errcheck: bool = True) -> tuple[Any, Any, Any]:
        z = np.asarray(z, dtype=np.float64)
        return np.full_like(z, self.lon), np.full_like(z, self.lat), self.h + z


def test_a_nad83_anchor_is_lowered_by_the_step(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(crs, "horizontal_crs", lambda: "EPSG:6347")  # NAD83(2011) / UTM 18N
    t = _Fixed(-73.25, 44.5, -28.0)  # Burlington: GEOID18 separation about -28 m
    a = crs.make_anchor(0.0, 0.0, t)
    assert a.step == pytest.approx(1.13, abs=0.05)
    assert a.h == pytest.approx(-28.0)  # the region's own ellipsoidal height is kept
    want = crs.geodetic_to_ecef(-73.25, 44.5, -28.0 - a.step)
    assert np.allclose(a.ecef, want, atol=1e-6)
    # Inside the product nothing moves: the anchor is still ENU (0, 0, 0), and a point
    # 10 m above it is 10 m up.
    enu = crs.nztm_to_enu(np.array([[0.0, 0.0, 0.0], [0.0, 0.0, 10.0]]), a, t)  # type: ignore[arg-type]
    assert np.allclose(enu[0], 0.0, atol=1e-6)
    assert np.allclose(enu[1], [0.0, 0.0, 10.0], atol=1e-6)


def test_other_regions_have_no_step(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(crs, "horizontal_crs", lambda: "EPSG:2193")
    a = crs.make_anchor(0.0, 0.0, _Fixed(172.6, -43.5, 12.0))  # type: ignore[arg-type]
    assert a.step == 0.0
    assert np.allclose(a.ecef, crs.geodetic_to_ecef(172.6, -43.5, 12.0), atol=1e-6)


def test_an_anchor_round_trips_through_its_fields(monkeypatch: pytest.MonkeyPatch) -> None:
    """Stages pass the anchor as a dict (``Anchor(**job["anchor"])``)."""
    import dataclasses

    monkeypatch.setattr(crs, "horizontal_crs", lambda: "EPSG:6347")
    a = crs.make_anchor(0.0, 0.0, _Fixed(-73.25, 44.5, -28.0))  # type: ignore[arg-type]
    assert crs.Anchor(**dataclasses.asdict(a)) == a
