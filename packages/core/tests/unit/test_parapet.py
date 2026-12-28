# SPDX-License-Identifier: AGPL-3.0-or-later
"""Crenellated parapets (ADR 0137): pure geometry on synthetic blocks."""

from __future__ import annotations

import numpy as np
import pytest
from shapely.geometry import LineString, box

from three_dgeo_tiles.buildings import parapet as pp
from three_dgeo_tiles.buildings.cityjson import ROOF, WALL, TriMesh

SPEC = {"form": "crenellated"}


def block(w: float, d: float, h: float, *, x0: float = 0.0, slope: float = 0.0) -> TriMesh:
    """A box ``w`` by ``d`` with a roof at ``h`` (rising ``slope`` per metre of x)."""
    hx = h + slope * w
    xyz = np.array(
        [
            [x0, 0, 0], [x0 + w, 0, 0], [x0 + w, d, 0], [x0, d, 0],
            [x0, 0, h], [x0 + w, 0, hx], [x0 + w, d, hx], [x0, d, h],
        ],
        dtype=float,
    )  # fmt: skip
    walls = [(0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6), (3, 0, 4), (3, 4, 7)]
    roof = [(4, 5, 6), (4, 6, 7)]
    kind = np.array([WALL] * len(walls) + [ROOF] * len(roof))
    return TriMesh(xyz, np.array(walls + roof, dtype=np.int64), kind)


def test_runs_are_the_four_wall_tops() -> None:
    mesh = block(20.0, 10.0, 8.0)
    runs = pp.join_runs(pp.roof_edges(mesh, box(0, 0, 20, 10), 10.0))
    assert sorted(round(r.length, 6) for r in runs) == [10.0, 10.0, 20.0, 20.0]
    assert {r.z for r in runs} == {8.0}
    for r in runs:  # the roof is on the inward side
        mid = np.array([(r.a[0] + r.b[0]) / 2, (r.a[1] + r.b[1]) / 2])
        inside = mid + 0.5 * np.array(r.inward)
        assert 0 < inside[0] < 20 and 0 < inside[1] < 10


def test_merlons_are_whole_and_fill_the_run() -> None:
    assert pp.merlon_count(2.0, 1.5, 0.8) == 0  # too short: plain upstand
    assert pp.merlon_count(2.3, 1.5, 0.8) == 2
    assert pp.merlon_count(20.0, 1.5, 0.8) == 9
    run = pp.Run((0.0, 0.0), (20.0, 0.0), 8.0, (0.0, 1.0))
    tris = np.asarray(pp.run_triangles(run, pp.settings(SPEC)))
    assert len(tris) == pp.crenellated_triangles(9)
    assert tris[..., 0].min() == pytest.approx(0.0) and tris[..., 0].max() == pytest.approx(20.0)
    assert tris[..., 2].min() == pytest.approx(8.0) and tris[..., 2].max() == pytest.approx(9.2)
    assert tris[..., 1].min() == pytest.approx(0.0) and tris[..., 1].max() == pytest.approx(0.4)


@pytest.mark.parametrize("inward", [(0.0, 1.0), (0.0, -1.0)])
def test_faces_point_outwards(inward: tuple[float, float]) -> None:
    run = pp.Run((0.0, 0.0), (4.0, 0.0), 5.0, inward)
    cfg = pp.settings(SPEC)
    tris = np.asarray(pp._box(run, 0.0, 4.0, 5.0, 6.0, 0.4, ends=True, top=True))
    centre = np.array([2.0, 0.2 * inward[1], 5.5])
    n = np.cross(tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0])
    assert (np.einsum("ki,ki->k", n, tris.mean(axis=1) - centre) > 0).all()
    assert len(pp.run_triangles(run, cfg)) == pp.crenellated_triangles(2)


