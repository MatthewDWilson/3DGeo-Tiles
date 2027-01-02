# SPDX-License-Identifier: AGPL-3.0-or-later
"""``stac_api``: a dynamic STAC API (``/search``), e.g. swisstopo (Europe plan E2, ADR 0040).

resolve:
1. ``GET <api>/search?collections=<c>&bbox=<AOI + halo, CRS84>&limit=<n>``, following
   ``next`` links;
2. group the items by tile (``tile_pattern`` on the item ID gives ``year`` and ``tile``)
   and keep one item per tile: the latest year not after ``max_year``, so one product
   epoch can be pinned (swissALTI3D has 2019, 2020 and 2026 tiles in Zurich);
3. keep items whose geometry meets the AOI plus halo; pick each item's asset whose key
   matches ``asset_regex``, with its checksum (``checksum:multihash`` or
   ``file:checksum``);
4. coverage = the share of the AOI covered by the kept items' geometries.

acquire: as ``stac_static``: download the assets when ``download`` is true, otherwise
they stay record-only (COGs window-read in ``prepare``).
"""

from __future__ import annotations

import re
from typing import Any
from urllib.parse import urlencode

import shapely

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import multihash_to_sha256
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.stac_static import to_nztm

log = get_logger(__name__)

DEFAULT_TILE_PATTERN = r"_(?P<year>\d{4})_(?P<tile>[^_]+)$"
MAX_PAGES = 200


def _checksum(asset: dict[str, Any]) -> str | None:
    mh = asset.get("checksum:multihash") or asset.get("file:checksum")
    return str(mh) if mh else None


def search(
    ctx: Context, api: str, collection: str, bbox: tuple[float, ...], limit: int
) -> list[dict[str, Any]]:
    """Every item of ``collection`` meeting ``bbox`` (CRS84), across pages."""
    query = urlencode(
        {
            "collections": collection,
            "bbox": ",".join(f"{v:.7f}" for v in bbox),
            "limit": limit,
        }
    )
    url: str | None = f"{api.rstrip('/')}/search?{query}"
    items: list[dict[str, Any]] = []
    for _ in range(MAX_PAGES):
        if url is None:
            return items
        page = ctx.http.get_json(url)
        items += page.get("features", [])
        url = next((ln["href"] for ln in page.get("links", []) if ln.get("rel") == "next"), None)
    raise CoverageError(f"{collection}: more than {MAX_PAGES} pages of search results")


def latest_per_tile(
    items: list[dict[str, Any]], pattern: str, max_year: int | None
) -> list[dict[str, Any]]:
    """One item per tile: the latest year not after ``max_year`` (ties: the larger ID)."""
    rx = re.compile(pattern)
    best: dict[str, tuple[int, str, dict[str, Any]]] = {}
    for item in items:
        m = rx.search(item["id"])
        if m is None:
            raise CoverageError(f"item {item['id']!r} does not match tile_pattern {pattern!r}")
        year, tile = int(m["year"]), m["tile"].lower()  # NAIP: "nw" in 2023, "NW" in 2025
        if max_year is not None and year > max_year:
            continue
        key = (year, item["id"])
        if tile not in best or key > best[tile][:2]:
            best[tile] = (year, item["id"], item)
    return [best[t][2] for t in sorted(best)]


class StacApi:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        api: str = p["api_url"]
        collection: str = p["collection"]
        halo = ctx.aoi.halo(ctx.halo_m)
        bbox = ctx.aoi.halo_crs84(ctx.halo_m).bounds
        found = search(ctx, api, collection, bbox, int(p.get("limit", 100)))
        max_year = p.get("max_year")
        chosen = latest_per_tile(
            found,
            str(p.get("tile_pattern", DEFAULT_TILE_PATTERN)),
            None if max_year is None else int(max_year),
        )
        rx = re.compile(str(p["asset_regex"]))
        assets: list[LockedAsset] = []
        kept: list[shapely.Geometry] = []
        years: list[str] = []
        for item in chosen:
            geom = to_nztm(shapely.geometry.shape(item["geometry"]))
            if not geom.intersects(halo):
                continue
            keys = sorted(k for k in item["assets"] if rx.search(k))
            if len(keys) != 1:
                raise CoverageError(
                    f"{desc.id}: item {item['id']} has {len(keys)} assets matching "
                    f"{rx.pattern!r} (need exactly one)"
                )
            asset = item["assets"][keys[0]]
            mh = _checksum(asset)
            assets.append(
                LockedAsset(
                    id=item["id"],
                    url=asset["href"],
                    sha256=multihash_to_sha256(mh) if mh else None,
                    checksum_source="stac_file_checksum" if mh else "none",
                    stac_file_checksum=mh,
                    role="data",
                )
            )
            kept.append(geom)
            years.append(str(item.get("properties", {}).get("datetime", ""))[:4])
        if not assets:
            raise CoverageError(f"{desc.id}: no {collection} items intersect the AOI")
        aoi = ctx.aoi.nztm
        coverage = shapely.union_all(kept).intersection(aoi).area / aoi.area
        minimum = float(p.get("min_coverage", 0.99))
        if coverage < minimum:
            raise CoverageError(
                f"{desc.id}: {collection} items cover {coverage:.1%} of the AOI "
                f"(minimum {minimum:.0%})"
            )
        version: dict[str, Any] = {
            "api_url": api,
            "collection_id": collection,
            "items": sorted(a.id for a in assets),
            "years": sorted(set(years)),
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {
                    "halo_m": ctx.halo_m,
                    "bbox_crs84": [round(v, 7) for v in bbox],
                    "max_year": max_year,
                    "asset_regex": rx.pattern,
                    "download": bool(p.get("download", False)),
                    "assign_crs": bool(p.get("assign_crs", False)),
                },
                "coverage": round(coverage, 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        download = bool(entry.query.get("download", False))
        folder = ctx.source_dir(desc.id, str(entry.version["collection_id"]))
        out = []
        for a in entry.assets:
            if a.url is None or (a.role == "data" and not download):
                out.append(a)
                continue
            dest = folder / a.url.rsplit("/", 1)[-1]
            size_hint = a.size
            if size_hint is None and a.sha256 is None and dest.is_file():
                # an earlier acquire stopped after this file: a dated, immutable asset, so
                # the server's size is enough to reuse it (no second multi-GB download)
                size_hint = ctx.http.head_size(a.url)
            sha, size = ensure_cached(a.url, dest, ctx, sha256=a.sha256, size=size_hint)
            out.append(a.model_copy(update={"path": ctx.rel(dest), "sha256": sha, "size": size}))
        return entry.model_copy(update={"assets": out})
