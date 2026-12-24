"""ADR 0097 amendment (hub #24): water bodies and wet banks from ESA WorldCover 2021."""

from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import shapely
from affine import Affine

from three_dgeo_tiles.features import worldcover as wc
from three_dgeo_tiles.features.stage import FeaturesStage
from three_dgeo_tiles.terrain.ground import MATERIALS

P = wc.settings(True)
assert P is not None


def _grid(n: int = 200) -> tuple[np.ndarray, Affine]:
    """An n x n WorldCover-like grid of 10 m cells, origin (0, 0) at the south-west."""
    return np.full((n, n), wc.TREE, dtype=np.uint8), Affine(10.0, 0, 0.0, 0, -10.0, n * 10.0)


def _paint(grid: np.ndarray, box: tuple[float, float, float, float], value: int) -> None:
    """Set the cells inside ``box`` (metres, origin south-west) to ``value``."""
    n = grid.shape[0]
    x0, y0, x1, y1 = (round(v / 10) for v in box)
    grid[n - y1 : n - y0, x0:x1] = value


def _river() -> dict[str, Any]:
    """A mapped river: its bank a straight line at y = 400, with a mapped island
    (a hole) at 800-1200 x 100-200."""
    geom = shapely.box(-500, -500, 2500, 400).difference(shapely.box(800, 100, 1200, 200))
    return {
        "feature_id": "water:overture:river",
        "geometry": geom,
        "geometry_kind": "polygon",
        "area_m2": geom.area,
        "licence_refs": '["overture.water"]',
    }


def test_settings_are_opt_in() -> None:
    assert wc.settings(None) is None
    assert wc.settings(False) is None
    assert wc.settings({"enabled": False}) is None
    assert wc.settings(True) == wc.DEFAULTS
    assert wc.settings({"lake_min_area_m2": 1000})["lake_min_area_m2"] == 1000.0  # type: ignore[index]
    with pytest.raises(ValueError, match="unknown keys"):
        wc.settings({"lake_min_area": 1})


def test_mask_polygons_smooth_and_keep_size() -> None:
    grid, tf = _grid()
    _paint(grid, (300, 300, 700, 500), wc.WATER)  # 400 x 200 m
    poly = wc.mask_polygons(grid == wc.WATER, tf, 10.0, 1.0)
    assert abs(poly.area - 80_000) / 80_000 < 0.02
    assert wc.mask_polygons(np.zeros((3, 3), bool), tf, 10.0, 1.0).is_empty


def _apply(grid: np.ndarray, tf: Affine) -> tuple[dict[str, Any], list[dict[str, Any]], dict]:
    water = wc.mask_polygons(grid == wc.WATER, tf, P["smooth_m"], P["simplify_m"])
    river = _river()
    halo = shapely.box(0, 0, 2000, 2000)
    lakes, nums, ext = wc.apply_water(water, [river], halo, P, "esa.worldcover_2021", "v")
    assert [f for f, _ in ext] == (["water:overture:river"] if nums["extended_bodies"] else [])
    for _, g in ext:  # the extension is exactly what the body gained
        assert abs(g.area - nums["extension_area_m2"]) < 1.0
        assert g.intersection(_river()["geometry"]).area < 1.0
    return river, lakes, nums


def test_unmapped_lake_is_added_and_a_small_pond_is_not() -> None:
    grid, tf = _grid()
    _paint(grid, (0, 0, 2000, 400), wc.WATER)  # the mapped river
    _paint(grid, (300, 1200, 900, 1500), wc.WATER)  # a lake, 180,000 m2, far from the river
    _paint(grid, (1500, 1500, 1540, 1540), wc.WATER)  # a pond, 1,600 m2: too small
    river, lakes, nums = _apply(grid, tf)
    assert [r["feature_id"] for r in lakes] == ["water:worldcover:0"]
    lake = lakes[0]
    assert lake["source_provider"] == "worldcover" and lake["geometry_kind"] == "polygon"
    assert lake["class"] == "water" and lake["licence_refs"] == '["esa.worldcover_2021"]'
    assert abs(lake["area_m2"] - 180_000) / 180_000 < 0.02
    assert nums["lakes"] == 1 and nums["extended_bodies"] == 0
    assert river["geometry"].area == _river()["geometry"].area  # the bank was already right


