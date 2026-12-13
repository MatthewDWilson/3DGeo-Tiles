"""Water appearance (review on #13)."""

from __future__ import annotations

import numpy as np
import pytest
import shapely


def test_water_shades_from_shore_to_deep() -> None:
    """Review on #13: water is no longer one flat colour."""
    from three_dgeo_tiles import textures
    from three_dgeo_tiles.water.stage import graded_colours, shore_distance

    pond = shapely.Polygon([(0, 0), (100, 0), (100, 100), (0, 100)]).difference(
        shapely.box(45, 45, 55, 55)  # an island
    )
    xy = np.array([[1.0, 50.0], [25.0, 25.0], [50.0, 42.0]])
    d = shore_distance(pond, xy)
    assert d == pytest.approx([1.0, 25.0, 3.0])
    deep, shore = (61, 95, 115, 217), (106, 143, 140, 217)
    c = graded_colours(np.array([0.0, 15.0, 30.0, 80.0]), deep, shore, 30.0)
    assert tuple(c[0]) == shore and tuple(c[2]) == deep == tuple(c[3])
    assert shore[0] > c[1][0] > deep[0]
    img = textures.water(0, contrast=0.25)
    assert img[:2] == b"\xff\xd8" and 0.7 < textures.water_mean(0, contrast=0.25) < 1.0
