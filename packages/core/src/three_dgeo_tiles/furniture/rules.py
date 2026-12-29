# SPDX-License-Identifier: AGPL-3.0-or-later
"""Where street furniture goes (ADR 0112). Pure functions.

Mapped objects (Overture ``base/infrastructure`` points, from OpenStreetMap) come first.
Lamps are also placed by rule along streets that have no mapped lamp nearby. Every item
says which it is (``source``: ``mapped`` or ``rule``).

Directions are (east, north) unit vectors in the region's projected CRS; a model's front
(+z) is turned to face that way.
"""

from __future__ import annotations

import hashlib
import math
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from typing import Any

import numpy as np
import pandas as pd
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.layout import MINOR_CLASSES, at_grade_parts, off_street

MAPPED = "mapped"
RULE = "rule"


@dataclass(frozen=True)
class Item:
    """One piece of furniture, on the ground at (x, y)."""

    feature_id: str
    cls: str  # the mapped class: street_lamp, bench, ...
    model: str  # a model of the furniture library
    x: float
    y: float
    facing: tuple[float, float]  # (east, north), unit length
    source: str  # MAPPED or RULE
    source_record_id: str = ""  # the Overture id of a mapped object
    road_id: str = ""  # the street a rule item was placed along


def yaw_towards(east: float, north: float) -> float:
    """The rotation about glTF +y that turns a model's front (+z) to face
    (``east``, ``north``). In the layer frame +x is east and +z is south."""
    return math.atan2(east, -north)


def _unit(dx: float, dy: float) -> tuple[float, float] | None:
    d = math.hypot(dx, dy)
    return None if d < 1e-9 else (dx / d, dy / d)


def _stable(key: str) -> float:
    """A number in [0, 1) that depends only on ``key``."""
    return int(hashlib.sha256(key.encode()).hexdigest()[:12], 16) / float(1 << 48)


def _tags(rec: Mapping[str, Any]) -> Mapping[str, Any]:
    tags = rec.get("source_tags") or {}
    if isinstance(tags, list | tuple):
        tags = dict(tags)
    return tags if isinstance(tags, Mapping) else {}


def _direction(tags: Mapping[str, Any]) -> tuple[float, float] | None:
    """OSM ``direction``: degrees clockwise from north, or a compass point."""
    raw = tags.get("direction")
    if raw is None:
        return None
    compass = {"N": 0.0, "NE": 45.0, "E": 90.0, "SE": 135.0,
               "S": 180.0, "SW": 225.0, "W": 270.0, "NW": 315.0}  # fmt: skip
    try:
        deg = (
            compass[str(raw).strip().upper()] if str(raw).strip().upper() in compass else float(raw)
        )
    except ValueError:
        return None
    a = math.radians(deg)
    return (math.sin(a), math.cos(a))


def street_lines(
    transport: Iterable[Mapping[str, Any]],
    width_by_class: Mapping[str, float],
    default_width_m: float,
    clip: BaseGeometry | None = None,
) -> list[tuple[str, str, float, BaseGeometry]]:
    """``(road feature_id, class, width, centreline)`` of each at-grade public street
    part, sorted. The same roads as ``layout.street_pieces``."""
    out = []
    for row in transport:
        if row.get("feature_type") != "road" or row.get("subtype") not in (None, "road"):
            continue
        cls = row.get("class")
        if cls in MINOR_CLASSES:
            continue
        w = row.get("width_m")
        if w is None or pd.isna(w) or float(w) <= 0:
            w = width_by_class.get(str(cls), default_width_m)
        for k, part in enumerate(at_grade_parts(row)):
            if clip is not None and not part.intersects(clip):
                continue
            out.append((f"{row.get('feature_id')}#{k}", str(cls), float(w), part))
    return sorted(out, key=lambda t: t[0])


