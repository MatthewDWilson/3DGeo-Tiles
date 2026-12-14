# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bridge decks for the ``transport`` stage (M10, ADR 0020).

Overture puts ``level`` and flags such as ``is_bridge`` on a *range* of a segment
(``linear_ranges``, from the features stage). A segment is split along those ranges
into parts:

- ``ground``: level 0, or level < 0 without ``is_tunnel`` (an underpass: its floor is
  the ground-class DEM). Draped as before.
- ``deck``: level >= 1 or ``is_bridge``. The deck surface follows a profile measured
  on the LiDAR DSM, its ends pinned to the ground drape, with a skirt and an underside.
- ``tunnel``: ``is_tunnel``. Skipped and listed in QA.

Deck profile: stations every ``station_m`` along the centreline; at each, the median
DSM height across the middle of the deck (nearest pixel, no gap filling); then a
rolling median over ``median_window`` stations. Stations with no DSM are
interpolated; a deck with no DSM at all is flat between its ground ends (recorded as
``fallback``). An end within ``end_pin_m`` of the DEM is set to the DEM, so the deck
meets the draped road; an end higher than that (the Overture range starts or stops
mid-span) keeps its measured height, and the step is recorded (``end_step_m``).
Last, the profile is limited to ``max_grade``: it becomes its lower envelope with that
slope, which removes anything the DSM sees *above* the deck (an overpass, trees) while
keeping real ramps. Stations more than ``OCCLUDED_M`` above that envelope are treated
as occluded and re-interpolated from the others before the envelope is taken again.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
import rasterio
import shapely
from rasterio.windows import Window, from_bounds
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

GROUND, DECK, TUNNEL = "ground", "deck", "tunnel"
#: A profile station this far above the grade-limited envelope is occluded (overpass,
#: trees) and is re-interpolated from its neighbours.
OCCLUDED_M = 0.5


def range_kind(level: int, flags: list[str] | tuple[str, ...]) -> str:
    """The part kind of one linear range."""
    if "is_tunnel" in flags:
        return TUNNEL
    if level >= 1 or "is_bridge" in flags:
        return DECK
    return GROUND


def ranges_of(rec: Mapping[str, Any]) -> list[dict[str, Any]]:
    """``linear_ranges`` of a record; without them, the scalar level and flags apply to
    the whole segment."""
    raw = rec.get("linear_ranges")
    if isinstance(raw, str) and raw:
        out: list[dict[str, Any]] = json.loads(raw)
        if out:
            return out
    level = rec.get("level")
    lv = 0 if level is None or pd.isna(level) else int(level)
    flags = [f for f in ("is_bridge", "is_tunnel") if rec.get(f) is True]
    return [{"from": 0.0, "to": 1.0, "level": lv, "flags": flags}]


@dataclass(frozen=True)
class Part:
    kind: str
    line: BaseGeometry
    start: float
    end: float
    level: int
    extended_m: tuple[float, float] = (0.0, 0.0)


def split_parts(rec: Mapping[str, Any], min_length_m: float = 0.5) -> list[Part]:
    """The segment cut into maximal runs of the same part kind.

    Adjacent ranges of the same kind are merged (a level-1 range next to an
    ``is_bridge`` range is one deck). A non-LineString geometry (rare: repaired
    multi-lines) cannot be linearly referenced and takes the kind of its longest range.
    """
    geom = rec["geometry"]
    runs: list[list[Any]] = []
    for r in ranges_of(rec):
        kind = range_kind(int(r["level"]), r["flags"])
        if runs and runs[-1][0] == kind:
            runs[-1][2] = float(r["to"])
            runs[-1][3] = max(runs[-1][3], int(r["level"]), key=abs)
        else:
            runs.append([kind, float(r["from"]), float(r["to"]), int(r["level"])])
    if geom.geom_type != "LineString":
        kind, a, b, lv = max(runs, key=lambda t: t[2] - t[1])
        return [Part(kind, geom, 0.0, 1.0, lv)]
    out = []
    for kind, a, b, lv in runs:
        piece = substring(geom, a, b, normalized=True)
        if piece.geom_type == "LineString" and piece.length >= min_length_m:
            out.append(Part(kind, piece, a, b, lv))
    return out


