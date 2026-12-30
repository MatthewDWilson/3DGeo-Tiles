# SPDX-License-Identifier: AGPL-3.0-or-later
"""Facade templates fitted to the walls (Phase 2 plan C3, ADR 0078).

The facade texture is one bay by one storey. Before this module, ``u`` ran in metres
along each wall from an arbitrary origin, so windows were cut at corners and walls
ended in part-bays. Here each wall face gets a whole number of bays and each building
a whole number of storeys up to its eaves, and party walls (within reach of another
footprint) get no openings, in whole bays: their texture coordinates sit on a plain
patch of the texture.

Everything works in the building's local region-CRS frame (metres), on wall triangles
``(k, 3, 3)``. Pure functions; the caller decides which tiles are textured (near LOD).
"""

from __future__ import annotations

import itertools
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely
from shapely.geometry.base import BaseGeometry

FloatArray = npt.NDArray[np.float64]

#: Defaults of ``buildings.walls`` in config/pipeline.yml.
DEFAULTS: Mapping[str, Any] = {
    "fit": True,
    "party_tol_m": 0.5,  # footprints this close share a wall (as the archetypes' adjacency)
    "party_reach_m": 0.75,  # a wall this close to a shared outline is a party wall there
    "party_bay_share": 0.25,  # a bay with at least this share of it shared has no window
    "face_angle_deg": 2.0,  # wall triangles in one face: direction within this
    "face_offset_m": 0.25,  # ... and plane offset within this
    "min_bay_share": 0.5,  # faces shorter than this share of a bay have no window
    "min_eaves_share": 0.6,  # faces lower than this share of a storey don't set the eaves
    "vertical_max_nz": 0.3,  # |normal z| above this is not a wall (floors, roof slivers)
    # Gable ends (ADR 0146): off here; the buildings stage turns it on with a style pack.
    "gable_plain": False,  # the wall above the eaves of a gable end has no window
    "gable_min_rise_m": 0.5,  # a sloping top edge rises at least this ...
    "gable_min_slope_deg": 10.0,  # ... at an angle between this ...
    "gable_max_slope_deg": 80.0,  # ... and this
    # A window that a wall's top would cut: with at least this share of a storey under
    # the top, the whole window is fitted into it, and with less there is none.
    "top_fit_share": 0.65,
    # The cut goes on the storey line at or below the eaves, so no window row is cut
    # through and none reaches above the eaves.
    # A gable keeps its windows where the roof is most of the wall's height and steep
    # (the owner's direction, hub #65, 28 December 2026): the roof's share of the
    # face's height above this, at a pitch of at least this.
    "gable_keep_roof_share": 0.5,
    "gable_keep_min_pitch_deg": 35.0,
}

#: Bump when the fit or the party walls change (:func:`_fit`, :func:`_party_runs`), so
#: the buildings fingerprint moves (ADR 0078). 2: party walls plain in whole bays, and
#: low faces no longer set the storeys.
WALLS_VERSION = "2"

#: Bump when the gable or wall-top rule of :func:`split_walls` changes, so the buildings
#: fingerprint moves (ADR 0146).
GABLE_VERSION = "7"  # 3: no window above the eaves or cut at a gable's side; 7: wall tops

#: Why a wall triangle is plain (:func:`split_walls`).
PLAIN_GABLE, PLAIN_PARTY, PLAIN_TOP = 1, 2, 3
#: Not plain: the top storey of a wall, its window drawn to the height that is there.
FITTED_TOP = 4


def blank_uv(pattern: str, window: float, window_h: float = 0.5) -> tuple[float, float]:
    """A (u, v) texture coordinate on plain wall of a facade texture (no window, rib or
    line), as used by the mesh (v negated: ``v_mesh = -v_texture``)."""
    if pattern == "punched":
        u, v = max(0.02, (1 - window) / 4), 0.12  # left margin, below the sill
    elif pattern == "glazed":
        u, v = 0.25, max(0.02, (0.55 - window / 2) / 2)  # spandrel below the band
    elif pattern == "cladding":
        u, v = 1 / 16, 0.45  # between two ribs, above the base course, below the windows
    elif pattern == "stands":
        u, v = 0.5, 0.25  # above the plinth, below the slab line
    else:
        raise ValueError(f"unknown facade pattern {pattern!r}")
    return float(u), float(-v)


def party_lines(footprints: Sequence[BaseGeometry], tol_m: float) -> list[BaseGeometry | None]:
    """For each footprint, the part of its outline within ``tol_m`` of another
    footprint (its party walls), or None."""
    n = len(footprints)
    out: list[BaseGeometry | None] = [None] * n
    if not n:
        return out
    geoms = np.asarray(footprints, dtype=object)
    tree = shapely.STRtree(geoms)
    pairs = tree.query(geoms, predicate="dwithin", distance=tol_m)
    nbrs: dict[int, list[int]] = {}
    for i, j in zip(pairs[0].tolist(), pairs[1].tolist(), strict=True):
        if i != j:
            nbrs.setdefault(i, []).append(j)
    for i, js in nbrs.items():
        ring = geoms[i].boundary
        if ring.length <= 0:
            continue
        near = shapely.union_all([shapely.buffer(geoms[j], tol_m) for j in js])
        shared = shapely.intersection(ring, near)
        out[i] = None if shared.is_empty else shared
    return out


