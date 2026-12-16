# SPDX-License-Identifier: AGPL-3.0-or-later
"""``local_file``: files already on disk (offline overrides, the geoid grid; plan §5.7).

``params.paths`` may use ``~``, ``${THREEDGEO_DATA_DIR}`` and ``${PROJ_GRID_DIR}``.
The lock keeps the unexpanded path template (portable between machines) plus the
sha256; acquire only verifies, it never copies or downloads.
"""

from __future__ import annotations

import os
from pathlib import Path

from three_dgeo_tiles.config import data_dir, proj_grid_dir
from three_dgeo_tiles.sources.base import Context, SourceUnavailableError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry


def expand(template: str) -> Path:
    env = {
        **os.environ,
        "THREEDGEO_DATA_DIR": str(data_dir()),
        "PROJ_GRID_DIR": str(proj_grid_dir()),
    }
    out = template
    for name, value in env.items():
        out = out.replace("${" + name + "}", value)
    return Path(out).expanduser()


def asset_path(entry: LockEntry, asset: LockedAsset, cache_root: Path) -> Path | None:
    """Where a locked asset's file is: a ``local_file`` path template expanded (``~``,
    ``${THREEDGEO_DATA_DIR}``, ``${PROJ_GRID_DIR}``), any other path under the cache
    root. A ``local_file`` path that is still relative after expansion (the test
    fixtures' locks) is under the cache root too. None when the asset records no path."""
    if not asset.path:
        return None
    if entry.adapter == "local_file":
        path = expand(asset.path)
        return path if path.is_absolute() else cache_root / path
    return cache_root / asset.path


class LocalFile:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        paths = desc.params.get("paths") or []
        if not paths:
            raise ValueError(f"{desc.id}: local_file needs params.paths")
        assets = []
        for template in sorted(paths):
            path = expand(template)
            if not path.is_file():
                raise SourceUnavailableError(f"{desc.id}: {path} does not exist")
            assets.append(
                LockedAsset(
                    id=Path(template).name,
                    path=template,
                    sha256=sha256_file(path),
                    size=path.stat().st_size,
                    checksum_source="local_file",
                )
            )
        version = {"version": str(desc.params.get("version", "local"))}
        return LockEntry.model_validate({**base_entry(desc, ctx, version), "assets": assets})

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        for a in entry.assets:
            assert a.path is not None
            path = expand(a.path)
            if not path.is_file():
                raise SourceUnavailableError(f"{desc.id}: locked file {path} is missing")
            if a.sha256 and sha256_file(path) != a.sha256:
                raise SourceUnavailableError(f"{desc.id}: {path} changed since it was locked")
        return entry
