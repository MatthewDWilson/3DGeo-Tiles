"""Autumn phenology (ADR 0092): site dates from normals and latitude, tree states."""

from __future__ import annotations

import datetime as dt

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import phenology as ph

# Monthly mean 2 m temperature (°C), ERA5 1991-2020 via the Open-Meteo archive API
# (CC BY 4.0; contains modified Copernicus Climate Change Service information).
BURLINGTON = (
    44.464,
    [-6.78, -5.74, -1.09, 5.73, 12.81, 18.06, 21.24, 20.72, 16.77, 9.96, 3.66, -2.24],
)
OTTAWA = (45.448, [-9.49, -8.08, -2.44, 5.38, 13.14, 18.37, 21.02, 20.13, 16.04, 9.01, 2.22, -4.53])
CHRISTCHURCH = (
    -43.55,
    [16.76, 16.67, 14.83, 12.04, 9.48, 6.7, 5.94, 7.11, 9.15, 11.14, 13.05, 15.04],
)
TEMPE = (
    33.427,
    [11.38, 13.35, 17.28, 21.92, 27.35, 32.83, 34.76, 33.95, 30.58, 23.86, 16.65, 10.98],
)
#: A tropical site (all months above 18 °C): no autumn.
TROPICAL = (-2.9, [27.0, 27.1, 27.2, 27.3, 27.2, 27.0, 26.9, 27.4, 27.9, 28.0, 27.8, 27.4])


def _site(s: tuple[float, list[float]], **cfg: object) -> ph.Site:
    return ph.site({"monthly_c": s[1], "source": "test", **cfg}, s[0])


def _date(day: int) -> dt.date:
    return dt.date(2001, 1, 1) + dt.timedelta(days=day)


def test_northern_and_southern_sites_peak_in_opposite_months() -> None:
    north = [_site(BURLINGTON), _site(OTTAWA)]
    south = _site(CHRISTCHURCH)
    for n in north:
        assert n.peak is not None and _date(n.peak).month == 10
    assert south.peak is not None and _date(south.peak).month in (4, 5)
    for n in north:
        gap = (south.peak - n.peak) % ph.YEAR
        assert 150 <= gap <= 215, gap  # about half a year apart
    # spring is opposite too: May in the north, October in the south
    assert _date(north[0].spring).month == 5 and _date(south.spring).month in (9, 10)


@pytest.mark.parametrize("s", [BURLINGTON, CHRISTCHURCH, TEMPE])
def test_mirrored_site_is_half_a_year_apart(s: tuple[float, list[float]]) -> None:
    """The same climate six months on, across the equator, peaks half a year later."""
    lat, monthly = s
    mirror = ph.site({"monthly_c": monthly[6:] + monthly[:6]}, -lat)
    here = ph.site({"monthly_c": monthly}, lat)
    assert here.peak is not None and mirror.peak is not None
    assert abs((mirror.peak - here.peak) % ph.YEAR - ph.HALF_YEAR) <= 2


def test_peaks_match_observed_anchors() -> None:
    """Observed peaks (anecdotal, the M12 scan): Burlington ~12 Oct, Christchurch
    ~25 Apr, Tempe ~10 Dec; within the rule's error (RMSE 6.4 days)."""
    for s, observed, tol in (
        (BURLINGTON, dt.date(2001, 10, 12), 7),
        (CHRISTCHURCH, dt.date(2001, 4, 25), 10),
        (TEMPE, dt.date(2001, 12, 10), 10),
    ):
        got = _date(_site(s).peak)  # type: ignore[arg-type]
        assert abs((got - observed).days) <= tol, (s[0], got)


def test_evergreens_never_change() -> None:
    for s in (_site(BURLINGTON), _site(CHRISTCHURCH), _site(TEMPE)):
        states = {ph.tree_state(d, s, None) for d in range(ph.YEAR)}  # type: ignore[arg-type]
        assert len(states) == 1
        colour, cover = next(iter(states))
        assert colour is None and cover == 1.0


def test_tropics_have_no_autumn() -> None:
    s = _site(TROPICAL)
    assert s.regime == "tropical" and s.peak is None
    for d in range(0, ph.YEAR, 7):
        assert ph.tree_state(d, s, "acer-red-orange") == (None, 1.0)


