"""Grass and tussock tufts on open ground (workstream H, ADR 0135).

- **Opt-in:** the layer exists only when the build's style has a ``groundcover``
  section, or when ``vegetation.species_from_land`` is on (ADR 0151). Without either
  this stage reads and writes nothing, and no other stage's fingerprint or output
  changes.
- **Which plants:** those the style names (``groundcover.tufts.by_land``). A style that
  names none, with the switch on, takes them from the land map and the plant mixes
  (:mod:`three_dgeo_tiles.groundcover.land`).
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
from three_dgeo_tiles.groundcover import land as land_mod
from three_dgeo_tiles.groundcover import place
from three_dgeo_tiles.groundcover.models import (
    check_models,
    generator_digest,
    other_generators_digest,
    tuft_entries,
    tuft_forms,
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
from three_dgeo_tiles.vegetation import flora, phenology, ranges
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import season as season_mod

log = get_logger(__name__)

SECTION = "groundcover"
#: The layer's own bundle of the tree library's tuft models.
LIBRARY_ID = "groundcover"
#: Kept clear around a building, and half the width cleared along a path.
BUILDING_CLEAR_M = 0.5
PATH_HALF_M = 1.2
#: Minor road classes that are drawn as carriageways, and so kept clear at their width.
MINOR_DRAWN = frozenset({"living_street", "service"})
#: Streams and drains mapped as lines: half the width taken as water.
STREAM_HALF_M = 1.0


def enabled(ctx: BuildContext) -> bool:
    """Whether the build's style asks for groundcover, or the land map does."""
    return SECTION in style_of(ctx).doc or land_mod.switch(ctx.config)


def from_land(ctx: BuildContext) -> bool:
    """Whether the plants come from the land map and the mixes (ADR 0151): the switch is
    on and the style names none of its own."""
    return land_mod.active(ctx.config, style_of(ctx).doc.get(SECTION))


def _rows(path: Path) -> list[dict[str, Any]]:
    return list(gpd.read_parquet(path).to_dict("records"))


