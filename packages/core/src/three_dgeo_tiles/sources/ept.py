# SPDX-License-Identifier: AGPL-3.0-or-later
"""``ept``: square tiles of an Entwine Point Tiles (EPT) point cloud (ADR 0065).

USGS 3DEP publishes its point clouds as EPT on AWS (``usgs-lidar-public``), reprojected
to Web Mercator (EPSG:3857) with the heights left as delivered (NAVD88 metres for the
Pima County 2021 survey; checked against the ground height in Tucson, ADR 0065). The
original LAZ tiles are served from a slow host; the EPT answers range reads in seconds.

resolve: the ``ept.json`` (its sha256 identifies the version) and one asset per square
tile of the region's CRS (``tile_m``) meeting the AOI plus halo.
acquire: for each tile, read the EPT inside the tile's Web Mercator bounds, reproject
to the region's CRS, keep the points inside the tile (half-open, so no point is in two
tiles), sort them by every coordinate, and write a LAZ with a fixed header date. The
extract is then byte-reproducible (checked twice in the spike), and the lock records
its sha256 like any file.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Any

import numpy as np
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

#: The sort keys, last one first (``np.lexsort``): GPS time, then position, then the rest.
SORT_KEYS = ("Intensity", "ReturnNumber", "Z", "Y", "X", "GpsTime")


def tile_name(x0: float, y0: float, tile_m: int) -> str:
    """``ept_<x km>_<y km>.laz`` from the tile's lower-left corner (metres)."""
    return f"ept_{int(x0) // 1000:04d}_{int(y0) // 1000:05d}_{tile_m}.laz"


def tiles_for(bounds: tuple[float, float, float, float], tile_m: int) -> list[tuple[int, int]]:
    """Lower-left corners of the ``tile_m`` squares that meet ``bounds``."""
    x0 = math.floor(bounds[0] / tile_m) * tile_m
    y0 = math.floor(bounds[1] / tile_m) * tile_m
    xs = range(x0, math.ceil(bounds[2] / tile_m) * tile_m, tile_m)
    ys = range(y0, math.ceil(bounds[3] / tile_m) * tile_m, tile_m)
    return [(x, y) for x in xs for y in ys]


def sort_points(a: Any) -> Any:
    keys = [a[k] for k in SORT_KEYS if k in (a.dtype.names or ())]
    return a[np.lexsort(keys)] if keys else a


def extract_tile(
    ept_url: str, x0: float, y0: float, tile_m: int, out_srs: str, dest: Path, threads: int = 8
) -> int:
    """Write the EPT's points in the tile ``[x0, x0+tile_m) x [y0, y0+tile_m)`` (region
    CRS) to ``dest`` as LAZ. Returns the number of points."""
    import pdal
    from pyproj import Transformer

    horizontal = out_srs.split("+")[0]
    to_merc = Transformer.from_crs(horizontal, "EPSG:3857", always_xy=True)
    box = shapely.box(x0, y0, x0 + tile_m, y0 + tile_m).segmentize(tile_m / 16)
    xs, ys = to_merc.transform(*np.asarray(box.exterior.coords).T)
    pad = 2.0  # metres of Web Mercator, so edge points are read and then cut exactly
    b = f"([{min(xs) - pad},{max(xs) + pad}],[{min(ys) - pad},{max(ys) + pad}])"
    reader = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.ept", "filename": ept_url, "bounds": b, "threads": threads},
                {"type": "filters.reprojection", "in_srs": "EPSG:3857", "out_srs": horizontal},
            ]
        )
    )
    reader.execute()
    a = reader.arrays[0]
    inside = (a["X"] >= x0) & (a["X"] < x0 + tile_m) & (a["Y"] >= y0) & (a["Y"] < y0 + tile_m)
    a = sort_points(a[inside])
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.laz")
    writer = pdal.Writer.las(
        filename=str(tmp),
        compression="laszip",
        a_srs=out_srs,
        scale_x=0.01,
        scale_y=0.01,
        scale_z=0.01,
        offset_x=float(x0),
        offset_y=float(y0),
        offset_z=0.0,
        minor_version=4,
        dataformat_id=6,
        creation_year=2000,  # fixed, so the bytes do not depend on the day
        creation_doy=1,
        software_id="3dgeo-tiles ept",
        system_id="3dgeo-tiles",
    ).pipeline(a)
    writer.execute()
    tmp.replace(dest)
    return len(a)


