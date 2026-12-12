"""Assemble the build context and the stage list for ``3dgeo-tiles build``."""

from __future__ import annotations

from pathlib import Path

from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.barriers.stage import BarriersStage
from three_dgeo_tiles.buildings.stage import BuildingsStage
from three_dgeo_tiles.config import data_dir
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
            BuildingsStage(),
            TransportStage(),
            WaterStage(),
            VegetationStage(),
            BarriersStage(),
            TilesStage(),
        ]
    )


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
) -> BuildContext:
    """``aoi_id`` (from the source profile) selects the default lock; it falls back to
    ``pipeline.yml``'s ``aoi_id`` (the POC)."""
    config = load_pipeline_config(config_path)
    if workers is not None:
        config = {**config, "runtime": {**config.get("runtime", {}), "workers": workers}}
    aoi_id = aoi_id or str(config["aoi_id"])
    lock_path = lock_path or data_dir() / "work" / aoi_id / "resolve" / "source_lock.json"
    lock = SourceLock.read(lock_path)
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
        grid=Grid.load(),
        style=load_style(style_path, country="NZ"),
    )
