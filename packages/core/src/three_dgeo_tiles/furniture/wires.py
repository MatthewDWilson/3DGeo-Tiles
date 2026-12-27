# SPDX-License-Identifier: AGPL-3.0-or-later
"""Overhead wires between mapped poles (workstream H, ADR 0123).

A mapped power line is drawn only where its vertices are mapped poles that the
furniture layer has placed: each stretch between two such poles is a *span*. A span's
conductors hang from the insulators of the pole model, sag as a parabola and are
written as thin three-sided tubes, merged per tile. Stretches whose ends are not placed
poles (towers, unmapped supports, underground cable) are left out.

Everything here is a pure function of its arguments; the stage supplies the ground
heights and writes the tiles.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

#: Version of the wire rule and mesh. It enters the furniture fingerprint only where a
#: style sets ``furniture.wires``.
WIRES_VERSION = "1"
#: The mapped classes drawn when the style names none.
DEFAULT_CLASSES = ("minor_line",)
#: A line vertex is a pole when a placed pole stands within this distance of it.
SNAP_M = 1.5
#: The pole model's insulators: their height, and their places along the cross-arm.
ATTACH_M = 8.56
ARM_M = (-1.0, 0.0, 1.0)
#: Sides of a wire's cross-section.
SIDES = 3


@dataclass(frozen=True)
class Span:
    """The wires between two placed poles: ``a`` and ``b`` index the pole list."""

    feature_id: str
    cls: str  # the mapped class: minor_line or power_line
    source_record_id: str
    a: int
    b: int
    length_m: float


def spans(
    records: Sequence[Mapping[str, Any]],
    spec: Mapping[str, Any],
    poles: Sequence[tuple[float, float]],
    within: BaseGeometry,
) -> list[Span]:
    """The spans of the mapped lines of ``spec["classes"]``: each stretch between two
    consecutive line vertices that are both placed ``poles``, no longer than
    ``max_span_m`` and with its middle inside ``within``. Two lines over the same pair
    of poles give one span (the first record by id). Sorted by feature id."""
    if not poles:
        return []
    classes = set(spec.get("classes", DEFAULT_CLASSES))
    longest = float(spec.get("max_span_m", 120.0))
    points = shapely.points(np.asarray(poles, dtype=np.float64))
    tree = shapely.STRtree(points)
    seen: set[tuple[int, int]] = set()
    out: list[Span] = []
    for rec in sorted(records, key=lambda r: str(r.get("id"))):
        geom = rec.get("geometry")
        if rec.get("class") not in classes or geom is None:
            continue
        for line in getattr(geom, "geoms", [geom]):
            if line.geom_type != "LineString":
                continue
            xy = np.asarray(line.coords, dtype=np.float64)[:, :2]
            vertices = shapely.points(xy)
            near = tree.nearest(vertices)
            at = [
                int(j) if shapely.distance(v, points[j]) <= SNAP_M else -1
                for v, j in zip(vertices, near, strict=True)
            ]
            for k in range(len(at) - 1):
                a, b = at[k], at[k + 1]
                if a < 0 or b < 0 or a == b or (min(a, b), max(a, b)) in seen:
                    continue
                (ax, ay), (bx, by) = poles[a], poles[b]
                length = math.hypot(bx - ax, by - ay)
                middle = shapely.Point((ax + bx) / 2, (ay + by) / 2)
                if length > longest or not within.contains(middle):
                    continue
                seen.add((min(a, b), max(a, b)))
                out.append(
                    Span(
                        f"furniture:overture:{rec['id']}:{k}",
                        str(rec["class"]),
                        str(rec["id"]),
                        a,
                        b,
                        length,
                    )
                )
    return sorted(out, key=lambda s: s.feature_id)


def pole_tangents(
    span_list: Sequence[Span], poles: Sequence[tuple[float, float]]
) -> dict[int, tuple[float, float]]:
    """For each pole that carries wires, the unit direction (east, north) the line runs
    in at that pole: the mean of its spans' directions, each turned to agree with the
    first. The pole's cross-arm stands across it."""
    sums: dict[int, list[float]] = {}
    for s in span_list:
        (ax, ay), (bx, by) = poles[s.a], poles[s.b]
        dx, dy = (bx - ax) / s.length_m, (by - ay) / s.length_m
        for i in (s.a, s.b):
            t = sums.setdefault(i, [0.0, 0.0])
            sign = -1.0 if t[0] * dx + t[1] * dy < 0 else 1.0
            t[0] += sign * dx
            t[1] += sign * dy
    out: dict[int, tuple[float, float]] = {}
    for i, (tx, ty) in sums.items():
        n = math.hypot(tx, ty)
        out[i] = (tx / n, ty / n) if n > 1e-9 else (1.0, 0.0)
    return out


