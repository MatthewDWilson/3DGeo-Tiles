# SPDX-License-Identifier: AGPL-3.0-or-later
"""Trees over a roof, in a survey without tree classes (ADR 0016, amendment)."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pdal
import pytest
import shapely
import yaml

from three_dgeo_tiles.buildings import solid, stage
from three_dgeo_tiles.buildings.cityjson import Feature
from three_dgeo_tiles.prepare.lidar import survey_has_classes

X, Y = 1_570_000.0, 5_180_000.0
CFG: dict[str, Any] = yaml.safe_load(
    (Path(__file__).parents[4] / "config" / "pipeline.yml").read_text(encoding="utf-8")
)["buildings"]["solid_roofs"]
UNDER: dict[str, Any] = yaml.safe_load(
    (Path(__file__).parents[4] / "config" / "pipeline.yml").read_text(encoding="utf-8")
)["buildings"]["under_trees"]


def _roof(x: float, y: float, size: float, pitch: float = 0.0, density: float = 6.0) -> Any:
    """A gable roof, eaves 5 m up, with 2 cm of noise."""
    rng = np.random.default_rng(int(x + 10 * y + size))
    n = int(size * size * density)
    px, py = rng.uniform(0, size, n), rng.uniform(0, size, n)
    z = 5.0 + pitch * (size / 2 - np.abs(px - size / 2)) + rng.normal(0, 0.02, n)
    return np.column_stack([X + x + px, Y + y + py, z])


def _tree(x: float, y: float, size: float, low: float, high: float, n: int = 900) -> Any:
    rng = np.random.default_rng(int(7 * x + y + n))
    xy = rng.uniform(0, size, (n, 2))
    return np.column_stack([X + x + xy[:, 0], Y + y + xy[:, 1], rng.uniform(low, high, n)])


def _tree_echoes(n: int) -> Any:
    """Three in ten leaves are a pulse's only echo."""
    return np.arange(n) % 10 < 3


@pytest.mark.parametrize("pitch", [0.0, 0.5, 1.0])
def test_a_roof_is_kept_and_the_tree_over_it_is_not(pitch: float) -> None:
    roof, tree = _roof(0, 0, 10, pitch), _tree(2, 2, 7, 12, 22)
    xyz = np.concatenate([roof, tree])
    one = np.concatenate([np.ones(len(roof), dtype=bool), _tree_echoes(len(tree))])
    keep = solid.solid_points(xyz, one, CFG)
    # A steep roof with 6 points per m2 loses a few beside the ridge, not its height.
    assert keep[: len(roof)].mean() > (0.97 if pitch < 1 else 0.9)
    assert xyz[keep, 2].max() == pytest.approx(roof[:, 2].max(), abs=0.4)
    assert keep[len(roof) :].mean() < 0.02


def test_points_with_several_echoes_on_the_roof_are_kept() -> None:
    """An edge or a cable splits the pulse: such points don't start a surface, but
    belong to the one they lie on."""
    roof = _roof(0, 0, 10)
    one = np.arange(len(roof)) % 5 != 0
    assert solid.solid_points(roof, one, CFG).mean() > 0.97


def test_a_small_flat_patch_is_no_roof() -> None:
    patch = _roof(0, 0, 1.4, density=20)
    assert len(patch) >= CFG["neighbours"]
    assert not solid.solid_points(patch, np.ones(len(patch), dtype=bool), CFG).any()


def test_few_points_and_none() -> None:
    assert solid.solid_points(np.zeros((0, 3)), np.zeros(0, dtype=bool), CFG).shape == (0,)
    few = _roof(0, 0, 1, density=5)
    assert not solid.solid_points(few, np.ones(len(few), dtype=bool), CFG).any()


def test_the_result_does_not_depend_on_the_chunks(monkeypatch: pytest.MonkeyPatch) -> None:
    roof, tree = _roof(0, 0, 10, 0.5), _tree(2, 2, 7, 12, 22)
    xyz = np.concatenate([roof, tree])
    one = np.concatenate([np.ones(len(roof), dtype=bool), _tree_echoes(len(tree))])
    whole = solid.solid_points(xyz, one, CFG)
    monkeypatch.setattr(solid, "CHUNK", 137)
    assert np.array_equal(whole, solid.solid_points(xyz, one, CFG))


