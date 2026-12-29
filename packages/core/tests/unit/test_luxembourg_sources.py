# SPDX-License-Identifier: AGPL-3.0-or-later
"""Luxembourg (ADR 0042): udata and tiles3d adapters, b3dm buildings, zipped tiles."""

from __future__ import annotations

import json
import struct
import zipfile
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.buildings.official import covered_share, decode_tile, load_entry
from three_dgeo_tiles.prepare.lidar import lidar_inputs
from three_dgeo_tiles.sources.base import CoverageError
from three_dgeo_tiles.sources.tiles3d import cache_folder, leaf_contents
from three_dgeo_tiles.sources.udata import (
    ChecksumMismatchError,
    _one,
    publisher_checksum,
    resource_id,
    verify_publisher_checksum,
)


@pytest.fixture
def lu(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "lu")


# ------------------------------------------------------------------------- udata


def test_udata_resource_helpers(tmp_path: Path) -> None:
    assert resource_id("https://data.public.lu/fr/datasets/r/8d2e5ac7-f1c8/") == "8d2e5ac7-f1c8"
    res = {"checksum": {"type": "SHA1", "value": "ABC"}}
    assert publisher_checksum(res) == "sha1:abc"
    assert publisher_checksum({"checksum": None}) is None
    f = tmp_path / "x.bin"
    f.write_bytes(b"hello")
    verify_publisher_checksum(f, "sha1:aaf4c61ddcc5e8a2dabede0f3b482cd9aea9434d")
    with pytest.raises(ChecksumMismatchError):
        verify_publisher_checksum(f, "md5:" + "0" * 32)
    resources = [{"title": "mnt-cog-lidar2024.tif"}, {"title": "mns-cog-lidar2024.tif"}]
    assert _one(resources, r"^mnt-cog", "t")["title"] == "mnt-cog-lidar2024.tif"
    with pytest.raises(CoverageError, match="2 resources"):
        _one(resources, r"cog", "t")


# ----------------------------------------------------------------------- tiles3d


def _region(w: float, s: float, e: float, n: float) -> dict[str, Any]:
    r = [np.radians(v) for v in (w, s, e, n)]
    return {"boundingVolume": {"region": [*r, 0.0, 100.0]}}


def test_tiles3d_follows_external_tilesets_only_where_needed() -> None:
    docs = {
        "https://t.test/tileset.json": {
            "root": {
                **_region(5.0, 49.0, 7.0, 51.0),
                "children": [
                    {**_region(6.0, 49.5, 6.2, 49.7), "content": {"uri": "11/a.json"}},
                    {**_region(5.0, 50.5, 5.2, 50.7), "content": {"uri": "11/far.json"}},
                ],
            }
        },
        "https://t.test/11/a.json": {
            "root": {
                **_region(6.0, 49.5, 6.2, 49.7),
                "content": {"uri": "../15/coarse.b3dm"},
                "children": [
                    {**_region(6.10, 49.60, 6.12, 49.62), "content": {"uri": "../17/in.b3dm"}},
                    {**_region(6.18, 49.68, 6.20, 49.70), "content": {"uri": "../17/out.b3dm"}},
                ],
            }
        },
    }
    fetched: list[str] = []

    def fetch(url: str) -> dict[str, Any]:
        fetched.append(url)
        return docs[url]

    extents: list[shapely.Geometry] = []
    area = shapely.box(6.11, 49.61, 6.115, 49.615)
    got = leaf_contents(fetch, "https://t.test/tileset.json", area, [10], extents)
    assert [u for u, _ in got] == ["https://t.test/17/in.b3dm"]  # leaves only
    assert "https://t.test/11/far.json" not in fetched
    assert len(extents) == 1 and extents[0].contains(area)  # the external root's region


# -------------------------------------------------------------- b3dm buildings


