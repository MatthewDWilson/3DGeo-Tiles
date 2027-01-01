# SPDX-License-Identifier: AGPL-3.0-or-later
"""transport, water and vegetation stages on the kaiapoi_small fixture (plan §6.7, §6.8,
§7 M7, M8)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pytest
import shapely
from fixture_ctx import fixture_context
from pygltflib import GLTF2

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.gltf.reader import read_glb, read_property_table
from three_dgeo_tiles.layout import EDGE_CLEARANCE_M, street_surfaces
from three_dgeo_tiles.pipeline.build import default_pipeline
from three_dgeo_tiles.pipeline.runner import style_of


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(tmp_path_factory.mktemp("transport"))
    res = default_pipeline().run(ctx)
    comp = gpd.read_parquet(res["tiles"].dir / "metadata" / "features.parquet")
    return {
        "ctx": ctx,
        "res": res,
        "product": res["tiles"].dir,
        "tqa": json.loads((res["transport"].dir / "transport_qa.json").read_text()),
        "wqa": json.loads((res["water"].dir / "water_qa.json").read_text()),
        "vqa": json.loads((res["vegetation"].dir / "vegetation_qa.json").read_text()),
        "companion": comp,
    }


def _opt(v: Any) -> Any:
    return None if v is None or (isinstance(v, float) and np.isnan(v)) else v


def _glbs(product: Path, layer: str) -> list[Path]:
    return sorted((product / "layers" / layer / "tiles").rglob("*.glb"))


def _tile_id(product: Path, layer: str, glb: Path) -> str:
    rel = glb.relative_to(product / "layers" / layer / "tiles")
    ix, iy = rel.stem.split("_")
    return f"nztm-q/{rel.parent.name}/{ix}/{iy}"


def test_transport_qa(built: dict[str, Any]) -> None:
    s = built["tqa"]["summary"]
    assert s["roads"] > 10 and s["named"] > 0
    assert s["overlap_rel"] < 1e-3  # §7 M7 non-overlap invariant on real data
    assert s["clearance_min_m"] > 0.0  # never below the rendered terrain
    assert s["clearance_low_share"] < 1e-3


def test_water_qa(built: dict[str, Any]) -> None:
    q = built["wqa"]
    assert q["summary"]["water_polygons"] >= 1
    assert {p["level_source"] for p in q["polygons"]} <= {"lidar_class9_median", "dem_p5"}
    for p in q["polygons"]:
        if p["level_source"] == "lidar_class9_median":
            assert p["class9_points"] >= built["ctx"].config["water"]["min_class9_points"]
    assert "lines_uncovered_by_polygons" in q["gaps"]


@pytest.mark.parametrize("layer", ["transport", "water", "vegetation"])
def test_tile_ids_and_properties_match_companion(built: dict[str, Any], layer: str) -> None:
    """§5.5: a feature cut by tile edges repeats its id; the companion lists its tiles."""
    product = built["product"]
    prefixes = {
        "transport": ("road:", "rail:"),
        "water": ("water:",),
        "vegetation": ("tree:", "canopy:"),
    }
    comp = built["companion"]
    comp = comp[comp["feature_id"].str.startswith(prefixes[layer])].set_index("feature_id")
    seen: dict[str, set[str]] = {}
    for glb in _glbs(product, layer):
        table = read_property_table(glb)
        (prim,) = read_glb(glb)
        assert prim.feature_ids is not None
        assert set(np.unique(prim.feature_ids)) == set(range(len(table["feature_id"])))
        assert table["feature_id"] == sorted(table["feature_id"])
        for k, fid in enumerate(table["feature_id"]):
            seen.setdefault(fid, set()).add(_tile_id(product, layer, glb))
            row = comp.loc[fid]
            assert table["lod"][k] == "n/a"
            assert (table.get("name", [None] * (k + 1))[k] or None) == _opt(row.get("name"))
            assert table["class"][k] == row["class"]
    assert set(seen) == set(comp.index)
    for fid, tiles in seen.items():
        assert sorted(tiles) == sorted(comp.loc[fid, "tile_ids"]), fid


def test_water_is_alpha_blended(built: dict[str, Any]) -> None:
    for glb in _glbs(built["product"], "water"):
        g = GLTF2().load_binary(str(glb))
        assert [m.alphaMode for m in g.materials] == ["BLEND"]
        (prim,) = read_glb(glb)
        assert prim.colors is not None and (prim.colors[:, 3] < 255).all()


def test_roads_drape_above_dem(built: dict[str, Any]) -> None:
    """Every road vertex is at least DEM + 0.15 m (ADR 0017 only ever lifts)."""
    from three_dgeo_tiles.surfaces import DemSampler

    res = built["res"]
    prep = res["prepare"]
    dem = DemSampler(prep.dir / prep.outputs["dem"]["file"])
    cells = sorted((res["transport"].dir / "_cells").glob("*.npz"))
    assert cells
    for npz in cells:
        a = np.load(npz)
        for k in a.files:
            if k.startswith("xyz") and len(a[k]):
                xyz = a[k]
                assert (xyz[:, 2] - dem(xyz[:, 0], xyz[:, 1]) >= 0.15 - 1e-6).all()


def test_vegetation_qa_and_ids(built: dict[str, Any]) -> None:
    """§6.8 step 6 and §5.5: counts and patch area reported; ids deterministic and unique."""
    q = built["vqa"]["summary"]
    assert q["trees"] > 20  # the fixture has the riverside willows and street trees
    assert q["canopy_patches"] >= 0 and q["canopy_patch_area_m2"] >= 0
    assert 3.0 <= q["tree_height_median_m"] <= 40.0
    comp = built["companion"]
    veg = comp[comp["feature_type"].isin(["tree", "canopy"])]
    assert veg["feature_id"].is_unique
    trees = veg[veg["feature_type"] == "tree"]
    aoi = built["ctx"].aoi.nztm
    assert trees.geometry.within(aoi).all()  # owned by the trunk point (§5.2)
    lidar = next(e.source_id for e in built["ctx"].lock.entries if e.role == "lidar")
    # The id is the crown peak; a trunk on a public street moves beside it (ADR 0035).
    max_move = built["ctx"].config["vegetation"]["off_street"]["max_move_m"] + EDGE_CLEARANCE_M
    for fid, pt in zip(trees["feature_id"], trees.geometry, strict=True):
        e, n = fid.rsplit(":", 1)[1].split("_")
        assert fid.startswith(f"tree:{lidar}:")
        d = float(np.hypot(float(e) - pt.x, float(n) - pt.y))
        assert d <= max_move + 0.36  # ids are on a 0.5 m grid
    assert built["vqa"]["off_street"]["moved"] > 0  # the fixture's street trees
    road = style_of(built["ctx"]).section("road")
    feats = built["res"]["features"]
    tr = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"])
    streets = street_surfaces(
        tr.to_dict("records"), road["width_by_class"], float(road["default_width_m"])
    )
    assert not shapely.contains_xy(streets, trees.geometry.x, trees.geometry.y).any()
    assert (trees["base_elev_m"] < trees["ground_elev_m"]).all()  # trunks start below ground
    assert np.allclose(trees["top_elev_m"] - trees["ground_elev_m"], trees["height_m"], atol=0.002)


def test_no_vegetation_inside_buildings(built: dict[str, Any]) -> None:
    """#39: never a tree or a canopy patch inside a building polygon of the product;
    the coarse canopy surfaces stay off buildings except along their edges."""
    comp = built["companion"]
    blds = shapely.union_all(comp[comp["feature_type"] == "building"].geometry.values)
    trees = comp[comp["feature_type"] == "tree"]
    assert not shapely.contains_xy(blds, trees.geometry.x, trees.geometry.y).any()
    canopy = comp[comp["feature_type"] == "canopy"]
    patches = canopy[canopy["class"] != "canopy_surface"]
    if len(patches):
        overlap = shapely.area(shapely.intersection(patches.geometry.values, blds)).sum()
        assert overlap < 1e-3 * max(float(patches.geometry.area.sum()), 1.0)
    # The coarse L1/L2 surfaces (ADR 0049) skip blocks inside footprints, but a 4-8 m
    # cell can still touch a building's edge: at most 2% of the building area.
    surf = canopy[canopy["class"] == "canopy_surface"]
    if len(surf):
        for g in surf.geometry.values:
            hit = float(shapely.area(shapely.intersection(g, blds)))
            assert hit <= 0.02 * float(blds.area), (hit, float(blds.area))
    assert built["vqa"]["in_building_dropped"] >= 0


def test_style_change_reruns_only_style_stages(built: dict[str, Any], tmp_path: Path) -> None:
    """§7 M9: a new style profile re-runs only the style-consuming stages (fingerprints),
    the product records it, and its seeds change the tree choices."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"], doc["global_seed"] = "test-variant", 7
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "variant.json").write_text(json.dumps(doc))
    style = load_style(tmp_path / "variant.json")
    ctx = dataclasses.replace(built["ctx"], style=style)
    res = default_pipeline().run(ctx)
    rebuilt = {n for n, r in res.items() if not r.skipped}
    # citymodel (ADR 0054) follows its upstream stages, but is off by default: a no-op.
    # context (ADR 0072) reads the transport and water companions. barriers, furniture
    # and groundcover hash only their own style sections, plus the style's id, version
    # and global seed, which their placement uses (0.243.0): a new id and seed rerun them.
    assert rebuilt == {
        "transport", "water", "context", "buildings", "vegetation", "citymodel", "tiles",
        "barriers", "furniture", "groundcover",
    }  # fmt: skip
    assert res["citymodel"].outputs["enabled"] is False
    for name in ("prepare", "features", "terrain"):
        assert res[name].fp == built["res"][name].fp
    manifest = json.loads((res["tiles"].dir / "manifest.json").read_text())
    assert manifest["style_profile"] == {"ref": "test-variant@1.17.0", "sha256": style.sha256}
    comp = gpd.read_parquet(res["tiles"].dir / "metadata" / "features.parquet")
    for ftype in ("building", "road", "water", "tree"):
        sub = comp[comp["feature_type"] == ftype]
        if len(sub):
            assert set(sub["style_profile"]) == {"test-variant@1.17.0"}, ftype
    old = built["companion"].set_index("feature_id")
    trees = comp[comp["feature_type"] == "tree"].set_index("feature_id")
    assert set(trees.index) <= set(old.index)  # measured geometry and IDs do not change
    assert (trees["style_seed"] != old.loc[trees.index, "style_seed"]).all()


