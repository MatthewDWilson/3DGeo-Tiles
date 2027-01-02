# SPDX-License-Identifier: AGPL-3.0-or-later
"""Landmark looks: a building's look from its OpenStreetMap tags (ADR 0133).

A style pack may list ``landmark_looks``. A footprint whose OSM tags match an entry
gets that entry's look, chosen before the class draw and without a random draw; the
first matching entry wins. Only the look changes (palette, materials, an optional
parapet), never the geometry measured from LiDAR. Without a pack, or without an OSM
areas table, nothing matches and nothing changes.

The tags come from the features stage's optional ``osm_areas`` table (OpenStreetMap
ways and multipolygons with building, historic, barrier or castle_type tags, from the
OSM source, ADR 0131): columns ``osm_type`` (``w`` or ``r``), ``osm_id``, ``tags``
(a JSON object) and the outline ``geometry``. A footprint takes the tags of the area
whose OSM id its sources name (an Overture footprint drawn from OSM names its way or
relation as ``w<id>@<version>``; of several, the first that is in the table);
failing that, those of the smallest area containing its representative point. Pure
functions; the buildings stage calls them.
"""

from __future__ import annotations

import json
import re
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import shapely
from shapely.geometry.base import BaseGeometry

#: An OSM record named in a footprint's sources: ``w123@4`` or ``r56@1``.
OSM_REF = re.compile(r'"record_id":\s*"([wr])(\d+)(?:@\d+)?"')


def osm_refs(source_properties: str | None) -> list[tuple[str, int]]:
    """The OSM ways and relations a footprint's ``source_properties`` (the Overture
    sources) name, in order; empty when it names none. A record can name several."""
    if not source_properties:
        return []
    return [(t, int(i)) for t, i in OSM_REF.findall(source_properties)]


def osm_ref(source_properties: str | None) -> tuple[str, int] | None:
    """The first OSM way or relation a footprint's sources name; None when none."""
    refs = osm_refs(source_properties)
    return refs[0] if refs else None


def _tags(value: Any) -> dict[str, str]:
    raw = json.loads(value) if isinstance(value, str) else dict(value or {})
    return {str(k): str(v) for k, v in raw.items()}


#: Landmark keys a building way without them takes from the smallest area around it
#: that has any (ADR 0133 amendment): Carlisle Castle is a curtain-wall ring tagged
#: ``historic=castle``; its keep and gatehouses are ``building=yes`` ways of their own.
INHERITED_KEYS = ("historic", "castle_type", "ruins")
#: ``building`` values that say nothing about the kind, so the enclosure may.
GENERIC_BUILDING = frozenset({"yes"})


def tags_for(
    footprints: Iterable[tuple[str, BaseGeometry, str | None]],
    areas: Sequence[tuple[str, int, Any, BaseGeometry]],
) -> dict[str, dict[str, str]]:
    """``feature id -> tags`` for footprints ``(feature_id, geometry,
    source_properties)`` from ``areas`` ``(osm_type, osm_id, tags, outline)``: by the
    OSM id the sources name, else the smallest area containing the footprint's
    representative point. Footprints matched by neither are left out.

    A footprint matched by id whose own ``building`` is generic (``yes``, or none)
    also takes the :data:`INHERITED_KEYS` it lacks from the smallest other area
    containing it that has any of them; its own tags win, and ``building`` is never
    inherited. So a keep inside a castle enclosure is a castle, and a building inside
    a ruined one is excluded with it."""
    if not areas:
        return {}
    by_ref = {(t, int(i)): _tags(tags) for t, i, tags, _ in areas}
    polys = [(g.area, k, g) for k, (_, _, _, g) in enumerate(areas) if g.geom_type in
             ("Polygon", "MultiPolygon") and not g.is_empty]  # fmt: skip
    tree = shapely.STRtree([g for _, _, g in polys]) if polys else None

    def around(geom: BaseGeometry) -> list[tuple[float, int, BaseGeometry]]:
        if tree is None:
            return []
        p = geom.representative_point()
        return sorted(
            (polys[int(j)] for j in tree.query(p, predicate="within")),
            key=lambda h: (h[0], h[1]),  # smallest, then first
        )

    out: dict[str, dict[str, str]] = {}
    for fid, geom, props in footprints:
        ref = next((r for r in osm_refs(props) if r in by_ref), None)
        if ref is not None:  # the first named record that is in the table
            own = dict(by_ref[ref])
            if own.get("building", "yes") in GENERIC_BUILDING:
                for _, k, _ in around(geom):
                    if (areas[k][0], int(areas[k][1])) == ref:
                        continue  # its own outline
                    outer = _tags(areas[k][2])
                    if any(key in outer for key in INHERITED_KEYS):
                        for key in INHERITED_KEYS:
                            if key in outer and key not in own:
                                own[key] = outer[key]
                        break
            out[fid] = own
            continue
        hits = around(geom)
        if hits:
            out[fid] = _tags(areas[hits[0][1]][2])
    return out


