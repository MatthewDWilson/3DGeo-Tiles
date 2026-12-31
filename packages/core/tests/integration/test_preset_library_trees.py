# SPDX-License-Identifier: AGPL-3.0-or-later
"""The detailed preset draws the plant library's trees (owner, hub #65, 31 December
2026): its style turns instancing on, and so does --detail; the default doesn't."""

from __future__ import annotations

from pathlib import Path

import pytest
from fixture_ctx import FIX, fixture_lock

from three_dgeo_tiles.pipeline.build import build_context
from three_dgeo_tiles.pipeline.runner import StageError
from three_dgeo_tiles.sources.lock import LockEntry
from three_dgeo_tiles.vegetation import flora


@pytest.fixture
def library(monkeypatch: pytest.MonkeyPatch, tmp_path: Path) -> None:
    """A plant library that is there, without fetching it."""
    monkeypatch.setattr(flora, "source_dirs", lambda inst: (tmp_path, tmp_path))


def _lock(tmp_path: Path) -> Path:
    lock = fixture_lock(tmp_path / "sources")
    # the preset's packs need boundaries in the lock; a stand-in entry is enough here
    entry = LockEntry.model_validate(
        {**lock.entries[0].model_dump(), "source_id": "osm.boundaries", "role": "osm_boundaries"}
    )
    lock = lock.model_copy(update={"entries": [*lock.entries, entry]})
    path = tmp_path / "source_lock.json"
    lock.write(path)
    return path


def _instancing(tmp_path: Path, style: Path | None, detail: bool = False) -> bool:
    ctx = build_context(
        FIX / "window.geojson", _lock(tmp_path), style_path=style, detail=detail,
        cache_root=tmp_path / "sources",
    )  # fmt: skip
    return bool(ctx.config["vegetation"]["instancing"]["enabled"])


def test_the_preset_and_detail_turn_the_library_trees_on(tmp_path: Path, library: None) -> None:
    assert _instancing(tmp_path, Path("detailed"))
    sonoran = Path(__file__).parents[4] / "styles" / "sonoran.json"
    assert _instancing(tmp_path, sonoran, detail=True)


def test_the_default_keeps_them_off(tmp_path: Path) -> None:
    assert not _instancing(tmp_path, None)


def test_without_the_library_the_preset_stops_before_any_stage(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """docs, 1 January 2027: it stopped only at the trees, after every stage before them."""

    def missing(inst: object) -> object:
        raise flora.LibraryError("the plant library v0 is not here")

    monkeypatch.setattr(flora, "source_dirs", missing)
    with pytest.raises(StageError, match="plant library"):
        _instancing(tmp_path, Path("detailed"))
    assert not _instancing(tmp_path, None)  # the default doesn't need it
