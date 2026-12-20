# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ca-utm18 region and the Ottawa sources (ADR 0093): a national tile index in its
own CRS, COG windows named by a STAC item, ImageServer chunks and CGVD2013 heights.
Offline (respx-mocked), except the geoid test, which needs the grid (skipped without it).
"""

from __future__ import annotations

import json
import zipfile
from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlparse

import geopandas as gpd
import httpx
import numpy as np
import pytest
import respx
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.sources.arcgis_image import chunks, export_url
from three_dgeo_tiles.sources.base import Context
from three_dgeo_tiles.sources.config import Profile, SourceDescriptor
from three_dgeo_tiles.sources.http import HttpClient
from three_dgeo_tiles.sources.registry import acquire_sources, resolve_sources
from three_dgeo_tiles.sources.zenodo_cog import extract_window

ROOT = Path(__file__).resolve().parents[4]
CE = "https://ce.example.org/pc/VILLE/P2020/"
IMG = "https://img.example.org/arcgis/rest/services/Imagery/ImageServer"


@pytest.fixture
def ca(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "ca-utm18")


def _ctx(tmp: Path) -> Context:
    return Context(
        load_aoi(ROOT / "aois" / "ottawa-rockcliffe.geojson", "ottawa-rockcliffe"),
        50.0,
        tmp / "cache" / "sources",
        HttpClient(wait_multiplier=0.0),
        now=lambda: "2026-01-01T00:00:00Z",
    )


def _desc(sid: str, adapter: str, role: str, params: dict[str, Any]) -> SourceDescriptor:
    return SourceDescriptor(
        id=sid,
        adapter=adapter,  # type: ignore[arg-type]
        role=role,  # type: ignore[arg-type]
        title=sid,
        licence="Open Government Licence - Canada",
        attribution=sid,
        params=params,
    )


def _profile(*ids: str) -> Profile:
    return Profile(
        id="t", aoi_id="ottawa-rockcliffe", region="ca-utm18", halo_m=50, sources=list(ids)
    )


def _index_zip(tmp: Path) -> bytes:
    """A CanElevation-like index in EPSG:4617: two projects over the AOI, one far away."""
    aoi = shapely.box(-75.690, 45.440, -75.665, 45.458)
    rows = [
        ("P2020", "3695034", aoi.buffer(0.002)),
        ("P2019", "3695034", aoi.buffer(0.002)),  # another project: filtered out
        ("P2020", "9999999", shapely.box(-74.0, 46.0, -73.9, 46.1)),
    ]
    gdf = gpd.GeoDataFrame(
        {
            "Project": [r[0] for r in rows],
            "Tile_name": [r[1] for r in rows],
            "URL": [f"https://ce.example.org/pc/VILLE/{r[0]}/{r[1]}.copc.laz" for r in rows],
        },
        geometry=[r[2] for r in rows],
        crs="EPSG:4617",
    )
    d = tmp / "idx"
    d.mkdir()
    gdf.to_file(d / "Index.shp")
    z = tmp / "Index.zip"
    with zipfile.ZipFile(z, "w") as zf:
        for f in sorted(d.iterdir()):
            zf.write(f, f.name)
    return z.read_bytes()


@pytest.mark.usefixtures("ca")
@respx.mock
def test_national_index_in_its_own_crs_filtered_to_one_project(tmp_path: Path) -> None:
    respx.get("https://ce.example.org/Index.zip").mock(
        return_value=httpx.Response(200, content=_index_zip(tmp_path))
    )
    body = b"LASF" + b"\0" * 100
    respx.head(CE + "3695034.copc.laz").mock(
        return_value=httpx.Response(200, headers={"content-length": str(len(body))})
    )
    respx.get(CE + "3695034.copc.laz").mock(return_value=httpx.Response(200, content=body))
    desc = _desc(
        "nrcan.test",
        "http_bulk_tiles",
        "lidar",
        {
            "collection": "P2020",
            "index_url": "https://ce.example.org/Index.zip",
            "index_crs": "EPSG:4617",
            "filter": {"Project": "P2020"},
            "name_field": "Tile_name",
            "suffix": ".copc.laz",
            "url_field": "URL",
            "base_url": CE,
            "expected_aoi_tiles": ["3695034"],
        },
    )
    ctx = _ctx(tmp_path)
    entry = resolve_sources(_profile(desc.id), [desc], ctx).lock.entry(desc.id)
    assert [a.id for a in entry.assets if a.role == "data"] == ["3695034.copc.laz"]
    assert entry.coverage == 1.0 and entry.version["tiles_in_aoi"] == 1
    lock = acquire_sources(
        resolve_sources(_profile(desc.id), [desc], ctx).lock, {desc.id: desc}, ctx
    )
    assert all(a.sha256 and a.path for a in lock.entry(desc.id).assets)


def test_window_bounds_are_transformed_to_the_rasters_crs(tmp_path: Path) -> None:
    """``extract_window`` with CRS84 bounds on a raster in EPSG:3979 (HRDEM's CRS)."""
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import transform_bounds

    b = (-75.690, 45.440, -75.665, 45.458)
    x0, y0, x1, y1 = transform_bounds("OGC:CRS84", "EPSG:3979", *b)
    src = tmp_path / "big.tif"
    w, h = int(x1 - x0) + 400, int(y1 - y0) + 400
    with rasterio.open(
        src, "w", driver="GTiff", width=w, height=h, count=1, dtype="float32",
        crs="EPSG:3979", transform=from_origin(x0 - 200, y1 + 200, 1.0, 1.0),
    ) as dst:  # fmt: skip
        dst.write(np.arange(w * h, dtype="float32").reshape(1, h, w))
    out = tmp_path / "win.tif"
    extract_window(str(src), b, out)
    with rasterio.open(out) as r:
        assert r.crs.to_epsg() == 3979
        rb = r.bounds
        assert rb.left <= x0 and rb.bottom <= y0 and rb.right >= x1 and rb.top >= y1
        assert r.width < w and r.height < h  # a window, not the whole file


def test_image_chunks_are_on_a_fixed_grid() -> None:
    a = chunks((447000.0, 5032100.0, 448900.0, 5034200.0), 0.16, 4000)
    b = chunks((447010.0, 5032130.0, 448880.0, 5034150.0), 0.16, 4000)
    assert a == b  # the same chunks for a slightly different halo
    assert all(c[2] - c[0] == pytest.approx(640.0) for c in a)
    assert a[0][0] <= 447000.0 and a[-1][2] >= 448900.0
    u = urlparse(export_url(IMG, a[0], 4000, 2959, "Project = 'DRAPE2024'", None))
    q = {k: v[0] for k, v in parse_qs(u.query).items()}
    assert u.path.endswith("/exportImage") and q["bboxSR"] == q["imageSR"] == "2959"
    assert q["size"] == "4000,4000" and q["format"] == "tiff"
    assert json.loads(q["mosaicRule"])["where"] == "Project = 'DRAPE2024'"


@pytest.mark.usefixtures("ca")
def test_ottawa_heights_use_cgg2013() -> None:
    reg = crs.region()
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip("CGG2013 grid not fetched (pixi run fetch-geoid --region ca-utm18)")
    t = crs.vertical_transformer()
    assert "vgridshift" in t.definition and reg.geoid_grid in t.definition
    lon, lat, h = t.transform(*reg.check_point, 0.0)
    assert reg.separation_range[0] < h < reg.separation_range[1]
    assert h == pytest.approx(-32.54, abs=0.05)  # CGG2013 at Rockcliffe (ADR 0093)
    assert shapely.Point(lon, lat).within(shapely.box(-75.7, 45.43, -75.65, 45.47))


@pytest.mark.usefixtures("ca")
def test_dem_in_another_projection_is_warped_with_its_own_crs_and_nodata(
    tmp_path: Path,
) -> None:
    """HRDEM is in EPSG:3979 with nodata -32767: prepare must read it as such, not as the
    region's UTM CRS (which put the window far outside the AOI)."""
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import transform_bounds

    from three_dgeo_tiles.prepare.rasters import NODATA, _foreign_source, warp_elevation

    x0, y0, x1, y1 = transform_bounds("EPSG:2959", "EPSG:3979", 447000, 5032000, 447200, 5032200)
    w, h = int(x1 - x0) + 40, int(y1 - y0) + 40
    a = np.full((1, h, w), 60.0, dtype="float32")
    a[0, :5, :] = -32767.0
    src = tmp_path / "hrdem.tif"
    with rasterio.open(
        src, "w", driver="GTiff", width=w, height=h, count=1, dtype="float32",
        crs="EPSG:3979", transform=from_origin(x0 - 20, y1 + 20, 1.0, 1.0), nodata=-32767.0,
    ) as dst:  # fmt: skip
        dst.write(a)
    assert _foreign_source(str(src)) is not None
    out = tmp_path / "dem.tif"
    warp_elevation([str(src)], out, (447050.0, 5032050.0, 447150.0, 5032150.0), 1.0)
    with rasterio.open(out) as r:
        d = r.read(1)
    assert r.nodata == NODATA and np.all(d == pytest.approx(60.0))

    utm = tmp_path / "utm.tif"
    with rasterio.open(
        utm,
        "w",
        driver="GTiff",
        width=4,
        height=4,
        count=1,
        dtype="float32",
        crs="EPSG:26918",
        transform=from_origin(447000, 5032004, 1.0, 1.0),
    ) as dst:  # fmt: skip  (NAD83 / UTM 18N: the same projection as the region's)
        dst.write(np.zeros((1, 4, 4), dtype="float32"))
    assert _foreign_source(str(utm)) is None
