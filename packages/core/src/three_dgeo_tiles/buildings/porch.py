# SPDX-License-Identifier: AGPL-3.0-or-later
"""Porches, verandas, canopies and arcades at the door (ADR 0143).

A look's ``porch`` is drawn on the wall face the door sits on, at the ground storey:
a roof slab that stands out from the wall, on posts or piers unless it is a canopy.
Drawing only, as parapets (ADR 0137) and balconies (ADR 0139) are: the mesh, the
companion table and the city model are unchanged.

Pure functions of the wall triangles, the facade fit and the look's numbers.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import walls as walls_mod

#: Bump when the drawing changes, so the buildings fingerprint moves (ADR 0143).
PORCH_VERSION = "5"  # 5: at most 0.9 m over the door, posts in an even row clear of it

#: The kinds that are drawn. ``recessed`` needs a cut into the wall and ``stoop`` a
#: raised door; neither is drawn.
KINDS = ("canopy", "porch", "veranda", "arcade")
#: The depth of a kind whose look gives none (m); the gallery's values.
DEPTH_M = {"canopy": 2.4, "porch": 1.5, "veranda": 1.8, "arcade": 3.0}
#: The share of the face's length for a kind whose look gives none.
WIDTH_SHARE = {"canopy": 0.0, "porch": 0.0, "veranda": 1.0, "arcade": 1.0}
#: The deepest of each kind (m): a canopy over a hotel drive and a deep arcade are real.
MAX_DEPTH_M = {"canopy": 6.0, "porch": 4.0, "veranda": 4.0, "arcade": 6.0}
#: The least width: a door and 0.6 m to each side (m).
MIN_WIDTH_M = 2.2
#: The widest of each kind (m), whatever share the look asks for: a canopy or porch
#: covers the entrance area, a veranda a house front, and only an arcade runs the whole
#: face (the owner's direction on hub #65, 28 December 2026).
MAX_WIDTH_M = {"canopy": 4.5, "porch": 4.5, "veranda": 12.0, "arcade": float("inf")}
#: A canopy or porch also covers at most this share of its face.
MAX_ENTRANCE_SHARE = 0.6
#: The kinds held to the entrance area.
ENTRANCE_KINDS = ("canopy", "porch")
#: A canopy or porch sits this far above the door's head (m) where the ground storey is
#: taller, so that it shelters the door and does not hang at the first floor.
OVER_DOOR_M = 0.9
#: The door's height and width where the style draws none (m).
DOOR_HEIGHT_M = 2.1
DOOR_WIDTH_M = 1.0
#: No post stands within this of the door's side (m), so the way in is clear.
POST_CLEAR_M = 0.3
#: Where a neighbour is in the way: the shares of the asked width and depth tried in
#: turn (each width at full depth first), and the least depth drawn (m).
FIT_WIDTHS = (1.0, 0.5, 0.0)
FIT_DEPTHS = (1.0, 0.6, 0.35)
MIN_DEPTH_M = 0.8
SLAB_M = 0.14
#: How far the slab sits below the first floor (m), and the least clear height under it.
HEAD_GAP_M = 0.15
MIN_CLEAR_M = 2.0
#: The slab oversails its posts by this at each end (m).
OVERSAIL_M = 0.1
POST_M = 0.12
PIER_M = 0.4
#: Posts stand about this far apart (m), and never more than this many.
POST_SPACING_M = 3.2
MAX_POSTS = 16

#: The parts of a porch, as the codes in the second array of :func:`porch_triangles`.
SLAB, POST = 0, 1

FloatArray = npt.NDArray[np.float64]


def porch_triangles(
    walls: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    door_edge: tuple[float, float, float, float] | None,
    spec: Mapping[str, Any],
    *,
    keep_clear: BaseGeometry | None = None,
    door_height_m: float | None = None,
    door_width_m: float | None = None,
    cfg: Mapping[str, Any],
) -> tuple[FloatArray, npt.NDArray[np.uint8], dict[str, Any]]:
    """Triangles (k, 3, 3), wound outwards, of the porch that ``spec`` (``kind``, and
    optionally ``depth_m`` and ``width_share``) asks for on a building given by its wall
    triangles ``walls``; the part of each triangle (:data:`SLAB` or :data:`POST`); and
    counts for the QA.

    ``base``, ``bay_m`` and ``storey_m`` are those of the facade fit. ``door_edge``
    gives the face and the place along it; without one nothing is drawn. ``keep_clear``
    (other footprints, say) makes a porch whose outline would touch it narrower, then
    shallower, and removes it only if the smallest still touches. ``door_height_m`` is
    the drawn door's height (:data:`DOOR_HEIGHT_M` without one): a canopy or porch sits
    :data:`OVER_DOOR_M` above it, and never above the ground storey's head.
    ``door_width_m`` is its width: no post stands in front of the door or within
    :data:`POST_CLEAR_M` of its sides.
    """
    kind = str(spec.get("kind"))
    stats: dict[str, Any] = {
        "kind": kind,
        "width_m": 0.0,
        "depth_m": 0.0,
        "posts": 0,
        "triangles": 0,
        "why_none": None,
    }
    empty = np.zeros((0, 3, 3)), np.zeros(0, dtype=np.uint8)

    def none(why: str) -> tuple[FloatArray, npt.NDArray[np.uint8], dict[str, Any]]:
        return *empty, {**stats, "why_none": why}

    if kind not in KINDS:
        return none("kind not drawn")
    if door_edge is None:
        return none("no door edge")
    fit = walls_mod.fitted_wall_spans(walls, base, bay_m, storey_m, cfg=cfg) if len(walls) else None
    if fit is None:
        return none("no wall")
    face = balcony_mod.front_face(fit, door_edge)
    if face is None:
        return none("no front face")
    storey = fit.eaves_m / fit.storeys
    top = min(base + storey, face.top) - HEAD_GAP_M
    if kind in ENTRANCE_KINDS:
        door_h = DOOR_HEIGHT_M if door_height_m is None else float(door_height_m)
        top = min(top, base + door_h + OVER_DOOR_M + SLAB_M)
    if top - SLAB_M - base < MIN_CLEAR_M:
        return none("too low")
    depth = min(float(spec.get("depth_m", DEPTH_M[kind])), MAX_DEPTH_M[kind])
    share = float(spec.get("width_share", WIDTH_SHARE[kind]))
    if kind in ENTRANCE_KINDS:
        share = min(share, MAX_ENTRANCE_SHARE)
    asked = min(face.length * share, MAX_WIDTH_M[kind])
    width = min(max(asked, MIN_WIDTH_M), face.length)
    if depth <= 0 or width < MIN_WIDTH_M - 1e-9:
        return none("too narrow")
    # Centred on the door, moved along to stay on the face.
    ds = (door_edge[0] + door_edge[2]) / 2 * face.along[0] + (
        door_edge[1] + door_edge[3]
    ) / 2 * face.along[1]
    # The asked size first; where a neighbour is in the way, a narrower porch over the
    # door, then a shallower one. The first that is clear is drawn.
    blocked = keep_clear is not None and not keep_clear.is_empty
    sizes = [
        (w, d)
        for d in dict.fromkeys(max(depth * f, min(depth, MIN_DEPTH_M)) for f in FIT_DEPTHS)
        for w in dict.fromkeys(max(width * f, MIN_WIDTH_M) for f in FIT_WIDTHS)
    ]
    for width, depth in sizes:
        s0 = min(max(ds - width / 2, face.lo), face.hi - width)
        s1 = s0 + width
        if not blocked or not balcony_mod._plan(face, s0, s1, depth).intersects(keep_clear):
            break
    else:
        return none("not clear")
    stats["fitted"] = (width, depth) != sizes[0]

    tris = balcony_mod._prism(face, s0, s1, 0.0, depth, top - SLAB_M, top, "olrtb")
    parts = [SLAB] * len(tris)
    posts = 0
    if kind != "canopy":
        thick = PIER_M if kind == "arcade" else POST_M
        a, b = s0 + OVERSAIL_M, s1 - OVERSAIL_M - thick
        count = min(MAX_POSTS, max(2, round((b - a) / POST_SPACING_M) + 1))
        # Posts keep clear of the door. First choice: an even row, with one post more or
        # fewer, that leaves the door between two posts. Failing that, a post that would
        # stand in the way moves to the nearer side, and two that then meet become one.
        half = (DOOR_WIDTH_M if door_width_m is None else float(door_width_m)) / 2 + POST_CLEAR_M
        d0, d1 = ds - half - thick, ds + half
        for n in (count, count + 1, count - 1, count + 2, count - 2):
            if 2 <= n <= MAX_POSTS and not any(
                d0 < a + (b - a) * k / (n - 1) < d1 for k in range(n)
            ):
                count = n
                break
        places: list[float] = []
        for k in range(count):
            s = a + (b - a) * k / (count - 1)
            if d0 < s < d1:
                s = d0 if s - d0 <= d1 - s else d1
                s = min(max(s, a), b)
                if d0 < s < d1:  # no room on that side
                    continue
            if not places or s - places[-1] > thick:
                places.append(s)
        posts = len(places)
        for s in places:
            post = balcony_mod._prism(
                face, s, s + thick, depth - OVERSAIL_M - thick, depth - OVERSAIL_M,
                base, top - SLAB_M, "oilr",
            )  # fmt: skip
            tris += post
            parts += [POST] * len(post)
    stats.update(width_m=round(width, 3), depth_m=round(depth, 3), posts=posts, triangles=len(tris))
    return (
        np.asarray(tris, dtype=float).reshape(-1, 3, 3),
        np.asarray(parts, dtype=np.uint8),
        stats,
    )
