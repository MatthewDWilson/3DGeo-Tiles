"""Grass tufts on open ground (ADR 0135): placement, budgets and the style check."""

from __future__ import annotations

import json
from dataclasses import replace
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.groundcover import place
from three_dgeo_tiles.groundcover.models import (
    check_models,
    low_versions,
    shrub_entries,
    tuft_entries,
    variants_of,
)
from three_dgeo_tiles.groundcover.stage import GroundcoverStage
from three_dgeo_tiles.style import StyleError, load_style, validate_style
from three_dgeo_tiles.tiles.stage import TilesStage
from three_dgeo_tiles.tiles.tileset import LAYERS
from three_dgeo_tiles.vegetation import grass_models
from three_dgeo_tiles.vegetation import instancing as inst

REPO = Path(__file__).resolve().parents[4]
SQUARE = shapely.box(1000.0, 2000.0, 1040.0, 2040.0)


def entry(**kw: Any) -> dict[str, Any]:
    return {"model": "grass_rough", "spacing_m": 1.0, **kw}


def test_scatter_is_the_same_whatever_the_zone_it_is_cut_from() -> None:
    whole = place.scatter(SQUARE, "grassland", entry(), salt=7)
    half = place.scatter(shapely.box(1000.0, 2000.0, 1020.0, 2040.0), "grassland", entry(), 7)
    assert len(whole) > 1000
    assert shapely.contains_xy(SQUARE, whole.x, whole.y).all()
    west = whole.x < 1020.0
    # a tuft does not move or change when its neighbours are cut away
    assert sorted(zip(whole.x[west], whole.y[west], whole.yaw[west], strict=True)) == sorted(
        zip(half.x, half.y, half.yaw, strict=True)
    )
    again = place.scatter(SQUARE, "grassland", entry(), salt=7)
    assert np.array_equal(whole.x, again.x) and np.array_equal(whole.order, again.order)
    other = place.scatter(SQUARE, "grassland", entry(), salt=8)
    assert not np.array_equal(whole.x[:50], other.x[:50])


def test_weight_and_spacing_set_the_density() -> None:
    full = len(place.scatter(SQUARE, "g", entry(), 3))
    assert 1500 <= full <= 1600  # one for each 1 m cell of 1,600 m2, less the edge
    assert 0.2 < len(place.scatter(SQUARE, "g", entry(weight=0.3), 3)) / full < 0.4
    assert 0.2 < len(place.scatter(SQUARE, "g", entry(spacing_m=2.0), 3)) / full < 0.3
    assert len(place.scatter(SQUARE, "g", entry(weight=0.0), 3)) == 0
    assert len(place.scatter(shapely.Polygon(), "g", entry(), 3)) == 0


def test_clump_forms() -> None:
    grid = place.scatter(SQUARE, "g", entry(clump="grid"), 3)
    # nearly regular: every tuft within a quarter of a spacing of its cell's middle
    assert np.abs((grid.x % 1.0) - 0.5).max() <= 0.125 + 1e-9
    drift = place.scatter(SQUARE, "g", entry(clump="drift"), 3)
    assert 0.25 < len(drift) / len(grid) < 0.75  # patches, with bare ground between
    group = place.scatter(SQUARE, "g", entry(clump="group", spacing_m=2.0, weight=0.5), 3)
    assert len(group) > 20
    # members stand close to others of their group
    pts = shapely.points(group.x, group.y)
    tree = shapely.STRtree(pts)
    near = [len(tree.query(p.buffer(5.0))) for p in pts]
    assert min(near) >= 2
    with pytest.raises(ValueError, match="unknown clump"):
        place.scatter(SQUARE, "g", entry(clump="ring"), 3)
    with pytest.raises(ValueError, match="spacing_m"):
        place.scatter(SQUARE, "g", entry(spacing_m=0.0), 3)


