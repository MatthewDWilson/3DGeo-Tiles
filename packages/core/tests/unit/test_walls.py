# SPDX-License-Identifier: AGPL-3.0-or-later
"""Facades fitted to the walls (ADR 0078) on synthetic walls."""

from __future__ import annotations

import numpy as np
import pytest
import shapely
from PIL import Image

from three_dgeo_tiles import textures
from three_dgeo_tiles.buildings import walls as w


def _wall(x0: float, y0: float, x1: float, y1: float, z0: float, z1: float) -> np.ndarray:
    """Two triangles of a vertical rectangle from (x0, y0) to (x1, y1), z0 to z1."""
    a, b = (x0, y0), (x1, y1)
    q = np.array([[*a, z0], [*b, z0], [*b, z1], [*a, z1]], dtype=float)
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def _box(length: float, depth: float, height: float) -> np.ndarray:
    """The four walls of a box, counter-clockwise."""
    return np.concatenate(
        [
            _wall(0, 0, length, 0, 0, height),
            _wall(length, 0, length, depth, 0, height),
            _wall(length, depth, 0, depth, 0, height),
            _wall(0, depth, 0, 0, 0, height),
        ]
    )


def _split_gables(tri: np.ndarray, *args: float, cfg: dict = w.DEFAULTS, **kw):  # type: ignore[no-untyped-def]
    """:func:`walls.split_walls` with the gable rule on: the plain mask is a bool."""
    out, src, why, _ = w.split_walls(tri, *args, cfg={**cfg, "gable_plain": True}, **kw)
    return out, src, (why > 0) & (why != w.FITTED_TOP)


def test_whole_bays_per_face_and_whole_storeys() -> None:
    # 10.3 m and 7.4 m walls with 3 m bays: 3 and 2 whole bays (not 3.43 and 2.47);
    # 6.4 m to the eaves with 3 m storeys: 2 whole storeys.
    uv, counts = w.fitted_wall_uv(_box(10.3, 7.4, 6.4), 0.0, 3.0, 3.0)
    assert counts["faces"] == 4
    u, v = uv[..., 0], uv[..., 1]
    for face, bays in ((slice(0, 2), 3), (slice(2, 4), 2), (slice(4, 6), 3), (slice(6, 8), 2)):
        assert u[face].min() == pytest.approx(0.0) and u[face].max() == pytest.approx(bays)
    assert v.min() == pytest.approx(-2.0) and v.max() == pytest.approx(0.0)


def test_one_bay_minimum_and_narrow_faces_are_plain() -> None:
    blank = (0.05, -0.12)
    tri = np.concatenate([_wall(0, 0, 2.0, 0, 0, 3), _wall(5, 0, 5.8, 0, 0, 3)])
    uv, counts = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0, blank=blank)
    assert uv[:2, :, 0].max() == pytest.approx(1.0)  # 2.0 m: one whole bay
    assert np.allclose(uv[2:], blank) and counts["plain_narrow"] == 2  # 0.8 m: plain


def _plain_area(tri: np.ndarray, why: np.ndarray, reason: int) -> float:
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    return float(np.linalg.norm(n[why == reason], axis=1).sum()) / 2


def test_party_walls_are_plain() -> None:
    blank = (0.05, -0.12)
    tri = _box(10, 8, 6)
    party = shapely.LineString([(10, 0), (10, 8)])  # the east wall is shared
    out, src, why, _ = w.split_walls(tri, 0.0, 3.0, 3.0, party=party)
    assert np.array_equal(out, tri) and src.tolist() == list(range(8))  # nothing to cut
    assert why.tolist() == [0, 0, w.PLAIN_PARTY, w.PLAIN_PARTY, 0, 0, 0, 0]
    uv, _ = w.fitted_wall_uv(out, 0.0, 3.0, 3.0, plain=why > 0, blank=blank)
    assert np.allclose(uv[2:4], blank)
    assert not np.allclose(uv[0:2], blank)


def test_a_partly_shared_wall_is_plain_in_whole_bays() -> None:
    """A 12 m wall in four 3 m bays, of which a neighbour covers the last 5 m: the bays
    with 2 m and 3 m shared are plain up to the wall's top, and cut upright."""
    tri = _box(12, 8, 6)
    party = shapely.LineString([(7, 0), (12, 0)])
    out, src, why, _ = w.split_walls(tri, 0.0, 3.0, 3.0, party=party)
    assert _plain_area(out, why, w.PLAIN_PARTY) == pytest.approx(6.0 * 6.0)
    on = why == w.PLAIN_PARTY
    assert out[on][..., 0].min() == pytest.approx(6.0)
    assert out[(src < 2) & ~on][..., 0].max() == pytest.approx(6.0)
    # the walls beside it are as they were
    assert np.array_equal(out[src >= 4], tri[4:])


def test_a_neighbours_corner_takes_no_window() -> None:
    """A row house's front runs on into its neighbour's: the outline within the
    tolerance of the neighbour reaches half a metre along the front."""
    a, b = shapely.box(0, 0, 9, 8), shapely.box(9, 0, 18, 8)
    party = w.party_lines([a, b], 0.5)[0]
    out, _, why, _ = w.split_walls(_box(9, 8, 6), 0.0, 3.0, 3.0, party=party)
    assert np.array_equal(out, _box(9, 8, 6))
    assert why.tolist() == [0, 0, w.PLAIN_PARTY, w.PLAIN_PARTY, 0, 0, 0, 0]


