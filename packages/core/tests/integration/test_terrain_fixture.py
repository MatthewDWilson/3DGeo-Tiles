# SPDX-License-Identifier: AGPL-3.0-or-later
"""terrain and tiles stages on the kaiapoi_small fixture (plan §6.4, §7 M5).

The pipeline now includes buildings (M6), so roofer must be installed."""

from __future__ import annotations

import hashlib
import json
import os
import signal
import subprocess
import sys
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import shapely
from fixture_ctx import FIX, fixture_context, fixture_lock

from three_dgeo_tiles.crs import gltf_to_enu, proj_grid_dir
from three_dgeo_tiles.gltf.reader import read_glb
from three_dgeo_tiles.pipeline.build import default_pipeline
from three_dgeo_tiles.pipeline.runner import StageResult
from three_dgeo_tiles.terrain.align import alignment_report
from three_dgeo_tiles.terrain.stage import anchor_for
from three_dgeo_tiles.validator import run_validator, validator_main

needs_node = pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`")


@pytest.fixture(scope="module")
def built(tmp_path_factory: pytest.TempPathFactory) -> dict[str, Any]:
    ctx = fixture_context(tmp_path_factory.mktemp("terrain"))
    return {"ctx": ctx, "res": default_pipeline().run(ctx)}


def _qa(r: StageResult) -> dict[str, Any]:
    return json.loads((r.dir / "terrain_qa.json").read_text())


def _steps(r: StageResult) -> dict[str, dict[str, Any]]:
    return {
        p.stem.replace("__", "/"): json.loads(p.read_text())
        for p in (r.dir / "_steps").glob("cell__*.json")
    }


@needs_node
def test_product_validates(built: dict[str, Any]) -> None:
    rep = run_validator(built["res"]["tiles"].dir / "tileset.json")
    assert rep["numErrors"] == 0, rep


def test_product_layout(built: dict[str, Any]) -> None:
    d = built["res"]["tiles"].dir
    root = json.loads((d / "tileset.json").read_text())
    assert [c["content"]["uri"] for c in root["root"]["children"]] == [
        "layers/buildings/tileset.json",
        "layers/terrain/tileset.json",
        "layers/transport/tileset.json",
        "layers/vegetation/tileset.json",
        "layers/water/tileset.json",
    ]
    for name in ("source_lock.json", "attribution.json", "ATTRIBUTION.md", "manifest.json"):
        assert (d / name).is_file(), name
    manifest = json.loads((d / "manifest.json").read_text())
    glbs = sorted(
        k for k in manifest["files"] if k.startswith("layers/terrain/") and k.endswith(".glb")
    )
    assert glbs == [f"layers/terrain/tiles/{lv}/{c}.glb" for lv, c in (
        (0, "767_2537"), (1, "1535_5075"), (2, "3070_10150"), (3, "6141_20300"))]  # fmt: skip
    attr = json.loads((d / "attribution.json").read_text())
    assert {s["source_id"] for s in attr["sources"]} >= {"linz.elevation.dem_1m"}


def test_clip_area_and_one_feature_per_tile(built: dict[str, Any]) -> None:
    window = shapely.from_wkt(built["ctx"].aoi.nztm.wkt)
    for step, r in _steps(built["res"]["terrain"]).items():
        assert abs(r["area_m2"] - window.area) <= 0.005 * window.area, step
    tiles = built["res"]["tiles"].dir / "layers" / "terrain" / "tiles"
    for glb in tiles.rglob("*.glb"):
        (prim,) = read_glb(glb)
        assert prim.texcoords is not None and prim.image is not None


def test_geometric_errors(built: dict[str, Any]) -> None:
    doc = json.loads((built["res"]["terrain"].dir / "tileset.json").read_text())

    def walk(node: dict[str, Any], parent: float) -> list[float]:
        err = node["geometricError"]
        assert err <= parent
        out = [err]
        for c in node.get("children", []):
            out += walk(c, err)
        return out

    errs = walk(doc["root"], doc["root"]["geometricError"])
    assert min(errs) > 0  # a leaf keeps its measured error, never 0
    l0 = doc["root"]["children"][0]["geometricError"]
    # The content-less layer root always refines (ADR 0015); 2x L0 kept in extras.
    assert doc["root"]["geometricError"] == 1000.0
    assert doc["extras"]["measured_root_error"] == pytest.approx(2 * l0)
    steps = _steps(built["res"]["terrain"])
    assert (
        steps["cell/3/6141_20300"]["measured_error_m"]
        < steps["cell/0/767_2537"]["measured_error_m"]
    )


def test_lidar_ground_check(built: dict[str, Any]) -> None:
    qa = _qa(built["res"]["terrain"])
    g = qa["lidar_ground"]
    assert g["points"] > 50_000 and g["points_outside_mesh"] == 0
    assert g["rmse_m"] <= 0.15 and g["p95_abs_m"] <= 0.35
    assert abs(g["bias_m"]) < 0.05
    assert qa["pass"] is True


def test_height_at_anchor_from_glb(built: dict[str, Any]) -> None:
    """The L3 tile's surface at the anchor (ENU E = N = 0) sits at ellipsoidal
    h = N_geoid + DEM height, about 12 m above the DEM value (plan §7 M5)."""
    ctx = built["ctx"]
    anchor = anchor_for(ctx)
    check = _qa(built["res"]["terrain"])["anchor_check"]
    assert 11.9 <= check["geoid_N_m"] <= 12.5
    assert 11.9 <= check["h_minus_dem_m"] <= 12.5
    tile = built["res"]["tiles"].dir / "layers/terrain/tiles/3/6141_20300.glb"
    (prim,) = read_glb(tile)
    enu = gltf_to_enu(prim.positions)
    p = enu[prim.indices]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    top = prim.indices[n[:, 2] / np.linalg.norm(n, axis=1) > 0.5]  # not skirts
    u = _height_at(enu, top, 0.0, 0.0)
    h = anchor.h + u
    assert abs(h - (check["geoid_N_m"] + check["dem_H_m"])) < 0.3, (h, check)


def test_road_alignment_on_fixture(built: dict[str, Any], tmp_path: Path) -> None:
    """The ortho chain's georeferencing (§7 M5), on a terrain textured with the ortho
    itself (``texture: ortho``): the procedural ground masks roads (ADR 0033)."""
    import dataclasses

    ctx = built["ctx"]
    cfg = {**ctx.config, "terrain": {**ctx.config["terrain"], "texture": "ortho"}}
    octx = dataclasses.replace(ctx, config=cfg, work_root=tmp_path / "work")
    res = default_pipeline().run(octx, until="terrain")
    rep = alignment_report(
        res["terrain"].dir / "tiles",
        built["res"]["features"].dir / "transport.parquet",
        ctx.aoi.nztm,
        anchor_for(ctx),
        ctx.grid,
        min_length=30.0,
        inset=5.0,
    )
    assert rep["n"] >= 2 and rep["measured"] == rep["n"]
    assert rep["uv_fit_max_px"] < 0.01
    assert rep["median_abs_offset_m"] <= 1.0, rep


def _height_at(xyz: np.ndarray, tris: np.ndarray, x: float, y: float) -> float:
    """Height of the triangle containing (x, y), by barycentric coordinates (brute force:
    the clipped GLB mesh repeats vertices, which matplotlib's TriFinder rejects)."""
    p = xyz[tris]
    a, b, c = p[:, 0, :2], p[:, 1, :2], p[:, 2, :2]
    det = (b[:, 1] - c[:, 1]) * (a[:, 0] - c[:, 0]) + (c[:, 0] - b[:, 0]) * (a[:, 1] - c[:, 1])
    l1 = ((b[:, 1] - c[:, 1]) * (x - c[:, 0]) + (c[:, 0] - b[:, 0]) * (y - c[:, 1])) / det
    l2 = ((c[:, 1] - a[:, 1]) * (x - c[:, 0]) + (a[:, 0] - c[:, 0]) * (y - c[:, 1])) / det
    l3 = 1 - l1 - l2
    hit = np.flatnonzero((l1 >= -1e-9) & (l2 >= -1e-9) & (l3 >= -1e-9))
    assert len(hit), "point not on the mesh"
    k = hit[0]
    return float(l1[k] * p[k, 0, 2] + l2[k] * p[k, 1, 2] + l3[k] * p[k, 2, 2])


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_terrain_deterministic(built: dict[str, Any], tmp_path: Path) -> None:
    again = default_pipeline().run(fixture_context(tmp_path))
    a = built["res"]["tiles"].dir
    b = again["tiles"].dir
    assert again["tiles"].fp == built["res"]["tiles"].fp
    files_a = json.loads((a / "manifest.json").read_text())["files"]
    files_b = json.loads((b / "manifest.json").read_text())["files"]
    assert sorted(files_a) == sorted(files_b)
    # Plan §7 M10: every non-roofer layer is byte-identical.
    for layer in ("terrain", "transport", "water", "vegetation"):
        glbs = [k for k in files_a if k.startswith(f"layers/{layer}/") and k.endswith(".glb")]
        assert glbs and all(files_a[k] == files_b[k] for k in glbs), layer
        rel = f"layers/{layer}/tileset.json"
        assert _sha(a / rel) == _sha(b / rel), layer
    assert _sha(a / "tileset.json") == _sha(b / "tileset.json")
    # Buildings: roofer 1.0.0 is not bit-reproducible (ADR 0016). Plan §7: identical
    # feature sets, geometry within 1 mm (heights are stored to the mm, hence 2 mm).
    import geopandas as gpd

    ca = gpd.read_parquet(a / "metadata" / "features.parquet")
    cb = gpd.read_parquet(b / "metadata" / "features.parquet")
    assert ca["feature_id"].tolist() == cb["feature_id"].tolist()
    ca, cb = ca[ca["feature_type"] == "building"], cb[cb["feature_type"] == "building"]
    for col in ("lod", "height_source", "reconstruction_method", "fallback_reason"):
        assert ca[col].tolist() == cb[col].tolist(), col
    for col in ("ground_elev_m", "base_elev_m", "roof_elev_max_m", "height_m"):
        assert np.allclose(ca[col], cb[col], atol=0.002, rtol=0), col


def test_kill_during_terrain_then_resume(tmp_path: Path) -> None:
    data = tmp_path / "data"
    data.mkdir()
    (data / "proj").symlink_to(proj_grid_dir().resolve())  # the geoid grid (plan §5.1)
    lock = fixture_lock(data / "sources")
    lock_path = tmp_path / "source_lock.json"
    lock.write(lock_path)
    env = {**os.environ, "THREEDGEO_DATA_DIR": str(data)}
    args = [
        "build",
        "--aoi",
        str(FIX / "window.geojson"),
        "--lock",
        str(lock_path),
        "--workers",
        "1",
    ]
    killed = subprocess.run(
        [sys.executable, "-m", "three_dgeo_tiles.cli", *args],
        env={**env, "THREEDGEO_KILL_AFTER_STEP": "terrain:cell/1/1535_5075"},
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert killed.returncode == -signal.SIGKILL, killed.stderr[-2000:]
    done = subprocess.run(
        [sys.executable, "-m", "three_dgeo_tiles.cli", *args],
        env=env,
        capture_output=True,
        text=True,
        timeout=600,
    )
    assert done.returncode == 0, done.stderr[-2000:]
    stage_root = data / "work" / "kaiapoi-small" / "terrain"
    meta = json.loads(next(stage_root.glob("*/_stage.json")).read_text())
    resumed = {k for k, v in meta["steps"].items() if v["resumed"]}
    assert "cell/1/1535_5075" in resumed
    assert "cell/3/6141_20300" in set(meta["steps"]) - resumed
    assert meta["resumed_from_partial"] is True


def test_street_widths_are_measured_by_default_and_the_style_can_switch_them_off(
    built: dict[str, Any], tmp_path: Path
) -> None:
    """ADR 0128: terrain writes the measured street widths on a site whose ground model
    is fine enough (the fixture's is 1 m); ``road.measured_width: false`` leaves them
    out, with the same terrain tiles."""
    import dataclasses

    import pandas as pd

    from three_dgeo_tiles.style import default_style_path, load_style

    terr = built["res"]["terrain"]
    assert terr.outputs["street_widths"] == "street_widths.parquet"
    widths = pd.read_parquet(terr.dir / "street_widths.parquet")
    assert list(widths.columns) == [
        "feature_id",
        "width_m",
        "class_width_m",
        "left_m",
        "right_m",
        "parts",
        "sections",
    ]
    assert (widths.left_m > 0).all() and (widths.right_m > 0).all()
    assert widths["feature_id"].is_monotonic_increasing
    assert (widths["width_m"] >= widths["class_width_m"]).all()
    summary = _qa(terr)["street_widths"]
    assert summary["measured"] == len(widths) and summary["streets"] >= len(widths)

    doc = json.loads(default_style_path().read_text(encoding="utf-8"))
    doc["road"]["measured_width"] = False
    (tmp_path / "schema.json").write_bytes(
        (default_style_path().parent / "schema.json").read_bytes()
    )
    (tmp_path / "off.json").write_text(json.dumps(doc))
    ctx = dataclasses.replace(built["ctx"], style=load_style(tmp_path / "off.json"))
    off = default_pipeline().run(ctx, until="terrain")["terrain"]
    assert off.fp != terr.fp
    assert "street_widths" not in off.outputs and "street_widths" not in _qa(off)
    assert not (off.dir / "street_widths.parquet").exists()

    def tiles(r: StageResult) -> dict[str, str]:
        return {
            str(p.relative_to(r.dir)): hashlib.sha256(p.read_bytes()).hexdigest()
            for p in sorted(r.dir.rglob("*"))
            if p.is_file() and (p.suffix == ".glb" or p.name == "tileset.json")
        }

    if summary["wider_than_corridor_m2"] == 0:  # no fixture street is wider than 16 m
        assert tiles(off) == tiles(terr)
