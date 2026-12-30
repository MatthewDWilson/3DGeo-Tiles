# SPDX-License-Identifier: AGPL-3.0-or-later
"""Buildings stage units on synthetic data (plan §6.5, §6.6)."""

from __future__ import annotations

import json
import stat
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import rasterio
import shapely
from rasterio.transform import from_origin

from three_dgeo_tiles.buildings import colour
from three_dgeo_tiles.buildings.cityjson import (
    GROUND,
    ROOF,
    WALL,
    CityJSONError,
    Transform,
    TriMesh,
    mesh_lod,
    newell_normal,
    parse_feature,
    read_cityjsonseq,
    surface_area,
    triangulate_surface,
)
from three_dgeo_tiles.buildings.lod1 import (
    combined_heights,
    extrude,
    lod1_heights,
    raster_values,
)
from three_dgeo_tiles.buildings.roofer import RooferError, laz_for, run_batch
from three_dgeo_tiles.buildings.stage import (
    roof_height_at,
    snap_ground,
    validate_lod22,
)

X0, Y0 = 1_572_000.0, 5_196_000.0


def tri_normals(m: TriMesh) -> np.ndarray:
    p = m.xyz[m.tris]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def tri_area(m: TriMesh, mask: np.ndarray | None = None) -> float:
    p = m.xyz[m.tris if mask is None else m.tris[mask]]
    return float(np.linalg.norm(np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0]), axis=1).sum() / 2)


# ------------------------------------------------------------------ CityJSON


def box_feature(fid: str = "bldg:test:1", h0: float = 2.0, h1: float = 8.0) -> dict[str, Any]:
    """A 10 x 6 m box as roofer writes it: integer vertices, one BuildingPart with a
    LoD 2.2 Solid (ground, 4 walls, roof); outward-facing rings."""
    s = 1000  # scale 0.001
    xy = [(0, 0), (10, 0), (10, 6), (0, 6)]
    verts = [[x * s, y * s, int(h0 * s)] for x, y in xy] + [
        [x * s, y * s, int(h1 * s)] for x, y in xy
    ]
    ground = [[3, 2, 1, 0]]  # faces down
    roof = [[4, 5, 6, 7]]  # faces up
    walls = [[[i, (i + 1) % 4, 4 + (i + 1) % 4, 4 + i]] for i in range(4)]
    return {
        "type": "CityJSONFeature",
        "id": fid,
        "CityObjects": {
            fid: {
                "type": "Building",
                "attributes": {"rf_success": True, "rf_h_ground": h0},
                "children": [f"{fid}-0"],
                "geometry": [{"type": "MultiSurface", "lod": "0", "boundaries": [[[0, 1, 2, 3]]]}],
            },
            f"{fid}-0": {
                "type": "BuildingPart",
                "parents": [fid],
                "geometry": [
                    {
                        "type": "Solid",
                        "lod": "2.2",
                        "boundaries": [[ground, roof, *walls]],
                        "semantics": {
                            "surfaces": [{"type": GROUND}, {"type": ROOF}, {"type": WALL}],
                            "values": [[0, 1, 2, 2, 2, 2]],
                        },
                    }
                ],
            },
        },
        "vertices": verts,
    }


TF = Transform(np.array([0.001, 0.001, 0.001]), np.array([X0, Y0, 0.0]))


def test_parse_feature_applies_transform_and_keeps_semantics() -> None:
    f = parse_feature(box_feature(), TF)
    assert f.feature_id == "bldg:test:1"
    assert f.attributes["rf_success"] is True
    np.testing.assert_allclose(f.vertices[2], [X0 + 10, Y0 + 6, 2.0])
    assert sorted(f.surfaces) == ["0", "2.2"]
    assert [k for k, _ in f.surfaces["2.2"]] == [GROUND, ROOF, WALL, WALL, WALL, WALL]


