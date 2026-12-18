# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sentinel-2 water evidence (ADR 0067): the ``stac_series`` adapter (respx-mocked),
the per-scene masks from local GeoTIFFs, the water frequency, the wet-or-dry rule with
Sentinel-2, and the comparison table."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import httpx
import numpy as np
import pytest
import rasterio
import respx
from affine import Affine
from rasterio.transform import from_origin
from shapely.geometry import LineString, box

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.sources.base import Context, CoverageError
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import HttpClient
from three_dgeo_tiles.sources.stac_series import StacSeries
from three_dgeo_tiles.water.dryness import DRY, WET, decide
from three_dgeo_tiles.water.satellite import WaterFrequency, scene_jobs, scene_water
from three_dgeo_tiles.water.stage import sentinel2_check

ROOT = Path(__file__).resolve().parents[4]
API = "https://stac.example.org/v1"
CFG: dict[str, Any] = {
    "ndwi_wet_share": 0.3,
    "ndwi_dry_share": 0.1,
    "density_wet_ratio": 0.5,
    "density_dry_ratio": 0.8,
    "class9_wet_share": 0.2,
    "class9_dry_share": 0.02,
    "s2_wet_freq": 0.15,
    "s2_dry_freq": 0.05,
}


@pytest.fixture
def us(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "us-utm12")


def _ctx(tmp: Path) -> Context:
    return Context(
        load_aoi(ROOT / "aois" / "tucson-central.geojson", "tucson-central"),
        50.0,
        tmp / "cache" / "sources",
        HttpClient(wait_multiplier=0.0),
        now=lambda: "2026-01-01T00:00:00Z",
    )


def _desc(**params: Any) -> SourceDescriptor:
    return SourceDescriptor(
        id="copernicus.s2_test",
        adapter="stac_series",
        role="satellite_series",
        title="s2",
        licence="Copernicus",
        attribution="Contains modified Copernicus Sentinel data",
        params={
            "api_url": API,
            "collection": "sentinel-2-l2a",
            "datetime": "2023-01-01T00:00:00Z/2023-12-31T23:59:59Z",
            "assets": ["green", "nir", "scl"],
            "min_scenes": 2,
            **params,
        },
    )


def _item(iid: str, date: str, cloud: float, bbox: tuple[float, ...]) -> dict[str, Any]:
    return {
        "id": iid,
        "geometry": box(*bbox).__geo_interface__,
        "properties": {"datetime": f"{date}T18:00:00Z", "eo:cloud_cover": cloud},
        "assets": {
            k: {"href": f"https://cogs.example.org/{iid}/{k}.tif"} for k in ("green", "nir", "scl")
        },
    }


BIG = (-111.5, 31.8, -110.5, 32.6)  # contains the Tucson AOI
SMALL = (-111.0, 32.2, -110.99, 32.21)  # does not


@respx.mock
def test_stac_series_keeps_one_clear_scene_per_date(tmp_path: Path, us: None) -> None:
    items = [
        _item("S2B_a_20230104", "2023-01-04", 12.0, BIG),
        _item("S2A_b_20230104", "2023-01-04", 3.0, BIG),  # same date, clearer: kept
        _item("S2A_c_20230109", "2023-01-09", 0.5, BIG),
        _item("S2A_d_20230114", "2023-01-14", 80.0, BIG),  # too cloudy
        _item("S2A_e_20230119", "2023-01-19", 1.0, SMALL),  # misses the AOI
    ]
    route = respx.get(url__startswith=f"{API}/search").mock(
        return_value=httpx.Response(200, json={"features": items, "links": []})
    )
    entry = StacSeries().resolve(_desc(), _ctx(tmp_path))
    assert "datetime=2023-01-01" in str(route.calls[0].request.url)
    assert entry.version["items"] == ["S2A_b_20230104", "S2A_c_20230109"]
    assert entry.version["dates"] == ["2023-01-04", "2023-01-09"]
    assert [a.id for a in entry.assets][:3] == [
        "S2A_b_20230104.green",
        "S2A_b_20230104.nir",
        "S2A_b_20230104.scl",
    ]
    assert all(a.sha256 is None and a.path is None for a in entry.assets)
    assert StacSeries().acquire(entry, _desc(), _ctx(tmp_path)) == entry
    jobs = scene_jobs(entry)
    assert [j["item"] for j in jobs] == ["S2A_b_20230104", "S2A_c_20230109"]
    assert jobs[0]["scl"].endswith("/S2A_b_20230104/scl.tif")


@respx.mock
def test_stac_series_fails_with_too_few_scenes(tmp_path: Path, us: None) -> None:
    respx.get(url__startswith=f"{API}/search").mock(
        return_value=httpx.Response(
            200, json={"features": [_item("x", "2023-02-01", 1.0, BIG)], "links": []}
        )
    )
    with pytest.raises(CoverageError, match="minimum 2"):
        StacSeries().resolve(_desc(), _ctx(tmp_path))


def _tif(path: Path, data: np.ndarray, epsg: int = 32612) -> str:
    with rasterio.open(
        path, "w", driver="GTiff", width=data.shape[1], height=data.shape[0], count=1,
        dtype=data.dtype, crs=f"EPSG:{epsg}", transform=from_origin(500000, 3600000, 10, 10),
    ) as dst:  # fmt: skip
        dst.write(data, 1)
    return str(path)


