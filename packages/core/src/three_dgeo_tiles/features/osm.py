# SPDX-License-Identifier: AGPL-3.0-or-later
"""OpenStreetMap tags as side tables of the features stage (ADR 0131).

The ``overpass`` source caches, for the area, the allow-listed tags of road ways and of
landmark areas (buildings, ``historic`` objects, city walls) with their outlines. This
module turns that into two tables and says how well they join to the Overture records:

- ``osm_tags``: ``osm_id``, ``osm_version``, ``tags`` (a JSON object, keys sorted), for
  road ways;
- ``osm_areas``: ``osm_type`` (``w`` or ``r``), ``osm_id``, ``osm_version``, ``tags``
  and the outline ``geometry`` in the processing CRS (read by landmark looks, ADR 0133).

An Overture record names its OpenStreetMap object in ``sources[].record_id``, e.g.
``w1014538528@8`` (way 1014538528, version 8), so the join is by id.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import shapely
from shapely.geometry.base import BaseGeometry

_REF = re.compile(r'"record_id":\s*"([wr])(\d+)@(\d+)"')


def osm_refs(source_properties: str | None) -> list[tuple[str, int, int]]:
    """``(type, id, version)`` of every OpenStreetMap object an Overture record names in
    its ``source_properties`` JSON, in the record's order. A road segment may name a
    relation (a route) before its way, and more than one way."""
    return [
        (m.group(1), int(m.group(2)), int(m.group(3)))
        for m in _REF.finditer(source_properties or "")
    ]


def osm_ref(
    source_properties: str | None,
    known: Mapping[tuple[str, int], Any] | None = None,
    types: str = "wr",
) -> tuple[str, int, int] | None:
    """The OpenStreetMap object to read an Overture record's tags from: the first one
    it names whose type is in ``types`` and, where ``known`` is given, that is in it.
    None where there is none."""
    for ref in osm_refs(source_properties):
        if ref[0] in types and (known is None or (ref[0], ref[1]) in known):
            return ref
    return None


def tags_json(tags: Mapping[str, str]) -> str:
    return json.dumps(dict(sorted(tags.items())), ensure_ascii=False, separators=(",", ":"))


def tags_table(elements: Iterable[Mapping[str, Any]]) -> Any:
    """The ``osm_tags`` table of the cached road ways, sorted by id."""
    import pyarrow as pa

    rows = sorted((e for e in elements if e["type"] == "w"), key=lambda e: int(e["id"]))
    return pa.table(
        {
            "osm_id": pa.array([int(e["id"]) for e in rows], pa.int64()),
            "osm_version": pa.array([int(e["version"]) for e in rows], pa.int32()),
            "tags": pa.array([tags_json(e["tags"]) for e in rows], pa.string()),
        }
    )


def _closed(coords: Sequence[Sequence[float]]) -> bool:
    return len(coords) >= 4 and list(coords[0]) == list(coords[-1])


def _multipolygon(members: Sequence[Mapping[str, Any]]) -> BaseGeometry | None:
    """The area of a multipolygon relation: its outer rings, assembled from the member
    ways, less its inner rings. None where no ring closes."""

    def area(role: str) -> BaseGeometry:
        lines = [
            shapely.LineString(m["geometry"])
            for m in members
            if (m.get("role") or "outer") == role and len(m.get("geometry") or []) >= 2
        ]
        if not lines:
            return shapely.Polygon()
        polys = shapely.get_parts(shapely.polygonize(lines))
        return shapely.union_all(list(polys)) if len(polys) else shapely.Polygon()

    outer = area("outer")
    if outer.is_empty:
        return None
    inner = area("inner")
    return outer if inner.is_empty else shapely.difference(outer, inner)


def area_rows(
    elements: Iterable[Mapping[str, Any]],
) -> tuple[list[dict[str, Any]], dict[str, int]]:
    """Rows of the ``osm_areas`` table in longitude and latitude, sorted by type and id,
    and what was left out by reason.

    A closed way is a polygon and an open one a line (a city wall). A multipolygon
    relation is assembled from its member ways. Other relations (``site`` and the rest)
    are left out and counted by their type.
    """
    rows: list[dict[str, Any]] = []
    left_out: dict[str, int] = {}

    def skip(reason: str) -> None:
        left_out[reason] = left_out.get(reason, 0) + 1

    for e in elements:
        geom: BaseGeometry | None
        if e["type"] == "w":
            coords = e.get("geometry") or []
            if len(coords) < 2:
                skip("way_without_geometry")
                continue
            geom = shapely.Polygon(coords) if _closed(coords) else shapely.LineString(coords)
        elif e.get("relation") == "multipolygon":
            geom = _multipolygon(e.get("members") or [])
            if geom is None:
                skip("multipolygon_not_closed")
                continue
        else:
            skip(f"relation_{e.get('relation') or 'untyped'}")
            continue
        if not geom.is_valid:
            geom = shapely.make_valid(geom)
        if geom.is_empty:
            skip("empty_geometry")
            continue
        rows.append(
            {
                "osm_type": e["type"],
                "osm_id": int(e["id"]),
                "osm_version": int(e["version"]),
                "tags": tags_json(e["tags"]),
                "geometry": geom,
            }
        )
    rows.sort(key=lambda r: (r["osm_type"], r["osm_id"]))
    return rows, dict(sorted(left_out.items()))


def areas_table(rows: Sequence[Mapping[str, Any]], crs_name: str) -> Any:
    """The ``osm_areas`` GeoParquet table. ``rows`` hold geometry already in ``crs_name``."""
    import geopandas as gpd
    import pyarrow as pa

    from three_dgeo_tiles.features.stage import geo_metadata

    gdf = gpd.GeoDataFrame(
        {"osm_id": [r["osm_id"] for r in rows]},
        geometry=[r["geometry"] for r in rows],
        crs=crs_name,
    )
    tbl = pa.table(
        {
            "osm_type": pa.array([r["osm_type"] for r in rows], pa.string()),
            "osm_id": pa.array([r["osm_id"] for r in rows], pa.int64()),
            "osm_version": pa.array([r["osm_version"] for r in rows], pa.int32()),
            "tags": pa.array([r["tags"] for r in rows], pa.string()),
            "geometry": pa.array(
                shapely.to_wkb([r["geometry"] for r in rows]).tolist(), pa.binary()
            ),
        }
    )
    return tbl.replace_schema_metadata({b"geo": geo_metadata(gdf)})


def join_stats(
    source_properties: Iterable[str | None],
    versions: Mapping[tuple[str, int], int],
    types: str = "wr",
) -> dict[str, Any]:
    """How the records of one Overture table join to the fetched objects.

    ``versions`` maps ``(type, id)`` to the fetched version. A record whose own version
    (``@8``) is lower than the fetched one was edited after the Overture release; a
    higher one means the fetch is older than the release. Only objects whose type is
    in ``types`` count (roads join to ways, not to the route relations they belong to).
    """
    n = with_id = found = newer = older = 0
    for sp in source_properties:
        n += 1
        if osm_ref(sp, types=types) is None:
            continue
        with_id += 1
        ref = osm_ref(sp, versions, types)
        if ref is None:
            continue
        fetched = versions[(ref[0], ref[1])]
        found += 1
        newer += fetched > ref[2]
        older += fetched < ref[2]
    return {
        "records": n,
        "with_osm_id": with_id,
        "found": found,
        "found_share": round(found / with_id, 4) if with_id else None,
        "fetched_newer": int(newer),
        "fetched_older": int(older),
    }
