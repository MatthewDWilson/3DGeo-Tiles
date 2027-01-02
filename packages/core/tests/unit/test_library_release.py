# SPDX-License-Identifier: AGPL-3.0-or-later
"""``scripts/library_release.py``: the plant library as release files (ADR 0149)."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path
from types import ModuleType
from typing import Any

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import library_digest as ld

Json = dict[str, Any]


def _load() -> ModuleType:
    path = Path(__file__).parents[4] / "scripts" / "library_release.py"
    spec = importlib.util.spec_from_file_location("library_release", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


rel = _load()

ENTRIES: list[Json] = [
    {"name": "made", "source": "generated", "leaf": "broadleaf", "bark": "broadleaf"},
    {"name": "grown", "source": "exported", "leaf": "broadleaf", "bark": "pine"},
]
CATALOGUE: Json = {
    n: {
        "version": "1.0.0",
        "licence": "CC-BY-4.0",
        "licence_url": "https://creativecommons.org/licenses/by/4.0/",
        "credit": f"{n} by the tests",
        "scientific_name": "Phormium tenax",
        "common_names": {"en": ["New Zealand flax"], "mi": ["harakeke"]},
        "wikipedia": "https://en.wikipedia.org/wiki/Phormium_tenax",
        "source": source,
    }
    for n, source in (("made", "generator"), ("grown", "ez-tree"))
}
TEXTURES = inst.TextureSet(
    {"bark.png": b"bark", "bark_pine.png": b"pine", "leaf_broadleaf.png": b"leaf", "x.png": b"x"},
    {
        "bark.png": {"licence": inst.GENERATED_TEXTURES},
        "bark_pine.png": {"licence": "CC BY 3.0 us", "author": "A", "source": "https://x.org/1"},
        "leaf_broadleaf.png": {"licence": inst.GENERATED_TEXTURES},
        "x.png": {"licence": "CC0 1.0"},
    },
)

SOURCES = {"bark_pine.png": {"title": "Pine [bark] (1).jpg", "author": "(c) A | B, specimen 7"}}


def _model(name: str, top: float = 10.0) -> inst.Model:
    p = np.array([[0, 0, 0], [1, 0, 0], [0, top, 0]], dtype=np.float32)
    n = np.tile(np.array([0, 0, 1], dtype=np.float32), (3, 1))
    parts = ("bark", "leaves_broadleaf") if name == "made" else ("branches", "leaves")
    tri = np.arange(3, dtype=np.uint32)
    return inst.Model(
        name, tuple(inst.Part(q, p, n, p[:, :2], tri) for q in parts), "CC-BY-4.0", rel.EZ_TREE
    )


@pytest.fixture
def models_dir(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    monkeypatch.setitem(inst.GENERATED_MODELS, "made", lambda: _model("made"))
    ld.write_generated(_model("grown"), tmp_path / "models")
    return tmp_path / "models"


def _release(
    out: Path, models: Path, tag: str = "v1", previous: Json | None = None,
    catalogue: Json = CATALOGUE, textures: inst.TextureSet = TEXTURES,
) -> Json:  # fmt: skip
    lock: Json = rel.build_release(
        ENTRIES, catalogue, models, textures, SOURCES, out, "1.0.0", tag, previous
    )
    return lock


def _assets(out: Path) -> dict[str, bytes]:
    return {p.name: p.read_bytes() for p in (out / "assets").iterdir()}


def test_the_lock_names_every_file_and_a_second_run_is_the_same(
    models_dir: Path, tmp_path: Path
) -> None:
    lock = _release(tmp_path / "a", models_dir)
    assets = _assets(tmp_path / "a")
    assert _release(tmp_path / "b", models_dir) == lock and _assets(tmp_path / "b") == assets
    listed = [r for k in ("catalogue", "models", "textures") for r in lock[k].values()]
    assert {r["asset"] for r in listed} == set(assets)
    for r in listed:
        assert hashlib.sha256(assets[r["asset"]]).hexdigest() == r["sha256"]
        assert r["bytes"] == len(assets[r["asset"]])
        assert r["url"].endswith(f"/v1/{r['asset']}")
    assert "x.png" not in lock["textures"]  # no model draws it
    assert rel.problems(lock, None) == []


def test_a_models_zip_gives_back_the_files_of_its_digest(models_dir: Path, tmp_path: Path) -> None:
    lock = _release(tmp_path / "a", models_dir)
    assets = _assets(tmp_path / "a")
    assert lock["models"]["grown"]["asset"] == "grown-1.0.0.zip"
    shas = {n: t["sha256"] for n, t in lock["textures"].items()}
    for entry in ENTRIES:
        rec = lock["models"][entry["name"]]
        back = tmp_path / f"back-{entry['name']}"
        with zipfile.ZipFile(io.BytesIO(assets[rec["asset"]])) as z:
            assert set(z.namelist()) == {*rec["files"], "LICENCE.txt"}
            z.extractall(back)
        assert ld.model_files(back, entry["name"]) == rec["files"]
        assert ld.model_sha256(back, entry, shas) == rec["model_sha256"]
        text = (back / "LICENCE.txt").read_text(encoding="utf-8")
        assert f"{entry['name']} by the tests" in text
        assert ("Daniel Greenheck" in text) == (entry["name"] == "grown")


def test_the_next_release_uploads_only_what_changed(models_dir: Path, tmp_path: Path) -> None:
    first = _release(tmp_path / "a", models_dir)
    again = _release(tmp_path / "b", models_dir, "v2", first)
    assert _assets(tmp_path / "b") == {}
    assert again["models"] == first["models"] and again["textures"] == first["textures"]
    # one texture changes, and with it the one model that draws it
    new = inst.TextureSet({**TEXTURES.files, "bark_pine.png": b"new"}, TEXTURES.records)
    cat = copy.deepcopy(CATALOGUE)
    cat["grown"]["version"] = "1.1.0"
    third = _release(tmp_path / "c", models_dir, "v2", first, cat, new)
    sha = hashlib.sha256(b"new").hexdigest()
    assert set(_assets(tmp_path / "c")) == {"grown-1.1.0.zip", f"{sha}.png"}
    assert third["models"]["made"]["url"] == first["models"]["made"]["url"]
    assert rel.problems(third, first) == []


def test_a_change_needs_a_new_version(models_dir: Path, tmp_path: Path) -> None:
    first = _release(tmp_path / "a", models_dir)
    new = inst.TextureSet({**TEXTURES.files, "bark_pine.png": b"new"}, TEXTURES.records)
    lock = _release(tmp_path / "b", models_dir, "v2", first, textures=new)
    assert rel.problems(lock, first) == ["grown: it changed, but its version is still 1.0.0"]
    lower = copy.deepcopy(CATALOGUE)
    lower["made"]["version"] = "0.9.0"
    lock = _release(tmp_path / "c", models_dir, "v2", first, lower)
    assert rel.problems(lock, first) == ["made: version 0.9.0 is lower than the released 1.0.0"]
    assert rel.problems(first, first) == ["v1 is already released"]
    assert "digest_version 0" in rel.problems(lock, {**first, "digest_version": 0})[0]
    odd = copy.deepcopy(CATALOGUE)
    odd["made"]["version"] = "1.0"
    lock = _release(tmp_path / "d", models_dir, "v2", first, odd)
    assert rel.problems(lock, first) == ["made: not a version: '1.0'"]


def test_the_credits_name_every_source(models_dir: Path, tmp_path: Path) -> None:
    lock = _release(tmp_path / "a", models_dir)
    text = rel.attribution(lock)
    assert "| made | 1.0.0 | CC-BY-4.0 | made by the tests |" in text
    # the title and the credit are the source's own words
    assert "| [Pine \\[bark\\] (1).jpg](<https://x.org/1>) | (c) A \\| B, specimen 7 |" in text
    assert lock["textures"]["bark_pine.png"]["licence"] == "CC BY 3.0 US"
    drawn = lock["textures"]["bark.png"]
    assert (drawn["licence"], drawn["credit"]) == ("CC-BY-4.0", "3DGeo-Flora contributors")
    assert "(https://github.com/dgreenheck/ez-tree), version 1.1.0" in text
    assert "Permission is hereby granted" in text
    with pytest.raises(ValueError, match="not in texture_sources"):
        rel.texture_credit("x.png", {"licence": "CC0 1.0", "source": "https://x.org/2"}, SOURCES)


@pytest.mark.parametrize(
    ("author", "line", "credit"),
    [
        ("Ann Lee", None, "Ann Lee"),
        ("Ann Lee (annl)", "(c) Ann Lee, some rights reserved (CC BY)", None),
        ("A Herbarium (A City)", "A Herbarium, specimen A7 (CC0)", None),
        ("Ann Lee", "no rights reserved (CC0)", "Ann Lee, no rights reserved (CC0)"),
    ],
)
def test_a_sources_own_credit_line_is_kept_with_its_name(
    author: str, line: str | None, credit: str | None
) -> None:
    src = {"title": "T", "author": author} | ({"attribution": line} if line else {})
    rec = {"licence": "CC BY 4.0", "source": "https://x.org/1"}
    assert rel.texture_credit("x.png", rec, {"x.png": src})["credit"] == (credit or line)


def test_another_ez_tree_version_needs_new_credits(
    models_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rel, "EZ_TREE", "@dgreenheck/ez-tree@2.0.0")
    with pytest.raises(ValueError, match="grown: made with @dgreenheck/ez-tree"):
        _release(tmp_path / "a", models_dir)


def test_check_finds_a_generated_model_that_differs(
    models_dir: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setattr(rel, "TREE_MODELS", ENTRIES)
    monkeypatch.setattr(inst, "texture_files", lambda: TEXTURES)
    lock = json.loads(json.dumps(_release(tmp_path / "a", models_dir)))
    assert rel.check(lock, CATALOGUE) == []
    monkeypatch.setitem(inst.GENERATED_MODELS, "made", lambda: _model("made", top=9.0))
    assert rel.check(lock, CATALOGUE) == ["made: differs from the released 1.0.0"]
    other = inst.TextureSet({**TEXTURES.files, "leaf_broadleaf.png": b"?"}, TEXTURES.records)
    monkeypatch.setattr(inst, "texture_files", lambda: other)
    assert "leaf_broadleaf.png: differs from the released texture" in rel.check(lock, CATALOGUE)
    newer = {**CATALOGUE, "made": {**CATALOGUE["made"], "version": "1.0.1"}}
    # the model has changed since the release and says so; the card also serves another
    assert rel.check(lock, newer) == ["leaf_broadleaf.png: differs from the released texture"]
    monkeypatch.setattr(inst, "texture_files", lambda: TEXTURES)
    assert rel.check(lock, newer) == []
    assert "digest_version 0" in rel.check({**lock, "digest_version": 0}, CATALOGUE)[0]


def test_an_exported_model_needs_its_folder(tmp_path: Path) -> None:
    with pytest.raises(ValueError, match="grown: an exported model needs --models-dir"):
        rel.model_dir(ENTRIES[1], None, tmp_path)
    with pytest.raises(ValueError, match="GitHub would rename"):
        rel.Assets(tmp_path, "v1").add("a b.zip", b"")


def test_a_model_carries_the_names_of_its_plant() -> None:
    lines = rel.notice("made", CATALOGUE["made"]).splitlines()
    assert lines[1:5] == [
        "Scientific name: Phormium tenax",
        "English: New Zealand flax",
        "Te reo Māori: harakeke",
        "Read more: https://en.wikipedia.org/wiki/Phormium_tenax",
    ]
    assert rel.plant_names({"no_scientific_name": "a dead tree"}) == (
        "Scientific name: none: a dead tree\n"
    )


def test_new_names_make_a_new_download(models_dir: Path, tmp_path: Path) -> None:
    first = _release(tmp_path / "a", models_dir)
    renamed = CATALOGUE | {"made": CATALOGUE["made"] | {"common_names": {"en": ["flax"]}}}
    second = _release(tmp_path / "b", models_dir, "v2", first, catalogue=renamed)
    assert second["models"]["made"]["url"] != first["models"]["made"]["url"]
    assert second["models"]["made"]["model_sha256"] == first["models"]["made"]["model_sha256"]
    assert second["models"]["grown"]["url"] == first["models"]["grown"]["url"]