def _b3dm(points_h: np.ndarray, batch: np.ndarray, props: dict[str, Any]) -> bytes:
    """A b3dm with one primitive whose vertices are ECEF ``points_h`` (lon, lat, h)."""
    ecef = crs.geodetic_to_ecef(points_h[:, 0], points_h[:, 1], points_h[:, 2])
    rtc = ecef.mean(axis=0)
    local = ecef - rtc
    yup = np.column_stack([local[:, 0], local[:, 2], -local[:, 1]]).astype("<f4")
    bid = batch.astype("<u2")
    idx = np.arange(len(yup), dtype="<u2")
    binary = yup.tobytes() + bid.tobytes() + idx.tobytes()
    n = len(yup)
    gltf = {
        "asset": {"version": "2.0"},
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0}],
        "meshes": [{"primitives": [{"attributes": {"POSITION": 0, "_BATCHID": 1}, "indices": 2}]}],
        "buffers": [{"byteLength": len(binary)}],
        "bufferViews": [
            {"buffer": 0, "byteOffset": 0, "byteLength": 12 * n},
            {"buffer": 0, "byteOffset": 12 * n, "byteLength": 2 * n},
            {"buffer": 0, "byteOffset": 14 * n, "byteLength": 2 * n},
        ],
        "accessors": [
            {"bufferView": 0, "componentType": 5126, "count": n, "type": "VEC3"},
            {"bufferView": 1, "componentType": 5123, "count": n, "type": "SCALAR"},
            {"bufferView": 2, "componentType": 5123, "count": n, "type": "SCALAR"},
        ],
    }
    j = json.dumps(gltf).encode()
    j += b" " * (-len(j) % 4)
    binary += b"\0" * (-len(binary) % 4)
    glb = (
        struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(binary))
        + struct.pack("<I4s", len(j), b"JSON")
        + j
        + struct.pack("<I4s", len(binary), b"BIN\0")
        + binary
    )
    ft = json.dumps({"BATCH_LENGTH": int(batch.max()) + 1, "RTC_CENTER": rtc.tolist()}).encode()
    ft += b" " * (-(28 + len(ft)) % 8)
    bt = json.dumps(props).encode()
    bt += b" " * (-(28 + len(ft) + len(bt)) % 8)
    header = struct.pack(
        "<4sIIIIII", b"b3dm", 1, 28 + len(ft) + len(bt) + len(glb), len(ft), 0, len(bt), 0
    )
    return header + ft + bt + glb


@pytest.mark.usefixtures("lu")
def test_tiles3d_cache_folder_never_none() -> None:
    url = "https://example.org/3d/tileset.json"
    assert cache_folder({"tileset_url": url, "tileset_version": "2024-05"}) == "2024-05"
    unversioned = cache_folder({"tileset_url": url, "tileset_version": None})
    assert unversioned == cache_folder({"tileset_url": url})
    assert unversioned.startswith("url-") and len(unversioned) == 16
    assert unversioned != cache_folder({"tileset_url": url + "?v=2", "tileset_version": None})


def test_b3dm_buildings_keep_orthometric_heights() -> None:
    to_geo = crs.to_projected("EPSG:4326")
    # Two triangles of one building and one of another, in LUREF metres with NG95 H.
    xyh = np.array(
        [
            [77300.0, 75100.0, 300.0], [77310.0, 75100.0, 300.0], [77310.0, 75110.0, 312.5],
            [77300.0, 75100.0, 300.0], [77310.0, 75110.0, 312.5], [77300.0, 75110.0, 312.5],
            [77400.0, 75200.0, 280.0], [77405.0, 75200.0, 280.0], [77405.0, 75205.0, 290.0],
        ]
    )  # fmt: skip
    lon, lat = to_geo.transform(xyh[:, 0], xyh[:, 1], direction="INVERSE")
    batch = np.array([0, 0, 0, 0, 0, 0, 1, 1, 1])
    props = {"attributes": [{"Building_id": "A", "ZMax": "312.5"}, {"Building_id": "B"}]}
    data = _b3dm(np.column_stack([lon, lat, xyh[:, 2]]), batch, props)
    tile = decode_tile(data, "17/t.b3dm", "Building_id", orthometric=True)
    assert [b.building_id for b in tile.buildings] == ["A", "B"]
    a = tile.buildings[0]
    assert a.properties["ZMax"] == "312.5"
    assert len(a.parts) == 1 and a.parts[0].tris.shape == (2, 3)
    np.testing.assert_allclose(np.unique(a.xyz[:, 2].round(2)), [300.0, 312.5], atol=0.01)
    assert a.footprint().area == pytest.approx(100.0, rel=1e-3)


