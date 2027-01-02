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


def test_a_radius_spread_varies_the_crowns_within_its_bounds() -> None:
    """ADR 0100 amendment: each filled crown is the allometric radius times a factor in
    [1 - spread, 1 + spread], drawn by the lattice point's hash; positions and heights
    are those of the fill without a spread."""
    raw = _forest()
    sm = smooth(raw)
    trees, labels = crowns(raw, sm, tree_tops(sm))
    plain = fill_crowns(trees, labels, raw, sm, radius_per_m=0.3, spacing_m=5.0)
    spread = fill_crowns(trees, labels, raw, sm, 0.3, 5.0, radius_spread=0.3)
    assert [(t.x, t.y, t.height) for t in spread] == [(t.x, t.y, t.height) for t in plain]
    f = np.array([t.crown_radius / (0.3 * t.height) for t in spread])
    assert f.min() >= 0.7 - 1e-9 and f.max() <= 1.3 + 1e-9
    assert f.std() > 0.1  # uniform on [0.7, 1.3] has a standard deviation of about 0.17
    assert all(abs(t.crown_area - np.pi * t.crown_radius**2) < 1e-6 for t in spread)
    assert spread == fill_crowns(trees, labels, raw, sm, 0.3, 5.0, radius_spread=0.3)


def test_no_crown_is_refilled_where_survey_lidar_has_data() -> None:
    """A crown whose top lies in the observed footprint (ADR 0145) stays as it is."""
    import shapely

    raw = _forest()
    sm = smooth(raw)
    trees, labels = crowns(raw, sm, tree_tops(sm))
    top = shapely.Point(trees[0].x, trees[0].y).buffer(5.0)
    assert fill_crowns(trees, labels, raw, sm, 0.3, 5.0, observed=top) == trees
    away = shapely.box(-50.0, -50.0, -10.0, -10.0)
    assert fill_crowns(trees, labels, raw, sm, 0.3, 5.0, observed=away) == fill_crowns(
        trees, labels, raw, sm, 0.3, 5.0
    )


def test_every_site_with_a_modelled_point_cloud_fills_its_crowns() -> None:
    """The canopy raster merges neighbouring trees into one wide crown (register row 60:
    at Emmendingen the median crown was 1.49 x as wide as tall), so every shipped profile
    whose trees may come from a modelled point cloud sets ``vegetation.crown_fill``."""
    from pathlib import Path

    from three_dgeo_tiles.sources.config import resolve_profile

    profiles = Path(__file__).resolve().parents[4] / "config" / "sources" / "profiles"
    modelled = []
    for p in sorted(profiles.glob("*.yml")):
        prof, descs = resolve_profile(p)
        if any(d.adapter == "modelled_terrain" and d.role == "lidar" for d in descs):
            modelled.append(prof.id)
            assert (prof.pipeline.get("vegetation") or {}).get("crown_fill"), prof.id
    assert {"de-emmendingen", "ch-basel-tripoint", "br-tapajos"} <= set(modelled)


def test_filled_trees_are_marked_and_kept_crowns_are_not() -> None:
    """So the companion can say a filled tree was placed by rule (ADR 0150 §3)."""
    raw = _forest()
    sm = smooth(raw)
    trees, labels = crowns(raw, sm, tree_tops(sm))
    assert not any(t.filled for t in trees)
    assert all(t.filled for t in fill_crowns(trees, labels, raw, sm, 0.3, 5.0))
