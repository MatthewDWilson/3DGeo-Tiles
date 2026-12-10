"""transport and water stages on the kaiapoi_small fixture (plan §6.7, §7 M7)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pytest
from fixture_ctx import fixture_context
from pygltflib import GLTF2

from three_dgeo_tiles.buildings.roofer import RooferError, roofer_path
from three_dgeo_tiles.gltf.reader import read_glb, read_property_table
from three_dgeo_tiles.pipeline.build import default_pipeline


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


@pytest.mark.parametrize("layer", ["transport", "water"])
def test_tile_ids_and_properties_match_companion(built: dict[str, Any], layer: str) -> None:
    """§5.5: a feature cut by tile edges repeats its id; the companion lists its tiles."""
    product = built["product"]
    prefix = "road:" if layer == "transport" else "water:"
    comp = built["companion"]
    comp = comp[comp["feature_id"].str.startswith(prefix)].set_index("feature_id")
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
            assert (table["name"][k] or None) == _opt(row["name"])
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
