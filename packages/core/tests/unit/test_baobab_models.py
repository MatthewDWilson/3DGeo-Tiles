# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated baobabs: the three forms of the M12 agent's sourced report
(Forms_iconic/baobabs.md; Baum 1995) are deterministic, within the large triangle budget,
built from library materials, and have their forms: *A. digitata*'s massive trunk, five to
nine limbs and broad rounded crown; *A. grandidieri*'s near-cylindrical column and thin,
flat crown of near-horizontal limbs; *A. gregorii*'s bottle trunk widest below its neck,
often several stems."""

from __future__ import annotations

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import baobab_models as bm
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"baobab_digitata": "large", "baobab_grandidieri": "large", "baobab_gregorii": "large"}
MAKERS = {"baobab_digitata": bm._digitata, "baobab_grandidieri": bm._grandidieri,
          "baobab_gregorii": bm._gregorii}  # fmt: skip


def _metres(m: inst.Model, facts: dict[str, float], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _section(m: inst.Model, facts: dict[str, float], y: float) -> np.ndarray:
    """Where the bark's triangle edges cross the horizontal plane at height ``y`` (m)."""
    q = next(q for q in m.parts if q.name == "bark")
    t = (q.positions.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M)[
        q.indices.reshape(-1, 3)
    ]
    pts = []
    for i, j in ((0, 1), (1, 2), (2, 0)):
        a, b = t[:, i], t[:, j]
        da, db = a[:, 1] - y, b[:, 1] - y
        hit = (da * db <= 0) & (np.abs(a[:, 1] - b[:, 1]) > 1e-9)
        k = (y - a[hit, 1]) / (b[hit, 1] - a[hit, 1])
        pts.append(a[hit] + (b[hit] - a[hit]) * k[:, None])
    return np.concatenate(pts)


def _radius_at(m: inst.Model, facts: dict[str, float], y: float) -> float:
    """The bark's largest distance from the axis at height ``y`` (m)."""
    p = _section(m, facts, y)
    return float(np.hypot(p[:, 0], p[:, 2]).max())


def test_models_listed() -> None:
    assert set(bm.MODELS) == set(SIZES)
    for name, make in bm.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = bm.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    bark = "bark_grandidieri" if name == "baobab_grandidieri" else "bark_adansonia"
    assert {q.name for q in m.parts} == {bark, "leaves_adansonia"}
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_deterministic_and_every_variant_within_budget(name: str) -> None:
    a, b = bm.MODELS[name](), bm.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(15):
        assert inst.budget_status(MAKERS[name](sd)[0].triangles, "large") == "ok", sd


def test_digitata_massive_trunk_and_broad_rounded_crown() -> None:
    """Baum 1995: massive trees to 25 m with spreading, rounded crowns and massive
    branches; the report: 16 ± 4 m tall, crown about 1.1 x the height (0.7-1.8), DBH
    3.0 ± 1.0 m, 5-9 primary limbs at 40-70 degrees from vertical."""
    facts = [bm._digitata(s)[1] for s in range(30)]
    assert all(5 <= f["limbs"] <= 9 for f in facts)
    assert all(f["limb_angle_min"] >= 40.0 and f["limb_angle_max"] <= 70.0 for f in facts)
    assert all(10.0 <= f["height"] <= 25.0 and 2.0 <= f["dbh"] <= 4.0 for f in facts)
    # massive for its height: slim trunks only on short trees
    assert all(f["dbh"] >= min(4.0, 0.19 * f["height"]) - 1e-9 for f in facts)
    for sd in (261, 1, 2, 3):
        m, f = bm._digitata(sd)
        leaves = _metres(m, f, "leaves")
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert 0.7 <= width / f["top"] <= 1.8, (sd, width / f["top"])
        # massive: the trunk at breast height is a large share of the height
        dbh = 2 * _radius_at(m, f, 1.3)
        assert dbh == pytest.approx(f["dbh"], rel=0.12)
        assert dbh / f["top"] > 0.15
        # rounded: highest in the middle
        r = np.hypot(leaves[:, 0], leaves[:, 2])
        assert leaves[r < 0.25 * width / 2, 1].max() > leaves[r > 0.75 * width / 2, 1].max()


def test_grandidieri_column_and_flat_crown() -> None:
    """Baum 1995: "usually single, cylindrical trunks and flat-topped crowns; primary
    branches regularly distributed, mainly horizontal"; the report: 6-12 limbs in a short
    whorl at the top, crown depth 10-20% of the height."""
    facts = [bm._grandidieri(s)[1] for s in range(30)]
    assert all(6 <= f["limbs"] <= 12 for f in facts)
    assert all(f["limb_elev_min"] >= -15.0 and f["limb_elev_max"] <= 15.0 for f in facts)
    assert all(18.0 <= f["height"] <= 30.0 for f in facts)
    for sd in (271, 1, 2):
        m, f = bm._grandidieri(sd)
        leaves = _metres(m, f, "leaves")
        # a near-cylindrical column: little taper between low and high on it
        lo = _radius_at(m, f, 0.15 * f["column"])
        hi = _radius_at(m, f, 0.65 * f["column"])
        assert 0.8 <= hi / lo <= 0.98, (sd, hi / lo)
        # the crown is a thin, flat layer at the top, wider than deep
        assert np.ptp(leaves[:, 1]) < 0.22 * f["top"]
        assert leaves[:, 1].min() > 0.7 * f["top"]
        width = max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2]))
        assert width > 2.0 * np.ptp(leaves[:, 1])


def test_gregorii_bottle_trunk_and_several_stems() -> None:
    """FloraBase: "trunk bottle-shaped"; Baum 1995: "often with multiple trunks,
    sometimes having a marked constriction beneath the branches"; 5-15 m tall."""
    facts = [bm._gregorii(s)[1] for s in range(80)]
    single = sum(f["stems"] == 1 for f in facts) / len(facts)
    assert 0.35 < single < 0.65
    assert all(1 <= f["stems"] <= 4 and 5.0 <= f["height"] <= 15.0 for f in facts)
    sd = next(s for s in range(80) if facts[s]["stems"] == 1)
    m, f = bm._gregorii(sd)
    t_h = f["trunk_h"]
    ys = np.linspace(0.05 * t_h, 0.92 * t_h, 12)
    radii = np.array([_radius_at(m, f, float(y)) for y in ys])
    widest = float(ys[int(np.argmax(radii))])
    # widest low on the trunk, well below the neck, and much wider than the neck
    assert 0.2 * t_h <= widest <= 0.55 * t_h
    assert radii.max() > 1.4 * _radius_at(m, f, 0.92 * t_h)

    # one stem is round about the axis at 0.8 of the trunk's height; several stems
    # parting from a fused base are off the axis there, so the section is far from round
    def roundness(sd: int) -> float:
        mm, ff = bm._gregorii(sd)
        p = _section(mm, ff, 0.8 * ff["trunk_h"])
        r = np.hypot(p[:, 0], p[:, 2])
        return float(r.min() / r.max())

    assert roundness(sd) > 0.9
    multi = [s for s in range(30) if facts[s]["stems"] >= 2][:5]
    assert all(roundness(s) < 0.5 for s in multi)
