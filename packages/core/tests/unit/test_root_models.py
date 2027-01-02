# SPDX-License-Identifier: AGPL-3.0-or-later
"""Group B generated trees (aerial and stilt roots): banyan and mangrove are
deterministic, within their size's triangle budget, built from library materials, and
have roots that reach the ground well beyond the trunk."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import root_models as rm

SIZES = {"banyan": "large", "mangrove": "medium"}


def _points(m: inst.Model, prefix: str) -> np.ndarray:
    return np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])


def test_models_listed() -> None:
    assert set(rm.MODELS) == set(SIZES)
    for name, make in rm.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = rm.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    names = {q.name for q in m.parts}
    assert names == {"bark", "leaves_broadleaf"}
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_deterministic(name: str) -> None:
    a, b = rm.MODELS[name](), rm.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = rm.banyan(seed=5) if name == "banyan" else rm.mangrove(seed=5)
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)


def _ground_spread(m: inst.Model) -> tuple[float, int]:
    """Largest radius of bark near the ground, and how many bark vertices are there."""
    p = _points(m, "bark")
    low = p[p[:, 1] < 0.02 * inst.REF_HEIGHT_M]
    return float(np.hypot(low[:, 0], low[:, 2]).max()), len(low)


def test_banyan_wide_dome_on_prop_roots() -> None:
    m = rm.banyan()
    leaves = _points(m, "leaves")
    width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
    assert width > 2.4 * np.ptp(leaves[:, 1])  # crown much wider than deep
    assert width > 2.0 * inst.REF_HEIGHT_M  # and than the tree is tall
    assert leaves[:, 1].min() > 0.35 * inst.REF_HEIGHT_M  # roots show under the crown
    spread, n = _ground_spread(m)
    assert spread > 0.6 * m.crown_radius_m  # prop roots land far out under the limbs
    # many separate roots on the ground: bark vertices at the foot in many directions
    p = _points(m, "bark")
    low = p[p[:, 1] < 0.02 * inst.REF_HEIGHT_M]
    far = low[np.hypot(low[:, 0], low[:, 2]) > 2.0]
    sectors = np.unique(np.floor((np.arctan2(far[:, 2], far[:, 0]) + np.pi) / (np.pi / 8)))
    assert len(sectors) >= 12 and n > 300


def test_mangrove_stands_on_a_cage_of_stilt_roots() -> None:
    m = rm.mangrove()
    leaves = _points(m, "leaves")
    width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
    assert 0.6 < width / inst.REF_HEIGHT_M < 1.2  # roughly as wide as tall
    spread, _ = _ground_spread(m)
    p = _points(m, "bark")
    foot = p[(p[:, 1] < 0.02 * inst.REF_HEIGHT_M) & (np.hypot(p[:, 0], p[:, 2]) < 0.6)]
    trunk_r = float(np.hypot(foot[:, 0], foot[:, 2]).max())
    assert spread > 8 * trunk_r  # the roots land far beyond the trunk
    # the roots arch: bark between the trunk and the landing points, well above ground
    ring = p[(np.hypot(p[:, 0], p[:, 2]) > 1.0) & (np.hypot(p[:, 0], p[:, 2]) < 2.5)]
    assert ring[:, 1].max() > 0.15 * inst.REF_HEIGHT_M
