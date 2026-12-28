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


# --- ADR 0115 step 3: sites without LiDAR -------------------------------------------

SPEC = {
    "storeys": {"1": 0.6, "2": 0.4},
    "storey_m": 3.0,
    "roof_forms": {"gable": 0.5, "hip": 0.3, "flat": 0.2},
    "pitch_deg": [20, 30],
}


def _rect(w: float, d: float, angle_deg: float, cx: float = 100.0, cy: float = 50.0):
    from shapely import affinity
    from shapely.geometry import box

    return affinity.translate(affinity.rotate(box(-w / 2, -d / 2, w / 2, d / 2), angle_deg), cx, cy)


def test_fit_rectangle_rotated() -> None:
    fit = tp.fit_rectangle(_rect(12.0, 8.0, 30.0))
    assert fit is not None
    assert sorted([fit.width_m, fit.depth_m]) == pytest.approx([8.0, 12.0])
    assert (fit.cx, fit.cy) == pytest.approx((100.0, 50.0))
    assert fit.rectangularity == pytest.approx(1.0)


def test_fit_rectangle_l_plan_and_rejects() -> None:
    from shapely.geometry import MultiPolygon, Polygon, box

    ell = Polygon([(0, 0), (10, 0), (10, 4), (4, 4), (4, 10), (0, 10)])
    fit = tp.fit_rectangle(ell)
    assert fit is not None and fit.rectangularity == pytest.approx(64 / 100)
    assert fit.rectangularity < tp.MIN_RECTANGULARITY
    court = box(0, 0, 10, 10).difference(box(3, 3, 7, 7))
    assert tp.fit_rectangle(court) is None
    assert tp.fit_rectangle(MultiPolygon([box(0, 0, 1, 1), box(3, 3, 4, 4)])) is None


def test_scaled_to_keeps_area() -> None:
    fit = tp.fit_rectangle(_rect(12.0, 8.0, 10.0))
    assert fit is not None
    s = fit.scaled_to(80.0)
    assert s.width_m * s.depth_m == pytest.approx(80.0)
    assert s.width_m / s.depth_m == pytest.approx(fit.width_m / fit.depth_m)


def test_draw_no_lidar_shares_and_determinism() -> None:
    draws = [
        tp.draw_no_lidar(SPEC, np.random.default_rng(i), np.random.default_rng(10_000 + i))
        for i in range(4000)
    ]
    storeys = np.mean([d.storeys == 1 for d in draws])
    forms = {f: np.mean([d.form == f for d in draws]) for f in ("gable", "hip", "flat")}
    assert storeys == pytest.approx(0.6, abs=0.03)
    assert forms == pytest.approx({"gable": 0.5, "hip": 0.3, "flat": 0.2}, abs=0.03)
    assert all(d.pitch_deg == 0.0 for d in draws if d.form == "flat")
    assert all(20.0 <= d.pitch_deg <= 30.0 for d in draws if d.form != "flat")
    again = tp.draw_no_lidar(SPEC, np.random.default_rng(7), np.random.default_rng(10_007))
    assert again == draws[7]


def test_draw_no_lidar_ignores_key_order() -> None:
    shuffled = {
        "storeys": {"2": 0.4, "1": 0.6},
        "storey_m": 3.0,
        "roof_forms": {"flat": 0.2, "hip": 0.3, "gable": 0.5},
        "pitch_deg": [30, 20],
    }
    for i in range(50):
        a = tp.draw_no_lidar(SPEC, np.random.default_rng(i), np.random.default_rng(i + 1))
        b = tp.draw_no_lidar(shuffled, np.random.default_rng(i), np.random.default_rng(i + 1))
        assert a == b


def test_draw_no_lidar_default_pitch() -> None:
    spec = {"storeys": {"1": 1}, "storey_m": 2.8, "roof_forms": {"gable": 1}}
    d = tp.draw_no_lidar(spec, np.random.default_rng(1), np.random.default_rng(2))
    assert tp.DEFAULT_PITCH_DEG[0] <= d.pitch_deg <= tp.DEFAULT_PITCH_DEG[1]


