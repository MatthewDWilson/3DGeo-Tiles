# SPDX-License-Identifier: AGPL-3.0-or-later
"""``url_cog`` (ADR 0097): an AOI window of a GeoTIFF at a fixed URL; the HEAD headers
identify the version, the extract's sha256 is locked, and a re-acquire reuses it."""

from __future__ import annotations

from pathlib import Path

import httpx
import numpy as np
import pytest
import respx

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.sources import url_cog
from three_dgeo_tiles.sources.base import Context, CoverageError
from three_dgeo_tiles.sources.config import Profile, SourceDescriptor
from three_dgeo_tiles.sources.http import HttpClient
from three_dgeo_tiles.sources.registry import acquire_sources, resolve_sources

ROOT = Path(__file__).resolve().parents[4]
URL = "https://bucket.example.org/chm/210110201.tif"


@pytest.fixture
def br(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "br-utm21")


def _ctx(tmp: Path) -> Context:
    return Context(
        load_aoi(ROOT / "aois" / "tapajos-tap-a03.geojson", "tapajos-tap-a03"),
        50.0,
        tmp / "cache" / "sources",
        HttpClient(wait_multiplier=0.0),
        now=lambda: "2026-01-01T00:00:00Z",
    )


def _desc() -> SourceDescriptor:
    return SourceDescriptor(
        id="meta.chm_test", adapter="url_cog", role="canopy_height_grid", title="t",
        licence="CC-BY-4.0", attribution="t", params={"url": URL},
    )  # fmt: skip


def _raster(path: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin

    a = np.arange(400 * 400, dtype="uint8").reshape(1, 400, 400)
    with rasterio.open(
        path, "w", driver="GTiff", width=400, height=400, count=1, dtype="uint8",
        crs="EPSG:4326", transform=from_origin(-54.97, -3.10, 0.0001, 0.0001),
    ) as dst:  # fmt: skip
        dst.write(a)


@respx.mock
def test_resolve_and_acquire_a_window(
    br: None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    respx.head(URL).mock(
        return_value=httpx.Response(200, headers={"content-length": "871784523", "etag": '"abc"'})
    )
    src = tmp_path / "src.tif"
    _raster(src)
    real = url_cog.extract_window
    calls: list[str] = []

    def local(url: str, bounds: object, dest: Path) -> None:
        calls.append(url)
        real(str(src), bounds, dest)  # type: ignore[arg-type]

    monkeypatch.setattr(url_cog, "extract_window", local)
    desc, ctx = _desc(), _ctx(tmp_path)
    prof = Profile(
        id="t", aoi_id="tapajos-tap-a03", region="br-utm21", halo_m=50, sources=[desc.id]
    )
    lock = resolve_sources(prof, [desc], ctx).lock
    e = lock.entry(desc.id)
    assert e.version["file"] == "210110201.tif" and e.version["etag"] == "abc"
    assert e.version["file_size"] == 871784523
    got = acquire_sources(lock, {desc.id: desc}, ctx).entry(desc.id)
    a = got.assets[0]
    assert a.sha256 and a.size and calls == [URL]
    import rasterio

    with rasterio.open(ctx.cache_root / str(a.path)) as r:
        assert r.crs.to_epsg() == 4326 and 0 < r.width < 400
    again = acquire_sources(lock.model_copy(update={"entries": [got]}), {desc.id: desc}, ctx)
    assert again.entry(desc.id).assets[0].sha256 == a.sha256 and calls == [URL]  # reused


@respx.mock
def test_missing_file_is_a_coverage_error(br: None, tmp_path: Path) -> None:
    respx.head(URL).mock(return_value=httpx.Response(200, headers={}))
    with pytest.raises(CoverageError):
        url_cog.UrlCog().resolve(_desc(), _ctx(tmp_path))
