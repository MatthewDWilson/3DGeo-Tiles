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


def test_hollow_crowns_drop_poles() -> None:
    from three_dgeo_tiles.vegetation.chm import Tree
    from three_dgeo_tiles.vegetation.stage import _hollow_crowns

    res = 0.5
    labels = np.zeros((40, 40), dtype=np.int64)
    labels[0:10, 0:10] = 1  # tree A (cells rows 0-9, cols 0-9)
    labels[0:10, 20:30] = 2  # tree B
    labels[20:30, 0:10] = 3  # tree C
    labels[20:30, 20:30] = 4  # a pole's "crown"
    tops = [(5, 5), (5, 25), (25, 5), (25, 25)]

    def cloud(r0: int, c0: int, n: int, z: float, seed: int) -> np.ndarray:
        rng = np.random.default_rng(seed)
        x = (c0 + rng.uniform(0, 10, n)) * res
        y = 20.0 - (r0 + rng.uniform(0, 10, n)) * res
        return np.column_stack([x, y, rng.uniform(0.6 * z, z, n)])

    hag = np.vstack(
        [
            cloud(0, 0, 300, 8, 1),
            cloud(0, 20, 280, 8, 2),
            cloud(20, 0, 320, 8, 3),
            cloud(20, 20, 12, 10, 4),
        ]
    )
    trees = [
        Tree(row=r, col=c, x=0.0, y=0.0, height=h, crown_area=25 * res * res * 4, crown_radius=2.5)
        for (r, c), h in zip(tops, (8.0, 8.0, 8.0, 10.0), strict=True)
    ]
    assert _hollow_crowns(trees, tops, labels, hag, 0.0, 20.0, res, 0.25) == {(25, 25)}
    assert _hollow_crowns(trees, tops, labels, hag, 0.0, 20.0, res, None) == set()
