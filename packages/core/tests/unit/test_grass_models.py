"""The close-view grass and tussock tufts (``vegetation.grass_models``)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import grass_models as gm
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation.instancing import FLOWER_KINDS, FLOWER_PREFIX, MATERIALS

NAMES = sorted(gm.FORMS)


@pytest.mark.parametrize("name", NAMES)
def test_tufts_are_a_few_cards(name: str) -> None:
    """Tens of triangles a tuft (hub #47): cards, not blades; each leaf card has a back
    twin (lighting (b)), so up to twice the first draft's 60."""
    m = gm.tuft(name)
    tris = sum(len(p.indices) // 3 for p in m.parts)
    assert 8 <= tris <= 120, (name, tris)
    for p in m.parts:
        assert p.name in MATERIALS or p.name.startswith(FLOWER_PREFIX), p.name
        assert np.isfinite(p.positions).all()


@pytest.mark.parametrize("name", NAMES)
def test_tufts_are_deterministic(name: str) -> None:
    a, b = gm.tuft(name), gm.tuft(name)
    for pa, pb in zip(a.parts, b.parts, strict=True):
        assert pa.name == pb.name and np.array_equal(pa.positions, pb.positions)


def test_leaves_are_tinted_heads_are_not() -> None:
    """Only ``leaves*`` parts take the instance tint: plumes and stalks keep their own
    colour (m12's point 1); seasonal heads are flower parts, all-year ones are not."""
    for name, f in gm.FORMS.items():
        parts = {p.name for p in gm.tuft(name).parts}
        sp = gm.SPECIES[name]
        assert f"leaves_grass_{sp}" in parts
        if f.heads and f.seasonal:
            assert f"flower_{sp}" in parts and sp in FLOWER_KINDS
        if f.heads and not f.seasonal:
            assert f"heads_grass_{sp}" in parts
        if not f.heads:
            assert parts == {f"leaves_grass_{sp}"}, name


def test_flowering_variants_add_heads_only() -> None:
    for name in NAMES:
        if not name.endswith("_flowering"):
            continue
        base = {p.name: p for p in gm.tuft(name.removesuffix("_flowering")).parts}
        flo = {p.name: p for p in gm.tuft(name).parts}
        assert set(base) < set(flo), name


def test_triodia_has_a_top_card() -> None:
    """A low dome seen from above: one card faces up (m12's target forms)."""
    leaves = next(p for p in gm.tuft("triodia_hummock").parts if p.name.startswith("leaves"))
    assert (np.abs(leaves.normals[:, 1]) > 0.99).any()


def test_every_seasonal_head_has_a_window() -> None:
    """Each flower part's species has a phenology profile with a solstice-anchored
    window, so the heads come and go in both hemispheres."""
    for name, f in gm.FORMS.items():
        if (f.heads and f.seasonal) or f.flower_cards:
            pid = "grass-" + gm.SPECIES[name].replace("_", "-")
            b = ph.profile(pid)["blossom"]
            assert b["anchor"] == "solstice" and b["tint"] == "none", pid


def test_fallback_textures_are_cut_out_pngs() -> None:
    from io import BytesIO

    from PIL import Image

    for fname, make in sorted(gm.TEXTURES.items()):
        img = Image.open(BytesIO(make()))
        assert img.mode == "RGBA", fname
        alpha = np.asarray(img)[..., 3]
        assert 0.02 < (alpha > 0).mean() < 0.9, fname


@pytest.mark.parametrize("name", NAMES)
def test_cards_stand_upright_in_gltf(name: str) -> None:
    """glTF puts v = 0 at the image's top row, and the grass cards have their tips at the
    top of the image: so v must fall from 1 at the base to the tip (seen upside
    down in the first placed tufts, 27 Dec 2026). The tip stops just short of 0: textures
    repeat, so at 0 the image's opaque foot shows as dashes above the tuft."""
    m = gm.tuft(name)
    for p in m.parts:
        quads = p.positions.reshape(-1, 4, 3).astype(float)  # cards and strip segments
        vs = p.uvs[:, 1].reshape(-1, 4).astype(float)
        base_y = quads[:, :2, 1].mean(axis=1)  # vertices 0, 1: the base edge
        tip_y = quads[:, 2:, 1].mean(axis=1)
        assert (vs[:, :2] > vs[:, 2:].max(axis=1, keepdims=True)).all(), (name, p.name)
        assert (tip_y >= base_y - 1e-6).all(), (name, p.name)  # no card points down
        assert vs.max() == pytest.approx(1.0) and vs.min() == pytest.approx(gm.TIP_INSET)


def test_fallback_blades_rise_from_the_bottom_of_the_image() -> None:
    """The generated fallback card has the same up as the photo cards: base at the bottom."""
    import io

    from PIL import Image

    png = gm._blades((120, 110, 70), 3)
    alpha = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 127
    top, *_, bottom = np.array_split(alpha, 4, axis=0)
    assert bottom.mean() > top.mean()


@pytest.mark.parametrize("name", NAMES)
def test_leaf_cards_have_up_lit_back_twins(name: str) -> None:
    """The owner's lighting choice (b), hub #47, 27 Dec 2026: single-sided leaf
    materials, each card with a back twin facing the other way, both leaning up."""
    from three_dgeo_tiles.vegetation import instancing as inst

    m = gm.tuft(name)
    for p in m.parts:
        if not p.name.startswith("leaves_"):
            continue
        assert inst.MATERIALS[p.name].get("double_sided") is False
        quads = p.positions.reshape(-1, 2, 4, 3)  # (front, back) pairs
        normals = p.normals.reshape(-1, 2, 4, 3)
        assert (normals[..., 1] > 0.5).all()  # both lean up
        front, back = normals[:, 0, 0], normals[:, 1, 0]
        horiz = front[:, [0, 2]] * back[:, [0, 2]]
        assert (horiz.sum(axis=1) <= 1e-6).all()  # facing opposite ways across the card
        gap = np.linalg.norm(quads[:, 0] - quads[:, 1], axis=2)
        assert gap.min() > 0 and np.ptp(gap) < 1e-3 * gap.max()  # one small, even offset
