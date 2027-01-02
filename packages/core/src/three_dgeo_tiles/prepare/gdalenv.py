# SPDX-License-Identifier: AGPL-3.0-or-later
"""GDAL settings for reading source rasters (plan §5.7) and source-path resolution."""

from __future__ import annotations

from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from osgeo import gdal

from three_dgeo_tiles.sources.lock import LockEntry

gdal.UseExceptions()

REMOTE_OPTIONS = {
    "AWS_NO_SIGN_REQUEST": "YES",
    "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR",
    "GDAL_HTTP_MAX_RETRY": "5",
    "GDAL_HTTP_RETRY_DELAY": "2",
    "CPL_VSIL_NETWORK_STATS_ENABLED": "YES",
}


@contextmanager
def remote_reads() -> Iterator[None]:
    with gdal.config_options(REMOTE_OPTIONS):
        yield


def data_sources(entry: LockEntry, cache_root: Path) -> list[str]:
    """GDAL paths of an entry's data assets: the cached file if present, else /vsicurl/."""
    from three_dgeo_tiles.sources.local_file import asset_path

    out = []
    for a in sorted(entry.assets, key=lambda a: a.id):
        if a.role != "data":
            continue
        path = asset_path(entry, a, cache_root)
        if path is not None and path.is_file():
            out.append(str(path))
        elif a.url:
            out.append(f"/vsicurl/{a.url}")
        else:
            raise FileNotFoundError(f"{entry.source_id}/{a.id}: not cached and no URL")
    return out


def network_bytes() -> int:
    """Bytes GDAL has downloaded since the last :func:`reset_network_stats`."""
    import json

    stats = json.loads(gdal.NetworkStatsGetAsSerializedJSON() or "{}")
    return int(stats.get("methods", {}).get("GET", {}).get("downloaded_bytes", 0))


def reset_network_stats() -> None:
    gdal.NetworkStatsReset()
