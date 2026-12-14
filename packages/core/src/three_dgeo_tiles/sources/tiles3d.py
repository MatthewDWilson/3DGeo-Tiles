# SPDX-License-Identifier: AGPL-3.0-or-later
"""``tiles3d``: an official 3D Tiles 1.0 building tileset, e.g. the ACT's (ADR 0042).

resolve walks ``tileset.json`` from the root, following external tilesets (content
URIs ending ``.json``) only where a tile's ``region`` bounding volume meets the AOI plus
halo, and locks the *leaf* content tiles (b3dm or glb) that meet it. With REPLACE
refinement the leaves together hold every building once at full detail. The version
pins the tileset URL and its ``asset.tilesetVersion``. Coverage is the share of the
AOI under the leaves' regions.

acquire downloads the leaves into the raw cache; the publisher gives no checksums,
so the lock records the sha256 of the first download (``checksum_source: download``).
The cache folder is named after ``asset.tilesetVersion``, or, for a tileset without
one (swissBUILDINGS3D), after a short hash of the tileset URL (:func:`cache_folder`).

Heights: ``params.height_reference: orthometric`` records that the content's heights
are in the descriptor's ``vertical_crs`` although 3D Tiles expects ellipsoidal ones
(the ACT tileset, spike in ADR 0042); the buildings stage corrects them.
"""

from __future__ import annotations

import hashlib
import math
from typing import Any
from urllib.parse import urljoin

import shapely
import shapely.ops

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

MAX_TILESETS = 2000
CONTENT_SUFFIXES = (".b3dm", ".glb")


def _uri(tile: dict[str, Any]) -> str | None:
    content = tile.get("content") or {}
    uri = content.get("uri") or content.get("url")
    return str(uri) if uri else None


def region_box(tile: dict[str, Any]) -> shapely.Geometry | None:
    """A tile's ``region`` (radians) as a CRS84 box; None for other volume types."""
    r = (tile.get("boundingVolume") or {}).get("region")
    if not r:
        return None
    w, s, e, n = (math.degrees(v) for v in r[:4])
    return shapely.box(w, s, e, n)


def leaf_contents(
    fetch: Any,
    url: str,
    area: shapely.Geometry,
    budget: list[int],
    extents: list[shapely.Geometry] | None = None,
    top: bool = True,
) -> list[tuple[str, shapely.Geometry]]:
    """``(content URL, CRS84 box)`` of every leaf content tile meeting ``area``.

    ``extents`` collects the root regions of the external tilesets visited: the
    extent the publisher declares for each part (leaf regions hug the buildings, so
    parks and rivers fall between them).
    """
    if budget[0] <= 0:
        raise CoverageError(f"more than {MAX_TILESETS} external tilesets")
    budget[0] -= 1
    doc = fetch(url)
    out: list[tuple[str, shapely.Geometry]] = []
    if extents is not None and not top:
        root_box = region_box(doc["root"])
        if root_box is not None:
            extents.append(root_box)

    def walk(tile: dict[str, Any], parent_box: shapely.Geometry | None) -> None:
        box = region_box(tile) or parent_box
        if box is not None and not box.intersects(area):
            return
        uri = _uri(tile)
        children = tile.get("children") or []
        if uri and uri.endswith(".json"):
            out.extend(leaf_contents(fetch, urljoin(url, uri), area, budget, extents, top=False))
        elif uri and not children and uri.endswith(CONTENT_SUFFIXES):
            if box is None:
                raise CoverageError(f"{url}: content tile {uri} has no region volume")
            out.append((urljoin(url, uri), box))
        for child in children:
            walk(child, box)

    walk(doc["root"], None)
    return out


def cache_folder(version: dict[str, Any]) -> str:
    """The raw-cache folder name for a locked tileset version.

    ``tilesetVersion`` when the publisher declares one; otherwise ``url-`` and the first
    12 hex digits of the tileset URL's sha256, never the string ``None``.
    """
    tv = version.get("tileset_version")
    if tv not in (None, ""):
        return str(tv)
    url = str(version["tileset_url"])
    return "url-" + hashlib.sha256(url.encode("utf-8")).hexdigest()[:12]


class Tiles3d:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        url = str(p["tileset_url"])
        root = ctx.http.get_json(url)
        area = ctx.aoi.halo_crs84(ctx.halo_m)
        extents: list[shapely.Geometry] = []
        leaves = leaf_contents(ctx.http.get_json, url, area, [MAX_TILESETS], extents)
        if not leaves:
            raise CoverageError(f"{desc.id}: no content tiles meet the AOI")
        leaves = sorted(set(leaves), key=lambda t: t[0])
        to_proj = crs.to_projected("OGC:CRS84")
        declared = extents or [b for _, b in leaves]
        boxes = [shapely.ops.transform(lambda x, y: to_proj.transform(x, y), b) for b in declared]
        aoi = ctx.aoi.nztm
        coverage = shapely.union_all(boxes).intersection(aoi).area / aoi.area
        minimum = float(p.get("min_coverage", 0.99))
        if coverage < minimum:
            raise CoverageError(f"{desc.id}: covers {coverage:.1%} of the AOI")
        base = url.rsplit("/", 1)[0] + "/"
        assets = [
            LockedAsset(id=u.removeprefix(base), url=u, checksum_source="download")
            for u, _ in leaves
        ]
        version = {
            "tileset_url": url,
            "tileset_version": (root.get("asset") or {}).get("tilesetVersion"),
            "asset_version": (root.get("asset") or {}).get("version"),
            "tiles": len(assets),
        }
        log.info("tiles3d resolved", source=desc.id, tiles=len(assets), coverage=coverage)
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {
                    "halo_m": ctx.halo_m,
                    "height_reference": str(p.get("height_reference", "ellipsoidal")),
                    "id_property": str(p.get("id_property", "id")),
                    "priority": int(p.get("priority", 1)),
                },
                "coverage": round(coverage, 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        folder = ctx.source_dir(desc.id, cache_folder(entry.version))
        out = []
        for a in entry.assets:
            assert a.url is not None
            dest = folder / a.id
            sha, size = ensure_cached(a.url, dest, ctx, sha256=a.sha256, size=a.size)
            out.append(a.model_copy(update={"path": ctx.rel(dest), "sha256": sha, "size": size}))
        return entry.model_copy(update={"assets": out})
