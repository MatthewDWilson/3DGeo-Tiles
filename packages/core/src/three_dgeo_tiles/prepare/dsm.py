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
