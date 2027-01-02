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
    # near the origin; the US signal's mast arm reaches 7 m to one side of its pole
    assert abs(lo[0] + hi[0]) < 0.6 or name.startswith("traffic_signal_us")
    assert lo[2] <= 0.0 <= hi[2]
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


def test_country_tables_are_locked() -> None:
    """A change to a country table is a library change: new VERSION, new hash (ADR 0124)."""
    tables = _json("library.lock")["tables"]
    assert set(tables) == {"countries.json", "signals.json"}
    for name, digest in tables.items():
        assert digest == hashlib.sha256((fm.LIBRARY_DIR / name).read_bytes()).hexdigest(), name


def test_every_class_has_a_default_model() -> None:
    by_class: dict[str, set[str]] = {}
    for row in fm.model_table().values():
        by_class.setdefault(row["class"], set()).add(row["variant"])
    assert set(by_class) == {
        "bench", "bicycle_parking", "block", "bollard", "bus_stop", "charging_station",
        "cycle_barrier", "drinking_water", "fire_hydrant", "gate", "give_way",
        "information", "lift_gate", "parked_car", "post_box", "power_pole", "recycling",
        "stop", "street_cabinet", "street_lamp", "traffic_signals", "vending_machine",
        "waste_basket", "waste_disposal",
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


def test_signal_model_follows_the_country() -> None:
    """ADR 0122: signals.json names the model per country; a style may override it."""
    doc = fm.signal_models()
    assert doc["default"] in fm.GENERATED_MODELS
    assert all(len(c) == 2 and c.isupper() for c in doc["by_country"])
    assert set(doc["by_country"].values()) <= set(fm.GENERATED_MODELS)
    assert {*doc["keep_left"], *doc["keep_left"].values()} <= set(fm.GENERATED_MODELS)
    table = fm.model_table()
    assert all(
        table[m]["class"] == "traffic_signals"
        for m in {doc["default"], *doc["by_country"].values()}
    )
    assert fm.signal_model("NZ") == "traffic_signal" == fm.signal_model("zz")
    assert fm.signal_model("US") == fm.signal_model("us") == "traffic_signal_us"
    assert fm.signal_model("FR") == "traffic_signal_fr"
    assert fm.signal_model("NZ", "traffic_signal_fr") == "traffic_signal_fr"
    # a mast arm reaches over the road: mirrored where the region keeps left
    assert fm.signal_model("US", None, "left") == "traffic_signal_us_left"
    assert fm.signal_model("NZ", "traffic_signal_us", "left") == "traffic_signal_us_left"
    assert fm.signal_model("FR", None, "left") == "traffic_signal_fr"
    us, mirror = (fm.GENERATED_MODELS[n]() for n in ("traffic_signal_us", "traffic_signal_us_left"))
    assert min(p.positions[:, 0].min() for p in us.parts) == pytest.approx(-7.0)
    assert max(p.positions[:, 0].max() for p in mirror.parts) == pytest.approx(7.0)
    with pytest.raises(ValueError, match="unknown signal model"):
        fm.signal_model("NZ", "traffic_signal_xx")


def test_a_general_model_gives_way_to_its_country_model() -> None:
    """ADR 0124: countries.json names the model that stands for a general one."""
    table = fm.model_table()
    for model, by_country in fm.country_models().items():
        assert table[model]["variant"] == "default", model
        assert all(len(c) == 2 and c.isupper() for c in by_country)
        for other in by_country.values():
            assert other in fm.GENERATED_MODELS, other  # a typo must fail here
            assert table[other]["class"] == table[model]["class"]
            assert other not in fm.country_models()  # a country's model is final
    assert fm.country_model("fire_hydrant", "NZ") == "fire_hydrant_plate"
    assert fm.country_model("fire_hydrant", "us") == "fire_hydrant"
    assert fm.country_model("post_box", "US") == "post_box_us"
    assert fm.country_model("post_box", "fr") == "post_box_yellow"
    assert fm.country_model("post_box", "GB") == "post_box_pillar"
    assert fm.country_model("post_box", "NZ") == "post_box"
    assert fm.country_model("post_box_us", "FR") == "post_box_us"
    assert fm.country_model("bench", "FR") == "bench"


@pytest.mark.parametrize("shape", sorted(fm.CAR_SHAPES))
def test_car_keeps_its_size_and_two_materials(shape: str) -> None:
    """ADR 0140: the reshaped car is as long, wide and tall as its shape says, has only
    the paint and the dark material, and its bonnet slopes down to the nose."""
    d = fm.CAR_SHAPES[shape]
    m = fm.car(shape, "blue")
    lo, hi = m.bounds
    assert hi[2] - lo[2] == pytest.approx(d["l"], abs=1e-5)
    assert hi[1] == pytest.approx(d["h"], abs=1e-5)
    assert hi[0] - lo[0] == pytest.approx(d["w"] + 0.024, abs=1e-5)  # tyres 12 mm proud
    assert [p.name for p in m.parts] == ["glass", "paint_blue"]
    assert 150 < m.triangles <= 200
    paint = next(p for p in m.parts if p.name == "paint_blue").positions
    nose = paint[paint[:, 2] > d["l"] / 2 - 0.05]
    assert nose[:, 1].max() < d["body"] - 0.15  # the nose is below the beltline
    glass = next(p for p in m.parts if p.name == "glass").positions
    windows = glass[glass[:, 1] > d["body"] - 1e-4]
    # the windows lean in: narrower at the top than at the beltline
    top = windows[windows[:, 1] > windows[:, 1].max() - 1e-4]
    assert np.abs(top[:, 0]).max() < np.abs(windows[:, 0]).max() - 0.05
