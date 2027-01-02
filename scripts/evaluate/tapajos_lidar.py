# SPDX-License-Identifier: AGPL-3.0-or-later
"""Compare the no-LiDAR Tapajós build (TAP_A03) with airborne LiDAR and GEDI (P2-22 item 4).

The M14 build models the ground from Copernicus GLO-30 and the canopy from the Meta/WRI
canopy heights (ADR 0097). This script measures both against:

- **Airborne LiDAR:** ORNL DAAC "LiDAR Surveys over Selected Forest Research Sites,
  Brazilian Amazon, 2008-2018" (doi:10.3334/ORNLDAAC/1644), tiles ``TAP_A03_<epoch>_*``.
  Ground (class 2) and first-return surface are gridded at 1 m on the build's grid.
- **GEDI L2A** (``GEDI02_A`` v002, LP DAAC), subset to the AOI by NASA Harmony: the
  ``elev_lowestmode`` ground of quality shots, and ``rh98`` canopy height.

Both need a NASA Earthdata login: ``EARTHDATA_TOKEN`` (P2-21). The key is loaded as the CLI
loads it (names only) and sent only as a bearer header by ``HttpClient``; it is never
printed or stored. Downloads go to ``$THREEDGEO_DATA_DIR/sources/earthdata/``.

Usage::

    pixi run python scripts/evaluate/tapajos_lidar.py [--epoch 2018] [--prepare DIR]
        [--skip-gedi] [--json OUT]

Prints a JSON report: ground and canopy-height differences (build minus reference), in
the open and under forest. Network; not run in CI.
"""

from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.parse
from pathlib import Path
from typing import Any

import numpy as np
import rasterio
from pyproj import Transformer

from three_dgeo_tiles.config import data_dir, repo_root
from three_dgeo_tiles.secrets import is_set, load_dotenv
from three_dgeo_tiles.sources.config import CredentialSpec
from three_dgeo_tiles.sources.http import HttpClient

CMR = "https://cmr.earthdata.nasa.gov/search/granules.json"
LIDAR_COLLECTION = "LiDAR_Forest_Inventory_Brazil_1644"
GEDI_COLLECTION = "C2142771958-LPCLOUD"  # GEDI02_A v002
HARMONY = "https://harmony.earthdata.nasa.gov"
AOI = "aois/tapajos-tap-a03.geojson"
WORK = "work/tapajos-tap-a03/prepare"
TOKEN = CredentialSpec(env="EARTHDATA_TOKEN", header="Authorization", header_prefix="Bearer ")
#: GEDI beams and the L2A variables used.
BEAMS = ("BEAM0000", "BEAM0001", "BEAM0010", "BEAM0011", "BEAM0101", "BEAM0110", "BEAM1000",
         "BEAM1011")  # fmt: skip
GEDI_VARS = ("lat_lowestmode", "lon_lowestmode", "elev_lowestmode", "quality_flag",
             "degrade_flag", "sensitivity", "rh")  # fmt: skip
#: A shot on bare ground in the build: LiDAR canopy under this (m).
OPEN_M = 2.0
#: Under forest: LiDAR canopy at or over this (m).
FOREST_M = 10.0


def log(msg: str) -> None:
    sys.stderr.write(msg + "\n")


def aoi_bounds_utm() -> tuple[float, float, float, float]:
    import shapely
    from shapely.geometry import shape

    doc = json.loads((repo_root() / AOI).read_text(encoding="utf-8"))  # type: ignore[operator]
    geom = shape(doc["features"][0]["geometry"] if "features" in doc else doc)
    t = Transformer.from_crs(4326, 31981, always_xy=True)
    return tuple(shapely.transform(geom, lambda xy: np.column_stack(t.transform(*xy.T))).bounds)


def aoi_bbox_lonlat() -> tuple[float, float, float, float]:
    from shapely.geometry import shape

    doc = json.loads((repo_root() / AOI).read_text(encoding="utf-8"))  # type: ignore[operator]
    return tuple(shape(doc["features"][0]["geometry"] if "features" in doc else doc).bounds)


def cmr_granules(http: HttpClient, params: dict[str, str]) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    page = 1
    while True:
        q = {**params, "page_size": "200", "page_num": str(page)}
        feed = http.get_json(CMR + "?" + urllib.parse.urlencode(q))["feed"]["entry"]
        out += feed
        if len(feed) < 200:
            return out
        page += 1


