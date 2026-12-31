# SPDX-License-Identifier: AGPL-3.0-or-later
"""Score a product's trees against a city's tree register, which the build did not use (V5(d)).

    score_trees.py <product> --register trees.gpkg [--height COL] [--crown COL]
        [--only COL=VALUE,VALUE ...] [--json OUT] [--per-tree CSV]

``--register`` is any vector file of points with a stated coordinate system. ``--height``
and ``--crown`` name its columns with the tree's height and crown **diameter** in metres.
``--only`` keeps the records with one of these values (e.g. standing trees).

A register lists a city's own trees, not private ones. So a drawn tree that is not in it is
not an error, and this script counts none. What it measures:

- **Found:** registered trees with a drawn tree of their own within ``--reach`` metres
  (3 by default). Each drawn tree answers for one registered tree at most: the pairing with
  the most matches, then the least total distance.
- **By chance:** the same share after moving the whole register 15 to 40 m in eight
  directions (the mean). Dense trees match anything, so read "found" against this.
- **Under a crown:** registered trees that stand under a drawn crown or canopy, and the
  same by chance.
- **What became of the others:** the drawn crown over it belongs to no registered tree (the
  crown's middle is off by more than the reach), or to another one (two trees drawn as
  one), or only a canopy patch covers it, or nothing does.
- **Distance, height and crown errors** of the matched pairs, drawn minus registered.

Registered trees nearer to the site's edge than the largest shift are left out, so that every
shifted copy stays inside. Not run in CI.
"""

from __future__ import annotations

import argparse
import json
import sys
from collections.abc import Callable, Mapping, Sequence
from pathlib import Path
from typing import TYPE_CHECKING, Any

import numpy as np

if TYPE_CHECKING:
    import geopandas as gpd
    import shapely

Array = np.ndarray[Any, Any]
SHIFTS_M = (15.0, 40.0)
OUTCOMES = (
    "found", "crown_off_centre", "in_another_trees_crown", "in_a_canopy_patch", "not_drawn",
)  # fmt: skip
BANDS_M = ((0.0, 5.0), (5.0, 10.0), (10.0, 20.0), (20.0, float("inf")))


def match(register: Array, drawn: Array, reach: float) -> tuple[Array, Array]:
    """One-to-one pairs ``(register index, drawn index)`` at most ``reach`` apart: as many
    as possible, then the least total distance."""
    from scipy.optimize import linear_sum_assignment
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    from scipy.spatial import cKDTree

    none = np.empty(0, dtype=int)
    if not len(register) or not len(drawn):
        return none, none
    near = cKDTree(register).sparse_distance_matrix(cKDTree(drawn), reach, output_type="coo_matrix")
    if not near.nnz:
        return none, none
    n, m = len(register), len(drawn)
    links = coo_matrix((np.ones(near.nnz), (near.row, near.col + n)), shape=(n + m, n + m))
    _, label = connected_components(links, directed=False)
    order = np.argsort(label[near.row], kind="stable")
    row, col, dist = near.row[order], near.col[order], near.data[order]
    cuts = np.flatnonzero(np.diff(label[row])) + 1
    left: list[int] = []
    right: list[int] = []
    for r, c, d in zip(np.split(row, cuts), np.split(col, cuts), np.split(dist, cuts), strict=True):
        a, i = np.unique(r, return_inverse=True)
        b, j = np.unique(c, return_inverse=True)
        # a missing pair costs more than any whole set of real ones
        far = (reach + 1.0) * (min(len(a), len(b)) + 1)
        cost = np.full((len(a), len(b)), far)
        cost[i, j] = d
        p, q = linear_sum_assignment(cost)
        ok = cost[p, q] < far
        left += a[p[ok]].tolist()
        right += b[q[ok]].tolist()
    s = np.argsort(left)
    return np.asarray(left, dtype=int)[s], np.asarray(right, dtype=int)[s]


