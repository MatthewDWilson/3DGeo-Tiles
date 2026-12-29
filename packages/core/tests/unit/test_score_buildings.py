# SPDX-License-Identifier: AGPL-3.0-or-later
"""``scripts/evaluate/score_buildings.py``: buildings against official ones."""

from __future__ import annotations

import importlib.util
import sys
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest
import shapely

REPO = Path(__file__).resolve().parents[4]


@pytest.fixture(scope="module")
def score() -> ModuleType:
    spec = importlib.util.spec_from_file_location(
        "score_buildings", REPO / "scripts/evaluate/score_buildings.py"
    )
    assert spec is not None and spec.loader is not None
    module = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = module  # dataclasses look their module up
    spec.loader.exec_module(module)
    return module


def solid(
    score: ModuleType, name: str, x: float, w: float, eaves: float, ridge: float, **info: Any
) -> Any:
    """A building ``w`` by 10 m at ``x``, its ridge along the middle (y = 5)."""
    e, r = eaves, ridge
    a, b = x, x + w
    xyz = np.array(
        [[a, 0, e], [b, 0, e], [b, 5, r], [a, 5, r], [b, 10, e], [a, 10, e], [a, 0, 0], [b, 0, 0]],
        dtype=np.float64,
    )
    roof = [[0, 1, 2], [0, 2, 3], [3, 2, 4], [3, 4, 5]]
    wall = [[6, 7, 1], [6, 1, 0]]
    return score.Solid(name, xyz, np.array(roof + wall), shapely.box(a, 0, b, 10), info)


def test_a_building_that_is_the_same_scores_zero(score: ModuleType) -> None:
    ref = solid(score, "r", 0, 12, 5, 8)
    rows, extra = score.compare([solid(score, "b", 0, 12, 5, 8, lod="LoD2.2")], [ref])
    (row,) = rows
    assert row["found"] and row["covered"] == 1.0 and row["lod"] == "LoD2.2"
    assert row["points"] > 100
    assert abs(row["height_m"]) < 1e-9 and row["roof_rmse_m"] < 1e-9
    assert extra == [{"id": "b", "area_m2": 120.0, "covered": 1.0}]


def test_height_and_roof_shape_are_told_apart(score: ModuleType) -> None:
    ref = solid(score, "r", 0, 12, 5, 8)
    # the same roof, half a metre higher: a height error and no shape error
    (up,), _ = score.compare([solid(score, "b", 0, 12, 5.5, 8.5)], [ref])
    assert up["height_m"] == pytest.approx(0.5)
    assert up["roof_rmse_m"] == pytest.approx(0.5)
    assert up["roof_shape_rmse_m"] == pytest.approx(0.0, abs=1e-9)
    # a flat roof at the middle height: a real shape error. The height difference isn't
    # zero, because the margin inside the walls leaves out more of the eaves
    (flat,), _ = score.compare([solid(score, "b", 0, 12, 6.5, 6.5)], [ref])
    assert -0.35 < flat["height_m"] < 0.0
    assert flat["roof_shape_rmse_m"] > 0.7


def test_missing_and_extra_buildings_are_counted(score: ModuleType) -> None:
    refs = [solid(score, "r1", 0, 12, 5, 8), solid(score, "r2", 40, 12, 5, 8)]
    # covers a third of r1 only, and one stands where no official building is
    built = [solid(score, "b1", 0, 4, 5, 8), solid(score, "b2", 80, 2, 3, 3)]
    rows, extra = score.compare(built, refs)
    assert [r["found"] for r in rows] == [False, False]
    assert "height_m" not in rows[0]
    out = score.report(rows, extra, built, refs)
    assert out["all"]["official"] == 2 and out["all"]["found"] == 0
    assert out["built"] == {
        "buildings": 2, "extra": 1, "extra_share": 0.5, "extra_under_30_m2": 1
    }  # fmt: skip
    assert out["footprint_area"]["official_covered_share"] == pytest.approx(40 / 240, abs=1e-4)


def test_two_built_halves_find_one_official_building(score: ModuleType) -> None:
    ref = solid(score, "r", 0, 12, 5, 8)
    halves = [solid(score, "b1", 0, 6, 5, 8, lod="LoD1"), solid(score, "b2", 6, 6, 5, 8)]
    (row,), _ = score.compare(halves, [ref])
    assert row["found"] and abs(row["height_m"]) < 1e-9


def test_a_surface_shows_whose_error_it_is(score: ModuleType) -> None:
    ref = solid(score, "r", 0, 12, 5, 5)
    built = solid(score, "b", 0, 12, 5.4, 5.4)
    (row,), _ = score.compare([built], [ref], lambda x, y: np.full(len(x), 5.4))
    assert row["built_minus_surface_m"] == pytest.approx(0.0)
    assert row["reference_minus_surface_m"] == pytest.approx(-0.4)


def test_no_buildings_at_all(score: ModuleType) -> None:
    ref = solid(score, "r", 0, 12, 5, 8)
    rows, extra = score.compare([], [ref])
    out = score.report(rows, extra, [], [ref])
    assert out["all"]["found_share"] == 0.0 and out["built"]["extra_share"] is None
    assert out["all"]["height_m"]["n"] == 0


def test_size_classes(score: ModuleType) -> None:
    assert [score.size_class(a) for a in (5, 30, 99.9, 100, 500)] == [
        "under 30 m2", "30 to 100 m2", "30 to 100 m2", "100 to 500 m2", "500 m2 and over"
    ]  # fmt: skip


def test_the_number_of_processes_changes_nothing(score: ModuleType) -> None:
    refs = [solid(score, f"r{i}", 20 * i, 12, 5, 8) for i in range(12)]
    built = [solid(score, f"b{i}", 20 * i, 12, 5 + i / 10, 8) for i in range(12)]
    assert score.compare(built, refs, workers=3) == score.compare(built, refs)
