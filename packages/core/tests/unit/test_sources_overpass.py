# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``overpass`` adapter (ADR 0131), offline (respx-mocked)."""

from __future__ import annotations

from pathlib import Path
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx
import pytest
import respx
import shapely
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


# --- the boundaries role (ADR 0142) ------------------------------------------------

BOUNDS = SourceDescriptor(
    id="osm.boundaries",
    adapter="overpass",
    role="osm_boundaries",
    title="OpenStreetMap boundaries",
    licence="ODbL-1.0",
    attribution="© OpenStreetMap contributors (ODbL)",
    required=False,
    params={"levels": [2, 4, 5, 6]},
)
WEST = [{"type": "area", "id": 3600000002, **WHO,
         "tags": {"admin_level": "2", "ISO3166-1": "AA", "name": "Aland"}},
        {"type": "area", "id": 3600000004,
         "tags": {"admin_level": "4", "ISO3166-2": "AA-W", "name": "West"}}]  # fmt: skip
EAST = [{"type": "area", "id": 3600000005,
         "tags": {"admin_level": "6", "ref:gss": "E06000057", "ISO3166-2": "GB-NBL"}},
        {"type": "area", "id": 3600000003,
         "tags": {"admin_level": "2", "ISO3166-1": "BB"}}]  # fmt: skip


def _mock_bounds(split: bool = True) -> list[str]:
    """Boundary ways: one meridian through the middle of the asked box (or none).
    ``is_in``: west of it country AA and subdivision AA-W, east of it BB and a region."""
    import re

    seen: list[str] = []
    mid: list[float] = []

    def handler(request: httpx.Request) -> httpx.Response:
        q = parse_qs(urlsplit(str(request.url)).query)["data"][0]
        seen.append(q)
        if "is_in" not in q:
            s_, w, n, e = (
                float(v) for v in re.search(r"way\(r\)\(([-\d.,]+)\)", q).group(1).split(",")
            )
            mid[:] = [(w + e) / 2]
            line = [{"lat": s_ - 1, "lon": mid[0]}, {"lat": n + 1, "lon": mid[0]}]
            ways = [{"type": "way", "id": 9, **WHO, "geometry": line, "tags": {"name": "x"}}]
            return httpx.Response(200, json=_response(ways if split else []))
        elements: list[dict[str, Any]] = []
        for lat, lon in re.findall(r"is_in\(([-\d.]+),([-\d.]+)\)", q):
            del lat
            elements += [*(WEST if float(lon) < mid[0] else EAST), {"type": "count", "id": 0}]
        return httpx.Response(200, json=_response(elements))

    respx.get(url__startswith=overpass.ENDPOINT).mock(side_effect=handler)
    return seen


@respx.mock
def test_boundaries_cut_the_box_and_ask_about_each_cell(tmp_path: Path) -> None:
    seen = _mock_bounds()
    ctx = make_context(tmp_path)
    entry = overpass.Overpass().resolve(BOUNDS, ctx)
    assert [a.id for a in entry.assets] == ["boundaries", "cells"] and len(seen) == 2
    assert 'rel["boundary"="administrative"]["admin_level"~"^(2|4|5|6)$"]' in seen[0]
    assert seen[0].endswith("out geom;") and "meta" not in seen[0]  # no contributor data asked
    assert seen[1].count("is_in(") == 2 and '[date:"2026-01-01T00:00:00Z"]' in seen[0]
    assert "[date:" not in seen[1]  # is_in answers from today's areas whatever the date
    assert len(entry.query["points"]) == 2 and entry.query["cells_left_out"] == 0

    ways = overpass.read(ctx.cache_root / str(entry.assets[0].path))
    assert [sorted(w) for w in ways] == [["geometry", "id", "type"]]
    answers = overpass.read(ctx.cache_root / str(entry.assets[1].path))
    assert [a["point"] for a in answers] == entry.query["points"]  # west first
    assert answers[0]["areas"] == [
        {"id": 3600000002, "admin_level": "2", "iso3166_1": "AA"},
        {"id": 3600000004, "admin_level": "4", "iso3166_2": "AA-W"},
    ]
    assert answers[1]["areas"] == [
        {"id": 3600000003, "admin_level": "2", "iso3166_1": "BB"},
        {"id": 3600000005, "admin_level": "6", "iso3166_2": "GB-NBL", "gss": "E06000057"},
    ]
    text = (ctx.cache_root / str(entry.assets[1].path)).read_text()
    assert "Aland" not in text and "Mapper" not in text  # codes only: names change

    # replay: the cache, then the same dated queries about the same points
    adapter = overpass.Overpass()
    adapter.acquire(entry, BOUNDS, ctx)
    assert len(seen) == 2
    for a in entry.assets:
        (ctx.cache_root / str(a.path)).unlink()
    adapter.acquire(entry, BOUNDS, ctx)
    assert seen[2:] == seen[:2]


@respx.mock
def test_no_boundary_in_the_box_is_one_cell(tmp_path: Path) -> None:
    seen = _mock_bounds(split=False)
    entry = overpass.Overpass().resolve(BOUNDS, make_context(tmp_path))
    assert entry.query["elements"] == {"boundaries": 0, "cells": 1}
    assert seen[1].count("is_in(") == 1