def test_mesh_lod_drops_ground_and_faces_outward() -> None:
    m = mesh_lod(parse_feature(box_feature(), TF), "2.2")
    assert set(m.kind) == {ROOF, WALL}
    assert tri_area(m, m.kind == ROOF) == pytest.approx(60.0)
    assert tri_area(m, m.kind == WALL) == pytest.approx(32 * 6.0)
    n = tri_normals(m)
    assert np.all(n[m.kind == ROOF][:, 2] > 0.99)
    centre = np.array([X0 + 5, Y0 + 3, 5.0])
    c = m.xyz[m.tris].mean(axis=1)
    assert np.all(np.einsum("ij,ij->i", n, c - centre) > 0)  # convex box: outward


def test_mesh_lod_missing_lod_raises() -> None:
    with pytest.raises(CityJSONError, match=r"no LoD 1\.2"):
        mesh_lod(parse_feature(box_feature(), TF), "1.2")


def test_triangulate_surface_with_hole_keeps_area_and_winding() -> None:
    # A sloped 10 x 10 roof plane with a 2 x 2 hole, wound CCW seen from above.
    def z(x: float) -> float:
        return 5 + 0.5 * x

    ext = np.array([[0, 0, z(0)], [10, 0, z(10)], [10, 10, z(10)], [0, 10, z(0)]], float)
    hole = np.array([[4, 4, z(4)], [4, 6, z(4)], [6, 6, z(6)], [6, 4, z(6)]], float)
    v, t = triangulate_surface([ext, hole])
    m = TriMesh(v, t, np.array([ROOF] * len(t)))
    slope = np.hypot(1, 0.5)
    assert tri_area(m) == pytest.approx((100 - 4) * slope)
    n = tri_normals(m)
    np.testing.assert_allclose(n, np.tile(newell_normal(ext), (len(n), 1)), atol=1e-9)
    assert np.all(n[:, 2] > 0)


def test_degenerate_surface_raises() -> None:
    line = np.array([[0, 0, 0], [1, 0, 0], [2, 0, 0]], float)
    with pytest.raises(CityJSONError, match="degenerate"):
        triangulate_surface([line])


def test_zero_area_surface_is_skipped() -> None:
    doc = box_feature()
    part = doc["CityObjects"]["bldg:test:1-0"]["geometry"][0]
    part["boundaries"][0].append([[4, 5, 4]])  # a collapsed wall (repeated vertex)
    part["semantics"]["values"][0].append(2)
    m = mesh_lod(parse_feature(doc, TF), "2.2")
    assert tri_area(m, m.kind == WALL) == pytest.approx(32 * 6.0)


@pytest.mark.parametrize(
    "origin", [(X0, Y0), (1_758_748.017, 5_915_410.455), (2_683_000.0, 1_247_000.0)]
)
def test_surface_area_does_not_depend_on_map_coordinates(origin: tuple[float, float]) -> None:
    # Slivers of 5 to 150 cm2, as roofer leaves between roof planes.
    rng = np.random.default_rng(1)
    for _ in range(200):
        a, b = rng.uniform(0.3, 3.0), rng.uniform(0.003, 0.01)
        ring = np.array([[0, 0, 5], [a, 0, 5], [a, b, 5.002], [0, b, 5.002]], float)
        far = np.round(ring + np.array([*origin, 0.0]), 3)
        near = far - far[0]
        assert surface_area([far]) == pytest.approx(surface_area([near]), rel=1e-4)


def test_a_small_sliver_does_not_reject_the_whole_model() -> None:
    doc = box_feature()
    part = doc["CityObjects"]["bldg:test:1-0"]["geometry"][0]
    n = len(doc["vertices"])
    # A 1.5 m x 3 mm roof triangle (about 20 cm2), inside the box.
    doc["vertices"] += [[3000, 2000, 8000], [4500, 2001, 8000], [4500, 2004, 8000]]
    part["boundaries"][0].append([[n, n + 1, n + 2]])
    part["semantics"]["values"][0].append(1)
    m = mesh_lod(parse_feature(doc, TF), "2.2")
    assert tri_area(m, m.kind == ROOF) == pytest.approx(60.0, abs=0.01)


