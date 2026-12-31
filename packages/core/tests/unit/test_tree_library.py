# SPDX-License-Identifier: AGPL-3.0-or-later
"""The tree library's folder (ADR 0111): version, lock, catalogue and budgets."""

from __future__ import annotations

import dataclasses
import hashlib
import json
from typing import Any

import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import stage, taxa

LIB = inst.LIBRARY_DIR


def _json(name: str) -> dict:
    return json.loads((LIB / name).read_text(encoding="utf-8"))


def test_folder_holds_the_library() -> None:
    for name in (
        "VERSION",
        "README.md",
        "CHANGELOG.md",
        "LICENCE.md",
        "models.json",
        "taxa.json",
        "catalogue.json",
        "library.lock",
    ):
        assert (LIB / name).is_file(), name
    assert stage.MODELS_PATH == inst.MODELS_PATH
    assert taxa.TAXA_PATH == LIB / "taxa.json"


def test_version_lock_and_changelog_agree() -> None:
    lock = _json("library.lock")
    assert lock["library"] == inst.LIBRARY_ID
    assert lock["version"] == inst.LIBRARY_VERSION
    assert f"## [{inst.LIBRARY_VERSION}]" in (LIB / "CHANGELOG.md").read_text(encoding="utf-8")


def test_generated_models_rebuild_to_the_locked_bytes() -> None:
    """Every generated model's buffer is the one in library.lock, so a code change that
    alters a model cannot pass without a new VERSION and new hashes."""
    files = _json("library.lock")["files"]
    for name, make in sorted(inst.GENERATED_MODELS.items()):
        lm = inst.library_model(make())
        assert files.get(lm.bin_name) == hashlib.sha256(lm.blob).hexdigest(), name


def test_every_model_is_locked() -> None:
    files = _json("library.lock")["files"]
    for m in stage.TREE_MODELS:
        assert f"{m['name']}.bin" in files, m["name"]


def test_catalogue_is_valid() -> None:
    names = {m["name"] for m in stage.TREE_MODELS}
    states = frozenset(m["name"] for m in stage.TREE_MODELS if "state" in m)
    assert inst.check_catalogue(_json("catalogue.json"), names, states) == []
    assert inst.check_names(_json("catalogue.json")["models"], _json("models.json")["models"]) == []


def test_every_entry_has_a_version_and_a_credit() -> None:
    """ADR 0149 §1: each model has its own SemVer and names who to credit. The credit
    follows how the model was made (EZ-Tree export, generator or glTF model)."""
    import re

    for name, e in _json("catalogue.json")["models"].items():
        assert re.fullmatch(r"\d+\.\d+\.\d+", e.get("version", "")), name
        credit = e.get("credit", "")
        assert credit.startswith(("3DGeo-Flora contributors", "Poly Haven")), name
        if e["source"] == "ez-tree":
            assert "EZ-Tree (MIT)" in credit and e["licence"] == "CC-BY-4.0", name


def test_every_small_plant_is_catalogued() -> None:
    """With the textures it draws: the first fifteen tufts had no entry until library
    1.40.0, so the catalogue and budget checks passed them over."""
    cat = _json("catalogue.json")["models"]
    files = _json("library.lock")["files"]
    for m in _json("models.json")["models"]:
        if m.get("kind", "tree") == "tree":
            continue
        entry = cat[m["name"]]
        assert entry["textures"] and set(entry["textures"]) <= set(files), m["name"]
        base = m.get("low_of") or m.get("variant_of")
        if base:
            assert entry["species"] == cat[base]["species"], m["name"]


def test_state_models_may_leave_genus_out() -> None:
    entry = {
        "form": "dead_snag",
        "size": "medium",
        "source": "generator",
        "licence": "CC-BY-4.0",
        "added_in": "1.4.0",
        "status": "own",
    }
    cat = {"models": {"snag": entry}}
    assert inst.check_catalogue(cat, {"snag"}, frozenset({"snag"})) == []
    assert "snag: genus missing" in "\n".join(inst.check_catalogue(cat, {"snag"}))


def test_catalogue_check_reports_problems() -> None:
    cat = {
        "models": {
            "nope": {"genus": "Acer"},
            "oak_medium": {
                "genus": "Quercus",
                "family": "Fagaceae",
                "form": "round_broadleaf",
                "size": "huge",
                "source": "ez-tree",
                "licence": "CC-BY-NC-4.0",
                "added_in": "1.5.0",
                "status": "own",
                "season": ["leaf_on", "winter"],
            },
        }
    }
    problems = inst.check_catalogue(cat, {"oak_medium"})
    text = "\n".join(problems)
    assert "nope: not in models.json" in text
    assert "nope: family missing" in text
    assert "size 'huge'" in text
    assert "licence 'CC-BY-NC-4.0'" in text
    assert "season ['winter']" in text


