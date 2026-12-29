# SPDX-License-Identifier: AGPL-3.0-or-later
"""Kerbside parking strips on measured streets (workstream H, ADR 0129).

A street measured kerb to kerb (ADR 0128) is often far wider than its traffic lanes,
because cars park at the kerb. With ``road.markings.parking`` in the style, such a
street gets a line between the traffic lanes and the parking strip on each side, and,
on the busier classes, short marks across the strip that divide it into bays.

The strip is a rule, not an observation: it is drawn where the measured width leaves
room for it beside the traffic lanes, the two gutters lie about evenly either side of
the mapped centreline, and nothing mapped says otherwise. A side whose mapped parking
(``parking_left`` and ``parking_right`` on the road record, where a source gives them)
says there is none gets no strip, and one that says there is gets it whatever the
class. Pure geometry; the transport stage calls it for the roads it marks.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

#: Defaults of ``road.markings.parking``; the style's values override them.
DEFAULTS: dict[str, Any] = {
    "lanes": 2,  # traffic lanes assumed on a street
    "lane_m": 3.25,  # width kept for each traffic lane
    "strip_m": 2.2,  # width of a parking strip
    "min_strip_m": 2.0,  # room needed on each side beside the lanes
    "max_side_diff_m": 1.0,  # the two gutters may differ by this about the centreline
    "end_clear_m": 6.0,  # no strip this close to a junction
    "corner_clear_m": 6.0,  # nor this close to the carriageway of a street that joins
    "stop_clear_m": 6.0,  # nor this far either way along the kerb from a bus stop
    "stop_reach_m": 5.0,  # a bus stop further than this beyond the road edge is not at its kerb
    # ways that are not streets: joining one clears nothing
    "corner_skip_classes": [
        "service",
        "track",
        "path",
        "footway",
        "driveway",
        "steps",
        "cycleway",
        "pedestrian",
        "bridleway",
    ],
    "line": "dashed",  # the line between lane and strip: dashed or solid
    "dash_m": 1.0,
    "gap_m": 1.0,
    "bay_m": 6.0,  # length of a bay
    "bay_classes": ["tertiary", "secondary", "primary", "trunk"],
}
#: Mapped values that say a side has no kerbside parking.
NO_PARKING = frozenset({"no", "separate"})
#: Bump when the strips or what the stage writes for them change, so that cached
#: transport layers of products with strips are rebuilt. 2: the bays table (ADR 0134).
#: 3: clear of joining streets and of bus stops.
PARKING_VERSION = "3"
#: Mapped values that say a side has it.
HAS_PARKING = frozenset({"lane", "street_side", "yes", "on_kerb", "half_on_kerb"})
#: Road ends closer than this meet at a node (m), as in ``markings``.
NODE_TOL_M = 0.5

DRAWN, NOT_MEASURED, NARROW, LOPSIDED, UNMARKED_CLASS, MAPPED_NONE = (
    "drawn",
    "not_measured",
    "narrow",
    "lopsided",
    "class_not_marked",
    "mapped_none",
)


def settings(spec: Mapping[str, Any] | bool | None) -> dict[str, Any] | None:
    """The settings of ``road.markings.parking``: None when absent or false, the
    defaults for ``true``, and the defaults with the style's values over them."""
    if not spec:
        return None
    return {**DEFAULTS, **(spec if isinstance(spec, Mapping) else {})}


def _mapped(rec: Mapping[str, Any], key: str) -> str | None:
    v = rec.get(key)
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else str(v)


