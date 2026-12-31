# SPDX-License-Identifier: AGPL-3.0-or-later
"""``overpass``: OpenStreetMap tags for the area, at a pinned date (ADR 0131).

Overture records name the OpenStreetMap object they were built from, so tags that
Overture drops (lanes, kerbside parking, ``historic=castle``) are joined by id. Two
dated Overpass queries are sent for the bounding box of the AOI plus the halo:

- ``roads``: ways with a ``highway`` tag, their tags and version;
- ``areas``: ways and relations with a selecting tag (``params.area_select``), with
  their outlines.

What is cached is not the response but its cleaned, sorted content: for each element
only its type, id, version, the allow-listed tags (``params.road_keys``,
``params.area_keys``) and, for areas, the outline. Contributor names, ids, changesets
and edit times never reach the disk. The cached file is deterministic for a given
date, so its sha256 is the lock's checksum and the replay record.

- ``resolve`` pins the date (the current time, to the minute), sends both queries and
  caches the cleaned content. The live data time that a dated response reports is
  ignored. A failure here leaves an optional source out, as for any other.
- ``acquire`` reuses a cached file whose sha256 matches. Otherwise it sends the same
  dated queries again and compares. A different content, a ``remark`` in the response
  (how Overpass reports a refused or timed-out query) or no elements where the lock
  had some raises :class:`SourceUnavailableError`. It never falls back to live data.

A descriptor with the role ``osm_boundaries`` (ADR 0142) fetches something else with
the same rules, for choosing a regional style where no style is named:

- ``boundaries``: the ways of the administrative boundary relations of the levels in
  ``params.levels`` (2 country, 4 subdivision, 5 and 6 the next levels down, which
  carry county codes in England and department codes in France), and of any
  relations matching ``params.region_filters``, that lie in the box. Only the
  lines in the box are fetched, never a whole relation: a country's outline with its
  coast is tens of megabytes.
- ``cells``: those lines cut the box into cells (:func:`cells`), and one ``is_in``
  query asks, for a point inside each cell, which boundary areas contain it. Overpass
  tests the point against the whole relation, so the answer is exact at the box edge.
  Per area only its id, level and codes (``ISO3166-1``, ``ISO3166-2``, ``ref:gss``)
  are kept. The points are in the lock's ``query``, so the same query is sent again.
  **This query is not dated:** Overpass answers ``is_in`` from its current areas
  whatever date is asked (checked 27 December 2026), so the answer is as at the fetch.
  The cached answer is the record. A later fetch that differs (a code or a boundary
  changed since) fails like any other changed content.

A descriptor with the role ``tree_points`` (ADR 0151, step 2) fetches one more thing,
again with the same rules:

- ``trees``: the nodes tagged ``natural=tree`` that name what they are
  (``params.tree_select``: a ``species``, ``genus``, ``taxon`` or ``species:wikidata``
  tag), with their position and the tags in ``params.tree_keys``. A tree without a
  name says nothing about its species and is not fetched. No trees in the box is not
  an error.

The lock's ``query`` holds ``date`` (the requested date), ``bbox_crs84`` (the halo
plus ``params.pad_m``), ``halo_m``, ``pad_m`` and ``elements`` (the number of elements
per asset).
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Iterable, Mapping
from pathlib import Path
from typing import Any
from urllib.parse import quote

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, SourceUnavailableError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

ENDPOINT = "https://overpass-api.de/api/interpreter"
#: Tags kept on roads when ``params.road_keys`` is not given.
ROAD_KEYS = (
    "highway", "lanes", "lanes:forward", "lanes:backward", "oneway",
    "parking:left", "parking:right", "parking:both",
    "parking:left:orientation", "parking:right:orientation", "parking:both:orientation",
    "parking:left:restriction", "parking:right:restriction", "parking:both:restriction",
)  # fmt: skip
#: Tags that select an area, and the tags kept on one (ADR 0133).
AREA_SELECT = ("building", "historic", "castle_type", "barrier=city_wall")
AREA_KEYS = (
    "building", "historic", "barrier", "castle_type", "ruins", "name", "start_date", "man_made",
)  # fmt: skip
#: The default ``area_keys`` of earlier versions, so that a lock made with one is fetched
#: again as it was (the lock records only the digest of its keys): before 0.290.3, no
#: ``start_date`` (``built_years``, register row 47) and no ``man_made`` (tank, silo and
#: water tower looks, V2b).
OLDER_AREA_KEYS = (("building", "historic", "barrier", "castle_type", "ruins", "name"),)
KINDS = ("roads", "areas")
#: The role, the fetch and the defaults of the tree points source (ADR 0151, step 2).
TREE_ROLE = "tree_points"
TREE_KINDS = ("trees",)
#: Each a set of tags a fetched node has: trees that name their species or genus.
TREE_SELECT = (
    ("natural=tree", "species"),
    ("natural=tree", "genus"),
    ("natural=tree", "taxon"),
    ("natural=tree", "species:wikidata"),
)
TREE_KEYS = (
    "natural", "species", "genus", "taxon", "species:wikidata", "genus:wikidata",
    "leaf_type", "leaf_cycle", "height", "diameter_crown",
)  # fmt: skip
#: The role, the fetches and the defaults of the boundaries source (ADR 0142).
BOUNDARY_ROLE = "osm_boundaries"
BOUNDARY_KINDS = ("boundaries", "cells")
LEVELS = (2, 4, 5, 6)
#: Overpass filters of further relations to cut by (none by default).
REGION_FILTERS: tuple[str, ...] = ()
#: The code kept from a containing area, by the name it has in the cache.
CODE_KEYS = {"ISO3166-1": "iso3166_1", "ISO3166-2": "iso3166_2", "ref:gss": "gss"}
#: At most this many cells are asked about, the largest first.
MAX_CELLS = 100
#: Points per ``is_in`` request (the query travels in the URL).
CELLS_PER_GET = 25
#: Cells smaller than this share of the box are slivers of the cut, and are left out.
MIN_CELL_SHARE = 1e-7
#: Margin added to the halo for the query box (m): a way is returned for the nodes it
#: has inside the box, and an Overture segment that only just reaches the halo may be
#: built from a way whose nodes all lie beyond it.
PAD_M = 100.0
#: Decimal places kept on outline coordinates (about a centimetre).
COORD_DP = 7


class OverpassError(RuntimeError):
    """A response that cannot be used: a ``remark``, or not Overpass JSON."""


def _filters(select: Iterable[str]) -> list[str]:
    out = []
    for item in select:
        key, _, value = item.partition("=")
        out.append(f'["{key}"="{value}"]' if value else f'["{key}"]')
    return out


def query_text(
    kind: str, bbox: tuple[float, float, float, float], date: str, p: Mapping[str, Any]
) -> str:
    """The Overpass QL of one fetch. ``bbox`` is (west, south, east, north)."""
    w, s, e, n = bbox
    box = f"({s},{w},{n},{e})"
    head = f'[out:json][timeout:{int(p.get("timeout_s", 120))}][date:"{date}"];'
    if kind == "roads":
        return f'{head}way["highway"]{box};out tags meta;'
    if kind == "trees":
        nodes = "".join(
            "node" + "".join(_filters(tags)) + box + ";"
            for tags in p.get("tree_select", TREE_SELECT)
        )
        return f"{head}({nodes});out meta;"
    if kind in BOUNDARY_KINDS:
        levels = "|".join(str(int(v)) for v in p.get("levels", LEVELS))
        admin = f'["boundary"="administrative"]["admin_level"~"^({levels})$"]'
        filters = [admin, *p.get("region_filters", REGION_FILTERS)]
        if kind == "boundaries":  # no ``meta``: nothing about contributors is sent at all
            rels = "".join(f"rel{f}{box};" for f in filters)
            return f"{head}({rels});way(r){box};out geom;"
        areas = "".join(f"area.a{f};" for f in filters)
        return f"[out:json][timeout:{int(p.get('timeout_s', 120))}];" + "".join(  # not dated
            f"is_in({lat},{lon})->.a;({areas});out tags;out count;" for lon, lat in p["points"]
        )
    parts = "".join(
        f"{t}{f}{box};"
        for f in _filters(p.get("area_select", AREA_SELECT))
        for t in ("way", "relation")
    )
    return f"{head}({parts});out geom meta;"


def _line(geometry: Any) -> list[list[float]]:
    return [
        [round(float(pt["lon"]), COORD_DP), round(float(pt["lat"]), COORD_DP)]
        for pt in geometry or []
        if pt is not None
    ]


def clean(kind: str, raw: Mapping[str, Any], keys: Iterable[str]) -> dict[str, Any]:
    """The part of a response that is cached: per element its type (``w`` or ``r``),
    id, version, the tags in ``keys`` and, for areas, the outline; sorted by type and
    id. Everything else, the contributor's name and id included, is dropped.

    A relation keeps the outlines of its way members with their roles and its ``type``
    tag (the features stage builds multipolygons and leaves the other types out).
    """
    if "elements" not in raw:
        raise OverpassError("the response is not Overpass JSON")
    if raw.get("remark"):
        raise OverpassError(f"Overpass remark: {str(raw['remark'])[:200]}")
    if kind == "boundaries":
        ways = [
            {"type": "w", "id": int(el["id"]), "geometry": _line(el.get("geometry"))}
            for el in raw["elements"]
            if el.get("type") == "way"
        ]
        ways.sort(key=lambda r: int(r["id"]))  # type: ignore[call-overload]
        return {"kind": kind, "elements": ways}
    if kind == "cells":
        return {"kind": kind, "elements": _containers(raw["elements"], list(keys))}
    keep = set(keys)
    if kind == "trees":
        return {"kind": kind, "elements": _trees(raw["elements"], keep)}
    out = []
    for el in raw["elements"]:
        t = {"way": "w", "relation": "r"}.get(el.get("type"))
        if t is None:
            continue
        tags = el.get("tags") or {}
        row: dict[str, Any] = {
            "type": t,
            "id": int(el["id"]),
            "version": int(el.get("version", 0)),
            "tags": {k: str(tags[k]) for k in sorted(tags) if k in keep},
        }
        if kind == "areas":
            if t == "w":
                row["geometry"] = _line(el.get("geometry"))
            else:
                row["relation"] = str(tags.get("type", ""))
                row["members"] = [
                    {"role": str(m.get("role", "")), "geometry": _line(m.get("geometry"))}
                    for m in el.get("members", [])
                    if m.get("type") == "way"
                ]
        out.append(row)
    out.sort(key=lambda r: (r["type"], r["id"]))
    return {"kind": kind, "elements": out}


def _trees(elements: Iterable[Mapping[str, Any]], keep: set[str]) -> list[dict[str, Any]]:
    """Tree nodes: id, version, position and the allow-listed tags, sorted by id (a node
    matched by several selections is kept once)."""
    out: dict[int, dict[str, Any]] = {}
    for el in elements:
        if el.get("type") != "node" or "lat" not in el or "lon" not in el:
            continue
        tags = el.get("tags") or {}
        out[int(el["id"])] = {
            "type": "n",
            "id": int(el["id"]),
            "version": int(el.get("version", 0)),
            "lon": round(float(el["lon"]), COORD_DP),
            "lat": round(float(el["lat"]), COORD_DP),
            "tags": {k: str(tags[k]) for k in sorted(tags) if k in keep},
        }
    return [out[i] for i in sorted(out)]


def _containers(elements: Iterable[Mapping[str, Any]], points: list[Any]) -> list[dict[str, Any]]:
    """Per asked point, the areas that contain it: each ``out count`` element closes
    the answer for one point, in the order asked."""
    out: list[dict[str, Any]] = []
    areas: list[dict[str, Any]] = []
    for el in elements:
        if el.get("type") == "count":
            if len(out) == len(points):
                raise OverpassError("more answers than points in the is_in response")
            areas.sort(key=lambda a: (a["admin_level"], a["id"]))
            out.append({"point": [float(v) for v in points[len(out)]], "areas": areas})
            areas = []
        elif el.get("type") == "area":
            tags = el.get("tags") or {}
            row = {"id": int(el["id"]), "admin_level": str(tags.get("admin_level", ""))}
            row.update({name: str(tags[k]) for k, name in CODE_KEYS.items() if k in tags})
            areas.append(row)
    if len(out) != len(points):
        raise OverpassError(f"{len(out)} answers for {len(points)} points in the is_in response")
    return out


def cells(ways: Iterable[Mapping[str, Any]], bbox: Iterable[float]) -> list[Any]:
    """The cells that boundary lines cut the box into: polygons in CRS84, sorted by the
    point each is asked about (:func:`cell_point`). With no line in the box there is
    one cell, the box. Every line fetched takes part, so an enclave wholly inside the
    box is its own cell. Slivers (under ``MIN_CELL_SHARE`` of the box) are left out.
    """
    import shapely
    from shapely.geometry import LineString, box

    frame = box(*bbox)
    lines = [LineString(w["geometry"]) for w in ways if len(w.get("geometry") or []) >= 2]
    inside = [g for g in (ln.intersection(frame) for ln in lines) if not g.is_empty]
    if not inside:
        return [frame]
    noded = shapely.union_all([frame.boundary, *inside])
    parts = shapely.get_parts(shapely.polygonize(list(shapely.get_parts(noded))))
    out = [g for g in parts if g.area >= MIN_CELL_SHARE * frame.area]
    return sorted(out, key=cell_point)


def cell_point(cell: Any) -> tuple[float, float]:
    """The point of a cell that is asked about: inside it, to ``COORD_DP`` places."""
    pt = cell.representative_point()
    return (round(float(pt.x), COORD_DP), round(float(pt.y), COORD_DP))


def dumps(content: Mapping[str, Any]) -> bytes:
    """The cached bytes of cleaned content (stable: sorted keys, no spaces)."""
    return (json.dumps(content, sort_keys=True, separators=(",", ":")) + "\n").encode()


def read(path: Path) -> list[dict[str, Any]]:
    """The elements of a cached file."""
    return list(json.loads(path.read_text(encoding="utf-8"))["elements"])


def _keys(kind: str, p: Mapping[str, Any]) -> tuple[Any, ...]:
    if kind == "cells":  # the points asked about, which the answers are matched to
        return tuple(p.get("points", ()))
    if kind == "boundaries":
        return ()
    if kind == "roads":
        return tuple(p.get("road_keys", ROAD_KEYS))
    if kind == "trees":
        return tuple(p.get("tree_keys", TREE_KEYS))
    return tuple(p.get("area_keys", AREA_KEYS))


def _file(ctx: Context, desc_id: str, date: str, kind: str, bbox: Iterable[float]) -> Path:
    box = hashlib.sha256(json.dumps(list(bbox), separators=(",", ":")).encode()).hexdigest()[:12]
    return ctx.source_dir(desc_id, date.replace(":", "")) / f"{kind}-{box}.json"


class Overpass:
    def _fetch(self, kind: str, bbox: Any, date: str, p: Mapping[str, Any], ctx: Context) -> bytes:
        ctx.downloads.append(f"overpass:{kind}@{date}")
        points = list(p.get("points", ())) if kind == "cells" else []
        chunks = [points[i : i + CELLS_PER_GET] for i in range(0, len(points), CELLS_PER_GET)]
        raw: dict[str, Any] = {"elements": []}
        parts: list[list[Any] | None] = [*chunks] if chunks else [None]
        for part in parts:
            q = query_text(kind, bbox, date, p if part is None else {**p, "points": part})
            got = json.loads(ctx.http.get_bytes(f"{p.get('endpoint', ENDPOINT)}?data={quote(q)}"))
            if "elements" not in got or got.get("remark"):
                raw = got
                break
            raw["elements"] += got["elements"]
        return dumps(clean(kind, raw, _keys(kind, p)))

    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = dict(desc.params)
        date = str(p.get("date") or ctx.now()[:16] + ":00Z")
        pad = float(p.get("pad_m", PAD_M))
        bbox = tuple(round(v, 6) for v in ctx.aoi.halo_crs84(ctx.halo_m + pad).bounds)
        boundaries = desc.role == BOUNDARY_ROLE
        trees = desc.role == TREE_ROLE
        assets, counts = [], {}
        extra: dict[str, Any] = {}
        for kind in BOUNDARY_KINDS if boundaries else TREE_KINDS if trees else KINDS:
            data = self._fetch(kind, bbox, date, p, ctx)
            if kind == "boundaries":  # the cells to ask about, the largest first
                found = cells(json.loads(data)["elements"], bbox)
                asked = sorted(found, key=lambda c: -c.area)[:MAX_CELLS]
                p["points"] = extra["points"] = sorted(list(cell_point(c)) for c in asked)
                extra["cells_left_out"] = len(found) - len(asked)
                if len(found) > len(asked):
                    log.warning(
                        "overpass: more boundary cells than are asked about; the smallest "
                        "get no codes",
                        source=desc.id, aoi=ctx.aoi.aoi_id, cells=len(found), asked=len(asked),
                    )  # fmt: skip
            dest = _file(ctx, desc.id, date, kind, bbox)
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            counts[kind] = len(json.loads(data)["elements"])
            assets.append(
                LockedAsset(
                    id=kind, path=ctx.rel(dest), sha256=hashlib.sha256(data).hexdigest(),
                    size=len(data), checksum_source="download", role="data",
                )
            )  # fmt: skip
        if not (boundaries or trees) and counts["roads"] == 0:
            raise OverpassError(f"{desc.id}: no roads in the area at {date}")
        log.info("overpass resolved", source=desc.id, date=date, **counts)
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, {"date": date, "keys": _key_digest(p, trees=trees)}),
                "query": {
                    "date": date,
                    "bbox_crs84": list(bbox),
                    "halo_m": ctx.halo_m,
                    "pad_m": pad,
                    "elements": counts,
                    **extra,
                },
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        date = str(entry.query["date"])
        bbox = tuple(entry.query["bbox_crs84"])
        out = []
        params = as_locked(dict(desc.params), str(entry.version.get("keys", "")))
        if "points" in entry.query:  # the same points are asked about again
            params["points"] = [tuple(pt) for pt in entry.query["points"]]
        for a in entry.assets:
            dest = _file(ctx, desc.id, date, a.id, bbox)
            if dest.is_file() and a.sha256 and sha256_file(dest) == a.sha256:
                out.append(a.model_copy(update={"path": ctx.rel(dest)}))
                continue
            try:
                data = self._fetch(a.id, bbox, date, params, ctx)
            except Exception as exc:
                raise SourceUnavailableError(
                    f"{desc.id}: could not fetch the {a.id} again as at {date} "
                    f"({type(exc).__name__}: {str(exc)[:160]}). Restore the cached file or "
                    "make the lock again."
                ) from None
            had = int(dict(entry.query.get("elements", {})).get(a.id, 0))
            if hashlib.sha256(data).hexdigest() != a.sha256:
                now = len(json.loads(data)["elements"])
                raise SourceUnavailableError(
                    f"{desc.id}: Overpass no longer returns the locked {a.id} as at {date} "
                    f"({now} elements, the lock has {had}). Restore the cached file or make "
                    "the lock again; live data is never used in its place."
                )
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
            out.append(a.model_copy(update={"path": ctx.rel(dest)}))
        return entry.model_copy(update={"assets": out})


def as_locked(p: dict[str, Any], locked: str) -> dict[str, Any]:
    """``p`` with the default area keys the lock was made with: when the lock's key digest
    is not today's but matches an earlier default (:data:`OLDER_AREA_KEYS`), those keys,
    so the file is fetched again exactly as locked. Otherwise ``p`` unchanged (a lock
    with keys of its own, or with today's)."""
    if not locked or "area_keys" in p or _key_digest(p) == locked:
        return p
    for keys in OLDER_AREA_KEYS:
        if _key_digest({**p, "area_keys": keys}) == locked:
            return {**p, "area_keys": keys}
    return p


def _key_digest(p: Mapping[str, Any], *, trees: bool = False) -> str:
    """A short digest of what is selected and kept, so a changed allow-list is a new
    version of the source."""
    if trees:
        spec_t = {
            "tree_keys": sorted(_keys("trees", p)),
            "tree_select": sorted(list(t) for t in p.get("tree_select", TREE_SELECT)),
        }
        return hashlib.sha256(json.dumps(spec_t, sort_keys=True).encode()).hexdigest()[:12]
    spec = {
        "road_keys": sorted(_keys("roads", p)),
        "area_keys": sorted(_keys("areas", p)),
        "area_select": sorted(p.get("area_select", AREA_SELECT)),
    }
    if "levels" in p or "region_filters" in p:
        spec["levels"] = sorted(str(v) for v in p.get("levels", LEVELS))
        spec["region_filters"] = sorted(p.get("region_filters", REGION_FILTERS))
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
