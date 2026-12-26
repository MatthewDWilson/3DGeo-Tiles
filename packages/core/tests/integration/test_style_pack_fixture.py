# SPDX-License-Identifier: AGPL-3.0-or-later
"""A style naming a building style pack (ADR 0115 step 2) on the kaiapoi_small fixture:
the Canterbury style with and without ``building.pack: {"id": "nzl-canterbury"}``. Needs roofer:
``pixi run install-roofer``."""

from __future__ import annotations

import dataclasses
import json
from collections import Counter
from pathlib import Path
from typing import Any

import geopandas as gpd
import pytest
from fixture_ctx import fixture_context
from pygltflib import GLTF2

from three_dgeo_tiles.buildings import packs
from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.pipeline.build import default_pipeline
from three_dgeo_tiles.style import default_style_path, load_style


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")

PACK = "nzl-canterbury"
#: Companion columns appearance() decides (the facade colour is in ``style_choices``).
APPEARANCE = ("roof_colour", "style_choices")


def _image_bytes(glb: Path) -> int:
    """Bytes of the images embedded in a GLB (its texture budget)."""
    g = GLTF2.load_binary(str(glb))
    return sum(int(g.bufferViews[im.bufferView].byteLength) for im in g.images or [])


def _textures_by_tile(stage_dir: Path) -> dict[str, int]:
    return {
        p.relative_to(stage_dir).as_posix(): _image_bytes(p)
        for p in sorted(stage_dir.rglob("*.glb"))
    }


@pytest.fixture(scope="module")
def builds(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    tmp = tmp_path_factory.mktemp("style-pack")
    ctx = fixture_context(tmp)
    path = default_style_path().parent / "canterbury.json"
    doc = json.loads(path.read_text(encoding="utf-8"))
    doc["building"]["pack"] = {"id": PACK}
    pack_path = tmp / "canterbury-pack.json"
    pack_path.write_text(json.dumps(doc), encoding="utf-8")
    out: dict[str, Any] = {}
    # one work root: the stages that do not read the building section are reused
    for name, style_path in (("plain", path), ("pack", pack_path)):
        style = load_style(style_path)
        res = default_pipeline().run(dataclasses.replace(ctx, style=style), until="buildings")
        b = res["buildings"]
        comp = gpd.read_parquet(b.dir / "_companion.parquet").sort_values("feature_id")
        out[name] = {
            "fp": b.fp,
            "dir": b.dir,
            "comp": comp.reset_index(drop=True),
            "textures": _textures_by_tile(b.dir),
        }
    return out


def test_pack_changes_the_buildings_fingerprint(builds: dict[str, Any]) -> None:
    assert builds["plain"]["fp"] != builds["pack"]["fp"]


def test_pack_looks_are_used_and_recorded(builds: dict[str, Any]) -> None:
    plain, pack = builds["plain"]["comp"], builds["pack"]["comp"]
    assert plain["feature_id"].tolist() == pack["feature_id"].tolist()
    choices = [json.loads(c) for c in pack["style_choices"]]
    covered = [c for c in choices if "pack" in c]
    looks = Counter(c["look"] for c in covered)
    known = {lk["id"] for group in packs.load_pack(PACK)["looks"].values() for lk in group}
    summary = {
        "buildings": len(choices),
        "with_pack_look": len(covered),
        "distinct_looks": len(looks),
        "looks": dict(sorted(looks.items())),
        "by_archetype": dict(sorted(Counter(c.get("archetype") for c in covered).items())),
    }
    print(json.dumps(summary, sort_keys=True))
    assert covered, "the Canterbury fixture has houses the pack covers"
    assert set(looks) <= known
    for c in covered:
        assert c["pack"] == PACK and c["wall_material"]
    # the plain style records no pack key
    assert not any("pack" in json.loads(c) for c in plain["style_choices"])


def test_uncovered_buildings_keep_their_appearance(builds: dict[str, Any]) -> None:
    """ADR 0115 section 3: buildings without a look draw exactly as without the pack;
    covered ones keep the draws the look does not replace (the facade variant)."""
    plain, pack = builds["plain"]["comp"], builds["pack"]["comp"]
    for i in range(len(pack)):
        cp, cq = json.loads(plain["style_choices"][i]), json.loads(pack["style_choices"][i])
        if "pack" not in cq:
            for col in APPEARANCE:
                assert plain[col][i] == pack[col][i], (pack["feature_id"][i], col)
        else:
            assert cq.get("facade_variant") == cp.get("facade_variant")
            assert cq.get("archetype") == cp.get("archetype")
            # Canterbury is a calibrated profile: unobserved roofs keep its measured palette
            assert cq.get("roof_fallback_colour") == cp.get("roof_fallback_colour")
            assert pack["roof_colour"][i] == plain["roof_colour"][i]


def test_texture_bytes_per_tile_unchanged(builds: dict[str, Any]) -> None:
    """Facade cells are not look-specific until the renderer (ADR 0115 step 4): the
    textures in every tile are those of the style without the pack."""
    a, b = builds["plain"]["textures"], builds["pack"]["textures"]
    assert sorted(a) == sorted(b)
    print(json.dumps({"tiles": len(a), "max_image_bytes": max(a.values(), default=0)}))
    assert a == b
