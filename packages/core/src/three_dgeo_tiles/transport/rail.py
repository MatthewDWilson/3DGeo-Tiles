# SPDX-License-Identifier: AGPL-3.0-or-later
"""Railway geometry for the ``transport`` stage (ADR 0024).

A railway cannot change level quickly. A rail segment therefore does not follow the
terrain drape like a road; its bed follows one **rail profile** along the whole
segment, on the ground and on bridge decks alike:

1. Stations every ``station_m`` along the centreline (inside the AOI halo). At each,
   the highest of five ground samples across the middle of the bed; the ground is
   max(LiDAR DEM, rendered L3 terrain), the surface the drape keeps clear of.
2. Dips under the track (a river, an underpass, a drain) are spanned: a grey-scale
   closing ``span_m`` long finds stations more than ``dip_m`` below the closed line,
   and each run of them is replaced by a straight line between the ground on either
   side.
3. A running median over ``median_window`` stations removes isolated spikes (the
   ends are extended by point reflection, so a steady grade is kept to the end).
4. The profile is the **upper envelope** of the result with slope ``max_grade``:
   ``max_j z_j - grade * |s - s_j|``. It never lies below the ground under the bed and
   its grade never exceeds ``max_grade``.

Bridge decks of a rail segment take their profile from the rail profile, not from the
DSM. Every rail piece gets a skirt, so where the bed spans a dip it is a solid
embankment or deck, not a floating strip.

On the bed: sleepers (rectangles across the track, every ``sleeper.spacing_m``) and
two rails (strips half the gauge either side of the centreline), each lifted a fixed
height above the bed, the rails above the sleepers.
"""

from __future__ import annotations

from collections.abc import Callable, Mapping
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from scipy import ndimage
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.surfaces import polygonal, surface_height_at, triangulate
from three_dgeo_tiles.transport.bridges import DeckProfile

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]


def _lines(geom: BaseGeometry) -> list[shapely.LineString]:
    merged = shapely.line_merge(geom) if geom.geom_type == "MultiLineString" else geom
    return [g for g in getattr(merged, "geoms", [merged]) if not g.is_empty and g.length > 0]


def _class_value(table: Mapping[str, Any], row: Mapping[str, Any]) -> float:
    return float(table.get(str(row.get("class")), table["default"]))


def upper_envelope(st: FloatArray, z: FloatArray, grade: float) -> FloatArray:
    """The smallest profile above ``z`` whose slope never exceeds ``grade``."""
    return np.asarray((z[None, :] - grade * np.abs(st[:, None] - st[None, :])).max(axis=1))


def _reflect(v: FloatArray, h: int) -> FloatArray:
    """``v`` extended by ``h`` samples at each end by point reflection."""
    return np.concatenate([2 * v[0] - v[h:0:-1], v, 2 * v[-1] - v[-2 : -h - 2 : -1]])


