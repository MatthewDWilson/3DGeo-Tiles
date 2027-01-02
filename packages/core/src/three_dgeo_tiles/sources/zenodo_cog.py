# SPDX-License-Identifier: AGPL-3.0-or-later
"""``zenodo_cog``: a window of a large, internally tiled global GeoTIFF on Zenodo.

The Global LCZ map v3.0.0 (1.4–1.8 GB) and CGLS-LC100 Collection 3 layers (about 1 GB
each) are single global files (ADR 0058). Downloading them whole for a 5 km² AOI is
wasteful, and both are tiled (256×256), so HTTP range reads of just the AOI plus halo
take seconds.

resolve: the record's file metadata (Zenodo's md5 checksum and size identify the
version). acquire: read the CRS84 window covering the AOI plus halo (padded by two
source pixels) and write it as a compressed GeoTIFF extract in the raw cache; the
lock records the extract's sha256, so a re-acquire is checked like any file.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import USER_AGENT, ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

API = "https://zenodo.org/api/records/{record}"


def file_url(record: str, key: str) -> str:
    return f"{API.format(record=record)}/files/{key}/content"


def bbox_key(bounds: tuple[float, float, float, float]) -> str:
    """A stable name for a CRS84 window, from its bounds rounded to 1e-5 degrees."""
    return "_".join(f"{v:.5f}" for v in bounds).replace("-", "m")


def extract_window(
    url: str,
    bounds: tuple[float, float, float, float],
    dest: Path,
    bounds_crs: str = "OGC:CRS84",
) -> None:
    """Write the window of the remote GeoTIFF covering ``bounds`` (in ``bounds_crs``;
    transformed to the raster's CRS when it differs) to ``dest``, snapped outwards to the
    source grid and padded by two pixels."""
    import rasterio
    from rasterio.crs import CRS
    from rasterio.warp import transform_bounds
    from rasterio.windows import Window, from_bounds

    env = {"GDAL_HTTP_USERAGENT": USER_AGENT, "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR"}
    path = "/vsicurl/" + url if url.startswith(("http://", "https://")) else url  # tests: a file
    with rasterio.Env(**env), rasterio.open(path) as src:
        if src.crs is not None and CRS.from_user_input(bounds_crs) != src.crs:
            bounds = transform_bounds(
                CRS.from_user_input(bounds_crs), src.crs, *bounds, densify_pts=21
            )
        w = from_bounds(*bounds, transform=src.transform)
        c0 = max(0, math.floor(w.col_off) - 2)
        r0 = max(0, math.floor(w.row_off) - 2)
        c1 = min(src.width, math.ceil(w.col_off + w.width) + 2)
        r1 = min(src.height, math.ceil(w.row_off + w.height) + 2)
        if c1 <= c0 or r1 <= r0:
            raise CoverageError(f"{url}: the AOI is outside the raster")
        win = Window(c0, r0, c1 - c0, r1 - r0)
        data = src.read(window=win)
        profile = {
            "driver": "GTiff",
            "width": win.width,
            "height": win.height,
            "count": src.count,
            "dtype": src.dtypes[0],
            "crs": src.crs,
            "transform": src.window_transform(win),
            "nodata": src.nodata,
            "compress": "deflate",
            "tiled": False,
        }
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.tif")
    with rasterio.open(tmp, "w", **profile) as dst:
        dst.write(data)
    tmp.replace(dest)


class ZenodoCog:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        record, key = str(p["record"]), str(p["file"])
        meta = ctx.http.get_json(API.format(record=record))
        files = {f["key"]: f for f in meta.get("files", [])}
        if key not in files:
            raise CoverageError(f"{desc.id}: {key} is not in Zenodo record {record}")
        f = files[key]
        bounds = tuple(round(v, 5) for v in ctx.aoi.halo_crs84(ctx.halo_m).bounds)
        version = {
            "record": record,
            "doi": meta.get("doi"),
            "record_version": meta.get("metadata", {}).get("version"),
            "file": key,
            "file_checksum": f.get("checksum"),  # e.g. "md5:…" (Zenodo's)
            "file_size": f.get("size"),
            "window_crs84": list(bounds),
        }
        asset = LockedAsset(id=f"{key}#{bbox_key(bounds)}", url=file_url(record, key), role="data")
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "window": "aoi+halo (CRS84)"},
                "coverage": 1.0,
                "assets": [asset],
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        v = entry.version
        bounds: Any = tuple(v["window_crs84"])
        stem = Path(str(v["file"])).stem
        dest = ctx.source_dir(desc.id, str(v["record"])) / f"{stem}_{bbox_key(bounds)}.tif"
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            if not (dest.is_file() and a.sha256 and sha256_file(dest) == a.sha256):
                ctx.downloads.append(a.url)
                extract_window(a.url, bounds, dest)
            sha = sha256_file(dest)
            if a.sha256 and sha != a.sha256:
                raise ChecksumError(f"{desc.id}: the extract's sha256 differs from the lock")
            out.append(
                a.model_copy(
                    update={
                        "path": ctx.rel(dest),
                        "sha256": sha,
                        "size": dest.stat().st_size,
                        "checksum_source": "download",  # of the extract (as for Overture)
                    }
                )
            )
        return entry.model_copy(update={"assets": out})
