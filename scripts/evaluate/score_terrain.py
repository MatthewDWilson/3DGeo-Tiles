# SPDX-License-Identifier: AGPL-3.0-or-later
"""Score terrain rasters against LiDAR ground at any site (v1.0 plan, V5b).

Every candidate is treated the same way:

1. It is warped (bilinear) onto the reference's grid, normally 1 m.
2. Its heights are converted to the region's height system, through both geoid grids and,
   in North America, between the two ellipsoids (:func:`height_offset`). A missing grid stops
   the run: PROJ could otherwise leave the heights as they are without a word.
3. The error is candidate minus LiDAR ground. It is scored on the 1 m cells, as ADR 0097
   does, and as means over 30 m blocks, the fair scale for a 30 m product. A block counts
   if at least half of it has LiDAR ground (``--min-ground``). All candidates are scored on
   the same cells: those where every one of them has a height.

The errors are split into open ground (LiDAR canopy under 2 m) and forest (10 m or more),
and the blocks also by the slope of the LiDAR ground (a block beside a gap has none).
``rmse_unbiased`` is the RMSE once the median is taken off: what a constant height offset
can't explain.

``reference`` in the report is a check of the LiDAR ground itself: the spread of its heights
(p95 - p5) within a 30 m block. Bare ground on flat land spreads over a metre or two. Many
metres on flat land mean that the file's "ground" class holds vegetation.

Candidates:

- ``--candidate NAME=PATH[,heights=egm2008|region][,scale=F]``: any raster that states its
  CRS. ``region`` heights are already in the region's height system, as a build's are.
  GEDTM30 needs ``scale=1``: its files carry a scale tag of 0.1 but hold metres.
- ``--glo30`` and ``--canopy``: the uncorrected GLO-30, and with ``--share`` (repeatable) the
  corrected model of ADR 0097 with that share of the canopy height taken off. A share fitted
  at another site is the held-out test.

The reference is ``--ground`` and ``--surface`` (rasters on one grid in the region's CRS), or
``--laz`` with ``--laz-crs`` and ``--like``, gridded into ``--reference-dir``. With
``--filter-ground LOW HIGH`` the files' own ground class is not trusted: the ground is
filtered from the last returns between those two heights (PDAL's SMRF; about 7 minutes for
41 M points).

Usage (Tapajós)::

    THREEDGEO_REGION=br-utm21 pixi run python scripts/evaluate/score_terrain.py \\
        --ground lidar_ground.tif --surface lidar_surface.tif \\
        --candidate build=dem_1m.tif,heights=region \\
        --glo30 dsm.tif --canopy chm.tif --share 0.85 --share 0.65 --json out.json

No network; not run in CI.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from pyproj import CRS, Transformer
from rasterio.warp import Resampling, reproject, transform_bounds
from rasterio.windows import from_bounds

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tapajos_lidar as tl
from mamiraua_lidar import water_mask

from three_dgeo_tiles import crs
from three_dgeo_tiles.sources import modelled_terrain as mt

EGM2008_GRID = "us_nga_egm08_25.tif"
BLOCK_M = 30.0
MIN_GROUND = 0.5
#: Slope classes of the 30 m blocks (degrees; lower bound included).
SLOPES = ((0, 5), (5, 15), (15, 30), (30, 90))


@dataclass(frozen=True)
class Grid:
    """The reference's grid: north-up square cells in the region's CRS."""

    x0: float
    y1: float
    res: float
    width: int
    height: int

    @property
    def transform(self) -> Any:
        return rasterio.transform.from_origin(self.x0, self.y1, self.res, self.res)


@dataclass(frozen=True)
class Candidate:
    name: str
    path: Path
    heights: str = "egm2008"
    scale: float | None = None


def parse_candidate(text: str) -> Candidate:
    name, sep, rest = text.partition("=")
    path, *options = rest.split(",")
    if not (name and sep and path):
        raise argparse.ArgumentTypeError(f"expected NAME=PATH[,heights=...][,scale=...]: {text}")
    opts = dict(o.partition("=")[::2] for o in options)
    if set(opts) - {"heights", "scale"} or opts.get("heights", "region") not in (
        "egm2008",
        "region",
    ):
        raise argparse.ArgumentTypeError(f"unknown option in {text}")
    scale = float(opts["scale"]) if "scale" in opts else None
    return Candidate(name, Path(path), opts.get("heights", "egm2008"), scale)


def same_horizontal(a: str, b: str) -> bool:
    """The same projected CRS, whatever height system either one adds."""

    def flat(text: str) -> CRS:
        c = CRS.from_user_input(text)
        return c.sub_crs_list[0] if c.is_compound else c

    return flat(a).equals(flat(b), ignore_axis_order=True)


def grid_of(path: Path) -> Grid:
    with rasterio.open(path) as s:
        t = s.transform
        if t.b or t.d or abs(t.a + t.e) > 1e-9:
            raise ValueError(f"{path.name}: the reference must be north-up with square cells")
        if s.crs is not None and not same_horizontal(s.crs.to_wkt(), crs.horizontal_crs()):
            raise ValueError(f"{path.name} is not in the region's CRS, {crs.horizontal_crs()}")
        return Grid(t.c, t.f, t.a, s.width, s.height)


def ellipsoid_step(lon: np.ndarray, lat: np.ndarray) -> np.ndarray:
    """The region's ellipsoidal height minus the global (ITRF) one.

    NAD83 is not centred on the Earth as ITRF is, and the geoid grids of North America are
    made for it. Its heights are 1.13 m greater at Burlington, 0.92 m at Tucson and 0.40 m
    in Oregon; in Alaska the sign turns. PROJ treats NAD83 to WGS 84
    as no change, so the step is taken here, from its NAD83(2011) to ITRF2014 operation
    (NAD83(CSRS) is the same frame to a few centimetres). The other regions' datums follow
    ITRF within about a decimetre: no step."""
    if not CRS.from_user_input(crs.horizontal_crs()).geodetic_crs.name.startswith("NAD83"):
        return np.zeros_like(np.asarray(lon, dtype=np.float64))
    to_itrf = Transformer.from_crs("EPSG:6319", "EPSG:7912", always_xy=True, only_best=True)
    zero = np.zeros_like(lon)
    _, _, h, _ = to_itrf.transform(lon, lat, zero, zero + 2010.0, errcheck=True)
    step = -np.asarray(h)
    if "Ballpark" in to_itrf.description:
        raise crs.GeoidGridError(f"PROJ has no real NAD83 step here: {to_itrf.description}")
    if not (np.isfinite(step).all() and np.abs(step).max() < 2.0):
        raise crs.GeoidGridError(f"implausible NAD83 step: {step.min()} to {step.max()} m")
    return step


def height_offset(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """What to add to an EGM2008 height at ``x``, ``y`` for the region's height: up to the
    ellipsoid with EGM2008's grid, across to the region's own ellipsoid
    (:func:`ellipsoid_step`), and down with the region's grid."""
    transformer = crs.vertical_transformer()  # checks the region's grid, and registers the folder
    folder = crs.register_grid_dir()
    if not (folder / EGM2008_GRID).is_file():
        raise crs.GeoidGridError(f"{EGM2008_GRID} is missing: run fetch-geoid --region br-utm21")
    if crs.region().geoid_grid == EGM2008_GRID:
        return np.zeros_like(np.asarray(x, dtype=np.float64))
    lon, lat, region_n = transformer.transform(x, y, np.zeros_like(x), errcheck=True)
    egm = Transformer.from_pipeline(
        "proj=pipeline step proj=unitconvert xy_in=deg xy_out=rad "
        f"step inv proj=vgridshift grids={EGM2008_GRID} multiplier=-1 "
        "step proj=unitconvert xy_in=rad xy_out=deg"
    )
    _, _, egm_n = egm.transform(lon, lat, np.zeros_like(lon), errcheck=True)
    offset = np.asarray(egm_n) - np.asarray(region_n) + ellipsoid_step(lon, lat)
    if not np.isfinite(offset).all() or np.abs(offset).max() > 10:
        raise crs.GeoidGridError(f"implausible height offset: {offset.min()} to {offset.max()} m")
    return offset


