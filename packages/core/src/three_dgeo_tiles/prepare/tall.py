# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tops of tall buildings that a survey marks as noise (register row 68).

Some surveys put everything above a fixed height into the noise classes. In the USGS
survey of Tucson nearly all points above about 75 m are class 18 (high noise), and the
roofs of the three tallest towers with them. Real noise is there too: 100 points at
1,625 m over a house, and a few at 160 m over the centre.

A noise point is taken back as a building point only when it is inside a building's
outline and joined to that building's other points: the points of the outline are put
into cubes of ``cell_m``, and cubes that touch (also by a corner) are joined. A group
counts when it holds an ordinary point. The outline must gain at least ``min_points``
points more than ``over_m`` above its highest ordinary points, so a building whose top
was measured normally is left as it was.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pdal
import shapely
from numpy.typing import NDArray
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

HAG = "HeightAboveGround"


def joined(xyz: NDArray[np.float64], noise: NDArray[np.bool_], cell_m: float) -> NDArray[np.bool_]:
    """The noise points in a group of touching cubes that also holds an ordinary point."""
    out = np.zeros(len(xyz), dtype=bool)
    if not noise.any() or noise.all():
        return out
    cells, cell = np.unique(
        np.floor((xyz - xyz.min(axis=0)) / cell_m).astype(np.int64), axis=0, return_inverse=True
    )
    cell = cell.reshape(-1)
    pairs = cKDTree(cells).query_pairs(1.0, p=np.inf, output_type="ndarray")
    n = len(cells)
    links = coo_matrix((np.ones(len(pairs)), (pairs[:, 0], pairs[:, 1])), shape=(n, n))
    group = connected_components(links, directed=False)[1][cell]
    good = np.zeros(int(group.max()) + 1, dtype=bool)
    good[group[~noise]] = True
    out[noise] = good[group[noise]]
    return out


def building_tops(
    xyz: NDArray[np.float64],
    noise: NDArray[np.bool_],
    rule: dict[str, Any],
) -> NDArray[np.bool_]:
    """The noise points of one outline to take back as building points (all or none)."""
    got = joined(xyz, noise, float(rule["cell_m"]))
    if got.any():
        top = float(np.percentile(xyz[~noise, 2], 99.0)) + float(rule["over_m"])
        if int((xyz[got, 2] > top).sum()) >= int(rule["min_points"]):
            return got
    return np.zeros(len(xyz), dtype=bool)


def restore_tops(laz: Path, footprints: str, rc: dict[str, Any]) -> tuple[NDArray[Any] | None, int]:
    """Give the tops of tall buildings in the prepared tile ``laz`` the building class.

    Returns the changed points as they were (``X``, ``Y``, ``Classification``) and the
    number of outlines they are in. The tile is written again only when a point changes,
    so other tiles stay byte for byte the same.
    """
    rule = rc.get("noise_tops") or {}
    none = (None, 0)
    if not rule or not footprints:
        return none
    limits = ",".join(f"Classification[{c}:{c}]" for c in rule["from_classes"])
    high = f"{HAG}[{float(rc['hag_min_m'])}:]"
    reader = {"type": "readers.las", "filename": str(laz)}
    first = pdal.Pipeline(
        json.dumps(
            [
                reader,
                {"type": "filters.range", "limits": limits},
                {"type": "filters.range", "limits": high},
            ]
        )
    )
    if not first.execute():
        return none
    a = first.arrays[0]
    outlines = gpd.read_file(footprints).geometry.to_numpy()
    tree = shapely.STRtree(outlines)
    hit = tree.query(shapely.points(a["X"], a["Y"]), predicate="intersects")[1]
    count = np.bincount(hit, minlength=len(outlines))
    wanted = np.flatnonzero(count >= int(rule["min_points"]))
    if not len(wanted):
        return none

    whole = pdal.Pipeline(json.dumps([reader]))
    whole.execute()
    pts = whole.arrays[0]
    cls = pts["Classification"].copy()
    is_noise = np.isin(cls, rule["from_classes"])
    usable = (is_noise | np.isin(cls, [*rc["from_classes"], rc["to_class"]])) & (
        pts[HAG] > float(rc["hag_min_m"])
    )
    take = np.zeros(len(pts), dtype=bool)
    changed = 0
    for k in wanted:
        x0, y0, x1, y1 = outlines[k].bounds
        near = np.flatnonzero(
            usable & (pts["X"] >= x0) & (pts["X"] <= x1) & (pts["Y"] >= y0) & (pts["Y"] <= y1)
        )
        near = near[shapely.intersects_xy(outlines[k], pts["X"][near], pts["Y"][near])]
        xyz = np.column_stack([pts[c][near].astype(np.float64) for c in ("X", "Y", "Z")])
        got = building_tops(xyz, is_noise[near], rule)
        take[near[got]] = True
        changed += int(got.any())
    if not take.any():
        return none
    was = pts[["X", "Y", "Classification"]][take].copy()
    pts["Classification"][take] = rc["to_class"]
    _rewrite(laz, pts, whole.metadata)
    return was, changed


def _rewrite(laz: Path, pts: NDArray[Any], metadata: dict[str, Any]) -> None:
    """Write the changed points over the tile, with the header values it had."""
    head = metadata["metadata"]["readers.las"]
    tmp = laz.with_name(laz.name + ".tops.laz")
    writer: dict[str, Any] = {
        "type": "writers.las",
        "filename": str(tmp),
        "compression": "laszip",
        "extra_dims": f"{HAG}=float32",
        "minor_version": head["minor_version"],
        "dataformat_id": head["dataformat_id"],
        "global_encoding": head["global_encoding"],
        "creation_year": head["creation_year"],
        "creation_doy": head["creation_doy"],
        **{f"{k}_{d}": head[f"{k}_{d}"] for k in ("scale", "offset") for d in "xyz"},
    }
    if head.get("comp_spatialreference"):
        writer["a_srs"] = head["comp_spatialreference"]
    try:
        pdal.Pipeline(json.dumps([writer]), arrays=[pts]).execute()
        tmp.replace(laz)
    finally:
        tmp.unlink(missing_ok=True)
