# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tropical tree generators (group D): the coconut palm and the frangipani are
deterministic, within their catalogue size's triangle budget, built from the library's
materials, and have the forms that tell them apart (a leaning palm; leaves only at the
frangipani's branch tips)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import tropical_models as tm

SIZES = {"coconut_palm": "palm", "frangipani": "small"}


def _vertices(m: inst.Model, prefix: str) -> np.ndarray:
    return np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)]).astype(
        np.float64
    )


def test_models_table() -> None:
    assert set(tm.MODELS) == set(SIZES)
    for name, make in tm.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_mesh_is_sound_and_within_budget(name: str) -> None:
    m = tm.MODELS[name]()
    budget = inst.TRIANGLE_BUDGETS[SIZES[name]]
    assert m.triangles <= inst.BUDGET_WARN * budget, (name, m.triangles)
    lo, hi = m.bounds
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert max(-lo[0], -lo[2], hi[0], hi[2]) < inst.REF_HEIGHT_M  # sane spread
    assert any(q.name.startswith("leaves") for q in m.parts)
    assert any(q.name.startswith("bark") for q in m.parts)
    for q in m.parts:
        assert q.name in inst.MATERIALS, (name, q.name)
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert np.isfinite(q.uvs).all()
        assert len(q.positions) == len(q.normals) == len(q.uvs)
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_models_are_deterministic(name: str) -> None:
    a, b = tm.MODELS[name](), tm.MODELS[name]()
    assert a.source == b.source
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        for x, y in ((p.positions, q.positions), (p.normals, q.normals), (p.uvs, q.uvs),
                     (p.indices, q.indices)):  # fmt: skip
            assert x.tobytes() == y.tobytes()


def test_coconut_palm_leans() -> None:
    """The crown stands well off the trunk's base (a 15-25 degree lean), and the trunk
    is swollen at the foot."""
    m = tm.coconut_palm()
    fronds = _vertices(m, "leaves_frond")
    offset = float(np.hypot(*fronds[:, [0, 2]].mean(axis=0)))
    assert offset > 0.15 * inst.REF_HEIGHT_M
    trunk = next(q for q in m.parts if q.name == "bark_palm").positions.astype(np.float64)
    foot = trunk[trunk[:, 1] < 0.02 * inst.REF_HEIGHT_M]
    mid = trunk[np.abs(trunk[:, 1] - 0.4 * inst.REF_HEIGHT_M) < 0.3]
    r_foot = np.hypot(foot[:, 0], foot[:, 2]).max()
    r_mid = np.ptp(mid[:, 0]) / 2
    assert r_foot > 1.5 * r_mid
    assert {q.name for q in m.parts} == {"bark_palm", "bark_crownshaft", "leaves_frond"}


def test_coconut_differs_from_the_upright_feather_palm() -> None:
    from three_dgeo_tiles.vegetation.rosette_models import palm

    def lean(m: inst.Model) -> float:
        p = _vertices(m, "leaves")
        return float(np.hypot(*p[:, [0, 2]].mean(axis=0)))

    assert lean(tm.coconut_palm()) > 3 * lean(palm("feather"))


def test_frangipani_leaves_only_at_branch_tips() -> None:
    """Every leaf vertex lies within a leaf's length of a branch tip; none in the lower
    half of the crown (from where the limbs leave the trunk to the top) near the axis;
    the crown is about as wide as tall."""
    m, tips = tm._frangipani(92)
    leaves = _vertices(m, "leaves")
    assert 20 <= len(tips) <= 40
    d = np.linalg.norm(leaves[:, None, :] - tips[None, :, :], axis=2).min(axis=1)
    assert d.max() < 0.15 * inst.REF_HEIGHT_M  # the longest leaf, normalised
    y0, y1 = leaves[:, 1].min(), leaves[:, 1].max()
    assert y0 > 0.35 * inst.REF_HEIGHT_M  # a clear trunk and limbs below the leaves
    crown_r = float(np.percentile(np.hypot(leaves[:, 0], leaves[:, 2]), 95))
    bark = _vertices(m, "bark")
    # the crown's base: where the limbs leave the trunk
    base = bark[np.hypot(bark[:, 0], bark[:, 2]) > 0.15 * crown_r][:, 1].min()
    lower_inner = (leaves[:, 1] < (base + y1) / 2) & (
        np.hypot(leaves[:, 0], leaves[:, 2]) < 0.4 * crown_r
    )
    assert not lower_inner.any()
    assert 0.6 < 2 * crown_r / (y1 - 0.0) < 1.6
    assert {q.name for q in m.parts} == {"bark", "leaves_strap"}
    assert m.triangles == tm.frangipani().triangles
