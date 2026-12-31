# SPDX-License-Identifier: AGPL-3.0-or-later
"""The input-removal experiment (v1.0 plan, V5e): what each input adds to a product.

One site is built once with everything, then once per input with that input taken away,
then from building outlines and global data only. Every build is scored against the
official 3D buildings, which no build uses, and against the LiDAR, which the builds
without it never see.

All variants come from **one** source lock that holds the national sources and their
global stand-ins, so the downloads are the same files and only the removed input differs
(:data:`VARIANTS`). An input with a role the pipeline cannot do without is replaced by its
global stand-in; the others are just left out.

Three steps, each re-runnable::

    # once: a lock with the national sources, extended with the global ones
    pixi run 3dgeo-tiles sources add model.zurich_g30_dtm model.zurich_g30_dsm \\
        model.zurich_g30_points copernicus.sentinel2_tci_32tmt_20250808 proj.egm2008 \\
        --lock ALL.json --aoi aois/zurich-central.geojson \\
        --profile config/sources/profiles/ch-zurich-global.yml

    input_removal.py build --lock ALL.json --out DIR [--only VARIANT ...] [--workers N]
    input_removal.py score --out DIR --reference-lock OFFICIAL.json --reference-data DIR
    input_removal.py table --out DIR

``build`` writes each variant's lock, pipeline config and style under ``DIR/inputs`` and
publishes to ``DIR/products/<variant>``. ``score`` writes ``DIR/scores.json``; ``table``
prints it as Markdown.

The official models score where a roof stands, in metres above sea level. That says
nothing about a building's height above its own ground: ground that is too high hides a
building that is too low. So each build is also compared with the full one.

What is scored besides the buildings (``score_buildings.py``):

- **Height above ground:** each building's ``height_m`` minus the full build's.
- **Terrain:** the build's ground raster minus the LiDAR ground (the withheld class 2
  points, median per 1 m cell), inside the area of interest.
- **Trees:** the share of drawn trees that stand within 2 m of LiDAR canopy (at least 3 m
  above ground, off the outlines), and the share of that canopy under a drawn crown.
- **Appearance:** how many buildings have a roof colour from imagery, and how many keep
  the full build's archetype (agreement with the full build, not with the truth).
  Colours are counted only on buildings where the full build doesn't reject them. It
  rejects the mixed colours of tall buildings (ADR 0031); a build that makes them too
  low keeps those colours, which is no gain.

Not run in CI.
"""

from __future__ import annotations

import argparse
import copy
import json
import subprocess
import sys
from collections.abc import Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np
import yaml

if TYPE_CHECKING:
    import pandas as pd

LIDAR = ("swisstopo.swisssurface3d", "swisstopo.swisssurface3d_raster")
TERRAIN = ("swisstopo.swissalti3d",)
IMAGERY = ("swisstopo.swissimage_dop10",)
REGISTER = ("bfs.gwr_zh",)
G_LIDAR = ("model.zurich_g30_points", "model.zurich_g30_dsm")
G_TERRAIN = ("model.zurich_g30_dtm",)
G_IMAGERY = ("copernicus.sentinel2_tci_32tmt_20250808",)
G_DATUM = ("proj.egm2008",)
STAND_INS = frozenset((*G_LIDAR, *G_TERRAIN, *G_IMAGERY, *G_DATUM))
PACK = "che-mittelland"
CANOPY_MIN_M = 3.0
CANOPY_NEAR_M = 2.0


@dataclass(frozen=True)
class Variant:
    """One build: what is taken from the full set of inputs, and what stands in."""

    title: str
    without: tuple[str, ...] = ()
    stand_ins: tuple[str, ...] = ()
    pack: bool = True


NATIONAL = (*LIDAR, *TERRAIN, *IMAGERY, *REGISTER)
GLOBAL = (*G_LIDAR, *G_TERRAIN, *G_IMAGERY, *G_DATUM)
VARIANTS: dict[str, Variant] = {
    "full": Variant("Everything"),
    "no-lidar": Variant("No LiDAR", LIDAR, (*G_LIDAR, *G_DATUM)),
    "no-terrain": Variant("No national terrain", TERRAIN, (*G_TERRAIN, *G_DATUM)),
    "no-imagery": Variant("No imagery", IMAGERY),
    "no-register": Variant("No building register", REGISTER),
    "no-style": Variant("No regional style", pack=False),
    "global": Variant("Outlines and global data, with the style", NATIONAL, GLOBAL),
    "global-no-style": Variant("Outlines and global data only", NATIONAL, GLOBAL, pack=False),
}


