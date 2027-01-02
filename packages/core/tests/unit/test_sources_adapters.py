# SPDX-License-Identifier: AGPL-3.0-or-later
"""Adapters and the resolve/acquire orchestration, all offline (respx-mocked)."""

from __future__ import annotations

import hashlib
import json
import zipfile
from pathlib import Path
from typing import Any

import geopandas as gpd
import httpx
import pytest
import respx
import shapely
from sources_helpers import SQUARE_NZTM, make_context, nztm_to_crs84

from three_dgeo_tiles.sources import overture as overture_mod
from three_dgeo_tiles.sources.base import Context, SourceUnavailableError
from three_dgeo_tiles.sources.config import CredentialSpec, Profile, SourceDescriptor
from three_dgeo_tiles.sources.nztiles import tiles_in_bounds
from three_dgeo_tiles.sources.registry import (
    SourceError,
    acquire_sources,
    coverage_markdown,
    resolve_and_acquire,
    resolve_sources,
)

STAC = "https://stac.example.org/elev/dem_1m/2193/"


def _desc(sid: str, adapter: str, role: str, params: dict[str, Any], **kw: Any) -> SourceDescriptor:
    return SourceDescriptor(
        id=sid,
        adapter=adapter,  # type: ignore[arg-type]
        role=role,  # type: ignore[arg-type]
        title=sid,
        licence="CC-BY-4.0",
        attribution="Test attribution",
        params=params,
        **kw,
    )


def _profile(*ids: str) -> Profile:
    return Profile(id="test", aoi_id="test-aoi", region="nz", halo_m=10, sources=list(ids))


def _mh(data: bytes) -> str:
    return "1220" + hashlib.sha256(data).hexdigest()


# --- stac_static -------------------------------------------------------------


def _mock_stac(capture_nztm: shapely.Geometry, *, extra_item: bool = True) -> dict[str, bytes]:
    """Mock a LINZ-style static collection; return asset bodies by item id."""
    capture = json.dumps(
        {
            "type": "FeatureCollection",
            "features": [
                {
                    "type": "Feature",
                    "properties": {},
                    "geometry": shapely.geometry.mapping(nztm_to_crs84(capture_nztm)),
                }
            ],
        }
    ).encode()
    halo = shapely.box(*SQUARE_NZTM).buffer(10, join_style="mitre")
    names = [t.name for t in tiles_in_bounds(halo.bounds, 10000)]
    bodies: dict[str, bytes] = {}
    links = []
    for name in names + (["BW25_10000_0101"] if extra_item else []):
        body = f"tiff:{name}".encode()
        bodies[name] = body
        links.append({"rel": "item", "href": f"./{name}.json"})
        if name in names:
            xmin, ymin, xmax, ymax = SQUARE_NZTM
            geom = shapely.box(xmin - 500, ymin - 500, xmax + 500, ymax + 500)
        else:
            geom = shapely.box(1600000, 5100000, 1601000, 5101000)  # far away
        item = {
            "id": name,
            "geometry": shapely.geometry.mapping(nztm_to_crs84(geom)),
            "properties": {
                "start_datetime": "2023-01-02T00:00:00Z",
                "end_datetime": "2023-02-03T00:00:00Z",
            },
            "assets": {"visual": {"href": f"./{name}.tiff", "file:checksum": _mh(body)}},
        }
        respx.get(STAC + f"{name}.json").mock(return_value=httpx.Response(200, json=item))
        respx.get(STAC + f"{name}.tiff").mock(return_value=httpx.Response(200, content=body))
    coll = {
        "id": "01TESTCOLLECTION",
        "title": "Test DEM",
        "providers": [{"name": "Test Council", "roles": ["licensor"]}],
        "links": links,
        "assets": {
            "capture_area": {"href": "./capture-area.geojson", "file:checksum": _mh(capture)}
        },
    }
    respx.get(STAC + "collection.json").mock(return_value=httpx.Response(200, json=coll))
    respx.get(STAC + "capture-area.geojson").mock(return_value=httpx.Response(200, content=capture))
    return bodies


