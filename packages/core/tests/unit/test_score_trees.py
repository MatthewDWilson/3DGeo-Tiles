# SPDX-License-Identifier: AGPL-3.0-or-later
"""Trees scored against a city's register (v1.0 plan, V5(d)), on made-up trees."""

from __future__ import annotations

import importlib.util
import itertools
import sys
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pytest
import shapely

from three_dgeo_tiles.config import repo_root

SCRIPT = (repo_root() or Path.cwd()) / "scripts" / "evaluate" / "score_trees.py"
spec = importlib.util.spec_from_file_location("score_trees", SCRIPT)
assert spec is not None and spec.loader is not None
st = importlib.util.module_from_spec(spec)
sys.modules["score_trees"] = st
spec.loader.exec_module(st)

AOI = shapely.box(0, 0, 1000, 1000)


def _drawn(xy: Any, height: Any = 10.0, radius: Any = 2.0) -> gpd.GeoDataFrame:
    n = len(xy)
    return gpd.GeoDataFrame(
        {"height_m": np.broadcast_to(height, n), "crown_radius_m": np.broadcast_to(radius, n)},
        geometry=shapely.points(xy),
    )


def _register(xy: Any, height: Any = np.nan, crown: Any = np.nan) -> gpd.GeoDataFrame:
    n = len(xy)
    return gpd.GeoDataFrame(
        {"height": np.broadcast_to(height, n), "crown": np.broadcast_to(crown, n)},
        geometry=shapely.points(xy),
    )


def test_one_drawn_tree_answers_for_one_registered_tree() -> None:
    reg, own = np.array([[0.0, 0], [1, 0], [50, 0]]), np.array([[0.4, 0.0], [90, 0]])
    i, j = st.match(reg, own, 3.0)
    assert (i.tolist(), j.tolist()) == ([0], [0])


def test_the_most_matches_win_over_the_nearest_pair() -> None:
    """The nearest pair (1 and 0, 0.5 m) would leave tree 0 without a match."""
    reg, own = np.array([[0.0, 0], [3, 0]]), np.array([[2.5, 0.0], [5.5, 0]])
    i, j = st.match(reg, own, 3.0)
    assert dict(zip(i.tolist(), j.tolist(), strict=True)) == {0: 0, 1: 1}


def test_match_agrees_with_trying_every_pairing() -> None:
    rng = np.random.default_rng(7)
    for _ in range(30):
        reg, own = rng.uniform(0, 8, (4, 2)), rng.uniform(0, 8, (5, 2))
        d = np.hypot(*(reg[:, None] - own[None]).transpose(2, 0, 1))
        best = (0, 0.0)
        for p in itertools.permutations(range(5), 4):
            ok = [d[a, b] for a, b in enumerate(p) if d[a, b] <= 3.0]
            best = min(best, (-len(ok), sum(ok)))
        i, j = st.match(reg, own, 3.0)
        assert len(i) == -best[0]
        assert d[i, j].sum() == pytest.approx(best[1])


def test_no_trees_no_matches() -> None:
    none = np.empty((0, 2))
    assert len(st.match(none, np.zeros((1, 2)), 3.0)[0]) == 0
    assert len(st.match(np.zeros((1, 2)), none, 3.0)[0]) == 0
    assert len(st.match(np.zeros((1, 2)), np.full((1, 2), 9.0), 3.0)[0]) == 0


def test_a_dense_wood_matches_by_chance() -> None:
    """Trees everywhere find any register; a few trees at the right places don't."""
    rng = np.random.default_rng(3)
    reg = rng.uniform(100, 900, (200, 2))
    wood = np.stack(np.meshgrid(np.arange(0, 1000, 4.0), np.arange(0, 1000, 4.0)), -1)
    wood = wood.reshape(-1, 2)
    assert st.by_chance(reg, lambda xy: st.share_found(xy, wood, 3.0)) > 0.95
    assert st.by_chance(reg, lambda xy: st.share_found(xy, reg, 3.0)) < 0.05


def test_the_report() -> None:
    reg = _register(
        [(100, 100), (200, 200), (300, 300), (400, 400), (10, 500)],
        height=[8.0, 12.0, np.nan, 25.0, 9.0], crown=[4.0, 6.0, np.nan, np.nan, 3.0],
    )  # fmt: skip
    own = _drawn([(101, 100), (200, 202), (300, 305), (700, 700)],
                 height=[7.0, 15.0, 9.0, 9.0], radius=[2.5, 3.0, 6.0, 2.0])  # fmt: skip
    r, table = st.score(reg, own, [shapely.box(390, 390, 410, 410)], AOI, 3.0)
    assert r["registered"] == 4  # the fifth stands too near the site's edge
    assert (r["found"], r["found_share"]) == (2, 0.5)
    assert r["under_crown_share"] == 1.0  # the third under a wide crown, the fourth in canopy
    assert r["distance_m"]["median"] == pytest.approx(1.5)
    assert r["height_m"]["n"] == 2
    assert r["height_m"]["median"] == pytest.approx(1.0)  # -1 and +3
    assert r["crown_diameter_m"]["median"] == pytest.approx(0.5)  # +1 and 0
    assert r["by_height"]["20 m and over"]["found_share"] == 0.0
    assert r["by_height"]["5 to 10 m"]["registered"] == 1
    assert table["distance_m"].notna().tolist() == [True, True, False, False]


def test_what_became_of_the_trees_that_were_not_found() -> None:
    reg = _register([(200, 200), (203.5, 200), (300, 300), (400, 400), (500, 500)])
    own = _drawn([(200, 200), (304, 300)], radius=[5.0, 6.0])
    r, table = st.score(reg, own, [shapely.box(390, 390, 410, 410)], AOI, 3.0)
    assert table["outcome"].tolist() == [
        "found", "in_another_trees_crown", "crown_off_centre", "in_a_canopy_patch", "not_drawn"
    ]  # fmt: skip
    assert set(r["outcome"].values()) == {0.2}
    assert r["under_crown_share"] == 0.8
    assert r["under_crown_by_chance"] == 0.0


def test_a_register_from_elsewhere_stops() -> None:
    with pytest.raises(SystemExit, match="no registered tree"):
        st.score(_register([(5000, 5000)]), _drawn([(1, 1)]), [], AOI, 3.0)


def test_a_filter_on_a_missing_column_stops() -> None:
    reg = _register([(1, 1), (2, 2)])
    reg["status"] = ["Current", "Removed"]
    assert len(st.keep(reg, {"status": ["Current"]})) == 1
    with pytest.raises(SystemExit, match="no column 'state'"):
        st.keep(reg, {"state": ["Current"]})
