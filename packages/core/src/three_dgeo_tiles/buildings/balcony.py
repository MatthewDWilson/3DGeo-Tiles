# SPDX-License-Identifier: AGPL-3.0-or-later
"""Balconies on the street front (ADR 0139; the look field of ADR 0115).

A look may give a ``balcony``: the share of its buildings that have balconies, and
their form. For a building the stage drew one for, this module makes the triangles:
a slab with a rail on three sides (``open``), or a closed box (``enclosed``), on the
upper storeys of the face the door sits on, centred on the window bays of the facade
fit (ADR 0078).

Drawing only: the triangles are added when the near tile is written. The building's
mesh, height, companion row and city model are unchanged. Pure functions.
"""

from __future__ import annotations

import math
from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings import walls as walls_mod

FloatArray = npt.NDArray[np.float64]

#: Changes when the geometry drawn for the same input changes (buildings fingerprint).
BALCONY_VERSION = "1"
#: At most this many extra triangles per building; above it, one slab and rail per storey.
MAX_TRIANGLES = 2000
#: A front with at most this many bays and upper storeys is a house: one balcony.
HOUSE_MAX_BAYS = 3
HOUSE_MAX_UPPER_STOREYS = 2
#: Open balconies (m): depth on houses and on blocks, rail height, slab and rail thickness.
OPEN_DEPTH_HOUSE_M = 0.9
OPEN_DEPTH_BLOCK_M = 1.2
OPEN_WIDTH_BAYS = 0.8
RAIL_M = 1.0
SLAB_M = 0.12
RAIL_THICK_M = 0.05
#: Enclosed balconies (m): depth, width (bays, and a cap), sill above the floor, and the
#: gap left below the next floor.
ENCLOSED_DEPTH_M = 0.7
ENCLOSED_WIDTH_BAYS = 1.0
ENCLOSED_MAX_WIDTH_M = 3.5
ENCLOSED_SILL_M = 0.3
ENCLOSED_HEAD_GAP_M = 0.1
#: The door's edge lies on a face when it is this close to the face's plane (m).
FRONT_TOL_M = 0.5
#: A continuous balcony stops this far short of each end of the face (m).
END_INSET_M = 0.3
#: Triangles of one open balcony (slab 10, rail 18) and of one enclosed (5 faces).
OPEN_TRIANGLES = 28
ENCLOSED_TRIANGLES = 10

FORMS = ("open", "enclosed")


def front_face(
    fit: walls_mod.WallFit, door_edge: tuple[float, float, float, float]
) -> walls_mod.WallFace | None:
    """The fitted face the door sits on: the one with bays whose plane passes within
    :data:`FRONT_TOL_M` of the door edge's middle, and whose span holds it; the nearest
    of several. None where no face qualifies."""
    mx, my = (door_edge[0] + door_edge[2]) / 2, (door_edge[1] + door_edge[3]) / 2
    best: tuple[float, int] | None = None
    for i, f in enumerate(fit.faces):
        if not f.bays:
            continue
        s = mx * f.along[0] + my * f.along[1]
        d = abs(mx * f.normal[0] + my * f.normal[1] - f.offset)
        if d > FRONT_TOL_M or not (f.lo - FRONT_TOL_M <= s <= f.hi + FRONT_TOL_M):
            continue
        if best is None or d < best[0]:
            best = (d, i)
    return None if best is None else fit.faces[best[1]]


