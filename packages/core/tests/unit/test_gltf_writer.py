# SPDX-License-Identifier: AGPL-3.0-or-later
"""GLB writer (plan §5.4): column types, padding, alignment, determinism, validator."""

from __future__ import annotations

import io
import json
import math
import struct
from pathlib import Path
from typing import Any

import numpy as np
import pytest
from PIL import Image

from three_dgeo_tiles.crs import enu_to_gltf
from three_dgeo_tiles.geometry import merge, prism
from three_dgeo_tiles.gltf.metadata import (
    FEATURE_COLUMNS,
    PropertyTableError,
    build_property_table,
    feature_schema,
)
from three_dgeo_tiles.gltf.reader import read_glb, read_property_table
from three_dgeo_tiles.gltf.writer import (
    GlbError,
    GltfEncoding,
    MaterialSpec,
    PrimitiveSpec,
    TextureSlot,
    TextureSpec,
    build_glb,
    write_glb,
)
from three_dgeo_tiles.validator import run_validator, validator_main

ELEMENT_SIZE = {5120: 1, 5121: 1, 5122: 2, 5123: 2, 5125: 4, 5126: 4}
TYPE_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def parse_glb(data: bytes) -> tuple[dict[str, Any], bytes]:
    magic, version, length = struct.unpack_from("<4sII", data, 0)
    assert magic == b"glTF" and version == 2 and length == len(data)
    jlen, jtype = struct.unpack_from("<I4s", data, 12)
    assert jtype == b"JSON"
    doc = json.loads(data[20 : 20 + jlen])
    off = 20 + jlen
    blen, btype = struct.unpack_from("<I4s", data, off)
    assert btype == b"BIN\x00"
    return doc, data[off + 8 : off + 8 + blen]


def boxes(n: int = 3) -> tuple[PrimitiveSpec, list[dict[str, Any]]]:
    meshes, rows = [], []
    for i in range(n):
        x0 = 20.0 * i
        ring = np.array([[x0, 0, 0], [x0 + 10, 0, 0], [x0 + 10, 8, 0], [x0, 8, 0]], float)
        top = ring + np.array([0, 0, 5 + i])
        meshes.append(prism(ring, top))
        rows.append(
            {
                "feature_id": f"bldg:test:{i}",
                "feature_type": "building",
                "name": ["Bldg Ā", "", "Te Whare 🏠"][i % 3],
                "class": "residential",
                "height_m": 5.0 + i,
                "height_confidence": math.nan if i == 1 else 0.5,
                "lod": "LoD1",
                "synthetic_appearance": i % 2,
            }
        )
    mesh, owner = merge(meshes)
    spec = PrimitiveSpec(
        positions=enu_to_gltf(mesh.positions),
        normals=enu_to_gltf(mesh.normals),
        indices=mesh.indices,
        feature_ids=owner,
        material=MaterialSpec("building", roughness=0.8),
        label="building",
        colors=np.full((len(mesh), 4), 200, np.uint8),
    )
    return spec, rows


def test_property_table_types_round_trip() -> None:
    spec, rows = boxes()
    table = build_property_table(rows)
    doc, blob = parse_glb(build_glb([spec], table))
    ext = doc["extensions"]["EXT_structural_metadata"]
    assert ext["schema"] == feature_schema()
    pt = ext["propertyTables"][0]
    assert pt["count"] == 3 and pt["class"] == "feature"
    views = doc["bufferViews"]

    def view(i: int) -> bytes:
        v = views[i]
        return blob[v["byteOffset"] : v["byteOffset"] + v["byteLength"]]

    def strings(name: str) -> list[str]:
        p = pt["properties"][name]
        offs = np.frombuffer(view(p["stringOffsets"]), "<u4")
        vals = view(p["values"])
        return [vals[offs[i] : offs[i + 1]].decode() for i in range(len(offs) - 1)]

    assert strings("feature_id") == ["bldg:test:0", "bldg:test:1", "bldg:test:2"]
    assert strings("name") == ["Bldg Ā", "", "Te Whare 🏠"]
    h = np.frombuffer(view(pt["properties"]["height_m"]["values"]), "<f4")
    assert h.tolist() == [5.0, 6.0, 7.0]
    conf = np.frombuffer(view(pt["properties"]["height_confidence"]["values"]), "<f4")
    assert math.isnan(conf[1]) and conf[0] == 0.5
    syn = np.frombuffer(view(pt["properties"]["synthetic_appearance"]["values"]), "u1")
    assert syn.tolist() == [0, 1, 0]
    # all-empty STRING columns are omitted (a bufferView cannot be 0 bytes)
    assert "style_profile" not in pt["properties"]
    assert set(pt["properties"]) <= set(FEATURE_COLUMNS)


