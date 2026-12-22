# SPDX-License-Identifier: AGPL-3.0-or-later
"""Procedural ground textures (ADR 0033), on synthetic data."""

from __future__ import annotations

import numpy as np
import shapely

from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.terrain.ground import (
    MATERIALS,
    above_ground,
    class_raster,
    contact_shadow,
    evidence,
    evidence_layers,
    fbm,
    fbm_grid,
    material_of,
    synthesise,
    upsample,
)

SPEC = load_style().section("ground")
BOUNDS = (1570000.0, 5190000.0, 1570064.0, 5190064.0)


def test_material_mapping_class_before_subtype() -> None:
    land = SPEC["land"]
    assert material_of("recreation", "pitch", land) == "grass"
    assert material_of("developed", "parking", land) == "asphalt"  # car parks (issue #31)
    assert material_of("transit", "parking_unpaved", land) == "gravel"
    assert material_of("developed", "something_new", land) == "paved"  # subtype fallback
    assert material_of("land", "island", land) is None


def test_class_raster_priority() -> None:
    big = shapely.box(*BOUNDS)
    park = shapely.box(1570000, 5190000, 1570032, 5190064)  # west half
    cls = class_raster([(park, "grass"), (big, "garden")], BOUNDS, 64, SPEC["priority"])
    assert (cls[:, :32] == MATERIALS.index("grass")).all()  # grass paints over garden
    assert (cls[:, 32:] == MATERIALS.index("garden")).all()
    assert (class_raster([], BOUNDS, 8, SPEC["priority"]) == 0).all()  # auto


def test_evidence_ignores_masked_pixels() -> None:
    rgb = np.full((64, 64, 3), 120, dtype=np.uint8)
    valid = np.ones((64, 64), dtype=bool)
    car = rgb.copy()
    car[30:34, 30:34] = (250, 20, 20)
    valid_car = valid.copy()
    valid_car[30:34, 30:34] = False
    a, _ = evidence(rgb, valid, 3.0)
    b, w = evidence(car, valid_car, 3.0)
    assert np.allclose(a, b, atol=1e-4) and w.min() > 0.5


def test_noise_grid_matches_pointwise_and_is_seamless() -> None:
    oc = [[6.0, 0.06], [1.5, 0.05], [0.4, 0.06]]
    xs = 1570000.0 + (np.arange(128) + 0.5) * 0.1
    ys = 5190012.8 - (np.arange(128) + 0.5) * 0.1
    gx, gy = np.meshgrid(xs, ys)
    whole = fbm_grid(xs, ys, oc, 5, 0.1)
    assert np.abs(whole - fbm(gx, gy, oc, 5, 0.1)).max() < 1e-6
    # A tile is a window of the same world-space field: no seam between neighbours.
    assert np.array_equal(fbm_grid(xs[64:], ys, oc, 5, 0.1), whole[:, 64:])
    assert fbm_grid(xs, ys, [[0.1, 0.5]], 5, 0.1).max() == 0  # finer than 2 px: dropped


def test_layover_band_around_tall_structures() -> None:
    h = np.zeros((200, 200), dtype=np.float32)
    h[90:110, 90:110] = 60.0  # a 60 m tower, 10 m square at 0.5 m
    up = above_ground(h, SPEC, 0.5)
    r = min(SPEC["layover_ratio"] * 60.0, SPEC["layover_max_m"]) / 0.5
    assert up[100, int(110 + r - 2)] and not up[100, int(110 + r + 3)]
    assert not above_ground(np.zeros((10, 10), dtype=np.float32), SPEC, 0.5).any()