def _stac_desc(download: bool = True) -> SourceDescriptor:
    return _desc(
        "linz.test_dem",
        "stac_static",
        "dem",
        {
            "collection_url": STAC + "collection.json",
            "sheet_scale": 10000,
            "download": download,
            "min_coverage": 0.99,
        },
    )


@respx.mock
def test_stac_resolve_and_acquire(tmp_path: Path) -> None:
    bodies = _mock_stac(shapely.box(*SQUARE_NZTM).buffer(1000))
    ctx = make_context(tmp_path)
    desc = _stac_desc()
    result = resolve_sources(_profile(desc.id), [desc], ctx)
    entry = result.lock.entry(desc.id)
    assert entry.coverage == 1.0
    assert entry.version["licensor"] == "Test Council"
    assert entry.version["capture_start"] == "2023-01-02T00:00:00Z"
    assert "BW25_10000_0101" not in entry.version["items"]  # outside the AOI
    data = [a for a in entry.assets if a.role == "data"]
    assert data and all(a.checksum_source == "stac_file_checksum" for a in data)

    lock = acquire_sources(result.lock, {desc.id: desc}, ctx)
    for a in lock.entry(desc.id).assets:
        assert a.path is not None
        assert (ctx.cache_root / a.path).is_file()
        if a.role == "data":
            assert (ctx.cache_root / a.path).read_bytes() == bodies[a.id]
    n = len(ctx.downloads)
    acquire_sources(lock, {desc.id: desc}, ctx)
    assert len(ctx.downloads) == n  # rerun from the lock downloads nothing


@respx.mock
def test_stac_record_only(tmp_path: Path) -> None:
    _mock_stac(shapely.box(*SQUARE_NZTM).buffer(1000))
    ctx = make_context(tmp_path)
    desc = _stac_desc(download=False)
    lock = acquire_sources(
        resolve_sources(_profile(desc.id), [desc], ctx).lock, {desc.id: desc}, ctx
    )
    data = [a for a in lock.entry(desc.id).assets if a.role == "data"]
    assert data and all(a.path is None and a.sha256 for a in data)
    assert not any(u.endswith(".tiff") for u in ctx.downloads)


@respx.mock
def test_stac_coverage_gap_fails(tmp_path: Path) -> None:
    xmin, ymin, xmax, ymax = SQUARE_NZTM
    _mock_stac(shapely.box(xmin - 500, ymin - 500, (xmin + xmax) / 2, ymax + 500))  # half
    ctx = make_context(tmp_path)
    with pytest.raises(SourceError, match=r"covers 50\.0% of the AOI"):
        resolve_sources(_profile("linz.test_dem"), [_stac_desc()], ctx)


@respx.mock
def test_stac_checksum_mismatch_fails(tmp_path: Path) -> None:
    _mock_stac(shapely.box(*SQUARE_NZTM).buffer(1000))
    ctx = make_context(tmp_path)
    desc = _stac_desc()
    lock = resolve_sources(_profile(desc.id), [desc], ctx).lock
    name = next(a.id for a in lock.entry(desc.id).assets if a.role == "data")
    respx.get(STAC + f"{name}.tiff").mock(return_value=httpx.Response(200, content=b"tampered"))
    with pytest.raises(RuntimeError, match="sha256 mismatch"):
        acquire_sources(lock, {desc.id: desc}, ctx)


# --- http_bulk_tiles -----------------------------------------------------------

OT = "https://ot.example.org/pc-bulk/TEST/"


