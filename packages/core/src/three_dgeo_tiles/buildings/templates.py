# SPDX-License-Identifier: AGPL-3.0-or-later
"""Template building shapes on a rectangle (workstream I, ADR 0115 §5 and §8).

Pure functions: a rectangle, an eaves height, a roof form and a pitch give the wall and
roof triangles of a closed solid. They are used by the building gallery today, and are the
shapes ADR 0115 plans for sites without LiDAR (near-rectangular footprints only). Nothing in
a build calls them yet.

Coordinates are local and in metres: ``x`` along the rectangle's first side, ``y`` along its
second, ``z`` up from the wall base at 0. The rectangle is centred on the origin. The ridge
runs along the longer side. Triangles are wound anticlockwise seen from outside.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]

ROOF_FORMS = ("flat", "shed", "gable", "hip")
MAX_PITCH_DEG = 70.0


class TemplateError(ValueError):
    """A template that cannot be built from its arguments."""


@dataclass(frozen=True)
class Template:
    """A closed building solid without its floor: ``walls`` and ``roof`` are (k, 3, 3)
    triangle arrays. ``height_m`` is the highest point, ``eaves_m`` the wall top at the
    eaves."""

    walls: FloatArray
    roof: FloatArray
    eaves_m: float
    height_m: float
    form: str

    def floor(self) -> FloatArray:
        """The two floor triangles (facing down), which close the solid."""
        x0, y0 = self.walls[..., 0].min(), self.walls[..., 1].min()
        x1, y1 = self.walls[..., 0].max(), self.walls[..., 1].max()
        a, b, c, d = (x0, y0, 0.0), (x1, y0, 0.0), (x1, y1, 0.0), (x0, y1, 0.0)
        return np.asarray([[a, c, b], [a, d, c]], dtype=np.float64)


def _quad(a: Any, b: Any, c: Any, d: Any) -> list[list[Any]]:
    return [[a, b, c], [a, c, d]]


def rise_m(run_m: float, pitch_deg: float) -> float:
    """The height gained over ``run_m`` of plan distance at ``pitch_deg``."""
    return run_m * math.tan(math.radians(pitch_deg))


def template(
    width_m: float, depth_m: float, eaves_m: float, form: str = "gable", pitch_deg: float = 25.0
) -> Template:
    """The solid of a ``width_m`` (x) by ``depth_m`` (y) building with walls ``eaves_m``
    high and a ``form`` roof (:data:`ROOF_FORMS`) at ``pitch_deg``.

    - ``flat``: the roof is the rectangle at the eaves height; the pitch is ignored.
    - ``shed``: one plane rising across the shorter side.
    - ``gable``: two planes meeting at a ridge along the longer side, with a gable wall at
      each end.
    - ``hip``: four planes; the ridge is shortened by half the shorter side at each end. On
      a square it is a pyramid.
    """
    if form not in ROOF_FORMS:
        raise TemplateError(f"unknown roof form {form!r}; one of {', '.join(ROOF_FORMS)}")
    if not (width_m > 0 and depth_m > 0 and eaves_m > 0):
        raise TemplateError("width, depth and eaves height must be positive")
    if form != "flat" and not (0 < pitch_deg <= MAX_PITCH_DEG):
        raise TemplateError(f"pitch must be above 0 and at most {MAX_PITCH_DEG:g} degrees")
    if depth_m > width_m:  # build with the ridge along x, then turn a quarter
        t = template(depth_m, width_m, eaves_m, form, pitch_deg)
        return Template(_turn(t.walls), _turn(t.roof), t.eaves_m, t.height_m, t.form)

    hx, hy, e = width_m / 2, depth_m / 2, float(eaves_m)
    # Corners, anticlockwise from the south-west, at the base (b) and the eaves (t).
    b = [(-hx, -hy, 0.0), (hx, -hy, 0.0), (hx, hy, 0.0), (-hx, hy, 0.0)]
    t_ = [(x, y, e) for x, y, _ in b]
    walls: list[list[Any]] = []
    roof: list[list[Any]] = []
    for i in range(4):
        j = (i + 1) % 4
        walls += _quad(b[i], b[j], t_[j], t_[i])
    top = e
    if form == "flat":
        roof += _quad(t_[0], t_[1], t_[2], t_[3])
    elif form == "shed":
        top = e + rise_m(depth_m, pitch_deg)
        n1, n0 = (hx, hy, top), (-hx, hy, top)  # the high (north) edge
        roof += _quad(t_[0], t_[1], n1, n0)
        walls += [[t_[1], t_[2], n1], [t_[3], t_[0], n0]]  # the side triangles
        walls += _quad(t_[2], t_[3], n0, n1)  # the high wall above the eaves
    elif form == "gable":
        top = e + rise_m(hy, pitch_deg)
        r0, r1 = (-hx, 0.0, top), (hx, 0.0, top)
        roof += _quad(t_[0], t_[1], r1, r0)
        roof += _quad(t_[2], t_[3], r0, r1)
        walls += [[t_[1], t_[2], r1], [t_[3], t_[0], r0]]  # the gable ends
    else:  # hip
        top = e + rise_m(hy, pitch_deg)
        inset = min(hy, hx)
        r0, r1 = (-hx + inset, 0.0, top), (hx - inset, 0.0, top)
        if hx - inset < 1e-9:  # a square: a pyramid
            apex = (0.0, 0.0, top)
            for i in range(4):
                roof.append([t_[i], t_[(i + 1) % 4], apex])
        else:
            roof += _quad(t_[0], t_[1], r1, r0)
            roof += _quad(t_[2], t_[3], r0, r1)
            roof += [[t_[1], t_[2], r1], [t_[3], t_[0], r0]]
    return Template(
        np.asarray(walls, dtype=np.float64), np.asarray(roof, dtype=np.float64), e, top, form
    )


def _turn(tri: FloatArray) -> FloatArray:
    """``tri`` turned a quarter anticlockwise about the vertical: (x, y) -> (-y, x)."""
    out = tri.copy()
    out[..., 0], out[..., 1] = -tri[..., 1], tri[..., 0]
    return out


def volume_m3(t: Template) -> float:
    """The solid's volume, from its triangles (the divergence theorem); positive when
    every face is wound outwards."""
    tri = np.concatenate([t.walls, t.roof, t.floor()])
    return float(np.einsum("ki,ki->", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6.0)


def is_closed(t: Template, tol: float = 1e-9) -> bool:
    """Whether every edge of the solid is shared by exactly two triangles, in opposite
    directions (a closed, consistently wound surface)."""
    tri = np.concatenate([t.walls, t.roof, t.floor()])
    keys = np.round(tri / tol).astype(np.int64)
    _, ids = np.unique(keys.reshape(-1, 3), axis=0, return_inverse=True)
    ids = np.asarray(ids).reshape(-1, 3)
    edges: dict[tuple[int, int], int] = {}
    for a, b, c in ids:
        for u, v in ((a, b), (b, c), (c, a)):
            edges[(int(u), int(v))] = edges.get((int(u), int(v)), 0) + 1
    return all(n == 1 and edges.get((v, u)) == 1 for (u, v), n in edges.items())
