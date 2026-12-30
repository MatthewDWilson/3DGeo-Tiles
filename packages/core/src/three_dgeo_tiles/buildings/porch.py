# SPDX-License-Identifier: AGPL-3.0-or-later
"""Porches, verandas, canopies and arcades at the door (ADR 0143).

A look's ``porch`` is drawn on the wall face the door sits on, at the ground storey:
a roof slab that stands out from the wall, on posts or piers unless it is a canopy.
Drawing only, as parapets (ADR 0137) and balconies (ADR 0139) are: the mesh, the
companion table and the city model are unchanged.

Pure functions of the wall triangles, the facade fit and the look's numbers.
"""

from __future__ import annotations

from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import walls as walls_mod

#: Bump when the drawing changes, so the buildings fingerprint moves (ADR 0143).
PORCH_VERSION = "7"  # 7: a porch keeps out of the carriageway as well as other buildings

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
#: A canopy, porch or veranda reaches at least this far past each side of its door (m),
#: where the face has the room: a double door gets a wider one.
BESIDE_DOOR_M = 0.6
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


def roads_in_reach(
    footprint: BaseGeometry,
    pieces: Sequence[tuple[str, BaseGeometry]],
    tree: shapely.STRtree | None,
    reach_m: float,
) -> BaseGeometry | None:
    """The carriageways within ``reach_m`` of ``footprint``, less the footprint itself,
    for a porch to keep clear of (review on #327: 4 of 711 porches at Kaiapoi stood in a
    road). ``pieces`` are the street parts as ``(feature id, carriageway)`` and ``tree``
    their index. ``None`` where no road is near, so that a building away from the roads
    is treated exactly as before.

    The footprint is taken out because a mapped footprint can lap a few centimetres
    onto a carriageway, and a porch must not be refused for its own wall."""
    if tree is None or not pieces:
        return None
    near = sorted(int(j) for j in tree.query(footprint, predicate="dwithin", distance=reach_m))
    if not near:
        return None
    roads = shapely.difference(shapely.union_all([pieces[j][1] for j in near]), footprint)
    return None if roads.is_empty else roads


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
    door_s: float | None = None,
    door_ground_m: float | None = None,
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
    ``door_width_m`` is its width, ``door_s`` its middle along the face (the door
    edge's middle without one) and ``door_ground_m`` its foot (``base`` without one).

    **Centred on the door.** The porch reaches equally far to each side of the door's
    middle, so near an end of the face it is narrower. A porch or veranda stands on an
    even number of evenly spaced posts, so the door is in the exact middle of the
    centre gap, which is at least the door and :data:`POST_CLEAR_M` each side wide. An
    arcade runs the whole face; its piers are spaced out from the door the same way.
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
        foot = base if door_ground_m is None else float(door_ground_m)
        top = min(top, foot + door_h + OVER_DOOR_M + SLAB_M)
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
    # Centred on the door: it reaches equally far to each side of the door's middle.
    ds = door_s
    if ds is None:
        ds = (door_edge[0] + door_edge[2]) / 2 * face.along[0] + (
            door_edge[1] + door_edge[3]
        ) / 2 * face.along[1]
    door_w = DOOR_WIDTH_M if door_width_m is None else float(door_width_m)
    arcade = kind == "arcade"
    thick = PIER_M if arcade else POST_M
    # The least drawn: the door and its clear way, and the posts outside that.
    least = door_w + 2 * POST_CLEAR_M + (0.0 if kind == "canopy" else 2 * (OVERSAIL_M + thick))
    if not arcade:
        width = max(width, min(door_w + 2 * BESIDE_DOOR_M, MAX_WIDTH_M[kind]))
        width = min(width, 2 * min(ds - face.lo, face.hi - ds))
        if width < least - 1e-9:
            return none("too narrow")
    # The asked size first; where a neighbour is in the way, a narrower porch over the
    # door, then a shallower one. The first that is clear is drawn.
    blocked = keep_clear is not None and not keep_clear.is_empty
    least = min(width, max(MIN_WIDTH_M, least))
    sizes = [
        (w, d)
        for d in dict.fromkeys(max(depth * f, min(depth, MIN_DEPTH_M)) for f in FIT_DEPTHS)
        for w in dict.fromkeys(max(width * f, least) for f in FIT_WIDTHS)
    ]
    for width, depth in sizes:
        s0 = min(max(ds - width / 2, face.lo), face.hi - width) if arcade else ds - width / 2
        s1 = s0 + width
        if not blocked or not balcony_mod._plan(face, s0, s1, depth).intersects(keep_clear):
            break
    else:
        return none("not clear")
    stats["fitted"] = (width, depth) != sizes[0]
    # the footprint on the ground, for the fences to keep out of (review on #327)
    stats["plan"] = [
        [round(float(x), 3), round(float(y), 3)]
        for x, y in balcony_mod._plan(face, s0, s1, depth).exterior.coords[:-1]
    ]

    tris = balcony_mod._prism(face, s0, s1, 0.0, depth, top - SLAB_M, top, "olrtb")
    parts = [SLAB] * len(tris)
    posts = 0
    if kind != "canopy":
        a, b = s0 + OVERSAIL_M, s1 - OVERSAIL_M - thick
        gap_min = door_w + 2 * POST_CLEAR_M + thick  # between the starts of two posts
        places: list[float] = []
        if arcade:
            # piers spaced out from the door's middle, the door in the middle of a gap
            step = max(POST_SPACING_M, gap_min)
            k = 0
            while True:
                left, right = ds - thick / 2 - (k + 0.5) * step, ds - thick / 2 + (k + 0.5) * step
                got = [p for p in (left, right) if a - 1e-9 <= p <= b + 1e-9]
                if not got or len(places) + len(got) > MAX_POSTS:
                    break
                places += got
                k += 1
            for end in (a, b):  # the slab's ends stand on piers too, unless one is near
                if len(places) < MAX_POSTS and all(abs(end - p) > step / 2 for p in places):
                    places.append(end)
            places.sort()
        else:
            # an even number, evenly spaced over a span centred on the door
            n = 2 * max(1, round(((b - a) / POST_SPACING_M + 1) / 2))
            n = min(n, MAX_POSTS - MAX_POSTS % 2)
            while n > 2 and (b - a) / (n - 1) < gap_min:
                n -= 2
            places = [a + (b - a) * k / (n - 1) for k in range(n)]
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