def _index_zip(tmp: Path) -> bytes:
    xmin, ymin, xmax, ymax = SQUARE_NZTM
    tiles = {
        "t_in.laz": shapely.box(xmin - 100, ymin - 100, xmax + 100, ymax + 100),
        "t_halo.laz": shapely.box(xmax + 5, ymin, xmax + 50, ymax),  # only touches the halo
        "t_far.laz": shapely.box(xmax + 5000, ymin, xmax + 6000, ymax),
    }
    gdf = gpd.GeoDataFrame(
        {"file_name": list(tiles)}, geometry=list(tiles.values()), crs="EPSG:2193"
    )
    shp_dir = tmp / "idx"
    shp_dir.mkdir()
    gdf.to_file(shp_dir / "TEST_TileIndex.shp")
    zpath = tmp / "TEST_TileIndex.zip"
    with zipfile.ZipFile(zpath, "w") as z:
        for f in sorted(shp_dir.iterdir()):
            z.write(f, f.name)
    return zpath.read_bytes()


@respx.mock
def test_http_bulk_tiles(tmp_path: Path) -> None:
    respx.get(OT + "TEST_TileIndex.zip").mock(
        return_value=httpx.Response(200, content=_index_zip(tmp_path))
    )
    for name in ("t_in.laz", "t_halo.laz"):
        body = name.encode() * 100
        respx.head(OT + name).mock(
            return_value=httpx.Response(200, headers={"content-length": str(len(body))})
        )
        respx.get(OT + name).mock(return_value=httpx.Response(200, content=body))
    desc = _desc(
        "opentopography.test",
        "http_bulk_tiles",
        "lidar",
        {
            "collection": "TEST",
            "index_url": OT + "TEST_TileIndex.zip",
            "base_url": OT,
            "expected_aoi_tiles": ["t_in.laz"],
        },
    )
    ctx = make_context(tmp_path)
    result = resolve_sources(_profile(desc.id), [desc], ctx)
    entry = result.lock.entry(desc.id)
    assert [a.id for a in entry.assets if a.role == "data"] == ["t_halo.laz", "t_in.laz"]
    assert entry.version["tiles_in_aoi"] == 1 and entry.coverage == 1.0
    lock = acquire_sources(result.lock, {desc.id: desc}, ctx)
    assert all(a.sha256 and a.path for a in lock.entry(desc.id).assets)
    n = len(ctx.downloads)
    acquire_sources(lock, {desc.id: desc}, ctx)
    assert len(ctx.downloads) == n


@respx.mock
def test_http_bulk_tiles_missing_expected_tile(tmp_path: Path) -> None:
    respx.get(OT + "TEST_TileIndex.zip").mock(
        return_value=httpx.Response(200, content=_index_zip(tmp_path))
    )
    respx.head(url__startswith=OT).mock(return_value=httpx.Response(200))
    desc = _desc(
        "opentopography.test",
        "http_bulk_tiles",
        "lidar",
        {
            "collection": "TEST",
            "index_url": OT + "TEST_TileIndex.zip",
            "base_url": OT,
            "expected_aoi_tiles": ["t_in.laz", "t_gone.laz"],
        },
    )
    with pytest.raises(SourceError, match=r"t_gone\.laz"):
        resolve_sources(_profile(desc.id), [desc], make_context(tmp_path))


def _mk(path: Path) -> Path:
    path.mkdir()
    return path


