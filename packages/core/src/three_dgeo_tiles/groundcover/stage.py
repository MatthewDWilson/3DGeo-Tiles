"""Grass and tussock tufts on open ground (workstream H, ADR 0135).

- **Opt-in:** the layer exists only when the build's style has a ``groundcover``
  section. Without it this stage reads and writes nothing, and no other stage's
  fingerprint or output changes.
- **Close views only:** a leaf tile holds its tall clumps and a thin share of the rest;
  the others are in tiles two levels finer (a quarter of the side), which a viewer
  loads only from near. Nothing is written above the leaf level.
- **Where:** in the land polygons of the classes the style lists (and beside water, for
  the ``water_edge`` zone), clear of buildings, streets, paths and water.
- **What:** instances of the tree library's tuft models (ADR 0132), bundled with the
  layer: the models placed and their textures only.
- **Metadata:** one feature for each tile, land class and model, with its tufts as a
  multipoint. Every tuft is placed by rule; none is an observation.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
import pyarrow as pa
import pyarrow.parquet as pq
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, provenance
from three_dgeo_tiles.crs import enu_to_gltf, nztm_to_enu, vertical_transformer
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.groundcover import place
from three_dgeo_tiles.groundcover.models import (
    check_models,
    low_versions,
    shrub_entries,
    tuft_entries,
    variants_of,
)
from three_dgeo_tiles.layout import apply_street_widths, street_surfaces, street_widths
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult, Workspace, style_of
from three_dgeo_tiles.surfaces import DemSampler, TerrainSampler
from three_dgeo_tiles.terrain.stage import anchor_for
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.grid import Cell
from three_dgeo_tiles.tiles.tileset import (
    LAYERS,
    TileContent,
    content_uri,
    layer_tileset,
    tiles_version,
    write_json,
)
from three_dgeo_tiles.transport.stage import terrain_meshes
from three_dgeo_tiles.vegetation import grass_models, phenology, shrub_models
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import season as season_mod
from three_dgeo_tiles.water.stage import channel_width

log = get_logger(__name__)

SECTION = "groundcover"
#: The layer's own bundle of the tree library's tuft models.
LIBRARY_ID = "groundcover"
#: Kept clear around a building, and half the width cleared along a path.
BUILDING_CLEAR_M = 0.5
PATH_HALF_M = 1.2
#: Streams and drains mapped as lines: the least half width taken as water.
STREAM_HALF_M = 1.0


def road_half_m(row: Mapping[str, Any], widths: Mapping[str, float], default_w: float) -> float:
    """Half the width kept clear along a road or path: its own width (measured or
    mapped), else its class's, and never less than :data:`PATH_HALF_M`. Service roads
    and living streets are not in the street surfaces, so this is what keeps plants
    off them (the review agent's issue #318)."""
    w = row.get("width_m")
    if w is None or not np.isfinite(float(w)) or float(w) <= 0:
        w = widths.get(str(row.get("class")), default_w)
    return max(PATH_HALF_M, float(w) / 2)


def channel_widths(config: Mapping[str, Any]) -> dict[str, float]:
    """The water stage's channel widths by class (``water.channel_width_m``)."""
    w = (config.get("water") or {}).get("channel_width_m") or {"default": 2 * STREAM_HALF_M}
    return {str(k): float(v) for k, v in sorted(w.items())}


def stream_half_m(cls: Any, channel_widths: Mapping[str, float]) -> float:
    """Half the width of a water line as the water stage draws it (its class's channel
    width), and never less than :data:`STREAM_HALF_M`."""
    return max(STREAM_HALF_M, channel_width(cls, channel_widths) / 2)


def enabled(ctx: BuildContext) -> bool:
    """Whether the build's style asks for groundcover."""
    return SECTION in style_of(ctx).doc


def _rows(path: Path) -> list[dict[str, Any]]:
    return list(gpd.read_parquet(path).to_dict("records"))


def _row(
    fid: str, land: str, model: str, height: float, style_ref: str, what: str = "grass tufts"
) -> dict[str, Any]:
    """The property-table row of one tile's tufts (or shrubs) of one land class and
    model."""
    return {
        "feature_id": fid,
        "feature_type": "groundcover",
        "name": "",
        "class": model,
        "source_provider": "overture",
        "source_record_id": "",
        "height_m": height,
        "height_confidence": 0.3,
        "height_source": "default",  # the model's height, not a measurement
        "lod": "n/a",
        "reconstruction_method": (
            f"rule: {what} placed in {land} land (ADR 0135); generated model {model}"
        ),
        "synthetic_appearance": 1,
        "style_profile": style_ref,
    }


class GroundcoverStage:
    name = "groundcover"
    writes_glb = True
    algorithm_version = "1"
    writes_tileset = True
    upstream: tuple[str, ...] = ("prepare", "features", "terrain")
    lock_roles: tuple[str, ...] = ("land_use", "water")
    config_key = "groundcover"
    style_sections: tuple[str, ...] = (SECTION, "road")

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The placement code and the tuft library, only when the style asks."""
        if not enabled(ctx):
            return None
        tdir = self._textures_dir(ctx)
        spec = style_of(ctx).section(SECTION)
        shrubs: dict[str, Any] = {}
        if spec.get("shrubs") is not None:  # only with the key: tuft-only products keep theirs
            known = shrub_entries()
            lows = low_versions(known)
            named = sorted(
                {str(e["model"]) for v in spec["shrubs"].get("by_land", {}).values() for e in v}
            )
            used = [n for m in named for n in (m, lows.get(m)) if n in known]
            shrubs = {
                "shrubs": {
                    "placement": place.SHRUBS_VERSION,
                    "generator": hashlib.sha256(
                        Path(shrub_models.__file__).read_bytes()
                    ).hexdigest(),
                    # the library's entries of the models named: size, habit, low version
                    "entries": hashlib.sha256(
                        json.dumps({n: known[n] for n in used}, sort_keys=True).encode()
                    ).hexdigest(),
                    "leaf_off": self._leaf_off(ctx),
                }
            }
        return {
            **shrubs,
            "placement": place.PLACEMENT_VERSION,
            # plants keep clear of water lines at the width the water stage draws them
            "channel_width_m": channel_widths(ctx.config),
            "library": inst.LIBRARY_ID,
            "library_version": inst.LIBRARY_VERSION,
            # the generated tufts and their cards: a change to their code rebuilds
            "generator": hashlib.sha256(Path(grass_models.__file__).read_bytes()).hexdigest(),
            "textures": (
                hashlib.sha256((tdir / "textures.json").read_bytes()).hexdigest()
                if tdir is not None
                else "generated"
            ),
            "seasonal": self._seasonal(ctx),
        }

    @staticmethod
    def _textures_dir(ctx: BuildContext) -> Path | None:
        """The photo textures the tree layer is drawn with (ADR 0088), so that a tuft
        looks the same here as in a tree inventory. None: the generated cards."""
        veg = ctx.config.get("vegetation") or {}
        tdir = (veg.get("instancing") or {}).get("textures_dir")
        return Path(str(tdir)).expanduser() if tdir else None

    @staticmethod
    def _leaf_off(ctx: BuildContext) -> bool:
        """Whether the product is drawn leaf-off at a fixed date (ADR 0081): a deciduous
        shrub then shows its bare parts only."""
        cfg = style_of(ctx).section("tree").get("season")
        if not cfg:
            return False
        state = season_mod.drawn_state(cfg, ctx.lock, float(ctx.aoi.crs84.centroid.y))
        return bool(state["drawn"] == season_mod.LEAF_OFF)

    @staticmethod
    def _seasonal(ctx: BuildContext) -> bool:
        """Whether the product draws its seasons in the viewer (ADR 0092)."""
        cfg = style_of(ctx).section("tree").get("season")
        if not cfg:
            return False
        state = season_mod.drawn_state(cfg, ctx.lock, float(ctx.aoi.crs84.centroid.y))
        return bool(state["drawn"] == season_mod.TIME_SLIDER)

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        style = style_of(ctx)
        if not enabled(ctx):
            return {}  # off: nothing is read or written
        spec = style.section(SECTION)
        check_models(spec)
        cfg = place.settings(spec)
        road = style.section("road")
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        entries = tuft_entries()
        variants = variants_of(entries)

        transport = list(
            apply_street_widths(
                gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]),
                street_widths(terr),
            ).to_dict("records")
        )
        widths, default_w = road["width_by_class"], float(road["default_width_m"])
        streets = street_surfaces(transport, widths, default_w, clip=aoi.buffer(30.0))
        water = self._water(feats, aoi, channel_widths(ctx.config))
        blocked = self._blocked(
            feats, transport, streets, water, aoi, cfg["clear_m"], widths, default_w
        )
        zones = self._zones(feats, aoi, cfg, water, blocked)
        tall = {n for n, m in entries.items() if m.get("size") == "tall"}
        nodes = place.junctions([t["geometry"] for t in transport if t["geometry"].intersects(aoi)])
        tall_keep_out = shapely.union_all(
            [
                streets.buffer(cfg["tall_clear_m"]),
                *(shapely.Point(p).buffer(cfg["junction_clear_m"]) for p in nodes),
            ]
        )
        groups = place.place(
            zones,
            cfg,
            lambda name: style.seed(f"groundcover/{name}"),
            tall,
            tall_keep_out,
        )
        scfg = cfg["shrubs"]
        shrubs: dict[str, dict[str, Any]] = {}
        lows: dict[str, str] = {}
        shrub_groups: list[place.Tufts] = []
        thinned_shrubs = 0
        crowded = 0
        under_shrubs = 0
        if scfg is not None:  # shrubs (ADR 0135 amendment): their own list and budgets
            shrubs = shrub_entries()
            lows = low_versions(shrubs)
            radius = {n: float(m["size_m"]["radius"]) for n, m in shrubs.items()}
            shrub_groups = place.place_shrubs(
                zones,
                scfg,
                lambda name: style.seed(f"groundcover/{name}"),
                radius,
                {n for n, m in shrubs.items() if m.get("size") == "tall"} | place.SHRUBS_KEEP_CLEAR,
                tall_keep_out,
            )
            shrub_groups, crowded = place.spread_shrubs(shrub_groups, radius, scfg["spread"])
            groups, under_shrubs = place.clear_of_shrubs(groups, shrub_groups, radius)
        placed = sum(len(g) for g in groups)
        placed_shrubs = sum(len(g) for g in shrub_groups)
        if not placed and not placed_shrubs:
            log.info("groundcover: no tufts in the AOI")
            return {"groundcover": 0}
        groups, thinned_site = place.thin_site(groups, cfg["max_per_site"])
        if scfg is not None:
            shrub_groups, thinned_shrubs = place.thin_site(shrub_groups, scfg["max_per_site"])
        every = [*groups, *shrub_groups]
        is_shrub = np.concatenate(
            [np.zeros(len(g), dtype=bool) for g in groups]
            + [np.ones(len(g), dtype=bool) for g in shrub_groups]
        )

        # One flat table of tufts; a tuft takes its model's flowering variant by its own
        # number, never by a shared stream.
        land = np.concatenate([np.full(len(g), g.land) for g in every])
        model = np.concatenate(
            [
                np.where(
                    place.flowering(g, float(cfg["flowering_share"].get(g.model, 0.0)))
                    if g.model in variants
                    else np.zeros(len(g), dtype=bool),
                    variants.get(g.model, g.model),
                    g.model,
                )
                for g in groups
            ]
            + [np.full(len(g), g.model) for g in shrub_groups]
        )
        xs = np.concatenate([g.x for g in every])
        ys = np.concatenate([g.y for g in every])
        yaw = np.concatenate([g.yaw for g in every])
        scale = np.concatenate([g.scale for g in every])
        order = np.concatenate([g.order for g in every])
        pick = np.concatenate([g.pick for g in every])

        # A leaf tile holds the tall clumps and a thin share of the rest (seen from
        # further off); the others go to tiles DETAIL_LEVELS finer, loaded from near.
        # A shrub in the leaf tile is drawn with its low version, where it has one.
        is_tall = np.isin(model, sorted(tall | {variants[n] for n in tall if n in variants}))
        far = is_tall | (order < cfg["far_share"])
        if scfg is not None:
            far = np.where(is_shrub, order < scfg["far_share"], far)
            low = np.array([lows.get(str(n), str(n)) for n in model.tolist()], dtype=object)
            model = np.where(is_shrub & far, low, model).astype(str)

        # Each tuft stands on the rendered terrain (the DEM where there is none).
        leaf = grid.max_level
        terrain = TerrainSampler(terrain_meshes(terr.dir, leaf), grid.cell_size(leaf))
        dem = DemSampler(prep.dir / prep.outputs["dem"]["file"], aoi.bounds)
        z: npt.NDArray[np.float64] = np.asarray(terrain(xs, ys), dtype=np.float64)
        z = np.where(np.isfinite(z), z, np.asarray(dem(xs, ys), dtype=np.float64))

        used = sorted(set(model.tolist()))
        made = {n: inst.GENERATED_MODELS[n]() for n in used}
        tri_of = {n: m.triangles for n, m in made.items()}
        # The library holds each tuft with its leaf clump REF_HEIGHT_M tall: this brings
        # it back to its own size.
        unit = {
            n: (
                float(shrubs[n]["size_m"]["height"])
                if n in shrubs
                else grass_models.FORMS[n].height_m
            )
            / inst.REF_HEIGHT_M
            for n in used
        }
        heights = {n: round(float(m.bounds[1][1]) * unit[n], 2) for n, m in made.items()}
        tris = np.array([tri_of[n] for n in model.tolist()], dtype=np.int64)

        side = grid.cell_size(leaf) / 2**place.DETAIL_LEVELS
        ox, oy = grid.config.origin
        by_cell: dict[Cell, list[int]] = {}
        parents: dict[Cell, list[int]] = {}
        for i in np.flatnonzero(np.isfinite(z)).tolist():
            fine = Cell(
                leaf + place.DETAIL_LEVELS,
                int(np.floor((xs[i] - ox) / side)),
                int(np.floor((ys[i] - oy) / side)),
            )
            parents.setdefault(fine.ancestor(leaf), []).append(i)
            by_cell.setdefault(fine.ancestor(leaf) if far[i] else fine, []).append(i)
        if not by_cell:
            return {"groundcover": 0}
        for cell in sorted(parents):  # a fine tile needs its leaf tile: give it one tuft
            if cell not in by_cell:
                first = min(parents[cell], key=lambda i: (float(order[i]), i))
                fine = next(c for c in sorted(by_cell) if first in by_cell[c])
                by_cell[fine].remove(first)
                by_cell[cell] = [first]
        by_cell = {c: v for c, v in by_cell.items() if v}

        # The bundle: the models placed and the textures their materials name.
        all_tex = inst.texture_files(self._textures_dir(ctx))
        tex_names = sorted(
            {
                str(inst.MATERIALS[p.name]["texture"])
                for m in made.values()
                for p in m.parts
                if inst.MATERIALS.get(p.name, {}).get("texture")
            }
        )
        textures = inst.TextureSet(
            {n: all_tex.files[n] for n in tex_names},
            {n: all_tex.records[n] for n in tex_names if n in all_tex.records},
        )
        lib_rel = f"assets/{LIBRARY_ID}/{inst.LIBRARY_VERSION}/"
        lib = inst.write_library(
            [made[n] for n in used],
            ws.path / lib_rel,
            inst.LIBRARY_VERSION,
            textures,
            library_id=LIBRARY_ID,
        )
        digest = inst.library_digest(ws.path / lib_rel)

        seasonal = self._seasonal(ctx)
        # at a fixed leaf-off date a deciduous shrub shows its bare parts; never a tint
        bare = (
            # the library leaves ``evergreen`` out for a deciduous model
            {n for n in used if n in shrubs and not shrubs[n].get("evergreen")}
            if self._leaf_off(ctx)
            else set()
        )
        flowers = {n: p for n, p in inst.flower_profiles().items() if n in made}
        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        per_tile: list[int] = []
        tile_tris: list[int] = []
        thinned_tile = 0
        thinned_shrub_tile = 0
        companion: list[dict[str, Any]] = []
        licence = provenance.refs(
            provenance.role_ids(ctx.lock, "land_use"), provenance.role_ids(ctx.lock, "dem")
        )
        params = json.dumps(
            {k: spec[k] for k in sorted(spec) if k != "description"}, sort_keys=True
        )
        counts: dict[str, int] = {}

        def what_of(md: str) -> str:
            return "shrubs" if md in shrubs else "grass tufts"

        for cell in sorted(by_cell):
            idx = np.array(by_cell[cell], dtype=np.int64)
            sh = is_shrub[idx]
            keep = np.zeros(len(idx), dtype=bool)
            keep[~sh] = place.thin_tile(
                order[idx][~sh], tris[idx][~sh], cfg["max_per_tile"], cfg["max_triangles_per_tile"]
            )
            if scfg is not None:  # shrubs have their own budget in every tile
                keep[sh] = place.thin_tile(
                    order[idx][sh],
                    tris[idx][sh],
                    scfg["max_per_tile"],
                    scfg["max_triangles_per_tile"],
                )
                thinned_shrub_tile += int((~keep[sh]).sum())
            thinned_tile += int((~keep[~sh]).sum())
            idx = idx[keep]
            if not len(idx):
                continue
            # a fixed order: land class, model, then the tuft's own number
            idx = idx[np.lexsort((order[idx], model[idx], land[idx]))]
            patches = sorted({(str(land[i]), str(model[i])) for i in idx.tolist()})
            row_of = {p: k for k, p in enumerate(patches)}
            tile = grid.tile_id(cell)
            fids = [f"groundcover:{ld}:{md}:{tile}" for ld, md in patches]
            rows = [
                _row(fid, ld, md, heights[md], style.ref, what_of(md))
                for fid, (ld, md) in zip(fids, patches, strict=True)
            ]
            xyz = np.column_stack([xs[idx], ys[idx], z[idx]])
            pos = enu_to_gltf(nztm_to_enu(xyz, anchor, transformer))
            placements = []
            for k, i in enumerate(idx.tolist()):
                md = str(model[i])
                code = 0
                if seasonal and md in flowers:
                    jit = int(pick[i] * (2 * phenology.JITTER_DAYS + 1)) - phenology.JITTER_DAYS
                    code = phenology.code(flowers[md], jit)
                s = float(scale[i]) * unit[md]
                placements.append(
                    inst.Placement(
                        md,
                        (float(pos[k, 0]), float(pos[k, 1]), float(pos[k, 2])),
                        float(yaw[i]),
                        (s, s, s),
                        row_of[(str(land[i]), md)],
                        leaf_off=md in bare,
                        phenology=code,
                    )
                )
            uri = content_uri(cell)
            up = "../" * (len(Path(uri).parts) - 1)
            box, size = inst.instanced_glb(
                ws.path / uri, placements, rows, lib,
                library_uri=up + lib_rel, texture_set=textures, seasonal=seasonal,
                flowers=flowers if seasonal else None,
            )  # fmt: skip
            contents[cell] = TileContent(uri, box)
            sizes[uri] = size
            per_tile.append(len(idx))
            tile_tris.append(int(tris[idx].sum()))
            for fid, (ld, md) in zip(fids, patches, strict=True):
                sel = idx[(land[idx] == ld) & (model[idx] == md)]
                counts[f"{ld}/{md}"] = counts.get(f"{ld}/{md}", 0) + len(sel)
                companion.append(
                    {
                        **_row(fid, ld, md, heights[md], style.ref, what_of(md)),
                        "geometry": shapely.MultiPoint(
                            [(float(xs[i]), float(ys[i])) for i in sel.tolist()]
                        ),
                        "tile_ids": [tile],
                        "ground_elev_m": round(float(z[sel].min()), 2),
                        "base_elev_m": round(float(z[sel].min()), 2),
                        "vertical_datum": crs.region().vertical_crs,
                        "licence_refs": licence,
                        "algorithm_version": f"{self.name}@{self.algorithm_version}",
                        "reconstruction_params": params,
                        "style_seed": str(style.seed(fid)),
                        "style_choices": json.dumps(
                            {
                                "model": md,
                                "land": ld,
                                "tufts": len(sel),
                                **({"kind": "shrub"} if md in shrubs else {}),
                                "library": f"{inst.LIBRARY_ID}@{inst.LIBRARY_VERSION}",
                            },
                            sort_keys=True,
                        ),
                        "fallback_reason": "",
                    }
                )
        if not contents:
            return {"groundcover": 0}
        doc = layer_tileset(
            LAYERS["groundcover"], contents, grid, anchor, tiles_version(ctx.config)
        )
        write_json(ws.path / "tileset.json", doc)
        companion.sort(key=lambda r: str(r["feature_id"]))
        self._write_companion(ws.path / "_companion.parquet", companion)

        lib_bytes = sum(p.stat().st_size for p in (ws.path / lib_rel).iterdir())
        summary = {"groundcover": int(sum(per_tile)), "patches": len(companion)}
        qa = {
            "summary": summary,
            "placed_before_thinning": placed,
            "thinned": {"site": thinned_site, "tile": thinned_tile},
            "budgets": {
                k: cfg[k] for k in ("max_per_tile", "max_per_site", "max_triangles_per_tile")
            },
            "by_land_and_model": dict(sorted(counts.items())),
            "per_tile": {
                "tiles": len(per_tile),
                "leaf_tiles": sum(1 for c in contents if c.level == leaf),
                "tufts_max": max(per_tile),
                "tufts_p95": int(np.percentile(per_tile, 95)),
                "triangles_max": max(tile_tris),
                "triangles_p95": int(np.percentile(tile_tris, 95)),
            },
            "seasonal": seasonal,
            **(
                {
                    "shrubs": {
                        "placed_before_thinning": placed_shrubs,
                        "dropped_as_crowded": crowded,
                        "tufts_dropped_under_shrubs": under_shrubs,
                        "drawn": int(
                            sum(n for k, n in counts.items() if k.split("/")[1] in shrubs)
                        ),
                        "low_versions": int(
                            sum(n for k, n in counts.items() if k.split("/")[1] in lows.values())
                        ),
                        "thinned": {"site": thinned_shrubs, "tile": thinned_shrub_tile},
                        "leaf_off": sorted(bare),
                        "budgets": {
                            k: scfg[k]
                            for k in ("max_per_tile", "max_per_site", "max_triangles_per_tile")
                        },
                    }
                }
                if scfg is not None
                else {}
            ),
            "library": {
                "id": LIBRARY_ID,
                "version": inst.LIBRARY_VERSION,
                "sha256": digest,
                "mode": "bundle",
                "bytes": lib_bytes,
                "models": used,
            },
            # photo textures to credit with the product (CC BY, ADR 0088)
            "texture_credits": inst.texture_credits(textures),
            "glb_bytes_max": max(sizes.values()),
            "glb_bytes_total": sum(sizes.values()),
        }
        write_json(ws.path / "groundcover_qa.json", qa)
        log.info("groundcover done", **summary)
        layer_box = Box.union(c.box for c in contents.values())
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "groundcover_qa.json",
            # only when there are any: products with generated cards are unchanged
            **({"asset_credits": qa["texture_credits"]} if qa["texture_credits"] else {}),
            **summary,
        }

    @staticmethod
    def _water(
        feats: StageResult, aoi: BaseGeometry, channel_widths: Mapping[str, float]
    ) -> BaseGeometry:
        """Water as an area: the mapped polygons, and the mapped lines given a width."""
        if "water" not in feats.outputs:
            return shapely.Polygon()
        halo = aoi.buffer(30.0)
        parts = []
        for w in _rows(feats.dir / feats.outputs["water"]["file"]):
            g = w["geometry"]
            if not g.intersects(halo):
                continue
            g = shapely.clip_by_rect(g, *halo.bounds)
            if not g.geom_type.endswith("Polygon"):
                g = g.buffer(stream_half_m(w.get("class"), channel_widths))
            parts.append(g)
        return shapely.union_all(parts) if parts else shapely.Polygon()

    @staticmethod
    def _blocked(
        feats: StageResult,
        transport: list[dict[str, Any]],
        streets: BaseGeometry,
        water: BaseGeometry,
        aoi: BaseGeometry,
        clear_m: float,
        widths: Mapping[str, float],
        default_w: float,
    ) -> BaseGeometry:
        """Where no tuft stands: buildings, streets, every other road and path, and
        water, each with a margin."""
        halo = aoi.buffer(30.0)
        parts: list[BaseGeometry] = [streets.buffer(clear_m), water.buffer(clear_m)]
        for b in _rows(feats.dir / feats.outputs["buildings"]["file"]):
            if b["geometry"].intersects(halo):
                parts.append(b["geometry"].buffer(BUILDING_CLEAR_M))
        for t in transport:
            if t["geometry"].intersects(halo):
                half = road_half_m(t, widths, default_w)
                parts.append(
                    shapely.clip_by_rect(t["geometry"], *halo.bounds).buffer(half + clear_m)
                )
        return shapely.union_all(parts)

    @staticmethod
    def _zones(
        feats: StageResult,
        aoi: BaseGeometry,
        cfg: Mapping[str, Any],
        water: BaseGeometry,
        blocked: BaseGeometry,
    ) -> dict[str, BaseGeometry]:
        """For each key of ``by_land``, the ground its tufts may stand on, inside the AOI.
        The water edge comes first: land beside water is not also planted as its class."""
        wanted = set(cfg["by_land"]) | set((cfg["shrubs"] or {}).get("by_land", {}))
        zones: dict[str, BaseGeometry] = {}
        edge: BaseGeometry = shapely.Polygon()
        if place.WATER_EDGE in wanted and not water.is_empty:
            edge = shapely.intersection(water.buffer(cfg["water_edge_m"]), aoi)
            zones[place.WATER_EDGE] = shapely.difference(edge, blocked)
        if "land" in feats.outputs:
            by_class: dict[str, list[BaseGeometry]] = {}
            for r in _rows(feats.dir / feats.outputs["land"]["file"]):
                cls = str(r.get("class"))
                if cls in wanted and r["geometry"].intersects(aoi):
                    by_class.setdefault(cls, []).append(r["geometry"])
            for cls in sorted(by_class):
                z = shapely.intersection(shapely.union_all(by_class[cls]), aoi)
                zones[cls] = shapely.difference(z, shapely.union_all([blocked, edge]))
        return zones

    @staticmethod
    def _write_companion(path: Path, rows: list[dict[str, Any]]) -> None:
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs.horizontal_crs())
        table = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
        table = table.replace_schema_metadata({b"geo": geo_metadata(gdf)})
        pq.write_table(table, path, compression="zstd")
