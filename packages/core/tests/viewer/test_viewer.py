# SPDX-License-Identifier: AGPL-3.0-or-later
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
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import pytest
from PIL import Image
from pyproj import Transformer

from three_dgeo_tiles.crs import horizontal_crs, vertical_transformer

REPO = Path(__file__).resolve().parents[4]
ViewerPage = Any  # conftest.ViewerPage (conftest modules are not importable)

N_PICKS = 5
#: Depth-picked roof height vs. expected (m). Depth buffer precision at 150 m is cm-level.
HEIGHT_TOL_M = 0.5


def _layers(product: Path) -> list[str]:
    root = json.loads((product / "tileset.json").read_text(encoding="utf-8"))
    return sorted(c["extras"]["layer"] for c in root["root"]["children"])


def _needs_layer(product: Path, layer: str) -> None:
    if layer not in _layers(product):
        pytest.skip(f"product has no {layer} layer")


def _roof_targets(product: Path) -> list[dict[str, Any]]:
    _needs_layer(product, "buildings")
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    gdf = gdf[gdf["feature_type"] == "building"].sort_values("feature_id")
    # LoD2.2 roofs slope: aim at the representative point, whose roof height is
    # recorded (M6); the skeleton's flat boxes only record the maximum.
    at_point = "roof_elev_at_point_m" in gdf.columns
    if at_point:
        gdf = gdf[gdf["roof_elev_at_point_m"].notna()]
    idx = np.linspace(0, len(gdf) - 1, N_PICKS).round().astype(int)
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(horizontal_crs(), "EPSG:4326", always_xy=True)
    out = []
    for _, row in gdf.iloc[idx].iterrows():
        c = row.geometry.representative_point() if at_point else row.geometry.centroid
        roof = row["roof_elev_at_point_m"] if at_point else row["roof_elev_max_m"]
        _, _, h = vt.transform(c.x, c.y, roof)
        lon, lat = to_geo.transform(c.x, c.y)
        out.append(
            {
                "feature_id": row["feature_id"],
                "lon": lon,
                "lat": lat,
                "h": h,
                "lod": row.get("lod"),
            }
        )
    return out


def test_loads_without_errors(viewer: ViewerPage, product: Path) -> None:
    assert viewer.wait_tiles(), "tiles did not finish loading"
    assert viewer.page.evaluate("window.__test.errors") == []
    assert viewer.console_errors == []
    info = viewer.page.evaluate(
        "({n: window.__test.tileset.root.children.length,"
        " layers: [...document.querySelectorAll('#layers input')].map(i => i.dataset.layer)})"
    )
    layers = _layers(product)
    assert info["n"] == len(layers)
    assert sorted(info["layers"]) == layers


def test_season_panel_is_disabled_without_seasonal_data(viewer: ViewerPage) -> None:
    """The fixture has no seasonal data: the Season panel shows, disabled, with how to
    build one (the owner on hub #32)."""
    assert viewer.wait_tiles(), "tiles did not finish loading"
    state = viewer.page.evaluate(
        "({hidden: document.getElementById('season').hidden,"
        " disabled: document.getElementById('seasonDay').disabled,"
        " hint: document.getElementById('seasonSite').textContent,"
        " season: window.__test.season})"
    )
    assert state["hidden"] is False and state["disabled"] is True
    assert "docs/seasons.md" in state["hint"] and state["season"] is None


def test_sun_time_is_fixed(viewer: ViewerPage) -> None:
    """Lit layers are shaded by a fixed sun, not the wall clock: 11:00 local solar
    time on the March equinox at the tileset's longitude, with the clock stopped."""
    got = viewer.page.evaluate(
        """() => { const t = window.__test, ts = t.tileset;
            const lon = Cesium.Math.toDegrees(
                Cesium.Cartographic.fromCartesian(ts.boundingSphere.center).longitude);
            return {sun: t.sunTime, lon,
                    clock: Cesium.JulianDate.toDate(t.viewer.clock.currentTime).toISOString(),
                    animate: t.viewer.clock.shouldAnimate}; }"""
    )
    sun = datetime.fromisoformat(got["sun"].replace("Z", "+00:00"))
    clock = datetime.fromisoformat(got["clock"].replace("Z", "+00:00"))
    # The clock holds the sun time as a Julian date, which can round it by 1 ms.
    assert abs((clock - sun).total_seconds()) < 0.01
    assert got["animate"] is False
    want = datetime(2026, 3, 20, 11, tzinfo=UTC) - timedelta(hours=got["lon"] / 15)
    assert abs((sun - want).total_seconds()) < 1


