# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated screw pine: the pandanus is deterministic, within the small triangle budget,
built from library materials, and has the form of the M12 agent's sourced report
(Forms_iconic/tropics_asia_pacific.md; Thomson et al. 2006, PROSEA, NParks, FAO
Maldives): a single trunk to its first fork at about 4 m on prop roots from its lowest
1.5 m, forking two or three ways into an open candelabra, a spiral rosette of long strap
leaves at each tip with the top third hanging down, and fruit heads only on female
trees."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import pandanus_models as pd

MATERIALS = {"bark_palm", "bark", "leaves_strap"}


def _metres(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _part(m: inst.Model, facts: dict[str, Any], name: str) -> np.ndarray:
    p = next(q for q in m.parts if q.name == name).positions
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _leaves(m: inst.Model, facts: dict[str, Any]) -> np.ndarray:
    """Each leaf's points (n x 4 x 3 across x 3, metres)."""
    return _metres(m, facts, "leaves").reshape(-1, pd.LEAF_POINTS, 3, 3)


def test_models_listed_and_fruit_material_registered() -> None:
    assert set(pd.MODELS) == {"pandanus"}
    assert pd.MODELS["pandanus"]().name == "pandanus"
    mat = pd.MATERIALS["fruit_pandanus"]
    assert inst.MATERIALS["fruit_pandanus"] == mat
    assert not mat["alpha"] and mat["texture"] in inst.texture_files().files


def test_budget_materials_and_mesh() -> None:
    m, f = pd._pandanus(465)
    assert pd.MODELS["pandanus"]().parts[0].positions.tobytes() == m.parts[0].positions.tobytes()
    assert f["female"] and f["fruits"]
    assert inst.budget_status(m.triangles, "small") == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert {q.name for q in m.parts} == MATERIALS | {"fruit_pandanus"}
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


def test_deterministic_and_every_variant_within_budget() -> None:
    a, b = pd.pandanus(), pd.pandanus()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = pd._pandanus(5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(25):
        m, f = pd._pandanus(sd)
        assert inst.budget_status(m.triangles, "small") == "ok", (sd, m.triangles)
        names = {q.name for q in m.parts}
        assert names == (MATERIALS | {"fruit_pandanus"} if f["fruits"] else MATERIALS)


def test_prop_roots_from_the_low_trunk_reach_the_ground() -> None:
    """Thomson et al.: "thick, slightly spreading prop roots originating from the lower
    part (1-1.5 m ...) of the trunk"; the report: 8 ± 4 roots (unsourced), from 0.5-1.5 m
    up, reaching the ground 0.4-1.0 m from the trunk, 20-40 degrees from vertical."""
    for sd in (465, 1, 2, 3, 4):
        m, f = pd._pandanus(sd)
        roots = f["roots"]
        assert 4 <= len(roots) <= 12
        for y0, dist, ang in roots:
            assert 0.5 <= y0 <= 1.5 and 0.4 <= dist <= 1.0
            assert 15.0 <= ang <= 45.0, ang
        bark = _part(m, f, "bark")
        # each root's foot stands on the ground, 0.4-1.0 m out
        feet = bark[bark[:, 1] < 0.01]
        r = np.hypot(feet[:, 0], feet[:, 2])
        assert r.min() > 0.3 and r.max() < 1.1
        az = np.arctan2(feet[:, 2], feet[:, 0])
        n_feet = len({round(float(a), 1) for a in az})
        assert n_feet >= len(roots)  # one foot cluster per root at least
        # the roots leave the trunk only from its lowest 1.5 m
        roots_only = bark[np.hypot(bark[:, 0], bark[:, 2]) < 1.1]
        low = roots_only[roots_only[:, 1] < f["bole"] * 0.9]
        assert low[:, 1].max() <= 1.5 + 0.05 or f["aerial"] > 0


def test_single_trunk_to_the_first_fork() -> None:
    """Thomson et al.: wild seedling-derived plants have "a single bole or trunk for
    4-8 m ... before forking", stem diameter 12-25 cm; the report: 4 ± 1.5 m (2-8)."""
    for sd in (465, 1, 2, 3, 4, 5):
        m, f = pd._pandanus(sd)
        assert 2.0 <= f["bole"] <= 8.0 and f["bole"] <= 0.6 * f["height"] + 1e-9
        assert f["first_fork"] == pytest.approx(f["trunk_top"][1], abs=1e-9)
        assert 0.12 <= f["trunk_d"] <= 0.25
        stem = _metres(m, f, "bark_palm")
        below = stem[stem[:, 1] < 0.95 * f["first_fork"]]
        off = np.hypot(
            below[:, 0] - f["trunk_top"][0] * below[:, 1] / f["trunk_top"][1],
            below[:, 2] - f["trunk_top"][2] * below[:, 1] / f["trunk_top"][1],
        )
        assert off.max() < f["trunk_d"] / 2 + 0.03  # nothing but the trunk
        # the leaves are all above the fork
        assert _metres(m, f, "leaves")[:, 1].min() > 0.9 * f["first_fork"]


def test_forks_two_or_three_ways_to_the_tips() -> None:
    """FAO Maldives: "Branching is dichotomous ... or trichotomous"; Thomson et al.:
    females up to about 15 branches, males up to about 30; the report: 15 ± 5 and
    25 ± 8 tips, 3-4 forking levels."""
    facts = [pd._pandanus(s)[1] for s in range(30)]
    assert any(f["female"] for f in facts) and not all(f["female"] for f in facts)
    for f in facts:
        assert set(f["arities"]) <= {2, 3} and 2 in f["arities"]
        lo, hi = (10, 20) if f["female"] else (17, 33)
        assert lo <= f["tips"] <= hi
        assert 3 <= f["orders"] <= 5  # forking levels: one segment order per fork
        if not f["female"]:
            assert not f["fruits"]


def test_rosette_leaves_droop_in_their_top_third() -> None:
    """Thomson et al.: "the midrib is bent, and the upper third (or so) of the leaf hangs
    down, giving pandanus plants their characteristic drooping appearance"; PROSEA
    1-1.7 m x 6-8 cm; the report: 1.4 ± 0.3 m x 7 ± 2 cm, the lower two thirds rising at
    30-60 degrees."""
    for sd in (465, 1, 2):
        m, f = pd._pandanus(sd)
        lv = _leaves(m, f)
        assert len(lv) == f["leaves"] and len(lv) <= 600
        mid = lv[:, :, 1]  # the midrib
        assert np.all(mid[:, 2, 1] > mid[:, 0, 1])  # the lower part rises
        assert np.all(mid[:, 3, 1] < mid[:, 2, 1] - 0.1)  # the top third hangs down
        lower = mid[:, 2] - mid[:, 0]
        el = np.degrees(np.arctan2(lower[:, 1], np.hypot(lower[:, 0], lower[:, 2])))
        assert el.min() > 20.0 and el.max() < 65.0
        ln = np.linalg.norm(np.diff(mid, axis=1), axis=2).sum(axis=1)
        assert ln.max() <= 2.0 * 1.1 * 1.03 and np.median(ln) > 0.8
        w = np.linalg.norm(lv[:, 1, 2] - lv[:, 1, 0], axis=1)
        assert w.max() <= 0.09 * 1.1 + 1e-6


def test_crown_about_as_wide_as_tall_and_fruit_hang_under_rosettes() -> None:
    """Thomson et al.: "about the same canopy spread"; fruit heads 8-30 x 4-20 cm, only on
    female trees; the report: 3 ± 2 heads, 20 x 15 cm ± 5 x 3 cm, hanging from rosette
    centres on short stalks."""
    for sd in (465, 1, 2, 3):
        m, f = pd._pandanus(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.7 <= width / f["top"] <= 1.3, (sd, width / f["top"])
        if f["female"]:
            assert 1 <= len(f["fruits"]) <= 5
            stem = _metres(m, f, "bark_palm")
            for x, y, z, ln, dia in f["fruits"]:
                assert 0.15 <= ln <= 0.25 and 0.12 <= dia <= 0.18
                above = stem[np.hypot(stem[:, 0] - x, stem[:, 2] - z) < 0.12]
                assert len(above) and above[:, 1].max() > y  # hangs under a branch tip
