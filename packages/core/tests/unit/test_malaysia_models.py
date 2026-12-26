# SPDX-License-Identifier: AGPL-3.0-or-later
"""Generated Malaysian dipterocarps: the lowland red meranti, the hill seraya, the kapur,
the chengal and the subcanopy merawan are deterministic, within their triangle budgets,
built from library materials, and have the forms of the M12 agent's sourced report
(Forms_iconic/malaysia_dipterocarps.md; TFSS 2004, FM 1982, PROSEA, NParks, FRIM 2020):
the merantis' long boles on stout buttresses as wide as tall under lumpy cauliflower domes
on a few large limbs; the kapur's longer bare column on thin plank buttresses under
separate subcrownlets with gaps between them; the chengal's long bole under an even dome
of many radiating branches (inferred); the merawan's tapering bole on flying buttresses
and stilt roots under a narrow cone of drooping tiers."""

from __future__ import annotations

import math
from typing import Any

import numpy as np
import pytest
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import malaysia_models as my


def _seraya(seed: int) -> tuple[inst.Model, dict[str, Any]]:
    return my._shorea(seed, seraya=True)


SIZES = {"meranti_red_lowland": "large", "seraya_hill": "large", "kapur": "large",
         "chengal": "large", "hopea_subcanopy": "medium"}  # fmt: skip
MAKERS = {"meranti_red_lowland": my._shorea, "seraya_hill": _seraya, "kapur": my._kapur,
          "chengal": my._chengal, "hopea_subcanopy": my._hopea}  # fmt: skip
EMERGENTS = ("meranti_red_lowland", "seraya_hill", "kapur", "chengal")


def _metres(m: inst.Model, facts: dict[str, Any], prefix: str) -> np.ndarray:
    p = np.concatenate([q.positions for q in m.parts if q.name.startswith(prefix)])
    return p.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M


def _width(m: inst.Model, facts: dict[str, Any]) -> float:
    leaves = _metres(m, facts, "leaves")
    return float(max(np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2])))


def _lobes(m: inst.Model, facts: dict[str, Any]) -> list[np.ndarray]:
    """The foliage's separate pieces (each lobe is one connected mesh), in metres."""
    q = next(q for q in m.parts if q.name.startswith("leaves"))
    t = q.indices.astype(np.int64).reshape(-1, 3)
    n = len(q.positions)
    e = np.r_[t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]
    k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (n, n)))
    p = q.positions.astype(np.float64) * facts["top"] / inst.REF_HEIGHT_M
    used = np.unique(t)
    return [p[np.intersect1d(np.flatnonzero(lab == i), used)] for i in range(k)
            if np.isin(np.flatnonzero(lab == i), used).any()]  # fmt: skip


def _bare_bole(m: inst.Model, f: dict[str, Any], above: float, hang: float = 0.0) -> None:
    """Nothing wider than the bole between ``above`` and 1 m under the bole's top, and no
    foliage more than ``hang`` below the bole's top: a clear bole."""
    bark = _metres(m, f, "bark")
    mid = bark[(bark[:, 1] > above) & (bark[:, 1] < f["bole"] - 1.0)]
    assert len(mid) and np.hypot(mid[:, 0], mid[:, 2]).max() < 0.7 * f["dbh"] + 0.05
    assert _metres(m, f, "leaves")[:, 1].min() > f["bole"] - hang


def test_models_listed() -> None:
    assert set(my.MODELS) == set(SIZES)
    for name, make in my.MODELS.items():
        assert make().name == name


@pytest.mark.parametrize("name", sorted(SIZES))
def test_budget_materials_and_mesh(name: str) -> None:
    m = my.MODELS[name]()
    assert inst.budget_status(m.triangles, SIZES[name]) == "ok", m.triangles
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-4)
    assert hi[1] == pytest.approx(inst.REF_HEIGHT_M, abs=1e-3)
    assert {q.name for q in m.parts} == {"bark", "leaves_broadleaf"}  # no new materials
    for q in m.parts:
        assert q.name in inst.MATERIALS
        assert np.isfinite(q.positions).all() and np.isfinite(q.normals).all()
        assert len(q.indices) % 3 == 0 and q.indices.max() < len(q.positions)
        assert len(q.normals) == len(q.positions) == len(q.uvs)
        np.testing.assert_allclose(np.linalg.norm(q.normals, axis=1), 1.0, atol=1e-4)


