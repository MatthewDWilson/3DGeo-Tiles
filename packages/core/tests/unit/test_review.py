# SPDX-License-Identifier: AGPL-3.0-or-later
"""E3: fixed review views per context and the per-context product summary (ADR 0085)."""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
from shapely.geometry import Point

from three_dgeo_tiles.stylecal.review import MIN_FEATURES, pick_views, summarise

CRS = "EPSG:2193"


def _companion() -> gpd.GeoDataFrame:
    rows = []
    # Two dense cells of open_lowrise houses, one of compact_lowrise, one too-sparse context.
    for ctx, x0, n in (("open_lowrise", 0.0, 20), ("open_lowrise", 400.0, 12),
                       ("compact_lowrise", 1000.0, 10), ("industrial", 2000.0, 3)):  # fmt: skip
        for i in range(n):
            arch = "detached_house" if i % 2 else "outbuilding"
            evidence = "none" if i == 0 else "land"
            ch = {"context": ctx, "archetype": arch, "archetype_evidence": evidence,
                  "facade_variant": i % 3}  # fmt: skip
            rows.append({"feature_id": f"bldg:t:{ctx}:{x0}:{i}", "feature_type": "building",
                         "style_choices": json.dumps(ch), "ground_elev_m": 5.0,
                         "base_elev_m": None, "fallback_reason": "",
                         "geometry": Point(x0 + 10 + i, 10.0).buffer(3)})  # fmt: skip
    for i in range(9):
        rows.append({"feature_id": f"tree:t:{i}", "feature_type": "tree",
                     "style_choices": {"vegetation_context": "street_tree", "archetype": "conifer",
                                       "detail": "low"},
                     "ground_elev_m": None, "base_elev_m": 4.0, "fallback_reason": "",
                     "geometry": Point(3000.0 + i, 50.0)})  # fmt: skip
    return gpd.GeoDataFrame(rows, crs=CRS)


def test_views_are_per_context_and_deterministic() -> None:
    comp = _companion()
    views = pick_views(comp, per_context=2)
    keys = [(v.kind, v.context) for v in views]
    assert keys.count(("building", "open_lowrise")) == 2
    assert keys.count(("building", "compact_lowrise")) == 1
    assert ("building", "industrial") not in keys  # fewer than MIN_FEATURES in any cell
    assert ("tree", "street_tree") in keys
    assert all(v.n >= MIN_FEATURES for v in views)
    assert views == pick_views(comp.iloc[::-1].reset_index(drop=True), per_context=2)
    tree = next(v for v in views if v.kind == "tree")
    assert tree.z == 4.0 and tree.pitch_deg < 0


def test_summary_counts_variants_fallbacks_size_and_time(tmp_path: Path) -> None:
    (tmp_path / "qa").mkdir()
    (tmp_path / "qa" / "stages.json").write_text(
        json.dumps({"prepare": {"seconds": 10.0}, "buildings": {"seconds": 5.5}})
    )
    (tmp_path / "style_profile.json").write_text(json.dumps({"id": "x", "version": "1.0.0"}))
    rep = summarise(tmp_path, _companion())
    assert rep["build_seconds"] == 15.5 and rep["style_profile"] == "x@1.0.0"
    assert rep["size_bytes"] > 0
    open_lr = rep["contexts"]["building"]["open_lowrise"]
    assert open_lr["features"] == 32
    assert open_lr["distinct_variants"] == {"archetype": 2, "facade_variant": 3}
    assert open_lr["fallbacks"] == {"archetype_without_evidence": 2}
    assert rep["contexts"]["tree"]["street_tree"]["variants"]["archetype"] == {"conifer": 9}


def test_summary_ignores_missing_reasons_and_marks_unstyled_buildings(tmp_path: Path) -> None:
    rows = [
        {"feature_id": "bldg:a", "feature_type": "building", "style_choices": "{}",
         "fallback_reason": float("nan"), "geometry": Point(0, 0).buffer(3)},
        {"feature_id": "bldg:b", "feature_type": "building", "style_choices": "{}",
         "fallback_reason": None, "geometry": Point(9, 0).buffer(3)},
    ]  # fmt: skip
    rep = summarise(tmp_path, gpd.GeoDataFrame(rows, crs=CRS))
    assert rep["contexts"]["building"]["unknown"]["fallbacks"] == {
        "catch_all_context": 2,
        "style_not_applied": 2,
    }
