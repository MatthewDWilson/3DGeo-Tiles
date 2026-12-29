# SPDX-License-Identifier: AGPL-3.0-or-later
"""Parked cars in car-park bays (ADR 0116). Opt-in: the style's
``furniture.parked_cars``.

The bays are the ones the ground texture paints (``terrain/parking.py``, issue #31):
mapped ``parking_space`` polygons made regular, and generated rows in paved car parks
with no mapped spaces. A share of the bays (``occupancy``) gets a car. Which bays, and
each car's shape, colour, direction and small offset, depend only on the bay's id, so
a rebuild gives the same cars.

No car is mapped: every one is placed by rule, and says whether its bay was mapped.
Pure functions; nothing here reads a file.
"""

from __future__ import annotations

import hashlib
import itertools
import math
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.furniture.models import CAR_COLOURS, CAR_SHAPES
from three_dgeo_tiles.furniture.rules import RULE, Item
from three_dgeo_tiles.terrain import parking

CLASS = "parked_car"
#: The kind of a bay in a kerbside parking strip (ADR 0129, 0134).
KERBSIDE = "kerbside"
#: Bump when the cars or their models change, so that cached layers are rebuilt.
CARS_VERSION = "4"  # 4: no kerbside car at a corner or a bus stop
#: Bay geometry when the style gives none: the default style's ``ground.parking``.
BAY_DEFAULTS: dict[str, float] = {
    "bay_w_m": 2.5,
    "bay_d_m": 5.0,
    "aisle_m": 6.0,
    "edge_m": 0.5,
    "obstacle_m": 1.0,
    "min_area_m2": 300.0,
}
#: A bay narrower or shorter than this takes no car.
MIN_BAY_W_M = 2.1
MIN_BAY_L_M = 4.2
#: How far a long car may stick out of its bay, in all.
OVERHANG_M = 0.3

Lot = tuple[str, BaseGeometry, str, bool]  # feature_id, polygon, land class, large vehicle
# key, rectangle, "mapped", "generated" or "kerbside"; a kerbside bay also carries the
# direction a car in it faces (ADR 0134)
Bay = tuple[str, BaseGeometry, str] | tuple[str, BaseGeometry, str, tuple[float, float]]


def _stable(key: str) -> float:
    """A number in [0, 1) that depends only on ``key``."""
    return int(hashlib.sha256(key.encode()).hexdigest()[:12], 16) / float(1 << 48)


def bay_spec(spec: Mapping[str, Any]) -> dict[str, float]:
    """The bay geometry: :data:`BAY_DEFAULTS` with the style's own values over them."""
    return {k: float(spec.get(k, v)) for k, v in BAY_DEFAULTS.items()}


def _between(lines: Sequence[BaseGeometry], width: float) -> list[BaseGeometry]:
    """The bays between consecutive separator lines of :func:`parking.procedural_bays`:
    two lines one bay width apart, side by side, bound one bay."""
    out = []
    for a, b in itertools.pairwise(lines):
        pa, pb = np.asarray(a.coords), np.asarray(b.coords)
        if (
            abs(float(np.hypot(*(pb[0] - pa[0]))) - width) < 0.02
            and abs(float(np.hypot(*(pb[1] - pa[1]))) - width) < 0.02
        ):
            out.append(shapely.Polygon([pa[0], pa[1], pb[1], pb[0]]))
    return out


def bays(
    lots: Sequence[Lot], obstacles: BaseGeometry, spec: Mapping[str, Any], generated: bool
) -> list[Bay]:
    """Every car-sized bay: the mapped spaces, and with ``generated`` the rows drawn in
    paved car parks that have no mapped space. Large-vehicle spaces are left out."""
    geo = bay_spec(spec)
    width = geo["bay_w_m"]
    lots = sorted(lots, key=lambda t: t[0])
    spaces = [(fid, g, big) for fid, g, c, big in lots if c == "parking_space"]
    out: list[Bay] = []
    rects = parking.mapped_bays([(g, big) for _, g, big in spaces], width)
    k = 0
    for fid, g, big in spaces:
        n = len(parking.regular_spaces(g, width, big))
        for j in range(n):
            if not big:
                out.append((f"{fid}:{j}", rects[k + j], "mapped"))
        k += n
    if generated:
        tree = shapely.STRtree([g for _, g, _ in spaces]) if spaces else None
        for fid, g, c, _ in lots:
            if c != "parking" or g.area < geo["min_area_m2"]:
                continue
            if tree is not None and len(tree.query(g, predicate="intersects")):
                continue  # bays are mapped here
            for j, rect in enumerate(_between(parking.procedural_bays(g, obstacles, geo), width)):
                out.append((f"{fid}:{j}", rect, "generated"))
    return out


def _pick(weights: Mapping[str, float], u: float) -> str:
    total = sum(float(w) for w in weights.values())
    acc = 0.0
    last = ""
    for name in sorted(weights):
        w = float(weights[name])
        if w <= 0:
            continue
        acc += w / total
        last = name
        if u < acc:
            return name
    return last


