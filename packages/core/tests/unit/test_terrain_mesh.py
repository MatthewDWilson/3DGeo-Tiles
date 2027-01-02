# SPDX-License-Identifier: AGPL-3.0-or-later
"""Terrain meshing (plan §6.4) on synthetic grids and polygons."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import rasterio
import shapely
from PIL import Image

from three_dgeo_tiles.crs import enu_to_gltf, gltf_to_enu, make_anchor, vertical_transformer
from three_dgeo_tiles.gltf.reader import read_glb
from three_dgeo_tiles.terrain.mesh import (
    Mesh,
    MeshSampler,
    NodeGrid,
    add_skirts,
    clip_to_polygon,
    fill_nodata,
    martini_mesh,
    sample_nodes,
    texcoords,
)
from three_dgeo_tiles.terrain.stage import (
    HIST_BINS,
    HIST_MAX_M,
    summarise_residuals,
    terrain_cell,
    terrain_qa_pass,
    used_errors,
)
from three_dgeo_tiles.terrain.texture import NEUTRAL_RGB
from three_dgeo_tiles.tiles.grid import Cell
from three_dgeo_tiles.validator import run_validator, validator_main

X0, Y0 = 1571840.0, 5196544.0  # an L3 cell corner (multiples of 256)
S = 256.0
CELL = (X0, Y0, X0 + S, Y0 + S)


def _cross(mesh: Mesh) -> np.ndarray:
    p = mesh.xyz[mesh.tris]
    return (p[:, 1, 0] - p[:, 0, 0]) * (p[:, 2, 1] - p[:, 0, 1]) - (p[:, 1, 1] - p[:, 0, 1]) * (
        p[:, 2, 0] - p[:, 0, 0]
    )


def _grid(fn, n: int = 257) -> NodeGrid:  # type: ignore[no-untyped-def]
    step = S / (n - 1)
    k = np.arange(n)
    xx = X0 + k[None, :] * step
    yy = (Y0 + S) - k[:, None] * step
    return NodeGrid(X0, Y0 + S, step, fn(xx, yy).astype(np.float32))


def test_martini_orientation_and_ccw() -> None:
    # A north-south ridge at x = X0 + 100: vertices must crowd along that x.
    g = _grid(lambda x, y: np.where(np.abs(x - (X0 + 100)) < 0.5, 10.0, 0.0) + 0 * y)
    mesh, _ = martini_mesh(g, 0.5)
    on_ridge = np.abs(mesh.xyz[:, 0] - (X0 + 100)) < 1e-6
    assert on_ridge.sum() > 100
    assert np.all(mesh.xyz[on_ridge, 2] == 10.0)
    assert (_cross(mesh) > 0).all()  # CCW viewed from above


def test_sample_nodes_is_exact_and_edges_are_shared() -> None:
    res = 1.0
    left, top = X0 - 10, Y0 + S + 10
    rows, cols = np.mgrid[0:300, 0:300]
    # A plane is reproduced exactly by bilinear interpolation.
    dem = 5 + 0.01 * (left + (cols + 0.5)) + 0.02 * (top - (rows + 0.5)) - 0.01 * X0 - 0.02 * Y0
    dem = dem.astype(np.float32)
    g = sample_nodes(dem, left, top, res, CELL, 257)
    expect = 5 + 0.01 * (np.arange(257)[None, :]) + 0.02 * (S - np.arange(257)[:, None])
    assert np.allclose(g.z, expect, atol=1e-3)
    east = sample_nodes(dem, left, top, res, (X0 + S - 128, Y0, X0 + 2 * S - 128, Y0 + S), 257)
    # East neighbour shifted by half a cell: identical heights where nodes coincide.
    assert np.array_equal(g.z[:, 128:], east.z[:, :129])


def test_fill_nodata_nearest() -> None:
    a = np.array([[1, 2, 3], [4, 0, 6]], dtype=np.float32)
    valid = a != 0
    assert fill_nodata(a, valid)[1, 1] in (2.0, 4.0, 6.0)
    with pytest.raises(ValueError):
        fill_nodata(a, np.zeros_like(valid))


AOI = shapely.Polygon(
    [(X0 - 50, Y0 + 40), (X0 + 150, Y0 + 20), (X0 + 120, Y0 + 300), (X0 + 60, Y0 + 120)],
    holes=[[(X0 + 90, Y0 + 60), (X0 + 110, Y0 + 60), (X0 + 100, Y0 + 80)]],
)


def test_clip_area_plane_and_orientation() -> None:
    g = _grid(lambda x, y: 3 + 0.05 * (x - X0) - 0.02 * (y - Y0) + 0.5 * np.sin((x - X0) / 7))
    mesh, _ = martini_mesh(g, 0.05)
    clipped = clip_to_polygon(mesh, AOI)
    target = AOI.intersection(shapely.box(*CELL)).area
    assert clipped.area_2d() == pytest.approx(target, rel=1e-9)
    assert (_cross(clipped) > 0).all()
    assert len(np.unique(clipped.tris)) == len(clipped.xyz)  # compacted
    # Every vertex lies on the unclipped surface.
    z = MeshSampler(mesh)(clipped.xyz[:, 0], clipped.xyz[:, 1])
    assert np.allclose(z, clipped.xyz[:, 2], atol=1e-6)
    assert shapely.MultiPoint(clipped.xyz[:, :2]).within(AOI.buffer(1e-6))


def test_skirts_only_on_cell_edges_and_outward() -> None:
    g = _grid(lambda x, y: 0 * x + 0 * y + 2.0)
    mesh, _ = martini_mesh(g, 0.1)
    clipped = clip_to_polygon(mesh, AOI)  # crosses the west and north cell edges
    out, n_edges = add_skirts(clipped, CELL, 1.5)
    assert n_edges > 0
    skirt = out.tris[len(clipped.tris) :]
    assert len(skirt) == 2 * n_edges
    p = out.xyz[skirt]
    normal = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    centre = p.mean(axis=1)
    assert np.allclose(normal[:, 2], 0, atol=1e-9)  # vertical walls
    # Outward: the wall normal points away from the cell centre, across its edge.
    on_north = np.abs(centre[:, 1] - (Y0 + S)) < 1e-6
    on_west = np.abs(centre[:, 0] - X0) < 1e-6
    assert on_north.any() and on_west.any()
    assert (normal[on_north, 1] > 0).all() and (normal[on_west, 0] < 0).all()
    assert (on_north | on_west).all()  # none along the AOI boundary inside the cell
    assert out.xyz[:, 2].min() == pytest.approx(0.5)


def test_texcoords() -> None:
    uv = texcoords(np.array([[X0, Y0 + S], [X0 + S, Y0], [X0 + 64, Y0 + 192]]), CELL)
    assert np.allclose(uv, [[0, 0], [1, 1], [0.25, 0.25]])


def test_used_errors_monotonic() -> None:
    leaf, parent = Cell(3, 4, 4), Cell(2, 2, 2)
    used = used_errors({leaf: 0.9, parent: 0.5, parent.parent(): 2.0})
    assert used[parent] == 0.9 and used[leaf] == 0.9 and used[parent.parent()] == 2.0


def test_summarise_residuals() -> None:
    r = np.r_[np.full(95, 0.01), np.full(5, 1.0)]
    b = np.minimum((np.abs(r) / HIST_MAX_M * HIST_BINS).astype(int), HIST_BINS)
    part = {
        "n": len(r),
        "sum": float(r.sum()),
        "sumsq": float((r * r).sum()),
        "n_in": len(r),
        "sumsq_in": float((r * r).sum()),
        "outside_mesh": 0,
        "hist": np.bincount(b, minlength=HIST_BINS + 1).tolist(),
        "per_cell": {"3/1_1": [len(r), float(r.sum()), float((r * r).sum()), 0.0]},
    }
    s = summarise_residuals([part])
    assert s["rmse_m"] == pytest.approx(np.sqrt((r * r).mean()), abs=1e-4)
    assert s["p50_abs_m"] == pytest.approx(0.011)
    assert s["p95_abs_m"] == pytest.approx(0.011)
    assert s["p99_abs_m"] == pytest.approx(1.001)


def test_outliers_are_reported_apart() -> None:
    """#49 option B (ADR 0043): points beyond 1 m count as a share, not in the RMSE."""
    r = np.r_[np.full(97, 0.05), np.full(3, 7.7)]  # built ground the DEM leaves out
    inside = np.abs(r) <= 1.0
    b = np.minimum((np.abs(r) / HIST_MAX_M * HIST_BINS).astype(int), HIST_BINS)
    part = {
        "n": len(r),
        "sum": float(r.sum()),
        "sumsq": float((r * r).sum()),
        "n_in": int(inside.sum()),
        "sumsq_in": float((r[inside] ** 2).sum()),
        "outside_mesh": 0,
        "hist": np.bincount(b, minlength=HIST_BINS + 1).tolist(),
        "per_cell": {"3/1_1": [len(r), float(r.sum()), float((r * r).sum()), 3.0]},
    }
    s = summarise_residuals([part], outlier_m=1.0)
    assert s["rmse_m"] > 1.0
    assert s["rmse_within_m"] == pytest.approx(0.05, abs=1e-4)
    assert s["p95_within_m"] == pytest.approx(0.051)
    assert s["outlier_share"] == pytest.approx(0.03)
    assert s["worst_cells_outlier_share"][0] == {"tile": "3/1_1", "share": 0.03, "points": 100}
    th = {"rmse_m": 0.15, "p95_m": 0.35, "outlier_share_max": 0.05}
    assert terrain_qa_pass(s, th)
    assert not terrain_qa_pass(s, {**th, "outlier_share_max": 0.02})