def test_party_cuts_leave_no_corner_inside_a_neighbours_edge() -> None:
    party = shapely.LineString([(7, 0), (12, 0)])
    # the shared wall in two levels: the upper triangles share edges with the lower ones
    tri = np.concatenate([_wall(0, 0, 12, 0, 0, 3), _wall(0, 0, 12, 0, 3, 6)])
    out, _, _, _ = w.split_walls(tri, 0.0, 3.0, 3.0, party=party)
    corners = np.unique(out.reshape(-1, 3).round(6), axis=0)
    for t in out:
        assert len(w._on_edges(t, corners)) == 1
    n = np.cross(out[:, 1] - out[:, 0], out[:, 2] - out[:, 0])
    assert (n[:, 1] < 0).all()  # winding kept
    assert np.linalg.norm(n, axis=1).sum() / 2 == pytest.approx(72.0)


def test_a_low_face_does_not_set_the_storeys() -> None:
    """A 0.4 m step beside a 6 m house gave storeys of 0.4 m: stripes."""
    tri = np.concatenate([_box(10, 8, 6), _wall(10, 20, 14, 20, 0, 0.4)])
    fit = w.fitted_wall_spans(tri, 0.0, 3.0, 3.0)
    assert fit is not None and fit.storeys == 2 and fit.eaves_m == pytest.approx(6.0)
    # a low building all round keeps its one storey
    shed = w.fitted_wall_spans(_box(4, 3, 1.5), 0.0, 3.0, 3.0)
    assert shed is not None and shed.storeys == 1 and shed.eaves_m == pytest.approx(1.5)


def test_a_window_cut_by_the_top_of_its_wall_is_plain() -> None:
    """Level walls of 6 m and 7.5 m: on the taller one, the third row would be cut at
    half a storey. Only with ``gable_plain``."""
    tri = np.concatenate([_wall(0, 0, 12, 0, 0, 6), _wall(0, 9, 12, 9, 0, 7.5)])
    kw = {"window_head": 0.83, "window_sill": 0.27, "window_span": (0.2, 0.8)}
    off, _, none, _ = w.split_walls(tri, 0.0, 3.0, 3.0, **kw)
    assert np.array_equal(off, tri) and not none.any()
    cfg = {**w.DEFAULTS, "gable_plain": True}
    out, src, why, _ = w.split_walls(tri, 0.0, 3.0, 3.0, cfg=cfg, **kw)
    assert _plain_area(out, why, w.PLAIN_TOP) == pytest.approx(12 * 1.5)
    assert set(src[why > 0].tolist()) <= {2, 3} and out[why > 0][..., 2].min() == pytest.approx(6.0)
    # a top above the row's windows keeps them
    tall = _wall(0, 9, 12, 9, 0, 8.6)
    _, _, why, _ = w.split_walls(np.concatenate([tri[:2], tall]), 0.0, 3.0, 3.0, cfg=cfg, **kw)
    assert not why.any()


def test_a_window_nearly_whole_under_the_wall_top_is_fitted_into_it() -> None:
    """2.2 m of the third storey (3 m) is there: the window would lose its top, so the
    storey is drawn 2.2 m high, whole, and the storeys below are as they were."""
    tri = np.concatenate([_wall(0, 0, 12, 0, 0, 6), _wall(0, 9, 12, 9, 0, 8.2)])
    cfg = {**w.DEFAULTS, "gable_plain": True}
    kw = {"window_head": 0.83, "window_sill": 0.27, "window_span": (0.2, 0.8)}
    out, src, why, fitted = w.split_walls(tri, 0.0, 3.0, 3.0, cfg=cfg, **kw)
    top = why == w.FITTED_TOP
    assert _plain_area(out, why, w.FITTED_TOP) == pytest.approx(12 * 2.2)
    assert not (why == w.PLAIN_TOP).any() and set(src[top].tolist()) <= {2, 3}
    assert np.allclose(fitted[top], [6.0, 2.2]) and not fitted[~top].any()
    uv, _ = w.fitted_wall_uv(out, 0.0, 3.0, 3.0, blank=(0.5, -0.1), fitted=fitted, cfg=cfg)
    z, v = out[..., 2], -uv[..., 1]
    assert np.allclose(v[top], 2 + (z[top] - 6.0) / 2.2) and v[top].max() == pytest.approx(3.0)
    assert np.allclose(v[~top], z[~top] / 3.0)


def test_the_height_over_a_level_stops_at_a_gap() -> None:
    low, high = shapely.box(0, 0, 12, 8.2), shapely.box(0, 9, 12, 14)
    assert w._height_over(shapely.union_all([low, high]), 1, 3, 6.0) == pytest.approx(2.2)
    assert w._height_over(high, 1, 3, 6.0) == 0  # no wall at the level itself
    step = shapely.union_all([low, shapely.box(0, 0, 2, 12)])
    assert w._height_over(step, 1, 3, 6.0) == 0  # a step over the window


def test_party_lines() -> None:
    a = shapely.box(0, 0, 10, 8)
    b = shapely.box(10.2, 0, 20, 8)  # a terrace neighbour, 0.2 m away
    c = shapely.box(40, 0, 50, 8)  # detached
    lines = w.party_lines([a, b, c], 0.5)
    assert lines[0] is not None and lines[0].length == pytest.approx(8.0, abs=1.1)
    assert lines[2] is None


def test_floors_and_steep_faces_keep_metres() -> None:
    floor = np.array([[[0, 0, 0], [4, 0, 0], [4, 4, 0]]], dtype=float)
    uv, counts = w.fitted_wall_uv(floor, 0.0, 3.0, 3.0)
    assert counts["faces"] == 0
    assert np.allclose(uv[0, :, 1], 0.0)


