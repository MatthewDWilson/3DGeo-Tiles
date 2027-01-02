# SPDX-License-Identifier: AGPL-3.0-or-later
"""Example renders for the vegetation catalogue (``docs/catalogue/vegetation.md``).

For each value of a tree ``style_choices`` key (``archetype`` for the merged trees,
``detail_model`` for instanced detail trees, ADR 0086), pick one representative tree in
a product: within 25% of the median height of its class, with the fewest other trees
within 20 m (ties by feature ID). Frame it at a fixed heading (north), pitch and range
relative to its height, under the viewer's fixed sun (ADR 0085), at 1280×800 in headless
Chromium, and save a crop.

    3dgeo-heavy pixi run python scripts/evaluate/catalogue_renders.py \\
        <product> <out-dir> --key archetype [--range-k 3.2] [--pitch -12]
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
from render_compare import HEIGHT, WIDTH, lonlat, render

from three_dgeo_tiles.stylecal.review import View

NEIGHBOUR_M = 20.0


def clear_view(
    x: float,
    y: float,
    range_m: float,
    pitch_deg: float,
    buildings: Any,
    crowns: Any = None,
    own_radius_m: float = 0.0,
) -> bool:
    """No building footprint, and no other tree's crown or canopy patch, on the ground
    band from just outside the tree's own crown to 20% beyond the camera (heading north,
    so to the south), 5 m either side. Flat ends: a round end reached back into the
    tree's own crown, so the crown check never passed (A2)."""
    import math

    from shapely.geometry import LineString

    back = range_m * math.cos(math.radians(pitch_deg))
    start = own_radius_m + 1.0  # outside the tree's own crown
    line = LineString([(x, y - start), (x, y - 1.2 * back)]).buffer(5.0, cap_style="flat")
    if len(buildings.query(line, predicate="intersects")):
        return False
    return crowns is None or not len(crowns.query(line, predicate="intersects"))