def test_read_cityjsonseq(tmp_path: Path) -> None:
    header = {
        "type": "CityJSON",
        "version": "2.0",
        "transform": {"scale": [0.001] * 3, "translate": [X0, Y0, 0.0]},
        "CityObjects": {},
        "vertices": [],
    }
    path = tmp_path / "x.city.jsonl"
    lines = [header, box_feature("bldg:test:b"), box_feature("bldg:test:a")]
    path.write_text("\n".join(json.dumps(d) for d in lines) + "\n", encoding="utf-8")
    h, feats = read_cityjsonseq(path)
    assert h["version"] == "2.0"
    assert [f.feature_id for f in feats] == ["bldg:test:b", "bldg:test:a"]
    bad = tmp_path / "bad.city.jsonl"
    bad.write_text(json.dumps(box_feature()) + "\n", encoding="utf-8")
    with pytest.raises(CityJSONError, match="header"):
        read_cityjsonseq(bad)


# ------------------------------------------------------------------ LOD1


L_SHAPE = shapely.Polygon(
    [
        (X0, Y0),
        (X0 + 20, Y0),
        (X0 + 20, Y0 + 8),
        (X0 + 8, Y0 + 8),
        (X0 + 8, Y0 + 20),
        (X0, Y0 + 20),
    ],
    holes=[[(X0 + 2, Y0 + 2), (X0 + 2, Y0 + 4), (X0 + 4, Y0 + 4), (X0 + 4, Y0 + 2)]],
)


@pytest.mark.parametrize("geom", [L_SHAPE, L_SHAPE.reverse()])
def test_extrude_areas_and_orientation(geom: shapely.Polygon) -> None:
    m = extrude(geom, 3.0, 9.0)
    roof = m.kind == ROOF
    assert tri_area(m, roof) == pytest.approx(L_SHAPE.area)
    assert tri_area(m, ~roof) == pytest.approx(L_SHAPE.length * 6.0)
    n = tri_normals(m)
    assert np.all(n[roof][:, 2] > 0.999)
    assert np.allclose(n[~roof][:, 2], 0, atol=1e-9)
    # Walls face away from the footprint: a point just outside along the normal is
    # outside the polygon (exterior walls) or inside the hole (hole walls).
    c = m.xyz[m.tris[~roof]].mean(axis=1)
    probe = c[:, :2] + 0.05 * n[~roof][:, :2]
    assert not np.any(shapely.contains_xy(L_SHAPE, probe[:, 0], probe[:, 1]))


def test_extrude_never_inverts() -> None:
    m = extrude(L_SHAPE, 5.0, 4.0)
    assert m.xyz[:, 2].max() == pytest.approx(5.5)


@pytest.fixture
def rasters(tmp_path: Path) -> tuple[Any, Any]:
    """1 m DEM at 2.0 m (one low cell at 1.0) and DSM at 2.0 + 7.0 over the footprint."""
    t = from_origin(X0 - 20, Y0 + 40, 1.0, 1.0)
    dem = np.full((80, 80), 2.0, np.float32)
    dem[40, 20] = 1.0
    dsm = dem.copy()
    dsm[20:40, 20:40] = 9.0
    paths = []
    for name, arr in (("dem", dem), ("dsm", dsm)):
        p = tmp_path / f"{name}.tif"
        with rasterio.open(
            p,
            "w",
            driver="GTiff",
            width=80,
            height=80,
            count=1,
            dtype="float32",
            crs="EPSG:2193",
            transform=t,
            nodata=-9999,
        ) as ds:
            ds.write(arr, 1)
        paths.append(p)
    return rasterio.open(paths[0]), rasterio.open(paths[1])


SQUARE = shapely.box(X0, Y0, X0 + 20, Y0 + 20)


def test_raster_values_cell_centres(rasters: tuple[Any, Any]) -> None:
    dem, _ = rasters
    assert len(raster_values(dem, SQUARE)) == 400
    assert len(raster_values(dem, SQUARE.buffer(1.0, join_style="mitre"))) == 22 * 22


