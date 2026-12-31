"""Hub #24 item 3: water bodies tinted towards their colour in the imagery."""

from pathlib import Path
from typing import Any

import numpy as np
import pytest
import rasterio
import shapely
from rasterio.transform import from_origin

from three_dgeo_tiles.water.observed import (
    banks,
    hidden_pixels,
    observed_colour,
    observed_colours,
    same_river,
)
from three_dgeo_tiles.water.stage import shifted, shore_distance

CFG = {"strength": 1.0, "inset_m": 30.0, "max_value": 200, "min_pixels": 100}
TF = from_origin(0.0, 200.0, 1.0, 1.0)


def _img(rgb: tuple[int, int, int], size: int = 200) -> np.ndarray:
    img = np.zeros((3, size, size), np.uint8)
    for k in range(3):
        img[k] = rgb[k]
    return img


def test_median_inside_the_inset_skips_banks_cloud_and_nodata() -> None:
    img = _img((120, 95, 60))  # brown, sediment-laden
    img[:, :, :20] = 30  # dark bank strip, inside the polygon but outside the inset
    img[:, 100:110, 100:110] = 250  # cloud
    img[:, 120:125, 120:125] = 0  # no data
    seen = observed_colour(shapely.box(0, 0, 200, 200), img, TF, CFG)
    assert seen.rgb == (120, 95, 60)
    assert seen.pixels == 140 * 140 - 100 - 25
    assert seen.inset_m == 30.0


def test_too_few_pixels_or_no_imagery_keeps_the_style() -> None:
    small = shapely.box(10, 10, 15, 15)
    assert observed_colour(small, _img((1, 2, 3)), TF, CFG).rgb is None
    assert observed_colour(small, None, None, CFG).rgb is None
    outside = shapely.box(500, 500, 600, 600)
    assert observed_colour(outside, _img((1, 2, 3)), TF, CFG).rgb is None


def test_a_few_pixels_at_one_wide_spot_do_not_speak_for_a_river() -> None:
    """Kaiapoi River: 591 of 58,748 m2 lay 30 m inside the outline, on a mud bank."""
    img = _img((60, 70, 75))
    img[:, 20:60, 80:120] = np.array([122, 122, 97])[:, None, None]  # the bank
    river = shapely.union_all([shapely.box(0, 40, 200, 70), shapely.box(62, 118, 138, 192)])
    river = river.union(shapely.box(95, 70, 105, 118))
    assert observed_colour(river, img, TF, {**CFG, "min_share": 0.0}).rgb == (122, 122, 97)
    seen = observed_colour(river, img, TF, CFG)
    assert seen.rgb == (60, 70, 75)
    assert seen.inset_m == pytest.approx(10.0)
    assert seen.share >= 0.1


def test_water_under_trees_is_left_out_and_green_water_is_not() -> None:
    img = _img((60, 70, 75))
    img[:, :, :120] = np.array([50, 90, 40])[:, None, None]  # willows over the river
    hidden = np.zeros((200, 200), bool)
    hidden[:, :120] = True
    river = shapely.box(0, 90, 200, 110)
    assert observed_colour(river, img, TF, CFG, hidden).rgb == (60, 70, 75)
    assert observed_colour(river, img, TF, CFG).rgb == (50, 90, 40)  # an algal pond


def test_all_of_it_under_trees_keeps_the_style() -> None:
    hidden = np.ones((200, 200), bool)
    hidden[:, 195:] = False  # 100 m2 of a river of 4,000 m2 show
    seen = observed_colour(shapely.box(0, 90, 200, 110), _img((60, 70, 75)), TF, CFG, hidden)
    assert seen.rgb is None
    assert seen.share == pytest.approx(0.025)


def test_the_parts_of_one_river_have_one_colour() -> None:
    img = _img((60, 70, 75))
    img[:, :, 100:] = np.array([64, 74, 79])[:, None, None]
    img[:, :60, :] = np.array([20, 30, 40])[:, None, None]
    bodies = [
        ("a", shapely.box(0, 0, 100, 40)),
        ("b", shapely.box(100, 0, 200, 40)),
        ("harbour", shapely.box(0, 40, 200, 80)),  # touches both, another name
        ("lake", shapely.box(0, 150, 200, 200)),
        ("far", shapely.box(180, 100, 200, 130)),  # the same name, elsewhere
    ]
    names = {"a": "River", "b": "River", "harbour": None, "lake": float("nan"), "far": "River"}
    assert sorted(map(sorted, same_river(bodies, names))) == [
        ["a", "b"], ["far"], ["harbour"], ["lake"],
    ]  # fmt: skip
    seen = observed_colours(bodies, names, img, TF, CFG)
    assert seen["a"] == seen["b"]
    assert seen["a"].rgb == (62, 72, 77)
    assert seen["lake"].rgb == (20, 30, 40)
    assert same_river([], {}) == []


def test_unnamed_parts_stay_apart() -> None:
    bodies = [("a", shapely.box(0, 0, 9, 9)), ("b", shapely.box(9, 0, 20, 9))]
    assert len(same_river(bodies, {"a": None, "b": None})) == 2
    assert len(same_river(bodies, {"a": float("nan"), "b": float("nan")})) == 2