def offset_grid(grid: Grid, step_m: float = 500.0) -> np.ndarray:
    """:func:`height_offset` over the grid, from points about ``step_m`` apart."""
    w, h = grid.width * grid.res, grid.height * grid.res
    nx, ny = (max(2, int(np.ceil(e / step_m)) + 1) for e in (w, h))
    gx, gy = np.linspace(0, w, nx), np.linspace(0, h, ny)
    xx, yy = np.meshgrid(grid.x0 + gx, grid.y1 - gy)
    coarse = height_offset(xx.ravel(), yy.ravel()).reshape(ny, nx)
    from scipy.ndimage import map_coordinates

    cols = (np.arange(grid.width) + 0.5) * grid.res / w * (nx - 1)
    rows = (np.arange(grid.height) + 0.5) * grid.res / h * (ny - 1)
    at = np.meshgrid(rows, cols, indexing="ij")
    return map_coordinates(coarse, at, order=1).astype(np.float32)


def warp(path: Path, grid: Grid, scale: float | None = None) -> np.ndarray:
    """Band 1 on ``grid`` (bilinear), with the file's own scale and offset unless ``scale``
    is given; empty cells are NaN."""
    out = np.full((grid.height, grid.width), np.nan, dtype=np.float32)
    with rasterio.open(path) as s:
        if s.crs is None:
            raise ValueError(f"{path.name} states no CRS")
        factor, base = (s.scales[0], s.offsets[0]) if scale is None else (scale, 0.0)
        e = (grid.x0, grid.y1 - grid.height * grid.res, grid.x0 + grid.width * grid.res, grid.y1)
        box = transform_bounds(crs.horizontal_crs(), s.crs, *e, densify_pts=21)
        pad = 3 * max(abs(s.transform.a), abs(s.transform.e))
        win = from_bounds(box[0] - pad, box[1] - pad, box[2] + pad, box[3] + pad, s.transform)
        win = win.round_offsets(op="floor").round_lengths(op="ceil")
        try:
            win = win.intersection(rasterio.windows.Window(0, 0, s.width, s.height))
        except rasterio.errors.WindowError as err:
            raise ValueError(f"{path.name} does not cover the reference") from err
        a = s.read(1, window=win, masked=True).astype(np.float32).filled(np.nan)
        reproject(
            a * factor + base,
            out,
            src_transform=s.window_transform(win),
            src_crs=s.crs,
            src_nodata=np.nan,
            dst_transform=grid.transform,
            dst_crs=crs.horizontal_crs(),
            dst_nodata=np.nan,
            resampling=Resampling.bilinear,
        )
    return out