def test_building_parapet_and_stats() -> None:
    mesh = block(20.0, 10.0, 8.0)
    tris, stats = pp.parapet_triangles(mesh, box(0, 0, 20, 10), SPEC)
    assert stats["runs"] == 4 and stats["plain"] == 0 and not stats["capped"]
    assert stats["merlons"] == 2 * 9 + 2 * 5
    assert stats["length_m"] == 60.0
    assert len(tris) == stats["triangles"] <= pp.MAX_TRIANGLES
    assert tris[..., 2].min() == pytest.approx(8.0)
    # stays inside the outline
    assert tris[..., 0].min() >= -1e-9 and tris[..., 0].max() <= 20 + 1e-9


def test_same_result_whatever_the_triangle_order() -> None:
    mesh = block(20.0, 10.0, 8.0)
    a, _ = pp.parapet_triangles(mesh, box(0, 0, 20, 10), SPEC)
    order = np.array([9, 3, 8, 0, 7, 1, 6, 2, 5, 4])
    flipped = TriMesh(mesh.xyz, mesh.tris[order][:, [1, 2, 0]], mesh.kind[order])
    b, _ = pp.parapet_triangles(flipped, box(0, 0, 20, 10), SPEC)
    assert np.array_equal(a, b)


def test_pitched_roofs_and_sloping_edges_get_none() -> None:
    steep = block(20.0, 10.0, 8.0, slope=0.5)  # 27 degrees
    tris, stats = pp.parapet_triangles(steep, box(0, 0, 20, 10), SPEC)
    assert len(tris) == 0 and stats["runs"] == 0
    gentle = block(20.0, 10.0, 8.0, slope=0.1)  # 5.7 degrees: flat enough
    _, stats = pp.parapet_triangles(gentle, box(0, 0, 20, 10), SPEC)
    assert stats["runs"] == 2  # only the two level edges, not the two that rise


def test_party_and_inner_edges_get_none() -> None:
    mesh = block(20.0, 10.0, 8.0)
    party = LineString([(20, 0), (20, 10)])
    _, stats = pp.parapet_triangles(mesh, box(0, 0, 20, 10), SPEC, party)
    assert stats["runs"] == 3
    # A roof part whose rim is inside the outline (a step between two parts) has no
    # outer edge there.
    _, stats = pp.parapet_triangles(mesh, box(0, 0, 30, 10), SPEC)
    assert stats["runs"] == 3


def test_cap_falls_back_to_plain_upstands() -> None:
    mesh = block(600.0, 400.0, 8.0)
    spec = {"form": "crenellated", "merlon_m": 0.3, "gap_m": 0.3}
    tris, stats = pp.parapet_triangles(mesh, box(0, 0, 600, 400), spec)
    assert stats["capped"] and stats["merlons"] == 0 and stats["plain"] == 4
    assert len(tris) == 4 * pp.PLAIN_TRIANGLES
    assert tris[..., 2].max() == pytest.approx(9.2)


def test_empty_inputs() -> None:
    empty = TriMesh(np.zeros((0, 3)), np.zeros((0, 3), dtype=np.int64), np.array([], dtype=str))
    tris, stats = pp.parapet_triangles(empty, box(0, 0, 1, 1), SPEC)
    assert tris.shape == (0, 3, 3) and stats["triangles"] == 0


def test_the_stage_draws_it_only_for_a_look_with_a_parapet(monkeypatch) -> None:
    from three_dgeo_tiles.buildings import stage

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, tf: np.asarray(xyz))
    mesh = block(20.0, 10.0, 8.0)
    plain = {"feature_id": "building:1", "style_choices": '{"look": "a"}'}
    castle = {
        "feature_id": "building:2",
        "style_choices": {"parapet": {"form": "crenellated", "height_m": 1.0}},
    }
    assert stage.parapet_spec(plain) is None
    assert stage.parapet_spec(castle) == {"form": "crenellated", "height_m": 1.0}
    stats: list[dict] = []
    assert stage._parapet_parts(plain, mesh, None, None, stats) is None and stats == []
    # the far tiles pass no list: nothing is drawn or counted there
    assert stage._parapet_parts(castle, mesh, None, None, None) is None
    pos, nrm, rgba = stage._parapet_parts(castle, mesh, None, None, stats)
    assert pos.shape == nrm.shape and len(pos) == 3 * stats[0]["triangles"] > 0
    assert rgba.shape == (len(pos), 4)
    assert stats[0]["feature_id"] == "building:2"
    assert pos[:, 2].max() == pytest.approx(9.0)
    assert np.allclose(np.linalg.norm(nrm, axis=1), 1.0)
    official = {**castle, "_official": True}  # published 3D buildings are left as they are
    assert stage._parapet_parts(official, mesh, None, None, stats) is None


