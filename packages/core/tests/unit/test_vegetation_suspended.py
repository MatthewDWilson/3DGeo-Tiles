# SPDX-License-Identifier: AGPL-3.0-or-later
"""The class-1 fallback's suspended-point filter (ADR 0068): wires go, crowns stay."""

from __future__ import annotations

import numpy as np

from three_dgeo_tiles.vegetation.stage import suspended_points


def _crown(
    cx: float, cy: float, top: float, bottom: float, r: float, n: int, seed: int
) -> np.ndarray:
    rng = np.random.default_rng(seed)
    a = rng.uniform(0, 2 * np.pi, n)
    d = r * np.sqrt(rng.uniform(0, 1, n))
    return np.column_stack([cx + d * np.cos(a), cy + d * np.sin(a), rng.uniform(bottom, top, n)])


def _wire(y: float, z: float, x0: float, x1: float, step: float) -> np.ndarray:
    x = np.arange(x0, x1, step)
    return np.column_stack([x, np.full_like(x, y), np.full_like(x, z)])


def test_wire_dropped_crown_kept() -> None:
    # A palm-like crown 12-15 m above ground with no trunk returns (suspended, but dense),
    # a wire at 9 m over bare ground, and a wire at 20 m over a 6 m tree.
    palm = _crown(10, 10, 15, 12, 2.5, 600, 1)
    tree = _crown(30, 10, 6, 2.5, 3.0, 800, 2)
    wire1 = _wire(25, 9, 0, 40, 0.5)
    wire2 = _wire(10, 20, 20, 40, 0.5)
    pts = np.vstack([palm, tree, wire1, wire2])
    drop = suspended_points(pts[:, 0], pts[:, 1], pts[:, 2], 2.0, 3.0, 1.0, 40)
    n_palm, n_tree, n_w1 = len(palm), len(tree), len(wire1)
    assert not drop[:n_palm].any()
    assert not drop[n_palm : n_palm + n_tree].any()
    assert drop[n_palm + n_tree : n_palm + n_tree + n_w1].all()
    assert drop[n_palm + n_tree + n_w1 :].all()


def test_continuous_column_is_not_suspended() -> None:
    # A pole: points every 0.5 m from 2 m to 12 m, no gap, so never suspended.
    z = np.arange(2.0, 12.0, 0.5)
    drop = suspended_points(np.zeros_like(z), np.zeros_like(z), z, 2.0, 3.0, 1.0, 40)
    assert not drop.any()
    assert suspended_points(np.zeros(0), np.zeros(0), np.zeros(0), 2.0, 3.0, 1.0, 40).shape == (0,)
