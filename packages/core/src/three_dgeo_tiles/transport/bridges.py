# SPDX-License-Identifier: AGPL-3.0-or-later
"""Bridge decks for the ``transport`` stage (M10, ADR 0020).

Overture puts ``level`` and flags such as ``is_bridge`` on a *range* of a segment
(``linear_ranges``, from the features stage). A segment is split along those ranges
into parts:

- ``ground``: level 0, or level < 0 without ``is_tunnel`` (an underpass: its floor is
  the ground-class DEM). Draped as before.
- ``deck``: level >= 1 or ``is_bridge``. The deck surface follows a profile measured
  on the prepared deck surface (:mod:`three_dgeo_tiles.prepare.deck_surface`: the
  LiDAR DSM without trees, wires and sails over the deck), its ends pinned to the
  ground drape, with a skirt and an underside.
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
keeping real ramps. Decks that the survey marks may be steeper (:func:`deck_source`).
Stations more than ``OCCLUDED_M`` above that envelope are treated as occluded and
re-interpolated from the others before the envelope is taken again.

**Under an open roof** (a shelter over a footpath on the bridge) the DSM is the roof, not
the deck: the footpaths of Grafton Bridge at Auckland were drawn up to 3 m above the road
beside them. :class:`DeckHeights` takes the height there from a deck beside it, or fills
it in from the stations without a roof.

**A short bridge under trees** has the same trouble over its whole length: the DSM is the
treetops, and there is no lower station to limit it. Where the mapped roads say that both
its ends are on the ground (:func:`mark_crossings`), the deck starts and ends there.

**Stairs that the survey marks** are not smoothed: the rolling median takes off the top and
the bottom of a climb, and stairs of 5 m came out almost level. :func:`reachable` leaves out
the stations beside the marks that the stairs could not reach.
"""

from __future__ import annotations

import json
from collections.abc import Callable, Iterable, Mapping, Sequence
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
import rasterio
import shapely
from shapely.geometry.base import BaseGeometry
from shapely.ops import substring

from three_dgeo_tiles.pipeline.runner import StageResult
from three_dgeo_tiles.surfaces import clamped_window

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]
BoolArray = npt.NDArray[np.bool_]

GROUND, DECK, TUNNEL = "ground", "deck", "tunnel"
#: The key under which :func:`mark_crossings` leaves the start of each short bridge from
#: ground to ground in its record.
CROSSINGS_KEY = "_crossings"
#: An end of a bridge meets a road, or another bridge, when they are this close.
MEET_ROAD_M, MEET_DECK_M = 0.5, 1.0
#: A bridge part with this share of its length inside a building is the passage under it.
INSIDE_SHARE = 0.5
#: A profile station this far above the grade-limited envelope is occluded (overpass,
#: trees) and is re-interpolated from its neighbours.
OCCLUDED_M = 0.5
#: Overture building classes that are a roof on posts, without walls.
OPEN_ROOFS = frozenset({"roof", "shelter", "carport"})
#: A DSM cell this close to an open roof's outline may still show the roof.
ROOF_EDGE_M = 0.5
#: Decks whose mapped edges are this close touch: mapped widths are often narrower.
TOUCH_M = 2.0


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
    crossing: bool = False  # a short bridge with both ends on the ground


def _start_key(start: float) -> float:
    """Where a part starts, rounded so that a mark finds its part again."""
    return round(float(start), 9)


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
    marked = rec.get(CROSSINGS_KEY)
    crossings = {_start_key(s) for s in marked} if isinstance(marked, Sequence | np.ndarray) else ()
    out: list[Part] = []
    for kind, a, b, lv in runs:
        piece = substring(geom, a, b, normalized=True)
        if piece.geom_type == "LineString" and piece.length >= min_length_m:
            out.append(
                Part(kind, piece, a, b, lv, crossing=kind == DECK and _start_key(a) in crossings)
            )
    return out