def test_a_maple_through_the_year_in_burlington() -> None:
    s = _site(BURLINGTON)
    pid = ph.profile_of("Acer rubrum")
    assert pid == "acer-red-orange"
    day = lambda m, d: (dt.date(2001, m, d) - dt.date(2001, 1, 1)).days  # noqa: E731
    assert ph.tree_state(day(7, 15), s, pid) == (None, 1.0)  # summer green
    colour, cover = ph.tree_state(s.peak, s, pid)  # type: ignore[arg-type]
    assert colour is not None and cover == 1.0 and colour[0] > colour[1]  # red at peak
    assert ph.tree_state(day(1, 15), s, pid) == (None, 0.0)  # bare in winter
    assert ph.tree_state(day(6, 15), s, pid) == (None, 1.0)  # leaves back by June


def test_overrides_move_the_dates() -> None:
    base = _site(BURLINGTON)
    fixed = _site(BURLINGTON, peak_day=300)
    assert fixed.peak == 300
    warmer = _site(BURLINGTON, threshold={"a": 12.5})  # a higher threshold: earlier
    assert warmer.peak is not None and base.peak is not None and warmer.peak < base.peak


def test_mild_sites_are_weak_and_drawn_out() -> None:
    s = _site(TEMPE)
    assert s.regime == "mild" and s.intensity < 1 and s.spread > 1
    assert s.spring is None  # never below 10 °C: bare for a fixed spell after leaf fall
    bare = sum(ph.tree_state(d, s, "ulmus")[1] == 0.0 for d in range(ph.YEAR))
    assert bare == ph.MILD_BARE_DAYS  # the last day of leaf fall, then the spell


def test_profiles_are_consistent() -> None:
    doc = ph.profiles()
    assert doc["version"]
    for pid, p in doc["profiles"].items():
        assert p["habit"] in ("deciduous", "semi"), pid
        for c in p["colours"]:
            assert len(c) == 7 and c.startswith("#"), (pid, c)
        if p["habit"] == "deciduous":
            assert p["colours"] and p["fall_end"] is not None, pid
    for name, pid in {**doc["genera"], **doc["species"]}.items():
        assert pid in doc["profiles"], name
    assert ph.profile_of("Quercus robur") == "quercus-white"
    assert ph.profile_of("Quercus") == "quercus-red-oak"
    assert ph.profile_of("Pittosporum") == ph.GENERIC  # no profile: the generic one


def test_daily_series_is_periodic_and_hits_the_normals() -> None:
    _lat, monthly = BURLINGTON
    s = ph.daily(monthly)
    assert s.shape == (ph.YEAR,)
    for m, mid in enumerate(ph.MID_MONTH):
        assert s[int(mid)] == pytest.approx(monthly[m])
    assert abs(s[0] - s[-1]) < 1.0  # December joins January
    with pytest.raises(ValueError):
        ph.daily(monthly[:11])
    assert np.all(np.isfinite(s))


def test_codes_round_trip_and_evergreen_is_zero() -> None:
    assert ph.code(None) == 0 and ph.decode(0) == (None, 0)
    for pid in ph.profile_ids():
        for j in (-ph.JITTER_DAYS, 0, ph.JITTER_DAYS):
            c = ph.code(pid, j)
            assert c >= ph.CODE_BASE and c < 2**24
            assert ph.decode(c) == (pid, j)
    with pytest.raises(ValueError):
        ph.code("ulmus", 40)


def test_viewer_table_lists_profiles_in_code_order() -> None:
    t = ph.viewer_table(_site(BURLINGTON))
    ids = [p["id"] for p in t["profiles"]]
    assert ids == ph.profile_ids() and ids[0] == ph.GENERIC
    assert t["site"]["peak_day"] == _site(BURLINGTON).peak
    assert t["code"] == {"base": ph.CODE_BASE, "jitter_offset": ph.JITTER_OFFSET}
    c = ph.code("acer-red-orange", 3)
    assert t["profiles"][c // ph.CODE_BASE - 1]["id"] == "acer-red-orange"


def test_latitude_fallback_is_opposite_by_hemisphere() -> None:
    n = ph.site(ph.latitude_site(45.0), 45.0)
    s = ph.site(ph.latitude_site(-45.0), -45.0)
    assert _date(n.peak).month == 10 and _date(s.peak).month == 4  # type: ignore[arg-type]
    assert "low confidence" in n.source
