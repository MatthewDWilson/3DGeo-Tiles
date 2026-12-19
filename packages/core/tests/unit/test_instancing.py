# SPDX-License-Identifier: AGPL-3.0-or-later
"""Instanced detail trees, the phase 0 spike (ADR 0082)."""

from __future__ import annotations

import json
import struct
from pathlib import Path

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
    from three_dgeo_tiles.companion import _external_buffers

    write_model(tmp_path, "m")
    lib = inst.write_library([inst.load_exported(tmp_path, "m", "broadleaf")], tmp_path / "a")
    pl = [inst.Placement("m", (0.0, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), 0)]
    rows = [{"feature_id": "tree:t:0", "feature_type": "tree"}]
    inst.instanced_glb(tmp_path / "t" / "x.glb", pl, rows, lib, library_uri="../a/")
    ext = _external_buffers(tmp_path / "t" / "x.glb")
    assert ext is not None and all(f.is_file() and f.stat().st_size >= n for f, n in ext)
    inst.instanced_glb(tmp_path / "t" / "y.glb", pl, rows, lib, library_uri="../a/", embed=True)
    assert _external_buffers(tmp_path / "t" / "y.glb") is None