def test_species_weights_draw_a_taxon_and_change_nothing_else(
    built: dict[str, Any], tmp_path: Path
) -> None:
    """ADR 0091: species weights draw a taxon per tree within its archetype, from their
    own stream: with the same style id and version, archetypes and colours stay."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["tree"]["species_weights"] = {"Quercus robur": 3, "Metrosideros": 1, "Pinus": 1}
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "weights.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "weights.json"))
    res = default_pipeline().run(ctx)
    comp = gpd.read_parquet(res["tiles"].dir / "metadata" / "features.parquet")
    trees = comp[comp["feature_type"] == "tree"].set_index("feature_id")
    old = built["companion"].set_index("feature_id")
    assert list(trees.index) == list(old[old["feature_type"] == "tree"].index)
    new_c = trees["style_choices"].map(json.loads)
    old_c = old.loc[trees.index, "style_choices"].map(json.loads)
    drawn: dict[str, int] = {}
    for fid in trees.index:
        n, o = dict(new_c[fid]), old_c[fid]
        taxon = n.pop("taxon_drawn", None)
        assert n == o, fid  # archetype, colour, context: unchanged
        if taxon:
            drawn[taxon] = drawn.get(taxon, 0) + 1
            want = {"Quercus robur": "round_broadleaf", "Metrosideros": "round_broadleaf",
                    "Pinus": "conifer"}[taxon]  # fmt: skip
            assert o["archetype"] == want, (fid, taxon)
        else:
            assert o["archetype"] not in {"round_broadleaf", "conifer"}, fid
    vqa = json.loads((res["vegetation"].dir / "vegetation_qa.json").read_text())
    assert vqa["taxa_drawn"] == dict(sorted(drawn.items()))
    assert drawn.get("Quercus robur", 0) > drawn.get("Metrosideros", 0)


def _validator() -> bool:
    from three_dgeo_tiles.validator import validator_main

    return validator_main() is not None


def test_publish_writes_product_qa_and_pointer(built: dict[str, Any], tmp_path: Path) -> None:
    """§5.6 layout, QA report, FIELDS.md, 1:1 join, and latest.json (§7 M9)."""
    from three_dgeo_tiles.companion import check_product
    from three_dgeo_tiles.publish import publish, read_latest

    out = tmp_path / "build"
    product, report = publish(built["ctx"], built["res"], out, validate=_validator())
    assert product == out / "kaiapoi-small" / built["res"]["tiles"].fp[:16]
    assert read_latest(out / "kaiapoi-small") == product.name
    # ADR 0150 part 1: the labels name the published product, not the partial folder
    extras = json.loads((product / "tileset.json").read_text(encoding="utf-8"))["asset"]["extras"]
    assert extras["product_id"] == product.name
    assert extras["licence"] and extras["software_version"]
    for rel in (
        "tileset.json",
        "manifest.json",
        "source_lock.json",
        "style_profile.json",
        "ATTRIBUTION.md",
        "attribution.json",
        "metadata/features.parquet",
        "metadata/FIELDS.md",
        "qa/qa-report.json",
        "qa/qa-report.md",
        "qa/stages.json",
        "qa/stages/terrain_qa.json",
        "qa/stages/buildings_qa.json",
    ):
        assert (product / rel).is_file(), rel
    assert not list(out.glob("kaiapoi-small/.staging-*"))
    check = check_product(product)
    assert check.ok and check.companion_ids == len(check.glb_ids) > 0
    assert check.undocumented_fields == []
    assert report["status"] == "pass", report["blockers"]
    ids = {t["id"] for t in report["thresholds"]}
    assert {"terrain.rmse", "terrain.p95", "buildings.lod22_share", "roads.overlap"} <= ids
    assert any(i.startswith("terrain.area.L") for i in ids)
    assert set(report["runtime"]["stages"]) == set(built["res"])
    if _validator():
        assert report["validator"]["errors"] == 0
        assert str(Path.home()) not in (product / "qa" / "validator-report.json").read_text()
    md = (product / "qa" / "qa-report.md").read_text()
    assert "## Thresholds" in md and "## Known limitations" in md


def test_failed_publish_keeps_previous_pointer(
    built: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """A build with QA blockers is written for inspection but never becomes latest."""
    import three_dgeo_tiles.qa.report as qa_report
    from three_dgeo_tiles.companion import check_product
    from three_dgeo_tiles.publish import PublishError, publish, read_latest
    from three_dgeo_tiles.tiles.tileset import write_json

    out = tmp_path / "build"
    aoi_dir = out / "kaiapoi-small"
    aoi_dir.mkdir(parents=True)
    write_json(aoi_dir / "latest.json", {"aoi_id": "kaiapoi-small", "product": "previous"})

    def broken(product: Path) -> Any:
        c = check_product(product)
        c.missing_uris.append("layers/buildings/tiles/3/0_0.glb")
        return c

    monkeypatch.setattr(qa_report, "check_product", broken)
    with pytest.raises(PublishError) as exc:
        publish(built["ctx"], built["res"], out, validate=False)
    assert read_latest(aoi_dir) == "previous"
    assert exc.value.product is not None
    failed = json.loads((exc.value.product / "qa" / "qa-report.json").read_text())
    assert failed["status"] == "fail" and failed["blockers"]


def test_mid_canopy_standard_and_off(built: dict[str, Any]) -> None:
    """#52, ADR 0049: by default the vegetation layer refines REPLACE from coarse
    canopy surfaces at L1 and L2 to the trees at L3, and every surface is a
    ``canopy_surface`` feature in its tile and the companion layer. With
    ``vegetation.mid_canopy.enabled: false`` the layer is L3-only ADD again, and only
    vegetation and tiles rebuild."""
    import dataclasses

    ctx = built["ctx"]
    assert ctx.config["vegetation"]["mid_canopy"]["enabled"] is True
    product = built["product"]
    ts = json.loads((product / "layers/vegetation/tileset.json").read_text())
    assert ts["root"]["refine"] == "REPLACE"
    levels = built["vqa"]["mid_canopy"]["levels"]
    assert levels["L1"]["tiles"] >= 1 and levels["L2"]["tiles"] >= 1
    assert levels["L2"]["triangles"] > levels["L1"]["triangles"] > 0

    def walk(node: dict[str, Any], depth: int, parent: float) -> None:
        assert node["geometricError"] <= parent
        for c in node.get("children", []):
            walk(c, depth + 1, node["geometricError"])

    walk(ts["root"], 0, ts["root"]["geometricError"])
    comp = gpd.read_parquet(product / "metadata" / "features.parquet")
    surf = comp[comp["class"] == "canopy_surface"]
    assert len(surf) == levels["L1"]["tiles"] + levels["L2"]["tiles"]

    veg = dict(ctx.config["vegetation"])
    veg["mid_canopy"] = {**veg["mid_canopy"], "enabled": False}
    ctx2 = dataclasses.replace(ctx, config={**ctx.config, "vegetation": veg})
    res = default_pipeline().run(ctx2)
    assert {n for n, r in res.items() if not r.skipped} == {"vegetation", "tiles"}
    off = json.loads((res["tiles"].dir / "layers/vegetation/tileset.json").read_text())
    assert off["root"]["refine"] == "ADD"


def test_buildings_record_their_context(built: dict[str, Any]) -> None:
    """ADR 0072: each building's style choices carry its context label (the default
    style has no context rules, so none is recorded as applied)."""
    from three_dgeo_tiles.context.labels import LABELS

    b = built["res"]["buildings"]
    comp = gpd.read_parquet(b.dir / b.outputs["companion"])
    choices = [json.loads(s) for s in comp["style_choices"]]
    labelled = [c["context"] for c in choices if "context" in c]
    assert len(labelled) >= 0.9 * len(choices)
    assert set(labelled) <= {*LABELS, "unknown"}
    assert not any("context_rule" in c for c in choices)
    # ADR 0075: every building has an archetype with its confidence and evidence
    from three_dgeo_tiles.buildings.archetypes import ARCHETYPES, CONFIDENCE

    assert all(c["archetype"] in ARCHETYPES for c in choices)
    assert all(CONFIDENCE[c["archetype_evidence"]] == c["archetype_confidence"] for c in choices)
    kinds = {c["archetype"] for c in choices}
    assert "detached_house" in kinds  # Kaiapoi is suburban


def test_trees_record_their_vegetation_context(built: dict[str, Any]) -> None:
    """ADR 0073: each tree's style choices carry its vegetation context, and the QA
    counts them."""
    from three_dgeo_tiles.vegetation.contexts import CONTEXTS

    v = built["res"]["vegetation"]
    comp = gpd.read_parquet(v.dir / v.outputs["companion"])
    trees = comp[comp["feature_type"] == "tree"]
    got = [json.loads(s)["vegetation_context"] for s in trees["style_choices"]]
    assert set(got) <= set(CONTEXTS)
    counts = built["vqa"]["contexts"]
    assert list(counts) == list(CONTEXTS)
    assert sum(counts.values()) == len(trees) == built["vqa"]["summary"]["trees"]
    assert counts["garden"] + counts["street_tree"] > 0  # Kaiapoi is suburban
    # ADR 0074: the default style has no tree context rules
    assert built["vqa"]["context_rules"] == {}
    assert not any("context_rule" in json.loads(s) for s in trees["style_choices"])


def test_leaf_off_season_recolours_only_deciduous_trees(
    built: dict[str, Any], tmp_path: Path
) -> None:
    """ADR 0081: with ``tree.season`` leaf-off, the deciduous archetype takes the leaf-off
    palette; every other tree keeps its colour, and no tree moves."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    palette = [{"colour": "#7a6e60", "weight": 1}]
    doc["tree"]["season"] = {
        "mode": "leaf_off",
        "deciduous_share": {"round_broadleaf": 1.0},
        "leaf_off_palette": palette,
    }
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "season.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "season.json"))
    res = default_pipeline().run(ctx, until="vegetation")
    v = res["vegetation"]
    vqa = json.loads((v.dir / "vegetation_qa.json").read_text())
    comp = gpd.read_parquet(v.dir / v.outputs["companion"])
    trees = comp[comp["feature_type"] == "tree"].set_index("feature_id")
    old = built["companion"]
    old = old[old["feature_type"] == "tree"].set_index("feature_id")
    assert list(trees.index) == list(old.index)
    new_c = trees["style_choices"].map(json.loads)
    old_c = old["style_choices"].map(json.loads)
    broad = trees["class"] == "round_broadleaf"
    assert broad.any() and (~broad).any()
    assert all(c["crown_colour"] == "#7a6e60" and c["leaf_off"] for c in new_c[broad])
    for fid in trees.index[~broad]:
        assert new_c[fid] == old_c[fid]
    assert vqa["season"] == {
        "mode": "leaf_off",
        "drawn": "leaf_off",
        "leaf_off_trees": int(broad.sum()),
    }


