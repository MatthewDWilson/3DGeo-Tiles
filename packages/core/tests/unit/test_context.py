# SPDX-License-Identifier: AGPL-3.0-or-later
"""Context layer (Phase 2 plan B1, ADR 0055) on synthetic data."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely

from three_dgeo_tiles.context import labels, metrics


def _buildings(polys: list[shapely.Polygon], height: float = 6.0) -> gpd.GeoDataFrame:
    return gpd.GeoDataFrame({"height_m": [height] * len(polys)}, geometry=polys)


def test_units_grid_aligned_and_clipped() -> None:
    aoi = shapely.box(50, 50, 330, 260)
    g = metrics.units_grid(aoi, 100.0, (0.0, 0.0))
    assert "0_0" in g.index and "3_2" not in g.index  # 3_2 is a 30 m x 60 m sliver
    assert g["1_1"].equals(shapely.box(100, 100, 200, 200))
    assert all(geom.within(aoi.buffer(1e-9)) for geom in g)


def test_street_blocks() -> None:
    aoi = shapely.box(0, 0, 200, 200)
    roads = gpd.GeoDataFrame(
        {"class": ["residential", "residential", "footway"]},
        geometry=[
            shapely.LineString([(100, -10), (100, 210)]),
            shapely.LineString([(-10, 100), (210, 100)]),
            shapely.LineString([(50, -10), (50, 210)]),  # minor path: does not split
        ],
    )
    blocks = metrics.street_blocks(aoi, roads, 500.0)
    assert len(blocks) == 4
    assert sorted(round(b.area) for b in blocks) == [10000] * 4
    assert list(blocks.index) == ["b0", "b1", "b2", "b3"]


def test_building_metrics() -> None:
    cell = gpd.GeoSeries([shapely.box(0, 0, 100, 100)], index=pd.Index(["0_0"], name="unit_id"))
    terraced = [shapely.box(10 + 10 * i, 10, 20 + 10 * i, 20) for i in range(3)]  # touching
    detached = [shapely.box(60, 60, 70, 70)]
    m = metrics.building_metrics(cell, _buildings(terraced + detached, 6.0))
    r = m.loc["0_0"]
    assert r["bldg_count"] == 4
    assert r["bldg_coverage"] == pytest.approx(0.04)
    assert r["bldg_adjacent_share"] == pytest.approx(0.75)
    assert r["bldg_height_median_m"] == 6.0
    assert r["bldg_volume_m3_per_m2"] == pytest.approx(400 * 6 / 10000)
    assert r["bldg_density_per_ha"] == pytest.approx(4.0)


def test_land_shares() -> None:
    cell = gpd.GeoSeries([shapely.box(0, 0, 100, 100)], index=pd.Index(["0_0"], name="unit_id"))
    land = gpd.GeoDataFrame(
        {"class": ["park", "grass", "industrial"]},
        geometry=[
            shapely.box(0, 0, 50, 100),
            shapely.box(25, 0, 75, 100),
            shapely.box(90, 0, 100, 10),
        ],
    )
    m = metrics.land_metrics(cell, land)
    assert m.loc["0_0", "land_green_share"] == pytest.approx(0.75)  # overlaps dissolved
    assert m.loc["0_0", "land_industrial_share"] == pytest.approx(0.01)


def _metrics(**cols: float) -> pd.DataFrame:
    base = {
        "bldg_coverage": 0.0,
        "bldg_height_median_m": np.nan,
        "bldg_footprint_median_m2": np.nan,
        "canopy_cover": 0.0,
        "water_share": 0.0,
        "road_share": 0.0,
        "raster_nodata_share": 0.0,
        **{f"land_{g}_share": 0.0 for g in metrics.LAND_GROUPS},
    }
    base.update(cols)
    return pd.DataFrame([base], index=["u"])


@pytest.mark.parametrize(
    ("cols", "expected"),
    [
        ({"bldg_coverage": 0.2, "bldg_height_median_m": 5.0, "bldg_footprint_median_m2": 150.0}, "open_lowrise"),  # noqa: E501
        ({"bldg_coverage": 0.5, "bldg_height_median_m": 15.0, "bldg_footprint_median_m2": 400.0}, "compact_midrise"),  # noqa: E501
        ({"bldg_coverage": 0.5, "bldg_height_median_m": 40.0, "bldg_footprint_median_m2": 900.0}, "compact_highrise"),  # noqa: E501
        ({"bldg_coverage": 0.3, "bldg_height_median_m": 8.0, "bldg_footprint_median_m2": 3000.0,
          "land_industrial_share": 0.8}, "large_lowrise"),
        ({"canopy_cover": 0.8}, "woodland"),
        ({"water_share": 0.9}, "water"),
        ({"land_green_share": 0.9, "canopy_cover": 0.1}, "green_open"),
        ({"land_agricultural_share": 0.9}, "agricultural"),
        ({"bldg_coverage": 0.04, "bldg_height_median_m": 5.0, "bldg_footprint_median_m2": 150.0}, "sparse_built"),  # noqa: E501
    ],
)  # fmt: skip
def test_clear_cut_labels(cols: dict[str, float], expected: str) -> None:
    mix = labels.mixture(_metrics(**cols))
    assert mix.loc["u", "label"] == expected
    assert mix.loc["u", "confidence"] > 0.5
    p = mix[[f"p_{k}" for k in labels.LABELS]].to_numpy()
    assert p.sum() == pytest.approx(1.0, abs=1e-3)


def test_unknown_and_mixtures() -> None:
    mix = labels.mixture(_metrics())  # nothing at all: bare, unmapped ground
    assert mix.loc["u", "label"] == "unknown"
    assert mix.loc["u", "confidence"] == 0.0
    # between open and compact low-rise: a mixture with low confidence
    mid = labels.mixture(
        _metrics(bldg_coverage=0.35, bldg_height_median_m=5.0, bldg_footprint_median_m2=150.0)
    )
    assert {mid.loc["u", "label"], mid.loc["u", "label_2"]} == {"open_lowrise", "compact_lowrise"}
    assert mid.loc["u", "confidence"] < 0.3
    # missing LiDAR lowers the confidence, not the label
    half = labels.mixture(_metrics(water_share=0.9, raster_nodata_share=0.5))
    assert half.loc["u", "label"] == "water"
    assert half.loc["u", "confidence"] == pytest.approx(0.5, abs=0.01)


def test_normalise_percentile_rank() -> None:
    raw = pd.DataFrame({"a": [1.0, 2.0, 3.0, np.nan]})
    n = metrics.normalise(raw)
    assert list(n.columns) == ["a_pct"]
    assert n["a_pct"].iloc[2] == 1.0 and np.isnan(n["a_pct"].iloc[3])


def test_worldcover_grid_names() -> None:
    from three_dgeo_tiles.sources.grid_tiles import cell_name, cells

    assert cell_name(-45, 171) == "S45E171"
    assert cell_name(48, 6) == "N48E006"
    assert cell_name(30, -111) == "N30W111"
    # Kaiapoi: one cell; a box across 0°/3°E and the equator: four
    assert [n for n, _ in cells((172.6, -43.4, 172.7, -43.3), 3)] == ["S45E171"]
    names = [n for n, _ in cells((2.5, -0.5, 3.5, 0.5), 3)]
    assert names == ["N00E000", "N00E003", "S03E000", "S03E003"]


def test_landcover_shares(tmp_path: Path) -> None:
    """Synthetic 10 m CRS84 tile: west half cropland (40), east half tree cover (10)."""
    import rasterio
    from rasterio.transform import from_origin

    res = 1 / 12000  # WorldCover's 8.33e-05 degrees
    data = np.full((600, 600), 40, dtype=np.uint8)
    data[:, 300:] = 10
    tif = tmp_path / "wc.tif"
    with rasterio.open(
        tif, "w", driver="GTiff", width=600, height=600, count=1, dtype="uint8",
        crs="EPSG:4326", transform=from_origin(172.0, -43.0, res, res), nodata=0,
    ) as dst:  # fmt: skip
        dst.write(data, 1)
    from pyproj import Transformer

    to = Transformer.from_crs("EPSG:4326", "EPSG:2193", always_xy=True)
    mid_x = 172.0 + 300 * res
    xw, yw = to.transform(172.0 + 50 * res, -43.0 - 300 * res)
    xe, ye = to.transform(mid_x + 250 * res, -43.0 - 300 * res)
    units = gpd.GeoSeries(
        [shapely.box(xw - 50, yw - 50, xw + 50, yw + 50), shapely.box(xe - 50, ye - 50, xe + 50, ye + 50)],  # noqa: E501
        index=pd.Index(["w", "e"], name="unit_id"),
    )  # fmt: skip
    m = metrics.landcover_metrics(units, [tif], "EPSG:2193")
    assert m.loc["w", "wc_crop_share"] == pytest.approx(1.0)
    assert m.loc["e", "wc_tree_share"] == pytest.approx(1.0)
    assert m.loc["w", "wc_nodata_share"] == 0.0
    assert m.filter(like="wc_").sum(axis=1).round(6).tolist() == [1.0, 1.0]


def test_pasture_from_worldcover() -> None:
    """Unmapped grassland (no OSM land use) is agricultural with WorldCover, unknown without."""
    assert labels.mixture(_metrics()).loc["u", "label"] == "unknown"
    mix = labels.mixture(_metrics(wc_grass_share=0.85, wc_tree_share=0.1))
    assert mix.loc["u", "label"] == "agricultural"
    # a mapped park on grassland stays green_open
    park = labels.mixture(_metrics(wc_grass_share=0.9, land_green_share=0.9))
    assert park.loc["u", "label"] == "green_open"


def test_desert_scrub_is_scrub_bare() -> None:
    """Open desert scrub and bare ground are ``scrub_bare``, not ``agricultural`` (ADR 0069)."""
    mix = labels.mixture(_metrics(wc_shrub_share=0.6, wc_bare_share=0.2, wc_grass_share=0.1))
    assert mix.loc["u", "label"] == "scrub_bare"
    # mapped natural land (OSM scrub, scree) without WorldCover
    assert labels.mixture(_metrics(land_natural_share=0.8)).loc["u", "label"] == "scrub_bare"
    # mapped natural land that WorldCover sees as grassland is pasture
    grass = labels.mixture(_metrics(land_natural_share=0.8, wc_grass_share=0.8))
    assert grass.loc["u", "label"] == "agricultural"
    # tidal mangroves on mapped mud stay water
    tidal = labels.mixture(
        _metrics(land_natural_share=1.0, water_share=1.0, wc_mangrove_share=0.6, wc_water_share=0.3)
    )
    assert tidal.loc["u", "label"] == "water"
    # scattered desert trees stay open ground; a built-up block is not scrub
    built = labels.mixture(
        _metrics(wc_shrub_share=0.8, bldg_coverage=0.2, bldg_height_median_m=5.0,
                 bldg_footprint_median_m2=200.0)
    )  # fmt: skip
    assert built.loc["u", "label"] == "open_lowrise"


def test_lcz_agreement_uses_consistent_label_sets() -> None:
    names = list(metrics.LCZ.values())

    def row(lcz: str, label: str, label_2: str) -> dict[str, object]:
        return {**{f"lcz_{c}_share": float(c == lcz) for c in names}, "label": label,
                "label_2": label_2}  # fmt: skip

    t = pd.DataFrame(
        [
            row("6", "open_lowrise", "sparse_built"),  # match
            row("B", "agricultural", "woodland"),  # scattered trees: consistent
            row("2", "open_midrise", "compact_midrise"),  # runner-up only
            row("G", "woodland", "green_open"),  # no
            row("6", "unknown", "unknown"),  # not counted
        ]
    )
    a = metrics.lcz_agreement(t)
    assert a["units"] == 4
    assert a["top1"] == 0.5 and a["top2"] == 0.75
    assert metrics.lcz_agreement(pd.DataFrame({"label": ["water"]})) == {"units": 0}


def test_zenodo_window_names_are_stable() -> None:
    from three_dgeo_tiles.sources.zenodo_cog import bbox_key, file_url

    assert bbox_key((173.419364, -35.489111, 173.4786, -35.42469)) == (
        "173.41936_m35.48911_173.47860_m35.42469"
    )
    assert file_url("8419340", "lcz_filter_v3.tif") == (
        "https://zenodo.org/api/records/8419340/files/lcz_filter_v3.tif/content"
    )


def test_every_label_has_a_colour() -> None:
    from three_dgeo_tiles.context.report import COLOURS

    assert set(labels.LABELS) | {"unknown"} <= set(COLOURS)


def test_footprint_heights_from_ndsm(tmp_path: Path) -> None:
    """ADR 0071: a footprint's height is the p95 nDSM over its cells, before buildings
    are reconstructed; a footprint off the rasters has none."""
    import rasterio
    from rasterio.transform import from_origin

    tr = from_origin(0.0, 20.0, 1.0, 1.0)
    dem = np.full((20, 20), 10.0, dtype="float32")
    dsm = dem.copy()
    dsm[5:15, 5:15] = 16.0  # a 6 m flat roof, x 5-15, y 5-15
    dsm[8, 8] = 30.0  # one antenna cell does not lift p95 much over 100 cells
    paths = {}
    for name, arr in (("dem", dem), ("dsm", dsm)):
        paths[name] = tmp_path / f"{name}.tif"
        with rasterio.open(paths[name], "w", driver="GTiff", height=20, width=20, count=1,
                           dtype="float32", transform=tr) as f:  # fmt: skip
            f.write(arr, 1)
    fps = gpd.GeoSeries(
        [shapely.box(5, 5, 15, 15), shapely.box(100, 100, 110, 110)], index=["roof", "off"]
    )
    with rasterio.open(paths["dem"]) as d, rasterio.open(paths["dsm"]) as s:
        h = metrics.footprint_heights(fps, d, s)
    assert h["roof"] == pytest.approx(6.0, abs=0.01)
    assert np.isnan(h["off"])


def test_labels_at_prefers_block_then_cell(tmp_path: Path) -> None:
    """ADR 0072: a building takes its street block's label, else its cell's."""
    from types import SimpleNamespace

    from three_dgeo_tiles.context.lookup import labels_at

    cells = gpd.GeoDataFrame(
        {"unit_id": ["c0", "c1"], "label": ["open_lowrise", "woodland"]},
        geometry=[shapely.box(0, 0, 100, 100), shapely.box(100, 0, 200, 100)],
        crs="EPSG:2193",
    )
    blocks = gpd.GeoDataFrame(
        {"unit_id": ["b0"], "label": ["compact_lowrise"]},
        geometry=[shapely.box(10, 10, 60, 60)],
        crs="EPSG:2193",
    )
    cells.to_parquet(tmp_path / "c.parquet")
    blocks.to_parquet(tmp_path / "b.parquet")
    res = SimpleNamespace(dir=tmp_path, outputs={"cells": "c.parquet", "blocks": "b.parquet"})
    pts = [shapely.Point(20, 20), shapely.Point(80, 80), shapely.Point(150, 50),
           shapely.Point(500, 500)]  # fmt: skip
    assert labels_at(res, pts) == ["compact_lowrise", "open_lowrise", "woodland", None]
    assert labels_at(None, pts) == [None] * 4
