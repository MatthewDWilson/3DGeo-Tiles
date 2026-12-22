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


def test_canopy_vertex_colours_vary_by_cell_and_shade_low_vertices() -> None:
    import numpy as np

    from three_dgeo_tiles.vegetation.stage import CANOPY_LOW_SHADE, canopy_vertex_colours

    pal = [{"colour": "#40a040", "weight": 1}, {"colour": "#208020", "weight": 1}]
    xs = np.arange(0.0, 120.0, 3.0)
    xyz = np.array([[x, y, 30.0] for x in xs for y in xs])
    rgba = canopy_vertex_colours(xyz, pal, 7)
    assert len({tuple(c) for c in rgba[:, :3]}) > 2  # palette colours, blended
    assert np.array_equal(rgba, canopy_vertex_colours(xyz, pal, 7))  # deterministic
    xyz[0, 2] = 20.0  # the lowest vertex is shaded
    low = canopy_vertex_colours(xyz, pal, 7)[0, :3].astype(float)
    assert np.allclose(low, rgba[0, :3] * CANOPY_LOW_SHADE, atol=1)
