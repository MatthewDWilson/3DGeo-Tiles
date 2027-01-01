# SPDX-License-Identifier: AGPL-3.0-or-later
"""Furniture layer: lamps, poles, benches, bollards, bins and bus stops (ADR 0112).

Runs only when the style profile has a ``furniture`` section; without it the stage
writes nothing and the product has no furniture layer.

Mapped points (Overture ``base/infrastructure``, from OpenStreetMap) are placed where
they are mapped; lamps are also placed by rule along streets with none mapped
(``furniture.rules``). Each object is an instance of a model of the furniture library
(``furniture.models``), written through the tree-instancing code: one GLB per leaf cell,
the models stored once beside them.
"""

from __future__ import annotations

import json
from collections.abc import Mapping
from dataclasses import replace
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
from three_dgeo_tiles.barriers.on_decks import UNSURE_ABOVE_M, source_level
from three_dgeo_tiles.crs import enu_to_gltf, nztm_to_enu, vertical_transformer
from three_dgeo_tiles.features import overture as ov
from three_dgeo_tiles.features.stage import geo_metadata
from three_dgeo_tiles.furniture import cars, on_decks, rules, wires
from three_dgeo_tiles.furniture import models as fm
from three_dgeo_tiles.layout import (
    apply_street_widths,
    street_pieces,
    street_surfaces,
    street_widths,
)
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult, Workspace, style_of
from three_dgeo_tiles.surfaces import DemSampler, TerrainSampler
from three_dgeo_tiles.terrain import parking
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
from three_dgeo_tiles.transport.bridges import deck_lines, mark_crossings, measured_decks
from three_dgeo_tiles.transport.stage import (
    UNPAVED,
    TransportStage,
    skip_reason,
    style_config,
    terrain_meshes,
    width_for,
)
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import season as season_mod

log = get_logger(__name__)

SECTION = "furniture"
#: Transport classes whose surfaces a rule lamp must not stand on (driveways, yards).
SERVICE_CLASSES = frozenset({"service", "driveway", "unknown"})
#: A rule lamp keeps this far from a building.
BUILDING_CLEAR_M = 0.5


def _rows(path: Path) -> list[dict[str, Any]]:
    return list(gpd.read_parquet(path).to_dict("records"))


def enabled(ctx: BuildContext) -> bool:
    """Whether the build's style asks for furniture."""
    return SECTION in style_of(ctx).doc


def _seasonal(ctx: BuildContext) -> bool:
    """Whether the product has the viewer's season slider. Its season shader reads the
    phenology set on every instanced tile, and fails to compile on a tile without it, so
    furniture carries the set too, with code 0 (no seasons), as bark does (ADR 0092, update)."""
    cfg = style_of(ctx).section("tree").get("season")
    return season_mod.time_slider(cfg, ctx.lock, float(ctx.aoi.crs84.centroid.y))


def _method(item: rules.Item) -> str:
    """``reconstruction_method``: starts with ``mapped`` or ``rule`` (ADR 0112)."""
    if item.source == rules.MAPPED:
        return f"mapped: OSM {item.cls} point; generated model {item.model}"
    if item.cls == cars.CLASS:
        return f"rule: parked car in a car-park bay (ADR 0116); generated model {item.model}"
    return f"rule: lamp along a street with none mapped (ADR 0112); generated model {item.model}"


def _row(item: rules.Item, height_m: float, style_ref: str) -> dict[str, Any]:
    return {
        "feature_id": item.feature_id,
        "feature_type": "furniture",
        "name": "",
        "class": item.cls,
        "source_provider": "overture" if item.source == rules.MAPPED else "",
        "source_record_id": item.source_record_id,
        "height_m": height_m,
        "height_confidence": 0.3,
        "height_source": "default",  # the model's size, not a measurement
        "lod": "n/a",
        "reconstruction_method": _method(item),
        "synthetic_appearance": 1,
        "style_profile": style_ref,
    }


