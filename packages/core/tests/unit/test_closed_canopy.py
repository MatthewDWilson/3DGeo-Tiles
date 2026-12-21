"""Closed canopy (ADR 0099): only emergents stay trees; off by default."""

from three_dgeo_tiles.vegetation.chm import Tree
from three_dgeo_tiles.vegetation.stage import closed_canopy_split


def _tree(h: float) -> Tree:
    return Tree(0, 0, 0.0, 0.0, h, 20.0, 2.5)


def test_off_by_default_keeps_every_tree() -> None:
    trees = [_tree(h) for h in (4.0, 18.0, 30.0)]
    assert closed_canopy_split(trees, {}) == (trees, 0)


def test_only_emergents_stay_trees() -> None:
    trees = [_tree(h) for h in (4.0, 18.0, 25.0, 30.0)]
    kept, merged = closed_canopy_split(trees, {"emergent_min_m": 25.0, "patch_min_m": 5.0})
    assert [t.height for t in kept] == [25.0, 30.0] and merged == 2
