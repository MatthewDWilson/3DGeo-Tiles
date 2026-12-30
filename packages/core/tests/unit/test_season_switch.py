# SPDX-License-Identifier: AGPL-3.0-or-later
"""``build --season time-slider`` (ADR 0103): the site climatology and the switch."""

from __future__ import annotations

import datetime as dt
import json

import httpx
import pytest

from three_dgeo_tiles import climatology as cl
from three_dgeo_tiles.sources.http import HttpClient
from three_dgeo_tiles.style import load_style
from three_dgeo_tiles.vegetation import phenology as ph
from three_dgeo_tiles.vegetation import slider

# A point far from every bundled site (mid South Pacific)
NOWHERE = (-30.0, -140.0)


def _archive(monthly: list[float]) -> dict:
    """An archive API answer: two years of daily values, each month at its mean."""
    days, temps = [], []
    d = dt.date(1991, 1, 1)
    while d.year < 1993:
        days.append(d.isoformat())
        temps.append(monthly[d.month - 1] + (0.5 if d.day % 2 else -0.5))
        d += dt.timedelta(days=1)
    return {"daily": {"time": days, "temperature_2m_mean": temps}}


MONTHLY = [16.0, 16.5, 15.0, 13.0, 11.0, 9.5, 9.0, 9.5, 11.0, 12.5, 14.0, 15.5]


def _client(answer: dict | None, seen: list[str] | None = None):
    def handler(request: httpx.Request) -> httpx.Response:
        if seen is not None:
            seen.append(str(request.url))
        if answer is None:
            return httpx.Response(404)
        return httpx.Response(200, json=answer)

    return lambda: HttpClient(transport=httpx.MockTransport(handler), wait_multiplier=0.0)


def test_monthly_means_average_each_calendar_month() -> None:
    doc = _archive(MONTHLY)
    # odd days +0.5, even days -0.5: a month with an odd day count is off by 0.5/n
    got = cl.monthly_means(doc["daily"]["time"], doc["daily"]["temperature_2m_mean"])
    assert got[3] == MONTHLY[3]  # April: 30 days, exact
    assert all(abs(g - m) < 0.02 for g, m in zip(got, MONTHLY, strict=True))


def test_monthly_means_skip_missing_days_and_reject_an_empty_month() -> None:
    assert cl.monthly_means(
        [f"2000-{m:02d}-01" for m in range(1, 13)] + ["2000-01-02"],
        [*range(12), None],
    ) == [float(v) for v in range(12)]
    with pytest.raises(ValueError, match="month 2"):
        cl.monthly_means(["2000-01-01"], [1.0])


def test_fetch_asks_for_era5_1991_2020_daily_means_and_cites_them() -> None:
    seen: list[str] = []
    with _client(_archive(MONTHLY), seen)() as c:
        block = cl.fetch(-41.13384, 174.84041, c)
    assert len(block["monthly_c"]) == 12
    assert block["source"] == (
        "ERA5 1991-2020 monthly means at 41.13 S, 174.84 E "
        "(Open-Meteo archive API, CC BY 4.0; Copernicus C3S)"
    )
    url = httpx.URL(seen[0])
    assert url.params["latitude"] == "-41.13" and url.params["longitude"] == "174.84"
    assert url.params["start_date"] == "1991-01-01" and url.params["end_date"] == "2020-12-31"
    assert url.params["daily"] == "temperature_2m_mean"


def test_the_bundled_table_covers_the_test_sites() -> None:
    sites = {s["name"]: s for s in cl.bundled_sites()}
    for name in ("kaiapoi", "christchurch-central", "auckland-central", "porirua"):
        s = sites[name]
        assert len(s["monthly_c"]) == 12 and "CC BY 4.0" in s["source"]
        # southern hemisphere: January warmer than July
        assert s["monthly_c"][0] > s["monthly_c"][6]
    # Porirua's AOI centroid is served; a point 40 km away is not
    assert cl.nearest_bundled(-41.13, 174.84) is not None
    assert cl.nearest_bundled(-41.13, 175.32) is None


def test_resolve_order_cache_then_bundled_then_fetch(tmp_path) -> None:
    lat, lon = NOWHERE
    # nothing cached, not bundled: fetched, then cached
    block, how = cl.resolve(lat, lon, client_factory=_client(_archive(MONTHLY)), root=tmp_path)
    assert how == "fetched" and cl.cache_path(lat, lon, tmp_path).is_file()
    # the second time, from the cache, with no network
    again, how = cl.resolve(lat, lon, client_factory=_client(None), root=tmp_path)
    assert how == "cache" and again == block
    # a bundled site needs neither
    _, how = cl.resolve(-43.53, 172.64, client_factory=_client(None), root=tmp_path)
    assert how == "bundled"