def test_plane_fit() -> None:
    rng = np.random.default_rng(1)
    xy = rng.uniform(0, 3, (16, 2))
    tilted = np.column_stack([xy, 2 + 0.3 * xy[:, 0] - 0.4 * xy[:, 1]])
    line = np.column_stack([np.arange(16.0), 2 * np.arange(16.0), rng.uniform(0, 1, 16)])
    rms, slope = solid.plane_fit(np.stack([tilted, line]))
    assert rms[0] == pytest.approx(0, abs=1e-6)
    assert slope[0] == pytest.approx(0.5)
    assert np.isinf(rms[1])


def _write(path: Path, parts: list[tuple[Any, int, Any]]) -> str:
    """``parts``: points, class, and whether each is its pulse's only echo."""
    n = sum(len(p) for p, _, _ in parts)
    a = np.zeros(n, dtype=[("X", "<f8"), ("Y", "<f8"), ("Z", "<f8"),
                           ("Classification", "u1"), ("ReturnNumber", "u1"),
                           ("NumberOfReturns", "u1")])  # fmt: skip
    xyz = np.concatenate([p for p, _, _ in parts])
    for i, axis in enumerate("XYZ"):
        a[axis] = xyz[:, i]
    a["Classification"] = np.concatenate([np.full(len(p), c) for p, c, _ in parts])
    a["ReturnNumber"] = 1
    a["NumberOfReturns"] = np.concatenate(
        [np.where(np.broadcast_to(one, len(p)), 1, 3) for p, _, one in parts]
    )
    writer: dict[str, Any] = {"type": "writers.las", "filename": str(path), "minor_version": 4}
    for axis in "xyz":
        writer[f"scale_{axis}"], writer[f"offset_{axis}"] = 0.001, "auto"
    pdal.Pipeline(json.dumps([writer]), arrays=[a]).execute()
    return str(path)


def _outline(x: float, y: float, size: float) -> Any:
    return shapely.box(X + x, Y + y, X + x + size, Y + y + size)


@pytest.fixture
def cleaned(tmp_path: Path) -> tuple[solid.Cleaned, Any]:
    """Five outlines: a house, one under a tree, trees over bare ground, a roof wholly
    hidden by trees, and a small shed with a rough roof."""
    polys = {
        "house": _outline(0, 0, 10),
        "under_tree": _outline(30, 0, 10),
        "only_trees": _outline(60, 0, 10),
        "hidden": _outline(90, 0, 10),
        "shed": _outline(120, 0, 3),
    }
    ground = _tree(60, 0, 10, 0.0, 0.05, n=800)
    parts: list[tuple[Any, int, Any]] = [(_roof(0, 0, 10, 0.5), 6, True)]
    parts.append((_roof(30, 0, 10, 0.5), 6, True))
    for x in (32, 60, 90):
        t = _tree(x, 1, 7, 12, 22)
        parts.append((t, 6, _tree_echoes(len(t))))
    shed = _tree(120, 0, 3, 2.1, 2.9, n=40)
    parts += [(shed, 6, np.arange(40) % 4 != 0), (ground, 2, True)]
    laz = _write(tmp_path / "in.laz", parts)
    out = solid.clean([laz], polys, CFG, tmp_path / "b" / "solid.laz")
    pipe = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(out.path)}]))
    pipe.execute()
    return out, pipe.arrays[0]


def test_clean(cleaned: tuple[solid.Cleaned, Any]) -> None:
    out, points = cleaned
    assert out.no_roof == {"only_trees": True, "hidden": False}
    # A rough shed without a smooth surface keeps its points: few have several echoes.
    assert "shed" not in out.left_out
    assert out.left_out["under_tree"] > 800

    def top(x: float, size: float) -> float:
        on = (points["Classification"] == 6) & (points["X"] > X + x) & (points["X"] < X + x + size)
        return float(points["Z"][on].max()) if on.any() else 0.0

    assert top(0, 10) == pytest.approx(7.5, abs=0.15)
    assert top(30, 10) == pytest.approx(7.5, abs=0.15)
    assert top(60, 10) == 0.0
    assert top(120, 3) > 2.5
    # The ground stays, apart from that under the tree, which stands on 7 x 7 m.
    g = points[points["Classification"] == 2]
    under = (g["X"] > X + 60) & (g["X"] < X + 67) & (g["Y"] > Y + 1) & (g["Y"] < Y + 8)
    assert len(g) > 300 and not under.any()


