# SPDX-License-Identifier: AGPL-3.0-or-later
"""Template building shapes (ADR 0115): closed, wound outwards, the right volume."""

from __future__ import annotations

import math

import numpy as np
import pytest

from three_dgeo_tiles.buildings import templates as tp


def expected_volume(w: float, d: float, e: float, form: str, pitch: float) -> float:
    long_, short = max(w, d), min(w, d)
    box = w * d * e
    if form == "flat":
        return box
    if form == "shed":
        return box + w * d * tp.rise_m(short, pitch) / 2
    rise = tp.rise_m(short / 2, pitch)
    if form == "gable":
        return box + long_ * short * rise / 2
    # hip: a gable prism over the ridge plus two half-pyramids
    ridge = long_ - short
    return box + ridge * short * rise / 2 + short * short * rise / 3


@pytest.mark.parametrize("form", ["flat", "shed", "gable", "hip"])
@pytest.mark.parametrize(("w", "d"), [(12.0, 8.0), (8.0, 12.0), (9.0, 9.0)])
def test_closed_outward_and_volume(form: str, w: float, d: float) -> None:
    t = tp.template(w, d, 3.0, form, 30.0)
    assert tp.is_closed(t)
    assert tp.volume_m3(t) == pytest.approx(expected_volume(w, d, 3.0, form, 30.0))
    assert t.walls[..., 2].min() == 0.0
    assert np.abs(t.walls[..., 0]).max() == pytest.approx(w / 2)
    assert np.abs(t.walls[..., 1]).max() == pytest.approx(d / 2)


def test_heights() -> None:
    assert tp.template(10, 6, 2.7, "flat").height_m == 2.7
    assert tp.template(10, 6, 2.7, "gable", 45).height_m == pytest.approx(2.7 + 3.0)
    assert tp.template(6, 10, 2.7, "hip", 45).height_m == pytest.approx(2.7 + 3.0)
    assert tp.template(10, 6, 2.7, "shed", 45).height_m == pytest.approx(2.7 + 6.0)
    assert tp.rise_m(1.0, 45) == pytest.approx(math.tan(math.pi / 4))


def test_roof_faces_up_and_walls_are_vertical() -> None:
    for form in tp.ROOF_FORMS:
        t = tp.template(12, 8, 3, form, 25)
        n = np.cross(t.roof[:, 1] - t.roof[:, 0], t.roof[:, 2] - t.roof[:, 0])
        assert (n[:, 2] > 0).all(), form
        w = np.cross(t.walls[:, 1] - t.walls[:, 0], t.walls[:, 2] - t.walls[:, 0])
        assert np.abs(w[:, 2]).max() < 1e-9, form


@pytest.mark.parametrize(
    "args",
    [(0, 8, 3, "gable", 25), (12, 8, 0, "gable", 25), (12, 8, 3, "dome", 25),
     (12, 8, 3, "gable", 0), (12, 8, 3, "hip", 80)],
)  # fmt: skip
def test_bad_arguments(args: tuple) -> None:
    with pytest.raises(tp.TemplateError):
        tp.template(*args)


def test_box_is_closed_and_wound_outwards() -> None:
    b = tp.box(0, 1, 0, 2, 0, 3)
    volume = float(np.einsum("ki,ki->", b[:, 0], np.cross(b[:, 1], b[:, 2])) / 6.0)
    assert volume == pytest.approx(6.0)


@pytest.mark.parametrize(("plan", "count"), [("rect", 1), ("L", 2), ("T", 2), ("U", 3)])
def test_plan_blocks(plan: str, count: int) -> None:
    blocks = tp.plan_blocks(16.0, 9.0, plan, None if plan == "rect" else (5.0, 4.0))
    assert len(blocks) == count
    assert blocks[0] == (0.0, 0.0, 16.0, 9.0)
    for cx, cy, w, d in blocks[1:]:
        assert w == 5.0
        assert cy - d / 2 == pytest.approx(-(4.5 + 4.0))  # stands 4 m out of the front
        assert cy + d / 2 == pytest.approx(0.0)  # and runs back to the centre line
        assert abs(cx) + w / 2 <= 8.0 + 1e-9


def test_front_span_is_the_wall_no_wing_covers() -> None:
    assert tp.front_span(16.0) == (-8.0, 8.0)
    assert tp.front_span(16.0, "L", (5.0, 4.0)) == (-3.0, 8.0)
    assert tp.front_span(16.0, "T", (5.0, 4.0)) == (2.5, 8.0)
    assert tp.front_span(16.0, "U", (5.0, 4.0)) == (-3.0, 3.0)


def test_plan_blocks_refuses_bad_plans() -> None:
    with pytest.raises(tp.TemplateError):
        tp.plan_blocks(16.0, 9.0, "H")
    with pytest.raises(tp.TemplateError):
        tp.plan_blocks(16.0, 9.0, "U", (9.0, 4.0))


@pytest.mark.parametrize("form", ["half_hip", "gambrel", "mansard"])
@pytest.mark.parametrize(("w", "d"), [(14.0, 8.0), (8.0, 14.0), (9.0, 9.0)])
def test_more_roof_forms_are_closed_solids(form: str, w: float, d: float) -> None:
    pitch = {"half_hip": 40.0, "gambrel": 60.0, "mansard": 70.0}[form]
    t = tp.template(w, d, 5.4, form, pitch)
    assert tp.is_closed(t)
    assert tp.volume_m3(t) > w * d * 5.4
    assert t.height_m > t.eaves_m


def test_sawtooth_adds_volume_and_upright_faces() -> None:
    t = tp.template(24.0, 12.0, 6.0, "sawtooth", 25.0)
    assert tp.volume_m3(t) > 24.0 * 12.0 * 6.0
    assert len(t.roof) == 2 * 3  # three teeth
