# SPDX-License-Identifier: AGPL-3.0-or-later
"""The door in a window bay of its wall face (issue #31; ADR 0143 amendment).

The door of issue #31 is drawn on the mapped footprint's edge, wherever the edge's
middle falls. A measured wall can stand up to half a metre from that edge, and the
facade texture's windows run behind the door. Here the door goes on the wall face that
the facade fit found for it, in the middle of a window bay, and takes that window's
place:

- on a **punched** facade (houses, the default) the bay's ground storey is drawn again
  as plain wall, with the wall's own texture, and the door stands in it;
- on a **glazed** facade (commercial and office fronts) the door is a glass double
  door in the glazing's own tone, its meeting stiles on the bay's middle mullion;
- on other facades (cladding, stands) the door stands in the bay as it is.

Drawing only: nothing here changes the building's mesh, table or city model.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import walls as walls_mod

#: Bump when the drawing changes, so the buildings fingerprint moves.
DOOR_VERSION = "4"  # 3: the door in a bay, replacing its window; glass double doors

#: The bay's plain wall stands this far proud of the wall (m); the door at least this
#: far in front of that, so that neither flickers against the facade at a distance.
PANEL_PROUD_M = 0.02
DOOR_PROUD_M = 0.04
#: The door keeps this far from each side of its bay (m).
BAY_GAP_M = 0.1
#: A glass double door: its width and height (m), the frame round each leaf (m), and
#: the frame's brightness relative to the wall colour (the glazing's mullions).
DOUBLE_WIDTH_M = 1.8
DOUBLE_HEIGHT_M = 2.2
LEAF_FRAME_M = 0.07
FRAME_BRIGHTNESS = 0.86
#: The glass is this much in front of its frame (m).
GLASS_PROUD_M = 0.01
#: The plain wall of a punched bay takes the facade texture below this share of the
#: storey, where the texture has no window (its sill starts at 0.27).
PLAIN_V = 0.25
#: Facade patterns whose door bay is redrawn as plain wall, and whose door is glass.
PLAIN_BAY_PATTERNS = frozenset({"punched"})
GLASS_PATTERNS = frozenset({"glazed"})

FloatArray = npt.NDArray[np.float64]


@dataclass(frozen=True)
class Placement:
    """Where a building's door stands: on ``face``, from ``s0`` to ``s1`` along it, in
    the bay from ``bay0`` to ``bay1``; ``glass`` for a glass double door."""

    face: walls_mod.WallFace
    s0: float
    s1: float
    bay0: float
    bay1: float
    glass: bool

    @property
    def centre(self) -> float:
        return (self.s0 + self.s1) / 2

    @property
    def width(self) -> float:
        return self.s1 - self.s0


def place(
    fit: walls_mod.WallFit | None,
    door_edge: tuple[float, float, float, float],
    width: float,
    pattern: str = "punched",
) -> Placement | None:
    """The door's place on the fitted face that ``door_edge`` lies on: the middle of
    the window bay that holds the edge's middle. None where no face has bays there.
    On a glazed facade the door is a double door :data:`DOUBLE_WIDTH_M` wide; either
    is made narrower to fit its bay."""
    face = None if fit is None else balcony_mod.front_face(fit, door_edge)
    if face is None or not face.bays:
        return None
    bay = face.length / face.bays
    mid = (door_edge[0] + door_edge[2]) / 2 * face.along[0] + (
        door_edge[1] + door_edge[3]
    ) / 2 * face.along[1]
    i = min(max(int((mid - face.lo) // bay), 0), face.bays - 1)
    b0 = face.lo + i * bay
    glass = pattern in GLASS_PATTERNS
    w = min(DOUBLE_WIDTH_M if glass else width, bay - 2 * BAY_GAP_M)
    if w <= 0:
        return None
    c = b0 + bay / 2
    return Placement(face, c - w / 2, c + w / 2, b0, b0 + bay, glass)


def _quad(face: walls_mod.WallFace, s0: float, s1: float, d: float, z0: float, z1: float) -> Any:
    return balcony_mod._prism(face, s0, s1, 0.0, d, z0, z1, "o")


def door_triangles(
    p: Placement, ground: float, height: float, offset: float
) -> tuple[FloatArray, npt.NDArray[np.int64]]:
    """The door at ``p`` from ``ground`` up, wound outwards, and the part of each
    triangle: 0 the door itself (a plain door's leaf, a glass door's glass), 1 the
    frame of a glass door. A plain door is one quad ``height`` high. A glass door is
    :data:`DOUBLE_HEIGHT_M` high: two leaves, each a frame with its glass in front."""
    proud = max(offset, PANEL_PROUD_M + DOOR_PROUD_M)
    if not p.glass:
        tris = _quad(p.face, p.s0, p.s1, proud, ground, ground + height)
        return np.asarray(tris, dtype=float).reshape(-1, 3, 3), np.zeros(len(tris), dtype=np.int64)
    top = ground + DOUBLE_HEIGHT_M
    frame = _quad(p.face, p.s0, p.s1, proud, ground, top)
    glass: list[Any] = []
    f = min(LEAF_FRAME_M, p.width / 8)
    for a, b in ((p.s0, p.centre), (p.centre, p.s1)):
        glass += _quad(p.face, a + f, b - f, proud + GLASS_PROUD_M, ground + f, top - f)
    tris = glass + frame
    part = np.asarray([0] * len(glass) + [1] * len(frame), dtype=np.int64)
    return np.asarray(tris, dtype=float).reshape(-1, 3, 3), part


def bay_panel(
    p: Placement, ground: float, base: float, storey_top: float
) -> tuple[FloatArray, FloatArray]:
    """The door's bay drawn again as plain wall (2, 3, 3), from the lower of ``ground``
    and ``base`` to ``storey_top`` (the head of the ground storey), and its texture
    coordinates (2, 3, 2): the bay's own cell of the facade texture, squeezed into the
    part below the window (:data:`PLAIN_V`), so it carries the wall's own render."""
    z0, z1 = min(ground, base), min(storey_top, p.face.top)
    tris = np.asarray(_quad(p.face, p.bay0, p.bay1, PANEL_PROUD_M, z0, z1), dtype=float)
    tris = tris.reshape(-1, 3, 3)
    s = tris[..., 0] * p.face.along[0] + tris[..., 1] * p.face.along[1]
    uv = np.zeros((len(tris), 3, 2))
    uv[..., 0] = (s - p.bay0) / (p.bay1 - p.bay0)
    # the mesh's v is the texture's negated (walls.blank_uv)
    uv[..., 1] = -PLAIN_V * (tris[..., 2] - z0) / max(z1 - z0, 1e-9)
    return tris, uv


