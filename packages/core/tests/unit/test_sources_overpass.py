# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``overpass`` adapter (ADR 0131), offline (respx-mocked)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
import respx
from sources_helpers import make_context

from three_dgeo_tiles.sources import overpass
from three_dgeo_tiles.sources.base import SourceUnavailableError
from three_dgeo_tiles.sources.config import Profile, SourceDescriptor, load_descriptors
from three_dgeo_tiles.sources.registry import resolve_sources

DESC = SourceDescriptor(
    id="osm.way_tags",
    adapter="overpass",
    role="osm_tags",
    title="OpenStreetMap tags",
    licence="ODbL-1.0",
    attribution="© OpenStreetMap contributors (ODbL)",
    required=False,
)
#: What every element of a real ``out meta`` response carries about its last editor.
WHO = {"user": "A Mapper", "uid": 4242, "changeset": 99, "timestamp": "2026-11-01T00:00:00Z"}
ROADS = [
    {"type": "way", "id": 7, "version": 3, **WHO,
     "tags": {"highway": "residential", "lanes": "2", "name": "Example Street",
              "parking:both": "lane", "surface": "asphalt"}},
    {"type": "way", "id": 5, "version": 1, **WHO, "tags": {"highway": "footway"}},
]  # fmt: skip
RING = [{"lat": -43.38, "lon": 172.65}, {"lat": -43.38, "lon": 172.66},
        {"lat": -43.39, "lon": 172.66}, {"lat": -43.38, "lon": 172.65}]  # fmt: skip
AREAS = [
    {"type": "way", "id": 11, "version": 2, **WHO, "geometry": RING,
     "tags": {"building": "yes", "historic": "castle", "addr:street": "Example Street"}},
    {"type": "relation", "id": 3, "version": 4, **WHO,
     "tags": {"type": "multipolygon", "historic": "castle", "name": "Example Castle"},
     "members": [{"type": "way", "ref": 12, "role": "outer", "geometry": RING},
                 {"type": "node", "ref": 1, "role": "label", "lat": -43.38, "lon": 172.65}]},
]  # fmt: skip


def _response(elements: list[dict[str, Any]], live: str = "2026-12-26T20:14:14Z") -> dict:
    return {"version": 0.6, "osm3s": {"timestamp_osm_base": live}, "elements": elements}


def _mock(roads: Any = None, areas: Any = None, live: str = "2026-12-26T20:14:14Z") -> Any:
    """Route the endpoint: the roads or the areas response, by the query sent."""
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        q = parse_qs(urlsplit(str(request.url)).query)["data"][0]
        seen.append(q)
        body = (roads if roads is not None else ROADS) if "out tags meta" in q else None
        if body is None:
            body = areas if areas is not None else AREAS
        if isinstance(body, dict):
            return httpx.Response(200, json=body)
        return httpx.Response(200, json=_response(body, live))

    respx.get(url__startswith=overpass.ENDPOINT).mock(side_effect=handler)
    return seen


@respx.mock
def test_resolve_pins_the_requested_date_and_caches_cleaned_content(tmp_path: Path) -> None:
    seen = _mock()
    ctx = make_context(tmp_path)
    entry = overpass.Overpass().resolve(DESC, ctx)
    date = "2026-01-01T00:00:00Z"  # the context's clock, to the minute
    assert entry.query["date"] == date and entry.version["date"] == date
    assert all(f'[date:"{date}"]' in q for q in seen) and len(seen) == 2
    assert entry.query["elements"] == {"roads": 2, "areas": 2}
    assert [a.id for a in entry.assets] == ["roads", "areas"]
    assert all(a.checksum_source == "download" and a.sha256 and a.size for a in entry.assets)
    # the live data time a dated response reports never reaches the lock
    assert "2026-12-26" not in entry.model_dump_json()

    roads = overpass.read(ctx.cache_root / str(entry.assets[0].path))
    assert roads == [
        {"type": "w", "id": 5, "version": 1, "tags": {"highway": "footway"}},
        {"type": "w", "id": 7, "version": 3,
         "tags": {"highway": "residential", "lanes": "2", "parking:both": "lane"}},
    ]  # fmt: skip
    areas = overpass.read(ctx.cache_root / str(entry.assets[1].path))
    assert [(a["type"], a["id"]) for a in areas] == [("r", 3), ("w", 11)]
    assert areas[0]["relation"] == "multipolygon" and len(areas[0]["members"]) == 1
    assert areas[1]["tags"] == {"building": "yes", "historic": "castle"}
    assert areas[1]["geometry"][0] == [172.65, -43.38]


