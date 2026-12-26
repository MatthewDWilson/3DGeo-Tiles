# SPDX-License-Identifier: AGPL-3.0-or-later
"""Kerbs along paved carriageways (ADR 0112). Opt-in: the style's ``road.kerb``.

A kerb is a narrow raised strip just inside the edge of a carriageway: a top
``height_m`` above the road surface and a face on each side. It follows the outer edge
of the kerbed roads taken together, so there is none across a junction between them,
and it is left open where another road surface (a driveway, a footpath, a side road
without kerbs) meets the edge.

Raised footpaths (the style's ``road.footpath``) lift mapped footpath surfaces by
``raise_m``, to the height of a kerb top, with a face around their outer edge.

Pure functions; the stage calls :func:`kerb_bands` and :func:`raised_edges` once, and
:func:`kerb_mesh` and :func:`edge_faces` per piece.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from scipy.spatial import cKDTree
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.surfaces import polygonal, polygons_of, surface_height_at
from three_dgeo_tiles.transport.rail import on_surface

KERB_VERSION = "1"
FOOTPATH_VERSION = "2"
#: Side faces follow the edge to this tolerance (fewer, longer faces).
EDGE_TOLERANCE_M = 0.03
#: A kerb face goes this far below the road surface, so no gap shows on a slope.
SINK_M = 0.1

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]


def kerb_bands(
    surfaces: Sequence[tuple[str, BaseGeometry]],
    kerbed: Iterable[str],
    spec: Mapping[str, Any],
    within: BaseGeometry,
) -> dict[str, BaseGeometry]:
    """The kerb strip of each kerbed road surface: ``{key: polygons}``.

    ``surfaces`` are the at-grade road surfaces ``(key, polygon)``, non-overlapping;
    ``kerbed`` names those that get a kerb. The strip is ``width_m`` wide along the
    outer edge of the kerbed surfaces' union. It is cut back ``gap_m`` either side of
    every other surface that touches the edge, and where the edge is only the cut of
    ``within`` (the road goes on outside). Pieces shorter than ``min_length_m`` are
    dropped."""
    names = set(kerbed)
    width = float(spec["width_m"])
    gap = float(spec["gap_m"])
    mine = [g for k, g in surfaces if k in names]
    if not mine:
        return {}
    carriage = shapely.union_all(mine)
    band = shapely.difference(carriage, shapely.buffer(carriage, -width, join_style="mitre"))
    others = [g for k, g in surfaces if k not in names and g.intersects(carriage.buffer(gap))]
    openings: list[BaseGeometry] = [shapely.buffer(g, gap) for g in others]
    openings.append(shapely.buffer(within.boundary, 2 * width))
    band = shapely.difference(band, shapely.union_all(openings))
    min_area = width * float(spec.get("min_length_m", 1.0))
    band = polygonal(band, min_area=min_area)
    if band.is_empty:
        return {}
    out: dict[str, BaseGeometry] = {}
    for key, g in surfaces:
        if key not in names or not g.intersects(band):
            continue
        part = polygonal(shapely.intersection(band, g), min_area=min_area)
        if not part.is_empty:
            out[key] = part
    return out


def kerb_mesh(
    band: BaseGeometry,
    xyz: FloatArray,
    tris: IndexArray,
    height_m: float,
    segment_m: float = 5.0,
) -> tuple[FloatArray, IndexArray]:
    """The kerb over ``band``, standing on the draped road surface (``xyz``, ``tris``):
    a top ``height_m`` above it, and a face around every edge down to :data:`SINK_M`
    below the surface. Faces have their own vertices, so the edges stay sharp. Parts of
    ``band`` off the surface are left out."""
    empty = (np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64))
    if band.is_empty or not len(tris):
        return empty
    band = shapely.segmentize(band, segment_m)
    top_xyz, top_tris = on_surface(band, xyz, tris, height_m, segment_m)
    if not len(top_tris):
        return empty
    verts: list[FloatArray] = [np.asarray(top_xyz, dtype=np.float64)]
    faces: list[IndexArray] = [np.asarray(top_tris, dtype=np.int64)]
    n = len(top_xyz)
    for poly in polygons_of(band):
        poly = shapely.geometry.polygon.orient(poly)  # outside is on the right
        for ring in (poly.exterior, *poly.interiors):
            xy = np.asarray(ring.coords, dtype=np.float64)[:, :2]
            z = surface_height_at(xyz, tris, xy[:, 0], xy[:, 1])
            for a in range(len(xy) - 1):
                b = a + 1
                if not (np.isfinite(z[a]) and np.isfinite(z[b])):
                    continue
                quad = np.array(
                    [
                        [xy[a, 0], xy[a, 1], z[a] - SINK_M],
                        [xy[b, 0], xy[b, 1], z[b] - SINK_M],
                        [xy[b, 0], xy[b, 1], z[b] + height_m],
                        [xy[a, 0], xy[a, 1], z[a] + height_m],
                    ]
                )
                verts.append(quad)
                faces.append(np.array([[n, n + 1, n + 2], [n, n + 2, n + 3]], dtype=np.int64))
                n += 4
    return np.concatenate(verts), np.concatenate(faces)


def raised_edges(
    surfaces: Sequence[tuple[str, BaseGeometry]],
    raised: Iterable[str],
    within: BaseGeometry,
) -> dict[str, BaseGeometry]:
    """Where each raised surface needs a side face: ``{key: lines}``.

    The lines are the outer edge of the raised surfaces taken together, so two raised
    footpaths that join have no wall between them. The cut of ``within`` gets none."""
    names = set(raised)
    mine = [g for k, g in surfaces if k in names]
    if not mine:
        return {}
    edge = shapely.union_all(mine).boundary
    edge = shapely.difference(edge, shapely.buffer(within.boundary, 0.05))
    out: dict[str, BaseGeometry] = {}
    for key, g in surfaces:
        if key not in names:
            continue
        part = shapely.intersection(edge, shapely.buffer(g, 1e-6))
        lines = [ln for ln in shapely.get_parts(part) if ln.geom_type == "LineString" and ln.length]
        if lines:
            out[key] = shapely.MultiLineString(lines)
    return out


def edge_faces(
    edges: BaseGeometry,
    piece: BaseGeometry,
    xyz: FloatArray,
    tris: IndexArray,
    depth_m: float,
    segment_m: float = 5.0,
) -> tuple[FloatArray, IndexArray]:
    """Vertical faces along ``edges`` of ``piece``, from its (already raised) surface
    (``xyz``, ``tris``) down ``depth_m``, facing away from the piece."""
    if edges.is_empty or not len(tris):
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    tree = cKDTree(xyz[:, :2])
    shapely.prepare(piece)
    verts: list[FloatArray] = []
    faces: list[IndexArray] = []
    n = 0
    # Rounded corners come as many short segments; a face does not need them.
    edges = shapely.line_merge(edges) if edges.geom_type == "MultiLineString" else edges
    edges = shapely.simplify(edges, EDGE_TOLERANCE_M)
    for line in shapely.get_parts(shapely.segmentize(edges, segment_m)):
        if line.geom_type != "LineString":
            continue
        xy = np.asarray(line.coords, dtype=np.float64)[:, :2]
        if len(xy) < 2:
            continue
        z = surface_height_at(xyz, tris, xy[:, 0], xy[:, 1])
        bad = ~np.isfinite(z)
        if bad.any():  # a point just off the mesh edge: the nearest vertex's height
            z[bad] = xyz[tree.query(xy[bad])[1], 2]
        for a in range(len(xy) - 1):
            p, q = xy[a], xy[a + 1]
            d = q - p
            length = float(np.hypot(d[0], d[1]))
            if length < 1e-6:
                continue
            left = np.array([-d[1], d[0]]) / length
            mid = (p + q) / 2
            # the piece must lie on the left, so the face (normal to the right) looks out
            if not piece.contains(shapely.Point(mid + left * 0.02)):
                if not piece.contains(shapely.Point(mid - left * 0.02)):
                    continue
                p, q = q, p
                za, zb = z[a + 1], z[a]
            else:
                za, zb = z[a], z[a + 1]
            verts.append(
                np.array(
                    [
                        [p[0], p[1], za - depth_m],
                        [q[0], q[1], zb - depth_m],
                        [q[0], q[1], zb],
                        [p[0], p[1], za],
                    ]
                )
            )
            faces.append(np.array([[n, n + 1, n + 2], [n, n + 2, n + 3]], dtype=np.int64))
            n += 4
    if not verts:
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    return np.concatenate(verts), np.concatenate(faces)
