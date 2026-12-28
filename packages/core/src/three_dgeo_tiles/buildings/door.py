# SPDX-License-Identifier: AGPL-3.0-or-later
"""The door on a fitted wall face, with a plain surround (issue #31; ADR 0143 amendment).

The door of issue #31 is drawn on the mapped footprint's edge. A measured wall can stand
up to half a metre from that edge, and the facade texture's windows run behind the
door. Here the door goes on the wall face that the facade fit found for it, and a plain
panel of wall behind and around it covers the windows there.

Drawing only: nothing here changes the building's mesh, table or city model.
"""

from __future__ import annotations

from collections.abc import Mapping
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import walls as walls_mod

#: Bump when the drawing changes, so the buildings fingerprint moves.
DOOR_VERSION = "2"

#: The plain wall beside the door, each side (m), and above its head (m).
SURROUND_SIDE_M = 0.45
SURROUND_TOP_M = 0.35
#: The surround stands this far proud of the wall (m), and the door at least this far
#: in front of the surround, so that neither flickers against the facade at a distance.
SURROUND_PROUD_M = 0.03
DOOR_PROUD_M = 0.03
#: The door keeps this far from each end of its face (m).
END_GAP_M = 0.2

FloatArray = npt.NDArray[np.float64]


def door_on_face(
    walls: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    door_edge: tuple[float, float, float, float],
    ground: float,
    width: float,
    height: float,
    offset: float,
    *,
    cfg: Mapping[str, Any],
) -> tuple[FloatArray, FloatArray] | None:
    """The door (2, 3, 3) and its plain surround (2, 3, 3) on the fitted wall face that
    ``door_edge`` lies on, wound outwards; None where the facade fit finds no such face
    (the caller then draws the door on the footprint edge, as before).

    ``walls`` are the building's wall triangles and ``base``, ``bay_m`` and
    ``storey_m`` those of the facade fit. ``ground`` is the door's foot. The door is
    centred where the edge's middle meets the face, moved along to stay on the face.
    """
    fit = walls_mod.fitted_wall_spans(walls, base, bay_m, storey_m, cfg=cfg) if len(walls) else None
    face = None if fit is None else balcony_mod.front_face(fit, door_edge)
    if face is None:
        return None
    w = min(width, face.length - 2 * END_GAP_M)
    if w <= 0:
        return None
    mid = (door_edge[0] + door_edge[2]) / 2 * face.along[0] + (
        door_edge[1] + door_edge[3]
    ) / 2 * face.along[1]
    s0 = min(max(mid - w / 2, face.lo + END_GAP_M), face.hi - END_GAP_M - w)
    s1 = s0 + w
    proud = max(offset, SURROUND_PROUD_M + DOOR_PROUD_M)
    door = balcony_mod._prism(face, s0, s1, 0.0, proud, ground, ground + height, "o")
    a, b = max(s0 - SURROUND_SIDE_M, face.lo), min(s1 + SURROUND_SIDE_M, face.hi)
    top = min(ground + height + SURROUND_TOP_M, face.top)
    surround = balcony_mod._prism(face, a, b, 0.0, SURROUND_PROUD_M, min(ground, base), top, "o")
    return (
        np.asarray(door, dtype=float).reshape(-1, 3, 3),
        np.asarray(surround, dtype=float).reshape(-1, 3, 3),
    )