#: Terrain pick at the anchor vs. the expected ellipsoidal height (m).
TERRAIN_HEIGHT_TOL_M = 0.3


@contextmanager
def _hidden(viewer: ViewerPage, product: Path, layers: tuple[str, ...]) -> Iterator[None]:
    """Hide ``layers`` the product has while picking; the page is shared by the
    module's tests, so they are shown again afterwards. Trees can stand on the
    anchor or overhang a roof (Northland rural's bush, #52)."""
    present = [la for la in layers if la in _layers(product)]
    for la in present:
        viewer.page.click(f"#layers input[data-layer='{la}']")
    try:
        yield
    finally:
        for la in present:
            viewer.page.click(f"#layers input[data-layer='{la}']")


def test_terrain_height_at_anchor(viewer: ViewerPage, product: Path) -> None:
    """Plan §7 M5: the terrain's ellipsoidal height at the anchor is the geoid
    separation (about 12 m) plus the DEM height, as picked in CesiumJS."""
    _needs_layer(product, "terrain")
    check = json.loads((product / "layers/terrain/terrain_qa.json").read_text())["anchor_check"]
    anchor = json.loads((product / "manifest.json").read_text())["anchor"]
    expected = check["geoid_N_m"] + check["dem_H_m"]
    # The anchor's separation from an independent PROJ lookup (about 12 m at Kaiapoi,
    # 34 m in Auckland), not a fixed range.
    from three_dgeo_tiles.crs import vertical_transformer

    x, y = anchor["projected"]
    assert abs(vertical_transformer().transform(x, y, 0.0)[2] - check["geoid_N_m"]) < 0.01
    lon, lat = anchor["lon"], anchor["lat"]
    # A building (M6) or a tree may stand on the anchor.
    with _hidden(viewer, product, ("buildings", "vegetation")):
        viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 120, -70)",
            [lon, lat, expected],
        )
        assert viewer.wait_tiles()
        r = viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.pick(lon, lat, h)", [lon, lat, expected]
        )
    grid = json.loads((product / "manifest.json").read_text())["grid"]["id"]
    assert r["properties"]["feature_id"].startswith(f"terrain:{grid}/"), r
    assert r["properties"]["feature_type"] == "terrain"
    assert r["pickedHeight"] is not None
    assert abs(r["pickedHeight"] - expected) < TERRAIN_HEIGHT_TOL_M, (r, check)


#: Oblique views from inside the AOI: (heading deg, height above terrain m, pitch deg).
CRACK_VIEWS = [(0, 60, -20), (120, 150, -25), (240, 40, -15), (300, 300, -30)]
#: Share of magenta (background) pixels allowed in the lower part of the frame.
CRACK_MAX_SHARE = 1e-4


def test_no_cracks_at_oblique_views(
    viewer: ViewerPage, product: Path, screenshot_dir: Path
) -> None:
    """Hide the globe and paint the background magenta: any magenta below the horizon
    (the lower 35% of the frame looks at terrain inside the AOI) is a crack."""
    _needs_layer(product, "terrain")
    anchor = json.loads((product / "manifest.json").read_text())["anchor"]
    check = json.loads((product / "layers/terrain/terrain_qa.json").read_text())["anchor_check"]
    # Heights are above the ground at the anchor; the anchor itself is at H = 0, which
    # is underground wherever the land is not near sea level (e.g. Auckland).
    ground = check["geoid_N_m"] + check["dem_H_m"]
    viewer.page.evaluate(
        """() => { const s = window.__test.viewer.scene;
            window.__test._saved = [s.globe.show, s.backgroundColor, s.skyBox.show,
                                    s.skyAtmosphere.show];
            s.globe.show = false; s.backgroundColor = Cesium.Color.MAGENTA;
            s.skyBox.show = false; s.skyAtmosphere.show = false; }"""
    )
    shares = {}
    try:
        for heading, height, pitch in CRACK_VIEWS:
            vp = {
                "id": f"crack-{heading}",
                "lon": anchor["lon"],
                "lat": anchor["lat"],
                "height": ground + height,
                "heading": heading,
                "pitch": pitch,
            }
            viewer.page.evaluate("(vp) => window.__test.setView(vp)", vp)
            assert viewer.wait_tiles(), vp["id"]
            viewer.page.wait_for_timeout(300)
            png = viewer.page.screenshot(path=str(screenshot_dir / f"{vp['id']}.png"))
            rgb = np.asarray(Image.open(io.BytesIO(png)).convert("RGB")).astype(int)
            low = rgb[int(rgb.shape[0] * 0.65) :, 300:]  # skip the side panel
            magenta = (low[..., 0] > 200) & (low[..., 1] < 70) & (low[..., 2] > 200)
            shares[vp["id"]] = float(magenta.mean())
    finally:
        viewer.page.evaluate(
            """() => { const s = window.__test.viewer.scene, v = window.__test._saved;
                [s.globe.show, s.backgroundColor, s.skyBox.show, s.skyAtmosphere.show] = v; }"""
        )
    assert all(v <= CRACK_MAX_SHARE for v in shares.values()), shares
    assert viewer.console_errors == []


