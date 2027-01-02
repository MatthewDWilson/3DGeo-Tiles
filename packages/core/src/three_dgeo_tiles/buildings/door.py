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

from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely

from three_dgeo_tiles.buildings import balcony as balcony_mod
from three_dgeo_tiles.buildings import walls as walls_mod

#: Bump when the drawing changes, so the buildings fingerprint moves.
DOOR_VERSION = "6"  # 6: a door too close in colour to its wall takes another

#: Bump when :func:`colour_clear_of_wall` changes. It enters the buildings fingerprint
#: of a style that has doors and no facade texture, where ``DOOR_VERSION`` does not.
DOOR_COLOUR_VERSION = "1"

#: A door colour is told from its wall when the two are at least this far apart (the
#: CIE76 colour difference; about 2 is the least an eye can see side by side, and a
#: door 15 from its wall is plain at street distance). Review on #327.
MIN_WALL_CONTRAST = 15.0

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
#: The plain wall of a punched bay reaches at least this far above the door's head
#: (m), where the door is taller than the ground storey of the facade fit.
PANEL_OVER_DOOR_M = 0.15
#: The door stands where at least this share of it is on the wall.
ON_WALL_SHARE = 0.97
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


def _lab(colour: str) -> tuple[float, float, float]:
    """CIE L*a*b* (D65) of ``#rrggbb``."""
    c = colour.lstrip("#")
    lin = [_linear(int(c[i : i + 2], 16) / 255.0) for i in (0, 2, 4)]
    x = (0.4124 * lin[0] + 0.3576 * lin[1] + 0.1805 * lin[2]) / 0.95047
    y = 0.2126 * lin[0] + 0.7152 * lin[1] + 0.0722 * lin[2]
    z = (0.0193 * lin[0] + 0.1192 * lin[1] + 0.9505 * lin[2]) / 1.08883

    def f(t: float) -> float:
        return float(t ** (1 / 3)) if t > 0.008856 else 7.787 * t + 16 / 116

    fx, fy, fz = f(x), f(y), f(z)
    return 116 * fy - 16, 500 * (fx - fy), 200 * (fy - fz)


def colour_difference(a: str, b: str) -> float:
    """The CIE76 difference of two ``#rrggbb`` colours (0 the same, 100 black to white)."""
    la, lb = _lab(a), _lab(b)
    return float(sum((p - q) ** 2 for p, q in zip(la, lb, strict=True)) ** 0.5)


def colour_clear_of_wall(
    colour: str,
    wall: str,
    palette: Sequence[Mapping[str, Any]],
    least: float = MIN_WALL_CONTRAST,
) -> str:
    """``colour``, or another of the door ``palette`` when it is too close to ``wall``.

    A door picked without looking at the wall can be almost the wall's colour and is
    then not seen (review on #327). Such a door takes the next colour after its own in
    the palette's order that is at least ``least`` from the wall, and when none is, the
    one furthest from the wall. No random number is drawn, so nothing else about the
    building moves."""
    if colour_difference(colour, wall) >= least:
        return colour
    names = [str(p["colour"]) for p in palette]
    at = names.index(colour) if colour in names else -1
    turn = names[at + 1 :] + names[: at + 1]
    for other in turn:
        if colour_difference(other, wall) >= least:
            return other
    return max(turn, key=lambda c: colour_difference(c, wall)) if turn else colour


def _face_outline(face: walls_mod.WallFace, walls: FloatArray) -> Any:
    """The wall of ``face`` as a shape along the wall and in height, from its triangles
    among ``walls``."""
    tri = walls[face.triangles]
    along = tri[..., 0] * face.along[0] + tri[..., 1] * face.along[1]
    polys = shapely.polygons(np.stack([along, tri[..., 2]], axis=-1))
    return shapely.union_all(shapely.make_valid(shapely.set_precision(polys, 1e-4)))


