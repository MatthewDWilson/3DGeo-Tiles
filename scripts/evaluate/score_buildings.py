# SPDX-License-Identifier: AGPL-3.0-or-later
"""Score a product's buildings against official 3D buildings (V1-PLAN, validation).

The product's buildings are read from its finished tiles, as a user gets them. The
reference is the ``buildings_3d`` source of another product's lock (for example Zurich's
swissBUILDINGS3D). A product built *with* that source is refused: a build cannot be
scored against data it used.

What is measured, for each official building in the area of interest:

- **Found:** at least half of its footprint is under the product's footprints. The
  product's buildings that are mostly under no official one are counted as extra.
- **Height:** the median difference between the two roof surfaces (product minus
  official) over a grid inside both footprints, one number per building.
- **Roof:** the RMSE of the same differences, and the RMSE left after the building's own
  height difference is taken out (the roof's shape).

With ``--surface`` (a raster of surface heights in the same projection and height
system, such as a LiDAR surface model), both building sets are also compared with that
surface. It shows how much of a difference is the reference's own.

Usage::

    pixi run python scripts/evaluate/score_buildings.py PRODUCT --reference-lock LOCK
        [--aoi AOI.geojson] [--surface DSM.tif] [--json OUT] [--per-building OUT.csv]
        [--workers N]

The reference's files are read from ``$THREEDGEO_DATA_DIR`` and checked against the
lock's sha256. Nothing is downloaded or written there. The report has no timestamps.
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
import multiprocessing
import sys
from collections import defaultdict
from collections.abc import Callable, Iterable, Mapping, Sequence
from concurrent.futures import ProcessPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely

from three_dgeo_tiles.buildings.official import covered_share, load_entry, roof_top_at

FloatArray = npt.NDArray[np.float64]

#: A building counts as found, or as extra, by this share of its footprint.
MATCH_SHARE = 0.5
#: Grid spacing of the roof comparison, and the margin inside both footprints that keeps
#: walls out of it (m).
STEP_M = 0.5
INSET_M = 0.5
#: Fewer grid points than this on a building say nothing about its height.
MIN_POINTS = 8
#: Official footprint classes (m2): lower bounds.
SIZES = (("under 30 m2", 0.0), ("30 to 100 m2", 30.0), ("100 to 500 m2", 100.0),
         ("500 m2 and over", 500.0))  # fmt: skip


@dataclass
class Solid:
    """One building: its triangles in the processing CRS (x, y, H) and its outline."""

    id: str
    xyz: FloatArray
    tris: npt.NDArray[np.int64]
    footprint: shapely.Geometry
    info: dict[str, Any] = field(default_factory=dict)


#: What the worker processes read: set just before they are forked, so that nothing
#: large is copied to them.
_SHARED: dict[str, Any] = {}


def _map(fn: Callable[[int], Any], n: int, workers: int) -> list[Any]:
    """``[fn(0), ..., fn(n - 1)]``, in forked processes when ``workers`` is over 1.
    ``fn`` takes its data from :data:`_SHARED`, and the order is always the same."""
    if workers <= 1 or n < 2 * workers:
        return [fn(i) for i in range(n)]
    context = multiprocessing.get_context("fork")
    with ProcessPoolExecutor(workers, mp_context=context) as pool:
        return list(pool.map(fn, range(n), chunksize=max(1, n // (workers * 8))))


def size_class(area: float) -> str:
    return next(name for name, low in reversed(SIZES) if area >= low)


def summary(values: Iterable[float]) -> dict[str, float | int | None]:
    """Count, median, median size, RMSE and the 5th and 95th percentiles."""
    v = np.asarray(list(values), dtype=np.float64)
    v = v[np.isfinite(v)]
    if not len(v):
        return {"n": 0, "median": None, "median_abs": None, "rmse": None, "p05": None, "p95": None}
    q = np.percentile(v, [5, 50, 95])
    return {
        "n": len(v),
        "median": round(float(q[1]), 3),
        "median_abs": round(float(np.median(np.abs(v))), 3),
        "rmse": round(float(np.sqrt(np.mean(v**2))), 3),
        "p05": round(float(q[0]), 3),
        "p95": round(float(q[2]), 3),
    }


def grid_in(geom: shapely.Geometry, step: float = STEP_M) -> tuple[FloatArray, FloatArray]:
    """The points of a grid tied to the map (multiples of ``step``) inside ``geom``."""
    if geom.is_empty:
        return np.zeros(0), np.zeros(0)
    x0, y0, x1, y1 = geom.bounds
    xs = np.arange(np.ceil(x0 / step), np.floor(x1 / step) + 1) * step
    ys = np.arange(np.ceil(y0 / step), np.floor(y1 / step) + 1) * step
    x, y = (a.ravel() for a in np.meshgrid(xs, ys))
    shapely.prepare(geom)
    inside = shapely.contains_xy(geom, x, y)
    return x[inside], y[inside]


def tops(solids: Sequence[Solid], x: FloatArray, y: FloatArray) -> FloatArray:
    """The highest roof of ``solids`` above each point; NaN where there is none."""
    out = np.full(len(x), np.nan)
    for s in solids:
        out = np.fmax(out, roof_top_at(s.xyz, s.tris, x, y))
    return out


def _row(i: int) -> dict[str, Any]:
    """The comparison of reference building ``i`` of :data:`_SHARED`."""
    r, share = _SHARED["reference"][i], _SHARED["shares"][i]
    built, tree, surface = _SHARED["built"], _SHARED["tree"], _SHARED["surface"]
    area = float(r.footprint.area)
    row: dict[str, Any] = {
        "id": r.id, "area_m2": round(area, 1), "size": size_class(area),
        "covered": round(float(share), 3), "found": bool(share >= MATCH_SHARE),
        "lod": "", "points": 0,
    }  # fmt: skip
    if tree is None or not row["found"]:
        return row
    hits = sorted(int(j) for j in tree.query(r.footprint, predicate="intersects"))
    near = [built[j] for j in hits]
    # the built building that covers most of it says how it was made
    main = max(near, key=lambda b: (shapely.intersection(b.footprint, r.footprint).area, b.id))
    row["lod"] = str(main.info.get("lod", ""))
    row["height_source"] = str(main.info.get("height_source", ""))
    both = shapely.intersection(
        r.footprint.buffer(-INSET_M),
        shapely.union_all([b.footprint.buffer(-INSET_M) for b in near]),
    )
    x, y = grid_in(both)
    zb, zr = tops(near, x, y), tops([r], x, y)
    ok = np.isfinite(zb) & np.isfinite(zr)
    row["points"] = int(ok.sum())
    if row["points"] < MIN_POINTS:
        return row
    d = zb[ok] - zr[ok]
    h = float(np.median(d))
    row["height_m"] = h
    row["roof_rmse_m"] = float(np.sqrt(np.mean(d**2)))
    row["roof_shape_rmse_m"] = float(np.sqrt(np.mean((d - h) ** 2)))
    if surface is not None:
        zs = np.asarray(surface(x[ok], y[ok]), dtype=np.float64)
        seen = np.isfinite(zs)
        if int(seen.sum()) >= MIN_POINTS:
            row["built_minus_surface_m"] = float(np.median(zb[ok][seen] - zs[seen]))
            row["reference_minus_surface_m"] = float(np.median(zr[ok][seen] - zs[seen]))
    return row


def compare(
    built: Sequence[Solid], reference: Sequence[Solid], surface: Any = None, workers: int = 1
) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """One row per reference building, and one per built building.

    ``surface(x, y)`` gives surface heights (NaN where there are none)."""
    b_fp = [b.footprint for b in built]
    r_fp = [r.footprint for r in reference]
    _SHARED.update(
        built=built, reference=reference, surface=surface, shares=covered_share(r_fp, b_fp),
        tree=shapely.STRtree(b_fp) if b_fp else None,
    )  # fmt: skip
    rows = _map(_row, len(reference), workers)
    extra = [
        {"id": b.id, "area_m2": round(float(b.footprint.area), 1), "covered": round(float(s), 3)}
        for b, s in zip(built, covered_share(b_fp, r_fp), strict=True)
    ]
    return rows, extra


def _part(rows: Sequence[Mapping[str, Any]]) -> dict[str, Any]:
    found = [r for r in rows if r["found"]]
    out: dict[str, Any] = {
        "official": len(rows),
        "found": len(found),
        "found_share": round(len(found) / len(rows), 4) if rows else None,
        "height_m": summary(r["height_m"] for r in found if "height_m" in r),
        "roof_rmse_m": summary(r["roof_rmse_m"] for r in found if "roof_rmse_m" in r),
        "roof_shape_rmse_m": summary(
            r["roof_shape_rmse_m"] for r in found if "roof_shape_rmse_m" in r
        ),
    }
    for key in ("built_minus_surface_m", "reference_minus_surface_m"):
        vals = [r[key] for r in found if key in r]
        if vals:
            out[key] = summary(vals)
    return out


def report(
    rows: Sequence[Mapping[str, Any]],
    built_rows: Sequence[Mapping[str, Any]],
    built: Sequence[Solid],
    reference: Sequence[Solid],
) -> dict[str, Any]:
    """The report's numbers: everything, by size and by how the building was made."""
    b_all = shapely.union_all([b.footprint for b in built]) if built else shapely.Polygon()
    r_all = shapely.union_all([r.footprint for r in reference]) if reference else shapely.Polygon()
    inter, union = shapely.intersection(b_all, r_all).area, shapely.union(b_all, r_all).area
    by_lod: dict[str, list[Mapping[str, Any]]] = defaultdict(list)
    for r in rows:
        if r["found"]:
            by_lod[r["lod"]].append(r)
    unmatched = [b for b in built_rows if b["covered"] < MATCH_SHARE]
    return {
        "all": _part(rows),
        "by_size": {n: _part([r for r in rows if r["size"] == n]) for n, _ in SIZES},
        "by_lod": {k: _part(v) for k, v in sorted(by_lod.items())},
        "built": {
            "buildings": len(built_rows),
            "extra": len(unmatched),
            "extra_share": round(len(unmatched) / len(built_rows), 4) if built_rows else None,
            "extra_under_30_m2": sum(b["area_m2"] < 30 for b in unmatched),
        },
        "footprint_area": {
            "official_m2": round(r_all.area),
            "built_m2": round(b_all.area),
            "official_covered_share": round(inter / r_all.area, 4) if r_all.area else None,
            "intersection_over_union": round(inter / union, 4) if union else None,
        },
    }


