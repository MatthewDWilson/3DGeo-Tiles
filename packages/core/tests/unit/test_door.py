# SPDX-License-Identifier: AGPL-3.0-or-later
"""The door in a window bay of its fitted wall face (ADR 0143 amendment)."""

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


def _place(walls: np.ndarray, at: float, edge_y: float = 0.0, pattern: str = "punched"):
    fit = door.fit_of(walls, 0.0, 3.0, 3.0, w.DEFAULTS)
    return door.place(fit, (at - 0.5, edge_y, at + 0.5, edge_y), 1.0, pattern)


def _faces_out(tris: np.ndarray) -> bool:
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    return bool((n[:, 1] < 0).all())  # the front faces -y


def test_the_door_stands_in_the_middle_of_the_bay_that_holds_the_edges_middle() -> None:
    # a 12 m face has four 3 m bays; the edge's middle at 6.4 m is in the third
    p = _place(_box(12.0, 7.0, 6.0), at=6.4)
    assert p is not None and not p.glass
    assert (p.bay0, p.bay1) == pytest.approx((6.0, 9.0))
    assert p.centre == pytest.approx(7.5) and p.width == pytest.approx(1.0)
    # wherever in the bay the edge's middle falls, the door is in the bay's middle
    for at in (6.01, 7.5, 8.99):
        assert _place(_box(12.0, 7.0, 6.0), at=at).centre == pytest.approx(7.5)
    # past the face's end: the end bay
    assert _place(_box(12.0, 7.0, 6.0), at=0.0).centre == pytest.approx(1.5)


def test_the_door_stands_on_the_wall_not_on_the_footprint_edge() -> None:
    # the measured wall is 0.4 m behind the mapped edge (y = 0)
    p = _place(_box(12.0, 7.0, 6.0, y=0.4), at=6.4)
    leaf, part = door.door_triangles(p, 0.0, 2.1, 0.05)
    assert leaf.shape == (2, 3, 3) and (part == 0).all() and _faces_out(leaf)
    assert leaf[..., 1] == pytest.approx(0.4 - door.PANEL_PROUD_M - door.DOOR_PROUD_M)
    assert leaf[..., 0].min() == pytest.approx(7.0) and leaf[..., 0].max() == pytest.approx(8.0)
    assert leaf[..., 2].min() == 0.0 and leaf[..., 2].max() == pytest.approx(2.1)
    # on sloping ground the door starts at its own foot
    leaf, _ = door.door_triangles(p, 0.6, 2.1, 0.05)
    assert leaf[..., 2].min() == pytest.approx(0.6) and leaf[..., 2].max() == pytest.approx(2.7)


def test_the_doors_bay_is_plain_wall_for_the_ground_storey_only() -> None:
    p = _place(_box(12.0, 7.0, 6.0), at=6.4)
    panel, uv = door.bay_panel(p, 0.6, 0.0, 3.0)
    assert panel.shape == (2, 3, 3) and uv.shape == (2, 3, 2) and _faces_out(panel)
    # the whole bay, from the wall's base to the head of the ground storey
    assert panel[..., 0].min() == pytest.approx(6.0) and panel[..., 0].max() == pytest.approx(9.0)
    assert panel[..., 2].min() == 0.0 and panel[..., 2].max() == pytest.approx(3.0)
    # behind the door, in front of the wall
    leaf, _ = door.door_triangles(p, 0.6, 2.1, 0.05)
    assert leaf[..., 1].max() < panel[..., 1].min() < 0.0
    # the wall's own texture, from the part of the storey below the window sill
    # (the mesh's v is the texture's negated)
    assert uv[..., 0].min() == pytest.approx(0.0) and uv[..., 0].max() == pytest.approx(1.0)
    assert uv[..., 1].max() == pytest.approx(0.0)
    assert uv[..., 1].min() == pytest.approx(-door.PLAIN_V) and door.PLAIN_V < 0.27
    # on a low wall the panel stops at the wall's top
    low, _ = door.bay_panel(_place(_box(12.0, 7.0, 2.4), at=6.4), 0.0, 0.0, 3.0)
    assert low[..., 2].max() == pytest.approx(2.4)