def pick(
    companion: gpd.GeoDataFrame,
    key: str,
    range_k: float = 3.2,
    pitch: float = -12.0,
    where: dict[str, Any] | None = None,
    same_as: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """One representative tree per value of ``style_choices[key]``, seen clear of
    buildings; with ``where``, only among trees whose ``style_choices`` have those
    values (``{"leaf_off": True}``: a tree drawn bare in a leaf-off build)."""
    buildings = companion[companion["feature_type"] == "building"].geometry.sindex
    every = companion[companion["feature_type"] == "tree"]
    radius = every["crown_radius_m"].fillna(2.0).to_numpy()
    canopy = companion[companion["feature_type"] == "canopy"].geometry
    crowns = gpd.GeoSeries([*every.geometry.buffer(radius), *canopy], crs=companion.crs).sindex
    trees = companion[companion["feature_type"] == "tree"].copy()
    trees["v_"] = [json.loads(c).get(key) if isinstance(c, str) else None
                   for c in trees["style_choices"]]  # fmt: skip
    trees = trees[trees["v_"].notna()]
    if where:
        keep = [all(json.loads(c).get(k) == v for k, v in where.items())
                for c in trees["style_choices"]]  # fmt: skip
        trees = trees[keep]
    if same_as is not None:  # the same value in another build (a seasons pair)
        ids, vals = trees["feature_id"], trees["v_"]
        trees = trees[[same_as.get(f) == v for f, v in zip(ids, vals, strict=True)]]
    xy = np.c_[trees.geometry.x.to_numpy(), trees.geometry.y.to_numpy()]
    from scipy.spatial import cKDTree

    # neighbours among all trees, not only the picked kind: any tree can stand in the view
    kd = cKDTree(np.c_[every.geometry.x.to_numpy(), every.geometry.y.to_numpy()])
    trees["nb_"] = [len(n) - 1 for n in kd.query_ball_point(xy, NEIGHBOUR_M)]
    out = {}
    for v, g in sorted(trees.groupby("v_"), key=lambda kv: str(kv[0])):
        med = float(g["height_m"].median())
        near = g[(g["height_m"] - med).abs() <= 0.25 * med].sort_values(["nb_", "feature_id"])
        best, sightline = near.iloc[0], "not clear"
        for check, obstacles in (("clear", crowns), ("clear of buildings", None)):
            hit = next(
                (t for _, t in near.iterrows()
                 if clear_view(t.geometry.x, t.geometry.y,
                               max(range_k * float(t["height_m"]), 12.0), pitch, buildings,
                               obstacles, float(t["crown_radius_m"] or 0.0))),
                None,
            )  # fmt: skip
            if hit is not None:
                best, sightline = hit, check
                break
        out[str(v)] = {
            "feature_id": best["feature_id"], "x": best.geometry.x, "y": best.geometry.y,
            "z": float(best["base_elev_m"]), "height_m": float(best["height_m"]),
            "neighbours": int(best["nb_"]), "count": len(g), "sightline": sightline,
        }  # fmt: skip
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("product", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("--key", default="archetype")
    ap.add_argument("--range-k", type=float, default=3.2, help="Range as a multiple of height.")
    ap.add_argument("--pitch", type=float, default=-12.0)
    ap.add_argument(
        "--picks",
        type=Path,
        help="Reuse an earlier run's picks (the same cameras, another product).",
    )
    ap.add_argument(
        "--where",
        action="append",
        default=[],
        help="Pick only trees whose style_choices have KEY=VALUE (JSON value), e.g. "
        "leaf_off=true: the seasons pair is chosen on a tree drawn bare (ADR 0088).",
    )
    ap.add_argument(
        "--same-as",
        type=Path,
        help="Pick only trees with the same value of --key in this other product.",
    )
    a = ap.parse_args()
    where = {k: json.loads(v) for k, v in (w.split("=", 1) for w in a.where)}
    same_as = None
    if a.same_as:
        other = gpd.read_parquet(a.same_as / "metadata" / "features.parquet")
        other = other[other["feature_type"] == "tree"]
        pairs = zip(other["feature_id"], other["style_choices"], strict=True)
        same_as = {f: json.loads(c).get(a.key) for f, c in pairs}
    a.out.mkdir(parents=True, exist_ok=True)
    comp = gpd.read_parquet(a.product / "metadata" / "features.parquet")
    if a.picks:
        picks = json.loads(a.picks.read_text(encoding="utf-8"))["picks"]
        for p in picks.values():
            p.pop("image", None)
    else:
        picks = pick(comp, a.key, a.range_k, a.pitch, where, same_as)
    views = [
        View(
            "tree",
            v,
            p["feature_id"],
            p["x"],
            p["y"],
            p["z"] + 0.45 * p["height_m"],
            p["count"],
            max(a.range_k * p["height_m"], 12.0),
            a.pitch,
        )
        for v, p in picks.items()
    ]
    shots, info = render(a.product, lonlat(a.product, views), views, a.out, a.key)
    for (v, p), shot in zip(picks.items(), shots, strict=True):
        im = Image.open(shot)
        w, h = im.size
        crop = im.crop((w // 2 - h // 2, int(h * 0.05), w // 2 + h // 2, int(h * 0.95)))
        crop.resize((480, 432)).save(a.out / f"{a.key}-{v}.jpg", quality=82)
        shot.unlink()
        p["image"] = f"{a.key}-{v}.jpg"
    render_info = {**info, "size": [WIDTH, HEIGHT], "heading_deg": 0, "pitch_deg": a.pitch,
                   "range_per_height": a.range_k}  # fmt: skip
    doc = {"product": a.product.name, "aoi": a.product.parent.name, "key": a.key,
           "render": render_info, "picks": picks}  # fmt: skip
    (a.out / f"{a.key}.json").write_text(json.dumps(doc, indent=2, sort_keys=True) + "\n")
    sys.stdout.write(f"{len(picks)} renders -> {a.out}\n")


if __name__ == "__main__":
    main()
