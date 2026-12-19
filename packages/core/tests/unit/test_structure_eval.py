# SPDX-License-Identifier: AGPL-3.0-or-later
"""E2: structural distributions by context against held-out evidence (ADR 0084)."""

from __future__ import annotations

import json

import geopandas as gpd
import numpy as np
from shapely.geometry import Point

from three_dgeo_tiles.stylecal import UNKNOWN
from three_dgeo_tiles.stylecal.structure import ATTRIBUTES, context_of, distances, evaluate

CRS = "EPSG:2193"


def _companion(seed: int = 0) -> gpd.GeoDataFrame:
    """Buildings in two contexts with different heights, spread over many 250 m blocks,
    plus a sparse context; trees in one context."""
    rng = np.random.default_rng(seed)
    rows = []
    for ctx, mean_h, n_blocks in (("tall", 20.0, 40), ("low", 5.0, 40), ("rare", 9.0, 2)):
        x0 = {"tall": 0.0, "low": 50_000.0, "rare": 100_000.0}[ctx]
        for b in range(n_blocks):
            for i in range(12):
                x, y = x0 + b * 300.0 + i * 5.0, 5_000_000.0 + (b % 7) * 300.0
                rows.append({
                    "feature_id": f"bldg:t:{ctx}:{b}:{i}", "feature_type": "building",
                    "height_m": max(1.0, rng.normal(mean_h, 1.5)), "height_source": "lidar_roofer",
                    "area_m2": float(rng.lognormal(5, 0.4)), "crown_radius_m": np.nan,
                    "style_choices": json.dumps({"context": ctx}), "geometry": Point(x, y),
                })  # fmt: skip
    for b in range(30):
        for i in range(10):
            rows.append({
                "feature_id": f"tree:t:{b}:{i}", "feature_type": "tree",
                "height_m": float(rng.normal(8, 2)), "height_source": "lidar_percentile",
                "area_m2": np.nan, "crown_radius_m": float(rng.normal(3, 0.5)),
                "style_choices": json.dumps({"vegetation_context": "street_tree"}),
                "geometry": Point(200_000.0 + b * 300.0, 5_000_000.0 + i),
            })  # fmt: skip
    return gpd.GeoDataFrame(rows, crs=CRS)


def test_context_label_parsing() -> None:
    assert context_of('{"context": "open_lowrise"}', "context") == "open_lowrise"
    assert context_of({"vegetation_context": "park"}, "vegetation_context") == "park"
    assert context_of(None, "context") == UNKNOWN
    assert context_of("not json", "context") == UNKNOWN
    assert context_of('{"context": ""}', "context") == UNKNOWN


def test_distances_are_zero_for_identical_samples() -> None:
    v = np.linspace(1, 10, 200)
    edges = np.linspace(1, 10, 21)
    d = distances(v, v, edges, log=False)
    assert d["w1"] == 0.0 and d["js"] == 0.0
    shifted = distances(v, v + 3, edges, log=False)
    assert abs(shifted["w1"] - 3.0) < 1e-9 and shifted["js"] > 0.3


def test_context_model_beats_generic_where_contexts_differ() -> None:
    rep = evaluate(_companion())
    h = rep["attributes"]["building.height"]["contexts"]
    assert h["tall"]["verdict"] == "context closer"
    assert h["low"]["verdict"] == "context closer"
    assert h["tall"]["context"]["w1"] < h["tall"]["generic"]["w1"]
    lo, hi = h["tall"]["ci95"]["gain_w1"]
    assert 0 < lo <= hi
    # The sparse context is pooled and scored against the generic model only (fallback).
    assert h[UNKNOWN]["pooled_labels"] == ["rare"]
    assert "context" not in h[UNKNOWN] and "generic" in h[UNKNOWN]
    # Unobserved attributes are listed, never scored.
    assert "road.width" in rep["not_observed"]
    assert {f"{a.feature_type}.{a.name}" for a in ATTRIBUTES} == set(rep["attributes"])


def test_report_is_deterministic_and_only_observed_heights_count() -> None:
    comp = _companion()
    comp.loc[0:4, "height_source"] = "overture"  # footprint-record heights are not evidence
    a, b = evaluate(comp), evaluate(comp)
    assert a == b
    assert a["attributes"]["building.height"]["excluded"] == 5
    assert a["attributes"]["building.footprint_area"]["excluded"] == 0
