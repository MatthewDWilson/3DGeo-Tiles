# SPDX-License-Identifier: AGPL-3.0-or-later
"""Template building shapes on a rectangle (workstream I, ADR 0115 §5 and §8).

Pure functions: a rectangle, an eaves height, a roof form and a pitch give the wall and
roof triangles of a closed solid. They are used by the building gallery today, and are the
shapes ADR 0115 plans for sites without LiDAR (near-rectangular footprints only).

Step 3 of ADR 0115 (§5) adds the pieces for an unobserved footprint whose style names a
pack: :func:`fit_rectangle` (the footprint's minimum rotated rectangle and how well the
footprint fills it), :func:`draw_no_lidar` (storeys, roof form and pitch from the pack's
``no_lidar`` entry), :func:`template_eaves` (the eaves height, neighbours first) and
:func:`placed_solid` (the template turned and moved onto the footprint, in world
coordinates). The buildings stage wires them in.

Coordinates are local and in metres: ``x`` along the rectangle's first side, ``y`` along its
second, ``z`` up from the wall base at 0. The rectangle is centred on the origin. The ridge
runs along the longer side. Triangles are wound anticlockwise seen from outside.
"""

from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry import Polygon
from shapely.geometry.base import BaseGeometry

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


# --- ADR 0115 step 3: sites without LiDAR -------------------------------------------

#: A footprint must fill at least this share of its minimum rotated rectangle to get a
#: pitched template roof (ADR 0115 §5); a less rectangular one keeps a flat roof.
MIN_RECTANGULARITY = 0.85
#: The pitch range used when a pack's ``no_lidar`` entry gives none.
DEFAULT_PITCH_DEG = (20.0, 30.0)
#: The lowest eaves a template gets when its height comes from the neighbours.
MIN_EAVES_M = 2.4
#: Forms :func:`placed_solid` draws; the pack schema allows exactly these four.
NO_LIDAR_FORMS = ("flat", "shed", "gable", "hip")


@dataclass(frozen=True)
class RectFit:
    """A footprint's minimum rotated rectangle: centre, the direction of its first side
    (radians, anticlockwise from x), the side lengths ``width_m`` (along that direction)
    and ``depth_m``, and ``rectangularity``, the footprint's area over the rectangle's."""

    cx: float
    cy: float
    angle: float
    width_m: float
    depth_m: float
    rectangularity: float

    def scaled_to(self, area_m2: float) -> RectFit:
        """The same rectangle scaled about its centre to ``area_m2``, so that a template
        on it keeps the footprint's area."""
        k = math.sqrt(area_m2 / (self.width_m * self.depth_m))
        return RectFit(
            self.cx, self.cy, self.angle, self.width_m * k, self.depth_m * k, self.rectangularity
        )

    def corners(self) -> FloatArray:
        """The four corners (x, y), anticlockwise, starting at the local south-west."""
        c, s = math.cos(self.angle), math.sin(self.angle)
        hx, hy = self.width_m / 2, self.depth_m / 2
        local = np.asarray([(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)], dtype=np.float64)
        return np.column_stack(
            [
                self.cx + c * local[:, 0] - s * local[:, 1],
                self.cy + s * local[:, 0] + c * local[:, 1],
            ]
        )

    def overhang(self, fp: BaseGeometry) -> float:
        """The share of this rectangle's area that lies outside the footprint ``fp``: how
        far a template on it would stand off the mapped outline (into a neighbour or the
        road). The wiring keeps a flat block above a cap."""
        rect = Polygon(self.corners())
        return float(rect.difference(fp).area / rect.area)

    def floor(self, ground_m: float) -> FloatArray:
        """The two floor triangles at ``ground_m``, facing down, which close a solid from
        :func:`placed_solid` on this rectangle (the city model adds its floor itself)."""
        p = [(float(x), float(y), ground_m) for x, y in self.corners()]
        return np.asarray([[p[0], p[2], p[1]], [p[0], p[3], p[2]]], dtype=np.float64)


