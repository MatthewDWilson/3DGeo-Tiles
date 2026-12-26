# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated stilt-root palms: the walking palm and the huacrapona are deterministic,
within the palm triangle budget, built from library materials, and have the forms of the
M12 agent's sourced report (Forms_iconic/stiltpalms.md; Henderson 1990, Goldsmith &
Zahawi 2007): *Socratea*'s open cone of about 17 diagonal roots under a stem standing in
the air, *Iriartea*'s dense cone of many more, near-vertical roots, its mid-stem swelling
in some palms, and both palms' crownshaft and few fronds."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import stiltpalm_models as sp

SIZES = {"socratea_palm": "palm", "iriartea_palm": "palm"}
MAKERS = {"socratea_palm": sp._socratea, "iriartea_palm": sp._iriartea}
MATERIALS = {"bark", "bark_stiltpalm", "bark_crownshaft", "leaves_strap"}


def _metres(m: inst.Model, facts: dict[str, float], name: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name == name])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def test_models_listed() -> None:
    assert set(sp.MODELS) == set(SIZES)
    for name, make in sp.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = sp.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert {q.name for q in m.parts} == MATERIALS
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_deterministic_and_every_variant_within_budget(name: str) -> None:
    a, b = sp.MODELS[name](), sp.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(40):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


def test_socratea_open_cone_of_diagonal_roots() -> None:
    """G&Z 2007: 16-17 roots on average (Henderson: to 25), leaving the stem up to about
    1.7 m, landing on a circle about 1.4 m across; the stem stands on them."""
    facts = [sp._socratea(s)[1] for s in range(40)]
    assert all(8 <= f["roots"] <= 25 for f in facts)
    assert 14.0 <= float(np.mean([f["roots"] for f in facts])) <= 20.0
    assert all(1.0 <= f["cone"] <= 2.5 for f in facts)
    assert all(5 <= f["fronds"] <= 9 for f in facts)
    assert 0.05 < sum(f["broken"] > 0 for f in facts) / len(facts) < 0.4
    m, f = sp._socratea(241)
    roots = _metres(m, f, "bark")
    stem = _metres(m, f, "bark_palm")
    # the roots leave the stem no higher than the cone's top (plus their thickness)
    assert f["cone"] - 0.3 < roots[:, 1].max() < f["cone"] + 0.1
    # their feet land round the cone's base circle, well out from the stem
    feet = roots[roots[:, 1] < 0.02]
    rf = np.hypot(feet[:, 0], feet[:, 2])
    assert rf.max() == pytest.approx(f["base_r"], abs=0.3)
    assert rf.max() > 4 * f["stem_r"]
    # the stem's foot is in the air above the ground, standing on the roots
    assert stem[:, 1].min() > 0.1
    # crownshaft above the stem
    shaft = _metres(m, f, "bark_crownshaft")
    assert shaft[:, 1].min() > 0.8 * f["stem_h"]


def test_iriartea_dense_steep_cone_with_more_roots() -> None:
    """Henderson 1990: Iriartea's roots "to 100 ... nearly vertical, closely spaced and
    forming a dense cone", against Socratea's widely spaced diagonal ones; its cone
    narrower (about 0.9 m against 1.4 m)."""
    soc = [sp._socratea(s)[1] for s in range(30)]
    iri = [sp._iriartea(s)[1] for s in range(30)]
    assert min(f["roots"] for f in iri) > max(f["roots"] for f in soc)
    assert all(25 <= f["roots"] <= 100 and f["cone"] <= 2.0 for f in iri)
    assert all(f["root_angle"] < 18.0 for f in iri)
    assert np.mean([f["root_angle"] for f in iri]) < np.mean([f["root_angle"] for f in soc])
    assert all(4 <= f["fronds"] <= 7 for f in iri)
    ms, fs = sp._socratea(241)
    mi, fi = sp._iriartea(251)

    def feet(m: inst.Model, f: dict[str, float]) -> np.ndarray:
        r = _metres(m, f, "bark")
        return np.hypot(r[r[:, 1] < 0.02, 0], r[r[:, 1] < 0.02, 2])

    assert feet(mi, fi).max() < feet(ms, fs).max()
    # many more feet on the ground: each root (and fork) ends in a flat ring of
    # sides + 1 points at y = 0 (Socratea's roots have 5 sides, Iriartea's 3)
    n_s = int(np.sum(_metres(ms, fs, "bark")[:, 1] < 1e-4)) / 6
    n_i = int(np.sum(_metres(mi, fi, "bark")[:, 1] < 1e-4)) / 4
    assert n_s >= fs["roots"] and n_i >= fi["roots"]
    assert n_i > 1.5 * n_s