def variant_lock(doc: Mapping[str, Any], name: str) -> dict[str, Any]:
    """The combined lock ``doc`` cut down to one variant's sources."""
    v = VARIANTS[name]
    have = {e["source_id"] for e in doc["entries"]}
    missing = sorted((set(NATIONAL) | STAND_INS) - have)
    if missing:
        raise SystemExit(f"the lock lacks {', '.join(missing)}")
    keep = have - set(v.without) - (STAND_INS - set(v.stand_ins))
    return {
        **doc,
        "profile": f"input-removal-{name}",
        "entries": [e for e in doc["entries"] if e["source_id"] in keep],
    }


def variant_config(base: Mapping[str, Any], name: str) -> dict[str, Any]:
    """The pipeline config with the settings a site with such inputs uses
    (``ch-zurich-global.yml``): typical buildings where no LiDAR can show one, and a
    coarse ortho where the imagery is 10 m."""
    v = VARIANTS[name]
    out: dict[str, Any] = copy.deepcopy(dict(base))
    if set(G_LIDAR) <= set(v.stand_ins):
        out["buildings"]["unobserved"]["mode"] = "procedural"
    if set(G_IMAGERY) <= set(v.stand_ins):
        out["prepare"]["ortho"]["res_m"] = 2.0
    return out


def variant_style(base: Mapping[str, Any], name: str) -> dict[str, Any]:
    out: dict[str, Any] = copy.deepcopy(dict(base))
    if VARIANTS[name].pack:
        out["building"]["pack"] = {"id": PACK}
    return out


def product_of(out: Path, name: str) -> Path:
    found = [p.parent for p in sorted((out / "products" / name).glob("*/*/manifest.json"))]
    if len(found) != 1:
        raise SystemExit(f"{name}: expected one product, found {len(found)}")
    return found[0]


def build(args: argparse.Namespace) -> None:
    from three_dgeo_tiles.config import repo_root

    root = repo_root() or Path.cwd()
    doc = json.loads(args.lock.read_text(encoding="utf-8"))
    config = yaml.safe_load((root / "config" / "pipeline.yml").read_text(encoding="utf-8"))
    style = json.loads((root / "styles" / "default.json").read_text(encoding="utf-8"))
    for name in args.only or VARIANTS:
        d = args.out / "inputs" / name
        d.mkdir(parents=True, exist_ok=True)
        lock, cfg, sty = d / "source_lock.json", d / "pipeline.yml", d / "style.json"
        lock.write_text(json.dumps(variant_lock(doc, name), indent=1, sort_keys=True) + "\n")
        cfg.write_text(yaml.safe_dump(variant_config(config, name), sort_keys=True))
        sty.write_text(json.dumps(variant_style(style, name), indent=1, sort_keys=True) + "\n")
        cmd = [
            sys.executable, "-m", "three_dgeo_tiles.cli", "build",
            "--aoi", str(root / "aois" / f"{doc['aoi_id']}.geojson"), "--aoi-id", doc["aoi_id"],
            "--lock", str(lock), "--config", str(cfg), "--style", str(sty),
            "--output", str(args.out / "products" / name), "--workers", str(args.workers),
        ]  # fmt: skip
        with (d / "build.log").open("w", encoding="utf-8") as log:
            code = subprocess.run(cmd, stdout=log, stderr=subprocess.STDOUT, check=False)
        if code.returncode:
            raise SystemExit(f"{name}: the build failed, see {d / 'build.log'}")


def prepared(product: Path) -> Path:
    """The prepare stage's folder of a product (its rasters and classified points)."""
    from three_dgeo_tiles.config import data_dir

    fp = json.loads((product / "qa" / "stages.json").read_text())["prepare"]["fingerprint"]
    aoi = json.loads((product / "manifest.json").read_text())["aoi_id"]
    folder: Path = data_dir() / "work" / aoi / "prepare" / str(fp)[:16]
    return folder


def stats(e: np.ndarray[Any, Any]) -> dict[str, float]:
    e = e[np.isfinite(e)]
    if not len(e):
        return {"n": 0}
    return {
        "n": len(e),
        "median": round(float(np.median(e)), 3),
        "rmse": round(float(np.sqrt(np.mean(e**2))), 3),
        "p05": round(float(np.percentile(e, 5)), 3),
        "p95": round(float(np.percentile(e, 95)), 3),
    }


def against_full(own: pd.DataFrame, full: pd.DataFrame) -> dict[str, Any]:
    """One build's buildings compared with the full build's, by feature id."""

    def choices(s: Any) -> dict[str, Any]:
        doc: dict[str, Any] = json.loads(s) if isinstance(s, str) and s else {}
        return doc

    a, b = own.set_index("feature_id"), full.set_index("feature_id")
    ids = a.index.intersection(b.index)
    a, b = a.loc[ids], b.loc[ids]
    dh = a["height_m"].to_numpy(float) - b["height_m"].to_numpy(float)
    trusted = np.array(["roof_colour_rejected" not in choices(s) for s in b["style_choices"]])
    seen = a["roof_colour_observed"].astype(str).to_numpy() == "True"
    same = [
        choices(s).get("archetype") == choices(f).get("archetype")
        for s, f in zip(a["style_choices"], b["style_choices"], strict=True)
    ]
    return {
        "compared": len(ids),
        "height_above_ground_m": stats(dh),
        "roof_colour_share": round(float(seen[trusted].mean()), 4) if trusted.any() else None,
        "same_archetype_share": round(float(np.mean(same)), 4) if same else None,
    }


