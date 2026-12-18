# SPDX-License-Identifier: AGPL-3.0-or-later
"""Assemble the build context and the stage list for ``3dgeo-tiles build``."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.barriers.stage import BarriersStage
from three_dgeo_tiles.buildings.stage import BuildingsStage
from three_dgeo_tiles.citymodel.stage import CitymodelStage
from three_dgeo_tiles.config import data_dir, repo_root
from three_dgeo_tiles.context.stage import ContextStage
from three_dgeo_tiles.features.stage import FeaturesStage
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    Pipeline,
    StageError,
    load_pipeline_config,
)
from three_dgeo_tiles.prepare.stage import PrepareStage
from three_dgeo_tiles.sources.lock import SourceLock
from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.terrain.stage import TerrainStage
from three_dgeo_tiles.tiles.grid import Grid
from three_dgeo_tiles.tiles.stage import TilesStage
from three_dgeo_tiles.transport.stage import TransportStage
from three_dgeo_tiles.vegetation.stage import VegetationStage
from three_dgeo_tiles.water.stage import WaterStage


def default_pipeline() -> Pipeline:
    return Pipeline(
        [
            PrepareStage(),
            FeaturesStage(),
            TerrainStage(),
            TransportStage(),
            WaterStage(),
            ContextStage(),  # ADR 0072: buildings read its labels
            BuildingsStage(),
            VegetationStage(),
            BarriersStage(),
            CitymodelStage(),
            TilesStage(),
        ]
    )


def _repo_path(rel: str) -> Path | None:
    """``rel`` under the repository root, or ``None`` outside a checkout (Grid default)."""
    root = repo_root()
    return root / rel if root is not None else None


def build_context(
    aoi_path: Path,
    lock_path: Path | None,
    config_path: Path | None = None,
    *,
    workers: int | None = None,
    cache_root: Path | None = None,
    work_root: Path | None = None,
    style_path: Path | None = None,
    aoi_id: str | None = None,
    overrides: dict[str, Any] | None = None,
) -> BuildContext:
    """``aoi_id`` (from the source profile) selects the default lock; it falls back to
    ``pipeline.yml``'s ``aoi_id`` (the POC)."""
    config = load_pipeline_config(config_path)
    if overrides:  # the source profile's pipeline: block (ADR 0042)
        from three_dgeo_tiles.sources.config import _deep_merge

        config = _deep_merge(config, overrides)
    if workers is not None:
        config = {**config, "runtime": {**config.get("runtime", {}), "workers": workers}}
    aoi_id = aoi_id or str(config["aoi_id"])
    lock_path = lock_path or data_dir() / "work" / aoi_id / "resolve" / "source_lock.json"
    lock = SourceLock.read(lock_path)
    # The region fixes the processing CRS; set it before the AOI is projected. Worker
    # processes inherit it through the environment (ADR 0039).
    region = crs.set_region(lock.region or crs.DEFAULT_REGION)
    aoi = load_aoi(aoi_path, lock.aoi_id)
    if aoi.sha256 != lock.aoi_sha256:
        raise StageError("the lock was made for a different AOI (sha256 mismatch)")
    return BuildContext(
        aoi=aoi,
        halo_m=lock.halo_m,
        lock=lock,
        cache_root=cache_root or data_dir() / "sources",
        work_root=work_root or data_dir() / "work" / lock.aoi_id,
        config=config,
        grid=Grid.load(_repo_path(region.grid)),
        style=load_style(style_path, country=region.country),
    )
