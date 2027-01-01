"""Two crown colours per model at mid range (ADR 0101, amendment)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import mid_tints

GREENS = {"#203a1c": 40, "#26421f": 60, "#2b4a24": 20, "#6f9150": 30, "#7f9a5a": 90}


def _light(colour: str) -> np.ndarray:
    v = np.array([int(colour[i : i + 2], 16) / 255 for i in (1, 3, 5)])
    return np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)


def test_the_dark_and_the_light_colours_become_one_each() -> None:
    drawn = mid_tints.two_tints(GREENS)
    assert set(drawn) == set(GREENS)
    dark, light = list(GREENS)[:3], list(GREENS)[3:]
    assert len({drawn[c] for c in dark}) == len({drawn[c] for c in light}) == 1
    assert drawn[dark[0]] != drawn[light[0]]


def test_the_trees_together_stay_as_bright() -> None:
    drawn = mid_tints.two_tints(GREENS)
    before = sum(n * _light(c) for c, n in GREENS.items())
    after = sum(n * _light(drawn[c]) for c, n in GREENS.items())
    assert after == pytest.approx(before, rel=0.02)


def test_the_cut_follows_the_trees_not_the_palette() -> None:
    """Three even steps: the cut leaves the common colour nearly as it was."""
    steps = ["#202020", "#505050", "#707070"]
    few_dark = mid_tints.two_tints(dict(zip(steps, (1, 500, 500), strict=True)))
    assert few_dark[steps[0]] == few_dark[steps[1]] != few_dark[steps[2]] == steps[2]
    few_light = mid_tints.two_tints(dict(zip(steps, (500, 500, 1), strict=True)))
    assert few_light[steps[1]] == few_light[steps[2]] != few_light[steps[0]] == steps[0]


@pytest.mark.parametrize("trees", [{}, {"#335522": 7}, {"#335522": 7, "#88aa66": 1}])
def test_one_or_two_colours_stay_as_they_are(trees: dict[str, int]) -> None:
    assert mid_tints.two_tints(trees) == {c: c for c in trees}


def test_the_order_the_trees_come_in_makes_no_difference() -> None:
    assert mid_tints.two_tints(GREENS) == mid_tints.two_tints(dict(reversed(GREENS.items())))