@pytest.mark.parametrize(
    ("triangles", "size", "want"),
    [
        (17_999, "large", "ok"),
        (18_000, "large", "warn"),
        (20_001, "large", "over"),
        (12_000, "small", "warn"),
        (8_001, "palm", "over"),
        (700, "mid", "warn"),
        (100, "mid", "ok"),
    ],
)
def test_budget_status(triangles: int, size: str, want: str) -> None:
    assert inst.budget_status(triangles, size) == want


def test_generated_models_are_cc_by() -> None:
    """Library 1.5.0 (ADR 0111; the owner on hub #47): models made here are CC BY 4.0."""
    assert inst.MODEL_LICENCE.startswith("CC-BY-4.0")
    for name, make in sorted(inst.GENERATED_MODELS.items()):
        assert make().licence == inst.MODEL_LICENCE, name


def _library_build():
    import importlib.util
    from pathlib import Path

    path = Path(__file__).parents[4] / "scripts" / "library_build.py"
    spec = importlib.util.spec_from_file_location("library_build", path)
    assert spec and spec.loader
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_library_build_reports_lock_and_budget_problems() -> None:
    lb = _library_build()
    lock = {"version": "1.5.0", "files": {"a.bin": "1", "b.bin": "2"}}
    built = {
        "version": "1.5.0",
        "files": {"a.bin": "1", "b.bin": "X"},
        "models": {"cabbage_tree": {"triangles": 9_000}, "fan_palm": {"triangles": 7_500}},
    }
    base = {"genus": "G", "family": "F", "form": "f", "source": "generator"}
    base |= {"licence": "CC-BY-4.0", "status": "own"}
    cat = {
        "models": {
            "cabbage_tree": {**base, "size": "palm", "added_in": "1.5.0"},
            "fan_palm": {**base, "size": "palm", "added_in": "1.3.0"},
        }
    }
    errors, warnings = lb.problems(built, lock, cat)
    assert "b.bin: differs from library.lock" in errors
    assert any(e.startswith("cabbage_tree: 9000 triangles") for e in errors)
    assert any(w.startswith("fan_palm: 7500 triangles") for w in warnings)
    assert lb._ver("1.10.0") > lb._ver("1.5.0")


def test_library_build_checks_the_plants_table(monkeypatch: pytest.MonkeyPatch) -> None:
    """A renamed small-plant model fails the build check (ADR 0132 amendment)."""
    lb = _library_build()
    built = {"version": "1", "files": {}, "models": {}}
    args = (built, {"version": "1", "files": {}}, _json("catalogue.json"))
    assert not [e for e in lb.problems(*args)[0] if e.startswith("plants")]
    table = dataclasses.replace(taxa.load_table(), plants={"Phormium": "flax"})
    monkeypatch.setattr(taxa, "load_table", lambda: table)
    assert "plants 'Phormium': no model 'flax' in models.json" in lb.problems(*args)[0]


def test_leaf_and_bark_kinds_from_models_json() -> None:
    """ADR 0111: a new leaf or bark kind needs only models.json; built-in kinds are kept."""
    models = [
        {"name": "acer_medium", "source": "exported", "leaf": "acer", "bark": "acer"},
        {"name": "abies_x", "source": "exported", "leaf": "abies", "leaf_card": "needle"},
        {"name": "oak", "source": "exported", "leaf": "oak", "bark": "pine"},
        {"name": "cabbage_tree", "source": "generator"},
    ]
    kinds = inst.data_kinds(models)
    assert kinds == {
        "leaf": {"abies": "needle", "acer": "broadleaf"},
        "bark": {"acer": ""},
        "blossom": {},
        "fruit": {},
    }
    with pytest.raises(ValueError, match="two leaf_card"):
        inst.data_kinds([*models, {"source": "exported", "leaf": "acer", "leaf_card": "needle"}])
    # library 1.6.0 (batch 1) adds one leaf and one bark kind per genus; the built-in
    # kinds keep their materials and textures
    lib = inst.data_kinds()
    assert {"acer", "platanus", "prunus"} <= set(lib["leaf"])
    # a genus may borrow another's bark or the built-in needle leaf (library 1.10.0:
    # Hoheria uses the Plagianthus bark, the stone pine the needle leaf; library 1.13.0:
    # the black pine uses the built-in pine bark)
    # (exported groups only: a generated group, e.g. kauri in library 1.24.0, draws its
    # module's own materials)
    groups = [
        m
        for m in stage.TREE_MODELS
        if m.get("group") and m.get("bark") and m.get("source") == "exported"
    ]
    builtin_bark = {
        k.removeprefix("bark_") for k in inst._BUILTIN_MATERIALS if k.startswith("bark_")
    }
    assert {m["bark"] for m in groups} <= set(lib["bark"]) | builtin_bark
    assert {"acer", "platanus", "prunus"} <= set(lib["bark"])
    assert not set(lib["leaf"]) & {"oak", "aspen", "pinnate", "needle", "broadleaf", "fine"}
    assert inst._kind_seed("acer") == inst._kind_seed("acer") != inst._kind_seed("tilia")


