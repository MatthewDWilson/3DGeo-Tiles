# SPDX-License-Identifier: AGPL-3.0-or-later
"""``modelled_terrain``: terrain, surface and a classified point cloud modelled from a
global surface model and a canopy-height raster, for sites without LiDAR (ADR 0097).

The pipeline is built around classified LiDAR. Where there is none, this adapter stands
in for the ``dem``, ``dsm`` and ``lidar`` roles from two open rasters, so every later
stage runs unchanged:

- **Inputs:** a surface model (Copernicus GLO-30, heights on EGM2008) and a canopy-height
  model (Meta/WRI 1 m), both read as AOI windows (``url_cog``'s ``extract_window``).
- **Terrain (``output: dtm``):** the surface model is taken as ground where the canopy is
  lower than ``open_max_m`` and at least ``edge_m`` from taller canopy (GLO-30 cells are
  30 m), averaged in ``block_m`` blocks (blocks more than ``outlier_m`` from their
  neighbourhood dropped), filled under the forest from a plane trend plus residuals
  spread by normalised convolution with a heavy-tailed kernel, and smoothed. With no
  open ground at all it falls back to surface minus canopy height.
- **Surface (``output: dsm``):** terrain plus canopy height.
- **Points (``output: points``):** LAZ tiles of ``tile_m``, in the region's CRS: ground
  (class 2) on a 2 m grid, and ``veg_per_axis``² vegetation points (class 5) per 1 m
  cell with canopy of at least ``open_max_m``, at terrain plus canopy height, one in
  each sub-cell, jittered within it by a seed from the tile's position.

Everything derived here is modelled, not observed: the descriptor's title says so, and
the lock records ``modelled: true`` with the algorithm version.
"""

from __future__ import annotations

import hashlib
import math
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles import crs
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.base import Context, CoverageError, base_entry
from three_dgeo_tiles.sources.config import SourceDescriptor
from three_dgeo_tiles.sources.http import ChecksumError, sha256_file
from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry
from three_dgeo_tiles.sources.zenodo_cog import bbox_key, extract_window

log = get_logger(__name__)

ALGORITHM = "4"  # 3: plane trend + heavy-tailed normalised convolution; outliers dropped
OUTPUTS = ("dtm", "dsm", "points")
DEFAULTS: dict[str, float] = {
    "res_m": 1.0,
    "veg_per_axis": 2,
    "open_max_m": 2.0,
    "edge_m": 30.0,
    "block_m": 10.0,
    "smooth_m": 15.0,
    "outlier_m": 5.0,
    "tile_m": 500.0,
}
F32 = npt.NDArray[np.float32]


def _params(p: dict[str, Any]) -> dict[str, float]:
    return {k: float(p.get(k, v)) for k, v in DEFAULTS.items()}


def region_window(
    bounds_crs84: tuple[float, float, float, float], res: float
) -> tuple[float, float, float, float]:
    """The CRS84 bounds in the region's CRS, snapped outwards to ``res``."""
    from pyproj import Transformer

    t = Transformer.from_crs("OGC:CRS84", crs.horizontal_crs(), always_xy=True)
    x0, y0, x1, y1 = t.transform_bounds(*bounds_crs84, densify_pts=21)
    return (
        math.floor(x0 / res) * res,
        math.floor(y0 / res) * res,
        math.ceil(x1 / res) * res,
        math.ceil(y1 / res) * res,
    )


def _warp(src: Path, window: tuple[float, float, float, float], res: float) -> F32:
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject

    x0, y0, x1, y1 = window
    w, h = round((x1 - x0) / res), round((y1 - y0) / res)
    out = np.full((h, w), np.nan, dtype=np.float32)
    with rasterio.open(src) as s:
        reproject(
            rasterio.band(s, 1),
            out,
            dst_transform=from_origin(x0, y1, res, res),
            dst_crs=crs.horizontal_crs(),
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
        )
    return out


