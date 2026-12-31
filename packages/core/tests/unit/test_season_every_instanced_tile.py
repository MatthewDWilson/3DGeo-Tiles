"""The season slider reads the phenology set on every instanced tile (ADR 0092, update).

The viewer's season shader is set on the whole product, and it fails to compile on an
instanced tile without the ``phenology`` feature-ID set, after which Cesium stops drawing
(flora, #501: street furniture beside seasonal trees). So in a season product every layer
that writes instanced tiles gives them the set, with code 0 where nothing has seasons.
"""

from __future__ import annotations

import json
import re
import struct
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.furniture import models as fm
from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import season

SRC = Path(inst.__file__).resolve().parents[1]


def _gltf(path: Path) -> dict[str, Any]:
    data = path.read_bytes()
    (n,) = struct.unpack("<I", data[12:16])
    return dict(json.loads(data[20 : 20 + n]))


def _benches(tmp_path: Path, seasonal: bool) -> dict[str, Any]:
    lib = inst.write_library([fm.bench()], tmp_path / "lib", library_id=fm.LIBRARY_ID)
    pl = [
        inst.Placement("bench", (x, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k)
        for k, x in enumerate((0.0, 4.0))
    ]
    rows = [{"feature_id": f"bench:{k}", "feature_type": "street_furniture"} for k in range(2)]
    out = tmp_path / f"t{int(seasonal)}.glb"
    inst.instanced_glb(
        out, pl, rows, lib, library_uri="", embed=True, materials=fm.MATERIALS, seasonal=seasonal
    )
    return _gltf(out)


def _labels(node: dict[str, Any]) -> list[str | None]:
    ext = node["extensions"]["EXT_instance_features"]["featureIds"]
    return [f.get("label") for f in ext]


def test_furniture_in_a_season_product_carries_the_phenology_set(tmp_path: Path) -> None:
    doc = _benches(tmp_path, seasonal=True)
    instanced = [n for n in doc["nodes"] if "EXT_mesh_gpu_instancing" in n.get("extensions", {})]
    assert instanced
    for node in instanced:
        assert inst.PHENOLOGY_LABEL in _labels(node)
        assert "_FEATURE_ID_1" in node["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]


def test_furniture_without_seasons_is_as_it_was(tmp_path: Path) -> None:
    """Products without the slider keep their tiles, and so their fingerprints."""
    doc = _benches(tmp_path, seasonal=False)
    for node in doc["nodes"]:
        if "EXT_mesh_gpu_instancing" in node.get("extensions", {}):
            assert inst.PHENOLOGY_LABEL not in _labels(node)
            assert (
                "_FEATURE_ID_1" not in node["extensions"]["EXT_mesh_gpu_instancing"]["attributes"]
            )


@pytest.mark.parametrize(
    ("cfg", "want"),
    [(None, False), ({}, False), ({"mode": "leaf_on"}, False), ({"mode": "time_slider"}, True)],
)
def test_time_slider(cfg: dict[str, Any] | None, want: bool) -> None:
    assert season.time_slider(cfg, None, -43.4) is want


def _call_args(text: str, start: int) -> str:
    """The text of a call's arguments, from just after its opening parenthesis."""
    depth = 1
    for i in range(start, len(text)):
        depth += {"(": 1, ")": -1}.get(text[i], 0)
        if depth == 0:
            return text[start:i]
    raise AssertionError("unbalanced call")


def test_every_product_layer_with_instanced_tiles_passes_seasonal() -> None:
    """The next layer that writes instanced tiles must say whether the product is seasonal.
    The library gallery is a page of models, not a product layer."""
    calls = 0
    for path in sorted(SRC.rglob("*.py")):
        if path.name in ("instancing.py", "gallery.py"):
            continue
        text = path.read_text()
        for m in re.finditer(r"inst\.instanced_glb\(", text):
            calls += 1
            assert "seasonal=" in _call_args(text, m.end()), f"{path.relative_to(SRC)}"
    assert calls >= 4  # trees (near and middle), ground cover, furniture