def test_lod1_height_chain(rasters: tuple[Any, Any]) -> None:
    dem, dsm = rasters
    z = np.linspace(8.0, 10.0, 11)
    h = lod1_heights(SQUARE, dem, dsm, z, 4.0, 2)
    assert h.source == "lidar_percentile"
    assert h.roof == pytest.approx(np.percentile(z, 70))
    assert h.ground == pytest.approx(2.0 - 0.1)  # P10 ignores the one low cell
    h = lod1_heights(SQUARE, dem, dsm, z[:9], 4.0, 2)
    assert (h.source, h.roof) == ("dsm", pytest.approx(9.0))
    h = lod1_heights(SQUARE, dem, None, z[:9], 4.0, 2)
    assert (h.source, h.roof) == ("overture", pytest.approx(1.9 + 4.0))
    h = lod1_heights(SQUARE, dem, None, np.zeros(0), None, 2)
    assert (h.source, h.roof) == ("overture", pytest.approx(1.9 + 6.0))
    h = lod1_heights(SQUARE, dem, None, np.zeros(0), None, None)
    assert (h.source, h.roof, h.confidence) == ("default", pytest.approx(1.9 + 6.0), 0.2)


def test_lod1_drops_lidar_noise_above_the_dsm(rasters: tuple[Any, Any]) -> None:
    """Class-6 noise far above the DSM (issue #31: 22 points at 239 m on bare ground)
    is dropped; with too few points left, the DSM decides."""
    dem, dsm = rasters
    noise = np.full(22, 239.0)
    h = lod1_heights(SQUARE, dem, dsm, noise, None, None)
    assert (h.source, h.n_points) == ("dsm", 0)
    assert h.roof == pytest.approx(9.0)
    z = np.concatenate([np.linspace(8.0, 10.0, 11), noise])
    h = lod1_heights(SQUARE, dem, dsm, z, None, None)
    assert (h.source, h.n_points) == ("lidar_percentile", 11)
    assert h.roof == pytest.approx(np.percentile(np.linspace(8.0, 10.0, 11), 70))
    # Without a DSM nothing can be checked, as before.
    h = lod1_heights(SQUARE, dem, None, noise, None, None)
    assert h.roof == pytest.approx(239.0)


def _with(ds: Any, points: np.ndarray, value: float) -> Any:
    """A copy of ``ds`` with ``value`` in the cells the points are in."""
    data = ds.read(1)
    col, row = ~ds.transform * (points[:, 0], points[:, 1])
    data[np.floor(row).astype(int), np.floor(col).astype(int)] = value
    out = Path(ds.name)
    out = out.with_name(out.stem + "x.tif")
    with rasterio.open(out, "w", **ds.profile) as new:
        new.write(data, 1)
    return rasterio.open(out)


def _points(x0: float, y0: float, w: int, h: int, z: float) -> np.ndarray:
    """Four points in each 1 m cell of a ``w`` by ``h`` patch."""
    q = np.arange(0.25, 1.0, 0.5)
    x, y = np.meshgrid((np.arange(w)[:, None] + q).ravel(), (np.arange(h)[:, None] + q).ravel())
    return np.column_stack([X0 + x0 + x.ravel(), Y0 + y0 + y.ravel(), np.full(x.size, z)])


def test_a_small_tall_part_does_not_set_the_height(rasters: tuple[Any, Any]) -> None:
    """Issue #335: building points on 10% of the footprint, 20 m above the rest."""
    dem, dsm = rasters
    p = _points(0, 0, 4, 10, 29.0)
    dsm = _with(dsm, p, 29.0)
    alone = lod1_heights(SQUARE, dem, dsm, p[:, 2], None, None)
    assert alone.roof == pytest.approx(29.0)  # as before, where the places aren't given
    h = lod1_heights(SQUARE, dem, dsm, p[:, 2], None, None, lidar_xy=p[:, :2])
    assert (h.source, h.reach) == ("dsm", "replaced")
    assert h.roof == pytest.approx(9.0)