def fit_rectangle(fp: BaseGeometry) -> RectFit | None:
    """The minimum rotated rectangle of a single polygon without holes, or None for any
    other geometry (a multipolygon, a courtyard, a degenerate shape)."""
    if not isinstance(fp, Polygon) or fp.interiors or fp.is_empty or fp.area <= 0:
        return None
    rect = shapely.minimum_rotated_rectangle(fp)
    if not isinstance(rect, Polygon) or rect.area <= 0:
        return None
    xy = np.asarray(rect.exterior.coords)[:4, :2]
    e1, e2 = xy[1] - xy[0], xy[2] - xy[1]
    w, d = float(np.hypot(*e1)), float(np.hypot(*e2))
    if w <= 0 or d <= 0:
        return None
    if w < d:  # the first side is the longer one, so that ties cannot flip the axis
        e1, w, d = e2, d, w
    angle = math.atan2(float(e1[1]), float(e1[0])) % math.pi  # a side has two directions
    if angle >= math.pi - 1e-9:
        angle = 0.0
    c = xy.mean(axis=0)
    r = _rounded
    return RectFit(
        r(c[0]), r(c[1]), r(angle), r(w), r(d), min(1.0, r(fp.area / rect.area)),
    )  # fmt: skip


def _rounded(v: float) -> float:
    """``v`` rounded to 1e-9 (metres or radians), so that floating-point noise from the
    rectangle fit cannot differ between platforms in what is built."""
    return round(float(v), 9)


def _weighted(rng: np.random.Generator, shares: Mapping[str, float], keys: list[str]) -> str:
    """One key of ``shares``, in the fixed order ``keys``, with one uniform draw."""
    w = np.asarray([float(shares[k]) for k in keys], dtype=np.float64)
    u = float(rng.random()) * float(w.sum())
    i = int(np.searchsorted(np.cumsum(w), u, side="right"))
    return keys[min(i, len(keys) - 1)]


@dataclass(frozen=True)
class NoLidarDraw:
    """What a pack's ``no_lidar`` entry gives one building: storeys, their height, the
    roof form and the pitch (degrees; 0 for a flat roof)."""

    storeys: int
    storey_m: float
    form: str
    pitch_deg: float


def draw_no_lidar(
    spec: Mapping[str, Any], storeys_rng: np.random.Generator, roof_rng: np.random.Generator
) -> NoLidarDraw:
    """Storeys from ``spec["storeys"]`` with ``storeys_rng``; the roof form from
    ``spec["roof_forms"]`` and then the pitch, uniform in ``spec["pitch_deg"]``
    (:data:`DEFAULT_PITCH_DEG` when absent), with ``roof_rng``. Keys are taken in a fixed
    order (storeys by number, forms by name), so the draw does not depend on the order
    of the pack file. The pitch is drawn even for a flat roof, so that the stream's use
    does not depend on the form."""
    storeys = spec["storeys"]
    n = int(_weighted(storeys_rng, storeys, sorted(storeys, key=int)))
    forms = spec["roof_forms"]
    form = _weighted(roof_rng, forms, sorted(forms))
    lo, hi = (float(v) for v in spec.get("pitch_deg") or DEFAULT_PITCH_DEG)
    lo, hi = min(lo, hi), max(lo, hi)
    pitch = lo + float(roof_rng.random()) * (hi - lo)
    return NoLidarDraw(n, float(spec["storey_m"]), form, 0.0 if form == "flat" else pitch)


def template_eaves(draw: NoLidarDraw, neighbour_m: float | None, rise: float) -> float:
    """The eaves height of a template building (ADR 0115 §5).

    Where observed neighbours give a median height, it wins, as for every unobserved
    footprint today: the eaves sit half the roof's ``rise`` below it, so that the
    building's mean height is the neighbours' (at least :data:`MIN_EAVES_M`). Without
    neighbours the pack's ``storeys × storey_m`` is the eaves height, in place of the
    6 m default."""
    if neighbour_m is not None:
        return max(MIN_EAVES_M, float(neighbour_m) - rise / 2.0)
    return draw.storeys * draw.storey_m


def roof_rise(fit: RectFit, form: str, pitch_deg: float) -> float:
    """How far the roof of ``form`` rises above the eaves on ``fit``."""
    if form == "flat":
        return 0.0
    short = min(fit.width_m, fit.depth_m)
    return rise_m(short if form == "shed" else short / 2.0, pitch_deg)


