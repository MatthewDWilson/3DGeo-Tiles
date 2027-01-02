# SPDX-License-Identifier: AGPL-3.0-or-later
"""``tnm``: products from the USGS National Map (TNM) Access API (ADR 0065).

The API (``tnmaccess.nationalmap.gov/api/v1/products``, no key) lists the products of a
dataset meeting a CRS84 box, each with a download URL, size and publication date. The
3DEP 1 m DEM tiles (10 km squares of UTM) are served from the ``prd-tnm`` S3 bucket.

resolve: the products of ``dataset`` meeting the AOI plus halo whose title matches
``title_regex`` (one project, so the tiles are of one survey); their footprints must
cover the AOI. acquire: download each (sha256 recorded on first download).
"""

from __future__ import annotations

import re
from urllib.parse import urlencode

import shapely

from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.stac_static import to_nztm

API = "https://tnmaccess.nationalmap.gov/api/v1/products"


class Tnm:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        dataset = str(p["dataset"])
        rx = re.compile(str(p["title_regex"]))
        bbox = ctx.aoi.halo_crs84(ctx.halo_m).bounds
        query = urlencode(
            {
                "datasets": dataset,
                "bbox": ",".join(f"{v:.6f}" for v in bbox),
                "max": 200,
                "outputFormat": "JSON",
            }
        )
        doc = ctx.http.get_json(f"{p.get('api_url', API)!s}?{query}")
        items = [it for it in doc.get("items", []) if rx.search(str(it.get("title", "")))]
        if not items:
            raise CoverageError(f"{desc.id}: no {dataset} product matches {rx.pattern!r}")
        halo = ctx.aoi.halo(ctx.halo_m)
        assets: list[LockedAsset] = []
        kept: list[shapely.Geometry] = []
        dates: set[str] = set()
        for it in sorted(items, key=lambda i: str(i["downloadURL"])):
            bb = it["boundingBox"]
            geom = to_nztm(shapely.box(bb["minX"], bb["minY"], bb["maxX"], bb["maxY"]))
            if not geom.intersects(halo):
                continue
            url = str(it["downloadURL"])
            assets.append(
                LockedAsset(
                    id=url.rsplit("/", 1)[-1],
                    url=url,
                    size=it.get("sizeInBytes"),
                    role="data",
                )
            )
            kept.append(geom)
            dates.add(str(it.get("publicationDate", "")))
        aoi = ctx.aoi.nztm
        coverage = shapely.union_all(kept).intersection(aoi).area / aoi.area
        if coverage < float(p.get("min_coverage", 0.99)):
            raise CoverageError(f"{desc.id}: {dataset} covers {coverage:.1%} of the AOI")
        version = {
            "dataset": dataset,
            "title_regex": rx.pattern,
            "items": [a.id for a in assets],
            "publication_dates": sorted(dates),
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "bbox_crs84": [round(v, 6) for v in bbox]},
                "coverage": round(min(coverage, 1.0), 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        folder = ctx.source_dir(desc.id, "tnm")
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            dest = folder / a.id
            sha, size = ensure_cached(a.url, dest, ctx, sha256=a.sha256, size=a.size)
            out.append(
                a.model_copy(
                    update={
                        "path": ctx.rel(dest),
                        "sha256": sha,
                        "size": size,
                        "checksum_source": "download",
                    }
                )
            )
        return entry.model_copy(update={"assets": out})
