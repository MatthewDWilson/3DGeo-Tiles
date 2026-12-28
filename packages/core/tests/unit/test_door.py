# SPDX-License-Identifier: AGPL-3.0-or-later
"""The door on its fitted wall face, with a plain surround (ADR 0143 amendment)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.buildings import door
from three_dgeo_tiles.buildings import walls as w


def _wall(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> np.ndarray:
    q = np.array([[x0, y0, z0], [x1, y1, z0], [x1, y1, z1], [x0, y0, z1]], dtype=float)
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def _box(length: float, depth: float, height: float, y: float = 0.0) -> np.ndarray:
    """The four walls of a box, counter-clockwise, wound outwards; the front is at y."""
    return np.concatenate(
        [
            _wall(0, y, length, y, 0, height),
            _wall(length, y, length, y + depth, 0, height),
            _wall(length, y + depth, 0, y + depth, 0, height),
            _wall(0, y + depth, 0, y, 0, height),
        ]
    )


def _make(walls: np.ndarray, at: float, edge_y: float = 0.0, **kw: float):
    args = {"ground": 0.0, "width": 1.0, "height": 2.1, "offset": 0.05, **kw}
    return door.door_on_face(
        walls, 0.0, 3.0, 3.0, (at - 0.5, edge_y, at + 0.5, edge_y),
        args["ground"], args["width"], args["height"], args["offset"], cfg=w.DEFAULTS,
    )  # fmt: skip


def _faces_out(tris: np.ndarray) -> bool:
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    return bool((n[:, 1] < 0).all())  # the front faces -y


def test_the_door_stands_on_the_wall_not_on_the_footprint_edge() -> None:
    # the measured wall is 0.4 m behind the mapped edge (y = 0)
    got = _make(_box(12.0, 7.0, 6.0, y=0.4), at=6.0)
    assert got is not None
    leaf, surround = got
    assert leaf.shape == (2, 3, 3) and surround.shape == (2, 3, 3)
    proud = door.SURROUND_PROUD_M + door.DOOR_PROUD_M
    assert leaf[..., 1] == pytest.approx(0.4 - proud)  # proud of the wall, not at y = 0
    assert surround[..., 1] == pytest.approx(0.4 - door.SURROUND_PROUD_M)
    assert _faces_out(leaf) and _faces_out(surround)
    assert leaf[..., 0].min() == pytest.approx(5.5) and leaf[..., 0].max() == pytest.approx(6.5)
    assert leaf[..., 2].min() == 0.0 and leaf[..., 2].max() == pytest.approx(2.1)


def test_the_surround_covers_the_wall_beside_and_above_the_door() -> None:
    leaf, surround = _make(_box(12.0, 7.0, 6.0), at=6.0)  # type: ignore[misc]
    assert surround[..., 0].min() == pytest.approx(5.5 - door.SURROUND_SIDE_M)
    assert surround[..., 0].max() == pytest.approx(6.5 + door.SURROUND_SIDE_M)
    assert surround[..., 2].max() == pytest.approx(2.1 + door.SURROUND_TOP_M)
    assert surround[..., 2].min() == 0.0
    # the door is in front of its surround
    assert leaf[..., 1].max() < surround[..., 1].min()
    # on a low wall the surround stops at the wall's top
    _, low = _make(_box(12.0, 7.0, 2.3), at=6.0, height=2.1)  # type: ignore[misc]
    assert low[..., 2].max() == pytest.approx(2.3)


def test_the_door_and_surround_stay_on_the_face() -> None:
    leaf, surround = _make(_box(12.0, 7.0, 6.0), at=0.2)  # type: ignore[misc]
    assert leaf[..., 0].min() == pytest.approx(door.END_GAP_M)
    assert surround[..., 0].min() == pytest.approx(0.0)
    # a door on sloping ground: the surround reaches down to the wall's base
    leaf, surround = _make(_box(12.0, 7.0, 6.0), at=6.0, ground=0.6)  # type: ignore[misc]
    assert leaf[..., 2].min() == pytest.approx(0.6) and surround[..., 2].min() == 0.0


def test_no_face_no_door_here() -> None:
    # the edge is 2 m from any wall: the caller keeps the footprint-edge door
    assert _make(_box(12.0, 7.0, 6.0, y=2.0), at=6.0) is None
    assert (
        door.door_on_face(
            np.zeros((0, 3, 3)),
            0.0,
            3.0,
            3.0,
            (5.5, 0, 6.5, 0),
            0.0,
            1.0,
            2.1,
            0.05,
            cfg=w.DEFAULTS,
        )
        is None
    )
