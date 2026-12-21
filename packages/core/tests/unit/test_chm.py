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