def _span_row(span: wires.Span, style_ref: str) -> dict[str, Any]:
    """The property-table row of the wires between two poles (ADR 0123)."""
    return {
        "feature_id": span.feature_id,
        "feature_type": "furniture",
        "name": "",
        "class": span.cls,
        "source_provider": "overture",
        "source_record_id": span.source_record_id,
        "height_m": wires.ATTACH_M,
        "height_confidence": 0.3,
        "height_source": "default",  # the pole model's height, not a measurement
        "lod": "n/a",
        "reconstruction_method": (
            f"mapped: OSM {span.cls} between two mapped poles; generated wires (ADR 0123)"
        ),
        "synthetic_appearance": 1,
        "style_profile": style_ref,
    }


class FurnitureStage:
    name = "furniture"
    writes_glb = True
    # 4: a short bridge from ground to ground stays out of the trees (ADR 0020)
    algorithm_version = "5"
    writes_tileset = True
    upstream: tuple[str, ...] = ("prepare", "features", "terrain")
    #: ADR 0134: the bays of the kerbside parking strips, where the transport stage
    #: drew any. Counted in the fingerprint by content, and only when it exists.
    optional_upstream_outputs: Mapping[str, str] = {"transport": "parking_bays"}
    lock_roles: tuple[str, ...] = ("infrastructure",)
    config_key = "furniture"
    style_sections: tuple[str, ...] = (SECTION, "road")

    def side_tables_wanted(self, ctx: BuildContext) -> bool:
        """Whether this build reads the kerbside bays: only with the style's
        ``furniture.parked_cars.kerbside`` (ADR 0134)."""
        if not enabled(ctx):
            return False
        cars_spec = style_of(ctx).section(SECTION).get("parked_cars") or {}
        return cars_spec.get("kerbside") is not None

    @staticmethod
    def _kerbside_bays(transport: StageResult | None) -> tuple[list[cars.Bay], dict[str, str]]:
        """The bays of the kerbside parking strips the transport stage drew (ADR 0134),
        and each bay's road (feature id); none where it drew no strips."""
        if transport is None or "parking_bays" not in transport.outputs:
            return [], {}
        import pyarrow.parquet as pq

        t = pq.read_table(transport.dir / transport.outputs["parking_bays"]["file"]).to_pydict()
        rects = shapely.from_wkb(t["geometry"])
        bays: list[cars.Bay] = [
            (str(key), rect, cars.KERBSIDE, (float(fx), float(fy)))
            for key, rect, fx, fy in zip(t["bay"], rects, t["facing_x"], t["facing_y"], strict=True)
        ]
        return bays, {str(k): str(r) for k, r in zip(t["bay"], t["road"], strict=True)}

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any] | None:
        """The model library, only when the style asks for furniture."""
        if not enabled(ctx):
            return None
        fp: dict[str, Any] = {"library": fm.LIBRARY_ID, "library_version": fm.LIBRARY_VERSION}
        if ctx.config["barriers"].get("bridges"):  # items on a bridge stand on its deck
            fp["on_decks"] = {
                "version": on_decks.ON_DECKS_VERSION,
                "rule": dict(ctx.config["barriers"]["bridges"]),
                "profile": dict(ctx.config["transport"]["bridges"]),
                "skip_subtypes": list(ctx.config["transport"]["skip_subtypes"]),
                "roofs": dict(ctx.config["buildings"].get("bridge_roof") or {}),
            }
        if style_of(ctx).section(SECTION).get("parked_cars") is not None:
            fp["parked_cars"] = cars.CARS_VERSION  # only with the key (ADR 0116)
        if style_of(ctx).section(SECTION).get("signs") is not None:
            fp["signs"] = rules.SIGNS_VERSION  # only with the key (ADR 0121)
        if style_of(ctx).section("road").get("footpath") is not None:
            fp["shelters"] = rules.SHELTERS_VERSION  # only with raised footpaths
        if style_of(ctx).section(SECTION).get("rule_lamps") is not None:
            fp["rule_lamps"] = rules.LAMPS_VERSION  # only with the key
        if style_of(ctx).section(SECTION).get("gates") is not None:
            fp["gates"] = rules.GATES_VERSION  # only with the key (ADR 0125)
        signals = style_of(ctx).section(SECTION).get("signals")
        if signals is not None:  # only with the key (ADR 0122)
            # the country map is library data: a change to it must rebuild
            fp["signals"] = {
                "version": rules.SIGNALS_VERSION,
                "model": fm.signal_model(
                    crs.region().country, signals.get("model"), crs.region().traffic_side
                ),
            }
        if style_of(ctx).section(SECTION).get("wires") is not None:
            fp["wires"] = wires.WIRES_VERSION  # only with the key (ADR 0123)
        if _seasonal(ctx):
            fp["seasonal"] = True  # the phenology set, only in season products (ADR 0092)
        return fp

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        style = style_of(ctx)
        if not enabled(ctx):
            return {}  # off: nothing is read or written
        spec = style.section(SECTION)
        road = style.section("road")
        seasonal = _seasonal(ctx)
        prep, feats, terr = upstream["prepare"], upstream["features"], upstream["terrain"]
        grid, aoi = ctx.grid, ctx.aoi.nztm
        halo = aoi.buffer(float(spec.get("margin_m", 30.0)))

        transport = list(
            apply_street_widths(
                gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"]),
                street_widths(terr),
            ).to_dict("records")
        )
        widths, default_w = road["width_by_class"], float(road["default_width_m"])
        lines = rules.street_lines(transport, widths, default_w, clip=halo)
        streets = street_surfaces(transport, widths, default_w, clip=halo)

        entry = ctx.entry_by_role("infrastructure", required=False)
        records = ov.read_records(ctx.asset_file(entry)) if entry is not None else []
        items = rules.mapped_items(records, spec, aoi, streets, [g for *_, g in lines])
        # A general model gives way to the one its country uses (ADR 0124).
        country = crs.region().country
        items = [replace(it, model=fm.country_model(it.model, country)) for it in items]
        obstacles: BaseGeometry | None = None
        path_spec = road.get("footpath")
        if path_spec and any(it.model in rules.LARGE_FOOTPRINTS for it in items):
            # a shelter stands wholly on or wholly off a raised footpath (ADR 0112)
            obstacles = self._obstacles(feats, transport, road, streets, halo)
            raised = rules.foot_surfaces(
                transport, widths, default_w, halo, path_spec["classes"], UNPAVED
            )
            items = rules.off_raised_paths(items, raised, obstacles)

        sign_spec = spec.get("signs")
        if sign_spec:  # ADR 0121
            taken = {it.feature_id for it in items}
            items += [
                it
                for it in rules.sign_items(
                    records, sign_spec, aoi, lines, crs.region().traffic_side, streets
                )
                if it.feature_id not in taken
            ]
        signal_spec = spec.get("signals")
        if signal_spec:  # ADR 0122
            taken = {it.feature_id for it in items}
            model = fm.signal_model(
                crs.region().country, signal_spec.get("model"), crs.region().traffic_side
            )
            items += [
                it
                for it in rules.signal_items(
                    records, signal_spec, aoi, lines, model, crs.region().traffic_side, streets
                )
                if it.feature_id not in taken
            ]
        gate_spec = spec.get("gates")
        if gate_spec:  # ADR 0125
            taken = {it.feature_id for it in items}
            ways = rules.way_lines(transport, clip=halo)
            items += [
                it
                for it in rules.gate_items(records, gate_spec, aoi, ways)
                if it.feature_id not in taken
            ]
        lamp_spec = spec.get("rule_lamps")
        if lamp_spec:
            lamps = [(it.x, it.y) for it in items if it.cls == "street_lamp"]
            # also the mapped lamps just outside, so the rule stops short of them
            lamps += [
                (float(r["geometry"].x), float(r["geometry"].y))
                for r in records
                if r.get("class") == "street_lamp"
                and r["geometry"].geom_type == "Point"
                and halo.contains(r["geometry"])
                and not aoi.contains(r["geometry"])
            ]
            items += rules.rule_lamps(
                lines, lamp_spec, aoi, lamps,
                obstacles or self._obstacles(feats, transport, road, streets, halo),
                rules.foot_surfaces(transport, widths, default_w, clip=halo),
            )  # fmt: skip
        car_kinds: dict[str, str] = {}
        car_spec = spec.get("parked_cars")
        if car_spec:  # ADR 0116
            all_bays = cars.bays(
                *self._car_parks(feats, halo, cars.bay_spec(car_spec)["obstacle_m"]),
                car_spec,
                car_spec.get("bays", "mapped") == "mapped_and_generated",
            )
            if car_spec.get("kerbside") is not None:  # ADR 0134
                kerb, road_of = self._kerbside_bays(upstream.get("transport"))
                names = {
                    str(t.get("feature_id")): t["name"]
                    for t in transport
                    if isinstance(t.get("name"), str) and t["name"]
                }
                all_bays += cars.kerbside_clear(
                    kerb,
                    road_of,
                    [
                        (fid, names.get(fid), g)
                        for fid, g in street_pieces(transport, widths, default_w, clip=halo)
                    ],
                    [(it.x, it.y) for it in items if it.cls == "bus_stop"],
                )
            placed, car_kinds = cars.parked_cars(all_bays, car_spec, aoi)
            if car_spec.get("kerbside") is not None:
                # a car in a kerbside bay belongs to the bay's street (it follows its deck)
                street_of = {f"furniture:rule:car:{k}": r.split("#")[0] for k, r in road_of.items()}
                placed = [replace(c, road_id=street_of.get(c.feature_id, "")) for c in placed]
            items += placed
        # Wires between the mapped poles that are placed (ADR 0123). A pole that carries
        # wires turns its cross-arm across the line.
        wire_spec = spec.get("wires")
        pole_of: list[int] = []
        span_list: list[wires.Span] = []
        tangents: dict[int, tuple[float, float]] = {}
        if wire_spec is not None:
            pole_of = [
                i for i, it in enumerate(items)
                if it.cls == "power_pole" and it.source == rules.MAPPED
            ]  # fmt: skip
            pole_xy = [(items[i].x, items[i].y) for i in pole_of]
            span_list = wires.spans(records, wire_spec, pole_xy, aoi)
            tangents = wires.pole_tangents(span_list, pole_xy)
            for j, facing in tangents.items():
                items[pole_of[j]] = replace(items[pole_of[j]], facing=facing)
        if not items:
            log.info("furniture: none in the AOI")
            return {"furniture": 0}

        # Each object stands on the rendered terrain (the DEM where there is none).
        leaf = grid.max_level
        terrain = TerrainSampler(terrain_meshes(terr.dir, leaf), grid.cell_size(leaf))
        dem = DemSampler(prep.dir / prep.outputs["dem"]["file"], aoi.bounds)
        xs = np.array([it.x for it in items])
        ys = np.array([it.y for it in items])
        z: npt.NDArray[np.float64] = np.asarray(terrain(xs, ys), dtype=np.float64)
        z = np.where(np.isfinite(z), z, np.asarray(dem(xs, ys), dtype=np.float64))

        def ground(x: Any, y: Any) -> npt.NDArray[np.float64]:
            g = np.asarray(terrain(x, y), dtype=np.float64)
            return np.where(np.isfinite(g), g, np.asarray(dem(x, y), dtype=np.float64))

        z, on_bridges = self._on_decks(ctx, prep, feats, transport, records, items, z, ground)

        library = {m.name: m for m in fm.all_models()}
        heights = {n: round(float(m.bounds[1][1]), 2) for n, m in library.items()}
        by_cell: dict[Cell, list[int]] = {}
        for i, it in enumerate(items):
            if it.model not in library:
                raise ValueError(f"furniture: the style names an unknown model {it.model!r}")
            if not np.isfinite(z[i]):
                continue  # no ground under it
            by_cell.setdefault(grid.cell_at(leaf, it.x, it.y), []).append(i)
        if not by_cell:
            return {"furniture": 0}
        # A span is written with its first pole's tile; both poles need ground.
        spans_of: dict[Cell, list[wires.Span]] = {}
        for sp in span_list:
            a, b = pole_of[sp.a], pole_of[sp.b]
            if np.isfinite(z[a]) and np.isfinite(z[b]):
                spans_of.setdefault(grid.cell_at(leaf, items[a].x, items[a].y), []).append(sp)
        pole_xy = [(items[i].x, items[i].y) for i in pole_of]
        pole_z = [float(z[i]) for i in pole_of]

        # The library is bundled in the layer: about 45 KB for every model.
        lib_rel = f"assets/{fm.LIBRARY_ID}/{fm.LIBRARY_VERSION}/"
        # Of the 30 car models (ADR 0116) only those that are placed.
        used = {it.model for it in items}
        bundle = [m for m in fm.all_models() if not m.name.startswith("car_") or m.name in used]
        lib = inst.write_library(
            bundle, ws.path / lib_rel, fm.LIBRARY_VERSION, library_id=fm.LIBRARY_ID
        )
        digest = inst.library_digest(ws.path / lib_rel)

        anchor = anchor_for(ctx)
        transformer = vertical_transformer()
        roughness = float(spec["roughness"])
        contents: dict[Cell, TileContent] = {}
        sizes: dict[str, int] = {}
        tile_of: dict[int, str] = {}
        span_tile: dict[str, str] = {}
        for cell in sorted(by_cell):
            idx = sorted(by_cell[cell], key=lambda i: items[i].feature_id)
            xyz = np.column_stack([xs[idx], ys[idx], z[idx]])
            pos = enu_to_gltf(nztm_to_enu(xyz, anchor, transformer))
            placements = [
                inst.Placement(
                    items[i].model,
                    (float(pos[k, 0]), float(pos[k, 1]), float(pos[k, 2])),
                    rules.yaw_towards(*items[i].facing),
                    (1.0, 1.0, 1.0),
                    k,
                )
                for k, i in enumerate(idx)
            ]
            rows = [_row(items[i], heights[items[i].model], style.ref) for i in idx]
            plain: list[inst.PlainMesh] = []
            cell_spans = spans_of.get(cell, [])
            if cell_spans and wire_spec is not None:
                parts = []
                for m, sp in enumerate(cell_spans):
                    cables = [
                        np.asarray(
                            enu_to_gltf(nztm_to_enu(ln, anchor, transformer)), dtype=np.float64
                        )
                        for ln in wires.centrelines(sp, pole_xy, pole_z, tangents, wire_spec)
                    ]
                    p3, n3, i3 = wires.tubes(cables, float(wire_spec.get("width_m", 0.04)))
                    parts.append((p3, n3, i3, np.full(len(p3), len(idx) + m, dtype=np.float32)))
                    rows.append(_span_row(sp, style.ref))
                    span_tile[sp.feature_id] = grid.tile_id(cell)
                offsets = np.cumsum([0] + [len(q[0]) for q in parts[:-1]])
                plain.append(
                    inst.PlainMesh(
                        "wires",
                        "wire",
                        np.concatenate([q[0] for q in parts]),
                        np.concatenate([q[1] for q in parts]),
                        np.concatenate(
                            [q[2] + np.uint32(o) for q, o in zip(parts, offsets, strict=True)]
                        ),
                        np.concatenate([q[3] for q in parts]),
                    )
                )
            uri = content_uri(cell)
            up = "../" * (len(Path(uri).parts) - 1)
            box, size = inst.instanced_glb(
                ws.path / uri, placements, rows, lib,
                library_uri=up + lib_rel, roughness=roughness, materials=fm.MATERIALS,
                plain=plain, seasonal=seasonal,
            )  # fmt: skip
            contents[cell] = TileContent(uri, box)
            sizes[uri] = size
            for i in idx:
                tile_of[i] = grid.tile_id(cell)
        doc = layer_tileset(LAYERS["furniture"], contents, grid, anchor, tiles_version(ctx.config))
        write_json(ws.path / "tileset.json", doc)

        dem_ids = provenance.role_ids(ctx.lock, "dem")
        licence = {
            rules.MAPPED: provenance.refs(entry.source_id if entry is not None else None, dem_ids),
            rules.RULE: provenance.refs(provenance.role_ids(ctx.lock, "transport"), dem_ids),
        }
        # a car's bay comes from the mapped car parks (infrastructure)
        licence[cars.CLASS] = licence[rules.MAPPED]
        params = json.dumps(
            {k: spec[k] for k in sorted(spec) if k != "description"}, sort_keys=True
        )
        companion = []
        for i in sorted(tile_of, key=lambda i: items[i].feature_id):
            it = items[i]
            companion.append(
                {
                    **_row(it, heights[it.model], style.ref),
                    "geometry": shapely.Point(it.x, it.y),
                    "tile_ids": [tile_of[i]],
                    "ground_elev_m": round(float(z[i]), 2),
                    "base_elev_m": round(float(z[i]), 2),
                    "vertical_datum": crs.region().vertical_crs,
                    "licence_refs": licence[cars.CLASS if it.cls == cars.CLASS else it.source],
                    "algorithm_version": f"{self.name}@{self.algorithm_version}",
                    "reconstruction_params": params,
                    "style_seed": str(style.seed(it.feature_id)),
                    "style_choices": json.dumps(
                        {
                            "model": it.model,
                            "source": it.source,
                            "road": it.road_id,
                            **({"bay": car_kinds[it.feature_id]} if it.cls == cars.CLASS else {}),
                            "library": f"{fm.LIBRARY_ID}@{fm.LIBRARY_VERSION}",
                        },
                        sort_keys=True,
                    ),
                    "fallback_reason": "",
                }
            )
        for sp in span_list:
            if sp.feature_id not in span_tile:
                continue
            a, b = pole_of[sp.a], pole_of[sp.b]
            companion.append(
                {
                    **_span_row(sp, style.ref),
                    "geometry": shapely.LineString(
                        [(items[a].x, items[a].y), (items[b].x, items[b].y)]
                    ),
                    "tile_ids": [span_tile[sp.feature_id]],
                    "ground_elev_m": round(float(min(z[a], z[b])), 2),
                    "base_elev_m": round(float(min(z[a], z[b])) + wires.ATTACH_M, 2),
                    "vertical_datum": crs.region().vertical_crs,
                    "licence_refs": licence[rules.MAPPED],
                    "algorithm_version": f"{self.name}@{self.algorithm_version}",
                    "reconstruction_params": params,
                    "style_seed": str(style.seed(sp.feature_id)),
                    "style_choices": json.dumps(
                        {"wires": len(wires.ARM_M), "span_m": round(sp.length_m, 1)},
                        sort_keys=True,
                    ),
                    "fallback_reason": "",
                }
            )
        companion.sort(key=lambda r: str(r["feature_id"]))
        self._write_companion(ws.path / "_companion.parquet", companion)

        counts: dict[str, int] = {}
        for it in (items[i] for i in tile_of):
            key = f"{it.source}/{it.model}"
            counts[key] = counts.get(key, 0) + 1
        summary = {
            "furniture": len(companion),
            "mapped": sum(1 for i in tile_of if items[i].source == rules.MAPPED),
            "rule": sum(1 for i in tile_of if items[i].source == rules.RULE),
        }
        if wire_spec is not None:
            summary["wire_spans"] = len(span_tile)
        lib_bytes = sum(p.stat().st_size for p in (ws.path / lib_rel).iterdir())
        qa = {
            "summary": summary,
            "by_source_and_model": dict(sorted(counts.items())),
            "infrastructure_source": entry.source_id if entry is not None else None,
            "on_bridges": on_bridges,
            "library": {
                "id": fm.LIBRARY_ID,
                "version": fm.LIBRARY_VERSION,
                "sha256": digest,
                "mode": "bundle",
                "bytes": lib_bytes,
            },
            "tiles": len(sizes),
            "glb_bytes_max": max(sizes.values()),
            "glb_bytes_total": sum(sizes.values()),
        }
        write_json(ws.path / "furniture_qa.json", qa)
        log.info("furniture done", **summary)
        layer_box = Box.union(c.box for c in contents.values())
        return {
            "tileset": "tileset.json",
            "box": [list(layer_box.min), list(layer_box.max)],
            "root_error": doc["root"]["geometricError"],
            "companion": "_companion.parquet",
            "qa": "furniture_qa.json",
            **summary,
        }

    @staticmethod
    def _on_decks(
        ctx: BuildContext,
        prep: StageResult,
        feats: StageResult,
        transport: list[dict[str, Any]],
        records: list[dict[str, Any]],
        items: list[rules.Item],
        z: npt.NDArray[np.float64],
        ground: Any,
    ) -> tuple[npt.NDArray[np.float64], dict[str, Any]]:
        """The items' heights with those on a bridge at its deck, and the QA entry: the
        items raised, and the mapped ones over a high deck whose source does not say that
        they stand on it (:mod:`~three_dgeo_tiles.furniture.on_decks`)."""
        cfg = ctx.config["barriers"].get("bridges")
        if not cfg:
            return z, {}
        margin, blend = float(cfg["margin_m"]), float(cfg["blend_m"])
        tcfg = style_config(ctx.config["transport"], style_of(ctx))
        marked = mark_crossings(transport, tcfg, TransportStage.footprints(feats))
        recs = [t for t in marked if skip_reason(t, tcfg) is None]
        widths, default_w = tcfg["width_by_class"], float(tcfg["default_width_m"])
        by_id = {str(r["feature_id"]): r for r in recs}
        # 1: the streets of the items that belong to one, where they have a bridge part
        parts = {
            rid: deck_lines([by_id[rid]], widths, default_w)
            for rid in sorted({it.road_id for it in items if it.road_id in by_id})
        }
        parts = {rid: lines for rid, lines in parts.items() if lines}
        # 2: the mapped items without a street, over a deck
        rec_of = {str(r["id"]): r for r in records}
        free = [i for i, it in enumerate(items) if it.source == rules.MAPPED and not it.road_id]
        xs = np.array([items[i].x for i in free], dtype=np.float64)
        ys = np.array([items[i].y for i in free], dtype=np.float64)
        over = on_decks.over_decks(xs, ys, deck_lines(recs, widths, default_w), margin)
        levels: dict[str, int] = {}
        unsure: list[dict[str, Any]] = []
        low = [i for i, o in zip(free, over, strict=True) if o]
        for i in low:
            levels[items[i].feature_id] = source_level(rec_of.get(items[i].source_record_id, {}))
        low = [i for i in low if levels[items[i].feature_id] < 1]
        if low:
            lx, ly = np.array([items[i].x for i in low]), np.array([items[i].y for i in low])
            dsm, dem = TransportStage.samplers(list(shapely.points(lx, ly)), prep)
            above = np.asarray(dsm(lx, ly) - dem(lx, ly), dtype=np.float64)
            unsure = [
                {
                    "feature_id": items[i].feature_id,
                    "class": items[i].cls,
                    "surface_above_ground_m": round(float(a), 1),
                }
                for i, a in zip(low, above, strict=True)
                if np.isfinite(a) and a > UNSURE_ABOVE_M
            ]
        unsure.sort(key=lambda u: str(u["feature_id"]))
        on = [it for it in items if levels.get(it.feature_id, 0) >= 1]
        if not parts and not on:
            return z, {"items": [], "left_on_the_ground": unsure}
        # the decks under these items, and the ones beside them (heights under a roof)
        zone = shapely.STRtree(
            [by_id[rid]["geometry"] for rid in parts] + [shapely.Point(it.x, it.y) for it in on]
        )
        near = [r for r in recs if len(zone.query(r["geometry"], "dwithin", distance=30.0))]
        near.sort(key=lambda r: str(r["feature_id"]))
        roofs = TransportStage.open_roofs(ctx, feats, gpd.GeoDataFrame(recs), tcfg)
        dsm, dem = TransportStage.samplers([r["geometry"] for r in near], prep)
        decks = measured_decks(near, lambda r: width_for(r, tcfg), roofs, dsm, dem, tcfg["bridges"])
        streets = {
            rid: (by_id[rid]["geometry"], on_decks.decks_of(decks, lines))
            for rid, lines in parts.items()
        }
        z, raised = on_decks.lift(items, z, levels, streets, decks, ground, margin, blend)
        return z, {"items": raised, "left_on_the_ground": unsure}

    @staticmethod
    def _car_parks(
        feats: StageResult, halo: BaseGeometry, clear_m: float
    ) -> tuple[list[cars.Lot], BaseGeometry]:
        """The paved car parks and mapped spaces near the AOI, and the buildings that
        generated bays keep clear of: what the ground texture's bay lines use."""
        if "land" not in feats.outputs:
            return [], shapely.Polygon()
        lots: list[cars.Lot] = [
            (
                str(r["feature_id"]),
                r["geometry"],
                str(r["class"]),
                parking.large_vehicle(r.get("source_properties")),
            )
            for r in _rows(feats.dir / feats.outputs["land"]["file"])
            if r.get("class") in parking.PAVED_CLASSES and r["geometry"].intersects(halo)
        ]
        near = [
            b["geometry"].buffer(clear_m)
            for b in _rows(feats.dir / feats.outputs["buildings"]["file"])
            if b["geometry"].intersects(halo)
        ]
        return lots, shapely.union_all(near) if near else shapely.Polygon()

    @staticmethod
    def _obstacles(
        feats: StageResult,
        transport: list[dict[str, Any]],
        road: Mapping[str, Any],
        streets: BaseGeometry,
        halo: BaseGeometry,
    ) -> BaseGeometry:
        """Where a rule lamp may not stand: carriageways, driveways and yards,
        buildings and water."""
        parts: list[BaseGeometry] = [streets]
        for b in _rows(feats.dir / feats.outputs["buildings"]["file"]):
            if b["geometry"].intersects(halo):
                parts.append(b["geometry"].buffer(BUILDING_CLEAR_M))
        for t in transport:
            if t.get("class") in SERVICE_CLASSES and t["geometry"].intersects(halo):
                w = float(road["width_by_class"].get(t.get("class"), road["default_width_m"]))
                parts.append(t["geometry"].buffer(w / 2))
        if "water" in feats.outputs:
            parts += [
                w["geometry"]
                for w in _rows(feats.dir / feats.outputs["water"]["file"])
                if w["geometry"].intersects(halo)
            ]
        return shapely.union_all([shapely.clip_by_rect(g, *halo.bounds) for g in parts])

    @staticmethod
    def _write_companion(path: Path, rows: list[dict[str, Any]]) -> None:
        gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=crs.horizontal_crs())
        table = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
        table = table.replace_schema_metadata({b"geo": geo_metadata(gdf)})
        pq.write_table(table, path, compression="zstd")