def test_thinning_keeps_the_same_tufts_and_spreads_the_loss() -> None:
    t = place.scatter(SQUARE, "g", entry(), 3)
    groups, dropped = place.thin_site([t], 400)
    assert sum(len(g) for g in groups) == 400 and dropped == len(t) - 400
    kept = groups[0]
    # the loss is spread: each quarter of the square keeps about a quarter
    for qx in (kept.x < 1020.0, kept.x >= 1020.0):
        for qy in (kept.y < 2020.0, kept.y >= 2020.0):
            assert 60 <= int((qx & qy).sum()) <= 140
    # a larger budget keeps every tuft a smaller one kept
    more, _ = place.thin_site([t], 800)
    assert set(zip(kept.x, kept.y, strict=True)) <= set(zip(more[0].x, more[0].y, strict=True))
    assert place.thin_site([t], len(t))[1] == 0

    order = np.array([0.9, 0.1, 0.5, 0.3])
    tris = np.array([10, 10, 10, 10])
    assert place.thin_tile(order, tris, 2, 1000).tolist() == [False, True, False, True]
    assert place.thin_tile(order, tris, 4, 25).tolist() == [False, True, False, True]
    assert place.thin_tile(order, tris, 4, 1000).all()


def test_tall_models_keep_clear_and_junctions_are_found() -> None:
    cfg = place.settings(
        {
            "tufts": {
                "by_land": {
                    "scrub": [
                        {"model": "toetoe", "spacing_m": 1.0},
                        {"model": "grass_rough", "spacing_m": 1.0},
                    ]
                }
            }
        }
    )
    keep_out = shapely.box(1000.0, 2000.0, 1040.0, 2010.0)
    groups = place.place({"scrub": SQUARE}, cfg, lambda name: len(name), {"toetoe"}, keep_out)
    by = {g.model: g for g in groups}
    assert by["toetoe"].y.min() >= 2010.0 and by["grass_rough"].y.min() < 2010.0
    lines = [
        shapely.LineString([(0, 0), (10, 0)]),
        shapely.LineString([(10, 0), (20, 0)]),
        shapely.LineString([(10, 0), (10, 10)]),
        shapely.LineString([(20, 0), (30, 0)]),
    ]
    assert place.junctions(lines) == [(10.0, 0.0)]


def test_flowering_share_is_each_tufts_own_choice() -> None:
    t = place.scatter(SQUARE, "g", entry(), 3)
    some = place.flowering(t, 0.35)
    assert 0.3 < some.mean() < 0.4
    assert (place.flowering(t, 0.65) | ~some).all()  # a larger share keeps those chosen
    assert not place.flowering(t, 0.0).any()


def test_the_style_check_names_the_bad_model() -> None:
    known = tuft_entries()
    assert {"marram", "toetoe", "harakeke", "grass_rough", "tussock_silver"} <= set(known)
    assert variants_of(known)["toetoe"] == "toetoe_flowering"
    ok = {"tufts": {"by_land": {"scrub": [entry()]}, "flowering_share": {"toetoe": 0.6}}}
    check_models(ok)
    for bad, msg in (
        ({"tufts": {"by_land": {"scrub": [entry(model="quercus_medium")]}}}, "not a tuft model"),
        ({"tufts": {"by_land": {"scrub": [entry(model="toetoe_flowering")]}}}, "is a variant"),
        ({"tufts": {"by_land": {}, "flowering_share": {"marram": 0.5}}}, "no flowering variant"),
    ):
        with pytest.raises(ValueError, match=msg):
            check_models(bad)
    schema = json.loads((REPO / "styles" / "schema.json").read_text(encoding="utf-8"))
    doc = {**load_style().doc, "groundcover": ok}
    validate_style(doc, schema)
    with pytest.raises(StyleError, match="not a tuft model"):
        validate_style(
            {
                **doc,
                "groundcover": {"tufts": {"by_land": {"scrub": [entry(model="oak")]}}},
            },
            schema,
        )
    with pytest.raises(StyleError):
        validate_style({**doc, "groundcover": {"tufts": {"by_land": {"scrub": []}}}}, schema)


def test_the_layer_is_opt_in_and_in_no_shipped_style() -> None:
    assert "groundcover" in TilesStage.optional_upstream
    assert "groundcover" in LAYERS and LAYERS["groundcover"].refine == "ADD"
    assert "groundcover" not in load_style().doc
    for p in sorted((REPO / "styles").glob("*.json")):
        if p.name != "schema.json":
            assert "groundcover" not in json.loads(p.read_text(encoding="utf-8")), p.name
    stage = GroundcoverStage()
    assert stage.upstream == ("prepare", "features", "terrain")


