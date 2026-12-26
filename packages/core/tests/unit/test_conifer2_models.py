# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated iconic conifers: the strip-bark and the young bristlecone pine and the
Montezuma cypress are deterministic, within their triangle budgets, built from library
materials, and have the forms of the M12 agent's sourced report (Forms_iconic/
conifers.md; Brunstein 2006, Schulman 1958, Earle, R-T & VS): the old bristlecone's
twisted, leaning slab of dead wood with one living bark strip on its upslope side feeding
one or two living limbs, its dead pith spike and its sparse live foliage; the young
tree's whole bark and conical to rounded crown; the cypress's lobed, fluted base, often
split into two or three trunks, under a broad crown with hanging curtains of foliage."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
from scipy.cluster.hierarchy import fcluster, linkage
from scipy.spatial import ConvexHull

from three_dgeo_tiles.vegetation import conifer2_models as cf
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"bristlecone_strip": "small", "bristlecone_young": "small", "montezuma_cypress": "large"}
MATERIALS = {
    "bristlecone_strip": {"bark_pine", "deadwood_pinus", "leaves_needle"},
    "bristlecone_young": {"bark_pine", "leaves_needle"},
    "montezuma_cypress": {"bark_pine", "leaves_needle"},
}
MAKERS = {
    "bristlecone_strip": cf._bristlecone_strip,
    "bristlecone_young": cf._young,
    "montezuma_cypress": cf._montezuma,
}


def _tris(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    """The triangles (n x 3 x 3, metres) of the parts whose names start with ``prefix``."""
    out = [
        q.positions.astype(np.float64)[q.indices.reshape(-1, 3)]
        for q in m.parts
        if q.name.startswith(prefix)
    ]
    return np.concatenate(out) * facts["top"] / inst.REF_HEIGHT_M


def _metres(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _slice(t: np.ndarray, y: float) -> np.ndarray:
    """Where the triangles ``t`` cross the plane at height ``y`` (points, x z)."""
    pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = t[:, i], t[:, j]
        hit = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (np.abs(a[:, 1] - b[:, 1]) > 1e-9)
        k = (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1])
        pts.append(a[hit] + (b[hit] - a[hit]) * k[:, None])
    return np.concatenate(pts)[:, [0, 2]]


def _area(t: np.ndarray) -> float:
    return float(0.5 * np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum())


def test_models_listed() -> None:
    assert set(cf.MODELS) == set(SIZES)
    for name, make in cf.MODELS.items():
        assert make().name == name


def test_deadwood_material_is_registered() -> None:
    mat = cf.MATERIALS["deadwood_pinus"]
    assert inst.MATERIALS["deadwood_pinus"] == mat
    assert not mat["alpha"] and mat["texture"] in inst.texture_files().files
    assert all(0.0 <= c <= 1.0 for c in mat["color"])


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = cf.MODELS[name]()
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
    a, b = cf.MODELS[name](), cf.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(25):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)
        assert m.bounds[0][1] == pytest.approx(0.0, abs=1e-4)


# --- bristlecone, strip-bark ------------------------------------------------------------


def _live_share(m: inst.Model, f: dict[str, Any], axis: int) -> float:
    """The share of the crown's side-view outline (the convex hull of everything above
    the lowest living limb) that live foliage covers, on a 10 cm grid."""
    cell = 0.1
    leaves = _tris(m, f, "leaves")[:, :, [axis, 1]]
    rng = np.random.default_rng(0)
    u = rng.uniform(size=(40, 2))
    u[u.sum(axis=1) > 1] = 1 - u[u.sum(axis=1) > 1]
    a, b, c = leaves[:, 0], leaves[:, 1], leaves[:, 2]
    pts = a[:, None] + u[None, :, :1] * (b - a)[:, None] + u[None, :, 1:] * (c - a)[:, None]
    covered = len({tuple(k) for k in np.floor(pts.reshape(-1, 2) / cell).astype(int)})
    every = np.concatenate([_tris(m, f, p) for p in ("bark", "dead", "leaves")])
    every = every[every[:, :, 1].mean(axis=1) > f["limb_y"]][:, :, [axis, 1]].reshape(-1, 2)
    return covered * cell * cell / float(ConvexHull(every).volume)


def test_strip_live_foliage_is_about_a_third_of_the_crown() -> None:
    """The report: live foliage on 1-2 limbs, about 30 ± 15 % of the crown outline, the
    rest bare dead branches (an estimate; no source measures it)."""
    shares = []
    for sd in range(20):
        m, f = cf._bristlecone_strip(sd)
        shares.append((_live_share(m, f, 0) + _live_share(m, f, 2)) / 2)
        assert 1 <= f["live_limbs"] <= 2 and 4 <= f["dead"] <= 7
    assert 0.2 <= float(np.median(shares)) <= 0.4, shares
    assert min(shares) >= 0.1 and max(shares) <= 0.7, shares


