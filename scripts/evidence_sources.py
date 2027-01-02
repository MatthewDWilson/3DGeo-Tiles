# SPDX-License-Identifier: AGPL-3.0-or-later
"""M3 evidence report: docs/evidence/kaiapoi-sources.md and docs/evidence/m3/*.png.

Reads only the source lock and the raw cache written by ``3dgeo-tiles acquire``:

    pixi run python scripts/evidence_sources.py [--lock PATH]

Sections: tile/item lists with sizes and checksums; LiDAR class histogram and
density; Overture release, schema and attribute completeness; water coverage;
imagery capture dates; footprint-LiDAR alignment (0.5 m occupancy rasters,
best IoU over +-3 m shifts, per Overture source dataset) with an overlay PNG.
"""

from __future__ import annotations

import argparse
import json
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Any

import duckdb
import numpy as np
import pdal
import shapely
from pyproj import Transformer
from rasterio import features
from rasterio.transform import from_origin

from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.config import data_dir, repo_root
from three_dgeo_tiles.crs import CRS84, NZTM
from three_dgeo_tiles.display import tilde
from three_dgeo_tiles.sources.lock import SourceLock
from three_dgeo_tiles.sources.nztiles import SheetTile

ROOT = repo_root() or Path.cwd()
OUT_MD = ROOT / "docs" / "evidence" / "kaiapoi-sources.md"
OUT_PNG = ROOT / "docs" / "evidence" / "m3"
RES = 0.5  # alignment raster cell (m)
MAX_SHIFT = 3.0  # alignment search radius (m)
FP_BUFFER = 1.0  # footprint buffer for the HAG check (m): roof overhang
ASPRS = {
    1: "unclassified",
    2: "ground",
    3: "low vegetation",
    4: "medium vegetation",
    5: "high vegetation",
    6: "building",
    7: "low noise",
    9: "water",
    10: "rail",
    11: "road surface",
    13: "wire guard",
    14: "wire conductor",
    15: "transmission tower",
    17: "bridge deck",
    18: "high noise",
}
TO_NZTM = Transformer.from_crs(CRS84, NZTM, always_xy=True)


def to_nztm(g: shapely.Geometry) -> shapely.Geometry:
    return shapely.transform(g, lambda xy: np.column_stack(TO_NZTM.transform(xy[:, 0], xy[:, 1])))


def read_tile(job: dict[str, Any]) -> dict[str, Any]:
    """Per tile: class histograms, occupied building cells, HAG-based footprint check."""
    from rasterio.merge import merge

    x0, y0, nx, ny = job["grid"]
    p = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": job["path"]}]))
    p.execute()
    a = p.arrays[0]
    x, y, z, c = a["X"], a["Y"], a["Z"], a["Classification"]
    aoi = shapely.from_wkt(job["aoi_wkt"])
    shapely.prepare(aoi)
    inside = shapely.contains_xy(aoi, x, y)
    b = c == 6
    ix = np.floor((x[b] - x0) / RES).astype(np.int64)
    iy = np.floor((y0 - y[b]) / RES).astype(np.int64)
    ok = (ix >= 0) & (ix < nx) & (iy >= 0) & (iy < ny)
    cells = np.unique(iy[ok] * int(nx) + ix[ok])

    # Height above ground from the 1 m DEM (both NZVD2016), for class 1 and 6 in the AOI.
    sel = inside & ((c == 1) | (c == 6))
    xs, ys, zs, cs = x[sel], y[sel], z[sel], c[sel]
    bounds = (float(x.min()) - 2, float(y.min()) - 2, float(x.max()) + 2, float(y.max()) + 2)
    dem, tr = merge(job["dem"], bounds=bounds, nodata=np.nan, dtype="float32")
    col = np.clip(((xs - tr.c) / tr.a).astype(np.int64), 0, dem.shape[2] - 1)
    row = np.clip(((ys - tr.f) / tr.e).astype(np.int64), 0, dem.shape[1] - 1)
    hag = zs - dem[0, row, col]
    high = hag > 2.0
    fp = shapely.from_wkb(job["footprints_wkb"])
    shapely.prepare(fp)
    in_fp = shapely.contains_xy(fp, xs, ys)
    h = p.metadata["metadata"]["readers.las"]
    return {
        "all": Counter(c.tolist()),
        "aoi": Counter(c[inside].tolist()),
        "cells": cells,
        "c1_high": int(np.count_nonzero(high & (cs == 1))),
        "c1_high_in": int(np.count_nonzero(high & (cs == 1) & in_fp)),
        "c1_low_in": int(np.count_nonzero(~high & (cs == 1) & in_fp)),
        "c6": int(np.count_nonzero(cs == 6)),
        "c6_in": int(np.count_nonzero((cs == 6) & in_fp)),
        "srs_vert": "NZVD2016" in json.dumps(h.get("srs", {})),
        "point_format": h.get("dataformat_id"),
        "las_version": f"{h.get('major_version')}.{h.get('minor_version')}",
    }