def test_the_bundle_carries_each_models_licence_and_each_cards_source(tmp_path: Path) -> None:
    made = [inst.GENERATED_MODELS[n]() for n in ("harakeke", "tussock_silver")]
    all_tex = inst.texture_files()
    names = sorted(
        {
            str(inst.MATERIALS[p.name]["texture"])
            for m in made
            for p in m.parts
            if inst.MATERIALS.get(p.name, {}).get("texture")
        }
    )
    assert names and all(n in all_tex.files for n in names)
    textures = inst.TextureSet(
        {n: all_tex.files[n] for n in names}, {n: all_tex.records[n] for n in names}
    )
    inst.write_library(made, tmp_path, inst.LIBRARY_VERSION, textures, library_id="groundcover")
    doc = json.loads((tmp_path / "library.json").read_text(encoding="utf-8"))
    assert doc["library"] == "groundcover"
    assert set(doc["models"]) == {"harakeke", "tussock_silver"}
    for m in doc["models"].values():
        assert m["licence"] and m["source"]
    assert set(doc["textures"]) == set(names)
    for rec in doc["textures"].values():
        assert rec.get("licence")
    # only the bins and the cards the two models use, each with its sha256
    assert set(doc["files"]) == {*names, *(m["file"] for m in doc["models"].values())}


def test_a_tuft_is_scaled_back_to_its_own_height() -> None:
    # the library holds every tuft with its leaf clump REF_HEIGHT_M tall
    for name in ("tussock_silver", "harakeke", "marram"):
        top = float(inst.GENERATED_MODELS[name]().bounds[1][1])
        assert top >= inst.REF_HEIGHT_M - 0.01
        unit = grass_models.FORMS[name].height_m / inst.REF_HEIGHT_M
        assert 0.3 < top * unit < 4.0


def shrub(**kw: Any) -> dict[str, Any]:
    return {"model": "hebe", "spacing_m": 3.0, **kw}


def test_shrub_models_and_their_low_versions() -> None:
    known = shrub_entries()
    lows = low_versions(known)
    assert {"hebe", "rose_bush", "agave_americana", "lavender"} <= set(known)
    assert lows["hebe"] == "hebe_low" and "lavender" not in lows
    for name, low in lows.items():
        # a low version is the same plant: same height, and light enough for a far tile
        assert known[low]["size_m"]["height"] == known[name]["size_m"]["height"]
        assert inst.GENERATED_MODELS[low]().triangles <= 300
    for m in known.values():
        assert m["size_m"]["height"] > 0 and m["size_m"]["radius"] > 0
    # no shrub is a tuft, so the two lists cannot name each other's models
    assert not set(known) & set(tuft_entries())


def test_shrub_settings_are_absent_without_the_key() -> None:
    assert place.settings({"tufts": {"by_land": {}}})["shrubs"] is None
    cfg = place.settings({"tufts": {"by_land": {}}, "shrubs": {"by_land": {"park": [shrub()]}}})
    assert (
        cfg["shrubs"]["max_per_tile"] == 80
        and cfg["shrubs"]["spread"] == 0.8
        and cfg["shrubs"]["max_per_site"] == 8000
    )
    assert cfg["shrubs"]["max_triangles_per_tile"] == 30000
    assert cfg["shrubs"]["far_share"] == 0.15 and cfg["shrubs"]["scale"] == (0.85, 1.15)
    # the tuft settings are the same with or without shrubs
    plain = place.settings({"tufts": {"by_land": {}}})
    assert {k: v for k, v in cfg.items() if k != "shrubs"} == {
        k: v for k, v in plain.items() if k != "shrubs"
    }


def test_shrubs_stand_whole_on_their_land_and_clear_of_kerbs() -> None:
    known = shrub_entries()
    radius = {n: float(m["size_m"]["radius"]) for n, m in known.items()}
    cfg = place.settings(
        {
            "tufts": {"by_land": {}},
            "shrubs": {
                "edge_band_m": 0,
                "by_land": {"park": [shrub(), shrub(model="rose_bush", spacing_m=2.0)]},
            },
        }
    )["shrubs"]
    zones = {"park": SQUARE}
    kerb = shapely.box(1000.0, 2000.0, 1010.0, 2040.0)  # beside a street
    clear = {n for n, m in known.items() if m.get("size") == "tall"} | place.SHRUBS_KEEP_CLEAR
    groups = place.place_shrubs(zones, cfg, lambda n: hash_of(n), radius, clear, kerb)
    by = {g.model: g for g in groups}
    assert set(by) == {"hebe", "rose_bush"} and len(by["hebe"]) > 50
    for g in groups:
        # the whole footprint, at its own scale, is inside the land
        edge = shapely.distance(SQUARE.boundary, shapely.points(g.x, g.y))
        assert np.all(edge >= radius[g.model] * g.scale - 1e-9)
        assert np.all((g.scale >= 0.85) & (g.scale <= 1.15))
    # the rose keeps out of the kerb strip; the hebe (not tall, no thorns) may stand in it
    assert not np.any(by["rose_bush"].x < 1010.0) and np.any(by["hebe"].x < 1010.0)
    # the same shrubs whatever the order of asking, and land too small for one gets none
    again = place.place_shrubs(zones, cfg, lambda n: hash_of(n), radius, clear, kerb)
    assert all(np.array_equal(a.x, b.x) for a, b in zip(groups, again, strict=True))
    tiny = {"park": shapely.box(0, 0, 1.0, 1.0)}
    assert place.place_shrubs(tiny, cfg, lambda n: hash_of(n), radius, clear, kerb) == []


