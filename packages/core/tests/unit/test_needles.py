# SPDX-License-Identifier: AGPL-3.0-or-later
"""Fine-needled foliage: strands, crossed clusters and crown normals."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import needles
from three_dgeo_tiles.vegetation.desert_models import Builder
from three_dgeo_tiles.vegetation.instancing import MODEL_LICENCE, Model, Part

SHOOT = np.array([[0.0, 2.0, 0.0], [0.5, 2.2, 0.0], [1.0, 2.3, 0.1]])


def _tris(b: Builder, mat: str) -> int:
    return sum(len(t) for t in b.parts[mat][3])


def test_strands_are_two_triangles_each_and_deterministic() -> None:
    a, b = Builder(), Builder()
    na = needles.strands(a, np.random.default_rng(3), "leaves_needle", SHOOT, 40, 0.2, 0.01)
    needles.strands(b, np.random.default_rng(3), "leaves_needle", SHOOT, 40, 0.2, 0.01)
    assert na == 80 == _tris(a, "leaves_needle")
    pa = np.concatenate(a.parts["leaves_needle"][0])
    assert np.array_equal(pa, np.concatenate(b.parts["leaves_needle"][0]))
    # each strand is its length long, give or take the droop (0.3 of it), and its tip
    # sags below where the strand alone would put it
    base, tip = pa[0::4], pa[3::4]
    length = np.linalg.norm(tip - base, axis=1)
    assert ((length > 0.2 * 0.7) & (length < 0.2 * 1.3)).all()
    assert needles.strands(a, np.random.default_rng(0), "x", SHOOT[:1], 5, 0.2, 0.01) == 0


def test_a_cross_cluster_has_its_cards_evenly_turned() -> None:
    b = Builder()
    n = needles.cross_cluster(b, "leaves_needle", np.zeros(3), np.array([0, 1.0, 0]), 0.6, 0.1)
    assert n == 6
    nrm = np.concatenate(b.parts["leaves_needle"][1])[0::4]
    cos = abs(float(np.dot(nrm[0], nrm[1])))
    assert cos == pytest.approx(np.cos(np.pi / 3), abs=1e-9)
    with pytest.raises(ValueError):
        needles.cross_cluster(b, "x", np.zeros(3), np.array([0, 1.0, 0]), 1, 1, cards=5)


def _sphere_model() -> Model:
    """The shared fixture for both export paths: leaf vertices on a sphere of radius 2
    round (0, 5, 0), with flat (+z) normals."""
    rng = np.random.default_rng(1)
    d = rng.normal(size=(200, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    pos = (np.array([0.0, 5.0, 0.0]) + 2.0 * d).astype(np.float32)
    nrm = np.tile([0.0, 0.0, 1.0], (200, 1)).astype(np.float32)
    leaves = Part("leaves_needle", pos, nrm, np.zeros((200, 2), np.float32),
                  np.arange(198, dtype=np.uint32))  # fmt: skip
    bark = Part("bark_pine", pos[:3], nrm[:3], np.zeros((3, 2), np.float32),
                np.arange(3, dtype=np.uint32))  # fmt: skip
    return Model("sphere", (bark, leaves), MODEL_LICENCE, "test")


def test_crown_normals_point_out_from_the_crown_centre() -> None:
    m = _sphere_model()
    out = needles.crown_normals(m)
    leaves = next(q for q in out.parts if q.name == "leaves_needle")
    c = needles.crown_centre(m)
    radial = leaves.positions - c
    radial /= np.linalg.norm(radial, axis=1, keepdims=True)
    assert np.allclose(leaves.normals, radial, atol=1e-5)
    bark = next(q for q in out.parts if q.name == "bark_pine")
    assert np.array_equal(bark.normals, m.parts[0].normals)  # other parts unchanged
    half = next(q for q in needles.crown_normals(m, 0.5).parts if q.name == "leaves_needle")
    assert np.allclose(np.linalg.norm(half.normals, axis=1), 1.0, atol=1e-5)
    with pytest.raises(ValueError):
        needles.crown_normals(m, 1.5)


def test_build_model_applies_crown_normals_only_to_generated_models() -> None:
    from three_dgeo_tiles.vegetation import instancing as inst

    gen = {"ball": _sphere_model}
    plain = inst.build_model({"name": "ball", "source": "generated"}, None, gen)
    crown = inst.build_model(
        {"name": "ball", "source": "generated", "foliage_normals": {"mode": "crown"}}, None, gen
    )
    want = needles.crown_normals(_sphere_model())
    for a, b in zip(crown.parts, want.parts, strict=True):
        assert np.allclose(a.normals, b.normals)
    assert any(
        not np.allclose(a.normals, b.normals) for a, b in zip(plain.parts, crown.parts, strict=True)
    )


@pytest.mark.parametrize(
    ("entry", "meta", "ok"),
    [
        (None, None, True),
        ({"mode": "crown", "blend": 0.8}, {"applied": True, "mode": "crown", "blend": 0.8}, True),
        ({"mode": "crown"}, None, False),  # the export did not bake them in
        (None, {"applied": True, "mode": "crown"}, False),  # baked but not declared
        ({"mode": "crown", "blend": 0.5}, {"applied": True, "mode": "crown", "blend": 1.0}, False),
        ({"mode": "sphere"}, {"applied": True, "mode": "sphere"}, False),
    ],
)
def test_an_exports_foliage_normals_must_match_models_json(entry, meta, ok) -> None:
    from three_dgeo_tiles.vegetation import instancing as inst

    if ok:
        inst.check_foliage_normals("m", entry, meta)
    else:
        with pytest.raises(ValueError):
            inst.check_foliage_normals("m", entry, meta)
