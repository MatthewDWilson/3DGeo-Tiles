# SPDX-License-Identifier: AGPL-3.0-or-later
"""DEM/DSM on a 1 m grid aligned to integer metres in the region's processing CRS
(``crs.region().processing_crs``: horizontal CRS plus vertical datum; plan §6.2 step 1)."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from osgeo import gdal
from rasterio.features import geometry_mask
from rasterio.windows import from_bounds
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs
from three_dgeo_tiles.prepare.gdalenv import remote_reads

NODATA = -9999.0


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
    sources: list[str],
    dest: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    src_srs: str | None = None,
    add_m: float = 0.0,
) -> None:
    """Mosaic and warp ``sources`` onto the aligned grid as an LZW float32 COG.

    Sources are read as in the region's horizontal CRS with nodata -9999 (some carry
    compound or no CRS), unless the first one is in another projected CRS: then its
    own CRS and nodata are used (NRCan HRDEM, EPSG:3979, nodata -32767; ADR 0093).
    ``src_srs`` (ADR 0145) names the source's compound CRS when its datum differs from
    the build's; the caller has put the grids on PROJ's path (``vertical.use_grids``).
    """
    given = src_srs
    src_srs, src_nodata = crs.horizontal_crs(), NODATA
    foreign = _foreign_source(sources[0]) if sources else None
    if foreign is not None:
        src_srs, src_nodata = foreign
    # Only a source named in another datum is converted vertically (ADR 0145). Others
    # are warped to the horizontal CRS alone: a 2D source to the compound CRS reads as
    # ellipsoidal heights once PROJ finds the geoid grid, and loses the geoid height
    # (Basel: -49 m after the Swiss conversion had put the grids on PROJ's path).
    dst_srs = crs.horizontal_crs()
    if given is not None:  # ADR 0145: a compound CRS to convert from, datum included
        src_srs, dst_srs = given, crs.region().processing_crs
    # Warp into a virtual raster, then write the COG tagged with the build's compound CRS
    # (a label only, no transform), as the DEM and DSM have always been tagged.
    opts = gdal.WarpOptions(
        format="VRT",
        outputBounds=bounds,
        xRes=res,
        yRes=res,
        srcSRS=src_srs,
        dstSRS=dst_srs,
        outputType=gdal.GDT_Float32,
        resampleAlg="bilinear",
        srcNodata=src_nodata,
        dstNodata=NODATA,
        multithread=True,
    )
    with remote_reads():
        # gdalwarp -of VRT reads only its first source: mosaic several first (same CRS)
        src: Any = sources
        if len(sources) > 1:
            src = gdal.BuildVRT(
                "",
                sources,
                options=gdal.BuildVRTOptions(resolution="highest", srcNodata=src_nodata),
            )
            if src is None:
                raise RuntimeError(f"gdal.BuildVRT failed for {dest.name}")
        vrt = gdal.Warp("", src, options=opts)
        if vrt is None:
            raise RuntimeError(f"gdal.Warp failed for {dest.name}")
        if add_m:  # ADR 0153 §4: the NAD83 step PROJ leaves out of a global-geoid height
            import numpy as np

            vrt = gdal.Translate("", vrt, format="MEM")
            band = vrt.GetRasterBand(1)
            a = band.ReadAsArray()
            a[a != NODATA] += np.float32(add_m)
            band.WriteArray(a)
        ds = gdal.Translate(
            str(dest),
            vrt,
            format="COG",
            outputSRS=crs.region().processing_crs,
            creationOptions=["COMPRESS=LZW", "PREDICTOR=3", "BLOCKSIZE=512", "OVERVIEWS=NONE"],
        )
    if ds is None:
        raise RuntimeError(f"gdal.Translate failed for {dest.name}")
    ds = vrt = src = None


def _foreign_source(path: str) -> tuple[str, float] | None:
    """The CRS (WKT) and nodata of ``path`` if it is in another map projection than the
    region's; ``None`` otherwise. Only the projection counts, not the datum realisation:
    3DEP's NAD83 / UTM 12N (EPSG:26912) stays read as the region's NAD83(2011) / UTM 12N,
    as before."""
    from pyproj import CRS

    with remote_reads():
        ds = gdal.Open(path)
    if ds is None:
        return None
    wkt = ds.GetProjection()
    nodata = ds.GetRasterBand(1).GetNoDataValue()
    ds = None
    if not wkt:
        return None
    src = CRS.from_wkt(wkt)
    horiz = src.sub_crs_list[0] if src.is_compound else src
    region = CRS(crs.horizontal_crs())
    if not horiz.is_projected or horiz.coordinate_operation == region.coordinate_operation:
        return None
    return horiz.to_wkt(), float(nodata) if nodata is not None else NODATA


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