def test_alignment_and_exact_view_lengths() -> None:
    spec, rows = boxes()
    doc, blob = parse_glb(build_glb([spec], build_property_table(rows)))
    for v in doc["bufferViews"]:
        assert v["byteOffset"] % 8 == 0
    assert len(blob) % 4 == 0
    for acc in doc["accessors"]:
        v = doc["bufferViews"][acc["bufferView"]]
        elem = ELEMENT_SIZE[acc["componentType"]] * TYPE_WIDTH[acc["type"]]
        stride = v.get("byteStride", elem)
        assert (
            v["byteLength"] == stride * (acc["count"] - 1) + elem
            or v["byteLength"] == stride * acc["count"]
        )
    fid = doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["_FEATURE_ID_0"]]
    assert fid["componentType"] == 5123
    assert doc["bufferViews"][fid["bufferView"]]["byteStride"] == 4
    pos = doc["accessors"][0]
    assert pos["min"] == pytest.approx(spec.positions.min(axis=0).tolist())
    assert pos["max"] == pytest.approx(spec.positions.max(axis=0).tolist())
    # metadata views are exactly count * size
    pt = doc["extensions"]["EXT_structural_metadata"]["propertyTables"][0]
    hv = doc["bufferViews"][pt["properties"]["height_m"]["values"]]
    assert hv["byteLength"] == 3 * 4
    so = doc["bufferViews"][pt["properties"]["feature_id"]["stringOffsets"]]
    assert so["byteLength"] == 4 * 4


def test_deterministic_and_generator() -> None:
    spec, rows = boxes()
    a = build_glb([spec], build_property_table(rows))
    b = build_glb([spec], build_property_table(rows))
    assert a == b
    doc, _ = parse_glb(a)
    assert doc["asset"]["generator"].startswith("3dgeo-tiles ")
    assert doc["extensionsUsed"] == ["EXT_mesh_features", "EXT_structural_metadata"]


def test_float_feature_ids_for_large_tables() -> None:
    spec, _ = boxes(1)
    rows = [{"feature_id": f"f{i}"} for i in range(70000)]
    doc, _ = parse_glb(build_glb([spec], build_property_table(rows)))
    fid = doc["accessors"][doc["meshes"][0]["primitives"][0]["attributes"]["_FEATURE_ID_0"]]
    assert fid["componentType"] == 5126


def test_rejects_bad_inputs() -> None:
    spec, rows = boxes()
    with pytest.raises(GlbError):
        build_glb([spec], build_property_table(rows[:2]))  # ids 0..2 but 2 rows
    with pytest.raises(PropertyTableError):
        build_property_table([{"nope": 1}])
    with pytest.raises(PropertyTableError):
        build_property_table([{"synthetic_appearance": 300}])
    with pytest.raises(GlbError):
        build_glb([], None)


def test_prism_normals_point_outward() -> None:
    ring = np.array([[0, 0, 0], [4, 0, 0], [4, 3, 0], [0, 3, 0]], float)
    m = prism(ring[::-1], ring[::-1] + np.array([0, 0, 2]))  # clockwise input is fixed up
    centre = np.array([2, 1.5, 1.0])
    tri = m.positions[m.indices.reshape(-1, 3)]
    geo_n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    out = tri.mean(axis=1) - centre
    assert (np.einsum("ij,ij->i", geo_n, out) > 0).all()
    assert np.allclose(np.linalg.norm(m.normals, axis=1), 1)


def _jpeg() -> bytes:
    buf = io.BytesIO()
    Image.new("RGB", (16, 16), (90, 140, 60)).save(buf, "JPEG", quality=85)
    return buf.getvalue()


def textured_square() -> PrimitiveSpec:
    enu = np.array([[0, 0, 0], [10, 0, 0], [10, 10, 0], [0, 10, 0]], float)
    return PrimitiveSpec(
        positions=enu_to_gltf(enu),
        indices=np.array([0, 1, 2, 0, 2, 3], np.uint32),
        feature_ids=np.zeros(4, np.int64),
        texcoords=np.array([[0, 1], [1, 1], [1, 0], [0, 0]], float),
        material=MaterialSpec("terrain", unlit=True, textured=True),
        label="terrain",
    )