def _model_for(cls: str, spec: Mapping[str, Any], tags: Mapping[str, Any], near_road: bool) -> str:
    entry = spec["classes"][cls]
    if isinstance(entry, str):
        return entry
    if cls == "bus_stop" and str(tags.get("shelter", "")).lower() == "yes" and "shelter" in entry:
        return str(entry["shelter"])
    if cls == "street_lamp" and not near_road and "path" in entry:
        return str(entry["path"])
    if cls == "bicycle_parking" and "single" in entry:  # ADR 0121
        try:
            few = float(tags.get("capacity", "")) <= 2
        except (TypeError, ValueError):
            few = False
        if few:
            return str(entry["single"])
    return str(entry["default"])


def mapped_items(
    records: Iterable[Mapping[str, Any]],
    spec: Mapping[str, Any],
    within: BaseGeometry,
    streets: BaseGeometry,
    lines: Sequence[BaseGeometry],
) -> list[Item]:
    """Mapped points of a class in ``spec["classes"]``, inside ``within``.

    - A point on a carriageway (``streets``) moves to its nearest edge, or is dropped
      when that is more than ``spec["max_move_m"]`` away.
    - It faces the way its ``direction`` tag says; otherwise the nearest street
      centreline (``lines``) within ``spec["face_road_within_m"]``; otherwise a direction
      fixed by its id.
    """
    classes: Mapping[str, Any] = spec["classes"]
    reach = float(spec["face_road_within_m"])
    tree = shapely.STRtree(list(lines)) if len(lines) else None
    out = []
    for rec in records:
        cls = rec.get("class")
        geom = rec.get("geometry")
        if cls not in classes or geom is None or geom.geom_type != "Point":
            continue
        if not within.contains(geom):
            continue
        moved = off_street(float(geom.x), float(geom.y), streets, float(spec["max_move_m"]))
        if moved is None:
            continue
        x, y = moved[0], moved[1]
        tags = _tags(rec)
        to_road = None
        if tree is not None:
            i = tree.nearest(shapely.Point(x, y))
            line = lines[int(i)]
            if line.distance(shapely.Point(x, y)) <= reach:
                q = line.interpolate(line.project(shapely.Point(x, y)))
                to_road = _unit(q.x - x, q.y - y)
        fid = f"furniture:overture:{rec['id']}"
        a = 2 * math.pi * _stable(fid)
        facing = _direction(tags) or to_road or (math.sin(a), math.cos(a))
        out.append(
            Item(
                feature_id=fid,
                cls=str(cls),
                model=_model_for(str(cls), spec, tags, to_road is not None),
                x=x,
                y=y,
                facing=facing,
                source=MAPPED,
                source_record_id=str(rec["id"]),
            )
        )
    return sorted(out, key=lambda it: it.feature_id)


#: Version of the sign placement (ADR 0121). It enters the furniture fingerprint only
#: where a style sets ``furniture.signs``.
SIGNS_VERSION = "3"  # 2: never in another street's carriageway; 3: outwards on a short part

#: A mapped sign further than this from every street centreline is left out (m).
SIGN_SNAP_M = 2.0

#: A sign or signal whose place beside its road is in another street's carriageway
#: (near a junction) moves back along its own road in steps of this (m), at most
#: :data:`CLEAR_BACK_M`; with no clear place it is left out.
CLEAR_STEP_M = 0.5
CLEAR_BACK_M = 20.0
#: With no clear place back along its road (a short street part between two
#: junctions), it moves outwards from its first place instead, at most this far (m).
CLEAR_OUT_M = 10.0


def _beside(
    line: BaseGeometry, d: float, forward: bool, width: float, setback: float, keep: float
) -> tuple[float, float, tuple[float, float]] | None:
    """The place beside ``line`` at distance ``d`` along it for the drivers going
    ``forward`` (or backward) along it, and the way they travel."""
    q = line.interpolate(d)
    a = line.interpolate(max(d - 0.5, 0.0))
    b = line.interpolate(min(d + 0.5, line.length))
    along = _unit(b.x - a.x, b.y - a.y)
    if along is None:
        return None
    tx, ty = along if forward else (-along[0], -along[1])
    off = keep * (width / 2 + setback)  # the left of (tx, ty) is (-ty, tx)
    return float(q.x - ty * off), float(q.y + tx * off), (tx, ty)


