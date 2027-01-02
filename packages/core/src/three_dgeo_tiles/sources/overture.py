# SPDX-License-Identifier: AGPL-3.0-or-later
"""``overture``: a theme/type extract from a pinned Overture release (plan §6.1 step 4).

resolve: find the release (the STAC catalogue's ``latest`` unless pinned) and its
schema version. acquire: DuckDB (``httpfs`` + ``spatial``) reads the release's
GeoParquet from the anonymous S3 bucket with ``bbox`` predicates over the AOI plus
halo, orders rows by ``id`` and writes one GeoParquet file to the raw cache.

Overture keeps only about two releases (plan C9). The cached extract and its sha256
are what make a build replayable: ``acquire --lock`` reuses the cache and only
re-queries when the file is missing, failing clearly if the release has expired.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import (
    Context,
    SourceUnavailableError,
    base_entry,
)
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, SourceHTTPError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

STAC_ROOT = "https://stac.overturemaps.org"
BUCKET = "s3://overturemaps-us-west-2/release"
S3_REGION = "us-west-2"

log = get_logger(__name__)


def release_glob(release: str, theme: str, type_: str) -> str:
    return f"{BUCKET}/{release}/theme={theme}/type={type_}/*.parquet"


def query_extract(src_glob: str, dest: str, bbox: tuple[float, float, float, float]) -> None:
    """Run the DuckDB extract. Separate so tests can replace it."""
    import duckdb

    xmin, ymin, xmax, ymax = bbox
    con = duckdb.connect()
    try:
        for ext in ("httpfs", "spatial"):
            con.install_extension(ext)
            con.load_extension(ext)
        con.execute(f"SET s3_region='{S3_REGION}'")
        con.execute(
            f"""COPY (
                SELECT * FROM read_parquet('{src_glob}')
                WHERE bbox.xmin < {xmax} AND bbox.xmax > {xmin}
                  AND bbox.ymin < {ymax} AND bbox.ymax > {ymin}
                ORDER BY id
            ) TO '{dest}' (FORMAT parquet, COMPRESSION zstd)"""
        )
    finally:
        con.close()


def extract_name(type_: str, entry: LockEntry) -> str:
    """The cache file name of an extract: its type plus a hash of its query box, so the
    extracts of different AOIs from one release never share a file (ADR 0028)."""
    box = json.dumps(entry.query["bbox_crs84"], separators=(",", ":"))
    return f"{type_}-{hashlib.sha256(box.encode()).hexdigest()[:12]}.parquet"


def cache_path(entry: LockEntry, cache_root: Path) -> Path:
    """Where :meth:`Overture.acquire` caches this entry's extract (see ``source_dir``)."""
    v = entry.version
    provider = entry.source_id.split(".", 1)[0]
    release = str(v["release"]).replace("/", "_")
    return cache_root / provider / entry.source_id / release / extract_name(v["type"], entry)


def _with_path(entry: LockEntry, path: str) -> LockEntry:
    asset = entry.assets[0]
    if asset.path == path:
        return entry
    return entry.model_copy(update={"assets": [asset.model_copy(update={"path": path})]})


def _schema_version(ctx: Context, release: str) -> str | None:
    """The release's schema version, for the record only. None, with a warning, when the
    STAC catalogue has no page for the release: in January 2027 these pages answered 410
    while the data itself was still on S3. A release that has really gone fails in
    ``acquire``, which reads the data."""
    try:
        cat = ctx.http.get_json(f"{STAC_ROOT}/{release}/catalog.json")
    except SourceHTTPError as exc:
        log.warning("overture: no schema version", release=release, reason=str(exc))
        return None
    version = cat.get("schema:version")
    return None if version is None else str(version)


class Overture:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        release = str(p.get("release", "latest"))
        if release == "latest":
            release = str(ctx.http.get_json(f"{STAC_ROOT}/catalog.json")["latest"])
        schema_version = _schema_version(ctx, release)
        theme, type_ = p["theme"], p["type"]
        bbox = tuple(round(v, 6) for v in ctx.aoi.halo_crs84(ctx.halo_m).bounds)
        version = {
            "release": release,
            "schema_version": schema_version,
            "theme": theme,
            "type": type_,
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {
                    "source": release_glob(release, theme, type_),
                    "bbox_crs84": list(bbox),
                    "predicate": "bbox overlaps aoi+halo bounds; ORDER BY id",
                    "halo_m": ctx.halo_m,
                },
                "assets": [LockedAsset(id=f"{theme}/{type_}", role="data")],
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        v = entry.version
        dest = ctx.source_dir(desc.id, str(v["release"])) / extract_name(v["type"], entry)
        asset = entry.assets[0]
        if dest.is_file() and asset.sha256 and sha256_file(dest) == asset.sha256:
            return _with_path(entry, ctx.rel(dest))
        # An extract cached under the old shared name (one per release, overwritten by
        # each AOI) is moved to its own name when it is this lock's.
        old = ctx.cache_root / str(asset.path) if asset.path else None
        if (
            old is not None and old != dest and old.is_file() and asset.sha256
            and sha256_file(old) == asset.sha256
        ):  # fmt: skip
            dest.parent.mkdir(parents=True, exist_ok=True)
            old.replace(dest)
            return _with_path(entry, ctx.rel(dest))
        dest.parent.mkdir(parents=True, exist_ok=True)
        tmp = dest.with_name(dest.name + ".part")
        bbox: Any = tuple(entry.query["bbox_crs84"])
        ctx.downloads.append(str(entry.query["source"]))
        try:
            query_extract(str(entry.query["source"]), str(tmp), bbox)
        except Exception as exc:
            tmp.unlink(missing_ok=True)
            raise SourceUnavailableError(
                f"{desc.id}: could not read Overture release {v['release']} "
                f"({type(exc).__name__}). Overture keeps only ~2 releases; if this one has "
                "expired, restore the cached extract or re-resolve without --lock."
            ) from None
        sha = sha256_file(tmp)
        if asset.sha256 and sha != asset.sha256:
            tmp.unlink()
            raise ChecksumError(
                f"{desc.id}: re-extracted {v['type']} differs from the lock "
                f"(sha256 {sha[:12]}… vs {asset.sha256[:12]}…)"
            )
        tmp.replace(dest)
        log.info(
            "overture extract", source=desc.id, release=v["release"], bytes=dest.stat().st_size
        )
        new = asset.model_copy(
            update={
                "path": ctx.rel(dest),
                "sha256": sha,
                "size": dest.stat().st_size,
                "checksum_source": "download",
            }
        )
        return entry.model_copy(update={"assets": [new]})
