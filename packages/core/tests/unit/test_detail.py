# SPDX-License-Identifier: AGPL-3.0-or-later
"""The generated tiling detail maps and their use by the stages (ADR 0110)."""

from __future__ import annotations

import copy
import io
import json
from pathlib import Path
from typing import Any

import jsonschema
import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles import detail
from three_dgeo_tiles.gltf.writer import MaterialSpec
from three_dgeo_tiles.style import PRESETS

STYLES = Path(__file__).resolve().parents[4] / "styles"
GROUND = {"period_m": 2.0, "relief_m": 0.005, "px": 64, "self_lit": [0.39, 0.34, 0.27]}
ROAD = {"period_m": 1.0, "relief_m": 0.002, "px": 64, "speckle": 0.06}


def _rgb(png: bytes) -> np.ndarray:
    return np.asarray(Image.open(io.BytesIO(png)).convert("RGB"), dtype=np.float64)


def test_noise_wraps_and_is_deterministic() -> None:
    a = detail.tiling_noise(64, 8, seed=3)
    assert a.shape == (64, 64) and a.dtype == np.float32
    assert np.array_equal(a, detail.tiling_noise(64, 8, seed=3))
    assert not np.array_equal(a, detail.tiling_noise(64, 8, seed=4))
    assert a.min() >= -1.0 and a.max() <= 1.0
    # the step across the seam is no larger than the steps inside the map
    inside = max(np.abs(np.diff(a, axis=1)).max(), np.abs(np.diff(a, axis=0)).max())
    assert np.abs(a[:, 0] - a[:, -1]).max() <= inside + 1e-6
    assert np.abs(a[0, :] - a[-1, :]).max() <= inside + 1e-6
    with pytest.raises(ValueError, match="multiple"):
        detail.tiling_noise(64, 7, seed=0)


def test_grain_is_standardised() -> None:
    g = detail.grain(64, seed=1)
    assert abs(float(g.mean())) < 1e-5 and abs(float(g.std()) - 1.0) < 1e-4


def test_normal_map_is_unit_length_and_small() -> None:
    png = detail.normal_map_png(64, 2.0, 0.005, 0)
    assert png == detail.normal_map_png(64, 2.0, 0.005, 0)
    assert len(png) < 8_000  # every tile carries a copy
    rgb = _rgb(png)
    assert rgb.shape == (64, 64, 3)
    n = rgb / 255 * 2 - 1
    np.testing.assert_allclose(np.linalg.norm(n, axis=2), 1.0, atol=0.02)
    assert (n[..., 2] > 0.5).all()  # every normal points out of the surface
    assert abs(n[..., 0].mean()) < 0.01 and abs(n[..., 1].mean()) < 0.01
    flat = _rgb(detail.normal_map_png(64, 2.0, 0.0, 0))
    assert (flat == (128, 128, 255)).all()
    steeper = _rgb(detail.normal_map_png(64, 2.0, 0.02, 0)) / 255 * 2 - 1
    assert steeper[..., 0].std() > 2 * n[..., 0].std()


def test_normal_map_follows_the_gltf_convention(monkeypatch: pytest.MonkeyPatch) -> None:
    """Red is +U (right); green is up the image, towards row 0."""
    px = 64
    ramp = np.sin(2 * np.pi * (np.arange(px) + 0.5) / px).astype(np.float32)

    def make(h: np.ndarray) -> np.ndarray:
        monkeypatch.setattr(detail, "grain", lambda _px, _seed: h)
        return _rgb(detail.normal_map_png.__wrapped__(px, 1.0, 0.05, 0)) / 255 * 2 - 1

    right = make(np.tile(ramp, (px, 1)))  # height rises to the right at column 0
    assert right[:, 0, 0].max() < 0 and abs(right[:, 0, 1]).max() < 0.01
    down = make(np.tile(ramp[:, None], (1, px)))  # height rises down the image at row 0
    assert down[0, :, 1].min() > 0 and abs(down[0, :, 0]).max() < 0.01


