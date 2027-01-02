# SPDX-License-Identifier: AGPL-3.0-or-later
"""Build context over the kaiapoi_small fixture: a lock whose assets are local files."""

from __future__ import annotations

import shutil
from collections.abc import Callable, Mapping
from pathlib import Path
from typing import Any

from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.pipeline.runner import BuildContext, load_pipeline_config
from three_dgeo_tiles.sources.http import sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry, SourceLock
from three_dgeo_tiles.tiles.grid import Grid

FIX = Path(__file__).resolve().parents[1] / "fixtures" / "kaiapoi_small"
RELEASE = "2026-11-18.0"

#: role -> (source id, fixture file, version)
ENTRIES: dict[str, tuple[str, str, dict[str, Any]]] = {
    "dem": ("linz.elevation.dem_1m", "dem_1m.tif", {"collection_id": "fixture"}),
    "dsm": ("linz.elevation.dsm_1m", "dsm_1m.tif", {"collection_id": "fixture"}),
    "imagery": ("linz.imagery.fixture", "ortho_0.16m.tif", {"collection_id": "fixture"}),
    "lidar": ("opentopography.nz20_cant2", "lidar.laz", {"collection": "fixture"}),
    "buildings": ("overture.buildings", "overture_buildings.parquet", {"release": RELEASE}),
    "transport": ("overture.transportation", "overture_segments.parquet", {"release": RELEASE}),
    "water": ("overture.water", "overture_water.parquet", {"release": RELEASE}),
}


def fixture_lock(
    cache_root: Path,
    halo_m: float = 50.0,
    mutate: Mapping[str, Callable[[Path], None]] | None = None,
) -> SourceLock:
    """Copy the fixture files into ``cache_root`` and lock them as local assets.

    ``mutate`` maps a role to a function that edits the copied file in place before it
    is hashed (synthetic variants of the fixture, e.g. a bridge range on a road).
    """
    cache_root.mkdir(parents=True, exist_ok=True)
    aoi = load_aoi(FIX / "window.geojson", "kaiapoi-small")
    entries = []
    for role, (sid, name, version) in ENTRIES.items():
        dest = cache_root / role / name
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(FIX / name, dest)
        if mutate and role in mutate:
            mutate[role](dest)
        entries.append(
            LockEntry(
                source_id=sid,
                adapter="local_file",
                role=role,
                version=version,
                licence="see ATTRIBUTION.md",
                attribution="kaiapoi_small fixture",
                retrieved_at="2026-01-01T00:00:00Z",
                assets=[
                    LockedAsset(
                        id=name,
                        path=f"{role}/{name}",
                        sha256=sha256_file(dest),
                        size=dest.stat().st_size,
                        checksum_source="local_file",
                    )
                ],
            )
        )
    return SourceLock(
        aoi_id="kaiapoi-small",
        aoi_sha256=aoi.sha256,
        halo_m=halo_m,
        profile="fixture",
        generator="tests",
        entries=entries,
    )


def fixture_context(
    tmp: Path,
    *,
    workers: int = 2,
    mutate: Mapping[str, Callable[[Path], None]] | None = None,
) -> BuildContext:
    cache = tmp / "sources"
    lock = fixture_lock(cache, mutate=mutate)
    config = load_pipeline_config()
    config = {**config, "runtime": {"workers": workers}}
    return BuildContext(
        aoi=load_aoi(FIX / "window.geojson", "kaiapoi-small"),
        halo_m=lock.halo_m,
        lock=lock,
        cache_root=cache,
        work_root=tmp / "work",
        config=config,
        grid=Grid.load(),
    )
