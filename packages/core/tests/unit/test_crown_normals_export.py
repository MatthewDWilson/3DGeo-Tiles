"""The EZ-Tree exporter's crown-centred normals (scripts/spike_instancing/crown_normals.mjs)
follow the same rule as the generated forms' ``needles.crown_normals``, on the shared sphere
fixture: leaf vertices on a sphere of radius 2 round (0, 5, 0) with flat (+z) normals."""

from __future__ import annotations

import json
import shutil
import subprocess
from pathlib import Path

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import needles
from three_dgeo_tiles.vegetation.instancing import MODEL_LICENCE, Model, Part

SCRIPT = Path(__file__).resolve().parents[4] / "scripts" / "spike_instancing" / "crown_normals.mjs"
NODE = shutil.which("node")


def _sphere() -> tuple[np.ndarray, np.ndarray]:
    """The positions and normals of the shared fixture (``test_needles._sphere_model``)."""
    rng = np.random.default_rng(1)
    d = rng.normal(size=(200, 3))
    d /= np.linalg.norm(d, axis=1, keepdims=True)
    pos = (np.array([0.0, 5.0, 0.0]) + 2.0 * d).astype(np.float32)
    nrm = np.tile([0.0, 0.0, 1.0], (200, 1)).astype(np.float32)
    return pos, nrm


def _rule(pos: np.ndarray, nrm: np.ndarray, blend: float) -> np.ndarray:
    """The rule itself: blend towards the unit vector from the leaf-vertex centroid."""
    p = pos.astype(np.float64)
    radial = p - p.mean(axis=0)
    radial /= np.maximum(np.linalg.norm(radial, axis=1, keepdims=True), 1e-12)
    n = (1.0 - blend) * nrm.astype(np.float64) + blend * radial
    n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)
    return n.astype(np.float32)


def _node(tmp_path: Path, pos: np.ndarray, nrm: np.ndarray, blend: float) -> np.ndarray:
    src, out = tmp_path / "in.json", tmp_path / "out.json"
    src.write_text(json.dumps({"positions": pos.tolist(), "normals": nrm.tolist(), "blend": blend}))
    subprocess.run([NODE, str(SCRIPT), str(src), str(out)], check=True, timeout=60)
    return np.array(json.loads(out.read_text())["normals"], dtype=np.float32)


@pytest.mark.skipif(NODE is None, reason="node is not on PATH")
@pytest.mark.parametrize("blend", [1.0, 0.5, 0.0])
def test_exporter_crown_normals_match_the_rule(tmp_path: Path, blend: float) -> None:
    pos, nrm = _sphere()
    got = _node(tmp_path, pos, nrm, blend)
    assert np.allclose(got, _rule(pos, nrm, blend), atol=1e-6)
    assert np.allclose(np.linalg.norm(got, axis=1), 1.0, atol=1e-6)


@pytest.mark.skipif(NODE is None, reason="node is not on PATH")
def test_exporter_crown_normals_are_radial_on_the_sphere(tmp_path: Path) -> None:
    pos, nrm = _sphere()
    got = _node(tmp_path, pos, nrm, 1.0)
    radial = pos.astype(np.float64) - pos.astype(np.float64).mean(axis=0)
    radial /= np.linalg.norm(radial, axis=1, keepdims=True)
    assert np.allclose(got, radial, atol=1e-6)


@pytest.mark.skipif(NODE is None, reason="node is not on PATH")
def test_exporter_rejects_a_blend_outside_0_to_1(tmp_path: Path) -> None:
    pos, nrm = _sphere()
    with pytest.raises(subprocess.CalledProcessError):
        _node(tmp_path, pos, nrm, 1.5)


@pytest.mark.parametrize("blend", [1.0, 0.5, 0.0])
def test_the_rule_here_is_needles_crown_normals(blend: float) -> None:
    """``_rule`` (what the exporter is checked against) is the generated forms' rule, so the
    two export paths cannot drift apart."""
    pos, nrm = _sphere()
    leaves = Part("leaves_needle", pos, nrm, np.zeros((200, 2), np.float32),
                  np.arange(198, dtype=np.uint32))  # fmt: skip
    out = needles.crown_normals(Model("sphere", (leaves,), MODEL_LICENCE, "test"), blend)
    assert np.allclose(out.parts[0].normals, _rule(pos, nrm, blend), atol=1e-6)
