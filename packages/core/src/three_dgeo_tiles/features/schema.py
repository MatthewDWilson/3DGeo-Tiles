# SPDX-License-Identifier: AGPL-3.0-or-later
"""Column schemas of the canonical GeoParquet files (plan §5.5, §5.6, §6.3).

``geometry`` is WKB in the region's horizontal CRS (``crs.horizontal_crs()``;
GeoParquet metadata names the CRS). Nullable
columns are null when the source does not say.
"""

from __future__ import annotations

import pyarrow as pa
import pyarrow.parquet as pq

from three_dgeo_tiles import crs

COMMON: dict[str, pa.DataType] = {
    "feature_id": pa.string(),
    "feature_type": pa.string(),
    "name": pa.string(),
    "class": pa.string(),
    "subtype": pa.string(),
    "source_provider": pa.string(),
    "source_dataset": pa.string(),
    "source_record_id": pa.string(),
    "source_release": pa.string(),
    "source_properties": pa.string(),
    "licence_refs": pa.string(),
    "repaired": pa.bool_(),
    "geometry": pa.binary(),
}

SCHEMAS: dict[str, dict[str, pa.DataType]] = {
    "buildings": {
        **COMMON,
        "height_m": pa.float64(),
        "min_height_m": pa.float64(),
        "num_floors": pa.int32(),
        "roof_shape": pa.string(),
        "roof_height_m": pa.float64(),
        "has_parts": pa.bool_(),
        "is_underground": pa.bool_(),
        "area_m2": pa.float64(),
    },
    "transport": {
        **COMMON,
        "subclass": pa.string(),
        "road_surface": pa.string(),
        "width_m": pa.float64(),
        "is_bridge": pa.bool_(),
        "is_tunnel": pa.bool_(),
        "level": pa.int32(),
        "linear_ranges": pa.string(),
        "length_m": pa.float64(),
    },
    "water": {
        **COMMON,
        "is_intermittent": pa.bool_(),
        "is_salt": pa.bool_(),
        "geometry_kind": pa.string(),
        "area_m2": pa.float64(),
        "length_m": pa.float64(),
    },
    # OSM land use and land cover polygons (issue #31 item 3, ADR 0033); internal to
    # the terrain texture, not published.
    "land": {
        **COMMON,
        "theme_type": pa.string(),
        "area_m2": pa.float64(),
    },
}

NOT_NULL = ("feature_id", "feature_type", "source_provider", "source_record_id", "geometry")
GEOMETRY_KINDS = {
    "buildings": {"Polygon", "MultiPolygon"},
    "transport": {"LineString", "MultiLineString"},
    "water": {"Polygon", "MultiPolygon", "LineString", "MultiLineString"},
    "land": {"Polygon", "MultiPolygon"},
}


class SchemaError(ValueError):
    pass


def arrow_schema(kind: str) -> pa.Schema:
    return pa.schema([pa.field(k, t, nullable=k not in NOT_NULL) for k, t in SCHEMAS[kind].items()])


def check_file(kind: str, path: str) -> pa.Table:
    """Read ``path`` and raise :class:`SchemaError` unless it matches the schema."""
    table = pq.read_table(path)
    expected = SCHEMAS[kind]
    got = {f.name: f.type for f in table.schema}
    if list(got) != list(expected):
        raise SchemaError(f"{kind}: columns {list(got)} != {list(expected)}")
    for name, typ in expected.items():
        if not got[name].equals(typ):
            raise SchemaError(f"{kind}.{name}: type {got[name]} != {typ}")
    for name in NOT_NULL:
        if table.column(name).null_count:
            raise SchemaError(f"{kind}.{name}: has nulls")
    ids = table.column("feature_id").to_pylist()
    if ids != sorted(ids) or len(set(ids)) != len(ids):
        raise SchemaError(f"{kind}: feature_id not sorted and unique")
    meta = table.schema.metadata or {}
    code = crs.horizontal_crs().split(":")[1].encode()
    if b"geo" not in meta or code not in meta[b"geo"]:
        raise SchemaError(f"{kind}: missing GeoParquet metadata with {crs.horizontal_crs()}")
    return table