def test_the_ground_under_leaves_left_out_goes_too(tmp_path: Path) -> None:
    """Roofer cuts an outline where there is ground and no building point, so a tree over a
    corner would take the corner off the building."""
    roof = _roof(0, 0, 10)
    roof = roof[(roof[:, 0] < X + 6) | (roof[:, 1] < Y + 6)]  # the tree hides this corner
    tree = _tree(6, 6, 4, 9.0, 15.0)
    xs, ys = np.meshgrid(np.arange(X - 5, X + 15, 0.5) + 0.25, np.arange(Y - 5, Y + 15, 0.5) + 0.25)
    ground = np.column_stack([xs.ravel(), ys.ravel(), np.zeros(xs.size)])
    hidden = (ground[:, 0] > X + 6) & (ground[:, 1] > Y + 6)
    hidden &= (ground[:, 0] < X + 10) & (ground[:, 1] < Y + 10)
    outside = (ground[:, 0] < X) | (ground[:, 0] > X + 10) | (ground[:, 1] < Y)
    outside |= ground[:, 1] > Y + 10
    yard = (ground[:, 0] < X + 2) & (ground[:, 1] < Y + 2) & ~outside  # no tree over it
    seen = ground[hidden | outside | yard]
    echoes = _tree_echoes(len(tree))
    laz = _write(
        tmp_path / "in.laz",
        [(roof, 6, True), (tree, 6, echoes), (seen, 2, True)],
    )
    out = solid.clean([laz], {"house": _outline(0, 0, 10)}, CFG, tmp_path / "out.laz")
    assert out.left_out["house"] > 800
    pipe = pdal.Pipeline(json.dumps([str(out.path)]))
    pipe.execute()
    a = pipe.arrays[0]
    g = a[a["Classification"] == 2]
    corner = (g["X"] > X + 6) & (g["Y"] > Y + 6) & (g["X"] < X + 10) & (g["Y"] < Y + 10)
    assert corner.sum() <= 0.1 * hidden.sum()
    assert len(g) - corner.sum() == outside.sum() + yard.sum()
    assert out.ground_out == ["house"]

    solid.ground_back(out.path, tmp_path / "back.laz")
    pipe = pdal.Pipeline(json.dumps([str(tmp_path / "back.laz")]))
    pipe.execute()
    assert (pipe.arrays[0]["Classification"] == 2).sum() == len(seen)


def _model(*corners: float) -> Any:
    """Flat 5 x 10 m of roof at 6 m, and 5 x 10 m beside it from one height to another."""
    low, high = corners
    v = np.array(
        [[0, 0, 6], [5, 0, 6], [5, 10, 6], [0, 10, 6], [5, 0, low], [10, 0, high], [10, 10, high],
         [5, 10, low], [0, 0, 0]], dtype=float,
    )  # fmt: skip
    roof = [("RoofSurface", [np.array([0, 1, 2, 3])]), ("RoofSurface", [np.array([4, 5, 6, 7])])]
    wall = [("WallSurface", [np.array([0, 1, 8])])]
    ok = {"rf_success": True, "rf_extrusion_mode": "standard"}
    return Feature("x", ok, v, {"2.2": roof + wall})


def test_the_area_of_faces_beyond_the_points() -> None:
    z = np.linspace(5.0, 7.0, 200)
    assert solid.area_beyond(_model(6.0, 6.0), z, 2.0) == 0.0
    assert solid.area_beyond(_model(6.0, 8.9), z, 2.0) == 0.0
    assert solid.area_beyond(_model(6.0, 9.1), z, 2.0) == pytest.approx(50.0)
    assert solid.area_beyond(_model(2.9, 6.0), z, 2.0) == pytest.approx(50.0)


