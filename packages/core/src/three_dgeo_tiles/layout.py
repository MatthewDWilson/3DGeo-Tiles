# SPDX-License-Identifier: AGPL-3.0-or-later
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

import itertools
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


def at_grade_parts(row: Mapping[str, Any]) -> list[BaseGeometry]:
    """The centreline parts of a transport row that are on the ground: level 0, and not
    a bridge, a tunnel or covered (for stages that place things along streets)."""
    return _at_grade_parts(row)


def street_widths(terrain: Any) -> dict[str, float]:
    """The measured street widths of a terrain stage result (ADR 0128), by road feature
    id; empty where the style does not ask for them."""
    name = terrain.outputs.get("street_widths") if terrain is not None else None
    if not name:
        return {}
    df = pd.read_parquet(terrain.dir / name)
    return dict(zip(df["feature_id"].astype(str), df["width_m"].astype(float), strict=True))


def street_sides(terrain: Any) -> dict[str, tuple[float, float]]:
    """The measured gutter offsets (left, right of the mapped centreline, m) of a terrain
    stage result's measured streets (ADR 0128), by road feature id. Empty where streets
    are not measured, or were measured before the offsets were kept."""
    name = terrain.outputs.get("street_widths") if terrain is not None else None
    if not name:
        return {}
    df = pd.read_parquet(terrain.dir / name)
    if "left_m" not in df.columns or "right_m" not in df.columns:
        return {}
    df = df.dropna(subset=["left_m", "right_m"])
    return {
        str(f): (float(a), float(b))
        for f, a, b in zip(df["feature_id"], df["left_m"], df["right_m"], strict=True)
    }


def apply_street_widths(transport: Any, widths: Mapping[str, float]) -> Any:
    """``transport`` (the road features, a data frame) with the measured widths filled
    in as ``width_m`` where a road has none: a mapped width wins. The same object when
    there are no measured widths, so products without them do not change. Every stage
    reads the road features through this (ADR 0128)."""
    if not widths:
        return transport
    out = transport.copy()
    current = pd.to_numeric(out["width_m"], errors="coerce")
    measured = out["feature_id"].astype(str).map(widths)
    out["width_m"] = current.where(current > 0, measured)
    return out


def street_surfaces(
    transport: Iterable[Mapping[str, Any]],
    width_by_class: Mapping[str, float],
    default_width_m: float,
    clip: BaseGeometry | None = None,
    also: frozenset[str] = frozenset(),
) -> BaseGeometry:
    """The union of at-grade public street carriageways (flat caps). ``also``: minor
    classes to include anyway (``living_street`` for trees, which must keep off it)."""
    polys = [g for _, g in street_pieces(transport, width_by_class, default_width_m, clip, also)]
    if not polys:
        return shapely.Polygon()
    u = shapely.union_all(polys)
    return shapely.intersection(u, clip) if clip is not None else u


def street_pieces(
    transport: Iterable[Mapping[str, Any]],
    width_by_class: Mapping[str, float],
    default_width_m: float,
    clip: BaseGeometry | None = None,
    also: frozenset[str] = frozenset(),
) -> list[tuple[str, BaseGeometry]]:
    """``(road feature_id, carriageway polygon)`` of each at-grade public street part,
    sorted by id."""
    polys: list[tuple[str, BaseGeometry]] = []
    for row in transport:
        if row.get("feature_type") != "road" or row.get("subtype") not in (None, "road"):
            continue
        cls = row.get("class")
        if cls in MINOR_CLASSES and cls not in also:
            continue
        w = row.get("width_m")
        if w is None or pd.isna(w) or float(w) <= 0:
            w = width_by_class.get(str(cls), default_width_m)
        for part in _at_grade_parts(row):
            if clip is not None and not part.intersects(clip):
                continue
            polys.append(
                (str(row.get("feature_id")), shapely.buffer(part, float(w) / 2, cap_style="flat"))
            )
    return sorted(polys, key=lambda t: t[0])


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


#: Footprint edges shorter than this get no door (m).
DOOR_MIN_EDGE_M = 1.6


def door_edge(
    footprint: BaseGeometry,
    pieces: list[tuple[str, BaseGeometry]],
    tree: shapely.STRtree | None,
    reach_m: float,
) -> tuple[float, float, float, float] | None:
    """The footprint edge that gets the door (issue #31): ``(x0, y0, x1, y1)`` with the
    outside on the right, going from (x0, y0) to (x1, y1).

    An edge *faces* a street when a probe from its midpoint along its outward normal
    reaches a street piece within ``reach_m``. Each street faced picks its nearest
    edge (ties: the longer); with two or more streets (a corner site), the longest of
    those edges wins. With no street faced, the door goes on the edge nearest any
    street, else on the longest edge.
    """
    poly = footprint
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda g: g.area)
    if poly.geom_type != "Polygon" or poly.is_empty:
        return None
    ring = shapely.geometry.polygon.orient(poly, sign=1.0).exterior  # counter-clockwise
    xy = np.asarray(ring.coords)[:, :2]
    edges = []
    for (x0, y0), (x1, y1) in itertools.pairwise(xy):
        length = float(np.hypot(x1 - x0, y1 - y0))
        if length >= DOOR_MIN_EDGE_M:
            edges.append((float(x0), float(y0), float(x1), float(y1), length))
    if not edges:
        return None
    best: dict[str, tuple[float, float, tuple[float, float, float, float, float]]] = {}
    nearest: tuple[float, tuple[float, float, float, float, float]] | None = None
    for e in edges:
        x0, y0, x1, y1, length = e
        mx, my = (x0 + x1) / 2, (y0 + y1) / 2
        # Counter-clockwise ring: the outside is on the right of travel.
        nx, ny = (y1 - y0) / length, -(x1 - x0) / length
        sx, sy = mx + nx * 0.05, my + ny * 0.05
        probe = shapely.LineString([(sx, sy), (mx + nx * reach_m, my + ny * reach_m)])
        if tree is None:
            continue
        for j in sorted(int(k) for k in tree.query(probe, predicate="intersects")):
            fid, g = pieces[j]
            d = float(shapely.Point(sx, sy).distance(probe.intersection(g)))
            cur = best.get(fid)
            if cur is None or (d, -length) < (cur[0], cur[1]):
                best[fid] = (d, -length, e)
        if tree is not None and len(pieces):
            j = int(tree.nearest(shapely.Point(mx, my)))
            d = float(pieces[j][1].distance(shapely.Point(mx, my)))
            if nearest is None or (d, -length) < (nearest[0], -nearest[1][4]):
                nearest = (d, e)
    if best:
        chosen = max((v[2] for v in best.values()), key=lambda e: (e[4], e[:4]))
    elif nearest is not None and nearest[0] <= reach_m:
        chosen = nearest[1]
    else:
        chosen = max(edges, key=lambda e: (e[4], e[:4]))
    return chosen[0], chosen[1], chosen[2], chosen[3]