# ------------------------------------------------------------------------ reading


def read_product(product: Path, transformer: Any) -> list[Solid]:
    """The buildings of a product's finest tiles, back in the processing CRS."""
    import pyarrow.parquet as pq

    from three_dgeo_tiles import crs
    from three_dgeo_tiles.gltf.reader import read_glb, read_property_table

    layer = product / "layers" / "buildings"
    root = json.loads((layer / "tileset.json").read_text(encoding="utf-8"))["root"]
    # column-major in the file, so rows of this array act on row vectors
    to_ecef = np.asarray(root["transform"], dtype=np.float64).reshape(4, 4)
    levels = [int(p.name) for p in (layer / "tiles").iterdir() if p.name.isdigit()]
    parts: dict[str, list[FloatArray]] = defaultdict(list)
    for path in sorted((layer / "tiles" / str(max(levels))).rglob("*.glb")):
        ids = read_property_table(path).get("feature_id", [])
        for prim in read_glb(path):
            if prim.feature_ids is None:
                continue
            enu = crs.gltf_to_enu(prim.positions)
            ecef = enu @ to_ecef[:3, :3] + to_ecef[3, :3]
            lon, lat, h = crs.ecef_to_geodetic(ecef).T
            x, y = crs.to_projected().transform(lon, lat)
            _, _, z = transformer.transform(lon, lat, h, direction="INVERSE", errcheck=True)
            tri = np.column_stack([x, y, z])[prim.indices]
            owner = np.asarray(prim.feature_ids)[prim.indices[:, 0]]
            order = np.argsort(owner, kind="stable")
            cuts = np.flatnonzero(np.diff(owner[order])) + 1
            for group in np.split(order, cuts):
                if len(group):
                    parts[ids[int(owner[group[0]])]].append(tri[group])
    table = pq.read_table(
        product / "metadata" / "features.parquet",
        columns=["feature_id", "geometry", "lod", "height_source"],
        filters=[("feature_type", "=", "building")],
    ).to_pylist()
    out = []
    for row in sorted(table, key=lambda r: r["feature_id"]):
        tris = parts.get(row["feature_id"])
        if not tris or row["geometry"] is None:
            continue
        t = np.concatenate(tris)
        out.append(
            Solid(
                row["feature_id"],
                t.reshape(-1, 3),
                np.arange(3 * len(t)).reshape(-1, 3),
                shapely.make_valid(shapely.from_wkb(row["geometry"])),
                {"lod": row["lod"], "height_source": row["height_source"]},
            )
        )
    return out