def test_points_over_a_glass_roof_keep_their_height(rasters: tuple[Any, Any]) -> None:
    """The surface model leaves out a glass canopy; the points on it are right."""
    dem, dsm = rasters
    p = _points(0, 0, 20, 14, 11.5)  # 70% of the footprint, 2.5 m above the DSM
    h = lod1_heights(SQUARE, dem, dsm, p[:, 2], None, None, lidar_xy=p[:, :2])
    assert (h.source, h.reach, h.roof) == ("lidar_percentile", None, pytest.approx(11.5))


def test_an_empty_footprint_with_stray_points_is_left_alone(rasters: tuple[Any, Any]) -> None:
    """Nothing there, or a building newer than the LiDAR: the height stays and is counted."""
    dem, dsm = rasters
    p = _points(0, 0, 4, 5, 9.0)
    # 1.5 m above ground: rubble or a car, too low for a building
    ground = _with(dsm, _points(-5, -5, 30, 30, 0.0), 3.4)
    ground = _with(ground, p, 9.0)
    h = lod1_heights(SQUARE, dem, ground, p[:, 2], None, None, lidar_xy=p[:, :2])
    assert (h.source, h.reach, h.roof) == ("lidar_percentile", "kept", pytest.approx(9.0))


def test_combined_heights_take_the_points_first() -> None:
    cells = np.array([[0.5, 0.5, 1.0], [1.5, 0.5, 2.0], [0.5, 1.5, 3.0]])
    points = np.array([[1.2, 0.3, 7.0], [1.9, 0.9, 9.0], [1.5, 0.5, 8.0], [5.0, 5.0, 99.0]])
    assert combined_heights(cells, points, 1.0).tolist() == [1.0, 8.0, 3.0]
    assert combined_heights(cells, np.zeros((0, 3)), 1.0).tolist() == [1.0, 2.0, 3.0]


# ------------------------------------------------------------------ roof colour


def _ortho(tmp_path: Path, rgb: np.ndarray) -> Any:
    p = tmp_path / "ortho.tif"
    t = from_origin(X0 - 10, Y0 + 30, 0.25, 0.25)
    with rasterio.open(
        p,
        "w",
        driver="GTiff",
        width=rgb.shape[2],
        height=rgb.shape[1],
        count=3,
        dtype="uint8",
        crs="EPSG:2193",
        transform=t,
    ) as ds:
        ds.write(rgb)
    return rasterio.open(p)


def test_roof_colour_median_ignores_shadow(tmp_path: Path) -> None:
    rgb = np.zeros((3, 200, 200), np.uint8)
    rgb[:, :, :] = np.array([180, 40, 30], np.uint8)[:, None, None]  # red roof
    rgb[:, 40:120, 40:80] = 5  # a dark shadow over 40 % of the roof
    with _ortho(tmp_path, rgb) as ds:
        rgba, n = colour.roof_colour(ds, SQUARE)
    assert rgba == (180, 40, 30, 255)
    assert n >= colour.MIN_PIXELS


def test_roof_colour_falls_back(tmp_path: Path) -> None:
    rgb = np.full((3, 200, 200), 3, np.uint8)  # all shadow
    with _ortho(tmp_path, rgb) as ds:
        assert colour.roof_colour(ds, SQUARE) == (colour.ROOF_FALLBACK_RGBA, 0)
        tiny = shapely.box(X0, Y0, X0 + 1.5, Y0 + 1.5)  # empty after shrinking by 1 m
        assert colour.roof_colour(ds, tiny) == (colour.ROOF_FALLBACK_RGBA, 0)


# ------------------------------------------------------------------ fallback helpers


def _box_mesh(h0: float = 2.0, h1: float = 8.0) -> TriMesh:
    return mesh_lod(parse_feature(box_feature(h0=h0, h1=h1), TF), "2.2")