def read_window(path: str, bounds: tuple[float, float, float, float]) -> np.ndarray:
    xmin, ymin, xmax, ymax = bounds
    p = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": path},
                {"type": "filters.crop", "bounds": f"([{xmin},{xmax}],[{ymin},{ymax}])"},
            ]
        )
    )
    p.execute()
    return p.arrays[0]


def overture_frame(path: Path, cols: str) -> list[dict[str, Any]]:
    con = duckdb.connect()
    con.install_extension("spatial")
    con.load_extension("spatial")
    con.execute("SET geometry_always_xy = true")
    rel = con.sql(f"SELECT {cols}, ST_AsWKB(geometry) AS wkb FROM '{path}'")
    names = rel.columns
    return [dict(zip(names, row, strict=True)) for row in rel.fetchall()]


def shifted_iou(fp: np.ndarray, li: np.ndarray, region: np.ndarray, max_cells: int) -> np.ndarray:
    """IoU of fp vs li shifted by (dy, dx) cells, inside ``region``."""
    n = 2 * max_cells + 1
    out = np.zeros((n, n))
    m = max_cells
    fpr = fp[m:-m, m:-m] & region[m:-m, m:-m]
    for i, dy in enumerate(range(-m, m + 1)):
        for j, dx in enumerate(range(-m, m + 1)):
            lis = li[m + dy : li.shape[0] - m + dy, m + dx : li.shape[1] - m + dx]
            lis = lis & region[m:-m, m:-m]
            inter = np.count_nonzero(fpr & lis)
            union = np.count_nonzero(fpr | lis)
            out[i, j] = inter / union if union else 0.0
    return out


