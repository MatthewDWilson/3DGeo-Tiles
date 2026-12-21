# SPDX-License-Identifier: AGPL-3.0-or-later
"""``modelled_terrain`` (ADR 0097): terrain, surface and points modelled from a surface
model and canopy heights, for sites without LiDAR."""

from __future__ import annotations

import json
from pathlib import Path

import httpx
import numpy as np
import pytest
import respx

from three_dgeo_tiles import crs
from three_dgeo_tiles.aoi import load_aoi
from three_dgeo_tiles.sources import modelled_terrain as mt
from three_dgeo_tiles.sources.base import Context
from three_dgeo_tiles.sources.config import Profile, SourceDescriptor
from three_dgeo_tiles.sources.http import HttpClient
from three_dgeo_tiles.sources.registry import acquire_sources, resolve_sources

ROOT = Path(__file__).resolve().parents[4]
DSM, CHM = "https://b.example.org/dsm.tif", "https://b.example.org/chm.tif"


@pytest.fixture
def br(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv(crs.REGION_ENV, "br-utm21")


def _scene(n: int = 300) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    ground = 100.0 + 0.05 * xx - 0.02 * yy
    chm = np.zeros((n, n), dtype=np.float32)
    chm[80:220, 80:220] = 30.0  # a 140 m forest block
    dsm = ground + 0.8 * chm  # a radar surface sits inside the canopy
    return ground, chm, dsm


def test_terrain_under_forest_comes_from_the_open_ground() -> None:
    ground, chm, dsm = _scene()
    dtm = mt.model_terrain(dsm, chm, dict(mt.DEFAULTS))
    inner = (slice(100, 200), slice(100, 200))
    assert np.abs(dtm[inner] - ground[inner]).max() < 1.0  # not the 24 m surface
    naive = dsm - chm  # what surface minus canopy height would give
    assert np.abs(naive[inner] - ground[inner]).max() > 5.0


def test_no_open_ground_falls_back_to_surface_minus_canopy() -> None:
    ground, _, _ = _scene(60)
    chm = np.full_like(ground, 20.0)
    dtm = mt.model_terrain(ground + chm, chm, dict(mt.DEFAULTS))
    assert np.abs(dtm[20:40, 20:40] - ground[20:40, 20:40]).max() < 0.5


def test_points_are_classified_and_deterministic(br: None, tmp_path: Path) -> None:
    import pdal

    ground, chm, _ = _scene(120)
    window = (727000.0, 9654000.0, 727120.0, 9654120.0)
    p = {**mt.DEFAULTS, "tile_m": 100.0}
    files = mt.write_points(ground, chm, window, p, tmp_path / "a")
    again = mt.write_points(ground, chm, window, p, tmp_path / "b")
    assert [f.name for f in files] == [f.name for f in again] and len(files) == 4
    assert all(f.read_bytes() == g.read_bytes() for f, g in zip(files, again, strict=True))
    pipe = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(f)} for f in files]
                                    + [{"type": "filters.merge"}]))  # fmt: skip
    pipe.execute()
    a = pipe.arrays[0]
    veg = a["Classification"] == 5
    assert int(veg.sum()) == 4 * int((chm >= 2.0).sum())  # 2 x 2 returns per cell
    # every 0.5 m cell under the canopy has a return, so no lone return makes a tree top
    x0, y0 = window[0], window[1]
    cells = {
        (int((x - x0) // 0.5), int((y - y0) // 0.5))
        for x, y in zip(a["X"][veg], a["Y"][veg], strict=True)
    }
    assert len(cells) == int(veg.sum())
    assert int((a["Classification"] == 2).sum()) == 60 * 60  # every 2 m
    assert a["Z"][veg].max() == pytest.approx(ground[chm >= 2.0].max() + 30.0, abs=0.01)
    assert "SIRGAS 2000" in pipe.metadata["metadata"]["readers.las"][0]["srs"]["horizontal"]


@respx.mock
def test_resolve_and_acquire(br: None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    import rasterio
    from rasterio.transform import from_origin

    for url in (DSM, CHM):
        respx.head(url).mock(
            return_value=httpx.Response(200, headers={"content-length": "10", "etag": '"e"'})
        )
    src = {}
    for name, value in (("dsm", 110.0), ("chm", 0.0)):  # open ground: terrain = surface
        path = tmp_path / f"{name}.tif"
        with rasterio.open(
            path, "w", driver="GTiff", width=300, height=300, count=1, dtype="float32",
            crs="EPSG:4326", transform=from_origin(-54.97, -3.10, 0.0001, 0.0001),
        ) as dst:  # fmt: skip
            dst.write(np.full((1, 300, 300), value, dtype="float32"))
        src[name] = path

    def local(url: str, bounds: object, dest: Path) -> None:
        mt_src = src["dsm" if url == DSM else "chm"]
        from three_dgeo_tiles.sources.zenodo_cog import extract_window

        extract_window(str(mt_src), bounds, dest)  # type: ignore[arg-type]

    monkeypatch.setattr(mt, "extract_window", local)
    ctx = Context(
        load_aoi(ROOT / "aois" / "tapajos-tap-a03.geojson", "tapajos-tap-a03"),
        50.0, tmp_path / "cache" / "sources", HttpClient(wait_multiplier=0.0),
        now=lambda: "2026-01-01T00:00:00Z",
    )  # fmt: skip
    desc = SourceDescriptor(
        id="model.dtm", adapter="modelled_terrain", role="dem", title="t", licence="t",
        attribution="t", params={"output": "dtm", "dsm_url": DSM, "chm_url": CHM},
    )  # fmt: skip
    prof = Profile(id="t", aoi_id="tapajos-tap-a03", region="br-utm21", halo_m=50,
                   sources=[desc.id])  # fmt: skip
    lock = resolve_sources(prof, [desc], ctx).lock
    assert lock.entry(desc.id).version["modelled"] is True
    got = acquire_sources(lock, {desc.id: desc}, ctx).entry(desc.id)
    (a,) = got.assets
    with rasterio.open(ctx.cache_root / str(a.path)) as r:
        d = r.read(1)
        assert r.crs.to_epsg() == 31981
    assert np.allclose(d[d > -9999], 110.0, atol=0.01)
    again = acquire_sources(lock.model_copy(update={"entries": [got]}), {desc.id: desc}, ctx)
    assert again.entry(desc.id).assets[0].sha256 == a.sha256


def test_outlier_open_blocks_are_dropped() -> None:
    """An open patch whose surface sits far below its neighbourhood (a water edit, a
    strip artefact) does not pull the terrain down around it."""
    ground, chm, dsm = _scene()
    dsm = dsm.copy()
    dsm[20:60, 240:280] -= 25.0  # a 40 m open patch, 25 m too low
    dtm = mt.model_terrain(dsm, chm, dict(mt.DEFAULTS))
    assert np.abs(dtm[30:50, 250:270] - ground[30:50, 250:270]).max() < 3.0
