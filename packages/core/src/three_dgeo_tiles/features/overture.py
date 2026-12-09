"""Read Overture GeoParquet extracts (schema 2.0.0) into plain records in EPSG:2193.

Field names are those of the pinned release; the mapping to canonical columns lives
in :mod:`three_dgeo_tiles.features.stage` and is tested against the fixture (§6.3).
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.crs import CRS84, NZTM

_TO_NZTM = Transformer.from_crs(CRS84, NZTM, always_xy=True)


def to_nztm(geom: BaseGeometry) -> BaseGeometry:
    return shapely.transform(
        geom, lambda xy: np.column_stack(_TO_NZTM.transform(xy[:, 0], xy[:, 1]))
    )


def read_records(path: Path) -> list[dict[str, Any]]:
    """All rows (minus ``bbox``) as dicts, ``geometry`` as an NZTM shapely geometry."""
    con = duckdb.connect()
    try:
        con.install_extension("spatial")
        con.load_extension("spatial")
        con.execute("SET geometry_always_xy = true")
        rel = con.sql(
            f"SELECT * EXCLUDE (geometry, bbox), ST_AsWKB(geometry) AS __wkb "
            f"FROM read_parquet('{path}') ORDER BY id"
        )
        cols = rel.columns
        rows = rel.fetchall()
    finally:
        con.close()
    out = []
    for row in rows:
        rec = dict(zip(cols, row, strict=True))
        rec["geometry"] = to_nztm(shapely.from_wkb(bytes(rec.pop("__wkb"))))
        out.append(rec)
    return out


def source_properties(rec: dict[str, Any]) -> str:
    """The original record (without geometry) as canonical JSON."""
    return json.dumps(
        {k: v for k, v in rec.items() if k != "geometry"},
        sort_keys=True,
        ensure_ascii=False,
        default=str,
        separators=(",", ":"),
    )


def first_value(rules: Any, key: str = "value") -> Any:
    """First ``value`` of an Overture rules list (``width_rules``, ``road_surface`` ...)."""
    if not rules:
        return None
    first = rules[0]
    return first.get(key) if isinstance(first, dict) else None


def flags(rules: Any) -> set[str]:
    """Union of ``values`` in ``road_flags``-style rules."""
    out: set[str] = set()
    for r in rules or []:
        out.update(r.get("values") or [])
    return out


def primary_dataset(rec: dict[str, Any]) -> str | None:
    src = rec.get("sources") or []
    return src[0].get("dataset") if src else None


def licences(rec: dict[str, Any]) -> list[str]:
    return sorted({s.get("license") for s in rec.get("sources") or [] if s.get("license")})


def primary_name(rec: dict[str, Any]) -> str | None:
    names = rec.get("names") or {}
    return names.get("primary") if isinstance(names, dict) else None
