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

Versions (ADR 0087): tileset documents must be 3D Tiles 1.0 or 1.1 (``asset.version``)
with a ``root`` tile; a 3D Tiles 2.0 tileset, a glTF entry document, implicit tiling, or
a leaf of a type not read here (only b3dm and glb are) is a ``CoverageError`` naming the
document, never a silent gap.

Heights: ``params.height_reference: orthometric`` records that the content's heights
are in the descriptor's ``vertical_crs`` although 3D Tiles expects ellipsoidal ones
(the ACT tileset, spike in ADR 0042); the buildings stage corrects them.
"""

from __future__ import annotations

import hashlib
import math
from typing import Any
from urllib.parse import urljoin, urlparse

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
#: Tileset versions read (ADR 0087). 2.0 waits until a publisher switches.
SUPPORTED_VERSIONS = ("1.0", "1.1")
#: Entry documents that are glTF rather than tileset JSON (allowed by 3D Tiles 2.0).
GLTF_SUFFIXES = (".gltf", ".glb")


def _suffix(uri: str) -> str:
    """The lower-case file suffix of a URI, ignoring any query or fragment."""
    path = urlparse(uri).path.lower()
    name = path.rsplit("/", 1)[-1]
    return "." + name.rsplit(".", 1)[-1] if "." in name else ""


def _uris(tile: dict[str, Any]) -> list[str]:
    """A tile's content URIs: ``content`` (``url`` in pre-1.0 tilesets) and 1.1's
    multiple ``contents``."""
    out = []
    for content in [tile.get("content") or {}, *(tile.get("contents") or [])]:
        uri = content.get("uri") or content.get("url")
        if uri:
            out.append(str(uri))
    return out


def check_url(url: str) -> None:
    """Before fetching: a glTF entry document (3D Tiles 2.0) is not read."""
    if _suffix(url) in GLTF_SUFFIXES:
        raise CoverageError(
            f"{url}: a glTF entry document (3D Tiles 2.0) is not supported yet (ADR 0087)"
        )


def check_tileset(url: str, doc: Any) -> None:
    """Raise ``CoverageError`` unless ``doc`` is a 3D Tiles 1.0 or 1.1 tileset JSON."""
    check_url(url)
    if not isinstance(doc, dict) or not isinstance(doc.get("root"), dict):
        gltf = isinstance(doc, dict) and any(k in doc for k in ("scenes", "nodes", "meshes"))
        kind = "a glTF entry document (3D Tiles 2.0)" if gltf else "not a tileset JSON with a root"
        raise CoverageError(f"{url}: {kind}; not supported yet (ADR 0087)")
    version = (doc.get("asset") or {}).get("version")
    if version is None:  # required by the spec; read as 1.0, as before
        log.warning("tileset without asset.version, read as 1.0", url=url)
        return
    if str(version) not in SUPPORTED_VERSIONS:
        raise CoverageError(
            f"{url}: 3D Tiles {version} not supported yet (ADR 0087); "
            f"this release reads {' and '.join(SUPPORTED_VERSIONS)}"
        )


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
    check_url(url)
    doc = fetch(url)
    check_tileset(url, doc)
    out: list[tuple[str, shapely.Geometry]] = []
    if extents is not None and not top:
        root_box = region_box(doc["root"])
        if root_box is not None:
            extents.append(root_box)

    def walk(tile: dict[str, Any], parent_box: shapely.Geometry | None) -> None:
        box = region_box(tile) or parent_box
        if box is not None and not box.intersects(area):
            return
        if "implicitTiling" in tile:
            raise CoverageError(f"{url}: implicit tiling is not supported yet (ADR 0087)")
        children = tile.get("children") or []
        for uri in _uris(tile):
            suffix = _suffix(uri)
            if suffix == ".json":
                out.extend(
                    leaf_contents(fetch, urljoin(url, uri), area, budget, extents, top=False)
                )
            elif children:
                continue  # REPLACE: the leaves below hold the full detail
            elif suffix in CONTENT_SUFFIXES:
                if box is None:
                    raise CoverageError(f"{url}: content tile {uri} has no region volume")
                out.append((urljoin(url, uri), box))
            else:  # skipping it would leave a silent gap inside the declared extent
                raise CoverageError(
                    f"{url}: leaf content {uri} is a type this release does not read "
                    f"({', '.join(CONTENT_SUFFIXES)} only; ADR 0087)"
                )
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
        check_url(url)
        root = ctx.http.get_json(url)
        check_tileset(url, root)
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