def checked_file(entry: Any, asset: Any, cache_root: Path) -> Path:
    """The cached file of a locked asset, after checking its sha256."""
    from three_dgeo_tiles.sources.local_file import asset_path

    path = asset_path(entry, asset, cache_root)
    if path is None or not path.is_file():
        raise SystemExit(f"{entry.source_id}: {asset.id} is not in the data folder")
    if asset.sha256 and hashlib.sha256(path.read_bytes()).hexdigest() != asset.sha256:
        raise SystemExit(f"{entry.source_id}: {asset.id} does not match the lock's sha256")
    return path


def _tile(i: int) -> dict[str, Any]:
    """The buildings of official tile ``i`` of :data:`_SHARED`, without their images."""
    entry, files, tr = _SHARED["entry"], _SHARED["files"], _SHARED["transformer"]
    _, found = load_entry(entry, [files[i]], tr)
    return found


def _outline(i: int) -> shapely.Geometry:
    return shapely.make_valid(_SHARED["official"][i].footprint())


def read_reference(
    lock: Any, cache_root: Path, aoi: shapely.Geometry, tr: Any, workers: int = 1
) -> list[Solid]:
    """The official buildings of ``lock`` whose middle is in ``aoi``."""
    out = []
    for entry in sorted((e for e in lock.entries if e.role == "buildings_3d"),
                        key=lambda e: (int(e.query.get("priority", 1)), e.source_id)):  # fmt: skip
        files = sorted((a.id, checked_file(entry, a, cache_root)) for a in entry.assets
                       if a.role == "data")  # fmt: skip
        _SHARED.update(entry=entry, files=files, transformer=tr)
        found: dict[str, Any] = {}
        for tile in _map(_tile, len(files), workers):
            for bid, b in tile.items():  # a building split across tiles keeps all its parts
                if bid in found:
                    found[bid].parts.extend(b.parts)
                else:
                    found[bid] = b
        ids = sorted(found)
        _SHARED["official"] = [found[bid] for bid in ids]
        for bid, fp in zip(ids, _map(_outline, len(ids), workers), strict=True):
            b = found[bid]
            if fp.is_empty or not aoi.contains(fp.representative_point()):
                continue
            offsets = np.cumsum([0, *(len(p.xyz) for p in b.parts)])
            tris = np.concatenate([p.tris + o for p, o in zip(b.parts, offsets, strict=False)])
            out.append(Solid(bid, b.xyz, tris, fp, {"source": entry.source_id}))
    return out