class RasterProbe:
    """Nearest-pixel values of a GeoTIFF over a window; NaN for nodata or outside."""

    def __init__(self, path: Path | str, bounds: tuple[float, float, float, float]) -> None:
        with rasterio.open(path) as ds:
            self.res = float(ds.transform.a)
            pad = 2 * self.res
            win = (
                from_bounds(
                    bounds[0] - pad,
                    bounds[1] - pad,
                    bounds[2] + pad,
                    bounds[3] + pad,
                    ds.transform,
                )
                .round_lengths()
                .round_offsets()
                .intersection(Window(0, 0, ds.width, ds.height))
            )
            z = ds.read(1, masked=True, window=win)
            t = ds.window_transform(win)
        self.z = np.ma.filled(z.astype(np.float64), np.nan)
        self.left, self.top = float(t.c), float(t.f)

    def __call__(self, x: FloatArray, y: FloatArray) -> FloatArray:
        c = np.floor((np.asarray(x) - self.left) / self.res).astype(np.int64)
        r = np.floor((self.top - np.asarray(y)) / self.res).astype(np.int64)
        ok = (r >= 0) & (r < self.z.shape[0]) & (c >= 0) & (c < self.z.shape[1])
        out = np.full(len(c), np.nan)
        out[ok] = self.z[r[ok], c[ok]]
        return out


def _rolling_median(v: FloatArray, window: int) -> FloatArray:
    if window <= 1 or len(v) < 3:
        return v.copy()
    s = pd.Series(v).rolling(window, center=True, min_periods=1).median()
    return np.asarray(s, dtype=np.float64)


@dataclass(frozen=True)
class DeckProfile:
    """Deck top height (before the drape offset) along a part's centreline."""

    stations: FloatArray
    z: FloatArray
    ground: FloatArray
    source: str  # "dsm_median" | "fallback"
    dsm_share: float
    grade_clipped_share: float = 0.0
    end_step_m: tuple[float, float] = (0.0, 0.0)

    def to_json(self) -> dict[str, Any]:
        return {
            "stations": [round(float(s), 3) for s in self.stations],
            "z": [round(float(v), 3) for v in self.z],
        }

    @property
    def max_height_m(self) -> float:
        return float(np.max(self.z - self.ground)) if len(self.z) else 0.0


def deck_profile(
    line: BaseGeometry,
    width_m: float,
    dsm: Callable[[FloatArray, FloatArray], FloatArray],
    dem: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
) -> DeckProfile:
    """Measure the deck profile of one bridge part (module docstring)."""
    step = float(cfg["station_m"])
    length = float(line.length)
    n = max(int(np.ceil(length / step)), 1)
    st = np.linspace(0.0, length, n + 1)
    centre = shapely.line_interpolate_point(line, st)
    cx, cy = shapely.get_x(centre), shapely.get_y(centre)
    ahead = shapely.line_interpolate_point(line, np.minimum(st + 0.5, length))
    behind = shapely.line_interpolate_point(line, np.maximum(st - 0.5, 0.0))
    dx = shapely.get_x(ahead) - shapely.get_x(behind)
    dy = shapely.get_y(ahead) - shapely.get_y(behind)
    norm = np.hypot(dx, dy)
    norm[norm == 0] = 1.0
    nx, ny = -dy / norm, dx / norm
    half = max(min(width_m / 4, float(cfg["sample_half_width_m"])), 0.0)
    offs = np.linspace(-half, half, 5) if half > 0 else np.zeros(1)
    xs = cx[:, None] + nx[:, None] * offs[None, :]
    ys = cy[:, None] + ny[:, None] * offs[None, :]
    vals = dsm(xs.ravel(), ys.ravel()).reshape(xs.shape)
    with np.errstate(all="ignore"):
        good = np.isfinite(vals).any(axis=1)
        raw = np.full(len(st), np.nan)
        raw[good] = np.nanmedian(vals[good], axis=1)
    ground = np.asarray(dem(cx, cy), dtype=np.float64)
    share = float(good.mean())
    if good.sum() >= 1:
        z = np.interp(st, st[good], raw[good])
        z = _rolling_median(z, int(cfg["median_window"]))
        source = "dsm_median"
    else:
        z = np.interp(st, [0.0, length], [ground[0], ground[-1]])
        source = "fallback"
    z = np.maximum(z, ground)
    pin = float(cfg["end_pin_m"])
    pinned = np.zeros(len(z), dtype=bool)
    for k in (0, -1):
        if z[k] - ground[k] <= pin:
            z[k] = ground[k]
            pinned[k] = True
    grade = float(cfg["max_grade"])
    limited = grade_envelope(st, z, grade)
    occluded = (z - limited > OCCLUDED_M) & ~pinned
    if occluded.any():
        # Stations well above the envelope saw something over the deck: re-interpolate
        # them from the rest, so the deck does not keep a grade-limited hump there.
        z = np.interp(st, st[~occluded], z[~occluded])
        limited = grade_envelope(st, z, grade)
    clipped = float(np.mean(occluded | (limited < z - 0.05)))
    z = np.maximum(limited, ground)
    steps = (round(float(z[0] - ground[0]), 2), round(float(z[-1] - ground[-1]), 2))
    return DeckProfile(st, z, ground, source, round(share, 4), round(clipped, 4), steps)