def _axis(rect: BaseGeometry) -> tuple[tuple[float, float], float, float, tuple[float, float]]:
    """A bay's centre, length, width and the unit vector of its long side."""
    box = shapely.minimum_rotated_rectangle(rect)
    xy = np.asarray(box.exterior.coords)[:4, :2]
    a, b = xy[1] - xy[0], xy[2] - xy[1]
    la, lb = float(np.hypot(*a)), float(np.hypot(*b))
    long, length, wide = (a, la, lb) if la >= lb else (b, lb, la)
    c = xy.mean(axis=0)
    return (
        (float(c[0]), float(c[1])),
        length,
        wide,
        (float(long[0] / length), float(long[1] / length)),
    )


#: No car stands in a kerbside bay within this of another street's carriageway (a
#: corner), or of a bus stop or shelter (m).
KERB_CORNER_M = 6.0
KERB_STOP_M = 6.0


def kerbside_clear(
    kerb_bays: Sequence[Bay],
    road_of: Mapping[str, str],
    streets: Sequence[tuple[str, str | None, BaseGeometry]],
    stops: Sequence[tuple[float, float]],
) -> list[Bay]:
    """The kerbside bays a car may stand in: not at a corner and not at a bus stop.

    - ``road_of``: bay key to the feature id of the bay's road.
    - ``streets``: ``(feature id, name, carriageway)`` of each street part. Another
      street is one with another name; a part with no name counts by its feature id.
    - ``stops``: the bus stops and shelters placed.

    The painted bays stay as the transport stage drew them."""
    if not kerb_bays:
        return []
    polys = [g for *_, g in streets]
    label = [str(name) if name else fid for fid, name, _ in streets]
    own: dict[str, str] = {}
    for fid, name, _ in streets:
        own.setdefault(fid, str(name) if name else fid)
    tree = shapely.STRtree(polys) if polys else None
    pts = shapely.MultiPoint([shapely.Point(x, y) for x, y in stops]) if stops else None
    out = []
    for bay in kerb_bays:
        key, rect = bay[0], bay[1]
        if pts is not None and float(rect.distance(pts)) < KERB_STOP_M:
            continue
        mine = own.get(road_of.get(key, ""), road_of.get(key, ""))
        if tree is not None and any(
            label[int(j)] != mine
            for j in tree.query(rect, predicate="dwithin", distance=KERB_CORNER_M)
        ):
            continue
        out.append(bay)
    return out


def parked_cars(
    all_bays: Sequence[Bay], spec: Mapping[str, Any], within: BaseGeometry
) -> tuple[list[Item], dict[str, str]]:
    """The cars: ``(items, {feature_id: "mapped" | "generated" | "kerbside"})`` (the kind
    of bay). Kerbside bays take ``kerbside`` as their share in place of ``occupancy``.

    A bay inside ``within`` gets a car when its own number falls under ``occupancy``.
    The car's shape and colour are drawn from ``shapes`` and ``colours`` (weights); a
    shape too long for the bay is swapped for the hatchback."""
    occupancy = float(spec["occupancy"])
    shapes = dict(spec.get("shapes") or dict.fromkeys(CAR_SHAPES, 1.0))
    colours = dict(spec.get("colours") or dict.fromkeys(CAR_COLOURS, 1.0))
    shapely.prepare(within)
    items: list[Item] = []
    kinds: dict[str, str] = {}
    for bay in sorted(all_bays, key=lambda t: t[0]):
        key, rect, kind = bay[0], bay[1], bay[2]
        facing = bay[3] if len(bay) > 3 else None
        share = float(spec.get("kerbside", occupancy)) if kind == KERBSIDE else occupancy
        if rect.is_empty or _stable(f"{key}/occupied") >= share:
            continue
        (cx, cy), length, wide, (ux, uy) = _axis(rect)
        if wide < MIN_BAY_W_M or length < MIN_BAY_L_M:
            continue
        if not within.contains(shapely.Point(cx, cy)):
            continue
        shape = _pick(shapes, _stable(f"{key}/shape"))
        if CAR_SHAPES[shape]["l"] > length + OVERHANG_M:
            shape = "hatch"
            if CAR_SHAPES[shape]["l"] > length + OVERHANG_M:
                continue
        colour = _pick(colours, _stable(f"{key}/colour"))
        # nose in or out, a little off centre and a degree or two off line
        sign = 1.0 if _stable(f"{key}/way") < 0.5 else -1.0
        if facing is not None:  # beside the kerb a car points the way the traffic goes
            sign = 1.0 if ux * facing[0] + uy * facing[1] >= 0 else -1.0
        slack = max(0.0, (length - CAR_SHAPES[shape]["l"]) / 2)
        along = (2 * _stable(f"{key}/along") - 1) * min(slack, 0.25)
        across = (2 * _stable(f"{key}/across") - 1) * min((wide - CAR_SHAPES[shape]["w"]) / 2, 0.12)
        turn = math.radians((2 * _stable(f"{key}/turn") - 1) * 2.0)
        fx, fy = sign * ux, sign * uy
        fx, fy = (
            fx * math.cos(turn) - fy * math.sin(turn),
            fx * math.sin(turn) + fy * math.cos(turn),
        )
        fid = f"furniture:rule:car:{key}"
        items.append(
            Item(
                fid,
                CLASS,
                f"car_{shape}_{colour}",
                cx + along * ux - across * uy,
                cy + along * uy + across * ux,
                (fx, fy),
                RULE,
            )
        )
        kinds[fid] = kind
    return items, kinds