def _beside_clear(
    line: BaseGeometry, d: float, forward: bool, width: float, setback: float, keep: float,
    surfaces: BaseGeometry | None,
) -> tuple[float, float, tuple[float, float]] | None:  # fmt: skip
    """:func:`_beside`, moved back along ``line`` (against the way those drivers
    travel, so away from the junction ahead of them) until it is at least half the
    setback from every carriageway of ``surfaces``. Where no place within
    :data:`CLEAR_BACK_M` is clear, or the line ends first, it moves outwards from its
    first place by up to :data:`CLEAR_OUT_M`; None where that finds none either. The
    side and the facing stay those of the road at the place found."""
    place = _beside(line, d, forward, width, setback, keep)
    if surfaces is None or place is None:
        return place
    clear = setback / 2  # from every carriageway; its own road's is ``setback`` away

    def blocked(p: tuple[float, float, tuple[float, float]]) -> bool:
        return bool(shapely.distance(surfaces, shapely.Point(p[0], p[1])) < clear)

    if not blocked(place):
        return place
    length = float(line.length)
    for k in range(1, int(CLEAR_BACK_M / CLEAR_STEP_M) + 1):
        dk = d - k * CLEAR_STEP_M if forward else d + k * CLEAR_STEP_M
        if not 0.0 <= dk <= length:
            break
        place = _beside(line, dk, forward, width, setback, keep)
        if place is not None and not blocked(place):
            return place
    for k in range(1, int(CLEAR_OUT_M / CLEAR_STEP_M) + 1):
        place = _beside(line, d, forward, width, setback + k * CLEAR_STEP_M, keep)
        if place is not None and not blocked(place):
            return place
    return None


def sign_items(
    records: Iterable[Mapping[str, Any]],
    spec: Mapping[str, Any],
    within: BaseGeometry,
    streets: Sequence[tuple[str, str, float, BaseGeometry]],
    traffic_side: str = "left",
    surfaces: BaseGeometry | None = None,
) -> list[Item]:
    """Give-way and stop signs (``spec`` is the style's ``furniture.signs``).

    The map puts these points on the road's centreline, where drivers stop. The sign
    stands beside the road there, ``setback_m`` beyond its edge, on the side drivers
    keep to (``traffic_side``, the region's), and faces the drivers it is for.

    - **Which drivers:** the ``direction`` tag, ``forward`` or ``backward`` along the
      mapped line. Without it, the drivers heading for the nearer end of the street
      part, which is the junction.
    - **Never in a road:** near a junction the place beside the sign's own road can
      be in the carriageway of the road that crosses it (``surfaces``, the union of
      the street carriageways). The sign then moves back along its own road until it
      is clear (:func:`_beside_clear`).
    - **Left out:** a point more than :data:`SIGN_SNAP_M` from every street of
      ``streets``, or whose place beside the road is outside ``within``, or with no
      clear place.
    """
    classes: Mapping[str, Any] = spec["classes"]
    keep = 1.0 if traffic_side == "left" else -1.0
    setback = float(spec["setback_m"])
    lines = [g for *_, g in streets]
    if not lines:
        return []
    tree = shapely.STRtree(lines)
    shapely.prepare(within)
    out = []
    for rec in records:
        cls = rec.get("class")
        geom = rec.get("geometry")
        if cls not in classes or geom is None or geom.geom_type != "Point":
            continue
        rid, _, width, line = streets[int(tree.nearest(geom))]
        if line.distance(geom) > SIGN_SNAP_M:
            continue
        d = float(line.project(geom))
        tag = str(_tags(rec).get("direction", "")).strip().lower()
        forward = tag == "forward" or (tag != "backward" and d > line.length / 2)
        place = _beside_clear(line, d, forward, width, setback, keep, surfaces)
        if place is None or not shapely.contains_xy(within, place[0], place[1]):
            continue
        x, y, (tx, ty) = place  # (tx, ty): the way those drivers go
        out.append(
            Item(
                feature_id=f"furniture:overture:{rec['id']}",
                cls=str(cls),
                model=str(classes[str(cls)]),
                x=float(x),
                y=float(y),
                facing=(-tx, -ty),
                source=MAPPED,
                source_record_id=str(rec["id"]),
                road_id=rid.split("#")[0],
            )
        )
    return sorted(out, key=lambda it: it.feature_id)


