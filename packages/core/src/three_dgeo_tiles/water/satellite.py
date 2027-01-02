# SPDX-License-Identifier: AGPL-3.0-or-later
"""Sentinel-2 water frequency (ADR 0067).

For every locked scene, the AOI window of the green and near-infrared bands (10 m) and of
the scene classification (SCL, 20 m) is warped onto one grid in the region CRS. A pixel is
*clear* where the SCL is vegetation, bare soil, water, unclassified, snow or dark area
(not cloud, shadow, cirrus, saturated or nodata), and *water* where it is clear and the
NDWI ``(green - NIR) / (green + NIR)`` is above the threshold. The water frequency of a
pixel is the share of its clear scenes that show water.

What 10 m pixels can and cannot say (the spike in ADR 0067): water that fills a pixel
shows in most clear scenes, so a high frequency is evidence of water. A low frequency is
not evidence of a dry bed: a 3 m drain, a shaded urban stream or a weedy pond shows no
water either.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt
from shapely.geometry.base import BaseGeometry

#: SCL classes counted as clear: dark area, vegetation, bare soil, water, unclassified, snow.
CLEAR_SCL = (2, 4, 5, 6, 7, 11)


def read_bands(
    job: dict[str, Any] | Any,
) -> tuple[npt.NDArray[np.float32], npt.NDArray[np.float32], npt.NDArray[np.float32]]:
    """The green, NIR and SCL bands of one scene, warped onto the job's grid."""
    from osgeo import gdal

    from three_dgeo_tiles.prepare.gdalenv import remote_reads

    gdal.UseExceptions()
    x0, y0, x1, y1 = job["bounds"]
    res = float(job["res_m"])

    def band(url: str, alg: str) -> npt.NDArray[np.float32]:
        ds = gdal.Warp(
            "",
            f"/vsicurl/{url}" if url.startswith(("http://", "https://")) else url,
            options=gdal.WarpOptions(
                format="MEM",
                outputBounds=(x0, y0, x1, y1),
                xRes=res,
                yRes=res,
                dstSRS=job["crs"],
                resampleAlg=alg,
                outputType=gdal.GDT_Float32,
            ),
        )
        a: npt.NDArray[np.float32] = ds.GetRasterBand(1).ReadAsArray().astype(np.float32)
        ds = None
        return a

    with remote_reads():
        return (
            band(job["green"], "bilinear"),
            band(job["nir"], "bilinear"),
            band(job["scl"], "near"),
        )


def scene_water(job: dict[str, Any]) -> dict[str, Any]:
    """Clear and water masks of one scene on the job's grid, saved as an npz."""
    green, nir, scl = read_bands(job)
    clear = np.isin(scl, CLEAR_SCL) & (green > 0) & (nir > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        ndwi = (green - nir) / (green + nir)
    water = clear & (ndwi > float(job["ndwi_threshold"]))
    np.savez_compressed(job["out"], clear=clear, water=water)
    return {"clear_share": round(float(clear.mean()), 4), "water_pixels": int(water.sum())}


def scene_jobs(
    entry: Any, keys: tuple[str, str, str] = ("green", "nir", "scl")
) -> list[dict[str, str]]:
    """The scenes of a locked ``satellite_series`` entry: item ID and one URL per band."""
    by_item: dict[str, dict[str, str]] = {}
    for a in entry.assets:
        if a.role != "data" or a.url is None:
            continue
        item, _, key = a.id.rpartition(".")
        by_item.setdefault(item, {})[key] = a.url
    missing = [i for i, b in by_item.items() if any(k not in b for k in keys)]
    if missing:
        raise ValueError(f"{entry.source_id}: scenes without {keys}: {missing[:3]}")
    return [{"item": i, **{k: by_item[i][k] for k in keys}} for i in sorted(by_item)]


class WaterFrequency:
    """Per-pixel water frequency over the clear scenes, for zonal evidence."""

    def __init__(
        self,
        clear: npt.NDArray[np.int32],
        water: npt.NDArray[np.int32],
        transform: Any,
        scenes: int,
    ):
        self.clear = clear
        self.water = water
        self.transform = transform
        self.scenes = scenes
        with np.errstate(invalid="ignore", divide="ignore"):
            self.freq = np.where(clear > 0, water / np.maximum(clear, 1), np.nan)

    def evidence(self, geom: BaseGeometry, min_clear: int) -> dict[str, Any] | None:
        """The highest water frequency among the pixels the feature touches, over pixels
        with at least ``min_clear`` clear scenes; None if there are none."""
        from rasterio.features import rasterize

        if geom.is_empty:
            return None
        m = rasterize(
            [(geom, 1)], out_shape=self.freq.shape, transform=self.transform, all_touched=True
        ).astype(bool) & (self.clear >= min_clear)
        if not m.any():
            return None
        return {
            "s2_water_freq_max": round(float(np.nanmax(self.freq[m])), 4),
            "s2_pixels": int(m.sum()),
            "s2_clear_scenes_median": int(np.median(self.clear[m])),
            "s2_scenes": self.scenes,
        }