@pytest.fixture
def synthetic_inputs(tmp_path: Path) -> dict[str, Path]:
    """A 1 m DEM (plane plus a bump) and an RGB 'ortho' over and around CELL."""
    left, top, n = X0 - 300, Y0 + S + 300, int(S) + 600
    rows, cols = np.mgrid[0:n, 0:n]
    x, y = left + cols + 0.5, top - rows - 0.5
    z = 2 + 0.01 * (x - X0) + 3 * np.exp(-((x - X0 - 128) ** 2 + (y - Y0 - 128) ** 2) / 400)
    dem = tmp_path / "dem.tif"
    with rasterio.open(
        dem, "w", driver="GTiff", width=n, height=n, count=1, dtype="float32",
        crs="EPSG:2193", transform=rasterio.transform.from_origin(left, top, 1, 1), nodata=-9999,
    ) as ds:  # fmt: skip
        ds.write(z.astype(np.float32), 1)
    ortho = tmp_path / "ortho.tif"
    m = 2 * n
    rgb = np.zeros((3, m, m), dtype=np.uint8)
    rgb[0] = (np.arange(m)[None, :] * 255 // m).astype(np.uint8)  # red increases eastward
    rgb[1] = (np.arange(m)[:, None] * 255 // m).astype(np.uint8)  # green increases southward
    rgb[2] = 60
    with rasterio.open(
        ortho, "w", driver="GTiff", width=m, height=m, count=3, dtype="uint8",
        crs="EPSG:2193", transform=rasterio.transform.from_origin(left, top, 0.5, 0.5),
    ) as ds:  # fmt: skip
        ds.write(rgb)
    return {"dem": dem, "ortho": ortho, "dir": tmp_path}


def test_terrain_cell_end_to_end(synthetic_inputs: dict[str, Path]) -> None:
    anchor = make_anchor(X0 + 128, Y0 + 128, vertical_transformer())
    out = synthetic_inputs["dir"] / "tiles" / "3" / "a.glb"
    job = {
        "bounds": list(CELL),
        "n": 257,
        "max_error": 0.15,
        "texture_px": 256,
        "jpeg_quality": 85,
        "skirt_min_m": 1.0,
        "dem": str(synthetic_inputs["dem"]),
        "ortho": str(synthetic_inputs["ortho"]),
        "aoi_wkt": AOI.wkt,
        "anchor": anchor.__dict__,
        "uri": "tiles/3/a.glb",
        "glb": str(out),
        "npz": str(synthetic_inputs["dir"] / "_mesh" / "a.npz"),
        "row": {"feature_id": "terrain:t", "feature_type": "terrain"},
    }
    r = terrain_cell(job)
    assert not r["empty"]
    assert r["area_m2"] == pytest.approx(r["target_area_m2"], rel=0.005)
    assert 0 < r["measured_error_m"] < 0.5
    assert r["skirt_depth_m"] == max(1.0, 2 * r["measured_error_m"])
    (prim,) = read_glb(out)
    enu = gltf_to_enu(prim.positions)
    # Triangles face up (CCW from above) apart from the vertical skirts.
    p = enu[prim.indices]
    nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    nz = nrm[:, 2] / np.linalg.norm(nrm, axis=1)
    # Walls are vertical to within float32 and curvature (~1e-3); the rest face up.
    assert (nz > -2e-3).all() and (nz > 0.5).sum() > 0.9 * len(nz)
    # Texture: neutral outside the AOI, the ortho gradient inside.
    img = np.asarray(Image.open(__import__("io").BytesIO(prim.image)))
    assert img.shape == (256, 256, 3)
    assert np.abs(img[5, 250].astype(int) - NEUTRAL_RGB).max() < 12  # NE corner: outside
    inside_px = img[200, 40]  # (X0+40, Y0+56): inside the AOI
    assert abs(int(inside_px[2]) - 60) < 12
    assert out.stat().st_size == r["glb_bytes"]
    assert np.allclose(enu_to_gltf(enu), prim.positions)


@pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`")
def test_terrain_glb_validates(synthetic_inputs: dict[str, Path]) -> None:
    test_terrain_cell_end_to_end(synthetic_inputs)
    rep = run_validator(synthetic_inputs["dir"] / "tiles" / "3" / "a.glb", content=True)
    assert rep["numErrors"] == 0, rep


def test_lower_to_ceiling_keeps_the_mesh_under_the_points() -> None:
    """ADR 0030: a coarse mesh is lowered until it is nowhere above the ceiling at the
    sample points (a road corridor); triangles away from them keep their heights."""
    import numpy as np

    from three_dgeo_tiles.terrain.mesh import Mesh, MeshSampler, lower_to_ceiling

    xyz = np.array(
        [[0, 0, 1.0], [10, 0, 1.0], [0, 10, 1.0], [10, 10, 1.0], [20, 0, 1.0], [20, 10, 1.0]]
    )
    tris = np.array([[0, 1, 2], [1, 3, 2], [1, 4, 3], [4, 5, 3]])
    px, py = np.array([2.0, 3.0]), np.array([2.0, 3.0])
    ceiling = np.array([0.5, 0.8])
    out, lowered = lower_to_ceiling(Mesh(xyz, tris), px, py, ceiling)
    assert (MeshSampler(out)(px, py) <= ceiling + 1e-6).all()
    assert lowered == pytest.approx(0.5)
    assert out.xyz[5, 2] == 1.0  # untouched far corner
    same, none = lower_to_ceiling(Mesh(xyz, tris), px, py, np.array([2.0, 2.0]))
    assert none == 0.0 and np.array_equal(same.xyz, xyz)
