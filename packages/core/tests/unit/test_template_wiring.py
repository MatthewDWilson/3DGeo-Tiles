"""ADR 0115 step 3: the buildings stage's template buildings for unobserved footprints
(``buildings.stage.pack_template``) and their solid in the city model."""

from __future__ import annotations

import json
import math
from collections import Counter
from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import shapely
from shapely.geometry import Polygon

from three_dgeo_tiles.buildings import templates as tpl
from three_dgeo_tiles.buildings.cityjson import ROOF, WALL
from three_dgeo_tiles.buildings.stage import (
    TEMPLATE_MAX_OVERHANG,
    BuildingsStage,
    pack_template,
)
from three_dgeo_tiles.citymodel import objects
from three_dgeo_tiles.citymodel.cityjson import Vertices
from three_dgeo_tiles.style import Style, load_style

STYLES = Path(__file__).resolve().parents[4] / "styles"
HOUSE = {"storeys": {"1": 0.5, "2": 0.5}, "storey_m": 3.0, "roof_forms": {"gable": 1.0}}
NO_LIDAR: dict[str, Any] = {
    "detached_house": HOUSE,
    "industrial_shed": {"storeys": {"1": 1.0}, "storey_m": 6.0, "roof_forms": {"flat": 1.0}},
}


def _style(tmp_path: Path, **pack: Any) -> Style:
    doc: dict[str, Any] = json.loads((STYLES / "default.json").read_text(encoding="utf-8"))
    doc.update(id="tpl", version="1.0.0", global_seed=7)
    doc["building"] = {**doc["building"], "pack": {"id": "fji-country", **pack}}
    (tmp_path / "schema.json").write_text((STYLES / "schema.json").read_text(encoding="utf-8"))
    p = tmp_path / "style.json"
    p.write_text(json.dumps(doc))
    return load_style(p)


def _row(fp: Polygon, arch: str = "detached_house", conf: float = 0.9) -> dict[str, Any]:
    sc = {"facade_group": "residential", "archetype": arch, "archetype_confidence": conf}
    return {"feature_id": "bldg:t:1", "geometry": fp, "style_choices": json.dumps(sc)}


def _box(w: float, d: float, angle_deg: float = 0.0, x: float = 1000.0) -> Polygon:
    b = shapely.box(-w / 2, -d / 2, w / 2, d / 2)
    return shapely.affinity.translate(shapely.affinity.rotate(b, angle_deg), x, 5000.0)


def _closed(tris: np.ndarray) -> bool:
    """Every edge of the (k, 3, 3) triangles is used once in each direction."""
    keys = np.round(tris, 6)
    edges: Counter[tuple[Any, ...]] = Counter()
    for t in keys:
        for i in range(3):
            edges[(tuple(t[i]), tuple(t[(i + 1) % 3]))] += 1
    return all(edges[(b, a)] == n for (a, b), n in edges.items())


def test_a_rectangular_house_becomes_a_template(tmp_path: Path) -> None:
    style = _style(tmp_path)
    fp = _box(12.0, 8.0, 30.0)
    made = pack_template(style, NO_LIDAR, _row(fp), 10.0, None, "no_building")
    assert made is not None
    mesh, v = made
    assert v["lod"] == "LoD2" and v["height_source"] == "procedural"
    assert "procedural template: gable" in v["reconstruction_method"]
    assert "pack fji-country, no_lidar.detached_house" in v["reconstruction_method"]
    ch = json.loads(v["style_choices"])
    assert ch["roof_form"] == "gable" and ch["storeys"] in (1, 2)
    assert ch["archetype"] == "detached_house"  # earlier choices are kept
    assert set(mesh.kind) == {WALL, ROOF}
    # no neighbours: the eaves are storeys x storey_m above the ground
    walls = mesh.xyz[mesh.tris][mesh.kind == WALL]
    assert walls[..., 2].min() == pytest.approx(10.0)
    t = v["roofer"]["template"]
    assert t["eaves_m"] == pytest.approx(ch["storeys"] * 3.0)
    assert v["roof_elev_max_m"] > 10.0 + t["eaves_m"]
    # the footprint's area is kept, and the roof is closed with the floor
    tris = mesh.xyz[mesh.tris]
    fit = tpl.fit_rectangle(fp)
    assert fit is not None
    floor = fit.scaled_to(fp.area).floor(10.0)
    assert _closed(np.concatenate([tris, floor]))
    assert Polygon(fit.scaled_to(fp.area).corners()).area == pytest.approx(fp.area)


def test_neighbours_set_the_mean_height(tmp_path: Path) -> None:
    style = _style(tmp_path)
    made = pack_template(style, NO_LIDAR, _row(_box(12.0, 8.0)), 0.0, 9.0, "no_building")
    assert made is not None
    _, v = made
    t = v["roofer"]["template"]
    rise = v["roof_elev_max_m"] - t["eaves_m"]
    assert t["eaves_m"] + rise / 2 == pytest.approx(9.0, abs=1e-3)
    assert "the neighbours' median height" in v["reconstruction_method"]