def test_gables_continue_the_storey_scale() -> None:
    # Eaves at 6 m on the long wall (2 storeys of 3 m); the gable end rises to 9 m,
    # where the same scale gives 3 storeys at the ridge.
    gable = np.array([[[0, 0, 0], [0, 8, 0], [0, 4, 9]]], dtype=float)
    tri = np.concatenate([_wall(0, 0, 10, 0, 0, 6), gable])
    uv, _ = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0)
    assert uv[..., 1].min() == pytest.approx(-3.0)


@pytest.mark.parametrize(
    ("pattern", "window"), [("punched", 0.38), ("glazed", 0.55), ("cladding", 0.3), ("stands", 0.6)]
)
def test_blank_uv_is_plain_wall(pattern: str, window: float, tmp_path: object) -> None:
    """The blank coordinate samples the wall colour, not a window, rib or line."""
    import io

    img = np.asarray(
        Image.open(io.BytesIO(textures.facade(0, window=window, contrast=0.5, pattern=pattern)))
    ).astype(float)
    size = img.shape[0]
    u, v = w.blank_uv(pattern, window)
    row = int((-v % 1.0) * size)  # v_texture from the bottom
    px = img[size - 1 - row, int(u * size)].mean()
    assert px > 0.85 * 255, f"{pattern}: {px:.0f}"


def _uv_before_refactor(
    tri: np.ndarray,
    base: float,
    bay_m: float,
    storey_m: float,
    *,
    blank: tuple[float, float] | None = None,
    cfg: dict = w.DEFAULTS,
) -> tuple[np.ndarray, dict[str, int]]:
    """``fitted_wall_uv`` as it was before ``fitted_wall_spans`` was split out (0.200.0),
    kept to check that the refactor changed no texture coordinate."""
    k = len(tri)
    out = np.zeros((k, 3, 2))
    counts = {"faces": 0, "plain_narrow": 0}
    if not k:
        return out, counts
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    norm = np.linalg.norm(n, axis=1)
    nz = np.abs(n[:, 2]) / np.where(norm > 1e-12, norm, 1.0)
    t = np.column_stack([-n[:, 1], n[:, 0]])
    tl = np.linalg.norm(t, axis=1, keepdims=True)
    t = np.where(tl > 1e-9, t / np.where(tl > 1e-9, tl, 1.0), [1.0, 0.0])
    s = np.einsum("kvi,ki->kv", tri[:, :, :2], t)
    z = tri[:, :, 2]
    vertical = (nz <= float(cfg["vertical_max_nz"])) & (norm > 1e-12)
    # Fallback (non-vertical): metres, as before ADR 0078.
    out[..., 0] = s / bay_m
    out[..., 1] = -(z - base) / storey_m
    if not vertical.any():
        return out, counts
    idx = np.flatnonzero(vertical)
    label = w._faces(tri[idx], t[idx], float(cfg["face_angle_deg"]), float(cfg["face_offset_m"]))
    counts["faces"] = int(label.max()) + 1
    tops, lengths = [], []
    span: dict[int, tuple[float, float]] = {}
    for f in range(counts["faces"]):
        sel = idx[label == f]
        lo, hi = float(s[sel].min()), float(s[sel].max())
        span[f] = (lo, hi)
        lengths.append(hi - lo)
        tops.append(float(z[sel].max()))
    long_tops = [tp for tp, ln in zip(tops, lengths, strict=True) if ln >= bay_m] or tops
    eaves = max(min(long_tops) - base, 1e-6)
    storeys = max(1, round(eaves / storey_m))
    v_scale = storeys / eaves
    min_len = float(cfg["min_bay_share"]) * bay_m
    plain = np.zeros(k, dtype=bool)
    for f in range(counts["faces"]):
        sel = idx[label == f]
        lo, hi = span[f]
        length = hi - lo
        if length < min_len:
            plain[sel] = True
            counts["plain_narrow"] += len(sel)
            continue
        bays = max(1, round(length / bay_m))
        out[sel, :, 0] = (s[sel] - lo) / length * bays
        out[sel, :, 1] = -(z[sel] - base) * v_scale
    if blank is not None and plain.any():
        out[plain] = blank
    return out, counts


def _cases() -> list[tuple[str, np.ndarray, dict]]:
    rng = np.random.default_rng(7)
    out: list[tuple[str, np.ndarray, dict]] = [
        ("box", _box(10.3, 7.4, 6.4), {}),
        (
            "narrow",
            np.concatenate([_box(10.0, 1.2, 5.0), _wall(0, 0, 0.4, 0, 0, 5)]),
            {"blank": (0.25, -0.2)},
        ),
        ("floor only", np.array([[[0.0, 0, 0], [3, 0, 0], [0, 3, 0.2]]]), {}),
    ]
    for i in range(6):
        a = rng.uniform(0, np.pi)
        c, s = np.cos(a), np.sin(a)
        t = _box(*rng.uniform([6, 4, 3], [40, 25, 30]))
        top, far = t[..., 2].max(), t[..., 0].max()
        gable = np.array([[[0, 0, top], [far, 0, top], [far / 2, 0, top + 2.5]]])
        t = np.concatenate([t, gable, [[[0, 0, 0], [3, 0, 0], [0, 3, 0.2]]]])
        r = t.copy()
        r[..., 0] = c * t[..., 0] - s * t[..., 1] + 100.0 * i
        r[..., 1] = s * t[..., 0] + c * t[..., 1] - 50.0
        out.append((f"turned {i}", r, {"blank": (0.02, -0.12)} if i % 2 else {}))
    return out


