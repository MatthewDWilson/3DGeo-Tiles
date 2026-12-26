# SPDX-License-Identifier: AGPL-3.0-or-later
"""The city model (ADR 0053, ADR 0054) on the kaiapoi_small fixture.

Needs roofer. With the city-model tools installed (``pixi run install-citymodel-tools``)
the files are also checked with val3dity, cjval and, with Java, citygml-tools."""

from __future__ import annotations

import dataclasses
import json
import shutil
from typing import Any

import geopandas as gpd
import pytest
from fixture_ctx import fixture_context

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.buildings.stage import BuildingsStage
from three_dgeo_tiles.citymodel import tools
from three_dgeo_tiles.citymodel.stage import CitymodelStage
from three_dgeo_tiles.context.stage import ContextStage
from three_dgeo_tiles.features.stage import FeaturesStage
from three_dgeo_tiles.pipeline.runner import Pipeline, run_stage, sha256_file
from three_dgeo_tiles.prepare.stage import PrepareStage
from three_dgeo_tiles.terrain.stage import TerrainStage
from three_dgeo_tiles.transport.stage import TransportStage
from three_dgeo_tiles.water.stage import WaterStage


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")
HAVE_TOOLS = all(tools.find(t) is not None for t in tools.PINNED)
needs_tools = pytest.mark.skipif(not HAVE_TOOLS, reason="run `pixi run install-citymodel-tools`")


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(tmp_path_factory.mktemp("citymodel"))
    cm = {"enabled": True, "validity": HAVE_TOOLS, "xml": HAVE_TOOLS}
    ctx = dataclasses.replace(ctx, config={**ctx.config, "citymodel": cm})
    stages = [
        PrepareStage(),
        FeaturesStage(),
        TerrainStage(),
        TransportStage(),
        WaterStage(),
        ContextStage(),  # ADR 0072: buildings read the context labels
        BuildingsStage(),
        CitymodelStage(),
    ]
    res = Pipeline(stages).run(ctx)  # type: ignore[arg-type]
    c = res["citymodel"]
    files = sorted((c.dir / "citymodel").glob("1/*.city.json"))
    docs = {p.name: json.loads(p.read_text()) for p in files}
    return {
        "ctx": ctx,
        "res": res,
        "dir": c.dir,
        "files": files,
        "docs": docs,
        "qa": json.loads((c.dir / "citymodel_qa.json").read_text()),
    }


def _objects(built: dict[str, Any]) -> dict[str, Any]:
    return {k: v for d in built["docs"].values() for k, v in d["CityObjects"].items()}


def test_every_feature_once(built: dict[str, Any]) -> None:
    res = built["res"]
    objs = _objects(built)
    n = sum(len(d["CityObjects"]) for d in built["docs"].values())
    assert n == len(objs), "an object is in two tile files"
    bldg = gpd.read_parquet(res["buildings"].dir / "_companion.parquet")
    water = gpd.read_parquet(res["water"].dir / "_companion.parquet")
    types: dict[str, set[str]] = {}
    for k, v in objs.items():
        types.setdefault(v["type"], set()).add(k)
    assert types["Building"] == set(bldg["feature_id"])
    assert types.get("WaterBody", set()) <= set(water["feature_id"])
    assert len(types["TINRelief"]) == len(list((res["terrain"].dir / "_mesh").glob("3/*.npz")))
    assert all(k.startswith("terrain:nztm-q/3/") for k in types["TINRelief"])


def test_document_header(built: dict[str, Any]) -> None:
    for doc in built["docs"].values():
        assert doc["version"] == "2.0"
        assert doc["metadata"]["referenceSystem"].endswith("/EPSG/0/11460")
        assert doc["+verticalReferenceSystem"].endswith("/EPSG/0/7839")
        assert doc["+sources"], "attribution travels with the file"
        assert doc["extensions"]["3DGeoTiles"]["url"].startswith("https://")
    ext = built["dir"] / "citymodel" / "3dgeo-tiles.ext.json"
    assert json.loads(ext.read_text())["type"] == "CityJSONExtension"


def test_buildings_have_lods_and_colours(built: dict[str, Any]) -> None:
    objs = _objects(built)
    for k, v in objs.items():
        if v["type"] != "Building":
            continue
        a = v["attributes"]
        assert a["feature_id"] == k
        lods = [g["lod"] for g in v["geometry"]]
        assert lods, k
        if a["lod"] == "LoD2.2":
            assert lods == ["1.2", "2.2"], k
        for g in v["geometry"]:
            assert g["type"] == "Solid"
            assert "3dgeo-tiles" in g.get("material", {}), k


