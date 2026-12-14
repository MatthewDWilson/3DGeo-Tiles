# SPDX-License-Identifier: AGPL-3.0-or-later
"""Car-park bay lines painted into the ground texture (issue #31).

Car parks come from Overture ``base/infrastructure`` (OSM ``amenity=parking`` and
``parking_space``) as land classes; the ground texture gives them an asphalt
material (ADR 0033). This module adds the white bay lines:

- **Mapped bays** (``parking_space`` polygons): never curved, at most about 6 m long
  (review on #43): each is replaced by its minimum rotated rectangle, and a rectangle
  longer than ``MAX_SPACE_M`` is split: one bay wide, into pieces of at most
  ``SPLIT_M`` (a 12 m line is two spaces end to end); a mapped row, into bays of
  ``bay_w_m``. See :func:`regular_spaces`. Spaces OSM tags for large vehicles (buses,
  lorries, port machines; :func:`large_vehicle`) keep their length (the human, #43).
- **Procedural bays**, for a paved car park of at least ``min_area_m2`` with no
  mapped bays inside: rows of ``bay_w_m`` x ``bay_d_m`` bays, back to back, with
  ``aisle_m`` aisles between the double rows, laid along the car park's long axis
  (its minimum rotated rectangle). A bay line is kept only where it lies wholly inside
  the car park, at least ``edge_m`` from its edge, and clear of buildings.

The lines are polygons (``line_width_m`` wide) in the processing CRS. The terrain stage clips them
per cell and :func:`paint` draws them into textures fine enough to show them
(``max_px_m``). They add no geometry and no features.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from affine import Affine
from rasterio.features import rasterize
from shapely import affinity
from shapely.geometry.base import BaseGeometry

PAVED_CLASSES = ("parking", "parking_space")
#: A mapped space longer than this is more than one space (review on #43).
MAX_SPACE_M = 6.7
#: Longest piece when one-bay-wide spaces are split end to end.
SPLIT_M = 6.0
#: Wider than this, a mapped space is a row of bays side by side.
ROW_MIN_W_M = 3.6
#: ``parking_space`` values for large vehicles: never split (the human, #43).
LARGE_VEHICLE_SPACES = ("bus", "coach", "hgv", "truck", "straddle_carrier", "container")


def large_vehicle(source_properties: str | None) -> bool:
    """A mapped space for buses or lorries: ``parking_space`` is a large-vehicle kind,
    or ``hgv``/``bus`` is ``designated``."""
    if not source_properties:
        return False
    try:
        tags = json.loads(source_properties).get("source_tags") or {}
    except (ValueError, AttributeError):
        return False
    return (
        tags.get("parking_space") in LARGE_VEHICLE_SPACES
        or tags.get("hgv") == "designated"
        or tags.get("bus") == "designated"
    )


def regular_spaces(space: BaseGeometry, bay_w_m: float, large: bool = False) -> list[BaseGeometry]:
    """Straight rectangles for one mapped ``parking_space`` polygon (see module doc);
    a large-vehicle space stays one rectangle."""
    rect = shapely.minimum_rotated_rectangle(space)
    if rect.geom_type != "Polygon" or rect.area <= 0:
        return []
    if large:
        return [rect]
    p = np.asarray(rect.exterior.coords)[:4]
    e1, e2 = p[1] - p[0], p[3] - p[0]
    if np.hypot(*e1) < np.hypot(*e2):
        e1, e2 = e2, e1
    a, b = float(np.hypot(*e1)), float(np.hypot(*e2))
    o = p[0]  # both edges start at the first corner
    if a <= MAX_SPACE_M:
        na = 1
    elif b <= ROW_MIN_W_M:
        na = math.ceil(a / SPLIT_M)
    else:
        na = max(1, round(a / bay_w_m))
    nb = math.ceil(b / SPLIT_M) if b > MAX_SPACE_M else 1
    out: list[BaseGeometry] = []
    for i in range(na):
        for j in range(nb):
            q0 = o + e1 * (i / na) + e2 * (j / nb)
            c = [q0, q0 + e1 / na, q0 + e1 / na + e2 / nb, q0 + e2 / nb]
            out.append(shapely.Polygon(c))
    return out


def _axis_deg(poly: BaseGeometry) -> float:
    """Direction of the long side of the minimum rotated rectangle (degrees)."""
    rect = shapely.minimum_rotated_rectangle(poly)
    xy = np.asarray(rect.exterior.coords)[:4]
    sides = [(xy[k + 1] - xy[k]) for k in range(3)]
    long = max(sides[:2], key=lambda v: float(np.hypot(*v)))
    return math.degrees(math.atan2(float(long[1]), float(long[0])))


def procedural_bays(
    lot: BaseGeometry, obstacles: BaseGeometry, spec: Mapping[str, Any]
) -> list[BaseGeometry]:
    """Bay separator lines (LineStrings) for one car park without mapped bays."""
    w, d, aisle = float(spec["bay_w_m"]), float(spec["bay_d_m"]), float(spec["aisle_m"])
    edge = float(spec["edge_m"])
    angle = _axis_deg(lot)
    origin = lot.centroid
    local = affinity.rotate(lot, -angle, origin=origin)
    room = local.buffer(-edge)
    if not obstacles.is_empty:
        near = shapely.intersection(obstacles, lot.buffer(1.0))
        if not near.is_empty:
            room = shapely.difference(room, affinity.rotate(near, -angle, origin=origin))
    if room.is_empty:
        return []
    room = room.buffer(1e-3)  # lines on the inset edge count as inside (rounding)
    shapely.prepare(room)
    minx, miny, maxx, maxy = local.bounds
    # Row fronts: a single row facing the first aisle, then double rows back to back.
    fronts: list[tuple[float, float]] = []  # (y of the bay's back, +1/-1 direction)
    y = miny + edge
    fronts.append((y, 1.0))
    y += d + aisle
    while y + 2 * d <= maxy - edge + 1e-9:
        fronts.append((y + d, -1.0))
        fronts.append((y + d, 1.0))
        y += 2 * d + aisle
    lines = []
    xs = np.arange(minx + edge, maxx - edge + 1e-9, w)
    for back, sign in fronts:
        y0, y1 = back, back + sign * d
        row = []
        for x in xs:
            seg = shapely.LineString([(x, y0), (x, y1)])
            if room.covers(seg):
                row.append(seg)
        # A bay needs a line on both sides: drop lone lines.
        if len(row) >= 2:
            lines.extend(row)
    return [affinity.rotate(g, angle, origin=origin) for g in lines]


def bay_lines(
    lots: Sequence[tuple[BaseGeometry, str] | tuple[BaseGeometry, str, bool]],
    obstacles: BaseGeometry,
    spec: Mapping[str, Any],
) -> BaseGeometry:
    """All bay-line polygons: mapped bay outlines, plus procedural bays in paved car
    parks with none mapped. A lot's optional third item marks a large-vehicle space."""
    half = float(spec["line_width_m"]) / 2
    items = [(lot[0], lot[1], bool(lot[2]) if len(lot) > 2 else False) for lot in lots]
    spaces = [(g, big) for g, c, big in items if c == "parking_space"]
    tree = shapely.STRtree([g for g, _ in spaces]) if spaces else None
    w = float(spec["bay_w_m"])
    out: list[BaseGeometry] = [
        shapely.buffer(shapely.boundary(r), half, join_style="mitre")
        for g, big in spaces
        for r in regular_spaces(g, w, big)
    ]
    for g, c, _ in items:
        if c != "parking" or g.area < float(spec["min_area_m2"]):
            continue
        if tree is not None and len(tree.query(g, predicate="intersects")):
            continue  # bays mapped here
        out.extend(
            shapely.buffer(s, half, cap_style="flat") for s in procedural_bays(g, obstacles, spec)
        )
    return shapely.union_all(out) if out else shapely.Polygon()


def paint(
    rgb: npt.NDArray[np.uint8],
    lines: BaseGeometry,
    bounds: tuple[float, float, float, float],
    colour: Sequence[float] | npt.NDArray[np.float32],
    opacity: float,
    supersample: int = 3,
) -> npt.NDArray[np.uint8]:
    """``rgb`` (px, px, 3) with ``lines`` blended in at their pixel coverage
    (supersampled, so sub-pixel lines stay smooth)."""
    if lines.is_empty:
        return rgb
    px = rgb.shape[0]
    n = px * supersample
    x0, y0, x1, y1 = bounds
    transform = Affine((x1 - x0) / n, 0, x0, 0, -(y1 - y0) / n, y1)
    hit = rasterize([(lines, 1)], out_shape=(n, n), transform=transform, fill=0, dtype="uint8")
    cover = hit.reshape(px, supersample, px, supersample).mean(axis=(1, 3)) * opacity
    out = rgb.astype(np.float32)
    out = out * (1 - cover[..., None]) + np.asarray(colour, dtype=np.float32) * cover[..., None]
    painted: npt.NDArray[np.uint8] = np.clip(np.rint(out), 0, 255).astype(np.uint8)
    return painted