def mark_crossings(
    recs: Sequence[Mapping[str, Any]],
    cfg: Mapping[str, Any],
    footprints: Sequence[BaseGeometry],
) -> list[dict[str, Any]]:
    """The ``transport`` records, with the short bridges that have both ends on the ground
    marked (``bridges.crossing``; register row 71, ADR 0020).

    A bridge part counts when it is at most ``max_length_m`` long, is not a stairway, and
    at both ends meets the ground part of a road and no other bridge part. One that ends
    within ``building_clear_m`` of a building does not: it may lead to an upper floor. A
    part that is mostly inside a building does, because it is the passage under it.

    ``recs`` are all the records of the site and ``cfg`` the ``transport`` config, so that
    every stage that asks finds the same bridges. Railways are left out on both sides."""
    out = [dict(r) for r in recs]
    rule = cfg["bridges"].get("crossing")
    if not rule:
        return out
    decks: list[tuple[int, Part]] = []
    ground: list[BaseGeometry] = []
    for i, r in enumerate(out):
        if r.get("subtype") == "rail" or r.get("subtype") in cfg["skip_subtypes"]:
            continue
        for p in split_parts(r):
            if p.kind == DECK:
                decks.append((i, p))
            elif p.kind == GROUND:
                ground.append(p.line)
    if not decks or not ground:
        return out
    on_ground = shapely.STRtree(ground)
    on_deck = shapely.STRtree([p.line for _, p in decks])
    outlines = list(footprints)
    built = shapely.STRtree(outlines)
    clear = float(rule["building_clear_m"])
    found: dict[int, list[float]] = {}
    for k, (i, p) in enumerate(decks):
        if p.line.length > float(rule["max_length_m"]) or is_stairs(out[i]):
            continue
        ends = [shapely.Point(p.line.coords[e][:2]) for e in (0, -1)]
        if not all(len(on_ground.query(e, "dwithin", distance=MEET_ROAD_M)) for e in ends):
            continue
        if any((on_deck.query(e, "dwithin", distance=MEET_DECK_M) != k).any() for e in ends):
            continue
        if any(len(built.query(e, "dwithin", distance=clear)) for e in ends):
            over = [outlines[int(j)] for j in built.query(p.line, "intersects")]
            inside = p.line.intersection(shapely.union_all(over)).length if over else 0.0
            if inside < INSIDE_SHARE * p.line.length:
                continue
        found.setdefault(i, []).append(p.start)
    for i, starts in found.items():
        out[i][CROSSINGS_KEY] = tuple(_start_key(s) for s in starts)
    return out


@dataclass(frozen=True)
class DeckLine:
    """The centreline of one mapped bridge part, its mapped width and level, whether it is
    a stairway, and whether it is a short bridge from ground to ground."""

    line: BaseGeometry
    width_m: float
    level: int = 1
    stairs: bool = False
    crossing: bool = False  # a short bridge with both ends on the ground


def is_stairs(rec: Mapping[str, Any]) -> bool:
    """Whether a record is a stairway mapped as a bridge. Stairs with a level but no bridge
    flag are often inside a building, where the surface model is its roof: they keep the
    limit for roads."""
    bridge = rec.get("is_bridge")
    return rec.get("class") == "steps" and isinstance(bridge, bool | np.bool_) and bool(bridge)


def slope_limit(cfg: Mapping[str, Any], key: str) -> float:
    """A slope limit of its own (``key``), or ``max_grade`` in a config from before it."""
    return float(cfg.get(key, cfg["max_grade"]))


def mapped_level(source_properties: str | None) -> int:
    """The ``level`` Overture gives a building; 0, the ground, when it gives none."""
    return int(json.loads(source_properties or "{}").get("level") or 0)


def deck_lines(
    recs: Iterable[Mapping[str, Any]], width_by_class: Mapping[str, float], default_m: float
) -> list[DeckLine]:
    """The bridge parts of ``transport`` records, in the records' order."""
    out = []
    for r in recs:
        if r.get("geometry") is None:
            continue
        w = r.get("width_m")
        width = (
            float(w)
            if w is not None and not pd.isna(w) and float(w) > 0
            else float(width_by_class.get(str(r.get("class")), default_m))
        )
        # a part mapped as a bridge without a level is above the ground all the same
        out += [
            DeckLine(p.line, width, max(p.level, 1), is_stairs(r), p.crossing)
            for p in split_parts(r)
            if p.kind == DECK
        ]
    return out


