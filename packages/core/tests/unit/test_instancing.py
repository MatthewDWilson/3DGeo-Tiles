# SPDX-License-Identifier: AGPL-3.0-or-later
"""Instanced detail trees, the phase 0 spike (ADR 0082)."""

from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst


def write_model(directory: Path, name: str, height: float = 50.0) -> None:
    """A synthetic model in the exported layout: a box trunk and one leaf quad."""
    parts = {
        "branches": (
            np.array([[0, 0, 0], [1, 0, 0], [1, height * 0.6, 0], [0, height * 0.6, 0]], "<f4"),
            np.array([0, 1, 2, 0, 2, 3], "<u4"),
        ),
        "leaves": (
            np.array(
                [[-8, height * 0.5, 0], [8, height * 0.5, 0], [8, height, 0], [-8, height, 0]],
                "<f4",
            ),
            np.array([0, 1, 2, 0, 2, 3], "<u4"),
        ),
    }  # fmt: skip
    meta: dict = {"preset": name, "seed": 1, "generator": "test", "parts": {}}
    for part, (pos, idx) in parts.items():
        files = {}
        for key, arr in (
            ("position", pos),
            ("normal", np.tile(np.array([0, 0, 1], "<f4"), (4, 1))),
            ("uv", np.array([[0, 0], [1, 0], [1, 1], [0, 1]], "<f4")),
            ("index", idx),
        ):
            f = f"{name}.{part}.{key}.bin"
            (directory / f).write_bytes(arr.tobytes())
            files[key] = f
        meta["parts"][part] = {"vertices": 4, "triangles": 2, "files": files}
    (directory / f"{name}.json").write_text(json.dumps(meta))


def test_models_are_normalised(tmp_path: Path) -> None:
    write_model(tmp_path, "m", height=50.0)
    m = inst.load_exported(tmp_path, "m", "broadleaf")
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0) and hi[1] == pytest.approx(inst.REF_HEIGHT_M)
    assert m.crown_radius_m == pytest.approx(8 * inst.REF_HEIGHT_M / 50, rel=0.05)
    assert "MIT" in m.licence


def _part(ys: list[float]) -> inst.Part:
    pos = np.array([[0.0, y, 0.0] for y in ys], np.float32)
    return inst.Part(
        "bark",
        pos,
        np.zeros_like(pos),
        np.zeros((len(ys), 2), np.float32),
        np.array([0, 1, 2], np.uint32),
    )


def test_trunk_base_keeps_the_origin_and_grounds_low_curtains() -> None:
    """m12 batch 9: weeping curtains below the trunk base must not lift the tree."""
    parts = [_part([0.0, 20.0, -4.0])]  # trunk base 0, top 20, a curtain tip 4 below
    (low,) = inst._normalised(parts)
    assert low.positions[:, 1].tolist() == pytest.approx([40 / 24, 10.0, 0.0])  # lifted, shrunk
    (trunk,) = inst._normalised(parts, "trunk")
    assert trunk.positions[:, 1].tolist() == pytest.approx([0.0, 10.0, 0.0])  # tip grounded
    with pytest.raises(ValueError, match="expected"):
        inst._normalised(parts, "roots")


def test_cabbage_tree_is_deterministic() -> None:
    a, b = inst.cabbage_tree(7), inst.cabbage_tree(7)
    assert a.triangles == b.triangles > 100
    for p, q in zip(a.parts, b.parts, strict=True):
        assert np.array_equal(p.positions, q.positions)


def test_placement_scale_limits_the_stretch(tmp_path: Path) -> None:
    write_model(tmp_path, "m")
    m = inst.load_exported(tmp_path, "m", "broadleaf")  # crown radius 1.6 m per 10 m
    sx, sy, sz = inst.placement_scale(m, 20.0, 100.0)  # far wider than the model
    assert sy == pytest.approx(2.0)
    assert sx == sz == pytest.approx(2.0 * (1 + inst.MAX_STRETCH))
    sx, _, _ = inst.placement_scale(m, 20.0, 0.1)
    assert sx == pytest.approx(2.0 * (1 - inst.MAX_STRETCH))


def _glb_json(path: Path) -> dict:
    data = path.read_bytes()
    assert data[:4] == b"glTF"
    (n,) = struct.unpack("<I", data[12:16])
    return json.loads(data[20 : 20 + n])


@pytest.mark.parametrize("embed", [False, True])
def test_instanced_glb(tmp_path: Path, embed: bool) -> None:
    write_model(tmp_path, "m")
    lib = inst.write_library(
        [inst.load_exported(tmp_path, "m", "broadleaf"), inst.cabbage_tree()],
        tmp_path / "assets",
    )
    pl = [
        inst.Placement("m", (0.0, 0.0, 0.0), 0.5, (1.0, 1.0, 1.0), 0),
        inst.Placement("cabbage_tree", (10.0, 1.0, -5.0), 1.0, (0.5, 0.5, 0.5), 1),
        inst.Placement("m", (20.0, 2.0, 0.0), 0.0, (2.0, 2.0, 2.0), 2),
    ]
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(3)]
    box, _size = inst.instanced_glb(
        tmp_path / "tiles" / "t.glb", pl, rows, lib, library_uri="../assets/", embed=embed
    )
    doc = _glb_json(tmp_path / "tiles" / "t.glb")
    assert len(doc["nodes"]) == 2
    for node in doc["nodes"]:
        ext = node["extensions"]
        assert set(ext["EXT_mesh_gpu_instancing"]["attributes"]) == {
            "TRANSLATION", "ROTATION", "SCALE", "_FEATURE_ID_0"
        }  # fmt: skip
        assert ext["EXT_instance_features"]["featureIds"][0]["featureCount"] == 3
    uris = [b.get("uri") for b in doc["buffers"]] + [i.get("uri") for i in doc["images"]]
    if embed:
        assert uris == [None] * len(uris)
    else:
        assert "../assets/m.bin" in uris and "../assets/cabbage_tree.bin" in uris
        assert all(u is None or u.startswith("../assets/") for u in uris)
    # the box holds every instance: the 2x tree at glTF y = 2 is 20 m tall (ENU up = y)
    assert box.max[2] >= 2.0 + 2 * inst.REF_HEIGHT_M - 1e-3
    assert box.min[2] <= 0.0 and box.max[0] >= 20.0
    manifest = json.loads((tmp_path / "assets" / "library.json").read_text())
    assert set(manifest["models"]) == {"m", "cabbage_tree"}
    assert all(m["licence"] for m in manifest["models"].values())


def test_attach_detail() -> None:
    from three_dgeo_tiles.tiles.bounds import Box
    from three_dgeo_tiles.vegetation.stage import _attach_detail

    box = Box.from_points([[0, 0, 0], [1, 1, 1]])
    doc = {"root": {"children": [{"geometricError": 0.0, "content": {"uri": "tiles/3/1_2.glb"}}]}}
    _attach_detail(doc, {"tiles/3/1_2.glb": [{"uris": ["a.glb", "b.glb"], "box": box}]}, 2.0)
    node = doc["root"]["children"][0]
    assert node["geometricError"] == 2.0
    assert node["children"][0]["contents"] == [{"uri": "a.glb"}, {"uri": "b.glb"}]
    assert node["children"][0]["geometricError"] == 0.0


def test_detail_tile_ids_parse(tmp_path: Path) -> None:
    from three_dgeo_tiles.companion import _tile_id

    p = tmp_path / "layers" / "vegetation" / "tiles" / "4" / "12260_40468.trees.glb"
    assert _tile_id(tmp_path, p) == "nztm-q/4/12260/40468"
    assert _tile_id(tmp_path, p.with_name("12260_40468.glb")) == "nztm-q/4/12260/40468"


