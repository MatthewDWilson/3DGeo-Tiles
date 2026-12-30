# SPDX-License-Identifier: AGPL-3.0-or-later
"""Recorded species (ADR 0151 step 2; ADR 0091 §2): trees that name their species or
genus, from the lock's ``tree_points`` sources, matched one to one to the detected trees.

- **Points:** an ``overpass`` source (``osm.trees``) gives the cached nodes, each named
  by its ``species`` tag, else ``genus``, else ``taxon``. Any other source with the role
  is a vector file (GeoJSON, GeoPackage, shapefile) with a ``species`` or ``genus``
  column; it is a user's file, credited and passed through the licence gate like any
  other lock source.
- **Matching** (ADR 0091 §2): a point is a candidate for a tree when it lies within
  ``max(crown_radius, MIN_RADIUS_M)`` of the tree's position. Pairs are taken greedily
  by distance, ties by the tree's ``feature_id``, then the point's id. An unmatched
  point adds no tree: the LiDAR decides where trees are.
"""

from __future__ import annotations

import json
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt

#: The least matching radius (m): small crowns and surveyed positions with errors.
MIN_RADIUS_M = 1.5
#: The tags that name an OpenStreetMap tree, in order.
NAME_TAGS = ("species", "genus", "taxon")
#: The columns that name a tree in a user's file, in order.
NAME_COLUMNS = ("species", "genus")


@dataclass
class Points:
    """Named tree points in the processing CRS, sorted by id."""

    x: npt.NDArray[np.float64]
    y: npt.NDArray[np.float64]
    ids: list[str]
    names: list[str]
    #: per source id: points read, and points with no name
    read: dict[str, dict[str, int]] = field(default_factory=dict)
    #: per point: the source id it came from, for the tree's licence_refs
    sources: list[str] = field(default_factory=list)

    def __len__(self) -> int:
        return len(self.ids)


def _name(values: dict[str, Any], keys: Sequence[str]) -> str:
    for k in keys:
        v = values.get(k)
        if v is not None and str(v).strip() and str(v).strip().lower() != "nan":
            return str(v).strip()
    return ""


def read_overpass(path: Path, source_id: str) -> list[tuple[str, float, float, str]]:
    """``(id, lon, lat, name)`` of the cached tree nodes."""
    els = json.loads(path.read_text(encoding="utf-8"))["elements"]
    return [
        (
            f"{source_id}:n{el['id']}",
            float(el["lon"]),
            float(el["lat"]),
            _name(el["tags"], NAME_TAGS),
        )
        for el in els
    ]


def read_file(path: Path, source_id: str, to_crs: Any) -> list[tuple[str, float, float, str]]:
    """``(id, x, y, name)`` of the point features of a user's file, in ``to_crs``."""
    import geopandas as gpd

    df = gpd.read_file(path)
    if df.crs is None:
        df = df.set_crs("OGC:CRS84")
    df = df.to_crs(to_crs)
    out = []
    for i, row in enumerate(df.itertuples(index=False)):
        g = row.geometry
        if g is None or g.is_empty or g.geom_type != "Point":
            continue
        rec = row._asdict()
        out.append((f"{source_id}:{i}", float(g.x), float(g.y), _name(rec, NAME_COLUMNS)))
    return out


def match(
    tx: npt.ArrayLike,
    ty: npt.ArrayLike,
    radius: npt.ArrayLike,
    fids: Sequence[str],
    pts: Points,
) -> dict[int, int]:
    """Tree index to point index, one to one (ADR 0091 §2)."""
    from scipy.spatial import cKDTree

    if len(pts) == 0 or len(fids) == 0:
        return {}
    tx, ty = np.asarray(tx, float), np.asarray(ty, float)
    reach = np.maximum(np.asarray(radius, float), MIN_RADIUS_M)
    tree = cKDTree(np.column_stack([pts.x, pts.y]))
    pairs = []
    for i, near in enumerate(tree.query_ball_point(np.column_stack([tx, ty]), reach)):
        for j in near:
            d = float(np.hypot(pts.x[j] - tx[i], pts.y[j] - ty[i]))
            pairs.append((round(d, 6), fids[i], pts.ids[j], i, j))
    pairs.sort()
    out: dict[int, int] = {}
    taken: set[int] = set()
    for _d, _f, _p, i, j in pairs:
        if i in out or j in taken:
            continue
        out[i] = j
        taken.add(j)
    return out


def load(entries: Sequence[Any], files: Any, to_crs: Any) -> Points:
    """The named points of every ``tree_points`` lock entry. ``files(entry)`` gives the
    entry's checked data files."""
    from pyproj import Transformer

    to_xy = Transformer.from_crs("OGC:CRS84", to_crs, always_xy=True)
    rows: list[tuple[str, float, float, str, str]] = []
    read: dict[str, dict[str, int]] = {}
    for e in sorted(entries, key=lambda e: e.source_id):
        got: list[tuple[str, float, float, str]] = []
        for path in files(e):
            if e.adapter == "overpass":
                for pid, lon, lat, name in read_overpass(path, e.source_id):
                    x, y = to_xy.transform(lon, lat)
                    got.append((pid, float(x), float(y), name))
            else:
                got += read_file(path, e.source_id, to_crs)
        named = [r for r in got if r[3]]
        read[e.source_id] = {"points": len(got), "no_name": len(got) - len(named)}
        rows += [(*r, e.source_id) for r in named]
    rows.sort()
    return Points(
        x=np.array([r[1] for r in rows], dtype=float),
        y=np.array([r[2] for r in rows], dtype=float),
        ids=[r[0] for r in rows],
        names=[r[3] for r in rows],
        read=read,
        sources=[r[4] for r in rows],
    )
