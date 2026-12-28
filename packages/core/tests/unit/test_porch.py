# SPDX-License-Identifier: AGPL-3.0-or-later
"""Porches at the door (ADR 0143): the geometry, the look's record and the wiring."""

from __future__ import annotations

import numpy as np
import pytest
from shapely.geometry import box

from three_dgeo_tiles.buildings import looks_colour, porch
from three_dgeo_tiles.buildings import walls as w


def _wall(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> np.ndarray:
    q = np.array([[x0, y0, z0], [x1, y1, z0], [x1, y1, z1], [x0, y0, z1]], dtype=float)
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def _box(length: float, depth: float, height: float) -> np.ndarray:
    """The four walls of a box, counter-clockwise, wound outwards; the front is y = 0."""
    return np.concatenate(
        [
            _wall(0, 0, length, 0, 0, height),
            _wall(length, 0, length, depth, 0, height),
            _wall(length, depth, 0, depth, 0, height),
            _wall(0, depth, 0, 0, 0, height),
        ]
    )


def _door(at: float) -> tuple[float, float, float, float]:
    return (at - 0.5, 0.0, at + 0.5, 0.0)


def _make(spec: dict, length: float = 12.0, height: float = 6.0, at: float = 6.0, **kw):
    return porch.porch_triangles(
        _box(length, 7.0, height), 0.0, 3.0, 3.0, _door(at), spec, cfg=w.DEFAULTS, **kw
    )


def _outward(tris: np.ndarray) -> bool:
    """Every triangle of a set of boxes faces away from the middle of its own box: here
    checked through the slab alone, whose box is the first ten triangles."""
    slab = tris[:10]
    c = slab.reshape(-1, 3).mean(axis=0)
    n = np.cross(slab[:, 1] - slab[:, 0], slab[:, 2] - slab[:, 0])
    return bool((np.einsum("ij,ij->i", n, slab.mean(axis=1) - c) > 0).all())


def test_canopy_is_a_slab_over_the_door_without_posts() -> None:
    tris, part, st = _make({"kind": "canopy", "depth_m": 2.0, "width_share": 0.25})
    assert st == {
        "kind": "canopy", "width_m": 3.0, "depth_m": 2.0, "posts": 0, "triangles": 10,
        "why_none": None, "fitted": False,
    }  # fmt: skip
    assert (part == porch.SLAB).all() and _outward(tris)
    assert tris[..., 0].min() == pytest.approx(4.5) and tris[..., 0].max() == pytest.approx(7.5)
    assert tris[..., 1].min() == pytest.approx(-2.0) and tris[..., 1].max() == pytest.approx(0.0)
    # an ordinary 3 m storey: under the storey head, a slab thick, as before
    top = tris[..., 2].max()
    assert tris[..., 2].min() == pytest.approx(top - porch.SLAB_M)
    assert porch.DOOR_HEIGHT_M < top - porch.SLAB_M <= porch.DOOR_HEIGHT_M + porch.OVER_DOOR_M


def test_veranda_runs_the_face_on_posts_to_the_ground() -> None:
    tris, part, st = _make({"kind": "veranda"})
    assert st["width_m"] == 12.0 and st["depth_m"] == porch.DEPTH_M["veranda"]
    # about every 3.2 m would be five, with one in front of the door: six, evenly
    assert st["posts"] == 6 and st["triangles"] == 10 + 6 * 8
    posts = tris[part == porch.POST]
    assert posts[..., 2].min() == 0.0
    assert posts[..., 2].max() == pytest.approx(3.0 - porch.HEAD_GAP_M - porch.SLAB_M)
    # at the outer edge, inside the slab's ends
    assert posts[..., 1].min() == pytest.approx(-(porch.DEPTH_M["veranda"] - porch.OVERSAIL_M))
    assert posts[..., 0].min() == pytest.approx(porch.OVERSAIL_M)
    assert posts[..., 0].max() == pytest.approx(12.0 - porch.OVERSAIL_M)
    widths = posts[..., 0].reshape(6, -1)
    assert np.allclose(widths.max(axis=1) - widths.min(axis=1), porch.POST_M)


def test_porch_is_the_least_width_and_stays_on_the_face() -> None:
    _, _, st = _make({"kind": "porch"})
    assert st["width_m"] == porch.MIN_WIDTH_M and st["posts"] == 2
    tris, _, _ = _make({"kind": "porch"}, at=0.6)  # a door at the end of the face
    assert tris[..., 0].min() == pytest.approx(0.0)
    assert tris[..., 0].max() == pytest.approx(porch.MIN_WIDTH_M)


def test_a_canopy_or_porch_keeps_to_the_entrance_whatever_share_is_asked() -> None:
    """The owner's direction (hub #65, 28 December 2026): a porch usually covers the
    entrance area, not the whole width of the building."""
    for kind in ("canopy", "porch"):
        # a look asking for the whole face gets the entrance width, centred on the door
        tris, _, st = _make({"kind": kind, "width_share": 1.0}, length=30.0, at=10.0)
        assert st["width_m"] == porch.MAX_WIDTH_M[kind] == 4.5
        assert tris[..., 0].min() == pytest.approx(10.0 - 2.25 - 0.0, abs=0.2)
        # on a short face, at most 60% of it
        assert _make({"kind": kind, "width_share": 1.0}, length=5.0, at=2.5)[2][
            "width_m"
        ] == pytest.approx(3.0)
        # and never under the least width
        assert _make({"kind": kind, "width_share": 1.0}, length=3.0, at=1.5)[2][
            "width_m"
        ] == pytest.approx(porch.MIN_WIDTH_M)
    # a veranda runs a house front and no further; an arcade runs the whole face
    assert _make({"kind": "veranda"}, length=30.0)[2]["width_m"] == porch.MAX_WIDTH_M["veranda"]
    assert _make({"kind": "arcade"}, length=30.0)[2]["width_m"] == 30.0


def test_a_canopy_or_porch_sits_over_the_door_and_never_above_the_storey_head() -> None:
    def top(kind: str, storey: float, **kw: float) -> float:
        tris, _, st = porch.porch_triangles(
            _box(12.0, 7.0, storey * 2), 0.0, 3.0, storey, _door(6.0), {"kind": kind},
            cfg=w.DEFAULTS, **kw,
        )  # fmt: skip
        assert st["why_none"] is None
        return float(tris[..., 2].max())

    over = porch.OVER_DOOR_M + porch.SLAB_M
    for kind in ("canopy", "porch"):
        # a tall ground storey: over the door, not at the first floor
        assert top(kind, 5.0) == pytest.approx(porch.DOOR_HEIGHT_M + over)
        assert top(kind, 5.0, door_height_m=2.6) == pytest.approx(2.6 + over)
        # a low one: the storey head still limits it
        assert top(kind, 2.4) == pytest.approx(2.4 - porch.HEAD_GAP_M)
    # a veranda and an arcade keep to the storey head
    assert top("veranda", 5.0) == pytest.approx(5.0 - porch.HEAD_GAP_M)
    assert top("arcade", 5.0) == pytest.approx(5.0 - porch.HEAD_GAP_M)


def test_no_post_stands_in_front_of_the_door() -> None:
    """The owner's direction (hub #65, 28 December 2026): a veranda post in front of
    the door blocks the way in."""
    for at in (2.0, 5.2, 6.0, 9.4):
        tris, part, st = _make({"kind": "veranda"}, at=at)
        posts = tris[part == porch.POST][..., 0].reshape(st["posts"], -1)
        lo, hi = posts.min(axis=1), posts.max(axis=1)
        clear = 0.5 + porch.POST_CLEAR_M
        assert ((hi <= at - clear + 1e-9) | (lo >= at + clear - 1e-9)).all(), at
        assert st["posts"] >= 4  # still a row of posts
    # a wider door moves them further
    tris, part, st = _make({"kind": "veranda"}, at=6.0, door_width_m=2.4)
    posts = tris[part == porch.POST][..., 0].reshape(st["posts"], -1)
    assert ((posts.max(axis=1) <= 6.0 - 1.5 + 1e-9) | (posts.min(axis=1) >= 6.0 + 1.5 - 1e-9)).all()
    # the least porch keeps its two posts
    assert _make({"kind": "porch"})[2]["posts"] == 2


def test_arcade_has_piers_and_depth_is_capped_by_kind() -> None:
    tris, part, st = _make({"kind": "arcade", "depth_m": 9.0})
    assert st["depth_m"] == porch.MAX_DEPTH_M["arcade"] == 6.0
    piers = tris[part == porch.POST][..., 0].reshape(st["posts"], -1)
    assert np.allclose(piers.max(axis=1) - piers.min(axis=1), porch.PIER_M)
    assert _make({"kind": "veranda", "depth_m": 9.0})[2]["depth_m"] == 4.0


def test_a_neighbour_in_the_way_makes_the_porch_narrower_then_shallower() -> None:
    # a neighbour off one end of a 12 m face: the veranda keeps to the door's side
    _, _, st = _make({"kind": "veranda"}, keep_clear=box(9.5, -3.0, 12.0, -0.5))
    assert st["fitted"] and st["width_m"] == 6.0 and st["depth_m"] == porch.DEPTH_M["veranda"]
    # a neighbour across a narrow lane: full width, less depth
    full = porch.DEPTH_M["veranda"]
    _, _, st = _make({"kind": "veranda"}, keep_clear=box(-5.0, -9.0, 50.0, -(full * 0.7)))
    assert st["fitted"] and st["width_m"] == 12.0 and st["depth_m"] == pytest.approx(full * 0.6)
    assert porch.PORCH_VERSION == "5"


@pytest.mark.parametrize(
    ("spec", "kw", "why"),
    [
        ({"kind": "stoop"}, {}, "kind not drawn"),
        ({"kind": "recessed"}, {}, "kind not drawn"),
        ({"kind": "canopy"}, {"height": 2.2}, "too low"),
        ({"kind": "canopy"}, {"length": 1.8, "at": 0.9}, "too narrow"),
        ({"kind": "veranda"}, {"keep_clear": box(-5.0, -0.5, 50.0, -0.1)}, "not clear"),
    ],
)
def test_nothing_is_drawn_and_the_reason_is_given(spec: dict, kw: dict, why: str) -> None:
    tris, part, st = _make(spec, **kw)
    assert len(tris) == 0 and len(part) == 0 and st["why_none"] == why and st["triangles"] == 0


def test_no_door_edge_or_wall_gives_none() -> None:
    args = (0.0, 3.0, 3.0)
    spec = {"kind": "canopy"}
    walls = _box(12.0, 7.0, 6.0)
    assert porch.porch_triangles(walls, *args, None, spec, cfg=w.DEFAULTS)[2]["why_none"] == (
        "no door edge"
    )
    assert (
        porch.porch_triangles(walls[:0], *args, _door(6), spec, cfg=w.DEFAULTS)[2]["why_none"]
        == "no wall"
    )
    far = (50.0, 50.0, 51.0, 50.0)
    assert porch.porch_triangles(walls, *args, far, spec, cfg=w.DEFAULTS)[2]["why_none"] == (
        "no front face"
    )


def test_a_look_records_its_porch_with_the_gallerys_colours() -> None:
    from three_dgeo_tiles.buildings import stage

    roof = (160, 32, 32, 255)
    trim = looks_colour.hex_of(looks_colour.tone(None, looks_colour.rgb_of("#808080"), 0.25))
    assert trim == "#c0c0c0"  # lightness 0.5 + 0.25
    assert stage.porch_choice({"kind": "veranda", "depth_m": 2}, None, "#808080", roof) == {
        "kind": "veranda", "slab": "#a02020", "post": trim, "depth_m": 2.0,
    }  # fmt: skip
    assert stage.porch_choice({"kind": "canopy", "width_share": 1}, None, "#808080", roof) == {
        "kind": "canopy", "slab": trim, "post": trim, "width_share": 1.0,
    }  # fmt: skip
    fixed = stage.porch_choice({"kind": "arcade"}, {"colour": "#112233"}, "#808080", roof)
    assert fixed == {"kind": "arcade", "slab": "#112233", "post": "#808080"}
    darker = stage.porch_choice({"kind": "porch"}, {"lightness": -0.1}, "#808080", roof)
    assert darker["post"] == "#666666" and darker["slab"] == "#a02020"


def test_the_stage_draws_it_in_the_two_recorded_colours(monkeypatch) -> None:
    from three_dgeo_tiles.buildings import stage

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, tf: np.asarray(xyz))
    origin = np.array([1000.0, 2000.0])
    walls = _box(12.0, 7.0, 6.0)
    wall = stage.WallTexture(None, 3.0, 3.0, (0.1, -0.1))  # type: ignore[arg-type]
    d = _door(6.0)
    row = {
        "feature_id": "building:1",
        "style_choices": {"porch": {"kind": "veranda", "slab": "#a02020", "post": "#c0c0c0"}},
        "door_edge": (d[0] + 1000.0, d[1] + 2000.0, d[2] + 1000.0, d[3] + 2000.0),
    }
    assert stage.porch_spec({"style_choices": '{"porch": {"kind": "stoop"}}'}) is None
    assert stage.porch_spec(row)["kind"] == "veranda"
    stats: list[dict] = []
    args = (walls, origin, 0.0, wall, None, None, None)
    assert stage._porch_parts(row, *args, None) is None and stats == []  # far tiles
    pos, nrm, col = stage._porch_parts(row, *args, stats)
    assert len(pos) == len(nrm) == len(col) == 3 * (10 + 6 * 8)
    assert stats[0]["feature_id"] == "building:1" and stats[0]["posts"] == 6
    assert (col[:30] == [0xA0, 0x20, 0x20, 255]).all()  # the slab
    assert (col[30:] == [0xC0, 0xC0, 0xC0, 255]).all()  # the posts
    assert pos[:, 0].min() == pytest.approx(1000.0) and pos[:, 1].max() == pytest.approx(2000.0)
    assert np.allclose(np.linalg.norm(nrm, axis=1), 1.0)
    blocked = {**row, "_porch_clear": box(900.0, 1900.0, 1100.0, 2100.0)}
    assert stage._porch_parts(blocked, *args, stats) is None
    assert stats[-1]["why_none"] == "not clear"
    assert stage._porch_parts({**row, "_official": True}, *args, stats) is None


def test_posts_stay_evenly_spaced_where_one_more_or_fewer_clears_the_door() -> None:
    """A veranda whose even row of posts would put one in front of the door is redrawn
    with one post more or fewer where that clears the door: the row stays even."""
    for at in (5.2, 6.0, 4.2):
        tris, part, st = _make({"kind": "veranda"}, at=at)
        starts = np.sort(tris[part == porch.POST][..., 0].reshape(st["posts"], -1).min(axis=1))
        gaps = np.diff(starts)
        assert gaps.max() - gaps.min() < 1e-6, (at, starts)