@respx.mock
def test_http_bulk_tiles_url_field(tmp_path: Path) -> None:
    """Tiles in sub-folders: the index's URL column is used, and must stay under base_url."""
    import io

    xmin, ymin, xmax, ymax = SQUARE_NZTM
    gdf = gpd.GeoDataFrame(
        {"file_name": ["a.laz"], "URL": [OT + "Addendum3/a.laz"]},
        geometry=[shapely.box(xmin - 100, ymin - 100, xmax + 100, ymax + 100)],
        crs="EPSG:2193",
    )
    (tmp_path / "idx").mkdir()
    gdf.to_file(tmp_path / "idx" / "TEST_TileIndex.shp")
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        for f in sorted((tmp_path / "idx").iterdir()):
            z.write(f, f.name)
    respx.get(OT + "TEST_TileIndex.zip").mock(
        return_value=httpx.Response(200, content=buf.getvalue())
    )
    respx.head(OT + "Addendum3/a.laz").mock(
        return_value=httpx.Response(200, headers={"content-length": "3"})
    )
    params = {"collection": "TEST", "index_url": OT + "TEST_TileIndex.zip", "url_field": "URL"}
    desc = _desc("opentopography.test", "http_bulk_tiles", "lidar", {**params, "base_url": OT})
    lock = resolve_sources(_profile(desc.id), [desc], make_context(_mk(tmp_path / "a"))).lock
    assert [a.url for a in lock.entry(desc.id).assets if a.role == "data"] == [
        OT + "Addendum3/a.laz"
    ]
    other = _desc(
        "opentopography.test", "http_bulk_tiles", "lidar", {**params, "base_url": OT + "Other/"}
    )
    with pytest.raises(SourceError, match="not under"):
        resolve_sources(_profile(other.id), [other], make_context(_mk(tmp_path / "b")))


# --- overture ------------------------------------------------------------------


