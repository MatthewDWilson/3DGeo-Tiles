# SPDX-License-Identifier: AGPL-3.0-or-later
"""Street surfaces guide buildings and trees (issue #31, ADR 0035)."""

from __future__ import annotations

import json

import numpy as np
import pytest
import shapely
from shapely import STRtree
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.layout import (
    EDGE_CLEARANCE_M,
    door_edge,
    off_street,
    street_share,
    street_surfaces,
)

WIDTHS = {"residential": 8.0, "primary": 12.0}


def _road(cls: str, line: shapely.LineString, **kw: object) -> dict[str, object]:
    return {"feature_type": "road", "subtype": "road", "class": cls, "geometry": line, **kw}


def test_street_surfaces_skip_minor_rail_and_structures() -> None:
    line = shapely.LineString([(0, 0), (100, 0)])
    ranges = json.dumps(
        [
            {"from": 0.0, "to": 0.5, "flags": [], "level": 0},
            {"from": 0.5, "to": 1.0, "flags": ["is_bridge"], "level": 1},
        ]
    )
    link = json.dumps(
        [{"from": 0.0, "to": 1.0, "flags": ["is_link", "is_under_construction"], "level": 0}]
    )
    rows = [
        _road("residential", line),
        _road("service", shapely.LineString([(0, 50), (100, 50)])),
        {"feature_type": "rail", "subtype": "rail", "class": "standard_gauge", "geometry": line},
        _road("primary", shapely.LineString([(0, 100), (100, 100)]), linear_ranges=ranges),
        _road("residential", shapely.LineString([(0, 200), (50, 200)]), linear_ranges=link),
    ]
    u = street_surfaces(rows, WIDTHS, 6.0)
    # residential 100 m x 8 m, the at-grade half of the primary (50 m x 12 m), and the
    # link under construction (50 m x 8 m): links and works are built as roads
    assert u.area == pytest.approx(800 + 600 + 400)
    assert not shapely.contains_xy(u, 50, 50)  # service road: never a street
    assert not shapely.contains_xy(u, 75, 100)  # bridge range left out


def test_street_surfaces_can_include_a_minor_class() -> None:
    """Trees keep off living streets (review #305), though the layout leaves them out."""
    rows = [_road("living_street", shapely.LineString([(0, 0), (100, 0)]))]
    assert street_surfaces(rows, {"living_street": 5.0}, 6.0).is_empty
    u = street_surfaces(rows, {"living_street": 5.0}, 6.0, also=frozenset({"living_street"}))
    assert u.area == pytest.approx(500)


def test_street_share_of_footprints() -> None:
    streets = shapely.box(0, -4, 100, 4)
    on = shapely.box(10, -4, 20, 4)  # all on the street
    half = shapely.box(30, 0, 40, 8)  # half on it
    off = shapely.box(50, 10, 60, 20)
    np.testing.assert_allclose(street_share([on, half, off], streets), [1.0, 0.5, 0.0])
    np.testing.assert_allclose(street_share([on], shapely.Polygon()), [0.0])


def test_off_street_moves_trunks_beside_the_street_or_drops_them() -> None:
    streets = shapely.box(0, -4, 100, 4)
    assert off_street(50, 10, streets, 6.0) == (50, 10, 0.0)
    x, y, d = off_street(50, 3, streets, 6.0)  # type: ignore[misc]
    assert (x, y) == pytest.approx((50, 4 + EDGE_CLEARANCE_M))
    assert d == pytest.approx(1 + EDGE_CLEARANCE_M)
    assert not shapely.contains_xy(streets, x, y)
    assert off_street(50, 0, shapely.box(0, -20, 100, 20), 6.0) is None  # 20 m in


def _pieces(*rows: tuple[str, BaseGeometry]) -> tuple[list[tuple[str, BaseGeometry]], STRtree]:
    pieces = list(rows)
    return pieces, STRtree([g for _, g in pieces])


