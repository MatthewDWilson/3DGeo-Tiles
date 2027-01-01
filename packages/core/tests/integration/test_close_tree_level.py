# SPDX-License-Identifier: AGPL-3.0-or-later
"""The close level of the instanced trees (owner, hub #65, 31 December 2026: display
speed): the quarters draw the middle versions, and their own quarters the full models
from ``close_distance_m``. A stand-in middle version (the mid-range twin) is used until
flora's reduction lands."""

from __future__ import annotations

import dataclasses
import json
from pathlib import Path
from typing import Any

import pytest
from fixture_ctx import fixture_context

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.pipeline.build import default_pipeline
from three_dgeo_tiles.vegetation import flora
from three_dgeo_tiles.vegetation import instancing as inst


def _ready() -> bool:
    try:
        roofer_path()
        flora.source_dirs({})
    except (RooferError, flora.LibraryError):
        return False
    return True


pytestmark = pytest.mark.skipif(
    not _ready(), reason="needs roofer and the plant library (3dgeo-tiles fetch-library)"
)


def _build(
    tmp: Path, close_m: float | None, split: int = 1
) -> tuple[dict[str, Any], dict[str, Any]]:
    ctx = fixture_context(tmp)
    veg = dict(ctx.config["vegetation"])
    mr = dict(veg["instancing"].get("mid_range") or {})
    if close_m:
        mr["close_distance_m"] = close_m
        mr["close_split"] = split
    veg["instancing"] = {**veg["instancing"], "enabled": True, "mid_range": mr}
    ctx = dataclasses.replace(ctx, config={**ctx.config, "vegetation": veg})
    res = default_pipeline().run(ctx, until="vegetation")
    d = res["vegetation"].dir
    return (
        json.loads((d / "tileset.json").read_text()),
        json.loads((d / "vegetation_qa.json").read_text()),
    )


def _nodes(node: dict[str, Any]) -> list[dict[str, Any]]:
    return [node, *(n for c in node.get("children", ()) for n in _nodes(c))]


def _uris(node: dict[str, Any]) -> list[str]:
    return [c["uri"] for c in node.get("contents", ())]


def test_the_close_level(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []

    def stand_in(m: inst.Model, textures: Any = None) -> inst.Model:
        calls.append(m.name)
        return inst.mid_model(m)  # renamed to <model>_middle by the stage

    monkeypatch.setattr(inst, "middle_model", stand_in)
    doc, qa = _build(tmp_path / "close", 40.0)
    nodes = _nodes(doc["root"])
    middle = [n for n in nodes if any(".middle." in u for u in _uris(n))]
    assert middle, "no middle tiles"
    for n in middle:  # refines at 40 m to the full models below
        assert n["geometricError"] == pytest.approx(40.0 / 58.48, abs=0.01)
        kids = n.get("children") or []
        assert kids and all(k["geometricError"] == 0.0 for k in kids)
        assert all(".middle." not in u for k in kids for u in _uris(k))
    inst_qa = qa["instancing"]
    assert inst_qa["library"]["version"].endswith(f"-middle{inst.MIDDLE_VERSION}")
    assert inst_qa["summary"]["middle_tiles"] == len(
        [u for n in middle for u in _uris(n) if u.endswith(".middle.trees.glb")]
    )
    assert calls and len(calls) == len(set(calls))  # each model reduced once
    # without the setting: no middle level, as before
    doc0, qa0 = _build(tmp_path / "plain", None)
    assert not any(".middle." in u for n in _nodes(doc0["root"]) for u in _uris(n))
    assert "-middle" not in qa0["instancing"]["library"]["version"]


def test_the_close_level_in_the_same_quarters(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """``close_split: 0``: the full models in the middle quarter's own box, a quarter of the
    tiles (Kaiapoi: 1,132 close tiles of mostly JSON at 64 m)."""
    monkeypatch.setattr(inst, "middle_model", lambda m, textures=None: inst.mid_model(m))
    doc, _ = _build(tmp_path / "same", 40.0, split=0)
    middle = [n for n in _nodes(doc["root"]) if any(".middle." in u for u in _uris(n))]
    assert middle
    for n in middle:
        stem = next(u for u in _uris(n) if u.endswith(".middle.trees.glb"))
        kids = n["children"]
        # the same quarter's full tile, split only over budget
        assert (
            stem.replace(".middle.trees.glb", ".trees.glb") in [u for k in kids for u in _uris(k)]
            or len(kids) > 1
        )


def _colours(files: list[Path]) -> dict[str, set[str]]:
    """The crown colours each model is drawn in, over all the files."""
    out: dict[str, set[str]] = {}
    for f in files:
        data = f.read_bytes()
        doc = json.loads(data[20 : 20 + int.from_bytes(data[12:16], "little")])
        for mesh in doc["meshes"]:
            for prim in mesh["primitives"]:
                part, _, tint = doc["materials"][prim["material"]]["name"].rpartition("_")
                if part.startswith("leaves") and len(tint) == 6:
                    model = mesh["name"].removesuffix("_leafoff").removesuffix(f"_{tint}")
                    out.setdefault(model, set()).add(tint)
    return out


def test_mid_range_draws_each_model_in_two_colours_at_most(tmp_path: Path) -> None:
    """ADR 0101 amendment (owner, hub #65, 1 January 2027); the near tiles keep them all."""
    doc, _ = _build(tmp_path, None)
    assert any(".mid.trees." in u for n in _nodes(doc["root"]) for u in _uris(n))
    files = sorted(tmp_path.rglob("*.trees.glb"))
    mid = _colours([f for f in files if f.name.endswith(".mid.trees.glb")])
    near = _colours([f for f in files if not f.name.endswith(".mid.trees.glb")])
    assert mid and max(len(c) for c in mid.values()) == 2
    assert max(len(c) for c in near.values()) > 2