@pytest.mark.parametrize(("name", "tri", "kw"), _cases(), ids=[c[0] for c in _cases()])
def test_spans_refactor_left_every_coordinate_as_it_was(name: str, tri, kw: dict) -> None:
    base = float(tri[..., 2].min())
    uv, counts = w.fitted_wall_uv(tri, base, 3.2, 2.9, **kw)
    uv0, counts0 = _uv_before_refactor(tri, base, 3.2, 2.9, **kw)
    assert np.array_equal(uv, uv0) and counts == counts0


def test_spans_describe_the_faces_the_uv_fits() -> None:
    tri = _box(10.3, 7.4, 6.4)
    fit = w.fitted_wall_spans(tri, 0.0, 3.0, 3.0)
    assert fit is not None and fit.storeys == 2 and fit.eaves_m == pytest.approx(6.4)
    assert [f.bays for f in fit.faces] == [3, 2, 3, 2]
    assert [round(f.length, 6) for f in fit.faces] == [10.3, 7.4, 10.3, 7.4]
    for f in fit.faces:  # a point of the face from its span, and an outward normal
        mid = (f.lo + f.hi) / 2
        x = mid * f.along[0] + f.offset * f.normal[0]
        y = mid * f.along[1] + f.offset * f.normal[1]
        pts = tri[f.triangles][..., :2].reshape(-1, 2)
        assert np.abs((pts - [x, y]) @ np.array(f.normal)).max() < 1e-9
        out = np.array([x, y]) + 0.5 * np.array(f.normal)
        assert not (0 < out[0] < 10.3 and 0 < out[1] < 7.4)
        assert f.top == pytest.approx(6.4)
    # a face too short for a window has no bay; no vertical triangle, no fit
    narrow = w.fitted_wall_spans(_wall(0, 0, 0.4, 0, 0, 5), 0.0, 3.0, 3.0)
    assert narrow is not None and [f.bays for f in narrow.faces] == [0]
    assert w.fitted_wall_spans(np.array([[[0.0, 0, 0], [3, 0, 0], [0, 3, 0.2]]]), 0, 3, 3) is None
    assert w.fitted_wall_spans(np.zeros((0, 3, 3)), 0, 3, 3) is None


# ------------------------------------------------------------------ gable ends (ADR 0146)

GABLE_ON = {**w.DEFAULTS, "gable_plain": True}


def _gable_house(length: float = 10.0, depth: float = 8.0, eaves: float = 6.0, ridge: float = 10.0):
    """A box with a gable on each end wall (x = 0 and x = length). Each gable end is a
    pentagon cut in a fan from its ridge point, so its triangles cross the eaves."""

    def end(x: float, flip: bool) -> np.ndarray:
        ring = [(0.0, 0.0), (depth, 0.0), (depth, eaves), (depth / 2, ridge), (0.0, eaves)]
        pts = np.array([[x, y, z] for y, z in ring])
        tris = np.stack([pts[[3, i, (i + 1) % 5]] for i in (4, 0, 1)])
        return tris[:, ::-1] if flip else tris

    return np.concatenate(
        [
            _wall(0, 0, length, 0, 0, eaves),
            end(length, False),
            _wall(length, depth, 0, depth, 0, eaves),
            end(0.0, True),
        ]
    )


def test_gable_ends_are_cut_at_their_eaves_and_plain_above() -> None:
    tri = _gable_house()
    cut, src, gable = _split_gables(tri, 0.0, 3.0, 3.0, cfg=GABLE_ON)
    # the two side walls are untouched; each gable end's three triangles are cut
    assert (src[:2] == [0, 1]).all() and not gable[src < 2].any()
    assert len(cut) > len(tri) and gable.any()
    # every piece is wholly below or wholly above the eaves, and marked by which
    z = cut[..., 2]
    assert ((z.max(axis=1) <= 6.0 + 1e-9) | (z.min(axis=1) >= 6.0 - 1e-9)).all()
    assert (gable == (z.min(axis=1) >= 6.0 - 1e-9) & (z.max(axis=1) > 6.0 + 1e-9)).all()

    # nothing is lost or turned: the same area, facing the same way
    def area_normal(t: np.ndarray) -> np.ndarray:
        return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]) / 2

    for i in range(len(tri)):
        assert area_normal(cut[src == i]).sum(axis=0) == pytest.approx(
            area_normal(tri[i : i + 1])[0]
        )
    # the texture: plain above the eaves, two whole storeys below
    blank = (0.5, -0.25)
    uv, _ = w.fitted_wall_uv(cut, 0.0, 3.0, 3.0, blank=blank, plain=gable, cfg=GABLE_ON)
    assert (uv[gable] == blank).all()
    assert uv[~gable][..., 1].min() == pytest.approx(-2.0)


def test_without_the_option_nothing_changes() -> None:
    tri = _gable_house()
    cut, src, gable = _split_gables(_box(10.0, 8.0, 6.0), 0.0, 3.0, 3.0, cfg=GABLE_ON)
    assert len(cut) == 8 and (src == np.arange(8)).all() and not gable.any()  # no gable
    before, _ = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0)
    again, _ = w.fitted_wall_uv(tri, 0.0, 3.0, 3.0, plain=None)
    assert (before == again).all()
    assert w.DEFAULTS["gable_plain"] is False


