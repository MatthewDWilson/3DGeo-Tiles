# SPDX-License-Identifier: AGPL-3.0-or-later
"""The first Amazon model batch (ADR 0096): lean enough for the canopy budget, built
from the library's materials, deterministic, and chosen only by species or state."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import amazon_models as am
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import taxa
from three_dgeo_tiles.vegetation.desert_models import Builder
from three_dgeo_tiles.vegetation.stage import TREE_MODELS


def _amazon_names() -> list[str]:
    return [
        *(f"canopy_filler_{v}" for v in range(am.FILLER_VARIANTS)),
        *(f"brazil_nut_{s}" for s in am.BRAZIL_NUT_STATES),
        "umbrella_emergent",
        *(f"{k}_palm" for k in am.AMAZON_PALMS),
        "cecropia",
        "snag",
        "stump",
    ]


def test_every_amazon_model_is_registered_and_species_or_state_only() -> None:
    """17 models from 8 forms; none is chosen by crown shape alone, so existing products
    keep their trees; all are evergreen (tropical moist forest)."""
    names = _amazon_names()
    assert len(names) == 17
    by_name = {m["name"]: m for m in TREE_MODELS}
    for n in names:
        assert n in inst.GENERATED_MODELS and n in by_name
        assert by_name[n]["by_shape"] is False and by_name[n]["evergreen"] is True
    index = taxa.model_index(TREE_MODELS)  # no species listed twice
    assert index["Bertholletia excelsa"] == "brazil_nut_alive"
    assert index["Euterpe precatoria"] == "euterpe_palm"
    assert index["Euterpe oleracea"] == "acai_palm"
    assert index["Cecropia"] == "cecropia"
    assert by_name["snag"]["state"] == "dead" and by_name["stump"]["state"] == "cut"


def test_triangle_budgets() -> None:
    """The budget check on hub #24: fillers under 600 triangles so a 128 m detail tile at
    100-120 crowns/ha stays far below 2 M; every other model under 3,000."""
    for n in _amazon_names():
        m = inst.GENERATED_MODELS[n]()
        limit = 600 if n.startswith("canopy_filler") else 3000
        assert m.triangles < limit, (n, m.triangles)
        assert abs(m.bounds[1][1] - inst.REF_HEIGHT_M) < 1e-3, n
        assert m.bounds[0][1] == pytest.approx(0.0, abs=1e-4), n
        for q in m.parts:
            assert q.name in inst.MATERIALS, (n, q.name)
            assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
            assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)


def test_models_are_deterministic() -> None:
    a, b = am.brazil_nut("dying"), am.brazil_nut("dying")
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name and np.array_equal(p.positions, q.positions)


def test_states_differ_in_foliage() -> None:
    """Dying keeps part of the crown, dead none."""
    leaves = {s: sum(len(p.indices) for p in am.brazil_nut(s).parts
                     if p.name.startswith("leaves")) for s in am.BRAZIL_NUT_STATES}  # fmt: skip
    assert leaves["alive"] > leaves["dying"] > leaves["dead"] == 0
    assert all(not p.name.startswith("leaves") for p in am.snag().parts + am.stump().parts)


def test_buttress_fins_face_like_the_trunk() -> None:
    """Bark is one-sided: every triangle must wind counter-clockwise seen from the side its
    normals face (glTF's front face), as the exported models do, or the lit outside is
    culled and the bark renders near black. (This test once pinned the opposite winding,
    which is what made the generated bark dark.)"""

    def agreement(b: Builder) -> float:
        p = b.parts["bark"]
        pos, nrm, idx = (np.concatenate(p[i]) for i in (0, 1, 3))
        t = idx.reshape(-1, 3)
        g = np.cross(pos[t[:, 1]] - pos[t[:, 0]], pos[t[:, 2]] - pos[t[:, 0]])
        return float(np.mean(np.einsum("ij,ij->i", g, nrm[t[:, 0]]) > 0))

    tube = Builder()
    tube.tube("bark", np.array([[0.0, 0, 0], [0, 1, 0], [0, 2, 0]]), 0.5, 8)
    fins = Builder()
    am._buttress(fins, np.zeros(3), 4.0, 4.0, 5, np.random.default_rng(0))
    assert agreement(tube) == agreement(fins) == 1.0


def test_unknown_variants_are_rejected() -> None:
    with pytest.raises(ValueError, match="variant"):
        am.canopy_filler(4)
    with pytest.raises(ValueError, match="state"):
        am.brazil_nut("burnt")
    with pytest.raises(ValueError, match="Amazon palm"):
        am.amazon_palm("coconut")
