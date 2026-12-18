# SPDX-License-Identifier: AGPL-3.0-or-later
"""Context label at a point, for the styles of later stages (ADR 0072).

The street block holding the point gives the label (blocks follow the street network,
so a building takes the context of its own block); a point outside every block takes
its 100 m cell's label; outside both, None.
"""

from __future__ import annotations

from collections.abc import Sequence
from typing import Any

import geopandas as gpd
import numpy as np
import shapely


def _units(res: Any, key: str) -> gpd.GeoDataFrame | None:
    name = (res.outputs or {}).get(key)
    if not name or not (res.dir / str(name)).is_file():
        return None
    gdf = gpd.read_parquet(res.dir / str(name), columns=["unit_id", "label", "geometry"])
    return gdf


def _join(points: gpd.GeoDataFrame, units: gpd.GeoDataFrame) -> dict[int, str]:
    j = gpd.sjoin(points, units, how="inner", predicate="within")
    j = j[~j.index.duplicated(keep="first")]
    return {int(i): str(v) for i, v in zip(j.index, j["label"], strict=True)}


def labels_at(res: Any, points: Sequence[shapely.Point]) -> list[str | None]:
    """The context label at each point (block, else cell, else None); ``res`` is the
    context stage's result. Empty labels without context outputs."""
    out: list[str | None] = [None] * len(points)
    if res is None or not len(points):
        return out
    pts = gpd.GeoDataFrame(geometry=np.asarray(points, dtype=object))
    for key in ("cells", "blocks"):  # blocks last, so they win
        units = _units(res, key)
        if units is None or not len(units):
            continue
        pts = pts.set_crs(units.crs, allow_override=True) if units.crs else pts
        for i, label in _join(pts, units).items():
            out[i] = label
    return out
