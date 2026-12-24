# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated South American icons: the wax palm, the ombú and the silk floss tree are
deterministic, within their triangle budgets, built from library materials, and have the
forms of the M12 agent's sourced report (Forms_iconic/aus_samerica.md; Sanín & Galeano
2011, ICRAF, Muñoz et al. 1993, Gibbs & Semir 2003, Carvalho 2003): the wax palm's very
tall, slim, cylindrical stem without a crownshaft under a dense hemispheric crown of
hanging pinnae; the ombú's mound-like swollen base with surface roots and no plank
buttresses under a broad dome; the silk floss tree's spiny trunk, bellied in some trees,
under a crown about as wide as tall."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import samerica_models as sa

SIZES = {"wax_palm": "palm", "ombu": "large", "silk_floss": "medium"}
MATERIALS = {
    "wax_palm": {"bark", "bark_palm", "leaves_strap"},
    "ombu": {"bark", "leaves_broadleaf"},
    "silk_floss": {"bark", "leaves_broadleaf"},
}
MAKERS = {"wax_palm": sa._waxpalm, "ombu": sa._ombu, "silk_floss": sa._silkfloss}


def _metres(m: inst.Model, facts: dict[str, float], prefix: str) -> np.ndarray:
    # "bark" is the wood alone, not the wax palm's stem (bark_palm)
    keep = [
        q for q in m.parts if q.name == prefix or (prefix != "bark" and q.name.startswith(prefix))
    ]
    p = np.concatenate([q.positions for q in keep])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _section(m: inst.Model, facts: dict[str, float], y: float, name: str) -> np.ndarray:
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


def _radius(m: inst.Model, facts: dict[str, float], y: float, name: str = "bark") -> float:
    p = _section(m, facts, y, name)
    return float(np.hypot(p[:, 0], p[:, 2]).max())


def test_models_listed() -> None:
    assert set(sa.MODELS) == set(SIZES)
    for name, make in sa.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = sa.MODELS[name]()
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
    a, b = sa.MODELS[name](), sa.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(25):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


def test_wax_palm_slim_cylindrical_stem_without_crownshaft() -> None:
    """S&G 2011: "Stem (13-)20-45(-60) m tall ... 25-40 cm diam., white"; the sheath "not
    arranged in a crownshaft"; the report: no source for a narrowing below the crown."""
    facts = [sa._waxpalm(s)[1] for s in range(30)]
    assert all(20.0 <= f["height"] <= 55.0 and 0.13 <= f["stem_r"] <= 0.19 for f in facts)
    for sd in (351, 1, 2):
        m, f = sa._waxpalm(sd)
        # cylindrical: as wide just below the crown as at mid-height
        mid = _radius(m, f, 0.5 * f["stem_h"], "bark_palm")
        high = _radius(m, f, f["stem_h"] - 1.0, "bark_palm")
        assert high / mid > 0.97
        assert f["top"] / (2 * mid) > 80  # very slim
        # no crownshaft: the leaf-base collar is short and barely wider than the stem
        collar = _metres(m, f, "bark")
        collar = collar[collar[:, 1] > f["stem_h"] - 2.0]  # (not the stem, bark_palm)
        assert np.ptp(collar[:, 1]) < 1.2
        assert np.hypot(collar[:, 0] - collar[:, 0].mean(),
                        collar[:, 2] - collar[:, 2].mean()).max() < 1.3 * mid  # fmt: skip


def test_wax_palm_dense_hemispheric_crown_of_hanging_pinnae() -> None:
    """S&G 2011: "Leaves 14-20, in a dense, hemispheric crown"; pinnae "completely
    pendulous"; the report: fronds 4.2 ± 0.8 m (drawn length measured), crown 7 ± 1.5 m."""
    facts = [sa._waxpalm(s) for s in range(20)]
    widths = []
    for m, f in facts:
        assert 14 <= f["fronds"] <= 20
        assert f["frond_min"] >= 3.2 and f["frond_max"] <= 5.3
        leaves = _metres(m, f, "leaves")
        widths.append(max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2])))
        # hemispheric: foliage above and below the hub, more of it hanging below
        assert leaves[:, 1].max() > f["hub_y"] + 1.0
        assert leaves[:, 1].min() < f["hub_y"] - 1.5
    assert 5.5 <= float(np.mean(widths)) <= 8.5
    # the pinna cards hang: their long edges near vertical
    m, f = facts[0]
    q = next(q for q in m.parts if q.name == "leaves_strap")
    n = q.normals.astype(np.float64)
    assert np.mean(np.abs(n[:, 1]) < 0.3) > 0.6