def place(
    fit: walls_mod.WallFit | None,
    door_edge: tuple[float, float, float, float],
    width: float,
    pattern: str = "punched",
    *,
    walls: FloatArray | None = None,
    ground: float | None = None,
    height: float | None = None,
) -> Placement | None:
    """The door's place on the fitted face that ``door_edge`` lies on: the middle of
    the window bay that holds the edge's middle. None where no face has bays there.
    On a glazed facade the door is a double door :data:`DOUBLE_WIDTH_M` wide; either
    is made narrower to fit its bay.

    With ``walls`` (the triangles the fit was made from), ``ground`` (the door's foot)
    and ``height``, the door must also stand on the wall itself: a measured wall can
    be low, stepped or sloping at the top, and the face's extent is only its outline's
    box. Where the door would stick out of the wall in its own bay, the nearest bay
    of the face where it fits is taken, and None is returned if there is none."""
    face = None if fit is None else balcony_mod.front_face(fit, door_edge)
    if face is None or not face.bays:
        return None
    bay = face.length / face.bays
    mid = (door_edge[0] + door_edge[2]) / 2 * face.along[0] + (
        door_edge[1] + door_edge[3]
    ) / 2 * face.along[1]
    first = min(max(int((mid - face.lo) // bay), 0), face.bays - 1)
    glass = pattern in GLASS_PATTERNS
    w = min(DOUBLE_WIDTH_M if glass else width, bay - 2 * BAY_GAP_M)
    if w <= 0:
        return None

    def at(i: int) -> Placement:
        b0 = face.lo + i * bay
        c = b0 + bay / 2
        return Placement(face, c - w / 2, c + w / 2, b0, b0 + bay, glass)

    if walls is None or ground is None or height is None:
        return at(first)
    outline = _face_outline(face, walls)
    tall = DOUBLE_HEIGHT_M if glass else height
    # from the wall's foot where the ground at the door is below it (a modelled
    # building's base can stand above the terrain), or no bay could ever pass
    foot = min(max(ground, outline.bounds[1]), ground + tall / 2)
    for i in sorted(range(face.bays), key=lambda i: (abs(i - first), i)):
        p = at(i)
        leaf = shapely.box(p.s0, foot, p.s1, ground + tall)
        if outline.intersection(leaf).area >= ON_WALL_SHARE * leaf.area:
            return p
    return None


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
    p: Placement,
    ground: float,
    base: float,
    storey_top: float,
    *,
    walls: FloatArray | None = None,
    door_top: float | None = None,
) -> tuple[FloatArray, FloatArray]:
    """The door's bay drawn again as plain wall (k, 3, 3), from the lower of ``ground``
    and ``base`` to ``storey_top`` (the head of the ground storey), and its texture
    coordinates (k, 3, 2): the bay's own cell of the facade texture, squeezed into the
    part below the window (:data:`PLAIN_V`), so it carries the wall's own render.

    With ``walls`` (the triangles the fit was made from) the plain wall is the face's
    own triangles cut to the bay, so it never reaches past a low, stepped or sloping
    wall top; without, it is the bay's rectangle up to the face's highest point. With
    ``door_top`` it reaches at least :data:`PANEL_OVER_DOOR_M` above the door's head,
    for a door taller than the fit's ground storey."""
    z0, z1 = min(ground, base), storey_top
    if door_top is not None:
        z1 = max(z1, door_top + PANEL_OVER_DOOR_M)
    z1 = min(z1, p.face.top)
    if walls is None:
        tris = np.asarray(_quad(p.face, p.bay0, p.bay1, PANEL_PROUD_M, z0, z1), dtype=float)
        tris = tris.reshape(-1, 3, 3)
    else:
        f = p.face
        bay = shapely.box(p.bay0, z0, p.bay1, z1)
        o = f.offset + PANEL_PROUD_M
        pieces: list[list[tuple[float, float, float]]] = []
        for tri in walls[f.triangles]:
            ts = tri[:, 0] * f.along[0] + tri[:, 1] * f.along[1]
            part = shapely.Polygon(np.stack([ts, tri[:, 2]], axis=-1)).intersection(bay)
            for poly in shapely.get_parts(part):
                if poly.geom_type != "Polygon" or poly.area < 1e-6:
                    continue
                ring = np.asarray(shapely.geometry.polygon.orient(poly, 1.0).exterior.coords)[:-1]
                pts = [
                    (s * f.along[0] + o * f.normal[0], s * f.along[1] + o * f.normal[1], z)
                    for s, z in ring
                ]
                pieces += [[pts[0], pts[k], pts[k + 1]] for k in range(1, len(pts) - 1)]
        tris = np.asarray(pieces, dtype=float).reshape(-1, 3, 3)
        if len(tris):  # wound outwards, as the wall is
            n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
            back = n[:, 0] * f.normal[0] + n[:, 1] * f.normal[1] < 0
            tris[back] = tris[back][:, ::-1]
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
