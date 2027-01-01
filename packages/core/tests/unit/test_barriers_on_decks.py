# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mapped walls and fences on a bridge stand on its deck (ADR 0038, amendment)."""

from __future__ import annotations

import dataclasses
from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.barriers import rules
from three_dgeo_tiles.barriers.on_decks import DeckGround, DeckIndex, source_level
from three_dgeo_tiles.transport.bridges import DeckLine, DeckProfile, measured_decks

BCFG = {
    "station_m": 2.0,
    "sample_half_width_m": 1.5,
    "median_window": 5,
    "max_extend_m": 15.0,
    "max_grade": 0.08,
    "max_grade_marked": 0.12,
    "max_grade_stairs": 0.8,
    "end_pin_m": 1.0,
}
LINE = shapely.LineString([(0, 0), (100, 0)])


def _flat(z: float) -> Any:
    return lambda x, y: np.full(len(np.asarray(x)), z)


def _deck(z: float, level: int = 1, line: shapely.LineString = LINE) -> Any:
    n = int(line.length // 2) + 1
    s = np.linspace(0.0, line.length, n)
    prof = DeckProfile(s, np.full(n, z), "dsm_median", 1.0, 0.0, (0.0, 0.0))
    return DeckLine(line, 8.0, level), prof


@pytest.mark.parametrize(
    ("rec", "level"),
    [
        ({"level": 1}, 1),  # Grafton Bridge
        ({"level": None, "source_tags": {"level": "1", "barrier": "wall"}}, 1),  # Luxembourg
        ({"level": None, "source_tags": {"layer": "2"}}, 2),
        ({"level": None, "source_tags": {"level": "0;1"}}, 1),
        ({"level": None, "source_tags": {"bridge": "yes"}}, 1),
        ({"level": None, "source_tags": {"bridge": "no"}}, 0),
        ({"level": None, "source_tags": {"level": "roof"}}, 0),
        ({"level": -1}, 0),
        ({"level": None, "source_tags": None}, 0),
        ({}, 0),
    ],
)
def test_the_level_comes_from_the_source(rec: dict[str, Any], level: int) -> None:
    assert source_level(rec) == level


def test_the_share_over_decks() -> None:
    index = DeckIndex([_deck(20.0)[0]], margin_m=2.0)
    assert index.share(shapely.LineString([(0, 5), (100, 5)])) == pytest.approx(1.0)
    assert index.share(shapely.LineString([(50, 5), (250, 5)])) == pytest.approx(0.25)
    assert index.share(shapely.LineString([(0, 50), (100, 50)])) == 0.0
    assert DeckIndex([], 2.0).share(LINE) == 0.0


def test_a_wall_follows_the_deck_and_returns_to_the_terrain_without_a_step() -> None:
    g = DeckGround([_deck(20.0)], 1, _flat(5.0), margin_m=2.0, blend_m=6.0)
    x = np.array([50.0, 100.0, 105.9, 106.0, 109.0, 112.0, 130.0])
    z = g(x, np.zeros(7))
    # the deck and its margin (4 + 2 m), half way, then the ground
    assert z == pytest.approx([20.0, 20.0, 20.0, 20.0, 12.5, 5.0, 5.0])
    s = np.arange(90.0, 130.0, 0.5)
    assert np.abs(np.diff(g(s, np.zeros(len(s))))).max() < 1.5


def test_a_wall_takes_the_highest_deck_that_is_not_above_it() -> None:
    over = shapely.LineString([(50, -50), (50, 50)])
    decks = [_deck(10.0, 1), _deck(20.0, 2, over), _deck(30.0, 3)]
    at = np.array([50.0]), np.array([0.0])
    assert DeckGround(decks, 1, _flat(0.0), 2.0, 6.0)(*at) == pytest.approx([10.0])
    assert DeckGround(decks, 2, _flat(0.0), 2.0, 6.0)(*at) == pytest.approx([20.0])
    # no deck at its level or lower: the lowest one above it (Luxembourg)
    assert DeckGround(decks[1:], 1, _flat(0.0), 2.0, 6.0)(*at) == pytest.approx([20.0])


def test_a_wall_is_never_below_the_terrain_nor_without_a_height() -> None:
    at = np.array([50.0, 500.0]), np.array([0.0, 0.0])
    assert DeckGround([_deck(20.0)], 1, _flat(25.0), 2.0, 6.0)(*at) == pytest.approx([25.0, 25.0])
    z = DeckGround([_deck(20.0)], 1, _flat(np.nan), 2.0, 6.0)(*at)
    assert z[0] == 20.0 and np.isnan(z[1])  # as on the terrain, the mesh fills it in


def test_measured_decks_are_the_bridge_parts_with_their_heights() -> None:
    rec = {
        "feature_id": "r",
        "geometry": LINE,
        "linear_ranges": '[{"from":0.0,"to":0.2,"level":0,"flags":[]},'
        '{"from":0.2,"to":0.8,"level":1,"flags":["is_bridge"]},'
        '{"from":0.8,"to":1.0,"level":0,"flags":[]}]',
    }

    def dsm(x: Any, y: Any) -> Any:
        x = np.asarray(x)
        return np.where((x > 15) & (x < 85), 5.0, 0.0)  # the bank is 5 m further out

    def dem(x: Any, y: Any) -> Any:
        x = np.asarray(x)
        return np.where((x > 15) & (x < 85), 0.0, 5.0)

    ((deck, prof),) = measured_decks([rec], lambda r: 8.0, [], dsm, dem, BCFG)
    assert deck.level == 1 and deck.width_m == 8.0
    assert deck.line.length > 60.0  # moved out to the bank, as the road is drawn
    assert np.allclose(prof.z, 5.0)


def test_the_level_survives_the_way_through_the_stage() -> None:
    """The first Grafton build moved no wall: clipping to the site dropped the level."""
    rec = {
        "id": "w", "subtype": "barrier", "class": "wall", "level": 1, "height": 1.5,
        "geometry": shapely.LineString([(-50, 5), (150, 5)]),
    }  # fmt: skip
    aoi = shapely.box(0, -50, 100, 50)
    (b,) = rules.mapped_barriers([rec], {"mapped": {"wall": "wall"}}, aoi.buffer(20))
    assert b.level == 1
    out = rules.clip_unique([b, b], aoi)
    assert list(out) == [b.feature_id, f"{b.feature_id}:2"]
    for fid, c in out.items():
        assert c == dataclasses.replace(b, feature_id=fid, line=c.line)
        assert c.level == 1 and c.line.length == pytest.approx(100.0)
    assert rules.clip_unique([b], shapely.box(500, 500, 600, 600)) == {}