@pytest.mark.parametrize("region", ["nz", "ch", "lu"])
def test_b3dm_ellipsoidal_heights_become_the_regions_heights(
    monkeypatch: pytest.MonkeyPatch, region: str
) -> None:
    """Ordinary 3D Tiles: the content's height is ellipsoidal, and the geoid gives H."""
    monkeypatch.setenv(crs.REGION_ENV, region)
    reg = crs.region()
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip(f"geoid grid not fetched (pixi run fetch-geoid --region {region})")
    vertical = crs.vertical_transformer()
    x, y = reg.check_point
    xyh = np.array([[x, y, 40.0], [x + 10, y, 40.0], [x + 10, y + 10, 46.5]])
    lon, lat, h = vertical.transform(xyh[:, 0], xyh[:, 1], xyh[:, 2])
    data = _b3dm(np.column_stack([lon, lat, h]), np.zeros(3, dtype=int), {"id": ["A"]})
    (a,) = decode_tile(data, "0/t.b3dm", "id", orthometric=False, vertical=vertical).buildings
    np.testing.assert_allclose(a.xyz, xyh, atol=0.02)


@pytest.mark.usefixtures("lu")
def test_buildings_split_across_tiles_are_joined(tmp_path: Path) -> None:
    to_geo = crs.to_projected("EPSG:4326")
    xyh = np.array(
        [[77300.0, 75100.0, 300.0], [77310.0, 75100.0, 300.0], [77310.0, 75110.0, 305.0]]
    )
    lon, lat = to_geo.transform(xyh[:, 0], xyh[:, 1], direction="INVERSE")
    data = _b3dm(
        np.column_stack([lon, lat, xyh[:, 2]]), np.zeros(3, dtype=int),
        {"attributes": [{"Building_id": "A"}]},
    )  # fmt: skip
    for name in ("a.b3dm", "b.b3dm"):
        (tmp_path / name).write_bytes(data)
    entry = SimpleNamespace(query={"height_reference": "orthometric", "id_property": "Building_id"})
    files = [("a.b3dm", tmp_path / "a.b3dm"), ("b.b3dm", tmp_path / "b.b3dm")]
    _, found = load_entry(entry, files)
    assert list(found) == ["A"] and len(found["A"].parts) == 2


def test_covered_share() -> None:
    covers = [shapely.box(0, 0, 10, 10)]
    got = covered_share([shapely.box(5, 0, 15, 10), shapely.box(20, 20, 21, 21)], covers)
    np.testing.assert_allclose(got, [0.5, 0.0])


# ------------------------------------------------------------ zipped LiDAR tiles


def test_lidar_inputs_pick_named_members(tmp_path: Path) -> None:
    z = tmp_path / "lidar2024-c001-r027.zip"
    with zipfile.ZipFile(z, "w") as f:
        for name in ("49500_96500.laz", "49500_97000.laz", "50000_96500.laz"):
            f.writestr(name, b"x")
    entry = SimpleNamespace(source_id="act.lidar2024", query={"members": ["49500_97000.laz"]})
    assert lidar_inputs(entry, [str(z)]) == [(str(z), "49500_97000.laz")]
    entry.query["members"] = ["99999_99999.laz"]
    with pytest.raises(ValueError, match="not in the zips"):
        lidar_inputs(entry, [str(z)])
    plain = SimpleNamespace(source_id="x", query={})
    assert lidar_inputs(plain, ["a.laz"]) == [("a.laz", None)]


# ------------------------------------------------------------------ the geoid


@pytest.mark.usefixtures("lu")
def test_luxembourg_heights_use_egm2008_with_proj_horizontal() -> None:
    reg = crs.region()
    if not (crs.proj_grid_dir() / reg.geoid_grid).is_file():
        pytest.skip("EGM2008 grid not fetched (pixi run fetch-geoid --region lu)")
    t = crs.vertical_transformer()
    assert "vgridshift" in t.definition and reg.geoid_grid in t.definition
    lon, lat, h = t.transform(*reg.check_point, 0.0)
    lo, hi = reg.separation_range
    assert lo < h < hi
    # The horizontal part is PROJ's own LUREF operation, as for every other input.
    x, y = crs.to_projected("EPSG:4326").transform(lon, lat)
    assert x == pytest.approx(reg.check_point[0], abs=0.01)
    assert y == pytest.approx(reg.check_point[1], abs=0.01)


