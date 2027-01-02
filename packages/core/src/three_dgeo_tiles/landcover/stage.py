# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``landcover`` stage (ADR 0151 §1): one land map per site, for choosing plants.

- **Off by default:** it runs only when ``vegetation.species_from_land`` is true.
  Otherwise it reads and writes nothing, and no other stage changes.
- **Where:** after prepare, and upstream of only vegetation and ground cover, so a
  change to a mapping or a land source re-runs those and nothing else.
- **What:** a 10 m GeoTIFF over the AOI and halo with four bands (land, origin, leaf
  type, leaf habit; codes in ``mapping.PROPERTIES``), a QA file and a preview. The
  map is not a published layer.
- **Sources, most preferred first:** the forest type (leaf type and habit, in forest
  cells only), then WorldCover (land). National sources and mapped land use are added
  before them in later steps (ADR 0151, order of work).
- **Ecoregions** (RESOLVE 2017, role ``ecoregion``; ADR 0151 §3): where the source is
  locked, the ecoregions and biomes meeting the AOI and halo, clipped to that frame, go
  into ``landcover_ecoregions.geojson`` and their shares into QA. They are the scopes
  of the species mixes.
- **The site record** (``landcover_site.json``, output ``site``): the sha256 of the map
  and of the ecoregions, and the region's country. The stages that read the map take
  this file's digest as a side table (ADR 0134), so they re-run when either changes.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

from three_dgeo_tiles import crs
from three_dgeo_tiles.context import metrics
from three_dgeo_tiles.landcover import ecoregion, landmap
from three_dgeo_tiles.landcover import mapping as lcm
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult, Workspace
from three_dgeo_tiles.tiles.tileset import write_json

log = get_logger(__name__)

#: The grids read, most preferred first: (lock role, nodata).
GRID_ROLES: tuple[tuple[str, int], ...] = (
    ("forest_type_grid", 255),
    ("land_cover_grid", 0),
)
DEFAULTS: dict[str, Any] = {"res_m": 10.0, "drafts": False}
#: Band order in the GeoTIFF.
BANDS = tuple(lcm.PROPERTIES)
#: Preview colours for the land values (QA only).
LAND_COLOURS: dict[str, tuple[int, int, int]] = {
    "unknown": (0, 0, 0),
    "built": (200, 60, 60),
    "forest": (20, 110, 40),
    "scrub": (150, 160, 60),
    "grassland": (170, 210, 110),
    "cropland": (230, 210, 100),
    "orchard": (200, 130, 200),
    "wetland": (90, 170, 170),
    "mangrove": (0, 140, 120),
    "bare": (190, 180, 160),
    "water": (50, 100, 200),
}


def enabled(ctx: BuildContext) -> bool:
    """The ADR 0151 switch: ``vegetation.species_from_land``."""
    return bool((ctx.config.get("vegetation") or {}).get("species_from_land", False))


def settings(ctx: BuildContext) -> dict[str, Any]:
    return {**DEFAULTS, **dict(ctx.config.get("landcover") or {})}