def _faces(
    tri: FloatArray, t: FloatArray, angle_deg: float, offset_m: float, gap_m: float = 0.05
) -> npt.NDArray[np.int64]:
    """A face label per wall triangle: triangles whose horizontal direction and plane
    offset agree within the tolerances, and that touch along the wall (within
    ``gap_m``), share a label."""
    ang = np.degrees(np.arctan2(t[:, 1], t[:, 0])) % 360.0
    nh = np.column_stack([t[:, 1], -t[:, 0]])  # horizontal normal
    off = np.einsum("ki,ki->k", tri[:, 0, :2], nh)
    keys = np.column_stack([np.round(ang / angle_deg), np.round(off / offset_m)])
    keys[keys[:, 0] == round(360.0 / angle_deg), 0] = 0  # 360 deg is 0 deg
    _, plane = np.unique(keys, axis=0, return_inverse=True)
    plane = np.asarray(plane).reshape(-1)
    # Split each plane where its triangles leave a gap along the wall (two collinear
    # walls of one building, e.g. either side of a recess, are two faces).
    s = np.einsum("kvi,ki->kv", tri[:, :, :2], t)
    lo, hi = s.min(axis=1), s.max(axis=1)
    label = np.empty(len(tri), dtype=np.int64)
    nxt = 0
    for p in range(int(plane.max()) + 1):
        members = np.flatnonzero(plane == p)
        members = members[np.argsort(lo[members], kind="stable")]
        reach = -np.inf
        for m in members:
            if lo[m] > reach + gap_m:
                nxt += 1
            label[m] = nxt - 1
            reach = max(reach, hi[m])
    return label


@dataclass(frozen=True)
class WallFace:
    """One wall face as :func:`fitted_wall_uv` fits it: the triangles in one plane
    that touch along the wall."""

    #: Indices of the face's triangles in the input.
    triangles: npt.NDArray[np.int64]
    #: Unit direction along the wall (x, y) and the outward horizontal normal.
    along: tuple[float, float]
    normal: tuple[float, float]
    #: The face's extent along ``along`` (the projection of x, y on it), in metres.
    lo: float
    hi: float
    #: The plane's offset along ``normal``, so a point of the face at ``s`` is
    #: ``s * along + offset * normal``.
    offset: float
    #: Highest point of the face.
    top: float
    #: Whole bays across the face; 0 where the face is too short for a window.
    bays: int

    @property
    def length(self) -> float:
        return self.hi - self.lo


@dataclass(frozen=True)
class WallFit:
    """The fit of a building's walls (ADR 0078): its faces, and the storeys up to the
    eaves. ``v_scale`` is storeys per metre of height above the base."""

    faces: tuple[WallFace, ...]
    eaves_m: float
    storeys: int
    v_scale: float


def _fit(
    tri: FloatArray, base: float, bay_m: float, storey_m: float, cfg: Mapping[str, Any]
) -> tuple[WallFit | None, FloatArray, FloatArray]:
    """The fit of ``tri``, with each triangle's along-wall coordinates ``s`` (k, 3) and
    heights ``z`` (k, 3). No fit (None) where no triangle is vertical."""
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    norm = np.linalg.norm(n, axis=1)
    nz = np.abs(n[:, 2]) / np.where(norm > 1e-12, norm, 1.0)
    t = np.column_stack([-n[:, 1], n[:, 0]])
    tl = np.linalg.norm(t, axis=1, keepdims=True)
    t = np.where(tl > 1e-9, t / np.where(tl > 1e-9, tl, 1.0), [1.0, 0.0])
    s = np.einsum("kvi,ki->kv", tri[:, :, :2], t)
    z = tri[:, :, 2]
    vertical = (nz <= float(cfg["vertical_max_nz"])) & (norm > 1e-12)
    if not vertical.any():
        return None, s, z
    idx = np.flatnonzero(vertical)
    label = _faces(tri[idx], t[idx], float(cfg["face_angle_deg"]), float(cfg["face_offset_m"]))
    count = int(label.max()) + 1
    tops, lengths = [], []
    span: dict[int, tuple[float, float]] = {}
    members: list[npt.NDArray[np.int64]] = []
    for f in range(count):
        sel = idx[label == f]
        members.append(sel)
        lo, hi = float(s[sel].min()), float(s[sel].max())
        span[f] = (lo, hi)
        lengths.append(hi - lo)
        tops.append(float(z[sel].max()))
    # A low face (a step, a wall beside rising ground) is not the eaves: squeezed into
    # it, a storey would repeat up the taller walls as stripes.
    low = base + float(cfg["min_eaves_share"]) * storey_m
    long_tops = [tp for tp, ln in zip(tops, lengths, strict=True) if ln >= bay_m] or tops
    long_tops = [tp for tp in long_tops if tp >= low] or [max(tops)]
    eaves = max(min(long_tops) - base, 1e-6)
    storeys = max(1, round(eaves / storey_m))
    v_scale = storeys / eaves
    min_len = float(cfg["min_bay_share"]) * bay_m
    faces = []
    for f in range(count):
        sel = members[f]
        lo, hi = span[f]
        length = hi - lo
        ax, ay = float(t[sel[0], 0]), float(t[sel[0], 1])
        nx, ny = ay, -ax
        offset = float(tri[sel[0], 0, 0] * nx + tri[sel[0], 0, 1] * ny)
        bays = 0 if length < min_len else max(1, round(length / bay_m))
        faces.append(WallFace(sel, (ax, ay), (nx, ny), lo, hi, offset, tops[f], bays))
    return WallFit(tuple(faces), eaves, storeys, v_scale), s, z


