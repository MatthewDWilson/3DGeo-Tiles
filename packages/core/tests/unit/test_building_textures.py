# SPDX-License-Identifier: AGPL-3.0-or-later
"""Procedural roofs (ADR 0031) and facade texture coordinates (ADR 0022)."""

from __future__ import annotations

import io

import numpy as np
import pytest
import shapely
from PIL import Image

from three_dgeo_tiles import textures
from three_dgeo_tiles.buildings import roofs
from three_dgeo_tiles.buildings.stage import _wall_uv

SPEC = {
    "flat": {"membrane": 0.7, "gravel": 0.3},
    "pitched": {"corrugated": 0.65, "tile": 0.35},
    "by_group": {"industrial": {"pitched": {"corrugated": 1.0}}},
}


def test_roof_textures_tile_and_are_deterministic() -> None:
    for p in textures.ROOF_PATTERNS:
        jpeg = textures.roof(p)
        assert jpeg == textures.roof(p)
        img = np.asarray(Image.open(io.BytesIO(jpeg))).astype(float)
        # Seamless: the wrap (last column to first) is no harsher than a typical step.
        wrap = np.abs(img[:, -1] - img[:, 0]).mean()
        inner = np.abs(np.diff(img, axis=1)).mean()
        assert wrap <= 3 * inner + 2, p
        assert 0.75 < textures.roof_mean(p) < 0.95, p
    assert len({textures.roof(p) for p in textures.ROOF_PATTERNS}) == 4
    with pytest.raises(ValueError):
        textures.roof("thatch")


def test_roof_pattern_by_slope_group_and_colour() -> None:
    grey = (120, 120, 120, 255)
    rng = np.random.default_rng(0)
    flat = {roofs.roof_pattern(rng, SPEC, 2.0, "other", grey) for _ in range(200)}
    assert flat == {"membrane", "gravel"}
    pitched = {roofs.roof_pattern(rng, SPEC, 30.0, "residential", grey) for _ in range(200)}
    assert pitched == {"corrugated", "tile"}
    # Reddish roofs: tile is more likely (x3), not certain.
    red = (150, 70, 50, 255)
    picks = [roofs.roof_pattern(rng, SPEC, 30.0, "residential", red) for _ in range(400)]
    share = picks.count("tile") / len(picks)
    assert 0.55 < share < 0.75  # 0.35*3 / (0.35*3 + 0.65) = 0.62
    # Industrial: tiles not allowed, so a reddish roof stays corrugated.
    assert roofs.roof_pattern(rng, SPEC, 30.0, "industrial", (150, 70, 50, 255)) == "corrugated"
    a = [roofs.roof_pattern(np.random.default_rng(7), SPEC, 2.0, "other", grey) for _ in range(3)]
    assert len(set(a)) == 1  # same seed, same choice


def test_roof_slope_and_uv_follow_the_face() -> None:
    # A 45-degree face sloping down towards +y (a gable side), in local metres.
    xyz = np.array([[0.0, 0.0, 10.0], [4.0, 0.0, 10.0], [4.0, 3.0, 7.0], [0.0, 3.0, 7.0]])
    tris = np.array([[0, 1, 2], [0, 2, 3]])
    assert roofs.roof_slope_deg(xyz, tris, np.array([True, True])) == pytest.approx(45.0)
    uv = roofs.roof_uv(xyz[tris], np.array([1.0, 0.0]), tile_m=1.0)
    # v runs down the slope along the face: 3 m across, 3*sqrt(2) m along the face.
    v = uv[..., 1]
    assert v.max() - v.min() == pytest.approx(3 * np.sqrt(2))
    u = uv[..., 0]
    assert u.max() - u.min() == pytest.approx(4.0)
    # A flat face follows the footprint's main axis.
    axis = roofs.main_axis(shapely.box(0, 0, 10, 2))
    assert abs(axis[0]) == pytest.approx(1.0)
    flat = np.array([[[0.0, 0.0, 5.0], [10.0, 0.0, 5.0], [10.0, 2.0, 5.0]]])
    fu = roofs.roof_uv(flat, axis, tile_m=2.0)
    assert np.ptp(fu[..., 0]) == pytest.approx(5.0)
    assert np.ptp(fu[..., 1]) == pytest.approx(1.0)


def test_wall_uv_metric_and_continuous():
    # A 6 m wide, 6 m high wall facing south, as two triangles.
    a, b, c, d = [0, 0, 10], [6, 0, 10], [6, 0, 16], [0, 0, 16]
    tris = np.array([[a, b, c], [a, c, d]], dtype=float)
    uv = _wall_uv(tris, base=10.0, bay_m=3.0, storey_m=3.0)
    span_u = np.ptp(uv[..., 0])
    assert np.isclose(span_u, 2.0)
    assert np.isclose(uv[0, 0, 1], 0.0) and np.isclose(uv[0, 2, 1], -2.0)
    # Shared vertices get identical coordinates in both triangles.
    assert np.allclose(uv[0, 0], uv[1, 0]) and np.allclose(uv[0, 2], uv[1, 1])


def test_facade_texture_deterministic_and_bright():
    b = textures.facade()
    assert b == textures.facade.__wrapped__()
    img = np.asarray(Image.open(io.BytesIO(b)).convert("L"), dtype=float) / 255
    assert img.shape == (256, 256)
    assert img.mean() > 0.75 and img.min() < 0.6  # light wall, darker window
    # Bottom rows (floor of the storey) are wall, not window.
    assert img[-20:].mean() > 0.9


