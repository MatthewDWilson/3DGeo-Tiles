"""Garden shrubs and succulent rosettes (``vegetation.shrub_models``)."""

from __future__ import annotations

from io import BytesIO

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import shrub_models as sm

NAMES = sorted(sm.SEEDS)


@pytest.fixture(scope="module")
def models() -> dict[str, inst.Model]:
    return {n: make() for n, make in sm.MODELS.items()}


def test_names_and_seeds() -> None:
    assert set(NAMES) == set(sm.SHRUBS) | set(sm.ROSETTES)
    assert set(NAMES) == set(inst.FORM_MODULES["shrub_models"])
    assert len(set(sm.SEEDS.values())) == len(NAMES) and min(sm.SEEDS.values()) == 1000


@pytest.mark.parametrize("name", NAMES)
def test_shrubs_are_cheap_and_finite(models: dict[str, inst.Model], name: str) -> None:
    """Well inside the 8,000 budget: many stand in one garden."""
    m = models[name]
    assert 250 <= m.triangles <= 1500, (name, m.triangles)
    for p in m.parts:
        assert p.name in inst.MATERIALS, p.name
        assert np.isfinite(p.positions).all() and np.isfinite(p.uvs).all()
        assert np.allclose(np.linalg.norm(p.normals, axis=1), 1.0, atol=1e-3)
        assert p.positions[:, 1].min() > -0.35  # REF_HEIGHT_M units: about on the ground


@pytest.mark.parametrize("name", NAMES)
def test_shrubs_are_deterministic(models: dict[str, inst.Model], name: str) -> None:
    for a, b in zip(models[name].parts, sm.MODELS[name]().parts, strict=True):
        assert a.name == b.name and np.array_equal(a.positions, b.positions)


@pytest.mark.parametrize("name", NAMES)
def test_proportions_follow_the_form(models: dict[str, inst.Model], name: str) -> None:
    """The model is 10 m tall; its width to height is near the form's."""
    m = models[name]
    leaves = max(
        (p for p in m.parts if p.name.startswith("leaves")), key=lambda p: len(p.positions)
    )
    width = float(np.percentile(np.hypot(leaves.positions[:, 0], leaves.positions[:, 2]), 95)) * 2
    ratio = width / inst.REF_HEIGHT_M
    if name in sm.SHRUBS:
        f = sm.SHRUBS[name]
        assert ratio == pytest.approx(f.width_m / f.height_m, rel=0.35)
    else:
        assert 1.0 < ratio < 3.5  # rosettes are wider than tall


@pytest.mark.parametrize("name", sorted(sm.SHRUBS))
def test_crown_normals_point_out_and_up(models: dict[str, inst.Model], name: str) -> None:
    """A shrub is lit as one rounded body, not card by card."""
    leaves = max(
        (p for p in models[name].parts if p.name.startswith("leaves")),
        key=lambda p: len(p.positions),
    )
    p, n = leaves.positions.astype(float), leaves.normals.astype(float)
    far = np.hypot(p[:, 0], p[:, 2]) > 0.5 * np.hypot(p[:, 0], p[:, 2]).max()
    assert ((p[far][:, [0, 2]] * n[far][:, [0, 2]]).sum(axis=1) > 0).mean() > 0.9


def test_flowers_are_seasonal_parts_with_a_window() -> None:
    for name, f in sm.SHRUBS.items():
        if f.flowers:
            assert name in inst.FLOWER_KINDS
            b = ph.profile(f"shrub-{name.replace('_', '-')}")["blossom"]
            assert b["anchor"] == "solstice" and b["tint"] == "none"


@pytest.mark.parametrize("name", sorted(sm.ROSETTES))
def test_succulent_leaves_are_solid(models: dict[str, inst.Model], name: str) -> None:
    """Every leaf has an upper and a lower face, so it shows from below and from the
    side: the upper face looks up more than the lower."""
    leaves = next(p for p in models[name].parts if p.name.startswith("leaves"))
    f = sm.ROSETTES[name]
    per_face = 3 * (f.segments + 1)
    n = leaves.normals.reshape(f.leaves, 2, per_face, 3)
    assert (n[:, 0, :, 1].mean(axis=1) > n[:, 1, :, 1].mean(axis=1)).all()
    assert not inst.MATERIALS[leaves.name]["alpha"]


def test_drawn_cards() -> None:
    """Twig cards are cut out with their foot at the bottom; succulent skins are opaque."""
    for fname, make in sorted(sm.TEXTURES.items()):
        a = np.asarray(Image.open(BytesIO(make())).convert("RGBA"))[..., 3] > 127
        sp = fname.removeprefix("leaf_shrub_").removesuffix(".png")
        if sp in sm.ROSETTES or sp.startswith("core"):
            assert a.all(), fname
            continue
        assert 0.1 < a.mean() < 0.85, fname
        if sp in sm.SHRUBS:
            assert a[-1, 200:312].any()  # the stem reaches the foot of the card
