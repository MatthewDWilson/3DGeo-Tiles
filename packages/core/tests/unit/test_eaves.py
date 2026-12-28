"""The soffit and fascia of a template roof's overhang (ADR 0147)."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.buildings import eaves
from three_dgeo_tiles.buildings import templates as tpl


def _normals(tris: np.ndarray) -> np.ndarray:
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    return n / np.linalg.norm(n, axis=1, keepdims=True)


@pytest.mark.parametrize("form", ["gable", "hip"])
def test_soffit_under_every_strip_and_fascia_round_the_outer_edge(form: str) -> None:
    t = tpl.template(10.0, 6.0, 5.0, form, 30.0)
    ov = tpl.overhang(t, 10.0, 6.0, 0.4)
    tris, part = eaves.eaves_triangles(ov.strips, t.roof)
    soffit, fascia = tris[part == eaves.SOFFIT], tris[part == eaves.FASCIA]
    # a soffit triangle under every strip, a board's depth lower, facing down
    assert len(soffit) == len(ov.strips)
    assert np.allclose(soffit[:, ::-1], ov.strips - [0.0, 0.0, eaves.FASCIA_M])
    assert (_normals(soffit)[:, 2] < 0).all()
    # the fascia is vertical, faces away from the building, and runs the whole outline
    n = _normals(fascia)
    assert np.allclose(n[:, 2], 0.0, atol=1e-9)
    mid = fascia.mean(axis=1)
    assert (np.einsum("ij,ij->i", n[:, :2], mid[:, :2]) > 0).all()
    top = fascia[::2]  # (a, b, b - drop): the board's top edge is a to b
    length = np.hypot(*(top[:, 1] - top[:, 0])[:, :2].T).sum()
    assert length == pytest.approx(2 * (10.8 + 6.8))
    # nothing is drawn on the wall line, and nothing inside the walls
    assert (np.abs(mid[:, 0]) > 5.0 - 1e-9).any() and (
        (np.abs(mid[:, 0]) >= 5.0 + 0.4 - 1e-6) | (np.abs(mid[:, 1]) >= 3.0 + 0.4 - 1e-6)
    ).all()


def test_a_party_wall_side_has_no_board_but_the_run_is_closed_at_its_ends() -> None:
    t = tpl.template(10.0, 6.0, 5.0, "gable", 30.0)
    ov = tpl.overhang(t, 10.0, 6.0, 0.4, party=(False, True, False, False))
    tris, part = eaves.eaves_triangles(ov.strips, t.roof)
    fascia = tris[part == eaves.FASCIA]
    mid = fascia.mean(axis=1)
    # no board past the east wall; end boards on the east wall line close the eaves
    assert (mid[:, 0] <= 5.0 + 1e-9).all()
    assert (np.abs(mid[:, 0] - 5.0) < 1e-9).sum() >= 2


def test_nothing_without_strips_and_the_output_is_deterministic() -> None:
    t = tpl.template(10.0, 6.0, 5.0, "flat", 25.0)
    ov = tpl.overhang(t, 10.0, 6.0, 0.4)
    tris, part = eaves.eaves_triangles(ov.strips, t.roof)
    assert tris.shape == (0, 3, 3) and part.shape == (0,)
    t = tpl.template(10.0, 6.0, 5.0, "hip", 30.0)
    ov = tpl.overhang(t, 10.0, 6.0, 0.4)
    a = eaves.eaves_triangles(ov.strips, t.roof)
    b = eaves.eaves_triangles(ov.strips[::-1].copy()[::-1], t.roof)
    assert np.array_equal(a[0], b[0]) and np.array_equal(a[1], b[1])


def test_the_stage_rebuilds_the_overhang_from_the_record_and_draws_in_the_trim_tone(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    import json

    import shapely

    from three_dgeo_tiles.buildings import looks_colour, stage

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, t=None: np.asarray(xyz, float))
    fp = shapely.box(100.0, 200.0, 110.0, 206.0)
    template = {"form": "gable", "pitch_deg": 30.0, "eaves_m": 5.0}
    row = {
        "feature_id": "b1", "geometry": fp, "base_elev_m": 12.0,
        "facade_rgba": (120, 100, 80, 255),
        "reconstruction_params": json.dumps({"template": template}),
    }  # fmt: skip
    # a record without an overhang (before the Phase 2 agent's change): nothing
    assert stage._eaves_parts(row, None, None) is None  # type: ignore[arg-type]
    template |= {
        "overhang_m": [0.4, 0.0, 0.4, 0.4],
        "overhang_kinds": ["eaves", "party", "eaves", "verge"],
    }
    row["reconstruction_params"] = json.dumps({"template": template})
    qa: list[dict] = []
    pos, nrm, col = stage._eaves_parts(row, None, None, qa)  # type: ignore[arg-type, misc]
    assert len(pos) == len(nrm) == len(col) and len(pos) % 3 == 0
    assert qa == [
        {"feature_id": "b1", "soffit_triangles": 8, "fascia_triangles": qa[0]["fascia_triangles"]}
    ]
    assert qa[0]["fascia_triangles"] >= 8
    # under the roof's overhang, outside the walls except on the party side
    assert pos[:, 0].min() == pytest.approx(100.0 - 0.4) and pos[:, 0].max() <= 110.0 + 1e-6
    assert pos[:, 1].min() == pytest.approx(200.0 - 0.4)
    assert pos[:, 2].max() <= 12.0 + 5.0 + 3.0 * np.tan(np.radians(30.0)) + 1e-6
    trim = looks_colour.shifted([120 / 255, 100 / 255, 80 / 255], looks_colour.TRIM_DEFAULT)
    assert (col == [*(round(255 * v) for v in trim), 255]).all()
    # in the stage the record is on the row as ``roofer``, a mapping: the same drawing
    live = {k: v for k, v in row.items() if k != "reconstruction_params"}
    live["roofer"] = {"template": template}
    assert np.array_equal(stage._eaves_parts(live, None, None)[0], pos)  # type: ignore[arg-type, index]
    # an official model draws nothing
    assert stage._eaves_parts({**row, "_official": True}, None, None) is None  # type: ignore[arg-type]