def test_a_failed_fetch_falls_back_to_latitude(tmp_path) -> None:
    block, how = cl.resolve(*NOWHERE, client_factory=_client(None), root=tmp_path)
    assert (block, how) == (None, "latitude")
    assert not cl.cache_path(*NOWHERE, tmp_path).exists()
    assert cl.resolve(*NOWHERE, fetch_missing=False, root=tmp_path) == (None, "latitude")


def test_a_malformed_cache_file_is_an_error(tmp_path) -> None:
    path = cl.cache_path(*NOWHERE, tmp_path)
    path.parent.mkdir(parents=True)
    path.write_text(json.dumps({"monthly_c": [1, 2, 3]}))
    with pytest.raises(ValueError, match="phenology block"):
        cl.cached(*NOWHERE, tmp_path)


def test_a_fetched_block_makes_a_phenology_site() -> None:
    with _client(_archive(MONTHLY))() as c:
        block = cl.fetch(*NOWHERE, c)
    site = ph.site(block, NOWHERE[0])
    assert site.source.startswith("ERA5")


def test_slider_style_keeps_the_seed_and_sets_the_mode() -> None:
    base = load_style()
    assert base.doc["tree"].get("season") is None
    s = slider.slider_style(base)
    assert s.ref == base.ref and s.seed("f1") == base.seed("f1")
    assert s.doc["tree"]["season"] == slider.DEFAULT_SEASON
    assert base.doc["tree"].get("season") is None  # the base is not changed
    # a style with a season block keeps its shares and palette
    from pathlib import Path

    root = Path(__file__).resolve().parents[4]
    cant = load_style(root / "styles" / "canterbury.json")
    s = slider.slider_style(cant)
    assert s.doc["tree"]["season"]["mode"] == "time_slider"
    assert (
        s.doc["tree"]["season"]["leaf_off_palette"]
        == cant.doc["tree"]["season"]["leaf_off_palette"]
    )


def test_slider_config_turns_instancing_on_and_adds_the_site() -> None:
    cfg = {"vegetation": {"instancing": {"enabled": False, "models_dir": "/m"}}, "tiles": {}}
    block = {"monthly_c": MONTHLY, "source": "test"}
    out, how = slider.slider_config(cfg, -41.0, 174.0, resolve=lambda la, lo: (block, "bundled"))
    assert how == "bundled"
    assert out["vegetation"]["instancing"]["enabled"] is True
    assert out["vegetation"]["phenology"] == block
    assert cfg["vegetation"]["instancing"]["enabled"] is False  # input not changed


def test_slider_config_keeps_given_temperatures_and_needs_models(monkeypatch, tmp_path) -> None:
    monkeypatch.setenv("THREEDGEO_DATA_DIR", str(tmp_path))
    given = {"monthly_c": MONTHLY, "source": "profile"}
    cfg = {"vegetation": {"instancing": {"models_dir": "/m"}, "phenology": given}}

    def never(la: float, lo: float):
        raise AssertionError("looked up despite a profile block")

    out, how = slider.slider_config(cfg, 45.0, -75.0, resolve=never)
    assert how == "config" and out["vegetation"]["phenology"] == given
    # no site found: no block, so the stage uses latitude only
    out, how = slider.slider_config(
        {"vegetation": {"instancing": {"models_dir": "/m"}}},
        *NOWHERE,
        resolve=lambda la, lo: (None, "latitude"),
    )
    assert how == "latitude" and "phenology" not in out["vegetation"]
    with pytest.raises(slider.SeasonSetupError, match="fetch-library"):
        slider.slider_config({"vegetation": {"instancing": {}}}, 0.0, 0.0)


def test_the_cli_switch_sets_style_and_config(monkeypatch, tmp_path) -> None:
    import dataclasses
    from types import SimpleNamespace

    import typer
    from shapely.geometry import box

    from three_dgeo_tiles import cli

    @dataclasses.dataclass(frozen=True)
    class Ctx:
        config: dict
        style: object
        aoi: object

    monkeypatch.setenv("THREEDGEO_DATA_DIR", str(tmp_path))
    aoi = SimpleNamespace(crs84=box(172.63, -43.54, 172.64, -43.53))  # Christchurch: bundled
    ctx = Ctx({"vegetation": {"instancing": {"models_dir": "/m"}}}, None, aoi)
    out = cli._season_context(ctx, "time-slider")
    assert out.config["vegetation"]["instancing"]["enabled"] is True
    assert out.config["vegetation"]["phenology"]["source"].startswith("ERA5")
    assert out.style.doc["tree"]["season"]["mode"] == "time_slider"
    with pytest.raises(typer.BadParameter):
        cli._season_context(ctx, "autumn")
    with pytest.raises(typer.BadParameter, match="fetch-library"):
        cli._season_context(Ctx({"vegetation": {}}, None, aoi), "time-slider")
