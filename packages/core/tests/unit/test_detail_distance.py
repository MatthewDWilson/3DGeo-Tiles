"""The vegetation detail distance (ADR 0101)."""

import math
from pathlib import Path

import pytest

from three_dgeo_tiles.vegetation.stage import detail_l3_error, distance_to_error


def test_distance_to_error_matches_cesium_refinement() -> None:
    # CesiumJS refines when error * height / (distance * 2 tan(fov/2)) > max SSE
    e = distance_to_error(1000.0)
    sse = e * 1080 / (1000.0 * 2 * math.tan(math.radians(30)))
    assert sse == pytest.approx(16.0, rel=1e-3)
    assert distance_to_error(117.0) == pytest.approx(2.0, abs=0.01)  # today's l3_error


def test_the_setting_overrides_l3_error_and_null_keeps_it() -> None:
    assert detail_l3_error({"l3_error": 2.0, "detail_distance_m": None}) == 2.0
    assert detail_l3_error({"l3_error": 2.0}) == 2.0
    assert detail_l3_error({"l3_error": 2.0, "detail_distance_m": 1000}) == pytest.approx(
        17.1, abs=0.05
    )


def test_mid_twin_is_low_poly_at_the_same_size() -> None:
    from three_dgeo_tiles.vegetation import instancing as inst

    m = inst.GENERATED_MODELS["canopy_filler_0"]()
    mid = inst.mid_model(m)
    assert mid.name == "canopy_filler_0" + inst.MID_SUFFIX
    assert mid.triangles == 58 < m.triangles
    assert {q.name for q in mid.parts} == {"bark", "leaves_mid"}
    assert mid.crown_radius_m == pytest.approx(m.crown_radius_m, rel=0.1)
    assert float(mid.bounds[1][1]) == pytest.approx(float(m.bounds[1][1]), rel=0.05)
    assert inst.MATERIALS["leaves_mid"]["alpha"] is False  # an opaque crown


def test_mid_twin_form_follows_the_model() -> None:
    import numpy as np

    from three_dgeo_tiles.vegetation import instancing as inst
    from three_dgeo_tiles.vegetation.desert_models import Builder

    # needle leaves: a cone, widest at the bottom
    b = Builder()
    for k in range(6):
        y, r = 3.0 + k, 2.5 * (1 - k / 6)
        b.tube("leaves_needle", np.array([[0, y, 0], [0, y + 0.5, 0.0]]), np.array([r, r]), 6)
    b.tube("bark_pine", np.array([[0, 0, 0], [0, 9.0, 0]]), np.array([0.2, 0.1]), 5)
    cone = inst.mid_model(b.model("conifer", "test"))
    leaf = next(q for q in cone.parts if q.name == "leaves_mid").positions
    low = np.hypot(leaf[:, 0], leaf[:, 2])[leaf[:, 1] < leaf[:, 1].mean()].max()
    high = np.hypot(leaf[:, 0], leaf[:, 2])[leaf[:, 1] > leaf[:, 1].mean()].max()
    assert high < 0.5 * low and cone.triangles == 26
    # no leaves: the model itself
    snag = inst.GENERATED_MODELS["snag"]()
    assert inst.mid_model(snag).parts == snag.parts


def test_mid_range_level_sits_between_l3_and_the_detail_tiles() -> None:
    from three_dgeo_tiles.tiles.bounds import Box
    from three_dgeo_tiles.vegetation.stage import _attach_detail

    def doc() -> dict:  # type: ignore[type-arg]
        return {"root": {"geometricError": 40.0, "children": [
            {"geometricError": 0.0, "content": {"uri": "tiles/3/1/1.glb"}}]}}  # fmt: skip

    a, b = Box((0, 0, 0), (10, 10, 5)), Box((10, 0, 0), (20, 10, 9))
    detail = [
        {"uris": ["tiles/4/2/2.trees.glb"], "box": a},
        {"uris": ["tiles/4/3/2.trees.glb"], "box": b},
    ]
    plain = doc()
    _attach_detail(plain, {"tiles/3/1/1.glb": detail}, 2.0)
    l3 = plain["root"]["children"][0]
    assert l3["geometricError"] == 2.0 and len(l3["children"]) == 2
    mid = {"uris": ["tiles/3/1/1.mid.trees.glb"], "box": Box((0, 0, 0), (20, 10, 8)), "mid": True}
    nested = doc()
    _attach_detail(nested, {"tiles/3/1/1.glb": [*detail, mid]}, 17.1, 4.27)
    l3 = nested["root"]["children"][0]
    assert l3["geometricError"] == 17.1 and len(l3["children"]) == 1
    m = l3["children"][0]
    assert m["geometricError"] == 4.27
    assert m["contents"] == [{"uri": "tiles/3/1/1.mid.trees.glb"}]
    assert [c["contents"][0]["uri"] for c in m["children"]] == [
        "tiles/4/2/2.trees.glb", "tiles/4/3/2.trees.glb"]  # fmt: skip
    # the mid node's box holds its children (the 9 m tall tree tile)
    assert m["boundingVolume"]["box"] == Box((0, 0, 0), (20, 10, 9)).to_3dtiles()