def fitted_wall_spans(
    tri: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    *,
    cfg: Mapping[str, Any] = DEFAULTS,
) -> WallFit | None:
    """The faces, bays and storeys that :func:`fitted_wall_uv` fits to a building's
    wall triangles ``tri`` (k, 3, 3), for code that places things on the window bays
    (balconies). None where the building has no vertical triangle."""
    if not len(tri):
        return None
    return _fit(tri, base, bay_m, storey_m, cfg)[0]


def _outline(s: FloatArray, z: FloatArray) -> BaseGeometry:
    """The outline of a wall face from its triangles (k, 3) along the wall and in height."""
    polys = shapely.polygons(np.stack([s, z], axis=-1))
    return shapely.union_all(shapely.make_valid(shapely.set_precision(polys, 1e-4)))


def _party_runs(
    face: WallFace, party: BaseGeometry, cfg: Mapping[str, Any]
) -> list[tuple[float, float]]:
    """The stretches of ``face`` (along the wall, in whole bays) that are shared with a
    neighbour: the bays with at least ``party_bay_share`` of their width on ``party``,
    the shared outline, where that runs within ``party_reach_m`` of the face's plane.

    A shared stretch no longer than the tolerance the outline was found with is a
    neighbour's corner, not a shared wall, and keeps its window."""
    reach, tol = float(cfg["party_reach_m"]), float(cfg["party_tol_m"])
    ax, ay = np.asarray(face.along), np.asarray(face.normal)
    spans: list[tuple[float, float]] = []
    for part in shapely.get_parts(party):
        xy = shapely.get_coordinates(part)
        s, d = xy @ ax, xy @ ay - face.offset
        for i in range(len(xy) - 1):
            t0, t1 = 0.0, 1.0
            dd = float(d[i + 1] - d[i])
            if abs(dd) < 1e-9:
                if abs(d[i]) > reach:
                    continue
            else:  # the part of the segment within reach of the plane
                a, b = sorted(((-reach - d[i]) / dd, (reach - d[i]) / dd))
                t0, t1 = max(t0, a), min(t1, b)
                if t1 <= t0:
                    continue
            ds = float(s[i + 1] - s[i])
            a, b = sorted((float(s[i]) + t0 * ds, float(s[i]) + t1 * ds))
            a, b = max(a, face.lo), min(b, face.hi)
            if b > a:
                spans.append((a, b))
    shared: list[list[float]] = []
    for a, b in sorted(spans):
        if shared and a <= shared[-1][1] + 0.05:
            shared[-1][1] = max(shared[-1][1], b)
        else:
            shared.append([a, b])
    shared = [r for r in shared if r[1] - r[0] > tol + 0.1]
    bay = face.length / face.bays
    runs: list[tuple[float, float]] = []
    for n in range(face.bays):
        lo, hi = face.lo + n * bay, face.lo + (n + 1) * bay
        on = sum(max(min(b, hi) - max(a, lo), 0.0) for a, b in shared)
        if on < float(cfg["party_bay_share"]) * bay:
            continue
        if runs and abs(runs[-1][1] - lo) < 1e-6:
            runs[-1] = (runs[-1][0], hi)
        else:
            runs.append((lo, hi))
    return runs


def _height_over(outline: BaseGeometry, a: float, b: float, foot: float) -> float:
    """The height of wall above the level ``foot`` over the whole stretch ``a`` to ``b``,
    from the lowest top there; 0 where the wall doesn't start at ``foot`` or its top
    varies by more than a fifth of that height (a step, a slope)."""
    inset = min(0.02, (b - a) / 4)
    tops = []
    for x in np.linspace(a + inset, b - inset, 5):
        line = shapely.LineString([(x, foot + 0.01), (x, foot + 100.0)])
        runs = [g for g in shapely.get_parts(shapely.intersection(outline, line)) if g.length > 0]
        # only the wall that stands on this level: what is above a gap doesn't count
        first = min((shapely.bounds(g) for g in runs), key=lambda e: float(e[1]), default=None)
        if first is None or first[1] > foot + 0.05:
            return 0.0
        tops.append(float(first[3]) - foot)
    return min(tops) if max(tops) - min(tops) <= 0.2 * min(tops) else 0.0


def _cut_tops(
    face: WallFace, outline: BaseGeometry, base: float, storey: float,
    pane: tuple[tuple[float, float], tuple[float, float]],
    skip: Sequence[tuple[float, float]], fit_m: float,
) -> list[tuple[float, float, float, float, float]]:  # fmt: skip
    """The windows of ``face`` that its top edge cuts, as areas (s_lo, s_hi, z_lo, z_hi,
    height) of whole bays, one storey high; neighbouring bays of a storey that are alike
    are one area. ``height`` is what is there of the storey where that is at least
    ``fit_m`` and nearly level over the window, for a window fitted into it, and 0 where
    the area is to be plain. ``pane`` is the part of a bay and of a storey that a window
    takes, and ``skip`` the stretches a gable or party rule already settles."""
    (u0, u1), (v0, v1) = pane
    if v1 - v0 <= 1e-9 or outline.is_empty:
        return []
    bay = face.length / face.bays
    cells = [
        (row, n)
        for row in range(math.ceil((face.top - base) / storey - 1e-6))
        for n in range(face.bays)
        if not any(face.lo + n * bay < b - 1e-6 and face.lo + (n + 1) * bay > a + 1e-6
                   for a, b in skip)
    ]  # fmt: skip
    if not cells:
        return []
    rows, cols = np.asarray(cells, dtype=np.float64).T
    x, y = face.lo + cols * bay, base + rows * storey
    panes = shapely.box(x + u0 * bay, y + v0 * storey, x + u1 * bay, y + v1 * storey)
    grown = outline.buffer(0.01)
    shapely.prepare(grown)
    loose = np.flatnonzero(~shapely.covers(grown, panes))
    out: list[tuple[float, float, float, float, float]] = []
    for i in loose:
        # cut from above (a window cut only from below, at the ground, is left)
        missing = shapely.difference(panes[i], grown)
        head = float(y[i] + v1 * storey)
        if shapely.bounds(missing)[3] < head - 1e-6:
            continue
        if shapely.intersection(panes[i], outline).area < GABLE_MIN_WINDOW_M2:
            continue
        lo, hi, foot = float(x[i]), float(x[i] + bay), float(y[i])
        there = _height_over(outline, lo + u0 * bay, lo + u1 * bay, foot)
        height = there if fit_m <= there <= storey else 0.0
        last = out[-1] if out else None
        if last and last[2] == foot and abs(last[1] - lo) < 1e-6 and abs(last[4] - height) < 0.01:
            out[-1] = (last[0], hi, *last[2:])
        else:
            out.append((lo, hi, foot, foot + storey, height))
    return out


