def test_smooth_outline_removes_stair_steps() -> None:
    """ADR 0106: a 1 m raster staircase becomes a smooth outline of about the same area;
    a strip narrower than 2 x the radius keeps the closing instead of vanishing."""
    import shapely

    from three_dgeo_tiles.vegetation.chm import smooth_outline

    cells = [shapely.box(i, j, i + 1, j + 1) for i in range(30) for j in range(30) if j <= i]
    stair = shapely.union_all(cells)
    out = smooth_outline(stair, 2.0)
    assert shapely.get_coordinates(out).shape[0] < shapely.get_coordinates(stair).shape[0] / 3
    assert abs(out.area - stair.area) / stair.area < 0.08
    assert smooth_outline(stair, 0.0) is stair
    strip = shapely.box(0, 0, 40, 2)
    kept = smooth_outline(strip, 2.0)
    assert kept.area > 0.9 * strip.area


def test_shrub_points_cover_a_patch_once_across_tiles() -> None:
    """ADR 0107: lattice points inside the patch, each in exactly one of two tiles that
    split it, and the same points whichever tiles ask."""
    import numpy as np
    import shapely

    from three_dgeo_tiles.vegetation.chm import shrub_points

    patch = shapely.Point(100.0, 100.0).buffer(30.0)
    whole, key = shrub_points(patch, 4.0, (0.0, 0.0, 200.0, 200.0))
    left, _ = shrub_points(patch, 4.0, (0.0, 0.0, 100.0, 200.0))
    right, _ = shrub_points(patch, 4.0, (100.0, 0.0, 200.0, 200.0))
    assert len(left) + len(right) == len(whole) == len(set(key.tolist()))
    assert shapely.contains_xy(patch, whole[:, 0], whole[:, 1]).all()
    joined = np.vstack([left, right])
    assert {tuple(p) for p in joined.round(6)} == {tuple(p) for p in whole.round(6)}
    # about one point per 16 m2
    assert abs(len(whole) - patch.area / 16.0) < 0.1 * patch.area / 16.0
    assert len(shrub_points(patch, 4.0, (500.0, 500.0, 600.0, 600.0))[0]) == 0