def _prism(
    f: walls_mod.WallFace,
    s0: float,
    s1: float,
    d0: float,
    d1: float,
    z0: float,
    z1: float,
    sides: str,
) -> list[list[tuple[float, float, float]]]:
    """Triangles, wound outwards, of the chosen ``sides`` of a box on face ``f``: from
    ``s0`` to ``s1`` along the wall, ``d0`` to ``d1`` out from it, ``z0`` to ``z1``.
    ``sides`` holds letters of: o(uter), i(nner, against the wall), l(eft), r(ight),
    t(op), b(ottom)."""

    def p(s: float, d: float, z: float) -> tuple[float, float, float]:
        o = f.offset + d
        return (
            s * f.along[0] + o * f.normal[0],
            s * f.along[1] + o * f.normal[1],
            z,
        )

    quads = {
        "o": (p(s0, d1, z0), p(s1, d1, z0), p(s1, d1, z1), p(s0, d1, z1)),
        "i": (p(s0, d0, z0), p(s1, d0, z0), p(s1, d0, z1), p(s0, d0, z1)),
        "l": (p(s0, d0, z0), p(s0, d1, z0), p(s0, d1, z1), p(s0, d0, z1)),
        "r": (p(s1, d0, z0), p(s1, d1, z0), p(s1, d1, z1), p(s1, d0, z1)),
        "t": (p(s0, d0, z1), p(s1, d0, z1), p(s1, d1, z1), p(s0, d1, z1)),
        "b": (p(s0, d0, z0), p(s1, d0, z0), p(s1, d1, z0), p(s0, d1, z0)),
    }
    centre = np.array(p((s0 + s1) / 2, (d0 + d1) / 2, (z0 + z1) / 2))
    tris: list[list[tuple[float, float, float]]] = []
    for key in sides:
        a, b, c, d = quads[key]
        q = np.array([a, b, c, d])
        n = np.cross(q[1] - q[0], q[2] - q[0])
        if float(np.dot(n, q.mean(axis=0) - centre)) < 0:  # wind it outwards
            a, b, c, d = a, d, c, b
        tris.append([a, b, c])
        tris.append([a, c, d])
    return tris


def open_balcony(
    f: walls_mod.WallFace, s0: float, s1: float, floor: float, depth: float
) -> list[list[tuple[float, float, float]]]:
    """A slab at ``floor`` with a rail on its three free sides."""
    t = RAIL_THICK_M
    tris = _prism(f, s0, s1, 0.0, depth, floor - SLAB_M, floor, "olrtb")
    top = floor + RAIL_M
    tris += _prism(f, s0, s1, depth - t, depth, floor, top, "oit")  # front rail
    tris += _prism(f, s0, s0 + t, 0.0, depth - t, floor, top, "lrt")  # the two sides
    tris += _prism(f, s1 - t, s1, 0.0, depth - t, floor, top, "lrt")
    return tris


def enclosed_balcony(
    f: walls_mod.WallFace, s0: float, s1: float, floor: float, storey: float
) -> list[list[tuple[float, float, float]]]:
    """A closed box from a sill above ``floor`` to just below the next floor."""
    z0 = floor + ENCLOSED_SILL_M
    z1 = floor + storey - ENCLOSED_HEAD_GAP_M
    return _prism(f, s0, s1, 0.0, ENCLOSED_DEPTH_M, z0, z1, "olrtb")


def _plan(f: walls_mod.WallFace, s0: float, s1: float, depth: float) -> BaseGeometry:
    """The balcony's outline on the ground, from just clear of the wall outwards."""
    pts = []
    for s, d in ((s0, 0.05), (s1, 0.05), (s1, depth), (s0, depth)):
        o = f.offset + d
        pts.append((s * f.along[0] + o * f.normal[0], s * f.along[1] + o * f.normal[1]))
    return shapely.Polygon(pts)


