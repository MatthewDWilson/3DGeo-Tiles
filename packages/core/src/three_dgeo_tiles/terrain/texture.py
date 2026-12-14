# SPDX-License-Identifier: AGPL-3.0-or-later
"""Terrain textures (plan §6.4 step 5): the ortho mosaic cropped to the cell, with
everything outside the AOI set to a neutral colour, encoded as JPEG."""

from __future__ import annotations

import io
from pathlib import Path

import numpy as np
import numpy.typing as npt
from affine import Affine
from osgeo import gdal
from PIL import Image
from rasterio.features import geometry_mask
from shapely.geometry.base import BaseGeometry

gdal.UseExceptions()

#: Outside the AOI (and wherever the mosaic has no data).
NEUTRAL_RGB = (128, 128, 120)


def cell_image(
    ortho: Path,
    cell: tuple[float, float, float, float],
    px: int,
    aoi: BaseGeometry,
    resampling: str = "cubic",
) -> npt.NDArray[np.uint8]:
    """(px, px, 3) RGB of the ortho over ``cell``; row 0 is the north edge."""
    rgb, ok = cell_rgb(ortho, cell, px, aoi, resampling)
    rgb[~ok] = NEUTRAL_RGB
    return rgb


def cell_rgb(
    ortho: Path,
    cell: tuple[float, float, float, float],
    px: int,
    aoi: BaseGeometry,
    resampling: str = "cubic",
) -> tuple[npt.NDArray[np.uint8], npt.NDArray[np.bool_]]:
    """(px, px, 3) RGB of the ortho over ``cell`` and where it is valid (has data and is
    inside the AOI); row 0 is the north edge."""
    x0, y0, x1, y1 = cell
    ds = gdal.Warp(
        "",
        str(ortho),
        options=gdal.WarpOptions(
            format="MEM",
            outputBounds=(x0, y0, x1, y1),
            width=px,
            height=px,
            resampleAlg=resampling,
            dstAlpha=True,
            overviewLevel="AUTO",
        ),
    )
    if ds is None:
        raise RuntimeError(f"could not crop {ortho.name} to {cell}")
    arr = ds.ReadAsArray()  # (4, px, px): RGB + alpha
    ds = None
    rgb: npt.NDArray[np.uint8] = np.moveaxis(arr[:3], 0, -1).astype(np.uint8)
    valid = arr[3] > 0
    transform = Affine((x1 - x0) / px, 0, x0, 0, -(y1 - y0) / px, y1)
    inside = ~geometry_mask([aoi], out_shape=(px, px), transform=transform, all_touched=True)
    return rgb, valid & inside


def encode_jpeg(rgb: npt.NDArray[np.uint8], quality: int) -> bytes:
    """Deterministic baseline JPEG (no EXIF, no timestamps)."""
    buf = io.BytesIO()
    Image.fromarray(rgb, "RGB").save(buf, "JPEG", quality=quality, optimize=True)
    return buf.getvalue()
