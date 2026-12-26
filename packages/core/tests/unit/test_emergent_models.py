# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated rainforest emergents: kapok, angelim vermelho and shihuahuaco are
deterministic, within the large triangle budget, built from library materials, and have
the forms of the M12 agent's sourced report (Forms_iconic/emergents.md): the kapok's thin
plank buttresses, clear cylindrical bole and flat umbrella crown on whorls of three; the
angelim's fluted foot, raised surface roots and open, fine-leaved spreading crown; the
shihuahuaco's modest buttresses and broad dome."""

from __future__ import annotations

import math

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import emergent_models as em
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"ceiba_emergent": "large", "dinizia_emergent": "large", "dipteryx_emergent": "large"}
#: Each species' own bark (and leaves where it has a photo texture; batch 11)
PARTS = {"ceiba_emergent": {"bark_ceiba", "leaves_ceiba"},
         "dinizia_emergent": {"bark_dinizia", "leaves_fine"},
         "dipteryx_emergent": {"bark_dipteryx", "leaves_dipteryx"}}  # fmt: skip
MAKERS = {"ceiba_emergent": em._ceiba, "dinizia_emergent": em._dinizia,
          "dipteryx_emergent": em._dipteryx}  # fmt: skip


def _metres(m: inst.Model, facts: dict[str, float], prefix: str) -> np.ndarray:
    """The model's points of the parts starting ``prefix``, back in metres."""
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _clusters(angles: np.ndarray, gap: float) -> int:
    """How many groups ``angles`` (radians) fall in, split at gaps over ``gap`` degrees."""
    a = np.sort(np.mod(angles, 2 * np.pi))
    d = np.diff(np.r_[a, a[0] + 2 * np.pi])
    return int(np.sum(d > math.radians(gap)))


def test_models_listed() -> None:
    assert set(em.MODELS) == set(SIZES)
    for name, make in em.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = em.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert {q.name for q in m.parts} == PARTS[name]
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_deterministic_and_every_variant_within_budget(name: str) -> None:
    a, b = em.MODELS[name](), em.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(15):
        assert inst.budget_status(MAKERS[name](sd)[0].triangles, "large") == "ok", sd


def test_loft_winds_like_a_tube() -> None:
    """The loft's stored normals point out and its triangles wind the same way (glTF's
    front face), as ``Builder.tube``'s do, so one-sided bark shows its lit face."""
    from three_dgeo_tiles.vegetation.desert_models import Builder

    for flip in (False, True):
        b = Builder()
        rows = np.array([[[math.cos(a), y, math.sin(a)] for a in np.linspace(0, 6.0, 12)]
                         for y in (0.0, 1.0, 2.0)])  # fmt: skip
        em.loft(b, "bark", rows[:, ::-1] if flip else rows)
        pos, nrm, _, tris = (np.concatenate(x) for x in b.parts["bark"])
        t = pos[tris]
        g = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        c = t.mean(axis=1)
        outward = c - c * np.array([0.0, 1.0, 0.0])
        assert (np.einsum("ij,ij->i", g, outward) > 0).all()  # the winding faces out
        assert (np.einsum("ij,ij->i", nrm, pos * np.array([1.0, 0.0, 1.0])) > 0).all()


def test_ceiba_plank_buttresses_and_whorls_of_three() -> None:
    """PROTA, Lum Young 2003: 4-9 plank buttresses (6 typical), 4 ± 2 m high; branches
    in whorls of 3 (3-5 tiers); 40-60 m tall."""
    facts = [em._ceiba(s)[1] for s in range(40)]
    counts = [f["buttresses"] for f in facts]
    assert all(4 <= c <= 9 for c in counts) and 5.0 <= float(np.mean(counts)) <= 7.0
    assert all(3.0 <= f["buttress_median"] <= 5.0 for f in facts)  # mostly 3-5 m
    assert all(f["buttress_h"] <= 13.0 for f in facts)
    tall = sum(f["buttress_h"] > 5.5 for f in facts) / len(facts)
    assert 0.08 < tall < 0.4  # an occasional taller plank
    assert all(3 <= f["tiers"] <= 5 and f["limbs"] == 3 * f["tiers"] for f in facts)
    assert all(40.0 <= f["height"] <= 60.0 for f in facts)
    # the default tree: count the fins where they meet the ground, beyond the trunk
    m, f = em._ceiba(211)
    bark = _metres(m, f, "bark")
    r = np.hypot(bark[:, 0], bark[:, 2])
    feet = bark[(bark[:, 1] < 0.05) & (r > f["dbh"] / 2 + 1.0)]
    assert _clusters(np.arctan2(feet[:, 2], feet[:, 0]), 12.0) == f["buttresses"]
    # tall, thin planks: just outside the trunk the fins stand over 3 m high
    near = bark[(r > f["dbh"] / 2 * 1.3 + 0.2) & (r < f["dbh"] / 2 * 1.3 + 0.6)
                & (bark[:, 1] < 15.0)]  # fmt: skip
    assert near[:, 1].max() > 3.0


