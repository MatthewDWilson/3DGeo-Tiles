# SPDX-License-Identifier: AGPL-3.0-or-later
"""Kerbs along paved carriageways (ADR 0112)."""

from __future__ import annotations

import numpy as np
import pytest
import shapely
from shapely.geometry import LineString, box

from three_dgeo_tiles.transport import kerbs

SPEC = {"classes": ["residential"], "height_m": 0.12, "width_m": 0.15, "gap_m": 0.5}
AOI = box(-50, -50, 150, 50)
MAIN = LineString([(0, 0), (100, 0)]).buffer(4.0, cap_style="flat")  # 8 m wide, runs east


def _flat(poly: shapely.Polygon, z: float = 10.0) -> tuple[np.ndarray, np.ndarray]:
    """A two-triangle surface over the polygon's bounds, sloping 1 in 10 to the east."""
    x0, y0, x1, y1 = poly.bounds
    xyz = np.array(
        [[x0, y0, z + x0 / 10], [x1, y0, z + x1 / 10], [x1, y1, z + x1 / 10], [x0, y1, z + x0 / 10]]
    )
    return xyz, np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int64)


def test_band_runs_along_both_edges_and_the_ends() -> None:
    bands = kerbs.kerb_bands([("a", MAIN)], ["a"], SPEC, AOI)
    band = bands["a"]
    assert band.area == pytest.approx(2 * (100 + 8) * 0.15 - 4 * 0.15**2, rel=0.01)
    assert MAIN.buffer(1e-6).contains(band)  # just inside the carriageway
    assert not band.intersects(MAIN.buffer(-0.2))


def test_no_kerb_between_kerbed_roads_or_across_other_surfaces() -> None:
    side = LineString([(50, 4), (50, 40)]).buffer(3.0, cap_style="flat")  # kerbed side road
    drive = LineString([(20, -4), (20, -20)]).buffer(1.5, cap_style="flat")  # a driveway
    surfaces = [("a", MAIN), ("b", side), ("d", drive)]
    bands = kerbs.kerb_bands(surfaces, ["a", "b"], SPEC, AOI)
    assert set(bands) == {"a", "b"}
    # the junction mouth is open: no kerb of the main road across the side road
    mouth = box(47.5, 3.5, 52.5, 4.5)
    assert not bands["a"].intersects(mouth) and not bands["b"].intersects(mouth)
    # the kerb stops gap_m either side of the driveway
    opening = box(18.2, -4.2, 21.8, -3.8)  # 1.5 + 0.5 either side of x = 20, less the round
    assert not bands["a"].intersects(opening)
    assert bands["a"].intersects(box(16.0, -4.2, 17.9, -3.8))
    # an unkerbed road gets none
    assert "d" not in bands
    assert kerbs.kerb_bands(surfaces, [], SPEC, AOI) == {}


def test_no_kerb_where_the_area_boundary_cuts_the_road() -> None:
    cut = box(-50, -50, 60, 50)  # the road goes on to the east, outside
    clipped = shapely.intersection(MAIN, cut)
    band = kerbs.kerb_bands([("a", clipped)], ["a"], SPEC, cut)["a"]
    assert band.bounds[2] < 60 - 0.25  # no kerb across the cut end
    assert band.intersects(box(-0.2, -1, 0.2, 1))  # the real (west) end keeps its kerb


def test_mesh_is_a_raised_strip_with_faces_on_the_road_surface() -> None:
    band = kerbs.kerb_bands([("a", MAIN)], ["a"], SPEC, AOI)["a"]
    xyz, tris = _flat(MAIN)
    kxyz, ktris = kerbs.kerb_mesh(band, xyz, tris, 0.12, segment_m=5.0)
    assert len(ktris) > 100 and int(ktris.max()) < len(kxyz)
    road_z = 10.0 + kxyz[:, 0] / 10
    above = kxyz[:, 2] - road_z
    assert above.max() == pytest.approx(0.12, abs=1e-6)
    assert above.min() == pytest.approx(-kerbs.SINK_M, abs=1e-6)
    # every triangle faces up or sideways, never down, and the sides face outwards
    a, b, c = (kxyz[ktris[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    assert (n[:, 2] > -0.2).all()
    tops = n[:, 2] > 0.9
    assert tops.sum() >= 2 * (100 // 5)
    south = (~tops) & (np.abs(a[:, 1] + 4.0) < 1e-6) & (np.abs(b[:, 1] + 4.0) < 1e-6)
    assert south.any() and (n[south, 1] < -0.9).all()  # the outer face on the south edge
    # nothing off the surface
    off, _ = kerbs.kerb_mesh(shapely.affinity.translate(band, 0, 500), xyz, tris, 0.12)
    assert len(off) == 0
    assert kerbs.kerb_mesh(shapely.Polygon(), xyz, tris, 0.12)[1].shape == (0, 3)


def test_raised_edges_are_the_outer_edge_only() -> None:
    a = box(0, 0, 10, 2)
    b = box(10, 0, 15, 2)  # joins a end to end; cut by the area at x = 15
    road = box(0, -8, 20, 0)  # not raised, touches both along y = 0
    edges = kerbs.raised_edges([("a", a), ("b", b), ("r", road)], ["a", "b"], box(-5, -20, 15, 20))
    assert set(edges) == {"a", "b"}
    # no wall where the two footpaths join, none on the area cut at x = 15
    assert not edges["a"].intersects(box(9.9, 0.2, 10.1, 1.8))
    assert edges["b"].length == pytest.approx(2 * 5 - 2 * 0.05, abs=0.02)
    assert edges["a"].length == pytest.approx(10 + 10 + 2, abs=0.02)  # the road side too
    assert kerbs.raised_edges([("r", road)], [], road) == {}


def test_edge_faces_look_outwards_and_hang_from_the_surface() -> None:
    piece = box(0, 0, 10, 2)
    xyz = np.array([[0, 0, 5.0], [10, 0, 5.0], [10, 2, 5.0], [0, 2, 5.0]])
    tris = np.array([[0, 1, 2], [0, 2, 3]], dtype=np.int64)
    edges = kerbs.raised_edges([("a", piece)], ["a"], box(-50, -50, 50, 50))["a"]
    fxyz, ftris = kerbs.edge_faces(edges, piece, xyz, tris, 0.22, segment_m=5.0)
    assert len(ftris) == 2 * (2 + 2 + 1 + 1)
    assert fxyz[:, 2].max() == pytest.approx(5.0) and fxyz[:, 2].min() == pytest.approx(4.78)
    a, b, c = (fxyz[ftris[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    centre = (a + b + c) / 3 - np.array([5.0, 1.0, 0.0])
    assert (np.abs(n[:, 2]) < 1e-9).all()
    assert ((n[:, :2] * centre[:, :2]).sum(axis=1) > 0).all()  # away from the middle
    assert kerbs.edge_faces(shapely.MultiLineString(), piece, xyz, tris, 0.2)[1].shape == (0, 3)
