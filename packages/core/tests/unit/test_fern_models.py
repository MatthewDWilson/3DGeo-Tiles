# SPDX-License-Identifier: AGPL-3.0-or-later
"""The forest-floor ferns (``vegetation.fern_models``; ADR 0151 section 5)."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import fern_models as fm
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

NAMES = sorted(fm.FORMS)
ENTRIES = {m["name"]: m for m in TREE_MODELS}


@pytest.mark.parametrize("name", NAMES)
def test_cheap_and_repeatable(name: str) -> None:
    a, b = fm.fern(name), fm.fern(name)
    f = fm.FORMS[name]
    assert a.triangles == f.fronds * f.segments * 4 <= 120
    for pa, pb in zip(a.parts, b.parts, strict=True):
        assert pa.name in inst.MATERIALS and np.isfinite(pa.positions).all()
        assert np.array_equal(pa.positions, pb.positions)


@pytest.mark.parametrize("name", NAMES)
def test_light_has_no_steps_along_a_frond(name: str) -> None:
    """A normal for each piece of the strip showed every bend as a dark band."""
    (part,) = fm.fern(name).parts
    assert (part.normals[:, 1] > 0.4).all()
    rows = part.normals.astype(np.float64).reshape(-1, fm.FORMS[name].segments + 1, 2, 3)[:, :, 0]
    assert ((rows[:, 1:] * rows[:, :-1]).sum(axis=2) > 0.9).all()


@pytest.mark.parametrize("name", NAMES)
def test_the_catalogue_has_its_true_size(name: str) -> None:
    f, entry = fm.FORMS[name], ENTRIES[name]
    assert entry["size_m"]["height"] == f.height_m
    radius = fm.fern(name).crown_radius_m * f.height_m / inst.REF_HEIGHT_M
    assert entry["size_m"]["radius"] == pytest.approx(radius, abs=0.011)


@pytest.mark.parametrize("name", NAMES)
def test_no_frond_is_flat_from_the_side(name: str) -> None:
    """Every frond is tilted, so that one seen edge-on still shows. Its foot is level, on
    the ground: a tilted foot went below it, and the whole plant was lifted."""
    (part,) = fm.fern(name).parts
    pairs = part.positions.astype(np.float64).reshape(-1, fm.FORMS[name].segments + 1, 2, 3)
    across = pairs[:, :, 1] - pairs[:, :, 0]
    tilt = np.abs(across[..., 1]) / np.sqrt((across**2).sum(axis=2))
    assert tilt[:, 1:].min() > 0.13 and tilt[:, 0].max() < 1e-6
    true = pairs[:, 0, :, 1] * fm.FORMS[name].height_m / inst.REF_HEIGHT_M
    assert true.max() < 0.03


def test_fronds_are_within_the_sources() -> None:
    """The ranges of the pages named in the module, in metres."""
    width, length = fm.FORMS["crown_fern"].frond_m
    assert 0.175 <= length * 0.78 < length <= 1.4 and 0.088 <= width <= 0.2
    width, length = fm.FORMS["bracken"].frond_m
    assert 0.45 <= length * 0.78 < length <= 2.8 and 0.2 <= width <= 1.0


@pytest.mark.parametrize("name", NAMES)
def test_a_frond_is_a_comb_and_not_a_solid_leaf(name: str) -> None:
    a = np.asarray(Image.open(io.BytesIO(fm.TEXTURES[f"leaf_{name}.png"]())))
    assert set(np.unique(a[..., 3])) == {0, 108, 255}
    solid = a[..., 3] == 255
    inside = np.zeros_like(solid)
    for y in range(solid.shape[0]):
        at = np.flatnonzero(solid[y])
        if len(at):
            inside[y, at[0] : at[-1]] = True
    assert 0.35 < solid.sum() / inside.sum() < 0.85
    r, g, b = a[solid][:, :3].mean(axis=0)
    assert g > 1.2 * r and g > 1.5 * b