#: The highest a template's roof may rise above its eaves (P2-57 follow-up, agreed with
#: workstream I): a deeper footprint keeps the pack's form with a lower pitch.
MAX_RIDGE_RISE_M = 6.0
#: Below this fitted pitch the roof is drawn flat (a large shed), except for the classes
#: in :data:`KEEP_PITCHED`, which keep this pitch.
MIN_FITTED_PITCH_DEG = 5.0
#: Classes that keep a low pitch rather than go flat (a barn is pitched however large).
KEEP_PITCHED = frozenset({"farm_building"})


def fitted_pitch(
    fit: RectFit,
    form: str,
    pitch_deg: float,
    key: str = "",
    max_rise_m: float = MAX_RIDGE_RISE_M,
) -> tuple[float | None, bool]:
    """``(pitch, fitted)``: the pack's pitch while the roof rises at most ``max_rise_m``,
    else the pitch that rises exactly that much (``fitted``). ``None`` when that is below
    :data:`MIN_FITTED_PITCH_DEG`: the roof is drawn flat, unless ``key`` is in
    :data:`KEEP_PITCHED`, which keeps that minimum."""
    if form == "flat" or roof_rise(fit, form, pitch_deg) <= max_rise_m:
        return pitch_deg, False
    short = min(fit.width_m, fit.depth_m)
    run = short if form == "shed" else short / 2.0
    p = math.degrees(math.atan(max_rise_m / run))
    if p < MIN_FITTED_PITCH_DEG:
        return (MIN_FITTED_PITCH_DEG, True) if key in KEEP_PITCHED else (None, True)
    return p, True


def placed_solid(
    fit: RectFit, ground_m: float, eaves_m: float, form: str, pitch_deg: float
) -> Template:
    """The template on ``fit``: built in local coordinates, turned by ``fit.angle``,
    moved to the centre, and raised to ``ground_m``. Walls and roof are wound
    anticlockwise seen from outside, as :func:`template` builds them (a rotation keeps
    the winding). The floor is left out, as for every building solid."""
    if form not in NO_LIDAR_FORMS:
        raise TemplateError(f"no_lidar form {form!r}; one of {', '.join(NO_LIDAR_FORMS)}")
    t = template(fit.width_m, fit.depth_m, eaves_m, form, pitch_deg if form != "flat" else 25.0)
    c, s = math.cos(fit.angle), math.sin(fit.angle)

    def place(tri: FloatArray) -> FloatArray:
        out = tri.copy()
        out[..., 0] = fit.cx + c * tri[..., 0] - s * tri[..., 1]
        out[..., 1] = fit.cy + s * tri[..., 0] + c * tri[..., 1]
        out[..., 2] = ground_m + tri[..., 2]
        return out

    return Template(
        place(t.walls), place(t.roof), ground_m + t.eaves_m, ground_m + t.height_m, t.form
    )


#: Rectangle edges in :meth:`RectFit.corners` order: local south, east, north, west.
EDGES = ("s", "e", "n", "w")
#: An overhang is at most this share of the rectangle's depth (ADR 0115 amendment).
MAX_OVERHANG_SHARE = 1.0 / 3.0
#: Forms drawn without an overhang: a flat roof, and sawtooth glazing.
NO_OVERHANG_FORMS = frozenset({"flat", "sawtooth"})


@dataclass(frozen=True)
class Overhang:
    """A template roof's overhang (ADR 0115 amendment): ``strips``, the extra roof
    triangles past the walls (k, 3, 3), wound to face up and out; ``overhang_m`` and
    ``kinds`` per rectangle edge in :data:`EDGES` order. A kind is ``eaves`` (the roof's
    low edge), ``verge`` (a sloping edge over a gable), ``party`` (against a neighbour,
    no overhang) or ``none`` (a flat roof, or no roof edge there)."""

    strips: FloatArray
    overhang_m: tuple[float, float, float, float]
    kinds: tuple[str, str, str, str]


def _on_edges(v: Any, hx: float, hy: float, tol: float = 1e-9) -> set[int]:
    out = set()
    if abs(v[1] + hy) < tol:
        out.add(0)
    if abs(v[0] - hx) < tol:
        out.add(1)
    if abs(v[1] - hy) < tol:
        out.add(2)
    if abs(v[0] + hx) < tol:
        out.add(3)
    return out


