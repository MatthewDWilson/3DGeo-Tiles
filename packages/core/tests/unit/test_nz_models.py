# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated New Zealand trees: the pōhutukawa is deterministic, within its size's
triangle budget, built from library materials, and has the species' form: a dome wider
than tall on several outward-leaning trunks, with hanging aerial roots and the foliage
on the outside of the crown."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import nz_models as nz

SIZES = {"pohutukawa_dome": "large"}


def _points(m: inst.Model, prefix: str) -> np.ndarray:
    return np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])


def test_models_listed() -> None:
    assert set(nz.MODELS) == set(SIZES)
    for name, make in nz.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = nz.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert {q.name for q in m.parts} == {"bark", "leaves_broadleaf"}
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


def test_deterministic() -> None:
    a, b = nz.pohutukawa(), nz.pohutukawa()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = nz.pohutukawa(seed=5)
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)


def test_pohutukawa_broad_dome_on_several_trunks() -> None:
    m, facts = nz._pohutukawa(105)
    leaves = _points(m, "leaves")
    width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
    assert width > 1.5 * inst.REF_HEIGHT_M  # much wider than tall
    # the crown's top is a dome: highest in the middle, falling towards the edge
    r = np.hypot(leaves[:, 0], leaves[:, 2])
    inner = leaves[r < 0.2 * width / 2, 1].max()
    outer = leaves[(r > 0.7 * width / 2) & (r < 0.8 * width / 2), 1].max()
    assert inner > outer + 0.1 * inst.REF_HEIGHT_M
    # foliage is a shell: little of it in the lower middle, where the trunks show
    core = leaves[(r < 0.25 * width / 2) & (leaves[:, 1] < 0.45 * inst.REF_HEIGHT_M)]
    assert len(core) < 0.01 * len(leaves)
    # several trunks part near the ground: bark at 1.5 m (scaled) in separate directions
    assert 2 <= facts["trunks"] <= 10
    bark = _points(m, "bark")
    s = inst.REF_HEIGHT_M / facts["top"]
    band = bark[np.abs(bark[:, 1] - 2.0 * s) < 0.15 * s]
    band = band[np.hypot(band[:, 0], band[:, 2]) > 0.9 * s]
    sectors = np.unique(np.floor((np.arctan2(band[:, 2], band[:, 0]) + np.pi) / (np.pi / 6)))
    assert len(sectors) >= 3


def test_pohutukawa_aerial_roots_hang_free() -> None:
    """Thin bark tubes hanging straight down below the limbs, ending in the air."""
    m, facts = nz._pohutukawa(105)
    s = inst.REF_HEIGHT_M / facts["top"]
    bark = next(q for q in m.parts if q.name == "bark")
    # triangles of thin, vertical tubes: narrow across, long top to bottom
    tri = bark.positions[bark.indices.reshape(-1, 3)]
    across = np.maximum(np.ptp(tri[:, :, 0], axis=1), np.ptp(tri[:, :, 2], axis=1))
    hanging = tri[(across < 0.3 * s) & (np.ptp(tri[:, :, 1], axis=1) > 0.3 * s)]
    assert len(hanging) > 200
    assert hanging[:, :, 1].min() > 0.2 * s  # they end above the ground


def test_pohutukawa_habits_follow_the_sources() -> None:
    """The M12 agent's source check (25 Dec 2026): mostly several trunks, some single;
    the crown's edge low (branches arching over the ground), a limb resting on it in about
    one tree in three; aerial roots from none to full beards."""
    facts = [nz._pohutukawa(s)[1] for s in range(60)]
    single = sum(f["habit"] < 0.15 for f in facts) / len(facts)
    many = sum(f["habit"] >= 0.75 for f in facts) / len(facts)
    assert 0.03 < single < 0.3 and 0.1 < many < 0.4
    assert all(2 <= f["trunks"] <= 10 for f in facts)
    assert 0.15 < sum(f["grounded"] for f in facts) / len(facts) < 0.5
    assert all(f["low"] <= 2.5 for f in facts)
    m, f = nz._pohutukawa(105)
    assert f["grounded"] == 1.0
    bark = _points(m, "bark")
    s = inst.REF_HEIGHT_M / f["top"]
    far = bark[np.hypot(bark[:, 0], bark[:, 2]) > 9.0 * s]
    assert far[:, 1].min() < 0.1 * s  # the resting limb reaches the ground far out
    for sd in range(20):  # every variant stays within budget
        assert inst.budget_status(nz._pohutukawa(sd)[0].triangles, "large") == "ok"
