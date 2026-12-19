# SPDX-License-Identifier: AGPL-3.0-or-later
"""Style calibration (ADR 0027): colour maths, palette fitting, sampling, profile."""

from __future__ import annotations

import json
from pathlib import Path

import geopandas as gpd
import numpy as np
import pytest
import rasterio
from rasterio.transform import from_origin
from shapely.geometry import LineString, Point, box

from three_dgeo_tiles.style import load_style, validate_style
from three_dgeo_tiles.stylecal import (
    Rasters,
    calibrate,
    collect,
    fit_palette,
    hex_to_rgb,
    lock_sources,
    nearest_delta_e,
    rgb_to_hex,
    rgb_to_lab,
    split_of,
    sunlit_median,
)
from three_dgeo_tiles.stylecal.sheet import contact_sheet

REPO = Path(__file__).resolve().parents[4]
CRS = "EPSG:2193"


def test_lab_reference_values() -> None:
    lab = rgb_to_lab([[255, 255, 255], [0, 0, 0], [255, 0, 0]])
    assert np.allclose(lab[0], [100, 0, 0], atol=0.1)
    assert np.allclose(lab[1], [0, 0, 0], atol=0.1)
    assert np.allclose(lab[2], [53.2, 80.1, 67.2], atol=0.5)
    assert rgb_to_hex(hex_to_rgb("#a1b2c3")) == "#a1b2c3"


def test_split_is_stable_and_balanced() -> None:
    ids = [f"bldg:x:{i}" for i in range(2000)]
    first = [split_of(i) for i in ids]
    assert first == [split_of(i) for i in ids]
    assert 0.45 < first.count("cal") / len(ids) < 0.55


def test_fit_palette_recovers_clusters_deterministically() -> None:
    rng = np.random.default_rng(0)
    centres = np.array([[200, 60, 50], [70, 70, 75], [150, 150, 140]], float)
    sizes = [300, 500, 200]
    samples = np.concatenate(
        [c + rng.normal(0, 3, (n, 3)) for c, n in zip(centres, sizes, strict=True)]
    )
    pal = fit_palette(samples, 3)
    assert pal == fit_palette(samples, 3)
    assert [p["weight"] for p in pal] == [0.5, 0.3, 0.2]
    got = np.stack([hex_to_rgb(p["colour"]) for p in pal])
    for c in centres:
        assert np.linalg.norm(got - c, axis=1).min() < 4
    assert nearest_delta_e(centres, [p["colour"] for p in pal]).max() < 2


def test_sunlit_median_drops_shadows() -> None:
    px = np.concatenate([np.full((75, 3), 180), np.full((25, 3), 20)]).astype(np.uint8)
    assert np.allclose(sunlit_median(px, 10), 180)
    assert sunlit_median(px[:5], 10) is None


