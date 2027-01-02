# SPDX-License-Identifier: AGPL-3.0-or-later
"""Steps on stairs (``transport.stairs``, register row 82)."""

from __future__ import annotations

from collections.abc import Callable
from itertools import pairwise
from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.surfaces import surface_height_at, triangulate
from three_dgeo_tiles.transport.stairs import step_mesh, steps_of

CFG = {
    "riser_m": 0.17, "max_riser_m": 0.25, "min_going_m": 0.25, "min_climb_m": 0.12,
    "max_tilt_m": 0.5,
}  # fmt: skip
WIDTH = 1.5


def _ramp(line: shapely.LineString, height: Callable[[Any], Any], slant: float = 0.0) -> Any:
    """A path along ``line``, as high as ``height`` of the distance along it."""
    area = shapely.buffer(line, WIDTH / 2, cap_style="flat", join_style="mitre")
    surf = triangulate(area, segment_m=0.5, steiner_m=0.5)
    s = shapely.line_locate_point(line, shapely.points(surf.xy))
    return area, np.column_stack([surf.xy, height(s) + slant * surf.xy[:, 1]]), surf.tris


def _straight(length: float) -> shapely.LineString:
    return shapely.LineString([(0, 0), (length, 0)])


@pytest.mark.parametrize("sign", [1, -1])
def test_a_flight_has_equal_risers_and_reaches_the_top(sign: int) -> None:
    line = _straight(6)
    _, xyz, tris = _ramp(line, lambda s: 10 + sign * 0.3 * s)
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    assert len(treads) == 11  # 1.8 m
    z = [t.z for t in treads][::sign]
    assert np.diff(z) == pytest.approx(1.8 / 11, abs=1e-6)
    assert z[-1] == pytest.approx(max(10, 10 + sign * 1.8), abs=1e-6)
    assert treads[0].start == pytest.approx(0) and treads[-1].end == pytest.approx(6)
    for a, b in pairwise(treads):
        assert a.end == pytest.approx(b.start)


def test_a_landing_stays_level() -> None:
    line = _straight(8)
    _, xyz, tris = _ramp(line, lambda s: 10 + 0.5 * np.clip(s, 0, 3) + 0.5 * np.clip(s - 5, 0, 3))
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    longest = max(treads, key=lambda t: t.end - t.start)
    assert longest.start < 3 and longest.end == pytest.approx(5, abs=0.11)
    assert longest.z == pytest.approx(11.5, abs=0.02)


def test_stairs_over_a_hump_go_up_and_down() -> None:
    line = _straight(10)
    _, xyz, tris = _ramp(line, lambda s: 11.5 - 0.3 * np.abs(s - 5))
    z = np.array([t.z for t in steps_of(line, xyz, tris, WIDTH, CFG)])
    top = int(np.argmax(z))
    assert 0 < top < len(z) - 1
    assert (np.diff(z[: top + 1]) > 0).all() and (np.diff(z[top + 1 :]) < 0).all()


def test_steep_stairs_keep_room_for_a_foot() -> None:
    line = _straight(3)
    _, xyz, tris = _ramp(line, lambda s: 10 + 0.9 * s)
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    assert min(t.end - t.start for t in treads) >= 0.25 - 1e-9
    assert 0.17 < treads[1].z - treads[0].z <= 0.25


def test_a_wall_gets_no_giant_steps() -> None:
    """Stairs in a quay wall at Basel: the ground model rises 4.5 m in about a metre."""
    line = _straight(12)
    area, xyz, tris = _ramp(line, lambda s: 10 + 4.5 * np.clip(s - 0.5, 0, 1))
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    z = np.array([10, *(t.z for t in treads)])
    assert np.diff(z).max() <= 0.25 + 1e-9
    assert z[-1] == pytest.approx(14.5, abs=1e-6)
    assert all(t.end > t.start for t in treads)
    top, top_tris, _, _ = step_mesh(area, line, treads, xyz, tris, WIDTH)
    mid = top[top_tris].mean(axis=1)
    above = mid[:, 2] - surface_height_at(xyz, tris, mid[:, 0], mid[:, 1])
    assert above.min() > -1e-6


