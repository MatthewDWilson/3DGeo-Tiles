# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mid-range twins that a model's own module draws (``MID_TWINS``; the owner, hub #65,
30 December 2026: "please fix the organ pipe cactus")."""

from __future__ import annotations

import hashlib

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation.desert_models import Builder

OWN = sorted(inst._own_twins())


def _digest(m: inst.Model) -> str:
    h = hashlib.sha256()
    for q in m.parts:
        h.update(q.name.encode())
        for a in (q.positions, q.normals, q.uvs, q.indices):
            h.update(a.tobytes())
    return h.hexdigest()


def _tree(m: inst.Model) -> np.ndarray:
    """The points of stems and leaves, without flowers and fruit."""
    return np.concatenate(
        [q.positions for q in m.parts if not q.name.startswith(inst.SEASONAL_PREFIXES)]
    )


def test_every_other_twin_is_as_it_was(monkeypatch: pytest.MonkeyPatch) -> None:
    """Byte for byte what the general rule alone draws, for every generated model without a
    twin of its own (compared in one run: the last digits can differ between processors)."""
    models = {n: make() for n, make in inst.GENERATED_MODELS.items() if n not in OWN}
    with_hook = {n: _digest(inst.mid_model(m)) for n, m in models.items()}
    monkeypatch.setattr(inst, "_own_twins", dict)
    assert len(models) > 100
    assert with_hook == {n: _digest(inst.mid_model(m)) for n, m in models.items()}


@pytest.mark.parametrize("name", OWN)
def test_own_twins_stand_where_the_model_stands(name: str) -> None:
    """The same foot and the same full height, so nothing jumps at the switch; about the same
    width; opaque, cheap, and the same each time."""
    m = inst.GENERATED_MODELS[name]()
    twin, again = inst.mid_model(m), inst.mid_model(m)
    a, b = _tree(m), _tree(twin)
    assert b[:, 1].min() == pytest.approx(a[:, 1].min(), abs=1e-3)
    assert b[:, 1].max() == pytest.approx(a[:, 1].max(), abs=1e-3)
    wide = [float(np.percentile(np.hypot(p[:, 0], p[:, 2]), 95)) for p in (a, b)]
    assert wide[1] == pytest.approx(wide[0], rel=0.25)
    assert 60 <= twin.triangles <= 500 < inst.TRIANGLE_BUDGETS["mid"]
    assert twin.name == name + inst.MID_SUFFIX and _digest(twin) == _digest(again)
    assert all(not inst.MATERIALS[q.name]["alpha"] for q in twin.parts)


def test_the_organ_pipe_cactus_is_columns_and_not_a_ball() -> None:
    """From the side, most of the box around its upper half is open; the general rule's crown
    fills most of it."""
    m = inst.GENERATED_MODELS["organ_pipe_cactus"]()
    (part,) = inst.mid_model(m).parts
    p = part.positions.astype(float)
    a, b, c = (p[part.indices.reshape(-1, 3)[:, k]] for k in range(3))
    volume = abs(float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum())) / 6
    size = p.max(axis=0) - p.min(axis=0)
    assert volume < 0.15 * float(size.prod()), "a ball fills half of its box"


def test_own_twins_name_models_of_their_module() -> None:
    assert OWN == ["cholla", "organ_pipe_cactus", "yucca_soaptree"]
    assert set(OWN) <= set(inst.GENERATED_MODELS)


def test_a_flat_twin_is_refused(monkeypatch: pytest.MonkeyPatch) -> None:
    def flat() -> Builder:
        b = Builder()
        square = np.array([[0.0, 0.0, 0.0], [1.0, 0.0, 0.0], [1.0, 0.0, 1.0], [0.0, 0.0, 1.0]])
        up = np.tile([0.0, 1.0, 0.0], (4, 1))
        b.add("leaves_mid", square, up, square[:, [0, 2]], np.array([[0, 1, 2], [0, 2, 3]]))
        return b

    monkeypatch.setattr(inst, "_own_twins", lambda: {"organ_pipe_cactus": flat})
    with pytest.raises(ValueError, match="no height"):
        inst.mid_model(inst.GENERATED_MODELS["organ_pipe_cactus"]())


def test_lifts_are_for_own_twins_only() -> None:
    lifts = inst._own_lifts()
    assert set(lifts) <= set(OWN)
    assert all(0.0 <= v <= inst.MID_NORMAL_LIFT for v in lifts.values())