#: Version of the gate placement (ADR 0125). It enters the furniture fingerprint only
#: where a style sets ``furniture.gates``.
GATES_VERSION = "1"

#: A mapped gate further than this from every way's centreline is left out (m).
GATE_SNAP_M = 1.0

#: Ways for people on foot or on a bicycle: a gate on one is the narrow kind.
FOOT_CLASSES = frozenset({"footway", "path", "steps", "pedestrian", "cycleway", "bridleway"})


def way_lines(
    transport: Iterable[Mapping[str, Any]], clip: BaseGeometry | None = None
) -> list[tuple[str, str, BaseGeometry]]:
    """``(road feature_id, class, centreline)`` of every at-grade way part, the minor
    classes included (service roads, footways, tracks), sorted."""
    out = []
    for row in transport:
        if row.get("feature_type") != "road" or row.get("subtype") not in (None, "road"):
            continue
        for k, part in enumerate(at_grade_parts(row)):
            if clip is not None and not part.intersects(clip):
                continue
            out.append((f"{row.get('feature_id')}#{k}", str(row.get("class")), part))
    return sorted(out, key=lambda t: t[0])


def gate_items(
    records: Iterable[Mapping[str, Any]],
    spec: Mapping[str, Any],
    within: BaseGeometry,
    ways: Sequence[tuple[str, str, BaseGeometry]],
) -> list[Item]:
    """Gates, barrier arms, blocks and cycle barriers (``spec`` is the style's
    ``furniture.gates``).

    The map puts these points on the way they close. The object stays there, on the
    centreline, and lies across the way: its front faces along it.

    - **Which model:** the class's entry in ``spec["classes"]``. An entry with
      variants gives ``wide`` on a way for vehicles and ``default`` on one of
      :data:`FOOT_CLASSES`.
    - **Left out:** a point more than ``spec["snap_m"]`` (default
      :data:`GATE_SNAP_M`) from every way, or outside ``within``.
    """
    classes: Mapping[str, Any] = spec["classes"]
    snap = float(spec.get("snap_m", GATE_SNAP_M))
    lines = [g for *_, g in ways]
    if not lines:
        return []
    tree = shapely.STRtree(lines)
    out = []
    for rec in records:
        cls = rec.get("class")
        geom = rec.get("geometry")
        if cls not in classes or geom is None or geom.geom_type != "Point":
            continue
        if not within.contains(geom):
            continue
        near = tree.query(geom, predicate="dwithin", distance=snap)
        if not len(near):
            continue
        # the nearest way; at a junction, where several are as near, the first by id
        rid, way_cls, line = min(
            (ways[int(i)] for i in near), key=lambda w: (round(w[2].distance(geom), 3), w[0])
        )
        d = float(line.project(geom))
        q = line.interpolate(d)
        a = line.interpolate(max(d - 0.5, 0.0))
        b = line.interpolate(min(d + 0.5, line.length))
        along = _unit(b.x - a.x, b.y - a.y)
        if along is None:
            continue
        entry = classes[str(cls)]
        if isinstance(entry, Mapping):
            model = (
                entry["default"] if way_cls in FOOT_CLASSES else entry.get("wide", entry["default"])
            )
        else:
            model = entry
        out.append(
            Item(
                feature_id=f"furniture:overture:{rec['id']}",
                cls=str(cls),
                model=str(model),
                x=float(q.x),
                y=float(q.y),
                facing=along,
                source=MAPPED,
                source_record_id=str(rec["id"]),
                road_id=rid.split("#")[0],
            )
        )
    return sorted(out, key=lambda it: it.feature_id)


#: Version of the signal placement (ADR 0122). It enters the furniture fingerprint only
#: where a style sets ``furniture.signals``.
SIGNALS_VERSION = "3"  # 2: never in another street's carriageway; 3: as the signs

#: A street part ends at a junction signal when its end is within this of the point (m).
SIGNAL_NODE_M = 3.0


