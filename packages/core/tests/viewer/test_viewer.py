"""Headless CesiumJS checks of the walking-skeleton product (plan §5.9, §7 M2 exit).

- the product loads with no console errors and every visible tile loads;
- pick-by-projection: for sampled buildings from the companion layer, project the
  roof centre (lon, lat, ellipsoidal h) to window coordinates, ``scene.pick`` there
  and compare ``feature_id``; the depth-picked height must match the roof height;
- screenshots from every viewpoint in ``viewer/viewpoints.json``, plus two context
  views (globe and region) with a marker at the AOI.
"""

from __future__ import annotations

import io
import json
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pytest
from PIL import Image
from pyproj import Transformer

from three_dgeo_tiles.crs import NZTM, vertical_transformer

REPO = Path(__file__).resolve().parents[4]
ViewerPage = Any  # conftest.ViewerPage (conftest modules are not importable)

N_PICKS = 5
#: Depth-picked roof height vs. expected (m). Depth buffer precision at 150 m is cm-level.
HEIGHT_TOL_M = 0.5


def _roof_targets(product: Path) -> list[dict[str, Any]]:
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    gdf = gdf[gdf["feature_type"] == "building"].sort_values("feature_id")
    idx = np.linspace(0, len(gdf) - 1, N_PICKS).round().astype(int)
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(NZTM, "EPSG:4326", always_xy=True)
    out = []
    for _, row in gdf.iloc[idx].iterrows():
        c = row.geometry.centroid
        _, _, h = vt.transform(c.x, c.y, row["roof_elev_max_m"])
        lon, lat = to_geo.transform(c.x, c.y)
        out.append({"feature_id": row["feature_id"], "lon": lon, "lat": lat, "h": h})
    return out


def test_loads_without_errors(viewer: ViewerPage) -> None:
    assert viewer.wait_tiles(), "tiles did not finish loading"
    assert viewer.page.evaluate("window.__test.errors") == []
    assert viewer.console_errors == []
    info = viewer.page.evaluate(
        "({n: window.__test.tileset.root.children.length,"
        " layers: [...document.querySelectorAll('#layers input')].map(i => i.dataset.layer)})"
    )
    assert info == {"n": 1, "layers": ["buildings"]}


def test_pick_by_projection(viewer: ViewerPage, product: Path) -> None:
    results = []
    for t in _roof_targets(product):
        viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 150, -60)",
            [t["lon"], t["lat"], t["h"]],
        )
        assert viewer.wait_tiles()
        r = viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.pick(lon, lat, h)", [t["lon"], t["lat"], t["h"]]
        )
        results.append((t, r))
    for t, r in results:
        assert r.get("properties"), f"nothing picked for {t['feature_id']}: {r}"
        assert r["properties"]["feature_id"] == t["feature_id"]
        assert r["properties"]["feature_type"] == "building"
        if r["pickedHeight"] is not None:
            assert abs(r["pickedHeight"] - t["h"]) < HEIGHT_TOL_M, (t, r)
    assert viewer.console_errors == []


def _is_blank(png: bytes) -> bool:
    arr = np.asarray(Image.open(io.BytesIO(png)).convert("L"), dtype=float)
    return float(arr.std()) < 2.0


CONTEXT_VIEWS = [
    {"id": "context-globe", "lon": 172.65, "lat": -43.9, "height": 2_500_000, "pitch": -90},
    {"id": "context-region", "lon": 172.65, "lat": -43.50, "height": 45_000, "pitch": -60},
]


def test_screenshots(viewer: ViewerPage, screenshot_dir: Path) -> None:
    doc = json.loads((REPO / "viewer" / "viewpoints.json").read_text(encoding="utf-8"))
    taken = []
    for vp in doc["viewpoints"]:
        viewer.page.evaluate("(vp) => window.__test.setView(vp)", vp)
        assert viewer.wait_tiles(), vp["id"]
        viewer.page.wait_for_timeout(500)
        png = viewer.page.screenshot(path=str(screenshot_dir / f"{vp['id']}.png"))
        assert not _is_blank(png), vp["id"]
        taken.append(vp["id"])
    # Context views: the boxes are too small to see, so mark the AOI anchor.
    viewer.page.evaluate(
        """() => window.__test.viewer.entities.add({
            position: Cesium.Cartesian3.fromDegrees(172.65259, -43.38257, 20),
            point: {pixelSize: 10, color: Cesium.Color.RED,
                    outlineColor: Cesium.Color.WHITE, outlineWidth: 2},
            label: {text: 'Kaiapoi AOI', font: '16px sans-serif', pixelOffset:
                    new Cesium.Cartesian2(0, -22), fillColor: Cesium.Color.WHITE,
                    outlineColor: Cesium.Color.BLACK, outlineWidth: 3,
                    style: Cesium.LabelStyle.FILL_AND_OUTLINE}})"""
    )
    for vp in CONTEXT_VIEWS:
        viewer.page.evaluate("(vp) => window.__test.setView(vp)", {**vp, "heading": 0})
        assert viewer.wait_tiles(), vp["id"]
        viewer.page.wait_for_timeout(1500)  # base imagery
        png = viewer.page.screenshot(path=str(screenshot_dir / f"{vp['id']}.png"))
        assert not _is_blank(png), vp["id"]
        taken.append(vp["id"])
    assert len(taken) == len(doc["viewpoints"]) + len(CONTEXT_VIEWS)
    assert viewer.console_errors == []


@pytest.mark.parametrize("layer", ["buildings"])
def test_layer_toggle_hides_features(viewer: ViewerPage, product: Path, layer: str) -> None:
    t = _roof_targets(product)[0]
    viewer.page.evaluate(
        "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 150, -60)",
        [t["lon"], t["lat"], t["h"]],
    )
    assert viewer.wait_tiles()
    viewer.page.click(f"#layers input[data-layer='{layer}']")
    hidden = viewer.page.evaluate(
        "([lon, lat, h]) => window.__test.pick(lon, lat, h)", [t["lon"], t["lat"], t["h"]]
    )
    viewer.page.click(f"#layers input[data-layer='{layer}']")
    shown = viewer.page.evaluate(
        "([lon, lat, h]) => window.__test.pick(lon, lat, h)", [t["lon"], t["lat"], t["h"]]
    )
    assert hidden["properties"] is None
    assert shown["properties"]["feature_id"] == t["feature_id"]