def by_chance(register: Array, share: Callable[[Array], float]) -> float:
    """The mean of ``share`` when the register is moved 15 to 40 m, eight ways."""
    out = []
    for k, r in enumerate(np.linspace(*SHIFTS_M, 8)):
        t = k * 3 * np.pi / 4  # neighbours in distance point different ways
        out.append(share(register + r * np.array([np.cos(t), np.sin(t)])))
    return round(float(np.mean(out)), 4)


def share_found(register: Array, drawn: Array, reach: float) -> float:
    return len(match(register, drawn, reach)[0]) / len(register)


def covered(xy: Array, crowns: shapely.STRtree, canopy: shapely.STRtree) -> Array:
    """Which points stand under a crown or a canopy patch."""
    import shapely

    out = np.zeros(len(xy), dtype=bool)
    for shapes in (crowns, canopy):
        out[shapes.query(shapely.points(xy), predicate="intersects")[0]] = True
    return out


def errors(e: Array) -> dict[str, float | int]:
    e = e[np.isfinite(e)]
    if not len(e):
        return {"n": 0}
    return {
        "n": len(e),
        "median": round(float(np.median(e)), 2),
        "p5": round(float(np.percentile(e, 5)), 2),
        "p95": round(float(np.percentile(e, 95)), 2),
        "mean_abs": round(float(np.mean(np.abs(e))), 2),
        "rmse": round(float(np.sqrt(np.mean(e**2))), 2),
    }


def score(
    register: gpd.GeoDataFrame,
    trees: gpd.GeoDataFrame,
    canopy: Sequence[Any],
    aoi: Any,
    reach: float,
) -> tuple[dict[str, Any], gpd.GeoDataFrame]:
    """The report and the registered trees with their match. ``register`` has the columns
    ``height`` and ``crown`` (metres, may be NaN); everything is in one metric system."""
    import shapely

    inner = shapely.buffer(aoi, -SHIFTS_M[1])
    reg = register[shapely.within(register.geometry.to_numpy(), inner)].reset_index(drop=True)
    if not len(reg):
        raise SystemExit("no registered tree stands inside the site")
    a = shapely.get_coordinates(reg.geometry.to_numpy())
    b = shapely.get_coordinates(shapely.centroid(trees.geometry.to_numpy()))
    i, j = match(a, b, reach)
    height = trees["height_m"].to_numpy(float)
    crown = 2.0 * trees["crown_radius_m"].to_numpy(float)
    for c in ("distance_m", "drawn_height_m", "drawn_crown_m"):
        reg[c] = np.nan
    reg.loc[i, "distance_m"] = np.hypot(*(a[i] - b[j]).T)
    reg.loc[i, "drawn_height_m"] = height[j]
    reg.loc[i, "drawn_crown_m"] = crown[j]
    crowns = shapely.buffer(shapely.points(b), crown / 2.0)
    tree, patch = shapely.STRtree(crowns), shapely.STRtree(np.asarray(canopy, dtype=object))
    of, by = tree.query(shapely.points(a), predicate="intersects")
    reg["under_crown"] = under = covered(a, tree, patch)
    found = reg["distance_m"].notna().to_numpy()
    taken = np.zeros(len(b), dtype=bool)
    taken[j] = True
    free = np.zeros(len(reg), dtype=bool)
    free[of[~taken[by]]] = True
    shared = np.zeros(len(reg), dtype=bool)
    shared[of[taken[by]]] = True
    reg["outcome"] = np.select(
        [found, free, shared, under],
        ["found", "crown_off_centre", "in_another_trees_crown", "in_a_canopy_patch"],
        "not_drawn",
    )
    h = reg["height"].to_numpy(float)

    def share(x: Array) -> float | None:
        return round(float(x.mean()), 4) if len(x) else None

    bands: dict[str, Any] = {}
    for lo, hi in BANDS_M:
        k = (h >= lo) & (h < hi)
        if k.any():
            name = f"{lo:g} m and over" if np.isinf(hi) else f"{lo:g} to {hi:g} m"
            bands[name] = {
                "registered": int(k.sum()),
                "found_share": share(found[k]),
                "found_by_chance": by_chance(a[k], lambda xy: share_found(xy, b, reach)),
                "under_crown_share": share(under[k]),
            }
    return {
        "registered": len(reg),
        "drawn_in_site": len(b),
        "reach_m": reach,
        "found": int(found.sum()),
        "found_share": share(found),
        "found_by_chance": by_chance(a, lambda xy: share_found(xy, b, reach)),
        "under_crown_share": share(under),
        "under_crown_by_chance": by_chance(a, lambda xy: float(covered(xy, tree, patch).mean())),
        "outcome": {k: share((reg["outcome"] == k).to_numpy()) for k in OUTCOMES},
        "distance_m": errors(reg["distance_m"].to_numpy(float)),
        "height_m": errors(reg["drawn_height_m"].to_numpy(float) - h),
        "crown_diameter_m": errors(
            reg["drawn_crown_m"].to_numpy(float) - reg["crown"].to_numpy(float)
        ),
        "by_height": bands,
    }, reg


