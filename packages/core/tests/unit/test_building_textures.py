"""Roof atlas and facade texture coordinates (ADR 0022)."""

from __future__ import annotations

import io

import numpy as np
import pytest
import rasterio
import shapely
from PIL import Image
from rasterio.transform import from_origin

from three_dgeo_tiles import textures
from three_dgeo_tiles.buildings import atlas
from three_dgeo_tiles.buildings.stage import _wall_uv


def _ortho(path, value=(200, 100, 50)):
    data = np.zeros((3, 200, 200), dtype=np.uint8)
    data[0, 50:100, 50:100], data[1, 50:100, 50:100], data[2, 50:100, 50:100] = value
    data[:, 60:70, 60:70] = 255  # a bright patch above the ceiling
    with rasterio.open(path, "w", driver="GTiff", width=200, height=200, count=3,
                       dtype="uint8", crs="EPSG:2193",
                       transform=from_origin(1000.0, 2000.0, 0.5, 0.5)) as d:  # fmt: skip
        d.write(data)
    return str(path)


def test_roof_rectangle_times_ceiling_is_the_ortho(tmp_path):
    path = _ortho(tmp_path / "o.tif")
    # Pixels 50..100 -> x 1025..1050, y 1975..1950.
    fp = shapely.box(1026.0, 1951.0, 1049.0, 1974.0)
    at = atlas.tile_atlas(path, [("b", fp), ("a", shapely.box(1100, 1900, 1101, 1901))],
                          margin_m=1.0, percentile=95, max_px=2048)  # fmt: skip
    assert set(at.placements) == {"a", "b"}
    ceiling = np.array(at.images["b"].ceiling[:3])
    # Per channel, floored at CEILING_MIN (64) so dark channels are not amplified.
    assert np.allclose(ceiling, (200, 100, 64), atol=1)
    img = np.asarray(Image.open(io.BytesIO(at.jpeg)).convert("RGB"), dtype=float)
    assert img.shape[:2] == (at.height, at.width)
    # Sample the centre of the roof through its UVs: atlas x ceiling ~ ortho.
    uv = at.uv("b", np.array([[1040.0, 1955.0]]))
    px = img[int(uv[0, 1] * at.height), int(uv[0, 0] * at.width)]
    assert np.allclose(px / 255 * ceiling, (200, 100, 50), atol=12)
    # Unplaced or unobserved roofs land in the white block.
    w = at.uv(None, np.zeros((2, 2)))
    assert np.allclose(img[int(w[0, 1] * at.height), int(w[0, 0] * at.width)], 255, atol=3)
    # Deterministic.
    again = atlas.tile_atlas(path, [("a", shapely.box(1100, 1900, 1101, 1901)), ("b", fp)],
                             margin_m=1.0, percentile=95, max_px=2048)  # fmt: skip
    assert again.jpeg == at.jpeg


def test_atlas_downsamples_to_fit(tmp_path):
    path = _ortho(tmp_path / "o.tif")
    fp = shapely.box(1000.0, 1900.0, 1100.0, 2000.0)  # 200 x 200 px with the margin clipped
    at = atlas.tile_atlas(path, [("b", fp)], margin_m=0.0, percentile=95, max_px=128)
    assert at.width <= 128 and at.height <= 128
    assert at.placements["b"].scale == 2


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
    assert len({im.tobytes() for im in imgs.values()}) == 3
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
    tx = Texturing(base.material, base.material, 3.0, 3.0, None, groups)  # type: ignore[arg-type]
    assert tx.wall_for("industrial")[0] == "walls-industrial"
    assert tx.wall_for("residential")[0] == "walls" and tx.wall_for(None)[1].bay_m == 3.0
    assert facade_group_of({"style_choices": '{"facade_group": "commercial"}'}) == "commercial"
    assert facade_group_of({}) is None