def test_pick_by_projection(viewer: ViewerPage, product: Path) -> None:
    # Straight down: from an oblique camera a taller neighbour can hide a small
    # building's roof point (Zurich: a 28 m² courtyard building, #48).
    results = []
    with _hidden(viewer, product, ("vegetation",)):  # crowns can overhang a roof
        for t in _roof_targets(product):
            viewer.page.evaluate(
                "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 150, -89)",
                [t["lon"], t["lat"], t["h"]],
            )
            assert viewer.wait_tiles()
            r = viewer.page.evaluate(
                "([lon, lat, h]) => window.__test.pick(lon, lat, h)",
                [t["lon"], t["lat"], t["h"]],
            )
            results.append((t, r))
    for t, r in results:
        assert r.get("properties"), f"nothing picked for {t['feature_id']}: {r}"
        assert r["properties"]["feature_id"] == t["feature_id"]
        assert r["properties"]["feature_type"] == "building"
        if r["pickedHeight"] is not None:
            assert abs(r["pickedHeight"] - t["h"]) < HEIGHT_TOL_M, (t, r)
    if (product / "layers" / "buildings" / "buildings_qa.json").exists():
        # A reconstructed product (M6 exit): the picked LOD is the companion's, and
        # most picks are roofer LoD2.2.
        for t, r in results:
            assert r["properties"].get("lod") == t["lod"], (t, r["properties"])
            assert r["properties"].get("name") != "nan", r["properties"]
        # Most buildings are LoD2.2, from roofer or an official 3D source, over the
        # product rather than the five picks: Northland rural (74%) drew three LoD1 sheds in
        # its five (#52). Each pick above already matched its companion LOD.
        gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
        b = gdf[gdf["feature_type"] == "building"]
        lod22 = (b["lod"] == "LoD2.2") & b["height_source"].isin(["lidar_roofer", "official"])
        assert lod22.mean() > 0.5, b["lod"].value_counts().to_dict()
    assert viewer.console_errors == []


def _is_blank(png: bytes) -> bool:
    arr = np.asarray(Image.open(io.BytesIO(png)).convert("L"), dtype=float)
    return float(arr.std()) < 2.0


#: Offsets from the AOI mark (the POC values: Kaiapoi at 172.65259, -43.38257).
KAIAPOI_ANCHOR = {"lon": 172.65259, "lat": -43.38257}
CONTEXT_VIEWS = [
    {"id": "context-globe", "dlon": -0.0026, "dlat": -0.5174, "height": 2_500_000, "pitch": -90},
    {"id": "context-region", "dlon": -0.0026, "dlat": -0.1174, "height": 45_000, "pitch": -60},
]


def _viewpoints(product: Path) -> dict[str, Any]:
    """The viewer's choice: viewpoints/<aoi_id>.json if present, else the POC's."""
    manifest = json.loads((product / "manifest.json").read_text(encoding="utf-8"))
    per_aoi = REPO / "viewer" / "viewpoints" / f"{manifest.get('aoi_id')}.json"
    path = per_aoi if per_aoi.is_file() else REPO / "viewer" / "viewpoints.json"
    return dict(json.loads(path.read_text(encoding="utf-8")))