def test_template_eaves_neighbours_first() -> None:
    d = tp.NoLidarDraw(2, 3.0, "gable", 25.0)
    assert tp.template_eaves(d, None, 2.0) == pytest.approx(6.0)
    assert tp.template_eaves(d, 7.0, 2.0) == pytest.approx(6.0)
    assert tp.template_eaves(d, 2.0, 2.0) == pytest.approx(tp.MIN_EAVES_M)


@pytest.mark.parametrize("form", ["flat", "shed", "gable", "hip"])
def test_placed_solid_closed_and_on_footprint(form: str) -> None:
    fp = _rect(12.0, 8.0, 35.0)
    fit = tp.fit_rectangle(fp)
    assert fit is not None
    rise = tp.roof_rise(fit, form, 25.0)
    t = tp.placed_solid(fit, 20.0, 5.0, form, 25.0)
    local = tp.template(fit.width_m, fit.depth_m, 5.0, form, 25.0)
    assert t.walls[..., 2].min() == pytest.approx(20.0)
    assert t.height_m == pytest.approx(25.0 + rise)
    assert t.eaves_m == pytest.approx(25.0)
    # turning and moving keep the volume and the winding
    walls = t.walls - np.asarray([0.0, 0.0, 20.0])
    roof = t.roof - np.asarray([0.0, 0.0, 20.0])
    # the floor lies in z = 0, where it adds nothing to the divergence sum
    tri = np.concatenate([walls, roof])
    vol = float(np.einsum("ki,ki->", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6.0)
    assert vol == pytest.approx(tp.volume_m3(local), rel=1e-6)
    from shapely.geometry import MultiPoint

    hull = MultiPoint([tuple(p[:2]) for p in t.walls.reshape(-1, 3)]).convex_hull
    assert hull.symmetric_difference(fp).area == pytest.approx(0.0, abs=1e-6)


def test_placed_solid_rejects_other_forms() -> None:
    fit = tp.fit_rectangle(_rect(12.0, 8.0, 0.0))
    assert fit is not None
    with pytest.raises(tp.TemplateError):
        tp.placed_solid(fit, 0.0, 3.0, "mansard", 25.0)


def _closed_with(walls: np.ndarray, roof: np.ndarray, floor: np.ndarray) -> bool:
    tri = np.concatenate([walls, roof, floor])
    keys = np.round(tri / 1e-6).astype(np.int64)
    _, ids = np.unique(keys.reshape(-1, 3), axis=0, return_inverse=True)
    ids = np.asarray(ids).reshape(-1, 3)
    edges: dict[tuple[int, int], int] = {}
    for a, b, c in ids:
        for e in ((a, b), (b, c), (c, a)):
            edges[(int(e[0]), int(e[1]))] = edges.get((int(e[0]), int(e[1])), 0) + 1
    return all(n == 1 and edges.get((v, u)) == 1 for (u, v), n in edges.items())


@pytest.mark.parametrize("form", ["flat", "shed", "gable", "hip"])
@pytest.mark.parametrize("angle", [0.0, 17.0, 45.0, 90.0, 133.0])
@pytest.mark.parametrize(("w", "d"), [(12.0, 8.0), (9.0, 9.0)])
def test_placed_solid_closed_manifold_outward(form: str, angle: float, w: float, d: float) -> None:
    fit = tp.fit_rectangle(_rect(w, d, angle))
    assert fit is not None
    t = tp.placed_solid(fit, 12.5, 4.0, form, 30.0)
    floor = fit.floor(12.5)
    assert _closed_with(t.walls, t.roof, floor)  # every edge in exactly two faces, opposed
    tri = np.concatenate([t.walls, t.roof, floor]) - np.asarray([fit.cx, fit.cy, 12.5])
    vol = float(np.einsum("ki,ki->", tri[:, 0], np.cross(tri[:, 1], tri[:, 2])) / 6.0)
    local = tp.template(fit.width_m, fit.depth_m, 4.0, form, 30.0)
    assert vol == pytest.approx(tp.volume_m3(local), rel=1e-9)  # positive: outward
    centre = tri.reshape(-1, 3).mean(axis=0)
    normals = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    out = tri.mean(axis=1) - centre
    assert (np.einsum("ki,ki->k", normals, out) > 0).all()  # convex solid: each face outward


def test_overhang() -> None:
    from shapely.geometry import Polygon

    fit = tp.fit_rectangle(_rect(12.0, 8.0, 25.0))
    assert fit is not None and fit.overhang(_rect(12.0, 8.0, 25.0)) == pytest.approx(0.0, abs=1e-9)
    ell = Polygon([(0, 0), (10, 0), (10, 9), (9, 9), (9, 10), (0, 10)])  # a corner notch
    f2 = tp.fit_rectangle(ell)
    assert f2 is not None
    scaled = f2.scaled_to(ell.area)
    assert 0.0 < scaled.overhang(ell) < 0.02
    assert f2.overhang(ell) == pytest.approx(1 / 100)


def test_fit_is_canonical_on_ties() -> None:
    a = tp.fit_rectangle(_rect(9.0, 9.0, 0.0))
    b = tp.fit_rectangle(_rect(9.0, 9.0, 90.0))
    c = tp.fit_rectangle(_rect(12.0, 8.0, 180.0))
    assert a is not None and b is not None and c is not None
    assert 0.0 <= a.angle < math.pi and 0.0 <= b.angle < math.pi
    assert c.width_m >= c.depth_m and c.angle == pytest.approx(0.0, abs=1e-9)
    for f in (a, b, c):
        assert all(round(v, 9) == v for v in (f.cx, f.cy, f.angle, f.width_m, f.depth_m))


#: draw_no_lidar(SPEC) with PCG64 seeds 20261227 (storeys) and 20261228 (roof), as
#: Style.rng builds its generators.
PINNED = (2, 3.0, "hip", 27.50812833805604)


def test_draw_streams_pinned() -> None:
    """The same building seed gives the same draw in every run (pinned values)."""

    def rng(seed: int) -> np.random.Generator:
        return np.random.Generator(np.random.PCG64(seed))

    d = tp.draw_no_lidar(SPEC, rng(20261227), rng(20261228))
    assert d == tp.draw_no_lidar(SPEC, rng(20261227), rng(20261228))
    assert (d.storeys, d.storey_m, d.form) == PINNED[:3]
    assert d.pitch_deg == pytest.approx(PINNED[3], abs=1e-12)


@pytest.mark.parametrize(
    ("depth", "form", "key", "want", "fitted"),
    [
        (10.0, "gable", "", 38.0, False),  # rise 3.9 m: the pack's pitch
        (40.0, "gable", "", math.degrees(math.atan(6.0 / 20.0)), True),  # the Weil shop: ~16.7°
        (40.0, "hip", "", math.degrees(math.atan(6.0 / 20.0)), True),
        (40.0, "shed", "", math.degrees(math.atan(6.0 / 40.0)), True),  # a shed runs the depth
        (160.0, "gable", "", None, True),  # under 5°: flat
        (160.0, "gable", "farm_building", tp.MIN_FITTED_PITCH_DEG, True),  # a barn keeps 5°
        (40.0, "flat", "", 38.0, False),
    ],
)
def test_a_deep_footprint_keeps_its_form_with_a_lower_pitch(
    depth: float, form: str, key: str, want: float | None, fitted: bool
) -> None:
    fit = tp.fit_rectangle(_rect(depth * 1.5, depth, 0.0))
    assert fit is not None
    pitch, was = tp.fitted_pitch(fit, form, 38.0, key)
    assert was is fitted
    if want is None:
        assert pitch is None
    else:
        assert pitch == pytest.approx(want)
        if form != "flat":
            assert tp.roof_rise(fit, form, pitch) <= tp.MAX_RIDGE_RISE_M + 1e-9 or key
