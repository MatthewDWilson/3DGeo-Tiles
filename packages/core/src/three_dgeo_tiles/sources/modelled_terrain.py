# SPDX-License-Identifier: AGPL-3.0-or-later
"""``modelled_terrain``: terrain, surface and a classified point cloud modelled from a
global surface model and a canopy-height raster, for sites without LiDAR (ADR 0097).

The pipeline is built around classified LiDAR. Where there is none, this adapter stands
in for the ``dem``, ``dsm`` and ``lidar`` roles from two open rasters, so every later
stage runs unchanged:

- **Inputs:** a surface model (Copernicus GLO-30, heights on EGM2008) and a canopy-height
  model (Meta/WRI 1 m), both read as AOI windows (``url_cog``'s ``extract_window``).
- **Terrain (``output: dtm``), canopy share (the default, algorithm 6):** the surface
  model minus ``canopy_share`` times the canopy height, both smoothed over ``smooth_m``
  (GLO-30 cells are 30 m), with water left out of the smoothing. GLO-30 is a radar
  surface whose phase centre sits inside the canopy. The share 0.85 is fitted on the
  LiDAR at Tapajós and Mamirauá (hub #24; ADR 0097): Tapajós alone gives about 1.05 and
  Mamirauá about 0.65, and 0.85 gives the lowest RMSE under forest averaged over both.
- **Terrain, open fill (``open_fill: 1``, algorithms 4-5):** the surface model is taken
  as ground where the canopy is lower than ``open_max_m`` and at least ``edge_m`` from
  taller canopy, averaged in ``block_m`` blocks (blocks more than ``outlier_m`` from
  their neighbourhood dropped), filled under the forest from a plane trend plus
  residuals spread by normalised convolution with a heavy-tailed kernel, and smoothed.
  With no open ground at all it falls back to surface minus canopy height. On both
  LiDAR comparisons it was worse than the canopy share: clearings and sand bars are not
  at the forest floor's height.
- **Water is not ground:** GLO-30 flattens water bodies to one height (its water edits).
  Cells of such flat areas (every 3 × 3 neighbour equal on the native grid, at least
  ``water_min_cells`` cells, grown by one cell) are not used as open ground. Their
  GLO-30 height is the water surface: the terrain there is a nominal bed ``water_bed_m``
  below it, the surface model keeps the water surface, and the points carry water
  returns (class 9) at it, so the water stage takes its level from them (as from LiDAR)
  with the bed clear below. At Mamirauá the river is a third of the AOI and had dragged
  the várzea floor down to low water (ADR 0097).
- **Ground from a ground model (``ground_url``; ADR 0153 §2):** where the descriptor
  names a global ground model (GEDTM30), the terrain is that model's window, warped to
  the grid, instead of the surface model minus a share of the canopy; water keeps its
  nominal bed below the surface model's water height. The surface and points are then
  built on that ground, so one product has one ground. ``ground_expect`` is checked as
  ``url_cog``'s ``expect`` is (data type, nodata, scale tag) before the window is read.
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

ALGORITHM = "6"  # 4: plane trend + normalised convolution; 5: water out; 6: canopy share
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
    "water_min_cells": 9.0,
    "water_bed_m": 1.0,
    "canopy_share": 0.85,
    "open_fill": 0.0,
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


def flat_water(
    src: Path, window: tuple[float, float, float, float], res: float, min_cells: float
) -> npt.NDArray[np.bool_]:
    """GLO-30's flattened water on the ``window`` grid: see the module docstring."""
    import rasterio
    from rasterio.transform import from_origin
    from rasterio.warp import Resampling, reproject
    from scipy import ndimage

    with rasterio.open(src) as s:
        g = s.read(1).astype(np.float64)
        flat = (ndimage.maximum_filter(g, 3) - ndimage.minimum_filter(g, 3)) == 0
        flat &= np.isfinite(g)
        lab, n = ndimage.label(flat)
        if n:
            sizes = np.asarray(ndimage.sum(flat, lab, range(1, n + 1)))
            flat = np.isin(lab, 1 + np.flatnonzero(sizes >= min_cells))
        flat = ndimage.binary_dilation(flat)
        x0, y0, x1, y1 = window
        out = np.zeros((round((y1 - y0) / res), round((x1 - x0) / res)), dtype=np.uint8)
        reproject(
            flat.astype(np.uint8),
            out,
            src_transform=s.transform,
            src_crs=s.crs,
            dst_transform=from_origin(x0, y1, res, res),
            dst_crs=crs.horizontal_crs(),
            resampling=Resampling.nearest,
        )
    return out.astype(bool)


