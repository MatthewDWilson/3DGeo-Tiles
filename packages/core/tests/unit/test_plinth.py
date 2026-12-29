"""The plinth band of a look's ``base`` (ADR 0148)."""

from __future__ import annotations

import numpy as np
import pytest
from shapely.geometry import LineString

from three_dgeo_tiles.buildings import plinth
from three_dgeo_tiles.buildings import walls as w


def _wall(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> np.ndarray:
    a, b = (x0, y0, z0), (x1, y1, z0)
    c, d = (x1, y1, z1), (x0, y0, z1)
    return np.array([[a, b, c], [a, c, d]], dtype=float)


def _box(length: float, depth: float, height: float, z0: float = 0.0) -> np.ndarray:
    return np.concatenate(
        [
            _wall(0, 0, length, 0, z0, height),
            _wall(length, 0, length, depth, z0, height),
            _wall(length, depth, 0, depth, z0, height),
            _wall(0, depth, 0, 0, z0, height),
        ]
    )


def _make(spec: dict | None = None, **kw):
    return plinth.plinth_triangles(
        _box(12.0, 8.0, 6.0), 0.0, 3.0, 3.0, spec or {"height_m": 0.7}, **kw
    )


def test_a_band_on_every_wall_proud_of_it_and_facing_out() -> None:
    tris, st = _make()
    assert st == {
        "stretches": 4,
        "length_m": 40.0,
        "height_m": 0.7,
        "triangles": 32,
        "capped": False,
    }
    assert tris[..., 2].min() == pytest.approx(0.0) and tris[..., 2].max() == pytest.approx(0.7)
    assert tris[..., 0].min() == pytest.approx(-plinth.PROUD_M)
    assert tris[..., 1].max() == pytest.approx(8.0 + plinth.PROUD_M)
    for part in tris.reshape(4, -1, 3, 3):
        n = np.cross(part[:, 1] - part[:, 0], part[:, 2] - part[:, 0])
        centre = np.array([6.0, 4.0, -5.0])  # inside and below: outer faces and tops face away
        assert (np.einsum("ij,ij->i", n, part.mean(axis=1) - centre) > 0).sum() >= 6


def test_the_band_stays_under_the_window_sill() -> None:
    _, st = _make({"height_m": 2.5})
    assert st["height_m"] == pytest.approx(plinth.MAX_STOREY_SHARE * 3.0)


def test_the_door_is_left_free() -> None:
    door = (5.5, 0.0, 6.5, 0.0)
    tris, st = _make(door_edge=door, door_width_m=1.0)
    assert st["stretches"] == 5
    front = tris[np.abs(tris[..., 1]).max(axis=1) < 0.1]  # the band on the y = 0 wall
    x = front[..., 0]
    clear = 0.5 + plinth.DOOR_CLEAR_M
    assert ((x.max(axis=1) <= 6.0 - clear + 1e-9) | (x.min(axis=1) >= 6.0 + clear - 1e-9)).all()


def test_the_band_runs_up_to_a_door_drawn_on_its_wall() -> None:
    """The review agent's points on #284 and #271: the door is no longer in the middle
    of the mapped edge, and a glass door is wider; the band runs up to it as drawn."""
    # the mapped edge's middle is at x = 2, but the door is drawn from 6.6 to 8.4
    span = ((0.0, -1.0), 0.0, 6.6, 8.4)
    tris, st = _make(door_edge=(1.5, 0.0, 2.5, 0.0), door_width_m=1.0, door_span=span)
    assert st["stretches"] == 5
    front = tris[np.abs(tris[..., 1]).max(axis=1) < 0.1]
    x = front[..., 0]
    lo, hi = 6.6 - plinth.DOOR_FRAME_M, 8.4 + plinth.DOOR_FRAME_M
    assert ((x.max(axis=1) <= lo + 1e-9) | (x.min(axis=1) >= hi - 1e-9)).all()
    assert x[x <= lo + 1e-9].max() == pytest.approx(lo) and x[
        x >= hi - 1e-9
    ].min() == pytest.approx(hi)
    assert x.min() == pytest.approx(-plinth.PROUD_M)  # and under the mapped edge too
    # a span that matches no face (another wall plane): the band is whole
    _, st = _make(door_span=((0.0, -1.0), 3.0, 6.6, 8.4))
    assert st["stretches"] == 4


def test_a_door_on_a_wall_without_bays_is_left_free_too() -> None:
    # a 1.4 m front has no window bay, so the door module leaves the door on the mapped
    # edge; the band must still stop for it (before, it ran across the door)
    walls = _box(1.4, 8.0, 6.0)
    fit = w.fitted_wall_spans(walls, 0.0, 3.0, 3.0, cfg=w.DEFAULTS)
    assert fit is not None and min(f.bays for f in fit.faces) == 0
    spec = {"height_m": 0.7}
    whole, _ = plinth.plinth_triangles(walls, 0.0, 3.0, 3.0, spec)
    tris, _ = plinth.plinth_triangles(
        walls, 0.0, 3.0, 3.0, spec, door_edge=(0.45, 0.0, 0.95, 0.0), door_width_m=0.5
    )

    def front(t: np.ndarray) -> np.ndarray:
        return t[np.isclose(t[..., 1], -plinth.PROUD_M).all(axis=1)]  # the band's outer face

    assert len(front(whole)) == 2 and not len(front(tris))


def test_party_walls_and_faces_off_the_ground_get_none() -> None:
    _, st = _make(party=LineString([(12.0, 0.0), (12.0, 8.0)]))
    assert st["stretches"] == 3 and st["length_m"] == 32.0
    # an upper part set back: its walls start at 6 m and get no plinth
    walls = np.concatenate(
        [_box(12.0, 8.0, 6.0), _box(6.0, 4.0, 9.0, z0=6.0) + np.array([3.0, 2.0, 0.0])]
    )
    _, st = plinth.plinth_triangles(walls, 0.0, 3.0, 3.0, {"height_m": 0.7})
    assert st["stretches"] == 4


def test_the_cap_keeps_the_longest_and_the_output_is_deterministic(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    monkeypatch.setattr(plinth, "MAX_TRIANGLES", 2 * plinth.STRETCH_TRIANGLES)
    tris, st = _make()
    assert st["capped"] and st["stretches"] == 2 and st["length_m"] == 24.0
    again, _ = _make()
    assert np.array_equal(tris, again)
    empty, st = plinth.plinth_triangles(np.zeros((0, 3, 3)), 0.0, 3.0, 3.0, {"height_m": 0.7})
    assert empty.shape == (0, 3, 3) and st["triangles"] == 0
    assert w.DEFAULTS["party_reach_m"] > 0


def test_the_recorded_choice_colour_precedence_and_one_draw() -> None:
    from three_dgeo_tiles.buildings import looks_colour, stage

    class Rng:
        calls = 0

        def random(self) -> float:
            Rng.calls += 1
            return 0.0

    palette = [{"colour": "#112233", "weight": 1.0}, {"colour": "#445566", "weight": 1.0}]
    fixed = stage.base_choice(
        {"height_m": 0.8, "colour": "#abcdef", "palette": palette, "lightness": 0.3},
        "#806040",
        Rng(),
    )
    assert fixed == {"height_m": 0.8, "colour": "#abcdef"} and Rng.calls == 0
    lit = stage.base_choice({"height_m": 0.6, "lightness": -0.2}, "#806040", Rng())
    want = looks_colour.hex_of(looks_colour.shifted(looks_colour.rgb_of("#806040"), -0.2))
    assert lit == {"height_m": 0.6, "colour": want} and Rng.calls == 0
    plain = stage.base_choice({"height_m": 0.6}, "#806040", Rng())
    dark = looks_colour.shifted(looks_colour.rgb_of("#806040"), plinth.DEFAULT_LIGHTNESS)
    assert plain["colour"] == looks_colour.hex_of(dark) and Rng.calls == 0


def test_the_stage_draws_the_band_in_its_recorded_colour(monkeypatch: pytest.MonkeyPatch) -> None:
    import json

    from three_dgeo_tiles.buildings import stage

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, t=None: np.asarray(xyz, float))
    wall = stage.WallTexture(None, 3.0, 3.0, (0.0, 0.0))  # type: ignore[arg-type]
    row = {
        "feature_id": "b1",
        "style_choices": json.dumps({"base": {"height_m": 0.7, "colour": "#405060"}}),
        "door_edge": (105.5, 200.0, 106.5, 200.0),
    }
    origin = np.array([100.0, 200.0])
    args = (_box(12.0, 8.0, 6.0), origin, 0.0, wall, None, {"width_m": 1.0}, None, None)
    qa: list[dict] = []
    pos, nrm, col = stage._plinth_parts(row, *args, qa)  # type: ignore[misc]
    assert qa[0]["feature_id"] == "b1" and qa[0]["stretches"] == 5
    assert len(pos) == len(nrm) == len(col) == 3 * 5 * plinth.STRETCH_TRIANGLES
    assert (col == [0x40, 0x50, 0x60, 255]).all()
    assert pos[:, 0].min() == pytest.approx(100.0 - plinth.PROUD_M)  # back in world x
    # no recorded base, an official model, or no QA list (far tiles): nothing
    assert stage._plinth_parts({**row, "style_choices": "{}"}, *args, []) is None
    assert stage._plinth_parts({**row, "_official": True}, *args, []) is None
    assert stage._plinth_parts(row, *args, None) is None
