# SPDX-License-Identifier: AGPL-3.0-or-later
"""``http_bulk_tiles``: tiled files listed in a tile index (OpenTopography LAZ, plan §6.1).

resolve: download the tile-index zip (shapefile), keep tiles that intersect the AOI
plus halo, cross-check the AOI tiles against ``expected_aoi_tiles``, HEAD every tile
for its size. acquire: download each tile, checking size and (once known) sha256.

Optional params for national indexes (NRCan CanElevation, ADR 0093): ``index_crs`` (the
index is not in the region's CRS: the bbox is transformed for the read and the tiles
back), ``filter`` (field -> value; keep only matching rows, e.g. one project) and
``suffix`` (a tile's file name is its name plus this, e.g. ``.copc.laz``).
"""

from __future__ import annotations

import warnings
from pathlib import Path
from typing import Any

import pyogrio
import shapely

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)


def _index_path(desc: SourceDescriptor, ctx: Context) -> Path:
    name = str(desc.params["index_url"]).rstrip("/").rsplit("/", 1)[-1]
    return ctx.source_dir(desc.id, str(desc.params["collection"])) / "index" / name


def read_index(path: Path, bounds: tuple[float, float, float, float]) -> Any:
    with warnings.catch_warnings():
        warnings.simplefilter("ignore", UserWarning)  # "Measured 3D Polygon" -> Polygon Z
        return pyogrio.read_dataframe(f"zip://{path}", bbox=bounds)


class HttpBulkTiles:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        index = _index_path(desc, ctx)
        idx_sha, idx_size = ensure_cached(p["index_url"], index, ctx, sha256=None)
        halo = ctx.aoi.halo(ctx.halo_m)
        index_crs = p.get("index_crs")
        if index_crs:
            from pyproj import CRS, Transformer

            from three_dgeo_tiles import crs as crs_mod

            region = crs_mod.horizontal_crs()
            t = Transformer.from_crs(CRS(region), CRS(str(index_crs)), always_xy=True)
            hb = halo.bounds
            df = read_index(index, t.transform_bounds(hb[0], hb[1], hb[2], hb[3], densify_pts=21))
            df = df.set_crs(str(index_crs), allow_override=True).to_crs(region)
        else:
            df = read_index(index, halo.bounds)
        for field, value in (p.get("filter") or {}).items():
            df = df[df[field].astype(str) == str(value)]
        df = df[df.intersects(halo)].sort_values(p.get("name_field", "file_name"))
        if df.empty:
            raise CoverageError(f"{desc.id}: no tiles intersect the AOI")
        name_field = p.get("name_field", "file_name")
        aoi_tiles = sorted(df[df.intersects(ctx.aoi.nztm)][name_field])
        expected = sorted(p.get("expected_aoi_tiles", []))
        if expected and aoi_tiles != expected:
            missing = sorted(set(expected) - set(aoi_tiles))
            extra = sorted(set(aoi_tiles) - set(expected))
            if missing:
                raise CoverageError(f"{desc.id}: expected AOI tiles missing from index: {missing}")
            log.warning("unexpected extra tiles", source=desc.id, extra=extra)
        covered = shapely.union_all(df.geometry.values).intersection(ctx.aoi.nztm).area
        coverage = covered / ctx.aoi.nztm.area
        assets = [
            LockedAsset(
                id="tile_index",
                url=p["index_url"],
                path=ctx.rel(index),
                sha256=idx_sha,
                size=idx_size,
                checksum_source="download",
                role="index",
            )
        ]
        base = p["base_url"].rstrip("/") + "/"
        # ``url_field``: the index gives each tile's URL (collections whose tiles sit in
        # sub-folders, e.g. OpenTopography addenda). It must lie under ``base_url``.
        url_field = p.get("url_field")
        suffix = str(p.get("suffix", ""))
        for name, url in zip(
            (f"{n}{suffix}" for n in df[name_field]),
            df[url_field] if url_field else (base + f"{n}{suffix}" for n in df[name_field]),
            strict=True,
        ):
            if not str(url).startswith(base):
                raise CoverageError(f"{desc.id}: tile URL {url} is not under {base}")
            if str(url).rsplit("/", 1)[-1] != name:
                raise CoverageError(f"{desc.id}: tile URL {url} does not end in {name}")
            assets.append(
                LockedAsset(id=name, url=str(url), size=ctx.http.head_size(str(url)), role="data")
            )
        version = {
            "collection": p["collection"],
            "tile_index_sha256": idx_sha,
            "tiles_in_aoi": len(aoi_tiles),
            "tiles_in_halo": len(df),
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "intersects": "aoi+halo (EPSG:2193)"},
                "coverage": round(coverage, 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        collection = entry.version["collection"]
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            sub = "index" if a.role == "index" else "tiles"
            dest = ctx.source_dir(desc.id, collection) / sub / a.url.rsplit("/", 1)[-1]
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