def test_strip_mostly_dead_wood_with_one_upslope_bark_strip() -> None:
    """Brunstein 2006: one bark strip covering 5-10 % of the circumference, on the
    upslope side in 26 of 33 trees (the tree leans downslope); the report: 10 ± 5 %."""
    for sd in (403, 1, 2, 3, 4):
        m, f = cf._bristlecone_strip(sd)
        assert 0.05 <= f["share"] <= 0.25
        y = 0.5 * f["limb_y"]
        live = _slice(_tris(m, f, "bark"), y)
        dead = _slice(_tris(m, f, "dead"), y)
        # most of the trunk's outline at this height is dead wood
        c = dead.mean(axis=0)
        span = np.ptp(np.unwrap(np.sort(np.arctan2(live[:, 1] - c[1], live[:, 0] - c[0]))))
        assert span < 2 * np.pi * 0.5, (sd, span)
        if f["strips"] == 1:
            # the strip faces upslope: against the lean
            v = live.mean(axis=0) - c
            down = np.array([np.cos(f["az_down"]), np.sin(f["az_down"])])
            assert float(v @ down) < 0, sd
    # a second strip in about 15 % of trees (Brunstein: 8 of 39 had 2 or 3)
    two = np.mean([cf._bristlecone_strip(s)[1]["strips"] == 2 for s in range(60)])
    assert 0.03 <= two <= 0.3


def test_strip_twisted_leaning_slab_trunk() -> None:
    """Brunstein 2006: slab trunks, counter-clockwise spiral grain, leaning downslope;
    the report: a 2 ± 0.5 : 1 section, a lean of 5-20 degrees."""
    for sd in (403, 1, 2, 3):
        m, f = cf._bristlecone_strip(sd)
        trunk = _tris(m, f, "dead")
        lo = _slice(trunk, 0.3)
        hi = _slice(trunk, 0.85 * f["trunk_top"])
        lo, hi = lo - lo.mean(axis=0), hi - hi.mean(axis=0)
        ev, vec = np.linalg.eigh(np.cov(lo.T))
        assert 1.3 <= np.sqrt(ev[1] / ev[0]) <= 3.2, (sd, ev)
        _, vec2 = np.linalg.eigh(np.cov(hi.T))
        turn = np.degrees(np.arccos(min(1.0, abs(float(vec[:, 1] @ vec2[:, 1])))))
        assert turn > 15.0, (sd, turn)  # the section turns with height: twisted
        # leaning downslope
        shift = _slice(trunk, 0.85 * f["trunk_top"]).mean(axis=0) - _slice(trunk, 0.3).mean(axis=0)
        down = np.array([np.cos(f["az_down"]), np.sin(f["az_down"])])
        assert float(shift @ down) > 0.0, sd
        assert 5.0 <= f["lean"] <= 20.0


def test_strip_dead_spike_and_live_tops() -> None:
    """Brunstein 2006: a dead, erosion-sculpted pith spike in old trees; in 14 of 22 trees
    the living branches are taller than the spike, from 10 ft above to 15 ft below it."""
    above = []
    for sd in range(40):
        m, f = cf._bristlecone_strip(sd)
        dead = _metres(m, f, "dead")
        leaves = _metres(m, f, "leaves")
        spike_top = dead[np.argmax(dead[:, 1])]
        assert spike_top[1] == pytest.approx(f["spike_y"], abs=0.05)
        # the spike's top is bare: no foliage round its top metre
        near = np.hypot(leaves[:, 0] - spike_top[0], leaves[:, 2] - spike_top[2]) < 0.25
        assert not np.any(near & (leaves[:, 1] > spike_top[1] - 1.0)), sd
        diff = leaves[:, 1].max() - spike_top[1]
        assert -4.6 - 0.6 <= diff <= 3.0 + 0.6, (sd, diff)
        above.append(diff > 0)
        assert 2.0 <= f["top"] <= 13.5
    assert 0.45 <= np.mean(above) <= 0.85


# --- bristlecone, young --------------------------------------------------------------------


def _width_at(leaves: np.ndarray, y0: float, y1: float) -> float:
    band = leaves[(leaves[:, 1] >= y0) & (leaves[:, 1] < y1)]
    return float(np.percentile(np.hypot(band[:, 0], band[:, 2]), 95)) if len(band) else 0.0


def test_young_whole_bark_conical_to_rounded() -> None:
    """The report: younger trees (under ~500 years) have whole bark, a conical then
    rounded crown and no dead spike; Brunstein 2006: mature trees without dieback have
    crowns "rounded or somewhat flat on top"; round trunks 5-16 in across."""
    facts = [cf._young(s) for s in range(30)]
    ratios = []
    for m, f in facts:
        assert {q.name for q in m.parts} == {"bark_pine", "leaves_needle"}  # no dead wood
        assert 0.13 <= f["dbh"] <= 0.41 and 4.0 <= f["height"] <= 16.0
        leaves = _metres(m, f, "leaves")
        t = f["top"]
        ratios.append((_width_at(leaves, 0.78 * t, 0.9 * t) / _width_at(leaves, 0.3 * t, 0.5 * t),
                       f["mature"]))  # fmt: skip
        # the foliage reaches the top: no bare spike
        assert leaves[:, 1].max() > 0.97 * t
    cone = [r for r, mt in ratios if mt < 0.25]
    rnd = [r for r, mt in ratios if mt > 0.75]
    assert cone and rnd
    assert np.median(cone) < 0.6 and np.median(rnd) > np.median(cone) + 0.15, (cone, rnd)


