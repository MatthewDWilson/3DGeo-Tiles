# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``features`` stage (plan §6.3): canonical GeoParquet per class from Overture.

Reproject to the region's horizontal CRS (``crs.horizontal_crs()``), keep features
intersecting the AOI + halo, repair with ``shapely.make_valid`` keeping the parts of
the class's geometry kind, drop buildings under ``min_building_area_m2``, and write
``buildings``, ``transport`` and ``water`` GeoParquet sorted by ``feature_id`` (§5.5),
``land`` polygons when the lock has land roles (ADR 0033), plus ``drops.json``. Sites
that opt in (``worldcover_water``) also get water and wet banks from ESA WorldCover
(:mod:`three_dgeo_tiles.features.worldcover`; ADR 0097 amendment).
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping
from dataclasses import dataclass, field
from typing import Any

import geopandas as gpd
import shapely
import shapely.ops
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, provenance
from three_dgeo_tiles.features import osm
from three_dgeo_tiles.features import overture as ov
from three_dgeo_tiles.features import worldcover as wc
from three_dgeo_tiles.features.schema import SCHEMAS, arrow_schema, check_file
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageResult,
    Workspace,
    _lock_inputs,
    atomic_output,
)

log = get_logger(__name__)

POLY = ("Polygon",)
LINE = ("LineString",)


def keep_parts(geom: BaseGeometry, kinds: tuple[str, ...]) -> tuple[BaseGeometry | None, bool]:
    """``make_valid`` and keep only parts of ``kinds``. Returns (geometry, repaired)."""
    repaired = not geom.is_valid
    g = shapely.make_valid(geom) if repaired else geom
    parts: list[BaseGeometry] = []
    stack = [g]
    while stack:
        cur = stack.pop()
        if cur.geom_type in kinds:
            if not cur.is_empty:
                parts.append(cur)
        elif hasattr(cur, "geoms"):
            stack.extend(cur.geoms)
    if not parts:
        return None, repaired
    if len(parts) == 1:
        return parts[0], repaired
    if kinds == POLY:
        return shapely.MultiPolygon(parts), True
    return shapely.MultiLineString(parts), True


def _common(
    rec: dict[str, Any], prefix: str, ftype: str, release: str, source_id: str = ""
) -> dict[str, Any]:
    return {
        "feature_id": f"{prefix}:overture:{rec['id']}",
        "feature_type": ftype,
        "name": ov.primary_name(rec),
        "class": rec.get("class"),
        "subtype": rec.get("subtype"),
        "source_provider": "overture",
        "source_dataset": ov.primary_dataset(rec),
        "source_record_id": rec["id"],
        "source_release": release,
        "source_properties": ov.source_properties(rec),
        "licence_refs": provenance.refs(source_id),  # the record's own licence: source_properties
    }


def map_building(rec: dict[str, Any], release: str, source_id: str = "") -> dict[str, Any]:
    return {
        **_common(rec, "bldg", "building", release, source_id),
        "height_m": rec.get("height"),
        "min_height_m": rec.get("min_height"),
        "num_floors": rec.get("num_floors"),
        "roof_shape": rec.get("roof_shape"),
        "roof_height_m": rec.get("roof_height"),
        "has_parts": rec.get("has_parts"),
        "is_underground": rec.get("is_underground"),
    }


def segment_flags(rec: Mapping[str, Any]) -> list[Any]:
    """Flag rules of a segment: Overture keeps rail flags (``is_tunnel``, ``is_bridge``)
    in ``rail_flags``, road flags in ``road_flags`` (review on #22: the City Rail Link
    tunnel lost its ``is_tunnel`` and was draped on the surface)."""
    return [*(rec.get("road_flags") or []), *(rec.get("rail_flags") or [])]


def map_segment(rec: dict[str, Any], release: str, source_id: str = "") -> dict[str, Any]:
    fl = ov.flags(segment_flags(rec))
    level = ov.first_value(rec.get("level_rules"))
    return {
        **_common(
            rec,
            "rail" if rec.get("subtype") == "rail" else "road",
            rec.get("subtype") or "road",
            release,
            source_id,
        ),
        "subclass": rec.get("subclass"),
        "road_surface": ov.first_value(rec.get("road_surface")),
        "width_m": ov.first_value(rec.get("width_rules")),
        "is_bridge": "is_bridge" in fl,
        "is_tunnel": "is_tunnel" in fl,
        "level": level,
        "linear_ranges": json.dumps(
            ov.linear_ranges(rec.get("level_rules"), segment_flags(rec)),
            sort_keys=True,
            separators=(",", ":"),
        ),
    }


