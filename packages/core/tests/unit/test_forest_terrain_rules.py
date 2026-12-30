# SPDX-License-Identifier: AGPL-3.0-or-later
"""The comparison of rules for the ground under trees (v1.0 plan V5b)."""

from __future__ import annotations

import importlib.util
from pathlib import Path

import numpy as np

SCRIPT = Path(__file__).parents[4] / "scripts/evaluate/forest_terrain_rules.py"
spec = importlib.util.spec_from_file_location("forest_terrain_rules", SCRIPT)
assert spec and spec.loader
rules = importlib.util.module_from_spec(spec)
spec.loader.exec_module(rules)


def test_the_lower_model_is_taken_under_canopy_only() -> None:
    ged = np.full((90, 180), 10.0)
    corrected = np.full((90, 180), 7.0)
    corrected[:20] = 12.0  # higher than GEDTM30 here: GEDTM30 stays
    canopy = np.zeros((90, 180))
    canopy[:, 90:] = 20.0
    out = rules.lower_under_canopy(ged, corrected, canopy, 3.0, 2.0)
    assert (out[:, :75] == 10.0).all()  # open ground, away from the edge
    assert (out[20:, 105:] == 7.0).all()
    assert (out[:20] == 10.0).all()


def test_a_share_is_never_chosen_on_the_site_it_is_scored_at() -> None:
    errors = {
        "a": {"0.85": 1.0, "1.05": 9.0},
        "b": {"0.85": 5.0, "1.05": 2.0},
        "c": {"0.85": 5.0, "1.05": 2.0},
    }
    assert rules.held_out(errors, "a") == ("1.05", 9.0)
    assert rules.held_out(errors, "b") == ("0.85", 5.0)


def test_a_summary_needs_enough_blocks() -> None:
    e = np.array([3.0, -4.0] * 10)
    assert rules.summary(e, e > 0) is None
    s = rules.summary(e, np.ones(e.shape, bool))
    assert s is not None and s["blocks"] == 20 and s["rmse"] == 3.54


def test_the_table_scores_each_rule_on_its_own_errors() -> None:
    def shares(a: float, b: float) -> dict[str, dict[str, dict[str, float]]]:
        return {"0.85": {"forest": {"rmse": a}}, "1.05": {"forest": {"rmse": b}}}

    site = {
        "gedtm30": {"forest": {"rmse": 6.0}},
        "corrected": shares(5.0, 4.0),
        "lower": {"3": shares(3.0, 2.0), "10": shares(3.5, 2.5)},
    }
    doc = rules.table({"a": site, "b": site})
    assert doc["gedtm30_mean"] == 6.0
    assert doc["corrected"]["held_out_mean"] == 4.0
    assert doc["lower, canopy over 3 m"]["held_out_mean"] == 2.0
    assert doc["lower, canopy over 10 m"]["held_out_mean"] == 2.5