def test_iriartea_swelling_in_some_palms_only() -> None:
    """Henderson 1990: "stem more or less ventricose", 12-70 cm at the swelling; markedly
    swollen in lowland populations, cylindrical in many others."""
    facts = [sp._iriartea(s)[1] for s in range(60)]
    share = sum(f["swollen"] for f in facts) / len(facts)
    assert 0.4 < share < 0.8
    assert all(2 * f["stem_r"] * f["bulge"] <= 0.70 + 1e-9 for f in facts)
    swollen = next(s for s in range(60) if facts[s]["swollen"] and facts[s]["bulge"] > 1.7)
    plain = next(s for s in range(60) if not facts[s]["swollen"])
    for sd, lo, hi in ((swollen, 1.5, 3.0), (plain, 0.0, 1.3)):
        m, f = sp._iriartea(sd)
        stem = _metres(m, f, "bark_palm")
        r = np.hypot(stem[:, 0], stem[:, 2])

        def at(
            y: float, stem: np.ndarray = stem, r: np.ndarray = r, h: float = f["stem_h"]
        ) -> float:
            return float(r[np.abs(stem[:, 1] - y) < 0.06 * h].max())

        ratio = at(f["bulge_at"] * f["stem_h"]) / at(0.12 * f["stem_h"])
        assert lo < ratio < hi, (sd, ratio)
        if sd == swollen:  # a long spindle: over 1.3 x the base for a fifth of the stem
            ys = np.linspace(0.15, 0.9, 61) * f["stem_h"]
            wide = [at(float(y)) > 1.3 * at(0.12 * f["stem_h"]) for y in ys]
            assert sum(wide) / len(ys) * 0.75 > 0.2
    assert sp._iriartea(251)[1]["swollen"] == 1.0  # the default shows the lowland form


def _crown_width(m: inst.Model, facts: dict[str, float]) -> float:
    p = _metres(m, facts, "leaves_strap")
    return float(max(np.ptp(p[:, 0]), np.ptp(p[:, 2])))


def test_palm_crowns_have_the_sourced_frond_lengths_and_arch_up() -> None:
    """Henderson 1990: Socratea's 7 leaves with a 1.4-2.8 m rachis (the report: 2.5 ±
    0.5 m, a crown about 4-5 m across); Iriartea's 4-7 stiffly spreading leaves with a
    2-4.3 m rachis (a crown about 6-7 m). The drawn rachis lengths are measured on the
    geometry the generator built, and the fronds rise above the crownshaft."""
    soc = [sp._socratea(s) for s in range(20)]
    iri = [sp._iriartea(s) for s in range(20)]
    for _, f in soc:
        assert f["frond_min"] >= 1.8 and f["frond_max"] <= 3.3
    assert 2.2 <= np.mean([(f["frond_min"] + f["frond_max"]) / 2 for _, f in soc]) <= 2.8
    for _, f in iri:
        assert f["frond_min"] >= 2.0 and f["frond_max"] <= 4.3
    ws = [_crown_width(m, f) for m, f in soc]
    wi = [_crown_width(m, f) for m, f in iri]
    assert 4.0 <= float(np.mean(ws)) <= 5.0 and min(ws) > 3.3
    assert 5.8 <= float(np.mean(wi)) <= 7.2 and min(wi) > 4.8
    for m, f in soc + iri:  # arching up and out, not lying flat
        leaves = _metres(m, f, "leaves_strap")
        assert leaves[:, 1].max() > f["hub_y"] + 1.0
