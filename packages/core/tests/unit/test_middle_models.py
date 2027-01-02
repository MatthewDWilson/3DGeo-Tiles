"""The middle version of a tree model (ADR 0101, amendment)."""

from __future__ import annotations

from collections.abc import Iterator

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import middle


def _tube(path: np.ndarray, radius: np.ndarray, sides: int) -> tuple[np.ndarray, ...]:
    """A tube as EZ-Tree writes it: rings one after another, each closed by its first vertex."""
    a = np.arange(sides + 1) / sides * 2 * np.pi
    along = np.gradient(path, axis=0)
    along /= np.linalg.norm(along, axis=1, keepdims=True)
    x = np.cross(along, [0.6, 0.0, 0.8])
    x /= np.linalg.norm(x, axis=1, keepdims=True)
    ring = (
        np.cos(a)[None, :, None] * x[:, None]
        + np.sin(a)[None, :, None] * np.cross(x, along)[:, None]
    )
    p = (path[:, None] + ring * radius[:, None, None]).reshape(-1, 3)
    uv = np.stack(
        [np.tile(a / (2 * np.pi), len(path)), np.repeat(np.arange(len(path)), sides + 1)], axis=1
    )
    k = sides + 1
    tri = [
        t
        for i in range(len(path) - 1)
        for s in range(sides)
        for t in (
            [i * k + s, (i + 1) * k + s, i * k + s + 1],
            [i * k + s + 1, (i + 1) * k + s, (i + 1) * k + s + 1],
        )
    ]
    return p, ring.reshape(-1, 3), uv, np.array(tri)


def _part(name: str, p, n, uv, tri) -> inst.Part:
    return inst.Part(
        name,
        np.asarray(p, dtype=np.float32),
        np.asarray(n, dtype=np.float32),
        np.asarray(uv, dtype=np.float32),
        np.asarray(tri, dtype=np.uint32).ravel(),
    )


def _bark(branches: int = 12, name: str = "bark") -> inst.Part:
    ps, ns, uvs, tris, o = [], [], [], [], 0
    rng = np.random.default_rng(3)
    for k in range(branches):
        t = np.linspace(0, 1, 13)[:, None]
        start = np.array([0.0, 0.0, 0.0]) if k == 0 else np.array([0.0, 2.0 + 0.4 * k, 0.0])
        end = (
            np.array([0.0, 9.0, 0.0])
            if k == 0
            else start + np.array([rng.uniform(-3, 3), 1.5, 2.0])
        )
        path = start + (end - start) * t + np.array([0.3, 0, 0]) * np.sin(3 * t)
        p, n, uv, tri = _tube(path, np.linspace(0.25 if k == 0 else 0.08, 0.02, 13), 8)
        ps.append(p), ns.append(n), uvs.append(uv), tris.append(tri + o)
        o += len(p)
    return _part(name, *(np.concatenate(a) for a in (ps, ns, uvs, tris)))


def _cards(count: int, name: str, seed: int = 5) -> inst.Part:
    rng = np.random.default_rng(seed)
    c = rng.normal(0, 1.2, (count, 3)) + np.array([0, 7.0, 0])
    c[:, 1] = np.clip(c[:, 1], 3, 9.7)
    a, b = rng.normal(size=(2, count, 3))
    a /= np.linalg.norm(a, axis=1, keepdims=True)
    b = np.cross(a, b)
    b /= np.linalg.norm(b, axis=1, keepdims=True)
    q = np.stack([-a - b, a - b, a + b, -a + b], axis=1) * 0.12 + c[:, None]
    i = np.arange(count)[:, None] * 4
    return _part(
        name,
        q.reshape(-1, 3),
        np.repeat(np.cross(a, b), 4, axis=0),
        np.tile([[0, 0], [1, 0], [1, 1], [0, 1]], (count, 1)),
        np.concatenate([i + np.array([0, 1, 2]), i + np.array([0, 2, 3])], axis=1),
    )


@pytest.fixture(scope="module")
def textures() -> inst.TextureSet:
    return inst.texture_files()


@pytest.fixture(scope="module")
def tree() -> Iterator[inst.Model]:
    flower = {"texture": "leaf_oak.png", "alpha": True, "color": [1, 1, 1, 1]}
    parts = (_bark(), _cards(4000, "leaves_oak"), _cards(400, "flower_x", 6))
    with pytest.MonkeyPatch.context() as patch:
        patch.setitem(inst.MATERIALS, "flower_x", flower)
        yield inst.Model("oakish", parts, licence="CC0", source="test")