def corrected(
    glo30: Path, canopy: Path, shares: list[float], grid: Grid
) -> dict[float, np.ndarray]:
    """ADR 0097's corrected model on ``grid`` for each share, from a window 200 m wider, so
    the smoothing doesn't see the edge."""
    pad = 200.0
    wide = (
        grid.x0 - pad,
        grid.y1 - grid.height * grid.res - pad,
        grid.x0 + grid.width * grid.res + pad,
        grid.y1 + pad,
    )
    p = {**mt.DEFAULTS, "res_m": grid.res}
    dsm, chm = mt._warp(glo30, wide, grid.res), mt._warp(canopy, wide, grid.res)
    water = mt.flat_water(glo30, wide, grid.res, p["water_min_cells"])
    n = round(pad / grid.res)
    cut = np.s_[n : n + grid.height, n : n + grid.width]
    return {k: mt.model_terrain(dsm, chm, {**p, "canopy_share": k}, water)[cut] for k in shares}


def inside(polygons: Path, like: Path) -> np.ndarray:
    """True on the cells of ``like`` that a polygon touches."""
    import geopandas as gpd
    from rasterio.features import rasterize

    shapes = [(g, 1) for g in gpd.read_file(polygons).geometry if g is not None and not g.is_empty]
    with rasterio.open(like) as s:
        size, transform = (s.height, s.width), s.transform
    if not shapes:
        return np.zeros(size, dtype=bool)
    out = rasterize(shapes, out_shape=size, transform=transform, dtype="uint8", all_touched=True)
    return out.astype(bool)


def blocks(a: np.ndarray, n: int, min_share: float) -> np.ndarray:
    """Means of ``a`` over n x n blocks; NaN where less than ``min_share`` has a value."""
    h, w = a.shape[0] // n, a.shape[1] // n
    t = a[: h * n, : w * n].reshape(h, n, w, n)
    have = np.isfinite(t)
    count = have.sum(axis=(1, 3))
    total = np.where(have, t, 0.0).sum(axis=(1, 3), dtype=np.float64)
    enough = count >= max(1.0, min_share * n * n)
    return np.where(enough, total / np.maximum(count, 1), np.nan)


