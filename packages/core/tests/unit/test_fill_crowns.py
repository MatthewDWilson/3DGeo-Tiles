"""Allometric crown fill for closed forest (ADR 0100)."""

import numpy as np

from three_dgeo_tiles.vegetation.chm import Raster, crowns, fill_crowns, smooth, tree_tops


def _forest(n: int = 200, h: float = 20.0) -> Raster:
    """A 100 m x 100 m closed forest at 0.5 m: one peak, one huge watershed crown."""
    yy, xx = np.mgrid[:n, :n]
    z = h + 1.0 - 0.005 * np.hypot(yy - n / 2, xx - n / 2)  # a gentle dome, one peak
    return Raster(z, 0.0, 100.0, 0.5)


def test_a_huge_crown_is_filled_with_allometric_trees() -> None:
    raw = _forest()
    sm = smooth(raw)
    trees, labels = crowns(raw, sm, tree_tops(sm))
    assert len(trees) == 1  # one merged crown over the whole hectare
    filled = fill_crowns(trees, labels, raw, sm, radius_per_m=0.25, spacing_m=8.0)
    # 1 ha on an 8 m lattice: about 156 crowns
    assert 130 <= len(filled) <= 170
    assert all(abs(t.crown_radius - 0.25 * t.height) < 1e-9 for t in filled)
    xs = np.array([[t.x, t.y] for t in filled])
    d = np.sqrt(((xs[:, None] - xs[None]) ** 2).sum(-1)) + np.eye(len(xs)) * 1e9
    assert d.min() >= 1.5  # IDs (rounded to 0.5 m) never collide


def test_the_lattice_is_global_so_seams_agree() -> None:
    """Two overlapping windows place the same trees where they overlap."""
    full = _forest()
    a = Raster(full.z[:, :120], 0.0, 100.0, 0.5)  # x 0-60 m
    b = Raster(full.z[:, 80:], 40.0, 100.0, 0.5)  # x 40-100 m

    def fill(r: Raster) -> set[tuple[float, float]]:
        sm = smooth(r)
        trees, labels = crowns(r, sm, tree_tops(sm))
        out = fill_crowns(trees, labels, r, sm, radius_per_m=0.25, spacing_m=8.0)
        return {(t.x, t.y) for t in out if 45 <= t.x < 55}

    assert fill(a) == fill(b) and len(fill(a)) > 5


def test_a_crown_of_allometric_size_is_kept_as_it_is() -> None:
    z = np.zeros((60, 60))
    yy, xx = np.mgrid[:60, :60]
    z[(yy - 30) ** 2 + (xx - 30) ** 2 <= 10**2] = 20.0  # a 5 m crown at 0.5 m cells
    z[30, 30] = 21.0
    raw = Raster(z, 0.0, 30.0, 0.5)
    sm = smooth(raw)
    trees, labels = crowns(raw, sm, tree_tops(sm))
    assert fill_crowns(trees, labels, raw, sm, radius_per_m=0.25) == trees