def test_water_touching_the_river_extends_it_to_worldcovers_bank() -> None:
    grid, tf = _grid()
    _paint(grid, (0, 0, 2000, 400), wc.WATER)
    _paint(grid, (0, 400, 1000, 550), wc.WATER)  # the real bank, 150 m beyond the mapped one
    river, lakes, nums = _apply(grid, tf)
    assert lakes == []
    assert nums["extended_bodies"] == 1
    assert abs(nums["extension_area_m2"] - 150_000) / 150_000 < 0.03
    assert river["geometry"].contains(shapely.Point(500, 500))
    assert not river["geometry"].contains(shapely.Point(1500, 500))  # WorldCover: land
    assert river["licence_refs"] == '["esa.worldcover_2021", "overture.water"]'
    assert river["area_m2"] == pytest.approx(river["geometry"].area)


def test_worldcover_never_floods_the_maps_island_or_far_inland() -> None:
    grid, tf = _grid()
    _paint(grid, (0, 0, 2000, 400), wc.WATER)  # WorldCover has water over the island too
    _paint(grid, (1400, 400, 1500, 2000), wc.WATER)  # a 1.6 km arm inland from the bank
    river, _, nums = _apply(grid, tf)
    g = river["geometry"]
    assert not g.contains(shapely.Point(1000, 150))  # the island stays land
    assert len(shapely.get_parts(g)[0].interiors) == 1
    assert g.contains(shapely.Point(1450, 800))  # within max_extend_m of the mapped water
    assert not g.contains(shapely.Point(1450, 1000))  # beyond it: cut off
    assert nums["extension_area_m2"] < 100 * (P["max_extend_m"] + 20)


def test_wet_bank_band_marsh_and_built() -> None:
    grid, tf = _grid()
    _paint(grid, (300, 1200, 900, 1500), wc.WATER)
    _paint(grid, (1400, 400, 1600, 600), wc.WETLAND)  # herbaceous wetland, far from water
    _paint(grid, (300, 1500, 400, 1600), wc.BUILT)  # a village on the shore
    lake = wc.mask_polygons(grid == wc.WATER, tf, 10.0, 1.0)
    parts = wc.wet_bank([lake], grid, tf, shapely.box(0, 0, 2000, 2000), P)
    zone = shapely.union_all(parts)
    assert zone.contains(shapely.Point(600, 1515))  # 15 m from the shore
    assert not zone.contains(shapely.Point(600, 1550))  # 50 m: beyond the band
    assert not zone.intersects(lake.buffer(-1))  # never on the water
    assert zone.contains(shapely.Point(1500, 500))  # the marsh
    assert not zone.contains(shapely.Point(350, 1515))  # built up
    band = 2 * (600 + 300) * P["wet_bank_m"]  # about the perimeter x width
    assert 0.8 * band < zone.area - 40_000 < 1.3 * band
    rows = wc.wet_bank_rows(parts, "esa.worldcover_2021", "v200-2021")
    assert {r["class"] for r in rows} == {"wet_bank"}
    assert [r["feature_id"] for r in rows] == [
        f"land:worldcover:wet_bank.{k}" for k in range(len(parts))
    ]


def test_wet_bank_material_is_appended() -> None:
    """Existing materials keep their class-raster index and noise seed."""
    assert MATERIALS[-1] == "wet_bank" and MATERIALS.index("asphalt") == 11


class _Entry:
    def __init__(self, source_id: str, role: str) -> None:
        self.source_id, self.role = source_id, role

    def model_dump(self, mode: str = "json") -> dict[str, Any]:
        return {"source_id": self.source_id, "role": self.role, "assets": []}


