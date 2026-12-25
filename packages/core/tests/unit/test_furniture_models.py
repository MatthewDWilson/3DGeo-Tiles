# SPDX-License-Identifier: AGPL-3.0-or-later
"""The furniture library's models and folder (ADR 0112)."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path

import numpy as np
import pytest

from three_dgeo_tiles.furniture import models as fm
from three_dgeo_tiles.vegetation import instancing as inst

LIB = fm.LIBRARY_DIR


def _json(name: str) -> dict:
    return json.loads((LIB / name).read_text(encoding="utf-8"))


def test_folder_holds_the_library() -> None:
    for name in (
        "VERSION", "README.md", "CHANGELOG.md", "LICENCE.md",
        "models.json", "catalogue.json", "library.lock",
    ):  # fmt: skip
        assert (LIB / name).is_file(), name
    lock = _json("library.lock")
    assert lock["library"] == fm.LIBRARY_ID == "furniture"
    assert lock["version"] == fm.LIBRARY_VERSION
    assert f"## [{fm.LIBRARY_VERSION}]" in (LIB / "CHANGELOG.md").read_text(encoding="utf-8")
    assert fm.LIBRARY_ID != inst.LIBRARY_ID


def test_models_table_catalogue_and_generators_agree() -> None:
    names = set(fm.GENERATED_MODELS)
    assert set(fm.model_table()) == names == set(_json("catalogue.json")["models"])
    assert {f"{n}.bin" for n in names} == set(_json("library.lock")["files"])


@pytest.mark.parametrize("name", sorted(fm.GENERATED_MODELS))
def test_model(name: str) -> None:
    m = fm.GENERATED_MODELS[name]()
    row, cat = fm.model_table()[name], _json("catalogue.json")["models"][name]
    assert m.name == name and m.licence == fm.MODEL_LICENCE
    assert 0 < m.triangles <= row["triangle_budget"]
    lo, hi = m.bounds
    assert lo[1] == pytest.approx(0.0, abs=1e-6)  # it stands on the ground
    assert abs(lo[0] + hi[0]) < 0.6 and lo[2] <= 0.0 <= hi[2]  # near the origin
    assert cat["triangles"] == m.triangles
    assert cat["height_m"] == pytest.approx(float(hi[1]), abs=0.006)
    assert cat["class"] == row["class"] and cat["variant"] == row["variant"]
    assert cat["materials"] == [p.name for p in m.parts]
    for p in m.parts:
        assert p.name in fm.MATERIALS and fm.MATERIALS[p.name]["texture"] is None
        assert np.allclose(np.linalg.norm(p.normals, axis=1), 1.0, atol=1e-5)
        assert int(p.indices.max()) < len(p.positions) and len(p.indices) % 3 == 0
        # every triangle faces the way its vertices' normal points
        a, b, c = (p.positions[p.indices[k::3]].astype(np.float64) for k in range(3))
        facing = np.einsum("ij,ij->i", np.cross(b - a, c - a), p.normals[p.indices[0::3]])
        assert (facing > 0).all()


def test_models_rebuild_to_the_locked_bytes() -> None:
    files = _json("library.lock")["files"]
    for name, make in sorted(fm.GENERATED_MODELS.items()):
        lm = inst.library_model(make())
        assert files[lm.bin_name] == hashlib.sha256(lm.blob).hexdigest(), name


def test_every_class_has_a_default_model() -> None:
    by_class: dict[str, set[str]] = {}
    for row in fm.model_table().values():
        by_class.setdefault(row["class"], set()).add(row["variant"])
    assert set(by_class) == {
        "bench", "bicycle_parking", "bollard", "bus_stop", "give_way", "parked_car",
        "power_pole", "stop", "street_lamp", "waste_basket",
    }  # fmt: skip
    assert all("default" in v for v in by_class.values())


def test_library_and_tile_are_written_through_the_tree_code(tmp_path: Path) -> None:
    lib, digest = inst.store_library(
        fm.all_models(), tmp_path / "furniture" / fm.LIBRARY_VERSION, fm.LIBRARY_VERSION,
        library_id=fm.LIBRARY_ID,
    )  # fmt: skip
    manifest = json.loads(
        (tmp_path / "furniture" / fm.LIBRARY_VERSION / "library.json").read_text()
    )
    assert manifest["library"] == "furniture" and manifest["textures"] == {}
    assert set(manifest["models"]) == set(fm.GENERATED_MODELS)
    assert all(m["licence"] == fm.MODEL_LICENCE for m in manifest["models"].values())
    assert len(digest) == 64
    names = sorted(lib)
    pl = [
        inst.Placement(n, (3.0 * k, 0.0, 0.0), 0.3 * k, (1.0, 1.0, 1.0), k)
        for k, n in enumerate(names)
    ]
    rows = [{"feature_id": f"furniture:t:{k}", "feature_type": "furniture"} for k in range(len(pl))]
    box, size = inst.instanced_glb(
        tmp_path / "t.glb", pl, rows, lib, library_uri="../lib/", materials=fm.MATERIALS
    )
    # every model in one tile: the cost is the JSON (about 3 KB a model), not the geometry
    assert size < 3200 * len(pl)
    assert box.max[2] == pytest.approx(9.0, abs=0.01)  # the power pole
