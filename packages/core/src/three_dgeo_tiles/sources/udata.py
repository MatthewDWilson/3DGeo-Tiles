# SPDX-License-Identifier: AGPL-3.0-or-later
"""``udata``: a dataset on a udata open-data portal, e.g. data.public.lu (ADR 0042).

udata's API (``GET <api>/datasets/<slug>/``) lists a dataset's resources with their
URLs, sizes and checksums (SHA-1 or MD5). Two ways to pick resources:

- **tile index** (``index_regex``): one resource is a vector tile index (e.g. the ACT's
  LiDAR ``lidar2024-ta.gpkg``) whose features have a link to a resource
  (``link_field``, a ``.../datasets/r/<resource id>`` URL) and a tile name
  (``member_field``). resolve downloads the index, keeps the features meeting the AOI
  plus halo, and locks the resources they link to; their tile names go into
  ``query.members``, so ``prepare`` extracts only those members of each zip.
  Coverage = the share of the AOI under the kept features.
- **single resource** (``resource_regex``): exactly one resource whose title matches,
  e.g. a national COG or a commune's orthophoto. Coverage comes from the raster's
  header, read over HTTP (a few small requests).

acquire downloads the data resources when ``download`` is true (otherwise they stay
record-only and are window-read in ``prepare``), and verifies the publisher's
checksum. The lock records the publisher's checksum and the computed sha256.
"""

from __future__ import annotations

import hashlib
import re
from pathlib import Path
from typing import Any

import geopandas as gpd
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

DEFAULT_API = "https://data.public.lu/api/1"
CHECKSUM_TYPES = ("sha1", "md5", "sha256")


class ChecksumMismatchError(RuntimeError):
    """A downloaded file does not match the publisher's checksum."""


def publisher_checksum(resource: dict[str, Any]) -> str | None:
    """``<type>:<hex>`` from a udata resource, or None."""
    c = resource.get("checksum") or {}
    kind, value = str(c.get("type") or "").lower(), c.get("value")
    return f"{kind}:{str(value).lower()}" if kind in CHECKSUM_TYPES and value else None


def verify_publisher_checksum(path: Path, checksum: str | None) -> None:
    if not checksum:
        return
    kind, expected = checksum.split(":", 1)
    h = hashlib.new(kind)
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1 << 20), b""):
            h.update(block)
    if h.hexdigest() != expected:
        raise ChecksumMismatchError(f"{path.name}: {kind} {h.hexdigest()} != {expected}")


def resource_id(link: str) -> str:
    """The resource id in a ``.../datasets/r/<id>`` link."""
    return link.rstrip("/").rsplit("/", 1)[-1]


def _one(resources: list[dict[str, Any]], pattern: str, what: str) -> dict[str, Any]:
    rx = re.compile(pattern)
    found = [r for r in resources if rx.search(str(r.get("title", "")))]
    if len(found) != 1:
        titles = [r.get("title") for r in found][:5]
        raise CoverageError(f"{what}: {len(found)} resources match {pattern!r} {titles}")
    return found[0]


def _asset(r: dict[str, Any], role: str = "data") -> LockedAsset:
    size = r.get("filesize")
    return LockedAsset(
        id=str(r.get("title") or r["id"]),
        url=str(r["url"]),
        size=int(size) if size else None,
        checksum_source="publisher" if publisher_checksum(r) else "none",
        publisher_checksum=publisher_checksum(r),
        role=role,  # type: ignore[arg-type]
    )


def raster_extent(url: str) -> shapely.Geometry:
    """A raster's footprint in the processing CRS, from its header (over HTTP)."""
    import rasterio
    from shapely.ops import transform

    with rasterio.open(url if Path(url).exists() else f"/vsicurl/{url}") as r:
        box = shapely.box(*r.bounds)
        src = r.crs.to_string()
    if src == crs.horizontal_crs():
        return box
    t = crs.to_projected(src)
    return transform(lambda x, y: t.transform(x, y), box)


class Udata:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        api = str(p.get("api_url", DEFAULT_API)).rstrip("/")
        slug = str(p["dataset"])
        meta = ctx.http.get_json(f"{api}/datasets/{slug}/")
        resources: list[dict[str, Any]] = list(meta.get("resources", []))
        halo = ctx.aoi.halo(ctx.halo_m)
        aoi = ctx.aoi.nztm
        query: dict[str, Any] = {
            "halo_m": ctx.halo_m,
            "download": bool(p.get("download", False)),
            "assign_crs": bool(p.get("assign_crs", False)),
        }
        assets: list[LockedAsset]
        if "index_regex" in p:
            index_res = _one(resources, str(p["index_regex"]), f"{desc.id} index")
            index = _asset(index_res, role="index")
            folder = ctx.source_dir(desc.id, slug)
            dest = folder / str(index.url).rsplit("/", 1)[-1]
            sha, size = ensure_cached(str(index.url), dest, ctx, sha256=None, size=index.size)
            verify_publisher_checksum(dest, index.publisher_checksum)
            index = index.model_copy(update={"path": ctx.rel(dest), "sha256": sha, "size": size})
            tiles = gpd.read_file(dest).to_crs(crs.horizontal_crs())
            tiles = tiles[tiles.intersects(halo)]
            if tiles.empty:
                raise CoverageError(f"{desc.id}: no index tiles meet the AOI")
            by_id = {str(r["id"]): r for r in resources}
            ids = sorted({resource_id(str(v)) for v in tiles[str(p["link_field"])]})
            missing = [i for i in ids if i not in by_id]
            if missing:
                raise CoverageError(f"{desc.id}: index links to unknown resources {missing[:3]}")
            assets = [index] + [_asset(by_id[i]) for i in ids]
            suffix = str(p.get("member_suffix", ""))
            query["members"] = sorted(f"{v}{suffix}" for v in tiles[str(p["member_field"])])
            covered = shapely.union_all(tiles.geometry.values)
        else:
            res = _one(resources, str(p["resource_regex"]), desc.id)
            assets = [_asset(res)]
            covered = raster_extent(str(res["url"]))
            query["resource_regex"] = str(p["resource_regex"])
        coverage = covered.intersection(aoi).area / aoi.area
        minimum = float(p.get("min_coverage", 0.99))
        if coverage < minimum:
            raise CoverageError(
                f"{desc.id}: covers {coverage:.1%} of the AOI (minimum {minimum:.0%})"
            )
        version = {
            "api_url": api,
            "dataset": slug,
            "dataset_id": meta.get("id"),
            "last_modified": meta.get("last_modified"),
            "resources": sorted(a.id for a in assets if a.role == "data"),
        }
        log.info("udata resolved", source=desc.id, resources=len(assets), coverage=coverage)
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": query,
                "coverage": round(coverage, 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        download = bool(entry.query.get("download", False))
        folder = ctx.source_dir(desc.id, str(entry.version["dataset"]))
        out = []
        for a in entry.assets:
            if a.url is None or (a.role == "data" and not download):
                out.append(a)
                continue
            dest = folder / a.url.rsplit("/", 1)[-1]
            sha, size = ensure_cached(a.url, dest, ctx, sha256=a.sha256, size=a.size)
            if a.sha256 is None:
                verify_publisher_checksum(dest, a.publisher_checksum)
            out.append(a.model_copy(update={"path": ctx.rel(dest), "sha256": sha, "size": size}))
        return entry.model_copy(update={"assets": out})