def _gable_zones(
    s: FloatArray, outline: BaseGeometry, z: FloatArray, cfg: Mapping[str, Any]
) -> list[tuple[float, float, float, float]]:
    """The gables of one wall face, as ``(s_lo, s_hi, z_eaves, slope)``: the stretch of
    the face under a run of sloping top edges, the height of the run's lowest end, and
    the steepest edge's rise over run.

    ``s`` and ``z`` (k, 3) are the face's triangles along the wall and in height, and
    ``outline`` their :func:`_outline`. A top
    edge is one on the outline of the face with wall below it. Vertical steps (a tall
    part beside a low wing in one plane) and level tops give no zone, so real storeys
    above a neighbouring part's eaves keep their windows."""
    min_rise = float(cfg["gable_min_rise_m"])
    lo_t = math.tan(math.radians(float(cfg["gable_min_slope_deg"])))
    hi_t = math.tan(math.radians(float(cfg["gable_max_slope_deg"])))
    edges: list[tuple[float, float, float, float]] = []  # s_lo, s_hi, lowest z, slope
    for part in shapely.get_parts(outline):
        if part.geom_type != "Polygon" or part.is_empty:
            continue
        ring = np.asarray(part.exterior.coords)
        for (s0, z0), (s1, z1) in itertools.pairwise(ring):
            ds, dz = abs(s1 - s0), abs(z1 - z0)
            if ds < 1e-6 or not lo_t <= dz / ds <= hi_t:
                continue
            sm, zm = (s0 + s1) / 2, (z0 + z1) / 2
            if not part.contains(shapely.Point(sm, zm - 0.05)):
                continue  # a sloping base (ground), not a top
            edges.append((min(s0, s1), max(s0, s1), min(z0, z1), dz / ds))
    # Edges that follow one another along the wall are one gable (both slopes, or one
    # slope in several pieces).
    zones: list[tuple[float, float, float, float]] = []
    for a, b, zl, sl in sorted(edges):
        if zones and a <= zones[-1][1] + 1e-3:
            p = zones[-1]
            zones[-1] = (p[0], max(p[1], b), min(p[2], zl), max(p[3], sl))
        else:
            zones.append((a, b, zl, sl))
    out = []
    for a, b, zl, sl in zones:
        sel = (s.min(axis=1) < b - 1e-6) & (s.max(axis=1) > a + 1e-6)
        if sel.any() and float(z[sel].max()) - zl >= min_rise:
            out.append((float(a), float(b), float(zl), float(sl)))
    return out


def window_head(pattern: str, window: float, window_h: float = 0.5) -> float:
    """How far up a storey the windows of a facade texture reach, frame included, as a
    share of the storey; 0 for a texture without windows."""
    if pattern == "punched":
        return min(0.30 + window_h, 0.92) + 0.03
    if pattern == "glazed":
        return 0.55 + window / 2
    if pattern == "cladding":
        return 0.90 if window > 0 else 0.0
    if pattern == "stands":
        return 0.0
    raise ValueError(f"unknown facade pattern {pattern!r}")


def cut_triangle(
    tri: FloatArray, value: FloatArray, c: float
) -> tuple[list[FloatArray], list[FloatArray]]:
    """One triangle (3, 3) cut where ``value`` (3,), a number at each corner that
    varies evenly over the triangle (a height, a distance along the wall), equals
    ``c``: its pieces below and above, each a triangle with the winding of ``tri``.
    A triangle wholly on one side comes back whole on that side."""

    def clip(keep_above: bool) -> list[FloatArray]:
        pts: list[FloatArray] = []
        for i in range(3):
            p, q = tri[i], tri[(i + 1) % 3]
            vp, vq = float(value[i]), float(value[(i + 1) % 3])
            p_in = (vp >= c) if keep_above else (vp <= c)
            q_in = (vq >= c) if keep_above else (vq <= c)
            if p_in:
                pts.append(p)
            if p_in != q_in and abs(vq - vp) > 1e-12:
                pts.append(p + (c - vp) / (vq - vp) * (q - p))
        return [np.stack([pts[0], pts[i], pts[i + 1]]) for i in range(1, len(pts) - 1)]

    return clip(False), clip(True)


