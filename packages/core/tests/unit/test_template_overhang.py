# SPDX-License-Identifier: AGPL-3.0-or-later
"""Template roof overhangs (ADR 0115 amendment): eaves and verges past the walls."""

from __future__ import annotations

import math

import numpy as np
import pytest

from three_dgeo_tiles.buildings import templates as tpl


def _up(strips: np.ndarray) -> np.ndarray:
    return np.cross(strips[:, 1] - strips[:, 0], strips[:, 2] - strips[:, 0])[:, 2]


def test_a_gable_has_eaves_on_the_long_sides_and_verges_on_the_gables() -> None:
    t = tpl.template(10.0, 8.0, 6.0, "gable", 30.0)
    ov = tpl.overhang(t, 10.0, 8.0, 0.5)
    assert ov.kinds == ("eaves", "verge", "eaves", "verge")
    assert ov.overhang_m == (0.5, 0.5, 0.5, 0.5)
    assert (_up(ov.strips) > 0).all()  # they face up
    pts = ov.strips.reshape(-1, 3)
    assert pts[:, 0].max() == pytest.approx(5.5) and pts[:, 1].min() == pytest.approx(-4.5)
    # the eaves drop below the wall top along the roof plane
    assert pts[:, 2].min() == pytest.approx(6.0 - 0.5 * math.tan(math.radians(30.0)))
    # a verge stays at the gable's slope: the ridge end is carried out level
    ridge = pts[np.isclose(pts[:, 1], 0.0) & np.isclose(pts[:, 0], 5.5)]
    assert len(ridge) and np.allclose(ridge[:, 2], t.height_m)


def test_the_strips_add_exactly_the_ring_around_the_roof() -> None:
    t = tpl.template(10.0, 8.0, 6.0, "hip", 30.0)
    ov = tpl.overhang(t, 10.0, 8.0, 0.6)
    assert ov.kinds == ("eaves",) * 4
    s = ov.strips
    plan = (
        0.5
        * np.abs(
            (s[:, 1, 0] - s[:, 0, 0]) * (s[:, 2, 1] - s[:, 0, 1])
            - (s[:, 2, 0] - s[:, 0, 0]) * (s[:, 1, 1] - s[:, 0, 1])
        ).sum()
    )
    assert plan == pytest.approx(11.2 * 9.2 - 10.0 * 8.0)


def test_party_walls_flat_roofs_and_the_depth_limit() -> None:
    t = tpl.template(10.0, 8.0, 6.0, "gable", 30.0)
    ov = tpl.overhang(t, 10.0, 8.0, 0.5, party=(False, True, False, False))
    assert ov.kinds[1] == "party" and ov.overhang_m[1] == 0.0
    assert ov.strips.reshape(-1, 3)[:, 0].max() == pytest.approx(5.0)
    flat = tpl.overhang(tpl.template(10.0, 8.0, 6.0, "flat"), 10.0, 8.0, 0.5)
    assert len(flat.strips) == 0 and flat.kinds == ("none",) * 4
    deep = tpl.overhang(tpl.template(4.0, 3.0, 3.0, "gable", 40.0), 4.0, 3.0, 5.0)
    assert max(deep.overhang_m) == pytest.approx(1.0)  # a third of the 3 m depth
    assert tpl.overhang(t, 10.0, 8.0, 0.0).kinds == ("none",) * 4


def test_the_template_solid_is_unchanged_and_placed_strips_follow_the_fit() -> None:
    fit = tpl.RectFit(100.0, 200.0, math.radians(30.0), 10.0, 8.0, 1.0)
    solid = tpl.placed_solid(fit, 50.0, 6.0, "gable", 30.0)
    ov = tpl.placed_overhang(fit, 50.0, 6.0, "gable", 30.0, 0.5)
    local = tpl.overhang(tpl.template(10.0, 8.0, 6.0, "gable", 30.0), 10.0, 8.0, 0.5)
    assert ov.kinds == local.kinds and len(ov.strips) == len(local.strips)
    assert ov.strips[..., 2].max() == pytest.approx(solid.height_m)
    assert tpl.is_closed(tpl.template(10.0, 8.0, 6.0, "gable", 30.0))


@pytest.mark.parametrize("form", ["shed", "gable", "hip", "half_hip", "gambrel", "mansard"])
def test_every_pitched_form_gets_upward_strips(form: str) -> None:
    t = tpl.template(12.0, 7.0, 5.0, form, 35.0)
    ov = tpl.overhang(t, 12.0, 7.0, 0.4)
    assert len(ov.strips) and (_up(ov.strips) > 0).all()
    assert set(ov.kinds) <= {"eaves", "verge"}
