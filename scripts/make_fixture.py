# SPDX-License-Identifier: AGPL-3.0-or-later
"""Cut tests/fixtures/kaiapoi_small/ from the acquired sources (plan §7 M3).

    pixi run python scripts/make_fixture.py [--lock PATH]

A 200 x 200 m window (NZTM) with a residential block, trees, a road junction and
the Kaiapoi River edge, chosen by scoring 25 m-spaced candidate windows on
Overture buildings, vehicle-road junctions and river-polygon share (5-35%).
Inputs come from the raw cache and the lock; the 0.16 m ortho is read from the
0.04 m COGs over HTTPS (GDAL uses their overviews), so this script needs the network.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pdal
import rasterio
import shapely
from pyproj import Transformer
from rasterio.merge import merge

from three_dgeo_tiles.config import data_dir, repo_root
from three_dgeo_tiles.sources.lock import SourceLock
from three_dgeo_tiles.sources.nztiles import tiles_in_bounds

ROOT = repo_root() or Path.cwd()
OUT = ROOT / "packages" / "core" / "tests" / "fixtures" / "kaiapoi_small"
WINDOW = (1572110.0, 5196840.0, 1572310.0, 5197040.0)  # xmin, ymin, xmax, ymax (EPSG:2193)
ORTHO_RES = 0.16
LAZ_BUDGET = 2 * 1024 * 1024
TO_GEO = Transformer.from_crs("EPSG:2193", "OGC:CRS84", always_xy=True)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def window_crs84() -> shapely.Polygon:
    box = shapely.box(*WINDOW).segmentize(20.0)
    return shapely.transform(box, lambda xy: np.column_stack(TO_GEO.transform(xy[:, 0], xy[:, 1])))


def cut_laz(lock: SourceLock, cache: Path, dest: Path) -> int:
    ot = lock.entry("opentopography.nz20_cant2")
    files = [str(cache / str(a.path)) for a in ot.assets if a.role == "data" and a.path]
    xmin, ymin, xmax, ymax = WINDOW
    stages: list[Any] = [{"type": "readers.las", "filename": f} for f in sorted(files)]
    stages += [
        {"type": "filters.crop", "bounds": f"([{xmin},{xmax - 1e-6}],[{ymin},{ymax - 1e-6}])"},
        {"type": "filters.merge"},
        {"type": "filters.sort", "dimension": "GpsTime"},
        {
            "type": "writers.las",
            "filename": str(dest),
            "compression": "laszip",
            "minor_version": 4,
            "dataformat_id": 6,
            "forward": "all",
            "extra_dims": "all",
        },
    ]
    p = pdal.Pipeline(json.dumps(stages))
    return int(p.execute())


def cut_raster(src: list[Path], dest: Path) -> None:
    arr, transform = merge([str(s) for s in src], bounds=WINDOW, res=1.0)
    with rasterio.open(src[0]) as ref:
        profile = ref.profile
    profile.update(
        driver="GTiff",
        height=arr.shape[1],
        width=arr.shape[2],
        transform=transform,
        compress="deflate",
        predictor=3,
        tiled=True,
        blockxsize=256,
        blockysize=256,
    )
    for k in ("photometric", "interleave"):
        profile.pop(k, None)
    with rasterio.open(dest, "w", **profile) as dst:
        dst.write(arr)


def cut_ortho(lock: SourceLock, dest: Path) -> list[str]:
    im = lock.entry("linz.imagery.waimakariri_2025_0.04m")
    by_id = {a.id: a for a in im.assets if a.role == "data"}
    names = [t.name for t in tiles_in_bounds(WINDOW, 500) if t.name in by_id]
    srcs = [f"/vsicurl/{by_id[n].url}" for n in names]
    xmin, ymin, xmax, ymax = WINDOW
    env = {**os.environ, "GDAL_DISABLE_READDIR_ON_OPEN": "EMPTY_DIR"}
    mosaic, warped = dest.with_suffix(".mosaic.vrt"), dest.with_suffix(".warp.vrt")
    steps = [
        ["gdalbuildvrt", "-q", str(mosaic), *srcs],
        # GDAL picks the COG overview nearest 0.16 m (-ovr AUTO), so little is read.
        [
            "gdalwarp", "-q", "-overwrite", "-of", "VRT",
            "-te", *map(str, (xmin, ymin, xmax, ymax)),
            "-tr", str(ORTHO_RES), str(ORTHO_RES), "-r", "average", "-ovr", "AUTO",
            str(mosaic), str(warped),
        ],
        # Sources are RGBA (lossless WebP); the window is fully covered, so keep RGB.
        [
            "gdal_translate", "-q", "-b", "1", "-b", "2", "-b", "3",
            "-co", "COMPRESS=JPEG", "-co", "PHOTOMETRIC=YCBCR", "-co", "JPEG_QUALITY=85",
            "-co", "TILED=YES", str(warped), str(dest),
        ],
    ]  # fmt: skip
    for cmd in steps:
        subprocess.run(cmd, check=True, env=env)
    mosaic.unlink()
    warped.unlink()
    return names


def cut_overture(lock: SourceLock, cache: Path, out: Path) -> dict[str, int]:
    xmin, ymin, xmax, ymax = window_crs84().bounds
    con = duckdb.connect()
    con.install_extension("spatial")
    con.load_extension("spatial")
    counts = {}
    for sid, name in (
        ("overture.buildings", "overture_buildings.parquet"),
        ("overture.transportation", "overture_segments.parquet"),
        ("overture.water", "overture_water.parquet"),
    ):
        src = cache / str(lock.entry(sid).assets[0].path)
        dest = out / name
        con.execute(
            f"""COPY (SELECT * FROM '{src}'
                WHERE bbox.xmin < {xmax} AND bbox.xmax > {xmin}
                  AND bbox.ymin < {ymax} AND bbox.ymax > {ymin}
                ORDER BY id) TO '{dest}' (FORMAT parquet, COMPRESSION zstd)"""
        )
        counts[name] = con.sql(f"SELECT count(*) FROM '{dest}'").fetchall()[0][0]
    return counts


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", type=Path)
    args = ap.parse_args()
    lock_path = args.lock or data_dir() / "work" / "kaiapoi-poc" / "resolve" / "source_lock.json"
    lock = SourceLock.read(lock_path)
    cache = data_dir() / "sources"
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        n_points = cut_laz(lock, cache, work / "lidar.laz")
        laz_size = (work / "lidar.laz").stat().st_size
        if laz_size > LAZ_BUDGET:
            raise SystemExit(f"lidar.laz is {laz_size / 1e6:.2f} MB, over the 2 MB budget")
        for sid, name in (
            ("linz.elevation.dem_1m", "dem_1m.tif"),
            ("linz.elevation.dsm_1m", "dsm_1m.tif"),
        ):
            src = [cache / str(a.path) for a in lock.entry(sid).assets if a.role == "data"]
            cut_raster(src, work / name)
        ortho_items = cut_ortho(lock, work / "ortho_0.16m.tif")
        counts = cut_overture(lock, cache, work)
        feature = {
            "type": "Feature",
            "properties": {"id": "kaiapoi-small", "nztm_bounds": list(WINDOW)},
            "geometry": shapely.geometry.mapping(window_crs84()),
        }
        (work / "window.geojson").write_text(
            json.dumps({"type": "FeatureCollection", "features": [feature]}, indent=1) + "\n"
        )
        if OUT.exists():
            for f in OUT.iterdir():
                if f.name != "ATTRIBUTION.md":
                    f.unlink()
        OUT.mkdir(parents=True, exist_ok=True)
        for f in work.iterdir():
            shutil.copy2(f, OUT / f.name)

    def version(sid: str) -> dict[str, Any]:
        e = lock.entry(sid)
        return {k: v for k, v in e.version.items() if k != "items"}

    manifest = {
        "id": "kaiapoi-small",
        "window_nztm": list(WINDOW),
        "crs": "EPSG:2193",
        "vertical_crs": "EPSG:7839",
        "sources": {
            e.source_id: version(e.source_id)
            for e in sorted(lock.entries, key=lambda e: e.source_id)
            if e.source_id != "proj.nzgeoid2016"
        },
        "lidar": {"points": n_points},
        "ortho": {"resolution_m": ORTHO_RES, "items": ortho_items},
        "overture_rows": counts,
        "files": {
            f.name: {"sha256": sha256(f), "size": f.stat().st_size}
            for f in sorted(OUT.iterdir())
            if f.name not in ("fixture.json", "ATTRIBUTION.md")
        },
    }
    (OUT / "fixture.json").write_text(json.dumps(manifest, indent=1, sort_keys=True) + "\n")


if __name__ == "__main__":
    main()