@dataclass
class RouteCount:
    """What the route flags did to the roads, paths and railways of an area."""

    #: (feature type, flag) -> [segments touched, metres left out]
    left_out: dict[tuple[str, str], list[float]] = field(default_factory=dict)
    #: Disused railways: drawn (the track is usually still there), and counted.
    disused: list[float] = field(default_factory=lambda: [0, 0.0])
    #: Segments flagged in the middle, kept whole: [segments, flagged metres drawn].
    kept_mid_flag: list[float] = field(default_factory=lambda: [0, 0.0])

    def summary(self, flags: list[str]) -> dict[str, Any]:
        return {
            "left_out_flags": flags,
            "left_out": {
                f"{t}/{f}": {"segments": int(n), "length_m": round(m, 1)}
                for (t, f), (n, m) in sorted(self.left_out.items())
            },
            "kept_mid_flag": {
                "segments": int(self.kept_mid_flag[0]),
                "length_m": round(self.kept_mid_flag[1], 1),
            },
            "disused_rail_drawn": {
                "segments": int(self.disused[0]),
                "length_m": round(self.disused[1], 1),
            },
        }


def route_rows(
    row: dict[str, Any], geom: BaseGeometry, leave_out: frozenset[str], count: RouteCount
) -> list[dict[str, Any]]:
    """The transport rows of one mapped segment once the stretches carrying a flag of
    ``leave_out`` are taken out (abandoned, not built yet, indoors): none, the row
    itself, or one row for each stretch that stays.

    Overture puts a flag on a fraction of a segment, so a road that is under
    construction at one end keeps its built part, under the same ``feature_id`` and
    with the ``linear_ranges`` of that part. A segment flagged in the middle would need
    two rows, and so a new form of ``feature_id`` (plan §5.5): it is kept whole and
    counted (``kept_mid_flag``). A geometry that cannot be measured along (a repaired
    multi-line) is left out only when every range is flagged."""
    ranges = json.loads(row["linear_ranges"])
    spans, gone = ov.kept_spans(ranges, leave_out)
    kind = str(row["feature_type"])
    if gone and spans and geom.geom_type != "LineString":
        spans, gone = [(0.0, 1.0, ranges)], {}
    if len(spans) > 1:  # flagged in the middle: kept whole, and counted
        count.kept_mid_flag[0] += 1
        count.kept_mid_flag[1] += sum(gone.values()) * geom.length
        spans, gone = [(0.0, 1.0, ranges)], {}
    for flag, share in gone.items():
        n = count.left_out.setdefault((kind, flag), [0, 0.0])
        n[0] += 1
        n[1] += share * geom.length
    if kind == "rail":
        share = sum(
            (b - a) * (float(r["to"]) - float(r["from"]))
            for a, b, rs in spans
            for r in rs
            if "is_disused" in r["flags"]
        )
        if share > 0:
            count.disused[0] += 1
            count.disused[1] += share * geom.length
    if not gone:
        return [{**row, "geometry": geom, "length_m": geom.length}]
    out = []
    for a, b, rs in spans:
        part = shapely.ops.substring(geom, a, b, normalized=True)
        if part.geom_type != "LineString" or part.length <= 0:
            continue
        fl = {f for r in rs for f in r["flags"]}
        out.append(
            {
                **row,
                "is_bridge": "is_bridge" in fl,
                "is_tunnel": "is_tunnel" in fl,
                "linear_ranges": json.dumps(rs, sort_keys=True, separators=(",", ":")),
                "geometry": part,
                "length_m": part.length,
            }
        )
    return out


def map_water(rec: dict[str, Any], release: str, source_id: str = "") -> dict[str, Any]:
    return {
        **_common(rec, "water", "water", release, source_id),
        "is_intermittent": rec.get("is_intermittent"),
        "is_salt": rec.get("is_salt"),
    }


def map_land(rec: dict[str, Any], release: str, source_id: str = "") -> dict[str, Any]:
    return _common(rec, "land", "land", release, source_id)