def test_screenshots(viewer: ViewerPage, product: Path, screenshot_dir: Path) -> None:
    doc = _viewpoints(product)
    taken = []
    for vp in doc["viewpoints"]:
        viewer.page.evaluate("(vp) => window.__test.setView(vp)", vp)
        assert viewer.wait_tiles(), vp["id"]
        viewer.page.wait_for_timeout(500)
        png = viewer.page.screenshot(path=str(screenshot_dir / f"{vp['id']}.png"))
        assert not _is_blank(png), vp["id"]
        # Something must be drawn at every viewpoint: a content-less layer root that
        # stops refining draws nothing yet still reports "all tiles loaded" (M5).
        selected = viewer.page.evaluate("window.__test.tileset.statistics.selected")
        assert selected > 0, f"{vp['id']}: no tiles selected"
        taken.append(vp["id"])
    # Context views: the boxes are too small to see, so mark the AOI (its overview
    # target; Kaiapoi's anchor for the POC viewpoints).
    t = doc["viewpoints"][0]["target"] if doc.get("aoi_id") else KAIAPOI_ANCHOR
    label = doc.get("aoi_id") or "Kaiapoi AOI"
    viewer.page.evaluate(
        """([lon, lat, label]) => { window.__test.viewer.entities.add({
            position: Cesium.Cartesian3.fromDegrees(lon, lat, 20),
            point: {pixelSize: 10, color: Cesium.Color.RED,
                    outlineColor: Cesium.Color.WHITE, outlineWidth: 2},
            label: {text: label, font: '16px sans-serif', pixelOffset:
                    new Cesium.Cartesian2(0, -22), fillColor: Cesium.Color.WHITE,
                    outlineColor: Cesium.Color.BLACK, outlineWidth: 3,
                    style: Cesium.LabelStyle.FILL_AND_OUTLINE}}); }""",
        [t["lon"], t["lat"], label],
    )
    for vp in CONTEXT_VIEWS:
        at = {"lon": t["lon"] + vp["dlon"], "lat": t["lat"] + vp["dlat"]}
        viewer.page.evaluate("(vp) => window.__test.setView(vp)", {**vp, **at, "heading": 0})
        assert viewer.wait_tiles(), vp["id"]
        viewer.page.wait_for_timeout(1500)  # base imagery
        png = viewer.page.screenshot(path=str(screenshot_dir / f"{vp['id']}.png"))
        assert not _is_blank(png), vp["id"]
        taken.append(vp["id"])
    assert len(taken) == len(doc["viewpoints"]) + len(CONTEXT_VIEWS)
    assert viewer.console_errors == []


N_ROAD_PICKS = 3


def _surface_targets(product: Path, layer: str) -> list[dict[str, Any]]:
    """Plan §5.9: 3 named roads, or the largest water surface, from the companion."""
    _needs_layer(product, layer)
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    gdf = gdf[gdf["feature_id"].str.startswith("road:" if layer == "transport" else "water:")]
    gdf = gdf[gdf["surface_elev_at_point_m"].notna()].sort_values("feature_id")
    if layer == "transport":
        gdf = gdf[gdf["name"].notna() & (gdf["area_m2"] > 200)]
        gdf = gdf.iloc[np.linspace(0, len(gdf) - 1, N_ROAD_PICKS).round().astype(int)]
    else:
        gdf = gdf.sort_values("area_m2", ascending=False).iloc[:1]
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(horizontal_crs(), "EPSG:4326", always_xy=True)
    out = []
    for _, row in gdf.iterrows():
        c = row.geometry.representative_point()
        _, _, h = vt.transform(c.x, c.y, row["surface_elev_at_point_m"])
        lon, lat = to_geo.transform(c.x, c.y)
        out.append(
            {"feature_id": row["feature_id"], "name": row["name"], "lon": lon, "lat": lat, "h": h}
        )
    return out


@pytest.mark.parametrize("layer", ["transport", "water"])
def test_pick_roads_and_water(viewer: ViewerPage, product: Path, layer: str) -> None:
    """M7 exit: roads (with their names) and water are visible and pickable."""
    targets = _surface_targets(product, layer)
    assert targets
    for t in targets:
        # Straight down from 120 m, so no building or bank hides the surface.
        viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 120, -89)",
            [t["lon"], t["lat"], t["h"]],
        )
        assert viewer.wait_tiles()
        r = viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.pick(lon, lat, h)", [t["lon"], t["lat"], t["h"]]
        )
        props = r.get("properties") or {}
        assert props.get("feature_id") == t["feature_id"], (t, r)
        if layer == "transport":
            assert props.get("name") == t["name"], (t, props)
            if r["pickedHeight"] is not None:
                assert abs(r["pickedHeight"] - t["h"]) < HEIGHT_TOL_M, (t, r)
    assert viewer.console_errors == []


