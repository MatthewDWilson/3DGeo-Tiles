# SPDX-License-Identifier: AGPL-3.0-or-later
"""Context labels as a probability mixture with a confidence (Phase 2 plan B1, ADR 0055).

Each label has a membership score in [0, 1] built from soft ramps over the raw metrics
(no hard thresholds, so a unit near a boundary is a mixture). The mixture is the
scores normalised to sum to 1. A unit whose scores are all small is ``unknown``.

The labels are generic urban-form and land-cover contexts, close to the Local Climate
Zones' families (Stewart and Oke 2012) but our own; their regional values (what an
``open_lowrise`` house looks like in Kaiapoi or Zurich) belong to the style profiles
(workstream C), not here.
"""

from __future__ import annotations

from collections.abc import Callable

import numpy as np
import numpy.typing as npt
import pandas as pd

Arr = npt.NDArray[np.float64]

LABELS = (
    "compact_highrise",
    "compact_midrise",
    "compact_lowrise",
    "open_midrise",
    "open_lowrise",
    "large_lowrise",
    "sparse_built",
    "green_open",
    "woodland",
    "agricultural",
    #: Open natural scrub and bare ground: desert scrub, scree, dunes (ADR 0069).
    "scrub_bare",
    "water",
    "paved_open",
)
#: Below this summed score a unit is ``unknown``.
MIN_EVIDENCE = 0.05


def up(x: Arr, a: float, b: float, missing: float = 0.0) -> Arr:
    """0 below ``a``, 1 above ``b``, linear between; ``missing`` where NaN."""
    out = np.clip((x - a) / (b - a), 0.0, 1.0)
    return np.where(np.isnan(x), missing, out)


def down(x: Arr, a: float, b: float, missing: float = 0.0) -> Arr:
    """1 below ``a``, 0 above ``b``."""
    return 1.0 - up(x, a, b, 1.0 - missing)


def band(x: Arr, a: float, b: float, c: float, d: float, missing: float = 0.0) -> Arr:
    """Rises from ``a`` to ``b``, falls from ``c`` to ``d``."""
    return np.minimum(up(x, a, b, missing), down(x, c, d, missing))


def _col(m: pd.DataFrame, name: str) -> Arr:
    if name not in m:
        return np.full(len(m), np.nan)
    out: Arr = m[name].to_numpy(dtype=np.float64, na_value=np.nan)
    return out


def _wc(m: pd.DataFrame, cls: str) -> Arr:
    """A WorldCover class share (ADR 0057); 0 where the source is absent."""
    return np.nan_to_num(_col(m, f"wc_{cls}_share"), nan=0.0)


#: label -> score function over the raw metrics.
RULES: dict[str, Callable[[pd.DataFrame], Arr]] = {}


def _rule(name: str) -> Callable[[Callable[[pd.DataFrame], Arr]], Callable[[pd.DataFrame], Arr]]:
    def deco(f: Callable[[pd.DataFrame], Arr]) -> Callable[[pd.DataFrame], Arr]:
        RULES[name] = f
        return f

    return deco


def _compact(m: pd.DataFrame) -> Arr:
    return up(_col(m, "bldg_coverage"), 0.28, 0.42)


def _open(m: pd.DataFrame) -> Arr:
    return band(_col(m, "bldg_coverage"), 0.06, 0.12, 0.30, 0.42)


@_rule("compact_highrise")
def _(m: pd.DataFrame) -> Arr:
    return _compact(m) * up(_col(m, "bldg_height_median_m"), 25.0, 35.0)


@_rule("compact_midrise")
def _(m: pd.DataFrame) -> Arr:
    return _compact(m) * band(_col(m, "bldg_height_median_m"), 8.0, 11.0, 25.0, 35.0)


@_rule("compact_lowrise")
def _(m: pd.DataFrame) -> Arr:
    h = down(_col(m, "bldg_height_median_m"), 8.0, 11.0)
    small = down(_col(m, "bldg_footprint_median_m2"), 400.0, 1000.0)
    return _compact(m) * h * small


@_rule("open_midrise")
def _(m: pd.DataFrame) -> Arr:
    return _open(m) * up(_col(m, "bldg_height_median_m"), 8.0, 11.0)


@_rule("open_lowrise")
def _(m: pd.DataFrame) -> Arr:
    h = down(_col(m, "bldg_height_median_m"), 8.0, 11.0)
    small = down(_col(m, "bldg_footprint_median_m2"), 300.0, 700.0)
    return _open(m) * h * small


@_rule("large_lowrise")
def _(m: pd.DataFrame) -> Arr:
    big = up(_col(m, "bldg_footprint_median_m2"), 400.0, 1200.0)
    h = down(_col(m, "bldg_height_median_m"), 12.0, 20.0)
    cov = up(_col(m, "bldg_coverage"), 0.08, 0.18)
    use = np.maximum(_col(m, "land_industrial_share"), _col(m, "land_commercial_share"))
    return big * h * cov * (0.6 + 0.4 * np.nan_to_num(use))