def open_roofs_on_decks(
    footprints: Iterable[tuple[str, str | None, int, BaseGeometry]],
    lines: Sequence[DeckLine],
    min_share: float,
    margin_m: float,
) -> dict[str, list[int]]:
    """The open roofs that lie on mapped bridges, by plan position alone: feature id, and
    the indices in ``lines`` of the bridge parts that carry it.

    ``footprints`` are ``(feature id, class, mapped level, outline)``. One counts when its
    class is an open roof (:data:`OPEN_ROOFS`) and at least ``min_share`` of it lies on
    bridges mapped at its own level or lower, within ``margin_m`` of their edges. A roof
    mapped below the bridge is under it. The buildings stage (roofs left out) and the
    transport stage (deck heights) share this one definition.
    """
    if not lines:
        return {}
    areas = [d.line.buffer(d.width_m / 2 + margin_m) for d in lines]
    tree = shapely.STRtree(areas)
    out: dict[str, list[int]] = {}
    for fid, cls, level, geom in footprints:
        if cls not in OPEN_ROOFS or level < 1 or geom.area <= 0:
            continue
        near = [int(i) for i in np.sort(tree.query(geom, predicate="intersects"))]
        carry = [i for i in near if lines[i].level <= level]
        if not carry:
            continue
        on = geom.intersection(shapely.union_all([areas[i] for i in carry])).area
        if on >= min_share * geom.area:
            out[fid] = carry
    return out


def surface_files(prep: StageResult) -> tuple[str, str] | None:
    """The rasters that deck heights are read from: the surface model, and the surface of
    marked decks (``""`` from a prepare without one). None without a surface model."""
    dsm, deck = prep.outputs.get("dsm"), prep.outputs.get("deck_surface")
    if not dsm:
        return None
    return str(prep.dir / dsm["file"]), str(prep.dir / deck["file"]) if deck else ""


class RasterProbe:
    """Nearest-pixel values of a GeoTIFF over a window; NaN for nodata or outside."""

    def __init__(
        self, path: Path | str, bounds: tuple[float, float, float, float], band: int = 1
    ) -> None:
        with rasterio.open(path) as ds:
            self.res = float(ds.transform.a)
            win = clamped_window(ds, bounds, 2 * self.res)
            z = ds.read(band, masked=True, window=win)
            t = ds.window_transform(win)
        self.z = np.ma.filled(z.astype(np.float64), np.nan)
        self.left, self.upper = float(t.c), float(t.f)

    def __call__(self, x: FloatArray, y: FloatArray) -> FloatArray:
        c = np.floor((np.asarray(x) - self.left) / self.res).astype(np.int64)
        r = np.floor((self.upper - np.asarray(y)) / self.res).astype(np.int64)
        ok = (r >= 0) & (r < self.z.shape[0]) & (c >= 0) & (c < self.z.shape[1])
        out = np.full(len(c), np.nan)
        out[ok] = self.z[r[ok], c[ok]]
        return out


class DeckProbe(RasterProbe):
    """The surface model, with the two bands of the deck surface
    (:mod:`three_dgeo_tiles.prepare.deck_surface`) where the prepare has one."""

    def __init__(self, files: Sequence[str], bounds: tuple[float, float, float, float]) -> None:
        super().__init__(files[0], bounds)
        self.marked = RasterProbe(files[1], bounds, 1) if files[1] else None
        self.surface = RasterProbe(files[1], bounds, 2) if files[1] else None


#: A deck with marked bridge points at this share of its stations is measured on them.
MARKED_SHARE = 0.5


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
    lowered_m: float = 0.0  # the most that ``bridges.crossing`` took off the deck

    def to_json(self) -> dict[str, Any]:
        return {
            "stations": [round(float(s), 3) for s in self.stations],
            "z": [round(float(v), 3) for v in self.z],
        }

    @property
    def max_height_m(self) -> float:
        return float(np.max(self.z - self.ground)) if len(self.z) else 0.0


def _stations(
    line: BaseGeometry, width_m: float, cfg: Mapping[str, Any]
) -> tuple[FloatArray, FloatArray, FloatArray, FloatArray, FloatArray]:
    """Stations along the centreline, their positions, and the positions of the samples
    across the deck at each."""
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
    return st, cx, cy, xs, ys


