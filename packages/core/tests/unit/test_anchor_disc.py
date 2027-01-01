"""The anchor check reads the vertical chain over a disc (ADR 0160): one steep spot under
the anchor must not fail it, and a datum error must."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import rasterio
from rasterio.transform import from_origin

from three_dgeo_tiles.terrain.mesh import Mesh, MeshSampler
from three_dgeo_tiles.terrain.stage import disc_offset

X0, Y1, N = 1000.0, 2000.0, 80  # a 80 m square of 1 m pixels


def _dem(tmp_path: Path, z: np.ndarray) -> Path:
    path = tmp_path / "dem.tif"
    with rasterio.open(
        path, "w", driver="GTiff", width=N, height=N, count=1, dtype="float32",
        transform=from_origin(X0, Y1, 1.0, 1.0), nodata=-9999.0,
    ) as ds:  # fmt: skip
        ds.write(z.astype(np.float32), 1)
    return path


def _plane(offset: float) -> MeshSampler:
    """A mesh of the plane z = 50 + 0.1 x' (x' metres from the west edge), plus ``offset``."""
    xs, ys = np.array([X0, X0 + N, X0 + N, X0]), np.array([Y1, Y1, Y1 - N, Y1 - N])
    z = 50.0 + 0.1 * (xs - X0) + offset
    return MeshSampler(Mesh(np.column_stack([xs, ys, z]), np.array([[0, 1, 2], [0, 2, 3]])))


def _plane_dem() -> np.ndarray:
    cols = np.arange(N) + 0.5
    return np.tile(50.0 + 0.1 * cols, (N, 1))


def test_one_steep_spot_under_the_anchor_does_not_move_the_median(tmp_path: Path) -> None:
    z = _plane_dem()
    z[38:42, 38:42] += 3.0  # a wall or steps the mesh smooths over, right at the anchor
    got = disc_offset(_plane(0.0), _dem(tmp_path, z), X0 + 40, Y1 - 40)
    assert got["disc_points"] > 1000
    assert abs(got["disc_median_m"]) < 0.01


def test_a_datum_error_moves_it(tmp_path: Path) -> None:
    got = disc_offset(_plane(0.3), _dem(tmp_path, _plane_dem()), X0 + 40, Y1 - 40)
    assert abs(got["disc_median_m"] - 0.3) < 0.01


def test_no_dem_in_the_disc(tmp_path: Path) -> None:
    z = np.full((N, N), -9999.0)
    got = disc_offset(_plane(0.0), _dem(tmp_path, z), X0 + 40, Y1 - 40)
    assert got["disc_points"] == 0 and "disc_median_m" not in got
