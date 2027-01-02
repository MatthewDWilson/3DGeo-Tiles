# SPDX-License-Identifier: AGPL-3.0-or-later
"""buildings stage on the kaiapoi_small fixture with the pinned roofer (plan §6.5, §6.6,
§7 M6). Needs roofer: ``pixi run install-roofer``."""

from __future__ import annotations

import dataclasses
import json
import re
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import geopandas as gpd
import numpy as np
import pytest
import shapely
from fixture_ctx import fixture_context

from three_dgeo_tiles.buildings.roofer import ROOFER_VERSION, RooferError, roofer_path
from three_dgeo_tiles.crs import gltf_to_enu
from three_dgeo_tiles.gltf.metadata import HEIGHT_SOURCES, LODS
from three_dgeo_tiles.gltf.reader import read_glb, read_property_table
from three_dgeo_tiles.pipeline.build import default_pipeline
from three_dgeo_tiles.validator import run_validator, validator_main


def _have_roofer() -> bool:
    try:
        roofer_path()
    except RooferError:
        return False
    return True


pytestmark = pytest.mark.skipif(not _have_roofer(), reason="run `pixi run install-roofer`")
needs_node = pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`")


def _buildings_only(comp: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """The product companion holds every layer; these tests look at buildings."""
    out = comp[comp["feature_type"] == "building"]
    return out.dropna(axis=1, how="all").reset_index(drop=True)


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(tmp_path_factory.mktemp("buildings"))
    res = default_pipeline().run(ctx)
    b = res["buildings"]
    return {
        "ctx": ctx,
        "res": res,
        "qa": json.loads((b.dir / "buildings_qa.json").read_text()),
        "product": res["tiles"].dir,
        "companion": _buildings_only(
            gpd.read_parquet(res["tiles"].dir / "metadata" / "features.parquet")
        ),
    }


def test_unobserved_footprints_dropped_and_listed(built: dict[str, Any]) -> None:
    """ADR 0016 item 14, default mode ``drop``: listed in QA, absent from the product."""
    qa = built["qa"]["unobserved"]
    cfg = built["ctx"].config["buildings"]["unobserved"]
    assert qa["mode"] == cfg["mode"] == "drop"
    assert qa["count"] == len(qa["feature_ids"])
    comp = built["companion"]
    assert not set(qa["feature_ids"]) & set(comp["feature_id"])
    assert (comp["height_source"] != "not_observed").all()
    flat = comp[(comp["lod"] == "LoD1") & (comp["height_source"] == "dsm")]
    assert ((flat["roof_elev_max_m"] - flat["ground_elev_m"]) >= cfg["max_height_m"] - 0.002).all()


def test_street_conflicts_listed_and_absent(built: dict[str, Any]) -> None:
    """ADR 0035: footprints mostly on a public street are dropped and listed in QA."""
    qa = built["qa"]["street_conflict"]
    cfg = built["ctx"].config["buildings"]["street_conflict"]
    assert (qa["mode"], qa["min_share"]) == (cfg["mode"], cfg["min_share"]) == ("drop", 0.25)
    assert qa["count"] == len(qa["feature_ids"])
    assert not set(qa["feature_ids"]) & set(built["companion"]["feature_id"])


def test_unobserved_footprints_flagged(
    built: dict[str, Any], tmp_path_factory: pytest.TempPathFactory
) -> None:
    """Mode ``flag``: the same footprints stay, with height_source=not_observed."""
    dropped = built["qa"]["unobserved"]["feature_ids"]
    assert dropped, "the fixture has a footprint with no building in the LiDAR"
    ctx = built["ctx"]
    b_cfg = {**ctx.config["buildings"], "unobserved": {"mode": "flag", "max_height_m": 1.0}}
    flag_ctx = dataclasses.replace(
        ctx,
        config={**ctx.config, "buildings": b_cfg},
        work_root=tmp_path_factory.mktemp("flag") / "work",
    )
    res = default_pipeline().run(flag_ctx, until="buildings")["buildings"]
    qa = json.loads((res.dir / "buildings_qa.json").read_text())
    assert qa["unobserved"]["feature_ids"] == dropped
    assert qa["buildings"] == built["qa"]["buildings"] + len(dropped)
    comp = gpd.read_parquet(res.dir / "_companion.parquet")
    flagged = comp[comp["height_source"] == "not_observed"]
    assert sorted(flagged["feature_id"]) == dropped
    assert flagged["reconstruction_method"].str.startswith("not_observed (no_building): ").all()


def test_unobserved_footprints_procedural(
    built: dict[str, Any], tmp_path_factory: pytest.TempPathFactory
) -> None:
    """Mode ``procedural`` (#54): the same footprints become blocks as tall as their
    observed neighbours, in the companion and in the tiles."""
    dropped = built["qa"]["unobserved"]["feature_ids"]
    ctx = built["ctx"]
    unobs = {"mode": "procedural", "max_height_m": 1.0, "procedural_radius_m": 150}
    b_cfg = {**ctx.config["buildings"], "unobserved": unobs}
    p_ctx = dataclasses.replace(
        ctx,
        config={**ctx.config, "buildings": b_cfg},
        work_root=tmp_path_factory.mktemp("procedural") / "work",
    )
    res = default_pipeline().run(p_ctx, until="buildings")["buildings"]
    comp = gpd.read_parquet(res.dir / "_companion.parquet")
    made = comp[comp["height_source"] == "procedural"]
    assert sorted(made["feature_id"]) == dropped
    assert (made["lod"] == "LoD1").all() and (made["height_m"] > 2.0).all()
    assert made["reconstruction_method"].str.startswith("procedural: median height of").all()

    # The blocks are in the tiles: more geometry than the default build, which drops them.
    def glb_bytes(d: Path) -> int:
        return sum(f.stat().st_size for f in d.rglob("*.glb"))

    assert glb_bytes(res.dir) > glb_bytes(built["res"]["buildings"].dir)


def _tiles(product: Path, level: int) -> list[Path]:
    return sorted((product / "layers" / "buildings" / "tiles" / str(level)).glob("*.glb"))


@needs_node
def test_product_validates(built: dict[str, Any]) -> None:
    rep = run_validator(built["product"] / "tileset.json")
    assert rep["numErrors"] == 0, rep


def test_qa_thresholds(built: dict[str, Any]) -> None:
    """Plan §6.6 step 7 and the M6 exit: LoD2.2 share, roof vs DSM, no base gaps."""
    qa = built["qa"]
    s = qa["summary"]
    assert qa["roofer"]["version"] == ROOFER_VERSION
    assert qa["buildings"] == len(built["companion"]) > 40
    assert s["lod22_share_over_min_area"] >= 0.80 and s["lod22_status"] == "pass"
    assert s["roof_dsm_median_abs_m"] <= 0.5 and s["roof_dsm_pass"]
    assert s["base_gap_over_0_3m"] == 0
    assert qa["roof_dsm_samples"] > 1000


def test_layer_tileset_lod_rules(built: dict[str, Any]) -> None:
    doc = json.loads((built["product"] / "layers" / "buildings" / "tileset.json").read_text())
    root = doc["root"]
    assert root["refine"] == "REPLACE"
    errors: dict[int, set[float]] = {}

    def walk(node: dict[str, Any]) -> None:
        uri = node.get("content", {}).get("uri", "")
        if uri:
            level = int(uri.split("/")[1])
            errors.setdefault(level, set()).add(node["geometricError"])
        for c in node.get("children", []):
            walk(c)

    walk(root)
    assert errors == {1: {4.0}, 3: {0.0}}


def _building_prim(glb: Path) -> SimpleNamespace:
    """A building tile's primitives as one: textured L3 tiles hold walls and roofs
    (ADR 0022), untextured tiles a single primitive."""
    prims = read_glb(glb)
    for p in prims:
        assert p.feature_ids is not None and p.colors is not None
    return SimpleNamespace(
        positions=np.concatenate([p.positions for p in prims]),
        feature_ids=np.concatenate([p.feature_ids for p in prims]),
        colors=np.concatenate([p.colors for p in prims]),
        n=len(prims),
        textured=[p.texcoords is not None for p in prims],
    )


def test_every_building_once_per_lod_level(built: dict[str, Any]) -> None:
    comp = built["companion"]
    ids = sorted(comp["feature_id"])
    doors = 0
    for level in (1, 3):
        seen: list[str] = []
        for glb in _tiles(built["product"], level):
            table = read_property_table(glb)
            prim = _building_prim(glb)
            # L3 tiles carry facade textures by group and roof textures by pattern
            # (ADR 0029, 0031), and one untextured door primitive (issue #31); L1
            # blocks are untextured. Facade variants per group (issue #31) add
            # primitives.
            assert (1 <= prim.n <= 25) if level == 3 else prim.n == 1
            plain = sum(not t for t in prim.textured)
            if level == 3:
                assert plain <= 1, glb
                doors += plain
            else:
                assert plain == prim.n, glb
            assert set(np.unique(prim.feature_ids)) == set(range(len(table["feature_id"])))
            assert table["feature_id"] == sorted(table["feature_id"])
            assert all(v in HEIGHT_SOURCES for v in table["height_source"])
            assert all(v in LODS for v in table["lod"])
            assert "nan" not in table.get("name", [])
            seen += table["feature_id"]
        assert sorted(seen) == ids, level
    assert doors > 0  # issue #31: buildings have doors


def test_l3_properties_match_companion(built: dict[str, Any]) -> None:
    comp = built["companion"].set_index("feature_id")
    for glb in _tiles(built["product"], 3):
        t = read_property_table(glb)
        for i, fid in enumerate(t["feature_id"]):
            row = comp.loc[fid]
            assert t["lod"][i] == row["lod"]
            assert t["height_source"][i] == row["height_source"]
            assert t["height_m"][i] == pytest.approx(row["height_m"], abs=1e-3)


def test_companion_columns(built: dict[str, Any]) -> None:
    """Plan §5.6 companion columns for buildings."""
    comp = built["companion"]
    assert comp.crs.to_epsg() == 2193
    for col in (
        "tile_ids",
        "ground_elev_m",
        "roof_elev_max_m",
        "vertical_datum",
        "source_release",
        "source_properties",
        "licence_refs",
        "reconstruction_params",
        "algorithm_version",
        "fallback_reason",
    ):
        assert col in comp.columns, col
    assert set(comp["vertical_datum"]) == {"EPSG:7839"}
    assert (comp["roof_elev_max_m"] > comp["ground_elev_m"]).all()
    assert all(len(t) == 2 for t in comp["tile_ids"])
    lod22 = comp[comp["lod"] == "LoD2.2"]
    assert (lod22["height_source"] == "lidar_roofer").all()
    assert (lod22["reconstruction_method"] == f"roofer {ROOFER_VERSION} LoD2.2").all()
    params = json.loads(lod22.iloc[0]["reconstruction_params"])
    assert params["rf_success"] is True and params["rf_extrusion_mode"] == "standard"


def test_fallbacks_are_recorded(built: dict[str, Any]) -> None:
    comp = built["companion"]
    fb = comp[comp["lod"] != "LoD2.2"]
    assert len(fb) == sum(v for k, v in built["qa"]["by_lod"].items() if k != "LoD2.2")
    assert (fb["fallback_reason"] != "").all()
    assert (comp[comp["lod"] == "LoD2.2"]["fallback_reason"] == "").all()
    lod1 = comp[comp["lod"] == "LoD1"]
    assert set(lod1["height_source"]) <= {"lidar_percentile", "dsm", "overture", "default"}


def test_building_geometry_sits_in_its_footprint(built: dict[str, Any]) -> None:
    """L3 vertices, back in NZTM, stay within 0.5 m of the footprint (roofer may
    clip ground patches but never grows a building)."""
    from pyproj import Transformer

    from three_dgeo_tiles.crs import enu_to_ecef
    from three_dgeo_tiles.terrain.stage import anchor_for

    anchor = anchor_for(built["ctx"])
    to_nztm = Transformer.from_crs("EPSG:4978", "EPSG:2193", always_xy=True)
    comp = built["companion"].set_index("feature_id")
    for glb in _tiles(built["product"], 3):
        t = read_property_table(glb)
        prim = _building_prim(glb)
        ecef = enu_to_ecef(gltf_to_enu(prim.positions), anchor)
        x, y, _ = to_nztm.transform(ecef[:, 0], ecef[:, 1], ecef[:, 2])
        assert prim.feature_ids is not None
        for i, fid in enumerate(t["feature_id"]):
            sel = prim.feature_ids == i
            fp = comp.loc[fid].geometry.buffer(0.5)
            assert shapely.contains_xy(fp, x[sel], y[sel]).all(), fid


def _surface_heights(tri_xyz: np.ndarray, x: np.ndarray, y: np.ndarray) -> np.ndarray:
    """Height of the triangle surface ``tri_xyz`` (k, 3, 3) at each (x, y); NaN outside."""
    tree = shapely.STRtree(shapely.polygons(tri_xyz[:, :, :2]))
    pi, ti = tree.query(shapely.points(x, y), predicate="intersects")
    out = np.full(len(x), np.nan)
    a, b, c = tri_xyz[ti, 0], tri_xyz[ti, 1], tri_xyz[ti, 2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    px, py = x[pi], y[pi]
    l1 = ((b[:, 1] - c[:, 1]) * (px - c[:, 0]) + (c[:, 0] - b[:, 0]) * (py - c[:, 1])) / det
    l2 = ((c[:, 1] - a[:, 1]) * (px - c[:, 0]) + (a[:, 0] - c[:, 0]) * (py - c[:, 1])) / det
    z = l1 * a[:, 2] + l2 * b[:, 2] + (1 - l1 - l2) * c[:, 2]
    out[pi] = z  # a point on a shared edge gets one of its (equal) heights
    return out


def test_no_base_gaps_read_back_from_glbs(built: dict[str, Any]) -> None:
    """M6 exit: no gap over 0.3 m between a building's base and the terrain, measured
    on the written GLBs alone (building floor vertices vs the L3 terrain surface)."""
    terrain = built["product"] / "layers" / "terrain" / "tiles" / "3"
    parts = []
    for glb in sorted(terrain.glob("*.glb")):
        (prim,) = read_glb(glb)
        p = gltf_to_enu(prim.positions)[prim.indices]
        a, b = p[:, 1, :2] - p[:, 0, :2], p[:, 2, :2] - p[:, 0, :2]
        area = a[:, 0] * b[:, 1] - a[:, 1] * b[:, 0]
        parts.append(p[np.abs(area) > 1e-6])  # drop the vertical skirt triangles
    tri_xyz = np.concatenate(parts)
    gaps = []
    for glb in _tiles(built["product"], 3):
        prim = _building_prim(glb)
        enu = gltf_to_enu(prim.positions)
        for i in np.unique(prim.feature_ids):
            v = enu[prim.feature_ids == i]
            floor = v[v[:, 2] < v[:, 2].min() + 0.01]
            ground = _surface_heights(tri_xyz, floor[:, 0], floor[:, 1])
            if np.isfinite(ground).any():
                gaps.append(float(np.nanmax(floor[:, 2] - ground)))
    assert len(gaps) >= 0.9 * len(built["companion"])
    assert max(gaps) <= 0.3, max(gaps)


def test_restricted_licence_is_gated_and_marked(built: dict[str, Any], tmp_path: Path) -> None:
    """ADR 0105: a non-commercial user file is refused unless accepted; accepted, it
    marks attribution.json, ATTRIBUTION.md, the manifest and QA. Unmarked, QA blocks."""
    from fixture_ctx import FIX

    from three_dgeo_tiles import licences
    from three_dgeo_tiles.publish import PublishError, publish

    window = json.loads((FIX / "window.geojson").read_text())
    geom = window["features"][0]["geometry"] if "features" in window else window
    areas = tmp_path / "nc-areas.geojson"
    areas.write_text(
        json.dumps(
            {
                "type": "FeatureCollection",
                "features": [
                    {
                        "type": "Feature",
                        "properties": {"name": "all", "species_weights": {"Quercus robur": 1}},
                        "geometry": geom,
                    }
                ],
            }
        )
    )
    ctx = built["ctx"]
    veg = {
        **ctx.config["vegetation"],
        "species_areas": {
            "path": str(areas),
            "licence": "CC-BY-NC-4.0",
            "attribution": "Test areas",
        },
    }
    nc = dataclasses.replace(ctx, config={**ctx.config, "vegetation": veg})
    refused = re.escape("--accept-licence 'CC-BY-NC-4.0'")
    with pytest.raises(licences.LicenceGateError, match=refused):
        licences.gate(nc, [])

    gated = licences.gate(nc, ["cc-by-nc-4.0"])
    res = default_pipeline().run(gated)
    product, report = publish(gated, res, tmp_path / "out", wall_seconds=1.0, validate=False)
    attr = json.loads((product / "attribution.json").read_text())
    mark = attr["output_licence"]
    assert mark["licences"] == ["CC-BY-NC-4.0"]
    assert mark["sources"] == ["user.species_areas.nc-areas"]
    assert json.loads((product / "manifest.json").read_text())["output_licence"] == mark
    assert "## Output licence" in (product / "ATTRIBUTION.md").read_text()
    assert report["attribution"]["output_licence"] == mark
    assert report["attribution"]["unmarked_restricted"] == []
    assert report["status"] != "fail"

    # Built around the gate, the product is refused at publish.
    res = default_pipeline().run(nc)
    with pytest.raises(PublishError, match="restricted licence not marked"):
        publish(nc, res, tmp_path / "out2", wall_seconds=1.0, validate=False)