def test_external_buffers_are_checked(tmp_path: Path) -> None:
    from three_dgeo_tiles.companion import _external_files

    write_model(tmp_path, "m")
    lib = inst.write_library([inst.load_exported(tmp_path, "m", "broadleaf")], tmp_path / "a")
    pl = [inst.Placement("m", (0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 0)]
    rows = [{"feature_id": "tree:t:0", "feature_type": "tree"}]
    inst.instanced_glb(tmp_path / "t" / "x.glb", pl, rows, lib, library_uri="../a/")
    ext = _external_files(tmp_path / "t" / "x.glb")
    assert ext is not None and all(f.is_file() and f.stat().st_size >= n for f, n in ext)
    assert {f.suffix for f, _ in ext} == {".bin", ".png"}  # a missing texture is found too
    inst.instanced_glb(tmp_path / "t" / "y.glb", pl, rows, lib, library_uri="../a/", embed=True)
    assert _external_files(tmp_path / "t" / "y.glb") is None


@pytest.mark.parametrize("embed", [False, True])
def test_a_product_copies_only_the_files_its_tiles_use(tmp_path: Path, embed: bool) -> None:
    """ADR 0149 section 4: the used set is filled where a link is written, over all tiles;
    the library's files, its list and its credits are that set, and nothing dangles."""
    from three_dgeo_tiles.companion import _external_files

    for n in ("a", "b", "c"):
        write_model(tmp_path, n)
    models = [inst.load_exported(tmp_path, n, "broadleaf") for n in ("a", "b", "c")]
    models.append(inst.cabbage_tree())
    lib = {m.name: inst.library_model(m) for m in models}
    drawn = inst.texture_files()
    photo = {"licence": "CC-BY-4.0", "author": "x", "source": "y"}
    textures = inst.TextureSet(
        drawn.files, {**drawn.records, "leaf_broadleaf.png": photo, "leaf_oak.png": photo}
    )
    rows = [{"feature_id": "tree:t:0", "feature_type": "tree"}]
    used: set[str] = set()
    for tile, name in (("1", "a"), ("2", "c"), ("3", "a")):
        pl = [inst.Placement(name, (0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 0)]
        inst.instanced_glb(tmp_path / "t" / f"{tile}.glb", pl, rows, lib, library_uri="../lib/",
                           texture_set=textures, embed=embed, used=used)  # fmt: skip
    digest, credits = inst.write_used_library(lib, tmp_path / "lib", "1", textures, used)
    files = {p.name for p in (tmp_path / "lib").iterdir()} - {"library.json"}
    assert files == used and {f for f in used if f.endswith(".bin")} == {"a.bin", "c.bin"}
    doc = json.loads((tmp_path / "lib" / "library.json").read_text())
    assert set(doc["files"]) == used and set(doc["models"]) == {"a", "c"}
    assert [c["file"] for c in credits] == ["leaf_broadleaf.png"]  # not the unused oak card
    assert digest == inst.library_digest(tmp_path / "lib")
    linked = [_external_files(p) for p in sorted((tmp_path / "t").glob("*.glb"))]
    if embed:
        assert linked == [None] * 3
    else:
        assert {f.name for ext in linked for f, _ in ext or ()} == used
        assert all(f.is_file() for ext in linked for f, _ in ext or ())


# -- phase 1 (ADR 0086) -----------------------------------------------------------------


def test_leaf_textures_are_neutral_with_a_known_mean() -> None:
    import io

    from PIL import Image

    for kind in ("broadleaf", "needle", "strap"):
        im = np.asarray(Image.open(io.BytesIO(inst.leaf_texture(kind))).convert("RGBA"))
        opaque = im[..., 3] > 0
        rgb = im[..., :3][opaque].astype(float) / 255
        assert np.allclose(rgb[:, 0], rgb[:, 1]) and np.allclose(rgb[:, 1], rgb[:, 2])
        assert rgb.mean() == pytest.approx(inst.LEAF_TEXTURE_MEAN, abs=0.01)


def test_tint_factor_averages_the_crown_colour() -> None:
    f = inst.tint_factor("#4a6b3a")
    assert f[3] == 1.0
    assert f[0] * inst.LEAF_TEXTURE_MEAN == pytest.approx(0x4A / 255, abs=1e-3)


def test_library_is_versioned_and_written_once(tmp_path: Path) -> None:
    write_model(tmp_path, "m")
    m = inst.load_exported(tmp_path, "m", "broadleaf")
    _lib, d1 = inst.store_library([m], tmp_path / "store" / "1.0.0", "1.0.0")
    doc = json.loads((tmp_path / "store" / "1.0.0" / "library.json").read_text())
    assert doc["version"] == "1.0.0" and doc["library"] == inst.LIBRARY_ID
    assert set(doc["files"]) >= {"m.bin", "bark.png", "leaf_broadleaf.png"}
    _lib, d2 = inst.store_library([m], tmp_path / "store" / "1.0.0", "1.0.0")  # same: fine
    assert d1 == d2 == inst.library_digest(tmp_path / "store" / "1.0.0")
    with pytest.raises(inst.LibraryMismatchError):  # other models, same version
        inst.store_library([m, inst.cabbage_tree()], tmp_path / "store" / "1.0.0", "1.0.0")


def test_choose_model_follows_the_crown_shape(tmp_path: Path) -> None:
    write_model(tmp_path, "m")  # crown radius 1.6 m per 10 m: narrow
    lib = inst.write_library(
        [inst.load_exported(tmp_path, "m", "broadleaf"), inst.cabbage_tree()], tmp_path / "a"
    )
    wide = lib["cabbage_tree"].model.crown_radius_m > lib["m"].model.crown_radius_m
    rng = np.random.default_rng(1)
    narrow_pick = inst.choose_model(["m", "cabbage_tree"], lib, 10.0, 1.6, rng)
    assert narrow_pick == ("m" if wide else "cabbage_tree")
    r = lib["cabbage_tree" if wide else "m"].model.crown_radius_m
    assert inst.choose_model(["m", "cabbage_tree"], lib, 10.0, r, rng) == (
        "cabbage_tree" if wide else "m"
    )


def test_tints_and_leaf_off_in_the_tile(tmp_path: Path) -> None:
    write_model(tmp_path, "m")
    lib = inst.write_library([inst.load_exported(tmp_path, "m", "broadleaf")], tmp_path / "a")
    pl = [
        inst.Placement("m", (0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 0, tint="#4a6b3a"),
        inst.Placement("m", (5.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 1, tint="#62803f"),
        inst.Placement("m", (9.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 2, tint="#4a6b3a"),
        inst.Placement("m", (12.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 3, leaf_off=True),
    ]
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(4)]
    inst.instanced_glb(tmp_path / "t" / "x.glb", pl, rows, lib, library_uri="../a/")
    doc = _glb_json(tmp_path / "t" / "x.glb")
    assert len(doc["nodes"]) == 3  # two tints and one leaf-off group
    counts = sorted(
        doc["accessors"][n["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]["SCALE"]]["count"]
        for n in doc["nodes"]
    )
    assert counts == [1, 1, 2]
    leafoff = next(n for n in doc["nodes"] if n["name"].endswith("_leafoff"))
    prims = doc["meshes"][leafoff["mesh"]]["primitives"]
    assert [doc["materials"][p["material"]]["name"] for p in prims] == ["bark"]
    leaf_mats = [m for m in doc["materials"] if m["name"].startswith("leaves")]
    assert len(leaf_mats) == 2 and len(doc["images"]) == 2  # one texture per kind
    assert doc["buffers"][1]["uri"] == "../a/m.bin" and len(doc["buffers"]) == 2
    assert inst.tile_triangles(pl, lib) == 3 * 4 + 2  # three trees with leaves, one bare


def test_publish_libraries(tmp_path: Path) -> None:
    from three_dgeo_tiles.publish import PublishError, publish_libraries

    write_model(tmp_path, "m")
    m = inst.load_exported(tmp_path, "m", "broadleaf")
    _lib, digest = inst.store_library([m], tmp_path / "store" / "trees" / "1.0.0", "1.0.0")
    product = tmp_path / "out" / "aoi" / "fp"
    product.mkdir(parents=True)
    libs = [{"id": "trees", "version": "1.0.0", "sha256": digest}]
    (product / "manifest.json").write_text(json.dumps({"libraries": libs}))
    out = tmp_path / "out" / "libraries"
    (dest,) = publish_libraries(product, tmp_path / "store", out)
    assert (dest / "m.bin").is_file() and dest == out / "trees" / "1.0.0"
    assert publish_libraries(product, tmp_path / "store", out) == [dest]  # again: no-op
    (product / "manifest.json").write_text(json.dumps({"libraries": [{**libs[0], "sha256": "0"}]}))
    with pytest.raises(PublishError):
        publish_libraries(product, tmp_path / "store", out)


def test_serve_routes_libraries(tmp_path: Path) -> None:
    from three_dgeo_tiles.serve import _Handler

    product = tmp_path / "out" / "aoi" / "fp"
    product.mkdir(parents=True)
    h = _Handler.__new__(_Handler)
    h.product_dir, h.viewer_dir = product, tmp_path / "viewer"
    want = tmp_path / "out" / "libraries" / "trees" / "1.0.0" / "m.bin"
    assert Path(h.translate_path("/libraries/trees/1.0.0/m.bin")) == want.resolve()
    assert "__forbidden__" in h.translate_path("/libraries/../aoi/fp/tileset.json")


def test_archetypes_without_a_model_stay_merged() -> None:
    """ADR 0086: archetypes without a model (mangroves; the arid forms until A3, palms
    until ADR 0090) are not drawn as a broadleaf model; they keep their archetype."""
    from three_dgeo_tiles.vegetation.archetypes import KINDS
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, kept_archetype

    assert set(DETAIL_MODELS) <= set(KINDS)
    assert {"mangrove"}.isdisjoint(DETAIL_MODELS)
    trees = {
        "a": [{"row": {"feature_id": "t1"}, "kind": "round_broadleaf"},
              {"row": {"feature_id": "t2"}, "kind": "palm"}],
        "b": [{"row": {"feature_id": "t3"}, "kind": "mangrove"},
              {"row": {"feature_id": "t4"}, "kind": "conifer"}],
    }  # fmt: skip
    assert kept_archetype(trees, DETAIL_MODELS) == {"t3"}  # palms have models (ADR 0090)


def test_needle_tufts_cover_more_of_the_card() -> None:
    """ADR 0088: the scattered needles covered 22.5% of the card and the pine read as
    sparse; the tufts cover about 30%."""
    import io

    from PIL import Image

    alpha = np.asarray(Image.open(io.BytesIO(inst.leaf_texture("needle"))))[..., 3]
    assert 0.27 < float((alpha > 0).mean()) < 0.4


def test_conifers_choose_between_a_narrow_and_a_mature_pine() -> None:
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS

    assert DETAIL_MODELS["conifer"] == ["pine_medium", "pine_mature"]


def _photo_dir(tmp_path: Path, name: str = "bark_pine.png", sha: str | None = None) -> Path:
    import hashlib

    d = tmp_path / "tex"
    d.mkdir(parents=True)
    data = inst.bark_texture(seed=9)
    (d / name).write_bytes(data)
    rec = {
        "sha256": sha or hashlib.sha256(data).hexdigest(),
        "source": "https://example.org/file",
        "author": "A. Person",
        "licence": "CC BY 4.0",
    }
    (d / "textures.json").write_text(json.dumps({"textures": {name: rec}}))
    return d


def test_photo_textures_replace_generated_ones_with_their_records(tmp_path: Path) -> None:
    """ADR 0088: a texture from textures_dir replaces the generated one, and its source,
    author and licence go into library.json; the others stay generated."""
    d = _photo_dir(tmp_path)
    ts = inst.texture_files(d)
    assert ts.files["bark_pine.png"] == (d / "bark_pine.png").read_bytes()
    assert ts.files["bark.png"] == inst.texture_files().files["bark.png"]
    m = inst.cabbage_tree()
    inst.write_library([m], tmp_path / "lib", "9.9.9", ts)
    doc = json.loads((tmp_path / "lib" / "library.json").read_text())
    assert doc["textures"]["bark_pine.png"]["licence"] == "CC BY 4.0"
    assert doc["textures"]["bark_pine.png"]["author"] == "A. Person"
    assert doc["textures"]["bark.png"]["licence"] == inst.GENERATED_TEXTURES


def test_photo_textures_are_checked(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="sha256"):
        inst.texture_files(_photo_dir(tmp_path, sha="0" * 64))
    with pytest.raises(ValueError, match="unknown texture"):
        inst.texture_files(_photo_dir(tmp_path / "b", name="leaf_unknown.png"))


def test_bark_material_per_kind() -> None:
    assert inst.cabbage_tree().parts[0].name == "bark_cabbage"
    for part in ("bark", "bark_pine", "bark_cabbage"):
        assert inst.MATERIALS[part]["texture"] in inst.texture_files().files


def test_library_inputs_enter_the_fingerprint_only_when_instancing_is_on(
    tmp_path: Path,
) -> None:
    """ADR 0088: a new model file, texture set or library version changes the vegetation
    fingerprint when instancing is on (A1's detail tiles were otherwise reused); with
    instancing off the stage adds nothing."""
    from types import SimpleNamespace

    from three_dgeo_tiles.vegetation.stage import EXPORTED_MODELS, VegetationStage

    mdir = tmp_path / "models"
    mdir.mkdir()
    for name, _leaf, _bark in EXPORTED_MODELS:
        files = {"position": f"{name}.p.bin", "index": f"{name}.i.bin"}
        (mdir / f"{name}.json").write_text(json.dumps({"parts": {"b": {"files": files}}}))
        for f in files.values():
            (mdir / f).write_bytes(name.encode())
    stage = VegetationStage()

    def extra(season: str | None = None, **inst_cfg: Any) -> dict[str, Any]:
        cfg = {"enabled": True, "models_dir": str(mdir), **inst_cfg}
        tree = {"season": {"mode": season}} if season else {}
        style = SimpleNamespace(section=lambda name: tree if name == "tree" else {})
        ctx = SimpleNamespace(config={"vegetation": {"instancing": cfg}}, style=style)
        return stage.extra_fingerprint(ctx)

    base = extra()
    assert base["tree_library"]["version"] == inst.LIBRARY_VERSION
    assert base["tree_library"]["textures"] == "generated"
    assert base["taxa_resolve"] == 2  # ADR 0091 amendment: the genus-model step
    assert extra(library={"version": "9.0.0"}) != base
    assert extra(textures_dir=str(_photo_dir(tmp_path))) != base
    (mdir / "pine_mature.p.bin").write_bytes(b"retuned")
    assert extra() != base
    # ADR 0090: the generators' code is in it too (a texture fix reused stale tiles)
    assert set(base["tree_library"]["generators"]) == {
        "instancing.py",
        "desert_models.py",
        "rosette_models.py",
        "amazon_models.py",
        "clump_models.py",
        "root_models.py",
        "tiered_models.py",
        "tropical_models.py",
        "nz_models.py",
        "emergent_models.py",
        "stiltpalm_models.py",
        "baobab_models.py",
        "nzforest_models.py",
        "africa_models.py",
        "samerica_models.py",
        "sea_models.py",
        "conifer2_models.py",
        "dryland_models.py",
        "pandanus_models.py",
        "kunzea_models.py",
        "malaysia_models.py",
        "grass_models.py",
        "wetland_models.py",
        "fern_models.py",
        "floor_models.py",
        "arid_models.py",
        "shrub_models.py",
        "town_models.py",
        "crop_models.py",
    }
    # ADR 0095: the far season codes re-run seasonal products only
    assert "far_seasons" not in base and "far_seasons" not in extra("leaf_on")
    assert extra("time_slider")["far_seasons"] == "1"
    no_season = SimpleNamespace(section=lambda name: {})
    off = SimpleNamespace(
        config={"vegetation": {"instancing": {"enabled": False}}}, style=no_season
    )
    assert stage.extra_fingerprint(off) == {}
    # ADR 0104: leaf habit re-runs products with a season block only
    assert "leaf_habit" not in base and extra("leaf_on")["leaf_habit"] == "1"


def test_photo_textures_are_credited_in_the_product_attribution(tmp_path: Path) -> None:
    """ADR 0088: CC BY textures in the tree library are credited in ATTRIBUTION.md (and
    attribution.json); generated textures are not listed, and products without photo
    textures keep their attribution unchanged."""
    from three_dgeo_tiles.tiles.stage import asset_credits, attribution_md

    credits = inst.texture_credits(inst.texture_files(_photo_dir(tmp_path)))
    assert [c["file"] for c in credits] == ["bark_pine.png"]
    assert credits[0]["author"] == "A. Person" and credits[0]["licence"] == "CC BY 4.0"
    assert inst.texture_credits(inst.texture_files()) == []
    merged = asset_credits([{"asset_credits": credits}, {}, {"asset_credits": credits}])
    assert merged == credits  # once each
    src = {"title": "T", "licence": "L", "attribution": "A"}
    plain = attribution_md({"sources": [src]})
    md = attribution_md({"sources": [src], "assets": merged})
    assert md.startswith(plain.rstrip("\n"))
    assert "## Tree library textures" in md and "A. Person; CC BY 4.0" in md
    assert "https://example.org/file" in md


def test_texture_credits_carry_the_source_title_and_credit(tmp_path: Path) -> None:
    """ADR 0150 part 1: a texture record with the source's ``title`` and ``credit`` is
    credited as "title (link), credit, licence" (CC BY 2.0 and 3.0 ask for the title);
    records without them keep the older line."""
    from three_dgeo_tiles.tiles.stage import attribution_md

    d = _photo_dir(tmp_path)
    doc = json.loads((d / "textures.json").read_text())
    full = "(c) A. Person, some rights reserved (CC BY)"
    doc["textures"]["bark_pine.png"] |= {"title": "Pine bark.jpg", "credit": full}
    (d / "textures.json").write_text(json.dumps(doc))
    credits = inst.texture_credits(inst.texture_files(d))
    assert credits[0]["title"] == "Pine bark.jpg" and credits[0]["credit"] == full
    md = attribution_md({"sources": [], "assets": credits})
    assert f"[Pine bark.jpg](https://example.org/file), {full}, CC BY 4.0." in md
    older = inst.texture_credits(inst.texture_files(_photo_dir(tmp_path / "b")))
    assert "title" not in older[0] and "credit" not in older[0]


def test_make_textures_words_each_credit_as_its_source_does() -> None:
    """make_textures.credit_of over every texture source: the source's own attribution
    where it names the author, the author before a bare rights phrase, else the author;
    every credit names its author and every source has a title."""
    import importlib.util
    import sys

    root = Path(__file__).resolve().parents[4] / "scripts" / "spike_instancing"
    spec = importlib.util.spec_from_file_location("make_textures", root / "make_textures.py")
    assert spec and spec.loader
    mt = importlib.util.module_from_spec(spec)
    sys.path.insert(0, str(root))  # make_textures imports blossom_cards beside it
    try:
        spec.loader.exec_module(mt)
    finally:
        sys.path.remove(str(root))
    assert mt.credit_of({"author": "S. More", "attribution": "no rights reserved (CC0)"}) == (
        "S. More, no rights reserved (CC0)"
    )
    inat = "(c) C. Young, some rights reserved (CC BY)"
    assert mt.credit_of({"author": "C. Young (iNaturalist cy)", "attribution": inat}) == inat
    herb = "Herbarium X, specimen N1 (CC BY 4.0)"
    assert mt.credit_of({"author": "Herbarium X (Garden Y)", "attribution": herb}) == herb
    assert mt.credit_of({"author": "A. Person"}) == "A. Person"
    sources = json.loads((root / "texture_sources.json").read_text(encoding="utf-8"))
    for t in sources["textures"]:
        assert t["title"].strip(), t["file"]
        credit = mt.credit_of(t)
        name = t["author"].split(" (")[0]
        assert name in credit or credit.startswith("(c)"), (t["file"], credit)


def test_detail_models_are_data() -> None:
    """ADR 0088: the models and the shapes they stand in for come from tree_models.json;
    every entry names a source the stage can load and known leaf and bark kinds."""
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, EXPORTED_MODELS, TREE_MODELS

    names = [m["name"] for m in TREE_MODELS]
    assert len(set(names)) == len(names)
    for m in TREE_MODELS:
        assert m["source"] in ("exported", "generated")
        if m["source"] == "generated":
            assert m["name"] in inst.GENERATED_MODELS
        assert f"leaves_{m['leaf']}" in inst.MATERIALS
        assert ("bark" if m["bark"] == "broadleaf" else f"bark_{m['bark']}") in inst.MATERIALS
        # a taxon, or a state of a tree (dying, dead, cut; ADR 0096), or a size of a group
        # whose other members name the taxa (a grouped model is drawn for any of its
        # group's names, chosen by height: taxa.size_groups)
        grouped = m.get("group") and any(
            o.get("species") for o in TREE_MODELS if o.get("group") == m["group"]
        )
        # library 1.14.0: a model drawn by shape may name no taxon (oak_medium, multistem:
        # their taxa moved to the Quercus and Magnolia models)
        by_shape = m.get("by_shape", True) and m.get("source") == "exported"
        assert m["shapes"] and (
            m.get("species")
            or m.get("state") in ("dying", "dead", "cut")
            or grouped
            or by_shape
            or m.get("variant_of")
            or m.get("low_of")
        ), m["name"]
    assert "cabbage_tree" in DETAIL_MODELS["round_broadleaf"]
    assert ("pine_mature", "needle", "pine") in EXPORTED_MODELS


def test_height_range_limits_a_model_unless_none_fits() -> None:
    small, big = inst.cabbage_tree(), inst.cabbage_tree(seed=8)
    lib = {
        "small": inst.library_model(inst.Model("small", small.parts, licence="x", source="x")),
        "big": inst.library_model(inst.Model("big", big.parts, licence="x", source="x")),
    }
    heights = {"small": (0.0, 6.0), "big": (6.0, 40.0)}
    rng = np.random.default_rng(1)
    picks = {inst.choose_model(["small", "big"], lib, 12.0, 3.0, rng, heights) for _ in range(20)}
    assert picks == {"big"}
    only_small = {"small": (0.0, 6.0)}
    pick = inst.choose_model(["small"], lib, 12.0, 3.0, rng, only_small)
    assert pick == "small"  # nothing fits: the range is ignored


def test_cabbage_tree_has_tufts_and_a_straw_skirt() -> None:
    m = inst.cabbage_tree()
    assert [q.name for q in m.parts] == ["bark_cabbage", "leaves_strap", "skirt_cabbage"]
    assert inst.MATERIALS["skirt_cabbage"]["color"][:3] != [1, 1, 1]  # not palette-tinted
    assert 4000 < m.triangles < 10000


def test_evergreen_models_are_marked_in_the_data() -> None:
    """ADR 0088: a leaf-off tree is deciduous, so it is never drawn as tī kōuka or a pine
    (the leaf-off render showed a bare tī kōuka); the evergreen flag is data."""
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, EVERGREEN

    assert {"cabbage_tree", "pine_medium", "pine_mature", "saguaro"} <= EVERGREEN
    deciduous = [n for n in DETAIL_MODELS["round_broadleaf"] if n not in EVERGREEN]
    assert deciduous == ["oak_medium", "ash_medium", "jacaranda", "multistem"]


def test_desert_plants_are_in_the_library() -> None:
    """ADR 0089 (A3): every arid archetype has detail models; the saguaro is drawn at its
    own proportions (its measured crown is the CHM's blur of a narrow column)."""
    from three_dgeo_tiles.vegetation import desert_models as dm
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, NO_STRETCH

    assert DETAIL_MODELS["columnar_succulent"] == ["saguaro"]
    assert set(DETAIL_MODELS["desert_shrub"]) == {"creosote", "prickly_pear", "ocotillo"}
    assert set(DETAIL_MODELS["desert_broadleaf"]) == {"palo_verde", "mesquite"}
    assert {"saguaro"} == NO_STRETCH
    for make in (dm.saguaro, dm.prickly_pear, dm.ocotillo):
        m = make()
        lo, hi = m.bounds
        assert abs(hi[1] - inst.REF_HEIGHT_M) < 1e-3 and abs(lo[1]) < 1e-3
        for q in m.parts:
            assert q.name in inst.MATERIALS
            assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
    s = dm.saguaro()
    assert inst.placement_scale(s, 6.0, 3.0, stretch=False) == (0.6, 0.6, 0.6)


def test_every_material_has_a_generated_texture() -> None:
    """ADR 0089: each material's texture has a generated default, so a library builds with
    no photo textures, and a photo set may replace any subset."""
    files = inst.with_mid_texture(inst.texture_files()).files  # the twins' too (ADR 0101)
    for name, mat in inst.MATERIALS.items():
        assert mat["texture"] in files, name
    for kind in ("oak", "aspen", "pinnate"):
        assert f"leaves_{kind}" in inst.MATERIALS


def test_species_only_models_are_never_chosen_by_shape() -> None:
    """ADR 0090: weeping, rain tree, crownshaft palm and tree fern are in the library but
    not among any shape's models; species input (later) selects them."""
    from three_dgeo_tiles.vegetation import rosette_models as rm
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, SPECIES_ONLY, TREE_MODELS

    amazon = set(inst.GENERATED_MODELS) - {"cabbage_tree", "saguaro", "prickly_pear",
                                            "ocotillo", "fan_palm", "feather_palm",
                                            "crownshaft_palm", "tree_fern"}  # fmt: skip
    amazon -= {n for names in inst.FORM_MODULES.values() for n in names}
    assert len(amazon) == 17  # ADR 0096: in the library, chosen by species or state only
    # library 1.6.0 on: the genus models (a size group per genus) are species-only too
    genus = {m["name"] for m in TREE_MODELS if m.get("group")}
    genus |= {"cupressus_sempervirens"}  # library 1.10.0: a species model outside any group
    genus |= {"acer_negundo", "ficus_small", "populus_nigra"}  # 1.11.0: the same
    genus |= {"brachychiton_rupestris", "corylus_medium", "corylus_small", "populus_nigra_broad"}
    genus |= {"schinus_medium", "schinus_small"}  # 1.12.0: species models, no group
    genus |= {"picea_pungens"}  # 1.13.0: blue spruce, a species model with no group
    genus |= {"quercus_palustris", "quercus_virginiana", "salix_medium", "salix_small"}  # 1.14.0
    genus |= {"salix_babylonica", "prunus_serrulata", "prunus_cerasifera", "acer_palmatum"}
    genus |= {n for names in inst.FORM_MODULES.values() for n in names}  # 1.15.0
    genus |= {"swietenia_macrophylla", "hevea_brasiliensis", "carapa_guianensis"}  # 1.16.0
    genus |= {
        "dacrydium_cupressinum",
        "fitzroya_cupressoides",
        "eucalyptus_regnans",
        "eucalyptus_regnans_small",
        "eucalyptus_deglupta",
        "ficus_religiosa",
        "vachellia_xanthophloea",
    }  # 1.18.0
    genus |= {
        "sequoiadendron_giganteum",
        "sequoiadendron_giganteum_small",
        "quercus_suber",
        "tectona_grandis",
        "tectona_grandis_small",
        "sclerocarya_birrea",
        "colophospermum_mopane",
        "colophospermum_mopane_small",
        "durio_zibethinus",
        "durio_zibethinus_small",
    }  # 1.19.0
    genus |= {
        "combretum_imberbe",
        "embothrium_coccineum",
        "cassia_fistula",
        "paubrasilia_echinata",
        "macadamia_integrifolia",
        "pterocarpus_indicus",
        "cyrtophyllum_fragrans",
    }  # 1.20.0
    genus |= {
        "garcinia_mangostana",
        "artocarpus_heterophyllus",
        "artocarpus_altilis",
        "pinus_thunbergii",
        "pinus_thunbergii_small",
        "pinus_thunbergii_upright",
        "pinus_thunbergii_small_upright",
        "ficus_sycomorus",
        "khaya_senegalensis",
        "shorea_robusta",
    }  # 1.21.0
    # 1.36.0: southern beech (evergreen and deciduous) are species models with no
    # shared group
    genus |= {"nothofagus_medium", "nothofagus_small"}
    assert {"weeping", "raintree", "crownshaft_palm", "tree_fern"} | amazon | genus == SPECIES_ONLY
    assert not SPECIES_ONLY & {n for ms in DETAIL_MODELS.values() for n in ms}
    assert {m["name"] for m in TREE_MODELS} >= SPECIES_ONLY
    assert DETAIL_MODELS["palm"] == ["fan_palm", "feather_palm"]
    for m in (rm.palm("fan"), rm.palm("feather"), rm.palm("crownshaft"), rm.tree_fern()):
        assert m.triangles < 3000  # lean: the leaf detail is in the textures
        assert abs(m.bounds[1][1] - inst.REF_HEIGHT_M) < 1e-3
        for q in m.parts:
            assert q.name in inst.MATERIALS
    with pytest.raises(ValueError, match="unknown palm"):
        rm.palm("coconut")


def test_leaf_textures_survive_mipmapping() -> None:
    """ADR 0090: leaves drawn as thin lines vanish at distance (the GPU samples a small
    mip level, the averaged alpha falls under the 0.5 cutoff), as the first palm fronds
    did. Every generated leaf texture keeps at least 25% coverage at 16 px."""
    import io

    from PIL import Image

    for kind in ("broadleaf", "needle", "fine", "fan", "frond", "fern", "strap"):
        a = Image.open(io.BytesIO(inst.leaf_texture(kind))).getchannel("A")
        small = np.asarray(a.resize((16, 16), Image.Resampling.BOX), dtype=float) / 255
        assert (small >= 0.5).mean() >= 0.25, kind


def test_candidate_models_depend_on_deciduous_not_on_the_season() -> None:
    """A deciduous tree never gets an evergreen model, leaf-on or leaf-off, so the same
    tree has the same model in both builds (the catalogue's seasons pair, #65)."""
    from three_dgeo_tiles.vegetation.stage import EVERGREEN, candidate_models

    sets = {"round_broadleaf": ["oak_medium", "ash_medium", "jacaranda", "cabbage_tree"]}
    lib = set(sets["round_broadleaf"])
    assert "cabbage_tree" in EVERGREEN
    base = {"kind": "round_broadleaf", "models": ()}
    for leaf_off in (False, True):
        deciduous = candidate_models({**base, "deciduous": True, "leaf_off": leaf_off}, sets, lib)
        assert deciduous == ["oak_medium", "ash_medium", "jacaranda"]
        evergreen = candidate_models({**base, "deciduous": False, "leaf_off": leaf_off}, sets, lib)
        assert evergreen == sets["round_broadleaf"]
    # a drawn taxon's models, filtered the same way; unknown models fall back to the set
    taxon = {**base, "models": ("cabbage_tree", "oak_medium"), "deciduous": True}
    assert candidate_models(taxon, sets, lib) == ["oak_medium"]
    only_ever = {**base, "models": ("cabbage_tree",), "deciduous": True}
    assert candidate_models(only_ever, sets, lib) == ["cabbage_tree"]  # nothing else fits
    assert candidate_models({**base, "models": ("nope",)}, sets, lib) == sets["round_broadleaf"]


def test_seasonal_glb_splits_leaves_and_carries_phenology(tmp_path: Path) -> None:
    """ADR 0092: in a seasonal tile each model's leaves and bark are separate nodes that
    share the transforms; the leaves carry each tree's phenology code in a second
    feature-ID set labelled ``phenology``, the bark carries 0 (never changes)."""
    write_model(tmp_path, "m")
    lib = inst.write_library([inst.load_exported(tmp_path, "m", "broadleaf")], tmp_path / "a")
    pl = [
        inst.Placement("m", (0.0, 0.0, 0.0), 0.5, (1.0, 1.0, 1.0), 0, phenology=130),
        inst.Placement("m", (9.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 1, phenology=0),
    ]
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(2)]
    path = tmp_path / "t" / "s.glb"
    inst.instanced_glb(path, pl, rows, lib, library_uri="../a/", seasonal=True)
    doc = _glb_json(path)
    data = path.read_bytes()
    (n,) = struct.unpack("<I", data[12:16])
    blob = data[20 + n + 8 :]
    names = [nd["name"] for nd in doc["nodes"]]
    assert names == ["m_leaves", "m_bark"]
    leaves, bark = doc["nodes"]
    la = leaves["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
    ba = bark["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
    assert la["TRANSLATION"] == ba["TRANSLATION"]  # the same instances
    assert la["_FEATURE_ID_0"] == ba["_FEATURE_ID_0"]

    def values(acc: int) -> list[float]:
        a = doc["accessors"][acc]
        v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, "<f4", a["count"], v["byteOffset"]).tolist()

    assert values(la["_FEATURE_ID_1"]) == [130.0, 0.0]
    assert values(ba["_FEATURE_ID_1"]) == [0.0, 0.0]
    for node in (leaves, bark):
        sets = node["extensions"]["EXT_instance_features"]["featureIds"]
        assert sets[0]["propertyTable"] == 0 and sets[1]["label"] == inst.PHENOLOGY_LABEL
        assert "propertyTable" not in sets[1]
    leaf_mats = {doc["materials"][p["material"]]["name"] for p in doc["meshes"][0]["primitives"]}
    bark_mats = {doc["materials"][p["material"]]["name"] for p in doc["meshes"][1]["primitives"]}
    assert all(m.startswith("leaves") for m in leaf_mats)
    assert not any(m.startswith("leaves") for m in bark_mats)
    # without seasonal, one node per model and no second set (products unchanged)
    inst.instanced_glb(tmp_path / "t" / "p.glb", pl, rows, lib, library_uri="../a/")
    plain = _glb_json(tmp_path / "t" / "p.glb")
    assert [nd["name"] for nd in plain["nodes"]] == ["m"]
    assert (
        "_FEATURE_ID_1"
        not in plain["nodes"][0]["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
    )


def test_flower_cards_add_a_third_node_with_flagged_codes(tmp_path: Path) -> None:
    """Blossom level 2 (owner's §5.4 approval, hub #47, 24 Dec 2026): a model with a
    flower card gets a third node, its leaf geometry with the untinted card material;
    the card node's codes add BLOSSOM_FLAG, its leaf node's add CARD_FLAG (a tree with
    no seasons stays 0); models without a card and non-seasonal tiles are unchanged."""
    from three_dgeo_tiles.vegetation import phenology as ph

    write_model(tmp_path, "m")
    lib = inst.write_library([inst.load_exported(tmp_path, "m", "broadleaf")], tmp_path / "a")
    tex = inst.TextureSet(
        {**inst.texture_files().files, "leaf_t_blossom.png": inst.flower_texture("#EBA9C3")}, {}
    )
    pl = [
        inst.Placement("m", (0.0, 0.0, 0.0), 0.5, (1.0, 1.0, 1.0), 0, phenology=130),
        inst.Placement("m", (9.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 1, phenology=0),
    ]
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(2)]
    path = tmp_path / "t" / "c.glb"
    inst.instanced_glb(path, pl, rows, lib, library_uri="../a/", seasonal=True,
                       texture_set=tex, blossom_cards={"m": "t"})  # fmt: skip
    doc = _glb_json(path)
    data = path.read_bytes()
    (n,) = struct.unpack("<I", data[12:16])
    blob = data[20 + n + 8 :]
    assert [nd["name"] for nd in doc["nodes"]] == ["m_leaves", "m_bark", "m_blossom"]

    def values(node: dict[str, Any]) -> list[float]:
        acc = node["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]["_FEATURE_ID_1"]
        a = doc["accessors"][acc]
        v = doc["bufferViews"][a["bufferView"]]
        return np.frombuffer(blob, "<f4", a["count"], v["byteOffset"]).tolist()

    leaves, bark, card = doc["nodes"]
    assert values(leaves) == [130.0 + ph.CARD_FLAG, 0.0]
    assert values(bark) == [0.0, 0.0]
    assert values(card) == [130.0 + ph.BLOSSOM_FLAG, float(ph.BLOSSOM_FLAG)]
    assert max(ph.CARD_FLAG, ph.BLOSSOM_FLAG) * 2 < 2**24  # exact as float feature IDs
    mats = {doc["materials"][p["material"]]["name"] for p in doc["meshes"][2]["primitives"]}
    assert mats == {"leaves_t_blossom"}
    (mat,) = [m for m in doc["materials"] if m["name"] == "leaves_t_blossom"]
    assert mat["pbrMetallicRoughness"].get("baseColorFactor", [1, 1, 1, 1]) == [1, 1, 1, 1]
    # without the card the tile is the plain seasonal one
    inst.instanced_glb(tmp_path / "t" / "s.glb", pl, rows, lib, library_uri="../a/",
                       seasonal=True, texture_set=tex, blossom_cards={"other": "t"})  # fmt: skip
    assert [nd["name"] for nd in _glb_json(tmp_path / "t" / "s.glb")["nodes"]] == [
        "m_leaves",
        "m_bark",
    ]


def test_blossom_card_kinds_come_from_models_json() -> None:
    """``blossom_card`` in models.json: material and texture names, and a generated
    fallback in the flowering colour of the model's first species with a blossom."""
    models = [
        {"name": "a", "source": "exported", "leaf": "prunus", "species": ["Prunus serrulata"],
         "blossom_card": "prunus_serrulata"},
        {"name": "b", "source": "generated", "species": ["Metrosideros excelsa"],
         "blossom_card": "pohutukawa"},
        {"name": "c", "source": "exported", "leaf": "oak", "species": ["Quercus robur"]},
        {"name": "d", "source": "exported", "leaf": "x", "species": ["Nonesuch"],
         "blossom_card": "plain"},
    ]  # fmt: skip
    kinds = inst.data_kinds(models)["blossom"]
    assert kinds == {"plain": "#FFFFFF", "pohutukawa": "#C41E3A", "prunus_serrulata": "#EBA9C3"}
    assert inst.blossom_cards(models) == {"a": "prunus_serrulata", "b": "pohutukawa",
                                          "d": "plain"}  # fmt: skip
    clash = [*models, {"name": "e", "species": ["Prunus cerasifera"], "blossom_card": "pohutukawa"}]
    with pytest.raises(ValueError, match="two colours"):
        inst.data_kinds(clash)
    png = inst.flower_texture("#C41E3A", seed=3)
    assert png == inst.flower_texture("#C41E3A", seed=3)  # deterministic
    from io import BytesIO

    from PIL import Image

    im = np.asarray(Image.open(BytesIO(png)).convert("RGBA")).astype(int)
    opaque = im[im[..., 3] > 0]
    assert 0.05 < len(opaque) / (im.shape[0] * im.shape[1]) < 0.7  # cut out
    assert (opaque[:, 0] > opaque[:, 1] + 60).mean() > 0.9  # crimson, not tinted green


def test_instanced_materials_take_the_style_roughness(tmp_path: Path) -> None:
    """ADR 0095 (owner, hub #24): the instanced leaves and bark use the style's tree
    roughness, as the merged crowns do, so the switch from far to near stays seamless;
    the default (0.9, every style's value before) keeps the output byte-identical."""
    write_model(tmp_path, "m")
    lib = inst.write_library([inst.load_exported(tmp_path, "m", "broadleaf")], tmp_path / "a")
    pl = [inst.Placement("m", (0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 0)]
    rows = [{"feature_id": "tree:t:0", "feature_type": "tree"}]
    base, same, rough = (tmp_path / "t" / f"{n}.glb" for n in ("base", "same", "rough"))
    inst.instanced_glb(base, pl, rows, lib, library_uri="../a/")
    inst.instanced_glb(same, pl, rows, lib, library_uri="../a/", roughness=0.9)
    inst.instanced_glb(rough, pl, rows, lib, library_uri="../a/", roughness=1.0)
    assert base.read_bytes() == same.read_bytes()
    mats = _glb_json(rough)["materials"]
    assert mats and all(m["pbrMetallicRoughness"]["roughnessFactor"] == 1.0 for m in mats)


def test_leaf_gain_keeps_the_hue_when_it_clips() -> None:
    """ADR 0101: the leaf cards' gain scales every channel down together past 1."""
    f = inst.tint_factor("#c8a030", inst.LEAF_GAIN)
    assert max(f[:3]) == 1.0
    plain = inst.tint_factor("#c8a030")
    assert f[1] / f[0] == pytest.approx(plain[1] / plain[0], rel=1e-3)
    assert inst.tint_factor("#203018", inst.LEAF_GAIN)[1] == pytest.approx(
        inst.LEAF_GAIN * inst.tint_factor("#203018")[1], rel=1e-3
    )


# -- other libraries than the trees' (ADR 0112) ------------------------------------------

#: SHA-256 of tree output made with the defaults, computed with the 0.62.0 module (before
#: ``materials`` and ``library_id`` existed) and the generator version set to "0.0.0".
PINNED_TREES = {
    # library 1.5.0 (ADR 0111): cabbage_tree's licence is CC BY 4.0, not AGPL; the GLBs
    # do not carry it, so only library.json changed. From 0.82.0 the test uses only the
    # built-in leaf and bark kinds, so library batches no longer move this pin
    "assets/library.json": "9dd3b2634b015f2e3aa260434feef8ef8eeea29fa7f1a44868d8bfd0508eacc1",
    # 0.296.0: metadata schema 1.6.0, the evidence columns (ADR 0150 §3); 0.297.0: the
    # three tree fields (ADR 0150 part 2), only the schema moved
    "t.glb": "41df4e6efe0a7e8e6a752c8e19686a76b85a26ce8eae7138bf572d70aec5334d",
    "s.glb": "fcaf30e82b894f8a87f9af1761b1c82de9f64f39f76ec21eeb4f7a2aa37e2515",
}


def test_tree_output_is_unchanged_by_the_new_parameters(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import hashlib

    monkeypatch.setattr(inst, "__version__", "0.0.0")
    # only the built-in kinds: a library batch adding kinds to models.json must not move
    # the pin (each kind adds its fallback textures to every library written)
    monkeypatch.setattr(inst, "_DATA_KINDS", {"leaf": {}, "bark": {}, "blossom": {}})
    monkeypatch.setattr(inst, "MATERIALS", dict(inst._BUILTIN_MATERIALS))
    lib = inst.write_library([inst.cabbage_tree()], tmp_path / "assets", "9.9.9")
    pl = [
        inst.Placement("cabbage_tree", (0.0, 0.0, 0.0), 0.5, (1.0, 1.0, 1.0), 0, tint="#4a6b3a"),
        inst.Placement("cabbage_tree", (10.0, 1.0, -5.0), 1.0, (0.5, 0.5, 0.5), 1, leaf_off=True),
    ]
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(2)]
    inst.instanced_glb(tmp_path / "t.glb", pl, rows, lib, library_uri="../assets/")
    inst.instanced_glb(tmp_path / "s.glb", pl, rows, lib, library_uri="../assets/", seasonal=True)
    got = {f: hashlib.sha256((tmp_path / f).read_bytes()).hexdigest() for f in PINNED_TREES}
    assert got == PINNED_TREES


def _post() -> inst.Model:
    """A 1 m square post, 3 m tall: one untextured part."""
    x = np.array([[-0.5, 0, 0], [0.5, 0, 0], [0.5, 3, 0], [-0.5, 3, 0]], "<f4")
    part = inst.Part(
        "steel",
        x,
        np.tile(np.array([0, 0, 1], "<f4"), (4, 1)),
        np.zeros((4, 2), "<f4"),
        np.array([0, 1, 2, 0, 2, 3], "<u4"),
    )
    return inst.Model("post", (part,), "generated by this project", "test")


POST_MATERIALS = {"steel": {"texture": None, "alpha": False, "color": [0.6, 0.6, 0.62, 1]}}


def test_another_library_has_its_own_id_and_no_tree_fields(tmp_path: Path) -> None:
    inst.write_library([_post()], tmp_path / "lib", "0.1.0", library_id="furniture")
    manifest = json.loads((tmp_path / "lib" / "library.json").read_text())
    assert manifest["library"] == "furniture" and manifest["version"] == "0.1.0"
    assert manifest["textures"] == {} and set(manifest["files"]) == {"post.bin"}
    assert "leaf_texture_mean" not in manifest and "reference_height_m" not in manifest
    assert "crown_radius_m" not in manifest["models"]["post"]
    assert sorted(p.name for p in (tmp_path / "lib").iterdir()) == ["library.json", "post.bin"]
    # stored once; the same version with other content names this library in the error
    inst.store_library([_post()], tmp_path / "s" / "0.1.0", "0.1.0", library_id="furniture")
    with pytest.raises(inst.LibraryMismatchError, match=r"library furniture 0\.1\.0"):
        inst.store_library([], tmp_path / "s" / "0.1.0", "0.1.0", library_id="furniture")


@pytest.mark.parametrize("embed", [False, True])
def test_untextured_materials_from_a_given_table(tmp_path: Path, embed: bool) -> None:
    lib = inst.write_library([_post()], tmp_path / "lib", "0.1.0", library_id="furniture")
    pl = [inst.Placement("post", (float(k), 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k) for k in range(3)]
    rows = [{"feature_id": f"furniture:t:{k}", "feature_type": "furniture"} for k in range(3)]
    inst.instanced_glb(
        tmp_path / "t" / "f.glb", pl, rows, lib,
        library_uri="../lib/", embed=embed, materials=POST_MATERIALS,
    )  # fmt: skip
    doc = _glb_json(tmp_path / "t" / "f.glb")
    (mat,) = doc["materials"]
    assert mat["name"] == "steel"
    assert mat["pbrMetallicRoughness"]["baseColorFactor"] == [0.6, 0.6, 0.62, 1]
    assert "baseColorTexture" not in mat["pbrMetallicRoughness"]
    (prim,) = doc["meshes"][0]["primitives"]
    assert set(prim["attributes"]) == {"POSITION", "NORMAL"}
    assert not {"textures", "images", "samplers"} & set(doc)
    # a part that the table does not list is an error, not a tree material
    with pytest.raises(KeyError):
        inst.instanced_glb(
            tmp_path / "t" / "g.glb", pl, rows, lib, library_uri="../lib/", materials={}
        )


def test_generated_forms_are_registered_with_their_materials() -> None:
    """Library 1.15.0: every generator module's model is in GENERATED_MODELS, and the
    materials and textures it adds are merged into the instancing ones."""
    from three_dgeo_tiles.vegetation import clump_models

    for mod, names in inst.FORM_MODULES.items():
        module = __import__(f"three_dgeo_tiles.vegetation.{mod}", fromlist=["MODELS"])
        assert set(module.MODELS) == set(names), mod
        assert all(n in inst.GENERATED_MODELS for n in names)
    assert clump_models.MATERIALS.items() <= inst.MATERIALS.items()
    assert not set(clump_models.MATERIALS) & set(inst._BUILTIN_MATERIALS)  # never overrides
    assert set(clump_models.TEXTURES) <= set(inst.texture_files().files)


def test_card_photos_take_the_profile_colour() -> None:
    """A flower-card photo's opaque mean is scaled to the sourced blossom colour, so the
    card and the distant tint agree and a dark photo does not render near black."""
    from io import BytesIO

    from PIL import Image

    im = Image.new("RGBA", (8, 8), (0, 0, 0, 0))
    for x in range(4):
        for y in range(8):
            im.putpixel((x, y), (80 + 4 * y, 70, 95, 255))  # a dark lavender photo
    for y in range(8):
        im.putpixel((4, y), (60, 120, 50, 255))  # a leaf in the card
    buf = BytesIO()
    im.save(buf, "PNG")
    out = np.asarray(Image.open(BytesIO(inst.card_to_colour(buf.getvalue(), "#8B7ECF"))))
    flowers = out[:, :4]
    assert np.allclose(flowers[..., :3].reshape(-1, 3).mean(axis=0), [0x8B, 0x7E, 0xCF], atol=1.5)
    assert (out[:, 4] == [60, 120, 50, 255]).all()  # the leaf keeps its own colour
    assert (out[:, 5:, 3] == 0).all()  # alpha untouched
    assert (out[:, 5:, :3] == [0x8B, 0x7E, 0xCF]).all()  # the mip bleed takes the colour
    assert flowers[..., 0].std() > 0  # detail kept


def test_card_leaf_hue_is_opt_in() -> None:
    """A card's ``leaf_hue`` keeps non-green leaves (bronze, hue about 25 degrees) out of
    the flower mean; without the key they count as flower."""
    rgba = np.zeros((1, 3, 4))
    rgba[0, 0] = [240, 180, 200, 255]  # pink petal, hue about 340
    rgba[0, 1] = [150, 90, 40, 255]  # bronze young leaf, hue about 27
    rgba[0, 2] = [220, 180, 40, 255]  # gold (kowhai-like), hue about 47
    assert inst.card_flowers(rgba).tolist() == [[True, True, True]]
    assert inst.card_flowers(rgba, [10, 40]).tolist() == [[True, False, True]]


def test_generated_forms_wind_towards_their_normals() -> None:
    """Every generated form's triangles face the way their vertex normals do (zero-area
    triangles aside), like the exported models, so single-sided bark is lit outside."""
    for module in inst._form_modules():
        for name, make in module.MODELS.items():
            for q in make().parts:
                p = q.positions.astype(np.float64)
                t = q.indices.astype(np.int64).reshape(-1, 3)
                face = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
                real = np.linalg.norm(face, axis=1) > 1e-12
                facing = np.einsum("ij,ij->i", face, q.normals[t].sum(axis=1))[real]
                assert (facing > 0).all(), (name, q.name)


def test_form_materials_do_not_depend_on_import_order() -> None:
    """Importing a form module before ``instancing`` still registers its materials: no
    form module may import ``instancing`` at module level (a cycle would read the
    module's ``MATERIALS`` before it is defined)."""
    import subprocess
    import sys

    for mod in inst.FORM_MODULES:
        code = (
            f"import three_dgeo_tiles.vegetation.{mod} as m\n"
            "from three_dgeo_tiles.vegetation import instancing as inst\n"
            "assert set(getattr(m, 'MATERIALS', {})) <= set(inst.MATERIALS), m.__name__\n"
        )
        subprocess.run([sys.executable, "-c", code], check=True)


def _write_fruit(directory: Path, name: str, ys: tuple[float, float] = (20, 22)) -> None:
    """:func:`write_model` plus an exported ``fruit_test`` part (the M12 agent's fruit
    export layout): one quad on the trunk from ``ys[0]`` to ``ys[1]``."""
    write_model(directory, name)
    meta = json.loads((directory / f"{name}.json").read_text())
    files = {}
    y0, y1 = ys
    for key, arr in (
        ("position", np.array([[0, y0, 1], [2, y0, 1], [2, y1, 1], [0, y1, 1]], "<f4")),
        ("normal", np.tile(np.array([0, 0, 1], "<f4"), (4, 1))),
        ("uv", np.array([[0, 0], [1, 0], [1, 1], [0, 1]], "<f4")),
        ("index", np.array([0, 1, 2, 0, 2, 3], "<u4")),
    ):
        f = f"{name}.fruit_test.{key}.bin"
        (directory / f).write_bytes(arr.tobytes())
        files[key] = f
    meta["parts"]["fruit_test"] = {"vertices": 4, "triangles": 2, "files": files,
                                   "fruit": True, "kind": "test", "count": 1}  # fmt: skip
    (directory / f"{name}.json").write_text(json.dumps(meta))


def _instance_codes(path: Path) -> dict[str, list[float]]:
    """Node name to its instances' phenology codes (``_FEATURE_ID_1``)."""
    doc = _glb_json(path)
    data = path.read_bytes()
    (n,) = struct.unpack("<I", data[12:16])
    blob = data[20 + n + 8 :]
    out = {}
    for node in doc["nodes"]:
        acc = node["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]["_FEATURE_ID_1"]
        a = doc["accessors"][acc]
        v = doc["bufferViews"][a["bufferView"]]
        out[node["name"]] = np.frombuffer(blob, "<f4", a["count"], v["byteOffset"]).tolist()
    return out


def test_fruit_part_is_its_own_node_in_seasonal_tiles_only(tmp_path: Path) -> None:
    """§5.4 amendment (0.118.0): a model's ``fruit_<kind>`` part is never drawn with the
    tree; a seasonal tile gives a model with a fruit profile one more node, only the fruit,
    sharing the transforms, codes = the fruit profile's code with the tree's jitter +
    FRUIT_FLAG (the flag alone for a tree with no seasons). Static tiles, mid-range twins
    and models without a fruit profile draw no fruit."""
    from three_dgeo_tiles.vegetation import phenology as ph

    _write_fruit(tmp_path, "f")
    m = inst.load_exported(tmp_path, "f", "broadleaf", fruit_part="fruit_test")
    assert [q.name for q in m.parts] == ["bark", "leaves_broadleaf", "fruit_test"]
    twin = inst.mid_model(m)
    assert not [q for q in twin.parts if q.name.startswith(inst.FRUIT_PREFIX)]
    leafless = inst.Model("bare", tuple(q for q in m.parts if q.name != "leaves_broadleaf"),
                          "test", "test")  # fmt: skip
    assert [q.name for q in inst.mid_model(leafless).parts] == ["bark"]
    lib = inst.write_library([m, twin], tmp_path / "a")
    elm = ph.code("ulmus", -3)  # a deciduous tree: its own profile, jitter -3
    pl = [
        inst.Placement("f", (0.0, 0.0, 0.0), 0.5, (1.0, 1.0, 1.0), 0, phenology=elm),
        inst.Placement("f", (9.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 1, phenology=0),
        inst.Placement("f_mid", (5.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 2, phenology=elm),
    ]
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(3)]
    fruits = {"f": "metrosideros", "f_mid": "metrosideros"}
    path = tmp_path / "t" / "s.glb"
    inst.instanced_glb(path, pl, rows, lib, library_uri="../a/", seasonal=True, fruits=fruits)
    doc = _glb_json(path)
    assert [nd["name"] for nd in doc["nodes"]] == [
        "f_leaves", "f_bark", "f_fruit", "f_mid_leaves", "f_mid_bark",
    ]  # fmt: skip
    codes = _instance_codes(path)
    assert codes["f_leaves"] == [float(elm), 0.0]
    assert codes["f_fruit"] == [
        float(ph.code("metrosideros", -3) + ph.FRUIT_FLAG),
        float(ph.FRUIT_FLAG),
    ]

    def mats(node: str) -> set[str]:
        (nd,) = [x for x in doc["nodes"] if x["name"] == node]
        return {doc["materials"][p["material"]]["name"]
                for p in doc["meshes"][nd["mesh"]]["primitives"]}  # fmt: skip

    assert mats("f_fruit") == {"fruit_test"}
    assert "fruit_test" not in mats("f_bark") | mats("f_leaves")
    (fm,) = [x for x in doc["materials"] if x["name"] == "fruit_test"]
    assert "alphaMode" not in fm and fm["doubleSided"] is False  # opaque
    assert fm["pbrMetallicRoughness"]["baseColorFactor"] == [1, 1, 1, 1]  # not tinted
    img = doc["images"][doc["textures"][fm["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
                        ["source"]]  # fmt: skip
    assert img["uri"] == "../a/fruit_test.png"
    # the transforms are the tree's
    (fr,) = [x for x in doc["nodes"] if x["name"] == "f_fruit"]
    (lv,) = [x for x in doc["nodes"] if x["name"] == "f_leaves"]
    a, b = (x["extensions"]["EXT_mesh_gpu_instancing"]["attributes"] for x in (fr, lv))
    assert {k: a[k] for k in ("TRANSLATION", "ROTATION", "SCALE")} == {
        k: b[k] for k in ("TRANSLATION", "ROTATION", "SCALE")
    }
    # a static tile, or a model without a fruit profile: no fruit anywhere
    for name, kw in (("static.glb", {}), ("nofruit.glb", {"seasonal": True})):
        inst.instanced_glb(tmp_path / "t" / name, pl, rows, lib, library_uri="../a/",
                           fruits=fruits if name == "static.glb" else None, **kw)  # fmt: skip
        d = _glb_json(tmp_path / "t" / name)
        used = {d["materials"][p["material"]]["name"]
                for mesh in d["meshes"] for p in mesh["primitives"]}  # fmt: skip
        assert "fruit_test" not in used and not [x for x in d["nodes"] if "fruit" in x["name"]]
    # the triangle count leaves the fruit out (it is drawn only in season)
    assert inst.tile_triangles(pl[:1], lib) == 4


def test_fruit_needs_its_part_and_a_profile_window(tmp_path: Path) -> None:
    write_model(tmp_path, "m")
    with pytest.raises(ValueError, match="no such part"):
        inst.load_exported(tmp_path, "m", "broadleaf", fruit_part="fruit_x")
    with pytest.raises(ValueError, match="must start with"):
        inst.load_exported(tmp_path, "m", "broadleaf", fruit_part="berries")
    models = [{"name": "a", "source": "exported", "leaf": "x",
               "fruit": {"part": "fruit_jack", "profile": "metrosideros"}}]  # fmt: skip
    with pytest.raises(ValueError, match="no fruit window"):
        inst.data_kinds(models)
    with pytest.raises(ValueError, match="unknown fruit profile"):
        inst.data_kinds([{**models[0], "fruit": {"part": "fruit_jack", "profile": "nope"}}])
    with pytest.raises(ValueError, match="fruit_<kind>"):
        inst.data_kinds([{**models[0], "fruit": {"part": "jack", "profile": "metrosideros"}}])
    assert inst.fruit_profiles(models) == {"a": "metrosideros"}
    assert inst.fruit_part_of(models[0]) == "fruit_jack" and inst.fruit_part_of({}) is None
    # the shipped library (M12 fruit, library 1.21.0: trunk-borne fruit; 1.22.0: twig-tip
    # breadfruit and hanging Cassia pods)
    assert inst.data_kinds()["fruit"] == {
        "breadfruit": "#ABBA42",
        "cassia_pod": "#2A1E16",
        "durian": "#7F7A35",
        "fig": "#B8783F",
        "jackfruit": "#A8A040",
        "persimmon": "#D9731C",
    }
    assert inst.fruit_profiles() == {
        "artocarpus_altilis": "artocarpus-altilis",
        "artocarpus_heterophyllus": "artocarpus-heterophyllus",
        "cassia_fistula": "cassia-fistula",
        "durio_zibethinus": "durio-zibethinus",
        "diospyros_medium": "diospyros",
        "durio_zibethinus_small": "durio-zibethinus",
        "ficus_sycomorus": "ficus-sycomorus",
    }
    # materials and textures exactly for the kinds the shipped models name
    kinds = [
        "fruit_breadfruit",
        "fruit_cassia_pod",
        "fruit_durian",
        "fruit_fig",
        "fruit_jackfruit",
        "fruit_persimmon",
    ]
    assert sorted(k for k in inst.MATERIALS if k.startswith(inst.FRUIT_PREFIX)) == kinds
    tex = sorted(k for k in inst.texture_files().files if k.startswith(inst.FRUIT_PREFIX))
    assert tex == [f"{k}.png" for k in kinds]
    jack = [{**models[0], "fruit": {"part": "fruit_jackfruit", "profile": "metrosideros"}}]
    with pytest.raises(ValueError, match="no fruit window"):  # a known kind still needs one
        inst.data_kinds(jack)


def test_fruit_parts_load_and_never_move_the_tree(tmp_path: Path) -> None:
    """Every ``fruit_<kind>`` part of an export loads, scaled and shifted with the tree,
    but the base and the height come from branches and leaves only; a model without
    fruit loads exactly as before."""
    write_model(tmp_path, "plain")
    _write_fruit(tmp_path, "f", ys=(-5, 60))  # below the base and above the top
    plain = inst.load_exported(tmp_path, "plain", "broadleaf")
    f = inst.load_exported(tmp_path, "f", "broadleaf")  # fruit parts load without the key
    assert [q.name for q in plain.parts] == ["bark", "leaves_broadleaf"]
    assert [q.name for q in f.parts] == ["bark", "leaves_broadleaf", "fruit_test"]
    for a, b in zip(plain.parts, f.parts[:2], strict=True):
        assert np.array_equal(a.positions, b.positions)  # the tree is untouched
    k = inst.REF_HEIGHT_M / 50.0
    ys = f.parts[2].positions[:, 1]
    assert ys.min() == pytest.approx(-5 * k) and ys.max() == pytest.approx(60 * k)
    assert (
        inst.library_model(plain).blob
        == inst.library_model(inst.Model("plain", f.parts[:2], f.licence, f.source)).blob
    )
    assert f.crown_radius_m == pytest.approx(plain.crown_radius_m)


def test_fruit_kinds_with_a_profile_window(monkeypatch: pytest.MonkeyPatch) -> None:
    import copy

    from three_dgeo_tiles.vegetation import phenology as ph

    doc = copy.deepcopy(ph.profiles())
    doc["profiles"]["metrosideros"]["fruit"] = {"start": 0, "end": 30, "colour": "#a0b030"}
    monkeypatch.setattr(ph, "profiles", lambda: doc)
    models = [{"name": "a", "source": "exported", "leaf": "x",
               "fruit": {"part": "fruit_jack", "profile": "metrosideros"}}]  # fmt: skip
    assert inst.data_kinds(models)["fruit"] == {"jack": "#A0B030"}
    # a kind of the M12 agent's exports takes its own colour over the window's
    known = [{**models[0], "fruit": {"part": "fruit_jackfruit", "profile": "metrosideros"}}]
    assert inst.data_kinds(known)["fruit"] == {"jackfruit": "#A8A040"}
    png = inst.fruit_texture("#A0B030", seed=4)
    assert png == inst.fruit_texture("#A0B030", seed=4)
    from io import BytesIO

    from PIL import Image

    im = np.asarray(Image.open(BytesIO(png)).convert("RGBA")).astype(float)
    assert (im[..., 3] == 255).all()  # opaque
    assert np.allclose(im[..., :3].reshape(-1, 3).mean(axis=0), [0xA0, 0xB0, 0x30], atol=4)


def _write_flower(directory: Path, name: str, ys: tuple[float, float] = (30, 26)) -> None:
    """:func:`_write_fruit` plus an exported ``flower_test`` part (the M12 agent's flower
    export layout, ``flower: true``): two crossed vertical cards hanging from ``ys[0]``
    down to ``ys[1]``."""
    _write_fruit(directory, name)
    meta = json.loads((directory / f"{name}.json").read_text())
    y0, y1 = ys
    pos = np.array(
        [[-1, y0, 0], [1, y0, 0], [1, y1, 0], [-1, y1, 0],
         [0, y0, -1], [0, y0, 1], [0, y1, 1], [0, y1, -1]], "<f4",
    )  # fmt: skip
    files = {}
    for key, arr in (
        ("position", pos),
        ("normal", np.array([[0, 0, 1]] * 4 + [[1, 0, 0]] * 4, "<f4")),
        ("uv", np.tile(np.array([[0, 0], [1, 0], [1, 1], [0, 1]], "<f4"), (2, 1))),
        ("index", np.array([0, 1, 2, 0, 2, 3, 4, 5, 6, 4, 6, 7], "<u4")),
    ):
        f = f"{name}.flower_test.{key}.bin"
        (directory / f).write_bytes(arr.tobytes())
        files[key] = f
    meta["parts"]["flower_test"] = {"vertices": 8, "triangles": 4, "files": files,
                                    "flower": True, "kind": "flower_test", "count": 1}  # fmt: skip
    (directory / f"{name}.json").write_text(json.dumps(meta))


def test_flower_part_is_its_own_node_in_seasonal_tiles_only(tmp_path: Path) -> None:
    """§5.4 amendment (owner, hub #47, 25 Dec 2026): a model's ``flower_<kind>`` part is
    never drawn with the tree; a seasonal tile gives a model with a flower profile one
    more node, only the flowers, sharing the transforms, codes = the flower profile's code
    with the tree's jitter + FLOWER_FLAG (the flag alone for a tree with no seasons);
    material alpha-cut, double-sided, untinted. Static tiles, mid-range twins, leaf-off
    trees and models without a flower profile draw no flowers; a model may have fruit
    and flowers."""
    from three_dgeo_tiles.vegetation import phenology as ph

    _write_flower(tmp_path, "f")
    m = inst.load_exported(tmp_path, "f", "broadleaf", fruit_part="fruit_test",
                           flower_part="flower_test")  # fmt: skip
    assert [q.name for q in m.parts] == ["bark", "leaves_broadleaf", "fruit_test", "flower_test"]
    twin = inst.mid_model(m)
    assert not [q for q in twin.parts if q.name.startswith(inst.SEASONAL_PREFIXES)]
    bare = inst.Model("bare", tuple(q for q in m.parts if q.name != "leaves_broadleaf"),
                      "test", "test")  # fmt: skip
    assert [q.name for q in inst.mid_model(bare).parts] == ["bark"]
    lib = inst.write_library([m, twin], tmp_path / "a")
    elm = ph.code("ulmus", -3)
    pl = [
        inst.Placement("f", (0.0, 0.0, 0.0), 0.5, (1.0, 1.0, 1.0), 0, phenology=elm),
        inst.Placement("f", (9.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 1, phenology=0),
        inst.Placement("f", (3.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 2, phenology=elm,
                       leaf_off=True),
        inst.Placement("f_mid", (5.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 3, phenology=elm),
    ]  # fmt: skip
    rows = [{"feature_id": f"tree:t:{k}", "feature_type": "tree"} for k in range(4)]
    fruits = {"f": "metrosideros", "f_mid": "metrosideros"}
    flowers = {"f": "cassia-fistula", "f_mid": "cassia-fistula"}
    path = tmp_path / "t" / "s.glb"
    inst.instanced_glb(path, pl, rows, lib, library_uri="../a/", seasonal=True, fruits=fruits,
                       flowers=flowers)  # fmt: skip
    doc = _glb_json(path)
    assert [nd["name"] for nd in doc["nodes"]] == [
        "f_leaves", "f_bark", "f_fruit", "f_flower",
        "f_leafoff_bark", "f_leafoff_fruit",
        "f_mid_leaves", "f_mid_bark",
    ]  # fmt: skip
    codes = _instance_codes(path)
    flower = ph.code("cassia-fistula", -3) + ph.FLOWER_FLAG
    assert codes["f_flower"] == [float(flower), float(ph.FLOWER_FLAG)]
    assert codes["f_fruit"] == [float(ph.code("metrosideros", -3) + ph.FRUIT_FLAG),
                                float(ph.FRUIT_FLAG)]  # fmt: skip
    # the flag alone on each: below 2^24 and exact as a float
    assert all(c < 2**24 and float(np.float32(c)) == c for c in codes["f_flower"])

    def mats(node: str) -> set[str]:
        (nd,) = [x for x in doc["nodes"] if x["name"] == node]
        return {doc["materials"][p["material"]]["name"]
                for p in doc["meshes"][nd["mesh"]]["primitives"]}  # fmt: skip

    assert mats("f_flower") == {"flower_test"}
    others = [x["name"] for x in doc["nodes"] if x["name"] != "f_flower"]
    assert all("flower_test" not in mats(n) for n in others)
    (fm,) = [x for x in doc["materials"] if x["name"] == "flower_test"]
    assert fm["alphaMode"] == "MASK" and fm["alphaCutoff"] == 0.5 and fm["doubleSided"] is True
    assert fm["pbrMetallicRoughness"]["baseColorFactor"] == [1, 1, 1, 1]  # not tinted
    # brightened: its own texture as an emissive term; no other material has one
    assert fm["emissiveFactor"] == [inst.FLOWER_EMISSIVE] * 3
    assert fm["emissiveTexture"] == fm["pbrMetallicRoughness"]["baseColorTexture"]
    assert all("emissiveFactor" not in x for x in doc["materials"] if x is not fm)
    img = doc["images"][doc["textures"][fm["pbrMetallicRoughness"]["baseColorTexture"]["index"]]
                        ["source"]]  # fmt: skip
    assert img["uri"] == "../a/flower_test.png"
    (fl,) = [x for x in doc["nodes"] if x["name"] == "f_flower"]
    (lv,) = [x for x in doc["nodes"] if x["name"] == "f_leaves"]
    a, b = (x["extensions"]["EXT_mesh_gpu_instancing"]["attributes"] for x in (fl, lv))
    assert {k: a[k] for k in ("TRANSLATION", "ROTATION", "SCALE")} == {
        k: b[k] for k in ("TRANSLATION", "ROTATION", "SCALE")
    }
    # a static tile, or a model without a flower profile: no flowers anywhere
    for name, kw in (("static.glb", {}), ("noflower.glb", {"seasonal": True})):
        inst.instanced_glb(tmp_path / "t" / name, pl, rows, lib, library_uri="../a/",
                           flowers=flowers if name == "static.glb" else None, **kw)  # fmt: skip
        d = _glb_json(tmp_path / "t" / name)
        used = {d["materials"][p["material"]]["name"]
                for mesh in d["meshes"] for p in mesh["primitives"]}  # fmt: skip
        assert "flower_test" not in used and not [x for x in d["nodes"] if "flower" in x["name"]]
    # the triangle count leaves the flowers (and the fruit) out
    assert inst.tile_triangles(pl[:1], lib) == 4


def test_flower_parts_load_and_never_move_the_tree(tmp_path: Path) -> None:
    """Every ``flower_<kind>`` part loads, scaled and shifted with the tree, but the base
    and the height come from branches and leaves only."""
    write_model(tmp_path, "plain")
    _write_flower(tmp_path, "f", ys=(70, -8))  # above the top and below the base
    plain = inst.load_exported(tmp_path, "plain", "broadleaf")
    f = inst.load_exported(tmp_path, "f", "broadleaf")  # flower parts load without the key
    assert [q.name for q in f.parts] == ["bark", "leaves_broadleaf", "fruit_test", "flower_test"]
    for a, b in zip(plain.parts, f.parts[:2], strict=True):
        assert np.array_equal(a.positions, b.positions)
    k = inst.REF_HEIGHT_M / 50.0
    ys = f.parts[3].positions[:, 1]
    assert ys.min() == pytest.approx(-8 * k) and ys.max() == pytest.approx(70 * k)
    assert f.crown_radius_m == pytest.approx(plain.crown_radius_m)


def test_textures_only_a_season_shows_are_copied_too(tmp_path: Path) -> None:
    """ADR 0149 section 4: a blossom card is drawn only on the days a tree flowers, and
    flowers only in their window; a seasonal tile links to both, so a product holds them."""
    models = [inst.cabbage_tree(), inst.GENERATED_MODELS["manuka"]()]
    write_model(tmp_path, "m")
    models.append(inst.load_exported(tmp_path, "m", "broadleaf"))
    lib = {m.name: inst.library_model(m) for m in models}
    rows = [{"feature_id": "tree:t:0", "feature_type": "tree"}]
    extra = {}
    for name, kw, texture in (
        ("m", {"blossom_cards": {"m": "jacaranda"}}, "leaf_jacaranda_blossom.png"),
        ("manuka", {"flowers": {"manuka": "leptospermum"}}, "flower_manuka.png"),
    ):
        pl = [inst.Placement(name, (0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 0)]
        sets: dict[bool, set[str]] = {False: set(), True: set()}
        for seasonal, used in sets.items():
            inst.instanced_glb(tmp_path / "t" / f"{name}{seasonal}.glb", pl, rows, lib,
                               library_uri="../lib/", seasonal=seasonal, used=used, **kw)  # type: ignore[arg-type]  # fmt: skip
        extra[name] = sets[True] - sets[False]
        assert extra[name] == {texture}
        inst.write_used_library(lib, tmp_path / name, "1", inst.texture_files(), sets[True])
        assert (tmp_path / name / texture).is_file()


def test_flower_needs_its_part_and_a_blossom_window(tmp_path: Path) -> None:
    write_model(tmp_path, "m")
    with pytest.raises(ValueError, match="no such part"):
        inst.load_exported(tmp_path, "m", "broadleaf", flower_part="flower_x")
    with pytest.raises(ValueError, match="must start with"):
        inst.load_exported(tmp_path, "m", "broadleaf", flower_part="racemes")
    models = [{"name": "a", "source": "exported", "leaf": "x",
               "flower": {"part": "flower_cassia", "profile": "cassia-fistula"}}]  # fmt: skip
    assert inst.data_kinds(models)["flower"]["cassia"] == "#F2C200"  # the blossom colour
    with pytest.raises(ValueError, match="no blossom window"):
        inst.data_kinds([{**models[0], "flower": {"part": "flower_x", "profile": "ulmus"}}])
    with pytest.raises(ValueError, match="unknown flower profile"):
        inst.data_kinds([{**models[0], "flower": {"part": "flower_x", "profile": "nope"}}])
    for part in ("racemes", "flower_", "fruit_x"):
        with pytest.raises(ValueError, match="flower_<kind>"):
            inst.data_kinds([{**models[0], "flower": {"part": part, "profile": "sophora"}}])
    assert inst.flower_profiles(models) == {"a": "cassia-fistula"}
    assert inst.flower_part_of(models[0]) == "flower_cassia" and inst.flower_part_of({}) is None
    # a model may have both fruit and flowers
    both = [{**models[0], "fruit": {"part": "fruit_cassia_pod", "profile": "cassia-fistula"}}]
    kinds = inst.data_kinds(both)
    assert kinds["flower"] == {"cassia": "#F2C200"} and "cassia_pod" in kinds["fruit"]
    # the shipped library: the golden shower tree's racemes (M12, library 1.23.0) and
    # the grass heads (ADR 0132, library 1.26.0), each kind with its own profile
    shipped = set(inst.data_kinds()["flower"])
    grass = {k for k in shipped if k != "cassia"}
    assert inst.data_kinds()["flower"]["cassia"] == "#F2C200" and grass
    assert grass <= inst.FLOWER_KINDS
    profiles = inst.flower_profiles()
    assert profiles["cassia_fistula"] == "cassia-fistula"
    # kānuka's and mānuka's white flowers (library 1.43.0), then the small plants
    assert profiles["kanuka"] == profiles["kanuka_young"] == "kunzea"
    assert profiles["manuka"] == "leptospermum"
    trees = {"cassia_fistula", "kanuka", "kanuka_young", "manuka"}
    small = {k: v for k, v in profiles.items() if k not in trees}
    assert all(v.startswith(("grass-", "shrub-")) for v in small.values())
    flower_mats = {k for k in inst.MATERIALS if k.startswith(inst.FLOWER_PREFIX)}
    assert flower_mats == {inst.FLOWER_PREFIX + k for k in shipped}
    flower_tex = [k for k in inst.texture_files().files if k.startswith(inst.FLOWER_PREFIX)]
    assert set(flower_tex) == {f"{inst.FLOWER_PREFIX}{k}.png" for k in shipped}


def test_flower_texture_fallback_and_known_photo(tmp_path: Path) -> None:
    """The generated fallback is alpha-cut flowers in the blossom colour; a photo
    ``flower_<kind>.png`` is accepted for a known flower kind (the M12 agent's exports)
    before a model names it; an unknown kind is not."""
    import hashlib
    from io import BytesIO

    from PIL import Image

    png = inst.flower_texture("#F2C200", seed=inst._kind_seed("flower_cassia"))
    im = np.asarray(Image.open(BytesIO(png)).convert("RGBA")).astype(float)
    assert set(np.unique(im[..., 3])) <= {0.0, 255.0} and (im[..., 3] == 0).any()
    opaque = im[im[..., 3] > 0][:, :3]
    assert abs(opaque[:, 0].mean() - opaque[:, 2].mean()) > 100  # yellow, not grey
    for name, ok in (("flower_cassia.png", True), ("flower_nope.png", False)):
        d = tmp_path / name.removesuffix(".png")
        d.mkdir()
        (d / name).write_bytes(png)
        rec = {"sha256": hashlib.sha256(png).hexdigest(), "licence": "CC BY 4.0"}
        (d / "textures.json").write_text(json.dumps({"textures": {name: rec}}))
        if ok:
            ts = inst.texture_files(d)
            assert ts.files[name] == png and ts.records[name] == {"licence": "CC BY 4.0"}
        else:
            with pytest.raises(ValueError, match="unknown texture"):
                inst.texture_files(d)
