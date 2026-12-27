# SPDX-License-Identifier: AGPL-3.0-or-later
"""The bit-stable vector sums of the generated tree forms (vecmath)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import vecmath as vm


def test_matches_numpy_to_rounding() -> None:
    rng = np.random.default_rng(7)
    v, a, b = rng.normal(size=3), rng.normal(size=(50, 3)), rng.normal(size=(50, 3))
    m = rng.normal(size=(3, 3))
    assert vm.norm(v) == pytest.approx(np.linalg.norm(v), rel=1e-15)
    assert np.allclose(vm.norm(a, axis=1), np.linalg.norm(a, axis=1), rtol=1e-15)
    assert vm.norm(a, axis=1, keepdims=True).shape == (50, 1)
    assert np.allclose(vm.norm(a.reshape(5, 10, 3), axis=2, keepdims=True),
                       np.linalg.norm(a.reshape(5, 10, 3), axis=2, keepdims=True))  # fmt: skip
    assert vm.dot(v, a[0]) == pytest.approx(float(v @ a[0]), rel=1e-14)
    assert isinstance(vm.dot(v, a[0]), float)
    assert np.allclose(vm.dot(a, v), a @ v) and np.allclose(vm.rowdot(a, b), (a * b).sum(1))
    assert np.allclose(vm.matmul(a, m), a @ m)


def test_fixed_order_of_additions() -> None:
    # (1e16 + 1) - 1e16 in left-to-right order loses the 1; the sum is in that order
    assert vm.dot(np.array([1e16, 1.0, -1e16]), np.ones(3)) == 0.0
    x = np.array([[1e16, 1.0, -1e16]])
    assert vm.rowdot(x, np.ones((1, 3)))[0] == 0.0
