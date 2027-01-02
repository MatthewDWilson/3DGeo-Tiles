# SPDX-License-Identifier: AGPL-3.0-or-later
"""The clump models (bamboo, cholla): deterministic, within their catalogue budgets,
built from known materials, and shaped as their forms are."""

from __future__ import annotations

import hashlib
import io

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import clump_models as cm
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"bamboo": "medium", "cholla": "shrub"}
OLD_BARK_PIXELS = {
    "bark.png": "3f447330ea3755e9dcfca89ff6966f49632965164aef2052c08a18cae84c6a08",
    "bark_ocotillo.png": "bd476c3552aa428a5eeb14f4e6bc25f27e9bb6426f41621f67f31b31cfdea6c7",
    "bark_crownshaft.png": "709800f4f974acf746f598b8f6492fae5b1c748f174dfa243857f958d015a3e5",
}


def _model(name: str) -> inst.Model:
    return cm.MODELS[name]()


@pytest.mark.parametrize("name", sorted(cm.MODELS))
def test_deterministic(name: str) -> None:
    a, b = _model(name), _model(name)
    assert a.source == b.source and a.name == name
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert inst.library_model(a).blob == inst.library_model(b).blob


@pytest.mark.parametrize("name", sorted(cm.MODELS))
def test_budget_materials_and_geometry(name: str) -> None:
    m = _model(name)
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    known = inst.MATERIALS | cm.MATERIALS
    lo, hi = m.bounds
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    width = max(hi[0] - lo[0], hi[2] - lo[2])
    assert 0.3 * inst.REF_HEIGHT_M < width < 1.5 * inst.REF_HEIGHT_M
    for q in m.parts:
        assert q.name in known, q.name
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert np.allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-3)
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.uvs) == len(q.positions)


def test_bamboo_is_a_clump_of_many_culms() -> None:
    """20-40 culms, each its own tube, with distinct feet near the ground in a tight
    clump, and leaf sprays only in the upper part."""
    m = cm.bamboo()
    culm = next(q for q in m.parts if q.name == "bark_bamboo")
    # each culm is a tube of 33 rings of 7 vertices (6 sides, seam doubled)
    rings = culm.positions.reshape(-1, 7, 3)
    feet = rings.reshape(-1, 33, 7, 3)[:, 0].mean(axis=1)
    assert 20 <= len(feet) <= 40
    assert np.all(feet[:, 1] < 0.05)
    xz = np.round(feet[:, [0, 2]], 2)
    assert len({tuple(p) for p in xz}) == len(feet)
    assert np.hypot(feet[:, 0], feet[:, 2]).max() < 0.25 * inst.REF_HEIGHT_M
    leaves = next(q for q in m.parts if q.name == "leaves_fine")
    assert leaves.positions[:, 1].min() > 0.15 * inst.REF_HEIGHT_M  # young culms too
    assert np.median(leaves.positions[:, 1]) > 0.4 * inst.REF_HEIGHT_M


def test_cholla_is_chains_of_joints_on_a_woody_trunk() -> None:
    """Many separate joint tubes above a woody base."""
    m = cm.cholla()
    parts = {q.name: q for q in m.parts}
    assert set(parts) == {"bark_mesquite", "leaves_succulent"}
    joints = parts["leaves_succulent"]
    n_vert = len(joints.positions)
    # joints are separate tubes: count connected components of the index graph
    parent = np.arange(n_vert)

    def find(i: int) -> int:
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = int(parent[i])
        return i

    for a, b, c in joints.indices.reshape(-1, 3):
        for u, v in ((a, b), (b, c)):
            ru, rv = find(int(u)), find(int(v))
            if ru != rv:
                parent[ru] = rv
    pieces = {find(i) for i in range(n_vert)}
    assert len(pieces) >= 40
    wood = parts["bark_mesquite"].positions
    assert wood[:, 1].min() == pytest.approx(0.0, abs=1e-4)
    assert joints.positions[:, 1].min() > wood[:, 1].min()


def test_bamboo_texture_is_deterministic_and_leaves_old_barks_alone() -> None:
    a, b = cm.TEXTURES["bark_bamboo.png"](), cm.TEXTURES["bark_bamboo.png"]()
    assert a == b and a.startswith(b"\x89PNG")
    tex = inst.texture_files().files
    assert "bark_bamboo.png" in tex  # merged at registration (library 1.15.0)
    # existing generated barks keep their pixels (sha256 of the decoded RGBA, taken
    # before the bamboo kind was added; the PNG bytes depend on the Pillow version)
    for name, digest in OLD_BARK_PIXELS.items():
        rgba = np.asarray(Image.open(io.BytesIO(tex[name])))
        assert hashlib.sha256(rgba.tobytes()).hexdigest() == digest, name
    assert hashlib.sha256(a).hexdigest() != hashlib.sha256(tex["bark.png"]).hexdigest()
    with pytest.raises(ValueError, match="unknown bark kind"):
        inst.bark_texture(kind="nope")
