# SPDX-License-Identifier: AGPL-3.0-or-later
"""Structural distributions by context, against held-out evidence (plan E2, ADR 0084).

For each structural attribute that the product *observes* (building footprint area and
LiDAR height; tree height, crown radius and height/crown ratio), this module asks whether
a distribution conditioned on the local context describes held-out evidence better than
the generic one, the question a context-conditioned profile has to answer before it
replaces the generic profile's values where the evidence is missing.

- Features come from a product's companion layer (``metadata/features.parquet``). Each
  carries its context label in ``style_choices`` (``context`` for buildings,
  ``vegetation_context`` for trees).
- Blocks and the 50/50 split are as in calibration v2 (``stylecal.block_keys``,
  ``split_of``): street blocks or context cells when given, else a 250 m grid.
- Per attribute and context: the *context* distribution (calibration blocks of that
  context) and the *generic* distribution (calibration blocks of every context) are
  compared with the held-out blocks of that context, by the 1-Wasserstein distance in the
  attribute's units and the Jensen-Shannon distance between histograms on fixed bins.
  Each comes with a block-bootstrap 95% interval. There is no overall score.
- Sparse contexts are pooled as ``unknown`` (as in calibration v2).
- Attributes the product does not observe (road widths come from the style's class
  table) are listed as such, never scored.
"""

from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping, Sequence
from dataclasses import dataclass
from typing import Any

import geopandas as gpd
import numpy as np
import numpy.typing as npt
from scipy.spatial.distance import jensenshannon
from scipy.stats import wasserstein_distance

from three_dgeo_tiles.stylecal import (
    BOOTSTRAP_N,
    BOOTSTRAP_SEED,
    MIN_CONTEXT_BLOCKS,
    MIN_CONTEXT_SAMPLES,
    UNKNOWN,
    block_keys,
    split_of,
)

Arr = npt.NDArray[np.float64]

#: Height sources that are measurements (not footprint records or defaults).
OBSERVED_BUILDING_HEIGHT = frozenset({"lidar_roofer", "lidar_percentile", "dsm"})
#: Histogram bins per attribute: fixed, so distances compare like with like.
N_BINS = 20


@dataclass(frozen=True)
class Attribute:
    name: str
    feature_type: str
    unit: str
    log: bool  # bin on log10 (heavy-tailed areas)
    value: Callable[[gpd.GeoDataFrame], Arr]
    keep: Callable[[gpd.GeoDataFrame], npt.NDArray[np.bool_]]


def _num(frame: gpd.GeoDataFrame, col: str) -> Arr:
    return np.asarray(frame[col], dtype=np.float64)


def _observed_height(frame: gpd.GeoDataFrame) -> npt.NDArray[np.bool_]:
    src = frame["height_source"].astype(str)
    return np.asarray(src.isin(OBSERVED_BUILDING_HEIGHT), dtype=bool)


def _all(frame: gpd.GeoDataFrame) -> npt.NDArray[np.bool_]:
    return np.ones(len(frame), dtype=bool)


def _crown_ratio(frame: gpd.GeoDataFrame) -> Arr:
    r = _num(frame, "crown_radius_m")
    with np.errstate(divide="ignore", invalid="ignore"):
        return _num(frame, "height_m") / (2.0 * r)


ATTRIBUTES: tuple[Attribute, ...] = (
    Attribute("footprint_area", "building", "m²", True, lambda f: _num(f, "area_m2"), _all),
    Attribute("height", "building", "m", False, lambda f: _num(f, "height_m"), _observed_height),
    Attribute("height", "tree", "m", False, lambda f: _num(f, "height_m"), _all),
    Attribute("crown_radius", "tree", "m", False, lambda f: _num(f, "crown_radius_m"), _all),
    Attribute("height_to_crown_width", "tree", "ratio", False, _crown_ratio, _all),
)

#: Attributes the product does not measure: reported, never scored (criterion: no false
#: precision).
NOT_OBSERVED: dict[str, str] = {
    "road.width": "carriageway widths come from the style's class table, not a measurement",
    "building.roof_form": "roofer's roof form is not in the companion layer (LoD only)",
}


