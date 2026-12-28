"""Street width measured from the ground model (research: ``docs/STATUS.md``,
workstream H, "Street cross-sections").

A street's carriageway is crowned: the ground falls from the centreline to a gutter on
each side and steps up at the kerb. Cross-sections of the ground model along a street
part therefore give its width where both gutters show (ADR 0128).

The measuring is a pure function of a centreline and a height sampler. The terrain
stage runs it on every site that has LiDAR, unless the style sets
``road.measured_width`` to false, and writes one width a street
(``street_widths.parquet``). ``layout.apply_street_widths`` hands those widths to
every stage that reads the road features.
"""

from __future__ import annotations

import functools
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from typing import Any

import numpy as np
import numpy.typing as npt
import pandas as pd
import shapely
from affine import Affine
from shapely.geometry import LineString

from three_dgeo_tiles.layout import MINOR_CLASSES, at_grade_parts
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.sources.config import SourceConfigError, load_descriptors

log = get_logger(__name__)

FloatArray = npt.NDArray[np.float64]
Sampler = Callable[[FloatArray, FloatArray], FloatArray]

VERSION = "2"

DEFAULTS: dict[str, float] = {
    "step_m": 5.0,  # spacing of the cross-sections along the part
    "bin_m": 0.5,  # spacing of the samples across the street
    "reach_m": 11.0,  # half-length of a cross-section
    "min_offset_m": 2.0,  # a gutter is never nearer the centreline than this
    "max_offset_m": 10.0,  # ... nor farther
    "crown_m": 2.0,  # the cross slope is fitted this far each side of the centreline
    "max_cross_slope": 0.06,  # sections on steeper cross slopes are left out
    "min_sections": 4,
    "min_drop_m": 0.03,  # the gutter lies at least this far below the centreline
    "min_rise_m": 0.04,  # ... and the ground behind it rises at least this much
    "rise_within_m": 1.5,
    "agree_m": 1.0,  # the odd and the even sections must place a gutter this close
    "max_widen": 2.5,  # a measured width is at most this many times the class width
    "min_part_m": 30.0,  # shorter street parts are not measured
}

#: Streets are measured where the ground model's own grid is this fine, metres.
MEASURE_MAX_PIXEL_M = 1.0

#: Terrain is conditioned for a road this far beyond a measured street's edge (the
#: fixed corridor of ADR 0030 is narrower than the widest measured street).
CORRIDOR_MARGIN_M = 1.0

#: The file the terrain stage writes, and its key in the stage's outputs.
FILE = "street_widths.parquet"
OUTPUT = "street_widths"


@dataclass(frozen=True)
class Measured:
    """Gutter offsets of a street part, metres left and right of its centreline (left
    of the direction of the line), and the number of cross-sections used."""

    left_m: float
    right_m: float
    sections: int

    @property
    def width_m(self) -> float:
        return self.left_m + self.right_m


def grid_sampler(z: npt.NDArray[np.floating], transform: Affine) -> Sampler:
    """Bilinear sampler of a north-up height grid (NaN where there is no data, and
    outside the grid)."""
    grid = np.asarray(z, dtype=np.float64)
    rows, cols = grid.shape

    def sample(x: FloatArray, y: FloatArray) -> FloatArray:
        c = (np.asarray(x, dtype=np.float64) - transform.c) / transform.a - 0.5
        r = (np.asarray(y, dtype=np.float64) - transform.f) / transform.e - 0.5
        ok = (c >= 0) & (c <= cols - 1) & (r >= 0) & (r <= rows - 1)
        c0 = np.clip(np.floor(c), 0, cols - 2).astype(np.intp)
        r0 = np.clip(np.floor(r), 0, rows - 2).astype(np.intp)
        fc, fr = c - c0, r - r0
        out: FloatArray = (
            grid[r0, c0] * (1 - fc) * (1 - fr)
            + grid[r0, c0 + 1] * fc * (1 - fr)
            + grid[r0 + 1, c0] * (1 - fc) * fr
            + grid[r0 + 1, c0 + 1] * fc * fr
        )
        out[~ok] = np.nan
        return out

    return sample


def _settings(settings: Mapping[str, Any] | None) -> dict[str, float]:
    return {**DEFAULTS, **{k: float(v) for k, v in (settings or {}).items() if k in DEFAULTS}}


def offsets(settings: Mapping[str, Any] | None = None) -> FloatArray:
    """Sample positions across the street, metres; negative is right of the line."""
    s = _settings(settings)
    n = round(s["reach_m"] / s["bin_m"])
    out: FloatArray = np.arange(-n, n + 1, dtype=np.float64) * s["bin_m"]
    return out