def hash_of(name: str) -> int:
    import hashlib

    return int.from_bytes(hashlib.sha256(name.encode()).digest()[:8], "big")


def test_shrubs_use_their_own_streams_so_tufts_do_not_move() -> None:
    tufts = {"by_land": {"park": [entry()]}}
    a = place.settings({"tufts": tufts})
    b = place.settings({"tufts": tufts, "shrubs": {"by_land": {"park": [shrub()]}}})
    ga = place.place({"park": SQUARE}, a, hash_of, set(), shapely.Polygon())
    gb = place.place({"park": SQUARE}, b, hash_of, set(), shapely.Polygon())
    assert len(ga) == len(gb) == 1 and np.array_equal(ga[0].x, gb[0].x)
    assert np.array_equal(ga[0].order, gb[0].order)


def test_the_style_check_names_a_bad_shrub() -> None:
    ok = {"tufts": {"by_land": {"park": [entry()]}}, "shrubs": {"by_land": {"park": [shrub()]}}}
    check_models(ok)
    for bad, msg in (
        ({**ok, "shrubs": {"by_land": {"park": [shrub(model="grass_rough")]}}}, "not a shrub"),
        ({**ok, "shrubs": {"by_land": {"park": [shrub(model="hebe_low")]}}}, "low version"),
    ):
        with pytest.raises(ValueError, match=msg):
            check_models(bad)
    schema = json.loads((REPO / "styles" / "schema.json").read_text(encoding="utf-8"))
    doc = {**load_style().doc, "groundcover": ok}
    validate_style(doc, schema)
    with pytest.raises(StyleError):
        validate_style(
            {**doc, "groundcover": {**ok, "shrubs": {"by_land": {"park": [{"model": "hebe"}]}}}},
            schema,
        )


def test_the_fingerprint_has_shrubs_only_with_the_key() -> None:
    from types import SimpleNamespace
    from unittest import mock

    def fp(spec: dict[str, Any]) -> dict[str, Any]:
        style = SimpleNamespace(
            doc={"groundcover": spec}, section=lambda k: spec if k == "groundcover" else {}
        )
        ctx = SimpleNamespace(config={})
        with mock.patch("three_dgeo_tiles.groundcover.stage.style_of", return_value=style):
            out = GroundcoverStage().extra_fingerprint(ctx)  # type: ignore[arg-type]
        assert out is not None
        return out

    tufts = {"by_land": {"park": [entry()]}}
    plain = fp({"tufts": tufts})
    assert "shrubs" not in plain
    one = fp({"tufts": tufts, "shrubs": {"by_land": {"park": [shrub()]}}})
    two = fp({"tufts": tufts, "shrubs": {"by_land": {"park": [shrub(model="lavender")]}}})
    assert {k: v for k, v in one.items() if k != "shrubs"} == plain
    assert one["shrubs"]["placement"] == place.SHRUBS_VERSION
    # the library's entries of the models named are in it: another model, another hash
    assert one["shrubs"]["entries"] != two["shrubs"]["entries"]


