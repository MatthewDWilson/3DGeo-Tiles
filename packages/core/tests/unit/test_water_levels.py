# SPDX-License-Identifier: AGPL-3.0-or-later
"""A water body with hardly any water points takes the connected water's level (row 63)."""

from __future__ import annotations

import pytest
import shapely

from three_dgeo_tiles.water.levels import LIDAR, connected_levels

CFG = {"min_points_m2": 0.05, "agree_m": 0.2}
#: A basin of 10,000 m2 between a river and a harbour, as at Basel.
BASIN = ("basin", shapely.box(100, 0, 200, 100))
RIVER = ("river", shapely.box(0, 0, 100, 500))
HARBOUR = ("harbour", shapely.box(200, 0, 300, 100))
FAR = ("far", shapely.box(900, 0, 1000, 100))


def test_a_basin_with_few_points_takes_the_level_around_it() -> None:
    levels = {
        "basin": (245.04, LIDAR, 110),
        "river": (244.14, LIDAR, 49_000),
        "harbour": (244.09, LIDAR, 9_000),
        "far": (250.0, LIDAR, 30),
    }
    assert connected_levels([BASIN, RIVER, HARBOUR, FAR], levels, CFG) == ({"basin": 244.14}, {})


@pytest.mark.parametrize(("harbour", "taken"), [(244.33, True), (244.35, False)])
def test_the_neighbours_must_agree_with_each_other(harbour: float, taken: bool) -> None:
    """``agree_m`` compares the bodies it touches, not the basin's own level (0.9 m off).
    Where they disagree, the basin keeps its own."""
    levels = {
        "basin": (245.04, LIDAR, 110),
        "river": (244.14, LIDAR, 49_000),
        "harbour": (harbour, LIDAR, 9_000),
    }
    got = connected_levels([BASIN, RIVER, HARBOUR], levels, CFG)
    around = {"basin": [harbour, 244.14]}
    assert got == (({"basin": 244.14}, {}) if taken else ({}, around))


def test_a_reach_between_two_weirs_keeps_its_level() -> None:
    levels = {
        "basin": (403.68, LIDAR, 110),
        "river": (404.98, LIDAR, 49_000),
        "harbour": (402.71, LIDAR, 9_000),
    }
    got = connected_levels([BASIN, RIVER, HARBOUR], levels, CFG)
    assert got == ({}, {"basin": [402.71, 404.98]})


def test_one_body_alone_confirms_nothing() -> None:
    """It may be above a weir or a rapid. QA lists the body."""
    levels = {"basin": (245.04, LIDAR, 110), "river": (244.14, LIDAR, 49_000)}
    assert connected_levels([BASIN, RIVER], levels, CFG) == ({}, {"basin": [244.14]})


@pytest.mark.parametrize(
    ("basin", "around"),
    [
        ((245.04, LIDAR, 500), (244.14, LIDAR, 49_000)),  # enough points of its own
        ((248.28, "dem_p5", 0), (241.3, LIDAR, 49_000)),  # a canal above them
        ((245.04, LIDAR, 110), (244.14, LIDAR, 400)),  # the others have few points too
        ((245.04, LIDAR, 110), (244.14, "dem_p5", 9)),  # their level is from the ground
    ],
)
def test_other_bodies_keep_their_level(
    basin: tuple[float, str, int], around: tuple[float, str, int]
) -> None:
    levels = {"basin": basin, "river": around, "harbour": around}
    assert connected_levels([BASIN, RIVER, HARBOUR], levels, CFG) == ({}, {})


def test_none() -> None:
    assert connected_levels([], {}, CFG) == ({}, {})