def cross_sections(
    line: LineString, sample: Sampler, settings: Mapping[str, Any] | None = None
) -> FloatArray:
    """Height above the crown along cross-sections of ``line``, one row a section and
    one column an offset, with the cross slope of the crown removed. Sections with a gap
    in the ground model or on a steep cross slope are left out."""
    s = _settings(settings)
    off = offsets(s)
    crown = np.abs(off) <= s["crown_m"]
    rows: list[FloatArray] = []
    n = int(np.floor((line.length - 2 * s["step_m"]) / s["step_m"] + 1e-9))
    for i in range(max(n + 1, 0)):
        d = s["step_m"] * (i + 1)
        p, q = line.interpolate(d - 0.5), line.interpolate(d + 0.5)
        tx, ty = q.x - p.x, q.y - p.y
        length = float(np.hypot(tx, ty))
        if length <= 0:
            continue
        m = line.interpolate(d)
        nx, ny = -ty / length, tx / length  # left of the direction of the line
        z = sample(m.x + off * nx, m.y + off * ny)
        if not np.isfinite(z).all():
            continue
        slope, level = np.polyfit(off[crown], z[crown], 1)
        if abs(float(slope)) > s["max_cross_slope"]:
            continue
        rows.append(z - (slope * off + level))
    if not rows:
        return np.empty((0, len(off)))
    return np.vstack(rows)


def _gutter(
    profile: FloatArray, off: FloatArray, side: int, s: Mapping[str, float]
) -> float | None:
    """Offset of the gutter on one side of a profile (``side`` 1 left, -1 right): going
    out from the centreline, the first low point with the ground rising behind it (the
    kerb). The ground beyond may fall away again, as on an embankment."""
    out = side * off
    idx = np.flatnonzero((out >= s["min_offset_m"]) & (out <= s["max_offset_m"]))
    idx = idx[np.argsort(out[idx], kind="stable")]
    z = profile[idx]
    for i in range(len(idx)):
        if z[i] > -s["min_drop_m"] or (i > 0 and z[i - 1] < z[i]):
            continue  # not below the crown, or the ground is rising here already
        behind = np.flatnonzero((out > out[idx[i]]) & (out <= out[idx[i]] + s["rise_within_m"]))
        if not len(behind) or profile[behind].min() < z[i]:
            continue  # the ground still falls behind it
        if float(profile[behind].max() - z[i]) >= s["min_rise_m"]:
            return float(out[idx[i]])
    return None


def measure(
    line: LineString, sample: Sampler, settings: Mapping[str, Any] | None = None
) -> Measured | None:
    """Gutter offsets of a street part from the median of its cross-sections, or None
    where they do not show: too few sections, no gutter with a rise behind it on a side,
    or the odd and the even sections disagreeing on where it is."""
    s = _settings(settings)
    sections = cross_sections(line, sample, s)
    if len(sections) < s["min_sections"]:
        return None
    off = offsets(s)
    sides: list[float] = []
    for side in (1, -1):
        g = _gutter(np.median(sections, axis=0), off, side, s)
        if g is None:
            return None
        halves = [_gutter(np.median(sections[k::2], axis=0), off, side, s) for k in (0, 1)]
        if any(h is None or abs(h - g) > s["agree_m"] for h in halves):
            return None
        sides.append(g)
    return Measured(sides[0], sides[1], len(sections))


def street_width(
    line: LineString,
    sample: Sampler,
    class_width_m: float,
    settings: Mapping[str, Any] | None = None,
) -> float | None:
    """Measured carriageway width of a street part, or None to keep the class width:
    where it cannot be measured, or comes out narrower than the class width (trees and
    parked cars hide a gutter more often than a street is that narrow). Capped at
    ``max_widen`` times the class width."""
    s = _settings(settings)
    m = measure(line, sample, s)
    if m is None or m.width_m < class_width_m:
        return None
    return float(min(m.width_m, s["max_widen"] * class_width_m))


def settings_of(road: Mapping[str, Any]) -> dict[str, float] | None:
    """The measuring settings of a style's ``road`` section, or None where the style
    switches measured widths off. ``road.measured_width`` is true where it is absent
    (the owner's decision of 26 December 2026: on by default); false switches it off;
    an object overrides some of ``DEFAULTS``."""
    spec = road.get("measured_width", True)
    if spec is False or spec is None:
        return None
    return _settings(spec if isinstance(spec, Mapping) else None)


