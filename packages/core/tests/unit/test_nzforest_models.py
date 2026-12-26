# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated New Zealand forest icons: the mature kauri, the kauri ricker and the nīkau are
deterministic, within their triangle budgets, built from library materials, and have the
forms of the M12 agent's sourced report (Forms_iconic/nz_chile.md; Allan 1961, Moore &
Edgar 1970, NZPCN, Earle): the kauri's almost untapered clear bole under a broad, flat to
domed cap of a few massive forking limbs; the ricker's narrow cone of short whorled
branches from low on the trunk; the nīkau's ringed green stem, short bulging crownshaft
and upright shuttlecock of about ten fronds no longer than 3 m."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import nzforest_models as nz

SIZES = {"kauri_mature": "large", "kauri_ricker": "medium", "nikau_palm": "palm"}
MATERIALS = {
    "kauri_mature": {"bark_agathis", "leaves_broadleaf"},
    "kauri_ricker": {"bark_agathis", "leaves_broadleaf"},
    "nikau_palm": {"bark_rhopalostylis", "bark_crownshaft", "leaves_strap"},
}
MAKERS = {"kauri_mature": nz._kauri, "kauri_ricker": nz._ricker, "nikau_palm": nz._nikau}


def _metres(m: inst.Model, facts: dict[str, float], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _section(m: inst.Model, facts: dict[str, float], y: float, name: str) -> np.ndarray:
    """Where the part's triangle edges cross the horizontal plane at height ``y`` (m)."""
    q = next(q for q in m.parts if q.name == name)
    t = (q.positions.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M)[
        q.indices.reshape(-1, 3)
    ]
    pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = t[:, i], t[:, j]
        hit = ((a[:, 1] - y) * (b[:, 1] - y) <= 0) & (np.abs(a[:, 1] - b[:, 1]) > 1e-9)
        k = (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1])
        pts.append(a[hit] + (b[hit] - a[hit]) * k[:, None])
    return np.concatenate(pts)


def test_models_listed() -> None:
    assert set(nz.MODELS) == set(SIZES)
    for name, make in nz.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = nz.MODELS[name]()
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
    a, b = nz.MODELS[name](), nz.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(25):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


def test_kauri_clear_untapered_bole_and_no_low_branches() -> None:
    """Earle: "Trunk remarkably cylindrical, with almost no visible taper, often 15 m or
    more to the first branch"; NZPCN: basal branches abscissed, the trunk "devoid of
    branches for majority of its height"; the report: DBH 1.8 ± 0.8 m, clear bole 15 ± 5
    m, the first limb at 0.85-0.95 x the DBH."""
    facts = [nz._kauri(s)[1] for s in range(30)]
    assert all(35.0 <= f["height"] <= 52.0 for f in facts)
    assert all(0.13 <= f["dbh"] / f["height"] <= 0.155 for f in facts)  # the owner
    assert all(0.34 <= f["bole"] / f["height"] <= 0.42 for f in facts)
    assert all(0.85 <= f["top_ratio"] <= 0.95 for f in facts)
    for sd in (312, 1, 2):
        m, f = nz._kauri(sd)
        bark = _metres(m, f, "bark")
        leaves = _metres(m, f, "leaves")
        # nothing but the bole below its top: no low branches, no foliage
        # below the limbs' roots: a massive limb (up to 0.7 x the bole) leaves the bole a
        # little under its top, so its surface reaches down about a bole radius
        low = bark[bark[:, 1] < f["bole"] - 2.0 * f["bole_top_r"]]
        assert np.hypot(low[:, 0], low[:, 2]).max() < 1.3 * f["dbh"] / 2 + 0.05
        assert leaves[:, 1].min() > f["bole"] + 1.0

        # almost no taper: the bole's width high up against breast height
        def width(y: float, m: inst.Model = m, f: dict[str, float] = f) -> float:
            p = _section(m, f, y, "bark")
            return float(np.hypot(p[:, 0], p[:, 2]).max())

        dbh = 2 * width(1.3)
        assert dbh == pytest.approx(f["dbh"], rel=0.15)
        assert 0.8 <= width(0.85 * f["bole"]) / width(3.0) <= 0.98
        # the clear bole is a large share of the tree
        assert f["bole"] / f["top"] > 0.25