def test_a_glazed_front_gets_a_glass_double_door() -> None:
    p = _place(_box(12.0, 7.0, 6.0), at=6.4, pattern="glazed")
    assert p is not None and p.glass
    assert p.centre == pytest.approx(7.5) and p.width == pytest.approx(door.DOUBLE_WIDTH_M)
    tris, part = door.door_triangles(p, 0.0, 2.1, 0.05)
    assert tris.shape == (6, 3, 3) and part.tolist() == [0, 0, 0, 0, 1, 1]
    assert _faces_out(tris)
    glass, frame = tris[part == 0], tris[part == 1]
    assert frame[..., 0].min() == pytest.approx(6.6) and frame[..., 0].max() == pytest.approx(8.4)
    assert frame[..., 2].max() == pytest.approx(door.DOUBLE_HEIGHT_M)
    # two leaves, each a pane inside its frame, meeting on the bay's middle mullion
    left, right = glass[:2], glass[2:]
    f = door.LEAF_FRAME_M
    assert left[..., 0].min() == pytest.approx(6.6 + f)
    assert left[..., 0].max() == pytest.approx(7.5 - f)
    assert right[..., 0].min() == pytest.approx(7.5 + f)
    assert right[..., 0].max() == pytest.approx(8.4 - f)
    assert glass[..., 2].min() == pytest.approx(f)
    assert glass[..., 1].max() < frame[..., 1].min()  # the glass in front of its frame


def test_glass_and_frame_take_the_glazings_tones() -> None:
    glass, frame = door.glass_colours((200, 200, 200, 255), 0.6)
    # the texture's values as linear light, since the door has no texture of its own
    assert frame == (round(200 * door._linear(0.86)),) * 3 + (255,)
    assert glass[1] == round(200 * door._linear(1 - 0.9 * 0.6))
    assert glass[3] == 255 and glass[0] < glass[1] < glass[2] < frame[0]  # dark, cool
    assert door._linear(1.0) == pytest.approx(1.0) and door._linear(0.0) == 0.0


def test_a_narrow_bay_makes_the_door_narrower() -> None:
    # a 1.6 m face: one bay; a double door cannot be 1.8 m there
    walls = _box(1.6, 7.0, 6.0)
    p = _place(walls, at=0.8, pattern="glazed")
    assert p is not None and p.width == pytest.approx(1.6 - 2 * door.BAY_GAP_M)
    assert p.centre == pytest.approx(0.8)


def test_no_face_or_no_bay_no_door_here() -> None:
    # the edge is 2 m from any wall: the caller keeps the footprint-edge door
    assert _place(_box(12.0, 7.0, 6.0, y=2.0), at=6.0) is None
    assert door.place(None, (5.5, 0.0, 6.5, 0.0), 1.0) is None
    assert door.fit_of(np.zeros((0, 3, 3)), 0.0, 3.0, 3.0, w.DEFAULTS) is None


def _stepped(length: float, low: float, high: float, step_at: float) -> np.ndarray:
    """A front (y = 0) whose top is ``low`` up to ``step_at`` and ``high`` beyond, with
    the other three walls of a box ``high`` tall."""
    return np.concatenate(
        [
            _wall(0, 0, step_at, 0, 0, low),
            _wall(step_at, 0, length, 0, 0, high),
            _wall(length, 0, length, 7.0, 0, high),
            _wall(length, 7.0, 0, 7.0, 0, high),
            _wall(0, 7.0, 0, 0, 0, high),
        ]
    )


def test_the_door_moves_to_a_bay_where_it_is_on_the_wall() -> None:
    """The review agent's finding on #271: a measured wall can be low or stepped, and
    the face's extent is only its outline's box. The door must stand on the wall."""
    # a 12 m front, 1.5 m high for its first 6 m and 6 m high beyond: four 3 m bays
    walls = _stepped(12.0, 1.5, 6.0, 6.0)
    fit = door.fit_of(walls, 0.0, 3.0, 3.0, w.DEFAULTS)
    edge = (4.0, 0.0, 5.0, 0.0)  # its middle is in the second bay, on the low part
    assert door.place(fit, edge, 1.0).centre == pytest.approx(4.5)  # the box alone
    p = door.place(fit, edge, 1.0, walls=walls, ground=0.0, height=2.1)
    assert p is not None and p.centre == pytest.approx(7.5)  # the nearest bay that fits
    # a door taller than any part of the wall: none, and the caller keeps the old place
    low = _stepped(12.0, 1.5, 1.8, 6.0)
    fit = door.fit_of(low, 0.0, 3.0, 3.0, w.DEFAULTS)
    assert door.place(fit, edge, 1.0, walls=low, ground=0.0, height=2.1) is None
    # ground at the door below the wall's foot (the review agent's case): still placed
    fit = door.fit_of(walls, 0.0, 3.0, 3.0, w.DEFAULTS)
    p = door.place(fit, edge, 1.0, walls=walls, ground=-0.3, height=2.1)
    assert p is not None and p.centre == pytest.approx(7.5)
    # on a flat-topped wall nothing changes
    box = _box(12.0, 7.0, 6.0)
    fit = door.fit_of(box, 0.0, 3.0, 3.0, w.DEFAULTS)
    assert door.place(fit, edge, 1.0, walls=box, ground=0.0, height=2.1).centre == pytest.approx(
        4.5
    )