@pytest.mark.parametrize("layer", ["buildings"])
def test_layer_toggle_hides_features(viewer: ViewerPage, product: Path, layer: str) -> None:
    t = _roof_targets(product)[0]
    with _hidden(viewer, product, ("vegetation",)):  # crowns can overhang a roof
        viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 150, -89)",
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
    # Hidden buildings: the pick goes through to the terrain (or nothing).
    assert (hidden["properties"] or {}).get("feature_type") != "building", hidden
    assert shown["properties"]["feature_id"] == t["feature_id"]


N_BASE_CLOSEUPS = 4


def test_building_base_closeups(viewer: ViewerPage, product: Path, screenshot_dir: Path) -> None:
    """M6 exit: buildings sit on the terrain. Screenshots of the buildings on the
    steepest sites (where the wall base was lowered furthest to meet the terrain), seen
    from low, oblique angles; reviewed by eye, with the base-gap QA metric alongside."""
    _needs_layer(product, "buildings")
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    if "base_elev_m" not in gdf.columns:
        pytest.skip("product has no reconstructed buildings (base_elev_m)")
    # Buildings only: trees and canopy patches also have a base below the ground (M8).
    gdf = gdf[gdf["feature_type"] == "building"]
    gdf = gdf.assign(drop=gdf["ground_elev_m"] - gdf["base_elev_m"])
    gdf = gdf.sort_values(["drop", "feature_id"], ascending=[False, True]).head(N_BASE_CLOSEUPS)
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(horizontal_crs(), "EPSG:4326", always_xy=True)
    for k, (_, row) in enumerate(gdf.iterrows()):
        c = row.geometry.representative_point()
        _, _, h = vt.transform(c.x, c.y, row["base_elev_m"])
        lon, lat = to_geo.transform(c.x, c.y)
        size = max(20.0, 2.5 * float(np.sqrt(row.geometry.area)))
        for heading in (0, 180):
            viewer.page.evaluate(
                """([lon, lat, h, range, heading]) => {
                    const t = Cesium.Cartesian3.fromDegrees(lon, lat, h);
                    const cam = window.__test.viewer.camera;
                    cam.lookAt(t, new Cesium.HeadingPitchRange(
                        Cesium.Math.toRadians(heading), Cesium.Math.toRadians(-12), range));
                    cam.lookAtTransform(Cesium.Matrix4.IDENTITY);
                    window.__test.tilesLoaded = false;
                }""",
                [lon, lat, h, size, heading],
            )
            assert viewer.wait_tiles()
            viewer.page.wait_for_timeout(300)
            png = viewer.page.screenshot(path=str(screenshot_dir / f"base-{k}-{heading}.png"))
            assert not _is_blank(png)
    assert viewer.console_errors == []


N_STREET_VIEWS = 4
STREET_CLASSES = ("primary", "secondary", "tertiary", "residential")


def test_street_level_closeups(viewer: ViewerPage, product: Path, screenshot_dir: Path) -> None:
    """M7 exit: no z-fighting between roads (or water) and the L3 terrain. Low views
    (camera about 5 m up) along the largest named roads and over the largest water
    surface; reviewed by eye, with the clearance QA metric alongside."""
    _needs_layer(product, "transport")
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    roads = gdf[
        gdf["feature_id"].str.startswith("road:")
        & gdf["name"].notna()
        & gdf["surface_elev_at_point_m"].notna()
    ]
    roads = roads.sort_values(["area_m2", "feature_id"], ascending=[False, True])
    # The largest named road of each town class (the motorway would fill every slot).
    picks = []
    for cls in STREET_CLASSES:
        of_class = roads[roads["class"] == cls]
        if len(of_class):
            picks.append(("street", of_class.iloc[0]))
    for _, r in roads.iterrows():
        if len(picks) >= N_STREET_VIEWS:
            break
        if not any(r["feature_id"] == p["feature_id"] for _, p in picks):
            picks.append(("street", r))
    water = gdf[gdf["feature_id"].str.startswith("water:")].sort_values("area_m2", ascending=False)
    picks += [("water", r) for _, r in water.head(1).iterrows()]
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(horizontal_crs(), "EPSG:4326", always_xy=True)
    for k, (kind, row) in enumerate(picks):
        c = row.geometry.representative_point()
        _, _, h = vt.transform(c.x, c.y, row["surface_elev_at_point_m"])
        lon, lat = to_geo.transform(c.x, c.y)
        for heading in (0, 90):
            viewer.page.evaluate(
                """([lon, lat, h, heading]) => {
                    const t = Cesium.Cartesian3.fromDegrees(lon, lat, h);
                    const cam = window.__test.viewer.camera;
                    cam.lookAt(t, new Cesium.HeadingPitchRange(
                        Cesium.Math.toRadians(heading), Cesium.Math.toRadians(-10), 30));
                    cam.lookAtTransform(Cesium.Matrix4.IDENTITY);
                    window.__test.tilesLoaded = false;
                }""",
                [lon, lat, h, heading],
            )
            assert viewer.wait_tiles()
            viewer.page.wait_for_timeout(300)
            png = viewer.page.screenshot(path=str(screenshot_dir / f"{kind}-{k}-{heading}.png"))
            assert not _is_blank(png)
    assert viewer.console_errors == []


