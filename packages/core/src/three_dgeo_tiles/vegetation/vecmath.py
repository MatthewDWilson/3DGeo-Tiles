# SPDX-License-Identifier: AGPL-3.0-or-later
"""Vector sums for the generated tree forms that give the same bits on every CPU.

The tree library lock (ADR 0111) hashes the bytes of every generated model, so the
generators must give the same floats on every machine. ``np.linalg.norm``, ``np.dot``,
``@`` and ``np.einsum`` reduce through BLAS or SIMD kernels whose order of additions
(and use of fused multiply-add) depends on the CPU, so their last bit can differ
between CI runners (marram, #223). These helpers use only elementwise products and
sums in a fixed order, which IEEE 754 rounds the same everywhere.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import numpy.typing as npt

F = npt.NDArray[np.float64]


def _sum_last(x: F) -> F:
    """The sum over the last axis, added left to right (elementwise across the rest)."""
    acc: F = x[..., 0].copy()
    for i in range(1, x.shape[-1]):
        acc = acc + x[..., i]
    return acc


def norm(v: npt.ArrayLike, axis: int | None = None, keepdims: bool = False) -> Any:
    """``np.linalg.norm`` (2-norm) for vectors or along ``axis``, bit-stable."""
    x = np.asarray(v, dtype=np.float64)
    if axis is None:
        flat = x.ravel()
        s = 0.0
        for c in flat.tolist():
            s += c * c
        out: Any = np.float64(np.sqrt(s))
        return np.reshape(out, (1,) * x.ndim) if keepdims else out
    moved = np.moveaxis(x, axis, -1)
    r = np.sqrt(_sum_last(moved * moved))
    return np.expand_dims(r, axis) if keepdims else r


def dot(a: npt.ArrayLike, b: npt.ArrayLike) -> Any:
    """The dot product over the last axis of ``a`` with a vector ``b`` (both may be
    vectors, or ``a`` rows), bit-stable. A Python float for two vectors."""
    x, y = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    if x.ndim == 1 and y.ndim == 1:
        s = 0.0
        for p, q in zip(x.tolist(), y.tolist(), strict=True):
            s += p * q
        return s
    return _sum_last(x * y)


def rowdot(a: npt.ArrayLike, b: npt.ArrayLike) -> F:
    """Row by row dot products of two ``(n, k)`` arrays (``einsum("ij,ij->i")``)."""
    return _sum_last(np.asarray(a, dtype=np.float64) * np.asarray(b, dtype=np.float64))


def matmul(a: npt.ArrayLike, b: npt.ArrayLike) -> F:
    """``a @ b`` for an ``(n, k)`` array and a ``(k, m)`` matrix, bit-stable."""
    x, m = np.asarray(a, dtype=np.float64), np.asarray(b, dtype=np.float64)
    acc: F = x[:, :1] * m[0]
    for i in range(1, m.shape[0]):
        acc = acc + x[:, i : i + 1] * m[i]
    return acc