def _fill(
    vals: npt.NDArray[np.float64],
    wts: npt.NDArray[np.float64],
    sigma0: float,
    keep: bool = True,
) -> npt.NDArray[np.float64]:
    """Empty cells (weight 0) from the kept ones: a weighted plane over all kept cells
    (the trend), plus the residuals spread by one normalised convolution with a
    heavy-tailed kernel (Gaussians at doubling scales from ``sigma0`` blocks, weighted
    1/sigma). Exact on a plane, smooth (no seams between scales, no triangulation
    facets) and without extrapolation beyond the trend. With ``keep``, kept cells keep
    their value; without, every cell gets the smooth estimate (for the outlier test)."""
    from scipy.ndimage import gaussian_filter

    hb, wb = vals.shape
    yy, xx = np.mgrid[0:hb, 0:wb].astype(np.float64)
    yy -= hb / 2
    xx -= wb / 2
    if not (wts > 0).any():
        return np.zeros_like(vals)
    k = wts > 0
    a = np.column_stack([np.ones(k.sum()), xx[k], yy[k]]) * np.sqrt(wts[k])[:, None]
    coef, _res, rank, _sv = np.linalg.lstsq(a, vals[k] * np.sqrt(wts[k]), rcond=None)
    if rank < 3:  # too few or collinear: a level surface
        coef = np.array([np.average(vals[k], weights=wts[k]), 0.0, 0.0])
    trend = coef[0] + coef[1] * xx + coef[2] * yy
    r = np.where(k, vals - trend, 0.0)
    num = np.zeros_like(vals)
    den = np.zeros_like(vals)
    sigma = sigma0
    while sigma <= 2 * max(hb, wb):
        num += gaussian_filter(wts * r, sigma, mode="constant") / sigma
        den += gaussian_filter(wts, sigma, mode="constant") / sigma
        sigma *= 2
    est = trend + num / np.maximum(den, 1e-12)
    return np.where(k, vals, est) if keep else est


def model_terrain(dsm: F32, chm: F32, p: dict[str, float]) -> F32:
    """Ground heights from a surface model ``dsm`` and canopy heights ``chm`` on the same
    grid (``p['res_m']``): see the module docstring."""
    from scipy.ndimage import distance_transform_edt, gaussian_filter

    res = p["res_m"]
    chm = np.nan_to_num(chm, nan=0.0)
    open_ = chm < p["open_max_m"]
    far = distance_transform_edt(open_) * res >= p["edge_m"]
    ok = far & np.isfinite(dsm)
    h, w = dsm.shape
    if not ok.any():
        log.warning("modelled terrain: no open ground; surface minus canopy height")
        out = np.where(np.isfinite(dsm), dsm - chm, np.nanmedian(dsm))
        return np.asarray(gaussian_filter(out, p["smooth_m"] / res), dtype=np.float32)
    b = max(1, round(p["block_m"] / res))
    hb, wb = math.ceil(h / b), math.ceil(w / b)
    pad = ((0, hb * b - h), (0, wb * b - w))
    v = np.pad(np.where(ok, dsm, 0.0), pad).reshape(hb, b, wb, b).sum(axis=(1, 3))
    n = np.pad(ok.astype(np.float64), pad).reshape(hb, b, wb, b).sum(axis=(1, 3))
    have = n >= 0.5 * b * b  # mostly open blocks
    if not have.any():
        have = n > 0
    vals = np.where(have, v / np.maximum(n, 1.0), 0.0)
    wts = have.astype(np.float64)
    # Open blocks far from their neighbourhood (water edits, strips, cliffs) are dropped.
    near = _fill(vals, wts, 2.0, keep=False)
    wts[np.abs(vals - near) > p["outlier_m"]] = 0.0
    coarse = _fill(vals, wts, 1.0)
    # back to the fine grid: bilinear between block centres
    yy = (np.arange(h) + 0.5) / b - 0.5
    xx = (np.arange(w) + 0.5) / b - 0.5
    from scipy.ndimage import map_coordinates

    fy, fx = np.meshgrid(yy, xx, indexing="ij")
    fine = map_coordinates(coarse, [fy, fx], order=1, mode="nearest")
    return np.asarray(gaussian_filter(fine, p["smooth_m"] / res), dtype=np.float32)