N_BRIDGE_VIEWS = 3


def test_bridge_closeups(viewer: ViewerPage, product: Path, screenshot_dir: Path) -> None:
    """M10 bridges (ADR 0020): side views of the highest decks, from both sides and
    slightly below deck level, so the deck top, skirt and the road joining each end
    are visible. Reviewed by eye with the transport QA ``bridges`` block."""
    _needs_layer(product, "transport")
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    if "deck_parts" not in gdf.columns:
        pytest.skip("product has no bridge decks (deck_parts)")
    parts = [
        {**p, "feature_id": fid}
        for fid, raw in zip(gdf["feature_id"], gdf["deck_parts"], strict=True)
        if isinstance(raw, str)
        for p in json.loads(raw)
        if p["length_m"] >= 15
    ]
    if not parts:
        pytest.skip("no deck of 15 m or more")
    parts.sort(key=lambda p: (-p["height_max_m"], p["feature_id"]))
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(horizontal_crs(), "EPSG:4326", always_xy=True)
    for k, p in enumerate(parts[:N_BRIDGE_VIEWS]):
        x, y, z = p["mid"]
        _, _, h = vt.transform(x, y, z)
        lon, lat = to_geo.transform(x, y)
        rng = max(40.0, 1.2 * p["length_m"])
        for side in (90, 270):
            viewer.page.evaluate(
                """([lon, lat, h, range, heading]) => {
                    const t = Cesium.Cartesian3.fromDegrees(lon, lat, h);
                    const cam = window.__test.viewer.camera;
                    cam.lookAt(t, new Cesium.HeadingPitchRange(
                        Cesium.Math.toRadians(heading), Cesium.Math.toRadians(-8), range));
                    cam.lookAtTransform(Cesium.Matrix4.IDENTITY);
                    window.__test.tilesLoaded = false;
                }""",
                [lon, lat, h, rng, (p["bearing_deg"] + side) % 360],
            )
            assert viewer.wait_tiles()
            viewer.page.wait_for_timeout(300)
            png = viewer.page.screenshot(path=str(screenshot_dir / f"bridge-{k}-{side}.png"))
            assert not _is_blank(png)
    assert viewer.console_errors == []


N_TREE_PICKS = 3


def _tree_targets(
    product: Path, n: int, min_height: float = 8.0, edge_margin_m: float = 0.0
) -> list[dict[str, Any]]:
    """``n`` trees of at least ``min_height`` spread over the feature IDs. With
    ``edge_margin_m``, only trees that far inside the extent of all features (the AOI,
    as clipped) or a quarter of its smaller side if less, so that a close-up does not
    look past the edge of the product."""
    _needs_layer(product, "vegetation")
    gdf = gpd.read_parquet(product / "metadata" / "features.parquet")
    trees = gdf[(gdf["feature_type"] == "tree") & (gdf["height_m"] >= min_height)]
    if edge_margin_m > 0:
        x0, y0, x1, y1 = gdf.total_bounds
        m = min(edge_margin_m, (x1 - x0) / 4, (y1 - y0) / 4)
        trees = trees.cx[x0 + m : x1 - m, y0 + m : y1 - m]
    trees = trees.sort_values("feature_id")
    trees = trees.iloc[np.linspace(0, len(trees) - 1, n).round().astype(int)]
    vt = vertical_transformer()
    to_geo = Transformer.from_crs(horizontal_crs(), "EPSG:4326", always_xy=True)
    out = []
    for _, row in trees.iterrows():
        p = row.geometry
        _, _, top = vt.transform(p.x, p.y, row["top_elev_m"])
        _, _, ground = vt.transform(p.x, p.y, row["ground_elev_m"])
        lon, lat = to_geo.transform(p.x, p.y)
        out.append(
            {
                "feature_id": row["feature_id"],
                "lon": lon,
                "lat": lat,
                "h": top,
                "ground": ground,
                "height": float(row["height_m"]),
                "radius": float(row["crown_radius_m"]),
            }
        )
    return out


