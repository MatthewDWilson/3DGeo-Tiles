# SPDX-License-Identifier: AGPL-3.0-or-later
"""The level of a water body with hardly any LiDAR water points (ADR 0017, amended).

A body's level is the median of the LiDAR's class-9 (water) points in it. A few points in
a large body lie where they can: on a bank, a boat or a quay. The basin at the mouth of
Basel's harbour had 208 on 18,900 m2, and stood 0.9 m above the water around it. Water
that is connected is level, so such a body takes the level of the water it touches:

- only if its own points are fewer than ``min_points_m2`` per m2, and those of the body it
  touches are not;
- only if it touches at least two such bodies, and their levels agree with each other
  within ``agree_m``; how far its own level is from theirs doesn't matter. At Zurich a
  river between two weirs touches water 1.3 m higher and 1.0 m lower: it keeps its own
  level. One body alone confirms nothing: it may be above a weir or a rapid.

A body whose level comes from the ground model is left alone: it may be a pool or a canal
above the river it touches. So is one that touches only bodies with few points.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.water.observed import TOUCH_M

LIDAR = "lidar_class9_median"

#: (level, source, class-9 points) of a body, as ``stage.water_level`` gives it.
Level = tuple[float, str, int]


def connected_levels(
    bodies: Sequence[tuple[str, BaseGeometry]],
    levels: Mapping[str, Level],
    cfg: Mapping[str, Any],
) -> tuple[dict[str, float], dict[str, list[float]]]:
    """(the new level of each body that takes that of the water it touches; the levels
    around each body with few points that keeps its own), by id."""
    if not bodies:
        return {}, {}
    ids = [fid for fid, _ in bodies]
    geoms = [g for _, g in bodies]
    dense = [
        levels[fid][1] == LIDAR and levels[fid][2] >= float(cfg["min_points_m2"]) * g.area
        for fid, g in bodies
    ]
    i, j = shapely.STRtree(geoms).query(geoms, predicate="dwithin", distance=TOUCH_M)
    out: dict[str, float] = {}
    kept: dict[str, list[float]] = {}
    for k, fid in enumerate(ids):
        if dense[k] or levels[fid][1] != LIDAR:
            continue
        near = sorted((ids[int(m)], int(m)) for m in j[i == k] if dense[int(m)])
        z = [levels[f][0] for f, _ in near]
        if len(z) >= 2 and max(z) - min(z) <= float(cfg["agree_m"]):
            # the body with the most points speaks for the water around it
            out[fid] = z[int(np.argmax([levels[f][2] for f, _ in near]))]
        elif z:
            kept[fid] = z
    return out, kept