def context_of(row_choices: Any, key: str) -> str:
    """The context label stored in a companion ``style_choices`` value."""
    if row_choices is None:
        return UNKNOWN
    doc = row_choices
    if isinstance(doc, str):
        try:
            doc = json.loads(doc)
        except ValueError:
            return UNKNOWN
    label = doc.get(key) if isinstance(doc, Mapping) else None
    return str(label) if label else UNKNOWN


def _edges(values: Arr, log: bool) -> Arr:
    v = np.log10(values[values > 0]) if log else values
    lo, hi = np.quantile(v, [0.01, 0.99]) if len(v) else (0.0, 1.0)
    if hi <= lo:
        hi = lo + 1.0
    return np.linspace(lo, hi, N_BINS + 1)


def _hist(values: Arr, edges: Arr, log: bool) -> Arr:
    v = np.log10(values[values > 0]) if log else values
    v = np.clip(v, edges[0], edges[-1])
    counts, _ = np.histogram(v, bins=edges)
    h: Arr = counts.astype(np.float64)
    total = h.sum()
    return h / total if total else h


def distances(model: Arr, held: Arr, edges: Arr, log: bool) -> dict[str, float]:
    """1-Wasserstein (attribute units; log10 units for log attributes) and Jensen-Shannon
    distance (base 2, 0..1) between a model sample and held-out evidence."""
    m = np.log10(model[model > 0]) if log else model
    h = np.log10(held[held > 0]) if log else held
    return {
        "w1": float(wasserstein_distance(m, h)),
        "js": float(jensenshannon(_hist(model, edges, log), _hist(held, edges, log), base=2)),
    }


def _seed(*parts: str) -> int:
    return BOOTSTRAP_SEED ^ int.from_bytes(hashlib.sha256("|".join(parts).encode()).digest()[:4])


def _resampler(blocks: Sequence[str]) -> Callable[[np.random.Generator], npt.NDArray[np.int64]]:
    keys = sorted(set(blocks))
    arr = np.asarray(blocks)
    idx = [np.flatnonzero(arr == k) for k in keys]

    def draw(rng: np.random.Generator) -> npt.NDArray[np.int64]:
        return np.concatenate([idx[j] for j in rng.integers(0, len(keys), len(keys))])

    return draw


def _bootstrap(
    model_ctx: Arr,
    ctx_blocks: Sequence[str],
    model_gen: Arr,
    held: Arr,
    held_blocks: Sequence[str],
    edges: Arr,
    log: bool,
    seed: int,
) -> dict[str, Any]:
    """Block-bootstrap 95% intervals of both distances and of their difference
    (generic minus context: positive when the context model is closer). Both the
    held-out blocks and the context's calibration blocks are resampled, so a context
    model fitted on few blocks carries its own uncertainty; the generic model, pooled
    over every context, is held fixed."""
    draw_held, draw_ctx = _resampler(held_blocks), _resampler(ctx_blocks)
    rng = np.random.default_rng(seed)
    out: dict[str, list[float]] = {"ctx_w1": [], "gen_w1": [], "gain_w1": [], "gain_js": []}
    for _ in range(BOOTSTRAP_N):
        h = held[draw_held(rng)]
        m = model_ctx[draw_ctx(rng)]
        c, g = distances(m, h, edges, log), distances(model_gen, h, edges, log)
        out["ctx_w1"].append(c["w1"])
        out["gen_w1"].append(g["w1"])
        out["gain_w1"].append(g["w1"] - c["w1"])
        out["gain_js"].append(g["js"] - c["js"])
    return {k: [round(float(q), 3) for q in np.quantile(v, [0.025, 0.975])] for k, v in out.items()}


