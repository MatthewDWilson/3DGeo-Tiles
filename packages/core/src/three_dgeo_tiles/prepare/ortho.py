"""Ortho mosaic at 0.16 m from the 0.04 m COGs' overviews (plan §6.2 step 2)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from osgeo import gdal

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.prepare.gdalenv import network_bytes, remote_reads, reset_network_stats

log = get_logger(__name__)


def mosaic_ortho(
    sources: list[str],
    dest: Path,
    bounds: tuple[float, float, float, float],
    *,
    res: float,
    resampling: str = "cubic",
    quality: int = 85,
) -> dict[str, Any]:
    """RGB JPEG COG of ``sources`` over ``bounds``. Returns size and bytes read.

    The sources are RGBA; a 3-band mosaic VRT drops alpha so the output is plain RGB
    (gdalwarp would otherwise carry the alpha band, ADR 0013). GDAL picks the source
    overview matching ``res`` (``-ovr AUTO``), so only overview bytes are fetched.
    """
    vrt = dest.with_name(dest.stem + ".mosaic.vrt")
    with remote_reads():
        reset_network_stats()
        mosaic = gdal.BuildVRT(str(vrt), sources, options=gdal.BuildVRTOptions(bandList=[1, 2, 3]))
        if mosaic is None:
            raise RuntimeError("could not build the ortho mosaic VRT")
        del mosaic  # closes and writes the VRT
        opts = gdal.WarpOptions(
            format="COG",
            outputBounds=bounds,
            xRes=res,
            yRes=res,
            dstSRS=crs.horizontal_crs(),
            resampleAlg=resampling,
            multithread=True,
            warpOptions=["NUM_THREADS=ALL_CPUS"],
            creationOptions=[
                "COMPRESS=JPEG",
                f"QUALITY={quality}",
                "BLOCKSIZE=512",
                "OVERVIEWS=AUTO",
                "NUM_THREADS=ALL_CPUS",
            ],
            options=["-ovr", "AUTO"],
        )
        ds = gdal.Warp(str(dest), str(vrt), options=opts)
        if ds is None:
            raise RuntimeError("ortho warp failed")
        width, height = ds.RasterXSize, ds.RasterYSize
        ds = None
        read = network_bytes()
    vrt.unlink(missing_ok=True)
    info = {"width": width, "height": height, "network_bytes_read": read, "sources": len(sources)}
    log.info("ortho mosaic", **info)
    return info