def test_shrubs_do_not_stand_inside_one_another() -> None:
    """The flora agent's finding: entries are scattered independently, so in a bed more
    than a third of shrubs stood deep inside a neighbour."""
    known = shrub_entries()
    radius = {n: float(m["size_m"]["radius"]) for n, m in known.items()}
    cfg = place.settings(
        {
            "tufts": {"by_land": {}},
            "shrubs": {
                "edge_band_m": 0,
                "by_land": {
                    "garden": [
                        shrub(model="hebe_box", spacing_m=1.2, weight=0.35, clump="group"),
                        shrub(model="hydrangea", spacing_m=1.7, weight=0.25, clump="group"),
                        shrub(model="lavender", spacing_m=0.8, weight=0.3, clump="group"),
                    ]
                },
            },
        }
    )["shrubs"]
    groups = place.place_shrubs({"garden": SQUARE}, cfg, hash_of, radius, set(), shapely.Polygon())
    spread, gone = place.spread_shrubs(groups, radius, 0.8)
    before, after = sum(len(g) for g in groups), sum(len(g) for g in spread)
    assert gone == before - after and 0 < gone < before and after > 100

    def worst(gs: list[place.Tufts]) -> float:
        x = np.concatenate([g.x for g in gs])
        y = np.concatenate([g.y for g in gs])
        r = np.concatenate([g.scale * radius[g.model] for g in gs])
        d = np.hypot(x[:, None] - x[None, :], y[:, None] - y[None, :]) / (r[:, None] + r[None, :])
        np.fill_diagonal(d, 9.0)
        return float(d.min())

    assert worst(groups) < 0.5 and worst(spread) >= 0.8 - 1e-9
    # the same shrubs stay whatever order the entries come in; 0 turns the rule off
    again, _ = place.spread_shrubs(groups[::-1], radius, 0.8)
    assert sorted(np.concatenate([g.x for g in again]).tolist()) == sorted(
        np.concatenate([g.x for g in spread]).tolist()
    )
    assert place.spread_shrubs(groups, radius, 0.0) == (groups, 0)


def test_plants_keep_clear_of_a_road_and_a_stream_at_their_real_widths() -> None:
    """The review agent's issue #318: tufts stood in service roads and living streets
    (cleared at a fixed 1.2 m each side) and in streams drawn wider than 2 m."""
    from three_dgeo_tiles.groundcover.stage import PATH_HALF_M, road_half_m, stream_half_m

    widths = {"service": 4.0, "living_street": 5.5, "footway": 1.8}
    assert road_half_m({"class": "service", "width_m": None}, widths, 6.0) == 2.0
    assert road_half_m({"class": "living_street", "width_m": float("nan")}, widths, 6.0) == 2.75
    assert road_half_m({"class": "living_street", "width_m": 7.0}, widths, 6.0) == 3.5  # measured
    assert road_half_m({"class": "footway"}, widths, 6.0) == PATH_HALF_M  # never less
    assert road_half_m({"class": "unknown"}, widths, 6.0) == 3.0
    channel = {"stream": 3.0, "river": 8.0, "ditch": 1.5, "default": 2.0}
    assert stream_half_m("stream", channel) == 1.5 and stream_half_m("river", channel) == 4.0
    assert stream_half_m("ditch", channel) == 1.0 and stream_half_m(None, channel) == 1.0


def test_shrubs_keep_to_the_edges_and_tufts_keep_clear_of_them() -> None:
    """After the first Christchurch pictures: shrubs over a whole park lawn looked
    dropped there, and tussocks stood inside them."""
    known = shrub_entries()
    radius = {n: float(m["size_m"]["radius"]) for n, m in known.items()}
    spec = {"by_land": {"garden": [shrub(model="hebe_box", spacing_m=1.2, clump="group")]}}
    cfg = place.settings({"tufts": {"by_land": {}}, "shrubs": spec})["shrubs"]
    assert cfg["edge_band_m"] == 3.0
    (g,) = place.place_shrubs({"garden": SQUARE}, cfg, hash_of, radius, set(), shapely.Polygon())
    edge = shapely.distance(shapely.points(g.x, g.y), SQUARE.exterior)
    assert len(g) > 20 and float(edge.max()) <= 3.0 + 1e-9
    whole = place.settings({"tufts": {"by_land": {}}, "shrubs": {**spec, "edge_band_m": 0}})
    (w,) = place.place_shrubs(
        {"garden": SQUARE}, whole["shrubs"], hash_of, radius, set(), shapely.Polygon()
    )
    assert len(w) > len(g)
    assert float(shapely.distance(shapely.points(w.x, w.y), SQUARE.exterior).max()) > 3.0
    # a tuft under a shrub goes, the others stay
    tufts = replace(g, model="tussock_silver", x=g.x + 0.05, y=g.y)
    far = replace(g, model="tussock_silver", x=g.x + 500.0, y=g.y)
    kept, dropped = place.clear_of_shrubs([tufts, far], [g], radius)
    assert dropped == len(g) and len(kept) == 1 and np.array_equal(kept[0].x, far.x)
