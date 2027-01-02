# SPDX-License-Identifier: AGPL-3.0-or-later
"""A DSM from the prepared LiDAR, for AOIs whose lock has no DSM source (ADR 0065).

USGS 3DEP publishes no DSM. The barrier evidence and the context layer read one, so
prepare derives it on the DEM's own grid: the highest return per cell, leaving out
noise (classes 7 and 18), and the DEM where a cell has no return (water, gaps).
"""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pdal
import rasterio

NOISE = (7, 18)


def lidar_dsm(laz_files: list[Path], dem_path: Path, dest: Path) -> dict[str, float]:
    """Write ``dest`` on ``dem_path``'s grid; return the share of cells filled from the DEM."""
    with rasterio.open(dem_path) as dem:
        profile = dem.profile.copy()
        ground = dem.read(1).astype(np.float32)
        nodata = dem.nodata
        t = dem.transform
        h, w = dem.height, dem.width
    top = np.full((h, w), -np.inf, dtype=np.float32)
    for laz in sorted(laz_files):
        pipe = pdal.Pipeline(f'[{{"type": "readers.las", "filename": "{laz}"}}]')
        if not pipe.execute():
            continue
        a = pipe.arrays[0]
        a = a[~np.isin(a["Classification"], NOISE)]
        col = np.floor((a["X"] - t.c) / t.a).astype(np.int64)
        row = np.floor((a["Y"] - t.f) / t.e).astype(np.int64)
        ok = (col >= 0) & (col < w) & (row >= 0) & (row < h)
        np.maximum.at(top, (row[ok], col[ok]), a["Z"][ok].astype(np.float32))
    empty = ~np.isfinite(top)
    out = np.where(empty, ground, top).astype(np.float32)
    valid = ground != nodata if nodata is not None else np.ones_like(empty)
    for k in ("blockxsize", "blockysize", "tiled"):
        profile.pop(k, None)
    profile.update(dtype="float32", compress="deflate", predictor=3)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(dest, "w", **profile) as dst:
        dst.write(out, 1)
    filled = float((empty & valid).sum()) / max(1, int(valid.sum()))
    return {"filled_from_dem_share": round(filled, 6)}


def ndvi_raster(
    sources: list[str],
    dest: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    nir_band: int,
    red_band: int = 1,
) -> dict[str, float]:
    """NDVI ``(NIR - red) / (NIR + red)`` of the imagery on a ``res`` grid over ``bounds``
    (region CRS), averaged from the source pixels; nodata (NaN) where both are 0."""
    v = index_raster(sources, dest, bounds, res, nir_band, red_band)
    return {"ndvi_median": v}


def ndwi_raster(
    sources: list[str],
    dest: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    green_band: int,
    nir_band: int,
) -> dict[str, float]:
    """McFeeters NDWI ``(green - NIR) / (green + NIR)``: above about 0.1 over open
    water, below 0 over soil, sand and vegetation (ADR 0066)."""
    v = index_raster(sources, dest, bounds, res, green_band, nir_band)
    return {"ndwi_median": v}


def index_raster(
    sources: list[str],
    dest: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    a_band: int,
    b_band: int,
) -> float:
    """The normalised difference ``(a - b) / (a + b)`` of two imagery bands on a ``res``
    grid over ``bounds`` (region CRS), averaged from the source pixels; nodata (NaN)
    where both are 0. Returns the median of the valid pixels (0 if none)."""
    from osgeo import gdal

    from three_dgeo_tiles import crs

    gdal.UseExceptions()
    vrt = str(dest.with_suffix(".src.vrt"))
    gdal.BuildVRT(vrt, sources, options=gdal.BuildVRTOptions(bandList=[b_band, a_band]))
    warped = str(dest.with_suffix(".rn.tif"))
    gdal.Warp(
        warped,
        vrt,
        options=gdal.WarpOptions(
            outputBounds=bounds,
            xRes=res,
            yRes=res,
            dstSRS=crs.horizontal_crs(),
            resampleAlg="average",
            outputType=gdal.GDT_Float32,
            creationOptions=["COMPRESS=DEFLATE"],
        ),
    )
    with rasterio.open(warped) as src:
        b, a = src.read(1), src.read(2)
        profile = src.profile.copy()
    total = a + b
    with np.errstate(invalid="ignore", divide="ignore"):
        idx = np.where(total > 0, (a - b) / total, np.nan).astype(np.float32)
    profile.update(count=1, dtype="float32", nodata=np.nan, compress="deflate", predictor=3)
    for k in ("blockxsize", "blockysize", "tiled"):
        profile.pop(k, None)
    with rasterio.open(dest, "w", **profile) as dst:
        dst.write(idx, 1)
    Path(vrt).unlink(missing_ok=True)
    Path(warped).unlink(missing_ok=True)
    valid = np.isfinite(idx)
    return round(float(np.median(idx[valid])), 4) if valid.any() else 0.0
