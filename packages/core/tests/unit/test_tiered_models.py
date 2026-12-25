# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tiered (whorled) tree forms, group A: Norfolk Island pine and tropical almond. Within
budget, built from the library's materials, deterministic, and with visible tiers."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import tiered_models as tm
from three_dgeo_tiles.vegetation.instancing import Model

#: The suggested catalogue size of each model (the library lead registers them).
SIZES = {"norfolk_pine": "large", "terminalia": "medium"}


@pytest.fixture(scope="module")
def models() -> dict[str, Model]:
    return {name: make() for name, make in tm.MODELS.items()}


def _leaf_y(m: Model) -> np.ndarray:
    return np.concatenate([q.positions[:, 1] for q in m.parts if q.name.startswith("leaves")])


def _gaps(y: np.ndarray, step: float) -> list[float]:
    """Widths (in model units) of the empty height bands between the lowest and the
    highest leaf vertex, at a resolution of ``step``."""
    edges = np.arange(float(y.min()), float(y.max()) + step, step)
    counts, _ = np.histogram(y, bins=edges)
    out, run = [], 0
    for c in counts:
        if c == 0:
            run += 1
        elif run:
            out.append(run * step)
            run = 0
    return out


def test_models_listed() -> None:
    assert set(tm.MODELS) == set(SIZES)
    for name, make in tm.MODELS.items():
        assert make().name == name


def test_models_are_deterministic() -> None:
    for make in tm.MODELS.values():
        a, b = make(), make()
        assert len(a.parts) == len(b.parts)
        for p, q in zip(a.parts, b.parts, strict=True):
            assert p.name == q.name
            for x, y in ((p.positions, q.positions), (p.normals, q.normals), (p.uvs, q.uvs),
                         (p.indices, q.indices)):  # fmt: skip
                assert np.array_equal(x, y)


def test_budget_materials_and_mesh(models: dict[str, Model]) -> None:
    for name, m in models.items():
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (name, m.triangles)
        names = {q.name for q in m.parts}
        assert names <= set(inst.MATERIALS), names
        assert any(n.startswith("leaves") for n in names)
        assert any(n.startswith("bark") for n in names)
        for q in m.parts:
            assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
            assert np.allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4), (name, q.name)
            assert len(q.indices) % 3 == 0 and int(q.indices.max()) < len(q.positions)
            assert len(q.uvs) == len(q.positions) == len(q.normals)


def test_bounds(models: dict[str, Model]) -> None:
    for name, m in models.items():
        lo, hi = m.bounds
        assert lo[1] == pytest.approx(0.0, abs=1e-4), name
        assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3), name
        # the trunk stands on the origin
        bark = np.concatenate([q.positions for q in m.parts if q.name.startswith("bark")])
        foot = bark[bark[:, 1] < 0.05]
        assert np.abs(foot[:, [0, 2]]).max() < 0.3, name
    pine = models["norfolk_pine"]
    lo, hi = pine.bounds
    width = max(hi[0] - lo[0], hi[2] - lo[2])
    assert hi[1] - lo[1] > 2.0 * width  # a narrow, tall cone
    assert _leaf_y(pine).min() > 1.5  # clear trunk below the lowest whorl
    ter = models["terminalia"]
    lo, hi = ter.bounds
    y = _leaf_y(ter)
    crown_h = float(y.max() - y.min())
    assert min(hi[0] - lo[0], hi[2] - lo[2]) > crown_h  # the crown is wider than tall
    assert min(hi[0] - lo[0], hi[2] - lo[2]) > 0.9 * (hi[1] - lo[1])


def test_tiers_are_separated(models: dict[str, Model]) -> None:
    """The leaves fall in horizontal layers: empty height bands between the tiers."""
    pine_gaps = _gaps(_leaf_y(models["norfolk_pine"]), 0.1)
    assert len(pine_gaps) >= 8, pine_gaps
    ter_gaps = [g for g in _gaps(_leaf_y(models["terminalia"]), 0.1) if g >= 0.3]
    assert 2 <= len(ter_gaps) <= 4, ter_gaps  # 3-5 tiers


def test_pine_tiers_shorten_upwards(models: dict[str, Model]) -> None:
    p = np.concatenate([q.positions for q in models["norfolk_pine"].parts])
    r = np.hypot(p[:, 0], p[:, 2])
    low = r[(p[:, 1] > 2.0) & (p[:, 1] < 4.0)].max()
    high = r[(p[:, 1] > 7.0) & (p[:, 1] < 9.0)].max()
    assert high < 0.7 * low
