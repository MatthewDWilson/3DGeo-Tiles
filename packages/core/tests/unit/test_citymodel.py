# SPDX-License-Identifier: AGPL-3.0-or-later
"""City model writer pieces (ADR 0053, ADR 0054), on synthetic data."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.citymodel import cityjson, objects
from three_dgeo_tiles.citymodel.stage import settings, summarise, validity_attributes
from three_dgeo_tiles.citymodel.tools import errors_by_geometry
from three_dgeo_tiles.pipeline.runner import StageError


def test_vertices_quantise_and_dedupe() -> None:
    vx = cityjson.Vertices((1000.0, 2000.0, -100.0))
    a = vx.add(1000.0004, 2000.0, 0.0)
    b = vx.add(1000.0, 2000.0004, 0.0)  # the same vertex at 1 mm
    assert a == b
    assert vx.items[a] == (0, 0, 100000)
    ring = vx.ring([(1000, 2000, 0), (1000.0001, 2000, 0), (1001, 2000, 0), (1000, 2000, 0)])
    assert ring == [a, 1]  # consecutive duplicate and closing repeat dropped


def test_materials_dedupe_by_colour() -> None:
    m = cityjson.Materials()
    assert m.add(None) is None
    assert m.add("#FF8000") == 0
    assert m.add("#ff8000") == 0
    assert m.add("#000000") == 1
    assert m.items[0]["diffuseColor"] == [1.0, round(128 / 255, 4), 0.0]


def test_paint_roof_wall_ground() -> None:
    vx = cityjson.Vertices((0.0, 0.0, 0.0))
    g = objects.extrusion(shapely.box(0, 0, 10, 10), 0.0, 5.0, vx)
    cityjson.paint(g, 3, 7)
    vals = g["material"][cityjson.THEME]["values"][0]
    assert vals[:2] == [None, 3]  # ground none, roof
    assert set(vals[2:]) == {7}  # walls


def test_ncname_is_reversible_and_safe() -> None:
    fid = "bldg:overture:01_ab/3"
    out = cityjson.ncname(fid)
    assert out == "bldg_x003A_overture_x003A_01_x005F_ab_x002F_3"
    assert all(c.isalnum() or c in "._-" for c in out)
    with pytest.raises(ValueError):
        cityjson.ncname("1abc")


def test_crs_codes() -> None:
    assert cityjson.crs_code(2169, 5774) == 9897  # Luxembourg: LUREF + NG95
    assert cityjson.crs_code(2193, 7839) == 11460  # NZTM + NZVD2016 (EPSG 12, PROJ 9.9)
    assert cityjson.crs_code(2056, 5729) == 2056  # LV95 + LN02: no compound code


def test_extrusion_closed_solid_with_hole() -> None:
    vx = cityjson.Vertices((0.0, 0.0, 0.0))
    poly = shapely.box(0, 0, 10, 10).difference(shapely.box(4, 4, 6, 6))
    g = objects.extrusion(poly, 1.0, 4.0, vx, "1.2")
    shell = g["boundaries"][0]
    assert g["lod"] == "1.2"
    assert len(shell) == 2 + 4 + 4  # ground, roof, outer and inner walls
    assert len(shell[0]) == 2  # ground with its hole
    assert len(g["semantics"]["values"][0]) == len(shell)
    # every edge is used exactly twice, in opposite directions: closed and oriented
    edges: dict[tuple[int, int], int] = {}
    for srf in shell:
        for ring in srf:
            for i, a in enumerate(ring):
                e = (a, ring[(i + 1) % len(ring)])
                edges[e] = edges.get(e, 0) + 1
    assert all(edges.get((b, a)) == 1 for (a, b) in edges)


def test_slivers() -> None:
    t = np.array(
        [
            [[0, 0, 0], [10, 0, 0], [0, 10, 0]],  # a real triangle
            [[0, 0, 0], [10, 0, 0], [5, 0.0001, 0]],  # 0.1 mm high: a line
            [[0, 0, 0], [0, 0, 0], [0, 0, 0]],
        ],
        dtype=np.float64,
    )
    assert objects.slivers(t).tolist() == [False, True, True]


def test_clean_footprint_drops_slivers_and_small_parts() -> None:
    fp = shapely.union_all(
        [
            shapely.box(0, 0, 10, 10),
            shapely.box(10, 0, 10.0004, 10),
            shapely.box(20, 20, 20.5, 20.5),
        ]
    )
    parts = objects.clean_footprint(fp)
    assert len(parts) == 1
    assert parts[0].area == pytest.approx(100.0, abs=0.1)


def test_water_body_repairs_invalid_polygon() -> None:
    bowtie = shapely.Polygon([(0, 0), (10, 10), (10, 0), (0, 10)])
    assert not bowtie.is_valid
    row: dict[str, Any] = {
        "feature_id": "water:overture:x",
        "geometry": bowtie,
        "water_level_m": 2.0,
        "reconstruction_params": json.dumps({"surface_offset_m": 0.05}),
        "class": "pond",
    }
    vx = cityjson.Vertices((0.0, 0.0, 0.0))
    obj = objects.water_body(row, vx)
    assert obj is not None
    g = obj["geometry"][0]
    assert len(g["boundaries"]) == 2  # two triangles
    assert {vx.items[i][2] for s in g["boundaries"] for r in s for i in r} == {2050}
    assert obj["attributes"]["class"] == "pond"
    assert objects.water_body({**row, "water_level_m": float("nan")}, vx) is None


def test_attributes() -> None:
    row = {
        "feature_id": "bldg:x:1",
        "height_m": np.float64(3.14159),
        "height_source": "procedural",
        "lod": "LoD1",
        "fallback_reason": None,
        "licence_refs": json.dumps(["a", "b"]),
        "synthetic_appearance": np.int64(1),
    }
    a = objects.attributes(row)
    assert a == {
        "feature_id": "bldg:x:1",
        "height_m": 3.142,
        "height_source": "procedural",
        "lod": "LoD1",
        "synthetic_appearance": 1,
        "licence_refs": ["a", "b"],
        "procedural": True,
    }


def test_roofer_solid_snaps_floor_and_drops_collapsed_walls() -> None:
    v = np.array(
        [[0, 0, 0.0], [1, 0, 0.005], [1, 1, 0.0], [0, 1, 0.0], [0, 0, 3.0], [1, 0, 3.0]],
        dtype=np.float64,
    )
    g = {
        "type": "Solid",
        "lod": "2.2",
        "boundaries": [[[[3, 2, 1, 0]], [[0, 1, 5, 4]], [[0, 1, 1]]]],
        "semantics": {
            "surfaces": [{"type": "GroundSurface", "rf_x": 1}, {"type": "WallSurface"}],
            "values": [[0, 1, 1]],
        },
    }
    vx = cityjson.Vertices((0.0, 0.0, 0.0))
    out = objects.roofer_solid(v, g, -0.5, vx)
    assert out is not None
    assert len(out["boundaries"][0]) == 2  # the degenerate surface is dropped
    assert out["semantics"]["values"] == [[0, 1]]
    assert "rf_x" not in out["semantics"]["surfaces"][0]
    floor = {vx.items[i][2] for i in out["boundaries"][0][0][0]}
    assert floor == {-500}  # every floor vertex (within 1 cm) at base


def test_errors_by_geometry() -> None:
    report = {
        "features": [
            {
                "id": "b1",
                "validity": False,
                "errors": [
                    {"code": 203, "id": "coid=b1|geom=1|shell=0|face=2"},
                    {"code": 104, "id": "coid=b1|geom=1|shell=0|face=3"},
                    {"code": 203, "id": "coid=b1|geom=1|shell=0|face=4"},
                ],
            },
            {"id": "b2", "validity": True, "errors": []},
        ]
    }
    assert errors_by_geometry(report) == {"b1": {1: [104, 203]}}


def _bldg(lods: list[str]) -> dict[str, Any]:
    return {"type": "Building", "attributes": {}, "geometry": [{"lod": x} for x in lods]}


def test_validity_attributes_option_a() -> None:
    doc = {
        "CityObjects": {
            "ok": _bldg(["1.2", "2.2"]),
            "bad22": _bldg(["1.2", "2.2"]),
            "both": _bldg(["1.2", "2.2"]),
            "lod1": _bldg(["1"]),
            "w": {"type": "WaterBody", "geometry": [{"lod": "1"}]},
        }
    }
    counts = validity_attributes(doc, {"bad22": {1: [203]}, "both": {0: [101], 1: [104, 203]}})
    objs = doc["CityObjects"]
    assert objs["ok"]["attributes"] == {"lod22_valid": True, "lod12_valid": True}
    assert objs["bad22"]["attributes"] == {
        "lod22_valid": False,
        "lod22_val3dity_errors": "203",
        "lod12_valid": True,
    }
    assert objs["both"]["attributes"]["lod12_val3dity_errors"] == "101"
    assert objs["lod1"]["attributes"] == {}
    assert "attributes" not in objs["w"]
    assert counts == {
        "lod22_invalid": 2,
        "lod22_invalid_lod12_valid": 1,
        "lod22_invalid_lod12_invalid": 1,
        "lod12_invalid": 1,
    }


def test_summarise_fails_on_invalid_water_or_schema() -> None:
    tile = {
        "bytes": 10,
        "val3dity": {
            "objects": {"Building": 4, "WaterBody": 1},
            "invalid": {"Building": 1, "WaterBody": 1},
            "codes": {"Building:203": 1, "WaterBody:303": 1},
            "invalid_ids": ["b"],
        },
        "validity": {"lod22_invalid": 1},
        "cjval": {"valid": False, "warnings": False},
    }
    qa = summarise({}, {"tile/1_2": tile}, {"xml": False, "validity": True})
    assert qa["summary"]["citymodel_status"] == "fail"
    assert qa["summary"]["citymodel_buildings_invalid_share"] == 0.25
    assert any("WaterBody" in f for f in qa["failures"])
    assert any("cjval" in f for f in qa["failures"])
    ok = {**tile, "val3dity": {**tile["val3dity"], "invalid": {"Building": 1}}}
    ok["cjval"] = {"valid": True, "warnings": False}
    qa = summarise({}, {"tile/1_2": ok}, {"xml": False, "validity": True})
    assert qa["summary"]["citymodel_status"] == "pass"  # invalid buildings are flagged only


def test_settings() -> None:
    assert settings({})["enabled"] is False
    assert settings({"citymodel": {"enabled": True}})["layers"] == ["buildings", "water", "terrain"]
    with pytest.raises(StageError):
        settings({"citymodel": {"layers": ["roads"]}})


def test_document_is_deterministic(tmp_path: Path) -> None:
    def build() -> str:
        vx = cityjson.Vertices((0.0, 0.0, -100.0))
        mats = cityjson.Materials()
        objs = {}
        for fid in ("bldg:b", "bldg:a"):
            g = objects.extrusion(shapely.box(0, 0, 5, 5), 0, 3, vx)
            cityjson.paint(g, mats.add("#aa0000"), mats.add("#00aa00"))
            objs[fid] = {"type": "Building", "attributes": {"feature_id": fid}, "geometry": [g]}
        doc = cityjson.document(
            objs, vx, mats, identifier="x", title="t", hcrs=2193, vcrs=7839, sources=[]
        )
        path = tmp_path / "a.city.json"
        cityjson.write(doc, path)
        return path.read_text()

    a = build()
    assert a == build()
    doc = json.loads(a)
    assert list(doc["CityObjects"]) == ["bldg:a", "bldg:b"]
    assert doc["metadata"]["referenceSystem"].endswith("/EPSG/0/11460")
    assert doc["+verticalReferenceSystem"].endswith("/EPSG/0/7839")
    assert doc["extensions"]["3DGeoTiles"]["version"] == "1.0"
    assert doc["appearance"]["default-theme-material"] == cityjson.THEME


def test_palette_reduces_and_remaps() -> None:
    vx = cityjson.Vertices((0.0, 0.0, 0.0))
    mats = cityjson.Materials()
    objs = {}
    rng = np.random.default_rng(0)
    for i in range(300):
        g = objects.extrusion(shapely.box(i, 0, i + 0.5, 0.5), 0, 3, vx)
        r, gg, b = (int(x) for x in rng.integers(0, 256, 3))
        cityjson.paint(g, mats.add(f"#{r:02x}{gg:02x}{b:02x}"), mats.add("#808080"))
        objs[f"bldg:{i:03d}"] = {"type": "Building", "geometry": [g]}
    doc = cityjson.document(
        objs, vx, mats, identifier="x", title="t", hcrs=2193, vcrs=7839, sources=[]
    )
    out = cityjson.palette(doc, 64)
    assert out["before"] == 301 and out["after"] <= 64
    n = len(doc["appearance"]["materials"])
    vals = [
        v
        for o in doc["CityObjects"].values()
        for g in o["geometry"]
        for shell in g["material"][cityjson.THEME]["values"]
        for v in shell
    ]
    assert {v for v in vals if v is not None} <= set(range(n))
    assert None in vals  # ground surfaces stay unpainted
    assert cityjson.palette(doc, 64)["after"] == n  # already small enough: unchanged
