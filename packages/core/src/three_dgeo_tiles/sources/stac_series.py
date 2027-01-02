# SPDX-License-Identifier: AGPL-3.0-or-later
"""``stac_series``: a time series of satellite scenes from a STAC API (ADR 0067).

Used for Sentinel-2 L2A on Earth Search (Element 84; public COGs, no keys, no signing).

resolve:
1. ``GET <api>/search?collections=<c>&bbox=<AOI + halo, CRS84>&datetime=<range>``,
   following ``next`` links;
2. keep items whose cloud cover is at most ``max_cloud`` and whose footprint contains the
   whole AOI plus halo (one granule per scene, no mosaics);
3. keep one item per acquisition date: the lowest cloud cover, ties by item ID;
4. lock the assets named in ``assets`` (e.g. green, nir, scl) of every kept item;
   fail if fewer than ``min_scenes`` dates remain.

acquire: nothing. The assets stay record-only; ``prepare`` reads AOI windows from the
COGs. The publisher gives no checksums, so the lock pins the item IDs and URLs.
"""

from __future__ import annotations

from typing import Any
from urllib.parse import urlencode

import shapely

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.stac_static import to_nztm

log = get_logger(__name__)

MAX_PAGES = 100


def search_series(
    ctx: Context, api: str, collection: str, bbox: tuple[float, ...], datetime: str, limit: int
) -> list[dict[str, Any]]:
    """Every item of ``collection`` meeting ``bbox`` (CRS84) in ``datetime``, across pages."""
    query = urlencode(
        {
            "collections": collection,
            "bbox": ",".join(f"{v:.7f}" for v in bbox),
            "datetime": datetime,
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
        url = next(
            (
                ln["href"]
                for ln in page.get("links", [])
                if ln.get("rel") == "next" and ln.get("method", "GET") == "GET"
            ),
            None,
        )
    raise CoverageError(f"{collection}: more than {MAX_PAGES} pages of search results")


def pick_scenes(
    items: list[dict[str, Any]], area: shapely.Geometry, max_cloud: float
) -> list[dict[str, Any]]:
    """One item per date whose footprint contains ``area`` (projected), cloud <= max."""
    best: dict[str, tuple[float, str, dict[str, Any]]] = {}
    for item in items:
        props = item.get("properties", {})
        cloud = props.get("eo:cloud_cover")
        if cloud is None or float(cloud) > max_cloud:
            continue
        if not to_nztm(shapely.geometry.shape(item["geometry"])).contains(area):
            continue
        date = str(props.get("datetime", ""))[:10]
        key = (float(cloud), item["id"])
        if date not in best or key < best[date][:2]:
            best[date] = (float(cloud), item["id"], item)
    return [best[d][2] for d in sorted(best)]


class StacSeries:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        api: str = p["api_url"]
        collection: str = p["collection"]
        keys: list[str] = list(p["assets"])
        halo = ctx.aoi.halo(ctx.halo_m)
        bbox = ctx.aoi.halo_crs84(ctx.halo_m).bounds
        dt, limit = str(p["datetime"]), int(p.get("limit", 100))
        found = search_series(ctx, api, collection, bbox, dt, limit)
        chosen = pick_scenes(found, halo, float(p.get("max_cloud", 30)))
        minimum = int(p.get("min_scenes", 10))
        if len(chosen) < minimum:
            raise CoverageError(
                f"{desc.id}: {len(chosen)} scenes cover the AOI with cloud <= "
                f"{p.get('max_cloud', 30)}% (minimum {minimum})"
            )
        assets: list[LockedAsset] = []
        for item in chosen:
            for k in keys:
                if k not in item["assets"]:
                    raise CoverageError(f"{desc.id}: item {item['id']} has no asset {k!r}")
                assets.append(
                    LockedAsset(id=f"{item['id']}.{k}", url=item["assets"][k]["href"], role="data")
                )
        version: dict[str, Any] = {
            "api_url": api,
            "collection_id": collection,
            "datetime": str(p["datetime"]),
            "items": [i["id"] for i in chosen],
            "dates": [str(i["properties"]["datetime"])[:10] for i in chosen],
        }
        log.info("stac_series.resolved", source=desc.id, scenes=len(chosen), found=len(found))
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {
                    "halo_m": ctx.halo_m,
                    "bbox_crs84": [round(v, 7) for v in bbox],
                    "max_cloud": float(p.get("max_cloud", 30)),
                    "assets": keys,
                    "download": False,
                },
                "coverage": 1.0,
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        return entry  # record-only: prepare reads AOI windows from the COGs
