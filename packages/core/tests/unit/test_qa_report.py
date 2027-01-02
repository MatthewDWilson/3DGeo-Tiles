# SPDX-License-Identifier: AGPL-3.0-or-later
def test_budgets_scale_with_aoi_area() -> None:
    """ADR 0028: wall time, working disk and product size scale with the AOI's area
    above the POC's; per-process and per-GLB budgets do not."""
    from three_dgeo_tiles.qa.report import BUDGETS, budget_limits

    assert budget_limits(None) == BUDGETS
    assert budget_limits(1e6) == BUDGETS  # smaller than the POC: unchanged
    big = budget_limits(48e6)
    k = 48e6 / 5.28e6
    assert big["product_bytes"] == BUDGETS["product_bytes"] * k
    assert big["wall_time_s"] == BUDGETS["wall_time_s"] * k
    assert big["peak_rss_mb"] == BUDGETS["peak_rss_mb"]
    assert big["glb_bytes"] == BUDGETS["glb_bytes"]


def test_official_heights_are_not_counted_as_inferred(tmp_path) -> None:  # type: ignore[no-untyped-def]
    """Official 3D-model heights (ADR 0042) get their own share, not "inferred"."""
    import geopandas as gpd
    from shapely.geometry import box

    from three_dgeo_tiles.qa.report import _features

    (tmp_path / "metadata").mkdir()
    hs = ["official", "official", "lidar_roofer", "dsm", "footprint_default"]
    gpd.GeoDataFrame(
        {
            "feature_id": [f"bldg:{i}" for i in range(5)],
            "feature_type": ["building"] * 5,
            "height_source": hs,
            "lod": ["LoD2.2", "LoD2.2", "LoD2.2", "LoD1", "LoD1"],
        },
        geometry=[box(i, 0, i + 1, 1) for i in range(5)],
        crs="EPSG:2193",
    ).to_parquet(tmp_path / "metadata" / "features.parquet")
    b = _features(tmp_path)["buildings"]
    assert b["height_observed_share"] == 0.4
    assert b["height_official_share"] == 0.4
    assert b["height_inferred_share"] == 0.2


def test_attribution_credits_context_sources() -> None:
    """ADR 0072: building styles follow the context labels, so the sources the context
    stage reads (WorldCover, LCZ) are credited like any other."""
    from three_dgeo_tiles.qa.report import missing_attribution
    from three_dgeo_tiles.tiles.stage import credited_roles

    sources = [
        {"source_id": "usgs.lidar", "role": "lidar"},
        {"source_id": "overture.buildings", "role": "buildings"},
        {"source_id": "esa.worldcover_2021", "role": "land_cover_grid"},
        {"source_id": "demuzere.lcz_v3", "role": "lcz_grid"},
    ]
    credited = credited_roles()
    assert {"land_cover_grid", "lcz_grid", "forest_type_grid"} <= credited
    every = {"usgs.lidar", "overture.buildings", "esa.worldcover_2021", "demuzere.lcz_v3"}
    assert missing_attribution(sources, every, credited) == []
    assert missing_attribution(sources, every - {"esa.worldcover_2021"}, credited) == [
        "esa.worldcover_2021"
    ]


def test_canopy_surface_area_is_counted_once_per_level() -> None:
    """``canopy_surface`` repeats the forest at each coarser level (ADR 0080)."""
    import pandas as pd

    from three_dgeo_tiles.qa.report import _surface_area_by_level

    s = pd.DataFrame(
        {
            "tile_ids": [["nztm-q/1/1/1"], ["nztm-q/1/1/2"], ["nztm-q/2/2/2"]],
            "area_m2": [100.0, 50.0, 149.0],
        }
    )
    assert _surface_area_by_level(s) == {"L1": 150.0, "L2": 149.0}
    assert _surface_area_by_level(s.iloc[:0]) == {}


def test_modelled_point_clouds_make_lidar_checks_informative() -> None:
    """ADR 0097: without LiDAR, the LoD2.2 share and the terrain-vs-ground checks compare
    the model with itself; they are reported as info, never as blockers."""
    from three_dgeo_tiles.qa.report import _threshold, mark_modelled

    def ths() -> list[dict]:  # type: ignore[type-arg]
        return [
            _threshold("buildings.lod22_share", "m", 0.0, 0.8, upper=False, source="s"),
            _threshold("roads.overlap", "m", 1.0, 0.0, source="s"),
        ]

    lidar = {"entries": [{"source_id": "nz.lidar", "version": {}}]}
    t = ths()
    assert mark_modelled(t, lidar) == [] and [x["status"] for x in t] == ["fail", "fail"]
    model = {"entries": [{"source_id": "model.points", "version": {"modelled": True}}]}
    t = ths()
    assert mark_modelled(t, model) == ["model.points"]
    assert [x["status"] for x in t] == ["info", "fail"]  # other checks still gate
    assert "ADR 0097" in t[0]["note"]