class LandcoverStage:
    name = "landcover"
    #: 1: WorldCover and the forest type (ADR 0151, PR 1); 2: ecoregions; 3: the site record;
    #: 4: which source gave each cell's properties, and the site's source ids (§9)
    algorithm_version = "4"
    upstream: tuple[str, ...] = ("prepare",)
    lock_roles: tuple[str, ...] = (*(r for r, _ in GRID_ROLES), "ecoregion")
    config_key = "landcover"

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The switch and the mapping files, only when on."""
        if not enabled(ctx):
            return None
        return {
            "species_from_land": True,
            "mappings": lcm.versions(lcm.shipped(drafts=bool(settings(ctx)["drafts"]))),
        }

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        if not enabled(ctx):
            return {}  # off: nothing is read or written
        import rasterio

        cfg = settings(ctx)
        res_m = float(cfg["res_m"])
        mappings = lcm.shipped(drafts=bool(cfg["drafts"]))
        h = crs.region().horizontal_crs
        bounds = tuple(ctx.aoi.nztm.buffer(ctx.halo_m).bounds)
        layers, used, skipped = [], [], []
        transform = None
        for role, nodata in GRID_ROLES:
            e = ctx.entry_by_role(role, required=False)
            if e is None:
                skipped.append({"role": role, "reason": "not in the source lock"})
                continue
            m = mappings.get(e.source_id)
            if m is None:
                skipped.append({"role": role, "source_id": e.source_id, "reason": "no mapping"})
                continue
            files = [ctx.asset_file(e, i) for i, a in enumerate(e.assets) if a.role == "data"]
            grid, transform = metrics.categorical_grid(files, h, bounds, nodata=nodata, res_m=res_m)
            layers.append((m, grid))
            used.append(
                {
                    "role": role,
                    "source_id": e.source_id,
                    "licence": e.licence,
                    "attribution": e.attribution,
                    "mapping_status": m.status,
                }
            )
        qa: dict[str, Any] = {"used": used, "skipped": skipped}
        out_eco = _ecoregions(ctx, bounds, h, ws, qa)
        if not layers:
            qa["note"] = "no land cover source with a mapping: every tree falls back"
            write_json(ws.path / "landcover_qa.json", qa)
            log.warning("landcover: no source", skipped=len(skipped))
            return {
                "qa": "landcover_qa.json", "cells": 0, **out_eco,
                **_site(ws, out_eco, sources=[], eco_source=_eco_source(ctx)),
            }  # fmt: skip
        lm = landmap.build(layers)
        height, width = lm.grids["land"].shape
        profile = {
            "driver": "GTiff", "dtype": "uint8", "count": 2 * len(BANDS), "width": width,
            "height": height, "crs": h, "transform": transform, "compress": "deflate",
            "nodata": None,
        }  # fmt: skip
        out = ws.path / "landcover_map.tif"
        with rasterio.open(out, "w", **profile) as dst:
            for i, prop in enumerate(BANDS, start=1):
                dst.write(lm.grids[prop], i)
                dst.set_band_description(i, prop)
                # bands 5-8: which source gave the value (1-based into the site's sources)
                dst.write(lm.source_of[prop], len(BANDS) + i)
                dst.set_band_description(len(BANDS) + i, f"{prop}_source")
        _preview(lm.grids["land"], ws.path / "landcover_preview.png")
        qa |= {
            "cells": int(height * width),
            "res_m": res_m,
            "shares": lm.shares(),
            "filled": lm.filled,
            "unmapped": {
                s: {str(k): n for k, n in sorted(c.items())} for s, c in lm.unmapped.items()
            },
        }
        write_json(ws.path / "landcover_qa.json", qa)
        log.info(
            "landcover done", cells=qa["cells"], sources=len(used),
            unknown_land=qa["shares"]["land"].get("unknown", 0.0),
        )  # fmt: skip
        return {
            "map": {"file": "landcover_map.tif"},
            "preview": "landcover_preview.png",
            "qa": "landcover_qa.json",
            "cells": qa["cells"],
            **out_eco,
            **_site(ws, out_eco, "landcover_map.tif", lm.order, _eco_source(ctx)),
        }


def _eco_source(ctx: BuildContext) -> str | None:
    e = ctx.entry_by_role("ecoregion", required=False)
    return e.source_id if e is not None else None


def _site(
    ws: Workspace,
    out_eco: Mapping[str, Any],
    map_file: str | None = None,
    sources: Sequence[str] = (),
    eco_source: str | None = None,
) -> dict[str, Any]:
    """``landcover_site.json``: what the readers' fingerprints follow, and the source ids
    that trees credit when the map or the ecoregions chose their species (ADR 0151 §9)."""
    from three_dgeo_tiles.pipeline.runner import sha256_file

    doc = {
        "map": {"file": map_file, "sha256": sha256_file(ws.path / map_file)} if map_file else None,
        "ecoregions": (
            {"file": f, "sha256": sha256_file(ws.path / f)}
            if (f := (out_eco.get("ecoregions") or {}).get("file"))
            else None
        ),
        "country": crs.region().country,
        "sources": list(sources),
        "ecoregion_source": eco_source if out_eco.get("ecoregions") else None,
    }
    write_json(ws.path / "landcover_site.json", doc)
    return {"site": {"file": "landcover_site.json"}}


def _ecoregions(
    ctx: BuildContext, bounds: tuple[float, ...], h: Any, ws: Workspace, qa: dict[str, Any]
) -> dict[str, Any]:
    """The ecoregions over the frame, written beside the map; records them in ``qa``."""
    import shapely

    e = ctx.entry_by_role("ecoregion", required=False)
    if e is None:
        qa["skipped"].append(
            {"role": "ecoregion", "reason": "not in the source lock: mixes by country only"}
        )
        return {}
    frame = shapely.box(*bounds)
    ps = ecoregion.pieces(ctx.asset_file(e), tuple(ctx.aoi.halo_crs84(ctx.halo_m).bounds), frame, h)
    write_json(ws.path / "landcover_ecoregions.geojson", ecoregion.to_geojson(ps))
    qa["used"].append(
        {"role": "ecoregion", "source_id": e.source_id, "licence": e.licence,
         "attribution": e.attribution}
    )  # fmt: skip
    qa["ecoregions"] = ecoregion.shares(ps, frame)
    return {"ecoregions": {"file": "landcover_ecoregions.geojson"}}


def _preview(land: np.ndarray, path: Any) -> None:
    """A coloured picture of the land values, one pixel per cell (QA only)."""
    from PIL import Image

    lut = np.array([LAND_COLOURS[v] for v in lcm.PROPERTIES["land"]], dtype=np.uint8)
    Image.fromarray(lut[land]).save(path, optimize=False)