def test_speckle_only_darkens_and_the_gain_restores_the_mean() -> None:
    rgb = _rgb(detail.speckle_png(64, 0.06, 0))
    assert (rgb[..., 0] == rgb[..., 1]).all() and (rgb[..., 0] == rgb[..., 2]).all()
    assert rgb.max() <= 255 and rgb.min() >= 255 * (1 - 0.12) - 1
    v = rgb[..., 0] / 255
    linear = np.where(v <= 0.04045, v / 12.92, ((v + 0.055) / 1.055) ** 2.4)
    gain = detail.speckle_gain(64, 0.06, 0)
    assert 1.0 < gain < 1.3
    assert gain * linear.mean() == pytest.approx(1.0)


def test_level_normals_east_tangents_and_repeats() -> None:
    n, t = detail.level_normals(5), detail.east_tangents(5)
    assert n.shape == (5, 3) and (n == (0.0, 1.0, 0.0)).all()
    assert t.shape == (5, 4) and (t == (1.0, 0.0, 0.0, 1.0)).all()
    # normal x tangent points north (-Z in glTF space), which is up a north-up image
    np.testing.assert_allclose(np.cross(n[0], t[0, :3]), (0.0, 0.0, -1.0))
    assert detail.repeats(256.0, 2.0) == 128.0
    assert detail.repeats(250.0, 3.0) == 83.0
    assert detail.repeats(1.0, 4.0) == 1.0


def test_terrain_detail_material() -> None:
    from three_dgeo_tiles.terrain.stage import detail_material

    m = detail_material(GROUND, 256.0, 512.0)
    assert m.name == "terrain" and m.textured and not m.unlit
    assert m.self_lit == (0.39, 0.34, 0.27)
    slot = m.normal_texture
    assert slot is not None and slot.scale == (128.0, 256.0) and slot.texcoord == 0
    assert slot.texture.repeat and slot.texture.mime == "image/png"
    assert slot.texture.data == detail.normal_map_png(64, 2.0, 0.005, 0)
    plain = detail_material({"period_m": 2.0, "relief_m": 0.005}, 256.0, 256.0)
    assert plain.self_lit is None


def test_road_detail_material_uv_and_colour() -> None:
    from three_dgeo_tiles.crs import make_anchor, vertical_transformer
    from three_dgeo_tiles.transport import stage as transport

    base = MaterialSpec("transport", roughness=0.95)
    m = transport.detail_material(base, ROAD)
    assert m.name == "transport-detail" and m.roughness == 0.95
    assert m.texture is not None and m.texture.repeat
    assert m.texture.data == detail.speckle_png(64, 0.06, 0)
    assert m.normal_texture is not None and m.normal_texture.scale is None
    assert m.normal_texture.texture.data == detail.normal_map_png(64, 1.0, 0.002, 1)
    no_speckle = transport.detail_material(base, {"period_m": 1.0, "relief_m": 0.002})
    assert no_speckle.texture is None and no_speckle.normal_texture is not None

    anchor = make_anchor(1571840.0, 5196544.0, vertical_transformer())
    xyz = np.array(
        [[anchor.x + 3.25, anchor.y - 2.0, 5.0], [anchor.x + 0.337, anchor.y + 7.0, 5.0]]
    )
    uv = transport.detail_uv(xyz, anchor, 1.0)
    np.testing.assert_allclose(uv[0], (3.25, 2.0))  # U east, V south, in periods
    np.testing.assert_allclose(uv[1], (0.34375, -7.0))  # rounded to 1/64
    np.testing.assert_allclose(transport.detail_uv(xyz, anchor, 2.0)[0], (1.625, 1.0))

    grey = (120, 124, 130, 255)
    lifted = transport.detail_colour(grey, ROAD)
    gain = detail.speckle_gain(64, 0.06, 0)
    assert lifted == (round(120 * gain), round(124 * gain), round(130 * gain), 255)
    assert transport.detail_colour(grey, {"period_m": 1.0, "relief_m": 0.002}) == grey
    assert transport.detail_colour((250, 250, 250, 255), ROAD)[:3] == (255, 255, 255)