def centrelines(
    span: Span,
    poles: Sequence[tuple[float, float]],
    ground: Sequence[float],
    tangents: Mapping[int, tuple[float, float]],
    spec: Mapping[str, Any],
) -> list[npt.NDArray[np.float64]]:
    """The span's conductors as polylines (east, north, height), one for each insulator
    of the pole model. Each runs between the same insulator on the two poles and hangs
    ``sag`` times its length below the straight line at its middle."""
    segments = int(spec.get("segments", 8))
    sag = float(spec.get("sag", 0.025))
    (ax, ay), (bx, by) = poles[span.a], poles[span.b]
    dx, dy = (bx - ax) / span.length_m, (by - ay) / span.length_m
    ends = []
    for i in (span.a, span.b):
        tx, ty = tangents[i]
        if tx * dx + ty * dy < 0:  # the same side of the line at both ends
            tx, ty = -tx, -ty
        ends.append((ty, -tx))  # the cross-arm, to the right of the direction
    t = np.linspace(0.0, 1.0, segments + 1)
    out = []
    for arm in ARM_M:
        p0 = np.array([ax + arm * ends[0][0], ay + arm * ends[0][1], ground[span.a] + ATTACH_M])
        p1 = np.array([bx + arm * ends[1][0], by + arm * ends[1][1], ground[span.b] + ATTACH_M])
        line = p0 + np.outer(t, p1 - p0)
        line[:, 2] -= 4.0 * sag * float(np.linalg.norm(p1 - p0)) * t * (1.0 - t)
        out.append(line)
    return out


def tubes(
    lines: Sequence[npt.NDArray[np.float64]], width_m: float
) -> tuple[npt.NDArray[np.float32], npt.NDArray[np.float32], npt.NDArray[np.uint32]]:
    """Polylines (glTF axes, +y up) as tubes ``width_m`` across with :data:`SIDES`
    sides: positions, normals and triangle indices. Each point of a line has one ring
    of vertices, shared by the pieces either side of it, with normals pointing away
    from the wire (a span is a few kilobytes less than with flat sides, and a wire this
    thin shows no difference). Triangles are wound counter-clockwise seen from outside.
    The ends are open."""
    r = width_m / 2.0
    up = np.array([0.0, 1.0, 0.0])
    pos: list[npt.NDArray[np.float64]] = []
    nrm: list[npt.NDArray[np.float64]] = []
    idx: list[int] = []
    n = 0
    for line in lines:
        d = np.gradient(line, axis=0)
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        side = np.cross(d, up)
        side /= np.linalg.norm(side, axis=1, keepdims=True)
        top = np.cross(side, d)
        # ring vertex j of point k is at n + k * SIDES + j
        radial = np.stack(
            [
                math.cos(a) * side + math.sin(a) * top
                for a in (math.pi / 2 + 2 * math.pi * j / SIDES for j in range(SIDES))
            ],
            axis=1,
        )
        pos.append((line[:, None, :] + r * radial).reshape(-1, 3))
        nrm.append(radial.reshape(-1, 3))
        for k in range(len(line) - 1):
            for j in range(SIDES):
                a0, a1 = n + k * SIDES + j, n + k * SIDES + (j + 1) % SIDES
                b0, b1 = a0 + SIDES, a1 + SIDES
                # the ring runs clockwise seen along the wire's direction
                idx += [a0, b1, a1, a0, b0, b1]
        n += len(line) * SIDES
    if not pos:
        return (
            np.zeros((0, 3), dtype=np.float32),
            np.zeros((0, 3), dtype=np.float32),
            np.zeros(0, dtype=np.uint32),
        )
    return (
        np.concatenate(pos).astype(np.float32),
        np.concatenate(nrm).astype(np.float32),
        np.asarray(idx, dtype=np.uint32),
    )