def _cut(tri: FloatArray, zc: float) -> tuple[list[FloatArray], list[FloatArray]]:
    """One triangle (3, 3) cut by the level ``zc``: its pieces below and above."""
    below, above = cut_triangle(tri, tri[:, 2], zc)
    for piece in below + above:
        piece[np.abs(piece[:, 2] - zc) < 1e-9, 2] = zc
    return below, above


def window_sill(pattern: str, window: float) -> float:
    """How far up a storey the windows of a facade texture start, sill included, as a
    share of the storey (see :func:`window_head`)."""
    if pattern == "punched":
        return 0.27
    if pattern == "glazed":
        return max(0.55 - window / 2 - 0.02, 0.0)
    if pattern == "cladding":
        return 0.80 if window > 0 else 0.0
    if pattern == "stands":
        return 0.0
    raise ValueError(f"unknown facade pattern {pattern!r}")


#: A wall triangle is cut for a gable only where at least this much window (m²) would
#: show in its plain part. At Kaiapoi 0.001 leaves no cut window and adds 18% to the
#: wall triangles; cutting every triangle that reaches a plain area adds 42%.
GABLE_MIN_WINDOW_M2 = 0.001


#: A wall triangle narrower than this (m) is a hairline: measured walls have them
#: along roof edges.
GABLE_HAIRLINE_M = 0.05


def _thin(ts: FloatArray, tz: FloatArray) -> bool:
    """Whether a wall triangle, by its corners along the wall and in height, is a
    hairline: its height over its longest side is under :data:`GABLE_HAIRLINE_M`."""
    twice = abs(float((ts[1] - ts[0]) * (tz[2] - tz[0]) - (tz[1] - tz[0]) * (ts[2] - ts[0])))
    longest = max(
        math.hypot(float(ts[a] - ts[b]), float(tz[a] - tz[b])) for a, b in ((0, 1), (1, 2), (2, 0))
    )
    return longest <= 1e-9 or twice / longest < GABLE_HAIRLINE_M


def _windows(
    lo: float, hi: float, period: float, origin: float, part: tuple[float, float]
) -> list[tuple[float, float]]:
    """The windows that meet the stretch ``lo`` to ``hi``, where windows repeat every
    ``period`` from ``origin`` and take the shares ``part`` of each repeat."""
    if hi - lo <= 1e-6 or part[1] - part[0] <= 1e-9:
        return []
    first = math.floor((lo - origin) / period - part[1] + 1e-9)
    last = math.floor((hi - origin) / period - part[0] - 1e-9)
    out = []
    for n in range(first, last + 1):
        w0, w1 = origin + (n + part[0]) * period, origin + (n + part[1]) * period
        if w0 < hi - 1e-6 and w1 > lo + 1e-6:
            out.append((w0, w1))
    return out


def _window_area(
    ts: FloatArray, tz: FloatArray, area: tuple[float, float, float, float],
    along: list[tuple[float, float]], up: list[tuple[float, float]],
) -> float:  # fmt: skip
    """The window area (m²) of one wall triangle, given by its corners along the wall
    ``ts`` and in height ``tz``, inside the plain ``area`` (s_lo, s_hi, z_lo, z_hi);
    ``along`` and ``up`` are the windows' extents there (:func:`_windows`)."""
    if not along or not up:
        return 0.0
    a2, b2, zc, zt = area
    part = shapely.Polygon(np.stack([ts, tz], axis=-1)).intersection(
        shapely.box(a2, zc, b2, min(zt, float(tz.max()) + 1.0))
    )
    if part.is_empty:
        return 0.0
    panes = shapely.union_all([shapely.box(s0, z0, s1, z1) for s0, s1 in along for z0, z1 in up])
    return float(part.intersection(panes).area)


def window_span(pattern: str, window: float) -> tuple[float, float]:
    """The part of a bay's width that a facade texture's window takes, sill and frame
    included, as shares of the bay; (0, 1) for a texture glazed from side to side."""
    if pattern == "punched":
        half = (1 - window) / 2
        return max(half - 0.06, 0.0), min(1 - half + 0.06, 1.0)
    if pattern in ("glazed", "cladding", "stands"):
        return 0.0, 1.0
    raise ValueError(f"unknown facade pattern {pattern!r}")


def _clear_of_windows(x: float, face: WallFace, span: tuple[float, float], up: bool) -> float:
    """``x`` along ``face``, moved out (``up``: towards the face's end) to the next bay
    line where it would fall across a window; left alone in the wall beside one."""
    bay = face.length / face.bays
    u = (x - face.lo) / bay
    whole = math.floor(u + 1e-9)
    frac = u - whole
    if frac <= span[0] + 1e-9 or frac >= span[1] - 1e-9:
        return x
    line = face.lo + (whole + 1 if up else whole) * bay
    return min(max(line, face.lo), face.hi)