def test_stairs_mapped_on_the_edge_of_a_wall_stay_a_ramp() -> None:
    """Auckland: the map puts some on a retaining wall, and the ramp tilts sideways."""
    line = _straight(6)
    _, xyz, tris = _ramp(line, lambda s: 10 + 0.3 * s, slant=0.8)
    assert steps_of(line, xyz, tris, WIDTH, CFG) == []


def test_a_jump_at_the_end_of_a_path_gets_no_steps() -> None:
    """Auckland: the ground model jumps a metre within the last few centimetres."""
    line = _straight(0.4)
    _, xyz, tris = _ramp(line, lambda s: 10 + 5 * s)
    assert steps_of(line, xyz, tris, WIDTH, CFG) == []


def test_level_ground_gets_no_steps() -> None:
    line = _straight(5)
    area, xyz, tris = _ramp(line, lambda s: 10 + 0.01 * s)
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    assert treads == []
    top, top_tris, side, side_tris = step_mesh(area, line, treads, xyz, tris, WIDTH)
    assert not len(top) + len(top_tris) + len(side) + len(side_tris)


@pytest.mark.parametrize(
    ("line", "slant"),
    [(_straight(6), 0.0), (_straight(6), 0.15), (shapely.LineString([(0, 0), (4, 0), (4, 4)]), 0)],
    ids=["straight", "across a slope", "round a corner"],
)
def test_the_ramp_never_comes_through(line: shapely.LineString, slant: float) -> None:
    """Level from side to side, over the whole path, and not below the ramp."""
    area, xyz, tris = _ramp(line, lambda s: 10 + 0.3 * s, slant)
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    top, top_tris, side, side_tris = step_mesh(area, line, treads, xyz, tris, WIDTH)
    p = top[top_tris]
    assert np.ptp(p[:, :, 2], axis=1).max() == pytest.approx(0)
    assert shapely.area(shapely.polygons(p[:, :, :2])).sum() == pytest.approx(area.area, rel=1e-3)
    mid = p.mean(axis=1)
    assert (mid[:, 2] - surface_height_at(xyz, tris, mid[:, 0], mid[:, 1])).min() > 0
    # every face goes down into the ramp, and looks away from its tread
    q = side[side_tris[:, :3]]
    low = side.reshape(-1, 4, 3)[:, :2]
    h = surface_height_at(xyz, tris, low[:, :, 0].ravel(), low[:, :, 1].ravel())
    ok = np.isfinite(h)
    assert (low[:, :, 2].ravel()[ok] < h[ok]).all()
    normal = np.cross(q[:, 1] - q[:, 0], q[:, 2] - q[:, 0])
    assert np.abs(normal[:, 2]).max() == pytest.approx(0, abs=1e-9)


def test_pieces_of_one_stairway_fit_together() -> None:
    """A tile edge cuts the stairs: both sides have the same treads."""
    line = _straight(6)
    area, xyz, tris = _ramp(line, lambda s: 10 + 0.3 * s)
    treads = steps_of(line, xyz, tris, WIDTH, CFG)
    whole = step_mesh(area, line, treads, xyz, tris, WIDTH)
    halves = [
        step_mesh(shapely.intersection(area, box), line, treads, xyz, tris, WIDTH)
        for box in (shapely.box(-1, -2, 3.33, 2), shapely.box(3.33, -2, 7, 2))
    ]

    def heights(m: Any) -> set[float]:
        return set(np.round(m[0][:, 2], 6))

    assert heights(halves[0]) | heights(halves[1]) == heights(whole)
    assert len(heights(halves[0]) & heights(halves[1])) == 1  # the tread that is cut