@pytest.mark.parametrize(
    ("carried_on", "again", "taken"),
    [
        (_model(6.0, 8.0), _model(6.0, 6.0), False),  # near the points: not made again
        (_model(6.0, 12.0), _model(6.0, 6.0), True),  # a peak
        (_model(0.0, 7.0), _model(6.0, 6.0), True),  # down to the ground (Tucson, 29378f4a)
        (_model(0.0, 7.0), _model(6.0, 12.0), False),  # no better
        (_model(0.0, 7.0), None, False),  # no model at all
    ],
)
def test_a_face_carried_on_too_far_is_made_again(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, carried_on: Any, again: Any, taken: bool
) -> None:
    def rerun(job: Any, work: Path, features: Any, polys: Any, limits: Any) -> None:
        assert list(polys) == ["house"] and limits == {"house": float("inf")}
        del features["house"]
        if again is not None:
            features["house"] = again

    monkeypatch.setattr(stage, "roofer_again", rerun)
    monkeypatch.setattr(solid, "ground_back", lambda laz, path: _touch(path))
    other = _model(0.0, 30.0)  # lost no ground, so it isn't asked
    features = {"house": carried_on, "other": other}
    points = {f: np.column_stack([np.zeros((200, 2)), np.linspace(5, 7, 200)]) for f in features}
    trees = solid.Cleaned(tmp_path / "solid.laz", ground_out=["house"])
    polys = {f: _outline(0, 0, 10) for f in features}
    stage.check_carried_on({"solid_roofs": CFG}, tmp_path, features, polys, points, trees)
    assert features["house"] is (again if taken else carried_on)
    assert features["other"] is other
    assert trees.ground_kept == (["house"] if taken else [])


def _touch(path: Path) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.touch()


def test_summary(cleaned: tuple[solid.Cleaned, Any]) -> None:
    out, _ = cleaned
    s = out.summary()
    assert s["no_roof"] == ["hidden", "only_trees"]
    assert s["only_trees"] == ["only_trees"]
    assert s["points_left_out"] == sum(out.left_out.values()) < s["points"]
    assert s["buildings"] == len(out.left_out)


def test_what_a_laser_passes_through_is_not_only_trees(tmp_path: Path) -> None:
    """A greenhouse and the open frame of a large hall look like leaves over ground (Tucson)."""
    polys = {
        "shed": _outline(0, 0, 10),
        "greenhouse": _outline(30, 0, 10),
        "hall": _outline(60, 0, 15),
    }
    parts: list[tuple[Any, int, Any]] = []
    for x, size in ((0, 10), (30, 10), (60, 15)):
        t = _tree(x, 0, size, 2, 9)
        parts += [(t, 6, _tree_echoes(len(t))), (_tree(x, 0, size, 0.0, 0.05, n=2500), 2, True)]
    kinds = {"shed": "shed", "greenhouse": "greenhouse", "hall": None}
    laz = _write(tmp_path / "in.laz", parts)
    out = solid.clean([laz], polys, CFG, tmp_path / "out.laz", kinds)
    assert out.no_roof == {"shed": True}
    assert out.structure == ["greenhouse", "hall"]
    assert list(out.left_out) == ["shed"]
    assert solid.clean([laz], polys, CFG, tmp_path / "o2.laz").no_roof["greenhouse"]


def test_a_spire_stays_and_a_tree_goes(tmp_path: Path) -> None:
    """Both stand over a roof and neither has a solid surface. The spire's points are
    mostly single echoes, the tree's are not."""
    polys = {"church": _outline(0, 0, 10), "house": _outline(30, 0, 10)}
    spire, tree = _tree(4, 4, 2, 6, 20, n=150), _tree(34, 4, 2, 6, 20, n=150)
    parts: list[tuple[Any, int, Any]] = [
        (_roof(0, 0, 10, 0.5), 6, True), (spire, 6, np.arange(150) % 10 != 0),
        (_roof(30, 0, 10, 0.5), 6, True), (tree, 6, _tree_echoes(150)),
    ]  # fmt: skip
    out = solid.clean([_write(tmp_path / "in.laz", parts)], polys, CFG, tmp_path / "out.laz")
    assert out.structure == ["church"]
    assert "church" not in out.left_out and out.left_out["house"] > 120
    pipe = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(out.path)}]))
    pipe.execute()
    a = pipe.arrays[0]
    west = a["X"] < X + 20
    assert a["Z"][west].max() > 18 and a["Z"][~west].max() < 9


def test_a_rough_roof_is_no_tree() -> None:
    """Most of it isn't smooth, and its points are single echoes: it keeps them, even
    with a few leaves above it."""
    n = 200
    z = np.concatenate([np.full(20, 5.0), np.linspace(5, 7, n - 20), np.full(12, 9.0)])
    solid_mask = np.arange(len(z)) < 20
    one = np.arange(len(z)) < n
    assert not solid.leaves(z, one, solid_mask, CFG)
    assert solid.leaves(z, np.zeros(len(z), dtype=bool), solid_mask, CFG)
    assert solid.leaves(z, one, np.ones(len(z), dtype=bool), CFG)