@pytest.mark.parametrize(
    ("own", "generic", "want"),
    [
        ([], [], False),
        ([{"look": {"id": "a"}}], [{"look": {"id": "b"}}], False),
        ([{"look": {"parapet": SPEC}}], [], True),
        # a pack with no parapet of its own still draws the generic castle's (ADR 0136)
        ([], [{"look": {"parapet": SPEC}}], True),
        ([{"look": {"id": "a"}}], [{"look": {"parapet": SPEC}}], True),
    ],
)
def test_fingerprint_flag_covers_pack_and_generic_landmarks(
    monkeypatch, own: list, generic: list, want: bool
) -> None:
    from types import SimpleNamespace

    from three_dgeo_tiles import style as style_mod

    pack = {"landmark_looks": own, "generic_landmarks": generic}
    monkeypatch.setattr(style_mod, "building_pack", lambda pid, sha: pack)
    flag = style_mod.Style.pack_has_parapet.func
    assert flag(SimpleNamespace(pack_id="tst", pack_sha256="x", pack_auto=False)) is want
    assert flag(SimpleNamespace(pack_id=None, pack_sha256=None, pack_auto=False)) is False


def test_plain_form_is_an_upstand_with_a_coping_on_every_run() -> None:
    """ADR 0138: no merlons whatever the run length; the coping's triangles come last,
    5 cm thick and 5 cm out past each face, and the whole is still ``height_m`` high."""
    mesh = block(20.0, 10.0, 6.0)
    spec = {"form": "plain", "height_m": 0.9, "thickness_m": 0.3}
    tris, st = pp.parapet_triangles(mesh, box(0, 0, 20, 10), spec)
    assert st["runs"] == st["plain"] == 4 and st["merlons"] == 0 and not st["capped"]
    assert st["triangles"] == len(tris) == 4 * pp.COPED_TRIANGLES
    assert st["coping_triangles"] == 4 * 10
    wall, cap = tris[: -st["coping_triangles"]], tris[-st["coping_triangles"] :]
    assert wall[..., 2].min() == pytest.approx(6.0)
    assert wall[..., 2].max() == pytest.approx(6.9 - pp.COPING_M)
    assert cap[..., 2].min() == pytest.approx(6.9 - pp.COPING_M)
    assert cap[..., 2].max() == pytest.approx(6.9)
    # the coping oversails the wall line by 5 cm; the upstand does not
    assert wall[..., 0].min() == pytest.approx(0.0) and wall[..., 1].min() == pytest.approx(0.0)
    assert cap[..., 0].min() == pytest.approx(-pp.COPING_M)
    assert cap[..., 1].max() == pytest.approx(10.0 + pp.COPING_M)
    # every face looks away from the middle of its own box
    for part in (wall.reshape(4, -1, 3, 3), cap.reshape(4, -1, 3, 3)):
        for b in part:
            c = b.reshape(-1, 3).mean(axis=0)
            n = np.cross(b[:, 1] - b[:, 0], b[:, 2] - b[:, 0])
            assert (np.einsum("ij,ij->i", n, b.mean(axis=1) - c) > 0).all()
    # deterministic
    again, _ = pp.parapet_triangles(mesh, box(0, 0, 20, 10), spec)
    assert np.array_equal(tris, again)