def lidar_ground(folder: Path, shape: tuple[int, int], bounds: Any) -> np.ndarray[Any, Any]:
    """Median height of the class 2 points in each 1 m cell; NaN where there are none."""
    import pandas as pd
    import pdal

    rows, cols, zs = [], [], []
    for f in sorted((folder / "lidar").glob("*.laz")):
        # the prepared tiles are plain LAZ, whatever their names suggest to PDAL
        p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(f)},
                                      {"type": "filters.expression",
                                       "expression": "Classification == 2"}]))  # fmt: skip
        p.execute()
        x, y, z = (p.arrays[0][k] for k in ("X", "Y", "Z"))
        r, c = np.floor(bounds.top - y).astype(int), np.floor(x - bounds.left).astype(int)
        ok = (r >= 0) & (r < shape[0]) & (c >= 0) & (c < shape[1])
        rows.append(r[ok])
        cols.append(c[ok])
        zs.append(z[ok])
    cell = np.concatenate(rows) * shape[1] + np.concatenate(cols)
    med = pd.Series(np.concatenate(zs)).groupby(cell).median()
    out = np.full(shape[0] * shape[1], np.nan)
    out[med.index.to_numpy()] = med.to_numpy()
    return out.reshape(shape)


def score(args: argparse.Namespace) -> None:
    import os

    import geopandas as gpd
    import rasterio
    import shapely
    from rasterio.features import geometry_mask
    from scipy.ndimage import distance_transform_edt

    from three_dgeo_tiles import crs
    from three_dgeo_tiles.config import repo_root

    root = repo_root() or Path.cwd()
    names = [n for n in VARIANTS if (args.out / "products" / n).is_dir()]
    full = product_of(args.out, "full")
    base = prepared(full)
    with rasterio.open(base / "dem_1m.tif") as ds:
        bounds, tf, shape = ds.bounds, ds.transform, ds.shape
    if (tf.a, tf.e) != (1.0, -1.0):
        raise SystemExit("the ground raster is not on a 1 m grid")

    def raster(p: Path) -> np.ndarray[Any, Any]:
        with rasterio.open(p) as ds:
            if (ds.shape, ds.transform) != (shape, tf):
                raise SystemExit(f"{p.name} is on another grid")
            return np.asarray(ds.read(1, masked=True).filled(np.nan), dtype=np.float64)

    crs.set_region(json.loads((full / "source_lock.json").read_text())["region"])
    doc = json.loads((root / "aois" / f"{base.parent.parent.name}.geojson").read_text())
    aoi = shapely.transform(
        shapely.union_all([shapely.from_geojson(json.dumps(f["geometry"]))
                           for f in doc["features"]]),
        lambda xy: np.column_stack(crs.to_projected().transform(*xy.T)),
    )  # fmt: skip
    inside = ~geometry_mask([aoi], shape, tf)

    def companion(product: Path) -> gpd.GeoDataFrame:
        # some sites publish it in longitude and latitude, others in their own metres
        d = gpd.read_parquet(product / "metadata" / "features.parquet")
        d = d.to_crs(crs.horizontal_crs())
        if not np.isfinite(d.total_bounds).all():
            raise SystemExit(f"{product.name}: features without usable coordinates")
        return d

    def projected(d: gpd.GeoDataFrame) -> np.ndarray[Any, Any]:
        return np.asarray(d.geometry.to_numpy())

    ground = lidar_ground(base, shape, bounds)
    first = companion(full)
    fb = first[first.feature_type == "building"]
    outlines = geometry_mask(shapely.buffer(projected(fb), 1.0), shape, tf, invert=True)
    dem = raster(base / "dem_1m.tif")
    canopy = (raster(base / "dsm_1m.tif") - dem >= CANOPY_MIN_M) & ~outlines & inside
    near = distance_transform_edt(~canopy) <= CANOPY_NEAR_M
    env = {**os.environ, "THREEDGEO_DATA_DIR": str(args.reference_data.expanduser())}
    result: dict[str, Any] = {}
    for name in names:
        product = product_of(args.out, name)
        report = args.out / "inputs" / name / "buildings.json"
        cmd = [
            sys.executable, str(root / "scripts" / "evaluate" / "score_buildings.py"),
            str(product), "--reference-lock", str(args.reference_lock),
            "--surface", str(base / "dsm_1m.tif"), "--json", str(report),
            "--per-building", str(report.with_suffix(".csv")), "--workers", str(args.workers),
        ]  # fmt: skip
        made = (product / "manifest.json").stat().st_mtime
        if not (args.keep_buildings and report.is_file() and report.stat().st_mtime > made):
            subprocess.run(cmd, env=env, stdout=subprocess.DEVNULL, check=True)
        b = json.loads(report.read_text())
        err = raster(prepared(product) / "dem_1m.tif") - ground
        d = companion(product)
        own, tree = d[d.feature_type == "building"], d[d.feature_type == "tree"]
        xy = shapely.get_coordinates(shapely.centroid(projected(tree)))
        r = np.clip(np.floor(bounds.top - xy[:, 1]).astype(int), 0, shape[0] - 1)
        c = np.clip(np.floor(xy[:, 0] - bounds.left).astype(int), 0, shape[1] - 1)
        crowns = shapely.buffer(shapely.points(xy), tree.crown_radius_m.to_numpy(float))
        drawn = [*crowns, *projected(d[d.feature_type == "canopy"])]
        covered = geometry_mask(drawn, shape, tf, invert=True) if drawn else np.zeros(shape, bool)
        result[name] = {
            "title": VARIANTS[name].title,
            "product": product.name,
            "buildings": {
                "official": b["all"]["official"],
                "found": b["all"]["found"],
                "found_share": b["all"]["found_share"],
                "extra": b["built"]["extra"],
                "built": b["built"]["buildings"],
                "height_m": b["all"]["height_m"],
                "roof_rmse_m": b["all"]["roof_rmse_m"],
                "roof_shape_rmse_m": b["all"]["roof_shape_rmse_m"],
                "height_source": own.height_source.value_counts().sort_index().to_dict(),
            },
            "terrain_m": stats(err[inside]),
            "trees": {
                "count": len(tree),
                "on_canopy_share": round(float(near[r, c].mean()), 4) if len(tree) else None,
                "canopy_drawn_share": round(float((covered & canopy).sum() / canopy.sum()), 4),
            },
            "against_full": against_full(own, fb),
        }  # fmt: skip
    text = json.dumps(result, indent=1, sort_keys=False) + "\n"
    (args.out / "scores.json").write_text(text, encoding="utf-8")


