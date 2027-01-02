# SPDX-License-Identifier: AGPL-3.0-or-later
"""M2 synthetic product end to end: layout, validator, determinism, heights (plan §7 M2)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest

from three_dgeo_tiles.crs import anchor_from_aoi, gltf_to_enu, nztm_to_enu, vertical_transformer
from three_dgeo_tiles.synthetic import BASE_H, N_BOXES, build_skeleton
from three_dgeo_tiles.validator import run_validator, validator_main

REPO = Path(__file__).resolve().parents[4]
AOI = REPO / "aoi.geojson"


@pytest.fixture(scope="module")
def product(tmp_path_factory: pytest.TempPathFactory) -> Path:
    return build_skeleton(AOI, tmp_path_factory.mktemp("build"))


def test_layout(product: Path) -> None:
    for rel in [
        "tileset.json",
        "layers/buildings/tileset.json",
        "metadata/features.parquet",
        "manifest.json",
        "attribution.json",
        "ATTRIBUTION.md",
    ]:
        assert (product / rel).is_file(), rel
    latest = json.loads((product.parent / "latest.json").read_text())
    assert latest["product"] == product.name
    glbs = sorted((product / "layers/buildings/tiles").rglob("*.glb"))
    assert {p.parent.name for p in glbs} == {"1", "3"}
    manifest = json.loads((product / "manifest.json").read_text())
    assert (
        manifest["files"]["tileset.json"]
        == hashlib.sha256((product / "tileset.json").read_bytes()).hexdigest()
    )


def test_companion(product: Path) -> None:
    gdf = gpd.read_parquet(product / "metadata/features.parquet")
    assert len(gdf) == N_BOXES
    assert gdf.crs.to_epsg() == 2193
    assert gdf["feature_id"].is_unique
    assert (gdf["vertical_datum"] == "EPSG:7839").all()
    assert np.allclose(gdf["roof_elev_max_m"] - gdf["ground_elev_m"], gdf["height_m"])
    assert all(len(t) == 2 for t in gdf["tile_ids"])


def test_deterministic(product: Path, tmp_path: Path) -> None:
    again = build_skeleton(AOI, tmp_path)
    assert again.name == product.name
    files = sorted(p.relative_to(product) for p in product.rglob("*") if p.is_file())
    for rel in files:
        assert (product / rel).read_bytes() == (again / rel).read_bytes(), rel


def test_box_heights_in_glb(product: Path) -> None:
    """Roof vertices sit at H = 5 + height (NZVD2016) after the full coordinate path."""
    from pygltflib import GLTF2

    gdf = gpd.read_parquet(product / "metadata/features.parquet").set_index("feature_id")
    glb = next((product / "layers/buildings/tiles/3").glob("*.glb"))
    g = GLTF2.load_binary(str(glb))
    blob = g.binary_blob()
    acc = g.accessors[g.meshes[0].primitives[0].attributes.POSITION]
    view = g.bufferViews[acc.bufferView]
    pos = np.frombuffer(blob, "<f4", acc.count * 3, view.byteOffset).reshape(-1, 3)
    enu = gltf_to_enu(pos)
    transformer = vertical_transformer()
    anchor = anchor_from_aoi(AOI, transformer)
    # the single L3 box: compare its top against the expected roof corner
    ix, iy = glb.stem.split("_")
    row = gdf[[t[1] == f"nztm-q/3/{ix}/{iy}" for t in gdf["tile_ids"]]]
    assert len(row) == 1
    minx, miny, _, _ = row.geometry.iloc[0].bounds
    corner_top = nztm_to_enu([minx, miny, BASE_H + row["height_m"].iloc[0]], anchor, transformer)
    corner_bot = nztm_to_enu([minx, miny, BASE_H], anchor, transformer)
    d_top = np.linalg.norm(enu - corner_top, axis=1).min()
    d_bot = np.linalg.norm(enu - corner_bot, axis=1).min()
    assert d_top < 1e-3 and d_bot < 1e-3  # float32 is sub-mm at these ranges
    assert enu[:, 2].min() > 0  # base H = 5 m is above the anchor (H = 0)


@pytest.mark.node
@pytest.mark.skipif(validator_main() is None, reason="run `pixi run node-install`")
def test_validator_zero_errors(product: Path) -> None:
    report = run_validator(product / "tileset.json")
    assert report["numErrors"] == 0, json.dumps(report, indent=1)
    assert report["numWarnings"] == 0, json.dumps(report, indent=1)


def test_refuses_to_touch_a_real_product(tmp_path: Path) -> None:
    """The skeleton never writes next to a real product or repoints its latest.json."""
    from three_dgeo_tiles.synthetic import SkeletonError

    aoi_dir = tmp_path / "kaiapoi-poc"
    (aoi_dir / "42ee3c4e94b4b7e2").mkdir(parents=True)
    (aoi_dir / "42ee3c4e94b4b7e2" / "manifest.json").write_text('{"kind": "product"}')
    latest = '{"product": "42ee3c4e94b4b7e2"}'
    (aoi_dir / "latest.json").write_text(latest)
    with pytest.raises(SkeletonError, match="real product"):
        build_skeleton(AOI, tmp_path)
    assert (aoi_dir / "latest.json").read_text() == latest
    assert sorted(p.name for p in aoi_dir.iterdir()) == ["42ee3c4e94b4b7e2", "latest.json"]