def test_snap_ground_moves_only_floor_vertices() -> None:
    m = snap_ground(_box_mesh(), 1.25)
    assert sorted(set(np.round(m.xyz[:, 2], 3))) == [1.25, 8.0]
    m = snap_ground(_box_mesh(), 3.0)  # raising works too (roofer's floor is lower)
    assert sorted(set(np.round(m.xyz[:, 2], 3))) == [3.0, 8.0]


def test_validate_lod22() -> None:
    assert validate_lod22(_box_mesh(), 2.0) is None
    assert "above ground" in str(validate_lod22(_box_mesh(2.0, 400.0), 2.0))
    assert "below ground" in str(validate_lod22(_box_mesh(-10.0, 8.0), 2.0))
    walls = _box_mesh()
    walls = TriMesh(walls.xyz, walls.tris[walls.kind == WALL], walls.kind[walls.kind == WALL])
    assert validate_lod22(walls, 2.0) == "no roof surfaces"


def test_roof_height_at_sloped_roof() -> None:
    # A shed roof from 4 m (x = 0) to 8 m (x = 10) over a 10 x 10 square.
    xyz = np.array([[X0, Y0, 4], [X0 + 10, Y0, 8], [X0 + 10, Y0 + 10, 8], [X0, Y0 + 10, 4]], float)
    m = TriMesh(xyz, np.array([[0, 1, 2], [0, 2, 3]]), np.array([ROOF, ROOF]))
    z = roof_height_at(m, np.array([X0 + 2.5, X0 + 7.5, X0 + 20]), np.array([Y0 + 5] * 3))
    np.testing.assert_allclose(z[:2], [5.0, 7.0])
    assert np.isnan(z[2])


def test_laz_for_selects_overlapping_tiles() -> None:
    tiles = {
        "a.laz": [X0, Y0, X0 + 100, Y0 + 100],
        "b.laz": [X0 + 115, Y0, X0 + 200, Y0 + 100],  # within the 20 m margin
        "c.laz": [X0 + 150, Y0, X0 + 250, Y0 + 100],
    }
    assert laz_for((X0 + 10, Y0 + 10, X0 + 99, Y0 + 50), tiles) == ["a.laz", "b.laz"]


def test_run_batch_reports_roofer_failure(tmp_path: Path) -> None:
    fake = tmp_path / "roofer"
    fake.write_text("#!/bin/sh\necho boom >&2\nexit 3\n", encoding="utf-8")
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    job = {
        "dir": str(tmp_path / "batch"),
        "footprints": {"bldg:test:1": shapely.to_wkb(SQUARE, hex=True)},
        "laz": [],
        "jobs": 1,
        "roofer": str(fake),
    }
    with pytest.raises(RooferError, match="exited 3"):
        run_batch(job)
    assert "boom" in (tmp_path / "batch" / "roofer.log").read_text(encoding="utf-8")


def test_triangulate_non_convex_roof_surface() -> None:
    """A U-shaped roof plane tilted about both axes: area kept, every triangle wound
    like the ring, and every triangle inside the U (none bridging the notch)."""

    def z(x: float, y: float) -> float:
        return 6 + 0.3 * x - 0.2 * y

    u = [(0, 0), (12, 0), (12, 10), (8, 10), (8, 4), (4, 4), (4, 10), (0, 10)]
    ring = np.array([(x, y, z(x, y)) for x, y in u], float)
    v, t = triangulate_surface([ring])
    m = TriMesh(v, t, np.array([ROOF] * len(t)))
    flat = shapely.Polygon(u)
    stretch = np.linalg.norm([-0.3, 0.2, 1.0])  # area scale of the tilted plane
    assert tri_area(m) == pytest.approx(flat.area * stretch)
    assert np.all(tri_normals(m) @ newell_normal(ring) > 0.999)
    centroids = v[t].mean(axis=1)
    assert shapely.contains_xy(flat, centroids[:, 0], centroids[:, 1]).all()


