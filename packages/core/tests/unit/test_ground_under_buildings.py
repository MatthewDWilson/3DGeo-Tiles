# SPDX-License-Identifier: AGPL-3.0-or-later
"""Modelled ground under large buildings (#321, register row 59), on made-up rasters."""

from __future__ import annotations

from pathlib import Path

import numpy as np
import pytest
import shapely

rasterio = pytest.importorskip("rasterio")
from rasterio.transform import from_origin  # noqa: E402

from three_dgeo_tiles.prepare import ground  # noqa: E402

N = 200  # 200 x 200 cells of 1 m


def _write(path: Path, a: np.ndarray, dtype: str = "float32", nodata: float | None = -9999) -> Path:
    prof = {"driver": "GTiff", "height": N, "width": N, "count": 1, "dtype": dtype,
            "transform": from_origin(0, N, 1, 1), "nodata": nodata}  # fmt: skip
    with rasterio.open(path, "w", **prof) as w:
        w.write(a.astype(dtype), 1)
    return path


def _read(path: Path) -> np.ndarray:
    with rasterio.open(path) as r:
        return r.read(1).astype(np.float64)


def _slope() -> np.ndarray:
    y, x = np.mgrid[0:N, 0:N]
    return 10.0 + 0.02 * x + 0.01 * y  # a gentle tilt, in m


def _mound(z: np.ndarray, box: tuple[int, int, int, int], h: float) -> np.ndarray:
    """Raise the cells of ``box`` (x0, y0, x1, y1 in map metres; y up) by ``h``."""
    x0, y0, x1, y1 = box
    out = z.copy()
    out[N - y1 : N - y0, x0:x1] += h
    return out


BIG = (60, 60, 120, 110)  # 60 x 50 m = 3,000 m²
SMALL = (150, 150, 170, 170)  # 400 m²


def test_a_mound_under_a_large_outline_is_flattened(tmp_path: Path) -> None:
    base = _slope()
    z = _mound(_mound(base, BIG, 10.0), SMALL, 3.0)
    dem = _write(tmp_path / "dem.tif", z)
    stats = ground.flatten_under(
        dem, tmp_path / "out.tif", [shapely.box(*BIG), shapely.box(*SMALL)]
    )
    out = _read(tmp_path / "out.tif")
    inside = out[N - 105 : N - 65, 65:115]
    assert np.abs(inside - base[N - 105 : N - 65, 65:115]).max() < 0.5
    assert stats["outlines"] == 1 and stats["lowered_max_m"] > 9
    # the small outline keeps its mound, and nothing outside the outlines moves
    assert np.allclose(out[N - 168 : N - 152, 152:168], z[N - 168 : N - 152, 152:168])
    assert np.allclose(out[:40, :40], z[:40, :40])


def test_ground_is_never_raised(tmp_path: Path) -> None:
    base = _slope()
    z = _mound(base, BIG, -4.0)  # a hollow, not a mound
    dem = _write(tmp_path / "dem.tif", z)
    ground.flatten_under(dem, tmp_path / "out.tif", [shapely.box(*BIG)])
    assert np.allclose(_read(tmp_path / "out.tif"), z)


def test_an_outline_on_observed_ground_is_left_alone(tmp_path: Path) -> None:
    z = _mound(_slope(), BIG, 10.0)
    dem = _write(tmp_path / "dem.tif", z)
    mask = _write(tmp_path / "obs.tif", np.ones((N, N)), dtype="uint8", nodata=None)
    stats = ground.flatten_under(dem, tmp_path / "out.tif", [shapely.box(*BIG)], mask)
    assert stats["outlines"] == 0 and stats["skipped_observed"] == 1
    assert np.allclose(_read(tmp_path / "out.tif"), z)


def test_the_same_inputs_give_the_same_bytes(tmp_path: Path) -> None:
    z = _mound(_slope(), BIG, 10.0)
    dem = _write(tmp_path / "dem.tif", z)
    outlines = [shapely.box(*BIG), shapely.box(*SMALL)]
    ground.flatten_under(dem, tmp_path / "a.tif", outlines)
    ground.flatten_under(dem, tmp_path / "b.tif", list(reversed(outlines)))
    assert (tmp_path / "a.tif").read_bytes() == (tmp_path / "b.tif").read_bytes()