def test_ground_and_road_detail(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0110: with ``ground.detail`` and ``road.detail`` in the style, the terrain is
    lit with a tiling normal map and paved roads carry the grain; the default build
    (``built``) has neither. Both tilesets still validate."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.validator import run_validator, validator_main

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"] = "test-detail"
    doc["ground"]["detail"] = {"period_m": 2.0, "relief_m": 0.005, "self_lit": [0.39, 0.34, 0.27]}
    doc["road"]["detail"] = {"period_m": 1.0, "relief_m": 0.002, "speckle": 0.06}
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "detail.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "detail.json"))
    res = default_pipeline().run(ctx, until="transport")
    old = built["res"]
    assert res["prepare"].fp == old["prepare"].fp and res["features"].fp == old["features"].fp
    assert res["terrain"].fp != old["terrain"].fp and not res["terrain"].skipped
    assert res["transport"].fp != old["transport"].fp and not res["transport"].skipped

    def docs(stage_dir: Path) -> list[GLTF2]:
        paths = sorted(stage_dir.rglob("*.glb"))
        assert paths
        return [GLTF2.load_binary(str(p)) for p in paths]

    for g in docs(old["terrain"].dir):  # default: unlit, no normals
        (mat,) = g.materials
        assert "KHR_materials_unlit" in mat.extensions and mat.normalTexture is None
        assert g.meshes[0].primitives[0].attributes.NORMAL is None
    for g in docs(res["terrain"].dir):
        (mat,) = g.materials
        assert "KHR_materials_unlit" not in (mat.extensions or {})
        assert mat.normalTexture.extensions["KHR_texture_transform"]["scale"][0] >= 1
        assert mat.emissiveFactor == pytest.approx([0.39, 0.34, 0.27])
        assert mat.emissiveTexture.index == mat.pbrMetallicRoughness.baseColorTexture.index
        attrs = g.meshes[0].primitives[0].attributes
        assert attrs.NORMAL is not None and attrs.TANGENT is not None
        assert sorted(i.mimeType for i in g.images) == ["image/jpeg", "image/png"]

    assert all(m.normalTexture is None for g in docs(old["transport"].dir) for m in g.materials)
    grained = 0
    for g in docs(res["transport"].dir):
        for mesh in g.meshes:
            for prim in mesh.primitives:
                mat = g.materials[prim.material]
                if mat.name.endswith("-detail"):
                    grained += 1
                    assert mat.normalTexture is not None
                    assert mat.pbrMetallicRoughness.baseColorTexture is not None
                    assert prim.attributes.TANGENT is not None
                    assert prim.attributes.TEXCOORD_0 is not None
                else:  # markings and structures stay plain
                    assert mat.normalTexture is None and prim.attributes.TANGENT is None
    assert grained > 0

    if validator_main() is not None:
        for name in ("terrain", "transport"):
            rep = run_validator(res[name].dir / "tileset.json")
            assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]


