# SPDX-License-Identifier: AGPL-3.0-or-later
"""The us-utm12 region and the Tucson sources (ADR 0065): EPT tiles, the TNM API,
NAIP tile keys and GEOID18 heights. Offline (respx-mocked), except the geoid test,
which needs the grid (skipped without it)."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import httpx
import numpy as np
import pytest
import respx
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.sources.base import Context
from three_dgeo_tiles.sources.config import Profile, SourceDescriptor
from three_dgeo_tiles.sources.ept import sort_points, tile_name, tiles_for
from three_dgeo_tiles.sources.http import HttpClient
from three_dgeo_tiles.sources.registry import acquire_sources, resolve_sources
from three_dgeo_tiles.sources.stac_api import latest_per_tile

ROOT = Path(__file__).resolve().parents[4]
EPT = "https://ept.example.org/AZ/ept.json"
TNM = "https://tnmaccess.nationalmap.gov/api/v1/products"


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


def _desc(sid: str, adapter: str, role: str, params: dict[str, Any], **kw: Any) -> SourceDescriptor:
    return SourceDescriptor(
        id=sid,
        adapter=adapter,  # type: ignore[arg-type]
        role=role,  # type: ignore[arg-type]
        title=sid,
        licence="Public domain",
        attribution=sid,
        params=params,
        **kw,
    )


def _profile(*ids: str) -> Profile:
    return Profile(id="t", aoi_id="tucson-central", region="us-utm12", halo_m=50, sources=list(ids))


def test_tiles_cover_the_bounds_half_open() -> None:
    assert tiles_for((500100.0, 3563000.0, 501000.0, 3563999.0), 1000) == [(500000, 3563000)]
    got = tiles_for((500900.0, 3563900.0, 501100.0, 3564100.0), 1000)
    assert got == [(500000, 3563000), (500000, 3564000), (501000, 3563000), (501000, 3564000)]
    assert tile_name(500000, 3563000, 1000) == "ept_0500_03563_1000.laz"


def test_sort_points_is_independent_of_input_order() -> None:
    rng = np.random.default_rng(1)
    dt = [("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("GpsTime", "f8"), ("Intensity", "u2")]
    a = np.zeros(500, dtype=dt)
    for k in ("X", "Y", "Z"):
        a[k] = rng.integers(0, 5, 500)  # many ties
    a["GpsTime"] = rng.integers(0, 3, 500)
    a["Intensity"] = rng.integers(0, 4, 500)
    b = a[rng.permutation(500)]
    assert sort_points(a).tobytes() == sort_points(b).tobytes()


@respx.mock
@pytest.mark.usefixtures("us")
def test_ept_resolve_lists_region_tiles(tmp_path: Path) -> None:
    from pyproj import Transformer

    t = Transformer.from_crs(4326, 3857, always_xy=True)
    x0, y0 = t.transform(-111.1, 32.1)
    x1, y1 = t.transform(-110.8, 32.4)
    meta = {
        "points": 123,
        "srs": {"authority": "EPSG", "horizontal": "3857"},
        "boundsConforming": [x0, y0, 0, x1, y1, 1000],
    }
    respx.get(EPT).mock(return_value=httpx.Response(200, content=json.dumps(meta).encode()))
    desc = _desc(
        "usgs.test", "ept", "lidar", {"ept_url": EPT, "tile_m": 1000}, vertical_crs="EPSG:5703"
    )
    entry = resolve_sources(_profile(desc.id), [desc], _ctx(tmp_path)).lock.entry(desc.id)
    assert entry.coverage == 1.0 and entry.version["points"] == 123
    names = [a.id for a in entry.assets]
    # The AOI plus 50 m halo spans x 500.7-503.4 km and y 3563.2-3566.0 km of UTM 12N.
    assert names[0] == "ept_0500_03563_1000.laz" and names[-1] == "ept_0503_03565_1000.laz"
    assert len(names) == 12 and len(entry.version["ept_json_sha256"]) == 64


@respx.mock
@pytest.mark.usefixtures("us")
def test_ept_outside_the_aoi_is_a_coverage_error(tmp_path: Path) -> None:
    meta = {"srs": {"horizontal": "3857"}, "boundsConforming": [0, 0, 0, 10, 10, 1]}
    respx.get(EPT).mock(return_value=httpx.Response(200, content=json.dumps(meta).encode()))
    desc = _desc("usgs.test", "ept", "lidar", {"ept_url": EPT}, vertical_crs="EPSG:5703")
    with pytest.raises(Exception, match=r"covers 0\.0% of the AOI"):
        resolve_sources(_profile(desc.id), [desc], _ctx(tmp_path))


@respx.mock
@pytest.mark.usefixtures("us")
def test_tnm_resolve_filters_by_project_and_acquires(tmp_path: Path) -> None:
    body = b"dem" * 50
    url = "https://prd-tnm.example.org/USGS_1M_12_x50y357_AZ_PimaCounty_2021_B21.tif"

    def item(title: str, href: str) -> dict[str, Any]:
        return {
            "title": title,
            "downloadURL": href,
            "sizeInBytes": len(body),
            "publicationDate": "2024-03-29",
            "boundingBox": {"minX": -111.1, "minY": 32.1, "maxX": -110.8, "maxY": 32.4},
        }

    doc = {
        "items": [
            item("USGS 1 Meter 12 x50y357 AZ_PimaCounty_2021_B21", url),
            item("USGS 1 Meter 12 x50y357 AZ_BrawleyRillito_2018_D19", url + ".old"),
        ]
    }
    respx.get(url__startswith=TNM).mock(return_value=httpx.Response(200, json=doc))
    respx.get(url).mock(return_value=httpx.Response(200, content=body))
    desc = _desc(
        "usgs.dem",
        "tnm",
        "dem",
        {"dataset": "Digital Elevation Model (DEM) 1 meter", "title_regex": "PimaCounty_2021_B21$"},
    )
    ctx = _ctx(tmp_path)
    lock = resolve_sources(_profile(desc.id), [desc], ctx).lock
    entry = lock.entry(desc.id)
    assert entry.version["items"] == ["USGS_1M_12_x50y357_AZ_PimaCounty_2021_B21.tif"]
    assert entry.coverage == 1.0
    (a,) = acquire_sources(lock, {desc.id: desc}, ctx).entry(desc.id).assets
    assert a.sha256 and a.size == len(body) and a.checksum_source == "download"


def test_naip_tile_keys_ignore_case_and_pick_the_year() -> None:
    pattern = str(
        next(
            s
            for s in __import__("yaml").safe_load(
                (ROOT / "config/sources/defaults.yml").read_text()
            )["sources"]
            if s["id"] == "usda.naip_az"
        )["params"]["tile_pattern"]
    )
    items = [
        {"id": i}
        for i in (
            "az_m_3211049_nw_12_.6_20170618_20171128",
            "az_m_3211049_nw_12_030_20231018_20240119",
            "az_m_3211049_NW_12_060_20250804",
        )
    ]
    assert [i["id"] for i in latest_per_tile(items, pattern, 2023)] == [items[1]["id"]]
    assert [i["id"] for i in latest_per_tile(items, pattern, None)] == [items[2]["id"]]
    assert re.compile(pattern)


@pytest.mark.usefixtures("us")
def test_tucson_heights_use_geoid18_with_proj_horizontal() -> None:
    reg = crs.region()
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip("GEOID18 grid not fetched (pixi run fetch-geoid --region us-utm12)")
    t = crs.vertical_transformer()
    assert "vgridshift" in t.definition and reg.geoid_grid in t.definition
    lon, lat, h = t.transform(*reg.check_point, 0.0)
    assert reg.separation_range[0] < h < reg.separation_range[1]
    assert h == pytest.approx(-29.29, abs=0.05)  # GEOID18 at downtown Tucson (ADR 0065)
    x, y = crs.to_projected("EPSG:4326").transform(lon, lat)
    assert x == pytest.approx(reg.check_point[0], abs=0.01)
    assert y == pytest.approx(reg.check_point[1], abs=0.01)
    assert shapely.Point(lon, lat).within(shapely.box(-111.0, 32.2, -110.9, 32.3))


def test_vegetation_falls_back_to_class_1_only_without_classes_3_to_5() -> None:
    from three_dgeo_tiles.vegetation.stage import vegetation_mode

    cfg = {"classes": [3, 4, 5], "fallback": {"from_class": 1}}
    tucson = {"1": 54608910, "2": 52863011, "6": 21726343, "7": 16765}  # ADR 0065
    assert vegetation_mode(tucson, cfg) == "fallback"
    assert vegetation_mode({**tucson, "4": 10}, cfg) == "classes"
    assert vegetation_mode(tucson, {"classes": [3, 4, 5]}) == "classes"  # no fallback set


def test_fallback_drops_points_near_footprints(tmp_path: Path) -> None:
    import geopandas as gpd

    from three_dgeo_tiles.vegetation.stage import _near_footprints

    fgb = tmp_path / "fp.fgb"
    gpd.GeoDataFrame(geometry=[shapely.box(0, 0, 10, 10)], crs="EPSG:6341").to_file(
        fgb, driver="FlatGeobuf"
    )
    xyz = np.array([[5.0, 5.0, 3.0], [10.5, 5.0, 3.0], [11.5, 5.0, 3.0], [30.0, 30.0, 3.0]])
    near = _near_footprints(xyz, {"footprints": str(fgb), "extra_buffer_m": 1.0})
    assert near.tolist() == [True, True, False, False]


def test_lidar_dsm_takes_the_highest_non_noise_return(tmp_path: Path) -> None:
    import pdal
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles.prepare.dsm import lidar_dsm

    dem = tmp_path / "dem.tif"
    with rasterio.open(
        dem, "w", driver="GTiff", width=3, height=2, count=1, dtype="float32",
        crs="EPSG:6341", transform=from_origin(100.0, 202.0, 1.0, 1.0), nodata=-9999.0,
    ) as d:  # fmt: skip
        d.write(np.full((1, 2, 3), 700.0, dtype="float32"))
    dt = [("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("Classification", "u1")]
    pts = np.array(
        [(100.5, 201.5, 705.0, 1), (100.6, 201.4, 709.0, 6), (100.7, 201.3, 750.0, 7),
         (101.5, 200.5, 702.0, 2)],
        dtype=dt,
    )  # fmt: skip
    laz = tmp_path / "t.laz"
    pdal.Writer.las(filename=str(laz), a_srs="EPSG:6341").pipeline(pts).execute()
    stats = lidar_dsm([laz], dem, tmp_path / "dsm.tif")
    with rasterio.open(tmp_path / "dsm.tif") as r:
        got = r.read(1)
    assert got[0, 0] == 709.0  # noise (class 7) left out
    assert got[1, 1] == 702.0 and got[0, 2] == 700.0  # empty cell: the DEM
    assert stats["filled_from_dem_share"] == pytest.approx(4 / 6)


def test_green_keeps_points_on_high_ndvi_cells(tmp_path: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles.vegetation.stage import _green

    path = tmp_path / "ndvi.tif"
    data = np.array([[0.4, 0.05], [np.nan, 0.12]], dtype="float32")
    with rasterio.open(
        path, "w", driver="GTiff", width=2, height=2, count=1, dtype="float32",
        crs="EPSG:6341", transform=from_origin(0.0, 1.0, 0.5, 0.5), nodata=np.nan,
    ) as d:  # fmt: skip
        d.write(data[None])
    xyz = np.array([[0.2, 0.8, 1], [0.7, 0.8, 1], [0.2, 0.2, 1], [0.7, 0.2, 1], [5.0, 5.0, 1]])
    assert _green(xyz.astype(float), str(path), 0.1).tolist() == [True, False, False, True, False]


def test_burlington_heights_use_geoid18_in_zone_18(monkeypatch: pytest.MonkeyPatch) -> None:
    """us-utm18 (ADR 0094): the same height system as us-utm12, in zone 18N."""
    monkeypatch.setenv(crs.REGION_ENV, "us-utm18")
    reg = crs.region()
    assert reg.horizontal_crs == "EPSG:6347" and reg.vertical_crs == "EPSG:5703"
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip("GEOID18 grid not fetched (pixi run fetch-geoid --region us-utm18)")
    lon, lat, h = crs.vertical_transformer().transform(*reg.check_point, 0.0)
    assert reg.separation_range[0] < h < reg.separation_range[1]
    assert h == pytest.approx(-29.10, abs=0.05)  # GEOID18 in the New North End (ADR 0094)
    assert shapely.Point(lon, lat).within(shapely.box(-73.26, 44.49, -73.23, 44.52))