@pytest.fixture(scope="module")
def made(tree: inst.Model, textures: inst.TextureSet) -> inst.Model:
    out = inst.middle_model(tree, textures)
    assert out is not None
    return out


def test_it_is_light_and_keeps_the_materials(tree: inst.Model, made: inst.Model) -> None:
    assert made.name == "oakish_middle"
    assert [q.name for q in made.parts] == [q.name for q in tree.parts]
    count = {q.name: len(q.indices) // 3 for q in made.parts}
    # cards enlarged too much at first (4,000 of them thinned to 500), so it gets the most
    assert count["leaves_oak"] == middle.MOST_CARD_TRIANGLES
    assert count["bark"] <= middle.BRANCH_TRIANGLES
    assert count["flower_x"] == 180  # the leaves' share, 1,800 of 8,000, of 800
    for q in made.parts:
        assert np.isfinite(q.positions).all()
        assert q.indices.max() < len(q.positions) == len(q.normals) == len(q.uvs)
        assert np.linalg.norm(q.normals, axis=1) == pytest.approx(1, abs=1e-3)


def test_the_crown_and_the_bare_tree_cover_what_they_did(
    tree: inst.Model, made: inst.Model, textures: inst.TextureSet
) -> None:
    cut = middle.cutouts(textures.files, inst.MATERIALS)
    full, light = (middle.cover(m.parts[:1], cut).sum() for m in (tree, made))
    assert light / full == pytest.approx(1, abs=0.05)
    # the crown with its branches, without the flowers: matched over two distances at once
    share = [
        middle.cover(made.parts[:2], cut, d).sum() / middle.cover(tree.parts[:2], cut, d).sum()
        for d in middle.CROWN_DISTANCES_M
    ]
    assert np.mean(share) == pytest.approx(1, abs=0.05)
    assert middle.CROWN_COVER[0] <= min(share) and max(share) <= middle.CROWN_COVER[1]
    assert made.bounds[1][1] <= tree.bounds[1][1] + 1e-3  # no taller


def test_the_cover_is_worked_out_in_batches(
    tree: inst.Model, textures: inst.TextureSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A full crown has tens of millions of points: held at once they took 7 GB."""
    cut = middle.cutouts(textures.files, inst.MATERIALS)
    parts = [q for q in tree.parts if q.name in inst.MATERIALS]
    whole = middle.cover(parts, cut, 60.0)
    at_once: list[int] = []
    across = middle._across

    def counted(a, tri, k, u, v):
        at_once.append(len(k))
        return across(a, tri, k, u, v)

    monkeypatch.setattr(middle, "_across", counted)
    monkeypatch.setattr(middle, "_BATCH", 5000)
    assert (middle.cover(parts, cut, 60.0) == whole).all()
    assert max(at_once) == 5000 and len(at_once) > 20


def test_leaves_vanish_from_cards_seen_small_or_at_a_slant() -> None:
    """As a graphics card draws them, from smaller versions of the picture."""
    stripes = np.zeros((64, 64), dtype=np.uint8)
    stripes[:, ::4] = 255  # a quarter of the card, in lines one texel wide

    def card(turn: float) -> inst.Part:
        x, z = np.cos(turn), np.sin(turn)
        p = np.array([[-x, 4, -z], [x, 4, z], [x, 6, z], [-x, 6, -z]])
        uv = [[0, 0], [1, 0], [1, 1], [0, 1]]
        return _part("leaves_oak", p, np.tile([-z, 0, x], (4, 1)), uv, [[0, 1, 2], [0, 2, 3]])

    def seen(turn: float, distance_m: float) -> float:
        return float(middle.cover([card(turn)], lambda _: stripes, distance_m)[0].sum())

    assert seen(0.0, 5.0) > 0
    assert seen(0.0, 90.0) == 0  # a texel is smaller than a pixel: the lines blur away
    assert seen(1.4, 20.0) == 0 < seen(0.0, 20.0)


def test_cards_that_all_hang_one_way_keep_the_model_whole(textures: inst.TextureSet) -> None:
    """Their repeated pictures would line up in rows over the crown."""
    cards = _cards(4000, "leaves_oak")
    flat = cards.positions.reshape(-1, 4, 3)
    centre = flat.mean(axis=1, keepdims=True)
    corners = np.array([[-1, 1, 0], [1, 1, 0], [1, -1, 0], [-1, -1, 0]]) * 0.17
    hung = _part("leaves_oak", (centre + corners).reshape(-1, 3), cards.normals, cards.uvs,
                 cards.indices.reshape(-1, 3))  # fmt: skip
    assert middle._hangs_one_way(hung) and not middle._hangs_one_way(cards)
    tree = inst.Model("hung", (_bark(), hung), licence="CC0", source="test")
    assert inst.middle_model(tree, textures) is None


def test_tiers_that_blur_are_told_from_tiers_kept_and_from_even_crowns() -> None:
    d = middle.TIER_DISTANCE_M
    rows = int(10 / (d * middle._PIXEL))
    y = np.arange(rows) * d * middle._PIXEL  # metres
    even = np.ones((1, rows, 40)) * 0.5
    tiered = even * (1 + np.sign(np.sin(2 * np.pi * y / 0.8)))[None, :, None]
    assert middle.tiers_blur(tiered, even, d)
    assert middle.tiers_blur(tiered, 0.7 * tiered + 0.3 * even, d)
    assert not middle.tiers_blur(tiered, 0.9 * tiered + 0.1 * even, d)
    assert not middle.tiers_blur(tiered, tiered, d)
    assert not middle.tiers_blur(even, tiered, d)  # no tiers to lose


def test_a_tree_that_loses_its_leaves_among_its_branches_stays_whole(
    tree: inst.Model, textures: inst.TextureSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    assert inst.middle_model(tree, textures) is not None
    monkeypatch.setattr(middle, "LEAVES_KEPT", 9.0)
    assert inst.middle_model(tree, textures) is None


def test_a_crown_too_thin_or_dense_near_or_far_keeps_the_model_whole(
    textures: inst.TextureSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    dense = inst.Model("dense", (_bark(), _cards(4000, "leaves_oak")), licence="CC0", source="test")
    monkeypatch.setattr(middle, "CROWN_COVER", (0.9999, 1.0001))
    assert inst.middle_model(dense, textures) is None


def test_a_crown_of_cards_that_would_get_far_too_large_keeps_the_model_whole(
    textures: inst.TextureSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    dense = inst.Model("dense", (_bark(), _cards(4000, "leaves_oak")), licence="CC0", source="test")
    monkeypatch.setattr(middle, "MOST_CROWN_ENLARGED", 1.1)
    assert inst.middle_model(dense, textures) is None


def test_it_is_the_same_every_time(
    tree: inst.Model, made: inst.Model, textures: inst.TextureSet
) -> None:
    again = inst.middle_model(tree, textures)
    assert again is not None
    assert inst.library_model(again).blob == inst.library_model(made).blob


def test_a_light_model_is_its_own(textures: inst.TextureSet) -> None:
    m = inst.Model("small", (_bark(3), _cards(500, "leaves_oak")), licence="CC0", source="test")
    assert m.triangles <= inst.MIDDLE_MAX_TRIANGLES
    assert inst.middle_model(m, textures) is None


def test_branches_that_are_not_rings_are_simplified(textures: inst.TextureSet) -> None:
    bark = _bark(24)
    order = np.random.default_rng(1).permutation(len(bark.positions))
    where = np.argsort(order)
    loose = _part(
        "bark", bark.positions[order], bark.normals[order], bark.uvs[order], where[bark.indices]
    )
    assert len(middle._tubes(bark)[0]) == 24 and middle._tubes(bark)[1] is None
    assert middle._tubes(loose)[0] == []
    m = inst.Model("loose", (loose, _cards(3000, "leaves_oak")), licence="CC0", source="test")
    out = inst.middle_model(m, textures)
    assert out is not None
    assert 0 < len(out.parts[0].indices) < len(loose.indices)


def test_one_odd_piece_leaves_the_other_branches_to_the_ring_rule() -> None:
    bark = _bark(6)
    odd = _cards(2, "bark")
    both = middle._joined(bark, [bark, odd])
    tubes, left = middle._tubes(both)
    assert len(tubes) == 6
    assert left is not None and len(left.indices) == len(odd.indices)


def test_solid_stems_are_not_thinned_as_cards(textures: inst.TextureSet) -> None:
    stems = _bark(30, name="leaves_succulent")
    m = inst.Model("cactus", (stems,), licence="CC0", source="test")
    out = inst.middle_model(m, textures)
    assert out is not None and out.triangles < m.triangles
    none = middle.cutouts(textures.files, inst.MATERIALS)
    a, b = (middle.cover(x.parts, none) for x in (m, out))
    assert abs(a - b).sum() / a.sum() < 0.35  # the stems are still where they were


def test_a_version_that_saves_little_is_not_made(
    textures: inst.TextureSet, monkeypatch: pytest.MonkeyPatch, tree: inst.Model
) -> None:
    monkeypatch.setattr(middle, "MOST_KEPT", 0.01)
    assert inst.middle_model(tree, textures) is None


def test_normals_stay_unit_length_where_faces_cancel_out() -> None:
    """Two faces back to back leave a vertex no direction of its own: glTF wants unit
    normals, so it takes the model's (jacaranda's bark had six at zero)."""
    pos = np.array(
        [[0, 0, 0], [1, 0, 0], [0, 1, 0]] + [[k, 5, j] for k in range(6) for j in (0, 1)],
        np.float32,
    )
    strip = [(k, k + 1, k + 2) for k in range(3, 13)]
    tri = np.array([(0, 1, 2), (0, 2, 1), *strip], np.uint32)
    nrm = np.tile(np.array([[0.0, 1.0, 0.0]], np.float32), (len(pos), 1))
    q = inst.Part("bark", pos, nrm, np.zeros((len(pos), 2), np.float32), tri.ravel())
    out = middle.simplified(q, len(tri) - 2)
    assert np.allclose(np.linalg.norm(out.normals, axis=1), 1.0, atol=1e-3)


def _whole_cards(n: int, width: float, length: float) -> inst.Part:
    """``n`` upright cards in a row, each showing one whole picture."""
    corner = np.array([[-0.5, 0.0], [0.5, 0.0], [0.5, 1.0], [-0.5, 1.0]])
    pos = np.concatenate(
        [
            np.c_[corner[:, 0] * width, 5 + corner[:, 1] * length, np.full(4, k * 0.5)]
            for k in range(n)
        ]
    )
    uv = np.tile([[0.0, 1.0], [1.0, 1.0], [1.0, 0.0], [0.0, 0.0]], (n, 1))
    tri = np.concatenate([np.array([0, 1, 2, 0, 2, 3]) + 4 * k for k in range(n)])
    return inst.Part(
        "leaves_x",
        pos.astype(np.float32),
        np.tile([0.0, 1.0, 0.0], (4 * n, 1)).astype(np.float32),
        uv.astype(np.float32),
        tri.astype(np.uint32),
    )


def _leaf_m(q: inst.Part) -> tuple[float, float]:
    """The width and length (m) of one whole picture on the part's first card."""
    p, t = q.positions[q.indices[:3]], q.uvs[q.indices[:3]]
    wide = float(np.linalg.norm(p[1] - p[0]) / abs(t[1, 0] - t[0, 0]))
    return wide, float(np.linalg.norm(p[2] - p[1]) / abs(t[2, 1] - t[1, 1]))


@pytest.mark.parametrize("scale", [1.0, 1.4, 2.0, 2.4, 3.0])
def test_leaves_keep_their_size_on_a_larger_card(scale: float) -> None:
    q = _whole_cards(8, 1.0, 1.0)
    out = middle.thin_cards(q, 0.5)(scale)
    low = q.positions[:, 1].max() - out.positions[:, 1].min()
    assert low == pytest.approx(0.5 + scale / 2, abs=0.01)  # the card grew downwards in full
    wide, _ = _leaf_m(out)
    assert 0.7 < wide < 1.45  # its picture did not
    assert np.allclose(out.uvs % 1.0, 0.0)  # whole pictures only


def test_blades_get_wider_and_never_longer() -> None:
    q = _whole_cards(18, 0.1, 1.0)
    out = middle.thin_cards(q, 0.25)(1.5)
    size = np.ptp(out.positions[:4], axis=0)
    assert size[0] == pytest.approx(0.225, abs=0.01) and size[1] == pytest.approx(1.0, abs=0.01)
    # one leaf a blade: side by side they would close up to a plate
    assert np.ptp(out.uvs[:4], axis=0) == pytest.approx([1.0, 1.0])
    # more of them stay than of other leaves
    assert len(out.indices) / len(q.indices) == pytest.approx(0.25 * middle.BLADE_SHARE, abs=0.06)


def test_blades_that_would_get_far_too_wide_keep_the_model_whole(
    textures: inst.TextureSet, monkeypatch: pytest.MonkeyPatch
) -> None:
    long = _cards(4000, "leaves_oak")
    centre = np.repeat(long.positions.reshape(-1, 4, 3).mean(axis=1), 4, axis=0)
    axis = np.repeat(long.positions[1::4] - long.positions[0::4], 4, axis=0)
    axis /= np.linalg.norm(axis, axis=1, keepdims=True)
    off = long.positions - centre
    pos = centre + off + 4 * axis * (off * axis).sum(axis=1, keepdims=True)
    blades = inst.Part(long.name, pos.astype(np.float32), long.normals, long.uvs, long.indices)
    model = inst.Model("strappy", (_bark(), blades), licence="CC0", source="test")
    monkeypatch.setattr(middle, "WIDEST_BLADE", 1.05)
    assert inst.middle_model(model, textures) is None
    monkeypatch.setattr(middle, "WIDEST_BLADE", 50.0)
    out = inst.middle_model(model, textures)
    assert out is not None and out.triangles < model.triangles


def test_a_crown_that_keeps_every_card_is_left_as_it_is(textures: inst.TextureSet) -> None:
    crown = _cards(300, "leaves_oak")
    model = inst.Model("sparse", (_bark(40), crown), licence="CC0", source="test")
    out = inst.middle_model(model, textures)
    assert out is not None and out.triangles < model.triangles
    assert np.array_equal(out.parts[1].positions, crown.positions)


@pytest.mark.parametrize(("middle_y", "strips"), [(5.5, 1), (5.9, 2)])
def test_a_blade_becomes_one_strip_or_two_where_it_bends_over(middle_y: float, strips: int) -> None:
    rows = np.array([[0.0, 5.0], [0.4, middle_y], [0.8, 5.8]])  # out and up
    pos = np.array([[x, y, z] for x, y in rows for z in (-0.05, 0.05)], dtype=np.float32)
    uv = np.array([[u, 1 - r / 2] for r in range(3) for u in (0.0, 1.0)], dtype=np.float32)
    tri = np.array([[b, b + 1, b + 3, b, b + 3, b + 2] for b in (0, 2)], dtype=np.uint32)
    up = np.tile([0.0, 1.0, 0.0], (6, 1)).astype(np.float32)
    out = middle.thin_cards(inst.Part("leaves_x", pos, up, uv, tri.ravel()), 1.0)(1.0)
    assert len(out.indices) == 6 * strips
    want = pos if strips == 2 else pos[[0, 1, 4, 5]]
    assert {tuple(p) for p in out.positions.round(2)} == {tuple(p) for p in want.round(2)}
    a, b, c = out.positions[out.indices[:3]]
    assert np.cross(b - a, c - a)[1] > 0  # still faces the way its normals do


def test_a_rosette_is_thinned_leaf_by_leaf() -> None:
    """Leaves that meet at the foot are one connected piece, but not one card."""
    n, rows = 12, 5
    pos, uv, tri = [], [], []
    for k in range(n):
        a = 2 * np.pi * k / n
        out, side = np.array([np.cos(a), 0.0, np.sin(a)]), np.array([-np.sin(a), 0.0, np.cos(a)])
        for r in range(rows):
            t = r / (rows - 1)
            for s in (-0.5, 0.5):
                pos.append([0.0, 5.0, 0.0] + out * t + side * s * 0.6 * min(1.0, 4 * t))
                uv.append([s + 0.5, 1 - t])
        o = 2 * rows * k
        for r in range(rows - 1):
            b = o + 2 * r
            tri += [[b, b + 1, b + 3], [b, b + 3, b + 2]]
    q = inst.Part(
        "leaves_x",
        np.array(pos, dtype=np.float32),
        np.tile([0.0, 1.0, 0.0], (len(pos), 1)).astype(np.float32),
        np.array(uv, dtype=np.float32),
        np.array(tri, dtype=np.uint32).ravel(),
    )
    out_part = middle.thin_cards(q, 0.5)(1.0)
    assert len(out_part.indices) == len(q.indices) // 2