def test_the_plain_bay_keeps_to_the_walls_own_shape() -> None:
    # a 9 m front under a single slope: 1.2 m high at one end, 5 m at the other
    ring = [(0.0, 0.0), (9.0, 0.0), (9.0, 5.0), (0.0, 1.2)]
    pts = np.array([[x, 0.0, z] for x, z in ring])
    front = np.stack([pts[[0, 1, 2]], pts[[0, 2, 3]]])
    walls = np.concatenate([front, _box(9.0, 7.0, 5.0)[2:]])
    fit = door.fit_of(walls, 0.0, 3.0, 3.0, w.DEFAULTS)

    def roof(x: np.ndarray) -> np.ndarray:
        return 1.2 + 3.8 / 9.0 * x

    # the door's own bay (0 to 3 m) is too low for it: the next one
    p = door.place(fit, (0.5, 0.0, 1.5, 0.0), 1.0, walls=walls, ground=0.0, height=2.1)
    assert p is not None and (p.bay0, p.bay1) == pytest.approx((3.0, 6.0))
    panel, uv = door.bay_panel(p, 0.0, 0.0, 3.0, walls=walls, door_top=2.1)
    assert len(panel) and len(uv) == len(panel) and _faces_out(panel)
    # every corner is on the wall, and the bay is covered from side to side
    x, z = panel[..., 0].ravel(), panel[..., 2].ravel()
    assert (z <= roof(x) + 1e-6).all() and z.max() == pytest.approx(3.0)
    assert x.min() == pytest.approx(3.0) and x.max() == pytest.approx(6.0)
    assert panel[..., 1] == pytest.approx(-door.PANEL_PROUD_M)
    # a rectangle would have reached past the roof line at the bay's low side
    rect, _ = door.bay_panel(p, 0.0, 0.0, 3.0, door_top=2.1)
    assert rect[..., 2].max() == pytest.approx(3.0)
    assert rect[..., 2].max() > roof(np.array([3.0]))[0]

    def area(t: np.ndarray) -> float:
        return (
            float(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum()) / 2
        )

    assert area(panel) < area(rect)
    # the texture coordinates stay in the bay's cell, below the window
    assert uv[..., 0].min() >= -1e-9 and uv[..., 0].max() <= 1 + 1e-9
    assert uv[..., 1].min() >= -door.PLAIN_V - 1e-9 and uv[..., 1].max() <= 1e-9
    # the plain bay reaches above a door that is taller than the fit's ground storey
    box = _box(9.0, 7.0, 6.0)
    p = door.place(door.fit_of(box, 0.0, 3.0, 3.0, w.DEFAULTS), (4.0, 0.0, 5.0, 0.0), 1.0)
    tall, _ = door.bay_panel(p, 0.0, 0.0, 1.8, walls=box, door_top=2.1)
    assert tall[..., 2].max() == pytest.approx(2.1 + door.PANEL_OVER_DOOR_M)


def test_a_door_too_close_to_its_wall_takes_the_next_colour_that_is_not() -> None:
    """Review on #327: a door almost the colour of its wall is not seen."""
    palette = [{"colour": c, "weight": 1} for c in ("#f2f0ea", "#eeeeee", "#243a55", "#7a2a26")]
    assert door.colour_difference("#000000", "#ffffff") == pytest.approx(100.0, abs=0.1)
    assert door.colour_difference("#f2f0ea", "#f2f0ea") == 0.0
    # clear of the wall: kept
    assert door.colour_clear_of_wall("#243a55", "#f0ede6", palette) == "#243a55"
    # a white door on an off-white wall: the next in the palette is as pale, so the one after
    assert door.colour_difference("#f2f0ea", "#f0ede6") < door.MIN_WALL_CONTRAST
    assert door.colour_clear_of_wall("#f2f0ea", "#f0ede6", palette) == "#243a55"
    # the last of the palette goes round to the first
    assert door.colour_clear_of_wall("#7a2a26", "#7c2c28", palette) == "#f2f0ea"
    # none far enough: the furthest; a one-colour palette keeps its colour
    pale = palette[:2]
    assert door.colour_clear_of_wall("#f2f0ea", "#f0f0f0", pale) in {"#f2f0ea", "#eeeeee"}
    assert door.colour_clear_of_wall("#f2f0ea", "#f2f0ea", pale[:1]) == "#f2f0ea"