def test_surface_glb_writes_tangents_only_with_a_normal_map(tmp_path: Path) -> None:
    from pygltflib import GLTF2

    from three_dgeo_tiles.crs import make_anchor, vertical_transformer
    from three_dgeo_tiles.surfaces import FeatureMesh, surface_glb
    from three_dgeo_tiles.transport import stage as transport

    x0, y0 = 1571840.0, 5196544.0
    tr = vertical_transformer()
    anchor = make_anchor(x0, y0, tr)
    tri = np.array([[0, 1, 2]])
    base = MaterialSpec("transport", roughness=0.95)
    grained = transport.detail_material(base, ROAD)

    def piece(fid: str, dx: float, material: MaterialSpec | None) -> FeatureMesh:
        xyz = np.array([[x0 + dx, y0, 5.0], [x0 + dx + 4, y0, 5.0], [x0 + dx, y0 + 4, 5.0]])
        uv = transport.detail_uv(xyz, anchor, 1.0) if material is grained else None
        row = {"feature_id": fid, "feature_type": "road"}
        return FeatureMesh(row, xyz, tri, (128, 128, 128, 255), uv=uv, material=material)

    path = tmp_path / "t.glb"
    surface_glb(
        path, [piece("a", 0, grained), piece("b", 10, None)], anchor, tr, base, "transport",
        ["feature_id"],
    )  # fmt: skip
    g = GLTF2.load_binary(str(path))
    by_name = {g.materials[p.material].name: p for m in g.meshes for p in m.primitives}
    assert set(by_name) == {"transport", "transport-detail"}
    plain, det = by_name["transport"], by_name["transport-detail"]
    assert plain.attributes.TANGENT is None and plain.attributes.TEXCOORD_0 is None
    assert det.attributes.TANGENT is not None and det.attributes.TEXCOORD_0 is not None
    mat = g.materials[det.material]
    assert mat.normalTexture is not None and mat.pbrMetallicRoughness.baseColorTexture is not None
    assert len(g.images) == 2  # the speckle and the normal map, once each


def _style(**sections: dict[str, Any]) -> dict[str, Any]:
    doc: dict[str, Any] = copy.deepcopy(json.loads((STYLES / "default.json").read_text()))
    for name, extra in sections.items():
        doc[name].update(extra)
    return doc


def test_style_schema_accepts_detail_and_no_style_sets_it() -> None:
    schema = json.loads((STYLES / "schema.json").read_text())
    # ADR 0155: the detailed preset turns the street detail on, so it is left out
    for path in sorted(p for p in STYLES.glob("*.json") if p.stem not in PRESETS):
        if path.name == "schema.json":
            continue
        doc = json.loads(path.read_text())
        assert "detail" not in doc.get("ground", {}), path.name  # off unless asked for
        assert "detail" not in doc.get("road", {}), path.name
    jsonschema.validate(_style(ground={"detail": GROUND}, road={"detail": ROAD}), schema)
    bad: list[dict[str, Any]] = [
        _style(ground={"detail": {"period_m": 2.0}}),  # relief_m is required
        _style(ground={"detail": {**GROUND, "self_lit": [0.2, 0.2, 1.5]}}),
        _style(ground={"detail": {**GROUND, "px": 100}}),
        _style(road={"detail": {**ROAD, "speckle": 0.9}}),
        _style(road={"detail": {**ROAD, "self_lit": [0.1, 0.1, 0.1]}}),  # ground only
    ]
    for doc in bad:
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)


def test_wave_normal_map_matches_the_ripple_texture() -> None:
    """ADR 0117: the water's normal map is the slope of its own ripple pattern."""
    from three_dgeo_tiles import textures

    png = detail.wave_normal_png(128, 24.0, 0.12, 0)
    assert png == detail.wave_normal_png(128, 24.0, 0.12, 0)
    assert len(png) < 30_000  # every water tile carries a copy
    n = _rgb(png) / 255 * 2 - 1
    assert n.shape == (128, 128, 3)
    np.testing.assert_allclose(np.linalg.norm(n, axis=2), 1.0, atol=0.02)
    assert (n[..., 2] > 0.5).all()
    assert abs(n[..., 0].mean()) < 0.01 and abs(n[..., 1].mean()) < 0.01  # it tiles
    assert (_rgb(detail.wave_normal_png(128, 24.0, 0.0, 0)) == (128, 128, 255)).all()
    # red falls where the ripple field rises to the east, green where it rises with the rows
    h = textures.water_waves(0, 256).reshape(128, 2, 128, 2).mean(axis=(1, 3))
    east = np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)
    rows = np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)
    assert np.corrcoef(east.ravel(), n[..., 0].ravel())[0, 1] < -0.95
    assert np.corrcoef(rows.ravel(), n[..., 1].ravel())[0, 1] < -0.95
    other = _rgb(detail.wave_normal_png(128, 24.0, 0.12, 1))
    assert (other != _rgb(png)).any()