def strip_plan(
    rec: Mapping[str, Any],
    width: float,
    sides: tuple[float, float] | None,
    classes: Sequence[str],
    s: Mapping[str, Any],
) -> tuple[str, float, tuple[bool, bool]]:
    """``(outcome, strip width, (left, right))`` for one road: whether a strip is drawn,
    how wide, and on which sides. ``sides`` are the measured gutter offsets (left,
    right), None for a road that was not measured; ``classes`` the marked road classes
    that get strips."""
    if sides is None:
        return NOT_MEASURED, 0.0, (False, False)
    mapped = (_mapped(rec, "parking_left"), _mapped(rec, "parking_right"))
    if rec.get("class") not in classes and not any(m in HAS_PARKING for m in mapped):
        return UNMARKED_CLASS, 0.0, (False, False)
    lanes = rec.get("lanes")  # mapped (ADR 0131), else the style's assumption
    lanes = float(s["lanes"]) if lanes is None or lanes != lanes else float(lanes)
    spare = (width - lanes * float(s["lane_m"])) / 2
    if spare < float(s["min_strip_m"]):
        return NARROW, 0.0, (False, False)
    if abs(sides[0] - sides[1]) > float(s["max_side_diff_m"]):
        return LOPSIDED, 0.0, (False, False)
    on = (mapped[0] not in NO_PARKING, mapped[1] not in NO_PARKING)
    if not any(on):
        return MAPPED_NONE, 0.0, on
    return DRAWN, min(spare, float(s["strip_m"])), on


def junction_ends(lines: Mapping[str, BaseGeometry]) -> dict[str, tuple[bool, bool]]:
    """For each road line, whether its start and its end are at a junction: anything
    but a plain continuation, where exactly one other road ends at the same point and
    none passes through. A dead end counts as a junction too (cars turn there)."""
    fids = sorted(lines)
    geoms = [lines[f] for f in fids]
    tree = shapely.STRtree(geoms)
    out: dict[str, tuple[bool, bool]] = {}
    for i, fid in enumerate(fids):
        flags = []
        for at_end in (False, True):
            p = shapely.Point(geoms[i].coords[-1] if at_end else geoms[i].coords[0])
            near = [int(j) for j in tree.query(p.buffer(NODE_TOL_M)) if int(j) != i]
            near = [j for j in near if geoms[j].distance(p) <= NODE_TOL_M]
            ends = [
                j
                for j in near
                if min(
                    shapely.Point(geoms[j].coords[0]).distance(p),
                    shapely.Point(geoms[j].coords[-1]).distance(p),
                )
                <= NODE_TOL_M
            ]
            flags.append(not (len(near) == 1 and len(ends) == 1))
        out[fid] = (flags[0], flags[1])
    return out


def keep_clear(
    line: BaseGeometry,
    width: float,
    others: Sequence[tuple[BaseGeometry, float]],
    stops: Sequence[tuple[float, float]],
    s: Mapping[str, Any],
    at_junction: tuple[bool, bool] = (True, True),
) -> BaseGeometry | None:
    """Where the strips of one road line may not run, beyond its own end clearance:
    None, or polygons for the ``mouths`` of :func:`strip_marks` and :func:`strip_bays`.

    - **A street that joins** (``others``: centreline and carriageway width of the
      other streets, marked or not): the strip keeps ``corner_clear_m`` from that street's
      carriageway, measured along this road. A street that ends on this road part-way
      clears its own side only; one that crosses it, or meets it at an end that is a
      junction, clears both sides. A plain continuation at an end clears nothing.
    - **A bus stop** (``stops``, points) within ``stop_reach_m`` of the road edge:
      the strip on the stop's side keeps ``stop_clear_m`` either way along the road."""
    length = float(line.length)
    reach = width / 2 + 1.0
    corner, stop_clear = float(s["corner_clear_m"]), float(s["stop_clear_m"])
    bands: list[BaseGeometry] = []

    def band(d0: float, d1: float, side: int) -> None:
        d0, d1 = max(d0, 0.0), min(d1, length)
        if d1 - d0 <= 0:
            return
        seg = substring(line, d0, d1)
        if side == 0:
            bands.append(shapely.buffer(seg, reach, cap_style="flat"))
        else:  # a positive single-sided distance is the left of the line
            bands.append(shapely.buffer(seg, side * reach, cap_style="flat", single_sided=True))

    def side_of(d: float, x: float, y: float) -> int:
        a = line.interpolate(max(d - 0.5, 0.0))
        b = line.interpolate(min(d + 0.5, length))
        q = line.interpolate(d)
        return 1 if (b.x - a.x) * (y - q.y) - (b.y - a.y) * (x - q.x) > 0 else -1

    for other, other_width in others:
        if other.distance(line) > NODE_TOL_M:
            continue
        half = other_width / 2 + corner
        n = len(other.coords)
        met = False
        for k, far_k in ((0, min(1, n - 1)), (n - 1, max(n - 2, 0))):
            p = shapely.Point(other.coords[k])
            if p.distance(line) > NODE_TOL_M:
                continue
            met = True
            d = float(line.project(p))
            if d <= NODE_TOL_M or d >= length - NODE_TOL_M:
                if at_junction[0 if d <= NODE_TOL_M else 1]:
                    band(d - half, d + half, 0)
            else:
                band(d - half, d + half, side_of(d, *other.coords[far_k][:2]))
        if not met:  # it passes through one of this road's ends, or crosses the road
            pts = [
                shapely.Point(c)
                for c in (line.coords[0], line.coords[-1])
                if shapely.Point(c).distance(other) <= NODE_TOL_M
            ]
            x = shapely.intersection(line, other)
            pts += [g for g in getattr(x, "geoms", [x]) if g.geom_type == "Point"]
            for p in pts:
                d = float(line.project(p))
                band(d - half, d + half, 0)
    for x, y in stops:
        p = shapely.Point(x, y)
        if p.distance(line) > width / 2 + float(s["stop_reach_m"]):
            continue
        d = float(line.project(p))
        band(d - stop_clear, d + stop_clear, side_of(d, x, y))
    return shapely.union_all(bands) if bands else None