class Ept:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        url = str(p["ept_url"])
        tile_m = int(p.get("tile_m", 1000))
        if tile_m % 1000:
            raise ValueError(f"{desc.id}: tile_m must be a multiple of 1000 (tile names are in km)")
        raw = ctx.http.get_bytes(url)
        meta = json.loads(raw)
        if str(meta.get("srs", {}).get("horizontal")) != "3857":
            raise CoverageError(f"{desc.id}: expected an EPT in EPSG:3857, got {meta.get('srs')}")
        halo = ctx.aoi.halo(ctx.halo_m)
        # Coverage: the EPT's conforming bounds (Web Mercator) against the AOI.
        bc = meta["boundsConforming"]
        merc = shapely.box(bc[0], bc[1], bc[3], bc[4]).segmentize(500.0)
        from pyproj import Transformer

        to_region = Transformer.from_crs("EPSG:3857", crs.horizontal_crs(), always_xy=True)
        ext = shapely.transform(
            merc, lambda xy: np.column_stack(to_region.transform(xy[:, 0], xy[:, 1]))
        )
        aoi = ctx.aoi.nztm
        coverage = ext.intersection(aoi).area / aoi.area
        if coverage < float(p.get("min_coverage", 0.99)):
            raise CoverageError(f"{desc.id}: the EPT covers {coverage:.1%} of the AOI")
        assets = [
            LockedAsset(id=tile_name(x, y, tile_m), url=url, role="data")
            for x, y in tiles_for(halo.bounds, tile_m)
            if shapely.box(x, y, x + tile_m, y + tile_m).intersects(halo)
        ]
        version = {
            "ept_url": url,
            "ept_json_sha256": hashlib.sha256(raw).hexdigest(),
            "points": meta.get("points"),
            "tile_m": tile_m,
            "tiles": len(assets),
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "tiles": f"{tile_m} m squares of the region CRS"},
                "coverage": round(min(coverage, 1.0), 6),
                "assets": sorted(assets, key=lambda a: a.id),
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        v = entry.version
        tile_m = int(v["tile_m"])
        if not desc.vertical_crs:
            raise ValueError(f"{desc.id}: the ept adapter needs vertical_crs")
        out_srs = f"{crs.horizontal_crs()}+{desc.vertical_crs.split(':')[1]}"
        folder = ctx.source_dir(desc.id, str(v["ept_json_sha256"])[:16])
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            parts = Path(a.id).stem.split("_")  # ept_<xkm>_<ykm>_<tile_m>
            x0, y0 = int(parts[1]) * 1000, int(parts[2]) * 1000
            dest = folder / a.id
            if not (dest.is_file() and a.sha256 and sha256_file(dest) == a.sha256):
                ctx.downloads.append(f"{a.url}#{a.id}")
                n = extract_tile(a.url, x0, y0, tile_m, out_srs, dest)
                log.info("ept_tile", source=desc.id, tile=a.id, points=n)
            sha = sha256_file(dest)
            if a.sha256 and sha != a.sha256:
                raise ChecksumError(
                    f"{desc.id}: {a.id}: the extract's sha256 differs from the lock"
                )
            out.append(
                a.model_copy(
                    update={
                        "path": ctx.rel(dest),
                        "sha256": sha,
                        "size": dest.stat().st_size,
                        "checksum_source": "download",
                    }
                )
            )
        return entry.model_copy(update={"assets": out})