def signal_items(
    records: Iterable[Mapping[str, Any]],
    spec: Mapping[str, Any],
    within: BaseGeometry,
    streets: Sequence[tuple[str, str, float, BaseGeometry]],
    model: str,
    traffic_side: str = "left",
    surfaces: BaseGeometry | None = None,
) -> list[Item]:
    """Traffic signals (``spec`` is the style's ``furniture.signals``; ``model`` the
    signal model of the region's country).

    A signal is a pole beside the road, ``setback_m`` beyond its edge, on the side
    drivers keep to (``traffic_side``), facing the drivers it is for.

    - **A point tagged with a direction** (``traffic_signals:direction`` or
      ``direction``: ``forward`` or ``backward`` along the mapped line) is on an
      approach, at its stop line: one pole there. ``both`` gives one for each way.
    - **A point with no direction** is the junction itself: one pole on every street
      part that ends there, ``stop_back_m`` before the widest other street's edge, for
      the drivers arriving. A point that is on a street but at no junction (a signal
      crossing) gets a pole for each way.
    - **Never in a road:** a pole whose place is in a carriageway of ``surfaces``
      moves back along its own road until it is clear (:func:`_beside_clear`).
    - **Left out:** a point more than :data:`SIGN_SNAP_M` from every street of
      ``streets``, and a pole whose place is outside ``within`` or never clear.
    """
    keep = 1.0 if traffic_side == "left" else -1.0
    setback = float(spec["setback_m"])
    back = float(spec.get("stop_back_m", 2.0))
    lines = [g for *_, g in streets]
    if not lines:
        return []
    tree = shapely.STRtree(lines)
    shapely.prepare(within)
    out: list[Item] = []
    for rec in records:
        geom = rec.get("geometry")
        if rec.get("class") != "traffic_signals" or geom is None or geom.geom_type != "Point":
            continue
        tags = _tags(rec)
        tag = str(tags.get("traffic_signals:direction") or tags.get("direction") or "")
        tag = tag.strip().lower()
        # (street index, distance along it, forward?)
        spots: list[tuple[int, float, bool]] = []
        i = int(tree.nearest(geom))
        if lines[i].distance(geom) > SIGN_SNAP_M:
            continue
        d = float(lines[i].project(geom))
        if tag in ("forward", "backward"):
            spots.append((i, d, tag == "forward"))
        elif tag == "both":
            spots += [(i, d, True), (i, d, False)]
        else:
            arms = []
            for j in sorted(int(k) for k in tree.query(geom.buffer(SIGNAL_NODE_M))):
                ends = shapely.get_point(lines[j], [0, -1])
                near = [float(e.distance(geom)) <= SIGNAL_NODE_M for e in ends]
                if near[0] != near[1]:  # one end here; a loop is left out
                    arms.append((j, bool(near[1])))  # forward when the far end is here
            if len(arms) >= 2:
                for j, forward in arms:
                    other = max(streets[k][2] for k, _ in arms if k != j)
                    dist = other / 2 + back
                    length = float(lines[j].length)
                    if length <= dist:
                        continue
                    spots.append((j, length - dist if forward else dist, forward))
            else:
                spots += [(i, d, True), (i, d, False)]
        for n, (j, dj, forward) in enumerate(spots):
            rid, _, width, line = streets[j]
            place = _beside_clear(line, dj, forward, width, setback, keep, surfaces)
            if place is None or not shapely.contains_xy(within, place[0], place[1]):
                continue
            fid = f"furniture:overture:{rec['id']}"
            out.append(
                Item(
                    feature_id=fid if len(spots) == 1 else f"{fid}:{n}",
                    cls="traffic_signals",
                    model=model,
                    x=place[0],
                    y=place[1],
                    facing=(-place[2][0], -place[2][1]),
                    source=MAPPED,
                    source_record_id=str(rec["id"]),
                    road_id=rid.split("#")[0],
                )
            )
    return sorted(out, key=lambda it: it.feature_id)