@pytest.mark.parametrize("name", sorted(SIZES))
def test_bark_winds_outward(name: str) -> None:
    """Every triangle faces the way its vertex normals do (zero-area ones aside), so the
    one-sided bark is lit on the outside (``Builder.add``)."""
    for q in my.MODELS[name]().parts:
        p = q.positions.astype(np.float64)
        t = q.indices.astype(np.int64).reshape(-1, 3)
        face = np.cross(p[t[:, 1]] - p[t[:, 0]], p[t[:, 2]] - p[t[:, 0]])
        real = np.linalg.norm(face, axis=1) > 1e-12
        assert (np.einsum("ij,ij->i", face, q.normals[t].sum(axis=1))[real] > 0).all()


@pytest.mark.parametrize("name", sorted(SIZES))
def test_deterministic_and_every_variant_within_budget(name: str) -> None:
    a, b = my.MODELS[name](), my.MODELS[name]()
    for p, q in zip(a.parts, b.parts, strict=True):
        assert p.name == q.name
        assert np.array_equal(p.positions, q.positions) and np.array_equal(p.indices, q.indices)
    c = MAKERS[name](5)[0]
    assert not np.array_equal(c.parts[0].positions, a.parts[0].positions)
    for sd in range(20):
        m = MAKERS[name](sd)[0]
        assert inst.budget_status(m.triangles, SIZES[name]) == "ok", (sd, m.triangles)


@pytest.mark.parametrize("name", EMERGENTS)
def test_emergents_have_a_clear_bole_and_buttresses(name: str) -> None:
    """Every emergent's bole is clear to its top (PROSEA: "branchless for ..."), and its
    buttresses reach out past the trunk at the ground."""
    for sd in (1, 2, 3):
        m, f = MAKERS[name](sd)
        # (the chengal's crown hangs round the bole's top to hide the limbs' bases)
        _bare_bole(m, f, f["buttress_h"] + 1.0, 1.5 if name == "chengal" else 0.0)
        foot = _metres(m, f, "bark")
        foot = foot[foot[:, 1] < 0.3]
        assert np.hypot(foot[:, 0], foot[:, 2]).max() > f["dbh"] / 2 + 0.8


@pytest.mark.parametrize("name", EMERGENTS)
def test_emergent_crowns_are_the_drawn_width(name: str) -> None:
    """The foliage spans the crown width each tree draws from the report's estimate
    (meranti and seraya 24 ± 6 m, kapur 20 ± 5 m, chengal 18 ± 5 m, at the typical
    height): within a fifth of it, and a tenth on average."""
    ratios = []
    for sd in range(10):
        m, f = MAKERS[name](sd)
        ratios.append(_width(m, f) / (2 * f["crown_r"]))
    lo = 0.8
    assert all(lo <= r_ <= 1.2 for r_ in ratios), ratios
    assert lo + 0.1 <= float(np.mean(ratios)) <= 1.1, ratios


def test_meranti_and_seraya_sizes_boles_and_stout_buttresses() -> None:
    """TFSS, PROSEA: *S. leprosula* "to 60 m", *S. parvifolia* "to 65 m", *S. curtisii* "to
    70 m"; boles "branchless for 18-30 m" (to 35 m) and "18-28 m"; buttresses "more or less
    as wide as tall", "to 2 m tall, stout" (to 4 m), seraya "to 1.8 m"; the report: 50 ± 7
    and 52 ± 8 m, clear bole 26 ± 6 and 23 ± 5 m, crown 45 ± 8% of the height deep."""
    low = [my._shorea(s)[1] for s in range(30)]
    ser = [_seraya(s)[1] for s in range(30)]
    assert all(40.0 <= f["height"] <= 65.0 and 0.7 <= f["dbh"] <= 2.0 for f in low)
    assert all(40.0 <= f["height"] <= 70.0 and 0.7 <= f["dbh"] <= 2.2 for f in ser)
    for f in low + ser:
        assert 0.47 - 1e-9 <= f["bole"] / f["height"] <= 0.63 + 1e-9
        assert 4 <= f["buttresses"] <= 7
    assert all(f["buttress_h"] <= 4.0 for f in low)
    assert all(f["buttress_h"] <= 2.3 * 1.15 for f in ser)
    assert 20.0 <= float(np.mean([f["bole"] for f in low])) <= 32.0
    assert np.mean([f["buttress_h"] for f in ser]) < np.mean([f["buttress_h"] for f in low])
    for sd in (472, 1, 2):
        m, f = my._shorea(sd)
        bark = _metres(m, f, "bark")
        # as wide as tall: the foot reaches out about as far as the buttress is tall
        foot = bark[bark[:, 1] < 0.3]
        out = np.hypot(foot[:, 0], foot[:, 2]).max() - f["dbh"] / 2
        assert 0.8 * f["buttress_h"] <= out <= 1.2 * f["buttress_h"] + 1.1, (sd, out)
        # and they are low: the bark is back to the bole's width above them
        band = bark[(bark[:, 1] > f["buttress_h"] + 0.2) & (bark[:, 1] < f["buttress_h"] + 3.0)]
        assert np.hypot(band[:, 0], band[:, 2]).max() < 0.7 * f["dbh"] + 0.05