def test_no_points(tmp_path: Path) -> None:
    """A batch whose tiles hold no building points."""
    laz = _write(tmp_path / "in.laz", [(_tree(0, 0, 10, 0, 0.05, n=50), 2, True)])
    out = solid.clean([laz], {"a": _outline(0, 0, 10)}, CFG, tmp_path / "out.laz")
    assert (out.points, out.left_out, out.no_roof) == (0, {}, {})


def test_only_where_the_survey_has_no_tree_classes() -> None:
    trees = CFG["tree_classes"]
    assert not survey_has_classes({"1": 900, "2": 500, "6": 80}, trees)  # Tucson
    assert not survey_has_classes({"1": 900, "5": 0}, trees)
    assert survey_has_classes({"1": 900, "2": 500, "5": 1}, trees)


def test_with_tree_classes_only_leaves_beside_a_marked_tree_go(tmp_path: Path) -> None:
    """The same several-echo points stand over three roofs. Only over the first does the
    survey mark a tree there too; the second is a chimney, far from its tree. The third
    model isn't above its solid roof."""
    polys = {f: _outline(x, 0, 10) for f, x in (("house", 0), ("chimney", 40), ("low", 80))}
    parts: list[tuple[Any, int, Any]] = []
    for x in (0, 40, 80):
        parts += [
            (_roof(x, 0, 10, 0.5), 6, True),
            (_tree(x + 4, 4, 2, 9, 14, n=150), 6, _tree_echoes(150)),
        ]
    parts.append((_tree(4, 4, 2.5, 9, 15, n=400), 5, _tree_echoes(400)))
    parts.append((_tree(54, 4, 2, 9, 15, n=400), 5, _tree_echoes(400)))
    parts.append((_tree(84, 4, 2.5, 9, 15, n=400), 5, _tree_echoes(400)))
    laz = [_write(tmp_path / "in.laz", parts)]
    out = solid.roofs_under_leaves(laz, polys, {"house": 14.0, "chimney": 14.0, "low": 7.0}, CFG)
    assert list(out) == ["house"]
    assert out["house"] < 9
    assert solid.roofs_under_leaves(laz, polys, {}, CFG) == {}
    assert solid.roofs_under_leaves([], polys, {"house": 14.0}, CFG) == {}


# ---- a small building under trees, in a survey with tree classes


@pytest.fixture
def woods(tmp_path: Path) -> tuple[str, dict[str, Any]]:
    """Four outlines whose points are all vegetation (class 5) or ground."""
    polys = {
        "shed": _outline(0, 0, 4),  # a flat roof 5 m up, sorted as vegetation, and a tree
        "no_roof": _outline(30, 0, 4),  # a tree only
        "beside": _outline(60, 0, 10),  # a tree over a corner of it
        "small": _outline(90, 0, 2),  # a shed smaller than any roof of `solid_roofs`
    }
    parts: list[tuple[Any, int, Any]] = [(_roof(0, 0, 4), 5, True), (_roof(90, 0, 2), 5, True)]
    for x, size in ((0, 4.0), (30, 4.0), (60, 4.0), (90, 2.0)):
        t = _tree(x, 0, size, 9, 17, n=600)
        parts.append((t, 5, _tree_echoes(len(t))))
    parts.append((_tree(60, 0, 10, 0.0, 0.05, n=900), 2, True))
    return _write(tmp_path / "woods.laz", parts), polys


def test_the_roof_under_a_tree_is_found(woods: tuple[str, dict[str, Any]]) -> None:
    laz, polys = woods
    got = solid.under_trees([laz], polys, dict.fromkeys(polys, 0.0), UNDER, CFG)
    assert sorted(got) == ["no_roof", "shed", "small"]  # "beside" is not under trees
    assert got["shed"].roof == pytest.approx(5.0, abs=0.1)
    assert got["small"].roof == pytest.approx(5.0, abs=0.1)
    assert got["no_roof"].roof is None
    assert all(g.tree_share >= 0.5 for g in got.values())
    assert solid.under_trees([], polys, dict.fromkeys(polys, 0.0), UNDER, CFG) == {}


