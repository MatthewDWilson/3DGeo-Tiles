"""Hub #24 item 2a: GLO-30's flattened water as water polygons where Overture has none."""

from types import SimpleNamespace

import geopandas as gpd
import numpy as np
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.features.stage import _modelled_water
from three_dgeo_tiles.sources.modelled_terrain import water_polygons


def test_mask_becomes_smoothed_polygons_and_small_parts_drop() -> None:
    m = np.zeros((300, 300), bool)
    m[50:150, 50:250] = True  # a 200 x 100 m lake (1 m cells)
    m[200:205, 200:205] = True  # 25 m2: dropped
    polys = water_polygons(m, (0.0, 0.0, 300.0, 300.0), 1.0, 15.0, 5000.0)
    assert len(polys) == 1
    p = polys[0]
    assert abs(p.area - 20000) / 20000 < 0.05  # the opening and closing keep its size
    assert p.bounds[0] >= 49 and p.bounds[2] <= 251
    assert water_polygons(np.zeros((5, 5), bool), (0, 0, 5, 5), 1.0, 1.0, 1.0) == []


def test_only_water_the_mapped_polygons_lack_is_added(tmp_path) -> None:
    lake = shapely.box(0, 0, 400, 200)  # unmapped
    # mapped by Overture, with a sandbar (a hole); modelled wider and over the bar
    river = shapely.box(500, 0, 900, 1000).difference(shapely.box(600, 400, 800, 600))
    f = tmp_path / "water.parquet"
    gpd.GeoDataFrame(
        {"part": [0, 1, 2]},
        geometry=[lake, shapely.box(480, 0, 1000, 1000), shapely.box(650, 450, 750, 550)],
        crs=crs.horizontal_crs(),
    ).to_parquet(f)
    entry = SimpleNamespace(source_id="model.x_water", version={"output": "water"})
    ctx = SimpleNamespace(
        entry_by_role=lambda role, required=True: entry if role == "modelled_water" else None,
        asset_file=lambda e: f,
    )
    mapped = [{"geometry": river, "geometry_kind": "polygon"}]
    rows = _modelled_water(ctx, shapely.box(-50, -50, 1000, 1100), mapped, {})
    # the river's wider outline touches the mapped river, the bar is inside it: both out
    assert [r["feature_id"] for r in rows] == ["water:model.x_water:0.0"]
    r = rows[0]
    assert r["source_provider"] == "modelled" and r["geometry_kind"] == "polygon"
    assert abs(r["area_m2"] - lake.area) < 1
    none = SimpleNamespace(entry_by_role=lambda role, required=True: None)
    assert _modelled_water(none, shapely.box(0, 0, 1, 1), [], {}) == []