@pytest.fixture
def scene(tmp_path: Path) -> dict[str, object]:
    """A 100 m square at 0.5 m: red roofs at the west, a grey road across the middle,
    green trees (raised in the DSM), and a blue pond (with one overhanging tree)."""
    res, n = 0.5, 200
    x0, y0 = 1_570_000.0, 5_190_100.0
    rgb = np.zeros((3, n, n), np.uint8)
    rgb[:] = np.array([110, 120, 90], np.uint8)[:, None, None]  # grass
    dsm = np.zeros((n // 2, n // 2), np.float32)

    def px(x: float, y: float) -> tuple[int, int]:
        return int((y0 - y) / res), int((x - x0) / res)

    def paint(geom: object, colour: tuple[int, int, int], height: float = 0.0) -> None:
        minx, miny, maxx, maxy = geom.bounds  # type: ignore[attr-defined]
        r0, c0 = px(minx, maxy)
        r1, c1 = px(maxx, miny)
        rgb[:, r0:r1, c0:c1] = np.array(colour, np.uint8)[:, None, None]
        if height:
            dsm[r0 // 2 : r1 // 2, c0 // 2 : c1 // 2] = height

    roofs = [box(x0 + 5, y0 - 15 - 20 * i, x0 + 20, y0 - 5 - 20 * i) for i in range(4)]
    for g in roofs:
        paint(g, (170, 60, 50))
    road = LineString([(x0 + 30, y0 - 50), (x0 + 95, y0 - 50)])
    paint(road.buffer(3.5, cap_style="flat"), (85, 85, 90))
    trees = [Point(x0 + 40 + 12 * i, y0 - 20) for i in range(4)]
    for t in trees:
        paint(t.buffer(3), (50, 90, 40), height=8.0)
    pond = box(x0 + 40, y0 - 95, x0 + 90, y0 - 70)
    paint(pond, (40, 70, 90))
    paint(Point(x0 + 85, y0 - 75).buffer(4), (50, 90, 40), height=10.0)  # overhang

    def write(path: Path, data: np.ndarray, r: float) -> None:
        with rasterio.open(
            path, "w", driver="GTiff", width=data.shape[-1], height=data.shape[-2],
            count=1 if data.ndim == 2 else data.shape[0], dtype=data.dtype, crs=CRS,
            transform=from_origin(x0, y0, r, r),
        ) as dst:  # fmt: skip
            dst.write(data if data.ndim == 3 else data[None])

    write(tmp_path / "ortho.tif", rgb, res)
    write(tmp_path / "dsm.tif", dsm, 1.0)
    write(tmp_path / "dem.tif", np.zeros_like(dsm), 1.0)
    frames = {
        "buildings": gpd.GeoDataFrame(
            {"feature_id": [f"bldg:t:{i}" for i in range(4)]}, geometry=roofs, crs=CRS),
        "roads": gpd.GeoDataFrame(
            {"feature_id": ["road:t:0"], "feature_type": ["road"], "class": ["residential"],
             "is_bridge": [False], "is_tunnel": [False]}, geometry=[road], crs=CRS),
        "trees": gpd.GeoDataFrame(
            {"feature_id": [f"tree:t:{i}" for i in range(4)], "feature_type": ["tree"] * 4,
             "height_m": [8.0] * 4, "crown_radius_m": [3.0] * 4}, geometry=trees, crs=CRS),
        "water": gpd.GeoDataFrame(
            {"feature_id": ["water:t:0"], "class": ["pond"]}, geometry=[pond], crs=CRS),
    }  # fmt: skip
    return {"dir": tmp_path, **frames}


def test_collect_and_calibrate(scene: dict[str, object], tmp_path: Path) -> None:
    d = scene["dir"]
    assert isinstance(d, Path)
    rasters = Rasters.open(d / "ortho.tif", d / "dsm.tif", d / "dem.tif")
    try:
        samples = collect(
            rasters,
            buildings=scene["buildings"],  # type: ignore[arg-type]
            roads=scene["roads"],  # type: ignore[arg-type]
            road_widths={"residential": 7.0},
            default_width=4.0,
            trees=scene["trees"],  # type: ignore[arg-type]
            water=scene["water"],  # type: ignore[arg-type]
        )
        by_layer = {s.layer: s.rgb for s in samples.items}
        assert np.allclose(by_layer["roof"], [170, 60, 50])
        assert np.allclose(by_layer["road"], [85, 85, 90])
        assert np.allclose(by_layer["tree"], [50, 90, 40])
        # The overhanging tree over the pond is excluded by the nDSM limit.
        assert np.allclose(by_layer["water"], [40, 70, 90])
        base = load_style()
        lock = {"entries": [
            {"source_id": "a.img", "role": "imagery", "licence": "CC-BY-4.0", "attribution": "A"},
            {"source_id": "b.geoid", "role": "geoid", "licence": "CC-BY-4.0", "attribution": "B"},
        ]}  # fmt: skip
        doc, rep = calibrate(
            base.doc, samples, profile_id="test-region", version="0.1.0", scope=["NZ"],
            description="test", sources=lock_sources(lock, ["imagery"]), roof_k=1, crown_k=1,
            min_class_features=1,
        )  # fmt: skip
        schema = json.loads((REPO / "styles/schema.json").read_text(encoding="utf-8"))
        validate_style(doc, schema)
        assert doc["provisional"] is True and doc["evidence"]["confidence"] == "low"
        assert [s["source_id"] for s in doc["evidence"]["sources"]] == ["a.img"]
        assert doc["water"]["colour"] == "#28465a"
        # Unobservable keys are the base profile's.
        assert doc["building"]["facade_palette"] == base.doc["building"]["facade_palette"]
        assert doc["tree"]["archetype_weights"] == base.doc["tree"]["archetype_weights"]
        assert rep["layers"]["water"]["all"]["calibrated"]["median_de"] == 0.0
        n = contact_sheet(
            rasters, samples, {"roof": ["#aa3c32"], "water": ["#28465a"]}, tmp_path / "s.jpg"
        )
        assert n >= 0 and (tmp_path / "s.jpg").is_file()
    finally:
        rasters.close()


def test_shipped_canterbury_profile() -> None:
    """styles/canterbury.json validates, is provisional, documents its evidence, and
    keeps the default's values for everything it could not observe (ADR 0027)."""
    cant = load_style(REPO / "styles/canterbury.json")
    default = load_style()
    assert cant.doc["provisional"] is True and "NZ" in cant.doc["scope"]
    ev = cant.doc["evidence"]
    assert ev["confidence"] == "low" and ev["not_observed"] and ev["limits"]
    assert {s["role"] for s in ev["sources"]} >= {"imagery", "dsm", "dem", "transport"}
    assert cant.doc["building"]["facade_palette"] == default.doc["building"]["facade_palette"]
    assert cant.doc["tree"]["archetype_weights"] == default.doc["tree"]["archetype_weights"]
    assert cant.doc["road"]["width_by_class"] == default.doc["road"]["width_by_class"]
    assert set(cant.doc) - set(default.doc) == {"evidence"}


def test_shipped_luxembourg_profile() -> None:
    """styles/luxembourg.json (ADR 0048): provisional, measured from ACT open data,
    and the Swiss profile's values for facades, tree forms, widths and water."""
    lux = load_style(REPO / "styles/luxembourg.json")
    swiss = load_style(REPO / "styles/switzerland.json")
    assert lux.doc["provisional"] is True and "LU" in lux.doc["scope"]
    ev = lux.doc["evidence"]
    assert ev["not_observed"] and ev["limits"]
    assert {s["role"] for s in ev["sources"]} >= {"imagery", "dsm", "dem", "transport"}
    for section, key in [
        ("building", "facade_palette"),
        ("tree", "archetype_weights"),
        ("road", "width_by_class"),
    ]:
        assert lux.doc[section][key] == swiss.doc[section][key], (section, key)
    assert lux.doc["water"] == swiss.doc["water"]


# ---------------------------------------------------------------- calibration v2 (ADR 0083)


def test_block_keys_prefer_blocks_then_cells_then_grid() -> None:
    import geopandas as gpd
    from shapely.geometry import Point, box

    from three_dgeo_tiles.stylecal import UNKNOWN, block_keys, grid_block

    cells = gpd.GeoDataFrame(
        {"unit_id": ["c1"], "label": ["open_low_rise"]}, geometry=[box(0, 0, 100, 100)], crs=CRS
    )
    blocks = gpd.GeoDataFrame(
        {"unit_id": ["b7"], "label": ["compact_low_rise"]}, geometry=[box(0, 0, 40, 40)], crs=CRS
    )
    geoms = [Point(10, 10).buffer(2), Point(70, 70).buffer(2), Point(900, 900).buffer(2)]
    keys, labels = block_keys(geoms, [cells, blocks])
    assert keys == ["u1:b7", "u0:c1", grid_block(900, 900)]
    assert labels == ["compact_low_rise", "open_low_rise", UNKNOWN]
    assert block_keys(geoms)[1] == [UNKNOWN] * 3


def _fake(ctx: str, block: str, split: str, rgb: tuple[float, float, float]) -> object:
    from shapely.geometry import Point

    from three_dgeo_tiles.stylecal import Sample

    return Sample(f"f:{ctx}:{block}:{rgb}", "roof", "x", split, np.array(rgb), Point(0, 0), 50,
                  block, ctx)  # fmt: skip


def test_sparse_contexts_pool_as_unknown_and_scores_have_cis() -> None:
    from three_dgeo_tiles.stylecal import UNKNOWN, Samples, by_context, context_groups

    rng = np.random.default_rng(1)
    items = []
    for b in range(12):  # a well-sampled context: 12 blocks x 6 per split
        for split in ("cal", "held"):
            for _ in range(6):
                c = (180 + rng.normal(0, 4), 60 + rng.normal(0, 4), 50 + rng.normal(0, 4))
                items.append(_fake("compact", f"b{b}", split, c))
    for b in range(2):  # a sparse one: 2 blocks
        items += [_fake("industrial", f"i{b}", s, (90.0, 90.0, 95.0)) for s in ("cal", "held")]
    groups = context_groups(items)
    assert groups == {"compact": "compact", "industrial": UNKNOWN}
    rep = by_context(Samples(items), "roof", ["#3060c0"], ["#b43c32"], 1)
    assert set(rep) == {"compact", UNKNOWN}
    assert rep[UNKNOWN]["pooled_labels"] == ["industrial"]
    held = rep["compact"]["held_out"]
    assert held["calibrated"]["n"] == 72 and held["calibrated"]["blocks"] == 12
    lo, hi = held["calibrated"]["median_de_ci95"]
    assert lo <= held["calibrated"]["median_de"] <= hi
    assert held["calibrated"]["median_de"] < held["base"]["median_de"]
    assert "context_fitted" in held  # 72 calibration samples: a context palette is fitted
    assert rep == by_context(Samples(items), "roof", ["#3060c0"], ["#b43c32"], 1)  # seeded


def test_ndsm_lookup_matches_per_pixel_rowcol(tmp_path: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin, rowcol, xy
    from rasterio.windows import Window

    from three_dgeo_tiles.stylecal import Rasters

    rng = np.random.default_rng(3)

    def tif(name: str, arr: np.ndarray, tf: object) -> Path:
        p = tmp_path / name
        c, h, w = arr.shape
        meta = {"driver": "GTiff", "width": w, "height": h, "count": c, "dtype": arr.dtype}
        with rasterio.open(p, "w", crs=CRS, transform=tf, **meta) as d:
            d.write(arr)
        return p

    o = tif(
        "o.tif",
        rng.integers(0, 255, (3, 90, 110), dtype=np.uint8),
        from_origin(1000, 2000, 0.16, 0.16),
    )
    dtf = from_origin(1003.3, 1998.7, 1.0, 1.0)  # coarser, offset, partly outside the ortho
    dsm = tif("s.tif", rng.normal(5, 3, (1, 12, 10)).astype(np.float32), dtf)
    dem = tif("e.tif", np.zeros((1, 12, 10), np.float32), dtf)
    r = Rasters.open(o, dsm, dem)
    try:
        win = Window(7, 5, 80, 70)
        tf = r.ortho.window_transform(win)
        got = r._ndsm_on(win, tf, (70, 80))
        nd = r.dsm.read(1).astype(np.float64)
        rows, cols = np.mgrid[0:70, 0:80]
        xs, ys = xy(tf, rows.ravel(), cols.ravel())
        rr, cc = (np.asarray(v) for v in rowcol(dtf, xs, ys))
        ok = (rr >= 0) & (rr < 12) & (cc >= 0) & (cc < 10)
        want = np.full(rows.size, np.inf)
        want[ok] = nd[rr[ok], cc[ok]]
        assert np.allclose(got.ravel(), want, atol=1e-5)
        assert np.isinf(got).any() and np.isfinite(got).any()
    finally:
        r.close()


def test_big_features_are_sampled_on_a_bounded_window(scene: dict[str, object]) -> None:
    from shapely.geometry import box

    from three_dgeo_tiles import stylecal

    d = scene["dir"]
    assert isinstance(d, Path)
    r = stylecal.Rasters.open(d / "ortho.tif", d / "dsm.tif", d / "dem.tif")
    try:
        g = r.bounded(box(-1e5, -1e5, 1e5, 1e5))
        res = abs(r.ortho.transform.a)
        x0, y0, x1, y1 = g.bounds
        assert (x1 - x0) * (y1 - y0) / res**2 <= stylecal.MAX_WINDOW_PX * 1.001
        small = box(0, 0, 5, 5)
        assert r.bounded(small) is small
    finally:
        r.close()