CLASSES: dict[str, tuple[str, Callable[[dict[str, Any], str, str], dict[str, Any]]]] = {
    "buildings": ("buildings", map_building),
    "transport": ("transport", map_segment),
    "water": ("water", map_water),
}
#: Optional polygon sources merged into ``land.parquet`` (ADR 0033): role -> type.
LAND_ROLES = {"land_use": "land_use", "land_cover": "land", "infrastructure": "infrastructure"}
#: Infrastructure classes kept as ground (issue #31: car parks); the rest (bus stops,
#: towers, bridges, ...) is not ground cover.
PARKING_CLASSES = frozenset({"parking", "parking_space"})
#: OSM ``parking=*`` values that are not ground-level car parks.
OFF_GROUND_PARKING = frozenset(
    {"multi-storey", "underground", "rooftop", "carports", "garage_boxes"}
)
#: Car-park surfaces drawn as gravel rather than asphalt.
UNPAVED_SURFACES = frozenset(
    {"gravel", "unpaved", "dirt", "grass", "ground", "fine_gravel", "compacted", "grass_paver"}
)


def parking_class(rec: Mapping[str, Any]) -> str | None:
    """The land class of an Overture infrastructure record, or None to skip it:
    ``parking`` / ``parking_space`` at ground level (``parking_unpaved`` on loose
    surfaces); multi-storey, underground and rooftop car parks are left out."""
    cls = rec.get("class")
    if cls not in PARKING_CLASSES:
        return None
    level = rec.get("level")
    if level is not None and not (isinstance(level, float) and math.isnan(level)) and level != 0:
        return None
    tags = rec.get("source_tags") or {}
    if isinstance(tags, list | tuple):
        tags = dict(tags)
    if tags.get("parking") in OFF_GROUND_PARKING or tags.get("location") == "underground":
        return None
    if rec.get("height") and float(rec["height"]) > 3.0:
        return None  # a parking building
    if str(rec.get("surface") or "") in UNPAVED_SURFACES:
        return "parking_unpaved" if cls == "parking" else None
    return str(cls)