def data_url(entry: dict[str, Any]) -> str:
    for link in entry.get("links", []):
        if link["href"].startswith("https") and link.get("rel", "").endswith("/data#"):
            return str(link["href"])
    raise ValueError(f"no data link for {entry['title']}")


def fetch(http: HttpClient, url: str, target: Path) -> Path:
    if not target.exists():
        target.parent.mkdir(parents=True, exist_ok=True)
        tmp = target.with_suffix(target.suffix + ".part")
        tmp.write_bytes(http.get_bytes(url, credential=TOKEN))
        tmp.rename(target)
        log(f"downloaded {target.name} ({target.stat().st_size / 1e6:.1f} MB)")
    return target


# -- airborne LiDAR -----------------------------------------------------------------------


def lidar_tiles(http: HttpClient, epoch: str, store: Path) -> list[Path]:
    w, s, e, n = aoi_bbox_lonlat()
    entries = cmr_granules(
        http, {"short_name": LIDAR_COLLECTION, "bounding_box": f"{w},{s},{e},{n}"}
    )
    want = [x for x in entries if f"TAP_A03_{epoch}_" in x["title"]]
    log(f"{len(want)} LiDAR tiles for TAP_A03 {epoch}")
    want.sort(key=lambda x: x["title"])
    return [fetch(http, data_url(x), store / Path(data_url(x)).name) for x in want]


def lidar_srs(path: Path) -> str:
    info = json.loads(
        subprocess.run(
            ["pdal", "info", "--metadata", str(path)], check=True, capture_output=True, text=True
        ).stdout
    )
    meta = info["metadata"]
    return str(meta.get("srs", {}).get("horizontal") or meta.get("comp_spatialreference", ""))


def grid_lidar(
    tiles: list[Path],
    like: Path,
    out_dir: Path,
    in_srs: str = "EPSG:32721",
    out_srs: str = "EPSG:31981",
) -> tuple[Path, Path]:
    """LiDAR ground (class 2, mean) and surface (max of first returns) on ``like``'s grid,
    in the build's horizontal CRS (``out_srs``; Tapajós by default); Z as delivered."""
    with rasterio.open(like) as src:
        b, (w, h) = src.bounds, (src.width, src.height)
    out = {}
    for name, flt in (
        ("ground", [{"type": "filters.range", "limits": "Classification[2:2]"}]),
        ("surface", [{"type": "filters.range", "limits": "ReturnNumber[1:1]"}]),
    ):
        target = out_dir / f"lidar_{name}.tif"
        if not target.exists():
            pipe = [
                *[{"type": "readers.las", "filename": str(t)} for t in tiles],
                {"type": "filters.merge"},
                # The tiles carry no CRS. The ORNL guide gives WGS 84 / UTM 21S (EPSG:32721)
                # and no vertical datum: Z is kept as is, and the open-ground difference
                # in the report shows which heights they are (EGM2008 - ellipsoid is
                # about -17.8 m here, ADR 0097).
                {
                    "type": "filters.reprojection",
                    "in_srs": in_srs,
                    "out_srs": out_srs,
                },
                *flt,
                {
                    "type": "writers.gdal",
                    "filename": str(target),
                    "resolution": 1.0,
                    "origin_x": b.left,  # the lower-left corner
                    "origin_y": b.bottom,
                    "width": w,
                    "height": h,
                    "output_type": "mean" if name == "ground" else "max",
                    "data_type": "float32",
                    "nodata": -9999,
                    "gdalopts": "COMPRESS=DEFLATE,TILED=YES",
                },
            ]
            with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False) as f:
                json.dump({"pipeline": pipe}, f)
            subprocess.run(["pdal", "pipeline", f.name], check=True)
            Path(f.name).unlink()
            log(f"gridded LiDAR {name}")
        out[name] = target
    return out["ground"], out["surface"]


def stats(d: np.ndarray) -> dict[str, float]:
    d = d[np.isfinite(d)]
    if not d.size:
        return {"n": 0}
    return {
        "n": int(d.size),
        "mean": round(float(d.mean()), 2),
        "median": round(float(np.median(d)), 2),
        "rmse": round(float(np.sqrt((d**2).mean())), 2),
        "p05": round(float(np.percentile(d, 5)), 2),
        "p95": round(float(np.percentile(d, 95)), 2),
    }