def check_ground(ground: F32, surface: F32, source_id: str) -> None:
    """ADR 0153 §1, at the modelled sites: the ground model's median must lie no more than
    the QA limits above or below the surface model's (GLO-30), compared before the
    surface is rebuilt on the ground (which would hide a scale error)."""
    from three_dgeo_tiles.qa.report import GROUND_ABOVE_SURFACE_MAX_M, GROUND_BELOW_SURFACE_MAX_M

    g, s = ground[np.isfinite(ground)], surface[np.isfinite(surface)]
    if not len(g) or not len(s):
        raise CoverageError(f"{source_id}: no ground or surface heights in the window")
    d = float(np.median(g) - np.median(s))
    if d > GROUND_ABOVE_SURFACE_MAX_M or -d > GROUND_BELOW_SURFACE_MAX_M:
        raise CoverageError(
            f"{source_id}: the ground model's median is {d:+.1f} m from the surface model's"
            f" (limits +{GROUND_ABOVE_SURFACE_MAX_M:g} and -{GROUND_BELOW_SURFACE_MAX_M:g} m):"
            " a wrong unit, scale or datum (ADR 0153 §1)"
        )


def ground_terrain(
    ground: F32, dsm: F32, p: dict[str, float], water: npt.NDArray[np.bool_] | None = None
) -> F32:
    """Ground heights from a ground model's window (``ground``, on the grid), with
    ``water`` at its nominal bed below the surface model's water height, as in
    :func:`model_terrain` (ADR 0153 §2)."""
    if water is None or not water.any():
        return ground.astype(np.float32)
    bed = float(p.get("water_bed_m", DEFAULTS["water_bed_m"]))
    return np.where(water & np.isfinite(dsm), dsm - bed, ground).astype(np.float32)


def model_terrain(
    dsm: F32, chm: F32, p: dict[str, float], water: npt.NDArray[np.bool_] | None = None
) -> F32:
    """Ground heights from a surface model ``dsm`` and canopy heights ``chm`` on the same
    grid (``p['res_m']``), with ``water`` (``flat_water``) left out of the open ground and
    kept at its surface height: see the module docstring."""
    land = _model_land(dsm, chm, p, water)
    if water is None or not water.any():
        return land
    bed = float(p.get("water_bed_m", DEFAULTS["water_bed_m"]))
    return np.where(water & np.isfinite(dsm), dsm - bed, land).astype(np.float32)


def _model_land(
    dsm: F32, chm: F32, p: dict[str, float], water: npt.NDArray[np.bool_] | None
) -> F32:
    legacy = "canopy_share" not in p  # locks resolved before algorithm 6 keep the open fill
    if p.get("open_fill", 1.0 if legacy else 0.0):
        return _open_fill(dsm, chm, p, water)
    return _canopy_share(dsm, chm, p, water)


def _canopy_share(
    dsm: F32, chm: F32, p: dict[str, float], water: npt.NDArray[np.bool_] | None
) -> F32:
    """Surface minus ``canopy_share`` x canopy height, smoothed over ``smooth_m`` with
    water and empty cells left out (normalised convolution); still-empty cells take the
    median."""
    from scipy.ndimage import gaussian_filter

    sigma = p["smooth_m"] / p["res_m"]
    share = float(p.get("canopy_share", DEFAULTS["canopy_share"]))
    canopy = gaussian_filter(np.nan_to_num(chm, nan=0.0).astype(np.float64), sigma)
    est = dsm.astype(np.float64) - share * canopy
    ok = np.isfinite(est)
    if water is not None:
        ok &= ~water
    if not ok.any():
        return np.full(dsm.shape, np.nan, dtype=np.float32)
    num = gaussian_filter(np.where(ok, est, 0.0), sigma)
    den = gaussian_filter(ok.astype(np.float64), sigma)
    out = np.where(den > 1e-3, num / np.maximum(den, 1e-12), np.nan)
    out = np.where(np.isfinite(out), out, np.nanmedian(est[ok]))
    return np.asarray(out, dtype=np.float32)


