# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated South-East Asian emergents: the tualang and the keruing are deterministic,
within the large triangle budget, built from library materials, and have the forms of the
M12 agent's sourced report (Forms_iconic/sea_emergents.md; Flora Malesiana, PROSEA,
NParks, Starr et al. 1987, TFSS 2004): the tualang's very tall bare bole on steep, thick
buttresses under a shallow, wide dome of fine foliage, with bee combs under its lower
limbs; the keruing's long bole on low, concave buttresses under a narrower, denser crown
on steeply rising limbs."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import sea_models as se

SIZES = {"tualang": "large", "keruing": "large"}
MATERIALS = {
    "tualang": {"bark", "leaves_fine", "nest_apis"},
    "keruing": {"bark", "leaves_broadleaf"},
}
MAKERS = {"tualang": se._tualang, "keruing": se._keruing}


def _metres(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _width(m: inst.Model, facts: dict[str, Any]) -> float:
    leaves = _metres(m, facts, "leaves")
    return float(max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2])))


def test_models_listed() -> None:
    assert set(se.MODELS) == set(SIZES)
    for name, make in se.MODELS.items():
        assert make().name == name


def test_nest_material_is_registered() -> None:
    assert inst.MATERIALS["nest_apis"] == se.MATERIALS["nest_apis"]


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = se.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert {q.name for q in m.parts} == MATERIALS[name]
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_deterministic_and_every_variant_within_budget(name: str) -> None:
    a, b = se.MODELS[name](), se.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(20):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


def test_tualang_tall_bare_bole_and_steep_buttresses() -> None:
    """FM 1996: "Giant tree up to 75(-88) m", "bole straight, smooth and cylindric",
    "buttresses steep, thick and up to 12 m high"; NParks: "branching at only around 30m";
    the report: 65 ± 10 m, clear bole 28 ± 6 m, buttresses 6 ± 3 m."""
    facts = [se._tualang(s)[1] for s in range(30)]
    assert all(50.0 <= f["height"] <= 86.0 and 1.0 <= f["dbh"] <= 2.7 for f in facts)
    assert all(3.0 <= f["buttress_h"] <= 12.0 and 4 <= f["buttresses"] <= 7 for f in facts)
    assert 24.0 <= float(np.mean([f["bole"] for f in facts])) <= 32.0
    for sd in (381, 1, 2):
        m, f = se._tualang(sd)
        bark = _metres(m, f, "bark")
        # bare: nothing wider than the bole between the buttresses' top and the bole's top
        mid = bark[(bark[:, 1] > f["buttress_h"] + 1.0) & (bark[:, 1] < f["bole"] - 1.0)]
        assert np.hypot(mid[:, 0], mid[:, 2]).max() < 0.7 * f["dbh"] + 0.05
        assert _metres(m, f, "leaves")[:, 1].min() > f["bole"]
        # the buttresses reach out well past the trunk near the ground
        foot = bark[bark[:, 1] < 0.5]
        assert np.hypot(foot[:, 0], foot[:, 2]).max() > f["dbh"] / 2 + 1.0


def test_tualang_shallow_wide_dome_and_bee_combs() -> None:
    """NParks: crown "Dome-like or mushroom-like"; the report: 30 ± 8 m across, about 20%
    of the height deep (estimates); Starr 1987: "groups of 1-7 nests per tree" among the
    lower branches; combs about 1 x 0.6 m."""
    tual = [se._tualang(s) for s in range(12)]
    ker = [se._keruing(s) for s in range(12)]
    wt = [_width(m, f) for m, f in tual]
    assert 18.0 <= float(np.mean(wt)) <= 38.0
    assert np.mean(wt) > 1.3 * np.mean([_width(m, f) for m, f in ker])
    for m, f in tual:
        leaves = _metres(m, f, "leaves")
        assert np.ptp(leaves[:, 1]) < 0.75 * _width(m, f)  # wider than deep
        assert 1 <= len(f["combs"]) <= 7
        for y, w, d in f["combs"]:
            assert 0.7 <= w <= 1.3 and 0.4 <= d <= 0.8
            assert y > f["bole"] - 1.0  # up in the lower limbs
        nest = _metres(m, f, "nest_apis")
        # each comb hangs below its limb: the part spans down from the comb tops
        assert nest[:, 1].min() < min(y for y, _, _ in f["combs"]) - 0.35


def test_keruing_low_concave_buttresses_and_narrow_steep_crown() -> None:
    """TFSS 2004: "buttresses stout, generally low, concave", "irregular crowns arising
    from a few large twisted ascending branches"; PROSEA: crown "relatively narrow";
    the report: 45 ± 8 m, buttresses 1.8 ± 1 m (to 3.5), crown 18 ± 6 m (estimate),
    bole up to 35 m."""
    facts = [se._keruing(s)[1] for s in range(30)]
    assert all(35.0 <= f["height"] <= 65.0 and f["bole"] <= 35.0 for f in facts)
    assert all(f["buttress_h"] <= 3.5 and 3 <= f["buttresses"] <= 7 for f in facts)
    assert all(f["limb_el_min"] >= 45.0 and f["limb_el_max"] <= 65.0 for f in facts)
    tual = [se._tualang(s)[1] for s in range(30)]
    assert np.mean([f["buttress_h"] for f in facts]) < 0.5 * np.mean(
        [f["buttress_h"] for f in tual]
    )
    for sd in (391, 1, 2):
        m, f = se._keruing(sd)
        w = _width(m, f)
        assert 8.0 <= w <= 30.0, (sd, w)
        assert w / f["top"] < 0.7  # narrow for its height
        bark = _metres(m, f, "bark")
        # low buttresses: the bark is back to the bole's width by 4 m up
        assert np.hypot(bark[(bark[:, 1] > 4.0) & (bark[:, 1] < 8.0), 0],
                        bark[(bark[:, 1] > 4.0) & (bark[:, 1] < 8.0), 2]).max() < (
            0.65 * f["dbh"] + 0.05
        )  # fmt: skip