def read(path: Path) -> np.ndarray:
    with rasterio.open(path) as src:
        a = src.read(1).astype(np.float64)
        if src.nodata is not None:
            a[a == src.nodata] = np.nan
    return a


def fill_ground(lg: np.ndarray) -> np.ndarray:
    """LiDAR ground is sparse under dense forest: fill the empty 1 m cells from the mean of
    the ground cells within a 7 m window, as a terrain model would; others stay empty."""
    from scipy import ndimage

    have = np.isfinite(lg)
    total = ndimage.uniform_filter(np.where(have, lg, 0.0), size=7)
    count = ndimage.uniform_filter(have.astype(np.float64), size=7)
    with np.errstate(invalid="ignore", divide="ignore"):
        # count is a mean over 49 cells: under half a cell is filter round-off, not ground
        local = np.where(count * 49 >= 0.5, total / count, np.nan)
    return np.where(have, lg, local)


def compare_lidar(prep: Path, ground: Path, surface: Path) -> dict[str, Any]:
    dem, dsm = read(prep / "dem_1m.tif"), read(prep / "dsm_1m.tif")
    lg, ls = read(ground), read(surface)
    lg = fill_ground(lg)
    lchm = ls - lg
    chm = dsm - dem
    forest = lchm >= FOREST_M
    open_ = lchm < OPEN_M
    dg = dem - lg
    dc = chm - lchm

    def pct(a: np.ndarray) -> dict[str, float]:
        return {f"p{q}": round(float(np.nanpercentile(a, q)), 1) for q in (50, 90, 99)}

    return {
        "cells_compared": int(np.isfinite(dg).sum()),
        "ground_build_minus_lidar_m": {
            "all": stats(dg),
            "open": stats(dg[open_]),
            "forest": stats(dg[forest]),
        },
        "canopy_height_build_minus_lidar_m": {"all": stats(dc), "forest": stats(dc[forest])},
        "canopy_height_m": {
            "lidar": pct(lchm[np.isfinite(lchm)]),
            "build": pct(chm[np.isfinite(lchm) & np.isfinite(chm)]),
        },
        "forest_share": round(float(forest[np.isfinite(lchm)].mean()), 3),
    }


# -- GEDI -----------------------------------------------------------------------------------


def gedi_subset(http: HttpClient, store: Path) -> list[Path]:
    """Ask Harmony for the AOI's GEDI L2A shots (async job), then fetch the outputs."""
    w, s, e, n = aoi_bbox_lonlat()
    done = store / "job.json"
    if done.exists():
        job = json.loads(done.read_text())
    else:
        variables = ",".join(f"/{b}/{v}" for b in BEAMS for v in GEDI_VARS)
        url = (
            f"{HARMONY}/{GEDI_COLLECTION}/ogc-api-coverages/1.0.0/collections/"
            f"{urllib.parse.quote(variables, safe='')}/coverage/rangeset?"
            + urllib.parse.urlencode(
                [
                    ("subset", f"lat({s}:{n})"),
                    ("subset", f"lon({w}:{e})"),
                    ("forceAsync", "true"),
                ]
            )
        )
        job = http.get_json(url, credential=TOKEN)
        while job.get("status") in ("accepted", "running", "running_with_errors"):
            log(f"GEDI subset: {job.get('status')} {job.get('progress')}%")
            time.sleep(30)
            job = http.get_json(f"{HARMONY}/jobs/{job['jobID']}", credential=TOKEN)
        if job.get("status") not in ("successful", "complete_with_errors"):
            raise RuntimeError(f"Harmony job {job.get('status')}: {job.get('message')}")
        store.mkdir(parents=True, exist_ok=True)
        done.write_text(json.dumps(job, indent=1, sort_keys=True))
    links = [x["href"] for x in job.get("links", []) if x.get("rel") == "data"]
    return [fetch(http, u, store / Path(urllib.parse.urlsplit(u).path).name) for u in links]