def _open_fill(dsm: F32, chm: F32, p: dict[str, float], water: npt.NDArray[np.bool_] | None) -> F32:
    from scipy.ndimage import distance_transform_edt, gaussian_filter

    res = p["res_m"]
    chm = np.nan_to_num(chm, nan=0.0)
    open_ = chm < p["open_max_m"]
    if water is not None:
        open_ &= ~water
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
    dest_dir: Path, surface: F32 | None = None,
) -> list[Path]:  # fmt: skip
    """LAZ tiles of ``p['tile_m']`` over ``window``, with water returns (class 9) on the
    2 m grid where ``surface`` (the water surface) is finite: see the module docstring."""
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
            wet = np.zeros_like(g) if surface is None else (g & np.isfinite(surface[r0:r1, c0:c1]))
            n_g, n_v, n_w = int(g.sum()), int(veg.sum()) * k * k, int(wet.sum())
            jx = np.repeat(ox[None, :], veg.sum(), 0).ravel() + rng.uniform(-0.4, 0.4, n_v) * sub
            jy = np.repeat(oy[None, :], veg.sum(), 0).ravel() + rng.uniform(-0.4, 0.4, n_v) * sub
            a = np.zeros(n_g + n_v + n_w, dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8"),
                                           ("Classification", "u1")])  # fmt: skip
            t = dtm[r0:r1, c0:c1]
            a["X"][:n_g], a["Y"][:n_g], a["Z"][:n_g] = xs[g], ys[g], t[g]
            a["Classification"][:n_g] = 2
            a["X"][n_g : n_g + n_v] = np.repeat(xs[veg], k * k) + jx
            a["Y"][n_g : n_g + n_v] = np.repeat(ys[veg], k * k) + jy
            a["Z"][n_g : n_g + n_v] = np.repeat(t[veg] + chm[r0:r1, c0:c1][veg], k * k)
            a["Classification"][n_g : n_g + n_v] = 5
            a["X"][n_g + n_v :], a["Y"][n_g + n_v :] = xs[wet], ys[wet]
            if n_w:
                a["Z"][n_g + n_v :] = surface[r0:r1, c0:c1][wet]  # type: ignore[index]
            a["Classification"][n_g + n_v :] = 9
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
        for key in ("dsm_url", "chm_url", *(("ground_url",) if p.get("ground_url") else ())):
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
        if p.get("ground_url"):  # ADR 0153 §2: absent in older locks, which build as before
            version["ground_expect"] = p.get("ground_expect")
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
                if k == "ground_url" and v.get("ground_expect"):
                    from three_dgeo_tiles.sources.url_cog import check_file

                    check_file(inp["url"], v["ground_expect"], desc.id)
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
            # locks resolved before algorithm 5 have no water_min_cells
            min_cells = float(p.get("water_min_cells", DEFAULTS["water_min_cells"]))
            water = flat_water(raw["dsm_url"], window, p["res_m"], min_cells)
            if "ground_url" in raw:
                ground = _warp(raw["ground_url"], window, p["res_m"])
                check_ground(ground, dsm, desc.id)
                dtm = ground_terrain(ground, dsm, p, water)
            else:
                dtm = model_terrain(dsm, chm, p, water)
            surface = np.where(water & np.isfinite(dsm), dsm, np.nan).astype(np.float32)
            if output == "points":
                files = write_points(dtm, chm, window, p, outdir, surface)
            else:
                top = dtm + np.nan_to_num(chm, nan=0.0)
                arr = dtm if output == "dtm" else np.where(np.isfinite(surface), surface, top)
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
