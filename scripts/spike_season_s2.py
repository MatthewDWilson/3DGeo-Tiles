# SPDX-License-Identifier: AGPL-3.0-or-later
"""Spike for ADR 0081: can a Sentinel-2 series tell the leaf state of an AOI's trees?

Per scene of a locked ``satellite_series``, the green NDVI ``(NIR - green) / (NIR +
green)`` is read where the scene classification (SCL) is vegetation or bare soil (a bare
tree is classed as soil). The median is then taken over one fixed set of pixels:

- ``--set veg``: pixels classed as vegetation in any scene (20 m);
- ``--set crowns``: pixels at least ``--min-cover`` covered by LiDAR tree crowns, from a
  vegetation companion (10 m).

A scene counts where at least half of the set is clear. Prints one line per scene and
the ratio of each month's scenes (within 20 days of the 15th) to the year's high (90th
percentile). Not used by the pipeline: the ADR records why.

    pixi run python scripts/spike_season_s2.py --aoi aois/christchurch-central.geojson \\
        --lock <lock with a satellite_series> --set crowns \\
        --companion <work>/vegetation/<fp>/_companion.parquet --out <dir>
"""

from __future__ import annotations

import argparse
import datetime as dt
import re
import sys
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from typing import Any

import numpy as np

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.sources.lock import SourceLock
from three_dgeo_tiles.water.satellite import read_bands, scene_jobs

DATE = re.compile(r"_(\d{8})_")


def greenness(job: dict[str, Any]) -> None:
    green, nir, scl = read_bands(job)
    ok = np.isin(scl, (4, 5)) & (green > 0) & (nir > 0)
    with np.errstate(invalid="ignore", divide="ignore"):
        g = np.where(ok, (nir - green) / (nir + green), np.nan).astype(np.float32)
    np.savez_compressed(job["out"], gndvi=g, veg=scl == 4)


def crown_set(companion: Path, bounds: list[float], shape: tuple[int, int], res: float,
              min_cover: float) -> np.ndarray:  # fmt: skip
    import geopandas as gpd
    import rasterio.features
    import shapely
    from affine import Affine

    t = gpd.read_parquet(companion, columns=["feature_type", "geometry", "crown_radius_m"])
    t = t[t["feature_type"] == "tree"]
    crowns = shapely.buffer(t.geometry.values, t["crown_radius_m"].values)
    k = int(res)  # 1 m supersampling
    fine = rasterio.features.rasterize(
        ((g, 1) for g in crowns),
        out_shape=(shape[0] * k, shape[1] * k),
        transform=Affine(1, 0, bounds[0], 0, -1, bounds[3]),
        dtype="uint8",
    )
    cover = fine.reshape(shape[0], k, shape[1], k).mean(axis=(1, 3))
    return np.asarray(cover >= min_cover)


def _doy_gap(d: dt.date, doy: int) -> int:
    gap = abs(d.timetuple().tm_yday - doy)
    return min(gap, 365 - gap)


def out(line: str) -> None:
    sys.stdout.write(line + "\n")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--aoi", type=Path, required=True)
    ap.add_argument("--lock", type=Path, required=True)
    ap.add_argument("--set", choices=("veg", "crowns"), default="veg")
    ap.add_argument("--companion", type=Path)
    ap.add_argument("--min-cover", type=float, default=0.75)
    ap.add_argument("--out", type=Path, required=True)
    a = ap.parse_args()

    lock = SourceLock.model_validate_json(a.lock.read_text())
    crs.set_region(lock.region or "nz")
    aoi = load_aoi(a.aoi, "spike")
    entry = next(e for e in lock.entries if e.role == "satellite_series")
    res = 10.0 if a.set == "crowns" else 20.0
    x0, y0, x1, y1 = aoi.nztm.bounds
    b = [float(np.floor(x0 / res) * res), float(np.floor(y0 / res) * res),
         float(np.ceil(x1 / res) * res), float(np.ceil(y1 / res) * res)]  # fmt: skip
    shape = (round((b[3] - b[1]) / res), round((b[2] - b[0]) / res))
    a.out.mkdir(parents=True, exist_ok=True)
    jobs = [
        {
            **sc,
            "bounds": b,
            "res_m": res,
            "crs": crs.horizontal_crs(),
            "out": str(a.out / f"{sc['item']}.npz"),
        }
        for sc in scene_jobs(entry)
    ]
    with ThreadPoolExecutor(6) as ex:
        list(ex.map(greenness, jobs))

    scenes = []
    for j in jobs:
        m = DATE.search(f"_{j['item']}_")
        if m is None:
            continue
        with np.load(j["out"]) as z:
            scenes.append((dt.datetime.strptime(m.group(1), "%Y%m%d").date(), z["gndvi"], z["veg"]))
    if a.set == "crowns":
        if a.companion is None:
            ap.error("--set crowns needs --companion")
        fixed = crown_set(a.companion, b, shape, res, a.min_cover)
    else:
        fixed = np.logical_or.reduce([v for _, _, v in scenes])
    n = int(fixed.sum())
    out(f"set={a.set} pixels={n} of {fixed.size} scenes={len(scenes)}")
    good = []
    for d, g, _ in sorted(scenes, key=lambda s: s[0]):
        vals = g[fixed & np.isfinite(g)]
        med = round(float(np.median(vals)), 4) if n and len(vals) >= 0.5 * n else None
        out(f"{d} {med} {len(vals)}")
        if med is not None:
            good.append((d, med))
    if not good:
        return
    high = float(np.percentile([g for _, g in good], 90))
    for month in range(1, 13):
        doy = dt.date(2023, month, 15).timetuple().tm_yday
        near = [g for d, g in good if _doy_gap(d, doy) <= 20]
        ratio = round(float(np.median(near)) / high, 3) if near else None
        out(f"month {month:2d}: scenes={len(near)} ratio={ratio}")


if __name__ == "__main__":
    main()