def _bumps(m: inst.Model, f: dict[str, Any]) -> int:
    """Bumps on the crown's top surface: cells of its height map (seen from above, cells a
    24th of the crown's width) that are the highest within two cells and stand more than
    4% of the width above the lowest within four: the rounded sub-domes of a lumpy crown
    (a smooth dome or cone has one)."""
    from scipy.ndimage import maximum_filter, minimum_filter

    p = _metres(m, f, "leaves")
    w = float(max(np.ptp(p[:, 0]), np.ptp(p[:, 2])))
    ix = np.floor((p[:, 0] - p[:, 0].min()) / (w / 24)).astype(int)
    iz = np.floor((p[:, 2] - p[:, 2].min()) / (w / 24)).astype(int)
    hm = np.full((ix.max() + 1, iz.max() + 1), -np.inf)
    np.maximum.at(hm, (ix, iz), p[:, 1])
    seen = np.isfinite(hm)
    peak = (hm == maximum_filter(hm, size=5)) & seen
    low = minimum_filter(np.where(seen, hm, hm[seen].min()), size=9)
    return int((peak & (hm - low > 0.04 * w)).sum())


def test_meranti_cauliflower_dome_on_a_few_large_limbs() -> None:
    """TFSS: crowns "diffuse, cauliflower-shaped", "immense, cauliflower-shaped", "huge
    hemispherical cauliflower-shaped"; FM 1982 (reconstruction): main branches "few and
    large"; the report: 3-5 limbs at 30-50 degrees from vertical, crown 24 ± 6 m across
    (about 0.45 x the height; estimates), rounded sub-domes giving a lumpy outline."""
    for maker in (my._shorea, _seraya):
        facts = [maker(s)[1] for s in range(30)]
        assert all(3 <= f["limbs"] <= 5 for f in facts)
        assert all(f["limb_el_min"] >= 40.0 and f["limb_el_max"] <= 60.0 for f in facts)
        trees = [maker(s) for s in range(8)]
        ratios = [_width(m, f) / f["top"] for m, f in trees]
        assert 0.35 <= float(np.mean(ratios)) <= 0.65, ratios
        for m, f in trees:
            w = _width(m, f)
            assert 0.28 <= w / f["top"] <= 0.75, w / f["top"]
            leaves = _metres(m, f, "leaves")
            assert np.ptp(leaves[:, 1]) < f["depth"]  # the foliage within the crown's depth
            assert leaves[:, 1].max() > f["top"] - 0.5  # the dome is the top
        bumps = [_bumps(m, f) for m, f in trees]
        assert min(bumps) >= 2 and np.mean(bumps) >= 3, bumps  # lumpy: a cauliflower
    hopea = [_bumps(*my._hopea(s)) for s in range(8)]
    assert np.mean(hopea) < 2  # (a smooth cone has about one)