@_rule("sparse_built")
def _(m: pd.DataFrame) -> Arr:
    cov = band(_col(m, "bldg_coverage"), 0.004, 0.015, 0.07, 0.12)
    return cov * down(_col(m, "canopy_cover"), 0.35, 0.6, 1.0)


@_rule("green_open")
def _(m: pd.DataFrame) -> Arr:
    cov = down(_col(m, "bldg_coverage"), 0.03, 0.08)
    green = up(_col(m, "land_green_share"), 0.15, 0.45)
    return cov * green * down(_col(m, "canopy_cover"), 0.35, 0.6, 1.0)


@_rule("woodland")
def _(m: pd.DataFrame) -> Arr:
    return up(_col(m, "canopy_cover"), 0.35, 0.6) * down(_col(m, "bldg_coverage"), 0.05, 0.15)


@_rule("agricultural")
def _(m: pd.DataFrame) -> Arr:
    agri = up(_col(m, "land_agricultural_share"), 0.15, 0.45)
    # WorldCover (ADR 0057): cropland and grassland not mapped as parks. Unmapped
    # pasture is the usual rural case (Northland rural was 43% unknown without it).
    park = np.clip(np.nan_to_num(_col(m, "land_green_share")), 0.0, 1.0)
    wc_open = _wc(m, "crop") + _wc(m, "grass")
    agri = np.maximum(agri, up(wc_open, 0.4, 0.7) * (1.0 - park))
    # Wetland stays here at half weight; open scrub and bare ground are scrub_bare's
    # (ADR 0069: in Tucson, the desert was 10% of the cells as "agricultural").
    wet = up(_wc(m, "wetland"), 0.3, 0.6)
    return _open_ground(m) * np.maximum(agri, 0.5 * wet)


def _open_ground(m: pd.DataFrame) -> Arr:
    return down(_col(m, "bldg_coverage"), 0.02, 0.06) * down(
        _col(m, "canopy_cover"), 0.25, 0.5, 1.0
    )


@_rule("scrub_bare")
def _(m: pd.DataFrame) -> Arr:
    """Open natural ground: WorldCover shrubland, bare or moss, or land mapped natural
    where WorldCover does not say grass, crop, water, mangrove or wetland (ADR 0069:
    in Northland rural, tidal mangroves are mapped natural too)."""
    wc_scrub = up(_wc(m, "shrub") + _wc(m, "bare") + _wc(m, "moss"), 0.3, 0.6)
    other = _wc(m, "grass") + _wc(m, "crop")
    wet = _wc(m, "water") + _wc(m, "mangrove") + _wc(m, "wetland")
    mapped = (
        up(_col(m, "land_natural_share"), 0.3, 0.6) * down(other, 0.3, 0.6) * down(wet, 0.15, 0.3)
    )
    return _open_ground(m) * np.maximum(wc_scrub, mapped)


@_rule("water")
def _(m: pd.DataFrame) -> Arr:
    return np.maximum(up(_col(m, "water_share"), 0.3, 0.6), up(_wc(m, "water"), 0.5, 0.8))


@_rule("paved_open")
def _(m: pd.DataFrame) -> Arr:
    return up(_col(m, "road_share"), 0.3, 0.5) * down(_col(m, "bldg_coverage"), 0.1, 0.2)


def mixture(m: pd.DataFrame) -> pd.DataFrame:
    """``p_<label>`` columns (summing to 1, or all 0 for unknown), ``label`` (the most
    probable, or ``unknown``), ``label_2`` (the second) and ``confidence``.

    Confidence is the top probability's margin over the second, discounted by the
    unit's share of missing raster evidence: 1 for a clear-cut unit with full data,
    near 0 for an even mixture or a unit without data."""
    scores = np.column_stack([RULES[k](m) for k in LABELS])
    total = scores.sum(axis=1)
    known = total >= MIN_EVIDENCE
    p = np.where(known[:, None], scores / np.where(total > 0, total, 1.0)[:, None], 0.0)
    order = np.argsort(-p, axis=1, kind="stable")
    p1 = p[np.arange(len(p)), order[:, 0]]
    p2 = p[np.arange(len(p)), order[:, 1]]
    nodata = np.nan_to_num(_col(m, "raster_nodata_share"), nan=0.0)
    conf = np.where(known, (p1 - p2) * (1.0 - nodata), 0.0)
    out = pd.DataFrame({f"p_{k}": p[:, i].round(4) for i, k in enumerate(LABELS)}, index=m.index)
    names = np.asarray(LABELS)
    out["label"] = np.where(known, names[order[:, 0]], "unknown")
    out["label_2"] = np.where(known & (p2 > 0), names[order[:, 1]], "")
    out["confidence"] = conf.round(4)
    return out
