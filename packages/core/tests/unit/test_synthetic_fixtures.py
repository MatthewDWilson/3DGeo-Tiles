# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tiny synthetic fixtures (scripts/make_synthetic_fixtures.py) are consistent."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pdal
import rasterio
import shapely

SYN = Path(__file__).resolve().parents[1] / "fixtures" / "synthetic"


def test_synthetic_scene_is_consistent() -> None:
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(SYN / "tiny.laz")}]))
    p.execute()
    pts = p.arrays[0]
    assert len(pts) == 1600
    assert set(np.unique(pts["Classification"]).tolist()) == {2, 5, 6}
    assert "2193" in p.metadata["metadata"]["readers.las"]["comp_spatialreference"]

    fc = json.loads((SYN / "tiny_footprints.geojson").read_text())
    fp = shapely.geometry.shape(fc["features"][0]["geometry"])
    roof = pts[pts["Classification"] == 6]
    assert shapely.contains_xy(fp, roof["X"], roof["Y"]).all()

    with rasterio.open(SYN / "tiny_dem.tif") as dem:
        assert dem.crs.to_epsg() == 2193 and dem.res == (1.0, 1.0)
        ground = np.array([v[0] for v in dem.sample(zip(roof["X"], roof["Y"], strict=True))])
    hag = roof["Z"] - ground
    expected = fc["features"][0]["properties"]["roof_hag"]
    assert abs(float(np.median(hag)) - expected) < 0.2
