# SPDX-License-Identifier: AGPL-3.0-or-later
"""Overture extract cache names (ADR 0028)."""

from __future__ import annotations

from typing import Any


def test_extract_names_differ_per_aoi_box() -> None:
    """Two AOIs on one release must not share a cache file (ADR 0028)."""
    from three_dgeo_tiles.sources.overture import extract_name

    def entry(bbox: list[float]) -> Any:
        return type("E", (), {"query": {"bbox_crs84": bbox}})()

    a = extract_name("building", entry([172.6, -43.4, 172.7, -43.3]))
    b = extract_name("building", entry([174.7, -36.9, 174.8, -36.8]))
    assert a != b and a.startswith("building-") and a.endswith(".parquet")
    assert a == extract_name("building", entry([172.6, -43.4, 172.7, -43.3]))


def test_cache_path_is_the_per_aoi_name(tmp_path) -> None:
    from pathlib import Path

    from three_dgeo_tiles.sources.overture import cache_path, extract_name

    e = type("E", (), {
        "query": {"bbox_crs84": [1.0, 2.0, 3.0, 4.0]}, "source_id": "overture.buildings",
        "version": {"release": "2026-11-18.0", "type": "building"},
    })()  # fmt: skip
    p = cache_path(e, Path("/c"))  # type: ignore[arg-type]
    assert p == Path("/c/overture/overture.buildings/2026-11-18.0") / extract_name("building", e)