def test_pick_trees(viewer: ViewerPage, product: Path) -> None:
    """M8 exit: trees are pickable (per-instance _FEATURE_ID_0)."""
    for t in _tree_targets(product, N_TREE_PICKS):
        viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.lookAt(lon, lat, h, 80, -89)",
            [t["lon"], t["lat"], t["h"]],
        )
        assert viewer.wait_tiles()
        # Aim just below the crown top, inside the crown seen from above.
        h = t["h"] - 0.5
        r = viewer.page.evaluate(
            "([lon, lat, h]) => window.__test.pick(lon, lat, h)", [t["lon"], t["lat"], h]
        )
        props = r.get("properties") or {}
        assert props.get("feature_id") == t["feature_id"], (t, r)
        assert props.get("feature_type") == "tree"
    assert viewer.console_errors == []


CLOSEUP_HEADINGS = (20, 65, 110, 155, 200, 245, 290, 335)
CLOSEUP_MIN_CLEARANCE_M = 2.0
#: Close-up trees stay this far inside the product, so the view stays on the model.
CLOSEUP_EDGE_MARGIN_M = 150.0


def _camera_clearance(viewer: ViewerPage) -> float:
    """Height of the camera above the loaded surface (terrain and models) directly
    below it; -inf when there is no product surface there (outside the AOI, where the
    view would look past the edge of the terrain)."""
    clearance = viewer.page.evaluate(
        """() => {
            const v = window.__test.viewer;
            const c = Cesium.Cartographic.fromCartesian(v.camera.positionWC);
            const below = new Cesium.Cartographic(c.longitude, c.latitude);
            const h = v.scene.sampleHeightSupported ? v.scene.sampleHeight(below) : undefined;
            return h === undefined ? null : c.height - h;
        }"""
    )
    return float("-inf") if clearance is None else float(clearance)


def test_tree_closeups(viewer: ViewerPage, product: Path, screenshot_dir: Path) -> None:
    """M8 exit: trees at plausible positions and heights. Low oblique views of trees
    of different heights, reviewed by eye against the ortho and the buildings."""
    targets = _tree_targets(product, 4, min_height=5.0, edge_margin_m=CLOSEUP_EDGE_MARGIN_M)
    for k, t in enumerate(targets):
        mid = (t["ground"] + t["h"]) / 2
        rng = max(25.0, 3.0 * t["height"])

        # On a slope a low oblique camera can end up inside the hillside, and near the
        # AOI edge outside the terrain; either way it sees through the ground. Pan right
        # (heading +45 degrees) until the camera is clear of the product surface under
        # it, or else use the heading with the most clearance.
        def aim(heading: float) -> None:
            viewer.page.evaluate(
                """([lon, lat, h, range, heading]) => {
                    const tgt = Cesium.Cartesian3.fromDegrees(lon, lat, h);
                    const cam = window.__test.viewer.camera;
                    cam.lookAt(tgt, new Cesium.HeadingPitchRange(
                        Cesium.Math.toRadians(heading), Cesium.Math.toRadians(-12), range));
                    cam.lookAtTransform(Cesium.Matrix4.IDENTITY);
                    window.__test.tilesLoaded = false;
                }""",
                [t["lon"], t["lat"], mid, rng, heading],  # noqa: B023
            )
            assert viewer.wait_tiles()

        best = (float("-inf"), CLOSEUP_HEADINGS[0])
        for heading in CLOSEUP_HEADINGS:
            aim(heading)
            clearance = _camera_clearance(viewer)
            if clearance >= CLOSEUP_MIN_CLEARANCE_M:
                break
            best = max(best, (clearance, heading))
        else:
            aim(best[1])
        viewer.page.wait_for_timeout(300)
        png = viewer.page.screenshot(path=str(screenshot_dir / f"tree-{k}.png"))
        assert not _is_blank(png)
    assert viewer.console_errors == []