def test_a_tall_part_beside_a_low_wing_keeps_its_storeys() -> None:
    """One wall plane with a 12 m part beside a 6 m wing: the step is vertical, so it
    is no gable, and the tall part's upper storeys keep their windows."""
    front = np.concatenate([_wall(0, 0, 6, 0, 0, 12.0), _wall(6, 0, 14, 0, 0, 6.0)])
    cut, src, gable = _split_gables(front, 0.0, 3.0, 3.0, cfg=GABLE_ON)
    # five bays of 2.8 m: only the window across the step, on the third bay, goes
    up = cut[gable]
    assert up[..., 0].min() == pytest.approx(5.6) and up[..., 0].max() == pytest.approx(6.0)
    assert up[..., 2].min() == pytest.approx(6.0) and set(src[gable].tolist()) <= {0, 1}
    # and a gable on the wing alone leaves the tall part whole
    wing_gable = np.array([[[6.0, 0, 6.0], [14.0, 0, 6.0], [10.0, 0, 9.0]]])
    both = np.concatenate([front, wing_gable])
    # (the gable's edge at 6 m is in the wall beside a window: 14 m is five 2.8 m bays)
    cut, src, gable = _split_gables(both, 0.0, 3.0, 3.0, window_span=(0.25, 0.75), cfg=GABLE_ON)
    assert gable[src == 4].all() and not gable[src < 4].any()
    tall = cut[src < 2]
    assert tall[..., 2].max() == 12.0 and len(tall) == 2


def test_a_sloping_base_and_a_shallow_top_are_not_gables() -> None:
    # ground that falls 2 m along the wall, under a level top
    wall = np.array(
        [
            [[0.0, 0, 0.0], [10.0, 0, -2.0], [10.0, 0, 6.0]],
            [[0.0, 0, 0.0], [10.0, 0, 6.0], [0.0, 0, 6.0]],
        ]
    )
    assert not _split_gables(wall, -2.0, 3.0, 3.0, cfg=GABLE_ON)[2].any()
    # a top that rises 0.3 m over 10 m (a measured roof's noise)
    wall = np.array(
        [
            [[0.0, 0, 0.0], [10.0, 0, 0.0], [10.0, 0, 6.3]],
            [[0.0, 0, 0.0], [10.0, 0, 6.3], [0.0, 0, 6.0]],
        ]
    )
    assert not _split_gables(wall, 0.0, 3.0, 3.0, cfg=GABLE_ON)[2].any()


def test_split_gables_is_deterministic() -> None:
    tri = _gable_house()
    a = _split_gables(tri, 0.0, 3.0, 3.0, cfg=GABLE_ON)
    b = _split_gables(tri.copy(), 0.0, 3.0, 3.0, cfg=GABLE_ON)
    assert all((x == y).all() for x, y in zip(a, b, strict=True))


def _gable_end(eaves: float, top: float = 10.0, width: float = 8.0) -> np.ndarray:
    ring = [(0.0, 0.0), (width, 0.0), (width, eaves), (width / 2, top), (0.0, eaves)]
    pts = np.array([[20.0, y, z] for y, z in ring])
    return np.stack([pts[[3, i, (i + 1) % 5]] for i in (4, 0, 1)])


def test_no_window_row_reaches_above_the_eaves_of_a_gable() -> None:
    """The owner's direction (hub #65, 28 December 2026): all windows above the eaves go.
    A gable end whose own eaves are lower than the building's (6 m, two 3 m storeys):
    the cut goes on the storey line below the eaves, so the row whose windows would
    reach above the eaves is plain; only where the eaves are above that row's windows
    (0.83 of the storey) does the row stay."""
    side = _wall(0, 0, 20, 0, 0, 6.0)  # sets the building's eaves and its two storeys
    for eaves, line, top in (
        (5.0, 3.0, 9.0), (3.4, 3.0, 6.5), (6.0, 6.0, 9.0), (5.4, 3.0, 9.0), (5.6, 6.0, 9.0),
        (2.0, 0.0, 3.9),
    ):  # fmt: skip
        cut, _, gable = _split_gables(
            np.concatenate([side, _gable_end(eaves, top=top)]), 0.0, 3.0, 3.0, cfg=GABLE_ON
        )
        z = cut[gable][..., 2]
        assert z.min() == pytest.approx(line), eaves
    # the head is the texture's: a taller window makes the row plain sooner
    cut, _, gable = _split_gables(
        np.concatenate([side, _gable_end(5.6, top=9.0)]), 0.0, 3.0, 3.0,
        window_head=0.95, cfg=GABLE_ON,
    )  # fmt: skip
    assert cut[gable][..., 2].min() == pytest.approx(3.0)
    assert w.window_head("punched", 0.4) == pytest.approx(0.83)
    assert w.window_head("punched", 0.4, 0.7) == pytest.approx(0.95)
    assert w.window_head("glazed", 0.6) == pytest.approx(0.85)
    assert w.window_head("cladding", 0.0) == 0.0 and w.window_head("stands", 0.5) == 0.0