def test_scene_water_masks_cloud_and_marks_water(tmp_path: Path) -> None:
    green = np.full((8, 8), 800, np.uint16)
    nir = np.full((8, 8), 2000, np.uint16)  # land: NDWI < 0
    nir[:, :2] = 300  # water in the first two columns: NDWI > 0
    scl = np.full((8, 8), 5, np.uint8)  # bare soil: clear
    scl[0, :] = 9  # cloud: not clear
    job = {
        "green": _tif(tmp_path / "g.tif", green),
        "nir": _tif(tmp_path / "n.tif", nir),
        "scl": _tif(tmp_path / "s.tif", scl),
        "bounds": [500000.0, 3599920.0, 500080.0, 3600000.0],
        "res_m": 10.0,
        "crs": "EPSG:32612",
        "ndwi_threshold": 0.0,
        "out": str(tmp_path / "scene.npz"),
    }
    info = scene_water(job)
    with np.load(job["out"]) as z:
        clear, water = z["clear"], z["water"]
    assert not clear[0].any() and clear[1:].all()
    assert water[1:, :2].all() and not water[:, 2:].any() and not water[0].any()
    assert info["water_pixels"] == 14


def test_water_frequency_evidence() -> None:
    clear = np.full((10, 10), 20, np.int32)
    water = np.zeros((10, 10), np.int32)
    water[4, 4] = 10  # one pixel with water in half the clear scenes
    clear[0, :] = 2  # too few clear scenes: ignored
    water[0, :] = 2
    wf = WaterFrequency(clear, water, Affine(10, 0, 0, 0, -10, 100), scenes=20)
    pool = box(41, 51, 49, 59)  # inside pixel (row 4, col 4)
    ev = wf.evidence(pool, min_clear=5)
    assert ev == {
        "s2_water_freq_max": 0.5,
        "s2_pixels": 1,
        "s2_clear_scenes_median": 20,
        "s2_scenes": 20,
    }
    top = LineString([(5, 95), (95, 95)]).buffer(1)  # only the cloudy top row
    assert wf.evidence(top, min_clear=5) is None
    assert wf.evidence(box(0, 0, 30, 30), min_clear=5)["s2_water_freq_max"] == 0.0  # type: ignore[index]


S2_WET = {"s2_water_freq_max": 0.6}
S2_DRY = {"s2_water_freq_max": 0.0}
S2_UNCLEAR = {"s2_water_freq_max": 0.1}
LID_DRY = {"density_ratio": 1.0, "class9_share": 0.0}
LID_SPARSE = {"density_ratio": 0.3, "class9_share": 0.0}
IMG_DRY = {"ndwi_water_share": 0.0}


@pytest.mark.parametrize(
    ("imagery", "lidar", "intermittent", "sat", "state", "basis"),
    [
        (None, None, None, S2_WET, WET, "sentinel2"),
        (None, LID_SPARSE, None, S2_WET, WET, "sentinel2"),
        (None, LID_DRY, True, S2_WET, DRY, "lidar+intermittent"),  # LiDAR beats a mixed pixel
        (None, None, True, S2_DRY, DRY, "sentinel2+intermittent"),
        (None, None, False, S2_DRY, WET, "default"),  # no water seen is not dry on its own
        (None, None, None, S2_DRY, WET, "default"),
        (None, None, True, S2_UNCLEAR, WET, "default"),
        (None, LID_DRY, True, S2_DRY, DRY, "lidar+sentinel2+intermittent"),
        (None, LID_SPARSE, True, S2_DRY, WET, "lidar"),
        (IMG_DRY, None, None, S2_WET, DRY, "imagery"),  # the imagery wins where it exists
        (None, None, True, None, WET, "default"),  # no Sentinel-2: as in ADR 0066
    ],
)
def test_decide_with_sentinel2(
    imagery: dict[str, Any] | None,
    lidar: dict[str, Any] | None,
    intermittent: bool | None,
    sat: dict[str, Any] | None,
    state: str,
    basis: str,
) -> None:
    got = decide(imagery, lidar, intermittent, CFG, sat)
    assert (got[0], got[2]) == (state, basis)


def test_sentinel2_check_table() -> None:
    states = {
        "a": {"state": "wet", "imagery": {"x": 1}, "s2_only": "wet", "s2_lidar": "wet"},
        "b": {"state": "wet", "imagery": {"x": 1}, "s2_only": "dry", "s2_lidar": "wet"},
        "c": {"state": "dry", "imagery": None, "s2_only": "dry", "s2_lidar": "dry"},
        "d": {"state": "dry", "imagery": None},  # no Sentinel-2 evidence: left out
    }
    t = sentinel2_check(states)
    assert t["s2_only"] == {
        "features": 3,
        "agree": 2,
        "agree_share": 0.6667,
        "wet->wet": 1,
        "wet->dry": 1,
        "dry->dry": 1,
        "dry->wet": 0,
    }
    assert t["s2_lidar"]["agree"] == 3
    assert t["s2_only_vs_imagery"]["features"] == 2