def test_kapur_longest_clear_bole_and_plank_buttresses() -> None:
    """PROSEA Dryo.: "a straight, columnar bole, often branchless for 30 m or more";
    "buttresses up to 5 m high"; TFSS: "often large hardly branching plank"; the report:
    52 ± 7 m (40-67 m), clear bole 30 ± 5 m (55-60% of the height, longer in proportion than
    meranti), buttresses 3 ± 1 m reaching 2.2 ± 0.8 m."""
    facts = [my._kapur(s)[1] for s in range(30)]
    low = [my._shorea(s)[1] for s in range(30)]
    assert all(40.0 <= f["height"] <= 67.0 and 0.7 <= f["dbh"] <= 2.0 for f in facts)
    assert all(0.52 - 1e-9 <= f["bole"] / f["height"] <= 0.68 + 1e-9 for f in facts)
    assert 27.0 <= float(np.mean([f["bole"] for f in facts])) <= 35.0
    assert np.mean([f["bole"] / f["height"] for f in facts]) > np.mean(
        [f["bole"] / f["height"] for f in low]
    )
    assert all(f["buttress_h"] <= 5.0 and 4 <= f["buttresses"] <= 6 for f in facts)
    for sd in (492, 1, 2):
        m, f = my._kapur(sd)
        bark = _metres(m, f, "bark")
        foot = bark[bark[:, 1] < 0.3]
        assert np.hypot(foot[:, 0], foot[:, 2]).max() > f["dbh"] / 2 + 0.85 * f["reach"]
        # plank: thin, so at mid-height the buttresses cover little of the ring round the
        # trunk (the bark's azimuths out past the trunk fill less than a third of it)
        ring = bark[(np.abs(bark[:, 1] - f["buttress_h"] * 0.3) < 0.15)
                    & (np.hypot(bark[:, 0], bark[:, 2]) > f["dbh"] / 2 + 0.3)]  # fmt: skip
        az = np.unique(np.floor(np.degrees(np.arctan2(ring[:, 2], ring[:, 0])) / 5.0))
        assert 0 < len(az) < 72 / 3


def test_kapur_separate_subcrownlets_with_gaps() -> None:
    """PROSEA Dryo.: "a few large and twisted branches"; "the development of many
    subcrownlets which subsequently develop mutual avoidance"; the report: 3-5 limbs at
    20-40 degrees from vertical, ending in 8-20 separate subcrownlets 3-6 m across with
    gaps of 0.5-1.5 m between them (estimates). The subcrownlets are found in the geometry:
    foliage lobes that touch are one subcrownlet; the separate ones are counted and their
    gaps measured vertex to vertex."""
    facts = [my._kapur(s)[1] for s in range(30)]
    assert all(3 <= f["limbs"] <= 5 for f in facts)
    assert all(f["limb_el_min"] >= 50.0 and f["limb_el_max"] <= 70.0 for f in facts)
    assert all(8 <= f["subcrowns_drawn"] <= 20 for f in facts)  # the report's range
    # the M12 agent's review: about 18 on the default tree, 14-20 on every tree here
    assert all(14 <= f["subcrowns_drawn"] <= 20 for f in facts[:20])
    assert 16 <= my._kapur(492)[1]["subcrowns_drawn"] <= 20
    assert all(f["subcrowns_drawn"] <= f["subcrowns_asked"] for f in facts)
    assert all(3.0 <= 2 * s <= 6.0 for f in facts for _, s in f["subcrowns"])
    for sd in (492, 1, 2, 3, 4):
        m, f = my._kapur(sd)
        lobes = _lobes(m, f)
        cs = np.array([p.mean(axis=0) for p in lobes])
        rs = np.array([np.linalg.norm(p - c, axis=1).max() for p, c in zip(lobes, cs, strict=True)])
        # group the lobes whose bounding spheres touch (single linkage)
        n = len(lobes)
        d = np.linalg.norm(cs[:, None] - cs[None], axis=2) - rs[:, None] - rs[None]
        k, lab = connected_components(d < 0.25)
        assert k == f["subcrowns_drawn"], (sd, k)
        assert 14 <= k <= 20
        groups = [np.concatenate([lobes[i] for i in range(n) if lab[i] == g]) for g in range(k)]
        spans, nearest = [], []
        for g, p in enumerate(groups):
            # 3-6 m across: the widest horizontal extent over eight directions
            dirs = [(math.cos(a), math.sin(a)) for a in np.linspace(0, math.pi, 8, endpoint=False)]
            spans.append(max(float(np.ptp(p[:, 0] * cx + p[:, 2] * cz)) for cx, cz in dirs))
            tree = cKDTree(p)
            nearest.append(
                min(float(tree.query(q)[0].min()) for j, q in enumerate(groups) if j != g)
            )
        assert all(2.9 <= w <= 6.05 for w in spans), (sd, spans)
        # about 4-4.5 m on average; a small crown packs its last few at 3-4 m
        assert float(np.mean(spans)) >= (3.9 if sd == 492 else 3.5), (sd, spans)
        assert min(nearest) >= 0.5, (sd, nearest)  # a real gap between subcrownlets
        # a typical gap 0.5-1.5 m: between the subcrownlets' spheres (as drawn), and at most
        # 2 m vertex to vertex (the lobes' sparse vertices sit a little inside the sphere)
        assert float(np.median(nearest)) <= 2.0, (sd, nearest)
        cs_, rs_ = (
            np.array([c for c, _ in f["subcrowns"]]),
            np.array([r for _, r in f["subcrowns"]]),
        )
        sg = np.linalg.norm(cs_[:, None] - cs_[None], axis=2) - rs_[:, None] - rs_[None]
        np.fill_diagonal(sg, np.inf)
        assert sg.min() >= 0.5 - 1e-9 and float(np.median(sg.min(axis=1))) <= 1.5, sd
    # the crown: 20 ± 5 m across at the typical 52 m (scaled with the height)
    for sd in range(10):
        m, f = my._kapur(sd)
        assert 15.0 <= 2 * f["crown_r"] * 52.0 / f["height"] <= 25.0
        assert 0.85 <= _width(m, f) / (2 * f["crown_r"]) <= 1.15, (sd, _width(m, f))


