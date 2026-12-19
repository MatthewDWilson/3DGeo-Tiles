# SPDX-License-Identifier: AGPL-3.0-or-later
"""Facades fitted to the walls (ADR 0078) on synthetic walls."""

from __future__ import annotations

import numpy as np
import pytest
import shapely
from PIL import Image

from three_dgeo_tiles import textures
from three_dgeo_tiles.buildings import walls as w


def _wall(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> np.ndarray:
    """Two triangles of a vertical rectangle from (x0, y0) to (x1, y1), z0 to z1."""
    a, b = (x0, y0), (x1, y1)
    q = np.array([[*a, z0], [*b, z0], [*b, z1], [*a, z1]], dtype=float)
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def _box(length: float, depth: float, height: float) -> np.ndarray:
    """The four walls of a box, counter-clockwise."""
    return np.concatenate(
        [
            _wall(0, 0, length, 0, 0, height),
            _wall(length, 0, length, depth, 0, height),
            _wall(length, depth, 0, depth, 0, height),
            _wall(0, depth, 0, 0, 0, height),
        ]
    )


def test_whole_bays_per_face_and_whole_storeys() -> None:
    # 10.3 m and 7.4 m walls with 3 m bays: 3 and 2 whole bays (not 3.43 and 2.47);
    # 6.4 m to the eaves with 3 m storeys: 2 whole storeys.
    uv, counts = w.fitted_wall_uv(_box(10.3, 7.4, 6.4), 0.0, 3.0, 3.0)
    assert counts["faces"] == 4
    u, v = uv[..., 0], uv[..., 1]
    for face, bays in ((slice(0, 2), 3), (slice(2, 4), 2), (slice(4, 6), 3), (slice(6, 8), 2)):
        assert u[face].min() == pytest.approx(0.0) and u[face].max() == pytest.approx(bays)
    assert v.min() == pytest.approx(-2.0) and v.max() == pytest.approx(0.0)


def test_one_bay_minimum_and_narrow_faces_are_plain() -> None:
    blank = (0.05, -0.12)
    tri = np.concatenate([_wall(0, 0, 2.0, 0, 0, 3), _wall(5, 0, 5.8, 0, 0, 3)])
    uv, counts = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0, blank=blank)
    assert uv[:2, :, 0].max() == pytest.approx(1.0)  # 2.0 m: one whole bay
    assert np.allclose(uv[2:], blank) and counts["plain_narrow"] == 2  # 0.8 m: plain


def test_party_walls_are_plain() -> None:
    blank = (0.05, -0.12)
    tri = _box(10, 8, 6)
    party = shapely.LineString([(10, 0), (10, 8)])  # the east wall is shared
    uv, counts = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0, party=party, blank=blank)
    assert np.allclose(uv[2:4], blank) and counts["plain_party"] == 2
    assert not np.allclose(uv[0:2], blank)


def test_party_lines() -> None:
    a = shapely.box(0, 0, 10, 8)
    b = shapely.box(10.2, 0, 20, 8)  # a terrace neighbour, 0.2 m away
    c = shapely.box(40, 0, 50, 8)  # detached
    lines = w.party_lines([a, b, c], 0.5)
    assert lines[0] is not None and lines[0].length == pytest.approx(8.0, abs=1.1)
    assert lines[2] is None


def test_floors_and_steep_faces_keep_metres() -> None:
    floor = np.array([[[0, 0, 0], [4, 0, 0], [4, 4, 0]]], dtype=float)
    uv, counts = w.fitted_wall_uv(floor, 0.0, 3.0, 3.0)
    assert counts["faces"] == 0
    assert np.allclose(uv[0, :, 1], 0.0)


def test_gables_continue_the_storey_scale() -> None:
    # Eaves at 6 m on the long wall (2 storeys of 3 m); the gable end rises to 9 m,
    # where the same scale gives 3 storeys at the ridge.
    gable = np.array([[[0, 0, 0], [0, 8, 0], [0, 4, 9]]], dtype=float)
    tri = np.concatenate([_wall(0, 0, 10, 0, 0, 6), gable])
    uv, _ = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0)
    assert uv[..., 1].min() == pytest.approx(-3.0)


@pytest.mark.parametrize(
    ("pattern", "window"), [("punched", 0.38), ("glazed", 0.55), ("cladding", 0.3), ("stands", 0.6)]
)
def test_blank_uv_is_plain_wall(pattern: str, window: float, tmp_path: object) -> None:
    """The blank coordinate samples the wall colour, not a window, rib or line."""
    import io

    img = np.asarray(
        Image.open(io.BytesIO(textures.facade(0, window=window, contrast=0.5, pattern=pattern)))
    ).astype(float)
    size = img.shape[0]
    u, v = w.blank_uv(pattern, window)
    row = int((-v % 1.0) * size)  # v_texture from the bottom
    px = img[size - 1 - row, int(u * size)].mean()
    assert px > 0.85 * 255, f"{pattern}: {px:.0f}"