def test_style_schema_accepts_water_waves_and_no_style_sets_them() -> None:
    schema = json.loads((STYLES / "schema.json").read_text())
    # ADR 0155: the detailed preset turns the street detail on, so it is left out
    for path in sorted(p for p in STYLES.glob("*.json") if p.stem not in PRESETS):
        if path.name != "schema.json":
            assert "waves" not in json.loads(path.read_text()).get("water", {}), path.name
    jsonschema.validate(_style(water={"waves": {"relief_m": 0.12, "roughness": 0.1}}), schema)
    jsonschema.validate(_style(water={"waves": {"relief_m": 0.12}}), schema)
    for waves in (
        {"roughness": 0.1},
        {"relief_m": 0.0},
        {"relief_m": 2.0},
        {"relief_m": 0.1, "x": 1},
    ):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(_style(water={"waves": waves}), schema)


#: pattern: (px, tile_m as the default style, a likely relief in metres)
ROOF_MAPS = {
    "corrugated": (128, 1.2, 0.02),
    "tile": (128, 1.2, 0.03),
    "membrane": (128, 4.0, 0.01),
    "gravel": (64, 2.0, 0.01),
}


@pytest.mark.parametrize("pattern", sorted(ROOF_MAPS))
def test_roof_normal_maps_are_unit_length_small_and_tile(pattern: str) -> None:
    px, tile_m, relief = ROOF_MAPS[pattern]
    png = detail.roof_normal_png(pattern, px, tile_m, relief, 0)
    assert png == detail.roof_normal_png(pattern, px, tile_m, relief, 0)
    assert len(png) < 6_000  # every building tile that uses the pattern carries a copy
    n = _rgb(png) / 255 * 2 - 1
    np.testing.assert_allclose(np.linalg.norm(n, axis=2), 1.0, atol=0.02)
    assert (n[..., 2] > 0.45).all()  # slopes are capped at 60 degrees
    assert n[..., :2].std() > 0.01
    flat = _rgb(detail.roof_normal_png(pattern, px, tile_m, 1e-9, 0)).astype(int)
    assert abs(flat - (128, 128, 255)).max() <= 1  # 127.5 rounds either way
    h = detail.roof_height(pattern, px, 0)
    assert h.min() >= 0 and h.max() <= 1 and h.max() - h.min() > 0.5


def test_corrugated_ribs_run_down_the_slope_and_tiles_step() -> None:
    rib = _rgb(detail.roof_normal_png("corrugated", 128, 1.2, 0.02, 0)) / 255 * 2 - 1
    assert abs(rib[..., 1]).max() < 0.01  # no slope along the ribs
    assert (rib[:, :, 0] == rib[:1, :, 0]).all()  # every row alike
    # six ribs: red changes sign twelve times across a row
    assert int((np.diff(np.sign(rib[0, :, 0])) != 0).sum()) in (11, 12)
    h = detail.roof_height("tile", 128, 0)
    # a tile rises towards its lower edge (down the image) and drops at the next course
    assert (np.diff(h[:32, 5]) > 0).sum() >= 29 and h[31, 5] - h[32, 5] > 0.5
    with pytest.raises(ValueError):
        detail.roof_height("thatch", 64, 0)


