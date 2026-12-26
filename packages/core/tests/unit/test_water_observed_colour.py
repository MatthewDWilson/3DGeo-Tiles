"""Hub #24 item 3: water bodies tinted towards their colour in the imagery."""

import numpy as np
import pytest
import shapely
from rasterio.transform import from_origin

from three_dgeo_tiles.water.stage import observed_colour, shifted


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
    tf = from_origin(0.0, 200.0, 1.0, 1.0)
    poly = shapely.box(0, 0, 200, 200)
    rgb, n = observed_colour(poly, img, tf, 30.0, 200, 100)
    assert rgb == (120, 95, 60)
    assert 0 < n < 140 * 140


def test_too_few_pixels_or_no_imagery_keeps_the_style() -> None:
    tf = from_origin(0.0, 200.0, 1.0, 1.0)
    small = shapely.box(10, 10, 15, 15)
    assert observed_colour(small, _img((1, 2, 3)), tf, 30.0, 200, 100)[0] is None
    assert observed_colour(small, None, None, 30.0, 200, 1) == (None, 0)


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
