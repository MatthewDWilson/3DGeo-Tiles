# SPDX-License-Identifier: AGPL-3.0-or-later
"""The tree library gallery (hub #47): layout, per-model values and a small build."""

from __future__ import annotations

import itertools
import json
import struct
from pathlib import Path
from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import gallery as gal
from three_dgeo_tiles.vegetation import instancing as inst

STYLE: dict[str, Any] = {
    "tree": {
        "crown_palette": [
            {"colour": "#111111", "weight": 0.2},
            {"colour": "#4A6B3A", "weight": 0.8},
        ],
        "crown_palette_by_archetype": {"conifer": [{"colour": "#2f4a2c", "weight": 1.0}]},
        "roughness": 0.9,
    }
}


def write_model(directory: Path, name: str) -> None:
    """A synthetic model in the exported layout: a trunk quad and a leaf quad."""
    meta: dict[str, Any] = {"generator": "test", "preset": name, "seed": 1, "parts": {}}
    for part, (y0, y1, w) in {"branches": (0, 30, 1), "leaves": (25, 50, 8)}.items():
        arrays = {
            "position": np.array([[-w, y0, 0], [w, y0, 0], [w, y1, 0], [-w, y1, 0]], "<f4"),
            "normal": np.tile(np.array([0, 0, 1], "<f4"), (4, 1)),
            "uv": np.array([[0, 0], [1, 0], [1, 1], [0, 1]], "<f4"),
            "index": np.array([0, 1, 2, 0, 2, 3], "<u4"),
        }
        files = {}
        for key, arr in arrays.items():
            f = f"{name}.{part}.{key}.bin"
            (directory / f).write_bytes(arr.tobytes())
            files[key] = f
        meta["parts"][part] = {"vertices": 4, "triangles": 2, "files": files}
    (directory / f"{name}.json").write_text(json.dumps(meta))


def gm(name: str, radius: float = 2.0, **entry: Any) -> gal.GalleryModel:
    return gal.GalleryModel(
        name=name, entry=entry, spec={"name": name}, height_m=10.0, radius_m=radius,
        seasons=("leaf_on",), leaf_colour="#4a6b3a", autumn_colour=None,
    )  # fmt: skip


def test_display_height_order() -> None:
    assert gal.display_height({}, {"height_m": 7, "size": "large"}) == 7.0
    assert gal.display_height({"height_m": [0, 8]}, {"size": "large"}) == 4.0
    assert gal.display_height({}, {"size": "shrub"}) == gal.SIZE_HEIGHT_M["shrub"]
    assert gal.display_height({"state": "cut"}, {}) == gal.STATE_HEIGHT_M["cut"]
    assert gal.display_height({}, {}) == inst.REF_HEIGHT_M


def test_seasons_from_catalogue_else_evergreen() -> None:
    assert gal.model_seasons({}, {"season": ["autumn", "leaf_on"]}) == ("leaf_on", "autumn")
    assert gal.model_seasons({"evergreen": True}, {}) == ("leaf_on",)
    assert gal.model_seasons({}, {}) == gal.SEASONS


def test_leaf_colour_follows_the_style() -> None:
    assert gal.leaf_colour(["conifer"], STYLE) == "#2f4a2c"
    assert gal.leaf_colour(["palm"], STYLE) == "#4a6b3a"  # heaviest of crown_palette


def test_leaf_colour_uses_the_models_own_palette_and_gain() -> None:
    """m12 batch 8: blue spruce's crown_palette and yew's crown_gain show in the gallery."""
    spruce = {
        "crown_palette": [{"colour": "#7A97A3", "weight": 2}, {"colour": "#62807F", "weight": 1}]
    }
    assert gal.leaf_colour(["conifer"], STYLE, spruce) == "#7a97a3"
    assert gal.leaf_colour(["conifer"], STYLE, {"crown_gain": 0.5}) == "#182516"
    assert gal.leaf_colour(["conifer"], STYLE, {}) == "#2f4a2c"


def test_autumn_colour_from_the_phenology_profile() -> None:
    oak = gal.autumn_colour("Quercus robur")
    assert oak is not None and oak.startswith("#") and len(oak) == 7
    assert oak != gal.autumn_colour("Acer rubrum")
    assert gal.autumn_colour("Jacaranda mimosifolia") is None  # no autumn window
    assert gal.autumn_colour(None) is not None  # the generic deciduous profile


def test_groups_list_a_model_in_each_region() -> None:
    models = [
        gm("b", genus="Pinus", family="Pinaceae", regions=["Europe", "Oceania"]),
        gm("a", genus="Acer", family="Sapindaceae", regions=["Europe"]),
        gm("z"),  # not catalogued
    ]
    region = gal.groups(models, "region")
    assert region == [("Europe", ["a", "b"]), ("Oceania", ["b"]), (gal.UNCATALOGUED, ["z"])]
    family = gal.groups(models, "family")
    assert family == [("Pinaceae", ["b"]), ("Sapindaceae", ["a"]), (gal.UNCATALOGUED, ["z"])]
    with pytest.raises(ValueError):
        gal.groups(models, "colour")