def deck_source(
    line: BaseGeometry,
    width_m: float,
    dsm: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
    stairs: bool = False,
) -> tuple[Callable[[Any, Any], FloatArray], float]:
    """The surface to measure a deck on, and how steep the deck may be.

    Where the survey marks at least ``MARKED_SHARE`` of the stations as a bridge, that is
    the surface of marked decks and ``max_grade_marked``: no tree is taken for the deck
    there, so a real ramp is not flattened. Otherwise it is the surface model and
    ``max_grade``. ``stairs`` may be as steep as ``max_grade_stairs`` on either."""
    steep = slope_limit(cfg, "max_grade_stairs" if stairs else "max_grade")
    if not isinstance(dsm, DeckProbe) or dsm.marked is None or dsm.surface is None:
        return dsm, steep
    *_, xs, ys = _stations(line, width_m, cfg)
    marked = np.isfinite(dsm.marked(xs.ravel(), ys.ravel())).reshape(xs.shape).any(axis=1)
    if marked.mean() < MARKED_SHARE:
        return dsm, steep
    return dsm.surface, steep if stairs else slope_limit(cfg, "max_grade_marked")


def reachable(st: FloatArray, z: FloatArray, marked: BoolArray, grade: float) -> BoolArray:
    """Which stations of a stairway to measure: the ``marked`` ones, and of the others those
    that lie no steeper than ``grade`` from every marked one. The rest saw the ground below
    the stairs, or a tree or a roof above them."""
    rise = np.abs(z[:, None] - z[marked][None, :])
    near = rise <= grade * np.abs(st[:, None] - st[marked][None, :]) + 1e-6
    return np.asarray(marked | (np.isfinite(z) & near.all(axis=1)), dtype=bool)


def crossing_limit(
    line: BaseGeometry,
    st: FloatArray,
    dem: Callable[[Any, Any], FloatArray],
    rule: Mapping[str, Any],
    grade: float,
) -> FloatArray:
    """The highest a short bridge from ground to ground may be at each station: at an end,
    ``end_clearance_m`` above the ground, and from there ``grade``. The ground at an end is
    the highest within ``end_reach_m`` past it, because a mapped end can lie on the slope
    of the bank."""
    c = shapely.get_coordinates(line)
    past = np.arange(0.0, float(rule["end_reach_m"]) + 1e-9, 2.0)
    limit = np.full(len(st), np.inf)
    for at, before, dist in ((c[0], c[1], st), (c[-1], c[-2], float(line.length) - st)):
        d = (at - before) / max(float(np.hypot(*(at - before))), 1e-6)
        z = np.asarray(dem(at[0] + d[0] * past, at[1] + d[1] * past), dtype=np.float64)
        if np.isfinite(z).any():
            top = float(np.nanmax(z)) + float(rule["end_clearance_m"])
            limit = np.minimum(limit, top + grade * dist)
    return limit


def deck_profile(
    line: BaseGeometry,
    width_m: float,
    dsm: Callable[[FloatArray, FloatArray], FloatArray],
    dem: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
    stairs: bool = False,
    crossing: bool = False,
) -> DeckProfile:
    """Measure the deck profile of one bridge part (module docstring). Its surface and its
    steepest slope come from :func:`deck_source`. ``stairs`` that the survey marks are not
    smoothed (:func:`reachable`). ``crossing``: a short bridge with both ends on the ground,
    which :func:`crossing_limit` keeps out of the trees, unless the survey marks it."""
    st, cx, cy, xs, ys = _stations(line, width_m, cfg)
    surface, grade = deck_source(line, width_m, dsm, cfg, stairs)
    rule = cfg.get("crossing") if crossing and surface is dsm else None
    length = float(line.length)
    vals = surface(xs.ravel(), ys.ravel()).reshape(xs.shape)
    with np.errstate(all="ignore"):
        good = np.isfinite(vals).any(axis=1)
        raw = np.full(len(st), np.nan)
        raw[good] = np.nanmedian(vals[good], axis=1)
    ground = np.asarray(dem(cx, cy), dtype=np.float64)
    share = float(good.mean())
    marks = dsm.marked if stairs and surface is not dsm and isinstance(dsm, DeckProbe) else None
    on_marks = False
    if marks is not None:
        marked = good & np.isfinite(marks(xs.ravel(), ys.ravel())).reshape(xs.shape).any(axis=1)
        on_marks = bool(marked.any())  # without one there is nothing to go by: smoothed
        if on_marks:
            good &= reachable(st, raw, marked, grade)
    if good.sum() >= 1:
        z = np.interp(st, st[good], raw[good])
        if not on_marks:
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
    limited = grade_envelope(st, z, grade)
    occluded = (z - limited > OCCLUDED_M) & ~pinned
    if occluded.any():
        # Stations well above the envelope saw something over the deck: re-interpolate
        # them from the rest, so the deck does not keep a grade-limited hump there.
        z = np.interp(st, st[~occluded], z[~occluded])
        limited = grade_envelope(st, z, grade)
    clipped = float(np.mean(occluded | (limited < z - 0.05)))
    z = np.maximum(limited, ground)
    lowered = 0.0
    if rule:
        # last, so that it only ever lowers; its ends meet the road like any other's
        low = np.maximum(np.minimum(z, crossing_limit(line, st, dem, rule, grade)), ground)
        for k in (0, -1):
            if low[k] - ground[k] <= pin:
                low[k] = ground[k]
        lowered = round(float((z - low).max()), 2)
        z = low
    steps = (round(float(z[0] - ground[0]), 2), round(float(z[-1] - ground[-1]), 2))
    return DeckProfile(st, z, ground, source, round(share, 4), round(clipped, 4), steps, lowered)


