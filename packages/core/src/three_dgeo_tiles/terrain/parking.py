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
- **Bays on a curve** (hub #32): mapped bays in a curved row are wedges, and their
  rectangles overlap at the inner end; angled (echelon) bays are parallelograms, whose
  rectangles overlap too. Where a bay's rectangle overlaps a neighbour's by more than
  a sliver (``OVERLAP_MIN_M``), it is replaced by :func:`inner_anchored`: straight
  sides along the mapped bay's own axis, as wide as its narrowest slice and clipped
  to the mapped polygon. A wedge on a curve becomes a rectangle on its inner end, so
  bays join on the inner curve and leave triangular gaps on the outer side (the
  owner's rule); a parallelogram stays itself. Bays that overlap nothing keep their
  rectangles, so straight rows are unchanged. The outlines are merged, so a shared
  edge is drawn once.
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


#: Two bay rectangles overlap visibly when their overlap is thicker than this (m;
#: 2 x area / perimeter). Thinner overlaps are slivers of a few mm between parallel
#: bays, from slightly irregular mapped quadrilaterals, invisible in the texture.
OVERLAP_MIN_M = 0.02


def _overlaps(r: BaseGeometry, other: BaseGeometry) -> bool:
    """Two bay rectangles overlap by more than a sliver (``OVERLAP_MIN_M``)."""
    x = shapely.intersection(r, other)
    if x.is_empty or x.area <= 0:
        return False
    return 2.0 * float(x.area) / float(x.length) > OVERLAP_MIN_M


def _quad_sides(space: BaseGeometry) -> tuple[npt.NDArray[np.float64], ...] | None:
    """For a mapped quadrilateral, its two longer opposite sides as (start, end) points
    ``(a0, a1, b0, b1)``, both running the same way; None for other shapes."""
    ring = shapely.simplify(space, 0.05).exterior
    xy = np.asarray(ring.coords, dtype=np.float64)[:-1] if ring is not None else np.empty((0, 2))
    if len(xy) != 4:
        return None
    n = [float(np.hypot(*(xy[(k + 1) % 4] - xy[k]))) for k in range(4)]
    i = 0 if n[0] + n[2] >= n[1] + n[3] else 1
    return xy[i], xy[i + 1], xy[(i + 3) % 4], xy[(i + 2) % 4]


def _bay_axis(space: BaseGeometry, rect: BaseGeometry) -> npt.NDArray[np.float64]:
    """Unit direction of a bay's depth: for a mapped quadrilateral, the mean direction
    of its two longer opposite sides (a wedge's bisector, a parallelogram's sides);
    otherwise the long side of its rectangle."""
    sides = _quad_sides(space)
    if sides is not None:
        a0, a1, b0, b1 = sides
        u = (a1 - a0) / np.hypot(*(a1 - a0)) + (b1 - b0) / np.hypot(*(b1 - b0))
        if np.hypot(*u) > 1e-9:
            return np.asarray(u / np.hypot(*u), dtype=np.float64)
    p = np.asarray(rect.exterior.coords)[:4]
    e1, e2 = p[1] - p[0], p[3] - p[0]
    if np.hypot(*e1) < np.hypot(*e2):
        e1 = e2
    return np.asarray(e1 / np.hypot(*e1), dtype=np.float64)


def _narrowest(
    space: BaseGeometry, u: npt.NDArray[np.float64], v: npt.NDArray[np.float64]
) -> tuple[float, float] | None:
    """Width across ``u`` and centre (along ``v``) where ``space`` is narrowest: between
    the side lines of a quadrilateral (exact for wedges and parallelograms), else from
    slices of the polygon."""
    xy = np.asarray(space.exterior.coords)
    su = xy @ u
    u0, u1 = float(su.min()), float(su.max())
    sides = _quad_sides(space)
    if sides is not None:
        a0, a1, b0, b1 = sides

        def v_at(p0: npt.NDArray[np.float64], p1: npt.NDArray[np.float64], uu: float) -> float:
            d = p1 - p0
            k = (uu - float(p0 @ u)) / float(d @ u)
            return float((p0 + d * k) @ v)

        ends = [
            (abs(v_at(a0, a1, uu) - v_at(b0, b1, uu)), (v_at(a0, a1, uu) + v_at(b0, b1, uu)) / 2)
            for uu in (u0, u1)
        ]
        return min(ends)
    sv = xy @ v
    v0, v1 = float(sv.min()), float(sv.max())
    best = None
    for t in np.linspace(0.02, 0.98, 49):
        c = u * (u0 + (u1 - u0) * t)
        s = shapely.intersection(
            space, shapely.LineString([c + v * (v0 - 1.0), c + v * (v1 + 1.0)])
        )
        if s.is_empty or s.length <= 0:
            continue
        if best is None or s.length < best[0] - 1e-9:
            best = (float(s.length), float(np.asarray(s.centroid.coords[0]) @ v))
    return best


def inner_anchored(space: BaseGeometry, rect: BaseGeometry) -> BaseGeometry:
    """A bay inside the mapped polygon ``space`` with straight sides along its depth
    axis (:func:`_bay_axis`), as wide as ``space`` is at its narrowest across that axis
    (the inner end of a wedge) and centred there. A parallelogram (angled bays) comes
    out as itself; a wedge on a curve, as a rectangle on its inner end."""
    u = _bay_axis(space, rect)
    v = np.array([-u[1], u[0]])
    best = _narrowest(space, u, v)
    if best is None or best[0] <= 0:
        return rect
    w, mid = best
    su = np.asarray(space.exterior.coords) @ u
    lo, hi = u * (float(su.min()) - 1.0), u * (float(su.max()) + 1.0)
    a0, a1 = v * (mid - w / 2), v * (mid + w / 2)
    strip = shapely.Polygon([lo + a0, hi + a0, hi + a1, lo + a1])
    out = shapely.intersection(space, strip)
    if out.geom_type == "MultiPolygon":
        out = max(out.geoms, key=lambda g: g.area)
    return out if out.geom_type == "Polygon" and out.area > 0 else rect


def mapped_bays(spaces: Sequence[tuple[BaseGeometry, bool]], bay_w_m: float) -> list[BaseGeometry]:
    """Bay outlines for the mapped spaces: :func:`regular_spaces`, except that a
    one-bay space whose rectangle overlaps a neighbour's (a curved row, or angled bays)
    is :func:`inner_anchored`."""
    per = [(g, regular_spaces(g, bay_w_m, big)) for g, big in spaces]
    flat = [r for _, rs in per for r in rs]
    if len(flat) < 2:
        return flat
    tree = shapely.STRtree(flat)
    out: list[BaseGeometry] = []
    k = 0
    for g, rs in per:
        for r in rs:
            hits = [int(j) for j in tree.query(r, predicate="intersects") if int(j) != k]
            overl = any(_overlaps(r, flat[j]) for j in hits)
            out.append(inner_anchored(g, r) if overl and len(rs) == 1 else r)
            k += 1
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
        for r in mapped_bays(spaces, w)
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