def _linear(v: float) -> float:
    """An sRGB value (0 to 1) as linear light."""
    return v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4


def glass_colours(
    wall_rgba: Any, contrast: float
) -> tuple[tuple[int, int, int, int], tuple[int, int, int, int]]:
    """The glass and frame colours of a glass door on a wall of ``wall_rgba``, to match
    the glazing beside it: the wall colour times the facade texture's pane (brightness
    ``1 - 0.9 * contrast``, slightly cool) and mullion (:data:`FRAME_BRIGHTNESS`).

    The wall is drawn as its vertex colour times the texture, and a glTF texture is
    sRGB while a vertex colour is linear. The door has no texture, so the texture's
    values are made linear here before they multiply the wall colour."""
    r, g, b = (float(v) for v in wall_rgba[:3])
    k = 1.0 - 0.9 * float(contrast)
    glass = tuple(
        round(c * _linear(min(k * t, 1.0)))
        for c, t in zip((r, g, b), (0.95, 1.0, 1.08), strict=True)
    )
    frame = tuple(round(c * _linear(FRAME_BRIGHTNESS)) for c in (r, g, b))
    return (*glass, 255), (*frame, 255)  # type: ignore[return-value]


def fit_of(
    walls: FloatArray, base: float, bay_m: float, storey_m: float, cfg: Mapping[str, Any]
) -> walls_mod.WallFit | None:
    """The facade fit of a building's wall triangles, or None without any."""
    return (
        walls_mod.fitted_wall_spans(walls, base, bay_m, storey_m, cfg=cfg) if len(walls) else None
    )
