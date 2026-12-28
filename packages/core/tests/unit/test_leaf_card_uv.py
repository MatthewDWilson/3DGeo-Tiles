# SPDX-License-Identifier: AGPL-3.0-or-later
"""Leaf cards stand the right way up in glTF: v = 0 is the image's top row, and the leaf
images (fronds, ferns, fans, needle and fine sprigs) have their stem at the bottom, so
a card's base is at v = 1 and its tip at v = 0 (the grass fix of #236, for the trees)."""

from __future__ import annotations

import numpy as np

from three_dgeo_tiles.vegetation import clump_models, rosette_models, tiered_models
from three_dgeo_tiles.vegetation.desert_models import Builder


def _pos_uv(b: Builder, mat: str) -> tuple[np.ndarray, np.ndarray]:
    lists = b.parts[mat]  # [positions..., normals..., uvs..., tris...] per add
    return np.concatenate(lists[0]), np.concatenate(lists[2])


def _base_below_tip_in_image(pos: np.ndarray, uv: np.ndarray, base: np.ndarray) -> None:
    d = np.linalg.norm(pos - base, axis=1)
    near, far = d <= d.min() + 1e-9, d >= d.max() - 1e-9
    assert uv[near, 1].min() > uv[far, 1].max()  # the base is lower in the image


def test_tree_card_base_is_the_bottom_of_the_image() -> None:
    b = Builder()
    base = np.zeros(3)
    tiered_models.card(b, "leaves_frond", base, np.array([0.0, 1.0, 0.0]),
                       np.array([1.0, 0.0, 0.0]), 2.0, 0.5)  # fmt: skip
    pos, uv = _pos_uv(b, "leaves_frond")
    tip = pos[:, 1] > 1.0
    assert (uv[~tip, 1] == 1.0).all() and (uv[tip, 1] == 0.0).all()


def test_clump_spray_base_is_the_bottom_of_the_image() -> None:
    b = Builder()
    clump_models._card(b, "leaves_fine", np.zeros(3), np.array([0.0, 1.0, 0.0]), 1.0, 0.3, 0.2)
    pos, uv = _pos_uv(b, "leaves_fine")
    tip = pos[:, 1] > 0.5
    assert (uv[~tip, 1] == 1.0).all() and (uv[tip, 1] == 0.0).all()


def test_frond_ribbon_runs_from_the_bottom_of_the_image() -> None:
    b = Builder()
    pts = rosette_models.arch(np.zeros(3), np.array([1.0, 0.3, 0.0]), 3.0, 0.5)
    rosette_models.ribbon(b, "leaves_frond", pts, 0.4, keel=0.5)
    pos, uv = _pos_uv(b, "leaves_frond")
    _base_below_tip_in_image(pos, uv, pts[0])
    assert uv[:3, 1].tolist() == [1.0, 1.0, 1.0] and uv[-3:, 1].tolist() == [0.0, 0.0, 0.0]


def test_fan_blade_centre_is_the_bottom_of_the_image() -> None:
    b = Builder()
    c = np.zeros(3)
    rosette_models.fan_blade(b, c, np.array([1.0, 0.0, 0.0]), 1.0, np.random.default_rng(1))
    _, uv = _pos_uv(b, "leaves_fan")
    assert uv[0].tolist() == [0.5, 1.0]  # the centre, where the image's ribs meet
    assert (uv[1:, 1] < 1.0).all()
