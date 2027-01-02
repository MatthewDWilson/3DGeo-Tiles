# SPDX-License-Identifier: AGPL-3.0-or-later
"""``cog_window``: an AOI window of a large cloud-optimised GeoTIFF named by a STAC item.

NRCan's HRDEM (``hrdem-lidar`` on the Datacube STAC, ADR 0093) publishes one DTM and one
DSM per LiDAR project as a single COG of 17-19 GB. As with ``zenodo_cog`` (ADR 0058),
only the AOI plus halo is read, with HTTP range requests.

resolve: fetch the STAC item; the asset's URL, the item's datetime and the file's size
identify the version. acquire: read the window covering the AOI plus halo (CRS84 bounds,
transformed to the raster's CRS, padded by two pixels) and write it as a compressed
GeoTIFF extract; the lock records the extract's sha256.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.zenodo_cog import bbox_key, extract_window

log = get_logger(__name__)


class CogWindow:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        item = ctx.http.get_json(str(p["item_url"]))
        asset_key = str(p["asset"])
        asset = (item.get("assets") or {}).get(asset_key)
        if not asset:
            raise CoverageError(f"{desc.id}: STAC item {item.get('id')} has no {asset_key!r}")
        href = str(asset["href"])
        bounds = tuple(round(v, 5) for v in ctx.aoi.halo_crs84(ctx.halo_m).bounds)
        ib = item.get("bbox")
        if ib and not (
            ib[0] <= bounds[0] and ib[1] <= bounds[1] and bounds[2] <= ib[2] and bounds[3] <= ib[3]
        ):
            raise CoverageError(f"{desc.id}: the AOI and halo are not inside item {item.get('id')}")
        version = {
            "item": item.get("id"),
            "collection": item.get("collection"),
            "datetime": (item.get("properties") or {}).get("datetime"),
            "asset": asset_key,
            "href": href,
            "file_size": ctx.http.head_size(href),
            "window_crs84": list(bounds),
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "window": "aoi+halo (CRS84)"},
                "coverage": 1.0,
                "assets": [
                    LockedAsset(id=f"{asset_key}#{bbox_key(bounds)}", url=href, role="data")
                ],
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        v = entry.version
        bounds: Any = tuple(v["window_crs84"])
        stem = Path(str(v["href"]).rsplit("/", 1)[-1]).stem
        dest = ctx.source_dir(desc.id, str(v["item"])) / f"{stem}_{bbox_key(bounds)}.tif"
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
                        "checksum_source": "download",  # of the extract
                    }
                )
            )
        return entry.model_copy(update={"assets": out})