def _side_masks(m: inst.Model, f: dict[str, Any], ax: int, px: float = 0.1) -> tuple[Any, ...]:
    """Side view along the other horizontal axis, rasterised at ``px`` metres: the foliage
    mask, the bark mask and the mask of the foliage's convex outline."""
    from PIL import Image, ImageDraw
    from scipy.spatial import ConvexHull

    k = f["top"] / inst.REF_HEIGHT_M
    tri = {q.name: (q.positions.astype(np.float64) * k)[q.indices.reshape(-1, 3)] for q in m.parts}
    lo = min(float(t[..., ax].min()) for t in tri.values())
    w = int((max(float(t[..., ax].max()) for t in tri.values()) - lo) / px) + 2
    h = int(f["top"] / px) + 2

    def raster(polys: Any) -> np.ndarray:
        im = Image.new("1", (w, h))
        d = ImageDraw.Draw(im)
        for t in polys:
            d.polygon([((p[0] - lo) / px, (f["top"] - p[1]) / px) for p in t], fill=1)
        return np.asarray(im)

    leaf = raster(tri["leaves_broadleaf"][..., [ax, 1]])
    bark = raster(tri["bark"][..., [ax, 1]])
    lv = tri["leaves_broadleaf"].reshape(-1, 3)[:, [ax, 1]]
    hull = raster([lv[ConvexHull(lv).vertices]])
    return leaf, bark, hull


def test_chengal_even_dome_of_many_radiating_branches() -> None:
    """PROSEA Neob.: "sometimes over 60 m tall", "average diameter of 90 cm", "prominently
    buttressed" (the report: bole 26 ± 6 m); FM 1982: "tall stout buttresses"; the
    crown inferred from *Hopea* (PROSEA Hopea-m: "hemispherical, with many small straight
    branches radiating from the bole apex"): the report's 8-14 branches at 40-65 degrees
    from vertical, crown 18 ± 5 m across, 40% of the height deep (estimates)."""
    facts = [my._chengal(s)[1] for s in range(30)]
    assert all(35.0 <= f["height"] <= 65.0 and 0.6 <= f["dbh"] <= 1.5 for f in facts)
    assert all(0.52 - 1e-9 <= f["bole"] / f["height"] <= 0.68 + 1e-9 for f in facts)
    assert all(8 <= f["limbs"] <= 14 for f in facts)
    assert all(f["limb_el_min"] >= 25.0 and f["limb_el_max"] <= 50.0 for f in facts)
    assert all(f["buttress_h"] <= 4.0 and 4 <= f["buttresses"] <= 7 for f in facts)
    low = [my._shorea(s)[1] for s in range(30)]
    assert min(f["limbs"] for f in facts) > max(f["limbs"] for f in low)  # many, not few
    for sd in (509, 1, 2):
        m, f = my._chengal(sd)
        leaves = _metres(m, f, "leaves")
        wx, wz = np.ptp(leaves[:, 0]), np.ptp(leaves[:, 2])
        assert min(wx, wz) / max(wx, wz) > 0.75  # even, round in plan
        assert 0.25 <= max(wx, wz) / f["top"] <= 0.65
        # the foliage is centred over the bole: an even dome, not one-sided
        assert np.hypot(*leaves[:, [0, 2]].mean(axis=0)) < 0.12 * max(wx, wz)