FURNITURE = {
    "roughness": 0.6,
    "classes": {
        "street_lamp": {"default": "street_lamp", "path": "path_lamp"},
        "power_pole": "power_pole",
        "bench": "bench",
        "bollard": "bollard",
        "waste_basket": "waste_basket",
        "bus_stop": {"default": "bus_stop", "shelter": "bus_shelter"},
    },
    "max_move_m": 6.0,
    "face_road_within_m": 15.0,
    "rule_lamps": {
        "classes": ["residential", "tertiary", "secondary", "primary", "unclassified"],
        "model": "street_lamp",
        "spacing_m": 45.0,
        "setback_m": 0.7,
        "mapped_clear_m": 60.0,
        "min_gap_m": 20.0,
    },
}


def test_furniture_layer_only_with_the_style_section(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0112: the default build has no furniture layer and its manifest does not name
    the stage; with a ``furniture`` section, lamps are placed by rule along the streets
    (the fixture has no infrastructure source), as instances of the library's model."""
    import dataclasses

    import geopandas as gpd

    from three_dgeo_tiles.furniture import models as fm
    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.validator import run_validator, validator_main

    old = built["res"]
    assert old["furniture"].outputs == {}
    manifest = json.loads((old["tiles"].dir / "manifest.json").read_text())
    assert "furniture" not in manifest["stages"] and "furniture" not in manifest["layers"]
    assert not (old["tiles"].dir / "layers" / "furniture").exists()

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"] = "test-furniture"
    doc["furniture"] = FURNITURE
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "furniture.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "furniture.json"))
    res = default_pipeline().run(ctx, until="furniture")
    # stages that read the whole style rebuild for a new profile; these two do not
    for name in ("prepare", "features"):
        assert res[name].fp == old[name].fp and res[name].skipped, name
    out = res["furniture"]
    assert out.fp != old["furniture"].fp
    n = out.outputs["furniture"]
    assert n >= 3 and out.outputs["rule"] == n and out.outputs["mapped"] == 0

    rows = gpd.read_parquet(out.dir / out.outputs["companion"])
    assert len(rows) == n and set(rows["feature_type"]) == {"furniture"}
    assert set(rows["class"]) == {"street_lamp"}
    assert all(m.startswith("rule: ") for m in rows["reconstruction_method"])
    assert set(rows["source_provider"]) == {""}
    aoi = ctx.aoi.nztm
    assert all(aoi.contains(g) for g in rows.geometry)
    # no lamp stands on a carriageway or in a building
    feats = old["features"]
    buildings = gpd.read_parquet(feats.dir / feats.outputs["buildings"]["file"])
    assert not any(buildings.geometry.contains(g).any() for g in rows.geometry)

    glbs = sorted(out.dir.rglob("*.glb"))
    assert glbs
    instances = 0
    for p in glbs:
        g = GLTF2.load_binary(str(p))
        assert g.extensionsRequired == ["EXT_mesh_gpu_instancing"]
        assert not g.textures and not g.images
        assert {b.uri for b in g.buffers if b.uri} == {
            f"../../../assets/furniture/{fm.LIBRARY_VERSION}/street_lamp.bin"
        } or all((p.parent / b.uri).is_file() for b in g.buffers if b.uri)
        for b in g.buffers:
            if b.uri:
                assert (p.parent / b.uri).resolve().is_file(), b.uri
        for node in g.nodes:
            acc = node.extensions["EXT_mesh_gpu_instancing"]["attributes"]["TRANSLATION"]
            instances += g.accessors[acc].count
    assert instances == n
    lib = json.loads(
        (out.dir / "assets" / "furniture" / fm.LIBRARY_VERSION / "library.json").read_text()
    )
    assert lib["library"] == "furniture" and set(lib["models"]) == {
        n for n in fm.GENERATED_MODELS if not n.startswith("car_")
    }  # car models are bundled only when cars are placed (ADR 0116)

    if validator_main() is not None:
        rep = run_validator(out.dir / "tileset.json")
        assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]

    # ADR 0116: the parked-cars key changes the fingerprint; the fixture has no car
    # park, so the layer holds the same objects and no car model
    doc["furniture"] = {**FURNITURE, "parked_cars": {"occupancy": 1.0}}
    (tmp_path / "cars.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "cars.json"))
    with_cars = default_pipeline().run(ctx, until="furniture")["furniture"]
    assert with_cars.fp != out.fp
    assert with_cars.outputs["furniture"] == n
    rows = gpd.read_parquet(with_cars.dir / with_cars.outputs["companion"])
    assert "parked_car" not in set(rows["class"])


def test_kerbs_only_with_the_style_key(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0112: with ``road.kerb`` the transport layer gains kerbs along its paved
    streets; the default build has none and its QA file does not mention them."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.validator import run_validator, validator_main

    old = built["res"]
    assert "kerbs" not in built["tqa"]

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"] = "test-kerb"
    doc["road"]["kerb"] = {
        "classes": ["residential", "unclassified", "tertiary", "secondary", "primary"],
        "height_m": 0.12,
        "width_m": 0.15,
        "gap_m": 0.5,
    }
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "kerb.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "kerb.json"))
    res = default_pipeline().run(ctx, until="transport")
    assert res["transport"].fp != old["transport"].fp and not res["transport"].skipped
    qa = json.loads((res["transport"].dir / "transport_qa.json").read_text())
    assert qa["kerbs"]["features"] >= 3
    assert qa["kerbs"]["length_m"] > 200 and qa["kerbs"]["triangles"] > 200
    # the same features and tiles as without kerbs: kerbs belong to their road
    new = {p.relative_to(res["transport"].dir) for p in res["transport"].dir.rglob("*.glb")}
    was = {p.relative_to(old["transport"].dir) for p in old["transport"].dir.rglob("*.glb")}
    assert new == was
    grew = sum(p.stat().st_size for p in res["transport"].dir.rglob("*.glb")) - sum(
        p.stat().st_size for p in old["transport"].dir.rglob("*.glb")
    )
    assert 0 < grew < 200_000
    if validator_main() is not None:
        rep = run_validator(res["transport"].dir / "tileset.json")
        assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]


def test_raised_footpaths_only_with_the_style_key(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0112: with ``road.footpath`` mapped footpaths go up by ``raise_m`` and gain
    side faces; the default build's QA file does not mention them."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.validator import run_validator, validator_main

    old = built["res"]
    assert "raised_footpaths" not in built["tqa"]
    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["id"] = "test-footpath"
    doc["road"]["footpath"] = {"classes": ["footway", "pedestrian", "path"], "raise_m": 0.12}
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "footpath.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "footpath.json"))
    res = default_pipeline().run(ctx, until="transport")
    assert res["transport"].fp != old["transport"].fp
    qa = json.loads((res["transport"].dir / "transport_qa.json").read_text())
    assert qa["raised_footpaths"]["features"] >= 1
    assert qa["raised_footpaths"]["face_triangles"] > 20
    if validator_main() is not None:
        rep = run_validator(res["transport"].dir / "tileset.json")
        assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]


def test_water_waves_only_with_the_style_key(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0117: with ``water.waves`` the water material gains a normal map of its
    ripples, tangents and its own roughness; the default build has none of them."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.validator import run_validator, validator_main

    old = built["res"]
    for glb in _glbs(built["product"], "water"):
        g = GLTF2().load_binary(str(glb))
        assert g.materials[0].normalTexture is None and len(g.images) == 1
        assert g.meshes[0].primitives[0].attributes.TANGENT is None

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["water"]["waves"] = {"relief_m": 0.12, "roughness": 0.1}
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "waves.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "waves.json"))
    res = default_pipeline().run(ctx, until="water")
    assert res["water"].fp != old["water"].fp and not res["water"].skipped
    assert res["terrain"].fp == old["terrain"].fp
    new = sorted(res["water"].dir.rglob("*.glb"))
    was = sorted(old["water"].dir.rglob("*.glb"))
    assert [p.name for p in new] == [p.name for p in was] and new
    for a, b in zip(new, was, strict=True):
        g = GLTF2().load_binary(str(a))
        (mat,) = g.materials
        assert mat.normalTexture is not None and len(g.images) == 2
        assert mat.pbrMetallicRoughness.roughnessFactor == pytest.approx(0.1)
        assert mat.alphaMode == "BLEND"
        assert g.meshes[0].primitives[0].attributes.TANGENT is not None
        (pa,), (pb,) = read_glb(a), read_glb(b)
        np.testing.assert_array_equal(pa.positions, pb.positions)  # the same surface
        assert 0 < a.stat().st_size - b.stat().st_size < 40_000
    if validator_main() is not None:
        rep = run_validator(res["water"].dir / "tileset.json")
        assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]


def test_mapped_crossings_only_with_the_style_key(
    built: dict[str, Any], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0119: with ``road.markings.crossings`` a mapped zebra crossing is painted
    on its road as more marking triangles; the default build has none, and with no
    infrastructure source the key changes nothing but the fingerprint."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.transport import crossings
    from three_dgeo_tiles.transport.stage import TransportStage
    from three_dgeo_tiles.validator import run_validator, validator_main

    old = built["res"]
    assert "crossings" not in built["tqa"]

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    spec = {"kinds": ["zebra", "lines"], "depth_m": 3.0, "bar_m": 0.5, "gap_m": 0.6}
    doc["road"]["markings"]["crossings"] = spec
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "crossings.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "crossings.json"))

    # the fixture has no infrastructure source: nothing to mark
    res = default_pipeline().run(ctx, until="transport")
    assert res["transport"].fp != old["transport"].fp and not res["transport"].skipped
    qa = json.loads((res["transport"].dir / "transport_qa.json").read_text())
    assert qa["crossings"] == {
        "mapped": 0,
        "by_kind": {},
        "drawn": 0,
        "roads": 0,
        "polygons": 0,
    }
    assert qa["markings"] == built["tqa"]["markings"]

    # one zebra crossing mapped at the middle of a marked road
    feats = old["features"]
    roads = gpd.read_parquet(feats.dir / feats.outputs["transport"]["file"])
    marked = roads[
        roads["class"].isin(doc["road"]["markings"]["by_class"])
        & (roads.geometry.geom_type == "LineString")
        & (roads.geometry.length > 60)
    ].sort_values("feature_id")
    inside = [g.intersection(ctx.aoi.nztm.buffer(-15)) for g in marked.geometry]
    line = next(g for g in inside if g.geom_type == "LineString" and g.length > 20)
    mid = line.interpolate(0.5, normalized=True)
    monkeypatch.setattr(
        TransportStage,
        "_crossing_points",
        staticmethod(lambda *_a: [("node-1", float(mid.x), float(mid.y), "zebra")]),
    )
    monkeypatch.setattr(crossings, "CROSSINGS_VERSION", "test")  # a new fingerprint
    res2 = default_pipeline().run(ctx, until="transport")
    assert res2["transport"].fp != res["transport"].fp and not res2["transport"].skipped
    qa2 = json.loads((res2["transport"].dir / "transport_qa.json").read_text())
    assert qa2["crossings"]["mapped"] == 1 and qa2["crossings"]["by_kind"] == {"zebra": 1}
    assert qa2["crossings"]["drawn"] == 1
    assert qa2["crossings"]["roads"] == 1 and qa2["crossings"]["polygons"] >= 3
    grew = qa2["markings"]["area_m2"] - qa["markings"]["area_m2"]
    # bars of 3.0 m x 0.5 m, less the centre line cut out of the crossing
    assert 0.5 * qa2["crossings"]["polygons"] * 1.5 < grew <= qa2["crossings"]["polygons"] * 1.5
    assert qa2["markings"]["triangles"] > qa["markings"]["triangles"]
    assert qa2["markings"]["features"] == qa["markings"]["features"]
    new = {p.relative_to(res2["transport"].dir) for p in res2["transport"].dir.rglob("*.glb")}
    was = {p.relative_to(old["transport"].dir) for p in old["transport"].dir.rglob("*.glb")}
    assert new == was
    if validator_main() is not None:
        rep = run_validator(res2["transport"].dir / "tileset.json")
        assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]


def test_roof_normal_maps_only_with_the_style_key(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0118: with ``building.roof_texture.relief`` the listed roof patterns gain
    a normal map and their primitives tangents; nothing else changes, and the default
    build has neither."""
    import dataclasses

    from three_dgeo_tiles.style import default_style_path, load_style
    from three_dgeo_tiles.validator import run_validator, validator_main

    old = built["res"]

    def summary(root: Path) -> dict[str, dict[str, tuple[bool, bool, int]]]:
        out: dict[str, dict[str, tuple[bool, bool, int]]] = {}
        for glb in sorted(root.rglob("*.glb")):
            g = GLTF2().load_binary(str(glb))
            out[str(glb.relative_to(root))] = {
                g.materials[p.material].name: (
                    g.materials[p.material].normalTexture is not None,
                    p.attributes.TANGENT is not None,
                    g.accessors[p.attributes.POSITION].count,
                )
                for m in g.meshes
                for p in m.primitives
            }
        return out

    was = summary(old["buildings"].dir)
    assert was and not any(n or t for prims in was.values() for n, t, _ in prims.values())

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["building"]["roof_texture"]["relief"] = {"corrugated": 0.02, "tile": 0.03}
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "relief.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "relief.json"))
    res = default_pipeline().run(ctx, until="buildings")
    assert res["buildings"].fp != old["buildings"].fp and not res["buildings"].skipped
    assert res["terrain"].fp == old["terrain"].fp
    new = summary(res["buildings"].dir)
    assert new.keys() == was.keys()
    mapped = 0
    for tile, prims in new.items():
        assert prims.keys() == was[tile].keys()
        for name, (normal, tangent, count) in prims.items():
            want = name in ("buildings-roofs-corrugated", "buildings-roofs-tile")
            assert normal == tangent == want, (tile, name)
            # the same geometry: roofer repeats itself (ADR 0016, amended)
            assert count == was[tile][name][2], (tile, name)
            mapped += want
    assert mapped >= 1
    grew = sum(p.stat().st_size for p in res["buildings"].dir.rglob("*.glb")) - sum(
        p.stat().st_size for p in old["buildings"].dir.rglob("*.glb")
    )
    assert 0 < grew < 150_000
    if validator_main() is not None:
        rep = run_validator(res["buildings"].dir / "tileset.json")
        assert rep["numErrors"] == 0 and rep["numWarnings"] == 0, json.dumps(rep)[:2000]


def test_style_auto_gives_each_building_its_pack_with_doors_on(
    built: dict[str, Any], monkeypatch: pytest.MonkeyPatch
) -> None:
    """P2-57, ADR 0144: under ``--style auto`` every building records the pack its
    boundary piece chose, with the default profile's doors on (the stage's door step
    once read the boundary pieces in place of the street pieces)."""
    import dataclasses

    from three_dgeo_tiles.buildings import stage as bstage
    from three_dgeo_tiles.style import load_style

    ctx = built["ctx"]
    whole = shapely.box(-1e7, -1e7, 1e7, 1e7)
    monkeypatch.setattr(
        bstage, "_boundary_pieces",
        lambda c, s, f: [(whole, {"iso3166_1": "NZ", "iso3166_2": "NZ-CAN"})],
    )  # fmt: skip
    style = load_style(Path("auto"))
    assert style.section("building").get("door")
    res = default_pipeline().run(dataclasses.replace(ctx, style=style), until="buildings")
    rows = gpd.read_parquet(res["buildings"].dir / "_companion.parquet")
    sc = [json.loads(s) for s in rows["style_choices"]]
    assert sc and all(c["pack"] == "nzl-canterbury" for c in sc)
    assert all(c["pack_by"] == "subdivision" and c["iso3166_2"] == "NZ-CAN" for c in sc)
    assert set(rows["style_profile"]) == {style.ref}


def _lock_extra(ctx: Any, sid: str, role: str, path: Path) -> Any:
    """``ctx.lock`` with one more local file entry (``path`` under the cache root)."""
    from three_dgeo_tiles.sources.http import sha256_file
    from three_dgeo_tiles.sources.lock import LockedAsset, LockEntry

    entry = LockEntry(
        source_id=sid,
        adapter="local_file",
        role=role,
        version={"version": "1"},
        licence="CC-BY-4.0",
        attribution=f"test {sid}",
        retrieved_at="2026-01-01T00:00:00Z",
        assets=[
            LockedAsset(
                id=path.name,
                path=str(path.relative_to(ctx.cache_root)),
                sha256=sha256_file(path),
                size=path.stat().st_size,
                checksum_source="local_file",
            )
        ],
    )
    return ctx.lock.model_copy(update={"entries": [*ctx.lock.entries, entry]})


def _uniform_grid(ctx: Any, path: Path, value: int) -> Path:
    """A CRS84 GeoTIFF of one class over the AOI and halo, at about 10 m, as the
    WorldCover and forest type tiles are."""
    import rasterio
    from rasterio.transform import from_origin

    x0, y0, x1, y1 = ctx.aoi.halo_crs84(ctx.halo_m + 500).bounds
    d = 1e-4
    w, h = int((x1 - x0) / d) + 1, int((y1 - y0) / d) + 1
    path.parent.mkdir(parents=True, exist_ok=True)
    with rasterio.open(
        path, "w", driver="GTiff", dtype="uint8", count=1, width=w, height=h,
        crs="EPSG:4326", transform=from_origin(x0, y1, d, d),
    ) as dst:  # fmt: skip
        dst.write(np.full((1, h, w), value, dtype=np.uint8))
    return path


def _season_style(tmp_path: Path) -> Any:
    from three_dgeo_tiles.style import default_style_path, load_style

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["tree"]["season"] = {
        "mode": "leaf_on",
        "deciduous_share": {"round_broadleaf": 0.5},
        "leaf_off_palette": [{"colour": "#7a6e60", "weight": 1}],
    }
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "season.json").write_text(json.dumps(doc))
    return load_style(tmp_path / "season.json")


def _tree_refs(res: Any) -> dict[str, list[str]]:
    v = res["vegetation"]
    comp = gpd.read_parquet(v.dir / v.outputs["companion"])
    trees = comp[comp["feature_type"] == "tree"]
    pairs = zip(trees["feature_id"], trees["licence_refs"], strict=True)
    return {f: json.loads(r) for f, r in pairs}


def test_trees_named_from_a_tree_list_credit_it(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0151 §9: a tree that takes its species from a ``tree_points`` source names that
    source in its own ``licence_refs``; trees not named from it don't."""
    import dataclasses

    ctx = built["ctx"]
    v = built["res"]["vegetation"]
    comp = gpd.read_parquet(v.dir / v.outputs["companion"])
    trees = comp[comp["feature_type"] == "tree"].sort_values("feature_id").head(3)
    pts = gpd.GeoDataFrame(
        {"species": ["Quercus robur"] * len(trees)},
        geometry=gpd.points_from_xy(trees.geometry.x, trees.geometry.y),
        crs=comp.crs,
    ).to_crs("OGC:CRS84")
    dest = ctx.cache_root / "tree_points" / "trees.geojson"
    dest.parent.mkdir(parents=True, exist_ok=True)
    pts.to_file(dest, driver="GeoJSON")
    lock = _lock_extra(ctx, "test.tree_list", "tree_points", dest)
    veg = {**ctx.config["vegetation"], "species_from_land": True}
    ctx2 = dataclasses.replace(ctx, lock=lock, config={**ctx.config, "vegetation": veg})
    res = default_pipeline().run(ctx2)
    v2 = res["vegetation"]
    qa = json.loads((v2.dir / "vegetation_qa.json").read_text())
    assert qa["species_from_land"]["recorded"]["matched"] == len(trees)
    got = gpd.read_parquet(v2.dir / v2.outputs["companion"]).set_index("feature_id")
    named = set(trees["feature_id"])
    for fid, row in got[got["feature_type"] == "tree"].iterrows():
        refs = json.loads(row["licence_refs"])
        assert ("test.tree_list" in refs) == (fid in named), fid


def test_trees_from_the_land_map_credit_its_sources(built: dict[str, Any]) -> None:
    """ADR 0151 §9: a tree whose species a land-cover mix chose credits the map source
    of its land and the ecoregions that chose the mix; a tree that kept today's choice
    (a garden or street tree, or no matching shape) credits neither."""
    import dataclasses
    import zipfile

    ctx = built["ctx"]
    wc = _uniform_grid(ctx, ctx.cache_root / "wc" / "worldcover.tif", 10)  # tree cover
    lock = _lock_extra(ctx, "esa.worldcover_2021", "land_cover_grid", wc)
    eco_dir = ctx.cache_root / "eco"
    eco_dir.mkdir(parents=True, exist_ok=True)
    halo = ctx.aoi.halo_crs84(ctx.halo_m + 500)
    gpd.GeoDataFrame(
        {"ECO_ID": [999], "ECO_NAME": ["Test"], "BIOME_NUM": [4],
         "BIOME_NAME": ["Temperate"], "REALM": ["Australasia"]},
        geometry=[halo], crs="EPSG:4326",
    ).to_file(eco_dir / "eco.shp")  # fmt: skip
    zpath = eco_dir / "resolve.zip"
    with zipfile.ZipFile(zpath, "w") as z:
        for f in sorted(eco_dir.glob("eco.*")):
            z.write(f, f.name)
    ctx_l = dataclasses.replace(ctx, lock=lock)
    lock = _lock_extra(ctx_l, "resolve.ecoregions_2017", "ecoregion", zpath)
    veg = {**ctx.config["vegetation"], "species_from_land": True}
    ctx2 = dataclasses.replace(ctx, lock=lock, config={**ctx.config, "vegetation": veg})
    res = default_pipeline().run(ctx2)
    qa = json.loads((res["vegetation"].dir / "vegetation_qa.json").read_text())
    n_land = qa["species_from_land"]["trees"].get("global_land_cover", 0)
    assert n_land > 0, qa["species_from_land"]
    refs = _tree_refs(res)
    by_wc = {f for f, r in refs.items() if "esa.worldcover_2021" in r}
    by_eco = {f for f, r in refs.items() if "resolve.ecoregions_2017" in r}
    assert len(by_wc) == n_land and by_eco == by_wc  # biome 4's rows: by the ecoregions
    # ADR 0151 amendment: the row was filtered by natural range, and WCVP is credited
    nr = qa["species_from_land"]["natural_range"]
    assert nr["areas"]["home"] == ["NZS"], nr["areas"]
    assert sum(nr["trees"].values()) == n_land, nr
    credits = res["vegetation"].outputs.get("asset_credits") or []
    assert any(c["file"] == "ranges.json" for c in credits)


def test_trees_whose_leaf_habit_the_forest_type_decided_credit_it(
    built: dict[str, Any], tmp_path: Path
) -> None:
    """ADR 0104: in a seasonal build a tree whose deciduous share came from the
    Copernicus forest type credits it, and no other tree does."""
    import dataclasses

    ctx = built["ctx"]
    ft = _uniform_grid(ctx, ctx.cache_root / "ft" / "forest_type.tif", 4)  # deciduous broad
    lock = _lock_extra(ctx, "copernicus.cgls_lc100_forest_type_2019", "forest_type_grid", ft)
    ctx2 = dataclasses.replace(ctx, lock=lock, style=_season_style(tmp_path))
    res = default_pipeline().run(ctx2, until="vegetation")
    qa = json.loads((res["vegetation"].dir / "vegetation_qa.json").read_text())
    n = qa["leaf_habit"].get("land_cover", 0)
    assert n > 0, qa["leaf_habit"]
    refs = _tree_refs(res)
    assert sum("copernicus.cgls_lc100_forest_type_2019" in r for r in refs.values()) == n


def test_trees_whose_leaf_habit_a_species_area_decided_credit_it(
    built: dict[str, Any], tmp_path: Path
) -> None:
    """ADR 0104: a tree credits a user's species area only where the area decided its
    leaf habit or species, not for standing inside it."""
    import dataclasses

    import shapely

    ctx = built["ctx"]
    x0, y0, x1, y1 = ctx.aoi.halo_crs84(ctx.halo_m + 100).bounds
    west = shapely.box(x0, y0, (x0 + x1) / 2, y1)
    path = tmp_path / "areas.geojson"
    path.write_text(json.dumps({"type": "FeatureCollection", "features": [
        {"type": "Feature", "properties": {"name": "west", "deciduous_share": 0.5},
         "geometry": shapely.geometry.mapping(west)},
    ]}))  # fmt: skip
    sa = {"path": str(path), "licence": "CC-BY-4.0", "attribution": "test", "id": "test.areas"}
    veg = {**ctx.config["vegetation"], "species_areas": sa}
    ctx2 = dataclasses.replace(
        ctx, config={**ctx.config, "vegetation": veg}, style=_season_style(tmp_path)
    )
    res = default_pipeline().run(ctx2, until="vegetation")
    qa = json.loads((res["vegetation"].dir / "vegetation_qa.json").read_text())
    n = qa["leaf_habit"].get("species_area", 0)
    assert n > 0, qa["leaf_habit"]
    refs = _tree_refs(res)
    assert sum("test.areas" in r for r in refs.values()) == n
    # without a season the area decides nothing, so no tree credits it
    ctx3 = dataclasses.replace(ctx, config={**ctx.config, "vegetation": veg})
    refs = _tree_refs(default_pipeline().run(ctx3, until="vegetation"))
    assert not any("test.areas" in r for r in refs.values())


def test_trees_record_their_species_source_and_model_fields(built: dict[str, Any]) -> None:
    """ADR 0150 part 2: every tree has a species source; without instancing no tree has a
    library model, so the model fields are null; other features have none of the four.
    The QA counts the sources, and the manifest lists no models."""
    comp = built["companion"]
    trees = comp[comp["feature_type"] == "tree"]
    other = comp[comp["feature_type"] != "tree"]
    assert len(trees) > 0
    # the default style draws no species, and the switch is off
    assert set(trees["species_source"]) == {"generic"}
    for name in ("model_name", "model_version", "model_sha256"):
        assert trees[name].isna().all(), name
    for name in ("species_source", "model_name", "model_version", "model_sha256"):
        assert other[name].isna().all(), name
    q = built["vqa"]["species_source"]
    assert q["trees"] == {"generic": len(trees)} and q["share"] == {"generic": 1.0}
    assert q["no_shape_match"] == 0
    manifest = json.loads((built["product"] / "manifest.json").read_text())
    assert "models" not in manifest
    # the vegetation tiles' tables carry the source
    v = built["res"]["vegetation"]
    seen = set()
    for glb in sorted(v.dir.rglob("*.glb")):
        table = read_property_table(glb)
        if "species_source" in table:
            seen |= set(table["species_source"])
    assert "generic" in seen