@needs_tools
def test_validity_and_schema(built: dict[str, Any]) -> None:
    qa = built["qa"]
    assert qa["failures"] == []
    assert qa["summary"]["citymodel_status"] == "pass"
    v = qa["val3dity"]
    assert not v["invalid"].get("TINRelief") and not v["invalid"].get("WaterBody")
    for k, obj in _objects(built).items():
        if obj["type"] == "Building" and any(g["lod"] == "2.2" for g in obj["geometry"]):
            assert isinstance(obj["attributes"]["lod22_valid"], bool), k
            assert obj["attributes"]["lod22_valid"] == (k not in v["invalid_ids"]) or (
                obj["attributes"].get("lod12_valid") is False
            )
    for t in qa["tiles"].values():
        assert t["cjval"]["valid"] is True
        assert t["xml"]["valid"] is True
        assert (built["dir"] / "citymodel" / "1" / t["xml"]["file"]).is_file()


def test_rerun_is_identical(built: dict[str, Any]) -> None:
    """Same inputs, same files: the stage run again from scratch writes the same bytes."""
    ctx, res = built["ctx"], built["res"]
    before = {p.name: sha256_file(p) for p in sorted((built["dir"] / "citymodel").rglob("*.json"))}
    shutil.rmtree(built["dir"])
    again = run_stage(CitymodelStage(), ctx, res)
    after = {p.name: sha256_file(p) for p in sorted((again.dir / "citymodel").rglob("*.json"))}
    assert before == after


def test_pack_templates_for_unobserved_footprints(
    built: dict[str, Any], tmp_path_factory: pytest.TempPathFactory, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0115 step 3: with a pack and mode ``procedural``, the unobserved footprints
    become the pack's typical buildings: LoD2 templates where the footprint is
    rectangular enough, flat blocks otherwise. The city model writes each template as
    one closed LoD2 Solid, and val3dity accepts every one.

    The fixture's one unobserved footprint is an outbuilding, a class no pack lists
    (it stays today's block); the test gives the real pack a gable entry for it."""
    from three_dgeo_tiles.buildings import stage as stage_mod
    from three_dgeo_tiles.style import building_pack, default_style_path, load_style

    def with_outbuilding(pack_id: str, sha256: str | None = None) -> dict[str, Any]:
        pack = dict(building_pack(pack_id, sha256))
        shed = {"storeys": {"1": 1.0}, "storey_m": 2.7, "roof_forms": {"gable": 1.0}}
        pack["no_lidar"] = {**pack["no_lidar"], "outbuilding": shed}
        return pack

    monkeypatch.setattr(stage_mod, "building_pack", with_outbuilding)

    tmp = tmp_path_factory.mktemp("templates")
    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"], doc["global_seed"] = "test-templates", 7
    doc["building"]["pack"] = {"id": "nzl-canterbury", "min_confidence": 0.0}
    (tmp / "schema.json").write_bytes((default_style_path().parent / "schema.json").read_bytes())
    (tmp / "style.json").write_text(json.dumps(doc))
    ctx = built["ctx"]
    unobs = {"mode": "procedural", "max_height_m": 1.0, "procedural_radius_m": 150}
    t_ctx = dataclasses.replace(
        ctx,
        style=load_style(tmp / "style.json"),
        config={**ctx.config, "buildings": {**ctx.config["buildings"], "unobserved": unobs}},
        work_root=tmp / "work",
    )
    stages = [
        PrepareStage(), FeaturesStage(), TerrainStage(), TransportStage(), WaterStage(),
        ContextStage(), BuildingsStage(), CitymodelStage(),
    ]  # fmt: skip
    res = Pipeline(stages).run(t_ctx)  # type: ignore[arg-type]
    comp = gpd.read_parquet(res["buildings"].dir / "_companion.parquet")
    made = comp[comp["height_source"] == "procedural"]
    assert len(made) > 0
    tpl = made[made["lod"] == "LoD2"]
    assert len(tpl), "no unobserved footprint became a template"
    assert tpl["reconstruction_method"].str.startswith("procedural template: ").all()
    flat = made[made["lod"] == "LoD1"]
    assert flat["reconstruction_method"].str.startswith("procedural block: ").all()
    cm = res["citymodel"].dir
    docs = [json.loads(p.read_text()) for p in (cm / "citymodel").glob("1/*.city.json")]
    objs = {k: v for d in docs for k, v in d["CityObjects"].items()}
    for fid in tpl["feature_id"]:
        geoms = objs[fid]["geometry"]
        assert [g["lod"] for g in geoms] == ["2"] and geoms[0]["type"] == "Solid", fid
    qa = json.loads((cm / "citymodel_qa.json").read_text())
    if HAVE_TOOLS:
        bad = set(qa["val3dity"]["invalid_ids"]) & set(tpl["feature_id"])
        assert not bad, bad