def test_chengal_dome_is_filled_so_the_limbs_show_only_from_below() -> None:
    """The report's dense, even dome (a judgement: the crown is inferred), on every seed:
    seen from either side, the foliage covers most of its own outline, and almost no bark
    shows through it or above it (bark with foliage under it in the same column of the
    view); the radiating limbs show only under the dome."""
    for sd in (509, *range(20)):
        m, f = my._chengal(sd)
        for ax in (0, 2):
            leaf, bark, hull = _side_masks(m, f, ax)
            assert (leaf & hull).sum() / hull.sum() >= 0.88, (sd, ax)
            under = np.flipud(np.cumsum(np.flipud(leaf), axis=0) > 0)  # foliage at or below
            seen = (bark & ~leaf & under).sum() / max(int((bark & under).sum()), 1)
            assert seen <= 0.05, (sd, ax, seen)
            assert (bark & ~under).any()  # the limbs and bole under the dome


def test_chengal_straight_limbs_hidden_under_a_deep_crown() -> None:
    """The M12 agent's gallery review (report section 3.4): straight branches at 40-65
    degrees from vertical, with no outward bow and turn-up, under a crown 40% of the
    height deep whose lower foliage reaches down to the crown base (about 60% of the
    height) and hides the limbs' bases. On every seed, seen from either side, the bark
    showing (not behind foliage) above the crown base and within the crown's width is at
    most 5% of the foliage's area, and each limb is straight (its path at most 5% of its
    length off its chord)."""
    for sd in (509, *range(20)):
        m, f = my._chengal(sd)
        assert 0.52 - 1e-9 <= f["bole"] / f["height"] <= 0.68 + 1e-9
        assert f["crown_base"] == f["bole"]  # the crown starts at the bole's top
        assert _metres(m, f, "leaves")[:, 1].min() < f["bole"] + 0.5  # its foliage hangs there
        for path in f["limb_paths"]:
            d = path[-1] - path[0]
            ln = float(np.linalg.norm(d))
            el = math.degrees(math.atan2(d[1], math.hypot(d[0], d[2])))
            assert 25.0 - 1e-6 <= el <= 50.0 + 1e-6  # 40-65 degrees from vertical
            rel = path - path[0]
            off = np.linalg.norm(rel - np.outer(rel @ d / ln, d / ln), axis=1)
            assert off.max() <= 0.05 * ln  # straight: no bow, no turn-up
        for ax in (0, 2):
            leaf, bark, _ = _side_masks(m, f, ax)
            rows = (f["top"] - (np.arange(leaf.shape[0]) + 0.5) * 0.1)[:, None]
            cols = np.flatnonzero(leaf.any(axis=0))
            inside = np.zeros_like(leaf)
            inside[:, cols.min() : cols.max() + 1] = True
            seen = bark & ~leaf & inside & (rows > f["crown_base"])
            assert seen.sum() <= 0.05 * leaf.sum(), (sd, ax, seen.sum() / leaf.sum())
    # straightness, on the drawn bark: every limb tube's centre line is its chord
    m, f = my._chengal(509)
    bark = _metres(m, f, "bark")
    for path in f["limb_paths"]:
        p0, p1 = path[0], path[-1]
        ln = float(np.linalg.norm(p1 - p0))
        u = (p1 - p0) / ln
        t = (bark - p0) @ u
        near = bark[(t > 0.05 * ln) & (t < 0.95 * ln)]
        off = np.linalg.norm(near - p0 - np.outer((near - p0) @ u, u), axis=1)
        # the limb's own ring sits within its radius of the chord: no bow
        assert np.sort(off)[: 7 * 2].max() < 0.05 * ln