def keep(table: gpd.GeoDataFrame, only: Mapping[str, Sequence[str]]) -> gpd.GeoDataFrame:
    for col, values in only.items():
        if col not in table:
            raise SystemExit(f"the register has no column {col!r}: {', '.join(table.columns)}")
        table = table[table[col].astype(str).isin(list(values))]
    return table


def main() -> int:
    import geopandas as gpd
    import shapely

    from three_dgeo_tiles import crs
    from three_dgeo_tiles.sources.lock import SourceLock

    ap = argparse.ArgumentParser(description=__doc__.split("\n", 1)[0])
    ap.add_argument("product", type=Path)
    ap.add_argument("--register", type=Path, required=True)
    ap.add_argument("--aoi", type=Path, required=True, help="the site's outline (GeoJSON)")
    ap.add_argument("--height", help="the register's height column (m)")
    ap.add_argument("--crown", help="the register's crown diameter column (m)")
    ap.add_argument("--only", action="append", default=[], metavar="COL=VALUE,VALUE")
    ap.add_argument("--reach", type=float, default=3.0)
    ap.add_argument("--json", type=Path)
    ap.add_argument("--per-tree", type=Path)
    args = ap.parse_args()

    lock = SourceLock.model_validate_json((args.product / "source_lock.json").read_text())
    crs.set_region(lock.region or "nz")  # locks from before regions are New Zealand
    to = crs.horizontal_crs()
    reg = gpd.read_file(args.register)
    if reg.crs is None:
        raise SystemExit("the register states no coordinate system")
    only = {c: v.split(",") for c, _, v in (o.partition("=") for o in args.only)}
    reg = keep(reg[reg.geometry.notna() & ~reg.geometry.is_empty], only).to_crs(to)
    for name, col in (("height", args.height), ("crown", args.crown)):
        v = reg[col].astype(float).to_numpy() if col else np.full(len(reg), np.nan)
        reg[name] = np.where(v > 0, v, np.nan)  # registers write 0 for "not measured"
    d = gpd.read_parquet(args.product / "metadata" / "features.parquet").to_crs(to)
    aoi = shapely.union_all(gpd.read_file(args.aoi).to_crs(to).geometry.to_numpy())
    for what, g in (("the register", reg), ("the product", d)):
        if not len(g) or not np.isfinite(g.total_bounds).all():
            raise SystemExit(f"{what} has no usable coordinates")
    report, table = score(
        reg, d[d.feature_type == "tree"],
        list(d[d.feature_type == "canopy"].geometry), aoi, args.reach,
    )  # fmt: skip
    text = json.dumps(report, indent=1) + "\n"
    sys.stdout.write(text)
    if args.json:
        args.json.write_text(text, encoding="utf-8")
    if args.per_tree:
        table.drop(columns="geometry").to_csv(args.per_tree, index=False)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