def split_walls(
    tri: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    *,
    party: BaseGeometry | None = None,
    window_head: float = 0.83,
    window_span: tuple[float, float] = (0.0, 1.0),
    window_sill: float = 0.0,
    cfg: Mapping[str, Any] = DEFAULTS,
) -> tuple[FloatArray, npt.NDArray[np.int64], npt.NDArray[np.int8], FloatArray]:
    """A building's wall triangles ``tri`` (k, 3, 3), cut where a plain part of a wall
    begins: the triangles (m, 3, 3), the index of the triangle each came from (m,), and
    why each is plain (m,): :data:`PLAIN_PARTY`, :data:`PLAIN_GABLE`,
    :data:`PLAIN_TOP`, or 0 for a wall with its windows. The last array (m, 2) is for
    the triangles marked :data:`FITTED_TOP`: the foot and height of their storey, for
    :func:`fitted_wall_uv` (0 elsewhere).

    - **Party walls** (ADR 0078): the bays of a face that it shares with a neighbour,
      ``party`` (:func:`_party_runs`), over the whole height of the face.

    With ``gable_plain`` (ADR 0146), also:

    - **Wall tops:** a window that the top of its wall would cut, anywhere but in a
      gable, is fitted whole into the height that is there where that is at least
      ``top_fit_share`` of a storey, and is otherwise made plain, a bay wide and a
      storey high (:func:`_cut_tops`).
    - **Gable ends,** above their eaves. The eaves are each face's own
      (:func:`_gable_zones`), not the building's. The points below are about these.

    - **No window above the eaves.** The cut goes on a storey line of the facade fit,
      so no window row is cut through: the line at or below the eaves, so that a row
      whose windows would reach above the eaves is plain too. Only where the eaves are
      above that row's windows (``window_head``, the share of a storey they reach) does
      the row stay and the cut go on the next line up.
    - **Steep, tall gables keep their windows.** Where the roof is more than
      ``gable_keep_roof_share`` of the face's height at a pitch of at least
      ``gable_keep_min_pitch_deg``, the gable holds real storeys and keeps its rows.
      There a window stays only if the whole of it, frame included, is under the roof
      line; one that the roof would cut is made plain, a bay wide and a storey high.
    - **No window is cut at the side of a gable.** Where a gable covers part of a face,
      the plain area ends upright at the gable's edge if that is in the wall between
      two windows, and otherwise at the next bay line outwards (``window_span``: the
      part of a bay a window takes).
    - **Only triangles that would show a window there are cut.** A triangle whose
      part in the plain area holds less than :data:`GABLE_MIN_WINDOW_M2` of window
      (by the bays, the storeys, ``window_span``, ``window_sill`` and
      ``window_head``) is left whole, with its texture: it shows wall either way.
    - Pieces keep the order and winding of their triangles, so the result is
      deterministic. A building with nothing plain comes back as it was."""
    k = len(tri)
    same = tri, np.arange(k, dtype=np.int64), np.zeros(k, dtype=np.int8), np.zeros((k, 2))
    if party is not None and party.is_empty:
        party = None
    gables = bool(cfg["gable_plain"])
    if not k or not (gables or party is not None):
        return same
    fit, s, z = _fit(tri, base, bay_m, storey_m, cfg)
    if fit is None:
        return same
    # per triangle: the plain areas that reach it, as (s_lo, s_hi, z_lo, z_hi, along-wall
    # axis, why); a gable's plain area has no top (inf), a cut window's is its storey
    zone_of: dict[int, list[tuple[float, float, float, float, tuple[float, float], int]]] = {}
    all_plain: dict[int, int] = {}  # triangles wholly in a plain area, and why
    keep_share = float(cfg["gable_keep_roof_share"])
    keep_slope = math.tan(math.radians(float(cfg["gable_keep_min_pitch_deg"])))
    rows_of = (window_sill, window_head)
    storey = 1 / fit.v_scale
    # what a mark says: the reason, and a fitted storey's foot and height
    kinds_of: list[tuple[int, float, float]] = [(0, 0.0, 0.0)]

    def mark(face: WallFace, a2: float, b2: float, zc: float, zt: float, why: int,
             height: float = 0.0) -> None:  # fmt: skip
        """Note the triangles of ``face`` that the area reaches."""
        kind = (why, zc if height else 0.0, height)
        if kind not in kinds_of:
            kinds_of.append(kind)
        code = kinds_of.index(kind)
        # a fitted window starts lower in the storey than the one it replaces
        part = (window_sill * height / storey, 1.0) if height else rows_of
        bay = face.length / face.bays
        for i in face.triangles:
            s0, s1 = max(float(s[i].min()), a2), min(float(s[i].max()), b2)
            lo_i, top_i = max(float(z[i].min()), zc), min(float(z[i].max()), zt)
            if s1 - s0 <= 1e-6 or top_i - lo_i <= 1e-6:
                continue
            # (a zone's ends are on the 0.1 mm grid of :func:`_gable_zones`)
            if (
                float(s[i].min()) >= a2 - 2e-4
                and float(s[i].max()) <= b2 + 2e-4
                and float(z[i].min()) >= zc - 1e-6
                and float(z[i].max()) <= zt + 1e-6
            ):  # wholly in the plain area: plain as it is, at no cost
                all_plain.setdefault(int(i), code)
                continue
            # wall either way where no window would show: leave the triangle whole
            shown = _window_area(
                s[i], z[i], (a2, b2, zc, zt),
                _windows(s0, s1, bay, face.lo, window_span),
                _windows(lo_i, top_i, storey, base, part),
            )  # fmt: skip
            # (a hairline triangle holds next to no window but draws a line through
            # the ones beside it, so it is always cut)
            if shown >= GABLE_MIN_WINDOW_M2 or _thin(s[i], z[i]):
                zone_of.setdefault(int(i), []).append((a2, b2, zc, zt, face.along, code))

    for face in fit.faces:
        if not face.bays:
            continue
        sel = face.triangles
        settled = _party_runs(face, party, cfg) if party is not None else []
        for a2, b2 in settled:  # from below the wall's foot to over its top
            mark(face, a2, b2, base - 1.0, math.inf, PLAIN_PARTY)
        if not gables:
            continue
        shape = _outline(s[sel], z[sel])
        for a, b, z0, slope in _gable_zones(s[sel], shape, z[sel], cfg):
            inside = [i for i in sel if a - 1e-6 <= float(s[i].mean()) <= b + 1e-6]
            if not inside:
                continue
            top = float(z[inside].max())
            if slope >= keep_slope and top - z0 > keep_share * (top - base):
                # mostly roof, and steep: storeys in the roof keep their windows, but
                # only those that are whole under the roof line
                if window_head - window_sill <= 1e-9:
                    continue
                outline = shape.buffer(0.01)
                bay = face.length / face.bays
                first = max(math.floor((a - face.lo) / bay + 1e-9), 0)
                last = min(math.ceil((b - face.lo) / bay - 1e-9), face.bays)
                settled.append((face.lo + first * bay, face.lo + last * bay))
                row0 = math.floor((z0 - base) / storey + 1e-6)
                for n in range(first, last):
                    b0 = face.lo + n * bay
                    w0, w1 = b0 + window_span[0] * bay, b0 + window_span[1] * bay
                    for row in range(row0, math.ceil((top - base) / storey - 1e-6)):
                        r0 = base + row * storey
                        pane = shapely.box(
                            w0, r0 + window_sill * storey, w1, r0 + window_head * storey
                        )
                        if pane.bounds[3] <= z0 + 1e-6 or outline.covers(pane):
                            continue  # below the eaves, or whole under the roof
                        mark(face, b0, b0 + bay, r0, r0 + storey, PLAIN_GABLE)
                continue
            # on a storey line of the facade fit: a cut through a window row leaves slits
            rows = (z0 - base) * fit.v_scale
            whole = math.floor(rows + 1e-6)
            line = whole + 1 if rows - whole >= window_head - 1e-6 else whole
            zc = base + line / fit.v_scale
            if top - zc < 1e-6:
                continue  # the storey line is above this face's top
            # upright ends that cut no window either
            a2 = _clear_of_windows(a, face, window_span, up=False)
            b2 = _clear_of_windows(b, face, window_span, up=True)
            settled.append((a2, b2))
            mark(face, a2, b2, zc, math.inf, PLAIN_GABLE)
        pane = (window_span, rows_of)
        fit_m = float(cfg["top_fit_share"]) * storey_m
        for a2, b2, zc, zt, high in _cut_tops(face, shape, base, storey, pane, settled, fit_m):
            mark(face, a2, b2, zc, zt, FITTED_TOP if high else PLAIN_TOP, high)
    if not zone_of and not all_plain:
        return same

    def area(piece: FloatArray) -> float:
        return float(np.linalg.norm(np.cross(piece[1] - piece[0], piece[2] - piece[0])))

    out: list[FloatArray] = []
    src: list[int] = []
    attic: list[int] = []
    for i in range(k):
        zones = zone_of.get(i)
        if i in all_plain or not zones:
            out.append(tri[i])
            src.append(i)
            attic.append(all_plain.get(i, 0))
            continue
        pieces: list[tuple[FloatArray, int]] = [(tri[i], 0)]
        for a2, b2, zc, zt, (ax, ay), why in zones:
            cut: list[tuple[FloatArray, int]] = []
            for piece, plain in pieces:
                if plain:
                    cut.append((piece, plain))
                    continue
                below, above = _cut(piece, zc)
                cut += [(p, 0) for p in below]
                tops: list[FloatArray] = []
                if math.isfinite(zt):  # a cut attic window: plain up to its storey's head
                    for up in above:
                        under, over = _cut(up, zt)
                        tops += under
                        cut += [(p, 0) for p in over]
                else:
                    tops = above
                for up in tops:  # above the cut: plain between the upright ends
                    left, rest = cut_triangle(up, up[:, 0] * ax + up[:, 1] * ay, a2)
                    cut += [(p, 0) for p in left]
                    for r in rest:
                        mid, right = cut_triangle(r, r[:, 0] * ax + r[:, 1] * ay, b2)
                        cut += [(p, why) for p in mid] + [(p, 0) for p in right]
            pieces = [(p, plain) for p, plain in cut if area(p) >= 1e-9]
        kinds = {plain for _, plain in pieces}
        if len(kinds) == 1:  # all of one kind after all: the triangle whole
            pieces = [(tri[i], kinds.pop())]
        for piece, plain in pieces:
            out.append(piece)
            src.append(i)
            attic.append(plain)
    # A cut leaves new corners on the edges of the triangles beside it, which are not
    # cut (or cut elsewhere). Left so, the two sides round differently when the tile is
    # written and the wall opens in hairline cracks: split those edges at the corners.
    cut_from = {i for i, n in zip(*np.unique(src, return_counts=True), strict=True) if n > 1}
    seen: dict[tuple[float, float, float], FloatArray] = {}
    for piece, i in zip(out, src, strict=True):
        if i in cut_from:
            for p in piece:
                seen.setdefault(
                    (round(float(p[0]), 5), round(float(p[1]), 5), round(float(p[2]), 5)), p
                )
    for i in cut_from:  # the corners of the triangles that were cut are not new
        for p in tri[i]:
            seen.pop((round(float(p[0]), 5), round(float(p[1]), 5), round(float(p[2]), 5)), None)
    if seen:
        corners = np.stack(list(seen.values()))
        lo, hi = corners.min(axis=0) - 1e-3, corners.max(axis=0) + 1e-3
        out2: list[FloatArray] = []
        src2: list[int] = []
        attic2: list[int] = []
        for piece, i, plain in zip(out, src, attic, strict=True):
            if (piece.max(axis=0) < lo).any() or (piece.min(axis=0) > hi).any():
                parts = [piece]
            else:
                # one shared copy of each corner, so both sides round alike
                snapped = np.stack(
                    [
                        seen.get(
                            (round(float(p[0]), 5), round(float(p[1]), 5), round(float(p[2]), 5)), p
                        )
                        for p in piece
                    ]
                )
                parts = _on_edges(snapped, corners)
            out2 += parts
            src2 += [i] * len(parts)
            attic2 += [plain] * len(parts)
        out, src, attic = out2, src2, attic2
    table = np.asarray(kinds_of, dtype=np.float64)[np.asarray(attic, dtype=np.int64)]
    return np.stack(out), np.asarray(src, dtype=np.int64), table[:, 0].astype(np.int8), table[:, 1:]


