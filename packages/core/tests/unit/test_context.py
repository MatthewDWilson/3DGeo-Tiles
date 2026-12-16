# SPDX-License-Identifier: AGPL-3.0-or-later
"""Context layer (Phase 2 plan B1, ADR 0055) on synthetic data."""

from __future__ import annotations

import geopandas as gpd
import numpy as np
import pandas as pd
import pytest
import shapely

from three_dgeo_tiles.context import labels, metrics


def _buildings(polys: list[shapely.Polygon], height: float = 6.0) -> gpd.GeoDataFrame:
    return gpd.GeoDataFrame(
        {"height_m": [height] * len(polys), "lod": ["LoD2.2"] * len(polys)}, geometry=polys
    )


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