def _under_leaves(path: Path, tree_class: int) -> str:
    """A flat roof 2 m up, of ``tree_class``, that only the last of three echoes reach."""
    roof, tree = _roof(0, 0, 4), _tree(0, 0, 4, 4, 12, n=600)
    roof[:, 2] -= 3.0
    laz = _write(path, [(roof, tree_class, False), (tree, 6, _tree_echoes(len(tree)))])
    pipe = pdal.Pipeline(
        json.dumps(
            [
                {"type": "readers.las", "filename": laz},
                {"type": "filters.assign", "value": "ReturnNumber = 3 WHERE Z < 3"},
                {"type": "writers.las", "filename": str(path.with_suffix(".last.laz"))},
            ]
        )
    )
    pipe.execute()
    return str(path.with_suffix(".last.laz"))


def test_a_roof_that_only_last_echoes_reach_is_found(tmp_path: Path) -> None:
    laz = _under_leaves(tmp_path / "a.laz", 5)
    cfg = {**CFG, "tree_classes": [5, 6]}
    got = solid.under_trees([laz], {"shed": _outline(0, 0, 4)}, {"shed": 0.0}, UNDER, cfg)
    assert got["shed"].roof == pytest.approx(2.0, abs=0.1)


def test_hidden_sheds_in_a_survey_without_tree_classes(tmp_path: Path) -> None:
    """Only the buildings that ``clean`` found no roof for; the roof may be unclassified,
    as ``prepare`` gives the building class from 2 m up."""
    laz = _under_leaves(tmp_path / "a.laz", 1)
    polys = {"shed": _outline(0, 0, 4)}
    job = {
        "laz": [laz],
        "under_trees": {**UNDER, "min_tree_share": 0.0, "solid": {**CFG, "tree_classes": [1, 6]}},
        "buildings": [{"feature_id": "shed", "height_m": None, "num_floors": None}],
    }
    dem, dsm = _Raster(tmp_path / "e.tif", 0.0).ds, _Raster(tmp_path / "d.tif", 12.0).ds
    got, _ = stage.hidden_heights(job, {}, polys, {}, dem, dsm, {}, {"shed"})
    assert got["shed"].source == "lidar_percentile"
    assert got["shed"].roof == pytest.approx(2.0, abs=0.1)
    assert stage.hidden_heights(job, {}, polys, {}, dem, dsm, {}, set())[0] == {}


class _Raster:
    """What ``lod1_heights`` reads of a raster: one value everywhere."""

    def __init__(self, path: Path, z: float) -> None:
        import rasterio
        from rasterio.transform import from_origin

        with rasterio.open(
            path, "w", driver="GTiff", width=140, height=40, count=1, dtype="float32",
            transform=from_origin(X - 20, Y + 20, 1, 1), crs="EPSG:2193",
        ) as d:  # fmt: skip
            d.write(np.full((1, 40, 140), z, dtype="float32"))
        self.ds = rasterio.open(path)


def test_the_height_never_comes_from_the_trees(
    woods: tuple[str, dict[str, Any]], tmp_path: Path
) -> None:
    """The roof below the trees, else the mapped height or the default; never above the
    surface model. Buildings with roof points or a roofer model are left alone."""
    laz, polys = woods
    dem, dsm = _Raster(tmp_path / "dem.tif", 0.0).ds, _Raster(tmp_path / "dsm.tif", 17.0).ds

    limited: list[set[str]] = []

    def heights(mapped: float | None, small_m2: float = 0.0, **kw: Any) -> Any:
        job = {
            "laz": [laz],
            "under_trees": {**UNDER, "small_m2": small_m2, "solid": CFG},
            "buildings": [
                {"feature_id": f, "height_m": mapped, "num_floors": None} for f in sorted(polys)
            ],
        }
        args: dict[str, Any] = {"features": {}, "class6": {}, "under_deck": {}, **kw}
        got, capped = stage.hidden_heights(
            job, args["features"], polys, args["class6"], dem, kw.get("dsm", dsm),
            args["under_deck"],
        )  # fmt: skip
        limited.append(capped)
        return got

    got = heights(None)
    assert {f: h.source for f, h in got.items()} == {
        "no_roof": "default", "shed": "lidar_percentile", "small": "lidar_percentile",
    }  # fmt: skip
    assert got["shed"].roof == pytest.approx(5.0, abs=0.1)
    assert got["no_roof"].roof - got["no_roof"].ground == pytest.approx(6.0)
    # a shed or a garage is no house of two storeys; a mapped height still goes first
    small = polys["no_roof"].area + 1.0
    for record, limit_m2, want in ((None, small, 3.0), (4.0, small, 4.0), (None, small - 2, 6.0)):
        h = heights(record, small_m2=limit_m2)["no_roof"]
        assert h.roof - h.ground == pytest.approx(want)
    mapped = heights(4.0)["no_roof"]
    assert (mapped.source, mapped.roof - mapped.ground) == ("overture", pytest.approx(4.0))
    # a mapped height above the trees can't be right
    assert not any(limited)
    assert heights(40.0)["no_roof"].roof == pytest.approx(17.0)
    assert limited[-1] == {"no_roof"}
    low = _Raster(tmp_path / "low.tif", 3.0).ds
    assert heights(None, dsm=low)["no_roof"].roof == pytest.approx(3.0)
    assert heights(None, dsm=low)["no_roof"].source == "default"
    # enough building points, or under a bridge's deck: not this rule's
    assert "shed" not in heights(None, class6={"shed": np.zeros((10, 3))})
    assert "shed" not in heights(None, under_deck={"shed": 1})