def write_points(
    dtm: F32, chm: F32, window: tuple[float, float, float, float], p: dict[str, float],
    dest_dir: Path,
) -> list[Path]:  # fmt: skip
    """LAZ tiles of ``p['tile_m']`` over ``window``: see the module docstring."""
    import json

    import pdal

    res, tile = p["res_m"], p["tile_m"]
    x0, y0, x1, y1 = window
    chm = np.nan_to_num(chm, nan=0.0)
    h, w = dtm.shape
    srs = f"{crs.horizontal_crs()}+{crs.region().vertical_crs.split(':')[1]}"
    dest_dir.mkdir(parents=True, exist_ok=True)
    out = []
    for ty in range(math.floor(y0 / tile), math.ceil(y1 / tile)):
        for tx in range(math.floor(x0 / tile), math.ceil(x1 / tile)):
            # cells of this tile, as rows/cols of the window grid
            c0 = max(0, round((tx * tile - x0) / res))
            c1 = min(w, round(((tx + 1) * tile - x0) / res))
            r0 = max(0, round((y1 - (ty + 1) * tile) / res))
            r1 = min(h, round((y1 - ty * tile) / res))
            if c1 <= c0 or r1 <= r0:
                continue
            rr, cc = np.mgrid[r0:r1, c0:c1]
            xs = x0 + (cc + 0.5) * res
            ys = y1 - (rr + 0.5) * res
            g = (rr % 2 == 0) & (cc % 2 == 0)  # ground every 2 m
            veg = chm[r0:r1, c0:c1] >= p["open_max_m"]
            seed = int.from_bytes(hashlib.sha256(f"{tx}_{ty}".encode()).digest()[:8], "little")
            rng = np.random.default_rng(seed)
            # k x k returns per vegetated cell, one jittered inside each sub-cell, so the
            # 0.5 m CHM of the vegetation stage has no empty cells (one return per 1 m
            # cell made every lone return a tree top: 300 tops/ha against the canopy
            # raster's ~20; ADR 0097). Jitter stays 0.1 sub-cell off the edges, clear of
            # the LAZ 0.01 m coordinate scale.
            k = int(p["veg_per_axis"])
            sub = res / k
            offs = (np.arange(k) + 0.5) * sub - res / 2
            ox, oy = (m.ravel() for m in np.meshgrid(offs, offs))
            n_g, n_v = int(g.sum()), int(veg.sum()) * k * k
            jx = np.repeat(ox[None, :], veg.sum(), 0).ravel() + rng.uniform(-0.4, 0.4, n_v) * sub
            jy = np.repeat(oy[None, :], veg.sum(), 0).ravel() + rng.uniform(-0.4, 0.4, n_v) * sub
            a = np.zeros(n_g + n_v, dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8"),
                                           ("Classification", "u1")])  # fmt: skip
            t = dtm[r0:r1, c0:c1]
            a["X"][:n_g], a["Y"][:n_g], a["Z"][:n_g] = xs[g], ys[g], t[g]
            a["Classification"][:n_g] = 2
            a["X"][n_g:] = np.repeat(xs[veg], k * k) + jx
            a["Y"][n_g:] = np.repeat(ys[veg], k * k) + jy
            a["Z"][n_g:] = np.repeat(t[veg] + chm[r0:r1, c0:c1][veg], k * k)
            a["Classification"][n_g:] = 5
            dest = dest_dir / f"modelled_{tx}_{ty}.laz"
            tmp = dest.with_suffix(".part.laz")
            pipe = pdal.Pipeline(
                json.dumps(
                    [
                        {
                            "type": "writers.las",
                            "filename": str(tmp),
                            "a_srs": srs,
                            "compression": "true",
                            "scale_x": 0.01,
                            "scale_y": 0.01,
                            "scale_z": 0.01,
                            "offset_x": tx * tile,
                            "offset_y": ty * tile,
                            "offset_z": 0,
                            "minor_version": 4,
                            "dataformat_id": 6,
                        }
                    ]
                ),
                arrays=[a],
            )
            pipe.execute()
            tmp.replace(dest)
            out.append(dest)
    return out


