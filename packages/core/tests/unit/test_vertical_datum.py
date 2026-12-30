# SPDX-License-Identifier: AGPL-3.0-or-later
"""Height sources in another datum (ADR 0145): the grid-based shift, and GDAL and PDAL
applying it once the grid directory is on their path."""

from __future__ import annotations

import json
import os
import subprocess
import sys
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from three_dgeo_tiles import crs
from three_dgeo_tiles.config import proj_grid_dir
from three_dgeo_tiles.prepare import vertical

LN02_GRID = "ch_swisstopo_chgeo2004_ETRS89_LN02.tif"
EGM_GRID = "us_nga_egm08_25.tif"


@pytest.fixture
def basel(monkeypatch: pytest.MonkeyPatch) -> None:
    grids = proj_grid_dir().expanduser()
    if not ((grids / LN02_GRID).is_file() and (grids / EGM_GRID).is_file()):
        why = "CHGeo2004 or EGM2008 grid not fetched (pixi run fetch-geoid --region ch, ch-utm32)"
        if os.environ.get("THREEDGEO_REQUIRE_GRIDS"):  # CI: these tests must not go quiet
            pytest.fail(why)
        pytest.skip(why)
    monkeypatch.setenv(crs.REGION_ENV, "ch-utm32")


def test_source_srs_only_when_the_datum_differs(basel: None) -> None:
    assert vertical.source_srs(SimpleNamespace(crs="EPSG:32632", vertical_crs="EPSG:3855")) is None
    assert vertical.source_srs(SimpleNamespace(crs=None, vertical_crs=None)) is None
    swiss = SimpleNamespace(crs="EPSG:2056", vertical_crs="EPSG:5728")
    assert vertical.source_srs(swiss) == "EPSG:2056+5728"


def test_ln02_to_egm2008_at_basel_is_about_half_a_metre_down(basel: None) -> None:
    dz = vertical.expected_shift("EPSG:2056+5728", 2611400.0, 1268100.0, 250.0)
    assert -0.6 < dz < -0.4


def _alone(check: str, *args: str) -> None:
    """Run one of the checks below in a process of its own. GDAL keeps a coordinate
    conversion from its first use, so one that another test made before
    :func:`vertical.use_grids` would be used again here, without the grids."""
    done = subprocess.run(
        [sys.executable, __file__, check, *args], capture_output=True, text=True, timeout=300
    )
    assert done.returncode == 0, done.stderr[-3000:]


def test_gdal_and_pdal_apply_the_shift_with_the_grids_on_their_path(
    basel: None, tmp_path: Path
) -> None:
    _alone("gdal_and_pdal", str(tmp_path))