class FeaturesStage:
    name = "features"
    # 2: transport ``linear_ranges`` (M10 bridges); 3: ``rail:`` IDs (ADR 0024);
    # 4: optional ``land`` polygons (ADR 0033); 5: car parks from base/infrastructure
    # (issue #31); 6: rail tunnels and bridges from Overture ``rail_flags`` (#22)
    # 7: licence_refs are lock source IDs (provenance, #62)
    algorithm_version = "8"  # 8: abandoned, unbuilt and indoor routes are left out
    upstream: tuple[str, ...] = ()
    # ``osm_tags`` (ADR 0131) and ``osm_boundaries`` (ADR 0142) are optional: a lock
    # without them leaves the fingerprint as it was, and the stage writes no side table.
    lock_roles: tuple[str, ...] = (
        "buildings", "transport", "water", *LAND_ROLES, "osm_tags", "osm_boundaries",
    )  # fmt: skip
    config_key = "features"

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any]:
        """The WorldCover water rule's version and WorldCover's lock entry (ADR 0097
        amendment), only where the site opts in (``worldcover_water``), so other products
        keep their fingerprints."""
        if wc.settings(ctx.config["features"].get("worldcover_water")) is None:
            return {}
        return {
            "worldcover_water": wc.VERSION,
            "land_cover_grid": _lock_inputs(ctx, ("land_cover_grid",)),
        }

    @staticmethod
    def _land(
        ctx: BuildContext,
        halo: BaseGeometry,
        drops: list[dict[str, Any]],
        extra: list[dict[str, Any]] | None = None,
    ) -> gpd.GeoDataFrame | None:
        rows = _land_rows(ctx, halo, drops)
        if extra:  # wet banks (ADR 0097 amendment)
            rows = sorted([*(rows or []), *extra], key=lambda r: r["feature_id"])
        if rows is None:
            return None
        cols = [c for c in SCHEMAS["land"] if c != "geometry"]
        return gpd.GeoDataFrame(
            {c: [r.get(c) for r in rows] for c in cols},
            geometry=[r["geometry"] for r in rows],
            crs=crs.horizontal_crs(),
        )

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = ctx.config["features"]
        halo = ctx.aoi.halo(ctx.halo_m)
        shapely.prepare(halo)
        out: dict[str, Any] = {}
        drops: list[dict[str, Any]] = []
        props: dict[str, list[str | None]] = {}  # for the OpenStreetMap join counts
        wcw = _worldcover(ctx, cfg, halo)
        leave_out = frozenset(cfg.get("leave_out_route_flags", ov.LEAVE_OUT_FLAGS))
        routes = RouteCount()
        for kind, (role, mapper) in CLASSES.items():
            entry = ctx.entry_by_role(role)
            assert entry is not None
            release = str(entry.version.get("release", ""))
            rows = []
            for rec in ov.read_records(ctx.asset_file(entry)):
                if not halo.intersects(rec["geometry"]):
                    continue
                row = mapper(rec, release, entry.source_id)
                geom = rec["geometry"]
                if kind == "water":
                    kinds = POLY if geom.geom_type.endswith("Polygon") else LINE
                else:
                    kinds = POLY if kind == "buildings" else LINE
                fixed, repaired = keep_parts(geom, kinds)
                if fixed is None:
                    drops.append({"feature_id": row["feature_id"], "reason": "empty after repair"})
                    continue
                if kind == "buildings" and fixed.area < cfg["min_building_area_m2"]:
                    drops.append(
                        {"feature_id": row["feature_id"], "reason": "area below minimum",
                         "area_m2": round(fixed.area, 3)}
                    )  # fmt: skip
                    continue
                row["repaired"] = repaired
                if kind == "transport":
                    pieces = route_rows(row, fixed, leave_out, routes)
                    if not pieces:
                        drops.append({"feature_id": row["feature_id"], "reason": "route flag"})
                    rows += pieces
                    continue
                if kind == "buildings":
                    row["area_m2"] = fixed.area
                else:
                    poly = kinds == POLY
                    row["geometry_kind"] = "polygon" if poly else "line"
                    row["area_m2"] = fixed.area if poly else None
                    row["length_m"] = None if poly else fixed.length
                row["geometry"] = fixed
                rows.append(row)
            if kind == "water" and wcw is not None:
                lakes, nums, extensions = wc.apply_water(
                    wcw["water"], rows, halo, wcw["p"], wcw["source_id"], wcw["release"]
                )
                rows += lakes
                if extensions:  # the terrain lowers these to the body's bed
                    dest = ws.path / "water_extensions.parquet"
                    with atomic_output(dest) as tmp:
                        _write(_extensions_table(extensions), tmp)
                    out["water_extensions"] = {"file": dest.name, "count": len(extensions)}
                wcw["final_water"] = [
                    shapely.intersection(r["geometry"], halo.buffer(wcw["p"]["wet_bank_m"]))
                    for r in rows
                    if r.get("geometry_kind") == "polygon"
                ]
                out["worldcover_water"] = nums
            rows.sort(key=lambda r: r["feature_id"])
            props[kind] = [r.get("source_properties") for r in rows]
            cols = [c for c in SCHEMAS[kind] if c != "geometry"]
            gdf = gpd.GeoDataFrame(
                {c: [r.get(c) for r in rows] for c in cols},
                geometry=[r["geometry"] for r in rows],
                crs=crs.horizontal_crs(),
            )
            table = _to_arrow(gdf, kind)
            dest = ws.path / f"{kind}.parquet"
            with atomic_output(dest) as tmp:
                _write(table, tmp)
            check_file(kind, str(dest))
            out[kind] = {"file": dest.name, "count": len(rows), "release": release}
            if kind == "transport":
                out["route_flags"] = routes.summary(sorted(leave_out))
                log.info("route flags", **out["route_flags"])
        extra_land: list[dict[str, Any]] = []
        if wcw is not None:
            parts = wc.wet_bank(
                wcw.get("final_water", []), wcw["grid"], wcw["transform"], halo, wcw["p"]
            )
            extra_land = wc.wet_bank_rows(parts, wcw["source_id"], wcw["release"])
            out["worldcover_water"] = {
                **out.get("worldcover_water", {}),
                "wet_bank_parts": len(parts),
                "wet_bank_area_m2": round(sum(g.area for g in parts), 1),
            }
            log.info("worldcover water", **out["worldcover_water"])
        land = self._land(ctx, halo, drops, extra_land)
        if land is not None:
            dest = ws.path / "land.parquet"
            with atomic_output(dest) as tmp:
                _write(_to_arrow(land, "land"), tmp)
            check_file("land", str(dest))
            out["land"] = {"file": dest.name, "count": len(land)}
        out.update(_osm_tables(ctx, ws, props))
        out.update(_boundary_table(ctx, ws))
        drops.sort(key=lambda d: d["feature_id"])
        (ws.path / "drops.json").write_text(json.dumps(drops, indent=1) + "\n", encoding="utf-8")
        out["drops"] = {"file": "drops.json", "count": len(drops)}
        return out