#: How :class:`DeckHeights` came to a profile: from the DSM as anywhere; beside a deck
#: whose height the roofed stations took; filled in from the stations without a roof;
#: or roofed with nothing to go by, so the DSM's height stays.
MEASURED, BESIDE, FILLED, ROOFED = "measured", "beside", "filled", "roofed"


class DeckHeights:
    """Deck profiles that do not take an open roof on the bridge for the deck.

    ``decks`` are the site's bridge parts, ``roofs`` the outlines of the open roofs on
    them (:func:`open_roofs_on_decks`). For DSM samples under a roof:

    1. the height of a deck at the same level that touches this one (within ``touch_m``)
       and has no roof over its middle;
    2. without one, no value, so that the profile is filled in from the other stations;
    3. where nothing is left to measure, the profile stays as the DSM gives it.

    A deck that no roof reaches gets exactly :func:`deck_profile`.
    """

    def __init__(
        self,
        decks: Sequence[DeckLine],
        roofs: Sequence[BaseGeometry],
        dsm: Callable[[Any, Any], FloatArray],
        dem: Callable[[Any, Any], FloatArray],
        cfg: Mapping[str, Any],
        touch_m: float,
    ) -> None:
        self.dsm, self.dem, self.cfg, self.touch_m = dsm, dem, cfg, touch_m
        self.roofs = shapely.buffer(shapely.union_all(list(roofs)), ROOF_EDGE_M) if roofs else None
        self.decks = list(decks) if roofs else []
        self._tree = shapely.STRtree([d.line for d in self.decks])
        self._beside: dict[int, DeckProfile] = {}
        if self.roofs is not None:
            shapely.prepare(self.roofs)

    def profile(self, deck: DeckLine) -> tuple[DeckProfile, str]:
        """The deck's profile, and how it was found."""
        plain = deck_profile(
            deck.line, deck.width_m, self.dsm, self.dem, self.cfg, deck.stairs, deck.crossing
        )
        if self.roofs is None or not self.roofs.intersects(
            deck.line.buffer(max(deck.width_m / 4, 0.1))
        ):
            return plain, MEASURED
        beside = self._neighbours(deck)
        source, grade = deck_source(deck.line, deck.width_m, self.dsm, self.cfg, deck.stairs)
        used = {"roof": False, "beside": False}

        def dsm(x: FloatArray, y: FloatArray) -> FloatArray:
            v = np.array(source(x, y), dtype=np.float64)
            under = shapely.contains_xy(self.roofs, x, y)
            if not under.any():
                return v
            used["roof"] = True
            at = shapely.points(np.asarray(x)[under], np.asarray(y)[under])
            z, best = np.full(len(at), np.nan), np.full(len(at), np.inf)
            for other, prof in beside:
                far = shapely.distance(other.line, at)
                near = (far < best) & (far <= other.width_m / 2 + deck.width_m + self.touch_m)
                s = shapely.line_locate_point(other.line, at)
                z[near] = np.interp(s, prof.stations, prof.z)[near]
                best[near] = far[near]
            used["beside"] |= bool(np.isfinite(z).any())
            v[under] = z
            return v

        cfg = {**self.cfg, "max_grade": grade}
        crossing = deck.crossing and source is self.dsm
        prof = deck_profile(deck.line, deck.width_m, dsm, self.dem, cfg, crossing=crossing)
        if not used["roof"]:
            return plain, MEASURED
        if prof.source == "fallback":
            return plain, ROOFED
        return prof, BESIDE if used["beside"] else FILLED

    def extended(
        self, line: BaseGeometry, parts: list[Part], width_m: float, stairs: bool = False
    ) -> list[Part]:
        """The parts of a segment with its deck ends moved to the abutments
        (:func:`extend_decks`)."""

        def ends(p: Part) -> tuple[float, float, float, float]:
            pr, _ = self.profile(DeckLine(p.line, width_m, max(p.level, 1), stairs, p.crossing))
            return float(pr.z[0]), float(pr.z[-1]), *pr.end_step_m

        # a bridge that the survey marks stays one when its ends have moved
        parts = [
            replace(p, crossing=False)
            if p.crossing and deck_source(p.line, width_m, self.dsm, self.cfg)[0] is not self.dsm
            else p
            for p in parts
        ]
        steep = slope_limit(self.cfg, "max_grade_stairs" if stairs else "max_grade")
        cfg = {**self.cfg, "max_grade": steep}
        return extend_decks(line, parts, ends, self.dem, cfg, dsm=self.dsm)

    def _neighbours(self, deck: DeckLine) -> list[tuple[DeckLine, DeckProfile]]:
        """Decks at the same level that touch ``deck`` along at least half its length and
        have no roof over their middle, with their profiles."""
        assert self.roofs is not None
        out = []
        widest = max(d.width_m for d in self.decks)
        reach = (deck.width_m + widest) / 2 + self.touch_m
        for i in np.sort(self._tree.query(deck.line, predicate="dwithin", distance=reach)):
            other = self.decks[int(i)]
            if other.level != deck.level or other.line.equals(deck.line):
                continue
            touch = (deck.width_m + other.width_m) / 2 + self.touch_m
            along = deck.line.intersection(other.line.buffer(touch, cap_style="flat")).length
            if along < deck.line.length / 2 or self.roofs.intersects(other.line):
                continue
            if int(i) not in self._beside:
                self._beside[int(i)] = deck_profile(
                    other.line,
                    other.width_m,
                    self.dsm,
                    self.dem,
                    self.cfg,
                    other.stairs,
                    other.crossing,
                )
            out.append((other, self._beside[int(i)]))
        return out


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
        ([p.kind, p.start * length, p.end * length, p.level, 0.0, 0.0, p.crossing] for p in parts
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

    def add(
        kind: str, a: float, b: float, level: int, ext: tuple[float, float], short: bool = False
    ) -> None:
        if b - a < min_length_m:
            return
        piece = substring(line, a, b)
        if piece.geom_type == "LineString":
            out.append(Part(kind, piece, a / length, b / length, level, ext, short))

    for kind, a, b, level, e0, e1, short in fixed:
        add(GROUND, cursor, a, 0, (0.0, 0.0))
        add(kind, a, b, level, (round(e0, 2), round(e1, 2)), short)
        cursor = b
    add(GROUND, cursor, length, 0, (0.0, 0.0))
    return out


def measured_decks(
    recs: Sequence[Mapping[str, Any]],
    width_of: Callable[[Mapping[str, Any]], float],
    roofs: Sequence[BaseGeometry],
    dsm: Callable[[Any, Any], FloatArray],
    dem: Callable[[Any, Any], FloatArray],
    cfg: Mapping[str, Any],
) -> list[tuple[DeckLine, DeckProfile]]:
    """The decks of ``transport`` records as the transport stage draws them, with their
    heights, for a stage that puts something on them. Rail decks are measured like road
    decks, not from the rail profile. ``recs`` come from :func:`mark_crossings`, called
    with all the site's records."""

    def lines(split: Iterable[tuple[Mapping[str, Any], list[Part]]]) -> list[DeckLine]:
        return [
            DeckLine(p.line, width_of(r), max(p.level, 1), is_stairs(r), p.crossing)
            for r, parts in split
            for p in parts
            if p.kind == DECK
        ]

    split = [(r, split_parts(r)) for r in recs]
    first = DeckHeights(lines(split) if roofs else [], roofs, dsm, dem, cfg, TOUCH_M)
    moved = [
        (
            r,
            p
            if r.get("subtype") == "rail"
            else first.extended(r["geometry"], p, width_of(r), is_stairs(r)),
        )
        for r, p in split
    ]
    decks = lines(moved)
    heights = DeckHeights(decks, roofs, dsm, dem, cfg, TOUCH_M)
    return [(d, heights.profile(d)[0]) for d in decks]