def test_fingerprint_changes_only_where_the_site_opts_in() -> None:
    lock = SimpleNamespace(entries=[_Entry("esa.worldcover_2021", "land_cover_grid")])
    off = SimpleNamespace(config={"features": {"min_building_area_m2": 4.0}}, lock=lock)
    assert FeaturesStage().extra_fingerprint(off) == {}  # type: ignore[arg-type]
    on = SimpleNamespace(config={"features": {"worldcover_water": True}}, lock=lock)
    fp = FeaturesStage().extra_fingerprint(on)  # type: ignore[arg-type]
    assert fp["worldcover_water"] == wc.VERSION
    assert [e["source_id"] for e in fp["land_cover_grid"]] == ["esa.worldcover_2021"]


def test_terrain_is_lowered_under_the_extension_only(tmp_path) -> None:
    """The extension is lowered to the median DEM under the body's mapped part."""
    import geopandas as gpd
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles import crs
    from three_dgeo_tiles.features.stage import _extensions_table, _write
    from three_dgeo_tiles.terrain.stage import _burn_job, water_burns

    dem = np.full((100, 100), 38.0, dtype=np.float32)  # GLO-30's land
    dem[60:, :] = 32.5  # the mapped river's bed (south of y = 40)
    with rasterio.open(
        tmp_path / "dem.tif", "w", driver="GTiff", width=100, height=100, count=1,
        dtype="float32", crs=crs.horizontal_crs(), transform=from_origin(0, 100, 1, 1),
        nodata=-9999.0,
    ) as ds:  # fmt: skip
        ds.write(dem, 1)
    piece = shapely.box(0, 40, 100, 60)  # WorldCover's water beyond the mapped bank
    body = shapely.box(0, -50, 100, 40).union(piece)
    gpd.GeoDataFrame(
        {"feature_id": ["water:overture:river"], "geometry_kind": ["polygon"]},
        geometry=[body],
        crs=crs.horizontal_crs(),
    ).to_parquet(tmp_path / "water.parquet")
    _write(_extensions_table([("water:overture:river", piece)]), tmp_path / "ext.parquet")
    feats = SimpleNamespace(
        dir=tmp_path,
        outputs={"water": {"file": "water.parquet"}, "water_extensions": {"file": "ext.parquet"}},
    )
    burns = water_burns(feats, tmp_path / "dem.tif", shapely.box(0, 0, 100, 100))  # type: ignore[arg-type]
    assert len(burns) == 1 and burns[0][1] == 32.5 and burns[0][0].equals(piece)
    assert _burn_job(burns, (0.0, 0.0, 100.0, 100.0))["burn"][0][1] == 32.5
    assert _burn_job(burns, (500.0, 500.0, 600.0, 600.0)) == {}
    none = SimpleNamespace(dir=tmp_path, outputs={"water": {"file": "water.parquet"}})
    assert water_burns(none, tmp_path / "dem.tif", shapely.box(0, 0, 1, 1)) == []  # type: ignore[arg-type]


def test_burn_lowers_the_area_and_ramps_the_bank() -> None:
    from three_dgeo_tiles.terrain.stage import BURN_RAMP_CELLS, burn_dem

    dem = np.full((20, 20), 38.0, dtype=np.float32)
    tf = Affine(1.0, 0, 0.0, 0, -1.0, 20.0)
    out = burn_dem(dem, np.ones_like(dem, bool), tf, shapely.box(0, 0, 20, 10), 32.5)
    assert (out[10:, :] == 32.5).all()  # the area (south half)
    assert out[9, 5] == pytest.approx(32.5 + 5.5 / 3) and out[8, 5] == pytest.approx(32.5 + 11 / 3)
    assert (out[: 10 - BURN_RAMP_CELLS, :] == 38.0).all()  # beyond the ramp: untouched
    assert (out <= dem).all()
