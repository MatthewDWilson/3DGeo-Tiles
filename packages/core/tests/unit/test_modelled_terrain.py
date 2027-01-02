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
    dtm = mt.model_terrain(dsm, chm, {**mt.DEFAULTS, "open_fill": 1.0})
    inner = (slice(100, 200), slice(100, 200))
    assert np.abs(dtm[inner] - ground[inner]).max() < 1.0  # not the 24 m surface
    naive = dsm - chm  # what surface minus canopy height would give
    assert np.abs(naive[inner] - ground[inner]).max() > 5.0


def test_no_open_ground_falls_back_to_surface_minus_canopy() -> None:
    ground, _, _ = _scene(60)
    chm = np.full_like(ground, 20.0)
    dtm = mt.model_terrain(ground + chm, chm, {**mt.DEFAULTS, "open_fill": 1.0})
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
            a = np.full((1, 300, 300), value, dtype="float32")
            if name == "dsm":  # exactly flat GLO-30 is water (algorithm 5): land has noise
                a += np.random.default_rng(0).uniform(-0.004, 0.004, a.shape).astype("float32")
            dst.write(a)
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
    dtm = mt.model_terrain(dsm, chm, {**mt.DEFAULTS, "open_fill": 1.0})
    assert np.abs(dtm[30:50, 250:270] - ground[30:50, 250:270]).max() < 3.0


def test_flattened_water_is_not_ground_and_keeps_its_level() -> None:
    """Mamirauá (ADR 0097): a river at low water beside a raised floodplain forest. The
    river must not pull the floor down, and keeps its own surface height."""
    n = 300
    yy, _ = np.mgrid[0:n, 0:n].astype(np.float32)
    ground = np.full((n, n), 44.0, dtype=np.float32)  # the várzea floor
    ground[:, 230:] = 44.0 + 0.002 * yy[:, 230:]  # an open bar beyond the forest, at floor level
    water = np.zeros((n, n), dtype=bool)
    water[:, :100] = True  # the river, 11 m below the floor
    ground[water] = 33.5
    chm = np.zeros((n, n), dtype=np.float32)
    chm[:, 100:230] = 25.0
    dsm = ground + 0.35 * chm
    p = {**mt.DEFAULTS, "open_fill": 1.0}
    inner = (slice(50, 250), slice(150, 190))
    before = mt.model_terrain(dsm, chm, p)
    after = mt.model_terrain(dsm, chm, p, water)
    assert np.median(before[inner]) < 42.0  # dragged towards the river
    assert np.abs(np.median(after[inner]) - 44.3) < 1.0
    assert np.allclose(after[water], dsm[water] - mt.DEFAULTS["water_bed_m"])  # a nominal bed
    assert np.array_equal(mt.model_terrain(dsm, chm, p, np.zeros_like(water)), before)


def test_canopy_share_lowers_the_surface_under_forest() -> None:
    """Algorithm 6 (hub #24): surface minus 0.85 x canopy height, smoothed; the open
    ground keeps the surface height and water stays out of the smoothing."""
    n = 300
    yy, xx = np.mgrid[0:n, 0:n].astype(np.float32)
    ground = 100.0 + 0.05 * xx - 0.02 * yy
    chm = np.zeros((n, n), dtype=np.float32)
    chm[:, 100:] = 30.0  # a wide forest
    dsm = ground + 0.85 * chm  # a radar surface 85% of the way up the canopy
    p = dict(mt.DEFAULTS)
    assert p["canopy_share"] == 0.85 and not p["open_fill"]
    dtm = mt.model_terrain(dsm, chm, p)
    inner, open_ = (slice(50, 250), slice(160, 270)), (slice(50, 250), slice(25, 45))
    assert np.abs(dtm[inner] - ground[inner]).max() < 0.2
    assert np.abs(dtm[open_] - ground[open_]).max() < 0.2
    edge = (slice(50, 250), slice(60, 140))  # within 40 m of the forest edge: blended
    assert np.abs(dtm[edge] - ground[edge]).max() < 0.15 * 30.0
    # a lake on the open side, 20 m below: it does not drag the bank down
    water = np.zeros((n, n), dtype=bool)
    water[:, :40] = True
    wet = dsm.copy()
    wet[water] = ground[water] - 20.0
    bank = (slice(50, 250), slice(42, 60))
    near = mt.model_terrain(wet, chm, p, water)
    assert np.abs(near[bank] - dtm[bank]).max() < 0.6  # what the lake changes (one-sided)
    assert np.abs(mt.model_terrain(wet, chm, p)[bank] - dtm[bank]).max() > 5.0  # unmasked
    assert np.allclose(near[water], wet[water] - p["water_bed_m"])


