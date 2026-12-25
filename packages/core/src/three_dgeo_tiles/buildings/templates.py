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

ROOF_FORMS = ("flat", "shed", "gable", "hip", "half_hip", "gambrel", "mansard", "sawtooth")
PLANS = ("rect", "L", "T", "U")
#: A wing's default width and projection, as shares of the main block's width and depth.
WING_SHARE = (0.45, 0.6)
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
    - ``half_hip``: a gable whose upper half is hipped at each end (Krüppelwalm).
    - ``gambrel``: a gable in two pitches: ``pitch_deg`` on the lower, steep part and half
      of it above the break.
    - ``mansard``: a steep slope at ``pitch_deg`` on all four sides, about a metre deep,
      under a flat top.
    - ``sawtooth``: teeth across the longer side, each rising at ``pitch_deg`` to an
      upright face (the glazing), which is counted with the walls. Its long walls are not
      split at the teeth, so :func:`is_closed` does not hold for it.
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
    elif form == "hip":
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
    elif form == "half_hip":
        tan = math.tan(math.radians(pitch_deg))
        top, mid, q = e + hy * tan, e + hy * tan / 2, hy / 2
        r0, r1 = (-hx + q, 0.0, top), (hx - q, 0.0, top)
        c0s, c0n, c1s, c1n = (-hx, -q, mid), (-hx, q, mid), (hx, -q, mid), (hx, q, mid)
        roof += [[t_[0], t_[1], c1s], [t_[0], c1s, r1], [t_[0], r1, r0], [t_[0], r0, c0s]]
        roof += [[t_[2], t_[3], c0n], [t_[2], c0n, r0], [t_[2], r0, r1], [t_[2], r1, c1n]]
        roof += [[c1s, c1n, r1], [c0n, c0s, r0]]
        walls += _quad(t_[1], t_[2], c1n, c1s)
        walls += _quad(t_[3], t_[0], c0s, c0n)
    elif form == "gambrel":
        yb = 0.55 * hy
        zb = e + rise_m(hy - yb, pitch_deg)
        top = zb + rise_m(yb, pitch_deg / 2)
        r0, r1 = (-hx, 0.0, top), (hx, 0.0, top)
        b0s, b1s, b0n, b1n = (-hx, -yb, zb), (hx, -yb, zb), (-hx, yb, zb), (hx, yb, zb)
        roof += _quad(t_[0], t_[1], b1s, b0s)
        roof += _quad(b0s, b1s, r1, r0)
        roof += _quad(t_[2], t_[3], b0n, b1n)
        roof += _quad(b1n, b0n, r0, r1)
        walls += [[t_[1], t_[2], b1n], [t_[1], b1n, r1], [t_[1], r1, b1s]]
        walls += [[t_[3], t_[0], b0s], [t_[3], b0s, r0], [t_[3], r0, b0n]]
    elif form == "mansard":
        m = min(1.0, 0.4 * hy)
        top = e + rise_m(m, pitch_deg)
        inner = [(-hx + m, -hy + m, top), (hx - m, -hy + m, top)]
        inner += [(hx - m, hy - m, top), (-hx + m, hy - m, top)]
        for i in range(4):
            j = (i + 1) % 4
            roof += _quad(t_[i], t_[j], inner[j], inner[i])
        roof += _quad(inner[0], inner[1], inner[2], inner[3])
    else:  # sawtooth
        teeth = max(2, round(width_m / 8.0))
        run = width_m / teeth
        top = e + rise_m(run, pitch_deg)
        for k in range(teeth):
            xa, xb = -hx + k * run, -hx + (k + 1) * run
            roof += _quad((xa, -hy, e), (xb, -hy, top), (xb, hy, top), (xa, hy, e))
            walls += _quad((xb, -hy, e), (xb, hy, e), (xb, hy, top), (xb, -hy, top))
            walls += [[(xa, -hy, e), (xb, -hy, e), (xb, -hy, top)]]
            walls += [[(xb, hy, e), (xa, hy, e), (xb, hy, top)]]
    return Template(
        np.asarray(walls, dtype=np.float64), np.asarray(roof, dtype=np.float64), e, top, form
    )


def plan_blocks(
    width_m: float,
    depth_m: float,
    plan: str = "rect",
    wing_m: tuple[float, float] | None = None,
) -> list[tuple[float, float, float, float]]:
    """The rectangles of a ``plan`` (:data:`PLANS`), each (centre x, centre y, width, depth).

    The first is the ``width_m`` by ``depth_m`` main block, centred on the origin. Wings are
    ``wing_m`` (width, projection) and stand out of the front (the -y side): one at the
    left end for ``L``, one in the middle for ``T``, one at each end for ``U``. Each wing
    runs back to the main block's centre line, so that its roof meets the main ridge. The
    blocks overlap; a caller that needs one closed solid must union them.
    """
    if plan not in PLANS:
        raise TemplateError(f"unknown plan {plan!r}; one of {', '.join(PLANS)}")
    blocks = [(0.0, 0.0, float(width_m), float(depth_m))]
    if plan == "rect":
        return blocks
    ww, proj = wing_m or (WING_SHARE[0] * width_m, WING_SHARE[1] * depth_m)
    limit = width_m / 2 if plan == "U" else width_m
    if not (0 < ww <= limit and proj > 0):
        raise TemplateError("a wing must be narrower than the block (half of it for U)")
    wd = depth_m / 2 + proj
    cy = -wd / 2
    left, right = -width_m / 2 + ww / 2, width_m / 2 - ww / 2
    centres = {"L": [left], "T": [0.0], "U": [left, right]}[plan]
    return blocks + [(cx, cy, float(ww), wd) for cx in centres]


def front_span(
    width_m: float, plan: str = "rect", wing_m: tuple[float, float] | None = None
) -> tuple[float, float]:
    """The part of the main block's front wall (x from, x to) that no wing covers; the
    widest such part."""
    if plan == "rect":
        return (-width_m / 2, width_m / 2)
    ww = (wing_m or (WING_SHARE[0] * width_m, 0.0))[0]
    if plan == "L":
        return (-width_m / 2 + ww, width_m / 2)
    if plan == "T":
        return (ww / 2, width_m / 2)
    return (-width_m / 2 + ww, width_m / 2 - ww)


def moved(tri: FloatArray, dx: float, dy: float) -> FloatArray:
    """``tri`` moved by (dx, dy) in plan."""
    return tri + np.asarray([dx, dy, 0.0])


def box(x0: float, x1: float, y0: float, y1: float, z0: float, z1: float) -> FloatArray:
    """The twelve outward-facing triangles of an axis-aligned box."""
    c = [(x, y, z) for z in (z0, z1) for y in (y0, y1) for x in (x0, x1)]
    faces = [(0, 2, 3, 1), (4, 5, 7, 6), (0, 1, 5, 4), (2, 6, 7, 3), (0, 4, 6, 2), (1, 3, 7, 5)]
    out: list[list[Any]] = []
    for a, b, d, e in faces:
        out += _quad(c[a], c[b], c[d], c[e])
    return np.asarray(out, dtype=np.float64)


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
