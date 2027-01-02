# SPDX-License-Identifier: AGPL-3.0-or-later
"""Vegetation (plan §6.8, §7 M8): synthetic CHM detection recall, crowns, canopy
patches, deterministic ids and seeds, archetype meshes."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.vegetation import archetypes as arch
from three_dgeo_tiles.vegetation.chm import (
    Raster,
    build_chm,
    canopy_patches,
    crowns,
    smooth,
    tree_tops,
)
from three_dgeo_tiles.vegetation.stage import tree_id

RES = 0.5


def _synthetic_forest(seed: int = 7) -> tuple[Raster, list[tuple[float, float, float]]]:
    """A 120 x 120 m CHM of Gaussian-dome crowns of 4-25 m at known positions, each
    crown's radius following its height, spaced so neighbours stay apart."""
    rng = np.random.default_rng(seed)
    size = 120.0
    n = int(size / RES)
    xs = (np.arange(n) + 0.5) * RES
    gx, gy = np.meshgrid(xs, size - xs)
    z = np.zeros((n, n))
    trees: list[tuple[float, float, float]] = []
    attempts = 0
    while len(trees) < 60 and attempts < 5000:
        attempts += 1
        h = float(rng.uniform(4, 25))
        r = 1.5 + 0.12 * h
        x, y = rng.uniform(r + 2, size - r - 2, 2)
        if any(np.hypot(x - tx, y - ty) < (r + 1.5 + 0.12 * th) * 1.15 for tx, ty, th in trees):
            continue
        trees.append((float(x), float(y), h))
        z = np.maximum(z, h * np.exp(-((gx - x) ** 2 + (gy - y) ** 2) / (2 * (r / 1.6) ** 2)))
    noise = rng.normal(0, 0.05, z.shape)
    return Raster(np.where(z > 0.5, z + noise, 0.0), 0.0, size, RES), trees


def test_detection_recall_on_synthetic_chm() -> None:
    """Plan §7 M8: recall >= 0.9 on synthetic data (a top within 1 m of each tree)."""
    raw, truth = _synthetic_forest()
    assert len(truth) >= 40
    tops = tree_tops(smooth(raw))
    x, y = raw.centre(tops[:, 0], tops[:, 1])
    found = sum(np.hypot(x - tx, y - ty).min() <= 1.0 for tx, ty, _ in truth)
    assert found / len(truth) >= 0.9
    # Precision too: no more than 10% extra tops.
    assert len(tops) <= 1.1 * len(truth)


def test_crown_heights_and_areas() -> None:
    raw, truth = _synthetic_forest()
    sm = smooth(raw)
    trees, labels = crowns(raw, sm, tree_tops(sm))
    assert labels.shape == raw.z.shape
    for t in trees:
        tx, ty, th = min(truth, key=lambda a: np.hypot(a[0] - t.x, a[1] - t.y))
        assert np.hypot(tx - t.x, ty - t.y) <= 1.0
        assert t.height == pytest.approx(th, abs=0.3)
        assert t.crown_area >= 4.0
        assert t.crown_radius == pytest.approx(np.sqrt(t.crown_area / np.pi))


def test_low_peaks_are_not_trees() -> None:
    z = np.zeros((40, 40))
    z[20, 20] = 2.9  # below the 3 m minimum
    raw = Raster(z, 0.0, 20.0, RES)
    assert len(tree_tops(smooth(raw))) == 0


def test_canopy_patches_outside_crowns() -> None:
    """A low hedge (2.5-3 m, 30 x 2 m) with no single top becomes one canopy patch."""
    z = np.zeros((80, 100))
    z[30:34, 10:70] = 2.8
    raw = Raster(z, 0.0, 40.0, RES)
    sm = smooth(raw)
    trees, _labels = crowns(raw, sm, tree_tops(sm))
    assert not trees
    patches = canopy_patches(raw, sm, np.zeros(z.shape, dtype=bool))
    assert len(patches) == 1
    p = patches[0]
    assert p.area >= 10.0 and p.height == pytest.approx(2.8)
    assert p.polygon.is_valid and p.polygon.bounds[2] - p.polygon.bounds[0] >= 29