def measurable(ctx: Any) -> bool:
    """Whether the site's ground model can show a kerb: its source's own grid
    (``native_res_m``) is ``MEASURE_MAX_PIXEL_M`` or finer. Coarse ground models (30 m)
    are resampled to the same 1 m grid in prepare, so the grid does not say.

    The value comes from the lock entry. A lock written before the field falls back to
    the shipped source descriptor with the same id, so existing sites need no re-fetch;
    where neither has it, nothing is measured.

    With an observed ground model over a modelled fallback (ADR 0145), every source must
    qualify: widths measured on the fallback would be noise, and measuring only inside
    the observed footprint is left for later."""
    entries = ctx.entries_by_role("dem", required=False)
    if not entries:
        return False
    for entry in entries:
        res = getattr(entry, "native_res_m", None)
        if res is None:
            res = native_res_m(str(entry.source_id))
        if res is None:
            log.info(
                "street widths not measured: the ground model source has no "
                "native_res_m; declare it on the source and fetch the sources again",
                source=str(entry.source_id),
            )
            return False
        if res > MEASURE_MAX_PIXEL_M:
            return False
    return True


@functools.cache
def _native_res() -> dict[str, float]:
    try:
        descriptors = load_descriptors()
    except SourceConfigError:  # not a checkout: nothing declared, so nothing measured
        return {}
    return {
        sid: float(d["native_res_m"])
        for sid, d in descriptors.items()
        if d.get("native_res_m") is not None
    }


def native_res_m(source_id: str) -> float | None:
    """Grid spacing of a shipped DEM source's own data, or None where not declared."""
    return _native_res().get(source_id)


def fingerprint(road: Mapping[str, Any]) -> dict[str, Any] | None:
    """What the measured widths depend on besides the ground model and the road
    features, for the terrain stage's fingerprint; None where the style switches them
    off."""
    s = settings_of(road)
    if s is None:
        return None
    return {
        "version": VERSION,
        "settings": s,
        "corridor_margin_m": CORRIDOR_MARGIN_M,
        "max_pixel_m": MEASURE_MAX_PIXEL_M,
        "width_by_class": dict(road["width_by_class"]),
        "default_width_m": float(road["default_width_m"]),
    }


def measure_streets(
    transport: Any,
    sampler_for: Callable[[LineString], Sampler],
    road: Mapping[str, Any],
) -> tuple[list[dict[str, Any]], dict[str, Any]]:
    """One measured width a street, and a summary. ``transport`` is the road feature
    records; ``sampler_for`` gives the ground sampler for a part. A street is a public
    street without a mapped width (a mapped width wins); its width is the median of the
    widths of its measured at-grade parts. ``left_m`` and ``right_m`` are the medians of
    the parts' gutter offsets either side of the mapped centreline (left of its
    direction), before the cap. Rows sorted by feature id, widths to 0.01 m."""
    s = settings_of(road)
    assert s is not None
    rows: list[dict[str, Any]] = []
    streets = 0
    length = measured_length = 0.0
    for rec in transport:
        if rec.get("feature_type") != "road" or rec.get("subtype") not in (None, "road"):
            continue
        cls = rec.get("class")
        w = rec.get("width_m")
        if cls in MINOR_CLASSES or (w is not None and not pd.isna(w) and float(w) > 0):
            continue
        class_w = float(road["width_by_class"].get(str(cls), road["default_width_m"]))
        widths: list[float] = []
        sides: list[tuple[float, float]] = []
        sections = 0
        for geom in at_grade_parts(rec):
            for part in parts(geom, s["min_part_m"]):
                length += part.length
                m = measure(part, sampler_for(part), s)
                if m is None or m.width_m < class_w:
                    continue
                widths.append(min(m.width_m, s["max_widen"] * class_w))
                sides.append((m.left_m, m.right_m))
                sections += m.sections
                measured_length += part.length
        streets += 1
        if widths:
            rows.append(
                {
                    "feature_id": str(rec.get("feature_id")),
                    "width_m": round(float(np.median(widths)), 2),
                    "class_width_m": class_w,
                    "left_m": round(float(np.median([a for a, _ in sides])), 2),
                    "right_m": round(float(np.median([b for _, b in sides])), 2),
                    "parts": len(widths),
                    "sections": sections,
                }
            )
    rows.sort(key=lambda r: r["feature_id"])
    summary = {
        "streets": streets,
        "measured": len(rows),
        "length_m": round(length, 1),
        "measured_length_m": round(measured_length, 1),
        "median_widening_m": round(
            float(np.median([r["width_m"] - r["class_width_m"] for r in rows])), 2
        )
        if rows
        else None,
    }
    return rows, summary


def parts(geometry: Any, min_length_m: float = 30.0) -> list[LineString]:
    """The line parts of a geometry that are long enough to measure."""
    return [
        g
        for g in shapely.get_parts(geometry).tolist()
        if isinstance(g, LineString) and g.length >= min_length_m
    ]