def _jpeg(w: int, h: int, rgb: tuple[int, int, int]) -> bytes:
    import io

    from PIL import Image

    buf = io.BytesIO()
    Image.new("RGB", (w, h), rgb).save(buf, format="JPEG", quality=95)
    return buf.getvalue()


def test_pack_atlas_keeps_each_window_and_maps_uvs() -> None:
    import io

    from PIL import Image

    from three_dgeo_tiles.buildings.official import pack_atlas

    red, blue = _jpeg(256, 256, (255, 0, 0)), _jpeg(128, 128, (0, 0, 255))
    uv_red = np.array([[0.25, 0.25], [0.5, 0.25], [0.5, 0.5]])
    uv_blue = np.array([[0.0, 0.0], [1.0, 0.0], [1.0, 1.0]])
    atlas, mapped, scale = pack_atlas([(red, [uv_red]), (blue, [uv_blue])])
    assert scale == 1.0
    im = np.asarray(Image.open(io.BytesIO(atlas)).convert("RGB")).astype(int)
    h, w = im.shape[:2]
    assert w <= 2048 and h <= 2048 and w * h < 256 * 256 + 128 * 128  # only used windows
    for uvs, want in ((mapped[0][0], (255, 0, 0)), (mapped[1][0], (0, 0, 255))):
        c = uvs.mean(axis=0)
        px = im[min(int(c[1] * h), h - 1), min(int(c[0] * w), w - 1)]
        assert np.abs(px - want).max() < 40
        assert (uvs >= 0).all() and (uvs <= 1).all()


def test_pack_atlas_scales_down_when_full() -> None:
    from three_dgeo_tiles.buildings.official import pack_atlas

    big = _jpeg(300, 300, (0, 200, 0))
    full = np.array([[0.0, 0.0], [1.0, 1.0]])
    _, mapped, scale = pack_atlas([(big, [full])] * 4, max_px=400)
    assert scale < 0.7
    assert all(((m[0] >= 0) & (m[0] <= 1)).all() for m in mapped)


def test_roof_top_at_takes_the_highest_roof() -> None:
    from three_dgeo_tiles.buildings.official import roof_top_at

    # A 10 m box: floor at 0, flat roof at 8, and a small upper roof at 12 over x < 2.
    xyz = np.array(
        [[0, 0, 8], [10, 0, 8], [10, 10, 8], [0, 10, 8],
         [0, 0, 12], [2, 0, 12], [2, 10, 12], [0, 10, 12],
         [0, 0, 0], [10, 0, 0], [10, 10, 0]],
        dtype=float,
    )  # fmt: skip
    tris = np.array([[0, 1, 2], [0, 2, 3], [4, 5, 6], [4, 6, 7], [8, 10, 9]])
    z = roof_top_at(xyz, tris, np.array([5.0, 1.0, 20.0]), np.array([5.0, 5.0, 5.0]))
    np.testing.assert_allclose(z[:2], [8.0, 12.0])
    assert np.isnan(z[2])


