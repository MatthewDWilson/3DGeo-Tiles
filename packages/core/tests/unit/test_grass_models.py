"""The close-view grass and tussock tufts (``vegetation.grass_models``)."""

from __future__ import annotations

import io

import numpy as np
import pytest
from PIL import Image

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


def test_triodia_is_a_low_mound_from_the_side_and_from_above() -> None:
    """A flat card on top of it stood as a table top from the side (1 January 2027)."""
    leaves = next(p for p in gm.tuft("triodia_hummock").parts if p.name.startswith("leaves"))
    f = gm.FORMS["triodia_hummock"]
    assert np.abs(leaves.normals[:, 1]).max() < 0.99  # no card lies flat
    k = f.height_m / float(leaves.positions[:, 1].max())
    size = np.ptp(leaves.positions, axis=0) * k
    assert size[0] == pytest.approx(f.width_m, rel=0.2)
    assert size[2] == pytest.approx(f.width_m, rel=0.2)
    on = _pixels(gm.TEXTURES["leaf_grass_triodia_hummock.png"]())[..., 3] > 127
    wide = on.sum(axis=1)
    h = len(wide)
    assert wide[h // 10] < 0.75 * wide[h // 2] < 0.95 * wide[-h // 8]  # round, not flat-topped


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
        assert 0.02 < (alpha > 127).mean() < 0.9, fname


@pytest.mark.parametrize("name", NAMES)
def test_cards_stand_upright_in_gltf(name: str) -> None:
    """glTF puts v = 0 at the image's top row, and the grass cards have their tips at the
    top of the image: so v must fall from 1 at the base to 0 at the tip (seen upside
    down in the first placed tufts, 27 Dec 2026)."""
    m = gm.tuft(name)
    for p in m.parts:
        quads = p.positions.reshape(-1, 4, 3).astype(float)  # cards and strip segments
        vs = p.uvs[:, 1].reshape(-1, 4).astype(float)
        base_y = quads[:, :2, 1].mean(axis=1)  # vertices 0, 1: the base edge
        tip_y = quads[:, 2:, 1].mean(axis=1)
        assert (vs[:, :2] > vs[:, 2:].max(axis=1, keepdims=True)).all(), (name, p.name)
        assert (tip_y >= base_y - 1e-6).all(), (name, p.name)  # no card points down
        # the tip stops just short of 0: textures repeat, so at 0 the image's opaque foot
        # shows as dashes above the tuft
        assert vs.max() == pytest.approx(1.0) and vs.min() == pytest.approx(gm.TIP_INSET)


@pytest.mark.parametrize("sp", sorted(set(gm.SPECIES.values())))
def test_blades_rise_from_the_bottom_of_the_image(sp: str) -> None:
    """The drawn card has the same up as a photo card: base at the bottom."""
    png = gm.TEXTURES[f"leaf_grass_{sp}.png"]()
    alpha = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA"))[:, :, 3] > 127
    middle = alpha[:, alpha.shape[1] // 4 : alpha.shape[1] * 3 // 4]
    top, *_, bottom = np.array_split(middle, 4, axis=0)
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


# -- the second set (hub #65, 28 Dec 2026) -------------------------------------------------


def test_each_later_model_has_its_own_fixed_seed() -> None:
    """The first fifteen are numbered in name order; a later model takes its number from
    the table, so adding one never changes another (the lock test checks the bytes)."""
    assert len(set(gm.SEEDS.values())) == len(gm.SEEDS) == len(gm.FORMS)
    first = sorted(set(gm.FORMS) - set(gm._LATER_SEEDS))
    assert [gm.SEEDS[n] for n in first] == list(range(900, 915))
    assert min(gm._LATER_SEEDS.values()) == 915


def test_a_mat_covers_its_footprint_and_stays_low() -> None:
    """Kikuyu: leaning cards whose plan covers most of the footprint seen from above, so
    neighbouring mats close into one blanket."""
    f = gm.FORMS["kikuyu"]
    k = f.height_m / 10.0  # models are 10 m tall
    leaves = next(p for p in gm.tuft("kikuyu").parts if p.name.startswith("leaves"))
    q = leaves.positions.reshape(-1, 4, 3).astype(float) * k
    assert q[..., 1].max() == pytest.approx(f.height_m, abs=1e-3)
    side = np.linspace(-f.width_m / 2, f.width_m / 2, 21)
    px, pz = (a.ravel() for a in np.meshgrid(side, side))
    hit = np.zeros(px.size, dtype=bool)
    for card in q[..., [0, 2]]:
        for tri in ((0, 1, 2), (0, 2, 3), (0, 1, 3), (1, 2, 3)):
            a, b, c = card[list(tri)]
            d = [
                (v[0] - u[0]) * (pz - u[1]) - (v[1] - u[1]) * (px - u[0])
                for u, v in ((a, b), (b, c), (c, a))
            ]
            hit |= (np.min(d, axis=0) >= 0) | (np.max(d, axis=0) <= 0)
    assert hit.mean() > 0.6


def test_a_burst_head_is_a_globe_of_three_cards() -> None:
    """Female spinifex: each head is three cards at right angles with one centre, above
    the ground."""
    f = gm.FORMS["spinifex_flowering"]
    head = next(p for p in gm.tuft("spinifex_flowering").parts if p.name.startswith("flower_"))
    q = head.positions.reshape(-1, 3, 4, 3).astype(float)
    assert len(q) == f.heads
    centres = q.mean(axis=2)
    assert np.allclose(centres, centres[:, :1], atol=1e-3)
    n = np.cross(q[:, :, 1] - q[:, :, 0], q[:, :, 3] - q[:, :, 0])
    n /= np.linalg.norm(n, axis=-1, keepdims=True)
    for a, b in ((0, 1), (0, 2), (1, 2)):
        assert np.allclose((n[:, a] * n[:, b]).sum(axis=-1), 0.0, atol=1e-3)
    assert q[..., 1].min() > 0


def test_drawn_cards_keep_their_species_colours() -> None:
    """The second set's leaf cards are drawn in the reported colours, and never tinted by
    a product: pingao reads orange, spinifex silver, kikuyu and paspalum green."""
    from io import BytesIO

    from PIL import Image

    mean = {}
    for sp in gm.BLADES:
        a = np.asarray(Image.open(BytesIO(gm.TEXTURES[f"leaf_grass_{sp}.png"]())), dtype=float)
        mean[sp] = a[a[..., 3] > 0][:, :3].mean(axis=0)
    r, g, b = mean["pingao"]
    assert r > g > b
    for sp in ("kikuyu", "paspalum"):
        r, g, b = mean[sp]
        assert g > 1.15 * r and g > 1.4 * b, sp
    r, g, b = mean["spinifex"]
    assert max(r, g, b) / min(r, g, b) < 1.6  # greyer than any green grass


@pytest.mark.parametrize("name", NAMES)
def test_size_m_is_the_tufts_own_size(name: str) -> None:
    """``models.json`` ``size_m``: the form's height, and the leaf clump's radius at that
    height, within 1 cm (procgen's spacing reads it)."""
    import json

    from three_dgeo_tiles.vegetation import instancing as inst

    models = json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]
    size = next(m for m in models if m["name"] == name)["size_m"]
    f, m = gm.FORMS[name], gm.tuft(name)
    assert size["height"] == f.height_m
    assert size["radius"] == pytest.approx(m.crown_radius_m * f.height_m / 10, abs=0.01)


@pytest.mark.parametrize("sp", sorted(gm.BLADES))
def test_a_drawn_card_is_as_bright_as_its_reported_colours(sp: str) -> None:
    """The colours are read off photos, where the plant already shades itself."""
    import io

    from PIL import Image

    f = gm.BLADES[sp]
    a = np.asarray(Image.open(io.BytesIO(gm.TEXTURES[f"leaf_grass_{sp}.png"]())).convert("RGBA"))
    got = a[a[..., 3] > 127][:, :3].mean()
    live = np.average(
        [np.mean(gm._rgb(c)) for c, _ in f.colours], weights=[w for _, w in f.colours]
    )
    want = live * (1 - f.dead_share) + np.mean(gm._rgb(f.dead)) * f.dead_share
    assert got == pytest.approx(want, rel=0.04)


def test_every_tuft_stops_short_of_the_card_tip() -> None:
    """All of them, on every part (hub #65, 28 Dec 2026): the first fifteen reached the tip
    until library 1.39.0, and showed dashes above the plant in Cesium."""
    for name in NAMES:
        for p in gm.tuft(name).parts:
            assert float(p.uvs[:, 1].min()) == pytest.approx(gm.TIP_INSET), (name, p.name)


def _pixels(png: bytes) -> np.ndarray:
    from io import BytesIO

    from PIL import Image

    return np.asarray(Image.open(BytesIO(png)))


def _from_afar(png: bytes, levels: int) -> list[np.ndarray]:
    """The card as drawn (0 to 1), and at each of the graphics card's smaller copies."""
    a = np.asarray(Image.open(io.BytesIO(png)).convert("RGBA")) / 255.0
    out = [a]
    for _ in range(levels):
        h, w = a.shape[:2]
        a = a.reshape(h // 2, 2, w // 2, 2, 4).mean(axis=(1, 3))
        out.append(a)
    return out


@pytest.mark.parametrize("sp", sorted(set(gm.SPECIES.values())))
def test_a_tuft_keeps_its_shape_and_colour_at_a_distance(sp: str) -> None:
    """The first ten species had a card whose tips vanished a few metres away, on a black
    ground: a tussock stood as a dark stump (Kaiapoi, 1 January 2027)."""
    near, *far = _from_afar(gm.TEXTURES[f"leaf_grass_{sp}.png"](), 4)

    def shape(a: np.ndarray) -> tuple[float, float, float]:
        on = a[..., 3] > 0.5
        rows = np.flatnonzero(on.any(axis=1))
        columns = np.flatnonzero(on[: on.shape[0] * 3 // 4].any(axis=0))
        return (
            1.0 - rows[0] / on.shape[0],
            (columns[-1] - columns[0] + 1) / on.shape[1],
            float(a[on][:, :3].mean()),
        )

    height, width, bright = shape(near)
    assert height > 0.8 and width > 0.5
    for a in far:
        h, w, b = shape(a)
        assert h > 0.85 * height and w > 0.75 * width, sp
        assert b == pytest.approx(bright, rel=0.15), sp


@pytest.mark.parametrize(
    "name", sorted(n for n, f in gm.FORMS.items() if f.heads and f.seasonal and not f.burst)
)
def test_a_seasonal_head_has_its_own_picture(name: str) -> None:
    """Five grasses had the generic flower card, a blob of petals stretched up the stalk.
    Pampas and toetoe have photos."""
    sp = gm.SPECIES[name]
    if sp not in ("pampas", "toetoe"):
        on = _pixels(gm.TEXTURES[f"flower_{sp}.png"]())[..., 3] > 127
        assert on[-1].any()  # its stalk starts at the foot
        rows = np.flatnonzero(on.any(axis=1))
        assert rows[0] < 0.1 * len(on)  # and it fills the card's height