# --- Montezuma cypress ---------------------------------------------------------------------


def test_montezuma_often_two_or_three_trunks_joined_at_the_base() -> None:
    """R-T & VS: "it often divides into two or three trunks, giving the impression of
    several trees joined at the base"; the report: 30 % of trees, split below 3 m."""
    multi = 0
    for sd in range(40):
        m, f = cf._montezuma(sd)
        bark = _tris(m, f, "bark")
        y = f["bole"] * 0.9
        pts = _slice(bark, y)
        # the tube's sides are coarse: points of one stem lie within half its radius
        groups = fcluster(linkage(pts, "single"), 0.25 * f["dbh"], criterion="distance")
        # the stems: the clusters at least a third of the trunk across
        big = [g for g in set(groups) if np.ptp(pts[groups == g], axis=0).max() > f["dbh"] / 3]
        assert len(big) == f["stems"], (sd, len(big), f["stems"])
        # one joined base below the split
        low = _slice(bark, 0.3)
        ang = np.sort(np.arctan2(low[:, 1], low[:, 0]))
        assert np.diff(np.r_[ang, ang[0] + 2 * np.pi]).max() < np.radians(20.0)  # one ring
        if f["stems"] > 1:
            multi += 1
            assert 1.0 <= f["split"] <= 3.0 and f["stems"] <= 3
    assert 0.15 <= multi / 40 <= 0.5


def test_montezuma_lobed_fluted_base() -> None:
    """The report: the base fluted into 4-8 rounded lobes reaching 1-3 m up the trunk on
    old trees; no knees (Earle)."""
    for sd in (422, 1, 2, 3, 4):
        m, f = cf._montezuma(sd)
        bark = _tris(m, f, "bark")
        assert 4 <= f["lobes"] <= 8 and 1.0 <= f["lobe_h"] <= 3.0
        pts = _slice(bark, 0.15)
        r = np.hypot(pts[:, 0], pts[:, 1])
        assert r.max() / r.min() > 1.3, sd  # lobed at the foot
        # the lobes die away up the trunk (a single trunk is round above them)
        if f["stems"] == 1:
            up = _slice(bark, f["lobe_h"] + 0.3)
            ru = np.hypot(up[:, 0] - up[:, 0].mean(), up[:, 1] - up[:, 1].mean())
            assert ru.max() / ru.min() < 1.15, sd
        # no knees: nothing but the trunk near the ground
        low = _metres(m, f, "bark")
        near = low[low[:, 1] < 0.5]
        assert np.hypot(near[:, 0], near[:, 2]).max() < f["base_r"] * 1.9 + 0.05


def test_montezuma_broad_crown_with_pendulous_curtains() -> None:
    """R-T & VS: "[copa] amplia, ramillas ... colgantes" (broad crown, pendulous
    branchlets); the report: crown 0.8 ± 0.25 x the height, curtains 0.5-2 m deep."""
    for sd in (422, 1, 2, 3):
        m, f = cf._montezuma(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.5 <= width / f["top"] <= 1.2, (sd, width / f["top"])
        assert 10.0 <= f["height"] <= 38.0
        # the curtains are the last cards drawn: each hangs straight down from the
        # outer and lower part of a foliage cloud, its tip well below its top
        q = next(q for q in m.parts if q.name == "leaves_needle")
        p = q.positions.astype(np.float64) * f["top"] / inst.REF_HEIGHT_M
        cards = p[-4 * len(f["curtains"]) :].reshape(-1, 4, 3)
        assert len(cards) == len(f["curtains"]) > 30
        for c, (_, y, _, tip_y, depth) in zip(cards, f["curtains"], strict=True):
            assert 0.5 <= depth <= 2.0
            assert c[:, 1].max() == pytest.approx(y, abs=0.02)
            assert c[:, 1].max() - c[:, 1].min() >= 0.95 * depth * 0.97  # near vertical
            assert tip_y < y - 0.45
        # the curtains hang below the branch points they come from: the nearest wood
        bark = _metres(m, f, "bark")
        below = 0
        for x, y, z, tip, _ in f["curtains"]:
            near = bark[np.argmin(np.linalg.norm(bark - np.array([x, y, z]), axis=1))]
            below += tip < near[1] - 0.3
        tips = f["curtains"]
        assert below / len(tips) > 0.9, (sd, below / len(tips))
