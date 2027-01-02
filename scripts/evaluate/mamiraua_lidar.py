# SPDX-License-Identifier: AGPL-3.0-or-later
"""Compare the no-LiDAR Mamirauá build with INPE's EBA LiDAR transect 1012 (ADR 0097).

The M14 build models the ground from Copernicus GLO-30 and the canopy from the Meta/WRI
canopy heights, as at Tapajós (``tapajos_lidar.py``, whose gridding and statistics this
reuses). The reference is one airborne strip:

- **EBA L1A** (INPE, CC BY 4.0; Zenodo record 7636454, ``transectos amazonas p2.zip``,
  member ``NP_T-1012.laz``): about 41 M points in EPSG:31980, classes 0, 2 and 4, no
  vertical CRS in the header. The zip is 35 GB, so get only the member, e.g. with HTTP
  range requests, into its own directory.

**Class 2 in this file is every last return, not ground** (found 30 December 2026), so this
script's figures compare the model with a surface that is partly canopy. Use
``score_terrain.py --filter-ground`` for the ground; this one is kept to reproduce ADR 0097.

The header has no vertical CRS. The returns over open water sit about 2 m above GLO-30's
water level, as ellipsoidal heights would here (EGM2008 is +2.26 m above the ellipsoid at
the transect, ``br-utm20``), so ``--z-shift-m 2.26`` brings them to the build's heights.

Mapped water (the build's water companion) is left out: the river is a third of the AOI,
and the strip's returns over it are not ground. No login needed; not run in CI.

Usage::

    pixi run python scripts/evaluate/mamiraua_lidar.py --laz NP_T-1012.laz \\
        --prepare DIR --water COMPANION.parquet [--z-shift-m 2.26] [--json OUT]
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path
from typing import Any

import numpy as np
import rasterio

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tapajos_lidar as tl


def water_mask(like: Path, water: Path | None, buffer_m: float) -> np.ndarray | None:
    """True on cells within ``buffer_m`` of a mapped water polygon (the bank is excluded
    too: it moves with the river level between the surveys)."""
    if water is None:
        return None
    import geopandas as gpd
    from rasterio.features import rasterize

    polys = gpd.read_parquet(water).geometry.buffer(buffer_m)
    with rasterio.open(like) as src:
        return rasterize(
            [(g, 1) for g in polys if not g.is_empty],
            out_shape=(src.height, src.width),
            transform=src.transform,
            fill=0,
            dtype="uint8",
        ).astype(bool)


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--laz", type=Path, required=True)
    ap.add_argument("--prepare", type=Path, required=True, help="the build's prepare dir")
    ap.add_argument("--water", type=Path, help="the water stage's _companion.parquet")
    ap.add_argument("--water-buffer-m", type=float, default=30.0)
    ap.add_argument(
        "--z-shift-m",
        type=float,
        default=0.0,
        help="subtracted from the LiDAR heights (ellipsoidal to EGM2008: 2.26)",
    )
    ap.add_argument("--json", type=Path)
    args = ap.parse_args(argv)

    like = args.prepare / "dem_1m.tif"
    out_dir = Path(tempfile.mkdtemp(prefix="mamiraua-lidar-"))
    ground, surface = tl.grid_lidar(
        [args.laz], like, out_dir, in_srs="EPSG:31980", out_srs="EPSG:31980"
    )
    wet = water_mask(like, args.water, args.water_buffer_m)
    for p in (ground, surface):
        with rasterio.open(p, "r+") as dst:
            a = dst.read(1)
            have = a != dst.nodata
            a[have] -= args.z_shift_m
            if wet is not None:
                a[wet] = dst.nodata
            dst.write(a, 1)
    report: dict[str, Any] = {
        "reference": "INPE EBA L1A transect 1012 (NP_T-1012.laz), CC BY 4.0",
        "water_buffer_m": args.water_buffer_m if wet is not None else None,
        "lidar_z_shift_m": args.z_shift_m,
        "lidar": tl.compare_lidar(args.prepare, ground, surface),
    }
    text = json.dumps(report, indent=1)
    if args.json:
        args.json.write_text(text + "\n", encoding="utf-8")
    sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