def test_a_steep_gable_that_is_most_of_the_height_keeps_its_windows() -> None:
    """The owner's exception: where the roof pitch makes the gable the majority of the
    building's height, its storeys are real and keep their windows."""
    side = _wall(0, 0, 20, 0, 0, 3.0)
    # eaves at 3 m of 10 m, 60 degrees: mostly roof and steep, so left as it was
    walls = np.concatenate([side, _gable_end(3.0, top=10.0)])
    # (a texture without windows: nothing to keep whole, so nothing is touched)
    cut, src, gable = _split_gables(walls, 0.0, 3.0, 3.0, window_head=0.0, cfg=GABLE_ON)
    assert not gable.any() and len(cut) == len(walls) and (src == np.arange(len(walls))).all()
    # the same share at a low pitch (a wide shed): plain above the eaves
    low = np.concatenate([side, _gable_end(3.0, top=10.0, width=40.0)])  # 19 degrees
    assert _split_gables(low, 0.0, 3.0, 3.0, cfg=GABLE_ON)[2].any()
    # steep, but less than half the height: plain above the eaves
    tall = np.concatenate([_wall(0, 0, 20, 0, 0, 6.0), _gable_end(6.0, top=10.0)])
    assert _split_gables(tall, 0.0, 3.0, 3.0, cfg=GABLE_ON)[2].any()
    # both are settings
    cfg = {**GABLE_ON, "gable_keep_min_pitch_deg": 10.0}
    assert not _split_gables(low, 0.0, 3.0, 3.0, window_head=0.0, cfg=cfg)[2].any()
    cfg = {**GABLE_ON, "gable_keep_roof_share": 0.9}
    assert _split_gables(walls, 0.0, 3.0, 3.0, cfg=cfg)[2].any()


def _beside(y0: float, y1: float, top: float = 6.0) -> np.ndarray:
    """A flat-topped stretch of the plane x = 20, beside the gable end."""
    q = np.array([[20.0, y, z] for y, z in ((y0, 0.0), (y1, 0.0), (y1, top), (y0, top))])
    return np.stack([q[[0, 1, 2]], q[[0, 2, 3]]])


def test_only_triangles_in_the_gables_plain_area_are_cut() -> None:
    """A face with a gable over part of it, ending on a bay line: the triangles beside
    the gable are left whole, so the cut adds no triangles there."""
    # 18 m in one plane (six 3 m bays), a gable over its first 9 m
    walls = np.concatenate(
        [_wall(0, 0, 20, 0, 0, 6.0), _gable_end(5.0, top=9.0, width=9.0), _beside(9.0, 18.0)]
    )
    _, src, gable = _split_gables(walls, 0.0, 3.0, 3.0, cfg=GABLE_ON)
    n = len(walls)
    # not cut for the gable: at most an edge split at the corner the cut leaves on it
    assert (np.bincount(src, minlength=n)[[n - 2, n - 1]] <= 2).all()
    assert not gable[np.isin(src, [n - 2, n - 1])].any()
    assert not gable[np.isin(src, [n - 2, n - 1])].any()
    assert gable.any()


def test_no_window_is_cut_at_the_side_of_a_gable() -> None:
    """The review agent's finding on #275: where a gable covers part of a wall, the
    plain area ended at the gable's edge, through a window. It ends upright, at the
    edge where that is in the wall between two windows, else on the next bay line."""
    # 16 m in one plane: five 3.2 m bays, lines at 3.2, 6.4, 9.6, 12.8; a gable over
    # the first 8 m, so its edge is in the middle of the third bay
    walls = np.concatenate(
        [_wall(0, 0, 20, 0, 0, 6.0), _gable_end(5.0, top=9.0), _beside(8.0, 16.0)]
    )
    n = len(walls)

    def plain(**kw) -> np.ndarray:
        cut, src, gable = _split_gables(walls, 0.0, 3.0, 3.0, cfg=GABLE_ON, **kw)
        # the whole wall is still there, piece by piece
        area = np.linalg.norm(np.cross(cut[:, 1] - cut[:, 0], cut[:, 2] - cut[:, 0]), axis=1)
        whole = np.linalg.norm(
            np.cross(walls[:, 1] - walls[:, 0], walls[:, 2] - walls[:, 0]), axis=1
        )
        assert np.bincount(src, weights=area, minlength=n) == pytest.approx(whole)
        return cut[gable]

    # a window in the middle 40% of the bay: the edge would cut it, so out to 9.6 m
    p = plain(window_span=(0.3, 0.7))
    assert p[..., 1].max() == pytest.approx(9.6) and p[..., 2].min() == pytest.approx(3.0)
    beside = p[p[..., 1].min(axis=1) >= 8.0 - 1e-9]
    assert len(beside) and beside[..., 2].max() == pytest.approx(6.0)
    # glazing from side to side: always a bay line
    assert plain()[..., 1].max() == pytest.approx(9.6)
    # a narrow window that the edge misses: the plain area ends at the gable's edge
    walls = np.concatenate(
        [_wall(0, 0, 20, 0, 0, 6.0), _gable_end(5.0, top=9.0, width=7.0), _beside(7.0, 16.0)]
    )
    p = plain(window_span=(0.3, 0.7))  # 7 m is 0.19 of the way into the third bay
    assert p[..., 1].max() == pytest.approx(7.0)
    assert w.window_span("punched", 0.4) == pytest.approx((0.24, 0.76))
    assert w.window_span("glazed", 0.6) == (0.0, 1.0)


