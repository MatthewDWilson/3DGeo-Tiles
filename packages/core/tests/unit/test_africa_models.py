# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated African icons: the quiver tree and the sausage tree are deterministic, within
their triangle budgets, built from library materials, and have the forms of the M12
agent's sourced report (Forms_iconic/africa.md; SANBI, PROTA, Jack et al. 2014, Namah et
al. 2019): the quiver tree's strongly tapered trunk forking at about half its height into
strict binary forks with ten nodes and a rounded crown of rosettes; the sausage tree's
short, low-branching trunk under a broad dome, with its long fruits hanging on stalks
about 1 m long below the outer and lower branches."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import africa_models as af
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"quiver_tree": "small", "kigelia_sausage": "medium"}
MATERIALS = {
    "quiver_tree": {"bark_aloidendron", "leaves_succulent"},
    "kigelia_sausage": {"bark", "leaves_broadleaf", "pods_kigelia"},
}
MAKERS = {"quiver_tree": af._quiver, "kigelia_sausage": af._kigelia}


def _metres(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _radius_at(m: inst.Model, facts: dict[str, Any], y: float) -> float:
    q = next(q for q in m.parts if q.name == "bark")
    t = (q.positions.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M)[
        q.indices.reshape(-1, 3)
    ]
    pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = t[:, i], t[:, j]
        hit = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (np.abs(a[:, 1] - b[:, 1]) > 1e-9)
        k = (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1])
        pts.append(a[hit] + (b[hit] - a[hit]) * k[:, None])
    p = np.concatenate(pts)
    return float(np.hypot(p[:, 0] - np.median(p[:, 0]), p[:, 2] - np.median(p[:, 2])).max())


def test_models_listed() -> None:
    assert set(af.MODELS) == set(SIZES)
    for name, make in af.MODELS.items():
        assert make().name == name


def test_fruit_material_is_registered() -> None:
    assert inst.MATERIALS["pods_kigelia"] == af.MATERIALS["pods_kigelia"]
    assert not af.MATERIALS["pods_kigelia"]["alpha"]


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = af.MODELS[name]()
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
    a, b = af.MODELS[name](), af.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(25):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


def test_quiver_binary_forks_ten_nodes_and_rosettes() -> None:
    """Jack 2014: mature adults have 6-10 dichotomous nodes and more than 10 rosettes,
    3-5.5 m tall with a canopy of 2-3.5 m; the report: strict binary forks 3-4 levels
    deep, one rosette at each tip."""
    facts = [af._quiver(s)[1] for s in range(30)]
    for f in facts:
        assert 6 <= f["nodes"] <= 10
        assert f["rosettes"] > 10 and f["rosettes"] == f["nodes"] + 1  # strictly binary
        assert 3 <= f["depth"] <= 4
        assert 3.0 <= f["height"] <= 7.0
    m, f = af._quiver(331)
    leaves = _metres(m, f, "leaves")
    width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
    assert 1.8 <= width <= 4.2
    # a rounded crown: the rosettes highest in the middle
    r = np.hypot(leaves[:, 0], leaves[:, 2])
    assert leaves[r < 0.25 * width / 2, 1].max() > leaves[r > 0.75 * width / 2, 1].max()


def test_quiver_tapered_trunk_forks_at_half_height() -> None:
    """LLIFLE (secondary): branching starts "about halfway up the trunk"; Jack 2014: basal
    circumference 197 cm (about 63 cm across); the report: a strongly tapered cone, 0.45-
    0.55 x the base at the first fork."""
    for sd in (331, 1, 2, 3):
        m, f = af._quiver(sd)
        assert 0.45 <= f["fork_y"] / f["height"] <= 0.55
        assert 0.3 <= f["base_d"] <= 0.9
        bark = _metres(m, f, "bark")
        # nothing but the trunk below the first fork
        low = bark[bark[:, 1] < 0.9 * f["fork_y"]]
        assert np.hypot(low[:, 0], low[:, 2]).max() < f["base_d"] / 2 + 0.15
        # strongly tapered
        ratio = _radius_at(m, f, 0.85 * f["fork_y"]) / _radius_at(m, f, 0.1)
        assert 0.4 <= ratio <= 0.7, (sd, ratio)
        # the rosettes are all above the fork
        assert _metres(m, f, "leaves")[:, 1].min() > f["fork_y"]


def test_kigelia_low_branching_trunk_under_a_broad_dome() -> None:
    """SANBI: "The short, squat trunk ... supports a dense rounded to spreading crown (18 m
    high, 20 m wide)"; PROTA: "widely and low branching"; the report: 13 ± 4 m tall,
    crown 15 ± 4 m, clear bole 2-4 m."""
    for sd in (341, 1, 2, 3):
        m, f = af._kigelia(sd)
        assert 2.0 <= f["bole"] <= 4.0 and f["dbh"] <= 0.6
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.8 <= width / f["top"] <= 1.8, (sd, width / f["top"])
        assert leaves[:, 1].min() < 0.55 * f["top"]  # a deep dome on a short trunk


def test_kigelia_fruit_hang_on_long_stalks_below_branches() -> None:
    """PROTA: fruits "up to 100 cm x 18 cm ... with peduncle up to 100 cm long"; Namah
    2019: up to 225 a tree; the report: 45 ± 12 cm long, stalks 1.0 ± 0.5 m, 60 ± 40 a
    tree, hanging vertically below the lower and outer crown."""
    facts = [af._kigelia(s)[1] for s in range(25)]
    counts = [f["fruit"] for f in facts]
    assert all(20 <= c <= 100 for c in counts) and np.ptp(counts) > 20
    for f in facts:
        for _, _, _, stalk, ln, rad in f["fruits"]:
            assert 0.5 <= stalk <= 1.5 and 0.33 <= ln <= 0.57 and 0.04 <= rad <= 0.06
    m, f = af._kigelia(341)
    fruit = next(q for q in m.parts if q.name == "pods_kigelia")
    p = fruit.positions.astype(np.float64) * f["top"] / inst.REF_HEIGHT_M
    per = len(p) // len(f["fruits"])  # each fruit: a stalk then a capsule, the same size
    bark = _metres(m, f, "bark")
    crown_r = f["crown_r"]
    for k, (x, y, z, stalk, ln, _) in enumerate(f["fruits"]):
        g = p[k * per : (k + 1) * per]
        # hanging straight down from its branch point
        assert np.ptp(g[:, 1]) == pytest.approx(stalk + ln + 0.02, abs=0.03)
        assert np.hypot(g[:, 0] - x, g[:, 2] - z).max() < 0.08
        assert g[:, 1].max() == pytest.approx(y + 0.02, abs=0.01)
        # from a branch: some bark close to the stalk's top, out in the crown
        assert np.min(np.linalg.norm(bark - np.array([x, y, z]), axis=1)) < 0.6
        assert np.hypot(x, z) > 0.4 * crown_r


def test_kigelia_fruit_mostly_below_the_foliage() -> None:
    """The fruit hang below the crown's lower and outer branches: most fruit bottoms are
    below the lowest foliage over their spot, or outside the foliage."""
    m, f = af._kigelia(341)
    leaves = _metres(m, f, "leaves")
    low = 0
    for x, y, z, stalk, ln, _ in f["fruits"]:
        bottom = y - stalk - ln
        near = leaves[np.hypot(leaves[:, 0] - x, leaves[:, 2] - z) < 1.0]
        if len(near) == 0 or bottom < near[:, 1].min() + 0.3:
            low += 1
    assert low / len(f["fruits"]) > 0.5
