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
from three_dgeo_tiles.furniture.stage import FurnitureStage
from three_dgeo_tiles.groundcover.stage import GroundcoverStage
from three_dgeo_tiles.landcover.stage import LandcoverStage
from three_dgeo_tiles.logging import get_logger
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

log = get_logger(__name__)


def default_pipeline() -> Pipeline:
    return Pipeline(
        [
            PrepareStage(),
            FeaturesStage(),
            TerrainStage(),
            TransportStage(),
            WaterStage(),
            ContextStage(),  # ADR 0072: buildings read its labels
            LandcoverStage(),  # ADR 0151: a land map only when species_from_land is on
            BuildingsStage(),
            VegetationStage(),
            BarriersStage(),
            FurnitureStage(),  # ADR 0112: a layer only when the style asks
            GroundcoverStage(),  # ADR 0135: a layer only when the style asks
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
    vehicles: bool = False,
    detail: bool = False,
) -> BuildContext:
    """``aoi_id`` (``--aoi-id``, or the source profile's) selects the default lock,
    ``work/<aoi_id>/resolve/source_lock.json``; give it or ``lock_path`` (ADR 0079)."""
    config = load_pipeline_config(config_path)
    if overrides:  # the source profile's pipeline: block (ADR 0042)
        from three_dgeo_tiles.sources.config import _deep_merge

        config = _deep_merge(config, overrides)
    if workers is not None:
        config = {**config, "runtime": {**config.get("runtime", {}), "workers": workers}}
    if lock_path is None:
        if not aoi_id:
            raise StageError("no source lock: give --lock, --aoi-id or --profile")
        lock_path = data_dir() / "work" / aoi_id / "resolve" / "source_lock.json"
    lock = SourceLock.read(lock_path)
    # The region fixes the processing CRS; set it before the AOI is projected. Worker
    # processes inherit it through the environment (ADR 0039).
    if lock.region is None:
        log.warning(
            "lock without a region: read as nz (locks before 0.16.0 left it out)",
            lock=str(lock_path),
        )
    region = crs.set_region(lock.region or crs.LEGACY_LOCK_REGION)
    aoi = load_aoi(aoi_path, lock.aoi_id)
    if aoi.sha256 != lock.aoi_sha256:
        raise StageError("the lock was made for a different AOI (sha256 mismatch)")
    style = load_style(style_path, country=region.country, vehicles=vehicles, detail=detail)
    # ADR 0142, 0144: a pack per building by OSM boundaries needs that source. Stop here,
    # not hours later in the buildings stage (Christchurch, 1 January 2027: 8,220 s lost
    # when a busy Overpass server left the optional source out of the lock).
    if (
        style.pack_auto
        and style.pack_boundaries != "naturalearth"
        and not any(e.role == "osm_boundaries" for e in lock.entries)
    ):
        raise StageError(
            f"style {style.doc['id']!r} places building packs by OSM boundaries, but the "
            "lock has no osm.boundaries source (ADR 0142); acquire it first, with the same "
            "--style and --detail as the build (for example acquire --style detailed, or "
            "acquire --style styles/sonoran.json --detail), or acquire --only osm.boundaries"
        )
    # The detailed preset's library trees (owner, hub #65, 31 December 2026): instancing
    # on, as --season does, so close views draw the plant library's models
    if (style.doc.get("tree") or {}).get("library_models"):
        veg = dict(config["vegetation"])
        veg["instancing"] = {**dict(veg.get("instancing") or {}), "enabled": True}
        config = {**config, "vegetation": veg}
    # Library trees need the fetched plant library: stop here, not after every stage before
    # the trees (docs, 1 January 2027), as --season time-slider already does
    inst_cfg = (config.get("vegetation") or {}).get("instancing") or {}
    if inst_cfg.get("enabled"):
        from three_dgeo_tiles.vegetation import flora

        try:
            flora.source_dirs(inst_cfg)
        except flora.LibraryError as exc:
            raise StageError(f"the library trees need the plant library: {exc}") from exc
    return BuildContext(
        aoi=aoi,
        halo_m=lock.halo_m,
        lock=lock,
        cache_root=cache_root or data_dir() / "sources",
        work_root=work_root or data_dir() / "work" / lock.aoi_id,
        config=config,
        grid=Grid.load(_repo_path(region.grid)),
        style=style,
    )