def _row(
    fid: str, land: str, model: str, height: float, style_ref: str, mix: str = ""
) -> dict[str, Any]:
    """The property-table row of one tile's tufts of one land class and model. ``mix``:
    the plant mix that chose the model, when the land map did (ADR 0151)."""
    how = (
        f"rule: low plants placed in {land} land of the land map, from plant mix {mix} "
        f"(ADR 0151); generated model {model}"
        if mix
        else f"rule: grass tufts placed in {land} land (ADR 0135); generated model {model}"
    )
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
        "reconstruction_method": how,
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
    #: ADR 0151: the landcover stage's site record (the digests of its map and
    #: ecoregions), read only when the plants come from the land map. It joins the
    #: fingerprint only then, so a build with the switch off is as it was.
    optional_upstream_outputs: Mapping[str, str] = {"landcover": land_mod.SITE_OUTPUT}

    @staticmethod
    def side_tables_wanted(ctx: BuildContext) -> bool:
        return from_land(ctx)

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The placement code and the tuft library, only when the style asks."""
        if not enabled(ctx):
            return None
        tdir = self._textures_dir(ctx)
        by_map = from_land(ctx)
        named = {
            str(e["model"])
            for es in place.settings(style_of(ctx).doc.get(SECTION) or {})["by_land"].values()
            for e in es
        }
        more = other_generators_digest(None if by_map else named)
        return {
            "placement": place.PLACEMENT_VERSION,
            "library": inst.LIBRARY_ID,
            "library_version": inst.LIBRARY_VERSION,
            # the generated tufts and their cards: a change to their code rebuilds
            "generator": generator_digest(),
            "textures": (
                hashlib.sha256((tdir / "textures.json").read_bytes()).hexdigest()
                if tdir is not None
                else "generated"
            ),
            "seasonal": self._seasonal(ctx),
            # ADR 0151: the land route's rules and the mixes, only when it is taken
            **({"land": land_mod.LAND_VERSION, "mixes": land_mod.mixes_digest()} if by_map else {}),
            # the natural ranges that filter the mixes' low plants, on the same route
            **({"ranges": {"rule": ranges.RULE_VERSION, **ranges.digests()}} if by_map else {}),
            # tufts that are not grasses: only where the land route or the style uses them
            **({"generators_more": more} if more is not None else {}),
        }

    @staticmethod
    def _textures_dir(ctx: BuildContext) -> Path | None:
        """The photo textures the tree layer is drawn with (ADR 0088), so that a tuft
        looks the same here as in a tree inventory. None: the generated cards."""
        veg = ctx.config.get("vegetation") or {}
        cfg = veg.get("instancing") or {}
        if cfg.get("enabled"):
            return flora.source_dirs(cfg)[1]
        tdir = cfg.get("textures_dir")
        return Path(str(tdir)).expanduser() if tdir else None

    @staticmethod
    def _seasonal(ctx: BuildContext) -> bool:
        """Whether the product draws its seasons in the viewer (ADR 0092)."""
        cfg = style_of(ctx).section("tree").get("season")
        return season_mod.time_slider(cfg, ctx.lock, float(ctx.aoi.crs84.centroid.y))

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        style = style_of(ctx)
        if not enabled(ctx):
            return {}  # off: nothing is read or written
        spec = dict(style.doc.get(SECTION) or {})
        check_models(spec)
        cfg = place.settings(spec)
        entries = tuft_entries()
        by_map = from_land(ctx)
        mixes: dict[str, str] = {}
        unknown: dict[str, list[str]] = {}
        ranged: dict[str, dict[str, Any]] = {}
        parts: list[land_mod.Part] = []
        site = land_mod.open_site(upstream.get("landcover")) if by_map else None
        if by_map:
            if site is None or site.map_path is None:
                log.warning("groundcover: no land map, so no low plants")
                return {"groundcover": 0}
            sizes_of = {
                n: str(m.get("size") or "") for n, m in entries.items() if "variant_of" not in m
            }
            # One part for each ecoregion the site touches, each planted from its own
            # mixes, filtered by natural range.
            parts = land_mod.site_parts(site, ctx.aoi.nztm)
            areas = ranges.site_areas(ctx.aoi.crs84)
            lands = (*sorted(land_mod.COVER), place.WATER_EDGE)
            cfg["by_land"] = {}
            for part in parts:
                lookup = land_mod.mix_lookup_for(site, part.eco_id, part.biome)
                lows, ids = land_mod.site_lows(lookup, lands)
                for ld in sorted(lows):
                    f = land_mod.ranged(lows[ld], ld, part.biome, areas)
                    lows[ld] = dict(f.weights)
                    ranged[f"{ld}{part.suffix}"] = {
                        "row": f.row_route,
                        "routes": dict(sorted(f.routes.items())),
                        "dropped": sorted(f.dropped),
                        "no_climate": sorted(f.no_climate),
                    }
                chosen, missing = land_mod.by_land(lows, sizes_of)
                if place.WATER_EDGE in ids:
                    ids[land_mod.WATER_MARGIN] = ids[place.WATER_EDGE]
                paddock = land_mod.pasture(lows, sizes_of, part.biome)
                if paddock:  # grassland of unknown origin, in a grassland biome
                    chosen[land_mod.GRASS_UNKNOWN] = paddock
                    ids[land_mod.GRASS_UNKNOWN] = ids[land_mod.GRASSLAND]
                cfg["by_land"].update({f"{k}{part.suffix}": v for k, v in chosen.items()})
                unknown.update({f"{k}{part.suffix}": v for k, v in missing.items()})
                mixes.update({f"{k}{part.suffix}": v for k, v in ids.items()})
            # a model with a flowering form flowers by the default share, unless the
            # style sets one
            base = {e["model"] for es in cfg["by_land"].values() for e in es}
            cfg["flowering_share"] = {
                **{n: s for n, s in land_mod.FLOWERING.items() if n in base},
                **cfg["flowering_share"],
            }
            if not cfg["by_land"]:
                log.warning("groundcover: no plant mix with low plants for this site")
                return {"groundcover": 0}
        road = style.section("road")
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        variants = variants_of(entries)

        transport = list(
            apply_street_widths(
                gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]),
                street_widths(terr),
            ).to_dict("records")
        )
        widths, default_w = road["width_by_class"], float(road["default_width_m"])
        streets = street_surfaces(transport, widths, default_w, clip=aoi.buffer(30.0))
        water = self._water(feats, aoi)
        # Living streets and service roads are drawn at their width too, so their whole
        # carriageway is kept clear, not only a path's width along the centre line.
        drawn = shapely.union_all(
            [
                streets,
                street_surfaces(
                    transport, widths, default_w, clip=aoi.buffer(30.0), also=MINOR_DRAWN
                ),
            ]
        )
        blocked = self._blocked(feats, transport, drawn, water, aoi, cfg["clear_m"])
        if site is not None and site.map_path is not None:
            wanted = {land_mod.zone_class(k) for k in cfg["by_land"]}
            zones = land_mod.split_zones(
                land_mod.zones(
                    site.map_path, wanted, aoi, water, blocked, cfg["water_edge_m"],
                    sea=self._sea(feats, aoi), kept_short=self._kept_short(feats, aoi),
                    **self._planted_water(feats, aoi),
                ),
                parts,
            )  # fmt: skip
        else:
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
        # An understorey stands under trees: the map's forest cells also take in open
        # ground. Without a surface model (no LiDAR) the map is all there is.
        off_canopy: int | None = None
        if by_map and "dsm" in prep.outputs:
            before = sum(len(g) for g in groups)
            groups = [
                g.take(
                    land_mod.under_canopy(
                        g.x, g.y,
                        prep.dir / prep.outputs["dsm"]["file"],
                        prep.dir / prep.outputs["dem"]["file"],
                    )
                )
                if land_mod.base_land(g.land) == land_mod.FOREST
                else g
                for g in groups
            ]  # fmt: skip
            off_canopy = before - sum(len(g) for g in groups)
        placed = sum(len(g) for g in groups)
        if not placed:
            log.info("groundcover: no tufts in the AOI")
            return {"groundcover": 0}
        # Pasture (grassland of unknown origin) gives way: the other plants take the
        # site's limit first, and it takes what is left.
        stay = [g for g in groups if not land_mod.yields(g.land)]
        stay, thinned_site = place.thin_site(stay, cfg["max_per_site"])
        room = max(0, int(cfg["max_per_site"]) - sum(len(g) for g in stay))
        pasture, thinned_pasture = place.thin_site(
            [g for g in groups if land_mod.yields(g.land)], room
        )
        it_stay = iter(stay)
        it_pasture = iter(pasture)
        groups = [next(it_pasture) if land_mod.yields(g.land) else next(it_stay) for g in groups]

        # One flat table of tufts; a tuft takes its model's flowering variant by its own
        # number, never by a shared stream.
        # ``zone`` is the key a tuft was placed by (a land class, with its ecoregion at
        # a site of several); ``land`` is its land class, which names its feature.
        zone = np.concatenate([np.full(len(g), g.land) for g in groups])
        land = np.array([land_mod.base_land(k) for k in zone.tolist()])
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
        )
        xs = np.concatenate([g.x for g in groups])
        ys = np.concatenate([g.y for g in groups])
        yaw = np.concatenate([g.yaw for g in groups])
        scale = np.concatenate([g.scale for g in groups])
        order = np.concatenate([g.order for g in groups])
        pick = np.concatenate([g.pick for g in groups])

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
        forms = tuft_forms()
        unit = {n: forms[n].height_m / inst.REF_HEIGHT_M for n in used}
        heights = {n: round(float(m.bounds[1][1]) * unit[n], 2) for n, m in made.items()}
        tris = np.array([tri_of[n] for n in model.tolist()], dtype=np.int64)

        # A leaf tile holds its tall clumps and a thin share of the rest (seen from
        # further off); the others go to tiles DETAIL_LEVELS finer, loaded from near.
        is_tall = np.isin(model, sorted(tall | {variants[n] for n in tall if n in variants}))
        far = is_tall | (order < cfg["far_share"])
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
        flowers = {n: p for n, p in inst.flower_profiles().items() if n in made}
        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        per_tile: list[int] = []
        tile_tris: list[int] = []
        thinned_tile = 0
        companion: list[dict[str, Any]] = []
        licence = provenance.refs(
            *(
                [provenance.role_ids(ctx.lock, role) for role in land_mod.map_roles()]
                if by_map
                else [provenance.role_ids(ctx.lock, "land_use")]
            ),
            provenance.role_ids(ctx.lock, "dem"),
        )
        params = json.dumps(
            {k: spec[k] for k in sorted(spec) if k != "description"}, sort_keys=True
        )
        counts: dict[str, int] = {}
        for cell in sorted(by_cell):
            idx = np.array(by_cell[cell], dtype=np.int64)
            keep = place.thin_tile(
                order[idx], tris[idx], cfg["max_per_tile"], cfg["max_triangles_per_tile"]
            )
            thinned_tile += int((~keep).sum())
            idx = idx[keep]
            if not len(idx):
                continue
            # a fixed order: land class, model, then the tuft's own number
            idx = idx[np.lexsort((order[idx], model[idx], land[idx]))]
            patches = sorted({(str(land[i]), str(model[i])) for i in idx.tolist()})
            row_of = {p: k for k, p in enumerate(patches)}
            tile = grid.tile_id(cell)

            def mix_of(ld: str, md: str, idx: npt.NDArray[np.int64] = idx) -> str:
                """The plant mix of a patch: its zone's, or each one's where a tile
                holds the same plant from two ecoregions."""
                keys = set(zone[idx[(land[idx] == ld) & (model[idx] == md)]].tolist())
                return " + ".join(sorted({mixes[k] for k in keys if k in mixes}))

            fids = [f"groundcover:{ld}:{md}:{tile}" for ld, md in patches]
            rows = [
                _row(fid, ld, md, heights[md], style.ref, mix_of(ld, md))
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
                        **_row(fid, ld, md, heights[md], style.ref, mix_of(ld, md)),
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
                                "library": f"{inst.LIBRARY_ID}@{inst.LIBRARY_VERSION}",
                                **({"mix": mix_of(ld, md)} if mix_of(ld, md) else {}),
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
            "thinned": {
                "site": thinned_site,
                "tile": thinned_tile,
                # pasture that gave way at the site's limit, where there is pasture
                **({"pasture": thinned_pasture} if pasture else {}),
            },
            "budgets": {
                k: cfg[k] for k in ("max_per_tile", "max_per_site", "max_triangles_per_tile")
            },
            "by_land_and_model": dict(sorted(counts.items())),
            # ADR 0151: only when the land map chose the plants
            **(
                {
                    "from_land": {
                        "mixes": dict(sorted(mixes.items())),
                        # the site's parts by ecoregion (one, without an area, when it
                        # lies in one), and what the range filter did to each row
                        "ecoregions": [
                            {
                                "eco_id": p.eco_id,
                                "biome": p.biome,
                                **(
                                    {"area_m2": round(float(p.ground.area), 1)}
                                    if p.ground is not None
                                    else {}
                                ),
                            }
                            for p in parts
                        ],
                        "ranges": dict(sorted(ranged.items())),
                        "unknown_models": dict(sorted(unknown.items())),
                        "forest_off_canopy": off_canopy,
                        "zone_area_m2": {
                            k: round(float(g.area), 1) for k, g in sorted(zones.items())
                        },
                    }
                }
                if by_map
                else {}
            ),
            "per_tile": {
                "tiles": len(per_tile),
                "leaf_tiles": sum(1 for c in contents if c.level == leaf),
                "tufts_max": max(per_tile),
                "tufts_p95": int(np.percentile(per_tile, 95)),
                "triangles_max": max(tile_tris),
                "triangles_p95": int(np.percentile(tile_tris, 95)),
            },
            "seasonal": seasonal,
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
        # plants chosen by natural range credit the ranges' source (ADR 0151)
        credits = [
            *inst.texture_credits(textures),
            *([ranges.asset_credit()] if by_map else []),
        ]
        log.info("groundcover done", **summary)
        layer_box = Box.union(c.box for c in contents.values())
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "groundcover_qa.json",
            # only when there are any: products with generated cards are unchanged
            **({"asset_credits": credits} if credits else {}),
            **summary,
        }

    @staticmethod
    def _water(feats: StageResult, aoi: BaseGeometry) -> BaseGeometry:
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
            parts.append(g if g.geom_type.endswith("Polygon") else g.buffer(STREAM_HALF_M))
        return shapely.union_all(parts) if parts else shapely.Polygon()

    @staticmethod
    def _sea(feats: StageResult, aoi: BaseGeometry) -> BaseGeometry:
        """The mapped sea near the site: salt water areas, and those classed as ocean or
        sea. Empty where none is mapped within reach."""
        if "water" not in feats.outputs:
            return shapely.Polygon()
        halo = aoi.buffer(land_mod.SEA_REACH_M)
        parts = [
            w["geometry"]
            for w in _rows(feats.dir / feats.outputs["water"]["file"])
            if w["geometry"].geom_type.endswith("Polygon")
            and land_mod.is_sea(w)
            and w["geometry"].intersects(halo)
        ]
        return shapely.union_all(parts) if parts else shapely.Polygon()

    @staticmethod
    def _planted_water(feats: StageResult, aoi: BaseGeometry) -> dict[str, BaseGeometry]:
        """For the land route: the water with a planted edge (not the classes kept
        clear, nor the sea; a mapped line is given a width), and the water areas wide
        enough for a margin of shallow-water plants."""
        none = shapely.Polygon()
        if "water" not in feats.outputs:
            return {"edge_water": none, "wide_water": none}
        halo = aoi.buffer(30.0)
        beside, areas = [], []
        for w in _rows(feats.dir / feats.outputs["water"]["file"]):
            g = w["geometry"]
            if not land_mod.has_planted_edge(w) or not g.intersects(halo):
                continue
            g = shapely.clip_by_rect(g, *halo.bounds)
            if g.geom_type.endswith("Polygon"):
                beside.append(g)
                areas.append(g)
            else:
                beside.append(g.buffer(STREAM_HALF_M))
        return {
            "edge_water": shapely.union_all(beside) if beside else none,
            "wide_water": land_mod.wide_part(shapely.union_all(areas)) if areas else none,
        }

    @staticmethod
    def _kept_short(feats: StageResult, aoi: BaseGeometry) -> BaseGeometry:
        """Mapped land that is mown, grazed, cropped or built on: not planted by the
        land route."""
        if "land" not in feats.outputs:
            return shapely.Polygon()
        parts = [
            shapely.clip_by_rect(r["geometry"], *aoi.bounds)
            for r in _rows(feats.dir / feats.outputs["land"]["file"])
            if str(r.get("class")) in land_mod.KEPT_SHORT and r["geometry"].intersects(aoi)
        ]
        return shapely.union_all(parts) if parts else shapely.Polygon()

    @staticmethod
    def _blocked(
        feats: StageResult,
        transport: list[dict[str, Any]],
        streets: BaseGeometry,
        water: BaseGeometry,
        aoi: BaseGeometry,
        clear_m: float,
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
                parts.append(
                    shapely.clip_by_rect(t["geometry"], *halo.bounds).buffer(PATH_HALF_M + clear_m)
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
        wanted = set(cfg["by_land"])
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