def evaluate(
    companion: gpd.GeoDataFrame,
    units: Sequence[gpd.GeoDataFrame | None] = (),
    attributes: Sequence[Attribute] = ATTRIBUTES,
) -> dict[str, Any]:
    """The E2 report for one product's companion layer (see the module docstring)."""
    report: dict[str, Any] = {
        "method": (
            "context vs generic distributions fitted on calibration blocks, compared with "
            "held-out blocks by 1-Wasserstein and Jensen-Shannon distance, block-bootstrap "
            "95% intervals (ADR 0084)"
        ),
        "min_context_samples": MIN_CONTEXT_SAMPLES,
        "min_context_blocks": MIN_CONTEXT_BLOCKS,
        "not_observed": dict(NOT_OBSERVED),
        "attributes": {},
    }
    by_type: dict[str, tuple[gpd.GeoDataFrame, list[str], list[str], list[str]]] = {}
    for ftype, key in (("building", "context"), ("tree", "vegetation_context")):
        f = companion[companion["feature_type"] == ftype]
        f = f[f.geometry.notna()].reset_index(drop=True)
        blocks, _ = block_keys(list(f.geometry), units)
        labels = [context_of(c, key) for c in f["style_choices"]]
        by_type[ftype] = (f, blocks, labels, [split_of(b) for b in blocks])

    for att in attributes:
        f, blocks, labels, splits = by_type[att.feature_type]
        vals = att.value(f)
        ok = att.keep(f) & np.isfinite(vals) & ((vals > 0) if att.log else np.ones(len(f), bool))
        idx = np.flatnonzero(ok)
        v = vals[idx]
        blk = [blocks[i] for i in idx]
        lab = [labels[i] for i in idx]
        spl = np.asarray([splits[i] for i in idx])
        cal, held = spl == "cal", spl == "held"
        entry: dict[str, Any] = {
            "feature_type": att.feature_type,
            "unit": att.unit,
            "w1_unit": f"log10 {att.unit}" if att.log else att.unit,
            "n": len(v),
            "excluded": int(len(f) - len(v)),
            "contexts": {},
        }
        if not cal.any() or not held.any():
            entry["note"] = "no calibration or no held-out samples"
            report["attributes"][f"{att.feature_type}.{att.name}"] = entry
            continue
        edges = _edges(v[cal], att.log)
        generic = v[cal]
        groups: dict[str, str] = {}
        for label in sorted(set(lab)):
            m = np.asarray(lab) == label
            hb = {blk[i] for i in np.flatnonzero(m & held)}
            enough = (m & held).sum() >= MIN_CONTEXT_SAMPLES and len(hb) >= MIN_CONTEXT_BLOCKS
            groups[label] = label if enough and label != UNKNOWN else UNKNOWN
        grp = np.asarray([groups[x] for x in lab])
        for ctx in sorted(set(groups.values())):
            m = grp == ctx
            c_model, h = v[m & cal], v[m & held]
            h_blocks = [blk[i] for i in np.flatnonzero(m & held)]
            e: dict[str, Any] = {
                "pooled_labels": sorted({x for x, g in groups.items() if g == ctx} - {ctx}),
                "calibration": {
                    "n": len(c_model),
                    "blocks": len({blk[i] for i in np.flatnonzero(m & cal)}),
                },
                "held_out": {"n": len(h), "blocks": len(set(h_blocks))},
                "held_quantiles": [round(float(q), 2) for q in np.quantile(h, [0.1, 0.5, 0.9])]
                if len(h)
                else None,
            }
            if len(h) == 0:
                e["note"] = "no held-out samples"
            elif ctx == UNKNOWN or len(c_model) < MIN_CONTEXT_SAMPLES:
                e["generic"] = {
                    k: round(x, 3) for k, x in distances(generic, h, edges, att.log).items()
                }
                e["note"] = "too sparse for a context model: generic only (fallback)"
            else:
                d_c = distances(c_model, h, edges, att.log)
                d_g = distances(generic, h, edges, att.log)
                e["context"] = {k: round(x, 3) for k, x in d_c.items()}
                e["generic"] = {k: round(x, 3) for k, x in d_g.items()}
                c_blocks = [blk[i] for i in np.flatnonzero(m & cal)]
                ci = _bootstrap(c_model, c_blocks, generic, h, h_blocks, edges, att.log,
                                _seed(att.feature_type, att.name, ctx))  # fmt: skip
                e["ci95"] = ci
                lo = ci["gain_w1"][0]
                e["verdict"] = (
                    "context closer" if lo > 0 else
                    "generic closer" if ci["gain_w1"][1] < 0 else "no clear difference"
                )  # fmt: skip
            entry["contexts"][ctx] = e
        report["attributes"][f"{att.feature_type}.{att.name}"] = entry
    return report