def ground_spread(ground: np.ndarray, res: float) -> dict[str, float]:
    """The spread (p95 - p5) of the LiDAR ground within blocks that have at least 5% of
    their cells, before any gap is filled."""
    n = max(1, round(BLOCK_M / res))
    h, w = ground.shape[0] // n, ground.shape[1] // n
    t = ground[: h * n, : w * n].reshape(h, n, w, n).swapaxes(1, 2).reshape(h * w, n * n)
    t = t[np.isfinite(t).sum(axis=1) >= 0.05 * n * n]
    if not len(t):
        return {"blocks": 0}
    lo, hi = np.nanpercentile(t, [5, 95], axis=1)
    return {
        "blocks": len(t),
        "median_spread_m": round(float(np.median(hi - lo)), 2),
        "p90_spread_m": round(float(np.percentile(hi - lo, 90)), 2),
    }


def filter_ground(laz: list[Path], out: Path, low: float, high: float) -> Path:
    """Ground points from the last returns of ``laz`` between ``low`` and ``high`` metres:
    low noise out, then SMRF with a 40 m window, wide enough for closed forest."""
    if out.exists():
        return out
    pipe = [
        *[{"type": "readers.las", "filename": str(p)} for p in laz],
        {"type": "filters.merge"},
        {
            "type": "filters.expression",
            "expression": f"ReturnNumber == NumberOfReturns && Z > {low} && Z < {high}",
        },
        {"type": "filters.assign", "value": ["Classification = 0"]},
        {"type": "filters.elm"},
        {
            "type": "filters.smrf",
            "ignore": "Classification[7:7]",
            "cell": 2.0,
            "window": 40.0,
            "slope": 0.15,
            "threshold": 0.5,
            "scalar": 1.0,
        },
        {"type": "filters.expression", "expression": "Classification == 2"},
        {"type": "writers.las", "filename": str(out), "forward": "all"},
    ]
    spec = out.with_suffix(".json")
    spec.write_text(json.dumps({"pipeline": pipe}), encoding="utf-8")
    subprocess.run(["pdal", "pipeline", str(spec)], check=True)
    return out


def slope_deg(ground: np.ndarray, cell_m: float) -> np.ndarray:
    dy, dx = np.gradient(ground, cell_m)
    return np.degrees(np.arctan(np.hypot(dx, dy)))


def describe(e: np.ndarray) -> dict[str, float]:
    """The error's statistics, with the RMSE left after the median is taken off."""
    out = tl.stats(e)
    if out["n"]:
        d = e[np.isfinite(e)]
        out["rmse_unbiased"] = round(float(np.sqrt(((d - np.median(d)) ** 2).mean())), 2)
    return out