def test_textured_unlit() -> None:
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    doc, _ = parse_glb(build_glb([textured_square()], table, texture=_jpeg()))
    assert "KHR_materials_unlit" in doc["extensionsUsed"]
    assert doc["images"][0]["mimeType"] == "image/jpeg"
    assert doc["materials"][0]["pbrMetallicRoughness"]["baseColorTexture"]["index"] == 0
    with pytest.raises(GlbError):
        build_glb([textured_square()], table)


needs_node = pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`")


@pytest.mark.node
@needs_node
def test_validator_zero_errors(tmp_path: Path) -> None:
    spec, rows = boxes()
    p1 = tmp_path / "boxes.glb"
    write_glb(p1, [spec], build_property_table(rows))
    rep = run_validator(p1, content=True)
    assert rep["numErrors"] == 0, json.dumps(rep, indent=1)
    p2 = tmp_path / "terrain.glb"
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    write_glb(p2, [textured_square()], table, texture=_jpeg())
    rep = run_validator(p2, content=True)
    assert rep["numErrors"] == 0, json.dumps(rep, indent=1)


def lit_textured(tex: TextureSpec, name: str, fid: int = 0) -> PrimitiveSpec:
    """A lit, vertex-coloured square whose texture multiplies COLOR_0 (§5.4, M10)."""
    sq = textured_square()
    return PrimitiveSpec(
        positions=sq.positions,
        indices=sq.indices,
        feature_ids=np.full(4, fid, np.int64),
        normals=np.tile([0.0, 1.0, 0.0], (4, 1)),
        colors=np.tile(np.array([70, 120, 50, 255], np.uint8), (4, 1)),
        texcoords=sq.texcoords * 5,  # repeats 5 times
        material=MaterialSpec(name, roughness=0.8, texture=tex),
        label=name,
    )


def test_lit_textures_shared_and_per_material(tmp_path: Path) -> None:
    rows = [
        {"feature_id": "tree:a", "feature_type": "tree"},
        {"feature_id": "b", "feature_type": "b"},
    ]
    table = build_property_table(rows)
    foliage = TextureSpec(_jpeg(), repeat=True)
    atlas = TextureSpec(_jpeg()[:-2] + b"\xff\xd9", repeat=False)  # different bytes
    prims = [lit_textured(foliage, "vegetation"), lit_textured(foliage, "vegetation2", 1),
             lit_textured(atlas, "roof", 1)]  # fmt: skip
    data = build_glb(prims, table)
    doc, _ = parse_glb(data)
    assert len(doc["images"]) == 2 and len(doc["textures"]) == 3 - 1
    assert sorted(s["wrapS"] for s in doc["samplers"]) == [10497, 33071]
    tex_of = [m["pbrMetallicRoughness"]["baseColorTexture"]["index"] for m in doc["materials"]]
    assert tex_of == [0, 0, 1]
    for m in doc["meshes"]:
        attrs = m["primitives"][0]["attributes"]
        assert {"COLOR_0", "TEXCOORD_0", "NORMAL"} <= set(attrs)
    assert "KHR_materials_unlit" not in doc.get("extensionsUsed", [])
    assert build_glb(prims, table) == data  # deterministic
    no_uv = lit_textured(foliage, "x")
    no_uv.texcoords = None
    with pytest.raises(GlbError, match="texcoords"):
        build_glb([no_uv], table)
    if validator_main() is not None:
        path = tmp_path / "lit.glb"
        write_glb(path, [lit_textured(foliage, "vegetation")], table)
        rep = run_validator(path, content=True)
        assert rep["numErrors"] == 0, json.dumps(rep, indent=1)


def _rotate_min_first(tris: np.ndarray) -> np.ndarray:
    k = np.argmin(tris, axis=1)
    return np.stack([np.roll(t, -int(i)) for t, i in zip(tris, k, strict=True)])


@pytest.mark.parametrize(
    "enc",
    [GltfEncoding(quantize=True), GltfEncoding(meshopt=True), GltfEncoding(True, True)],
    ids=["quantize", "meshopt", "both"],
)
def test_encodings_round_trip_and_validate(tmp_path: Path, enc: GltfEncoding) -> None:
    """ADR 0026: quantized and/or meshopt-compressed GLBs read back to the same mesh
    (positions within half a quantization step) and pass the validator. Sizes are
    measured on real tiles (tiny meshes do not shrink)."""
    spec, rows = boxes()
    tex = TextureSpec(_jpeg(), repeat=True)
    prims = [spec, lit_textured(tex, "lit", 1)]
    table = build_property_table(rows)
    plain, coded = tmp_path / "plain.glb", tmp_path / "coded.glb"
    write_glb(plain, prims, table)
    write_glb(coded, prims, table, encoding=enc)
    assert build_glb(prims, table, encoding=enc) == coded.read_bytes()  # deterministic
    doc, _ = parse_glb(coded.read_bytes())
    want = {"KHR_mesh_quantization"} if enc.quantize else set()
    want |= {"EXT_meshopt_compression"} if enc.meshopt else set()
    assert set(doc.get("extensionsRequired", [])) == want
    for a, b, p in zip(read_glb(plain), read_glb(coded), prims, strict=True):
        # The TRIANGLES codec may rotate a triangle's vertices; winding is kept.
        assert np.array_equal(_rotate_min_first(a.indices), _rotate_min_first(b.indices))
        assert np.array_equal(a.feature_ids, b.feature_ids)
        assert np.array_equal(a.colors, b.colors)
        extent = float(np.ptp(np.asarray(p.positions), axis=0).max())
        tol = extent / 2 / 32767 if enc.quantize else 0.0
        assert np.abs(a.positions - b.positions).max() <= tol + 1e-5
        if a.texcoords is not None:
            assert np.array_equal(a.texcoords, b.texcoords)
    assert repr(read_property_table(coded)) == repr(read_property_table(plain))
    if validator_main() is not None:
        rep = run_validator(coded, content=True)
        assert rep["numErrors"] == 0, json.dumps(rep, indent=1)


def test_meshopt_self_test_passes() -> None:
    from three_dgeo_tiles.gltf import meshopt

    assert meshopt.available() is None


def test_meshopt_falls_back_to_quantization_only(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """#24: with B configured and a broken library, the output is exactly option A, and
    the effective config (used by stage fingerprints) says so."""
    from three_dgeo_tiles.gltf import meshopt, writer

    cfg = {"quantize": True, "meshopt": True}
    assert writer.effective_config(cfg) == cfg
    spec, rows = boxes()
    table = build_property_table(rows)
    option_a = build_glb([spec], table, encoding=GltfEncoding(quantize=True))

    def broken() -> None:
        raise meshopt.MeshoptError("libmeshoptimizer.so not found")

    meshopt.available.cache_clear()
    monkeypatch.setattr(meshopt, "_lib", broken)
    monkeypatch.setattr(meshopt, "_decoders", broken)
    try:
        assert "not found" in (meshopt.available() or "")
        assert writer.effective_config(cfg) == {"quantize": True, "meshopt": False}
        enc = GltfEncoding.from_config(cfg)
        assert enc == GltfEncoding(quantize=True, meshopt=False)
        assert build_glb([spec], table, encoding=enc) == option_a
    finally:
        meshopt.available.cache_clear()


def test_encoding_census(tmp_path: Path) -> None:
    from three_dgeo_tiles.qa.report import encoding_census

    spec, rows = boxes()
    table = build_property_table(rows)
    for name, enc in (
        ("a", GltfEncoding()),
        ("b", GltfEncoding(True)),
        ("c", GltfEncoding(True, True)),
    ):
        write_glb(tmp_path / f"{name}.glb", [spec], table, encoding=enc)
    got = encoding_census(tmp_path, ["a.glb", "b.glb", "c.glb"])
    assert got == {"glbs": 3, "meshopt": 1, "quantized": 2}


def test_metadata_schema_lists_every_height_source() -> None:
    """Schema 1.4.0 (and later) documents the official and procedural height sources (ADR 0046) and
    model (ADR 0108)."""
    from three_dgeo_tiles.gltf.metadata import HEIGHT_SOURCES, SCHEMA_VERSION, feature_schema

    schema = feature_schema()
    assert schema["version"] == SCHEMA_VERSION == "1.6.0"
    desc = schema["classes"]["feature"]["properties"]["height_source"]["description"]
    assert set(desc.split("|")) == set(HEIGHT_SOURCES)
    assert {"not_observed", "official", "procedural", "model"} <= set(HEIGHT_SOURCES)


def test_extra_feature_id_set(tmp_path: Path) -> None:
    """A second per-vertex set (ADR 0095): `_FEATURE_ID_1` with its label and no property
    table; the values read back; without it the GLB is byte-identical to before."""
    import dataclasses

    spec, rows = boxes()
    table = build_property_table(rows)
    plain = build_glb([spec], table)
    codes = (np.arange(len(spec.positions)) % 3 * 64 + 96).astype(np.uint16)
    seasonal = dataclasses.replace(spec, extra_feature_ids=("phenology", codes))
    data = build_glb([seasonal], table)
    assert build_glb([dataclasses.replace(spec, extra_feature_ids=None)], table) == plain
    doc, binary = parse_glb(data)
    prim = doc["meshes"][0]["primitives"][0]
    sets = prim["extensions"]["EXT_mesh_features"]["featureIds"]
    assert sets[1] == {"featureCount": 3, "attribute": 1, "label": "phenology"}
    acc = doc["accessors"][prim["attributes"]["_FEATURE_ID_1"]]
    view = doc["bufferViews"][acc["bufferView"]]
    assert acc["componentType"] == 5123 and view["byteStride"] == 4
    raw = np.frombuffer(binary, dtype="<u2", count=acc["count"] * 2,
                        offset=view.get("byteOffset", 0) + acc.get("byteOffset", 0))  # fmt: skip
    assert np.array_equal(raw[::2], codes)
    if validator_main() is not None:
        p = tmp_path / "seasonal.glb"
        p.write_bytes(data)
        assert run_validator(p, content=True)["numErrors"] == 0
    with pytest.raises(ValueError, match="extra feature IDs"):
        build_glb([dataclasses.replace(spec, extra_feature_ids=("phenology", codes[:5]))], table)


def _png(value: tuple[int, int, int] = (128, 128, 255)) -> bytes:
    out = io.BytesIO()
    Image.new("RGB", (8, 8), value).save(out, "PNG")
    return out.getvalue()


def slotted(material: MaterialSpec, uv1: bool = False) -> PrimitiveSpec:
    """The lit textured square with another material, and optionally a second UV set."""
    sq = lit_textured(TextureSpec(_jpeg(), repeat=True), "ground")
    sq.material = material
    if uv1:
        sq.texcoords1 = sq.texcoords * 0.2
    if material.normal_texture is not None:
        # the square lies in the x-z plane with u along x: tangent +x, handedness from v
        sq.tangents = np.tile([1.0, 0.0, 0.0, 1.0], (4, 1))
    return sq


def test_default_material_writes_no_new_fields() -> None:
    """The normal and occlusion slots and the second UV set are opt-in (ADR 0109): left
    unset, nothing about them reaches the GLB."""
    table = build_property_table([{"feature_id": "tree:a", "feature_type": "tree"}])
    prim = lit_textured(TextureSpec(_jpeg(), repeat=True), "vegetation")
    doc, _ = parse_glb(build_glb([prim], table))
    text = json.dumps(doc)
    words = (
        "normalTexture",
        "occlusionTexture",
        "TEXCOORD_1",
        "TANGENT",
        "KHR_texture_transform",
        "emissiveTexture",  # pygltflib always writes a zero emissiveFactor
    )
    for word in words:
        assert word not in text
    assert MaterialSpec("m") == MaterialSpec("m", normal_texture=None, occlusion_texture=None)


def test_normal_and_occlusion_slots(tmp_path: Path) -> None:
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    base = TextureSpec(_jpeg(), repeat=True)
    grain = TextureSpec(_png(), mime="image/png", repeat=True)
    shade = TextureSpec(_png((200, 200, 200)), mime="image/png")
    mat = MaterialSpec(
        "ground",
        texture=base,
        normal_texture=TextureSlot(grain, scale=(128.0, 128.0), strength=0.5),
        occlusion_texture=TextureSlot(shade, texcoord=1),
    )
    data = build_glb([slotted(mat, uv1=True)], table)
    assert data == build_glb([slotted(mat, uv1=True)], table)  # deterministic
    doc, _ = parse_glb(data)
    m = doc["materials"][0]
    assert m["normalTexture"] == {
        "index": 1,
        "scale": 0.5,
        "extensions": {"KHR_texture_transform": {"scale": [128.0, 128.0]}},
    }
    assert m["occlusionTexture"] == {"index": 2, "texCoord": 1, "strength": 1.0}
    assert [i["mimeType"] for i in doc["images"]] == ["image/jpeg", "image/png", "image/png"]
    assert "KHR_texture_transform" in doc["extensionsUsed"]
    assert "KHR_texture_transform" not in doc.get("extensionsRequired", [])
    attrs = doc["meshes"][0]["primitives"][0]["attributes"]
    assert {"TEXCOORD_0", "TEXCOORD_1", "TANGENT"} <= set(attrs)
    tan = doc["accessors"][attrs["TANGENT"]]
    assert (tan["componentType"], tan["type"], tan["count"]) == (5126, "VEC4", 4)
    acc = doc["accessors"][attrs["TEXCOORD_1"]]
    assert (acc["componentType"], acc["type"], acc["count"]) == (5126, "VEC2", 4)
    path = tmp_path / "ground.glb"
    path.write_bytes(data)
    prim = read_glb(path)[0]
    assert prim.texcoords1 is not None and prim.texcoords is not None
    np.testing.assert_allclose(prim.texcoords1, prim.texcoords * 0.2, rtol=1e-6)


def test_self_lit_reuses_the_base_colour_texture() -> None:
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    base = TextureSpec(_jpeg())
    doc, _ = parse_glb(
        build_glb([slotted(MaterialSpec("g", texture=base, self_lit=(0.4, 0.3, 0.2)))], table)
    )
    m = doc["materials"][0]
    assert m["emissiveFactor"] == pytest.approx([0.4, 0.3, 0.2])
    assert m["emissiveTexture"]["index"] == m["pbrMetallicRoughness"]["baseColorTexture"]["index"]
    assert len(doc["images"]) == 1 and len(doc["textures"]) == 1
    # without a base-colour texture only the factor is written
    doc, _ = parse_glb(build_glb([slotted(MaterialSpec("g", self_lit=(0.1, 0.1, 0.1)))], table))
    assert "emissiveTexture" not in doc["materials"][0]
    assert doc["materials"][0]["emissiveFactor"] == pytest.approx([0.1, 0.1, 0.1])
    with pytest.raises(GlbError, match="self_lit"):
        build_glb([slotted(MaterialSpec("g", self_lit=(0.1, 0.1, 1.5)))], table)


def test_one_image_in_two_slots_is_embedded_once() -> None:
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    tex = TextureSpec(_png(), mime="image/png", repeat=True)
    mat = MaterialSpec(
        "ground", normal_texture=TextureSlot(tex), occlusion_texture=TextureSlot(tex)
    )
    doc, _ = parse_glb(build_glb([slotted(mat)], table))
    assert len(doc["images"]) == 1 and len(doc["textures"]) == 1
    m = doc["materials"][0]
    assert m["normalTexture"] == {"index": 0, "scale": 1.0}
    assert m["occlusionTexture"] == {"index": 0, "strength": 1.0}
    assert "KHR_texture_transform" not in doc["extensionsUsed"]


def test_slots_reject_bad_inputs() -> None:
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    tex = TextureSpec(_png(), mime="image/png")
    with pytest.raises(GlbError, match="needs UV set 1"):
        build_glb([slotted(MaterialSpec("g", occlusion_texture=TextureSlot(tex, 1)))], table)
    with pytest.raises(GlbError, match="texcoord must be 0 or 1"):
        build_glb([slotted(MaterialSpec("g", normal_texture=TextureSlot(tex, 2)))], table)
    with pytest.raises(GlbError, match="scale must be positive"):
        bad = TextureSlot(tex, scale=(0.0, 4.0))
        build_glb([slotted(MaterialSpec("g", normal_texture=bad))], table)
    flat = slotted(MaterialSpec("g", normal_texture=TextureSlot(tex)))
    flat.normals = None
    with pytest.raises(GlbError, match="needs normals"):
        build_glb([flat], table)
    hand = slotted(MaterialSpec("g", normal_texture=TextureSlot(tex)))
    hand.tangents = np.tile([1.0, 0.0, 0.0, 0.5], (4, 1))
    with pytest.raises(GlbError, match="handedness"):
        build_glb([hand], table)
    short = slotted(MaterialSpec("g"), uv1=True)
    assert short.texcoords1 is not None
    short.texcoords1 = short.texcoords1[:3]
    with pytest.raises(GlbError, match="texcoords1"):
        build_glb([short], table)


@pytest.mark.node
@needs_node
@pytest.mark.parametrize(
    "enc", [GltfEncoding(), GltfEncoding(quantize=True), GltfEncoding(True, True)]
)
def test_slots_validate_in_every_encoding(tmp_path: Path, enc: GltfEncoding) -> None:
    table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    grain = TextureSpec(_png(), mime="image/png", repeat=True)
    mat = MaterialSpec(
        "ground",
        texture=TextureSpec(_jpeg(), repeat=True),
        normal_texture=TextureSlot(grain, scale=(64.0, 64.0)),
        occlusion_texture=TextureSlot(TextureSpec(_png((90, 90, 90)), mime="image/png"), 1),
        self_lit=(0.39, 0.34, 0.27),
    )
    path = tmp_path / "ground.glb"
    write_glb(path, [slotted(mat, uv1=True)], table, encoding=enc)
    rep = run_validator(path, content=True)
    assert rep["numErrors"] == 0, json.dumps(rep, indent=1)
    # with tangents supplied, the normal map and KHR_texture_transform raise no warning
    assert rep["numWarnings"] == 0, json.dumps(rep, indent=1)
    prim = read_glb(path)[0]
    assert prim.texcoords1 is not None
    np.testing.assert_allclose(prim.texcoords1[:, 0].max(), 0.2 * 5, rtol=1e-5)


#: SHA-256 of GLBs written with no normal or occlusion slot and no second UV set, with the
#: generator string fixed. They were computed with the writer as it was before those
#: fields existed (0.58.0), so a change to default output fails here.
#: 1.6.0 (ADR 0150 §3): the four evidence columns in every table. ADR 0150 part 2: the
#: three tree fields. Only the schema moved: the binary chunk and the rest of the glTF
#: JSON are as at 0.296.0.
PINNED = {
    "boxes": "6d50792497f8b65aa99b13f5069a1bc260a2f77a76f1300aa27fd7b060ace3f2",
    "boxes-quantized-meshopt": "177c2a491f86508c7a20a108c2e4889dafe274571b090baea665a1b79b6da4aa",
    "terrain": "8fe268c9bce8e81d1f31cef101cf44521edc29a156388abb0283a5e883387624",
    "season-set": "9c459f12e226bd774ba6d16f5fd15c25b8a76fd0b66445353f25cdf3667b8e38",
}


def test_default_output_is_pinned(monkeypatch: pytest.MonkeyPatch) -> None:
    import dataclasses
    import hashlib

    from three_dgeo_tiles.gltf import writer

    monkeypatch.setattr(writer, "GENERATOR", "3dgeo-tiles pinned")
    spec, rows = boxes()
    table = build_property_table(rows)
    terrain_table = build_property_table([{"feature_id": "terrain:t", "feature_type": "terrain"}])
    codes = (np.arange(len(spec.positions)) % 3 * 64 + 96).astype(np.uint16)
    seasonal = dataclasses.replace(spec, extra_feature_ids=("phenology", codes))
    image = b"\xff\xd8 not decoded by the writer \xff\xd9"
    got = {
        "boxes": build_glb([spec], table),
        "boxes-quantized-meshopt": build_glb([spec], table, encoding=GltfEncoding(True, True)),
        "terrain": build_glb([textured_square()], terrain_table, texture=image),
        "season-set": build_glb([seasonal], table),
    }
    assert {k: hashlib.sha256(v).hexdigest() for k, v in got.items()} == PINNED


def test_quantized_normals_of_zero_area_triangles_are_zero() -> None:
    """A zero-area triangle's normal is NaN. The quantized writer stores it as 0
    without a cast warning, the same bytes as an explicit 0 normal."""
    import dataclasses
    import warnings

    spec, rows = boxes()
    normals = np.array(spec.normals, dtype=np.float64)
    zeroed = normals.copy()
    normals[:3] = np.nan
    zeroed[:3] = 0.0
    table = build_property_table(rows)
    enc = GltfEncoding(quantize=True)
    with warnings.catch_warnings():
        warnings.simplefilter("error", RuntimeWarning)
        nan_glb = build_glb([dataclasses.replace(spec, normals=normals)], table, encoding=enc)
    zero_glb = build_glb([dataclasses.replace(spec, normals=zeroed)], table, encoding=enc)
    assert nan_glb == zero_glb