@respx.mock
def test_overture_resolve_and_acquire(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    respx.get(f"{overture_mod.STAC_ROOT}/catalog.json").mock(
        return_value=httpx.Response(200, json={"latest": "2099-01-01.0"})
    )
    respx.get(f"{overture_mod.STAC_ROOT}/2099-01-01.0/catalog.json").mock(
        return_value=httpx.Response(200, json={"schema:version": "9.9.9"})
    )
    calls: list[tuple[str, tuple[float, ...]]] = []

    def fake_extract(src: str, dest: str, bbox: tuple[float, float, float, float]) -> None:
        calls.append((src, bbox))
        Path(dest).write_bytes(b"PAR1-fake")

    monkeypatch.setattr(overture_mod, "query_extract", fake_extract)
    desc = _desc(
        "overture.buildings", "overture", "buildings", {"theme": "buildings", "type": "building"}
    )
    ctx = make_context(tmp_path)
    result = resolve_sources(_profile(desc.id), [desc], ctx)
    entry = result.lock.entry(desc.id)
    assert entry.version == {
        "release": "2099-01-01.0",
        "schema_version": "9.9.9",
        "theme": "buildings",
        "type": "building",
    }
    lock = acquire_sources(result.lock, {desc.id: desc}, ctx)
    asset = lock.entry(desc.id).assets[0]
    assert asset.sha256 == hashlib.sha256(b"PAR1-fake").hexdigest()
    assert "release/2099-01-01.0/theme=buildings/type=building" in calls[0][0]
    xmin, ymin, xmax, ymax = calls[0][1]
    assert 172 < xmin < xmax < 173 and -44 < ymin < ymax < -43

    acquire_sources(lock, {desc.id: desc}, ctx)
    assert len(calls) == 1  # cached extract reused

    def expired(*_: object) -> None:
        raise OSError("404")

    (ctx.cache_root / str(asset.path)).unlink()
    monkeypatch.setattr(overture_mod, "query_extract", expired)
    with pytest.raises(SourceUnavailableError, match="expired"):
        acquire_sources(lock, {desc.id: desc}, ctx)


# --- local_file, offline, and the registry -------------------------------------


def _local(tmp: Path) -> SourceDescriptor:
    f = tmp / "manual" / "buildings.parquet"
    f.parent.mkdir(parents=True)
    f.write_bytes(b"local data")
    return _desc(
        "overture.buildings", "local_file", "buildings", {"paths": [str(f)], "version": "manual"}
    )


def test_offline_local_file_resolve_and_acquire(tmp_path: Path) -> None:
    """With the network blocked, a local_file profile resolves and acquires."""
    desc = _local(tmp_path)
    ctx = make_context(tmp_path)
    with respx.mock(assert_all_mocked=True):  # any real request would raise
        result = resolve_sources(_profile(desc.id), [desc], ctx)
        lock = acquire_sources(result.lock, {desc.id: desc}, ctx)
    assert lock.entry(desc.id).assets[0].sha256 == hashlib.sha256(b"local data").hexdigest()
    assert ctx.downloads == []
    Path(desc.params["paths"][0]).write_bytes(b"changed")
    with pytest.raises(SourceUnavailableError, match="changed"):
        acquire_sources(lock, {desc.id: desc}, ctx)


def test_optional_source_without_key_is_skipped(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.delenv("TEST_LDS_API_KEY", raising=False)
    keyed = _desc(
        "linz.outlines",
        "lds_wfs",
        "building_outlines",
        {},
        required=False,
        credential=CredentialSpec(env="TEST_LDS_API_KEY", query_param="key"),
    )
    local = _local(tmp_path)
    with respx.mock(assert_all_mocked=True):
        result = resolve_sources(
            _profile(local.id, keyed.id), [local, keyed], make_context(tmp_path)
        )
    assert [e.source_id for e in result.lock.entries] == [local.id]
    assert "TEST_LDS_API_KEY is not set" in result.skipped["linz.outlines"]
    assert "Skipped optional sources" in coverage_markdown(result)


def test_required_source_with_bad_params_fails(tmp_path: Path) -> None:
    desc = _desc("linz.outlines", "lds_wfs", "building_outlines", {})  # no layer
    with pytest.raises(SourceError, match=r"linz\.outlines"):
        resolve_sources(_profile(desc.id), [desc], make_context(tmp_path))


def test_lock_for_other_aoi_is_rejected(tmp_path: Path) -> None:
    desc = _local(tmp_path)
    ctx = make_context(tmp_path)
    lock = resolve_sources(_profile(desc.id), [desc], ctx).lock
    other = lock.model_copy(update={"aoi_sha256": "0" * 64})
    with pytest.raises(SourceError, match="different AOI"):
        acquire_sources(other, {desc.id: desc}, ctx)


def test_context_paths(tmp_path: Path) -> None:
    ctx: Context = make_context(tmp_path)
    d = ctx.source_dir("linz.elevation.dem_1m", "01ABC")
    assert d == ctx.cache_root / "linz" / "linz.elevation.dem_1m" / "01ABC"
    assert ctx.rel(d / "x.tif") == "linz/linz.elevation.dem_1m/01ABC/x.tif"


def test_user_parcel_file_and_missing_key(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """#46: a parcel file of the user's (local_file, role parcels) resolves; LINZ
    parcels without the key are skipped, so the build goes on with the plot rules."""
    from three_dgeo_tiles.sources.config import CredentialSpec

    f = tmp_path / "parcels.geojson"
    f.write_text('{"type": "FeatureCollection", "features": []}')
    mine = _desc("user.parcels", "local_file", "parcels", {"paths": [str(f)]})
    ctx = make_context(tmp_path)
    res = resolve_sources(_profile(mine.id), [mine], ctx)
    assert [e.role for e in res.lock.entries] == ["parcels"]
    monkeypatch.delenv("LINZ_DATA_SERVICE_API_KEY", raising=False)
    cred = CredentialSpec(env="LINZ_DATA_SERVICE_API_KEY", header="Authorization",
                          header_prefix="key ")  # fmt: skip
    linz = _desc("linz.parcels", "lds_wfs", "parcels", {"layer": 50772},
                 required=False, credential=cred)  # fmt: skip
    res = resolve_sources(_profile(linz.id), [linz], ctx)
    assert res.lock.entries == [] and "not set" in res.skipped["linz.parcels"]


WC = "https://wc.example.org/v200/ESA_WorldCover_10m_2021_v200_{tile}_Map.tif"


@respx.mock
def test_grid_tiles_resolve_and_acquire(tmp_path: Path) -> None:
    """ADR 0057: the AOI near Kaiapoi is in cell S45E171; acquire caches and checks it."""
    body = b"tile" * 100
    url = WC.format(tile="S45E171")
    respx.head(url).mock(
        return_value=httpx.Response(200, headers={"content-length": str(len(body))})
    )
    respx.get(url).mock(return_value=httpx.Response(200, content=body))
    desc = _desc(
        "esa.test_worldcover", "grid_tiles", "land_cover_grid",
        {"product": "v200-2021", "grid_deg": 3, "url_template": WC},
    )  # fmt: skip
    ctx = make_context(tmp_path)
    result = resolve_sources(_profile(desc.id), [desc], ctx)
    entry = result.lock.entry(desc.id)
    assert entry.version["tiles"] == ["S45E171"] and entry.version["missing"] == []
    assert entry.coverage == 1.0
    lock = acquire_sources(result.lock, {desc.id: desc}, ctx)
    (a,) = lock.entry(desc.id).assets
    assert a.sha256 == hashlib.sha256(body).hexdigest() and a.size == len(body)


@respx.mock
def test_grid_tiles_ocean_only_is_a_coverage_error(tmp_path: Path) -> None:
    respx.head(WC.format(tile="S45E171")).mock(return_value=httpx.Response(404))
    desc = _desc(
        "esa.test_worldcover", "grid_tiles", "land_cover_grid",
        {"product": "v200-2021", "url_template": WC},
    )  # fmt: skip
    with pytest.raises(SourceError, match="no published tile"):
        resolve_sources(_profile(desc.id), [desc], make_context(tmp_path))


@respx.mock
def test_zenodo_cog_resolve_and_window_extract(tmp_path: Path) -> None:
    """ADR 0058: resolve records Zenodo's checksum and the CRS84 window; the window
    extract of a (here local) tiled GeoTIFF is reproducible."""
    import numpy as np
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles.sources.zenodo_cog import extract_window

    respx.get("https://zenodo.org/api/records/123").mock(
        return_value=httpx.Response(
            200,
            json={
                "doi": "10.5281/zenodo.123",
                "metadata": {"version": "3.0.0"},
                "files": [{"key": "lcz.tif", "size": 99, "checksum": "md5:abc"}],
            },
        )
    )
    desc = _desc("demo.lcz", "zenodo_cog", "lcz_grid", {"record": "123", "file": "lcz.tif"})
    ctx = make_context(tmp_path)
    entry = resolve_sources(_profile(desc.id), [desc], ctx).lock.entry(desc.id)
    assert entry.version["file_checksum"] == "md5:abc"
    w = entry.version["window_crs84"]
    assert 172.6 < w[0] < w[2] < 172.7 and -43.4 < w[1] < w[3] < -43.3

    src = tmp_path / "global.tif"
    with rasterio.open(
        src, "w", driver="GTiff", width=400, height=400, count=1, dtype="uint8",
        crs="EPSG:4326", transform=from_origin(172.5, -43.2, 0.001, 0.001), nodata=0,
        tiled=True, blockxsize=256, blockysize=256,
    ) as dst:  # fmt: skip
        dst.write((np.arange(400 * 400) % 17 + 1).astype("uint8").reshape(1, 400, 400))
    a, b = tmp_path / "a.tif", tmp_path / "b.tif"
    extract_window(str(src), tuple(w), a)
    extract_window(str(src), tuple(w), b)
    assert a.read_bytes() == b.read_bytes()
    with rasterio.open(a) as r:
        assert r.bounds.left <= w[0] and r.bounds.right >= w[2]
        assert r.width < 200 and r.crs.to_epsg() == 4326


# --- http_file (ADR 0076) ------------------------------------------------------


def _register_zip(points: list[tuple[float, float]]) -> bytes:
    import io

    rows = "\n".join(f"{i}\t{x}\t{y}" for i, (x, y) in enumerate(points, 1))
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("gebaeude.csv", "EGID\tGKODE\tGKODN\n" + rows + "\n")
    return buf.getvalue()


def _register_desc(min_coverage: float = 0.9) -> SourceDescriptor:
    return _desc(
        "bfs.test_register",
        "http_file",
        "building_register",
        {
            "url": "https://register.example.org/zh.zip",
            "points": {"member": "gebaeude.csv", "x": "GKODE", "y": "GKODN"},
            "min_coverage": min_coverage,
        },
        crs="EPSG:2193",
    )


@respx.mock
def test_http_file_resolve_and_acquire(tmp_path: Path) -> None:
    xmin, ymin, xmax, ymax = SQUARE_NZTM
    body = _register_zip(
        [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax), (xmin + 5, ymin + 5)]
    )
    route = respx.get("https://register.example.org/zh.zip").mock(
        return_value=httpx.Response(200, content=body)
    )
    desc = _register_desc()
    ctx = make_context(tmp_path)
    entry = resolve_sources(_profile(desc.id), [desc], ctx).lock.entry(desc.id)
    asset = entry.assets[0]
    assert asset.sha256 == hashlib.sha256(body).hexdigest() and asset.size == len(body)
    assert entry.coverage == pytest.approx(1.0) and entry.query["points"]["x"] == "GKODE"
    lock = acquire_sources(
        resolve_sources(_profile(desc.id), [desc], ctx).lock, {desc.id: desc}, ctx
    )
    n = route.call_count
    acquire_sources(lock, {desc.id: desc}, ctx)  # cached and matching: no request
    assert route.call_count == n


@respx.mock
def test_http_file_coverage_gap_fails(tmp_path: Path) -> None:
    xmin, ymin, xmax, ymax = SQUARE_NZTM
    mid = (xmin + xmax) / 2
    body = _register_zip([(xmin, ymin), (mid, ymin), (mid, ymax), (xmin, ymax)])
    respx.get("https://register.example.org/zh.zip").mock(
        return_value=httpx.Response(200, content=body)
    )
    desc = _register_desc().model_copy(update={"required": True})
    with pytest.raises(SourceError, match="covers"):
        resolve_sources(_profile(desc.id), [desc], make_context(tmp_path))


@respx.mock
def test_http_file_changed_upstream_fails_loudly(tmp_path: Path) -> None:
    xmin, ymin, xmax, ymax = SQUARE_NZTM
    pts = [(xmin, ymin), (xmax, ymin), (xmax, ymax), (xmin, ymax)]
    url = "https://register.example.org/zh.zip"
    respx.get(url).mock(return_value=httpx.Response(200, content=_register_zip(pts)))
    desc = _register_desc()
    ctx = make_context(tmp_path)
    lock = acquire_sources(
        resolve_sources(_profile(desc.id), [desc], ctx).lock, {desc.id: desc}, ctx
    )
    cached = ctx.cache_root / str(lock.entry(desc.id).assets[0].path)
    cached.unlink()
    respx.get(url).mock(return_value=httpx.Response(200, content=_register_zip(pts[:3] + pts)))
    with pytest.raises(Exception, match=r"sha256|size"):
        acquire_sources(lock, {desc.id: desc}, ctx)


@respx.mock
def test_a_new_lock_leaves_out_an_optional_source_that_fails_to_download(tmp_path: Path) -> None:
    # procgen, 28 December 2026: a 504 from an optional source stopped acquire for a new AOI
    bodies = _mock_stac(shapely.box(*SQUARE_NZTM).buffer(1000))
    for name in bodies:
        respx.get(STAC + f"{name}.tiff").mock(return_value=httpx.Response(504))
    ctx = make_context(tmp_path)
    desc = _stac_desc().model_copy(update={"required": False})
    res = resolve_and_acquire(_profile(desc.id), [desc], ctx)
    assert res.lock.entries == [] and "504" in res.skipped[desc.id]
    # a required source still stops the run
    with pytest.raises(Exception, match="504"):
        resolve_and_acquire(_profile(desc.id), [_stac_desc()], ctx)