def test_uv_tangents_on_a_tilted_roof_face() -> None:
    """glTF: T is across N, and cross(N, T) * w points the way V falls."""
    from three_dgeo_tiles.buildings import roofs

    # a face pitched 30 degrees, falling to the east; counter-clockwise from above
    rise = np.tan(np.radians(30.0))
    tri = np.array([[[0.0, 0.0, 4 * rise], [4.0, 0.0, 0.0], [4.0, 6.0, 0.0]]])
    n = np.cross(tri[0, 1] - tri[0, 0], tri[0, 2] - tri[0, 0])
    n /= np.linalg.norm(n)
    assert n[2] > 0 and n[0] > 0
    uv = roofs.roof_uv(tri, np.array([1.0, 0.0]), 1.2)
    tan = detail.uv_tangents(tri[0], uv[0], np.tile(n, (3, 1)))
    assert tan.shape == (3, 4) and (tan == tan[0]).all()
    t, w = tan[0, :3].astype(float), float(tan[0, 3])
    assert abs(np.linalg.norm(t) - 1) < 1e-6 and abs(t @ n) < 1e-6 and w in (-1.0, 1.0)
    # U grows along T; V grows down the slope, so the bitangent points up the slope
    step = 0.01
    moved = roofs.roof_uv(tri + t * step, np.array([1.0, 0.0]), 1.2) - uv
    assert moved[0, 0, 0] > 0 and abs(moved[0, 0, 1]) < 1e-9
    b = np.cross(n, t) * w
    assert b[2] > 0 and b[0] < 0  # up the slope: rising, to the west
    moved = roofs.roof_uv(tri + b * step, np.array([1.0, 0.0]), 1.2) - uv
    assert moved[0, 0, 1] < 0 and abs(moved[0, 0, 0]) < 1e-9
    # mirrored texture coordinates flip the handedness, not the tangent's plane
    flipped = uv[0] * np.array([1.0, -1.0])
    assert detail.uv_tangents(tri[0], flipped, np.tile(n, (3, 1)))[0, 3] == -w
    # no UV area: still a unit tangent across the normal
    flat = detail.uv_tangents(tri[0], np.zeros((3, 2)), np.tile(n, (3, 1)))
    assert abs(flat[0, :3].astype(float) @ n) < 1e-6 and flat[0, 3] == 1.0


def test_style_schema_accepts_roof_relief_and_no_style_sets_it() -> None:
    schema = json.loads((STYLES / "schema.json").read_text())
    for path in sorted(STYLES.glob("*.json")):
        if path.name != "schema.json":
            rt = json.loads(path.read_text()).get("building", {}).get("roof_texture", {})
            assert "relief" not in rt, path.name

    def doc(relief: dict[str, Any]) -> dict[str, Any]:
        d = _style()
        d["building"]["roof_texture"]["relief"] = relief
        return d

    jsonschema.validate(doc({"corrugated": 0.02}), schema)
    jsonschema.validate(
        doc({"corrugated": 0.02, "tile": 0.03, "membrane": 0.01, "gravel": 0.01}), schema
    )
    for relief in ({}, {"corrugated": 0.0}, {"tile": 0.3}, {"thatch": 0.02}):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc(relief), schema)


def test_roof_relief_px_tunes_the_map_size() -> None:
    """The owner's request (hub #41, 25 Dec 2026): relief is an option that can be
    tuned for views very close to a roof."""
    from three_dgeo_tiles.buildings.stage import ROOF_NORMAL_PX, roof_normal_px, roof_textures

    schema = json.loads((STYLES / "schema.json").read_text())
    d = _style()
    rt = d["building"]["roof_texture"]
    assert "relief_px" not in rt
    assert {p: roof_normal_px(p, rt) for p in ROOF_NORMAL_PX} == dict(ROOF_NORMAL_PX)
    rt["relief"] = {"corrugated": 0.05, "gravel": 0.02}
    rt["relief_px"] = 256
    jsonschema.validate(d, schema)
    assert roof_normal_px("corrugated", rt) == 256 and roof_normal_px("gravel", rt) == 128
    tex = roof_textures(rt, 0.8)
    sizes = {
        p: Image.open(io.BytesIO(t.material.normal_texture.texture.data)).size
        for p, t in tex.items()
        if t.material.normal_texture is not None
    }
    assert sizes == {"corrugated": (256, 256), "gravel": (128, 128)}
    rt["relief_px"] = 100
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(d, schema)