def balcony_triangles(
    walls: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    door_edge: tuple[float, float, float, float] | None,
    spec: Mapping[str, Any],
    *,
    keep_clear: BaseGeometry | None = None,
    cfg: Mapping[str, Any] = walls_mod.DEFAULTS,
) -> tuple[FloatArray, dict[str, Any]]:
    """The balconies of one building as ``(k, 3, 3)`` triangles in the coordinates of
    its wall triangles ``walls``, and counts for the QA.

    ``base``, ``bay_m`` and ``storey_m`` are those of the facade fit, so balconies sit
    on its window bays and floors. ``door_edge`` gives the street front; without one,
    or where it lies on no fitted face, nothing is drawn. ``keep_clear`` (other
    footprints, say) removes any balcony whose outline would touch it.
    """
    form = str(spec.get("form", "open"))
    stats: dict[str, Any] = {
        "form": form,
        "balconies": 0,
        "continuous": 0,
        "dropped": 0,
        "triangles": 0,
        "why_none": None,
    }
    empty = np.zeros((0, 3, 3))
    if form not in FORMS:
        raise ValueError(f"unknown balcony form {form!r}")
    if door_edge is None:
        return empty, {**stats, "why_none": "no door edge"}
    fit = walls_mod.fitted_wall_spans(walls, base, bay_m, storey_m, cfg=cfg) if len(walls) else None
    if fit is None:
        return empty, {**stats, "why_none": "no wall"}
    face = front_face(fit, door_edge)
    if face is None:
        return empty, {**stats, "why_none": "no front face"}
    storey = fit.eaves_m / fit.storeys
    # Upper floors whose balcony fits under the top of this face.
    need = RAIL_M if form == "open" else storey - ENCLOSED_HEAD_GAP_M
    floors = [
        base + k * storey
        for k in range(1, fit.storeys)
        if base + k * storey + need <= face.top + 1e-6
    ]
    if not floors:
        return empty, {**stats, "why_none": "one storey"}
    bay = face.length / face.bays
    house = face.bays <= HOUSE_MAX_BAYS and len(floors) <= HOUSE_MAX_UPPER_STOREYS
    if form == "open":
        width = OPEN_WIDTH_BAYS * bay
        depth = OPEN_DEPTH_HOUSE_M if house else OPEN_DEPTH_BLOCK_M
        each = OPEN_TRIANGLES
    else:
        width = min(ENCLOSED_WIDTH_BAYS * bay, ENCLOSED_MAX_WIDTH_M, bay)
        depth = ENCLOSED_DEPTH_M
        each = ENCLOSED_TRIANGLES
    if house:  # one, over the door
        ds = (door_edge[0] + door_edge[2]) / 2 * face.along[0] + (
            door_edge[1] + door_edge[3]
        ) / 2 * face.along[1]
        k = min(face.bays - 1, max(0, math.floor((ds - face.lo) / bay)))
        spots = [(floors[0], face.lo + (k + 0.5) * bay)]
    else:
        spots = [(z, face.lo + (k + 0.5) * bay) for z in floors for k in range(face.bays)]

    def clear(s0: float, s1: float) -> bool:
        return (
            keep_clear is None
            or keep_clear.is_empty
            or not _plan(face, s0, s1, depth).intersects(keep_clear)
        )

    tris: list[list[tuple[float, float, float]]] = []
    if len(spots) * each > MAX_TRIANGLES:  # one slab (or box) per storey across the face
        s0, s1 = face.lo + END_INSET_M, face.hi - END_INSET_M
        if s1 - s0 < bay / 2 or not clear(s0, s1):
            return empty, {**stats, "dropped": len(floors), "why_none": "not clear"}
        for z in floors[: MAX_TRIANGLES // each]:
            tris += (
                open_balcony(face, s0, s1, z, depth)
                if form == "open"
                else enclosed_balcony(face, s0, s1, z, storey)
            )
            stats["continuous"] += 1
    else:
        for z, mid in spots:
            s0, s1 = mid - width / 2, mid + width / 2
            if not clear(s0, s1):
                stats["dropped"] += 1
                continue
            tris += (
                open_balcony(face, s0, s1, z, depth)
                if form == "open"
                else enclosed_balcony(face, s0, s1, z, storey)
            )
            stats["balconies"] += 1
    stats["triangles"] = len(tris)
    if not tris:
        stats["why_none"] = "not clear"
        return empty, stats
    return np.asarray(tris, dtype=float).reshape(-1, 3, 3), stats