def test_door_faces_the_street() -> None:
    """Issue #31: the door goes on the side facing the road."""
    house = shapely.box(0, 0, 10, 8)  # street to the south, 5 m away
    pieces, tree = _pieces(("road:a", shapely.box(-50, -13, 50, -5)))
    x0, y0, x1, y1 = door_edge(house, pieces, tree, 40.0)
    assert y0 == y1 == 0.0 and x1 > x0  # south edge, outside (south) on the right


def test_door_at_a_corner_takes_the_longer_side() -> None:
    """Two streets (a junction): the longest of the facing sides."""
    house = shapely.box(0, 0, 12, 7)
    pieces, tree = _pieces(
        ("road:south", shapely.box(-50, -12, 50, -4)),
        ("road:west", shapely.box(-12, -50, -4, 50)),
    )
    x0, y0, x1, y1 = door_edge(house, pieces, tree, 40.0)
    assert y0 == y1 == 0.0  # the 12 m south side, not the 7 m west side
    # Same site rotated: now the west side is longer.
    tall = shapely.box(0, 0, 7, 12)
    x0, y0, x1, y1 = door_edge(tall, pieces, tree, 40.0)
    assert x0 == x1 == 0.0 and y0 > y1


def test_door_without_streets_takes_the_longest_edge() -> None:
    _, y0, _, y1 = door_edge(shapely.box(0, 0, 4, 9), [], None, 40.0)
    assert abs(abs(y1 - y0) - 9) < 1e-9


def test_door_quad_faces_outwards() -> None:
    from three_dgeo_tiles.buildings.stage import door_quad

    door = {"width_m": 1.0, "height_m": 2.1, "offset_m": 0.05}
    row = {
        "door_edge": (0.0, 0.0, 10.0, 0.0),  # south side of a box; outside is -y
        "ground_elev_m": 3.0,
        "roof_elev_max_m": 9.0,
        "style_choices": json.dumps({"door_colour": "#2f3133"}),
    }
    q = door_quad(row, door)
    assert q is not None and q.shape == (2, 3, 3)
    n = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    assert (n[:, 1] < 0).all()  # facing the street side
    assert np.allclose(q[..., 1], -0.05) and q[..., 2].min() == 3.0
    assert np.isclose(q[..., 2].max(), 5.1) and np.isclose(np.ptp(q[..., 0]), 1.0)
    assert door_quad({**row, "roof_elev_max_m": 5.0}, door) is None  # too low


def test_mesh_outline_follows_the_mesh_not_the_footprint() -> None:
    """Review on #31: roofer can leave out part of a footprint; doors go on the walls
    drawn. A 10 x 8 box mesh: its outline is the box."""
    from three_dgeo_tiles.buildings.cityjson import TriMesh
    from three_dgeo_tiles.buildings.stage import mesh_outline

    xyz = np.array(
        [
            [0, 0, 0],
            [10, 0, 0],
            [10, 8, 0],
            [0, 8, 0],
            [0, 0, 5],
            [10, 0, 5],
            [10, 8, 5],
            [0, 8, 5],
        ],
        dtype=float,
    )
    tris = np.array([[4, 5, 6], [4, 6, 7], [0, 1, 5], [0, 5, 4], [1, 2, 6], [1, 6, 5]])
    o = mesh_outline(TriMesh(xyz, tris, np.array(["RoofSurface"] * 2 + ["WallSurface"] * 4)))
    assert o.area == pytest.approx(80.0)
    assert o.symmetric_difference(shapely.box(0, 0, 10, 8)).area < 1e-6


def test_door_ground_samples_just_outside() -> None:
    """Review on #31: the door stands on the terrain in front of it, not the DEM
    ground level of the whole building."""
    from three_dgeo_tiles.buildings.stage import door_ground

    seen = []

    def terrain(xy: np.ndarray) -> np.ndarray:
        seen.append(xy.copy())
        return np.array([4.2])

    # South edge of a box, walked west to east: outside (south) is on the right.
    assert door_ground((0.0, 0.0, 10.0, 0.0), terrain) == 4.2  # type: ignore[arg-type]
    assert np.allclose(seen[0], [[5.0, -0.3]])
    assert door_ground((0.0, 0.0, 10.0, 0.0), lambda xy: np.array([np.nan])) is None  # type: ignore[arg-type]