#: A corner within this distance (m) of another triangle's edge, and at least as far
#: from its ends, is on that edge.
JUNCTION_TOL_M = 1e-4


def _on_edges(tri: FloatArray, corners: FloatArray) -> list[FloatArray]:
    """One triangle (3, 3) split so that no point of ``corners`` (n, 3) lies strictly
    inside one of its edges: a fan from the opposite corner at each such point, with
    the winding of ``tri``."""
    if not len(corners):
        return [tri]
    twice = float(np.linalg.norm(np.cross(tri[1] - tri[0], tri[2] - tri[0])))
    longest = max(float(np.linalg.norm(tri[(e + 1) % 3] - tri[e])) for e in range(3))
    if longest <= 2 * JUNCTION_TOL_M or twice / longest <= 2 * JUNCTION_TOL_M:
        return [tri]  # a sliver thinner than the tolerance: every corner is "on" its edges
    # (its own corners are not on its edges)
    own = np.linalg.norm(corners[:, None, :] - tri[None, :, :], axis=2).min(axis=1)
    corners = corners[own > JUNCTION_TOL_M]
    for e in range(3):
        a, b, c = tri[e], tri[(e + 1) % 3], tri[(e + 2) % 3]
        ab = b - a
        length = float(np.linalg.norm(ab))
        if length <= 2 * JUNCTION_TOL_M:
            continue
        t = (corners - a) @ ab / length**2
        off = np.linalg.norm(corners - a - np.outer(t, ab), axis=1)
        end = JUNCTION_TOL_M / length
        on = np.flatnonzero((off < JUNCTION_TOL_M) & (t > end) & (t < 1 - end))
        if not len(on):
            continue
        order = on[np.argsort(t[on], kind="stable")]
        chain = [a, *corners[order], b]
        out: list[FloatArray] = []
        for p, q in itertools.pairwise(chain):
            if float(np.linalg.norm(q - p)) > JUNCTION_TOL_M:
                out += _on_edges(np.stack([c, p, q]), corners)
        return out
    return [tri]