def _draco_b3dm(points_h: np.ndarray, props: dict[str, Any]) -> bytes:
    """A b3dm with one Draco-compressed primitive (swisstopo layout), one building."""
    import DracoPy

    ecef = crs.geodetic_to_ecef(points_h[:, 0], points_h[:, 1], points_h[:, 2])
    rtc = ecef.mean(axis=0)
    local = ecef - rtc
    yup = np.column_stack([local[:, 0], local[:, 2], -local[:, 1]])
    faces = np.arange(len(yup)).reshape(-1, 3)
    blob = DracoPy.encode(yup, faces, quantization_bits=20, preserve_order=True)
    blob += b"\0" * (-len(blob) % 4)
    n = len(yup)
    gltf = {
        "asset": {"version": "2.0"},
        "extensionsUsed": ["KHR_draco_mesh_compression"],
        "extensionsRequired": ["KHR_draco_mesh_compression"],
        "scenes": [{"nodes": [0]}],
        "nodes": [{"mesh": 0, "translation": [0.0, 0.0, 0.0], "rotation": [0, 0, 0, 1]}],
        "meshes": [{"primitives": [{
            "attributes": {"POSITION": 1}, "indices": 0, "mode": 4,
            "extensions": {"KHR_draco_mesh_compression": {
                "bufferView": 0, "attributes": {"POSITION": 0}}},
        }]}],
        "buffers": [{"byteLength": len(blob)}],
        "bufferViews": [{"buffer": 0, "byteOffset": 0, "byteLength": len(blob)}],
        "accessors": [
            {"componentType": 5125, "count": n, "type": "SCALAR"},
            {"componentType": 5126, "count": n, "type": "VEC3"},
        ],
    }  # fmt: skip
    j = json.dumps(gltf).encode()
    j += b" " * (-len(j) % 4)
    glb = (
        struct.pack("<4sII", b"glTF", 2, 12 + 8 + len(j) + 8 + len(blob))
        + struct.pack("<I4s", len(j), b"JSON") + j
        + struct.pack("<I4s", len(blob), b"BIN\0") + blob
    )  # fmt: skip
    ft = json.dumps({"BATCH_LENGTH": 1, "RTC_CENTER": rtc.tolist()}).encode()
    ft += b" " * (-(28 + len(ft)) % 8)
    bt = json.dumps(props).encode()
    bt += b" " * (-(28 + len(ft) + len(bt)) % 8)
    header = struct.pack(
        "<4sIIIIII", b"b3dm", 1, 28 + len(ft) + len(bt) + len(glb), len(ft), 0, len(bt), 0
    )
    return header + ft + bt + glb


@pytest.mark.usefixtures("lu")
def test_draco_b3dm_decodes_with_columnar_properties() -> None:
    """swissBUILDINGS3D (ADR 0044): Draco geometry, TRS nodes, a columnar batch table."""
    to_geo = crs.to_projected("EPSG:4326")
    xyh = np.array(
        [[77300.0, 75100.0, 300.0], [77310.0, 75100.0, 300.0], [77310.0, 75110.0, 312.5],
         [77300.0, 75100.0, 300.0], [77310.0, 75110.0, 312.5], [77300.0, 75110.0, 312.5]]
    )  # fmt: skip
    lon, lat = to_geo.transform(xyh[:, 0], xyh[:, 1], direction="INVERSE")
    data = _draco_b3dm(
        np.column_stack([lon, lat, xyh[:, 2]]), {"EGID": [None], "DACH_MAX": [312.5]}
    )
    tile = decode_tile(data, "11/1/2.b3dm", "EGID", orthometric=True)
    (b,) = tile.buildings
    assert b.building_id == "11/1/2.b3dm#0"  # a null EGID falls back to the tile and batch
    assert b.properties["DACH_MAX"] == 312.5
    assert b.xyz[:, 2].max() == pytest.approx(312.5, abs=0.01)
    assert b.footprint().area == pytest.approx(100.0, rel=1e-2)


def test_profile_pipeline_block_turns_on_the_conflict_rule() -> None:
    """ADR 0042: only Luxembourg's profile flags DSM-conflict roofs; the default is off."""
    from three_dgeo_tiles.config import repo_root
    from three_dgeo_tiles.pipeline.runner import load_pipeline_config
    from three_dgeo_tiles.sources.config import Profile, _deep_merge, _read_yaml

    base = load_pipeline_config()
    assert base["buildings"]["unobserved"]["dsm_conflict_m"] is None
    prof = Profile.model_validate(
        _read_yaml(repo_root() / "config/sources/profiles/lu-luxembourg.yml")
    )
    merged = _deep_merge(base, prof.pipeline)
    unobs = merged["buildings"]["unobserved"]
    assert unobs["dsm_conflict_m"] == 2.0
    assert unobs["mode"] == "drop" and unobs["conflict_mode"] == "flag"
    for name in ("nz-poc", "nz-christchurch", "nz-auckland", "ch-zurich", "ch-zurich-roofer"):
        p = Profile.model_validate(_read_yaml(repo_root() / f"config/sources/profiles/{name}.yml"))
        assert p.pipeline == {}