def test_hopea_flying_buttresses_and_stilt_roots() -> None:
    """TFSS: *H. nervosa* "to 30 m tall, to 1 m diameter; buttresses thin, flying
    buttresses to 2 m tall; stilt roots present"; PROSEA: "bole small, cylindrical,
    frequently crooked"; the report: 24 ± 5 m, DBH 0.45 ± 0.15 m, 4-6 flying buttresses
    1.5 ± 0.5 m up (at most 2 m) reaching 1 ± 0.4 m, open below; 0-4 stilt roots 5-10 cm
    across from 0.5-1.5 m up (estimates)."""
    facts = [my._hopea(s)[1] for s in range(40)]
    assert all(15.0 <= f["height"] <= 35.0 and 0.3 <= f["dbh"] <= 0.6 for f in facts)
    assert all(4.0 <= f["bole"] <= max(4.0, 0.5 * f["height"]) for f in facts)
    assert all(4 <= len(f["flying"]) <= 6 and len(f["stilts"]) <= 4 for f in facts)
    assert all(hk <= 2.0 and 0.6 <= rk <= 1.4 for f in facts for _, hk, rk, _ in f["flying"])
    assert all(0.05 <= 2 * rs <= 0.1 and 0.5 <= hs <= 1.5
               for f in facts for _, hs, rs, _ in f["stilts"])  # fmt: skip
    assert sum(bool(f["stilts"]) for f in facts) > 20  # stilt roots are the usual thing
    assert 10 <= sum(f["bent"] for f in facts) <= 30  # "frequently crooked": about half
    for sd in (526, *range(20)):  # every tree: 4-6 thin, arched flying buttresses
        m, f = my._hopea(sd)
        assert 4 <= len(f["flying"]) <= 6
        assert all(1.0 <= hk <= 2.0 and 0.6 <= rk <= 1.4 for _, hk, rk, _ in f["flying"])
        bark = _metres(m, f, "bark")
        rad = np.hypot(bark[:, 0], bark[:, 2])
        az = np.arctan2(bark[:, 2], bark[:, 0])
        r = f["dbh"] / 2

        def wedge(a: float, w: float, az: np.ndarray = az) -> np.ndarray:
            return np.abs((az - a + math.pi) % (2 * math.pi) - math.pi) < w

        for a, hk, rk, _ in f["flying"]:
            near = wedge(a, math.radians(12.0))
            # open underneath: the fin is off the ground between the trunk and its foot
            arch = bark[near & (rad > 1.3 * r + 0.1) & (rad < r + 0.5 * rk)]
            assert len(arch) and arch[:, 1].min() > 0.1, (sd, a)
            # it reaches up to its height at the trunk and out to its foot
            assert bark[near & (rad < 1.5 * r + 0.2 * rk) & (rad > 0.9 * r), 1].max() > 0.8 * hk
            assert rad[near & (bark[:, 1] < 0.3)].max() > r + 0.85 * rk
        for a, hs, _, land in f["stilts"]:
            near = wedge(a, math.radians(10.0))
            # a root in the air off the trunk, landing out from it
            air = bark[near & (rad > 1.3 * r + 0.05) & (bark[:, 1] > 0.2)]
            assert len(air) and air[:, 1].max() > 0.6 * hs
            assert rad[near & (bark[:, 1] < 0.15)].max() > r + 0.7 * land


def test_hopea_narrow_cone_of_drooping_tiers() -> None:
    """PROSEA Hopea-m: "crown in small trees lanceolate, monopodial with slender, more or
    less horizontal and pendant branches"; "a pagoda like appearance" (saplings); FM 1982
    (reconstruction): "the crown remains lanceolate or conical"; the report: 0.35 ± 0.08 x
    the height across, tiers every 1-2 m, near horizontal with drooping tips."""
    for sd in (526, 1, 2, 3, 4):
        m, f = my._hopea(sd)
        leaves = _metres(m, f, "leaves")
        h = f["top"]
        lean = np.array([f["lean_dir"][0], f["lean_dir"][2]]) * f["lean"]
        off = leaves[:, [0, 2]] - lean * (np.clip(leaves[:, 1], 0, h) / f["height"])[:, None] ** 1.5
        rr = np.hypot(off[:, 0], off[:, 1])
        assert 0.2 <= 2 * rr.max() / h <= 0.5, 2 * rr.max() / h
        # conical: narrower up the crown, third by third
        y0, y1 = f["bole"], h
        cut = y0 + (y1 - y0) * np.arange(4) / 3
        thirds = [
            rr[(leaves[:, 1] >= cut[k]) & (leaves[:, 1] < cut[k + 1])].max() for k in range(3)
        ]
        assert thirds[0] > thirds[1] > thirds[2], thirds
        # tiers of near-horizontal branches whose tips droop below where they leave
        assert f["tiers"] >= 4
        assert all(tip < y for y, tip, _ in f["branches"])
        assert leaves[:, 1].min() > f["bole"] - 2.0  # the crown starts at the bole's top
    hop = [_width(*my._hopea(s)) / my._hopea(s)[1]["top"] for s in range(6)]
    mer = [_width(*my._shorea(s)) / my._shorea(s)[1]["top"] for s in range(6)]
    assert np.mean(hop) < np.mean(mer)
