# SPDX-License-Identifier: AGPL-3.0-or-later
"""Overhead wires between mapped poles (ADR 0123)."""

from __future__ import annotations

import itertools

import numpy as np
import pytest
from shapely.geometry import LineString, box

from three_dgeo_tiles.furniture import wires

POLES = [(0.0, 0.0), (40.0, 0.0), (80.0, 0.5), (80.0, 40.0)]
AOI = box(-10, -10, 200, 200)


def _line(rec_id: str, coords: list[tuple[float, float]], cls: str = "minor_line") -> dict:
    return {"id": rec_id, "class": cls, "geometry": LineString(coords)}


def test_spans_join_only_placed_poles() -> None:
    recs = [
        # the third vertex is 0.5 m from its pole; the last has no pole
        _line("b", [(0, 0), (40, 0), (80, 0), (160, 0)]),
        _line("a", [(80, 0.5), (80, 40)]),
        _line("c", [(0, 0), (40, 0)]),  # the same pair again
        _line("d", [(0, 0), (80, 40)], cls="power_line"),  # a class the style left out
    ]
    got = wires.spans(recs, {}, POLES, AOI)
    assert [(s.feature_id, s.a, s.b) for s in got] == [
        ("furniture:overture:a:0", 2, 3),
        ("furniture:overture:b:0", 0, 1),
        ("furniture:overture:b:1", 1, 2),
    ]
    assert got[1].length_m == pytest.approx(40.0) and got[1].source_record_id == "b"
    assert wires.spans(recs, {"max_span_m": 30}, POLES, AOI) == []
    assert wires.spans(recs, {}, [], AOI) == []
    assert wires.spans(recs, {}, POLES, box(0, -5, 45, 5))[0].feature_id.endswith("b:0")
    both = wires.spans(recs, {"classes": ["minor_line", "power_line"]}, POLES, AOI)
    assert len(both) == 4


def test_conductors_hang_between_the_same_insulators() -> None:
    recs = [_line("b", [(0, 0), (40, 0), (80, 0.5)]), _line("a", [(80, 0.5), (80, 40)])]
    got = wires.spans(recs, {}, POLES, AOI)
    tangents = wires.pole_tangents(got, POLES)
    assert tangents[0] == pytest.approx((1.0, 0.0))
    # the corner pole's cross-arm stands across the mean of its two spans
    assert tangents[2][0] == pytest.approx(tangents[2][1], abs=0.02)
    ground = [10.0, 12.0, 12.0, 12.0]
    span = next(s for s in got if s.feature_id.endswith("b:0"))
    lines = wires.centrelines(span, POLES, ground, tangents, {"sag": 0.025, "segments": 8})
    assert len(lines) == len(wires.ARM_M) and all(ln.shape == (9, 3) for ln in lines)
    mid = lines[1]
    assert mid[0] == pytest.approx([0.0, 0.0, 10.0 + wires.ATTACH_M])
    assert mid[-1] == pytest.approx([40.0, 0.0, 12.0 + wires.ATTACH_M])
    # the middle hangs 2.5% of the wire's length below the straight line
    assert mid[4, 2] == pytest.approx(11.0 + wires.ATTACH_M - 0.025 * np.hypot(40, 2), abs=1e-6)
    # the outer wires start 1 m either side, on the cross-arm, and never cross
    assert abs(lines[0][0, 1]) == pytest.approx(1.0) and lines[0][0, 0] == pytest.approx(0.0)
    assert np.sign(lines[0][0, 1]) == np.sign(lines[0][-1, 1]) != np.sign(lines[2][0, 1])


