# SPDX-License-Identifier: AGPL-3.0-or-later
"""Kānuka and mānuka: repeatable, within budget, of the right form, lit without black
backs, and in flower only in their season."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import kunzea_models as km
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import stage

SIZES = {"kanuka": "medium", "kanuka_young": "small", "manuka": "small"}
CHRISTCHURCH = [17.5, 17.2, 15.2, 12.1, 9.2, 6.6, 6.0, 7.2, 9.4, 11.5, 13.6, 16.0]


def _points(m: inst.Model, prefix: str) -> np.ndarray:
    return np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    assert set(km.MODELS) == set(SIZES)
    m, kind = km.MODELS[name](), km.FORMS[name].kind
    assert m.name == name
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    # the height is the tree's without its flowers, which may stand a little above it
    tree = np.concatenate([_points(m, "bark"), _points(m, "leaves")])
    assert tree[:, 1].min() == pytest.approx(0.0, abs=1e-4)
    assert tree[:, 1].max() == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert m.bounds[1][1] < 1.03 * inst.REF_HEIGHT_M
    assert {q.name for q in m.parts} == {f"bark_{kind}", f"flower_{kind}", f"leaves_{kind}"}
    for q in m.parts:
        assert np.isfinite(q.positions).all() and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_the_same_every_time(name: str) -> None:
    a, b = km.MODELS[name](), km.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)


def test_leaves_have_a_face_each_way_lit_from_outside_the_crown() -> None:
    """Each spray is drawn from both sides, and no face points steeply down, so none is
    black from below or behind (ADR 0132)."""
    for name in SIZES:
        leaves = next(q for q in km.MODELS[name]().parts if q.name.startswith("leaves"))
        c = leaves.positions[leaves.indices.reshape(-1, 2, 2, 3)]  # sprays, sides, triangles
        face = np.cross(c[..., 1, :] - c[..., 0, :], c[..., 2, :] - c[..., 0, :])
        assert ((face[:, 0] * face[:, 1]).sum(axis=-1) < 0).all()
        assert np.quantile(leaves.normals[:, 1], 0.05) > -0.1


def test_kanuka_spreads_above_bare_stems_and_manuka_is_leafy_low_down() -> None:
    kanuka, manuka = km.MODELS["kanuka"](), km.MODELS["manuka"]()
    tall, low = _points(kanuka, "leaves"), _points(manuka, "leaves")
    assert np.quantile(tall[:, 1], 0.02) > 0.35 * inst.REF_HEIGHT_M
    assert np.quantile(low[:, 1], 0.02) < 0.25 * inst.REF_HEIGHT_M
    width = np.ptp(tall[:, 0])
    assert 0.6 * inst.REF_HEIGHT_M < width < 1.0 * inst.REF_HEIGHT_M


def test_a_tree_gets_the_form_of_its_height() -> None:
    by_name = {m["name"]: m for m in stage.TREE_MODELS}
    young, old = by_name["kanuka_young"]["height_m"], by_name["kanuka"]["height_m"]
    assert (young[0], young[1], old[1]) == (0, old[0], 30)
    assert by_name["kanuka"]["group"] == by_name["kanuka_young"]["group"]


def test_white_flowers_in_the_new_zealand_summer_only() -> None:
    site = ph.site({"monthly_c": CHRISTCHURCH}, -43.5)
    for name in SIZES:
        profile = stage.FLOWER_PROFILES[name]
        assert ph.blossom_weight(355, site, profile) > 0.5  # 21 December
        assert ph.blossom_weight(165, site, profile) == 0.0  # 14 June
    assert ph.blossom_profile_of("Kunzea robusta") == "kunzea"
    assert ph.blossom_profile_of("Leptospermum scoparium") == "leptospermum"


@pytest.mark.parametrize("name", sorted(SIZES))
def test_flowers_are_at_most_half_as_large_again_as_life(name: str) -> None:
    """The owner's limit (hub #65, 29 December 2026), at the height the form is drawn for."""
    kind = km.FORMS[name].kind
    low, high = km.FLOWER_MM[kind]
    drawn = km.FLOWER_DRAWN_MM[kind] * km.FORMS[name].flower_m / km.FORMS[kind].flower_m
    assert drawn <= 1.5 * (low + high) / 2
    assert drawn * (1 + km.FLOWER_SPREAD[0]) * (1 + km.FLOWER_SPREAD[1]) <= 1.5 * high