def test_no_bank_where_two_bodies_meet_or_the_area_ends() -> None:
    """Basel: a pale shore line ran across the mouth of the harbour."""
    area = shapely.box(0, 0, 200, 200)
    bodies = [
        ("river", shapely.box(0, 0, 100, 200)),
        ("harbour", shapely.box(100, 80, 200, 120)),
        ("pond", shapely.box(150, 20, 170, 40)),
    ]
    lines = banks(bodies, area)
    mouth, river_edge = np.array([[100.0, 100.0]]), np.array([[50.0, 200.0]])
    assert shore_distance(lines["river"], mouth)[0] == pytest.approx(20, abs=1)
    # the same on both sides, so the colour runs on without a step
    assert np.array_equal(
        shore_distance(lines["river"], mouth), shore_distance(lines["harbour"], mouth)
    )
    assert shore_distance(lines["river"], river_edge)[0] == pytest.approx(50, abs=1)
    assert shore_distance(lines["harbour"], np.array([[150.0, 80.0]]))[0] == 0
    assert shore_distance(lines["pond"], np.array([[160.0, 30.0]]))[0] == 10
    assert banks([], area) == {}


def test_water_that_fills_the_area_has_no_bank() -> None:
    area = shapely.box(0, 0, 50, 50)
    lines = banks([("sea", area)], area)
    assert np.isinf(shore_distance(lines["sea"], np.array([[25.0, 25.0]]))).all()


def _raster(path: Path, values: np.ndarray, res: float) -> Path:
    with rasterio.open(
        path, "w", driver="GTiff", height=values.shape[0], width=values.shape[1], count=1,
        dtype="float32", crs="EPSG:2193", nodata=-9999.0, transform=from_origin(0, 200, res, res),
    ) as ds:  # fmt: skip
        ds.write(values.astype("float32"), 1)
    return path


def test_hidden_pixels(tmp_path: Path) -> None:
    ground = _raster(tmp_path / "dem.tif", np.zeros((100, 100)), 2.0)
    top = np.zeros((100, 100))
    top[:, :50] = 8.0
    surface = _raster(tmp_path / "dsm.tif", top, 2.0)
    index = np.zeros((200, 200))
    index[:100] = 0.6
    ndvi: Any = _raster(tmp_path / "ndvi.tif", index, 1.0)
    by_surface, how = hidden_pixels((200, 200), TF, ground, surface, ndvi)
    assert how == "surface" and by_surface is not None
    assert by_surface[:, :99].all() and not by_surface[:, 101:].any()
    by_index, how = hidden_pixels((200, 200), TF, ground, None, ndvi)
    assert how == "ndvi" and by_index is not None
    assert by_index[:99].all() and not by_index[101:].any()
    assert hidden_pixels((200, 200), TF, ground, None, None) == (None, "none")


def test_shifted_keeps_alpha_and_clips() -> None:
    by = np.array([100.0, -100.0, 10.0])
    assert shifted((200, 50, 100, 217), by) == (255, 0, 110, 217)
    assert shifted(None, by) is None


def test_solve_render_interpolates_the_measured_samples() -> None:
    from three_dgeo_tiles.water.stage import solve_render

    samples = [
        {"colour": [61, 95, 115], "rendered": [96, 126, 147]},
        {"colour": [111, 106, 89], "rendered": [127, 133, 132]},
        {"colour": [105, 69, 3], "rendered": [126, 112, 38]},
        {"colour": [103, 62, 52], "rendered": [123, 104, 104]},
    ]
    base = solve_render(np.array([123.0, 109.0, 82.0]), samples)
    assert np.allclose(base, [103.0, 66.375, 3 + 44 / 66 * 49])
    # a measured sample maps back to its built colour; beyond the samples, clamped
    assert np.allclose(solve_render(np.array([96.0, 126.0, 147.0]), samples), [61, 95, 115])
    assert np.allclose(solve_render(np.array([0.0, 255.0, 0.0]), samples), [61, 106, 3])
    # a colour darker than every sample is lifted on all channels alike, so a dark green
    # lake does not turn olive (ADR 0097 amendment): (33, 47, 38) + 63 = (96, 110, 101)
    dark = solve_render(np.array([33.0, 47.0, 38.0]), samples)
    assert np.allclose(dark, [61, 62 + 6 / 8 * 7, 3 + 63 / 66 * 49])
    assert dark[1] > dark[0] and dark[2] > 40  # still green-blue, not olive (B was 3)


def test_solve_render_refuses_a_non_increasing_response() -> None:
    from three_dgeo_tiles.water.stage import solve_render

    bad = [
        {"colour": [10, 10, 10], "rendered": [50, 50, 50]},
        {"colour": [20, 20, 5], "rendered": [60, 60, 60]},
    ]
    with pytest.raises(ValueError, match="channel B"):
        solve_render(np.array([55.0, 55.0, 55.0]), bad)
