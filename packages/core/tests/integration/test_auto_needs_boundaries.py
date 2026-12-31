# SPDX-License-Identifier: AGPL-3.0-or-later
"""A style that places building packs by OSM boundaries stops the build at once when
the lock has no osm.boundaries source, not hours later in the buildings stage."""

from __future__ import annotations

from pathlib import Path

import pytest
from fixture_ctx import FIX, fixture_lock

from three_dgeo_tiles.pipeline.build import build_context
from three_dgeo_tiles.pipeline.runner import StageError


def _lock(tmp_path: Path) -> Path:
    lock = fixture_lock(tmp_path / "sources")
    assert not any(e.role == "osm_boundaries" for e in lock.entries)
    path = tmp_path / "source_lock.json"
    lock.write(path)
    return path


def test_auto_packs_without_boundaries_stop_before_any_stage(tmp_path: Path) -> None:
    with pytest.raises(StageError, match=r"osm\.boundaries"):
        build_context(
            FIX / "window.geojson", _lock(tmp_path), style_path=Path("auto"),
            cache_root=tmp_path / "sources",
        )  # fmt: skip


def test_natural_earth_packs_and_plain_styles_need_no_boundaries(tmp_path: Path) -> None:
    lock = _lock(tmp_path)
    for style in (Path("auto-naturalearth"), None):
        ctx = build_context(
            FIX / "window.geojson", lock, style_path=style, cache_root=tmp_path / "sources"
        )
        assert ctx.style is not None