def _fake_roofer(tmp_path: Path, features: int, wrote: int, finish: bool) -> dict[str, Any]:
    """A stand-in roofer that writes ``features`` features, logs "wrote ``wrote``"
    (if ``finish``) and then never exits, like roofer 1.0.0's rare exit deadlock."""
    fake = tmp_path / "roofer"
    lines = ['{"type": "CityJSON"}'] + ['{"type": "CityJSONFeature"}'] * features
    body = "\\n".join(lines)
    msg = f"echo '[serializer] Finished serialization: wrote {wrote} buildings in 1 tiles'"
    fake.write_text(
        "#!/bin/sh\n"
        "for last; do true; done\n"
        'mkdir -p "$last"\n'
        f"printf '{body}\\n' > \"$last/t.city.jsonl\"\n"
        + (msg + "\n" if finish else "")
        + "exec sleep 60\n",
        encoding="utf-8",
    )
    fake.chmod(fake.stat().st_mode | stat.S_IXUSR)
    return {
        "dir": str(tmp_path / "batch"),
        "footprints": {"bldg:test:1": shapely.to_wkb(SQUARE, hex=True)},
        "laz": [],
        "jobs": 1,
        "roofer": str(fake),
        "exit_grace_s": 0.5,
        "timeout_s": 5,
    }


def test_run_batch_survives_exit_hang_after_complete_output(tmp_path: Path) -> None:
    res = run_batch(_fake_roofer(tmp_path, features=1, wrote=1, finish=True))
    assert res["hung_at_exit"] is True
    assert res["cityjsonseq"] == "batch/out/t.city.jsonl"


def test_run_batch_rejects_incomplete_output_after_hang(tmp_path: Path) -> None:
    with pytest.raises(RooferError, match="0 of 1"):
        run_batch(_fake_roofer(tmp_path, features=0, wrote=1, finish=True))


def test_run_batch_times_out(tmp_path: Path) -> None:
    job = {**_fake_roofer(tmp_path, features=1, wrote=1, finish=False), "timeout_s": 1.5}
    with pytest.raises(RooferError, match="timed out"):
        run_batch(job)


def test_is_unobserved_only_flat_dsm_lod1() -> None:
    """ADR 0016 item 14: only LOD1 blocks with a DSM height under the limit."""
    from three_dgeo_tiles.buildings.stage import is_unobserved

    base = {"lod": "LoD1", "lod1_source": "dsm", "lod1_height_m": 0.3}
    assert is_unobserved(base, 1.0)
    assert not is_unobserved({**base, "lod1_height_m": 1.0}, 1.0)
    assert not is_unobserved({**base, "lod1_height_m": 2.5}, 1.0)
    assert not is_unobserved({**base, "lod": "LoD2.2"}, 1.0)
    assert not is_unobserved({**base, "lod": "LoD1.2"}, 1.0)
    for src in ("lidar_percentile", "overture", "default"):
        assert not is_unobserved({**base, "lod1_source": src}, 1.0)


def test_unobserved_reasons() -> None:
    """#54: a roofer roof the DSM disagrees with is missing data, like an empty footprint."""
    from three_dgeo_tiles.buildings.stage import unobserved_reason

    unobs = {"max_height_m": 1.0, "dsm_conflict_m": 2.0}
    empty = {"lod": "LoD1", "lod1_source": "dsm", "lod1_height_m": 0.3}
    assert unobserved_reason(empty, unobs) == "no_building"
    shed = {"lod": "LoD2.2", "lod1_source": "lidar", "lod1_height_m": 3.0,
            "roof_dsm_median_abs_m": 14.1}  # fmt: skip
    assert unobserved_reason(shed, unobs) == "dsm_conflict"
    assert unobserved_reason({**shed, "roof_dsm_median_abs_m": 0.4}, unobs) is None
    assert unobserved_reason(shed, {"max_height_m": 1.0}) is None  # no limit set


def test_modelled_heights_count_as_unobserved_only_under_procedural() -> None:
    """A height measured on a modelled surface (GLO-30, canopy heights) is noise: under
    mode procedural the building is rebuilt like an unobserved one (docs, 29 Dec 2026)."""
    from three_dgeo_tiles.buildings.stage import modelled_unobserved

    model = {"height_source": "model"}
    assert modelled_unobserved(model, {"mode": "procedural"})
    assert not modelled_unobserved(model, {"mode": "drop"})  # kept rather than lost
    assert not modelled_unobserved({"height_source": "lidar"}, {"mode": "procedural"})


