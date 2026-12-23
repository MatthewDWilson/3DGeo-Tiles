# SPDX-License-Identifier: AGPL-3.0-or-later
"""TerrainSampler keeps a bounded cache of leaf meshes (ADR 0080's water memory)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles import surfaces


class _Plane:
    """A stand-in mesh sampler: a plane whose height names its cell."""

    def __init__(self, mesh: Any) -> None:
        self.z = float(mesh)

    def __call__(self, x: np.ndarray, y: np.ndarray) -> np.ndarray:
        return self.z + 0.001 * np.asarray(x) + 0.002 * np.asarray(y)


@pytest.fixture
def fake_meshes(monkeypatch: pytest.MonkeyPatch) -> dict[str, str]:
    monkeypatch.setattr(surfaces, "load_cell_mesh", lambda p: p.name.split(".")[0])
    monkeypatch.setattr(surfaces, "MeshSampler", _Plane)
    return {f"{i}_{j}": f"/m/{i * 10 + j}.npz" for i in range(6) for j in range(6)}


def test_bounded_cache_gives_the_same_heights(fake_meshes: dict[str, str]) -> None:
    rng = np.random.default_rng(1)
    x, y = rng.uniform(0, 600, 5000), rng.uniform(0, 600, 5000)
    whole = surfaces.TerrainSampler(fake_meshes, 100.0, max_cached=10_000)
    small = surfaces.TerrainSampler(fake_meshes, 100.0, max_cached=2)
    for k in range(0, 5000, 250):  # many calls, as a stage makes per feature
        a = whole(x[k : k + 250], y[k : k + 250])
        b = small(x[k : k + 250], y[k : k + 250])
        assert np.array_equal(a, b)
    assert len(small._cache) == 2 and len(whole._cache) == 36
    assert small.loads > whole.loads == 36


def test_recently_used_meshes_stay_loaded(fake_meshes: dict[str, str]) -> None:
    t = surfaces.TerrainSampler(fake_meshes, 100.0, max_cached=2)
    for xy in ((50, 50), (150, 50), (50, 50), (250, 50), (50, 50)):
        t(np.array([xy[0]]), np.array([xy[1]]))
    # 0_0 was used last but one each time, so it was never evicted: 3 loads, not 5
    assert t.loads == 3
    assert np.isnan(t(np.array([900.0]), np.array([50.0]))[0])  # no mesh there
