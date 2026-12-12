"""Street surfaces as the layout guide for buildings and trees (issue #31, ADR 0035).

Footprints and the LiDAR can be older than the streets: in Kaiapoi, houses cleared
after the 2020 LiDAR still have footprints, and a new street runs where they stood
in the 2025 aerial photo. Public streets (OSM, current) win over such buildings, and
tree trunks never stand on a street.

- :func:`street_surfaces`: the at-grade carriageways of public streets, as the
  transport stage builds them (class widths from the style, flat caps), without
  bridge, tunnel or above-ground ranges, and without service roads, driveways and
  paths, which OSM draws loosely.
- :func:`street_share`: the share of each footprint on those surfaces.
- :func:`off_street`: trunks on a street move to the nearest point beside it, or are
  dropped when that is too far.
"""

from __future__ import annotations

import json
from collections.abc import Iterable, Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
import shapely
from shapely.geometry.base import BaseGeometry
from shapely.ops import nearest_points, substring

FloatArray = npt.NDArray[np.float64]

#: Road classes that never win over a building: OSM draws them loosely (car-park
#: aisles, driveways, paths through yards).
MINOR_CLASSES = frozenset(
    {
        "service",
        "unknown",
        "footway",
        "path",
        "cycleway",
        "steps",
        "pedestrian",
        "track",
        "bridleway",
        "living_street",
        "sidewalk",
        "crosswalk",
    }
)
#: Range flags that take a part off the ground (links and roads under construction
#: stay: the transport stage builds them).
OFF_GRADE_FLAGS = frozenset({"is_bridge", "is_tunnel", "is_covered"})
#: Trunks are moved this far beyond the street edge (m).
EDGE_CLEARANCE_M = 0.3


def _at_grade_parts(row: Mapping[str, Any]) -> list[BaseGeometry]:
    """The parts of a segment at level 0 that are not bridges, tunnels or covered."""
    line = row["geometry"]
    raw = row.get("linear_ranges")
    if raw is None or (isinstance(raw, float) and pd.isna(raw)) or raw == "":
        if row.get("is_bridge") is True or row.get("is_tunnel") is True:
            return []
        lvl = row.get("level")
        if lvl is not None and not pd.isna(lvl) and int(lvl) != 0:
            return []
        return [line]
    parts = []
    for r in json.loads(raw) if isinstance(raw, str) else raw:
        if OFF_GRADE_FLAGS & set(r.get("flags") or ()) or int(r.get("level") or 0) != 0:
            continue
        a, b = float(r["from"]), float(r["to"])
        if b - a <= 0:
            continue
        p = substring(line, a, b, normalized=True)
        if p.geom_type == "LineString" and p.length > 0:
            parts.append(p)
    return parts


def street_surfaces(
    transport: Iterable[Mapping[str, Any]],
    width_by_class: Mapping[str, float],
    default_width_m: float,
    clip: BaseGeometry | None = None,
) -> BaseGeometry:
    """The union of at-grade public street carriageways (flat caps)."""
    polys = []
    for row in transport:
        if row.get("feature_type") != "road" or row.get("subtype") not in (None, "road"):
            continue
        cls = row.get("class")
        if cls in MINOR_CLASSES:
            continue
        w = row.get("width_m")
        if w is None or pd.isna(w) or float(w) <= 0:
            w = width_by_class.get(str(cls), default_width_m)
        for part in _at_grade_parts(row):
            if clip is not None and not part.intersects(clip):
                continue
            polys.append(shapely.buffer(part, float(w) / 2, cap_style="flat"))
    if not polys:
        return shapely.Polygon()
    u = shapely.union_all(polys)
    return shapely.intersection(u, clip) if clip is not None else u


def street_share(geoms: Iterable[BaseGeometry], streets: BaseGeometry) -> FloatArray:
    """Share of each footprint's area on the streets (0 for empty footprints)."""
    arr = np.asarray(list(geoms), dtype=object)
    if not len(arr) or streets.is_empty:
        return np.zeros(len(arr))
    shapely.prepare(streets)
    area = shapely.area(arr)
    hit = shapely.intersects(streets, arr)
    out = np.zeros(len(arr))
    if hit.any():
        out[hit] = shapely.area(shapely.intersection(arr[hit], streets)) / np.maximum(
            area[hit], 1e-9
        )
    return out


def off_street(
    x: float, y: float, streets: BaseGeometry, max_move_m: float
) -> tuple[float, float, float] | None:
    """Trunk position beside the street: (x, y, moved metres), or None to drop.

    A point not on a street is returned unchanged (moved 0). Otherwise it moves to
    the nearest street edge plus :data:`EDGE_CLEARANCE_M`; if that is more than
    ``max_move_m`` away, or still on a street, the tree is dropped.
    """
    if streets.is_empty or not shapely.contains_xy(streets, x, y):
        return (x, y, 0.0)
    p = shapely.Point(x, y)
    edge = shapely.boundary(streets)
    q = nearest_points(edge, p)[0]
    d = float(p.distance(q))
    if d > max_move_m:
        return None
    if d == 0:
        return None
    ux, uy = (q.x - x) / d, (q.y - y) / d
    nx, ny = q.x + ux * EDGE_CLEARANCE_M, q.y + uy * EDGE_CLEARANCE_M
    if shapely.contains_xy(streets, nx, ny):
        return None
    return (round(nx, 3), round(ny, 3), round(d + EDGE_CLEARANCE_M, 3))
