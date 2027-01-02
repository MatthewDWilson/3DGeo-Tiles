# SPDX-License-Identifier: AGPL-3.0-or-later
"""Coordinate pipeline tests (plan §5.1, M1)."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import numpy as np
import pyproj
import pytest

from three_dgeo_tiles import crs

REPO = Path(__file__).resolve().parents[4]
AOI = REPO / "aoi.geojson"
# NZTM bounding box of the AOI (plan §3).
AOI_BBOX = (1570721.0, 5195456.0, 1572991.0, 5197831.0)


@pytest.fixture(scope="module")
def transformer() -> pyproj.Transformer:
    return crs.vertical_transformer()


@pytest.fixture(scope="module")
def anchor(transformer: pyproj.Transformer) -> crs.Anchor:
    return crs.anchor_from_aoi(AOI, transformer)


def test_nzvd2016_code_is_7839() -> None:
    assert "NZVD2016" in pyproj.CRS.from_epsg(7839).name
    # The design's EPSG:7893 is not a vertical CRS at all (plan C1).
    with pytest.raises(pyproj.exceptions.CRSError):
        pyproj.CRS.from_epsg(7893)
    compound = pyproj.CRS(crs.PROCESSING_CRS)
    assert len(compound.sub_crs_list) == 2
    assert compound.sub_crs_list[0].to_epsg() == 2193
    assert compound.sub_crs_list[1].to_epsg() == 7839


def test_geoid_guard_passes() -> None:
    sep = crs.assert_geoid_available()
    assert crs.GEOID_SEPARATION_RANGE[0] <= sep <= crs.GEOID_SEPARATION_RANGE[1]


def test_transformer_uses_grid(transformer: pyproj.Transformer) -> None:
    assert crs.GEOID_GRID in transformer.definition
    assert "vgridshift" in transformer.definition


def test_anchor_separation_in_range(anchor: crs.Anchor) -> None:
    """Plan M1: anchor h - H in [11.9, 12.5]."""
    assert anchor.H == 0.0
    assert 11.9 <= anchor.h - anchor.H <= 12.5
    x0, y0, x1, y1 = AOI_BBOX
    assert x0 < anchor.x < x1 and y0 < anchor.y < y1
    # Kaiapoi, southern hemisphere, east of 172 E
    assert -43.40 < anchor.lat < -43.37 and 172.63 < anchor.lon < 172.67


def _run_guard_subprocess(
    env_extra: dict[str, str], tmp_path: Path
) -> subprocess.CompletedProcess[str]:
    env = {**os.environ, **env_extra}
    env["PROJ_USER_WRITABLE_DIRECTORY"] = str(tmp_path / "user")
    code = (
        "from three_dgeo_tiles import crs\n"
        "try:\n"
        "    crs.assert_geoid_available()\n"
        "except crs.GeoidGridError as e:\n"
        "    print('GUARD:', e); raise SystemExit(3)\n"
    )
    return subprocess.run(
        [sys.executable, "-c", code], env=env, capture_output=True, text=True, check=False
    )


def test_guard_fails_without_grid(tmp_path: Path) -> None:
    empty = tmp_path / "nogrid"
    empty.mkdir()
    proc = _run_guard_subprocess(
        {"THREEDGEO_PROJ_DIR": str(empty), "PROJ_NETWORK": "OFF"}, tmp_path
    )
    assert proc.returncode == 3, proc.stdout + proc.stderr
    assert crs.GEOID_GRID in proc.stdout


def test_guard_fails_with_network_enabled(tmp_path: Path) -> None:
    proc = _run_guard_subprocess({"PROJ_NETWORK": "ON"}, tmp_path)
    assert proc.returncode == 3, proc.stdout + proc.stderr
    assert "network" in proc.stdout


def test_root_transform_column_major(anchor: crs.Anchor) -> None:
    m = np.array(crs.enu_to_ecef_matrix(anchor)).reshape(4, 4).T  # to row-major
    assert m.shape == (4, 4)
    np.testing.assert_allclose(m[3], [0, 0, 0, 1])
    r = m[:3, :3]
    np.testing.assert_allclose(r.T @ r, np.eye(3), atol=1e-12)
    assert np.linalg.det(r) == pytest.approx(1.0)
    np.testing.assert_allclose(m[:3, 3], anchor.ecef)
    # ENU (0, 0, 100) maps to 100 m straight up the ellipsoid normal.
    up = m @ np.array([0, 0, 100.0, 1])
    lon, lat, h = crs.ecef_to_geodetic(up[:3])
    assert h - anchor.h == pytest.approx(100.0, abs=1e-6)
    assert lon == pytest.approx(anchor.lon, abs=1e-9) and lat == pytest.approx(anchor.lat, abs=1e-9)


def test_enu_round_trip_under_1mm(anchor: crs.Anchor, transformer: pyproj.Transformer) -> None:
    rng = np.random.default_rng(7839)
    x0, y0, x1, y1 = AOI_BBOX
    pts = np.column_stack(
        [rng.uniform(x0, x1, 200), rng.uniform(y0, y1, 200), rng.uniform(-5, 60, 200)]
    )
    enu = crs.nztm_to_enu(pts, anchor, transformer)
    assert np.abs(enu).max() < 3000  # float32 is sub-mm at this range (plan §5.1)
    # Through the float32 glTF encoding and back.
    enu32 = crs.gltf_to_enu(crs.enu_to_gltf(enu))
    assert np.abs(enu32 - enu).max() < 1e-3
    lon, lat, h = crs.ecef_to_geodetic(crs.enu_to_ecef(enu32, anchor)).T
    x, y, H = transformer.transform(lon, lat, h, direction="INVERSE", errcheck=True)
    err = np.column_stack([x, y, H]) - pts
    assert np.abs(err).max() < 1e-3, np.abs(err).max(axis=0)


def test_nztm_axes_are_not_enu(anchor: crs.Anchor, transformer: pyproj.Transformer) -> None:
    """Grid convergence: 1 km NZTM north is not exactly 1 km ENU north (plan §5.1)."""
    p = np.array([[anchor.x, anchor.y + 1000.0, 0.0]])
    e, n, _u = crs.nztm_to_enu(p, anchor, transformer)[0]
    assert abs(e) > 1.0  # several metres of convergence near 172.65 E with CM 173 E
    assert n == pytest.approx(1000.0, abs=1.0)


# --- axis swap and winding -------------------------------------------------

BOX_V = np.array(
    [(0, 0, 0), (10, 0, 0), (10, 6, 0), (0, 6, 0), (0, 0, 4), (10, 0, 4), (10, 6, 4), (0, 6, 4)],
    dtype=float,
)
# CCW when viewed from outside, in right-handed ENU (z-up).
BOX_F = np.array(
    [
        (0, 2, 1), (0, 3, 2),  # bottom (normal -U)
        (4, 5, 6), (4, 6, 7),  # top (+U)
        (0, 1, 5), (0, 5, 4),  # south (-N)
        (1, 2, 6), (1, 6, 5),  # east (+E)
        (2, 3, 7), (2, 7, 6),  # north (+N)
        (3, 0, 4), (3, 4, 7),  # west (-E)
    ]
)  # fmt: skip


def _normals(v: np.ndarray, f: np.ndarray) -> np.ndarray:
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    n = np.cross(b - a, c - a)
    return n / np.linalg.norm(n, axis=1, keepdims=True)


def test_box_winding_outward_in_enu() -> None:
    n = _normals(BOX_V, BOX_F)
    centroids = BOX_V[BOX_F].mean(axis=1) - BOX_V.mean(axis=0)
    assert np.all(np.einsum("ij,ij->i", n, centroids) > 0)


def test_axis_swap_keeps_outward_ccw_and_y_up() -> None:
    g = crs.enu_to_gltf(BOX_V).astype(float)
    # (E, N, U) -> (E, U, -N)
    np.testing.assert_allclose(g[6], [10, 4, -6])
    n = _normals(g, BOX_F)
    centroids = g[BOX_F].mean(axis=1) - g.mean(axis=0)
    assert np.all(np.einsum("ij,ij->i", n, centroids) > 0), "axis swap flipped the winding"
    np.testing.assert_allclose(n[2], [0, 1, 0], atol=1e-7)  # roof faces glTF +Y
    np.testing.assert_allclose(n[4], [0, 0, 1], atol=1e-7)  # south wall faces glTF +Z
    np.testing.assert_allclose(n[6], [1, 0, 0], atol=1e-7)  # east wall faces glTF +X
    np.testing.assert_allclose(crs.gltf_to_enu(g), BOX_V)
