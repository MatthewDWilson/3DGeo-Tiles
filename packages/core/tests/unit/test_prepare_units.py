# SPDX-License-Identifier: AGPL-3.0-or-later
"""prepare building blocks: grid alignment, nodata share, overview-only ortho reads."""

from __future__ import annotations

import threading
from collections.abc import Iterator
from pathlib import Path

import numpy as np
import pytest
import rasterio
import shapely
from osgeo import gdal

from three_dgeo_tiles import crs
from three_dgeo_tiles.prepare.lidar import where_clause
from three_dgeo_tiles.prepare.ortho import mosaic_ortho
from three_dgeo_tiles.prepare.rasters import NODATA, aligned_bounds, nodata_share
from three_dgeo_tiles.serve import make_server

gdal.UseExceptions()
X0, Y0, RES, N = 1571000.0, 5197400.0, 0.04, 2048


def test_aligned_bounds() -> None:
    b = aligned_bounds((1571859.47, 5196641.98, 1572000.2, 5196700.0), 256, 1.0)
    assert b == (1571603.0, 5196385.0, 1572257.0, 5196956.0)
    assert all(float(v).is_integer() for v in b)
    o = aligned_bounds((1571859.47, 5196641.98, 1572000.2, 5196700.0), 0, 4.0)
    assert all(v % 4 == 0 for v in o)


def test_nodata_share(tmp_path: Path) -> None:
    data = np.ones((100, 100), dtype="float32")
    data[:, :25] = NODATA  # west quarter missing
    path = tmp_path / "d.tif"
    with rasterio.open(
        path, "w", driver="GTiff", width=100, height=100, count=1, dtype="float32",
        crs="EPSG:2193", transform=rasterio.transform.from_origin(X0, Y0, 1, 1), nodata=NODATA,
    ) as ds:  # fmt: skip
        ds.write(data, 1)
    whole = shapely.box(X0, Y0 - 100, X0 + 100, Y0)
    assert nodata_share(path, whole) == pytest.approx(0.25)
    east = shapely.box(X0 + 50, Y0 - 100, X0 + 100, Y0)
    assert nodata_share(path, east) == 0.0


def test_where_clause() -> None:
    assert where_clause([1, 6], 2.0) == (
        "(Classification == 1 || Classification == 6) && HeightAboveGround > 2.0"
    )


@pytest.fixture
def served_cog(tmp_path: Path) -> Iterator[tuple[str, int]]:
    """A 0.04 m RGBA COG with overviews, served over HTTP with Range support."""
    root = tmp_path / "srv"
    root.mkdir()
    (root / "tileset.json").write_text("{}")
    viewer = tmp_path / "viewer"
    viewer.mkdir()
    (viewer / "index.html").write_text("<html></html>")
    rng = np.random.default_rng(1)
    mem = gdal.GetDriverByName("MEM").Create("", N, N, 4, gdal.GDT_Byte)
    mem.SetGeoTransform((X0, RES, 0, Y0, 0, -RES))
    mem.SetProjection("EPSG:2193")
    for b in range(1, 4):
        mem.GetRasterBand(b).WriteArray(rng.integers(0, 255, (N, N), dtype=np.uint8))
    mem.GetRasterBand(4).WriteArray(np.full((N, N), 255, dtype=np.uint8))
    mem.GetRasterBand(4).SetColorInterpretation(gdal.GCI_AlphaBand)
    gdal.GetDriverByName("COG").CreateCopy(
        str(root / "src.tif"), mem, options=["COMPRESS=DEFLATE", "OVERVIEWS=AUTO", "BLOCKSIZE=256"]
    )
    size = (root / "src.tif").stat().st_size
    server = make_server(root, viewer, port=0)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"/vsicurl/http://127.0.0.1:{port}/tiles/src.tif", size
    finally:
        server.shutdown()
        server.server_close()


