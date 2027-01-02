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


def test_a_missing_release_page_leaves_the_schema_version_unknown() -> None:
    """The page is only read for the record: without it a site can still be acquired."""
    from three_dgeo_tiles.sources.http import SourceHTTPError
    from three_dgeo_tiles.sources.overture import _schema_version

    class Http:
        def __init__(self, page: dict[str, Any] | None) -> None:
            self.page = page

        def get_json(self, url: str) -> dict[str, Any]:
            if self.page is None:
                raise SourceHTTPError(f"GET {url} -> HTTP 410")
            return self.page

    def version(page: dict[str, Any] | None) -> str | None:
        ctx: Any = type("C", (), {"http": Http(page)})()
        return _schema_version(ctx, "2026-12-16.0")

    assert version(None) is None
    assert version({}) is None
    assert version({"schema:version": "2.1.0"}) == "2.1.0"
