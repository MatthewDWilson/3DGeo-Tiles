"""DEM/DSM on a 1 m grid aligned to integer NZTM metres, tagged NZVD2016 (plan §6.2 step 1)."""

from __future__ import annotations

import math
from pathlib import Path

import numpy as np
import rasterio
from osgeo import gdal
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs
from three_dgeo_tiles.prepare.gdalenv import remote_reads

NODATA = -9999.0
#: NZTM + NZVD2016; PROJ 9.9 reads it back as EPSG:11460 (STATUS, M1).
COMPOUND_CRS = "EPSG:2193+7839"  # the nz region; see crs.region().processing_crs


def aligned_bounds(
    bounds: tuple[float, float, float, float], pad: float, align: float
) -> tuple[float, float, float, float]:
    """``bounds`` grown by ``pad`` and rounded outward to multiples of ``align``."""
    xmin, ymin, xmax, ymax = bounds
    return (
        math.floor((xmin - pad) / align) * align,
        math.floor((ymin - pad) / align) * align,
        math.ceil((xmax + pad) / align) * align,
        math.ceil((ymax + pad) / align) * align,
    )


def warp_elevation(
    sources: list[str], dest: Path, bounds: tuple[float, float, float, float], res: float
) -> None:
    """Mosaic and warp ``sources`` onto the aligned grid as an LZW float32 COG."""
    opts = gdal.WarpOptions(
        format="COG",
        outputBounds=bounds,
        xRes=res,
        yRes=res,
        srcSRS=crs.horizontal_crs(),
        dstSRS=crs.region().processing_crs,
        outputType=gdal.GDT_Float32,
        resampleAlg="bilinear",
        srcNodata=NODATA,
        dstNodata=NODATA,
        multithread=True,
        creationOptions=["COMPRESS=LZW", "PREDICTOR=3", "BLOCKSIZE=512", "OVERVIEWS=NONE"],
    )
    with remote_reads():
        ds = gdal.Warp(str(dest), sources, options=opts)
    if ds is None:
        raise RuntimeError(f"gdal.Warp failed for {dest.name}")
    ds = None


def nodata_share(path: Path, area: BaseGeometry) -> float:
    """Share of the pixels whose centres fall inside ``area`` that are nodata."""
    with rasterio.open(path) as ds:
        win = from_bounds(*area.bounds, transform=ds.transform).round_offsets().round_lengths()
        data = ds.read(1, window=win, boundless=True, fill_value=NODATA)
        inside = ~geometry_mask(
            [area], out_shape=data.shape, transform=ds.window_transform(win), all_touched=False
        )
        nod = ds.nodata if ds.nodata is not None else NODATA
    n = int(inside.sum())
    bad = int((inside & ((data == nod) | ~np.isfinite(data))).sum())
    return bad / n if n else 1.0
