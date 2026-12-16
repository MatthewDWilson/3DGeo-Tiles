# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``context`` stage (Phase 2 plan B1, ADR 0055): urban and land context per cell
and per street block.

Analysis only: it reads the canonical features, the stage companions and the
prepared LiDAR rasters, and changes no geometry and no style. It is not part of the
product; ``3dgeo-tiles analyze-context`` runs it (with the stages it needs) and copies
its outputs out:

- ``context_cells.parquet`` / ``.gpkg``: 100 m cells (grid-aligned, clipped to the AOI);
- ``context_blocks.parquet`` / ``.gpkg``: street blocks (the AOI cut by the street
  network);
- each with the raw metrics, the metrics' percentile ranks within the AOI (``*_pct``),
  the label mixture (``p_<label>``), ``label``, ``label_2`` and ``confidence``;
- ``context_report.md`` and ``context_sheet.png`` (maps for review);
- ``context_qa.json``.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import geopandas as gpd
import pandas as pd

from three_dgeo_tiles import crs
from three_dgeo_tiles.context import labels, metrics
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult, Workspace
from three_dgeo_tiles.tiles.tileset import write_json

log = get_logger(__name__)

DEFAULTS: dict[str, Any] = {"cell_m": 100.0, "block_min_area_m2": 500.0}


def _read(res: StageResult, key: str) -> gpd.GeoDataFrame:
    name = res.outputs.get(key)
    if isinstance(name, Mapping):
        name = name.get("file")
    if not name or not (res.dir / str(name)).is_file():
        return gpd.GeoDataFrame({"class": [], "feature_type": []}, geometry=[])
    return gpd.read_parquet(res.dir / str(name))


def _polygons(gdf: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    if len(gdf) == 0:
        return gdf
    return gdf[gdf.geometry.geom_type.isin(["Polygon", "MultiPolygon"])]


def context_pipeline() -> Any:
    """The stages the context layer reads, then the context stage."""
    from three_dgeo_tiles.buildings.stage import BuildingsStage
    from three_dgeo_tiles.features.stage import FeaturesStage
    from three_dgeo_tiles.pipeline.runner import Pipeline
    from three_dgeo_tiles.prepare.stage import PrepareStage
    from three_dgeo_tiles.terrain.stage import TerrainStage
    from three_dgeo_tiles.transport.stage import TransportStage
    from three_dgeo_tiles.vegetation.stage import VegetationStage
    from three_dgeo_tiles.water.stage import WaterStage

    stages = [PrepareStage(), FeaturesStage(), TerrainStage(), BuildingsStage(),
              TransportStage(), WaterStage(), VegetationStage(), ContextStage()]  # fmt: skip
    return Pipeline(stages)  # type: ignore[arg-type]


class ContextStage:
    name = "context"
    algorithm_version = "4"  # 2: high-rise 25-35 m (LCZ); 3: WorldCover; 4: its attribution
    upstream: tuple[str, ...] = (
        "prepare", "features", "terrain", "buildings", "transport", "water", "vegetation",
    )  # fmt: skip
    lock_roles: tuple[str, ...] = ("land_cover_grid",)  # WorldCover (ADR 0057), optional
    config_key = "context"

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        import rasterio

        cfg = {**DEFAULTS, **dict(ctx.config.get("context") or {})}
        prep, feats = upstream["prepare"], upstream["features"]
        aoi = ctx.aoi.nztm  # the processing CRS (the name predates regions)
        layers = {
            "buildings": _read(upstream["buildings"], "companion"),
            "vegetation": _read(upstream["vegetation"], "companion"),
            "land": _polygons(_read(feats, "land")),
            "roads": _polygons(_read(upstream["transport"], "companion")),
            "water": _polygons(_read(upstream["water"], "companion")),
        }
        transport_lines = _read(feats, "transport")
        units = {
            "cells": metrics.units_grid(aoi, float(cfg["cell_m"]), ctx.grid.config.origin),
            "blocks": metrics.street_blocks(aoi, transport_lines, float(cfg["block_min_area_m2"])),
        }
        h = crs.region().horizontal_crs
        wc = ctx.entry_by_role("land_cover_grid", required=False)
        landcover = None
        if wc is not None:
            files = [ctx.asset_file(wc, i) for i, a in enumerate(wc.assets) if a.role == "data"]
            landcover = (files, h)
        out: dict[str, Any] = {}
        qa: dict[str, Any] = {"summary": {}, "landcover": None}
        if wc is not None:
            qa["landcover"] = {
                "source_id": wc.source_id,
                "title": f"{wc.source_id} ({wc.version.get('product', '')})",
                "licence": wc.licence,
                "attribution": wc.attribution,
                "tiles": list(wc.version.get("tiles", [])),
            }
        dem_path = prep.dir / prep.outputs["dem"]["file"]
        dsm_path = prep.dir / prep.outputs["dsm"]["file"]
        with rasterio.open(dem_path) as dem, rasterio.open(dsm_path) as dsm:
            for kind, geoms in units.items():
                raw = metrics.all_metrics(geoms, layers, dem, dsm, landcover)
                mix = labels.mixture(raw)
                table = pd.concat([raw, metrics.normalise(raw), mix], axis=1)
                gdf = gpd.GeoDataFrame(table, geometry=geoms.values, crs=h)
                gdf.index.name = "unit_id"
                gdf = gdf.reset_index().sort_values("unit_id", kind="stable")
                gdf.to_parquet(ws.path / f"context_{kind}.parquet", index=False)
                gdf.to_file(ws.path / f"context_{kind}.gpkg", driver="GPKG", layer=kind)
                out[kind] = f"context_{kind}.parquet"
                qa[kind] = _summary(gdf)
                qa["summary"][f"{kind}"] = len(gdf)
                qa["summary"][f"{kind}_unknown_share"] = qa[kind]["unknown_share"]
                qa["summary"][f"{kind}_confidence_median"] = qa[kind]["confidence_median"]
        from three_dgeo_tiles.context.report import contact_sheet, report_markdown

        cells = gpd.read_parquet(ws.path / "context_cells.parquet")
        blocks = gpd.read_parquet(ws.path / "context_blocks.parquet")
        contact_sheet(cells, blocks, ws.path / "context_sheet.png", title=ctx.lock.aoi_id)
        (ws.path / "context_report.md").write_text(
            report_markdown(ctx.lock.aoi_id, cells, blocks, qa), encoding="utf-8"
        )
        write_json(ws.path / "context_qa.json", qa)
        log.info("context", **qa["summary"])
        return {
            **out,
            "report": "context_report.md",
            "sheet": "context_sheet.png",
            "qa": "context_qa.json",
            **qa["summary"],
        }


def _summary(gdf: gpd.GeoDataFrame) -> dict[str, Any]:
    area = gdf["area_m2"]
    by_label = gdf.groupby("label")["area_m2"].sum() / area.sum()
    counts = gdf["label"].value_counts()
    return {
        "units": len(gdf),
        "labels": {k: int(counts[k]) for k in sorted(counts.index)},
        "area_share": {k: round(float(v), 4) for k, v in sorted(by_label.items())},
        "unknown_share": round(float(by_label.get("unknown", 0.0)), 4),
        "confidence_median": round(float(gdf["confidence"].median()), 4) if len(gdf) else None,
        "low_confidence_share": round(float((gdf["confidence"] < 0.3).mean()), 4)
        if len(gdf)
        else None,
    }