def test_every_twin_normal_is_unit_length() -> None:
    """The validator rejects a zero normal (the lifted bottom pole, ADR 0101)."""
    import numpy as np

    from three_dgeo_tiles.vegetation import instancing as inst

    for name, make in inst.GENERATED_MODELS.items():
        for q in inst.mid_model(make()).parts:
            n = np.linalg.norm(q.normals.astype(np.float64), axis=1)
            assert np.allclose(n, 1.0, atol=1e-4), (name, q.name, float(n.min()))


def test_the_close_level_nests_the_full_models_under_the_middle_versions() -> None:
    """Display speed (owner, hub #65, 31 December 2026): a quarter with the middle versions
    refines at the close distance to its own quarters with the full models."""
    from three_dgeo_tiles.tiles.bounds import Box
    from three_dgeo_tiles.vegetation.stage import _attach_detail, _nested

    doc = {"root": {"geometricError": 40.0, "children": [
        {"geometricError": 0.0, "content": {"uri": "tiles/3/1/1.glb"}}]}}  # fmt: skip
    full = [
        {"uris": ["tiles/5/4/4.trees.glb"], "box": Box((0, 0, 0), (5, 5, 6)), "features": ["a"]},
        {"uris": ["tiles/5/5/4.trees.glb"], "box": Box((5, 0, 0), (10, 5, 4)), "features": ["b"]},
    ]
    middle = {
        "uris": ["tiles/4/2/2.middle.trees.glb"], "box": Box((0, 0, 0), (10, 10, 6)),
        "features": ["a", "b"], "children": full, "error": distance_to_error(40.0),
    }  # fmt: skip
    mid = {"uris": ["tiles/3/1/1.mid.trees.glb"], "box": Box((0, 0, 0), (20, 10, 6)), "mid": True}
    _attach_detail(doc, {"tiles/3/1/1.glb": [middle, mid]}, 17.1, distance_to_error(150.0))
    m = doc["root"]["children"][0]["children"][0]
    assert m["contents"] == [{"uri": "tiles/3/1/1.mid.trees.glb"}]
    q = m["children"][0]
    assert q["contents"] == [{"uri": "tiles/4/2/2.middle.trees.glb"}]
    assert q["geometricError"] == pytest.approx(0.684, abs=0.001)  # 40 m
    assert [c["geometricError"] for c in q["children"]] == [0.0, 0.0]
    assert [c["contents"][0]["uri"] for c in q["children"]] == [
        "tiles/5/4/4.trees.glb", "tiles/5/5/4.trees.glb"]  # fmt: skip
    # every entry, nested ones too, so each feature lists the tiles that hold it
    assert [k["uris"][0] for k in _nested([middle])] == [
        "tiles/4/2/2.middle.trees.glb",
        "tiles/5/4/4.trees.glb",
        "tiles/5/5/4.trees.glb",
    ]


def test_middle_model_is_a_placeholder_until_flora_lands_it() -> None:
    from three_dgeo_tiles.vegetation import instancing as inst

    assert inst.middle_model(inst.GENERATED_MODELS["canopy_filler_0"]()) is None


def test_middle_versions_are_cached_by_what_they_depend_on(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    from three_dgeo_tiles.vegetation import instancing as inst

    calls: list[str] = []

    def reduce(m: inst.Model, textures: object = None) -> inst.Model | None:
        calls.append(m.name)
        return None if m.name == "snag" else inst.mid_model(m)

    monkeypatch.setattr(inst, "middle_model", reduce)
    tree = inst.GENERATED_MODELS["canopy_filler_0"]()
    snag = inst.GENERATED_MODELS["snag"]()
    first = inst.cached_middle_model(tree, None, tmp_path)
    again = inst.cached_middle_model(tree, None, tmp_path)
    assert first is not None and again is not None and calls == ["canopy_filler_0"]
    assert again.name == first.name and again.triangles == first.triangles
    for a, b in zip(first.parts, again.parts, strict=True):
        assert a.name == b.name and (a.positions == b.positions).all()
        assert (a.indices == b.indices).all() and (a.uvs == b.uvs).all()
    assert inst.cached_middle_model(snag, None, tmp_path) is None
    assert inst.cached_middle_model(snag, None, tmp_path) is None
    assert calls == ["canopy_filler_0", "snag"]  # None is kept too
    monkeypatch.setattr(inst, "MIDDLE_VERSION", "test")  # a new version: made again
    inst.cached_middle_model(tree, None, tmp_path)
    assert calls[-1] == "canopy_filler_0" and len(calls) == 3
    assert not list(tmp_path.glob("*.tmp*"))