def test_ombu_mound_base_and_surface_roots_without_planks() -> None:
    """ICRAF: "uniquely swollen at the base ... standing on a mound"; MRC 1993: roots
    "superficiales y muy destacadas"; the report: mound 3.5 ± 1.5 m (2-7 m) at about 2-3 x
    the trunk, 4-8 surface roots 1-3 m beyond it, no plank buttresses."""
    facts = [sa._ombu(s)[1] for s in range(30)]
    for f in facts:
        assert 2.0 <= f["mound_d"] <= 7.0
        assert 2.0 - 1e-9 <= f["mound_d"] / f["trunk_d"] <= 3.0 + 1e-9 or f["mound_d"] in (2.0, 7.0)
        assert 4 <= f["roots"] <= 8 and f["root_min"] >= 1.0 and f["root_max"] <= 3.0
    for sd in (361, 1, 2):
        m, f = sa._ombu(sd)
        r_trunk = _radius(m, f, 1.6)
        r_mound = _radius(m, f, 0.25)
        assert r_trunk == pytest.approx(f["trunk_d"] / 2, rel=0.1)
        assert r_mound > 1.4 * r_trunk  # standing on a swelling
        # a round mound, not fins: its section at 0.5 m is near circular (lumpy only)
        p = _section(m, f, 0.5, "bark")
        r = np.hypot(p[:, 0], p[:, 2])
        assert r.min() / r.max() > 0.55
        # the roots run out low along the ground
        bark = _metres(m, f, "bark")
        far = bark[np.hypot(bark[:, 0], bark[:, 2]) > f["mound_d"] / 2 + 0.5]
        far = far[far[:, 1] < 2.0]
        assert len(far) and far[:, 1].max() < 0.5


def test_ombu_broad_dome_wider_than_tall() -> None:
    """MRC 1993: "copa globosa"; NZTR: 20.5-22.5 m crowns on 14.8 m trees; the report:
    spread 1.0-1.6 x the height."""
    for sd in (361, 1, 2, 3):
        m, f = sa._ombu(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 1.0 <= width / f["top"] <= 1.8, (sd, width / f["top"])
        assert 2.0 <= f["split"] <= 4.0


def test_silk_floss_belly_in_some_trees_and_conical_spines() -> None:
    """Carvalho 2003: "às vezes um tanto barrigudo e em forma de garrafa, armado de fortes
    acúleos"; G&S 2003: thorns "perfectly conical, 8-15 mm"; the report: a belly at
    1-3 m of 1.0-1.6 x, one tree in three nearly cylindrical, spines every 10-20 cm."""
    facts = [sa._silkfloss(s)[1] for s in range(60)]
    share = sum(f["bellied"] for f in facts) / len(facts)
    assert 0.5 < share < 0.85
    assert all(1.0 <= f["belly"] <= 1.6 and 1.0 <= f["belly_y"] <= 3.0 for f in facts)
    swollen = next(s for s in range(60) if facts[s]["belly"] > 1.35)
    plain = next(s for s in range(60) if not facts[s]["bellied"])
    for sd, lo, hi in ((swollen, 1.25, 1.75), (plain, 0.9, 1.15)):
        m, f = sa._silkfloss(sd)
        ratio = _radius(m, f, f["belly_y"]) / _radius(m, f, f["bole"] * 0.85)
        assert lo < ratio < hi, (sd, ratio)
    m, f = sa._silkfloss(390)
    # the spines: about one per spacing x spacing of the bole's bark, each 8-15 mm long
    area = 2 * np.pi * f["dbh"] / 2 * f["bole"]
    assert 0.5 < f["spines"] / (area / f["spacing"] ** 2) < 1.5
    assert f["spine_min"] >= 0.008 and f["spine_max"] <= 0.015
    # each spine is three triangles standing out of the bark, perpendicular to it: the
    # bark reaches out past the trunk's surface by no more than a spine's length
    for y in np.linspace(0.6, 0.8 * f["bole"], 5):
        p = _section(m, f, float(y), "bark")
        r = np.hypot(p[:, 0], p[:, 2])
        assert r.max() - np.median(r) < 0.02 + 0.02 * np.median(r)


def test_silk_floss_crown_about_as_wide_as_tall() -> None:
    """The report: crown spread about 1.0 ± 0.25 x the height (estimate), a broad rounded
    crown on 3-5 limbs at 40-60 degrees from vertical."""
    facts = [sa._silkfloss(s)[1] for s in range(30)]
    assert all(3 <= f["limbs"] <= 5 for f in facts)
    assert all(f["limb_el_min"] >= 30.0 and f["limb_el_max"] <= 50.0 for f in facts)
    for sd in (390, 1, 2, 3):
        m, f = sa._silkfloss(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.65 <= width / f["top"] <= 1.45, (sd, width / f["top"])  # clumps overhang
        # domed, not a flat umbrella: highest in the middle, and deep, clumps at mixed
        # heights (the shape is a judgement)
        r = np.hypot(leaves[:, 0] - np.median(leaves[:, 0]), leaves[:, 2] - np.median(leaves[:, 2]))
        assert leaves[r < 0.25 * width / 2, 1].max() > leaves[r > 0.7 * width / 2, 1].max()
        assert np.ptp(leaves[:, 1]) > 0.35 * width, (sd, np.ptp(leaves[:, 1]) / width)
