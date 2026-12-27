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
AREA_KEYS = ("building", "historic", "barrier", "castle_type", "ruins", "name")
KINDS = ("roads", "areas")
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
    keep = set(keys)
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


def dumps(content: Mapping[str, Any]) -> bytes:
    """The cached bytes of cleaned content (stable: sorted keys, no spaces)."""
    return (json.dumps(content, sort_keys=True, separators=(",", ":")) + "\n").encode()


def read(path: Path) -> list[dict[str, Any]]:
    """The elements of a cached file."""
    return list(json.loads(path.read_text(encoding="utf-8"))["elements"])


def _keys(kind: str, p: Mapping[str, Any]) -> tuple[str, ...]:
    if kind == "roads":
        return tuple(p.get("road_keys", ROAD_KEYS))
    return tuple(p.get("area_keys", AREA_KEYS))


def _file(ctx: Context, desc_id: str, date: str, kind: str, bbox: Iterable[float]) -> Path:
    box = hashlib.sha256(json.dumps(list(bbox), separators=(",", ":")).encode()).hexdigest()[:12]
    return ctx.source_dir(desc_id, date.replace(":", "")) / f"{kind}-{box}.json"


class Overpass:
    def _fetch(self, kind: str, bbox: Any, date: str, p: Mapping[str, Any], ctx: Context) -> bytes:
        url = f"{p.get('endpoint', ENDPOINT)}?data={quote(query_text(kind, bbox, date, p))}"
        ctx.downloads.append(f"overpass:{kind}@{date}")
        raw = json.loads(ctx.http.get_bytes(url))
        return dumps(clean(kind, raw, _keys(kind, p)))

    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        date = str(p.get("date") or ctx.now()[:16] + ":00Z")
        pad = float(p.get("pad_m", PAD_M))
        bbox = tuple(round(v, 6) for v in ctx.aoi.halo_crs84(ctx.halo_m + pad).bounds)
        assets, counts = [], {}
        for kind in KINDS:
            data = self._fetch(kind, bbox, date, p, ctx)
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
        if counts["roads"] == 0:
            raise OverpassError(f"{desc.id}: no roads in the area at {date}")
        log.info("overpass resolved", source=desc.id, date=date, **counts)
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, {"date": date, "keys": _key_digest(p)}),
                "query": {
                    "date": date,
                    "bbox_crs84": list(bbox),
                    "halo_m": ctx.halo_m,
                    "pad_m": pad,
                    "elements": counts,
                },
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        date = str(entry.query["date"])
        bbox = tuple(entry.query["bbox_crs84"])
        out = []
        for a in entry.assets:
            dest = _file(ctx, desc.id, date, a.id, bbox)
            if dest.is_file() and a.sha256 and sha256_file(dest) == a.sha256:
                out.append(a.model_copy(update={"path": ctx.rel(dest)}))
                continue
            try:
                data = self._fetch(a.id, bbox, date, desc.params, ctx)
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


def _key_digest(p: Mapping[str, Any]) -> str:
    """A short digest of what is selected and kept, so a changed allow-list is a new
    version of the source."""
    spec = {
        "road_keys": sorted(_keys("roads", p)),
        "area_keys": sorted(_keys("areas", p)),
        "area_select": sorted(p.get("area_select", AREA_SELECT)),
    }
    return hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest()[:12]
