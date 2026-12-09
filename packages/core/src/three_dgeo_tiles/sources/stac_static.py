"""``stac_static``: a static STAC collection on S3 (LINZ elevation/imagery, plan §6.1 step 3).

resolve:
1. read ``collection.json``; fetch ``capture-area.geojson`` and reject the collection
   if it covers less than ``min_coverage`` of the AOI;
2. choose candidate items: from NZTopo50 sheet names when ``sheet_scale`` is given
   (verified naming, see :mod:`.nztiles`), else every item link;
3. keep items whose geometry intersects the AOI plus halo, and record the asset
   URL and its STAC ``file:checksum``.

acquire: download the assets when ``download`` is true (DEM/DSM); otherwise the
assets stay record-only (imagery COGs are window-read in ``prepare``).
"""

from __future__ import annotations

import json
from typing import Any
from urllib.parse import urljoin

import numpy as np
import shapely
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.crs import CRS84, NZTM
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import multihash_to_sha256
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.nztiles import tiles_in_bounds

log = get_logger(__name__)
_TO_NZTM = Transformer.from_crs(CRS84, NZTM, always_xy=True)


def to_nztm(geom: BaseGeometry) -> BaseGeometry:
    return shapely.transform(
        geom, lambda xy: np.column_stack(_TO_NZTM.transform(xy[:, 0], xy[:, 1]))
    )


def geojson_geometry(doc: dict[str, Any]) -> BaseGeometry:
    if doc.get("type") == "FeatureCollection":
        return shapely.union_all([shapely.geometry.shape(f["geometry"]) for f in doc["features"]])
    if doc.get("type") == "Feature":
        return shapely.geometry.shape(doc["geometry"])
    return shapely.geometry.shape(doc)


def _item_links(collection: dict[str, Any]) -> dict[str, dict[str, Any]]:
    """Item id -> link, assuming LINZ's ``./<id>.json`` hrefs."""
    out = {}
    for link in collection.get("links", []):
        if link.get("rel") == "item":
            name = link["href"].rsplit("/", 1)[-1].removesuffix(".json")
            out[name] = link
    return out


def _licensor(collection: dict[str, Any]) -> str | None:
    for p in collection.get("providers", []):
        if "licensor" in p.get("roles", []):
            return str(p["name"])
    return None


class StacStatic:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        coll_url: str = p["collection_url"]
        coll = ctx.http.get_json(coll_url)
        assets: list[LockedAsset] = []

        # 1. capture-area coverage
        coverage = None
        cap = coll.get("assets", {}).get("capture_area")
        if cap is not None:
            cap_url = urljoin(coll_url, cap["href"])
            dest = ctx.source_dir(desc.id, coll["id"]) / "capture-area.geojson"
            expected = cap.get("file:checksum")
            sha, size = ensure_cached(
                cap_url, dest, ctx, sha256=multihash_to_sha256(expected) if expected else None
            )
            area = to_nztm(geojson_geometry(json.loads(dest.read_text(encoding="utf-8"))))
            coverage = area.intersection(ctx.aoi.nztm).area / ctx.aoi.nztm.area
            assets.append(
                LockedAsset(
                    id="capture-area",
                    url=cap_url,
                    path=ctx.rel(dest),
                    sha256=sha,
                    size=size,
                    checksum_source="stac_file_checksum" if expected else "download",
                    stac_file_checksum=expected,
                    role="metadata",
                )
            )
            if coverage < float(p.get("min_coverage", 0.99)):
                raise CoverageError(
                    f"{desc.id}: capture area covers {coverage:.1%} of the AOI "
                    f"(minimum {float(p.get('min_coverage', 0.99)):.0%})"
                )

        # 2. candidate items
        links = _item_links(coll)
        halo = ctx.aoi.halo(ctx.halo_m)
        if "sheet_scale" in p:
            names = [
                t.name
                for t in tiles_in_bounds(halo.bounds, int(p["sheet_scale"]))
                if shapely.box(*t.bounds()).intersects(halo)
            ]
            candidates = [n for n in names if n in links]
        else:
            candidates = sorted(links)
        if not candidates:
            raise CoverageError(f"{desc.id}: no items intersect the AOI")

        # 3. verify each item against its own geometry
        items: list[str] = []
        starts, ends = [], []
        key = p.get("asset_key", "visual")
        for name in candidates:
            item_url = urljoin(coll_url, links[name]["href"])
            item = ctx.http.get_json(item_url)
            if not to_nztm(shapely.geometry.shape(item["geometry"])).intersects(halo):
                continue
            asset = item["assets"][key]
            mh = asset.get("file:checksum")
            assets.append(
                LockedAsset(
                    id=item["id"],
                    url=urljoin(item_url, asset["href"]),
                    sha256=multihash_to_sha256(mh) if mh else None,
                    checksum_source="stac_file_checksum" if mh else "none",
                    stac_file_checksum=mh,
                    role="data",
                )
            )
            items.append(item["id"])
            props = item.get("properties", {})
            if props.get("start_datetime"):
                starts.append(props["start_datetime"])
                ends.append(props.get("end_datetime") or props["start_datetime"])
        if not items:
            raise CoverageError(f"{desc.id}: no item geometry intersects the AOI")

        version: dict[str, Any] = {
            "collection_id": coll["id"],
            "collection_title": coll.get("title"),
            "collection_url": coll_url,
            "licensor": _licensor(coll),
            "items": sorted(items),
        }
        if starts:
            version["capture_start"] = min(starts)
            version["capture_end"] = max(ends)
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {
                    "halo_m": ctx.halo_m,
                    "sheet_scale": p.get("sheet_scale"),
                    "asset_key": key,
                    "download": bool(p.get("download", False)),
                },
                "coverage": None if coverage is None else round(coverage, 6),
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
            name = a.url.rsplit("/", 1)[-1]
            dest = folder / name
            sha, size = ensure_cached(a.url, dest, ctx, sha256=a.sha256, size=a.size)
            out.append(a.model_copy(update={"path": ctx.rel(dest), "sha256": sha, "size": size}))
        return entry.model_copy(update={"assets": out})