def fmt_bytes(n: int | None) -> str:
    return "?" if n is None else f"{n / 1e6:.1f} MB"


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--lock", type=Path)
    ap.add_argument("--workers", type=int, default=8)
    args = ap.parse_args()
    lock_path = args.lock or data_dir() / "work" / "kaiapoi-poc" / "resolve" / "source_lock.json"
    lock = SourceLock.read(lock_path)
    cache = data_dir() / "sources"
    aoi = load_aoi(ROOT / "aoi.geojson", lock.aoi_id)
    assert aoi.sha256 == lock.aoi_sha256
    area_km2 = aoi.nztm.area / 1e6
    md: list[str] = []
    w = md.append

    w("# Kaiapoi POC: source evidence (M3)\n")
    w(
        f"Generated by `scripts/evidence_sources.py` from `source_lock.json` (profile "
        f"`{lock.profile}`, AOI `{lock.aoi_id}`, sha256 `{lock.aoi_sha256[:16]}…`, "
        f"area {area_km2:.3f} km², halo {lock.halo_m:g} m). Paths are relative to "
        "`$THREEDGEO_DATA_DIR/sources`. No source data is committed.\n"
    )

    # --- sources table ---------------------------------------------------------
    w("## 1. Sources and versions\n")
    w("| Source | Role | Version | Licence | Coverage of AOI | Data assets | Bytes cached |")
    w("|---|---|---|---|---|---|---|")
    for e in sorted(lock.entries, key=lambda e: e.source_id):
        v = e.version
        ver = v.get("release") or v.get("collection_id") or v.get("collection") or v.get("version")
        data = [a for a in e.assets if a.role == "data"]
        cached = sum(a.size or 0 for a in e.assets if a.path and not a.path.startswith("$"))
        cov = "n/a (global)" if e.coverage is None else f"{100 * e.coverage:.3f}%"
        if e.adapter == "local_file":
            stored = "local file"
        elif not any(a.path for a in data):
            stored = "record only"
        else:
            stored = fmt_bytes(cached)
        w(
            f"| `{e.source_id}` | {e.role} | `{ver}` | {e.licence} | {cov} | "
            f"{len(data)} | {stored} |"
        )
    w("")

    ob = lock.entry("overture.buildings")
    bpath = cache / str(ob.assets[0].path)
    rows = overture_frame(
        bpath,
        "id, height, num_floors, roof_shape, roof_height, roof_material, class, subtype, "
        "names.primary AS name, sources[1].dataset AS dataset, has_parts",
    )
    geoms = [to_nztm(shapely.from_wkb(r["wkb"])) for r in rows]
    in_aoi = [g.intersects(aoi.nztm) for g in geoms]
    fp_buffer = shapely.union_all([g for g, k in zip(geoms, in_aoi, strict=True) if k]).buffer(
        FP_BUFFER
    )
    dem_paths = [
        str(cache / str(a.path))
        for a in lock.entry("linz.elevation.dem_1m").assets
        if a.role == "data" and a.path
    ]

    # --- LiDAR -------------------------------------------------------------------
    ot = lock.entry("opentopography.nz20_cant2")
    tiles = [a for a in ot.assets if a.role == "data"]
    w("## 2. LiDAR: OpenTopography `NZ20_Cant2`\n")
    w(
        f"{ot.version['tiles_in_aoi']} tiles intersect the AOI and {len(tiles)} intersect "
        f"the AOI plus {lock.halo_m:g} m halo. The AOI tiles match the 20 names in plan §3 "
        "exactly (checked at resolve time). Tile index sha256 "
        f"`{ot.version['tile_index_sha256'][:16]}…`.\n"
    )
    w("<details><summary>Tile list (name, size, sha256)</summary>\n")
    w("| Tile | Size | sha256 |")
    w("|---|---|---|")
    for a in tiles:
        w(f"| `{a.id}` | {fmt_bytes(a.size)} | `{a.sha256}` |")
    w("\n</details>\n")

    halo = aoi.halo(lock.halo_m)
    x0, ymin, xmax, y0 = (np.floor(np.array(halo.bounds) / 10) * 10).tolist()
    xmax, y0 = xmax + 10, y0 + 10
    nx, ny = int((xmax - x0) / RES), int((y0 - ymin) / RES)
    jobs = [
        {
            "path": str(cache / str(a.path)),
            "aoi_wkt": aoi.nztm.wkt,
            "grid": (x0, y0, nx, ny),
            "dem": dem_paths,
            "footprints_wkb": shapely.to_wkb(fp_buffer),
        }
        for a in tiles
        if a.path is not None
    ]
    with ProcessPoolExecutor(args.workers) as ex:
        results = list(ex.map(read_tile, jobs))
    all_c: Counter[int] = Counter()
    aoi_c: Counter[int] = Counter()
    lidar = np.zeros(ny * nx, dtype=bool)
    for r in results:
        all_c.update(r["all"])
        aoi_c.update(r["aoi"])
        lidar[r["cells"]] = True
    lidar = lidar.reshape(ny, nx)
    n_all, n_aoi = sum(all_c.values()), sum(aoi_c.values())
    fmts = sorted({(r["las_version"], r["point_format"]) for r in results})
    w(
        f"Points: {n_all:,} in {len(tiles)} tiles; {n_aoi:,} inside the AOI. "
        f"LAS version / point format: {', '.join(f'{v} / {f}' for v, f in fmts)}. "
        f"Tiles whose SRS names NZVD2016: {sum(r['srs_vert'] for r in results)}/{len(results)}.\n"
    )
    w("| Class | Name | Points in AOI | Share | Density in AOI (pts/m²) |")
    w("|---|---|---|---|---|")
    for cls in sorted(aoi_c):
        n = aoi_c[cls]
        w(
            f"| {cls} | {ASPRS.get(cls, '?')} | {n:,} | {100 * n / n_aoi:.2f}% | "
            f"{n / aoi.nztm.area:.2f} |"
        )
    w(f"| all | | {n_aoi:,} | 100% | **{n_aoi / aoi.nztm.area:.2f}** |\n")
    ground = aoi_c.get(2, 0) / aoi.nztm.area
    w(
        f"Ground density {ground:.2f} pts/m² supports the 1 m DEM; building points "
        f"(class 6) {aoi_c.get(6, 0) / aoi.nztm.area:.2f} pts/m² over the AOI.\n"
    )

    # --- elevation and imagery -------------------------------------------------------
    w("## 3. LINZ elevation and imagery (STAC)\n")
    for sid in ("linz.elevation.dem_1m", "linz.elevation.dsm_1m"):
        e = lock.entry(sid)
        w(
            f"**{e.version['collection_title']}** (`{e.version['collection_id']}`, licensor "
            f"{e.version['licensor']}; capture {e.version['capture_start'][:10]} to "
            f"{e.version['capture_end'][:10]}). Vertical datum: assigned as {e.vertical_crs} "
            "(not in the GeoTIFF keys, plan §3).\n"
        )
        w("| Item | Size | sha256 (= STAC `file:checksum`) |")
        w("|---|---|---|")
        for a in e.assets:
            if a.role == "data":
                w(f"| `{a.id}` | {fmt_bytes(a.size)} | `{a.sha256}` |")
        w("")
    im = lock.entry("linz.imagery.waimakariri_2025_0.04m")
    items = im.version["items"]
    w(
        f"**{im.version['collection_title']}** (`{im.version['collection_id']}`, licensor "
        f"{im.version['licensor']}). **Capture dates {im.version['capture_start'][:10]} to "
        f"{im.version['capture_end'][:10]}** (item `start/end_datetime`, UTC). {len(items)} "
        f"items intersect the AOI plus halo, `{items[0]}` to `{items[-1]}`. They are recorded "
        "with their STAC sha256 but not downloaded: `prepare` window-reads COG overviews at "
        "0.16 m (plan §3).\n"
    )
    w("<details><summary>Imagery items</summary>\n")
    w(", ".join(f"`{i}`" for i in items))
    w("\n</details>\n")

    # --- Overture ------------------------------------------------------------------
    w("## 4. Overture Maps\n")
    w(
        f"Release **`{ob.version['release']}`**, schema **{ob.version['schema_version']}**. "
        "Extracts are the bbox of the AOI plus halo, ordered by `id`.\n"
    )
    b_aoi = [r for r, k in zip(rows, in_aoi, strict=True) if k]
    nb = len(b_aoi)
    w(f"**Buildings:** {len(rows):,} in the extract, **{nb:,} intersect the AOI**.\n")
    w("| Attribute | Filled | Share |")
    w("|---|---|---|")
    for col in (
        "height",
        "num_floors",
        "roof_shape",
        "roof_height",
        "roof_material",
        "class",
        "subtype",
        "name",
    ):
        n = sum(r[col] is not None for r in b_aoi)
        w(f"| `{col}` | {n:,} | {100 * n / nb:.1f}% |")
    w("")
    ds = Counter(r["dataset"] for r in b_aoi)
    w("| Primary source dataset | Buildings in AOI | Share |")
    w("|---|---|---|")
    for k, n in ds.most_common():
        w(f"| {k} | {n:,} | {100 * n / nb:.1f}% |")
    w("")

    tpath = cache / str(lock.entry("overture.transportation").assets[0].path)
    trows = overture_frame(
        tpath,
        "subtype, class, names.primary AS name, len(width_rules) AS n_width, "
        "len(road_surface) AS n_surface, len(speed_limits) AS n_speed",
    )
    tc = Counter((r["subtype"], r["class"]) for r in trows)
    w(f"**Transportation:** {len(trows):,} segments in the extract.\n")
    w("| Subtype | Class | Segments |")
    w("|---|---|---|")
    for (s, c), n in sorted(tc.items(), key=lambda kv: -kv[1]):
        w(f"| {s} | {c} | {n} |")
    named = sum(r["name"] is not None for r in trows)
    nt = len(trows)
    filled = {k: sum(bool(r[k]) for r in trows) for k in ("n_width", "n_surface", "n_speed")}
    w(
        f"\nAttribute completeness over {nt:,} segments: names {named} "
        f"({100 * named / nt:.0f}%), `width_rules` {filled['n_width']} "
        f"({100 * filled['n_width'] / nt:.1f}%), `road_surface` {filled['n_surface']} "
        f"({100 * filled['n_surface'] / nt:.0f}%), `speed_limits` {filled['n_speed']} "
        f"({100 * filled['n_speed'] / nt:.0f}%). As plan C8 found, road widths must come "
        "from `road.width_by_class` defaults.\n"
    )

    wpath = cache / str(lock.entry("overture.water").assets[0].path)
    wrows = overture_frame(wpath, "subtype, class, names.primary AS name")
    w(f"**Water:** {len(wrows)} features in the extract.\n")
    w("| Subtype | Class | Name | Geometry | Area in AOI (m²) / length in AOI (m) |")
    w("|---|---|---|---|---|")
    poly_area = 0.0
    water_polys = []
    for r in sorted(wrows, key=lambda r: (r["subtype"] or "", r["class"] or "", r["name"] or "")):
        g = to_nztm(shapely.from_wkb(r["wkb"]))
        clip = g.intersection(aoi.nztm)
        if g.geom_type.endswith("Polygon"):
            poly_area += clip.area
            water_polys.append(clip)
            meas = f"{clip.area:,.0f}"
        else:
            meas = f"{clip.length:,.0f} (line)"
        w(f"| {r['subtype']} | {r['class']} | {r['name'] or ''} | {g.geom_type} | {meas} |")
    union = shapely.union_all(water_polys) if water_polys else shapely.Polygon()
    kaiapoi = shapely.union_all(
        [
            to_nztm(shapely.from_wkb(r["wkb"])).intersection(aoi.nztm)
            for r in wrows
            if r["name"] == "Kaiapoi River" and r["subtype"] == "river"
        ]
    )
    kaiapoi_poly = shapely.union_all(
        [g for g in getattr(kaiapoi, "geoms", [kaiapoi]) if g.geom_type.endswith("Polygon")]
    )
    w(
        f"\nWater polygons cover **{union.area:,.0f} m² ({100 * union.area / aoi.nztm.area:.1f}% "
        f"of the AOI)** after union. The Kaiapoi River channel is mapped as polygons "
        f"({kaiapoi_poly.area:,.0f} m² inside the AOI), so `water` can use real banks rather "
        "than buffered centrelines there; streams and drains are lines only.\n"
    )

    # --- alignment -----------------------------------------------------------------
    w("## 5. Footprint–LiDAR alignment\n")
    tot = {
        k: sum(r[k] for r in results) for k in ("c1_high", "c1_high_in", "c1_low_in", "c6", "c6_in")
    }
    c1_out = tot["c1_high"] - tot["c1_high_in"]
    fp_area = fp_buffer.intersection(aoi.nztm).area
    w(
        f"**Check A (plan §7 M3): unclassified points above 2 m HAG.** HAG = LiDAR Z minus the "
        f"1 m DEM at the point (both NZVD2016). Footprints buffered by {FP_BUFFER:g} m cover "
        f"{100 * fp_area / aoi.nztm.area:.1f}% of the AOI.\n"
    )
    w("| Points in AOI | Inside buffered footprints | Outside | Share inside |")
    w("|---|---|---|---|")
    w(
        f"| class 1, HAG > 2 m | {tot['c1_high_in']:,} | {c1_out:,} | "
        f"**{100 * tot['c1_high_in'] / max(1, tot['c1_high']):.1f}%** |"
    )
    w(
        f"| class 6 (building) | {tot['c6_in']:,} | {tot['c6'] - tot['c6_in']:,} | "
        f"{100 * tot['c6_in'] / max(1, tot['c6']):.1f}% |"
    )
    w(f"| class 1, HAG ≤ 2 m | {tot['c1_low_in']:,} | | |\n")
    share_in = tot["c1_high_in"] / max(1, tot["c1_high"])
    area_share = fp_area / aoi.nztm.area
    w(
        f"Reading: class-6 points are {100 * tot['c6_in'] / max(1, tot['c6']):.1f}% inside the "
        "buffered footprints, which confirms the horizontal agreement (see also check B). "
        f"Elevated unclassified points are {100 * share_in:.1f}% inside, although the buffered "
        f"footprints cover only {100 * area_share:.1f}% of the AOI: they are concentrated on "
        f"footprints by a factor of {share_in / area_share:.1f}. So a large share of roof "
        "returns is left in class 1 in this survey, and roof extraction (M6) should use "
        "class 1 and 6 points above 2 m HAG inside footprints, not class 6 alone. The elevated "
        "class-1 points outside footprints were not analysed further; likely sources are "
        "vegetation left unclassified, other structures and the few buildings missing from "
        "Overture.\n"
    )
    w("**Check B: raster IoU with a shift search.**\n")
    transform = from_origin(x0, y0, RES, RES)
    shapes_by_ds: dict[str, list[shapely.Geometry]] = {}
    for r, g, k in zip(rows, geoms, in_aoi, strict=True):
        if k:
            shapes_by_ds.setdefault(r["dataset"], []).append(g)
    all_fp = features.rasterize(
        [(g, 1) for gs in shapes_by_ds.values() for g in gs],
        out_shape=(ny, nx),
        transform=transform,
        dtype="uint8",
    ).astype(bool)
    aoi_mask = features.rasterize(
        [(aoi.nztm, 1)], out_shape=(ny, nx), transform=transform, dtype="uint8"
    ).astype(bool)
    m = int(MAX_SHIFT / RES)
    w(
        f"Method: Overture footprints and LiDAR class-6 points rasterised to {RES} m occupancy "
        f"grids; IoU computed for shifts of the LiDAR grid up to ±{MAX_SHIFT:g} m, inside the "
        "AOI and within 6 m of the footprints of each source dataset. A best shift near (0, 0) "
        "with a clear IoU peak means the footprints and LiDAR agree in position.\n"
    )
    w("| Dataset | Buildings | Median area (m²) | IoU at (0,0) | Best IoU | Best shift E, N (m) |")
    w("|---|---|---|---|---|---|")
    from scipy.ndimage import binary_dilation

    grids: dict[str, np.ndarray] = {}
    for dsname, gs in sorted(shapes_by_ds.items(), key=lambda kv: -len(kv[1])):
        if len(gs) < 20:
            continue
        fp = features.rasterize(
            [(g, 1) for g in gs], out_shape=(ny, nx), transform=transform, dtype="uint8"
        ).astype(bool)
        region = binary_dilation(fp, iterations=int(6 / RES)) & aoi_mask
        iou = shifted_iou(fp, lidar, region, m)
        grids[dsname] = iou
        i, j = np.unravel_index(np.argmax(iou), iou.shape)
        de, dn = (j - m) * RES, -(i - m) * RES  # lidar shifted +x = east; +row = south
        med = float(np.median([g.area for g in gs]))
        w(
            f"| {dsname} | {len(gs):,} | {med:.0f} | {iou[m, m]:.3f} | {iou[i, j]:.3f} | "
            f"{de:+.1f}, {dn:+.1f} |"
        )
    li_aoi = lidar & aoi_mask
    near = binary_dilation(all_fp, iterations=int(2 / RES))
    orphan = np.count_nonzero(li_aoi & ~near) / max(1, np.count_nonzero(li_aoi))
    fp_aoi = all_fp & aoi_mask
    hit = np.count_nonzero(fp_aoi & binary_dilation(lidar, iterations=2)) / max(
        1, np.count_nonzero(fp_aoi)
    )
    w(
        "\nLiDAR building cells more than 2 m from any Overture footprint: "
        f"**{100 * orphan:.1f}%** "
        f"(buildings or roof overhang missing from Overture). Footprint cells with a LiDAR "
        f"building point within 1 m: **{100 * hit:.1f}%**.\n"
    )
    w(
        "Reading: for both datasets the IoU peak is within one 0.5 m cell of (0, 0) and barely "
        "above the unshifted value, so there is **no systematic offset larger than 0.5 m** "
        "between Overture footprints and the LiDAR. Absolute IoU is limited by sparse roof "
        "returns in 0.5 m cells, not by misalignment (see the hit rate below). The lower Esri "
        "value comes from small outlines (median area below in the table) where 0.5 m edge "
        "cells and sparse or unclassified roof points dominate.\n"
    )
    w(
        "Overlay: `docs/evidence/m3/alignment-overlay.png` (Overture footprint outlines over "
        "LiDAR points coloured by class, 200 m window centred on viewpoint `res-mansfield`).\n"
    )
    w("![Footprint-LiDAR overlay](m3/alignment-overlay.png)\n")

    # --- overlay PNG ---------------------------------------------------------------------
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    vp = next(
        v
        for v in json.loads((ROOT / "viewer" / "viewpoints.json").read_text())["viewpoints"]
        if v["id"] == "res-mansfield"
    )
    cx, cy = TO_NZTM.transform(vp["target"]["lon"], vp["target"]["lat"])
    win = (cx - 100, cy - 100, cx + 100, cy + 100)
    pts = [
        read_window(str(cache / str(a.path)), win)
        for a in tiles
        if a.path and shapely.box(*win).intersects(shapely.box(*_tile_bounds(a.id)))
    ]
    p = np.concatenate([a for a in pts if len(a)])
    fig, ax = plt.subplots(figsize=(7, 7), dpi=110)
    colours = {2: "#c8c0b0", 3: "#9bc48a", 4: "#5fa052", 5: "#2f6b2a", 6: "#d9534f", 9: "#4a90d9"}
    for cls in (2, 3, 4, 5, 9, 6):
        s = p[p["Classification"] == cls]
        if len(s):
            ax.scatter(s["X"], s["Y"], s=0.15, c=colours[cls], label=ASPRS[cls], linewidths=0)
    box = shapely.box(*win)
    for g in geoms:
        if g.intersects(box):
            for poly in getattr(g, "geoms", [g]):
                xs, ys = poly.exterior.xy
                ax.plot(xs, ys, color="black", linewidth=0.8)
    ax.set_xlim(win[0], win[2])
    ax.set_ylim(win[1], win[3])
    ax.set_aspect("equal")
    ax.set_title(f"Overture {ob.version['release']} footprints (black) over NZ20_Cant2 LiDAR")
    ax.set_xlabel("NZTM easting (m)")
    ax.set_ylabel("NZTM northing (m)")
    ax.ticklabel_format(useOffset=False, style="plain")
    ax.legend(loc="lower left", markerscale=20, fontsize=7, framealpha=0.85)
    fig.tight_layout()
    OUT_PNG.mkdir(parents=True, exist_ok=True)
    fig.savefig(OUT_PNG / "alignment-overlay.png")
    plt.close(fig)

    # --- attribution -----------------------------------------------------------------------
    w("## 6. Attribution (from the lock)\n")
    for e in sorted(lock.entries, key=lambda e: e.source_id):
        w(f"- `{e.source_id}` ({e.licence}): {e.attribution}")
    w("")
    OUT_MD.write_text(tilde("\n".join(md)) + "\n", encoding="utf-8")


def _tile_bounds(name: str) -> tuple[float, float, float, float]:
    """Bounds of an OT tile from its name, e.g. CL2_BW24_2020_1000_4015.laz."""
    parts = name.removesuffix(".laz").split("_")
    sheet, scale, rc = parts[1], int(parts[3]), parts[4]
    half = len(rc) // 2
    return SheetTile(sheet, scale, int(rc[:half]), int(rc[half:])).bounds()


if __name__ == "__main__":
    main()