def test_tubes_are_closed_thin_and_face_outwards() -> None:
    line = np.array([[0.0, 5.0, 0.0], [10.0, 4.0, 0.0], [20.0, 5.0, 3.0]])
    pos, nrm, idx = wires.tubes([line, line + np.array([0.0, 0.0, 1.0])], 0.04)
    quads = 2 * 2 * wires.SIDES  # two wires of two pieces
    rings = 2 * 3 * wires.SIDES  # two wires of three points
    assert pos.shape == nrm.shape == (rings, 3) and idx.shape == (6 * quads,)
    assert pos.dtype == np.float32 and idx.dtype == np.uint32
    assert np.allclose(np.linalg.norm(nrm, axis=1), 1.0, atol=1e-5)
    # every triangle faces away from the wire, as its vertices' normals do
    a, b, c = (pos[idx[k::3]].astype(np.float64) for k in range(3))
    face = np.cross(b - a, c - a)
    for k in range(3):
        assert (np.einsum("ij,ij->i", face, nrm[idx[k::3]]) > 0).all()
    # every vertex of the first tube is the wire's radius from its centreline
    first = pos[: rings // 2].astype(np.float64)
    d = np.min(
        [np.linalg.norm(np.cross(first - p, q - p), axis=1) / np.linalg.norm(q - p)
         for p, q in itertools.pairwise(line)],
        axis=0,
    )  # fmt: skip
    assert d.max() < 0.03
    empty = wires.tubes([], 0.04)
    assert empty[0].shape == (0, 3) and empty[2].shape == (0,)


def test_style_schema_checks_wires_and_no_style_sets_them() -> None:
    import json

    import jsonschema

    from three_dgeo_tiles.style import default_style_path

    styles = default_style_path().parent
    schema = json.loads((styles / "schema.json").read_text())
    for path in sorted(styles.glob("*.json")):
        if path.name != "schema.json":
            assert "wires" not in json.loads(path.read_text()).get("furniture", {}), path.name
    doc = json.loads(default_style_path().read_text())
    doc["furniture"] = {
        "roughness": 0.7,
        "classes": {"power_pole": "power_pole"},
        "max_move_m": 6.0,
        "face_road_within_m": 15.0,
        "wires": {},
    }
    jsonschema.validate(doc, schema)
    doc["furniture"]["wires"] = {"classes": ["minor_line", "power_line"], "sag": 0.03}
    jsonschema.validate(doc, schema)
    for bad in ({"classes": []}, {"classes": ["cable"]}, {"sag": 0.5}, {"width_m": 0}, {"x": 1}):
        doc["furniture"]["wires"] = bad
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(doc, schema)


def test_a_plain_mesh_is_written_beside_the_instances(tmp_path) -> None:  # type: ignore[no-untyped-def]
    import json
    import struct

    from three_dgeo_tiles.furniture import models as fm
    from three_dgeo_tiles.vegetation import instancing as inst

    lib = inst.write_library(
        [fm.GENERATED_MODELS["power_pole"]()], tmp_path / "lib", fm.LIBRARY_VERSION,
        library_id=fm.LIBRARY_ID,
    )  # fmt: skip
    rows = [{"feature_id": f"f{k}", "feature_type": "furniture"} for k in range(3)]
    places = [
        inst.Placement("power_pole", (x, 0.0, 0.0), 0.0, (1.0, 1.0, 1.0), k)
        for k, x in enumerate((0.0, 40.0))
    ]
    line = np.array([[0.0, 8.5, 0.0], [20.0, 7.5, 0.0], [40.0, 8.5, 0.0]])
    pos, nrm, idx = wires.tubes([line], 0.04)
    mesh = inst.PlainMesh("wires", "wire", pos, nrm, idx, np.full(len(pos), 2, np.float32))
    kw = {"library_uri": "lib/", "materials": fm.MATERIALS}

    def read(name: str, **more):  # type: ignore[no-untyped-def]
        box, _size = inst.instanced_glb(tmp_path / name, places, rows, lib, **kw, **more)
        data = (tmp_path / name).read_bytes()
        n = struct.unpack_from("<I", data, 12)[0]
        return json.loads(data[20 : 20 + n]), box, data

    base, box0, bytes0 = read("a.glb")
    assert read("b.glb", plain=())[2] == bytes0  # nothing to add: the same bytes
    doc, box1, _ = read("c.glb", plain=[mesh])
    assert "EXT_mesh_features" in doc["extensionsUsed"]
    assert "EXT_mesh_features" not in base["extensionsUsed"]
    node = doc["nodes"][-1]
    assert node["name"] == "wires" and "extensions" not in node
    prim = doc["meshes"][node["mesh"]]["primitives"][0]
    assert set(prim["attributes"]) == {"POSITION", "NORMAL", "_FEATURE_ID_0"}
    ids = prim["extensions"]["EXT_mesh_features"]["featureIds"][0]
    # the count is of the distinct ids in the mesh, not of the table's rows
    assert ids == {"featureCount": 1, "attribute": 0, "propertyTable": 0}
    outside = inst.PlainMesh("wires", "wire", pos, nrm, idx, np.full(len(pos), 3, np.float32))
    with pytest.raises(ValueError, match="outside the property table"):
        read("d.glb", plain=[outside])
    assert doc["materials"][prim["material"]]["name"] == "wire"
    assert doc["accessors"][prim["indices"]]["count"] == len(idx)
    assert len(doc["nodes"]) == len(base["nodes"]) + 1
    assert box1.max[0] >= box0.max[0] and box1.min[2] <= box0.min[2] + 1e-6