def running_median(v: FloatArray, window: int) -> FloatArray:
    """Centred running median; the ends are extended by point reflection."""
    h = min(window // 2, len(v) - 1)
    if h < 1:
        return v.copy()
    return np.asarray(ndimage.median_filter(_reflect(v, h), size=2 * h + 1)[h:-h])


def span_dips(z: FloatArray, span: int, dip_m: float) -> FloatArray:
    """Replace each run of stations more than ``dip_m`` below the grey-scale closing
    (``span`` stations) by a straight line between its neighbours."""
    if span < 3 or len(z) < 3:
        return z.copy()
    h = min(span // 2, len(z) - 1)
    closed = ndimage.grey_closing(_reflect(z, h), size=2 * h + 1, mode="nearest")[h:-h]
    dip = closed - z > dip_m
    dip = ndimage.binary_dilation(dip)  # the bank stations at the edge of a dip too
    if not dip.any() or dip.all():
        return z.copy()
    idx = np.arange(len(z))
    return np.asarray(np.interp(idx, idx[~dip], z[~dip]), dtype=np.float64)


def rail_profile(
    line: BaseGeometry,
    width_m: float,
    dem: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
) -> list[dict[str, Any]]:
    """The rail profile of one segment (module docstring), one entry per connected
    part of ``line``: ``{"line": wkb hex, "stations": [...], "z": [...], "ground":
    [...]}``. Parts without any ground sample are left out (they drape as roads)."""
    step, grade = float(cfg["station_m"]), float(cfg["max_grade"])
    out = []
    for ln in _lines(line):
        length = float(ln.length)
        n = max(int(np.ceil(length / step)), 1)
        st = np.linspace(0.0, length, n + 1)
        centre = shapely.line_interpolate_point(ln, st)
        cx, cy = shapely.get_x(centre), shapely.get_y(centre)
        ahead = shapely.line_interpolate_point(ln, np.minimum(st + 0.5, length))
        behind = shapely.line_interpolate_point(ln, np.maximum(st - 0.5, 0.0))
        dx = shapely.get_x(ahead) - shapely.get_x(behind)
        dy = shapely.get_y(ahead) - shapely.get_y(behind)
        norm = np.hypot(dx, dy)
        norm[norm == 0] = 1.0
        nx, ny = -dy / norm, dx / norm
        offs = np.linspace(-width_m / 4, width_m / 4, 5)
        xs = cx[:, None] + nx[:, None] * offs[None, :]
        ys = cy[:, None] + ny[:, None] * offs[None, :]
        vals = np.asarray(dem(xs.ravel(), ys.ravel()), dtype=np.float64).reshape(xs.shape)
        with np.errstate(all="ignore"):
            good = np.isfinite(vals).any(axis=1)
            if not good.any():
                continue
            raw = np.full(len(st), np.nan)
            raw[good] = np.nanmax(vals[good], axis=1)
        ground = np.interp(st, st[good], raw[good])
        span = round(float(cfg["span_m"]) / step) | 1
        z = span_dips(ground, span, float(cfg["dip_m"]))
        z = running_median(z, int(cfg["median_window"]))
        z = upper_envelope(st, z, grade)
        out.append(
            {
                "line": shapely.to_wkb(ln, hex=True),
                "stations": [round(float(s), 3) for s in st],
                "z": [round(float(v), 3) for v in z],
                "ground": [round(float(v), 3) for v in ground],
            }
        )
    return out


def _ramp(st: FloatArray, delta: float, at_start: bool, length: float) -> FloatArray:
    """``delta`` at one end of a profile, falling linearly to 0 over ``length``."""
    d = st if at_start else st[-1] - st
    return delta * np.clip(1.0 - d / max(length, 1e-9), 0.0, 1.0)


def join_profiles(
    profiles: Mapping[str, list[dict[str, Any]]], cfg: Mapping[str, Any]
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, Any]]:
    """Rail profiles that meet at a join with one height there (ADR 0024 amendment).

    Each segment's profile is smoothed on its own, so where two segments meet their
    ends can differ by metres (Basel: 4.5 m), and the beds and rails step. A part's end
    within ``join_m`` of another part is a join:
    - on the other part's interior (a branch at a switch), the end takes the main line's
      height there, unless the two differ by more than ``branch_step_max_m``: that is
      most likely a line crossing another at a different level, and is left alone;
    - at other parts' ends only, all those ends take their mean height.
    Each moved end is ramped back into its own profile over ``blend_m``, or longer so
    the ramp adds at most half of ``max_grade``, and at most half the part's length (a
    short part between two joins takes the straight line between their heights).
    Returns the profiles (same layout) and counts for the QA."""
    tol = float(cfg.get("join_m", 0.5))
    blend = float(cfg.get("blend_m", 60.0))
    grade = float(cfg["max_grade"])
    branch_max = float(cfg.get("branch_step_max_m", 1.5))
    parts = [(fid, i, p) for fid in sorted(profiles) for i, p in enumerate(profiles[fid])]
    lines = [shapely.from_wkb(bytes.fromhex(p["line"])) for _, _, p in parts]
    st = [np.asarray(p["stations"], dtype=np.float64) for _, _, p in parts]
    zs = [np.asarray(p["z"], dtype=np.float64) for _, _, p in parts]
    tree = shapely.STRtree(lines)
    ends: list[tuple[int, bool]] = [(k, e) for k in range(len(parts)) for e in (True, False)]
    pts = [shapely.Point(lines[k].coords[0 if e else -1]) for k, e in ends]
    target: dict[tuple[int, bool], float] = {}
    apart = 0
    groups: dict[tuple[int, bool], list[tuple[int, bool]]] = {}
    for (k, e), pt in zip(ends, pts, strict=True):
        near = [int(j) for j in tree.query(pt, predicate="dwithin", distance=tol) if int(j) != k]
        if not near:
            continue
        main = None
        for j in sorted(near):
            s = float(lines[j].project(pt))
            if tol < s < float(lines[j].length) - tol:  # on j's interior
                main = float(np.interp(s, st[j], zs[j]))
                break
        if main is not None:
            if abs(main - float(zs[k][0 if e else -1])) <= branch_max:
                target[(k, e)] = main
            else:
                apart += 1  # most likely lines at different levels crossing: left alone
            continue
        mates = [(j, f) for j in near for f in (True, False)
                 if pts[ends.index((j, f))].distance(pt) <= tol]  # fmt: skip
        groups[(k, e)] = sorted({(k, e), *mates})
    for members in {tuple(v) for v in groups.values()}:
        if any(m in target for m in members):
            continue  # a branch end already joined to a main line
        mean = float(np.mean([zs[j][0 if f else -1] for j, f in members]))
        for m in members:
            target[m] = mean
    steps = []
    moved = 0
    for (k, e), z_to in sorted(target.items()):
        delta = z_to - float(zs[k][0 if e else -1])
        steps.append(abs(delta))
        if abs(delta) < 1e-3:
            continue
        length = min(max(blend, 2.0 * abs(delta) / grade), float(st[k][-1]) / 2)
        zs[k] = zs[k] + _ramp(st[k], delta, e, length)
        moved += 1
    out: dict[str, list[dict[str, Any]]] = {
        fid: [dict(p) for p in v] for fid, v in profiles.items()
    }
    for (fid, i, _), z in zip(parts, zs, strict=True):
        out[fid][i]["z"] = [round(float(v), 3) for v in z]
    stats = {
        "joins": len(target),
        "ends_moved": moved,
        "step_max_m": round(max(steps, default=0.0), 3),
        "branch_ends_left_apart": apart,
    }
    return out, stats


def profile_sampler(
    parts: list[dict[str, Any]], offset: float = 0.0
) -> Callable[[Any, Any], FloatArray]:
    """``(x, y) -> rail profile height - offset``: each point is projected onto the
    nearest part of the profile's centreline."""
    lines = [shapely.from_wkb(bytes.fromhex(p["line"])) for p in parts]
    data = [(np.asarray(p["stations"]), np.asarray(p["z"])) for p in parts]

    def f(x: Any, y: Any) -> FloatArray:
        pts = shapely.points(np.asarray(x, dtype=np.float64), np.asarray(y, dtype=np.float64))
        if len(lines) == 1:
            k = np.zeros(len(pts), dtype=np.int64)
        else:
            k = np.argmin(np.stack([shapely.distance(ln, pts) for ln in lines]), axis=0)
        out = np.empty(len(pts))
        for j, (ln, (st, z)) in enumerate(zip(lines, data, strict=True)):
            sel = k == j
            if sel.any():
                s = shapely.line_locate_point(ln, pts[sel])
                out[sel] = np.interp(s, st, z)
        return out - offset

    return f


def deck_profile_from_rail(
    line: BaseGeometry,
    parts: list[dict[str, Any]],
    dem: Callable[[Any, Any], FloatArray],
    station_m: float,
) -> DeckProfile:
    """A bridge part of a rail segment: its deck follows the rail profile."""
    length = float(line.length)
    st = np.linspace(0.0, length, max(int(np.ceil(length / station_m)), 1) + 1)
    pts = shapely.line_interpolate_point(line, st)
    x, y = shapely.get_x(pts), shapely.get_y(pts)
    z = profile_sampler(parts)(x, y)
    ground = np.asarray(dem(x, y), dtype=np.float64)
    ground = np.where(np.isfinite(ground), ground, z)
    steps = (round(float(z[0] - ground[0]), 2), round(float(z[-1] - ground[-1]), 2))
    return DeckProfile(st, z, ground, "rail_profile", 1.0, 0.0, steps)


def profile_stats(parts: list[dict[str, Any]]) -> dict[str, float]:
    """Grade and height above the ground of a rail profile (for QA)."""
    grades, lift = [0.0], [0.0]
    for p in parts:
        st, z, g = (np.asarray(p[k]) for k in ("stations", "z", "ground"))
        if len(st) > 1:
            grades.append(float(np.max(np.abs(np.diff(z) / np.diff(st)))))
        lift.append(float(np.max(z - g)))
    return {"max_grade": round(max(grades), 5), "max_above_ground_m": round(max(lift), 3)}


def rail_strips(line: BaseGeometry, row: Mapping[str, Any], cfg: Mapping[str, Any]) -> BaseGeometry:
    """The two rails of a rail segment: strips ``rail_width_m`` wide, centred half the
    class gauge either side of ``line``, flat-ended."""
    rc = cfg["rail"]
    gauge = _class_value(rc["gauge_m"], row)
    half = float(rc["rail_width_m"]) / 2
    parts = []
    for ln in getattr(line, "geoms", [line]):
        for side in (gauge / 2, -gauge / 2):
            off = shapely.offset_curve(ln, side, join_style="round")
            if not off.is_empty:
                parts.append(shapely.buffer(off, half, cap_style="flat", join_style="round"))
    return polygonal(shapely.union_all(parts)) if parts else shapely.Polygon()


def sleepers(line: BaseGeometry, row: Mapping[str, Any], cfg: Mapping[str, Any]) -> BaseGeometry:
    """Sleepers of a rail segment: rectangles ``length`` across the track and
    ``width_m`` along it, every ``spacing_m``, perpendicular to the local direction."""
    sc = cfg["rail"]["sleeper"]
    spacing, w = float(sc["spacing_m"]), float(sc["width_m"]) / 2
    half = _class_value(sc["length_m"], row) / 2
    rects = []
    for ln in _lines(line):
        length = float(ln.length)
        if length < 2 * w:
            continue
        n = int(np.floor((length - 2 * w) / spacing))
        st = w + np.arange(n + 1) * spacing + ((length - 2 * w) - n * spacing) / 2
        c = shapely.line_interpolate_point(ln, st)
        a = shapely.line_interpolate_point(ln, np.minimum(st + w, length))
        b = shapely.line_interpolate_point(ln, np.maximum(st - w, 0.0))
        cx, cy = shapely.get_x(c), shapely.get_y(c)
        tx, ty = shapely.get_x(a) - shapely.get_x(b), shapely.get_y(a) - shapely.get_y(b)
        norm = np.hypot(tx, ty)
        norm[norm == 0] = 1.0
        tx, ty = tx / norm, ty / norm
        nx, ny = -ty, tx
        corners = np.stack(
            [
                np.column_stack(
                    [cx + sx * w * tx + sy * half * nx, cy + sx * w * ty + sy * half * ny]
                )
                for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1))
            ],
            axis=1,
        )
        rects.extend(shapely.polygons(corners))
    return shapely.MultiPolygon(rects) if rects else shapely.Polygon()


def on_surface(
    geom: BaseGeometry, xyz: FloatArray, tris: IndexArray, lift: float, segment_m: float = 1.0
) -> tuple[FloatArray, IndexArray]:
    """Triangulate ``geom`` and set it ``lift`` above the draped surface (xyz, tris);
    triangles off the surface are dropped."""
    if geom.is_empty or not len(tris):
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    surf = triangulate(geom, segment_m=segment_m, steiner_m=10.0)
    if not len(surf.tris):
        return np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64)
    z = surface_height_at(xyz, tris, surf.xy[:, 0], surf.xy[:, 1]) + lift
    ok = np.isfinite(z)
    keep = ok[surf.tris].all(axis=1)
    return np.column_stack([surf.xy, np.where(ok, z, 0.0)]), surf.tris[keep]