def test_synthesise_splits_garden_by_greenness_and_is_deterministic() -> None:
    n = 48
    ortho = np.zeros((n, n, 3), dtype=np.uint8)
    ortho[:, : n // 2] = (70, 120, 50)  # lawn
    ortho[:, n // 2 :] = (150, 148, 145)  # driveway
    valid = np.ones((n, n), dtype=bool)
    layers = evidence_layers(ortho, valid, SPEC, 0.5)
    outer = (BOUNDS[0] - 4, BOUNDS[1] - 4, BOUNDS[0] - 4 + n * 0.5, BOUNDS[1] - 4 + n * 0.5)
    bounds = (BOUNDS[0], BOUNDS[1], BOUNDS[0] + 16, BOUNDS[1] + 16)
    ev = upsample(layers, outer, bounds, 64)
    cls = np.full((64, 64), MATERIALS.index("garden"), dtype=np.uint8)
    a = synthesise(ev, cls, bounds, SPEC, 0)
    assert np.array_equal(a, synthesise(ev, cls, bounds, SPEC, 0))
    assert not np.array_equal(a, synthesise(ev, cls, bounds, SPEC, 1))
    lawn, drive = (
        a[:, :8].astype(float).mean(axis=(0, 1)),
        a[:, -8:].astype(float).mean(axis=(0, 1)),
    )
    assert lawn[1] > lawn[0] + 20 and abs(drive[0] - drive[1]) < 15


def test_canopy_hillshade_lights_north_slopes() -> None:
    """#52: woodland ground is shaded by the DSM, sun from the north."""
    import numpy as np

    from three_dgeo_tiles.terrain.ground import hillshade

    flat = hillshade(np.full((8, 8), 50.0), 1.0)
    assert np.allclose(flat, 0.0)
    rows = np.arange(8, dtype=float)[:, None] * np.ones((1, 8))
    north_facing = hillshade(50.0 + rows, 1.0)  # higher to the south: faces north
    south_facing = hillshade(50.0 - rows, 1.0)
    assert north_facing.mean() > 0.1 > -0.1 > south_facing.mean()


def test_contact_shadow_at_a_wall_and_under_a_crown() -> None:
    """ADR 0110: about half the sky is hidden at the foot of a tall wall, all of it under
    a crown, none in the open; low things cast nothing."""
    res = 0.5
    ndsm = np.zeros((120, 120), dtype=np.float32)
    ndsm[:, :40] = 12.0  # a building along the west side
    ndsm[80:100, 80:100] = 1.6  # a parked car: below min_height_m
    hidden = contact_shadow(ndsm, {"strength": 0.4}, res)
    assert hidden.min() >= 0 and hidden.max() <= 1
    foot = hidden[60, 40]  # the first ground pixel beside the wall
    assert 0.3 < foot < 0.6
    assert hidden[60, 20] > 0.95  # inside the footprint (hidden by the building anyway)
    profile = hidden[60, 40:80]
    assert (np.diff(profile) <= 1e-6).all()  # fades away from the wall
    assert hidden[60, 70] < 0.02  # 15 m out: open ground
    assert hidden[90, 90] == 0  # nothing from the car
    assert contact_shadow(ndsm, {"strength": 0.4, "min_height_m": 1.0}, res)[90, 90] > 0
    crown = np.zeros((120, 120), dtype=np.float32)
    crown[40:80, 40:80] = 9.0  # a 20 m crown
    assert contact_shadow(crown, {"strength": 0.4}, res)[60, 60] > 0.95
    assert not contact_shadow(np.zeros((8, 8), np.float32), {"strength": 0.4}, res).any()
    one = contact_shadow(ndsm, {"strength": 0.4, "radii_m": [0.5]}, res)
    assert one[60, 44] < hidden[60, 44]  # one small radius: a tighter line


def test_style_schema_accepts_contact_shadow() -> None:
    import copy
    import json
    from pathlib import Path

    import jsonschema

    root = Path(__file__).resolve().parents[4] / "styles"
    schema = json.loads((root / "schema.json").read_text())
    doc = json.loads((root / "default.json").read_text())
    assert "contact_shadow" not in doc["ground"]  # off in the default style
    on = copy.deepcopy(doc)
    on["ground"]["contact_shadow"] = {"strength": 0.4, "radii_m": [0.5, 1.5, 4.0]}
    jsonschema.validate(on, schema)
    on["ground"]["contact_shadow"] = {"strength": 1.4}
    try:
        jsonschema.validate(on, schema)
    except jsonschema.ValidationError:
        return
    raise AssertionError("strength above 1 was accepted")