def test_fruit_with_a_photo_ships_the_photo() -> None:
    """A fruit kind that models.json uses and texture_sources.json lists a photo for must
    ship that photo, not the generated stand-in (0.129.0 shipped the stand-ins for
    durian, fig and jackfruit: the textures folder's index missed the photos)."""
    from pathlib import Path

    root = Path(__file__).resolve().parents[4]
    sources = json.loads(
        (root / "scripts/spike_instancing/texture_sources.json").read_text(encoding="utf-8")
    )["textures"]
    photos = {s["file"] for s in sources}
    files = _json("library.lock")["files"]
    for kind, colour in sorted(inst.data_kinds()["fruit"].items()):
        name = f"{inst.FRUIT_PREFIX}{kind}.png"
        if name not in photos:
            continue
        stand_in = inst.fruit_texture(colour, seed=inst._kind_seed(kind))
        assert files[name] != hashlib.sha256(stand_in).hexdigest(), name


def _named(**changes: Any) -> dict[str, Any]:
    entry = {
        "genus": "Phormium",
        "species": ["Phormium tenax", "Phormium colensoi"],
        "scientific_name": "Phormium tenax",
        "name_basis": "only species",
        "common_names": {"en": ["New Zealand flax"], "mi": ["harakeke"]},
        "name_sources": {"scientific_name": "GBIF", "en": "Wikidata", "mi": "Wikidata"},
        "wikipedia": "https://en.wikipedia.org/wiki/Phormium_tenax",
        "wikidata": "Q607380",
    }
    return {k: v for k, v in (entry | changes).items() if v is not None}


def test_a_well_named_model_has_no_problems() -> None:
    assert inst.check_names({"a": _named()}, []) == []
    assert inst.check_names({"a": _named(scientific_name="Phormium spp.")}, []) == []
    snag = {"no_scientific_name": "a dead tree of any kind"}
    assert inst.check_names({"snag": snag}, []) == []


@pytest.mark.parametrize(
    ("changes", "problem"),
    [
        ({"scientific_name": None}, "needs a scientific_name"),
        ({"no_scientific_name": "why"}, "needs a scientific_name"),
        ({"scientific_name": "Phormium"}, "is not 'Genus species'"),
        ({"name_basis": None}, "name_basis must say why"),
        ({"scientific_name": "Phormium tenax J.R.Forst."}, "is not 'Genus species'"),
        ({"scientific_name": "Cordyline australis"}, "is not of the genus"),
        ({"common_names": {"english": ["flax"]}}, "is not a language tag"),
        ({"common_names": {"en": [], "mi": ["harakeke"]}}, "empty or repeated"),
        ({"name_sources": {"scientific_name": "GBIF", "en": "Wikidata"}}, "name_sources"),
        ({"wikipedia": "Phormium"}, "is not a page address"),
        ({"wikidata": "607380"}, "is not an item number"),
    ],
)
def test_a_badly_named_model_is_reported(changes: dict[str, Any], problem: str) -> None:
    assert problem in "\n".join(inst.check_names({"a": _named(**changes)}, []))


def test_a_low_version_has_its_models_names() -> None:
    models = [{"name": "a", "kind": "shrub"}, {"name": "a_low", "kind": "shrub", "low_of": "a"}]
    other = _named(scientific_name="Phormium colensoi")
    assert inst.check_names({"a": _named(), "a_low": _named()}, models) == []
    assert "differs from a's" in "\n".join(
        inst.check_names({"a": _named(), "a_low": other}, models)
    )
