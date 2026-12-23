# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mapped pedestrian crossings as road markings (workstream H, ADR 0119).

OpenStreetMap maps a crossing as a point on the road, tagged with how it is marked.
Each mapped crossing with a known marking becomes marking polygons of the road it
lies on, in the same form as the other markings (ADR 0032): thin polygons clipped to
the road's own surface, just above it, part of the road feature.

- ``zebra``: bars along the road, side by side across the carriageway.
- ``lines``: two solid lines across the carriageway, as at a signal crossing.

Nothing is invented: a crossing whose tags do not say how it is marked gets nothing.
"""

from __future__ import annotations

import math
from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.transport.markings import Road

#: Version of the crossing markings. It enters the transport fingerprint only where a
#: style switches crossings on. Bump it when that output changes.
CROSSINGS_VERSION = "2"

ZEBRA = "zebra"
LINES = "lines"

#: OSM ``crossing:markings`` values, by the marking drawn for them.
_MARKINGS = {
    "zebra": ZEBRA, "zebra:double": ZEBRA, "zebra:paired": ZEBRA, "zebra:bicolour": ZEBRA,
    "ladder": ZEBRA, "ladder:skewed": ZEBRA, "ladder:paired": ZEBRA,
    "lines": LINES, "lines:paired": LINES, "dashes": LINES, "dots": LINES,
}  # fmt: skip


def crossing_kind(tags: Mapping[str, Any]) -> str | None:
    """The marking of a mapped crossing from its OSM tags, or None when the tags do
    not say: ``crossing:markings`` first, then the older ``crossing=zebra`` and
    ``crossing_ref=zebra``."""
    raw = str(tags.get("crossing:markings") or "").strip().lower()
    if raw:
        return _MARKINGS.get(raw)  # "no", "yes", "surface" and unknown values: nothing
    if str(tags.get("crossing") or "").strip().lower() == "zebra":
        return ZEBRA
    if str(tags.get("crossing_ref") or "").strip().lower() == "zebra":
        return ZEBRA
    return None


def mapped_crossings(
    records: Iterable[Mapping[str, Any]], within: BaseGeometry
) -> list[tuple[str, float, float, str]]:
    """``(id, x, y, kind)`` of the mapped crossing points inside ``within`` whose
    tags say how they are marked, sorted by id."""
    out = []
    for rec in records:
        geom = rec.get("geometry")
        if rec.get("class") != "crossing" or geom is None or geom.geom_type != "Point":
            continue
        if not within.contains(geom):
            continue
        tags = rec.get("source_tags") or {}
        if isinstance(tags, list | tuple):
            tags = dict(tags)
        kind = crossing_kind(tags) if isinstance(tags, Mapping) else None
        if kind is not None:
            out.append((str(rec["id"]), float(geom.x), float(geom.y), kind))
    return sorted(out)


def _direction(line: BaseGeometry, s: float) -> tuple[float, float]:
    """Unit direction of ``line`` at distance ``s`` along it."""
    n = float(line.length)
    a = line.interpolate(max(0.0, s - 1.0))
    b = line.interpolate(min(n, s + 1.0))
    m = math.hypot(b.x - a.x, b.y - a.y) or 1.0
    return (b.x - a.x) / m, (b.y - a.y) / m


def _rect(
    cx: float, cy: float, along: tuple[float, float], length: float, width: float
) -> BaseGeometry:
    """A rectangle centred on (cx, cy): ``length`` along ``along``, ``width`` across."""
    ax, ay = along[0] * length / 2, along[1] * length / 2
    px, py = -along[1] * width / 2, along[0] * width / 2
    return shapely.Polygon(
        [
            (cx - ax - px, cy - ay - py),
            (cx + ax - px, cy + ay - py),
            (cx + ax + px, cy + ay + py),
            (cx - ax + px, cy - ay + py),
        ]
    )


def crossing_marks(
    points: Iterable[tuple[str, float, float, str]],
    roads: Sequence[Road],
    spec: Mapping[str, Any],
    areas: dict[str, list[BaseGeometry]] | None = None,
) -> dict[str, list[BaseGeometry]]:
    """Marking polygons by road id for mapped crossings ``(id, x, y, kind)``, taken in
    the order of their ids. Only the kinds in ``spec["kinds"]`` are drawn. ``areas``,
    when given, receives each crossing's whole rectangle by road id, so that the
    caller can keep the road's other lines out of it.

    A crossing belongs to the nearest road centreline within ``snap_m``; one further
    away, or closer than ``min_gap_m`` to a crossing already drawn on that road, is
    left out. The marks span the carriageway less ``edge_m`` at each side.
    """
    if not roads:
        return {}
    tree = shapely.STRtree([r.line for r in roads])
    snap = float(spec.get("snap_m", 2.5))
    depth = float(spec["depth_m"])
    edge = float(spec.get("edge_m", 0.3))
    bar, gap = float(spec["bar_m"]), float(spec["gap_m"])
    line_w = float(spec.get("line_m", 0.3))
    min_gap = float(spec.get("min_gap_m", depth))
    out: dict[str, list[BaseGeometry]] = {}
    drawn: dict[str, list[float]] = {}
    kinds = set(spec.get("kinds", (ZEBRA, LINES)))
    for _, x, y, kind in sorted(points):
        if kind not in kinds:
            continue
        p = shapely.Point(x, y)
        i = int(tree.nearest(p))
        road = roads[i]
        if road.line.distance(p) > snap:
            continue
        s = float(road.line.project(p))
        if any(abs(s - t) < min_gap for t in drawn.get(road.fid, [])):
            continue
        reach = road.width / 2 - edge
        if reach < bar:
            continue
        q = road.line.interpolate(s)
        along = _direction(road.line, s)
        across = (-along[1], along[0])
        parts: list[BaseGeometry] = []
        if kind == ZEBRA:
            # whole bars, centred on the carriageway
            n = max(1, int((2 * reach + gap) // (bar + gap)))
            start = -(n * bar + (n - 1) * gap) / 2 + bar / 2
            for off in start + np.arange(n) * (bar + gap):
                cx, cy = q.x + across[0] * off, q.y + across[1] * off
                parts.append(_rect(cx, cy, along, depth, bar))
        elif kind == LINES:
            for off in (-(depth - line_w) / 2, (depth - line_w) / 2):
                cx, cy = q.x + along[0] * off, q.y + along[1] * off
                parts.append(_rect(cx, cy, along, line_w, 2 * reach))
        else:
            continue
        out.setdefault(road.fid, []).extend(parts)
        if areas is not None:
            areas.setdefault(road.fid, []).append(_rect(q.x, q.y, along, depth, 2 * reach))
        drawn.setdefault(road.fid, []).append(s)
    return out
