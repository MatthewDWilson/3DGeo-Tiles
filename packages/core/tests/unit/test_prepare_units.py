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