def overhang(
    t: Template,
    width_m: float,
    depth_m: float,
    eaves_overhang_m: float,
    party: Sequence[bool] = (False, False, False, False),
) -> Overhang:
    """The overhang of a template ``t`` built by :func:`template` on ``width_m`` by
    ``depth_m`` (local coordinates, ``width_m >= depth_m``): every roof plane is carried
    ``eaves_overhang_m`` past each wall it meets, at most a third of the depth, and not
    past an edge marked in ``party``. Each strip lies in its roof plane, so the eaves
    drop below the wall top, and a verge stays at the gable's slope. Corner points are
    shared between strips of one plane, and planes meeting at a hip agree there when
    their overhangs and pitches are equal."""
    hx, hy, e = width_m / 2.0, depth_m / 2.0, t.eaves_m
    o = min(max(float(eaves_overhang_m), 0.0), MAX_OVERHANG_SHARE * depth_m)
    if t.form in NO_OVERHANG_FORMS or o <= 0.0:
        kinds = tuple("party" if p else "none" for p in party)
        return Overhang(np.zeros((0, 3, 3)), (0.0, 0.0, 0.0, 0.0), kinds)  # type: ignore[arg-type]
    per = [0.0 if p else o for p in party]
    seen: dict[int, set[str]] = {k: set() for k in range(4)}
    strips: list[list[Any]] = []
    for tri in t.roof:
        p0, p1, p2 = (np.asarray(v, dtype=np.float64) for v in tri)
        n = np.cross(p1 - p0, p2 - p0)
        if n[2] <= 1e-12:  # not a roof plane facing up
            continue

        def moved(v: Any, n: Any = n, p0: Any = p0) -> tuple[float, float, float]:
            x, y = float(v[0]), float(v[1])
            on = _on_edges(v, hx, hy)
            x += (per[1] if 1 in on else 0.0) - (per[3] if 3 in on else 0.0)
            y += (per[2] if 2 in on else 0.0) - (per[0] if 0 in on else 0.0)
            z = p0[2] - (n[0] * (x - p0[0]) + n[1] * (y - p0[1])) / n[2]
            return (x, y, float(z))

        for a, b in ((p0, p1), (p1, p2), (p2, p0)):
            common = _on_edges(a, hx, hy) & _on_edges(b, hx, hy)
            if not common or np.hypot(*(b - a)[:2]) < 1e-9:
                continue
            k = min(common)
            kind = "eaves" if abs(a[2] - e) < 1e-9 and abs(b[2] - e) < 1e-9 else "verge"
            seen[k].add(kind)
            if per[k] <= 0.0:
                continue
            ta, tb = tuple(map(float, a)), tuple(map(float, b))
            ma, mb = moved(a), moved(b)
            strips += [[tb, ta, ma], [tb, ma, mb]]
    kinds_l: list[str] = []
    for k in range(4):
        if party[k]:
            kinds_l.append("party")
        elif "eaves" in seen[k]:
            kinds_l.append("eaves")
        elif "verge" in seen[k]:
            kinds_l.append("verge")
        else:
            kinds_l.append("none")
    amounts = tuple(per[k] if kinds_l[k] in ("eaves", "verge") else 0.0 for k in range(4))
    arr = np.asarray(strips, dtype=np.float64) if strips else np.zeros((0, 3, 3))
    return Overhang(arr, amounts, tuple(kinds_l))  # type: ignore[arg-type]


def placed_overhang(
    fit: RectFit,
    ground_m: float,
    eaves_m: float,
    form: str,
    pitch_deg: float,
    eaves_overhang_m: float,
    party: Sequence[bool] = (False, False, False, False),
) -> Overhang:
    """:func:`overhang` for the template :func:`placed_solid` builds on ``fit``, with
    the strips in the same place."""
    t = template(fit.width_m, fit.depth_m, eaves_m, form, pitch_deg if form != "flat" else 25.0)
    ov = overhang(t, fit.width_m, fit.depth_m, eaves_overhang_m, party)
    if not len(ov.strips):
        return ov
    c, s = math.cos(fit.angle), math.sin(fit.angle)
    out = ov.strips.copy()
    out[..., 0] = fit.cx + c * ov.strips[..., 0] - s * ov.strips[..., 1]
    out[..., 1] = fit.cy + s * ov.strips[..., 0] + c * ov.strips[..., 1]
    out[..., 2] = ground_m + ov.strips[..., 2]
    return Overhang(out, ov.overhang_m, ov.kinds)
