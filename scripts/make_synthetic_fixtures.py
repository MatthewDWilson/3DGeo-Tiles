# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tiny synthetic fixtures for unit tests (plan §7 M3): packages/core/tests/fixtures/synthetic/.

    pixi run python scripts/make_synthetic_fixtures.py

A 20 x 20 m scene in NZTM near Kaiapoi: a sloping ground plane, one 6 x 4 m flat-roofed
building (roof at 6 m above ground) and a round tree, as a LAS 1.4 / PDRF 6 point cloud,
a matching 1 m DEM and the building footprint. Deterministic (fixed seed).
"""

from __future__ import annotations

import json
from pathlib import Path

import numpy as np
import pdal
import rasterio
from rasterio.transform import from_origin

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "packages" / "core" / "tests" / "fixtures" / "synthetic"
X0, Y0 = 1571000.0, 5197300.0  # south-west corner (EPSG:2193)
SIZE = 20.0
BUILDING = (6.0, 8.0, 12.0, 12.0)  # local xmin, ymin, xmax, ymax
ROOF_HAG = 6.0
TREE = (15.0, 5.0, 2.5, 7.0)  # local cx, cy, radius, top HAG
SEED = 20261210
WKT_EPSG = "EPSG:2193+7839"


def ground_z(x: np.ndarray, y: np.ndarray) -> np.ndarray:
    return 2.0 + 0.02 * x + 0.01 * y  # gentle slope, NZVD2016 metres


def make_points(rng: np.random.Generator) -> np.ndarray:
    gx, gy = np.meshgrid(np.arange(0.25, SIZE, 0.5), np.arange(0.25, SIZE, 0.5))
    gx, gy = gx.ravel(), gy.ravel()
    bx0, by0, bx1, by1 = BUILDING
    in_b = (gx > bx0) & (gx < bx1) & (gy > by0) & (gy < by1)
    tcx, tcy, tr, ttop = TREE
    d = np.hypot(gx - tcx, gy - tcy)
    in_t = d < tr
    z = ground_z(gx, gy)
    cls = np.full(gx.size, 2, dtype=np.uint8)
    z = np.where(in_b, ground_z(np.full_like(gx, bx0), np.full_like(gy, by0)) + ROOF_HAG, z)
    cls[in_b] = 6
    canopy = ttop - 2.0 * (d / tr) ** 2
    z = np.where(in_t, z + canopy, z)
    cls[in_t] = 5
    z = z + rng.normal(0, 0.02, z.size)
    arr = np.zeros(
        gx.size,
        dtype=[("X", "f8"), ("Y", "f8"), ("Z", "f8"), ("Classification", "u1"),
               ("ReturnNumber", "u1"), ("NumberOfReturns", "u1"), ("GpsTime", "f8")],
    )  # fmt: skip
    arr["X"], arr["Y"], arr["Z"] = X0 + gx, Y0 + gy, np.round(z, 3)
    arr["Classification"] = cls
    arr["ReturnNumber"] = 1
    arr["NumberOfReturns"] = 1
    arr["GpsTime"] = np.arange(gx.size, dtype="f8")
    return arr


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(SEED)
    pts = make_points(rng)
    p = pdal.Pipeline(
        json.dumps(
            [
                {
                    "type": "writers.las",
                    "filename": str(OUT / "tiny.laz"),
                    "compression": "laszip",
                    "minor_version": 4,
                    "dataformat_id": 6,
                    "a_srs": WKT_EPSG,
                    "scale_x": 0.001,
                    "scale_y": 0.001,
                    "scale_z": 0.001,
                    "offset_x": X0,
                    "offset_y": Y0,
                    "offset_z": 0,
                    "software_id": "3dgeo-tiles synthetic fixture",
                    "creation_doy": 1,
                    "creation_year": 2026,
                }
            ]
        ),
        arrays=[pts],
    )
    p.execute()

    cx, cy = np.meshgrid(np.arange(0.5, SIZE, 1.0), np.arange(SIZE - 0.5, 0, -1.0))
    dem = ground_z(cx, cy).astype("float32")
    with rasterio.open(
        OUT / "tiny_dem.tif", "w", driver="GTiff", width=int(SIZE), height=int(SIZE), count=1,
        dtype="float32", crs="EPSG:2193", transform=from_origin(X0, Y0 + SIZE, 1.0, 1.0),
        nodata=-9999.0, compress="deflate",
    ) as ds:  # fmt: skip
        ds.write(dem, 1)

    bx0, by0, bx1, by1 = BUILDING
    ring = [[X0 + bx0, Y0 + by0], [X0 + bx1, Y0 + by0], [X0 + bx1, Y0 + by1],
            [X0 + bx0, Y0 + by1], [X0 + bx0, Y0 + by0]]  # fmt: skip
    fc = {
        "type": "FeatureCollection",
        "crs": {"type": "name", "properties": {"name": "urn:ogc:def:crs:EPSG::2193"}},
        "features": [
            {
                "type": "Feature",
                "properties": {"id": "b1", "roof_hag": ROOF_HAG},
                "geometry": {"type": "Polygon", "coordinates": [ring]},
            }
        ],
    }
    (OUT / "tiny_footprints.geojson").write_text(json.dumps(fc, indent=1) + "\n")


if __name__ == "__main__":
    main()