def _any(spec: Mapping[str, Sequence[str]], tags: Mapping[str, str]) -> bool:
    return any(tags.get(key) in values for key, values in spec.items())


#: An OSM ``start_date`` that names a year: "1885", "1885-06", "~1885", "1885..1890"
#: (the first year); "C19" or "late 1800s" name none.
_START_YEAR = re.compile(r"^~?\s*(\d{4})(?:$|[-.\s/])")


def built_year(register_year: Any, tags: Mapping[str, str] | None) -> int | None:
    """The footprint's built year: the building register's (ADR 0076), else the first
    year its OSM ``start_date`` names; None when neither gives one."""
    if register_year is not None:
        try:
            return int(register_year)
        except (TypeError, ValueError):
            pass
    m = _START_YEAR.match(str((tags or {}).get("start_date") or "").strip())
    return int(m.group(1)) if m else None


def in_years(entry: Mapping[str, Any], year: int | None) -> bool:
    """Whether ``entry``'s ``built_years`` (inclusive, null for no bound) admit ``year``;
    always true without the field or a known year (row 47)."""
    span = entry.get("built_years")
    if span is None or year is None:
        return True
    lo, hi = span
    return (lo is None or year >= lo) and (hi is None or year <= hi)


def check_built_years(entries: Sequence[Mapping[str, Any]], where: str) -> list[str]:
    """Problems with the entries' ``built_years``: a range whose end is before its start,
    and two entries with the same ``match`` whose ranges overlap (the second could never
    be chosen for a year in both). Checked within one file: a pack's own entry overlaps
    the library's generic one on purpose, being tried first."""
    out: list[str] = []
    spans: list[tuple[str, str, float, float]] = []
    for e in entries:
        span = e.get("built_years")
        if span is None:
            continue
        lo, hi = span
        if lo is not None and hi is not None and hi < lo:
            out.append(f"{where}.{e['id']}: built_years {span} ends before it starts")
            continue
        key = json.dumps(e["match"], sort_keys=True)
        a = float("-inf") if lo is None else float(lo)
        b = float("inf") if hi is None else float(hi)
        for oid, okey, oa, ob in spans:
            if okey == key and a <= ob and oa <= b:
                out.append(f"{where}: {oid} and {e['id']} have overlapping built_years")
        spans.append((str(e["id"]), key, a, b))
    return out


def match(
    entries: Sequence[Mapping[str, Any]],
    tags: Mapping[str, str] | None,
    year: int | None = None,
) -> tuple[int, Mapping[str, Any]] | None:
    """The first ``landmark_looks`` entry, with its index, whose ``match`` has a key
    with one of its listed values in ``tags``, whose ``exclude`` has none, and whose
    ``built_years`` admit the built ``year`` (row 47; any entry when it is unknown);
    None without tags or a match."""
    if not tags:
        return None
    for i, e in enumerate(entries):
        if _any(e["match"], tags) and not _any(e.get("exclude") or {}, tags) and in_years(e, year):
            return i, e
    return None