def test_triangles_that_would_show_no_window_are_left_whole() -> None:
    """The review agent's count on #275: most of the triangles the cut added changed no
    window. A triangle whose part in the plain area holds no window stays whole."""
    side = _wall(0, 0, 20, 0, 0, 6.0)
    # a 12 m gable end (four 3 m bays, eaves 5 m), drawn as its outline's fan from the
    # apex, and a narrow strip of the same plane in the wall between two windows
    # (2.8 m to 3.2 m: the windows are the middle 40% of each bay)
    strip = np.array([[20.0, y, z] for y, z in ((2.8, 0.0), (3.2, 0.0), (3.2, 4.0), (2.8, 4.0))])
    strip = np.stack([strip[[0, 1, 2]], strip[[0, 2, 3]]])
    end = _gable_end(5.0, top=8.0, width=12.0)
    kw = {"window_span": (0.3, 0.7), "window_sill": 0.27, "window_head": 0.83, "cfg": GABLE_ON}
    walls = np.concatenate([side, end, strip])
    n = len(walls)
    _, src, gable = _split_gables(walls, 0.0, 3.0, 3.0, **kw)
    # the strip reaches above the cut at 3 m, but no window is there: whole, textured
    assert (np.bincount(src, minlength=n)[[n - 2, n - 1]] == 1).all()
    assert not gable[np.isin(src, [n - 2, n - 1])].any()
    assert gable.any()  # the gable end itself is cut and plain
    # without the windows' extents every triangle that reaches the plain area is cut
    _, src2, _ = _split_gables(walls, 0.0, 3.0, 3.0, cfg=GABLE_ON)
    assert len(src2) > len(src)


def test_a_triangle_wholly_in_the_plain_area_is_plain_uncut_and_hairlines_are_cut() -> None:
    side = _wall(0, 0, 20, 0, 0, 6.0)
    # a gable end drawn as a rectangle to its eaves (on the storey line at 6 m) and one
    # triangle above: that triangle is wholly above the cut, so one piece, plain
    top = np.array([[[20.0, 0.0, 6.0], [20.0, 8.0, 6.0], [20.0, 4.0, 9.0]]])
    walls = np.concatenate([side, _beside(0.0, 8.0), top])
    cut, src, gable = _split_gables(walls, 0.0, 3.0, 3.0, window_span=(0.3, 0.7), cfg=GABLE_ON)
    apex = len(walls) - 1
    assert len(cut) == len(walls)  # nothing is cut
    assert gable[src == apex].all() and gable.sum() == 1
    # a hairline along the roof edge (measured walls have them) that runs from below
    # the cut to above it holds next to no window, and is cut all the same
    hair = np.array([[[20.0, 0.0, 2.0], [20.0, 4.0, 8.99], [20.0, 4.0, 9.0]]])
    assert w._thin(hair[0][:, 1], hair[0][:, 2])
    end5 = _gable_end(5.0, top=9.0)
    walls = np.concatenate([side, end5, hair])
    kw = {"window_span": (0.3, 0.7), "window_sill": 0.27, "window_head": 0.83, "cfg": GABLE_ON}
    cut, src, gable = _split_gables(walls, 0.0, 3.0, 3.0, **kw)
    h = len(walls) - 1
    assert gable[src == h].any() and not gable[src == h].all()
    assert cut[(src == h) & gable][..., 2].min() == pytest.approx(3.0)


def test_cut_triangle_keeps_winding_and_area() -> None:
    tri = np.array([[0.0, 0.0, 0.0], [4.0, 0.0, 0.0], [0.0, 0.0, 4.0]])
    lo, hi = w.cut_triangle(tri, tri[:, 0], 1.0)  # an upright cut at x = 1
    assert len(lo) == 2 and len(hi) == 1

    def normal(t: np.ndarray) -> np.ndarray:
        return np.cross(t[1] - t[0], t[2] - t[0])

    assert all(normal(t)[1] < 0 for t in lo + hi) and normal(tri)[1] < 0
    assert sum(abs(normal(t)[1]) for t in lo + hi) == pytest.approx(abs(normal(tri)[1]))
    assert max(t[:, 0].max() for t in lo) == pytest.approx(1.0)
    # wholly on one side: back whole
    lo, hi = w.cut_triangle(tri, tri[:, 0], 9.0)
    assert len(lo) == 1 and not hi


