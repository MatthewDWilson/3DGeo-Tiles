# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``features`` stage (plan §6.3): canonical GeoParquet per class from Overture.

Reproject to the region's horizontal CRS (``crs.horizontal_crs()``), keep features
intersecting the AOI + halo, repair with ``shapely.make_valid`` keeping the parts of
the class's geometry kind, drop buildings under ``min_building_area_m2``, and write
``buildings``, ``transport`` and ``water`` GeoParquet sorted by ``feature_id`` (§5.5),
``land`` polygons when the lock has land roles (ADR 0033), plus ``drops.json``.
"""

from __future__ import annotations

import json
import math
from collections.abc import Callable, Mapping
from typing import Any

import geopandas as gpd
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles import crs, provenance
from three_dgeo_tiles.features import overture as ov
from three_dgeo_tiles.features.schema import SCHEMAS, arrow_schema, check_file
from three_dgeo_tiles.pipeline.runner import (
    BuildContext,
    StageResult,
    Workspace,
    atomic_output,
)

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
    algorithm_version = "7"  # 7: licence_refs are lock source IDs (provenance, #62)

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any]:
        """The modelled-water rule's version (hub #24 item 2a), only where that role is
        locked, so other products keep their fingerprints."""
        if ctx.entry_by_role("modelled_water", required=False) is None:
            return {}
        return {"modelled_water": MODELLED_WATER_VERSION}

    upstream: tuple[str, ...] = ()
    lock_roles: tuple[str, ...] = (
        "buildings", "transport", "water", *LAND_ROLES, "modelled_water"
    )  # fmt: skip
    config_key = "features"

    @staticmethod
    def _land(
        ctx: BuildContext, halo: BaseGeometry, drops: list[dict[str, Any]]
    ) -> gpd.GeoDataFrame | None:
        rows = _land_rows(ctx, halo, drops)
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
                if kind == "buildings":
                    row["area_m2"] = fixed.area
                elif kind == "transport":
                    row["length_m"] = fixed.length
                else:
                    poly = kinds == POLY
                    row["geometry_kind"] = "polygon" if poly else "line"
                    row["area_m2"] = fixed.area if poly else None
                    row["length_m"] = None if poly else fixed.length
                row["geometry"] = fixed
                rows.append(row)
            if kind == "water":
                rows += _modelled_water(ctx, halo, rows, cfg)
            rows.sort(key=lambda r: r["feature_id"])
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
        land = self._land(ctx, halo, drops)
        if land is not None:
            dest = ws.path / "land.parquet"
            with atomic_output(dest) as tmp:
                _write(_to_arrow(land, "land"), tmp)
            check_file("land", str(dest))
            out["land"] = {"file": dest.name, "count": len(land)}
        drops.sort(key=lambda d: d["feature_id"])
        (ws.path / "drops.json").write_text(json.dumps(drops, indent=1) + "\n", encoding="utf-8")
        out["drops"] = {"file": "drops.json", "count": len(drops)}
        return out


#: Modelled water closer than this to mapped water is taken as the same water body.
MODELLED_WATER_GAP_M = 10.0
#: The modelled-water rule's version, in the fingerprint where the role is locked
#: (2: parts touching mapped water are left out whole).
MODELLED_WATER_VERSION = "2"


def _modelled_water(
    ctx: BuildContext, halo: BaseGeometry, mapped: list[dict[str, Any]], cfg: Mapping[str, Any]
) -> list[dict[str, Any]]:
    """Water rows from the terrain model's water polygons (role ``modelled_water``; hub
    #24 item 2a) for water bodies the map lacks: each part inside the halo, of at least
    ``modelled_water_min_area_m2``, that stays more than ``MODELLED_WATER_GAP_M`` from the
    mapped polygons (their holes counted as mapped). A part touching mapped water is left
    out whole: GLO-30 flattened the rivers at its own stage, so beyond a mapped bank it
    floods beaches and sandbars that the map and the imagery show dry."""
    entry = ctx.entry_by_role("modelled_water", required=False)
    if entry is None:
        return []
    gdf = gpd.read_parquet(ctx.asset_file(entry))
    filled = [
        shapely.polygons(shapely.get_exterior_ring(p))
        for r in mapped
        if r.get("geometry_kind") == "polygon"
        for p in shapely.get_parts(r["geometry"])
    ]
    taken = shapely.union_all(filled).buffer(MODELLED_WATER_GAP_M)
    shapely.prepare(taken)
    min_area = float(cfg.get("modelled_water_min_area_m2", 5000.0))
    release = str(entry.version.get("release", "") or entry.version.get("output", ""))
    rows = []
    for n, geom in enumerate(gdf.geometry):
        rest = shapely.intersection(geom, halo)
        for k, part in enumerate(
            g
            for g in shapely.get_parts(rest)
            if g.geom_type == "Polygon" and g.area >= min_area and not taken.intersects(g)
        ):
            rid = f"{n}.{k}"
            rows.append(
                {
                    "feature_id": f"water:{entry.source_id}:{rid}",
                    "feature_type": "water",
                    "name": None,
                    "class": "water",
                    "subtype": "modelled",
                    "source_provider": "modelled",
                    "source_dataset": entry.source_id,
                    "source_record_id": rid,
                    "source_release": release,
                    "source_properties": json.dumps(
                        {"method": "GLO-30 flattened water (ADR 0097)"}, sort_keys=True
                    ),
                    "licence_refs": provenance.refs(entry.source_id),
                    "is_intermittent": None,
                    "is_salt": False,
                    "repaired": False,
                    "geometry_kind": "polygon",
                    "area_m2": part.area,
                    "length_m": None,
                    "geometry": part,
                }
            )
    return rows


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
