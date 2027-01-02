# SPDX-License-Identifier: AGPL-3.0-or-later
"""Ortho mosaic at 0.16 m from the 0.04 m COGs' overviews (plan §6.2 step 2).

JPEG 2000 sources made of one codestream tile (the ACT's commune orthophotos, ADR
0042) are warped in windows, a few processes at a time: OpenJPEG holds about 6 GB per
full-resolution window, and decodes the whole image for a reduced resolution level
(36 GB for one commune), so neither one warp nor ``-ovr AUTO`` fits the memory budget.
"""

from __future__ import annotations

import math
from concurrent.futures import ProcessPoolExecutor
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
    window_m: float = 500.0,
    window_workers: int = 2,
) -> dict[str, Any]:
    """RGB JPEG COG of ``sources`` over ``bounds``. Returns size and bytes read.

    The sources are RGBA; a 3-band mosaic VRT drops alpha so the output is plain RGB
    (gdalwarp would otherwise carry the alpha band, ADR 0013). GDAL picks the source
    overview matching ``res`` (``-ovr AUTO``), so only overview bytes are fetched.
    """
    vrt = dest.with_name(dest.stem + ".mosaic.vrt")
    # GDAL's COG driver puts its temporary files in CPL_TMPDIR, else the current
    # directory: keep them in the stage workspace (a 451 MB one ended up in a checkout).
    old_tmp = gdal.GetConfigOption("CPL_TMPDIR")
    gdal.SetConfigOption("CPL_TMPDIR", str(dest.parent))
    try:
        return _mosaic(
            sources, dest, vrt, bounds, res, resampling, quality, window_m, window_workers
        )
    finally:
        gdal.SetConfigOption("CPL_TMPDIR", old_tmp)


def _mosaic(
    sources: list[str],
    dest: Path,
    vrt: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    resampling: str,
    quality: int,
    window_m: float,
    window_workers: int,
) -> dict[str, Any]:
    with remote_reads():
        reset_network_stats()
        mosaic = gdal.BuildVRT(str(vrt), sources, options=gdal.BuildVRTOptions(bandList=[1, 2, 3]))
        if mosaic is None:
            raise RuntimeError("could not build the ortho mosaic VRT")
        del mosaic  # closes and writes the VRT
        if any(src.lower().endswith(".jp2") for src in sources):
            width, height = _windowed(
                vrt, dest, bounds, res, resampling, quality, window_m, window_workers
            )
            read = network_bytes()
            vrt.unlink(missing_ok=True)
            info: dict[str, Any] = {"width": width, "height": height, "network_bytes_read": read}
            info |= {"sources": len(sources), "windows_m": window_m}
            log.info("ortho mosaic", **info)
            return info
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
    info = {"width": width, "height": height, "network_bytes_read": read}
    info["sources"] = len(sources)
    log.info("ortho mosaic", **info)
    return info


def _cog_options(quality: int) -> list[str]:
    return [
        "COMPRESS=JPEG",
        f"QUALITY={quality}",
        "BLOCKSIZE=512",
        "OVERVIEWS=AUTO",
        "NUM_THREADS=ALL_CPUS",
    ]


def _warp_window(job: tuple[str, str, tuple[float, float, float, float], float, str]) -> str:
    vrt, out, box, res, resampling = job
    gdal.SetCacheMax(256 << 20)
    opts = gdal.WarpOptions(
        format="GTiff",
        outputBounds=box,
        xRes=res,
        yRes=res,
        dstSRS=crs.horizontal_crs(),
        resampleAlg=resampling,
        creationOptions=["COMPRESS=DEFLATE", "TILED=YES"],
        options=["-ovr", "NONE"],
    )
    ds = gdal.Warp(out, vrt, options=opts)
    if ds is None:
        raise RuntimeError(f"ortho warp failed for window {box}")
    ds = None
    return out


def window_boxes(
    bounds: tuple[float, float, float, float], window_m: float, res: float
) -> list[tuple[float, float, float, float]]:
    """``bounds`` cut into windows of ``window_m`` (a whole number of pixels), row by row."""
    step = round(window_m / res) * res
    left, bottom, right, top = bounds
    nx, ny = math.ceil((right - left) / step - 1e-9), math.ceil((top - bottom) / step - 1e-9)
    return [
        (
            left + i * step,
            max(bottom, top - (j + 1) * step),
            min(right, left + (i + 1) * step),
            top - j * step,
        )
        for j in range(ny)
        for i in range(nx)
    ]


def _windowed(
    vrt: Path,
    dest: Path,
    bounds: tuple[float, float, float, float],
    res: float,
    resampling: str,
    quality: int,
    window_m: float,
    workers: int,
) -> tuple[int, int]:
    parts = dest.with_name(dest.stem + ".windows")
    parts.mkdir(exist_ok=True)
    jobs = [
        (str(vrt), str(parts / f"w{k:04d}.tif"), box, res, resampling)
        for k, box in enumerate(window_boxes(bounds, window_m, res))
    ]
    with ProcessPoolExecutor(max(1, min(workers, len(jobs)))) as ex:
        files = list(ex.map(_warp_window, jobs))
    joined = gdal.BuildVRT(str(parts / "all.vrt"), files)
    if joined is None:
        raise RuntimeError("could not join the ortho windows")
    del joined
    ds = gdal.Translate(
        str(dest),
        str(parts / "all.vrt"),
        options=gdal.TranslateOptions(format="COG", creationOptions=_cog_options(quality)),
    )
    if ds is None:
        raise RuntimeError("ortho COG failed")
    size = ds.RasterXSize, ds.RasterYSize
    ds = None
    for f in parts.iterdir():
        f.unlink()
    parts.rmdir()
    return size