def test_the_near_tile_writer_cuts_gables_and_reports_them(
    tmp_path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The textured tile writer with ``gable_plain`` on: the tile is written with the cut
    walls (positions, normals and texture coordinates agree in number), and the QA
    names the building. Off, the QA list stays empty."""
    from three_dgeo_tiles.buildings import stage
    from three_dgeo_tiles.buildings.cityjson import ROOF, WALL, TriMesh
    from three_dgeo_tiles.surfaces import MaterialSpec

    monkeypatch.setattr(stage, "nztm_to_enu", lambda xyz, anchor, t=None: np.asarray(xyz, float))
    walls = _gable_house()
    roof = np.array(
        [
            [[0.0, 0, 6.0], [10.0, 0, 6.0], [10.0, 4, 10.0]],
            [[0.0, 0, 6.0], [10.0, 4, 10.0], [0.0, 4, 10.0]],
            [[10.0, 8, 6.0], [0.0, 8, 6.0], [0.0, 4, 10.0]],
            [[10.0, 8, 6.0], [0.0, 4, 10.0], [10.0, 4, 10.0]],
        ]
    )
    tri = np.concatenate([walls, roof])
    mesh = TriMesh(
        tri.reshape(-1, 3),
        np.arange(3 * len(tri)).reshape(-1, 3),
        np.array([WALL] * len(walls) + [ROOF] * len(roof)),
    )
    row = {"feature_id": "b1", "geometry": shapely.box(0, 0, 10, 8)}
    ft = {"seed": 0, "bay_m": 3.0, "storey_m": 3.0, "window": 0.38, "contrast": 0.5}
    wall, groups = stage.wall_textures(ft, 0.9)
    plain_roof = MaterialSpec("buildings-roofs", roughness=0.8)

    def write(on: bool) -> list[dict]:
        qa: list[dict] = []
        tx = stage.Texturing(
            wall.material, plain_roof, 3.0, 3.0, groups, {}, wall.blank,
            {**w.DEFAULTS, "gable_plain": on}, gables=qa,
        )  # fmt: skip
        out = tmp_path / f"t{int(on)}.glb"
        stage._textured_tile_glb(out, [(row, mesh, (120, 120, 120, 255))], None, None, tx)  # type: ignore[arg-type]
        assert out.stat().st_size > 0
        return qa

    assert write(False) == []
    (entry,) = write(True)
    assert entry["feature_id"] == "b1" and entry["triangles_added"] > 0
    # two gable ends, each 8 m wide and 4 m high
    assert entry["plain_m2"] == pytest.approx(32.0)


def test_a_kept_gable_loses_the_windows_its_roof_would_cut() -> None:
    """The review agent's finding on #275: on a steep gable that keeps its rows, the
    roof line cut most windows into triangles. A window stays only if the whole of it
    is under the roof; the others are plain, a bay wide and a storey high."""
    side = _wall(0, 0, 20, 0, 0, 3.0)
    # 8 m wide (three bays of 2.67 m), eaves at 3 m, peak at 10 m: z = 3 + 1.75 y
    walls = np.concatenate([side, _gable_end(3.0, top=10.0)])
    span, sill, head = (0.3, 0.7), 0.27, 0.83
    cut, _, plain = _split_gables(
        walls, 0.0, 3.0, 3.0, window_head=head, window_span=span, window_sill=sill, cfg=GABLE_ON
    )
    end = np.isclose(cut[..., 0], 20.0).all(axis=1)
    assert plain.any() and not plain[~end].any()
    bay = 8.0 / 3
    y, z = cut[plain][..., 1].mean(axis=1), cut[plain][..., 2].mean(axis=1)
    middle = (y > bay) & (y < 2 * bay)
    # the outer bays are plain above the eaves; the middle bay only above 9 m, where the
    # peak would cut the top row's window
    assert (cut[plain][..., 2].min(axis=1) >= 3.0 - 1e-9).all()
    assert (z[middle] > 9.0).all() and (~middle).any() and middle.any()

    def kind_at(py: float, pz: float) -> bool:
        for t, p in zip(cut[end], plain[end], strict=True):
            a, b, c = t[:, 1:]
            d = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            u = ((py - a[0]) * (c[1] - a[1]) - (pz - a[1]) * (c[0] - a[0])) / d
            v = ((b[0] - a[0]) * (pz - a[1]) - (b[1] - a[1]) * (py - a[0])) / d
            if u >= -1e-9 and v >= -1e-9 and u + v <= 1 + 1e-9:
                return bool(p)
        raise AssertionError((py, pz))

    # the middle bay's windows in rows 2 and 3 are whole under the roof: kept
    assert not kind_at(4.0, 4.5) and not kind_at(4.0, 7.5)
    # the ground storey, below the eaves, is untouched in every bay
    assert not kind_at(1.3, 1.5) and not kind_at(6.7, 1.5)
    # an outer bay's window in row 2 would be cut by the roof: plain
    assert kind_at(1.9, 3.5) and kind_at(6.1, 3.5)

    # the area is unchanged
    def area(t: np.ndarray) -> float:
        return float(np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1).sum())

    assert area(cut) == pytest.approx(area(walls))


def _open_junctions(tris: np.ndarray) -> int:
    """Corners that lie strictly inside another triangle's edge (T-junctions)."""
    pts = np.unique(tris.reshape(-1, 3).round(6), axis=0)
    n = 0
    for t in tris:
        for e in range(3):
            a, b = t[e], t[(e + 1) % 3]
            ab = b - a
            length = np.linalg.norm(ab)
            u = (pts - a) @ ab / length**2
            off = np.linalg.norm(pts - a - np.outer(u, ab), axis=1)
            n += int(((off < 1e-6) & (u > 1e-4 / length) & (u < 1 - 1e-4 / length)).sum())
    return n


def test_cut_gables_leave_no_corner_inside_a_neighbours_edge() -> None:
    """The review agent's finding on #275: a cut triangle beside an uncut one left a
    corner on the uncut edge; written to a tile the two sides round differently and
    the wall shows hairline cracks. Every such edge is split at the corner."""
    side = _wall(0, 0, 20, 0, 0, 6.0)
    span, sill, head = (0.3, 0.7), 0.27, 0.83
    cases = [
        np.concatenate([side, _gable_end(5.0, top=9.0)]),  # plain above the eaves
        np.concatenate(
            [_wall(0, 0, 20, 0, 0, 3.0), _gable_end(3.0, top=10.0)]
        ),  # kept, attic cells
        np.concatenate(
            [side, _gable_end(5.0, top=9.0), _beside(8.0, 14.0)]
        ),  # a gable on part of a wall
    ]
    for walls in cases:
        before = _open_junctions(walls)  # (the wall beside the gable meets it mid-edge)
        cut, src, plain = _split_gables(
            walls, 0.0, 3.0, 3.0, window_head=head, window_span=span, window_sill=sill, cfg=GABLE_ON
        )
        assert len(cut) > len(walls) and plain.any()
        assert _open_junctions(cut) <= before

        # nothing lost or turned over
        def area(t: np.ndarray) -> np.ndarray:
            return np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])

        assert np.linalg.norm(area(cut), axis=1).sum() == pytest.approx(
            np.linalg.norm(area(walls), axis=1).sum()
        )
        n0 = area(walls)[src]
        assert (np.einsum("ij,ij->i", area(cut), n0) > 0).all()