def compare_gedi(files: list[Path], prep: Path, lidar_ground: Path | None) -> dict[str, Any]:
    from osgeo import gdal  # HDF5 through GDAL's multidimensional API (no h5py)

    gdal.UseExceptions()
    # GEDI heights are on the WGS 84 ellipsoid; EGM2008 needs the PROJ grid in the data
    # dir (fetch-geoid), and only_best makes a missing grid an error, not a silent no-op
    import pyproj

    pyproj.datadir.append_data_dir(str(data_dir() / "proj"))
    to_utm = Transformer.from_crs("EPSG:4979", "EPSG:31981+3855", always_xy=True, only_best=True)
    probe = to_utm.transform(-54.954, -3.1245, 0.0)[2]
    if not -19.0 <= -probe <= -16.5:  # h - H at TAP_A03 (ADR 0097)
        raise RuntimeError(f"EGM2008 grid not applied (h - H = {-probe:.2f} m)")
    rows = []
    for f in files:
        root = gdal.OpenEx(str(f), gdal.OF_MULTIDIM_RASTER).GetRootGroup()
        for b in BEAMS:
            if b not in (root.GetGroupNames() or []):
                continue
            grp = root.OpenGroup(b)
            if "lat_lowestmode" not in (grp.GetMDArrayNames() or []):
                continue

            def arr(name: str, g: Any = grp) -> np.ndarray:
                return np.asarray(g.OpenMDArray(name).ReadAsArray())

            ok = (arr("quality_flag") == 1) & (arr("degrade_flag") == 0)
            ok &= arr("sensitivity") >= 0.95  # tropical forest: high-sensitivity shots
            if not ok.any():
                continue
            lat, lon = arr("lat_lowestmode")[ok], arr("lon_lowestmode")[ok]
            x, y, z = to_utm.transform(lon, lat, arr("elev_lowestmode")[ok])
            rh98 = arr("rh")[ok][:, 98]
            rows += list(zip(x, y, z, rh98, strict=True))
    if not rows:
        return {"shots": 0}
    a = np.array(rows)
    out: dict[str, Any] = {"shots_quality": len(a)}
    sample = {}
    for name in ("dem_1m", "dsm_1m"):
        with rasterio.open(prep / f"{name}.tif") as src:
            v = np.array([p[0] for p in src.sample(a[:, :2])], dtype=np.float64)
            v[v == src.nodata] = np.nan
            sample[name] = v
    inside = np.isfinite(sample["dem_1m"])
    out["shots_in_aoi"] = int(inside.sum())
    out["ground_build_minus_gedi_m"] = stats((sample["dem_1m"] - a[:, 2])[inside])
    out["canopy_build_minus_gedi_rh98_m"] = stats(
        ((sample["dsm_1m"] - sample["dem_1m"]) - a[:, 3])[inside]
    )
    if lidar_ground is not None:
        with rasterio.open(lidar_ground) as src:
            lg = np.array([p[0] for p in src.sample(a[:, :2])], dtype=np.float64)
            lg[lg == src.nodata] = np.nan
        out["gedi_minus_lidar_ground_m"] = stats(a[:, 2] - lg)
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--epoch", default="2018", choices=("2012", "2013", "2016", "2018"))
    ap.add_argument("--prepare", type=Path, help="prepare stage dir (default: the newest)")
    ap.add_argument("--skip-gedi", action="store_true")
    ap.add_argument("--json", type=Path)
    a = ap.parse_args(argv)
    root = repo_root()
    if root is not None:
        load_dotenv(root / ".env")  # names only, as the CLI does
    if not is_set("EARTHDATA_TOKEN"):
        log("EARTHDATA_TOKEN is not set (P2-21)")
        return 2
    base = data_dir()
    prep = a.prepare or max((base / WORK).glob("*/dem_1m.tif"), key=os.path.getmtime).parent
    store = base / "sources" / "earthdata"
    report: dict[str, Any] = {"epoch": a.epoch, "prepare": prep.name}
    with HttpClient() as http:
        tiles = lidar_tiles(http, a.epoch, store / "ornl-1644")
        report["lidar_tiles"] = len(tiles)
        report["lidar_srs"] = lidar_srs(tiles[0])[:120]
        cmp_dir = store / "tapajos-compare" / a.epoch
        cmp_dir.mkdir(parents=True, exist_ok=True)
        ground, surface = grid_lidar(tiles, prep / "dem_1m.tif", cmp_dir)
        report["lidar"] = compare_lidar(prep, ground, surface)
        if not a.skip_gedi:
            files = gedi_subset(http, store / "gedi-l2a-tap-a03")
            report["gedi_files"] = len(files)
            report["gedi"] = compare_gedi(files, prep, ground)
    text = json.dumps(report, indent=1, sort_keys=True)
    if a.json:
        a.json.write_text(text + "\n", encoding="utf-8")
    sys.stdout.write(text + "\n")
    return 0


if __name__ == "__main__":
    sys.exit(main())
