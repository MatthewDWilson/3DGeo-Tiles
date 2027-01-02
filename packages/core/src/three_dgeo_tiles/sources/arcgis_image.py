# SPDX-License-Identifier: AGPL-3.0-or-later
"""``arcgis_image``: orthophoto chunks exported from an ArcGIS ImageServer.

Ontario's DRAPE 2024 (16 cm, RGB and near-infrared; OGL-Ontario) is served by the
province's ImageServer, which allows ``exportImage`` (ADR 0093). There is no bulk file to
download for a small AOI, so the AOI plus halo is requested in square chunks, in the
region's CRS at the source's pixel size, restricted by a mosaic rule to one project
(``where``, e.g. ``Project = 'DRAPE2024'``).

resolve: the service's metadata, and the catalogue rasters under the AOI that match
``where`` (their names identify the version; every AOI point must be covered). acquire:
export each chunk as a GeoTIFF, georeferenced from the request (the server's world file
is not needed: the request fixes the bounds and size); the lock records each chunk's
sha256.
"""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any
from urllib.parse import urlencode

import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

log = get_logger(__name__)

#: Chunk edge in pixels (16 cm: 640 m, a whole number of metres). The service allows up
#: to 30,000.
DEFAULT_CHUNK_PX = 4000


def chunks(
    bounds: tuple[float, float, float, float], res: float, chunk_px: int
) -> list[tuple[float, float, float, float]]:
    """Square chunks covering ``bounds``, on a grid of ``res`` anchored at the origin, so
    the same AOI always gives the same chunks (sorted west to east, south to north)."""
    step = res * chunk_px
    x0 = math.floor(bounds[0] / step) * step
    y0 = math.floor(bounds[1] / step) * step
    out = []
    x = x0
    while x < bounds[2]:
        y = y0
        while y < bounds[3]:
            out.append((round(x, 6), round(y, 6), round(x + step, 6), round(y + step, 6)))
            y += step
        x += step
    return out


def export_url(service: str, b: tuple[float, float, float, float], px: int, epsg: int,
               where: str | None, bands: str | None) -> str:  # fmt: skip
    q: dict[str, Any] = {
        "bbox": ",".join(f"{v:.3f}" for v in b),
        "bboxSR": epsg,
        "imageSR": epsg,
        "size": f"{px},{px}",
        "format": "tiff",
        "pixelType": "U8",
        "interpolation": "RSP_NearestNeighbor",
        "noData": 0,
        "f": "image",
    }
    if where:
        q["mosaicRule"] = (
            '{"mosaicMethod":"esriMosaicAttribute","sortField":"Project","where":"'
            + where.replace('"', '\\"')
            + '"}'
        )
    if bands:
        q["bandIds"] = bands
    return f"{service.rstrip('/')}/exportImage?{urlencode(q)}"


def _epsg() -> int:
    return int(crs.horizontal_crs().split(":")[1])


class ArcgisImage:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        service = str(p["service_url"]).rstrip("/")
        meta = ctx.http.get_json(f"{service}?f=json")
        if "Pixels" not in str(meta.get("capabilities", "")):
            raise CoverageError(f"{desc.id}: the service does not allow pixel export")
        res = float(p.get("res_m") or meta.get("pixelSizeX"))
        where = p.get("where")
        halo = ctx.aoi.halo(ctx.halo_m)
        q = urlencode(
            {
                "geometry": ",".join(f"{v:.3f}" for v in halo.bounds),
                "geometryType": "esriGeometryEnvelope",
                "inSR": _epsg(),
                "outSR": _epsg(),
                "spatialRel": "esriSpatialRelIntersects",
                "where": f"({where}) AND Category = 1" if where else "Category = 1",
                "outFields": "Name",
                "returnGeometry": "true",
                "f": "json",
            }
        )
        cat = ctx.http.get_json(f"{service}/query?{q}")
        if "error" in cat:
            raise CoverageError(f"{desc.id}: catalogue query failed: {cat['error']}")
        rasters, polys = [], []
        for f in cat.get("features", []):
            rasters.append(str(f["attributes"]["Name"]))
            rings = f.get("geometry", {}).get("rings") or []
            if rings:
                polys.append(shapely.Polygon(rings[0], rings[1:]))
        if not rasters:
            raise CoverageError(f"{desc.id}: no catalogue rasters under the AOI")
        coverage = shapely.union_all(polys).intersection(ctx.aoi.nztm).area / ctx.aoi.nztm.area
        if coverage < float(p.get("min_coverage", 0.99)):
            raise CoverageError(f"{desc.id}: rasters cover {coverage:.1%} of the AOI")
        chunk_px = int(p.get("chunk_px", DEFAULT_CHUNK_PX))
        bands = p.get("bands")
        assets = [
            LockedAsset(
                id=f"chunk_{b[0]:.2f}_{b[1]:.2f}",
                url=export_url(service, b, chunk_px, _epsg(), where, bands),
                role="data",
            )
            for b in chunks(halo.bounds, res, chunk_px)
        ]
        version = {
            "service": service,
            "where": where,
            "res_m": res,
            "chunk_px": chunk_px,
            "bands": bands,
            "rasters": sorted(rasters),
            "crs": crs.horizontal_crs(),
        }
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "chunks": "aoi+halo, region CRS"},
                "coverage": round(coverage, 6),
                "assets": assets,
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        v = entry.version
        tag = str(v.get("where") or "all").replace(" ", "").replace("'", "")[:40]
        out = []
        for a in entry.assets:
            if a.url is None:
                out.append(a)
                continue
            dest = ctx.source_dir(desc.id, tag) / f"{a.id}.tif"
            if not (dest.is_file() and a.sha256 and sha256_file(dest) == a.sha256):
                ctx.downloads.append(a.url)
                _fetch_chunk(ctx, a.id, a.url, float(v["res_m"]), int(v["chunk_px"]),
                             str(v["crs"]), dest)  # fmt: skip
            sha = sha256_file(dest)
            if a.sha256 and sha != a.sha256:
                raise ChecksumError(f"{desc.id}: chunk {a.id} differs from the lock")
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


def _fetch_chunk(ctx: Context, cid: str, url: str, res: float, px: int, crs_id: str,
                 dest: Path) -> None:  # fmt: skip
    """Download one chunk and rewrite it as a deflate GeoTIFF with the request's
    georeferencing (the chunk's west and south edges are in its id)."""
    import rasterio
    from rasterio.io import MemoryFile
    from rasterio.transform import from_origin

    data = ctx.http.get_bytes(url)
    if not data.startswith((b"II*\x00", b"MM\x00*")):
        raise CoverageError(f"chunk {cid}: the server did not return a TIFF: {data[:200]!r}")
    _, x0, y0 = cid.split("_")
    transform = from_origin(float(x0), float(y0) + res * px, res, res)
    with MemoryFile(data) as mem, mem.open() as src:
        arr = src.read()
        if src.width != px or src.height != px:
            raise CoverageError(f"chunk {cid}: {src.width}x{src.height}, expected {px}x{px}")
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.tif")
    profile = {
        "driver": "GTiff", "width": px, "height": px, "count": arr.shape[0],
        "dtype": "uint8", "crs": crs_id, "transform": transform, "nodata": 0,
        "compress": "deflate", "tiled": True, "blockxsize": 512, "blockysize": 512,
    }  # fmt: skip
    with rasterio.open(tmp, "w", **profile) as dst:
        dst.write(arr)
    tmp.replace(dest)