def table(doc: Mapping[str, Any]) -> str:
    """The scores as one Markdown table, a row per build."""

    def pct(v: float | None) -> str:
        return "–" if v is None else f"{100 * v:.1f}%"

    def signed(v: float) -> str:
        return f"{v:+.2f}".replace("-", "−")

    out = [
        "| Build | Buildings found | Roof level, median / RMSE (m) | "
        "Height above ground, median / RMSE (m) | Ground, median / RMSE (m) | "
        "Trees on real canopy | Real canopy drawn | Roof colour from imagery | "
        "Same building type |",
        "|---|---|---|---|---|---|---|---|---|",
    ]
    for r in doc.values():
        b, t, a, g = r["buildings"], r["trees"], r["against_full"], r["terrain_m"]
        out.append(
            f"| {r['title']} | {pct(b['found_share'])} | {signed(b['height_m']['median'])} / "
            f"{b['height_m']['rmse']:.2f} | {signed(a['height_above_ground_m']['median'])} / "
            f"{a['height_above_ground_m']['rmse']:.2f} | "
            f"{signed(g['median'])} / {g['rmse']:.2f} | {pct(t['on_canopy_share'])} of "
            f"{t['count']:,} | {pct(t['canopy_drawn_share'])} | "
            f"{pct(a['roof_colour_share'])} | {pct(a['same_archetype_share'])} |"
        )
    return "\n".join(out) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    sub = ap.add_subparsers(dest="step", required=True)
    p = sub.add_parser("build")
    p.add_argument("--lock", type=Path, required=True, help="the combined source lock")
    p.add_argument("--only", nargs="*", choices=list(VARIANTS))
    p.add_argument("--workers", type=int, default=6)
    q = sub.add_parser("score")
    q.add_argument("--reference-lock", type=Path, required=True)
    q.add_argument("--reference-data", type=Path, required=True,
                   help="the data directory that holds the reference lock's files")  # fmt: skip
    q.add_argument("--workers", type=int, default=4)
    q.add_argument("--keep-buildings", action="store_true",
                   help="don't score a build's buildings again if its report is newer")  # fmt: skip
    t = sub.add_parser("table")
    for s in (p, q, t):
        s.add_argument("--out", type=Path, required=True)
    args = ap.parse_args()
    if args.step == "build":
        build(args)
    elif args.step == "score":
        score(args)
    else:
        sys.stdout.write(table(json.loads((args.out / "scores.json").read_text())))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
