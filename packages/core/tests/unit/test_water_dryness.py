# SPDX-License-Identifier: AGPL-3.0-or-later
"""Wet or dry per water feature (ADR 0066): evidence and rule, on synthetic data."""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pdal
import pytest
import rasterio
from affine import Affine
from shapely.geometry import box

from three_dgeo_tiles.water.dryness import (
    DRY,
    WET,
    PointCounts,
    bed_colours,
    decide,
    imagery_evidence,
)
from three_dgeo_tiles.water.stage import point_counts

CFG = {
    "ndwi_threshold": 0.1,
    "ndwi_wet_share": 0.3,
    "ndwi_dry_share": 0.1,
    "density_wet_ratio": 0.5,
    "density_dry_ratio": 0.8,
    "class9_wet_share": 0.2,
    "class9_dry_share": 0.02,
}
DRY_LIDAR = {"density_ratio": 1.0, "class9_share": 0.0}
WET_LIDAR = {"density_ratio": 0.3, "class9_share": 0.0}


@pytest.mark.parametrize(
    ("img", "lid", "intermittent", "state", "basis"),
    [
        ({"ndwi_water_share": 0.8}, DRY_LIDAR, None, WET, "imagery"),  # pool, no class 9
        ({"ndwi_water_share": 0.02}, DRY_LIDAR, True, DRY, "imagery+lidar"),  # wash
        ({"ndwi_water_share": 0.02}, None, None, DRY, "imagery"),
        ({"ndwi_water_share": 0.02}, WET_LIDAR, True, DRY, "imagery"),  # occluded drain
        ({"ndwi_water_share": 0.2}, WET_LIDAR, None, WET, "lidar"),  # unclear imagery
        ({"ndwi_water_share": 0.2}, DRY_LIDAR, True, WET, "default"),  # in between
        (None, DRY_LIDAR, True, DRY, "lidar+intermittent"),
        (None, DRY_LIDAR, False, WET, "default"),  # NZ stream under trees stays wet
        (None, DRY_LIDAR, None, WET, "default"),
        (None, {"density_ratio": 1.0, "class9_share": 0.5}, True, WET, "lidar"),
        (None, None, True, WET, "default"),
    ],
)
def test_decide(img, lid, intermittent, state, basis) -> None:
    s, conf, b = decide(img, lid, intermittent, CFG)
    assert (s, b) == (state, basis)
    assert 0 < conf <= 1


def _raster(path: Path, data: np.ndarray, tf: Affine) -> Path:
    with rasterio.open(
        path, "w", driver="GTiff", width=data.shape[1], height=data.shape[0], count=1,
        dtype="float32", transform=tf, crs="EPSG:2193", nodata=np.nan,
    ) as dst:  # fmt: skip
        dst.write(data.astype(np.float32), 1)
    return path


def test_imagery_evidence(tmp_path: Path) -> None:
    ndwi = np.full((40, 40), -0.2)
    ndwi[10:20, 10:20] = 0.5  # a 5 m x 5 m pool at 0.5 m
    path = _raster(tmp_path / "ndwi.tif", ndwi, Affine(0.5, 0, 0, 0, -0.5, 20))
    with rasterio.open(path) as src:
        pool = imagery_evidence(box(5, 10, 10, 15), src, 0.1, 20)
        wash = imagery_evidence(box(12, 2, 18, 8), src, 0.1, 20)
        tiny = imagery_evidence(box(0, 0, 1, 1), src, 0.1, 20)
    assert pool == {"ndwi_water_share": 1.0, "pixels": 100}
    assert wash is not None and wash["ndwi_water_share"] == 0.0
    assert tiny is None


def test_point_counts_evidence() -> None:
    total = np.full((30, 30), 20, np.int32)
    c9 = np.zeros((30, 30), np.int32)
    total[10:20, 10:20] = 4  # sparse returns over water
    c9[10:20, 10:20] = 1
    counts = PointCounts(total, c9, Affine(1, 0, 0, 0, -1, 30))
    pool = counts.evidence(box(10, 10, 20, 20), 5.0, 50)
    assert pool is not None
    assert pool["density_m2"] == 4.0 and pool["ring_density_m2"] == 20.0
    assert pool["density_ratio"] == 0.2
    assert pool["class9_points"] == 100 and pool["class9_share"] == 0.25
    assert counts.evidence(box(100, 100, 110, 110), 5.0, 50) is None  # no LiDAR there


def test_bed_colours() -> None:
    ortho = np.zeros((3, 4, 4), np.uint8)
    ortho[0] = 200
    xy = np.array([[0.5, 3.5], [10.0, 10.0]])
    out = bed_colours(xy, ortho, Affine(1, 0, 0, 0, -1, 4), (100, 100, 100), 0.5)
    assert out.tolist() == [[150, 50, 50, 255], [100, 100, 100, 255]]  # off the ortho


def test_point_counts_worker(tmp_path: Path) -> None:
    rng = np.random.default_rng(1)
    n = 5000
    a = np.zeros(
        n,
        dtype=[
            ("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("Classification", "u1"),
            ("ReturnNumber", "u1"), ("NumberOfReturns", "u1"),
        ],
    )  # fmt: skip
    a["X"] = rng.uniform(0, 9.98, n)  # LAS scale 0.01: 9.999 would round to 10.0
    a["Y"] = rng.uniform(0.01, 9.99, n)
    a["Classification"] = np.where(a["X"] < 5, 9, 2)
    a["NumberOfReturns"] = 2
    a["ReturnNumber"] = np.where(np.arange(n) % 5 == 0, 2, 1)  # every fifth: a 2nd return
    first = a["ReturnNumber"] == 1
    laz = tmp_path / "t.laz"
    pdal.Pipeline(
        json.dumps([{"type": "writers.las", "filename": str(laz), "compression": "laszip"}]),
        arrays=[a],
    ).execute()
    out = tmp_path / "c.npz"
    r = point_counts(
        {"laz": str(laz), "origin": [0.0, 10.0], "shape": [5, 5], "cell_m": 2.0, "out": str(out)}
    )
    with np.load(out) as z:
        assert z["total"].sum() == r["points"] == int(first.sum())  # first returns only
        assert z["c9"].sum() == r["class9"] == int((first & (a["X"] < 5)).sum())
        assert z["c9"][:, 3:].sum() == 0  # class 9 only west of x = 5