def test_ceiba_clear_bole_and_flat_umbrella_crown() -> None:
    """PROTA: a straight cylindrical bole branchless for up to 35 m, the forest crown
    "spreading and umbrella-shaped"; the report: 0.5-0.7 x the height across, 12 ± 4 m
    deep."""
    for sd in (211, 3, 8):
        m, f = em._ceiba(sd)
        leaves = _metres(m, f, "leaves")
        bark = _metres(m, f, "bark")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.45 <= width / f["top"] <= 0.85, (sd, width / f["top"])
        assert np.ptp(leaves[:, 1]) < 0.65 * width  # flat: much wider than deep
        assert leaves[:, 1].min() > f["bole"]  # no foliage on the bole
        # between the buttresses and the first whorl the bole is a plain cylinder
        band = bark[(bark[:, 1] > f["buttress_h"] + 1.0) & (bark[:, 1] < f["bole"] - 1.0)]
        assert len(band) > 0
        assert np.hypot(band[:, 0], band[:, 2]).max() < 0.65 * f["dbh"]


def test_dinizia_fluted_foot_raised_roots_and_open_crown() -> None:
    """Embrapa 2004: "the base is always fluted ... never plank roots"; Lewis 2017:
    buttresses to 4-5 m running on as raised roots up to 80 cm high; a spreading crown of
    fine bipinnate foliage."""
    facts = [em._dinizia(s)[1] for s in range(30)]
    assert all(4 <= f["buttresses"] <= 8 for f in facts)
    assert all(3.5 <= f["buttress_h"] <= 5.5 for f in facts)
    assert all(3 <= f["main_limbs"] <= 5 for f in facts)
    assert all(15.0 <= f["bole"] <= 25.0 and 45.0 <= f["height"] <= 65.0 for f in facts)
    m, f = em._dinizia(221)
    bark = _metres(m, f, "bark")
    r = np.hypot(bark[:, 0], bark[:, 2])
    # raised surface roots beyond every buttress's foot, higher than 0.45 m
    far = bark[(r > f["dbh"] / 2 + 1.2 * f["reach"]) & (bark[:, 1] < 3.0)]
    assert far[:, 1].max() > 0.45
    # the kapok's surface roots stay lower
    mc, fc = em._ceiba(211)
    bc = _metres(mc, fc, "bark")
    low = bc[(np.hypot(bc[:, 0], bc[:, 2]) > fc["dbh"] / 2 + 1.15 * fc["reach"])
             & (bc[:, 1] < 3.0)]  # fmt: skip
    assert low[:, 1].max() < 0.46
    # the foot is grooved: a ring of the fluted foot is far from round
    ring_y = f["buttress_h"] * 1.6 / 7  # the loft's second row
    ring = bark[(np.abs(bark[:, 1] - ring_y) < 1e-3) & (r < 1.5 * f["dbh"] / 2 + 0.4)]
    rr = np.hypot(ring[:, 0], ring[:, 2])
    assert len(ring) >= 16 and rr.min() / rr.max() < 0.85
    leaves = _metres(m, f, "leaves")
    width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
    assert 0.4 <= width / f["top"] <= 0.8
    assert leaves[:, 1].min() > f["bole"] + 5.0  # held high on the huge limbs


def test_dipteryx_modest_buttresses_and_broad_dome() -> None:
    """Honorio 2018: a cylindrical bole with basal buttresses, about 2-4 m high (3-7);
    the report: a broad dome about 0.7 x the height across, wider for its height than the
    angelim's, on 3-5 heavy limbs."""
    facts = [em._dipteryx(s)[1] for s in range(30)]
    assert all(3 <= f["buttresses"] <= 7 for f in facts)
    assert all(f["buttress_h"] <= 4.0 for f in facts)
    assert all(3 <= f["main_limbs"] <= 5 for f in facts)
    m, f = em._dipteryx(231)
    bark = _metres(m, f, "bark")
    r = np.hypot(bark[:, 0], bark[:, 2])
    assert bark[(r > 0.8 * f["dbh"]) & (bark[:, 1] < f["bole"] - 2.0), 1].max() <= 4.0 + 0.1

    def ratio(make, sd: int) -> float:  # type: ignore[no-untyped-def]
        mm, ff = make(sd)
        lv = _metres(mm, ff, "leaves")
        return float(max(np.ptp(lv[:, 0]), np.ptp(lv[:, 2])) / ff["top"])

    dip = [ratio(em._dipteryx, s) for s in range(6)]
    din = [ratio(em._dinizia, s) for s in range(6)]
    assert all(0.5 <= x <= 1.05 for x in dip)
    assert np.mean(dip) > np.mean(din) + 0.05
    # a dome: highest in the middle
    leaves = _metres(m, f, "leaves")
    rl = np.hypot(leaves[:, 0], leaves[:, 2])
    assert leaves[rl < 0.2 * f["crown_r"], 1].max() > leaves[rl > 0.75 * f["crown_r"], 1].max()
