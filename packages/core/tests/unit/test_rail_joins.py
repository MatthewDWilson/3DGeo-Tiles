"""Rail profiles meet at one height where segments join (ADR 0024 amendment)."""

from __future__ import annotations

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.transport.rail import join_profiles

CFG = {"max_grade": 0.01, "join_m": 0.5, "blend_m": 60.0}


def _part(coords, z):
    ln = shapely.LineString(coords)
    st = np.linspace(0.0, ln.length, len(z))
    return {
        "line": shapely.to_wkb(ln, hex=True),
        "stations": list(st),
        "z": list(z),
        "ground": list(z),
    }


def test_two_ends_at_a_node_take_their_mean_and_ramp_back() -> None:
    a = _part([(0, 0), (400, 0)], np.full(201, 10.0))
    b = _part([(400, 0), (800, 0)], np.full(201, 12.0))
    out, st = join_profiles({"a": [a], "b": [b]}, CFG)
    za, zb = out["a"][0]["z"], out["b"][0]["z"]
    assert za[-1] == pytest.approx(11.0) and zb[0] == pytest.approx(11.0)
    assert za[0] == pytest.approx(10.0) and zb[-1] == pytest.approx(12.0)  # far ends untouched
    assert st["joins"] == 2 and st["ends_moved"] == 2 and st["step_max_m"] == pytest.approx(1.0)
    # the ramp keeps to the grade: 1 m over at least 100 m
    assert np.abs(np.diff(za)).max() / 2.0 <= 0.01 + 1e-9


def test_a_branch_end_takes_the_main_lines_height() -> None:
    main = _part([(0, 0), (800, 0)], np.linspace(10.0, 14.0, 401))
    branch = _part([(400, 0.2), (400, 300)], np.full(151, 13.0))
    out, _ = join_profiles({"m": [main], "b": [branch]}, CFG)
    assert np.allclose(out["m"][0]["z"], main["z"], atol=1e-3)  # the main line keeps its profile
    assert out["b"][0]["z"][0] == pytest.approx(12.0, abs=0.02)


def test_unconnected_profiles_are_left_alone() -> None:
    a = _part([(0, 0), (100, 0)], np.full(51, 10.0))
    b = _part([(0, 50), (100, 50)], np.full(51, 15.0))
    out, st = join_profiles({"a": [a], "b": [b]}, CFG)
    assert np.allclose(out["a"][0]["z"], a["z"]) and np.allclose(out["b"][0]["z"], b["z"])
    assert st["joins"] == 0


def test_a_line_at_another_level_is_not_pulled_onto_the_line_below() -> None:
    main = _part([(0, 0), (800, 0)], np.full(401, 10.0))
    over = _part([(400, 0.2), (400, 300)], np.full(151, 16.0))  # 6 m above: a bridge
    out, st = join_profiles({"m": [main], "o": [over]}, CFG)
    assert np.allclose(out["o"][0]["z"], over["z"]) and st["branch_ends_left_apart"] == 1