def test_procedural_height_uses_neighbours() -> None:
    from three_dgeo_tiles.buildings.stage import procedural_height

    fp = shapely.box(0, 0, 10, 10)
    observed = [(20.0, 5.0, 9.0), (30.0, 5.0, 12.0), (-40.0, 5.0, 10.0), (900.0, 0.0, 40.0)]
    h, n = procedural_height(fp, observed, 150.0)
    assert (h, n) == (10.0, 3)
    h, n = procedural_height(fp, [(900.0, 0.0, 40.0)], 150.0)  # none near: all of them
    assert (h, n) == (40.0, 1)


def test_newer_footprint_height_wins_only_when_much_taller() -> None:
    """#39: the Christchurch stadium (OSM 48 m, edited 2026) over 2021 LiDAR (6.2 m)."""
    import json as _json

    from three_dgeo_tiles.buildings.stage import newer_footprint_height

    def rec(h: float | None, edited: str, measured: float) -> dict[str, object]:
        props = {"height": h, "sources": [{"update_time": edited}]}
        return {"source_properties": _json.dumps(props), "height_m": measured}

    end = "2021-02-16"
    assert newer_footprint_height(rec(48.0, "2026-09-28T13:03:20Z", 6.2), end, 2.0) == (
        48.0,
        "2026-09-28",
    )
    assert newer_footprint_height(rec(48.0, "2020-05-01T00:00:00Z", 6.2), end, 2.0) is None
    assert newer_footprint_height(rec(10.0, "2026-09-28T00:00:00Z", 6.2), end, 2.0) is None
    assert newer_footprint_height(rec(21.0, "2026-09-28T00:00:00Z", 76.4), end, 2.0) is None
    assert newer_footprint_height(rec(None, "2026-09-28T00:00:00Z", 1.0), end, 2.0) is None
    assert newer_footprint_height(rec(48.0, "2026-09-28T00:00:00Z", 6.2), None, 2.0) is None


def test_lidar_capture_end_takes_the_latest_elevation_date() -> None:
    from types import SimpleNamespace

    from three_dgeo_tiles.buildings.stage import lidar_capture_end

    entries = [
        SimpleNamespace(role="lidar", version={"collection": "NZ20_Canterbury"}),
        SimpleNamespace(role="dem", version={"capture_end": "2021-02-16T11:00:00Z"}),
        SimpleNamespace(role="imagery", version={"capture_end": "2025-01-01T00:00:00Z"}),
    ]
    assert lidar_capture_end(entries) == "2021-02-16"
    assert lidar_capture_end(entries[:1]) is None


def test_stadiums_get_the_stands_facade() -> None:
    """Review on #28: stadiums and grandstands looked like office buildings."""
    from three_dgeo_tiles import textures
    from three_dgeo_tiles.buildings.stage import facade_group

    assert facade_group("entertainment", "stadium") == "stadium"
    assert facade_group(None, "grandstand") == "stadium"
    jpg = textures.facade(0, pattern="stands", window=0.7, contrast=0.6)
    assert jpg[:2] == b"\xff\xd8" and jpg != textures.facade(0, pattern="cladding")


def test_stadium_facade_is_horizontal_lines_only() -> None:
    """The human on #28 (2026-12-14): drop the window styling, keep the horizontal
    lines. Every row of the texture is one shade (up to the noise)."""
    import io

    import numpy as np
    from PIL import Image

    from three_dgeo_tiles import textures

    img = Image.open(io.BytesIO(textures.facade(0, pattern="stands", window=0.7, contrast=0.6)))
    lum = np.asarray(img.convert("L"), dtype=float)
    assert lum.std(axis=1).max() < 4.0  # no openings, columns or ribs across a row
    assert np.ptp(lum.mean(axis=1)) > 40  # but plinth, slab line and fascia remain