def foot_surfaces(
    transport: Iterable[Mapping[str, Any]],
    width_by_class: Mapping[str, float],
    default_width_m: float,
    clip: BaseGeometry | None = None,
    classes: Iterable[str] | None = None,
    unpaved: Iterable[str] = (),
) -> BaseGeometry:
    """The surfaces of the mapped paths for people on foot (:data:`FOOT_CLASSES`, or
    ``classes``), at grade, as drawn: each centreline widened to its width (its own, or
    its class's). A path whose ``road_surface`` is in ``unpaved`` is left out."""
    parts: list[BaseGeometry] = []
    wanted = FOOT_CLASSES if classes is None else frozenset(classes)
    skip = frozenset(unpaved)
    for row in transport:
        if row.get("feature_type") != "road" or row.get("class") not in wanted:
            continue
        if row.get("road_surface") in skip:
            continue
        w = row.get("width_m")
        if w is None or pd.isna(w) or float(w) <= 0:
            w = width_by_class.get(str(row.get("class")), default_width_m)
        for part in at_grade_parts(row):
            if clip is None or part.intersects(clip):
                parts.append(part.buffer(float(w) / 2, cap_style="flat"))
    return shapely.union_all(parts) if parts else shapely.Polygon()


#: Version of the rule that keeps a shelter off a raised footpath's edge. It enters the
#: furniture fingerprint only where a style sets ``road.footpath``.
SHELTERS_VERSION = "2"

#: The ground a model covers, ``(across, deep)`` in metres with a margin, for the
#: models that are large enough to straddle a footpath's edge.
LARGE_FOOTPRINTS: dict[str, tuple[float, float]] = {"bus_shelter": (3.5, 1.9)}

#: Such a model moves at most this far, in steps of :data:`LAMP_STEP_M` (m).
SHELTER_MOVE_M = 3.0
#: A moved shelter keeps this far (m) from every other item (a cycle rack, a bench).
SHELTER_ITEM_CLEAR_M = 0.5


def _footprint(x: float, y: float, facing: tuple[float, float], size: tuple[float, float]) -> Any:
    fx, fy = facing
    hx, hy = size[0] / 2, size[1] / 2
    return shapely.Polygon(
        [
            (x + a * hx * -fy + b * hy * fx, y + a * hx * fx + b * hy * fy)
            for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))
        ]
    )


def off_raised_paths(
    items: Sequence[Item], raised: BaseGeometry, blocked: BaseGeometry
) -> list[Item]:
    """``items``, with each large model (:data:`LARGE_FOOTPRINTS`) that stands partly
    on a raised footpath (``raised``) moved off it.

    A raised footpath is a step up, so a shelter across its edge has some posts on the
    path and some on the lower ground. The shelter moves straight back (away from the
    way it faces), or else forwards, to the nearest place within
    :data:`SHELTER_MOVE_M` where it covers no raised path, nothing of ``blocked``
    (carriageways, buildings, water) and no other item (within
    :data:`SHELTER_ITEM_CLEAR_M` of its footprint). With no such place it stays."""
    if raised.is_empty:
        return list(items)
    shapely.prepare(raised)
    shapely.prepare(blocked)
    steps = int(SHELTER_MOVE_M / LAMP_STEP_M)
    places = shapely.points([(i.x, i.y) for i in items])
    tree = shapely.STRtree(places)
    out = []
    for at, it in enumerate(items):
        size = LARGE_FOOTPRINTS.get(it.model)
        n = math.hypot(*it.facing)
        if size is None or n == 0 or not raised.intersects(_footprint(it.x, it.y, it.facing, size)):
            out.append(it)
            continue
        fx, fy = it.facing[0] / n, it.facing[1] / n
        for d in [s * k * LAMP_STEP_M for k in range(1, steps + 1) for s in (-1.0, 1.0)]:
            x, y = it.x + d * fx, it.y + d * fy
            box = _footprint(x, y, (fx, fy), size)
            near = tree.query(box, predicate="dwithin", distance=SHELTER_ITEM_CLEAR_M)
            if (
                not raised.intersects(box)
                and not blocked.intersects(box)
                and not any(int(k) != at for k in near)
            ):
                it = replace(it, x=float(x), y=float(y))
                break
        out.append(it)
    return out