def surface_sampler(path: Path) -> Any:
    """Nearest-cell heights of a raster in the processing CRS; NaN outside and at nodata."""
    import rasterio

    with rasterio.open(path) as src:
        data = src.read(1, masked=True).astype(np.float64).filled(np.nan)
        inverse = ~src.transform

    def sample(x: FloatArray, y: FloatArray) -> FloatArray:
        col, row = inverse * (x, y)
        c, r = np.floor(col).astype(int), np.floor(row).astype(int)
        ok = (r >= 0) & (c >= 0) & (r < data.shape[0]) & (c < data.shape[1])
        out = np.full(len(x), np.nan)
        out[ok] = data[r[ok], c[ok]]
        return out

    return sample


def main() -> int:
    from three_dgeo_tiles import crs
    from three_dgeo_tiles.config import data_dir, repo_root
    from three_dgeo_tiles.sources.lock import SourceLock

    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("product", type=Path)
    ap.add_argument("--reference-lock", type=Path, required=True)
    ap.add_argument("--aoi", type=Path, help="default: aois/<aoi_id>.geojson")
    ap.add_argument("--surface", type=Path, help="surface heights, in the processing CRS")
    ap.add_argument("--workers", type=int, default=4)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--per-building", type=Path, help="one CSV row per official building")
    args = ap.parse_args()

    lock = SourceLock.read(args.reference_lock)
    own = SourceLock.read(args.product / "source_lock.json")
    if own.aoi_sha256 != lock.aoi_sha256:
        raise SystemExit("the product and the reference are of different areas")
    used = {e.source_id for e in lock.entries if e.role == "buildings_3d"}
    if not used:
        raise SystemExit("the reference lock has no buildings_3d source")
    if used & {e.source_id for e in own.entries}:
        raise SystemExit("the product was built with the reference, so it can't be scored on it")
    crs.set_region(lock.region or "nz")
    transformer = crs.vertical_transformer()
    aoi_file = args.aoi or (repo_root() or Path.cwd()) / "aois" / f"{lock.aoi_id}.geojson"
    doc = json.loads(aoi_file.read_text(encoding="utf-8"))
    shapes = [shapely.from_geojson(json.dumps(f["geometry"])) for f in doc["features"]]
    aoi = shapely.transform(
        shapely.union_all(shapes),
        lambda xy: np.column_stack(crs.to_projected().transform(*xy.T)),
    )
    built = read_product(args.product, transformer)
    reference = read_reference(lock, data_dir() / "sources", aoi, transformer, args.workers)
    sampler = surface_sampler(args.surface) if args.surface else None
    rows, built_rows = compare(built, reference, sampler, args.workers)
    doc_out = {
        "aoi_id": lock.aoi_id,
        "profile": own.profile,
        "generator": own.generator,
        "product": args.product.resolve().name,
        "reference": sorted(used),
        "surface": args.surface.name if args.surface else None,
        "limits": {"match_share": MATCH_SHARE, "step_m": STEP_M, "inset_m": INSET_M,
                   "min_points": MIN_POINTS},
        **report(rows, built_rows, built, reference),
    }  # fmt: skip
    text = json.dumps(doc_out, indent=1, sort_keys=True) + "\n"
    if args.json:
        args.json.write_text(text, encoding="utf-8")
    if args.per_building:
        names = ["id", "area_m2", "size", "covered", "found", "lod", "height_source", "points",
                 "height_m", "roof_rmse_m", "roof_shape_rmse_m", "built_minus_surface_m",
                 "reference_minus_surface_m"]  # fmt: skip
        with args.per_building.open("w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, names, restval="")
            w.writeheader()
            w.writerows({k: round(v, 3) if isinstance(v, float) else v for k, v in r.items()}
                        for r in rows)  # fmt: skip
    sys.stdout.write(text)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