def test_kauri_broad_flat_cap_of_few_forking_limbs() -> None:
    """Earle: mature crown "globular or flat-topped"; NZTR crowns 30-38 m on the giants;
    the report: 22 ± 8 m across (drawn here from its upper part, 24-30 m), 1/3-2/5 of the
    height deep, 5 ± 2 limbs forking 2-3 times, foliage in clumps at the tips."""
    facts = [nz._kauri(s)[1] for s in range(30)]
    assert all(3 <= f["limbs"] <= 7 for f in facts)
    assert all(0.72 <= 2 * f["crown_r"] / f["height"] <= 0.85 for f in facts)
    assert all(f["forks_min"] >= 2 for f in facts)
    for sd in (312, 1, 2, 3):
        m, f = nz._kauri(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 20.0 <= width <= 40.0, (sd, width)
        # a cap: wider than deep, in the upper part of the tree
        assert width > 1.2 * np.ptp(leaves[:, 1])
        # low clumps on the limbs (the owner: bushy just above the branches), still above
        # the bole
        assert leaves[:, 1].min() > 0.38 * f["top"]
        # flat to domed: the outer foliage nearly as high as the middle
        r = np.hypot(leaves[:, 0], leaves[:, 2])
        mid = leaves[r < 0.3 * width / 2, 1].max()
        assert leaves[r > 0.6 * width / 2, 1].max() > mid - 0.3 * np.ptp(leaves[:, 1])


def test_kauri_massive_limbs_leave_the_bole_low_and_thick() -> None:
    """Massive limbs (the report: Tāne Mahuta's branches are tree-sized), drawn at 0.35-0.5
    x the bole and rising at 38-48 degrees above horizontal (the owner's 40-45 degrees)
    before they fork; measured on the paths the generator drew."""
    facts = [nz._kauri(s)[1] for s in range(30)]
    for f in facts:
        assert f["limb_el_min"] >= 38.0 and f["limb_el_max"] <= 48.0
        assert f["limb_dep_max"] <= 53.0  # the drawn limb's first stretch
        assert f["limb_r_min"] >= 0.35 * f["limb_ref"] - 1e-9
        assert f["limb_r_min"] <= 0.5 * f["limb_ref"] + 1e-9  # not thickened with the bole
        assert f["limb_r1_min"] >= 0.85 * 0.35 * f["limb_ref"] - 1e-9  # thick to the fork
    for sd in (312, 1, 2, 3):
        m, f = nz._kauri(sd)
        bark = _metres(m, f, "bark")
        r = np.hypot(bark[:, 0], bark[:, 2])
        # spreading: wood a third of the way out to the cap's edge, not far over the bole's
        # top (a limb at 60 degrees or steeper would be far higher there)
        ring = bark[(r > 0.3 * f["crown_r"]) & (r < 0.4 * f["crown_r"])]
        assert ring[:, 1].min() < f["bole"] + 0.4 * f["crown_r"] * np.tan(np.radians(50.0))
        # and thick: the limbs' wood just outside the bole is deep, top to bottom
        # (the window scales with the bole: a giant's limbs are metres thick)
        tr = f["bole_top_r"]
        y = bark[:, 1] - f["bole"]
        lr = f["limb_ref"]
        near = bark[(r > 1.05 * tr) & (r < 1.05 * tr + 3.0 * lr) & (y > -2.0 * tr) & (y < 3.0 * tr)]
        assert np.ptp(near[:, 1]) > 0.6 * lr
        # a smooth join (the owner, hub #47): nothing sticks out of the trunk below the
        # split, where the limbs leave side by side from its top
        below = bark[(y > 0.0) & (bark[:, 1] < f["split"] - 0.5 * lr)]
        assert np.hypot(below[:, 0], below[:, 2]).max() <= 1.02 * tr


def test_ricker_narrow_cone_of_whorls_from_low_on_the_trunk() -> None:
    """Earle: rickers have "tall, thin trunks and narrow, pyramid-shaped crowns"; NZPCN:
    "columnar growth form with trunk scarcely free of branches"; the report: crown width
    0.25-0.35 x the height, its base at 15-25% of the height, whorled branches."""
    for sd in (311, 1, 2, 3):
        m, f = nz._ricker(sd)
        assert 0.15 <= f["crown_base"] / f["height"] <= 0.25
        assert f["whorls"] >= 6
        allp = _metres(m, f, "")
        width = max(np.ptp(allp[:, 0]), np.ptp(allp[:, 2]))
        assert 0.18 <= width / f["top"] <= 0.38, (sd, width / f["top"])
        leaves = _metres(m, f, "leaves")
        assert leaves[:, 1].min() < 0.3 * f["top"]  # foliage from low on the trunk
        # a cone: narrower near the top than in the lower crown
        r = np.hypot(leaves[:, 0], leaves[:, 2])
        y = leaves[:, 1]
        assert r[y > 0.8 * f["top"]].max() < 0.7 * r[y < 0.5 * f["top"]].max()
    kauri = nz._kauri(312)
    m, f = nz._ricker(311)
    assert f["dbh"] < kauri[1]["dbh"]


def test_nikau_fronds_count_length_and_shuttlecock() -> None:
    """NZPCN: fronds "up to 3 m long", leaflets "ascending"; M&E 1970: "closely set and
    ascending sharply"; the report: 10 ± 3 fronds, 2.5 ± 0.5 m, held stiffly up with
    little droop, an upright shuttlecock (drawn at 35-70 degrees, the oldest one or two
    lower: judgements). The drawn rachis length is measured on the
    geometry."""
    facts = [nz._nikau(s)[1] for s in range(40)]
    assert all(7 <= f["fronds"] <= 13 for f in facts)
    assert 9.0 <= float(np.mean([f["fronds"] for f in facts])) <= 11.0
    for f in facts:
        assert f["frond_min"] >= 1.9 and f["frond_max"] <= 3.0 + 1e-9
        assert f["tip_rise_min"] > 0.0  # every frond's tip above the hub: none hang
        # steep: all but the oldest one or two tips over 25 degrees above the hub
        assert f["steep_share"] >= (f["fronds"] - f["old"]) / f["fronds"] - 1e-9
        assert f["tip_el_median"] >= 35.0
    assert 2.2 <= np.mean([(f["frond_min"] + f["frond_max"]) / 2 for f in facts]) <= 2.8
    for sd in (321, 1, 2):
        m, f = nz._nikau(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 3.0 <= width <= 6.0, (sd, width)
        # the fronds rise: most of the foliage above the crownshaft's top
        assert np.mean(leaves[:, 1] > f["hub_y"]) > 0.8


def test_nikau_green_ringed_stem_and_short_bulging_crownshaft() -> None:
    """NZPCN: trunk "covered in grey-green leaf scars, otherwise green", crownshaft
    "0.6-(1) m long, dark green, smooth, bulging"; M&E: "Trunk to c. 10 m. x 25 cm."."""
    for sd in (321, 1, 2):
        m, f = nz._nikau(sd)
        assert 2.0 <= f["top_h"] <= 15.0 and 0.1 <= f["stem_r"] <= 0.15
        # rings 3-8 cm apart, in the photo bark: two rings a texture tile along the stem
        assert 0.03 <= f["spacing"] <= 0.08
        q = [p for p in m.parts if p.name == "bark_rhopalostylis"]
        assert len(q) == 1
        stem = f["top_h"] - f["shaft_len"]
        tiles = float(np.ptp(q[0].uvs[:, 1]))
        assert tiles == pytest.approx(stem / (2 * f["spacing"]), rel=0.05)
        # the crownshaft: short, and wider than the stem in its middle
        y_mid = f["top_h"] - f["shaft_len"] / 2
        p = _section(m, f, y_mid, "bark_crownshaft")
        r_mid = float(np.hypot(p[:, 0] - p[:, 0].mean(), p[:, 2] - p[:, 2].mean()).max())
        q = _section(m, f, 0.5 * (f["top_h"] - f["shaft_len"]), "bark_rhopalostylis")
        r_stem = float(np.hypot(q[:, 0] - q[:, 0].mean(), q[:, 2] - q[:, 2].mean()).max())
        assert 1.25 <= r_mid / r_stem <= 1.7, (sd, r_mid / r_stem)
        assert 0.4 <= f["shaft_len"] <= 1.0