def test_ortho_reads_overviews_only(tmp_path: Path, served_cog: tuple[str, int]) -> None:
    url, size = served_cog
    side = N * RES
    dest = tmp_path / "ortho.tif"
    info = mosaic_ortho([url], dest, (X0, Y0 - side, X0 + side, Y0), res=4 * RES)
    assert (info["width"], info["height"]) == (N // 4, N // 4)
    # The 1/4 overview holds 1/16 of the pixels; allow headers and block slack.
    assert 0 < info["network_bytes_read"] < 0.25 * size, (info, size)
    with rasterio.open(dest) as ds:
        assert ds.count == 3 and ds.res == pytest.approx((0.16, 0.16))
        assert ds.profile["compress"].lower() == "jpeg"


def _job(tmp_path: Path, footprints: str = "fp.fgb") -> dict[str, object]:
    return {
        "src": str(tmp_path / "t.laz"), "dest": str(tmp_path / "out.laz"),
        "crop_wkt": "POLYGON ((0 0, 1 0, 1 1, 0 0))", "dem": "dem.tif",
        "footprints": footprints, "reclass": {"from_classes": [1, 6], "hag_min_m": 2.0},
    }  # fmt: skip


def test_pipeline_stages_footprint_override(tmp_path: Path) -> None:
    from three_dgeo_tiles.prepare.lidar import pipeline_stages

    types = [s["type"] for s in pipeline_stages(_job(tmp_path))]
    assert "filters.overlay" in types
    sub = pipeline_stages(_job(tmp_path), "near.fgb")
    assert next(s for s in sub if s["type"] == "filters.overlay")["datasource"] == "near.fgb"
    assert "filters.overlay" not in [s["type"] for s in pipeline_stages(_job(tmp_path), "")]


def test_tile_footprints_keeps_only_those_near_the_tile(tmp_path: Path) -> None:
    """Each LiDAR tile gets only the footprints that meet its bounds (Christchurch:
    PDAL's overlay tests every polygon against every point)."""
    import json

    import geopandas as gpd
    import pdal

    from three_dgeo_tiles.prepare.lidar import tile_footprints

    pts = np.zeros(4, dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("Classification", "u1")])
    pts["X"], pts["Y"] = [100, 110, 100, 110], [200, 200, 210, 210]
    laz = tmp_path / "t.laz"
    w = pdal.Pipeline(json.dumps([{"type": "writers.las", "filename": str(laz)}]), arrays=[pts])
    w.execute()
    polys = [shapely.box(104, 204, 106, 206), shapely.box(500, 500, 510, 510),
             shapely.box(109, 209, 130, 230)]  # fmt: skip
    gpd.GeoDataFrame({"cls": [6, 6, 6]}, geometry=polys, crs="EPSG:2193").to_file(
        tmp_path / "fp.fgb", driver="FlatGeobuf", SPATIAL_INDEX="NO"
    )
    job = _job(tmp_path, str(tmp_path / "fp.fgb"))
    out = tile_footprints(job, tmp_path / "near.fgb")
    assert out == str(tmp_path / "near.fgb")
    assert len(gpd.read_file(out)) == 2
    far = gpd.GeoDataFrame({"cls": [6]}, geometry=[polys[1]], crs="EPSG:2193")
    far.to_file(tmp_path / "far.fgb", driver="FlatGeobuf", SPATIAL_INDEX="NO")
    assert tile_footprints(_job(tmp_path, str(tmp_path / "far.fgb")), tmp_path / "x.fgb") == ""


def test_build_context_takes_the_lock_from_the_profile_aoi(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A source profile's aoi_id selects the default lock (not pipeline.yml's POC id)."""
    from three_dgeo_tiles.pipeline import build

    monkeypatch.setattr(build, "data_dir", lambda: tmp_path)
    aoi = Path(__file__).parents[4] / "aoi.geojson"
    with pytest.raises(Exception) as exc:
        build.build_context(aoi, None, aoi_id="christchurch-central")
    assert "christchurch-central" in str(exc.value)


def test_roofer_batch_timeout_grows_with_the_largest_footprint() -> None:
    """Christchurch: one 33,738 m2 footprint took 574 s alone; the old limit
    (300 + 2 s per building) gave its batch of 164 only 628 s."""
    from three_dgeo_tiles.buildings.roofer import batch_timeout

    assert batch_timeout([150.0] * 164) < 700
    assert batch_timeout([33738.0] + [150.0] * 163) > 2 * 574
    assert batch_timeout([]) == 300.0


def test_window_boxes_cover_bounds_on_the_pixel_grid() -> None:
    from three_dgeo_tiles.prepare.ortho import window_boxes

    boxes = window_boxes((1000.0, 2000.0, 2100.0, 2600.0), 500.0, 0.16)
    assert len(boxes) == 3 * 2
    assert boxes[0] == pytest.approx((1000.0, 2100.0, 1500.0, 2600.0))
    assert boxes[-1] == pytest.approx((2000.0, 2000.0, 2100.0, 2100.0))
    area = sum((r - le) * (t - b) for le, b, r, t in boxes)
    assert area == pytest.approx(1100.0 * 600.0)


def test_jp2_ortho_is_warped_in_windows(tmp_path: Path) -> None:
    """ADR 0042: a JPEG 2000 source goes through the windowed path, same output grid."""
    if gdal.GetDriverByName("JP2OpenJPEG") is None:
        pytest.skip("no JPEG 2000 driver")
    n, res = 400, 0.1
    mem = gdal.GetDriverByName("MEM").Create("", n, n, 3, gdal.GDT_Byte)
    mem.SetGeoTransform((X0, res, 0, Y0, 0, -res))
    mem.SetProjection(crs.horizontal_crs())
    for b in range(3):
        mem.GetRasterBand(b + 1).WriteArray(
            (np.add.outer(np.arange(n), np.arange(n)) % 255).astype(np.uint8)
        )
    src = tmp_path / "src.jp2"
    gdal.GetDriverByName("JP2OpenJPEG").CreateCopy(str(src), mem, options=["QUALITY=100"])
    dest = tmp_path / "ortho.tif"
    side = n * res
    info = mosaic_ortho([str(src)], dest, (X0, Y0 - side, X0 + side, Y0), res=0.16, window_m=16.0)
    assert info["windows_m"] == 16.0
    assert (info["width"], info["height"]) == (250, 250)
    assert not (tmp_path / "ortho.windows").exists()
    with rasterio.open(dest) as ds:
        assert ds.count == 3 and ds.profile["compress"].lower() == "jpeg"