@respx.mock
def test_no_contributor_details_reach_the_cache(tmp_path: Path) -> None:
    _mock()
    ctx = make_context(tmp_path)
    entry = overpass.Overpass().resolve(DESC, ctx)
    for a in entry.assets:
        text = (ctx.cache_root / str(a.path)).read_text()
        for word in ("user", "uid", "changeset", "timestamp", "A Mapper", "4242"):
            assert word not in text
    assert not [p for p in ctx.cache_root.rglob("*") if p.is_file() and p.suffix != ".json"]


@respx.mock
def test_the_cache_does_not_depend_on_the_live_time_or_the_order(tmp_path: Path) -> None:
    for name in ("a", "b"):
        (tmp_path / name).mkdir()
    _mock()
    a = overpass.Overpass().resolve(DESC, make_context(tmp_path / "a"))
    respx.reset()
    _mock(roads=ROADS[::-1], areas=AREAS[::-1], live="2026-12-26T20:21:21Z")
    b = overpass.Overpass().resolve(DESC, make_context(tmp_path / "b"))
    assert [x.sha256 for x in a.assets] == [x.sha256 for x in b.assets]


@respx.mock
def test_acquire_uses_the_cache_and_refetches_the_same_date(tmp_path: Path) -> None:
    _mock()
    ctx = make_context(tmp_path)
    adapter = overpass.Overpass()
    entry = adapter.resolve(DESC, ctx)
    ctx.downloads.clear()
    assert adapter.acquire(entry, DESC, ctx) == entry and ctx.downloads == []

    for a in entry.assets:  # the cache is lost: the same dated queries are sent again
        (ctx.cache_root / str(a.path)).unlink()
    respx.reset()
    seen = _mock(live="2027-03-01T00:00:00Z")
    again = adapter.acquire(entry, DESC, ctx)
    assert again == entry and len(ctx.downloads) == 2
    assert all('[date:"2026-01-01T00:00:00Z"]' in q for q in seen)
    assert all((ctx.cache_root / str(a.path)).is_file() for a in again.assets)


@respx.mock
@pytest.mark.parametrize(
    "roads",
    [
        ROADS[:1],  # the data as at that date is no longer what was locked
        [],  # nothing where the lock had some
        {"elements": [], "remark": "runtime error: Query timed out"},  # a refusal
    ],
)
def test_acquire_fails_clearly_and_never_uses_live_data(tmp_path: Path, roads: Any) -> None:
    _mock()
    ctx = make_context(tmp_path)
    adapter = overpass.Overpass()
    entry = adapter.resolve(DESC, ctx)
    path = ctx.cache_root / str(entry.assets[0].path)
    path.unlink()
    respx.reset()
    _mock(roads=roads)
    with pytest.raises(SourceUnavailableError, match="2026-01-01T00:00:00Z"):
        adapter.acquire(entry, DESC, ctx)
    assert not path.exists()


@respx.mock
def test_a_failed_first_fetch_leaves_the_optional_source_out(tmp_path: Path) -> None:
    respx.get(url__startswith=overpass.ENDPOINT).mock(return_value=httpx.Response(429))
    profile = Profile(id="p", description="", aoi_id="a", region="nz", sources=["osm.way_tags"])
    result = resolve_sources(profile, [DESC], make_context(tmp_path))
    assert result.lock.entries == [] and "osm.way_tags" in result.skipped


def test_a_remark_is_an_error_and_the_allow_list_is_the_version() -> None:
    with pytest.raises(overpass.OverpassError, match="remark"):
        overpass.clean("roads", {"elements": [], "remark": "runtime error"}, overpass.ROAD_KEYS)
    assert overpass._key_digest({}) != overpass._key_digest({"road_keys": ["highway"]})


def test_queries() -> None:
    box = (172.6, -43.4, 172.7, -43.3)
    q = overpass.query_text("roads", box, "2026-01-01T00:00:00Z", {})
    assert q == (
        '[out:json][timeout:120][date:"2026-01-01T00:00:00Z"];'
        'way["highway"](-43.4,172.6,-43.3,172.7);out tags meta;'
    )
    q = overpass.query_text("areas", box, "2026-01-01T00:00:00Z", {})
    assert 'way["barrier"="city_wall"](-43.4,172.6,-43.3,172.7);' in q
    assert 'relation["historic"](-43.4,172.6,-43.3,172.7);' in q and q.endswith("out geom meta;")


def test_the_source_is_described_and_in_no_shipped_profile() -> None:
    root = Path(__file__).resolve().parents[4] / "config" / "sources"
    d = load_descriptors(root / "defaults.yml")["osm.way_tags"]
    assert d["adapter"] == "overpass" and d["role"] == "osm_tags" and d["required"] is False
    assert d["licence"] == "ODbL-1.0" and "OpenStreetMap" in d["attribution"]
    assert d["params"] == {}
    for profile in sorted((root / "profiles").glob("*.yml")):
        assert "osm.way_tags" not in profile.read_text(), profile.name