def _parts(geom: BaseGeometry) -> list[BaseGeometry]:
    return [
        g for g in getattr(geom, "geoms", [geom]) if g.geom_type == "LineString" and not g.is_empty
    ]


def _dashes(line: BaseGeometry, dash: float, gap: float) -> list[BaseGeometry]:
    length = float(line.length)
    if length < dash:
        return []
    n = int((length - dash) // (dash + gap))
    start = (length - (n * (dash + gap) + dash)) / 2
    return [substring(line, a, a + dash) for a in start + np.arange(n + 1) * (dash + gap)]


def strip_marks(
    line: BaseGeometry,
    width: float,
    strip: float,
    on: tuple[bool, bool],
    s: Mapping[str, Any],
    *,
    bays: bool,
    line_width: float,
    kerb_inset: float,
    at_junction: tuple[bool, bool] = (True, True),
    mouths: BaseGeometry | None = None,
) -> list[BaseGeometry]:
    """The marking polygons of the parking strips of one road line (a LineString):
    on each side that is ``on``, a line ``strip`` in from the road edge, kept
    ``end_clear_m`` back from the ends that are junctions and cut at the mouths of
    joining roads; with ``bays``, a short mark across the strip every ``bay_m``."""
    half = line_width / 2
    clear = float(s["end_clear_m"])
    a = clear if at_junction[0] else 0.0
    b = float(line.length) - (clear if at_junction[1] else 0.0)
    if b - a < float(s["bay_m"]):
        return []
    core = substring(line, a, b)
    out: list[BaseGeometry] = []
    for side, wanted in ((1.0, on[0]), (-1.0, on[1])):
        if not wanted:
            continue
        inner = side * (width / 2 - strip)
        outer = side * (width / 2 - kerb_inset)
        for c in _parts(shapely.offset_curve(core, inner, join_style="round")):
            runs = [c]
            if mouths is not None and not mouths.is_empty:
                runs = _parts(shapely.difference(c, mouths))
            for run in runs:
                if run.length < float(s["bay_m"]):
                    continue
                if s["line"] == "solid":
                    segs = [run]
                else:
                    segs = _dashes(run, float(s["dash_m"]), float(s["gap_m"]))
                out += [shapely.buffer(g, half, cap_style="flat") for g in segs if g.length > 0]
                if bays:
                    out += _bay_marks(run, core, inner, outer, float(s["bay_m"]), half)
    return out


def strip_bays(
    line: BaseGeometry,
    width: float,
    strip: float,
    on: tuple[bool, bool],
    s: Mapping[str, Any],
    *,
    at_junction: tuple[bool, bool] = (True, True),
    mouths: BaseGeometry | None = None,
    traffic_side: str = "left",
) -> list[tuple[str, BaseGeometry, tuple[float, float]]]:
    """The parking bays of one road line's strips, for parked cars (ADR 0134):
    ``(key, rectangle, facing)``. The bays are the ones :func:`strip_marks` sets out:
    ``bay_m`` long, as many as fit along each run of the strip, centred on it. A
    rectangle spans the strip from its line to the road edge. ``facing`` is the unit
    vector of the traffic beside the bay, which a parked car points along. The key is
    the side (``L`` or ``R`` of the line's direction) and the bay's number on it."""
    clear = float(s["end_clear_m"])
    a = clear if at_junction[0] else 0.0
    b = float(line.length) - (clear if at_junction[1] else 0.0)
    bay = float(s["bay_m"])
    if b - a < bay:
        return []
    core = substring(line, a, b)
    out: list[tuple[str, BaseGeometry, tuple[float, float]]] = []
    for side, wanted, name in ((1.0, on[0], "L"), (-1.0, on[1], "R")):
        if not wanted:
            continue
        number = 0
        inner = side * (width / 2 - strip)
        for c in _parts(shapely.offset_curve(core, inner, join_style="round")):
            runs = [c]
            if mouths is not None and not mouths.is_empty:
                runs = _parts(shapely.difference(c, mouths))
            for run in runs:
                n = int(run.length // bay)
                start = (float(run.length) - n * bay) / 2
                for k in range(n):
                    d = core.project(run.interpolate(start + (k + 0.5) * bay))
                    q0 = core.interpolate(max(d - 0.5, 0.0))
                    q1 = core.interpolate(min(d + 0.5, core.length))
                    tx, ty = q1.x - q0.x, q1.y - q0.y
                    length = float(np.hypot(tx, ty))
                    if length <= 0:
                        continue
                    tx, ty = tx / length, ty / length
                    nx, ny = -ty * side, tx * side  # from the centreline towards this kerb
                    m = core.interpolate(d)
                    mid = width / 2 - strip / 2
                    cx, cy = m.x + mid * nx, m.y + mid * ny
                    hl, hw = bay / 2, strip / 2
                    rect = shapely.Polygon(
                        [
                            (cx - hl * tx - hw * nx, cy - hl * ty - hw * ny),
                            (cx + hl * tx - hw * nx, cy + hl * ty - hw * ny),
                            (cx + hl * tx + hw * nx, cy + hl * ty + hw * ny),
                            (cx - hl * tx + hw * nx, cy - hl * ty + hw * ny),
                        ]
                    )
                    # traffic on the left keeps the line's direction on its left side
                    way = side if traffic_side == "left" else -side
                    out.append((f"{name}:{number}", rect, (way * tx, way * ty)))
                    number += 1
    return out


def _bay_marks(
    run: BaseGeometry, core: BaseGeometry, inner: float, outer: float, bay: float, half: float
) -> list[BaseGeometry]:
    """Marks across the strip, from the strip line to the road edge, at the ends of the
    bays that fit along ``run`` (centred on it)."""
    n = int(run.length // bay)
    if n < 1:
        return []
    start = (float(run.length) - n * bay) / 2
    out = []
    for k in range(n + 1):
        p = run.interpolate(start + k * bay)
        d = core.project(p)
        q0, q1 = core.interpolate(max(d - 0.5, 0.0)), core.interpolate(min(d + 0.5, core.length))
        tx, ty = q1.x - q0.x, q1.y - q0.y
        length = float(np.hypot(tx, ty))
        if length <= 0:
            continue
        m = core.interpolate(d)
        nx, ny = -ty / length, tx / length  # left of the direction of the line
        tick = shapely.LineString(
            [(m.x + inner * nx, m.y + inner * ny), (m.x + outer * nx, m.y + outer * ny)]
        )
        out.append(shapely.buffer(tick, half, cap_style="flat"))
    return out