def write_raster(a: F32, window: tuple[float, float, float, float], res: float, dest: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin

    x0, _y0, _x1, y1 = window
    dest.parent.mkdir(parents=True, exist_ok=True)
    tmp = dest.with_suffix(".part.tif")
    with rasterio.open(
        tmp, "w", driver="GTiff", width=a.shape[1], height=a.shape[0], count=1,
        dtype="float32", crs=crs.horizontal_crs(), transform=from_origin(x0, y1, res, res),
        nodata=-9999.0, compress="deflate", predictor=3,
    ) as dst:  # fmt: skip
        dst.write(np.nan_to_num(a, nan=-9999.0), 1)
    tmp.replace(dest)


class ModelledTerrain:
    def resolve(self, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        p = desc.params
        output = str(p["output"])
        if output not in OUTPUTS:
            raise CoverageError(f"{desc.id}: output {output!r} is not one of {OUTPUTS}")
        inputs = {}
        for key in ("dsm_url", "chm_url"):
            url = str(p[key])
            h = ctx.http.head_headers(url, ("content-length", "etag"))
            if h["content-length"] is None:
                raise CoverageError(f"{desc.id}: no file at {url}")
            inputs[key] = {"url": url, "etag": (h["etag"] or "").strip('"') or None,
                           "size": int(h["content-length"] or 0)}  # fmt: skip
        bounds = tuple(round(v, 5) for v in ctx.aoi.halo_crs84(ctx.halo_m).bounds)
        version = {
            "modelled": True,
            "algorithm": ALGORITHM,
            "output": output,
            "params": _params(p),
            "inputs": inputs,
            "window_crs84": list(bounds),
        }
        asset = LockedAsset(id=f"{output}#{bbox_key(bounds)}", url=None, role="data")
        return LockEntry.model_validate(
            {
                **base_entry(desc, ctx, version),
                "query": {"halo_m": ctx.halo_m, "window": "aoi+halo (CRS84)", "modelled": True},
                "coverage": 1.0,
                "assets": [asset],
            }
        )

    def acquire(self, entry: LockEntry, desc: SourceDescriptor, ctx: Context) -> LockEntry:
        v = entry.version
        p = dict(v["params"])
        bounds: Any = tuple(v["window_crs84"])
        key = hashlib.sha256(repr((v["inputs"], bounds, p, ALGORITHM)).encode()).hexdigest()[:12]
        work = ctx.source_dir(desc.id, key)
        raw = {}
        for k, inp in sorted(v["inputs"].items()):
            dest = work / f"{k.removesuffix('_url')}_{bbox_key(bounds)}.tif"
            if not dest.is_file():
                ctx.downloads.append(inp["url"])
                extract_window(inp["url"], bounds, dest)
            raw[k] = dest
        window = region_window(bounds, p["res_m"])
        output = str(v["output"])
        done = work / f"{output}.done"
        outdir = work / output
        if not done.is_file():
            dsm = _warp(raw["dsm_url"], window, p["res_m"])
            chm = _warp(raw["chm_url"], window, p["res_m"])
            dtm = model_terrain(dsm, chm, p)
            if output == "points":
                files = write_points(dtm, chm, window, p, outdir)
            else:
                arr = dtm if output == "dtm" else dtm + np.nan_to_num(chm, nan=0.0)
                files = [outdir / f"{output}.tif"]
                write_raster(arr.astype(np.float32), window, p["res_m"], files[0])
            done.write_text("\n".join(sorted(f.name for f in files)) + "\n", encoding="utf-8")
        names = done.read_text(encoding="utf-8").split()
        old = {a.id: a for a in entry.assets}
        assets = []
        for name in names:
            f = outdir / name
            sha = sha256_file(f)
            prev = old.get(name)
            if prev is not None and prev.sha256 and prev.sha256 != sha:
                raise ChecksumError(f"{desc.id}: {name} differs from the lock")
            assets.append(
                LockedAsset(
                    id=name,
                    url=None,
                    role="data",
                    path=ctx.rel(f),
                    sha256=sha,
                    size=f.stat().st_size,
                    checksum_source="download",
                )
            )
        return entry.model_copy(update={"assets": assets})