@pytest.mark.parametrize(
    ("fp", "why"),
    [
        (_box(10.0, 10.0).union(_box(10.0, 10.0, x=1009.0)).union(  # an L
            shapely.box(1004, 5005, 1014, 5020)), "rectangularity"),
        (_box(12.0, 8.0).difference(_box(2.0, 2.0)), "not one polygon without holes"),
    ],
)  # fmt: skip
def test_awkward_footprints_stay_flat_blocks(tmp_path: Path, fp: Any, why: str) -> None:
    made = pack_template(_style(tmp_path), NO_LIDAR, _row(fp), 0.0, None, "no_building")
    assert made is not None
    mesh, v = made
    assert v["lod"] == "LoD1" and why in v["reconstruction_method"]
    assert json.loads(v["style_choices"])["roof_form"] == "flat"
    assert "roofer" not in v
    assert mesh.xyz[:, 2].max() == pytest.approx(v["height_m"])


def test_overhang_above_the_cap_keeps_a_flat_block(tmp_path: Path) -> None:
    # a trapezoid fills 0.875 of its rectangle (above 0.85), but the scaled rectangle
    # stands well off its slanted side
    fp = Polygon([(0, 0), (20, 0), (20, 10), (5, 10)])
    fit = tpl.fit_rectangle(fp)
    assert fit is not None and fit.rectangularity >= tpl.MIN_RECTANGULARITY
    assert fit.scaled_to(fp.area).overhang(fp) > TEMPLATE_MAX_OVERHANG
    made = pack_template(_style(tmp_path), NO_LIDAR, _row(fp), 0.0, None, "no_building")
    assert made is not None and "overhang" in made[1]["reconstruction_method"]


def test_a_flat_form_and_the_class_lookup(tmp_path: Path) -> None:
    style = _style(tmp_path)
    shed = pack_template(style, NO_LIDAR, _row(_box(30, 20), "industrial_shed"), 0.0, None, "x")
    assert shed is not None and shed[1]["lod"] == "LoD1"
    assert shed[1]["height_m"] == pytest.approx(6.0)
    # a confident archetype the pack does not list keeps the block, even when the pack
    # lists its facade group
    assert (
        pack_template(style, {"residential": HOUSE}, _row(_box(12, 8), "tower"), 0.0, None, "x")
        is None
    )
    # below the confidence threshold, the facade group decides; no entry -> None
    low = _row(_box(12, 8), conf=0.01)
    assert pack_template(style, NO_LIDAR, low, 0.0, None, "x") is None
    assert pack_template(style, {"residential": HOUSE}, low, 0.0, None, "x") is not None
    assert pack_template(style, NO_LIDAR, _row(_box(12, 8), "tower"), 0.0, None, "x") is None


def test_draws_use_their_own_streams(tmp_path: Path) -> None:
    """Storeys and form come from the named sub-streams, so the same feature gives the
    same building in every run, and the feature's own stream is not used."""
    style = _style(tmp_path)
    a = pack_template(style, NO_LIDAR, _row(_box(12, 8)), 0.0, None, "x")
    b = pack_template(style, NO_LIDAR, _row(_box(12, 8)), 0.0, None, "x")
    assert a is not None and b is not None and a[1] == b[1]
    draw = tpl.draw_no_lidar(
        HOUSE, style.rng("bldg:t:1/pack-storeys"), style.rng("bldg:t:1/pack-roof-form")
    )
    assert json.loads(a[1]["style_choices"])["storeys"] == draw.storeys
    assert a[1]["roofer"]["template"]["pitch_deg"] == draw.pitch_deg


def test_the_city_model_rebuilds_a_closed_lod2_solid(tmp_path: Path) -> None:
    fp = _box(12.0, 8.0, 30.0)
    made = pack_template(_style(tmp_path), NO_LIDAR, _row(fp), 10.0, None, "no_building")
    assert made is not None
    row = {**_row(fp), **made[1], "base_elev_m": 10.0}
    row["reconstruction_params"] = json.dumps(row.pop("roofer"), sort_keys=True)
    vx = Vertices((0.0, 0.0, 0.0))
    g = objects.template_solid(row, vx)
    assert g is not None and g["type"] == "Solid" and g["lod"] == "2"
    shell = g["boundaries"][0]
    kinds = g["semantics"]["values"][0]
    assert kinds[0] == 0 and kinds.count(0) == 1 and len(shell) == len(made[0].tris) + 1
    edges: Counter[tuple[int, int]] = Counter()
    for srf in shell:
        ring = srf[0]
        for i in range(len(ring)):
            edges[(ring[i], ring[(i + 1) % len(ring)])] += 1
    assert all(edges[(b, a)] == n for (a, b), n in edges.items())  # closed, consistent
    floor = vx.coords(shell[0][0])
    assert np.allclose(floor[:, 2], 10.0)
    x, y = floor[:, 0], floor[:, 1]
    assert np.sum(x * np.roll(y, -1) - np.roll(x, -1) * y) < 0  # clockwise: faces down
    assert objects.template_solid({**row, "reconstruction_params": None}, vx) is None


