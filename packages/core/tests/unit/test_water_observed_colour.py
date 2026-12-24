"""Hub #24 item 3: water bodies tinted towards their colour in the imagery."""

import numpy as np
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


def test_solve_render_inverts_the_measured_response() -> None:
    from three_dgeo_tiles.water.stage import solve_render

    gain, offset = [0.884, 0.848, 1.66], [0.0796, 0.1158, 0.0319]
    base = solve_render(np.array([123.0, 109.0, 82.0]), gain, offset)
    lin = (base / 255) ** 2.2
    rendered = 255 * (np.asarray(gain) * lin + np.asarray(offset)) ** (1 / 2.2)
    assert np.allclose(rendered, [123, 109, 82], atol=0.5)
    dark = solve_render(np.array([5.0, 5.0, 5.0]), gain, offset)  # below the offset
    assert (dark == 0).all()
