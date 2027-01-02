# SPDX-License-Identifier: AGPL-3.0-or-later
"""``url_cog``: an AOI window of a large GeoTIFF at a fixed URL (ADR 0097).

For global rasters published as plain files on open buckets: Copernicus GLO-30 (one 1°
COG per tile) and the Meta/WRI 1 m canopy height (EPSG:3857 tiles of about 870 MB, by
zoom-9 quadkey). As with ``zenodo_cog`` (ADR 0058), only the AOI plus halo is read, with
HTTP range requests.

resolve: a HEAD request; the file's size, ETag and Last-Modified identify the version.
acquire: read the CRS84 window covering the AOI plus halo (padded by two source pixels)
and write it as a compressed GeoTIFF extract; the lock records the extract's sha256.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import urlparse

from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.zenodo_cog import bbox_key, extract_window

HEADERS = ("content-length", "etag", "last-modified")


def check_file(url: str, expect: Any, source_id: str) -> None:
    """Stop unless the remote file's data type, nodata value and scale tag are the ones
    the descriptor records (``params.expect``; ADR 0153 §1). GEDTM30's 30 m file is tagged
    with a scale of 0.1 although its values are metres; the extract keeps the raw values,
    and this check makes sure a new version of the file is looked at before it is used."""
    import math

    import rasterio

    from three_dgeo_tiles.sources.http import USER_AGENT

    env = {"GDAL_HTTP_USERAGENT": USER_AGENT, "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR"}
    path = "/vsicurl/" + url if url.startswith(("http://", "https://")) else url
    with rasterio.Env(**env), rasterio.open(path) as src:
        got = {"dtype": src.dtypes[0], "nodata": src.nodata, "scale": src.scales[0]}
    want = {k: expect[k] for k in ("dtype", "nodata", "scale") if k in expect}
    for k, v in want.items():
        g = got[k]
        same = (
            g == v
            if isinstance(v, str) or v is None or g is None
            else math.isclose(float(g), float(v), rel_tol=1e-9)
        )
        if not same:
            raise CoverageError(
                f"{source_id}: the file's {k} is {g!r}, not the {v!r} recorded for it; "
                "look at the new version before using it (ADR 0153)"
            )


class UrlCog:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        url = str(desc.params["url"])
        h = ctx.http.head_headers(url, HEADERS)
        if h["content-length"] is None:
            raise CoverageError(f"{desc.id}: no file at {url}")
        bounds = tuple(round(v, 5) for v in ctx.aoi.halo_crs84(ctx.halo_m).bounds)
        name = Path(urlparse(url).path).name
        version = {
            "file": name,
            "file_size": int(h["content-length"] or 0),
            "etag": (h["etag"] or "").strip('"') or None,
            "last_modified": h["last-modified"],
            "window_crs84": list(bounds),
        }
        asset = LockedAsset(id=f"{name}#{bbox_key(bounds)}", url=url, role="data")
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
        tag = str(v.get("etag") or v["file_size"])[:16]
        dest = ctx.source_dir(desc.id, tag) / f"{Path(str(v['file'])).stem}_{bbox_key(bounds)}.tif"
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            if not (dest.is_file() and a.sha256 and sha256_file(dest) == a.sha256):
                if desc.params.get("expect"):
                    check_file(a.url, desc.params["expect"], desc.id)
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
                        "checksum_source": "download",
                    }
                )
            )
        return entry.model_copy(update={"assets": out})
