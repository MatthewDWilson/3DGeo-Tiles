# SPDX-License-Identifier: AGPL-3.0-or-later
"""Overture records that span the globe (Mamirauá, plan M14): parts that do not project
into the region's UTM zone are dropped instead of reaching GEOS as ``inf``."""

from __future__ import annotations

import numpy as np
import pytest
import shapely
from shapely.geometry import MultiPolygon, Point, box

from three_dgeo_tiles import crs
from three_dgeo_tiles.features import overture as ov


@pytest.fixture(autouse=True)
def _zone_20s(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "br-utm20")


def test_far_parts_are_dropped_and_near_parts_kept() -> None:
    near = box(-65.25, -2.75, -65.21, -2.72)  # the Mamirauá AOI
    far = box(-155.2, -3.7, -155.0, -3.5)  # 92 degrees from zone 20S: inf in UTM
    geom = ov.to_nztm(MultiPolygon([near, far]))
    assert geom.geom_type == "MultiPolygon" and len(geom.geoms) == 1
    assert np.isfinite(shapely.get_coordinates(geom)).all()
    halo = ov.to_nztm(Point(-65.23, -2.738)).buffer(50.0)
    assert halo.intersects(geom)  # the GEOS predicate that failed before


def test_a_record_with_nothing_left_is_empty() -> None:
    geom = ov.to_nztm(box(-155.2, -3.7, -155.0, -3.5))
    assert geom.is_empty and geom.geom_type == "Polygon"
    assert not ov.to_nztm(Point(-65.23, -2.738)).buffer(50.0).intersects(geom)


def test_finite_geometries_are_unchanged() -> None:
    g = box(-65.25, -2.75, -65.21, -2.72)
    expected = shapely.transform(
        g, lambda xy: np.column_stack(crs.to_projected().transform(xy[:, 0], xy[:, 1]))
    )
    assert shapely.equals_exact(ov.to_nztm(g), expected, tolerance=0.0)