def test_fingerprint_gains_the_template_settings_with_a_pack(tmp_path: Path) -> None:
    ctx = SimpleNamespace(style=_style(tmp_path), config={"buildings": {}})
    extra = BuildingsStage().extra_fingerprint(ctx)  # type: ignore[arg-type]
    assert extra is not None
    assert extra["building_templates"]["max_overhang"] == TEMPLATE_MAX_OVERHANG


def test_a_deep_footprint_gets_a_lower_pitch_and_says_so(tmp_path: Path) -> None:
    """A 40 m deep house template keeps its form with the ridge 6 m above the eaves
    (P2-57 follow-up); ``roof_pitch_fitted`` records it, and a shallow one is unchanged."""
    from three_dgeo_tiles.buildings import templates as tp

    style = _style(tmp_path)
    nl = {"detached_house": {**HOUSE, "roof_forms": {"gable": 1.0}, "pitch_deg": [40.0, 40.0]}}
    made = pack_template(style, nl, _row(_box(60.0, 40.0)), 0.0, None, "no_building")
    assert made is not None
    _mesh, values = made
    sc = json.loads(values["style_choices"])
    assert sc["roof_pitch_fitted"] is True and sc["roof_form"] == "gable"
    assert sc["roof_pitch_deg"] == pytest.approx(math.degrees(math.atan(6.0 / 20.0)), abs=1e-3)
    rise = values["roof_elev_max_m"] - values["roofer"]["template"]["eaves_m"]
    assert rise == pytest.approx(tp.MAX_RIDGE_RISE_M, abs=1e-6)
    assert "lowered from 40°" in values["reconstruction_method"]
    small = pack_template(style, nl, _row(_box(12.0, 8.0)), 0.0, None, "no_building")
    assert small is not None and "roof_pitch_fitted" not in json.loads(small[1]["style_choices"])


def test_a_class_with_a_higher_ridge_cap_keeps_its_steep_roof(tmp_path: Path) -> None:
    """``no_lidar.<class>.max_ridge_rise_m`` (ADR 0115 ridge cap): a big farmhouse whose
    pack allows a 14 m rise keeps its 40° roof on a 30 m deep footprint."""
    style = _style(tmp_path)
    house = {**HOUSE, "roof_forms": {"gable": 1.0}, "pitch_deg": [40.0, 40.0]}
    fp = _row(_box(40.0, 30.0))
    capped = pack_template(style, {"detached_house": house}, fp, 0.0, None, "no_building")
    kept = pack_template(
        style, {"detached_house": {**house, "max_ridge_rise_m": 14.0}}, fp, 0.0, None, "no_building"
    )
    assert capped is not None and kept is not None
    assert json.loads(capped[1]["style_choices"])["roof_pitch_fitted"] is True
    sc = json.loads(kept[1]["style_choices"])
    assert "roof_pitch_fitted" not in sc and sc["roof_pitch_deg"] == pytest.approx(40.0)


def _looked(fp: Polygon, look: str = "fji-corrugated-iron-house") -> dict[str, Any]:
    row = _row(fp)
    sc = {**json.loads(row["style_choices"]), "look": look}
    return {**row, "style_choices": json.dumps(sc)}


def test_the_roof_overhangs_by_the_looks_eaves_except_at_a_party_wall(tmp_path: Path) -> None:
    """ADR 0115 amendment: eaves and verges past the walls; the solid stays closed."""
    style = _style(tmp_path)
    fp = _box(12.0, 8.0)
    made = pack_template(style, NO_LIDAR, _looked(fp), 10.0, None, "no_building")
    assert made is not None
    mesh, values = made
    t = values["roofer"]["template"]
    assert t["overhang_kinds"] == ["eaves", "verge", "eaves", "verge"]
    assert t["overhang_m"] == [0.4, 0.4, 0.4, 0.4]  # the look's roof.eaves_m
    xs = mesh.xyz[:, 0]
    assert xs.max() - xs.min() == pytest.approx(12.8, abs=1e-6)
    roof = mesh.xyz[mesh.tris[mesh.kind == ROOF]]
    assert roof[..., 2].min() < 10.0 + 6.0  # the eaves drop below the wall top (6 m eaves)
    # a neighbour against the east wall: no overhang there
    east = _box(6.0, 8.0, x=1009.0)
    party = pack_template(style, NO_LIDAR, _looked(fp), 10.0, None, "no_building", east)
    assert party is not None
    pt = party[1]["roofer"]["template"]
    assert pt["overhang_kinds"][1] == "party" and pt["overhang_m"][1] == 0.0
    assert party[0].xyz[:, 0].max() == pytest.approx(1006.0, abs=1e-6)
    # a look without eaves (0.0) adds nothing
    none = pack_template(
        style, NO_LIDAR, _looked(fp, "fji-town-shop-with-awning"), 10.0, None, "no_building"
    )
    assert none is not None and none[1]["roofer"]["template"]["overhang_kinds"] == ["none"] * 4
