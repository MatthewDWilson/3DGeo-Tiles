# SPDX-License-Identifier: AGPL-3.0-or-later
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


def test_open_water_darkens_and_river_mouths_are_tinted() -> None:
    """#52: darker water far from the shore, light brown near river mouths."""
    from three_dgeo_tiles.water.stage import graded_colours, outlets, sediment_tint

    deep, shore, far = (61, 95, 115, 217), (106, 143, 140, 217), (43, 77, 102, 217)
    c = graded_colours(np.array([30.0, 230.0, 430.0, 900.0]), deep, shore, 30.0, far, 400.0)
    assert tuple(c[0]) == deep and tuple(c[2]) == tuple(c[3]) == far
    assert deep[0] > c[1][0] > far[0]

    bay = shapely.box(0, 0, 1000, 1000)
    recs = {
        "r": {"subtype": "river", "class": "river",
              "geometry": shapely.LineString([(500, -300), (500, 0)])},
        "d": {"subtype": "canal", "class": "drain",
              "geometry": shapely.LineString([(900, -50), (900, 0)])},
    }  # fmt: skip
    mouths = outlets(recs, bay)
    assert mouths.tolist() == [[500.0, 0.0]]  # the drain is not a river mouth
    xy = np.array([[500.0, 5.0], [500.0, 125.0], [500.0, 600.0]])
    base = np.tile(np.asarray(deep, dtype=np.uint8), (3, 1))
    out = sediment_tint(base, xy, mouths, (154, 138, 98, 255), 250.0, 0.55)
    assert out[0, 0] > out[1, 0] > out[2, 0] == deep[0]  # browner nearer the mouth
    assert (out[:, 3] == deep[3]).all()