def test_plain_form_over_the_cap_loses_copings_then_short_runs(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    mesh = block(20.0, 10.0, 6.0)
    spec = {"form": "plain"}
    monkeypatch.setattr(pp, "MAX_TRIANGLES", 4 * pp.COPED_TRIANGLES - 1)
    tris, st = pp.parapet_triangles(mesh, box(0, 0, 20, 10), spec)
    assert st["capped"] and st["coping_triangles"] == 0 and st["runs"] == 4
    assert len(tris) == 4 * pp.PLAIN_TRIANGLES
    monkeypatch.setattr(pp, "MAX_TRIANGLES", 2 * pp.PLAIN_TRIANGLES)
    tris, st = pp.parapet_triangles(mesh, box(0, 0, 20, 10), spec)
    assert st["runs"] == 2 and st["length_m"] == 40.0  # the two long sides


def test_crenellated_output_is_unchanged_by_the_plain_form() -> None:
    mesh = block(20.0, 10.0, 6.0)
    tris, st = pp.parapet_triangles(mesh, box(0, 0, 20, 10), {"form": "crenellated"})
    assert "coping_triangles" not in st and st["merlons"] > 0
    assert tris[..., 0].min() == pytest.approx(0.0)  # nothing oversails
    assert pp.PARAPET_VERSION == "2"


def test_a_plain_parapet_is_drawn_with_its_coping_in_the_trim_tone(monkeypatch) -> None:
    """ADR 0138: the coping (the last coping_triangles) takes the look's trim tone."""
    from three_dgeo_tiles.buildings import stage

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, tf: np.asarray(xyz))
    mesh = block(20.0, 10.0, 8.0)
    shop = {
        "feature_id": "building:3",
        "facade_rgba": [200, 100, 50, 255],
        "style_choices": {"parapet": {"form": "plain", "height_m": 0.8,
                                      "trim": {"colour": "#102030"}}},
    }  # fmt: skip
    stats: list[dict] = []
    pos, _nrm, rgba = stage._parapet_parts(shop, mesh, None, None, stats)
    coping = stats[0]["coping_triangles"]
    assert coping > 0 and stats[0]["merlons"] == 0
    assert (rgba[: len(pos) - 3 * coping, :3] == [200, 100, 50]).all()
    assert (rgba[len(pos) - 3 * coping :, :3] == [0x10, 0x20, 0x30]).all()


def test_a_template_draws_its_looks_parapet_by_share(monkeypatch) -> None:
    from types import SimpleNamespace

    import numpy as np

    from three_dgeo_tiles.buildings import stage

    looks = {"shop": [{"id": "s", "parapet": {"form": "plain", "share": 0.5}}],
             "house": [{"id": "h"}]}  # fmt: skip
    monkeypatch.setattr(stage, "building_pack", lambda pid, sha: {"looks": looks})
    style = SimpleNamespace(
        pack_id="p", pack_sha256="x", rng=lambda name: np.random.default_rng(abs(hash(name)) % 97)
    )
    got = [stage.template_parapet(style, {"look": "s"}, f"b:{i}") for i in range(200)]
    drawn = [g for g in got if g is not None]
    assert 60 < len(drawn) < 140 and all(g == {"form": "plain"} for g in drawn)
    assert stage.template_parapet(style, {"look": "h"}, "b:1") is None
    # a landmark's parapet is recorded already and always drawn: left alone here
    assert stage.template_parapet(style, {"look": "s", "look_by": "landmark"}, "b:1") is None


def test_the_schema_and_a_use_entry_override() -> None:
    import json

    import jsonschema

    from three_dgeo_tiles.buildings import packs

    schema = json.loads((packs.LIBRARY_DIR / "pack.schema.json").read_text(encoding="utf-8"))
    pdef = {**schema["$defs"]["parapet"], "$defs": schema["$defs"]}
    jsonschema.validate({"form": "plain", "share": 0.4, "height_m": 0.8}, pdef)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"form": "plain", "merlon_m": 1.0}, pdef)
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate({"form": "plain", "share": 1.5}, pdef)
    assert "parapet" in schema["$defs"]["shared_look"]["properties"]