def test_build_chm_takes_the_maximum_per_cell() -> None:
    pts = np.array([[0.1, 0.9, 2.0], [0.2, 0.8, 5.0], [0.7, 0.2, 3.0], [9.0, 9.0, 7.0]])
    chm = build_chm(pts, 0.0, 1.0, 2, 2, RES)
    assert chm.z[0, 0] == 5.0 and chm.z[1, 1] == 3.0 and chm.z.sum() == 8.0


def test_tree_ids_are_deterministic() -> None:
    """§5.5: E and N rounded to 0.5 m; the same tree always gets the same id."""
    assert tree_id("ot.x", 1572246.12, 5197480.26) == "tree:ot.x:1572246.0_5197480.5"
    assert tree_id("ot.x", 1572246.26, 5197480.74) == "tree:ot.x:1572246.5_5197480.5"
    raw, _ = _synthetic_forest()
    ids = []
    for _ in range(2):
        sm = smooth(raw)
        trees, _ = crowns(raw, sm, tree_tops(sm))
        ids.append([tree_id("ot.x", t.x, t.y) for t in trees])
    assert ids[0] == ids[1] and len(set(ids[0])) == len(ids[0])


def test_style_seed_follows_plan_5_10() -> None:
    import hashlib

    style = load_style()
    fid = "tree:ot.x:1.0_2.0"
    key = f"{fid}|{style.id}@{style.version}|{style.doc['global_seed']}"
    want = int(hashlib.sha256(key.encode()).hexdigest()[:16], 16)
    assert style.seed(fid) == want
    a, b = style.rng(fid), style.rng(fid)
    assert a.integers(1 << 30) == b.integers(1 << 30)


WEIGHTS = {
    "6": {"round_broadleaf": 1.0, "conifer": 0.0, "columnar": 0.0},
    "inf": {"round_broadleaf": 0.0, "conifer": 1.0, "columnar": 0.0},
}


def test_archetype_choice_by_height_band() -> None:
    rng = np.random.default_rng(0)
    assert arch.choose(rng, 4.0, WEIGHTS) == "round_broadleaf"
    assert arch.choose(rng, 30.0, WEIGHTS) == "conifer"