def test_a_roofer_model_is_left_alone(woods: tuple[str, dict[str, Any]], tmp_path: Path) -> None:
    laz, polys = woods
    ds = _Raster(tmp_path / "d.tif", 17.0).ds
    dem = _Raster(tmp_path / "e.tif", 0.0).ds
    job = {
        "laz": [laz],
        "under_trees": {**UNDER, "solid": CFG},
        "buildings": [{"feature_id": "shed", "height_m": None, "num_floors": None}],
    }
    for attrs, touched in (
        ({"rf_success": True, "rf_extrusion_mode": "standard"}, False),
        ({"rf_success": True, "rf_extrusion_mode": "skip"}, True),
        ({"rf_success": False}, True),
    ):
        feat = SimpleNamespace(attributes=attrs)
        got, _ = stage.hidden_heights(job, {"shed": feat}, polys, {}, dem, ds, {})  # type: ignore[dict-item]
        assert ("shed" in got) is touched


@pytest.mark.parametrize("tree_class", ["3", "4", "5"])
def test_a_survey_with_tree_classes_turns_the_rule_off(tree_class: str) -> None:
    """So no site in New Zealand or Switzerland changes."""
    assert solid.for_survey(CFG, {"2": 500, "6": 80, tree_class: 1}) is None
    assert solid.for_survey(CFG, {"1": 900, "2": 500, "6": 80}) is CFG


@pytest.mark.parametrize(
    ("cover", "mapped", "want"),
    [
        (2.1, None, 2.1),  # a shed at Tucson (5d5c6554): not 6 m
        (9.0, None, 6.0),  # a tree over it says nothing about the shed
        (4.0, 7.0, 4.0),  # nor can a mapped height stand above the tree
        (9.0, 3.5, 3.5),
        (0.4, None, 6.0),  # the DSM missed it
    ],
)
def test_a_hidden_building_is_no_taller_than_what_covers_it(
    tmp_path: Path, cover: float, mapped: float | None, want: float
) -> None:
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles.buildings.lod1 import below_cover, lod1_heights

    def raster(name: str, z: float) -> Any:
        path = tmp_path / f"{name}.tif"
        with rasterio.open(
            path, "w", driver="GTiff", width=20, height=20, count=1, dtype="float32",
            transform=from_origin(X, Y + 20, 1, 1), nodata=-9999.0,
        ) as ds:  # fmt: skip
            ds.write(np.full((1, 20, 20), z, dtype=np.float32))
        return rasterio.open(path)

    shed = _outline(8, 8, 4)
    dem, dsm = raster("dem", 100.0), raster("dsm", 99.9 + cover)
    h = lod1_heights(shed, dem, None, np.zeros(0), mapped, None)
    got = below_cover(h, shed, dsm)
    assert got.roof - got.ground == pytest.approx(want, abs=1e-3)
    assert (got.source, got.confidence) == (h.source, h.confidence)


def test_a_default_height_is_no_neighbours_height() -> None:
    from three_dgeo_tiles.buildings.stage import observed_heights

    def record(source: str, height: float | None) -> dict[str, Any]:
        return {"geometry": _outline(0, 0, 10), "height_source": source, "height_m": height}

    rows = [record("lidar_roofer", 8.0), record("default", 6.0), record("dsm", 4.0)]
    rows += [record("model", 3.0), record("not_observed", None), record("overture", 7.0)]
    assert [h for _, _, h in observed_heights(rows)] == [8.0, 4.0, 7.0]