#: Version of the lamp rule. It enters the furniture fingerprint only where a style
#: sets ``furniture.rule_lamps``. 2: a lamp keeps to the road side of a footpath.
LAMPS_VERSION = "2"

#: A rule lamp that would stand in a footpath moves towards its road in steps of this
#: (m); where the path reaches the kerb it stands this far into the path from the road.
LAMP_STEP_M = 0.25
LAMP_KERB_M = 0.3


def rule_lamps(
    streets: Sequence[tuple[str, str, float, BaseGeometry]],
    spec: Mapping[str, Any],
    within: BaseGeometry,
    mapped_lamps: Sequence[tuple[float, float]],
    obstacles: BaseGeometry,
    footpaths: BaseGeometry | None = None,
) -> list[Item]:
    """Lamps along streets that have none mapped (``spec`` is the style's
    ``furniture.rule_lamps``).

    Along each street part of a class in ``classes``, one lamp every ``spacing_m``, on
    one side, ``setback_m`` behind the carriageway edge, its arm towards the road. The
    side and the first position come from the street's id. A position is left out when
    it is outside ``within``, on ``obstacles`` (buildings, water, other carriageways),
    within ``mapped_clear_m`` of a mapped lamp, or within ``min_gap_m`` of a lamp
    already placed (at junctions).

    A lamp whose place is in a footpath (``footpaths``, the surfaces of the mapped
    paths for people on foot) would block it. It moves towards its road to the first
    place out of the path; where the path runs to the kerb, it stands
    :data:`LAMP_KERB_M` from the road, at the path's road side."""
    classes = set(spec["classes"])
    spacing = float(spec["spacing_m"])
    setback = float(spec["setback_m"])
    clear = float(spec["mapped_clear_m"])
    gap = float(spec["min_gap_m"])
    model = str(spec["model"])
    mapped = np.asarray(mapped_lamps, dtype=np.float64).reshape(-1, 2)
    shapely.prepare(obstacles)
    shapely.prepare(within)
    if footpaths is not None:
        shapely.prepare(footpaths)
    placed: list[tuple[float, float]] = []
    out: list[Item] = []
    for rid, cls, width, line in streets:
        if cls not in classes or line.length < spacing / 2:
            continue
        side = 1.0 if _stable(f"{rid}|side") < 0.5 else -1.0
        d = spacing * (0.25 + 0.5 * _stable(f"{rid}|start"))
        k = 0
        while d < line.length:
            p = line.interpolate(d)
            a = line.interpolate(max(d - 0.5, 0.0))
            b = line.interpolate(min(d + 0.5, line.length))
            along = _unit(b.x - a.x, b.y - a.y)
            d += spacing
            k += 1
            if along is None:
                continue
            # the left normal of (dx, dy) is (-dy, dx)
            nx, ny = -along[1] * side, along[0] * side
            off = width / 2 + setback
            x, y = p.x + nx * off, p.y + ny * off
            if footpaths is not None and shapely.contains_xy(footpaths, x, y):
                kerb = width / 2 + min(setback, LAMP_KERB_M)
                steps = int(max(off - kerb, 0.0) / LAMP_STEP_M)
                tries = [off - (n + 1) * LAMP_STEP_M for n in range(steps)] + [kerb]
                off = next(
                    (
                        o
                        for o in tries
                        if not shapely.contains_xy(footpaths, p.x + nx * o, p.y + ny * o)
                    ),
                    kerb,
                )
                x, y = p.x + nx * off, p.y + ny * off
            if not shapely.contains_xy(within, x, y) or shapely.contains_xy(obstacles, x, y):
                continue
            if len(mapped) and float(np.hypot(mapped[:, 0] - x, mapped[:, 1] - y).min()) < clear:
                continue
            if any(math.hypot(px - x, py - y) < gap for px, py in placed):
                continue
            placed.append((x, y))
            out.append(
                Item(
                    feature_id=f"furniture:rule:lamp:{rid}:{k}",
                    cls="street_lamp",
                    model=model,
                    x=x,
                    y=y,
                    facing=(-nx, -ny),
                    source=RULE,
                    road_id=rid.split("#")[0],
                )
            )
    return sorted(out, key=lambda it: it.feature_id)