def grade_envelope(st: FloatArray, z: FloatArray, grade: float) -> FloatArray:
    """The largest profile below ``z`` whose slope never exceeds ``grade``:
    ``min_j z_j + grade * |s - s_j|``."""
    return np.asarray((z[None, :] + grade * np.abs(st[:, None] - st[None, :])).min(axis=1))


def low_zone(
    line: BaseGeometry, profile: DeckProfile, width_m: float, below_m: float
) -> BaseGeometry:
    """Plan footprint of the deck where it is less than ``below_m`` above the DEM.

    Ground roads are cut there, so they do not z-fight with a deck end that lies on
    the ground; under the higher middle of a deck they stay.
    """
    low = (profile.z - profile.ground) < below_m
    pieces = []
    st = profile.stations
    i = 0
    while i < len(st):
        if not low[i]:
            i += 1
            continue
        j = i
        while j + 1 < len(st) and low[j + 1]:
            j += 1
        a = st[i - 1] if i > 0 else 0.0
        b = st[j + 1] if j + 1 < len(st) else st[-1]
        a = (st[i] + a) / 2 if i > 0 else 0.0
        b = (st[j] + b) / 2 if j + 1 < len(st) else st[-1]
        if b > a:
            pieces.append(substring(line, a, b))
        i = j + 1
    if not pieces:
        return shapely.Polygon()
    return shapely.union_all(
        [shapely.buffer(p, width_m / 2, cap_style="flat", join_style="round") for p in pieces]
    )


def profile_sampler(
    line_wkb: str, stations: list[float], z: list[float], offset: float
) -> Callable[[Any, Any], FloatArray]:
    """``(x, y) -> deck height - offset`` by projecting onto the centreline.

    The drape adds ``offset`` back, so the deck top lies on the profile.
    """
    line = shapely.from_wkb(bytes.fromhex(line_wkb))
    st, zz = np.asarray(stations), np.asarray(z)

    def f(x: Any, y: Any) -> FloatArray:
        s = shapely.line_locate_point(line, shapely.points(np.asarray(x), np.asarray(y)))
        return np.asarray(np.interp(s, st, zz) - offset, dtype=np.float64)

    return f


def skirt(
    xyz: FloatArray,
    tris: IndexArray,
    outline: BaseGeometry,
    depth: float,
    tol: float = 1e-3,
) -> tuple[FloatArray, IndexArray]:
    """Side walls and underside of a deck piece, as one mesh with its own vertices.

    Walls hang ``depth`` below the boundary edges of the top that lie on ``outline``
    (the whole deck's boundary), so pieces cut along tile edges get no inner walls.
    Each wall quad has its own four vertices (flat shading). The underside is the top
    shifted down by ``depth`` and turned over.
    """
    if not len(tris):
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    e = np.concatenate([tris[:, [0, 1]], tris[:, [1, 2]], tris[:, [2, 0]]])
    key = np.sort(e, axis=1)
    _, inv, counts = np.unique(key, axis=0, return_inverse=True, return_counts=True)
    border = e[counts[inv.ravel()] == 1]
    mid = (xyz[border[:, 0], :2] + xyz[border[:, 1], :2]) / 2
    ring = outline.boundary
    on = shapely.distance(ring, shapely.points(mid[:, 0], mid[:, 1])) < tol
    border = border[on]
    a, b = xyz[border[:, 0]], xyz[border[:, 1]]
    down = np.array([0.0, 0.0, depth])
    quads = np.stack([a, b, b - down, a - down], axis=1).reshape(-1, 3)
    base = np.arange(len(border)) * 4
    # Top triangles are CCW from above, so a border edge a->b has the deck on its left:
    # the outward wall is a, a-down, b-down, b.
    walls = np.concatenate(
        [
            np.column_stack([base, base + 3, base + 2]),
            np.column_stack([base, base + 2, base + 1]),
        ]
    )
    bottom = xyz - down
    under = tris[:, ::-1] + len(quads)
    return np.concatenate([quads, bottom]), np.concatenate([walls, under]).astype(np.int64)


