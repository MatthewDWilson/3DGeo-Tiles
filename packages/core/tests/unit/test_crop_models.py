# SPDX-License-Identifier: AGPL-3.0-or-later
"""Row crops: one plant fills its length of row, stays light, and stands bare in winter."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import crop_models as crops

#: Height as built (m).
HEIGHT_M = {"grape_vine": 2.1, "hop": 6.1, "kiwifruit": 2.3}
MAX_TRIANGLES = {"grape_vine": 400, "hop": 400, "kiwifruit": 700}
MAX_LOW_TRIANGLES = {"grape_vine": 110, "hop": 110, "kiwifruit": 180}
ALL = sorted(crops.MODELS)
CROP = ("fruit_", "flower_")


@pytest.mark.parametrize("name", ALL)
def test_a_plant_fills_its_length_of_row(name: str) -> None:
    model = crops.MODELS[name]()
    plant = name.removesuffix("_low")
    along, apart = crops.SPACING_M[plant]
    leaves = np.concatenate([p.positions for p in model.parts if p.name.startswith("leaves")])
    size = np.ptp(leaves, axis=0) * HEIGHT_M[plant] / 10.0
    assert size[0] > 0.7 * along  # no gap in the row
    assert size[0] < along + 0.9  # and it doesn't run through its neighbour
    assert size[2] < apart + 0.7


@pytest.mark.parametrize("name", ALL)
def test_a_plant_is_light_and_well_formed(name: str) -> None:
    model = crops.MODELS[name]()
    plant = name.removesuffix("_low")
    most = (MAX_TRIANGLES if name == plant else MAX_LOW_TRIANGLES)[plant]
    crop = sum(len(p.indices) // 3 for p in model.parts if p.name.startswith(CROP))
    assert model.triangles - crop <= most  # all year
    assert crop <= (100 if plant != name else 400)  # only in its season
    for p in model.parts:
        assert p.name in crops.MATERIALS
        assert crops.MATERIALS[p.name]["texture"] in crops.TEXTURES
        assert np.allclose(np.linalg.norm(p.normals, axis=1), 1.0, atol=1e-3)
        assert int(p.indices.max()) < len(p.positions)


@pytest.mark.parametrize("name", ALL)
def test_winter_leaves_the_wood(name: str) -> None:
    bare = [p for p in crops.MODELS[name]().parts if p.name.startswith("stems")]
    top = max(float(p.positions[:, 1].max()) for p in bare)
    # hops are cut to the ground at harvest; the two others keep their frame
    assert top < 0.5 if name.startswith("hop") else top > 7.0


@pytest.mark.parametrize("name", ALL)
def test_the_same_model_every_time(name: str) -> None:
    a, b = crops.MODELS[name](), crops.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.positions.tobytes() == q.positions.tobytes()
        assert p.uvs.tobytes() == q.uvs.tobytes()


@pytest.mark.parametrize("name", sorted(crops.SPACING_M))
def test_the_low_version_keeps_the_shape(name: str) -> None:
    full, low = crops.MODELS[name](), crops.MODELS[f"{name}_low"]()
    assert low.name == f"{name}_low"
    assert low.triangles < 0.45 * full.triangles
    a, b = (np.ptp(np.concatenate([p.positions for p in m.parts]), axis=0) for m in (full, low))
    k = HEIGHT_M[name] / 10.0
    assert np.all(np.abs(a - b) * k < 0.65)  # within a shoot's length every way
    assert {p.name for p in full.parts} == {p.name for p in low.parts}


@pytest.mark.parametrize("name", ALL)
def test_the_crop_hangs_where_it_grows(name: str) -> None:
    plant = name.removesuffix("_low")
    (crop,) = [p for p in crops.MODELS[name]().parts if p.name.startswith(CROP)]
    y = crop.positions[:, 1] * HEIGHT_M[plant] / 10.0
    lowest, highest = {
        "grape_vine": (0.6, 1.1),  # about the fruiting wire
        "hop": (1.2, 6.0),  # the feet carry none
        "kiwifruit": (1.45, 1.85),  # under the roof, above a picker's head
    }[plant]
    assert lowest < y.min() < y.max() < highest
