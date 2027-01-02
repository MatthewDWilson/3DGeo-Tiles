# SPDX-License-Identifier: AGPL-3.0-or-later
"""``grid_tiles``: global rasters published as files on a regular lon/lat grid.

ESA WorldCover (Phase 2 plan B2, ADR 0057) is published as
3°×3° cloud-optimised GeoTIFFs named by their south-west corner, for example
``ESA_WorldCover_10m_2021_v200_S45E171_Map.tif`` covering 171–174°E, 45–42°S.
Tiles that would hold only ocean are not published (HTTP 404).

resolve: the grid cells that the AOI plus halo touches (in CRS84), a HEAD request
per cell for its size; missing cells are recorded in ``version.missing``.
acquire: download each tile, checking size and (once known) sha256.
"""

from __future__ import annotations

import math
from typing import Any

import shapely

from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry, ensure_cached
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import SourceHTTPError
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)


def cell_name(lat: int, lon: int) -> str:
    """``S45E171`` for the cell whose south-west corner is 45°S, 171°E."""
    return f"{'N' if lat >= 0 else 'S'}{abs(lat):02d}{'E' if lon >= 0 else 'W'}{abs(lon):03d}"


def cells(bounds: tuple[float, float, float, float], step: int) -> list[tuple[str, Any]]:
    """Grid cells (name, CRS84 box) that intersect ``bounds`` (lon/lat), sorted by name."""
    x0, y0, x1, y1 = bounds
    out = []
    lat = math.floor(y0 / step) * step
    while lat < y1:
        lon = math.floor(x0 / step) * step
        while lon < x1:
            out.append((cell_name(lat, lon), shapely.box(lon, lat, lon + step, lat + step)))
            lon += step
        lat += step
    return sorted(out, key=lambda c: c[0])


class GridTiles:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        step = int(p.get("grid_deg", 3))
        halo = ctx.aoi.halo_crs84(ctx.halo_m)
        assets: list[LockedAsset] = []
        missing: list[str] = []
        found: list[Any] = []
        for name, box in cells(halo.bounds, step):
            if not box.intersects(halo):
                continue
            url = str(p["url_template"]).format(tile=name)
            try:
                size = ctx.http.head_size(url)
            except SourceHTTPError as exc:
                if "HTTP 404" not in str(exc):
                    raise
                missing.append(name)  # not published: open ocean only
                continue
            found.append(box)
            assets.append(LockedAsset(id=name, url=url, size=size, role="data"))
        if not assets:
            raise CoverageError(f"{desc.id}: no published tile covers the AOI ({missing})")
        aoi84 = ctx.aoi.crs84
        coverage = shapely.union_all(found).intersection(aoi84).area / aoi84.area
        version = {
            "product": str(p["product"]),
            "grid_deg": step,
            "tiles": [a.id for a in assets],
            "missing": missing,
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "intersects": "aoi+halo (CRS84)"},
                "coverage": round(coverage, 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        product = str(entry.version["product"])
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            dest = ctx.source_dir(desc.id, product) / a.url.rsplit("/", 1)[-1]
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
