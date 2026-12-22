# SPDX-License-Identifier: AGPL-3.0-or-later
"""Seasons for the far vegetation (ADR 0095): the season code on mid-canopy vertices
and merged trees, and the second feature-ID set on every vegetation primitive."""

from __future__ import annotations

import json
import struct
from pathlib import Path
from typing import Any

import numpy as np

from three_dgeo_tiles.vegetation import instancing, phenology
from three_dgeo_tiles.vegetation.stage import season_codes_at

ACER = phenology.code("acer-red-orange", 2)
QUERCUS = phenology.code("quercus-red-oak", -3)


def test_label_is_the_instanced_label() -> None:
    assert phenology.LABEL == instancing.PHENOLOGY_LABEL


def test_vertex_takes_the_nearest_crown_that_reaches_it() -> None:
    trees = [(0.0, 0.0, 4.0, ACER), (10.0, 0.0, 3.0, QUERCUS), (30.0, 0.0, 5.0, 0)]
    pts = [(1.0, 1.0), (8.5, 0.0), (4.6, 0.0), (20.0, 0.0), (29.0, 0.0), (60.0, 0.0)]
    got = season_codes_at(trees, pts, 2.0).tolist()
    # in the maple's crown; the oak's; between them, nearer the maple and within its
    # crown plus half a step (4 + 1); out of reach of any crown; the evergreen; nothing
    assert got == [ACER, QUERCUS, ACER, 0, 0, 0]
    assert season_codes_at([], pts, 2.0).tolist() == [0] * len(pts)


def _doc(path: Path) -> dict[str, Any]:
    b = path.read_bytes()
    n = struct.unpack("<I", b[12:16])[0]
    return dict(json.loads(b[20 : 20 + n]))


def _sets(path: Path) -> list[list[dict[str, Any]]]:
    doc = _doc(path)
    return [
        p["extensions"]["EXT_mesh_features"]["featureIds"]
        for m in doc["meshes"]
        for p in m["primitives"]
    ]


def test_surface_glb_gives_every_primitive_the_set(tmp_path: Path) -> None:
    from three_dgeo_tiles.crs import make_anchor, vertical_transformer
    from three_dgeo_tiles.gltf.writer import MaterialSpec
    from three_dgeo_tiles.surfaces import FeatureMesh, hex_rgba, surface_glb

    x0, y0 = 1571840.0, 5196544.0
    tr = vertical_transformer()
    anchor = make_anchor(x0, y0, tr)
    tri = np.array([[0, 1, 2]])

    def piece(fid: str, dx: float, codes: list[int] | None, mat: MaterialSpec | None = None):
        xyz = np.array([[x0 + dx, y0, 5.0], [x0 + dx + 4, y0, 5.0], [x0 + dx, y0 + 4, 5.0]])
        return FeatureMesh(
            {"feature_id": fid, "feature_type": "tree"}, xyz, tri, hex_rgba("#406030"),
            material=mat, season_codes=None if codes is None else np.asarray(codes),
        )  # fmt: skip

    base = MaterialSpec("vegetation", roughness=0.9)
    other = MaterialSpec("vegetation-2", roughness=0.8)
    items = [piece("a", 0, [ACER, ACER, 0]), piece("b", 10, None, other)]
    plain, seasonal = tmp_path / "plain.glb", tmp_path / "seasonal.glb"
    surface_glb(plain, items, anchor, tr, base, "vegetation", ["feature_id"])
    surface_glb(seasonal, items, anchor, tr, base, "vegetation", ["feature_id"],
                extra_label=phenology.LABEL, extra_table=phenology.season_table,
                schema=phenology.season_schema())  # fmt: skip
    assert all(len(s) == 1 for s in _sets(plain))
    assert _doc(plain)["extensions"]["EXT_structural_metadata"]["schema"]["version"] == "1.4.0"
    sets = _sets(seasonal)
    assert len(sets) == 2
    for s in sets:  # both primitives, the one without codes too (zeros)
        assert s[1]["label"] == phenology.LABEL and s[1]["attribute"] == 1
        assert s[1]["propertyTable"] == 1  # Cesium needs one (ADR 0095)
    assert [s[1]["featureCount"] for s in sets] == [2, 1]
    meta = _doc(seasonal)["extensions"]["EXT_structural_metadata"]
    assert meta["schema"]["version"] == "1.5.0" and "phenology" in meta["schema"]["classes"]
    table = meta["propertyTables"][1]
    assert table["class"] == "phenology" and table["count"] == ACER + 1
    from three_dgeo_tiles.validator import run_validator, validator_main

    if validator_main() is not None:
        assert run_validator(seasonal, content=True)["numErrors"] == 0


def test_season_table_decodes_each_code() -> None:
    import numpy as np

    t = phenology.season_table(QUERCUS)
    assert t.count == QUERCUS + 1 and t.class_name == "phenology"
    cols = {c.name: c for c in t.columns}
    prof = np.frombuffer(cols["profile"].values, dtype="u1")
    jit = np.frombuffer(cols["jitter_days"].values, dtype="i1")
    for c in (0, ACER, QUERCUS):
        pid, j = phenology.decode(c)
        want = 0 if pid is None else phenology.profile_ids().index(pid) + 1
        assert (prof[c], jit[c]) == (want, j)