def _boundary_table(ctx: BuildContext, ws: Workspace) -> dict[str, Any]:
    """``osm_boundaries.parquet`` (ADR 0142), where the lock has the ``osm_boundaries``
    source: the pieces of the area by country, subdivision and region code. Nothing is
    written, and nothing returned, without the source."""
    from three_dgeo_tiles.sources import overpass

    entry = ctx.entry_by_role("osm_boundaries", required=False)
    if entry is None:
        return {}
    files = {a.id: ctx.asset_file(entry, i) for i, a in enumerate(entry.assets)}
    rows = osm.boundary_rows(
        overpass.read(files["boundaries"]),
        overpass.read(files["cells"]),
        entry.query["bbox_crs84"],
    )
    for r in rows:
        r["geometry"] = ov.to_nztm(r["geometry"])
    table = osm.boundaries_table(rows, crs.horizontal_crs())
    dest = ws.path / "osm_boundaries.parquet"
    with atomic_output(dest) as tmp:
        _write(table, tmp)
    info = {
        "file": dest.name,
        "count": table.num_rows,
        "date": str(entry.query.get("date", "")),
        "codes": [
            [r[k] for k in ("iso3166_1", "iso3166_2", "iso3166_2_local", "gss")] for r in rows
        ],
        "cells_left_out": int(entry.query.get("cells_left_out", 0)),
    }
    log.info("osm boundaries", **info)
    return {"osm_boundaries": info}


def _osm_tables(
    ctx: BuildContext, ws: Workspace, props: Mapping[str, list[str | None]]
) -> dict[str, Any]:
    """The OpenStreetMap side tables (ADR 0131), where the lock has the ``osm_tags``
    source: ``osm_tags.parquet`` (road tags by way id) and ``osm_areas.parquet``
    (landmark areas with outlines, ADR 0133), with how the Overture records join to
    them. Nothing is written, and nothing returned, without the source."""
    from three_dgeo_tiles.sources import overpass

    entry = ctx.entry_by_role("osm_tags", required=False)
    if entry is None:
        return {}
    files = {a.id: ctx.asset_file(entry, i) for i, a in enumerate(entry.assets)}
    roads = overpass.read(files["roads"])
    areas, left_out = osm.area_rows(overpass.read(files["areas"]))
    for r in areas:
        r["geometry"] = ov.to_nztm(r["geometry"])
    date = str(entry.query.get("date", ""))
    out: dict[str, Any] = {}
    tables = (
        ("osm_tags", osm.tags_table(roads)),
        ("osm_areas", osm.areas_table(areas, crs.horizontal_crs())),
    )
    for name, table in tables:
        dest = ws.path / f"{name}.parquet"
        with atomic_output(dest) as tmp:
            _write(table, tmp)
        out[name] = {"file": dest.name, "count": table.num_rows, "date": date}
    road_versions = {("w", int(e["id"])): int(e["version"]) for e in roads if e["type"] == "w"}
    area_versions = {(r["osm_type"], r["osm_id"]): r["osm_version"] for r in areas}
    out["osm_tags"]["join"] = osm.join_stats(props.get("transport", []), road_versions, "w")
    out["osm_areas"]["join"] = osm.join_stats(props.get("buildings", []), area_versions)
    out["osm_areas"]["left_out"] = left_out
    log.info("osm tags", roads=out["osm_tags"], areas=out["osm_areas"])
    return out


def _extensions_table(extensions: list[tuple[str, BaseGeometry]]) -> Any:
    """``water_extensions.parquet``: the area each water body gained from WorldCover
    (``feature_id``, ``geometry``), with GeoParquet metadata (deterministic)."""
    import pyarrow as pa

    gdf = gpd.GeoDataFrame(
        {"feature_id": [f for f, _ in extensions]},
        geometry=[g for _, g in extensions],
        crs=crs.horizontal_crs(),
    )
    tbl = pa.table(
        {
            "feature_id": pa.array(gdf["feature_id"].tolist(), pa.string()),
            "geometry": pa.array(shapely.to_wkb(gdf.geometry.values).tolist(), pa.binary()),
        }
    )
    return tbl.replace_schema_metadata({b"geo": geo_metadata(gdf)})


