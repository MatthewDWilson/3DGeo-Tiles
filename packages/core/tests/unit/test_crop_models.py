# SPDX-License-Identifier: AGPL-3.0-or-later
"""Row crops: one plant fills its length of row, stays light, and stands bare in winter."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import crop_models as crops

#: Height as built (m).
HEIGHT_M = {"grape_vine": 2.1, "hop": 6.1, "kiwifruit": 2.3}
MAX_TRIANGLES = {"grape_vine": 400, "hop": 400, "kiwifruit": 700}


@pytest.mark.parametrize("name", sorted(crops.MODELS))
def test_a_plant_fills_its_length_of_row(name: str) -> None:
    model = crops.MODELS[name]()
    along, apart = crops.SPACING_M[name]
    leaves = np.concatenate([p.positions for p in model.parts if p.name.startswith("leaves")])
    size = np.ptp(leaves, axis=0) * HEIGHT_M[name] / 10.0
    assert size[0] > 0.7 * along  # no gap in the row
    assert size[0] < along + 0.9  # and it doesn't run through its neighbour
    assert size[2] < apart + 0.7


@pytest.mark.parametrize("name", sorted(crops.MODELS))
def test_a_plant_is_light_and_well_formed(name: str) -> None:
    model = crops.MODELS[name]()
    assert sum(len(p.indices) for p in model.parts) // 3 <= MAX_TRIANGLES[name]
    for p in model.parts:
        assert p.name in crops.MATERIALS
        assert crops.MATERIALS[p.name]["texture"] in crops.TEXTURES
        assert np.allclose(np.linalg.norm(p.normals, axis=1), 1.0, atol=1e-3)
        assert int(p.indices.max()) < len(p.positions)


@pytest.mark.parametrize("name", sorted(crops.MODELS))
def test_winter_leaves_the_wood(name: str) -> None:
    bare = [p for p in crops.MODELS[name]().parts if not p.name.startswith("leaves")]
    top = max(float(p.positions[:, 1].max()) for p in bare)
    # hops are cut to the ground at harvest; the two others keep their frame
    assert top < 0.5 if name == "hop" else top > 7.0


@pytest.mark.parametrize("name", sorted(crops.MODELS))
def test_the_same_model_every_time(name: str) -> None:
    a, b = crops.MODELS[name](), crops.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.positions.tobytes() == q.positions.tobytes()
        assert p.uvs.tobytes() == q.uvs.tobytes()