@respx.mock
def test_many_cells_are_asked_about_in_several_requests(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    seen = _mock_bounds()
    monkeypatch.setattr(overpass, "CELLS_PER_GET", 1)
    entry = overpass.Overpass().resolve(BOUNDS, make_context(tmp_path))
    assert [q.count("is_in(") for q in seen] == [0, 1, 1]
    assert entry.query["elements"] == {"boundaries": 1, "cells": 2}
    monkeypatch.setattr(overpass, "MAX_CELLS", 1)  # the smaller cell is left out, and said
    (tmp_path / "b").mkdir()
    entry = overpass.Overpass().resolve(BOUNDS, make_context(tmp_path / "b"))
    assert entry.query["cells_left_out"] == 1 and len(entry.query["points"]) == 1


def test_cells_keep_an_enclave_and_answers_must_match_the_points() -> None:
    box = (0.0, 0.0, 4.0, 2.0)
    ring = [[1, 0.5], [2, 0.5], [2, 1.5], [1, 1.5], [1, 0.5]]
    got = overpass.cells([{"geometry": ring}, {"geometry": [[3, -1], [3, 3]]}], box)
    assert sorted(round(c.area, 6) for c in got) == [1.0, 2.0, 5.0]  # enclave, east, the rest
    assert all(c.covers(shapely.Point(overpass.cell_point(c))) for c in got)
    assert overpass.cells([{"geometry": [[9, 9], [9.5, 9.5]]}], box)[0].area == 8.0  # outside
    with pytest.raises(overpass.OverpassError, match="answers"):
        overpass.clean("cells", {"elements": [{"type": "count"}]}, [(0, 0), (1, 1)])
    with pytest.raises(overpass.OverpassError, match="more answers"):
        overpass.clean("cells", {"elements": [{"type": "count"}, {"type": "count"}]}, [(0, 0)])


def test_the_boundaries_source_is_described_and_in_no_shipped_profile() -> None:
    root = Path(__file__).resolve().parents[4] / "config" / "sources"
    d = load_descriptors(root / "defaults.yml")["osm.boundaries"]
    assert d["adapter"] == "overpass" and d["role"] == "osm_boundaries" and d["required"] is False
    assert d["licence"] == "ODbL-1.0" and d["params"] == {"levels": [2, 4, 5, 6]}
    for profile in sorted((root / "profiles").glob("*.yml")):
        assert "osm.boundaries" not in profile.read_text(), profile.name


# --- the tree points role (ADR 0151, step 2) ---------------------------------------
TREES_DESC = SourceDescriptor(
    id="osm.trees",
    adapter="overpass",
    role="tree_points",
    title="OpenStreetMap trees",
    licence="ODbL-1.0",
    attribution="© OpenStreetMap contributors (ODbL)",
    required=False,
)
TREES = [
    {"type": "node", "id": 31, "version": 2, **WHO, "lat": -43.381234567, "lon": 172.651,
     "tags": {"natural": "tree", "species": "Quercus robur", "genus": "Quercus",
              "denotation": "landmark", "note": "planted 1990"}},
    {"type": "node", "id": 30, "version": 1, **WHO, "lat": -43.382, "lon": 172.652,
     "tags": {"natural": "tree", "genus": "Pinus", "leaf_type": "needleleaved"}},
    # the same node again, as a second selection returns it
    {"type": "node", "id": 31, "version": 2, **WHO, "lat": -43.381234567, "lon": 172.651,
     "tags": {"natural": "tree", "species": "Quercus robur", "genus": "Quercus"}},
]  # fmt: skip


@respx.mock
def test_tree_points_fetch_named_trees_only_with_their_position(tmp_path: Path) -> None:
    seen: list[str] = []

    def handler(request: httpx.Request) -> httpx.Response:
        seen.append(parse_qs(urlsplit(str(request.url)).query)["data"][0])
        return httpx.Response(200, json=_response(TREES))

    respx.get(url__startswith=overpass.ENDPOINT).mock(side_effect=handler)
    ctx = make_context(tmp_path)
    entry = overpass.Overpass().resolve(TREES_DESC, ctx)
    assert len(seen) == 1 and seen[0].endswith("out meta;")
    assert 'node["natural"="tree"]["species"]' in seen[0]
    assert 'node["natural"="tree"]["genus"]' in seen[0]
    assert [a.id for a in entry.assets] == ["trees"] and entry.query["elements"] == {"trees": 2}
    trees = overpass.read(ctx.cache_root / str(entry.assets[0].path))
    assert [t["id"] for t in trees] == [30, 31]
    assert trees[1] == {
        "type": "n", "id": 31, "version": 2, "lon": 172.651, "lat": -43.3812346,
        "tags": {"genus": "Quercus", "natural": "tree", "species": "Quercus robur"},
    }  # fmt: skip
    text = (ctx.cache_root / str(entry.assets[0].path)).read_text()
    assert "Mapper" not in text and "4242" not in text and "changeset" not in text
    # the roads and areas sources keep their version; a tree allow-list is its own
    assert overpass._key_digest({}, trees=True) != overpass._key_digest({})
    assert overpass._key_digest({}, trees=True) != overpass._key_digest(
        {"tree_keys": ["species"]}, trees=True
    )


@respx.mock
def test_no_trees_in_the_box_is_not_an_error(tmp_path: Path) -> None:
    respx.get(url__startswith=overpass.ENDPOINT).mock(
        return_value=httpx.Response(200, json=_response([]))
    )
    entry = overpass.Overpass().resolve(TREES_DESC, make_context(tmp_path))
    assert entry.query["elements"] == {"trees": 0}


def test_the_tree_points_source_is_described_and_in_no_shipped_profile() -> None:
    root = Path(__file__).resolve().parents[4] / "config" / "sources"
    d = load_descriptors(root / "defaults.yml")["osm.trees"]
    assert d["adapter"] == "overpass" and d["role"] == "tree_points" and d["required"] is False
    assert d["licence"] == "ODbL-1.0" and "OpenStreetMap" in d["attribution"]
    for profile in sorted((root / "profiles").glob("*.yml")):
        assert "osm.trees" not in profile.read_text(), profile.name
