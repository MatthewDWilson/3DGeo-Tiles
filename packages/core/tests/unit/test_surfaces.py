# SPDX-License-Identifier: AGPL-3.0-or-later
"""Transport and water surfaces (plan §6.7, §7 M7): non-overlap, drape, tile splits,
water level fallback."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import numpy as np
import pytest
import rasterio
import shapely
from rasterio.transform import from_origin

from three_dgeo_tiles.surfaces import (
    DemSampler,
    hex_rgba,
    non_overlapping,
    split_by_cells,
    surface_height_at,
    triangulate,
)
from three_dgeo_tiles.tiles.grid import Grid
from three_dgeo_tiles.transport.stage import (
    drape,
    priority_key,
    road_surfaces,
    skip_reason,
    width_for,
)
from three_dgeo_tiles.water.stage import water_level

CFG: dict[str, Any] = {
    "segment_m": 2.0,
    "steiner_m": 3.0,
    "drape_offset_m": 0.15,
    "skip_subtypes": ["rail", "water"],
    "priority": ["primary", "residential", "footway"],
    "width_by_class": {"primary": 12, "residential": 7, "footway": 1.8},
    "default_width_m": 4.0,
}


def _road(fid: str, cls: str, coords: list[tuple[float, float]], **kw: Any) -> dict[str, Any]:
    return {"feature_id": fid, "class": cls, "geometry": shapely.LineString(coords), **kw}


def _grid_of_roads() -> list[dict[str, Any]]:
    """A street grid: primaries, residentials and footways crossing each other."""
    rows = []
    for k, x in enumerate(range(0, 200, 40)):
        cls = ("primary", "residential", "footway")[k % 3]
        rows.append(_road(f"road:t:v{k}", cls, [(x, -10), (x + 15, 210)]))
    for k, y in enumerate(range(0, 200, 35)):
        cls = ("residential", "footway", "primary")[k % 3]
        rows.append(_road(f"road:t:h{k}", cls, [(-10, y), (90, y + 20), (210, y)]))
    return rows


def test_non_overlap_invariant() -> None:
    """Plan §7 M7: the union area equals the sum of the areas within 0.1%."""
    halo = shapely.box(-50, -50, 250, 250)
    surfaces = road_surfaces(_grid_of_roads(), CFG, halo)
    total = sum(g.area for _, g in surfaces)
    union = shapely.union_all([g for _, g in surfaces]).area
    assert len(surfaces) == len(_grid_of_roads())
    assert abs(total - union) / union < 1e-3
    # Raw buffers overlap heavily, so the check is not vacuous.
    raw = [shapely.buffer(r["geometry"], 3.0, cap_style="flat") for r in _grid_of_roads()]
    assert sum(g.area for g in raw) > 1.05 * shapely.union_all(raw).area


def test_non_overlap_priority_and_determinism() -> None:
    """Higher priority keeps the crossing; the result depends only on the order."""
    primary = _road("road:t:b", "primary", [(0, 50), (100, 50)])
    footway = _road("road:t:a", "footway", [(50, 0), (50, 100)])
    s1 = dict(road_surfaces([primary, footway], CFG, shapely.box(-10, -10, 110, 110)))
    s2 = dict(road_surfaces([footway, primary], CFG, shapely.box(-10, -10, 110, 110)))
    assert s1["road:t:b"].area == pytest.approx(100 * 12, rel=1e-6)
    assert s1["road:t:a"].area == pytest.approx((100 - 12) * 1.8, rel=1e-6)
    assert {k: g.wkb for k, g in s1.items()} == {k: g.wkb for k, g in s2.items()}
    assert priority_key(primary, CFG) < priority_key(footway, CFG)


def test_flat_caps_and_halo_clip() -> None:
    road = _road("road:t:x", "residential", [(-100, 0), (100, 0)])
    ((_fid, g),) = road_surfaces([road], CFG, shapely.box(-50, -50, 50, 50))
    assert g.bounds == pytest.approx((-50, -3.5, 50, 3.5))  # clipped, flat, 7 m wide


def test_skip_rules_and_width() -> None:
    assert skip_reason({"subtype": "rail"}, CFG) == "subtype rail"
    # Levels, bridges and tunnels are split per range (test_bridges.py), not skipped.
    assert skip_reason({"subtype": "road", "level": 1}, CFG) is None
    assert skip_reason({"subtype": "road", "is_bridge": True}, CFG) is None
    assert skip_reason({"subtype": "road", "level": 0}, CFG) is None
    assert skip_reason({"subtype": "road", "level": float("nan")}, CFG) is None
    assert width_for({"class": "primary"}, CFG) == 12
    assert width_for({"class": "nope"}, CFG) == 4.0
    assert width_for({"class": "primary", "width_m": 9.5}, CFG) == 9.5


def test_triangulation_covers_polygon_with_steiner_grid() -> None:
    poly = shapely.Polygon(
        [(0.3, 0.2), (20.1, 0.4), (19.7, 7.9), (0.5, 8.3)], [[(5, 3), (8, 3), (8, 5), (5, 5)]]
    )
    s = triangulate(poly, segment_m=2.0, steiner_m=3.0)
    assert s.area == pytest.approx(poly.area, rel=1e-9)
    p = s.xy[s.tris]
    cross = (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (
        p[:, 2, 0] - p[:, 0, 0]
    )
    assert (cross > 0).all()  # counter-clockwise: normals up
    edges = np.linalg.norm(p - np.roll(p, 1, axis=1), axis=2)
    assert edges.max() <= 3 * np.sqrt(2) + 1e-9  # no triangle spans a grid square
    assert len(np.unique(np.round(s.xy, 3), axis=0)) == len(s.xy)  # vertices re-indexed
    inside_nodes = [
        (x, y) for x in range(3, 20, 3) for y in (3, 6) if not (5 <= x <= 8 and 3 <= y <= 5)
    ]
    for node in inside_nodes:
        assert np.min(np.hypot(*(s.xy - node).T)) < 1e-6, node


def test_drape_offset_on_plain_dem() -> None:
    """Z = DEM + 0.15 where the rendered terrain equals the DEM."""

    def dem(x: Any, y: Any) -> Any:
        return 10 + 0.05 * np.asarray(x) - 0.02 * np.asarray(y)

    poly = shapely.box(0, 0, 30, 6)
    xyz, tris = drape(poly, dem, dem, CFG)
    assert np.allclose(xyz[:, 2], dem(xyz[:, 0], xyz[:, 1]) + 0.15)
    # A plane is linear, so the road is exactly 0.15 m above it everywhere inside.
    pts = np.random.default_rng(0).uniform([0, 0], [30, 6], (500, 2))
    road = surface_height_at(xyz, tris, pts[:, 0], pts[:, 1])
    assert np.allclose(road - dem(pts[:, 0], pts[:, 1]), 0.15)


def test_drape_lifts_over_rendered_terrain_bumps() -> None:
    """ADR 0017: where the rendered terrain rises above the DEM, the road rises too."""

    def dem(x: Any, y: Any) -> Any:
        return np.zeros(len(np.asarray(x)))

    def terrain(x: Any, y: Any) -> Any:  # a 0.3 m ridge across the road at x = 10.5
        return np.maximum(0, 0.3 - 0.3 * np.abs(np.asarray(x) - 10.5))

    poly = shapely.box(0, 0, 21, 6)
    xyz, tris = drape(poly, dem, terrain, CFG)
    pts = np.column_stack([np.linspace(0.1, 20.9, 400), np.full(400, 3.1)])
    clear = surface_height_at(xyz, tris, pts[:, 0], pts[:, 1]) - terrain(pts[:, 0], pts[:, 1])
    assert clear.min() > 0.05
    assert xyz[:, 2].min() == pytest.approx(0.15)  # untouched away from the ridge


def test_ids_repeat_across_tile_splits() -> None:
    """§5.5: a surface crossing L2 cells is cut exactly, each piece keeping its id."""
    grid = Grid.load()
    size = grid.cell_size(2)
    x0 = 3000 * size
    road = shapely.box(x0 - 30, 10 * size + 5, x0 + 40, 10 * size + 12)
    pieces = split_by_cells(road, grid, 2)
    assert len(pieces) == 2
    assert sum(g.area for g in pieces.values()) == pytest.approx(road.area)
    for cell, g in pieces.items():
        assert grid.polygon(cell).buffer(1e-6).covers(g)
    within = split_by_cells(road, grid, 2, within=shapely.box(x0 - 30, 0, x0 - 10, 1e8))
    assert len(within) == 1 and next(iter(within.values())).area == pytest.approx(20 * 7)


def test_non_overlapping_drops_fully_covered() -> None:
    out = non_overlapping([("a", shapely.box(0, 0, 10, 10)), ("b", shapely.box(2, 2, 5, 5))])
    assert [k for k, _ in out] == ["a"]


@pytest.fixture
def dem_tif(tmp_path: Path) -> Path:
    path = tmp_path / "dem.tif"
    z = np.arange(100, dtype=np.float32).reshape(10, 10)  # 0..99, one value per cell
    with rasterio.open(
        path,
        "w",
        driver="GTiff",
        width=10,
        height=10,
        count=1,
        dtype="float32",
        crs="EPSG:2193",
        transform=from_origin(0, 10, 1, 1),
        nodata=-9999,
    ) as ds:
        ds.write(z, 1)
    return path


def test_water_level_class9_median_and_dem_fallback(dem_tif: Path) -> None:
    poly = shapely.box(0, 0, 10, 10)
    rng = np.random.default_rng(1)
    pts = np.column_stack([rng.uniform(0, 10, (25, 2)), np.linspace(1.0, 2.0, 25)])
    with rasterio.open(dem_tif) as dem:
        level, source, n = water_level(poly, pts, dem, 20)
        assert (source, n) == ("lidar_class9_median", 25)
        assert level == pytest.approx(1.5)
        level, source, n = water_level(poly, pts[:19], dem, 20)
        assert (source, n) == ("dem_p5", 19)
        assert level == pytest.approx(np.percentile(np.arange(100), 5))
        level, source, n = water_level(poly, np.zeros((0, 3)), dem, 20)
        assert (source, n) == ("dem_p5", 0)


def test_dem_sampler_bilinear_and_window(dem_tif: Path) -> None:
    full, part = DemSampler(dem_tif), DemSampler(dem_tif, (2, 2, 6, 6))
    # Pixel centres hold their values; halfway between two columns is their mean.
    assert full(np.array([0.5]), np.array([9.5]))[0] == pytest.approx(0)
    assert full(np.array([1.0]), np.array([9.5]))[0] == pytest.approx(0.5)
    x, y = np.random.default_rng(2).uniform(2, 6, (2, 50))
    assert np.allclose(full(x, y), part(x, y))


def test_hex_rgba() -> None:
    assert hex_rgba("#3d5f73", 0.85) == (0x3D, 0x5F, 0x73, 217)
    with pytest.raises(ValueError):
        hex_rgba("#abc")


def test_surface_height_with_an_invalid_triangulation() -> None:
    """Overlapping triangles make matplotlib's TriFinder fail (Christchurch, ADR 0028):
    the search fallback interpolates on the lowest-numbered triangle instead."""
    from three_dgeo_tiles.surfaces import surface_height_at

    xyz = np.array([[0, 0, 0], [10, 0, 10], [0, 10, 20], [10, 10, 30], [2, 2, 99]], float)
    tris = np.array([[0, 1, 2], [1, 3, 2], [0, 1, 3], [0, 0, 4]])  # overlap + degenerate
    z = surface_height_at(xyz, tris, np.array([2.0, 8.0, 20.0]), np.array([2.0, 8.0, 0.0]))
    assert z[0] == pytest.approx(6.0)  # triangle 0: z = x + 2y
    assert z[1] == pytest.approx(24.0)  # triangle 1 (0 does not contain it)
    assert np.isnan(z[2])
    ok = surface_height_at(xyz, tris[:2], np.array([2.0]), np.array([2.0]))
    assert ok[0] == pytest.approx(6.0)


def test_triangulate_falls_back_to_one_piece_at_a_time(monkeypatch: pytest.MonkeyPatch) -> None:
    """GEOS failed on an Auckland road ("Unable to find a convex corner", ADR 0028):
    the pieces are then triangulated one by one with the same result."""
    import shapely

    from three_dgeo_tiles import surfaces

    poly = shapely.box(0, 0, 10, 4).union(shapely.box(4, 0, 6, 9))
    want = surfaces.triangulate(poly, segment_m=2.0, steiner_m=3.0)
    real = shapely.constrained_delaunay_triangles

    def flaky(g):  # type: ignore[no-untyped-def]
        if isinstance(g, np.ndarray) and len(g) > 1:
            raise shapely.errors.GEOSException("IllegalStateException: test")
        return real(g)

    monkeypatch.setattr(surfaces.shapely, "constrained_delaunay_triangles", flaky)
    got = surfaces.triangulate(poly, segment_m=2.0, steiner_m=3.0)
    assert np.array_equal(got.xy, want.xy) and np.array_equal(got.tris, want.tris)


def test_robust_intersection_falls_back_on_topology_errors(monkeypatch) -> None:
    import shapely as shp

    from three_dgeo_tiles import surfaces

    a, b = shp.box(0, 0, 2, 2), shp.box(1, 1, 3, 3)
    assert surfaces.robust_intersection(a, b).equals(shp.box(1, 1, 2, 2))
    real = shp.intersection
    calls = []

    def flaky(x, y, **kw):
        calls.append(kw)
        if not kw:
            raise shp.errors.GEOSException("TopologyException: side location conflict")
        return real(x, y, **kw)

    monkeypatch.setattr(surfaces.shapely, "intersection", flaky)
    got = surfaces.robust_intersection(a, b)
    assert got.equals(shp.box(1, 1, 2, 2)) and calls[-1] == {"grid_size": 1e-3}


def test_transport_materials_follow_the_style_roughness() -> None:
    """Issue 5 (option A): every roughness in the style is used; equal values share."""
    from three_dgeo_tiles.transport.stage import roughness_for, transport_material

    cfg = {
        "roughness": 0.95,
        "roughness_by_class": {"primary": 0.95, "footway": 0.8},
        "unpaved_roughness": 0.9,
    }
    assert roughness_for({"class": "footway"}, cfg) == 0.8
    assert roughness_for({"class": "track", "road_surface": "gravel"}, cfg) == 0.9
    assert roughness_for({"class": "unknown"}, cfg) == 0.95
    default = transport_material(None, cfg)
    assert default.name == "transport" and default.roughness == 0.95
    assert transport_material(0.95, cfg) == default
    rail = transport_material(0.6, cfg)
    assert rail.name == "transport-r60" and rail.roughness == 0.6
    assert transport_material(0.6, cfg) == rail


def test_surface_glb_writes_one_primitive_per_material(tmp_path: Path) -> None:
    from pygltflib import GLTF2

    from three_dgeo_tiles.crs import make_anchor, vertical_transformer
    from three_dgeo_tiles.gltf.reader import read_glb
    from three_dgeo_tiles.gltf.writer import MaterialSpec
    from three_dgeo_tiles.surfaces import FeatureMesh, surface_glb

    x0, y0 = 1571840.0, 5196544.0
    tr = vertical_transformer()
    anchor = make_anchor(x0, y0, tr)
    tri = np.array([[0, 1, 2]])

    def piece(fid: str, dx: float, material: MaterialSpec | None = None) -> FeatureMesh:
        xyz = np.array([[x0 + dx, y0, 5.0], [x0 + dx + 4, y0, 5.0], [x0 + dx, y0 + 4, 5.0]])
        row = {"feature_id": fid, "feature_type": "road"}
        return FeatureMesh(row, xyz, tri, hex_rgba("#808080"), material=material)

    base = MaterialSpec("transport", roughness=0.95)
    rail = MaterialSpec("transport-r60", roughness=0.6)
    one, two = tmp_path / "one.glb", tmp_path / "two.glb"
    surface_glb(one, [piece("a", 0), piece("b", 10)], anchor, tr, base, "transport", ["feature_id"])
    surface_glb(
        two, [piece("b", 10, rail), piece("a", 0), piece("a", 20, rail)], anchor, tr, base,
        "transport", ["feature_id"],
    )  # fmt: skip
    assert len(read_glb(one)) == 1
    prims = read_glb(two)
    assert len(prims) == 2
    # The default material comes first; both primitives index the same sorted table (a, b).
    assert prims[0].feature_ids is not None and prims[1].feature_ids is not None
    assert sorted(set(prims[0].feature_ids)) == [0]
    assert sorted(set(prims[1].feature_ids)) == [0, 1]
    g = GLTF2.load_binary(str(two))
    labels = [
        p.extensions["EXT_mesh_features"]["featureIds"][0]["label"]
        for m in g.meshes
        for p in m.primitives
    ]
    assert labels == ["transport", "transport"]  # identifiers (validator pattern)
    mats = g.materials
    assert [m.name for m in mats] == ["transport", "transport-r60"]
    assert [m.pbrMetallicRoughness.roughnessFactor for m in mats] == pytest.approx([0.95, 0.6])