def test_layout_wraps_shelves_and_keeps_models_apart() -> None:
    models = [gm(f"m{i}", radius=5.0, genus="G", family="F", regions=["R"]) for i in range(8)]
    lay = gal.layout(models, "region", shelf_width_m=60.0)
    slots = lay["slots"]
    assert len(slots) == 8
    shelves = sorted({s["n"] for s in slots})
    assert len(shelves) > 1  # wrapped
    for row in shelves:
        es = sorted(s["e"] for s in slots if s["n"] == row)
        gaps = [b - a for a, b in itertools.pairwise(es)]
        assert all(g >= 2 * 5.0 + gal.FIGURE_SPACE_M for g in gaps)  # crowns and poles clear
    e0, n0, e1, n1 = lay["extent"]
    assert e0 == pytest.approx(-e1) and n0 == pytest.approx(-n1)  # centred on the anchor
    assert lay["labels"] == [{"group": "R", "e": lay["labels"][0]["e"], "n": n0, "count": 8}]


def test_drop_puts_far_models_on_the_ground() -> None:
    assert gal.drop_m(0, 0) == 0
    assert gal.drop_m(300, 400) == pytest.approx(500**2 / (2 * gal.EARTH_RADIUS_M))


def _glb_json(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    n = struct.unpack_from("<I", data, 12)[0]
    return dict(json.loads(data[20 : 20 + n]))


def test_build_gallery(tmp_path: Path) -> None:
    write_model(tmp_path, "oakish")
    oakish = inst.load_exported(tmp_path, "oakish", "oak")
    built = tmp_path / "built"
    inst.write_library([oakish, inst.cabbage_tree()], built, "9.9.9")
    tree_models = [
        {"name": "oakish", "source": "exported", "leaf": "oak", "bark": "broadleaf",
         "shapes": ["round_broadleaf"]},
        {"name": "cabbage_tree", "source": "generated", "shapes": ["round_broadleaf"],
         "evergreen": True},
    ]  # fmt: skip
    catalogue = {
        "models": {
            "oakish": {"genus": "Quercus", "species": ["Quercus robur"], "family": "Fagaceae",
                       "size": "medium", "regions": ["Europe", "North America"],
                       "season": ["leaf_on", "leaf_off", "autumn"], "licence": "MIT"},
        }
    }  # fmt: skip
    page = tmp_path / "page"
    page.mkdir()
    (page / "index.html").write_text("<!doctype html>")
    out = tmp_path / "gallery"
    doc = gal.build_gallery(
        built, out, catalogue=catalogue, tree_models=tree_models, models_dir=tmp_path,
        style=STYLE, page_dir=page,
    )  # fmt: skip
    assert (out / "index.html").is_file()
    assert json.loads((out / "gallery.json").read_text()) == doc
    assert doc["version"] == "9.9.9"
    assert set(doc["models"]) == {"oakish", "cabbage_tree"}
    oak = doc["models"]["oakish"]
    assert oak["triangles"] == oakish.triangles and oak["autumn_colour"]
    assert oak["textures"] == ["bark.png", "leaf_oak.png"]
    assert not doc["models"]["cabbage_tree"]["catalogued"]
    assert len(doc["groupings"]["region"]["slots"]) == 3  # oakish in two regions
    assert len(doc["variants"]) == len(gal.GROUPINGS) * len(gal.SEASONS) * len(gal.LODS)
    for rel in doc["variants"].values():
        g = _glb_json(out / rel)
        for b in g["buffers"][1:]:
            assert (out / "models" / b["uri"]).is_file()  # ../lib/<model>.bin
        for im in g["images"]:
            assert (out / "models" / im["uri"]).is_file()
    # leaf-off: the deciduous model's leaves are left out, the evergreen keeps them
    off = _glb_json(out / doc["variants"]["region/leaf_off/near"])
    names = {n["name"] for n in off["nodes"]}
    assert any(n.startswith("oakish") and n.endswith("_leafoff") for n in names)
    assert not any(n.startswith("cabbage_tree") and n.endswith("_leafoff") for n in names)
    mid = _glb_json(out / doc["variants"]["family/leaf_on/mid"])
    assert all("_mid" in n["name"] for n in mid["nodes"])
    assert (out / "lib" / "leaf_mid.png").is_file()


def test_build_gallery_refuses_a_different_library(tmp_path: Path) -> None:
    built = tmp_path / "built"
    inst.write_library([inst.cabbage_tree(seed=3)], built, "9.9.9")
    with pytest.raises(gal.GalleryError):
        gal.build_gallery(
            built, tmp_path / "out", catalogue={}, models_dir=None, style=STYLE,
            tree_models=[{"name": "cabbage_tree", "source": "generated"}],
        )  # fmt: skip
