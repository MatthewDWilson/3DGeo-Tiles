# SPDX-License-Identifier: AGPL-3.0-or-later
"""Road markings (issue #31, item 4; ADR 0032).

Markings are thin polygons built from a road's centreline and width, clipped to the
road's own surface pieces and set just above the draped surface, like the rail
sleepers (ADR 0024). They add no road geometry and stop where a road's surface stops:
at a junction, the road of lower priority has no surface (``non_overlapping``), so its
lines end at the crossing road's edge.

Which lines a road gets comes from the style (``road.markings``): a *scheme* per road
class.

- ``divided``: a one-way carriageway (motorways and their links in Overture): solid
  edge lines and dashed lane lines.
- ``arterial``: a dashed centre line, solid edge lines, and dashed lane lines where
  there is room for two lanes each way.
- ``collector``: a dashed centre line, and edge lines on roads at least
  ``collector_edges_min_m`` wide.
- ``local``: a dashed centre line.

Roads narrower than ``min_width_m`` get no lines, whatever their scheme. Classes
without a scheme (service roads, tracks, paths, rail) get none. Links
(``subclass`` ``link``) get edge lines only. Local roads get edge lines from
``local_edges_min_m`` (issue #31: "road edge markings are also needed").

Junctions (``junctions``, issue #31), from the marked roads' centrelines:

- A *node* is a point where marked roads meet. Two segments that only continue each
  other (a node of degree 2) are not a junction.
- **Mouths:** a road's edge lines are cut where another road joins it, over that
  road's half width plus ``mouth_clearance_m``.
- **Give way:** a road that ends at a junction gets a broken limit line across its
  approach lane (the half traffic keeps to: the region's ``traffic_side``), ``setback_m``
  before the crossing road's edge, when it is the minor road there: the crossing road
  ranks higher, or passes through, or the other two roads of a T continue each other.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

from three_dgeo_tiles import crs
from three_dgeo_tiles.surfaces import polygonal

SCHEMES = ("divided", "arterial", "collector", "local")
#: Centrelines closer than this meet at a node (m).
NODE_TOL_M = 0.5
#: Through roads of a T: their directions at the node differ by at least this (deg).
STRAIGHT_DEG = 150.0


def _lines(geom: BaseGeometry) -> list[BaseGeometry]:
    return [
        g for g in getattr(geom, "geoms", [geom]) if g.geom_type == "LineString" and not g.is_empty
    ]


def marking_lines(
    row: Mapping[str, Any],
    width: float,
    spec: Mapping[str, Any],
    reserved: tuple[float, float] = (0.0, 0.0),
) -> list[tuple[float, str]]:
    """``[(offset_m, "solid" | "dashed" | "lane")]`` across a road (left positive).
    ``reserved``: width on the left and on the right that is not for traffic lanes (a
    parking strip, ADR 0129), so an arterial's lane lines are set out, side by side, on
    what is left."""
    scheme = (spec.get("by_class") or {}).get(row.get("class"))
    if scheme is None or width < float(spec["min_width_m"]):
        return []
    inset = float(spec["edge_inset_m"])
    lane = float(spec["lane_width_m"])
    edge = width / 2 - inset
    edges = [(edge, "solid"), (-edge, "solid")]
    if row.get("subclass") == "link":
        return edges
    if scheme == "divided":
        n = max(1, round((width - 2 * inset) / lane))
        step = (2 * edge) / n
        return edges + [(-edge + k * step, "lane") for k in range(1, n)]
    out = [(0.0, "dashed")]
    if scheme == "arterial":
        out += edges
        rooms = [edge - reserved[0], edge - reserved[1]]
        lanes = [max(1, int(room // lane)) for room in rooms]
        for k in range(1, max(lanes)):
            for sign, room, n in ((1.0, rooms[0], lanes[0]), (-1.0, rooms[1], lanes[1])):
                if k < n:
                    out.append((sign * k * room / n, "lane"))
    else:
        key = "collector_edges_min_m" if scheme == "collector" else "local_edges_min_m"
        if width >= float(spec.get(key, math.inf)):
            out += edges
    return out


def _dashes(line: BaseGeometry, dash: float, gap: float) -> list[BaseGeometry]:
    length = float(line.length)
    period = dash + gap
    if length < dash:
        return []
    # Centre the pattern on the segment so both ends look alike.
    n = int((length - dash) // period)
    start = (length - (n * period + dash)) / 2
    return [substring(line, s, s + dash) for s in start + np.arange(n + 1) * period]


def road_markings(line: BaseGeometry, row: Mapping[str, Any], width: float,
                  spec: Mapping[str, Any], mouths: BaseGeometry | None = None,
                  extra: Sequence[BaseGeometry] = (),
                  reserved: tuple[float, float] = (0.0, 0.0)) -> BaseGeometry:  # fmt: skip
    """The marking polygons of one road segment (possibly empty).

    ``mouths``: areas where the edge lines are cut (junction mouths). ``extra``:
    further marking polygons of this road (give-way lines).
    """
    plan = marking_lines(row, width, spec, reserved)
    if not plan and not extra:
        return shapely.Polygon()
    half = float(spec["line_width_m"]) / 2
    pieces: list[BaseGeometry] = list(extra)
    for ln in _lines(line):
        for off, kind in plan:
            curve = ln if off == 0.0 else shapely.offset_curve(ln, off, join_style="round")
            for c in _lines(curve):
                if kind == "solid":
                    segs = [c]
                    if mouths is not None and not mouths.is_empty and off != 0.0:
                        segs = _lines(shapely.difference(c, mouths))
                elif kind == "dashed":
                    segs = _dashes(c, float(spec["dash_m"]), float(spec["gap_m"]))
                else:
                    segs = _dashes(c, float(spec["lane_dash_m"]), float(spec["lane_gap_m"]))
                pieces += [shapely.buffer(s, half, cap_style="flat") for s in segs if s.length > 0]
    return polygonal(shapely.union_all(pieces), min_area=0.0) if pieces else shapely.Polygon()


@dataclass(frozen=True)
class Road:
    """A marked road for junction analysis: id, centreline, width, rank (lower is
    more important, from the transport priority)."""

    fid: str
    line: BaseGeometry
    width: float
    rank: int


def _end_dir(line: BaseGeometry, at_end: bool) -> tuple[float, float]:
    """Unit direction of travel *into* the end point (along the last metre or so)."""
    n = float(line.length)
    d = min(2.0, n / 2)
    a = line.interpolate(n - d if at_end else d)
    b = line.interpolate(n if at_end else 0.0)
    vx, vy = b.x - a.x, b.y - a.y
    m = math.hypot(vx, vy) or 1.0
    return vx / m, vy / m


def _dir_at(line: BaseGeometry, p: BaseGeometry) -> tuple[float, float]:
    """Unit direction *away* from ``p`` along ``line`` (for through roads, either way)."""
    s = float(line.project(p))
    n = float(line.length)
    t = min(s + 2.0, n) if s + 2.0 <= n else max(s - 2.0, 0.0)
    q = line.interpolate(t)
    vx, vy = q.x - p.x, q.y - p.y
    m = math.hypot(vx, vy) or 1.0
    return vx / m, vy / m


def _angle(a: tuple[float, float], b: tuple[float, float]) -> float:
    c = max(-1.0, min(1.0, a[0] * b[0] + a[1] * b[1]))
    return math.degrees(math.acos(c))


def junction_marks(
    roads: Sequence[Road], spec: Mapping[str, Any]
) -> tuple[dict[str, BaseGeometry], dict[str, list[BaseGeometry]]]:
    """Edge-line cuts (mouths) and give-way lines per road id, from the centrelines."""
    jspec = spec.get("junctions") or {}
    if not jspec or not roads:
        return {}, {}
    clear = float(jspec.get("mouth_clearance_m", 1.0))
    gw = jspec.get("give_way") or {}
    tree = shapely.STRtree([r.line for r in roads])
    mouths: dict[str, list[BaseGeometry]] = {}
    give: dict[str, list[BaseGeometry]] = {}
    for i, r in enumerate(roads):
        for at_end in (False, True):
            p = shapely.Point(r.line.coords[-1] if at_end else r.line.coords[0])
            near = [int(j) for j in tree.query(p.buffer(NODE_TOL_M)) if int(j) != i]
            near = [j for j in near if roads[j].line.distance(p) <= NODE_TOL_M]
            if not near:
                continue
            ends = [
                j for j in near
                if min(shapely.Point(roads[j].line.coords[0]).distance(p),
                       shapely.Point(roads[j].line.coords[-1]).distance(p)) <= NODE_TOL_M
            ]  # fmt: skip
            through = [j for j in near if j not in ends]
            if not through and len(ends) == 1:
                continue  # a continuation, not a junction
            # Mouths: every other road at the node cuts this road's edges, and this road
            # cuts theirs (each pair is seen from both sides).
            for j in near:
                o = roads[j]
                disc = p.buffer(o.width / 2 + clear + r.width)
                cut = shapely.intersection(
                    shapely.buffer(o.line, o.width / 2 + clear, cap_style="flat"), disc
                )
                mouths.setdefault(r.fid, []).append(cut)
                cut_o = shapely.intersection(
                    shapely.buffer(r.line, r.width / 2 + clear, cap_style="flat"),
                    p.buffer(r.width / 2 + clear + o.width),
                )
                mouths.setdefault(o.fid, []).append(cut_o)
            if not gw or not _is_minor(r, at_end, p, roads, ends, through):
                continue
            line = _give_way(r, at_end, p, roads, near, spec, gw)
            if line is not None:
                give.setdefault(r.fid, []).append(line)
    return (
        {k: shapely.union_all(v) for k, v in mouths.items()},
        give,
    )


def _is_minor(
    r: Road, at_end: bool, p: BaseGeometry, roads: Sequence[Road], ends: list[int],
    through: list[int],
) -> bool:  # fmt: skip
    """Does ``r`` give way at this node?"""
    others = [roads[j] for j in ends + through]
    best = min(o.rank for o in others)
    if r.rank > best:
        return True
    if r.rank < best:
        return False
    if through:  # an equal road passes straight through: this one is the stem
        return True
    if len(ends) == 2:  # a T split at the node: the other two continue each other
        a = _dir_at(roads[ends[0]].line, p)
        b = _dir_at(roads[ends[1]].line, p)
        mine = _dir_at(r.line, p)
        return _angle(a, b) >= STRAIGHT_DEG and min(_angle(mine, a), _angle(mine, b)) < STRAIGHT_DEG
    return False


def _give_way(
    r: Road, at_end: bool, p: BaseGeometry, roads: Sequence[Road], near: list[int],
    spec: Mapping[str, Any], gw: Mapping[str, Any],
) -> BaseGeometry | None:  # fmt: skip
    """A broken limit line across the approach half of ``r`` (the region's
    ``traffic_side``), before the crossing road."""
    tx, ty = _end_dir(r.line, at_end)
    # Distance back from the node to the crossing road's edge: the widest road there.
    back = max(roads[j].width for j in near) / 2 + float(gw.get("setback_m", 0.6))
    n = float(r.line.length)
    if back >= n - 1.0:
        return None
    q = r.line.interpolate(n - back if at_end else back)
    # the approach lane: left of the direction of travel into the junction where
    # traffic keeps left (NZ), right where it keeps right (CH, LU)
    lx, ly = (-ty, tx) if crs.region().traffic_side == "left" else (ty, -tx)
    reach = r.width / 2 - float(spec["edge_inset_m"])
    if reach <= 0.5:
        return None
    seg = shapely.LineString([(q.x, q.y), (q.x + lx * reach, q.y + ly * reach)])
    dashes = _dashes(seg, float(gw.get("dash_m", 0.6)), float(gw.get("gap_m", 0.6)))
    half = float(gw.get("width_m", 0.3)) / 2
    parts = [shapely.buffer(d, half, cap_style="flat") for d in dashes if d.length > 0]
    return shapely.union_all(parts) if parts else None