def fitted_wall_uv(
    tri: FloatArray,
    base: float,
    bay_m: float,
    storey_m: float,
    *,
    blank: tuple[float, float] | None = None,
    plain: npt.NDArray[np.bool_] | None = None,
    fitted: FloatArray | None = None,
    cfg: Mapping[str, Any] = DEFAULTS,
) -> tuple[FloatArray, dict[str, int]]:
    """(k, 3, 2) texture coordinates of a building's wall triangles ``tri`` (k, 3, 3),
    fitted to its walls, and counts for the QA.

    - **Bays:** each face (triangles in one plane) spans ``round(length / bay_m)``
      whole bays, at least one; a face shorter than ``min_bay_share`` of a bay is plain.
    - **Storeys:** the building's eaves height (the lowest top of its faces at least a
      bay long and ``min_eaves_share`` of a storey high) holds
      ``round(height / storey_m)`` whole storeys, at least one; the same scale
      continues above the eaves (gables).
    - **Plain parts:** triangles marked in ``plain`` (party walls, gable ends and cut
      windows, from :func:`split_walls`) have no window.
    - **Fitted top storeys:** ``fitted`` (k, 2) is the foot and height of the storey of
      each triangle in one (from :func:`split_walls`), and 0 for the others.
    - Non-vertical triangles keep metre-based coordinates.
    """
    k = len(tri)
    out = np.zeros((k, 3, 2))
    counts = {"faces": 0, "plain_narrow": 0}
    if not k:
        return out, counts
    fit, s, z = _fit(tri, base, bay_m, storey_m, cfg)
    # Fallback (non-vertical): metres, as before ADR 0078.
    out[..., 0] = s / bay_m
    out[..., 1] = -(z - base) / storey_m
    if fit is None:
        return out, counts
    counts["faces"] = len(fit.faces)
    no_window = np.zeros(k, dtype=bool) if plain is None else np.array(plain, dtype=bool)
    for face in fit.faces:
        sel = face.triangles
        if not face.bays:
            no_window[sel] = True
            counts["plain_narrow"] += len(sel)
            continue
        out[sel, :, 0] = (s[sel] - face.lo) / face.length * face.bays
        out[sel, :, 1] = -(z[sel] - base) * fit.v_scale
        if fitted is not None:
            for i in sel[fitted[sel, 1] > 0]:
                foot, height = fitted[i]
                out[i, :, 1] = -(round((foot - base) * fit.v_scale) + (z[i] - foot) / height)
    if blank is not None and no_window.any():
        out[no_window] = blank
    return out, counts