def test_facade_patterns_differ_and_tile() -> None:
    """ADR 0029: glazed (commercial) and cladding (industrial) facades."""
    imgs = {
        p: np.asarray(Image.open(io.BytesIO(textures.facade(window=0.5, pattern=p))).convert("L"),
                      dtype=float) / 255
        for p in textures.FACADE_PATTERNS
    }  # fmt: skip
    assert len({im.tobytes() for im in imgs.values()}) == len(textures.FACADE_PATTERNS)
    glazed, cladding = imgs["glazed"], imgs["cladding"]
    assert glazed.mean() < imgs["punched"].mean()  # more glass
    # cladding: vertical ribs, so columns vary much more than rows (below the windows)
    body = cladding[60:-20]  # between the window strip (top) and the base course
    assert body.mean(axis=0).std() > 5 * body.mean(axis=1).std()
    for im in imgs.values():  # seamless enough to repeat: edges match within JPEG noise
        assert np.abs(im[:, 0] - im[:, -1]).mean() < 0.05
    with pytest.raises(ValueError, match="pattern"):
        textures.facade(pattern="brick")


def test_wall_textures_by_group() -> None:
    from three_dgeo_tiles.buildings.stage import Texturing, facade_group_of, wall_textures

    ind_cfg = {"pattern": "cladding", "bay_m": 6.0, "storey_m": 6.0}
    ft = {"seed": 0, "bay_m": 3.0, "storey_m": 3.0, "window": 0.38, "contrast": 0.5,
          "by_group": {"industrial": ind_cfg}}  # fmt: skip
    base, groups = wall_textures(ft, 0.9)
    assert base.material.name == "buildings-walls" and base.bay_m == 3.0
    assert base.material.texture is not None
    assert base.material.texture.data == textures.facade()  # unchanged default texture
    ind = groups["industrial"]
    assert ind.material.name == "buildings-walls-industrial" and ind.storey_m == 6.0
    assert ind.material.texture is not None
    assert ind.material.texture.data == textures.facade(window=0.38, pattern="cladding")
    tx = Texturing(base.material, base.material, 3.0, 3.0, groups)
    assert tx.wall_for("industrial")[0] == "walls-industrial"
    assert tx.wall_for("residential")[0] == "walls" and tx.wall_for(None)[1].bay_m == 3.0
    assert facade_group_of({"style_choices": '{"facade_group": "commercial"}'}) == "commercial"
    assert facade_group_of({}) is None


def test_facade_variants_and_jitter() -> None:
    from three_dgeo_tiles.buildings.stage import facade_variants, wall_textures
    from three_dgeo_tiles.style import jitter_colour, pick_variant

    ft = {"seed": 0, "bay_m": 3.0, "storey_m": 3.0, "window": 0.38, "contrast": 0.5,
          "variants": [{"weight": 0.7}, {"weight": 0.3, "window": 0.6, "window_h": 0.4}],
          "by_group": {"industrial": {"pattern": "cladding", "bay_m": 6.0}}}  # fmt: skip
    res = facade_variants(ft, "residential")
    assert [v["window"] for v in res] == [0.38, 0.6] and res[1]["window_h"] == 0.4
    assert res[0]["seed"] != res[1]["seed"]
    ind = facade_variants(ft, "industrial")  # the shared variants over the group's texture
    assert all(v["pattern"] == "cladding" and v["bay_m"] == 6.0 for v in ind)
    _, groups = wall_textures(ft, 0.9)
    assert {"residential-v0", "residential-v1", "industrial", "industrial-v1"} <= set(groups)
    assert (
        groups["residential-v0"].material.texture.data
        != groups["residential-v1"].material.texture.data
    )  # type: ignore[union-attr]
    # Window height changes the punched texture.
    assert textures.facade(window_h=0.3) != textures.facade()
    # Jitter: deterministic per seed, bounded, and different between buildings.
    a = jitter_colour(np.random.default_rng(1), "#c8b090", {"lightness": 0.05, "hue_deg": 6})
    assert a == jitter_colour(
        np.random.default_rng(1), "#c8b090", {"lightness": 0.05, "hue_deg": 6}
    )
    many = {
        jitter_colour(np.random.default_rng(i), "#c8b090", {"lightness": 0.05}) for i in range(20)
    }
    assert len(many) > 10
    rgb = [int(a[i : i + 2], 16) for i in (1, 3, 5)]
    assert all(abs(x - y) <= 0.05 * 255 + 30 for x, y in zip(rgb, (200, 176, 144), strict=True))
    picks = [
        pick_variant(np.random.default_rng(i), [{"weight": 0.9}, {"weight": 0.1}])
        for i in range(300)
    ]
    assert 0.8 < picks.count(0) / 300 < 0.97


def test_glass_roof_is_a_look_only_pattern() -> None:
    """The glass roof is drawn like the other roof patterns but is never one of the
    style's weighted patterns: only a look's roof material gives it."""
    assert textures.LOOK_ROOF_PATTERNS == ("glass",)
    assert "glass" not in textures.ROOF_PATTERNS
    jpeg = textures.roof("glass")
    assert jpeg == textures.roof("glass") and jpeg[:2] == b"\xff\xd8"
    assert jpeg not in {textures.roof(p) for p in textures.ROOF_PATTERNS}
    assert 0.75 < textures.roof_mean("glass") < 0.95