def _gdal_and_pdal(tmp_path: Path) -> None:
    import pdal
    from osgeo import gdal

    vertical.use_grids()
    src = tmp_path / "src.tif"
    ds = gdal.GetDriverByName("GTiff").Create(str(src), 50, 50, 1, gdal.GDT_Float32)
    ds.SetGeoTransform((2611000, 10, 0, 1268500, 0, -10))
    ds.GetRasterBand(1).WriteArray(np.full((50, 50), 250.0, np.float32))
    ds = None
    out = gdal.Warp(str(tmp_path / "out.tif"), str(src), srcSRS="EPSG:2056+5728",
                    dstSRS=crs.region().processing_crs, xRes=10, yRes=10)  # fmt: skip
    a = out.GetRasterBand(1).ReadAsArray()
    got = float(np.median(a[a > 0]))
    vertical.check_shift("EPSG:2056+5728", 2611250.0, 1268250.0, 250.0, got)
    pts = np.zeros(1, dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8")])
    pts["X"], pts["Y"], pts["Z"] = 2611400.0, 1268100.0, 250.0
    stage = {"type": "filters.reprojection", "in_srs": "EPSG:2056+5728",
             "out_srs": crs.region().processing_crs}  # fmt: skip
    p = pdal.Pipeline(json.dumps([stage]), arrays=[pts])
    p.execute()
    vertical.check_shift("EPSG:2056+5728", 2611400.0, 1268100.0, 250.0, float(p.arrays[0]["Z"][0]))


def test_a_dropped_vertical_step_is_caught(basel: None) -> None:
    with pytest.raises(vertical.DatumError, match="not applied"):
        vertical.check_shift("EPSG:2056+5728", 2611400.0, 1268100.0, 250.0, 250.0)


def test_the_gdal_probe_passes_with_grids(basel: None) -> None:
    _alone("gdal_probe")


def _gdal_probe() -> None:
    vertical.use_grids()
    x, y = vertical.source_point("EPSG:2056+5728", 393937.0, 5271663.0)
    assert 2_600_000 < x < 2_620_000 and 1_260_000 < y < 1_280_000
    assert -0.6 < vertical.verify_gdal("EPSG:2056+5728", x, y) < -0.4


def test_a_source_in_the_build_datum_keeps_its_heights_with_the_grids_on(
    basel: None, tmp_path: Path
) -> None:
    """The Basel seam stop (ADR 0145): with the grids on PROJ's path, a 2D source warped
    to the compound CRS lost the geoid height (-49 m). Same-datum sources stay as they are."""
    from osgeo import gdal

    from three_dgeo_tiles.prepare.rasters import warp_elevation

    vertical.use_grids()
    src = tmp_path / "glo.tif"
    ds = gdal.GetDriverByName("GTiff").Create(str(src), 50, 50, 1, gdal.GDT_Float32)
    ds.SetGeoTransform((394000, 10, 0, 5272500, 0, -10))  # UTM 32N at Basel
    ds.GetRasterBand(1).WriteArray(np.full((50, 50), 250.0, np.float32))
    ds = None
    out = tmp_path / "out.tif"
    warp_elevation([str(src)], out, (394100.0, 5272100.0, 394400.0, 5272400.0), 10.0)
    got = gdal.Open(str(out))
    a = got.GetRasterBand(1).ReadAsArray()
    assert float(np.median(a[a > 0])) == pytest.approx(250.0, abs=0.01)


def test_several_source_tiles_are_all_warped(basel: None, tmp_path: Path) -> None:
    """gdalwarp -of VRT reads only its first source: a DEM from two tiles lost the
    second (Kaiapoi: 73.75% nodata after 0.233.0). Both halves must arrive."""
    from osgeo import gdal

    from three_dgeo_tiles.prepare.rasters import warp_elevation

    paths = []
    for k, (x0, z) in enumerate([(394000, 100.0), (394250, 200.0)]):
        p = tmp_path / f"t{k}.tif"
        ds = gdal.GetDriverByName("GTiff").Create(str(p), 25, 50, 1, gdal.GDT_Float32)
        ds.SetGeoTransform((x0, 10, 0, 5272500, 0, -10))
        ds.GetRasterBand(1).WriteArray(np.full((50, 25), z, np.float32))
        ds = None
        paths.append(str(p))
    out = tmp_path / "out.tif"
    warp_elevation(paths, out, (394100.0, 5272100.0, 394400.0, 5272400.0), 10.0)
    got = gdal.Open(str(out))
    a = got.GetRasterBand(1).ReadAsArray()
    assert (a > 0).all()
    assert float(a[:, 0].mean()) == pytest.approx(100.0, abs=0.5)
    assert float(a[:, -1].mean()) == pytest.approx(200.0, abs=0.5)


if __name__ == "__main__":  # a check in a process of its own, see _alone
    if sys.argv[1] == "gdal_and_pdal":
        _gdal_and_pdal(Path(sys.argv[2]))
    elif sys.argv[1] == "gdal_probe":
        _gdal_probe()
    else:
        raise SystemExit(f"no such check: {sys.argv[1]}")