def extend_decks(
    line: BaseGeometry,
    parts: list[Part],
    end_height: Callable[[Part], tuple[float, float, float, float]],
    dem: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
    min_length_m: float = 0.5,
    dsm: Callable[[Any, Any], FloatArray] | None = None,
) -> list[Part]:
    """Move deck ends that stop short of the abutment (ADR 0020).

    Overture's bridge range often ends a few metres before the bank, where the DSM
    still sees the deck. ``end_height(part)`` gives (start z, end z, start step, end
    step): the measured deck height and its height above the DEM at both ends. An end
    more than ``end_pin_m`` above the DEM is moved outward along the segment, 1 m at a
    time, up to ``max_extend_m``, to the first point where the DEM is within
    ``end_pin_m`` of the deck end; it never runs into another deck or tunnel. The
    ground parts are what is left of the segment.

    Where the DEM dips under the abutment and never meets the deck within reach (the
    Hopetoun Street bridge, review on #18), ``dsm`` gives a second test: the end moves,
    up to twice ``max_extend_m``, to where the DSM is back on the DEM, if the ramp down
    to it is no steeper than ``max_grade``; the deck profile then follows the DSM down.
    """
    if line.geom_type != "LineString" or not any(p.kind == DECK for p in parts):
        return parts
    length = float(line.length)
    pin, reach = float(cfg["end_pin_m"]), float(cfg["max_extend_m"])
    fixed: list[list[Any]] = sorted(
        ([p.kind, p.start * length, p.end * length, p.level, 0.0, 0.0] for p in parts
         if p.kind != GROUND),
        key=lambda t: t[1],
    )  # fmt: skip
    for i, sp in enumerate(fixed):
        if sp[0] != DECK:
            continue
        part = next(p for p in parts if p.kind == DECK and abs(p.start * length - sp[1]) < 1e-6)
        z0, z1, h0, h1 = end_height(part)
        for end, z_end, h in ((0, z0, h0), (1, z1, h1)):
            if h <= pin:
                continue
            if end == 1:
                limit = min(
                    length, sp[2] + reach, fixed[i + 1][1] if i + 1 < len(fixed) else length
                )
                ss = np.arange(sp[2] + 1.0, limit + 1e-9, 1.0)
            else:
                limit = max(0.0, sp[1] - reach, fixed[i - 1][2] if i > 0 else 0.0)
                ss = np.arange(sp[1] - 1.0, limit - 1e-9, -1.0)
            if not len(ss):
                continue
            pts = shapely.line_interpolate_point(line, ss)
            ok = np.nonzero(dem(shapely.get_x(pts), shapely.get_y(pts)) >= z_end - pin)[0]
            if not len(ok) and dsm is not None:
                base = sp[2] if end == 1 else sp[1]
                far = np.arange(1.0, 2 * reach + 1e-9, 1.0)
                far = base + far if end == 1 else base - far
                if end == 1:
                    far = far[far <= (fixed[i + 1][1] if i + 1 < len(fixed) else length)]
                else:
                    far = far[far >= (fixed[i - 1][2] if i > 0 else 0.0)]
                if len(far):
                    fp = shapely.line_interpolate_point(line, far)
                    fx, fy = shapely.get_x(fp), shapely.get_y(fp)
                    g = dem(fx, fy)
                    on_ground = np.abs(dsm(fx, fy) - g) <= pin
                    grade = (z_end - g) / np.abs(far - base)
                    hit = np.nonzero(on_ground & (grade <= float(cfg["max_grade"])))[0]
                    if len(hit):
                        ss, ok = far, hit[:1]
            if len(ok):
                s_new = float(ss[ok[0]])
                if end == 1:
                    sp[5], sp[2] = s_new - sp[2], s_new
                else:
                    sp[4], sp[1] = sp[1] - s_new, s_new
    out: list[Part] = []
    cursor = 0.0

    def add(kind: str, a: float, b: float, level: int, ext: tuple[float, float]) -> None:
        if b - a < min_length_m:
            return
        piece = substring(line, a, b)
        if piece.geom_type == "LineString":
            out.append(Part(kind, piece, a / length, b / length, level, ext))

    for kind, a, b, level, e0, e1 in fixed:
        add(GROUND, cursor, a, 0, (0.0, 0.0))
        add(kind, a, b, level, (round(e0, 2), round(e1, 2)))
        cursor = b
    add(GROUND, cursor, length, 0, (0.0, 0.0))
    return out
