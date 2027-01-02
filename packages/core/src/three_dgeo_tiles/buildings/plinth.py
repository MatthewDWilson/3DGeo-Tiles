"""The plinth: a look's ``base`` band at the foot of the walls (ADR 0148).

A style look may give a ``base`` (ADR 0115): a band of another colour along the foot
of the wall. This module draws it as a thin slab standing just proud of each wall face
that reaches the ground, from the building's base up to the band's height. It stops
below the ground-floor window sills, leaves the door free and skips party walls.
Drawing only: the building's mesh, table row and city model are unchanged.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
from shapely import Point
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import walls as walls_mod

FloatArray = npt.NDArray[np.float64]

PLINTH_VERSION = "2"  # 2: the gap is at the door as it is drawn, and as wide

#: The band stands this far proud of the wall (m).
PROUD_M = 0.03
#: The band's top stays this share of a storey above the floor at most: just under the
#: sill of the facade texture's window (0.27 of the storey).
MAX_STOREY_SHARE = 0.25
#: A face must come this close to the building's base to have a plinth (m).
GROUND_REACH_M = 0.3
#: The band keeps this far from each side of the door's middle beyond half its width (m).
DOOR_CLEAR_M = 0.5
#: The band stops this far (m) from each side of a door that is drawn on its wall
#: face (``door_span``): the width of a door frame.
DOOR_FRAME_M = 0.08
#: Faces shorter than this get none (m).
MIN_LENGTH_M = 0.6
#: The lightness of a band whose look gives no colour, relative to the wall.
DEFAULT_LIGHTNESS = -0.12
#: Triangles of one stretch of band (outer face, top and two ends), and the most per
#: building; beyond that the longest stretches are kept.
STRETCH_TRIANGLES = 8
MAX_TRIANGLES = 480


def plinth_triangles(
    walls: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    spec: Mapping[str, Any],
    *,
    door_edge: tuple[float, float, float, float] | None = None,
    door_width_m: float = 1.0,
    door_span: tuple[tuple[float, float], float, float, float] | None = None,
    party: BaseGeometry | None = None,
    cfg: Mapping[str, Any] = walls_mod.DEFAULTS,
) -> tuple[FloatArray, dict[str, Any]]:
    """The plinth of one building as (k, 3, 3) triangles in the walls' coordinates, and
    counts for the QA. ``walls`` are its wall triangles, ``base`` its base height and
    ``bay_m``, ``storey_m`` the facade texture's, as for :func:`walls.fitted_wall_uv`;
    ``spec["height_m"]`` is the band's height.

    - **Height:** the look's, at most :data:`MAX_STOREY_SHARE` of the fitted storey.
    - **Faces:** every fitted face that reaches the ground and is not a party wall (its
      middle within ``party_reach_m`` of ``party``).
    - **Door:** on the door's face the band stops each side of the door. Where the
      door is drawn on its wall face (ADR 0143 amendment), ``door_span`` gives that
      face's outward normal and offset and the door's extent along the wall, and the
      band runs up to :data:`DOOR_FRAME_M` from it. Otherwise the door is on the
      mapped ``door_edge``, in the middle, ``door_width_m`` wide, and the band keeps
      :data:`DOOR_CLEAR_M` away, on whichever face that edge lies on.
    """
    stats: dict[str, Any] = {"stretches": 0, "length_m": 0.0, "height_m": 0.0, "triangles": 0}
    stats["capped"] = False
    walls = np.asarray(walls, dtype=np.float64).reshape(-1, 3, 3)
    fit = walls_mod.fitted_wall_spans(walls, base, bay_m, storey_m, cfg=cfg) if len(walls) else None
    if fit is None:
        return np.zeros((0, 3, 3)), stats
    height = min(float(spec["height_m"]), MAX_STOREY_SHARE / fit.v_scale)
    gap: tuple[int, float, float] | None = None  # face index and the door's extent on it
    if door_span is not None:
        (nx, ny), offset, d0, d1 = door_span
        for i, f in enumerate(fit.faces):
            if (
                f.normal[0] * nx + f.normal[1] * ny > 0.999
                and abs(f.offset - offset) <= 0.05
                and f.lo - 1e-6 <= (d0 + d1) / 2 <= f.hi + 1e-6
            ):
                gap = (i, d0 - DOOR_FRAME_M, d1 + DOOR_FRAME_M)
                break
    elif door_edge is not None:
        # the nearest face to the edge's middle, with or without window bays
        mx, my = (door_edge[0] + door_edge[2]) / 2, (door_edge[1] + door_edge[3]) / 2
        best: tuple[float, int, float] | None = None
        for i, f in enumerate(fit.faces):
            ds = mx * f.along[0] + my * f.along[1]
            d = abs(mx * f.normal[0] + my * f.normal[1] - f.offset)
            tol = balcony_mod.FRONT_TOL_M
            if d <= tol and f.lo - tol <= ds <= f.hi + tol and (best is None or d < best[0]):
                best = (d, i, ds)
        if best is not None:
            half = door_width_m / 2 + DOOR_CLEAR_M
            gap = (best[1], best[2] - half, best[2] + half)
    reach = float(cfg["party_reach_m"])
    stretches: list[tuple[float, int, float, float]] = []
    for i, f in enumerate(fit.faces):
        if f.length < MIN_LENGTH_M or walls[f.triangles][..., 2].min() > base + GROUND_REACH_M:
            continue
        if party is not None and not party.is_empty:
            s, o = (f.lo + f.hi) / 2, f.offset
            mid = Point(s * f.along[0] + o * f.normal[0], s * f.along[1] + o * f.normal[1])
            if mid.distance(party) <= reach:
                continue
        spans = [(f.lo, f.hi)]
        if gap is not None and gap[0] == i:
            spans = [(f.lo, gap[1]), (gap[2], f.hi)]
        stretches += [(b - a, i, a, b) for a, b in spans if b - a >= MIN_LENGTH_M]
    most = MAX_TRIANGLES // STRETCH_TRIANGLES
    if len(stretches) > most:
        stats["capped"] = True
        keep = sorted(stretches, key=lambda t: (-t[0], t[1], t[2]))[:most]
        stretches = sorted(keep, key=lambda t: (t[1], t[2]))
    tris: list[list[tuple[float, float, float]]] = []
    for _, i, a, b in stretches:
        tris += balcony_mod._prism(fit.faces[i], a, b, 0.0, PROUD_M, base, base + height, "olrt")
    stats.update(
        stretches=len(stretches),
        length_m=round(sum(t[0] for t in stretches), 2),
        height_m=round(height, 3),
        triangles=len(tris),
    )
    return np.asarray(tris, dtype=np.float64).reshape(-1, 3, 3), stats