def score(
    candidates: dict[str, np.ndarray],
    ground: np.ndarray,
    surface: np.ndarray | None,
    res: float,
    min_ground: float = MIN_GROUND,
    left_out: np.ndarray | None = None,
) -> dict[str, Any]:
    """Score heights on the reference's grid: the 1 m cells and the 30 m blocks."""
    ground = tl.fill_ground(ground)
    shared = np.isfinite(ground)
    if left_out is not None:
        shared &= ~left_out
    for a in candidates.values():
        shared &= np.isfinite(a)
    ground = np.where(shared, ground, np.nan)
    n = max(1, round(BLOCK_M / res))
    ground_b = blocks(ground, n, min_ground)
    slope = slope_deg(ground_b, n * res)
    canopy = None if surface is None else np.where(shared, surface - ground, np.nan)
    canopy_b = None if canopy is None else blocks(canopy, n, min_ground)

    def classes(c: np.ndarray | None) -> dict[str, np.ndarray]:
        return {} if c is None else {"open": c < tl.OPEN_M, "forest": c >= tl.FOREST_M}

    report: dict[str, Any] = {}
    for name, a in candidates.items():
        e = (a - ground).astype(np.float64)
        b = blocks(e, n, min_ground)
        report[name] = {
            "cells": {"all": describe(e)} | {k: describe(e[m]) for k, m in classes(canopy).items()},
            "blocks_30m": {"all": describe(b)}
            | {k: describe(b[m]) for k, m in classes(canopy_b).items()}
            | {f"slope_{lo}_{hi}": describe(b[(slope >= lo) & (slope < hi)]) for lo, hi in SLOPES},
        }
    return report


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--ground", type=Path, help="LiDAR ground raster (region CRS and heights)")
    ap.add_argument("--surface", type=Path, help="LiDAR surface raster on the same grid")
    ap.add_argument("--laz", type=Path, nargs="+", help="grid these files instead")
    ap.add_argument("--laz-crs", help="the files' horizontal CRS")
    ap.add_argument("--like", type=Path, help="a raster whose grid to use for --laz")
    ap.add_argument("--reference-dir", type=Path, help="where to keep the gridded LiDAR")
    ap.add_argument("--filter-ground", type=float, nargs=2, metavar=("LOW", "HIGH"),
                    help="filter the ground from last returns between these heights")  # fmt: skip
    ap.add_argument("--reference-shift-m", type=float, default=0.0,
                    help="subtracted from the LiDAR heights; scored without it too")  # fmt: skip
    ap.add_argument("--candidate", type=parse_candidate, action="append", default=[])
    ap.add_argument("--glo30", type=Path)
    ap.add_argument("--canopy", type=Path, help="canopy heights (m), for --share")
    ap.add_argument("--share", type=float, action="append", default=[])
    ap.add_argument("--water", type=Path, help="mapped water to leave out (GeoParquet)")
    ap.add_argument("--water-buffer-m", type=float, default=30.0)
    ap.add_argument("--buildings", type=Path,
                    help="footprints to leave out: tall ones would count as forest")  # fmt: skip
    ap.add_argument("--min-ground", type=float, default=MIN_GROUND)
    ap.add_argument("--json", type=Path)
    args = ap.parse_args(argv)
    if args.laz:
        if not (args.laz_crs and args.like and args.reference_dir):
            ap.error("--laz needs --laz-crs, --like and --reference-dir")
        args.reference_dir.mkdir(parents=True, exist_ok=True)
        args.ground, args.surface = tl.grid_lidar(
            args.laz, args.like, args.reference_dir, args.laz_crs, crs.horizontal_crs()
        )
        if args.filter_ground:
            own = args.reference_dir / "filtered"
            own.mkdir(exist_ok=True)
            points = filter_ground(args.laz, own / "ground.laz", *args.filter_ground)
            args.ground, _ = tl.grid_lidar(
                [points], args.like, own, args.laz_crs, crs.horizontal_crs()
            )
    if not args.ground:
        ap.error("give --ground or --laz")
    if args.share and not (args.glo30 and args.canopy):
        ap.error("--share needs --glo30 and --canopy")
    wanted = list(args.candidate)
    if args.glo30:
        wanted.append(Candidate("glo30", args.glo30))
    if not wanted:
        ap.error("nothing to score")

    grid = grid_of(args.ground)
    ground = tl.read(args.ground)
    surface = tl.read(args.surface) if args.surface else None
    if surface is not None and surface.shape != ground.shape:
        ap.error("--ground and --surface are on different grids")
    wet = water_mask(args.ground, args.water, args.water_buffer_m)
    if wet is not None:
        ground[wet] = np.nan
        if surface is not None:
            surface[wet] = np.nan
    left_out = inside(args.buildings, args.ground) if args.buildings else None
    offset = offset_grid(grid)
    maps = {}
    for c in wanted:
        a = warp(c.path, grid, c.scale)
        maps[c.name] = a + offset if c.heights == "egm2008" else a
    if args.share:
        for k, a in corrected(args.glo30, args.canopy, args.share, grid).items():
            maps[f"corrected_{k:g}"] = a + offset

    def run(shift: float) -> dict[str, Any]:
        s = None if surface is None else surface - shift
        return score(maps, ground - shift, s, grid.res, args.min_ground, left_out)

    report: dict[str, Any] = {
        "region": crs.region().id,
        "grid_m": grid.res,
        "block_m": BLOCK_M,
        "min_ground_share": args.min_ground,
        "buildings_left_out": args.buildings is not None,
        "water_buffer_m": args.water_buffer_m if wet is not None else None,
        "egm2008_to_region_m": [round(float(offset.min()), 3), round(float(offset.max()), 3)],
        "reference_shift_m": args.reference_shift_m,
        "reference": ground_spread(ground, grid.res),
        "error_m": run(args.reference_shift_m),
    }
    if args.reference_shift_m:
        report["error_without_shift_m"] = run(0.0)
    text = json.dumps(report, indent=1)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
