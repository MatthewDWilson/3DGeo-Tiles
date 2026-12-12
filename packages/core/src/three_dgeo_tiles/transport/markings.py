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
- ``local``: a dashed centre line on roads at least ``min_width_m`` wide.

Classes without a scheme (service roads, tracks, paths, rail) get none. Links
(``subclass`` ``link``) get edge lines only.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

from three_dgeo_tiles.surfaces import polygonal

SCHEMES = ("divided", "arterial", "collector", "local")


def _lines(geom: BaseGeometry) -> list[BaseGeometry]:
    return [
        g for g in getattr(geom, "geoms", [geom]) if g.geom_type == "LineString" and not g.is_empty
    ]


def marking_lines(
    row: Mapping[str, Any], width: float, spec: Mapping[str, Any]
) -> list[tuple[float, str]]:
    """``[(offset_m, "solid" | "dashed" | "lane")]`` across a road (left positive)."""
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
        per_side = max(1, int((edge) // lane))
        if per_side > 1:
            step = edge / per_side
            for k in range(1, per_side):
                out += [(k * step, "lane"), (-k * step, "lane")]
    elif scheme == "collector" and width >= float(spec["collector_edges_min_m"]):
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
                  spec: Mapping[str, Any]) -> BaseGeometry:  # fmt: skip
    """The marking polygons of one road segment (possibly empty)."""
    plan = marking_lines(row, width, spec)
    if not plan:
        return shapely.Polygon()
    half = float(spec["line_width_m"]) / 2
    pieces: list[BaseGeometry] = []
    for ln in _lines(line):
        for off, kind in plan:
            curve = ln if off == 0.0 else shapely.offset_curve(ln, off, join_style="round")
            for c in _lines(curve):
                if kind == "solid":
                    segs = [c]
                elif kind == "dashed":
                    segs = _dashes(c, float(spec["dash_m"]), float(spec["gap_m"]))
                else:
                    segs = _dashes(c, float(spec["lane_dash_m"]), float(spec["lane_gap_m"]))
                pieces += [shapely.buffer(s, half, cap_style="flat") for s in segs if s.length > 0]
    return polygonal(shapely.union_all(pieces), min_area=0.0) if pieces else shapely.Polygon()
