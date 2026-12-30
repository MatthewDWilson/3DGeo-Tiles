# SPDX-License-Identifier: AGPL-3.0-or-later
"""``vegetation/flora.py``: the plant library fetched as ``flora.lock.json`` pins it
(ADR 0149, section 2)."""

from __future__ import annotations

import copy
import hashlib
import importlib.util
import io
import json
import zipfile
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.vegetation import flora
from three_dgeo_tiles.vegetation import instancing as inst

Json = dict[str, Any]
CARD = "leaf_jacaranda_blossom.png"
BASE = "https://github.com/MatthewDWilson/3DGeo-Flora/releases/download/"


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


class Downloads:
    """Stands in for the HTTP client: bytes by address, and what was asked for."""

    def __init__(self, files: dict[str, bytes]) -> None:
        self.files, self.asked = files, list[str]()

    def get_bytes(self, url: str) -> bytes:
        self.asked.append(url)
        return self.files[url]


@pytest.fixture
def release() -> tuple[Json, Downloads]:
    """A small release: an exported model, a generated one, a photo card and a drawn one."""
    parts = {"grown.json": b"{}", "grown.leaves.index.bin": b"\1\2"}
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for n, d in {**parts, "LICENCE.txt": b"notice"}.items():
            z.writestr(n, d)
    card = inst.flower_texture("#FFFFFF", seed=3)
    files = {"u/grown.zip": buf.getvalue(), "u/card.png": card}

    def asset(url: str) -> Json:
        d = files[url]
        return {"asset": url[2:], "url": url, "sha256": _sha(d), "bytes": len(d)}

    lock = {
        "format": 1,
        "digest_version": 1,
        "library_version": "9.1.0",
        "release": "v9.1.0",
        "models": {
            "grown": {
                "source": "exported",
                "files": {n: _sha(d) for n, d in parts.items()},
                **asset("u/grown.zip"),
            },
            "made": {"source": "generated", "files": {"made.json": "0"}, "url": "u/none"},
        },
        "textures": {
            CARD: {
                "source": "https://x.org/1",
                "title": "T",
                "credit": "(c) A",
                "licence": "CC BY 4.0",
                **asset("u/card.png"),
            },
            "bark.png": {"licence": "CC-BY-4.0", "credit": "us", "url": "u/none", "sha256": "0"},
        },
    }
    return lock, Downloads(files)


def test_fetch_lays_out_what_a_build_reads(release: tuple[Json, Downloads], tmp_path: Path) -> None:
    lock, http = release
    where, n = flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    assert where == tmp_path / "library" / "9.1.0" and n == 2
    assert sorted(p.name for p in (where / "models").iterdir()) == [
        "grown.json", "grown.leaves.index.bin",
    ]  # fmt: skip
    assert sorted(p.name for p in (where / "textures").iterdir()) == [CARD, "textures.json"]
    assert sorted(http.asked) == ["u/card.png", "u/grown.zip"]  # nothing generated
    rec = json.loads((where / "textures" / "textures.json").read_text())["textures"][CARD]
    assert rec["author"] == rec["credit"] == "(c) A" and "url" not in rec


def test_a_second_fetch_mends_only_what_is_damaged(
    release: tuple[Json, Downloads], tmp_path: Path
) -> None:
    lock, http = release
    where, _ = flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    http.asked.clear()
    assert flora.fetch(tmp_path, lock, http)[1] == 0 and http.asked == []  # type: ignore[arg-type]
    (where / "models" / "grown.json").write_bytes(b"cut")
    assert flora.damaged(where, lock) == ["models/grown.json"]
    assert flora.fetch(tmp_path, lock, http)[1] == 1  # type: ignore[arg-type]
    assert http.asked == ["u/grown.zip"] and flora.damaged(where, lock) == []


def test_a_wrong_download_is_refused(release: tuple[Json, Downloads], tmp_path: Path) -> None:
    lock, http = release
    http.files["u/card.png"] = b"something else"
    with pytest.raises(flora.LibraryError, match=r"card\.png: the download's sha256"):
        flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    assert not (tmp_path / "library" / "9.1.0" / "textures" / CARD).exists()
    bad = copy.deepcopy(lock)
    bad["models"]["grown"]["files"]["../up.bin"] = "0"
    with pytest.raises(flora.LibraryError, match="plain file name"):
        flora.expected(bad)


def test_finished_cards_are_drawn_as_released(
    release: tuple[Json, Downloads], tmp_path: Path
) -> None:
    """The release holds the blossom cards in their colour. Colouring one again would
    change it, so a fetched set is read as it is; a set of raw cards still gets its colour."""
    lock, http = release
    where, _ = flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    card = http.files["u/card.png"]
    assert inst.texture_files(where / "textures").files[CARD] == card
    path = where / "textures" / "textures.json"
    path.write_text(json.dumps({**json.loads(path.read_text()), "finished": False}))
    assert inst.texture_files(where / "textures").files[CARD] != card