def test_locks_before_algorithm_6_keep_the_open_fill() -> None:
    """A lock's params have no canopy_share before algorithm 6: it rebuilds unchanged."""
    _, chm, dsm = _scene()
    old = {k: v for k, v in mt.DEFAULTS.items() if k not in ("canopy_share", "open_fill")}
    assert np.array_equal(
        mt.model_terrain(dsm, chm, old),
        mt.model_terrain(dsm, chm, {**mt.DEFAULTS, "open_fill": 1.0}),
    )
    assert not np.array_equal(
        mt.model_terrain(dsm, chm, old), mt.model_terrain(dsm, chm, dict(mt.DEFAULTS))
    )


def test_flat_water_finds_only_large_flat_areas(br: None, tmp_path: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin

    g = np.random.default_rng(1).normal(100.0, 2.0, (40, 40)).astype(np.float32)
    g[5:15, 5:15] = 80.0  # a lake flattened to one height (100 cells)
    g[30, 30] = g[30, 31] = 90.0  # two equal cells: not water
    src = tmp_path / "glo30.tif"
    lon0, lat0, step = -54.96, -3.11, 1.0 / 3600
    with rasterio.open(src, "w", driver="GTiff", width=40, height=40, count=1,
                       dtype="float32", crs="EPSG:4326",
                       transform=from_origin(lon0, lat0, step, step)) as dst:  # fmt: skip
        dst.write(g, 1)
    t = crs.to_projected()
    x0, y1 = t.transform(lon0 + 4 * step, lat0 - 4 * step)
    x1, y0 = t.transform(lon0 + 36 * step, lat0 - 36 * step)
    m = mt.flat_water(src, (x0, y0, x1, y1), 1.0, 9)
    assert 0.05 < m.mean() < 0.2  # the lake (grown by one cell), nothing else
    # the lake's centre on the window grid
    lake_x, lake_y = t.transform(lon0 + 10 * step, lat0 - 10 * step)
    assert m[int(y1 - lake_y), int(lake_x - x0)]
    noise_x, noise_y = t.transform(lon0 + 30.5 * step, lat0 - 30.5 * step)
    assert not m[int(y1 - noise_y), int(noise_x - x0)]


def test_water_cells_get_water_returns_at_the_surface(br: None, tmp_path: Path) -> None:
    """The water stage takes its level from class 9 returns (as from LiDAR), so the
    nominal bed below never meets the water surface (ADR 0097, Mamirauá)."""
    import pdal

    ground, chm, _ = _scene(120)
    surface = np.full_like(ground, np.nan)
    surface[:, :40] = 95.0  # a river along the west edge
    window = (727000.0, 9654000.0, 727120.0, 9654120.0)
    p = {**mt.DEFAULTS, "tile_m": 100.0}
    files = mt.write_points(ground, chm, window, p, tmp_path / "w", surface)
    pipe = pdal.Pipeline(json.dumps([{"type": "readers.las", "filename": str(f)} for f in files]
                                    + [{"type": "filters.merge"}]))  # fmt: skip
    pipe.execute()
    a = pipe.arrays[0]
    w = a["Classification"] == 9
    assert int(w.sum()) == 60 * 20  # every 2 m over the river
    assert np.allclose(a["Z"][w], 95.0) and a["X"][w].max() < window[0] + 40.0
    assert int((a["Classification"] == 2).sum()) == 60 * 60  # the bed stays ground


GROUND = "https://b.example.org/gedtm30.tif"


def test_ground_terrain_takes_the_ground_model_with_water_at_its_bed() -> None:
    """ADR 0153 §2: with a ground model the terrain is its window, not the surface minus
    canopy; flattened water keeps its nominal bed below the surface model's water."""
    ground, _chm, dsm = _scene(60)
    water = np.zeros_like(dsm, dtype=bool)
    water[:10, :10] = True
    got = mt.ground_terrain(ground - 7.0, dsm, {"water_bed_m": 1.0}, water)
    assert np.allclose(got[20:, 20:], ground[20:, 20:] - 7.0)
    assert np.allclose(got[:10, :10], dsm[:10, :10] - 1.0)
    assert np.array_equal(mt.ground_terrain(ground, dsm, {}), ground)


@respx.mock
def test_resolve_and_acquire_with_a_ground_model(
    br: None, tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """The ground model enters the lock's inputs and its expected tags; the terrain and
    surface are built on it; a descriptor without one resolves as before."""
    import rasterio
    from rasterio.transform import from_origin

    for url in (DSM, CHM, GROUND):
        respx.head(url).mock(
            return_value=httpx.Response(200, headers={"content-length": "10", "etag": '"e"'})
        )
    src = {}
    for name, value in (("dsm", 130.0), ("chm", 20.0), ("ground", 104.0)):
        path = tmp_path / f"{name}.tif"
        with rasterio.open(
            path, "w", driver="GTiff", width=300, height=300, count=1, dtype="float32",
            crs="EPSG:4326", transform=from_origin(-54.97, -3.10, 0.0001, 0.0001),
        ) as dst:  # fmt: skip
            a = np.full((1, 300, 300), value, dtype="float32")
            if name == "dsm":
                a += np.random.default_rng(0).uniform(-0.004, 0.004, a.shape).astype("float32")
            dst.write(a)
        src[name] = path

    def local(url: str, bounds: object, dest: Path) -> None:
        from three_dgeo_tiles.sources.zenodo_cog import extract_window

        name = {DSM: "dsm", CHM: "chm", GROUND: "ground"}[url]
        extract_window(str(src[name]), bounds, dest)  # type: ignore[arg-type]

    checked: list[str] = []
    monkeypatch.setattr(mt, "extract_window", local)
    monkeypatch.setattr(
        "three_dgeo_tiles.sources.url_cog.check_file", lambda u, e, s: checked.append(u)
    )
    ctx = Context(
        load_aoi(ROOT / "aois" / "tapajos-tap-a03.geojson", "tapajos-tap-a03"),
        50.0, tmp_path / "cache" / "sources", HttpClient(wait_multiplier=0.0),
        now=lambda: "2026-01-01T00:00:00Z",
    )  # fmt: skip
    expect = {"dtype": "float32", "nodata": 3.4028234663852886e38, "scale": 0.1}
    out = {}
    for output in ("dtm", "dsm"):
        desc = SourceDescriptor(
            id=f"model.{output}", adapter="modelled_terrain", role="dem" if output == "dtm"
            else "dsm", title="t", licence="t", attribution="t",
            params={"output": output, "dsm_url": DSM, "chm_url": CHM, "ground_url": GROUND,
                    "ground_expect": expect},
        )  # fmt: skip
        prof = Profile(id="t", aoi_id="tapajos-tap-a03", region="br-utm21", halo_m=50,
                       sources=[desc.id])  # fmt: skip
        lock = resolve_sources(prof, [desc], ctx).lock
        v = lock.entry(desc.id).version
        assert v["inputs"]["ground_url"]["url"] == GROUND and v["ground_expect"] == expect
        (a,) = acquire_sources(lock, {desc.id: desc}, ctx).entry(desc.id).assets
        with rasterio.open(ctx.cache_root / str(a.path)) as r:
            d = r.read(1)
        out[output] = float(np.median(d[d > -9999]))
    assert out == pytest.approx({"dtm": 104.0, "dsm": 124.0}, abs=0.01)  # ground, + canopy
    assert checked == [GROUND, GROUND]  # for each output, before its window is read
    plain = SourceDescriptor(
        id="model.old", adapter="modelled_terrain", role="dem", title="t", licence="t",
        attribution="t", params={"output": "dtm", "dsm_url": DSM, "chm_url": CHM},
    )  # fmt: skip
    prof = Profile(id="t", aoi_id="tapajos-tap-a03", region="br-utm21", halo_m=50,
                   sources=[plain.id])  # fmt: skip
    v = resolve_sources(prof, [plain], ctx).lock.entry(plain.id).version
    assert "ground_url" not in v["inputs"] and "ground_expect" not in v


def test_a_ground_model_far_from_the_surface_stops() -> None:
    """ADR 0153 §1 at the modelled sites: GEDTM30 with its scale tag applied by mistake
    (a tenth of the heights) is caught against GLO-30 before the surface is built on it."""
    from three_dgeo_tiles.sources.base import CoverageError

    surface = np.full((50, 50), 130.0, dtype=np.float32)
    mt.check_ground(surface - 12.0, surface, "s")  # under forest: well inside the limits
    with pytest.raises(CoverageError, match="wrong unit"):
        mt.check_ground(surface * 0.1, surface, "s")  # about 117 m low
    with pytest.raises(CoverageError, match="wrong unit"):
        mt.check_ground(surface * 10.0, surface, "s")
