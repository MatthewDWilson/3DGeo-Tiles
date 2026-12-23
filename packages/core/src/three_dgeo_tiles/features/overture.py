# SPDX-License-Identifier: AGPL-3.0-or-later
"""Read Overture GeoParquet extracts (schema 2.0.0) into plain records in the region's
horizontal CRS (``crs.horizontal_crs()``; ``to_nztm`` keeps its historical name).

Field names are those of the pinned release; the mapping to canonical columns lives
in :mod:`three_dgeo_tiles.features.stage` and is tested against the fixture (§6.3).
"""

from __future__ import annotations

import itertools
import json
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.crs import CRS84, to_projected


def to_nztm(geom: BaseGeometry) -> BaseGeometry:
    """``geom`` in the region CRS, without parts that do not project.

    A record can span the globe (an Overture protected area of the Pacific islands
    reaches the Amazon bbox): its far parts come out of the UTM projection as ``inf``,
    which GEOS refuses in every predicate. Such a part is a quarter of the world away
    from the AOI, so it is dropped; a record with no part left becomes empty.
    """
    out = shapely.transform(
        geom, lambda xy: np.column_stack(to_projected(CRS84).transform(xy[:, 0], xy[:, 1]))
    )
    if np.isfinite(shapely.get_coordinates(out)).all():
        return out
    parts = [p for p in shapely.get_parts(out) if np.isfinite(shapely.get_coordinates(p)).all()]
    if not parts:
        return shapely.from_wkt(f"{out.geom_type.removeprefix('Multi').upper()} EMPTY")
    return type(out)(parts)  # only multi-part types reach here


def read_records(path: Path) -> list[dict[str, Any]]:
    """All rows (minus ``bbox``) as dicts, ``geometry`` as a shapely geometry in the region CRS."""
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


def linear_ranges(level_rules: Any, road_flags: Any) -> list[dict[str, Any]]:
    """Partition [0, 1] of a segment into ranges of constant level and flags.

    Overture puts ``level`` and flags such as ``is_bridge`` on a fraction of a segment
    (``between`` = [start, end] as fractions of its length; null = the whole segment).
    Returns ``[{"from", "to", "level", "flags"}]`` sorted, covering [0, 1], with equal
    neighbours merged. Level defaults to 0 and flags to none.
    """

    def span(rule: Mapping[str, Any]) -> tuple[float, float]:
        b = rule.get("between")
        return (0.0, 1.0) if not b else (float(b[0]), float(b[1]))

    cuts = {0.0, 1.0}
    lv = [(span(r), int(r["value"])) for r in level_rules or [] if r.get("value") is not None]
    fl = [(span(r), sorted(r.get("values") or [])) for r in road_flags or []]
    for (a, b), _ in [*lv, *fl]:
        cuts.update((min(max(a, 0.0), 1.0), min(max(b, 0.0), 1.0)))
    edges = sorted(cuts)
    out: list[dict[str, Any]] = []
    for a, b in itertools.pairwise(edges):
        if b - a <= 1e-12:
            continue
        m = (a + b) / 2
        level = next((v for (s, e), v in lv if s <= m <= e), 0)
        flags = sorted({f for (s, e), vs in fl if s <= m <= e for f in vs})
        if out and out[-1]["level"] == level and out[-1]["flags"] == flags:
            out[-1]["to"] = b
        else:
            out.append({"from": a, "to": b, "level": level, "flags": flags})
    return out


def primary_dataset(rec: dict[str, Any]) -> str | None:
    src = rec.get("sources") or []
    return src[0].get("dataset") if src else None


def licences(rec: dict[str, Any]) -> list[str]:
    return sorted({s.get("license") for s in rec.get("sources") or [] if s.get("license")})


def primary_name(rec: dict[str, Any]) -> str | None:
    names = rec.get("names") or {}
    return names.get("primary") if isinstance(names, dict) else None
