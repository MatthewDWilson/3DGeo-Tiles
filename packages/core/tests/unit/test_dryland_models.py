# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated dryland icons: the dragon's blood tree and the two umbrella thorns are
deterministic, within their triangle budgets, built from library materials, and have the
forms of the M12 agent's sourced report (Forms_iconic/drylands.md; Hubálková 2017,
Al-Okaishi 2020, Bauerová 2023, Brenan 1983, ICRAF, SANBI, Loth 2005): the dragon's blood
tree's single smooth trunk under a dense, flat-topped, upturned umbrella of repeatedly
forking segments, a rosette of upward strap leaves at every tip; the umbrella thorn's
wide, thin, flat top of fine foliage on spreading limbs; subsp. *raddiana*'s smaller,
deeper, rounded crown."""

from __future__ import annotations

from itertools import pairwise
from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import dryland_models as dr
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"dragon_blood": "small", "umbrella_thorn_flat": "medium", "umbrella_thorn_round": "small"}
MATERIALS = {
    "dragon_blood": {"bark_cabbage", "leaves_strap"},
    "umbrella_thorn_flat": {"bark", "leaves_fine"},
    "umbrella_thorn_round": {"bark", "leaves_fine"},
}
MAKERS = {
    "dragon_blood": dr._dragon,
    "umbrella_thorn_flat": dr._thorn_flat,
    "umbrella_thorn_round": dr._thorn_round,
}


def _metres(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _cards(m: inst.Model, facts: dict[str, Any]) -> np.ndarray:
    """The leaf cards (n x 4 x 3, metres): base corners first, then the tip corners."""
    return _metres(m, facts, "leaves").reshape(-1, 4, 3)


def test_models_listed() -> None:
    assert set(dr.MODELS) == set(SIZES)
    for name, make in dr.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = dr.MODELS[name]()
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
    a, b = dr.MODELS[name](), dr.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(25):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


def test_fork_to_reaches_every_target_with_two_to_four_daughters() -> None:
    """The splitter ends one segment on each target and never forks more than four
    ways."""
    from three_dgeo_tiles.vegetation.desert_models import UP, Builder

    rng = np.random.default_rng(0)
    targets = [p + UP * 3.0 for p in dr.disk(rng, 37, 2.0)]
    segs: list[dr.Segment] = []
    dr.fork_to(Builder(), rng, UP * 1.0, UP, targets, 0.1, mat="bark",
               arity=lambda n, o: 4 if o == 0 else 2, r_min=0.01, thin=0.4, swell=0.1,
               sides=lambda r: 4, segs=segs)  # fmt: skip
    ends = np.array([s[0][-1] for s in segs])
    for t in targets:
        assert np.min(np.linalg.norm(ends - t, axis=1)) < 1e-9
    ar = dr.arities(segs)
    assert max(ar) == 4 and min(ar) == 2
    assert sum(1 for s in segs if np.linalg.norm(s[0][0] - UP) < 1e-9) == 4


# --- dragon's blood tree -----------------------------------------------------------------


def test_dragon_single_smooth_trunk_and_sausage_forks() -> None:
    """Hubálková 2017: "a large, single-trunked tree ... smooth grey bark", "Branches with
    sausage-shaped sections"; the report: DBH 0.38 m (0.15-0.80), clear trunk 2.0 m
    (1.3-3.5), forks of 2-3 (2-4) daughters, 8-9 effective orders for the budget."""
    for sd in (431, 1, 2, 3, 4):
        m, f = dr._dragon(sd)
        assert 0.15 <= f["dbh"] <= 0.8 and 1.3 <= f["clear"] <= 3.5
        bark = _metres(m, f, "bark")
        low = bark[bark[:, 1] < 0.9 * f["clear"]]
        assert np.hypot(low[:, 0], low[:, 2]).max() < f["dbh"] / 2 * 1.25  # one trunk
        assert set(f["arities"]) <= {2, 3, 4}
        assert np.mean(np.array(f["arities"]) == 2) > 0.7  # mostly dichotomous
        assert 7 <= f["orders"] <= 10
        assert 125 <= len(f["tips"]) <= 180


def test_dragon_upward_rosette_at_every_tip() -> None:
    """Al-Okaishi 2020: "well-separated rosettes directed upward"; Hubálková 2017: leaves
    "up to 60 cm long and up to 4 cm wide"; one rosette per terminal branch."""
    m, f = dr._dragon(431)
    cards = _cards(m, f)
    assert len(cards) == 10 * len(f["tips"])
    base = cards[:, :2].mean(axis=1)
    tip = cards[:, 2:].mean(axis=1)
    v = tip - base
    el = np.degrees(np.arctan2(v[:, 1], np.hypot(v[:, 0], v[:, 2])))
    assert el.min() > 25.0 and np.median(el) > 50.0  # all upward
    ln = np.linalg.norm(v, axis=1)
    assert ln.max() <= 0.6 * 1.1 + 1e-6 and ln.min() >= 0.3 * 0.85 - 1e-6
    w = np.linalg.norm(cards[:, 1] - cards[:, 0], axis=1)
    assert w.min() >= 0.02 - 1e-6 and w.max() <= 0.04 + 1e-6
    # every rosette sits on a branch tip
    for t in f["tips"]:
        assert np.min(np.linalg.norm(base - t, axis=1)) < 0.05


def test_dragon_crown_flat_topped_and_wide() -> None:
    """The report: crown 1.3 x the height across (0.9-1.8 x, an estimate), "dense
    upturned umbrella, flat to shallow dome top"."""
    for sd in (431, 1, 2, 3):
        m, f = dr._dragon(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.85 <= width / f["top"] <= 1.9, (sd, width / f["top"])
        # flat on top: across the inner 60 % of the crown the highest leaves differ
        # by little
        r = np.hypot(leaves[:, 0], leaves[:, 2])
        edges = np.linspace(0.0, 0.6 * width / 2, 5)
        tops = [leaves[(r >= a) & (r < b), 1].max() for a, b in pairwise(edges)]
        assert np.ptp(tops) < 0.1 * f["top"], (sd, tops)
        # an umbrella: all foliage above the trunk, in the top half of the tree
        assert leaves[:, 1].min() > max(f["clear"], 0.45 * f["top"])


# --- umbrella thorns -----------------------------------------------------------------------


def test_flat_umbrella_wide_thin_flat_top() -> None:
    """Brenan 1983: subsp. spirocarpa and heteracantha have a "flattened spreading
    crown"; the report: crown 2.0 x the height (1.5-3.0), 0.25 x the height deep, flat,
    with horizontal layered sprays."""
    for sd in (441, 1, 2, 3, 4):
        m, f = dr._thorn_flat(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert width >= 1.5 * f["top"], (sd, width / f["top"])
        depth = np.percentile(leaves[:, 1], 98) - np.percentile(leaves[:, 1], 2)
        assert depth <= 0.3 * f["top"], (sd, depth / f["top"])
        cards = _cards(m, f)
        v = cards[:, 2:].mean(axis=1) - cards[:, :2].mean(axis=1)
        el = np.degrees(np.arctan2(np.abs(v[:, 1]), np.hypot(v[:, 0], v[:, 2])))
        assert el.max() <= 12.5  # horizontal sprays
        assert 5.0 <= f["height"] <= 15.0


def test_umbrella_boles_and_limbs() -> None:
    """ICRAF: "well-developed multiple boles"; the report: 1-3 boles, often forking low,
    limbs ascending at 30-50 degrees from vertical then spreading; raddiana 1-2 boles and
    more upright limbs."""
    flat = [dr._thorn_flat(s)[1] for s in range(40)]
    rnd = [dr._thorn_round(s)[1] for s in range(40)]
    assert {f["boles"] for f in flat} == {1.0, 2.0, 3.0}
    assert {f["boles"] for f in rnd} == {1.0, 2.0}
    assert 0.4 <= np.mean([f["boles"] > 1 for f in flat]) <= 0.8
    for f in flat + rnd:
        if f["boles"] > 1:
            assert 0.4 <= f["fork_y"] <= 1.5
    assert 25.0 <= np.median([f["limb_tilt_median"] for f in flat]) <= 50.0
    # the flat tree's limbs spread wider than the round tree's
    assert np.median([f["limb_tilt_median"] for f in flat]) > np.median(
        [f["limb_tilt_median"] for f in rnd]
    )


def test_round_raddiana_smaller_deeper_rounded() -> None:
    """Brenan 1983: subsp. raddiana "Tree 1.2-10 m high, with more or less rounded crown";
    the report: 6 m (3-10), crown 1.2 x the height (0.9-1.6), 0.5 x the height deep."""
    for sd in (451, 1, 2, 3, 4):
        m, f = dr._thorn_round(sd)
        assert 3.0 <= f["height"] <= 10.0
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.85 <= width / f["top"] <= 1.9, (sd, width / f["top"])
        depth = np.percentile(leaves[:, 1], 98) - np.percentile(leaves[:, 1], 2)
        assert depth >= 0.3 * f["top"], (sd, depth / f["top"])
        # rounded: higher in the middle than at the edge
        r = np.hypot(leaves[:, 0], leaves[:, 2])
        assert leaves[r < 0.25 * width / 2, 1].max() > leaves[r > 0.75 * width / 2, 1].max()
    # deeper and narrower than the flat form
    fl = [dr._thorn_flat(s)[1] for s in range(10)]
    rd = [dr._thorn_round(s)[1] for s in range(10)]
    assert np.mean([f["depth"] / f["height"] for f in rd]) > np.mean(
        [f["depth"] / f["height"] for f in fl]
    )
    assert np.mean([f["crown_d"] / f["height"] for f in rd]) < np.mean(
        [f["crown_d"] / f["height"] for f in fl]
    )