def _worldcover(
    ctx: BuildContext, cfg: Mapping[str, Any], halo: BaseGeometry
) -> dict[str, Any] | None:
    """WorldCover's grid and smoothed water polygons for the WorldCover water rule (ADR
    0097 amendment), or None where the site has not opted in or WorldCover is not
    locked."""
    p = wc.settings(cfg.get("worldcover_water"))
    if p is None:
        return None
    entry = ctx.entry_by_role("land_cover_grid", required=False)
    if entry is None:
        log.warning("worldcover_water is on but the lock has no land_cover_grid source")
        return None
    from three_dgeo_tiles.context.metrics import categorical_grid

    tiles = [ctx.asset_file(entry, i) for i, a in enumerate(entry.assets) if a.role == "data"]
    pad = p["wet_bank_m"] + 4 * p["smooth_m"] + 20.0
    grid, transform = categorical_grid(
        tiles, crs.horizontal_crs(), tuple(halo.buffer(pad).bounds), nodata=0, res_m=10.0
    )
    water = wc.mask_polygons(grid == wc.WATER, transform, p["smooth_m"], p["simplify_m"])
    return {
        "p": p,
        "grid": grid,
        "transform": transform,
        "water": water,
        "source_id": entry.source_id,
        "release": str(entry.version.get("product", "")),
    }


def _land_rows(
    ctx: BuildContext, halo: BaseGeometry, drops: list[dict[str, Any]]
) -> list[dict[str, Any]] | None:
    rows: list[dict[str, Any]] = []
    found = False
    for role, type_ in LAND_ROLES.items():
        entry = ctx.entry_by_role(role, required=False)
        if entry is None:
            continue
        found = True
        release = str(entry.version.get("release", ""))
        for rec in ov.read_records(ctx.asset_file(entry)):
            if not halo.intersects(rec["geometry"]):
                continue
            if type_ == "infrastructure":
                cls = parking_class(rec)
                if cls is None:
                    continue
                rec = {**rec, "class": cls}
            fixed, repaired = keep_parts(rec["geometry"], POLY)
            row = {**map_land(rec, release, entry.source_id), "theme_type": type_}
            if fixed is None:  # points and lines (trees, tree rows) are not ground cover
                drops.append({"feature_id": row["feature_id"], "reason": "not a polygon"})
                continue
            row.update(repaired=repaired, area_m2=fixed.area, geometry=fixed)
            rows.append(row)
    if not found:
        return None
    rows.sort(key=lambda r: r["feature_id"])
    return rows


def _to_arrow(gdf: gpd.GeoDataFrame, kind: str) -> Any:
    """GeoDataFrame -> Arrow table with the exact schema and GeoParquet metadata."""
    import pyarrow as pa

    tbl = pa.table(gdf.to_arrow(index=False, geometry_encoding="WKB"))
    schema = arrow_schema(kind)
    arrays = []
    for f in schema:
        col = tbl.column(f.name)
        arrays.append(col.cast(f.type))
    geo = geo_metadata(gdf)
    return pa.Table.from_arrays(arrays, schema=schema.with_metadata({b"geo": geo}))


def geo_metadata(gdf: gpd.GeoDataFrame) -> bytes:
    """Minimal GeoParquet 1.1 metadata (deterministic; no library versions)."""
    types = sorted(set(gdf.geom_type.dropna()))
    projjson = gdf.crs.to_json_dict()
    column: dict[str, Any] = {"encoding": "WKB", "geometry_types": types, "crs": projjson}
    if len(gdf):
        column["bbox"] = [float(v) for v in gdf.total_bounds]
    doc = {
        "version": "1.1.0",
        "primary_column": "geometry",
        "columns": {"geometry": column},
    }
    return json.dumps(doc, sort_keys=True, separators=(",", ":")).encode()


def _write(table: Any, path: Any) -> None:
    import pyarrow.parquet as pq

    pq.write_table(table, path, compression="zstd", write_statistics=True)
