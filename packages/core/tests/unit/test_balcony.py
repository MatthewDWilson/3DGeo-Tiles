# SPDX-License-Identifier: AGPL-3.0-or-later
"""Balconies on the street front (ADR 0139): pure geometry on synthetic walls."""

from __future__ import annotations

import numpy as np
import pytest
from shapely.geometry import box

from three_dgeo_tiles.buildings import balcony as bal
from three_dgeo_tiles.buildings import walls as w


def _wall(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> np.ndarray:
    """Two triangles of a vertical rectangle from (x0, y0) to (x1, y1), z0 to z1."""
    q = np.array([[x0, y0, z0], [x1, y1, z0], [x1, y1, z1], [x0, y0, z1]], dtype=float)
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def _box(length: float, depth: float, height: float) -> np.ndarray:
    """The four walls of a box, counter-clockwise, wound outwards."""
    return np.concatenate(
        [
            _wall(0, 0, length, 0, 0, height),
            _wall(length, 0, length, depth, 0, height),
            _wall(length, depth, 0, depth, 0, height),
            _wall(0, depth, 0, 0, 0, height),
        ]
    )


OPEN = {"form": "open", "colour": "#806040"}
ENCLOSED = {"form": "enclosed", "colour": "#2f5d3a"}


def _front_door(length: float) -> tuple[float, float, float, float]:
    """A door edge in the middle of the front wall (y = 0) of ``_box``."""
    return (length / 2 - 0.5, 0.0, length / 2 + 0.5, 0.0)


def _outward(tris: np.ndarray, lo: np.ndarray, hi: np.ndarray) -> bool:
    """Every triangle faces away from the middle of its own box ``lo``..``hi``."""
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    return bool((np.einsum("ki,ki->k", n, tris.mean(axis=1) - (lo + hi) / 2) > 0).all())


def test_front_face_is_the_one_the_door_sits_on() -> None:
    fit = w.fitted_wall_spans(_box(9.0, 7.0, 6.0), 0.0, 3.0, 3.0)
    assert fit is not None
    face = bal.front_face(fit, _front_door(9.0))
    assert face is not None and face.normal == pytest.approx((0.0, -1.0))
    assert bal.front_face(fit, (20.0, 20.0, 21.0, 20.0)) is None


def test_a_house_gets_one_open_balcony_over_the_door() -> None:
    # 9 m front with 3 m bays, two storeys of 3 m: a house.
    tris, st = bal.balcony_triangles(_box(9.0, 7.0, 6.0), 0.0, 3.0, 3.0, _front_door(9.0), OPEN)
    assert st["balconies"] == 1 and st["continuous"] == 0 and st["why_none"] is None
    assert len(tris) == bal.OPEN_TRIANGLES == st["triangles"]
    # over the door: the middle bay, at the first floor, out from the front wall
    assert tris[..., 0].min() == pytest.approx(4.5 - 1.2) and tris[..., 0].max() == pytest.approx(
        5.7
    )
    assert tris[..., 1].min() == pytest.approx(-bal.OPEN_DEPTH_HOUSE_M)
    assert tris[..., 1].max() == pytest.approx(0.0)
    assert tris[..., 2].min() == pytest.approx(3.0 - bal.SLAB_M)
    assert tris[..., 2].max() == pytest.approx(3.0 + bal.RAIL_M)


def test_a_block_gets_one_per_bay_per_upper_storey() -> None:
    walls = _box(15.0, 10.0, 12.0)  # 5 bays, 4 storeys
    tris, st = bal.balcony_triangles(walls, 0.0, 3.0, 3.0, _front_door(15.0), OPEN)
    assert st["balconies"] == 5 * 3 and len(tris) == 15 * bal.OPEN_TRIANGLES
    assert tris[..., 1].min() == pytest.approx(-bal.OPEN_DEPTH_BLOCK_M)
    floors = sorted({round(float(z), 3) for z in tris[..., 2].min(axis=1)})
    assert floors[0] == pytest.approx(3.0 - bal.SLAB_M)
    assert tris[..., 2].max() == pytest.approx(9.0 + bal.RAIL_M)


def test_enclosed_is_a_closed_box_a_bay_wide() -> None:
    tris, st = bal.balcony_triangles(_box(9.0, 7.0, 6.0), 0.0, 3.0, 3.0, _front_door(9.0), ENCLOSED)
    assert st["balconies"] == 1 and len(tris) == bal.ENCLOSED_TRIANGLES
    assert tris[..., 0].max() - tris[..., 0].min() == pytest.approx(3.0)
    assert tris[..., 1].min() == pytest.approx(-bal.ENCLOSED_DEPTH_M)
    assert tris[..., 2].min() == pytest.approx(3.0 + bal.ENCLOSED_SILL_M)
    assert tris[..., 2].max() == pytest.approx(6.0 - bal.ENCLOSED_HEAD_GAP_M)
    assert _outward(tris, tris.reshape(-1, 3).min(axis=0), tris.reshape(-1, 3).max(axis=0))
    # a wide bay is capped
    tris, _ = bal.balcony_triangles(
        _box(12.0, 7.0, 6.0), 0.0, 6.0, 3.0, _front_door(12.0), ENCLOSED
    )
    assert tris[..., 0].max() - tris[..., 0].min() == pytest.approx(bal.ENCLOSED_MAX_WIDTH_M)


def test_open_parts_face_outwards() -> None:
    fit = w.fitted_wall_spans(_box(9.0, 7.0, 6.0), 0.0, 3.0, 3.0)
    assert fit is not None
    face = bal.front_face(fit, _front_door(9.0))
    assert face is not None
    for sides in ("olrtb", "oit", "lrt"):
        tris = np.asarray(bal._prism(face, 1.0, 3.0, 0.2, 1.0, 3.0, 4.0, sides))
        lo = np.array([min(face.along[0] * 1.0, face.along[0] * 3.0), -1.0, 3.0])
        hi = np.array([max(face.along[0] * 1.0, face.along[0] * 3.0), -0.2, 4.0])
        assert len(tris) == 2 * len(sides) and _outward(tris, lo, hi)


def test_nothing_without_a_front_or_an_upper_storey() -> None:
    walls = _box(9.0, 7.0, 6.0)
    for door, spec, base_walls, why in (
        (None, OPEN, walls, "no door edge"),
        ((30.0, 30.0, 31.0, 30.0), OPEN, walls, "no front face"),
        (_front_door(9.0), OPEN, _box(9.0, 7.0, 3.0), "one storey"),
        (_front_door(9.0), OPEN, np.zeros((0, 3, 3)), "no wall"),
    ):
        tris, st = bal.balcony_triangles(base_walls, 0.0, 3.0, 3.0, door, spec)
        assert len(tris) == 0 and st["why_none"] == why and st["triangles"] == 0
    with pytest.raises(ValueError, match="unknown balcony form"):
        bal.balcony_triangles(walls, 0.0, 3.0, 3.0, _front_door(9.0), {"form": "loggia"})


def test_balconies_that_would_touch_a_neighbour_are_dropped() -> None:
    walls = _box(15.0, 10.0, 12.0)
    neighbour = box(0.0, -3.0, 4.0, -0.5)  # in front of the first bay and part of the second
    tris, st = bal.balcony_triangles(
        walls, 0.0, 3.0, 3.0, _front_door(15.0), OPEN, keep_clear=neighbour
    )
    assert st["dropped"] == 2 * 3 and st["balconies"] == 3 * 3
    assert tris[..., 0].min() > 4.0
    # all in the way: none
    _, st = bal.balcony_triangles(
        walls, 0.0, 3.0, 3.0, _front_door(15.0), OPEN, keep_clear=box(-1, -3, 16, -0.5)
    )
    assert st["balconies"] == 0 and st["why_none"] == "not clear"


def test_above_the_cap_one_slab_per_storey() -> None:
    walls = _box(60.0, 15.0, 45.0)  # 20 bays, 15 storeys: 280 balconies
    tris, st = bal.balcony_triangles(walls, 0.0, 3.0, 3.0, _front_door(60.0), OPEN)
    assert st["balconies"] == 0 and st["continuous"] == 14
    assert len(tris) == 14 * bal.OPEN_TRIANGLES <= bal.MAX_TRIANGLES
    assert tris[..., 0].min() == pytest.approx(bal.END_INSET_M)
    assert tris[..., 0].max() == pytest.approx(60.0 - bal.END_INSET_M)


def test_follows_a_turned_building() -> None:
    walls = _box(9.0, 7.0, 6.0)
    a = np.radians(37.0)
    c, s = np.cos(a), np.sin(a)
    turned = walls.copy()
    turned[..., 0] = c * walls[..., 0] - s * walls[..., 1] + 500.0
    turned[..., 1] = s * walls[..., 0] + c * walls[..., 1] - 200.0
    d = _front_door(9.0)
    door = (
        c * d[0] - s * d[1] + 500.0, s * d[0] + c * d[1] - 200.0,
        c * d[2] - s * d[3] + 500.0, s * d[2] + c * d[3] - 200.0,
    )  # fmt: skip
    t0, _ = bal.balcony_triangles(walls, 0.0, 3.0, 3.0, d, OPEN)
    t1, st = bal.balcony_triangles(turned, 0.0, 3.0, 3.0, door, OPEN)
    assert st["balconies"] == 1
    back = t1.copy()
    x, y = t1[..., 0] - 500.0, t1[..., 1] + 200.0
    back[..., 0], back[..., 1] = c * x + s * y, -s * x + c * y
    # the same balcony, whatever order the faces came in
    assert np.allclose(np.sort(back.reshape(-1, 3), axis=0), np.sort(t0.reshape(-1, 3), axis=0))


def test_the_stage_draws_them_only_for_a_building_that_drew_one(monkeypatch) -> None:
    from three_dgeo_tiles.buildings import stage

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, tf: np.asarray(xyz))
    origin = np.array([1000.0, 2000.0])
    walls = _box(9.0, 7.0, 6.0)  # the building's local frame
    wall = stage.WallTexture(None, 3.0, 3.0, (0.1, -0.1))  # type: ignore[arg-type]
    d = _front_door(9.0)
    row = {
        "feature_id": "building:1",
        "style_choices": {"balcony": {"form": "open", "colour": "#806040"}},
        "door_edge": (d[0] + 1000.0, d[1] + 2000.0, d[2] + 1000.0, d[3] + 2000.0),
    }
    assert stage.balcony_spec({"style_choices": '{"look": "a"}'}) is None
    assert stage.balcony_spec(row) == {"form": "open", "colour": "#806040"}
    stats: list[dict] = []
    args = (walls, origin, 0.0, wall, None, None, None)
    assert stage._balcony_parts({"feature_id": "b", "style_choices": {}}, *args, stats) is None
    assert stage._balcony_parts(row, *args, None) is None and stats == []  # far tiles
    pos, nrm, col = stage._balcony_parts(row, *args, stats)
    assert len(pos) == len(nrm) == len(col) == 3 * bal.OPEN_TRIANGLES
    assert stats == [
        {
            "feature_id": "building:1",
            "form": "open",
            "balconies": 1,
            "continuous": 0,
            "dropped": 0,
            "triangles": bal.OPEN_TRIANGLES,
            "why_none": None,
        }
    ]
    # back in the region's coordinates, on the front wall, in the recorded colour
    assert pos[:, 0].min() == pytest.approx(1003.3) and pos[:, 1].max() == pytest.approx(2000.0)
    assert (col == [0x80, 0x60, 0x40, 255]).all()
    assert np.allclose(np.linalg.norm(nrm, axis=1), 1.0)
    # a neighbour in front of it, given in the region's coordinates
    blocked = {**row, "_balcony_clear": box(1000.0, 1997.0, 1009.0, 1999.5)}
    assert stage._balcony_parts(blocked, *args, stats) is None
    assert stats[-1]["dropped"] == 1 and stats[-1]["why_none"] == "not clear"
    # no door edge: none, and the QA says why
    assert stage._balcony_parts({**row, "door_edge": None}, *args, stats) is None
    assert stats[-1]["why_none"] == "no door edge"
    assert stage._balcony_parts({**row, "_official": True}, *args, stats) is None