@pytest.mark.parametrize("kind", arch.KINDS)
@pytest.mark.parametrize("detail", arch.DETAILS)
@pytest.mark.parametrize("textured", [False, True])
def test_archetypes_are_closed_and_outward(kind: str, detail: str, textured: bool) -> None:
    m = arch.unit_archetype(kind, detail, textured)
    # Seam vertices are repeated for texture coordinates: weld by position first.
    _, weld = np.unique(np.round(m.xyz, 9), axis=0, return_inverse=True)
    t = weld.ravel()[m.tris]
    e = np.vstack([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
    directed = {tuple(x) for x in e.tolist()}
    assert len(directed) == len(e)  # no edge used twice in one direction
    assert all((b, a) in directed for a, b in e.tolist())  # closed
    p = m.xyz[m.tris]
    volume = np.einsum("ij,ij->i", p[:, 0], np.cross(p[:, 1], p[:, 2])).sum() / 6
    assert volume > 0  # outward normals
    assert m.xyz[:, 2].min() == pytest.approx(0) and m.xyz[:, 2].max() == pytest.approx(1)
    assert set(np.unique(m.part)) == {arch.TRUNK, arch.CROWN}
    assert len(arch.unit_archetype(kind, "low").tris) < len(arch.unit_archetype(kind, "high").tris)
    # Texturing changes vertices (seams, poles), never the shape or the triangle count.
    if textured:
        plain = arch.unit_archetype(kind, detail)
        assert len(m.tris) == len(plain.tris) and plain.ang is None
        assert np.allclose(
            np.sort(np.unique(np.round(m.xyz, 9), axis=0), axis=0),
            np.sort(np.unique(np.round(plain.xyz, 9), axis=0), axis=0),
        )


def test_place_scales_to_the_tree() -> None:
    m = arch.place("round_broadleaf", "high", 100.0, 200.0, 5.0, 17.0, 3.0)
    assert m.xyz[:, 2].min() == pytest.approx(5.0) and m.xyz[:, 2].max() == pytest.approx(17.0)
    crown = m.xyz[m.part == arch.CROWN]
    assert np.hypot(crown[:, 0] - 100, crown[:, 1] - 200).max() == pytest.approx(3.0)
    trunk = m.xyz[m.part == arch.TRUNK]
    assert np.hypot(trunk[:, 0] - 100, trunk[:, 1] - 200).max() == pytest.approx(0.24)


def test_tree_uvs_are_metric_and_seamless() -> None:
    m = arch.place("round_broadleaf", "high", 100.0, 200.0, 5.0, 17.0, 3.0, repeat_m=2.0)
    assert arch.place("round_broadleaf", "high", 100.0, 200.0, 5.0, 17.0, 3.0).uv is None
    assert m.uv is not None and m.uv.shape == (len(m.xyz), 2)
    assert m.uv[:, 1].min() == pytest.approx(0) and m.uv[:, 1].max() == pytest.approx(12.0)
    crown = m.part == arch.CROWN
    u = m.uv[crown, 0]
    # Around the widest ring: 0 to its circumference in whole 2 m repeats (2*pi*3 -> 18).
    assert u.min() == pytest.approx(0) and u.max() == pytest.approx(18.0)
    # Every seam vertex sits on the same whole number of repeats (no shear between
    # rings), and no triangle spans more than one segment of texture around the axis
    # (poles have one vertex per segment).
    unit = arch.unit_archetype("round_broadleaf", "high", True)
    assert unit.ang is not None
    seam = m.uv[(unit.ang == 1.0) & crown, 0]
    assert np.allclose(seam, 18.0)
    span = np.ptp(unit.ang[unit.tris], axis=1)
    crown_tri = unit.part[unit.tris[:, 0]] == arch.CROWN
    assert span[crown_tri].max() <= 1 / 10 + 1e-9  # 10 sides
    assert span[~crown_tri].max() <= 1 / 5 + 1e-9  # trunk: 5 sides


def test_canopy_mesh_is_rounded() -> None:
    poly = shapely.box(0, 0, 12, 8)
    m = arch.canopy_mesh(poly, 2.0, 10.0)
    assert m.xyz[:, 2].min() == pytest.approx(2.0)
    assert m.xyz[:, 2].max() == pytest.approx(10.0)
    on_edge = shapely.distance(shapely.points(m.xyz[:, :2]), poly.boundary) < 1e-6
    tops = m.xyz[on_edge, 2]
    assert tops.max() == pytest.approx(2.0 + 0.85 * 8.0)  # edges stop at 85%


def test_canopy_relief_follows_ground_and_chm() -> None:
    """#52: a patch on a slope with uneven canopy is no longer one flat level."""
    from three_dgeo_tiles.vegetation.stage import relief_grid, relief_sampler

    res = 0.5
    ny, nx = 120, 160  # 60 m x 80 m, origin (0, 60)
    xs = (np.arange(nx) + 0.5) * res
    chm = Raster(np.tile(8.0 + 4.0 * (xs > 40), (ny, 1)), 0.0, 60.0, res)

    def dem(x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return 100.0 + 0.2 * np.asarray(x)  # 20% slope up to the east

    patch = shapely.box(10, 10, 70, 50)
    sample = relief_sampler(relief_grid(patch, chm, dem, 3.0))
    g, h = sample(np.array([[20.0, 30.0], [60.0, 30.0]]))
    assert g == pytest.approx([104.0, 112.0], abs=0.7)
    assert h == pytest.approx([8.0, 12.0], abs=0.1)
    assert relief_sampler(None) is None

    flat = arch.canopy_mesh(patch, 99.0, 112.0)
    relief = arch.canopy_mesh(patch, 99.0, 112.0, surface=sample)
    west = relief.xyz[:, 0] < 25
    east = relief.xyz[:, 0] > 55
    assert relief.xyz[east, 2].max() - relief.xyz[west, 2].max() > 8.0  # follows the hill
    assert np.ptp(flat.xyz[flat.xyz[:, 2] > 111.9, 2]) == pytest.approx(0.0)
    assert relief.xyz[:, 2].min() == pytest.approx(99.0)  # walls still reach the base


def test_mangroves_from_land_tags() -> None:
    """#52: trees inside OSM ``wetland=mangrove`` polygons become mangroves."""
    from three_dgeo_tiles.vegetation.stage import is_mangrove

    assert is_mangrove('{"source_tags": {"natural": "wetland", "wetland": "mangrove"}}')
    assert not is_mangrove('{"source_tags": {"natural": "wetland", "wetland": "marsh"}}')
    assert not is_mangrove(None) and not is_mangrove("not json")
    m = arch.place("mangrove", "low", 0.0, 0.0, 0.0, 3.0, 2.0)
    r = arch.place("round_broadleaf", "low", 0.0, 0.0, 0.0, 3.0, 2.0)
    assert np.ptp(m.xyz[:, 0]) > np.ptp(r.xyz[:, 0])  # wider than a broadleaf
    style = load_style()
    assert "mangrove" in style.section("tree")["crown_palette_by_archetype"]


def test_mangrove_area_from_features_land(tmp_path: Path) -> None:
    """#52: the stage's lookup reads the land layer and answers point queries."""
    import geopandas as gpd

    from three_dgeo_tiles.pipeline.runner import StageResult
    from three_dgeo_tiles.vegetation.stage import mangrove_area

    land = gpd.GeoDataFrame(
        {
            "source_properties": [
                '{"source_tags": {"wetland": "mangrove"}}',
                '{"source_tags": {"wetland": "marsh"}}',
            ]
        },
        geometry=[shapely.box(0, 0, 10, 10), shapely.box(20, 0, 30, 10)],
        crs="EPSG:2193",
    )
    land.to_parquet(tmp_path / "land.parquet")
    feats = StageResult("features", "0" * 64, tmp_path, {"land": {"file": "land.parquet"}}, False)
    area = mangrove_area(feats)
    assert area is not None
    assert shapely.contains_xy(area, 5.0, 5.0) and not shapely.contains_xy(area, 25.0, 5.0)


@pytest.mark.parametrize("textured", [False, True])
def test_canopy_patch_keeps_building_holes(textured: bool) -> None:
    """A building cut out of a patch stays open (ADR 0045; the cap was rebuilt from
    the exterior ring only), and the hole's walls face into the hole."""
    import shapely as _shp

    from three_dgeo_tiles.vegetation.archetypes import canopy_mesh as _canopy

    hole = [(8, 8), (12, 8), (12, 12), (8, 12)]
    patch = _shp.Polygon([(0, 0), (20, 0), (20, 20), (0, 20)], [hole])
    m = _canopy(patch, 0.0, 10.0, textured=textured)
    centroids = m.xyz[m.tris].mean(axis=1)
    inside = (np.abs(centroids[:, 0] - 10) < 1.9) & (np.abs(centroids[:, 1] - 10) < 1.9)
    assert not inside.any()  # no cap over the building
    a, b, c = (m.xyz[m.tris[:, k]] for k in range(3))
    n = np.cross(b - a, c - a)
    on_hole = (np.abs(np.abs(centroids[:, 0] - 10) - 2) < 1e-6) & (np.abs(centroids[:, 1] - 10) < 2)
    assert on_hole.any()
    # x = 8 face of the hole faces +x (into the hole), the x = 12 face faces -x
    left = on_hole & (centroids[:, 0] < 10)
    right = on_hole & (centroids[:, 0] > 10)
    assert (n[left, 0] > 0).all() and (n[right, 0] < 0).all()


def test_shape_rules_pick_palms_by_measured_shape() -> None:
    rules = [{"archetype": "palm", "min_height_m": 8.0, "max_crown_ratio": 0.15}]
    assert arch.shape_rule(15.0, 1.5, rules) == "palm"  # ratio 0.1
    assert arch.shape_rule(15.0, 3.0, rules) is None  # ratio 0.2: a broad crown
    assert arch.shape_rule(6.0, 0.5, rules) is None  # too short
    assert arch.shape_rule(15.0, 1.5, None) is None


def test_columnar_succulent_is_narrow() -> None:
    m = arch.place("columnar_succulent", "high", 0.0, 0.0, 0.0, 8.0, 2.5)
    crown = m.xyz[m.part == arch.CROWN]
    # column radius 0.035 x 8 m = 0.28 m; the arms stand 1.9 radii out, 0.8 wide
    assert np.hypot(crown[:, 0], crown[:, 1]).max() == pytest.approx(0.28 * 2.7, rel=1e-6)
    assert m.xyz[:, 2].max() == pytest.approx(8.0)


def test_every_shipped_style_loads() -> None:
    from three_dgeo_tiles.style import default_style_path, load_style

    for p in sorted(default_style_path().parent.glob("*.json")):
        if p.name != "schema.json":
            load_style(p)