def test_a_build_reads_the_named_folders_or_the_fetched_ones(
    release: tuple[Json, Downloads], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lock, http = release
    monkeypatch.setattr(flora, "read_lock", lambda: lock)
    monkeypatch.setenv("THREEDGEO_DATA_DIR", str(tmp_path))
    named = {"models_dir": "/m", "textures_dir": "/t"}
    assert flora.source_dirs(named) == (Path("/m"), Path("/t"))
    assert flora.source_dirs({"models_dir": "/m"}) == (Path("/m"), None)
    with pytest.raises(flora.LibraryError, match="is not here: run `3dgeo-tiles fetch-library`"):
        flora.source_dirs({})
    where, _ = flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    assert flora.source_dirs({}) == (where / "models", where / "textures")
    assert flora.source_dirs({"textures_dir": "/t"})[1] == Path("/t")


def test_a_process_checks_the_fetched_files_once(
    release: tuple[Json, Downloads], tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    lock, http = release
    monkeypatch.setattr(flora, "read_lock", lambda: lock)
    monkeypatch.setenv("THREEDGEO_DATA_DIR", str(tmp_path))
    where, _ = flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    checks: list[Path] = []
    whole = flora.damaged
    monkeypatch.setattr(flora, "damaged", lambda w, k: checks.append(w) or whole(w, k))
    (where / "textures" / CARD).unlink()
    for _ in range(2):  # a failure is looked at again
        with pytest.raises(flora.LibraryError, match="1 missing or damaged"):
            flora.source_dirs({})
    flora.fetch(tmp_path, lock, http)  # type: ignore[arg-type]
    checks.clear()
    flora.source_dirs({})
    flora.source_dirs({})
    assert checks == [where]


def test_a_newer_lock_format_is_refused(tmp_path: Path) -> None:
    p = tmp_path / "flora.lock.json"
    p.write_text(json.dumps({"format": 2, "digest_version": 1}))
    with pytest.raises(flora.LibraryError, match="format 2, but this version reads 1"):
        flora.read_lock(p)


def _release_script() -> Any:
    path = Path(__file__).parents[4] / "scripts" / "library_release.py"
    spec = importlib.util.spec_from_file_location("library_release", path)
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_the_pinned_release_serves_this_library() -> None:
    """The release holds every exported model and photo texture as the library here has
    them, and what is generated here is what it published. If this fails after a change to
    an exported model or a photo texture, the library needs a new 3DGeo-Flora release and
    its ``library-lock.json`` here (ADR 0149, section 2)."""
    lock = flora.read_lock()
    catalogue = json.loads((inst.LIBRARY_DIR / "catalogue.json").read_text(encoding="utf-8"))
    built = json.loads((inst.LIBRARY_DIR / "library.lock").read_text(encoding="utf-8"))["files"]
    drawn = {n: _sha(d) for n, d in inst.texture_files().files.items()}
    assert flora.behind(lock, catalogue["models"], built, drawn) == []
    assert _release_script().check(lock, catalogue["models"]) == []
    assets = [*lock["models"].values(), *lock["textures"].values()]
    assert all(a["url"].startswith(BASE) for a in assets)
    assert flora.expected(lock)


def test_a_change_that_needs_a_release_is_found() -> None:
    lock = flora.read_lock()
    models = json.loads((inst.LIBRARY_DIR / "catalogue.json").read_text(encoding="utf-8"))["models"]
    built = {n: t["sha256"] for n, t in lock["textures"].items()}
    drawn = {n: s for n, s in built.items() if n not in flora.photos(lock)}
    assert flora.behind(lock, models, built, drawn) == []
    models["oak_medium"] = {**models["oak_medium"], "version": "1.1.0"}
    built |= {"bark.png": "0", "leaf_new.png": "1"}
    assert flora.behind(lock, models, built, drawn) == [
        "oak_medium: 1.1.0 here, 1.0.0 in the release",
        "bark.png: differs from the release",
        "leaf_new.png: not in the release",
    ]


@pytest.mark.network
def test_fetch_from_the_published_release(tmp_path: Path) -> None:
    """One model and one coloured card, from the addresses in the lock."""
    from three_dgeo_tiles.sources.http import HttpClient

    lock = flora.read_lock()
    lock["models"] = {"oak_medium": lock["models"]["oak_medium"]}
    lock["textures"] = {CARD: lock["textures"][CARD]}
    with HttpClient() as http:
        where, n = flora.fetch(tmp_path, lock, http)
    assert n == 2 and flora.damaged(where, lock) == []
