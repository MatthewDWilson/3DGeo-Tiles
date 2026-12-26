"""Autumn phenology (ADR 0092): site dates from normals and latitude, tree states."""

from __future__ import annotations

import datetime as dt
import math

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
        assert p["habit"] in ("deciduous", "semi", "evergreen"), pid
        if p["habit"] == "evergreen":  # blossom or fruit only, never an autumn
            assert p.get("blossom") or p.get("fruit"), pid
            assert p["colour_start"] is None and not p["colours"], pid
        if p.get("blossom"):
            bl = p["blossom"]
            assert len(bl["colour"]) == 7 and bl["colour"].startswith("#"), pid
            # tree blossom lasts weeks; grass heads stand for months as seed heads (the
            # M12 agent's target forms, 27 Dec 2026: 150-270 days)
            longest = 300 if pid.startswith("grass-") else 120
            assert 0 < bl["strength"] <= 1 and 0 < bl["end"] - bl["start"] < longest, pid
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
    assert t["code"] == {
        "base": ph.CODE_BASE,
        "jitter_offset": ph.JITTER_OFFSET,
        "blossom_flag": ph.BLOSSOM_FLAG,
        "card_flag": ph.CARD_FLAG,
        "fruit_flag": ph.FRUIT_FLAG,  # jackfruit, durian and sycamore fig have windows
    }
    c = ph.code("acer-red-orange", 3)
    assert t["profiles"][c // ph.CODE_BASE - 1]["id"] == "acer-red-orange"


def test_latitude_fallback_is_opposite_by_hemisphere() -> None:
    n = ph.site(ph.latitude_site(45.0), 45.0)
    s = ph.site(ph.latitude_site(-45.0), -45.0)
    assert _date(n.peak).month == 10 and _date(s.peak).month == 4  # type: ignore[arg-type]
    assert "low confidence" in n.source


AUCKLAND = (-36.85, [19.5, 19.9, 18.8, 16.6, 14.5, 12.4, 11.5, 11.9, 13.1, 14.4, 15.9, 18.0])


def _doy(month: int, d: int) -> int:
    return (dt.date(2001, month, d) - dt.date(2001, 1, 1)).days


def test_cherry_blossom_in_christchurch() -> None:
    """Hub #47: cherries flower at the start of October, over by November. The owner
    (24 Dec): a tint looks wrong up close, so a small tree's flowers are cards only and
    its leaves never take the blossom colour, near or far."""
    s = _site(CHRISTCHURCH)
    assert s.bloom == s.spring
    assert ph.blossom_weight(_doy(10, 3), s, "prunus") == 1.0  # in full flower
    assert ph.blossom_weight(_doy(11, 15), s, "prunus") == 0.0
    assert ph.profile("prunus")["blossom"]["tint"] == "none"
    for dist in (50.0, 1000.0, math.inf):
        assert ph.tree_state(_doy(10, 3), s, "prunus", distance_m=dist)[0] is None


def test_blossom_window_opens_on_a_bare_crown_and_ramps() -> None:
    """The cherry opens its first flowers before its leaves: the blossom weight ramps up
    while the crown is still bare, and the window ends with the tree in leaf."""
    s = _site(CHRISTCHURCH)
    p = ph.profile("prunus")
    b = p["blossom"]
    start, end = s.bloom + b["start"], s.bloom + b["end"]
    assert ph._leaf_state(start + 1, s, p, 0) == (None, 0.0)  # bare
    assert ph.tree_state(start + 1, s, "prunus") == (None, 0.0)  # no tint fills it
    assert 0 < ph.blossom_weight(start + 1, s, "prunus") < 0.5  # opening
    assert ph.blossom_weight((start + end) // 2, s, "prunus") == 1.0
    assert ph.blossom_weight(end + 2, s, "prunus") == 0.0
    assert ph.tree_state(end + 2, s, "prunus") == (None, 1.0)


def test_only_large_trees_tint_and_only_from_afar() -> None:
    """Owner, hub #47: the tint is for a distant view of large trees whose flowers read
    from afar; it fades in between BLOOM_NEAR_M and BLOOM_FAR_M from the eye."""
    tinted = {
        pid
        for pid in ph.profile_ids()
        if (ph.profile(pid).get("blossom") or {}).get("tint") == "distant"
    }
    assert tinted == {"aesculus", "robinia", "jacaranda", "metrosideros", "cassia-fistula"}
    for pid in ph.profile_ids():  # every blossom says which it is
        b = ph.profile(pid).get("blossom")
        assert b is None or b["tint"] in ("distant", "none")
    s = _site(AUCKLAND)
    day = _doy(12, 25)
    assert ph.tree_state(day, s, "metrosideros", distance_m=100.0) == (None, 1.0)
    assert ph.tree_state(day, s, "metrosideros", distance_m=ph.BLOOM_NEAR_M)[0] is None
    mid, _ = ph.tree_state(day, s, "metrosideros", distance_m=450.0)
    far, _ = ph.tree_state(day, s, "metrosideros", distance_m=ph.BLOOM_FAR_M)
    assert mid is not None and far is not None
    assert ph.SUMMER[0] < mid[0] < far[0]  # half-way: half the crimson
    assert ph.distance_fade(450.0) == pytest.approx(0.5)
    assert ph.distance_fade(0.0) == 0.0 and ph.distance_fade(1e6) == 1.0


def test_mild_sites_blossom_from_the_smoothed_coldest_day() -> None:
    """Auckland never crosses 10 °C: the base is the smoothed minimum plus the lag, and a
    near-tie between July and August (Northland) no longer moves it by a month."""
    s = _site(AUCKLAND)
    assert s.spring is None and s.bloom is not None
    assert s.bloom == ph.bloom_day(ph.daily(AUCKLAND[1]), AUCKLAND[0], None)
    assert ph.blossom_weight(_doy(9, 10), s, "prunus") > 0  # cherries in September
    jul_aug = list(AUCKLAND[1])
    jul_aug[6], jul_aug[7] = 11.9, 11.87
    aug_jul = list(jul_aug)
    aug_jul[6], aug_jul[7] = 11.87, 11.9
    a, b = (ph.site({"monthly_c": m}, -35.7).bloom for m in (jul_aug, aug_jul))
    assert a is not None and b is not None and abs(a - b) <= 7


def test_pohutukawa_counts_from_the_solstice() -> None:
    """M12's sources: end of November to end of January, wherever the tree grows."""
    for site in (CHRISTCHURCH, AUCKLAND):
        s = _site(site)
        assert ph.tree_state(_doy(11, 20), s, "metrosideros") == (None, 1.0)
        assert ph.tree_state(_doy(1, 10), s, "metrosideros")[0] is not None
        assert ph.tree_state(_doy(2, 5), s, "metrosideros") == (None, 1.0)
    assert ph.solstice_day(45.0) == _doy(6, 21) and ph.solstice_day(-45.0) == _doy(12, 21)


def test_prunus_splits_by_species() -> None:
    assert ph.profile_of("Prunus serrulata") == "prunus-serrulata"
    assert ph.profile_of("Prunus cerasifera") == "prunus-cerasifera"
    assert ph.profile_of("Prunus x yedoensis") == "prunus"
    assert ph.profile_of("Prunus avium") == "prunus"
    assert ph.profile_of("Magnolia stellata") == "magnolia"


def test_partial_blossom_tints_the_leaves() -> None:
    s = _site(CHRISTCHURCH)
    b = ph.profile("aesculus")["blossom"]
    colour, cover = ph.tree_state(s.bloom + (b["start"] + b["end"]) // 2, s, "aesculus")
    assert colour is not None and cover == 1.0
    want = ph.SUMMER * (1 - b["strength"]) + ph._hex(b["colour"]) * b["strength"]
    assert np.allclose(colour, want)


def test_pohutukawa_flowers_at_christmas_and_stays_evergreen() -> None:
    for site in (CHRISTCHURCH, AUCKLAND):
        s = _site(site)
        colour, cover = ph.tree_state(_doy(12, 20), s, "metrosideros")
        assert colour is not None and colour[0] > 2 * colour[1] and cover == 1.0  # red
        assert ph.tree_state(_doy(7, 1), s, "metrosideros") == (None, 1.0)
        assert all(ph.tree_state(d, s, "metrosideros")[1] == 1.0 for d in range(ph.YEAR))


def test_blossom_profiles_for_evergreens() -> None:
    assert ph.blossom_profile_of("Metrosideros excelsa") == "metrosideros"
    assert ph.blossom_profile_of("Prunus laurocerasus") is None  # evergreen cherry laurel
    assert ph.blossom_profile_of("Pinus radiata") is None
    assert ph.blossom_profile_of(None) is None


def test_no_blossom_in_the_tropics() -> None:
    s = _site(TROPICAL)
    assert s.bloom is None
    assert {ph.tree_state(d, s, "jacaranda") for d in range(0, ph.YEAR, 5)} == {(None, 1.0)}
    assert {ph.blossom_weight(d, s, "prunus") for d in range(0, ph.YEAR, 5)} == {0.0}


def test_viewer_table_carries_blossom() -> None:
    t = ph.viewer_table(_site(CHRISTCHURCH))
    rows = {p["id"]: p for p in t["profiles"]}
    assert rows["prunus"]["blossom"] == {
        "colour": "#F5DCE4",
        "start": -9,
        "end": 9,
        "strength": 1.0,
        "anchor": "base",
        "tint": "none",
    }
    assert rows["metrosideros"]["blossom"]["anchor"] == "solstice"
    assert rows["metrosideros"]["blossom"]["tint"] == "distant"
    assert t["site"]["solstice_day"] == ph.SOLSTICE_SOUTH
    assert rows["betula"]["blossom"] is None
    assert t["site"]["bloom_day"] == _site(CHRISTCHURCH).bloom
    assert t["bloom_ramp"] == ph.BLOOM_RAMP
    assert (t["bloom_near_m"], t["bloom_far_m"]) == (ph.BLOOM_NEAR_M, ph.BLOOM_FAR_M)


def test_hawthorn_and_kowhai_flower_from_the_solstice() -> None:
    """The M12 agent's sources (25 Dec 2026): iNaturalist flowering records put hawthorn
    at the solstice minus about 50 days (NZ 1 Nov, UK 3 May) and kōwhai in September
    across New Zealand, with no warmth gradient; both count from the solstice."""
    assert ph.profile_of("Crataegus monogyna") == "crataegus"
    assert ph.blossom_profile_of("Sophora microphylla") == "sophora"
    for site in (CHRISTCHURCH, AUCKLAND):
        s = _site(site)
        assert ph.blossom_weight(_doy(11, 1), s, "crataegus") > 0.8
        assert ph.blossom_weight(_doy(9, 20), s, "crataegus") == 0.0
        assert ph.blossom_weight(_doy(9, 20), s, "sophora") > 0.7
        assert ph.blossom_weight(_doy(12, 1), s, "sophora") == 0.0
        # neither tints: small trees, flowers by card only
        assert ph.tree_state(_doy(9, 20), s, "sophora") == (None, 1.0)


def _with_fruit(monkeypatch: pytest.MonkeyPatch, **windows: dict[str, object]) -> None:
    """The profile table with the real fruit windows removed, the given ``fruit``
    windows added and a ``test-evergreen`` profile, mapped from the genus ``Testfruit``."""
    import copy

    doc = copy.deepcopy(ph.profiles())
    for p in doc["profiles"].values():
        p.pop("fruit", None)
    doc["profiles"]["test-evergreen"] = {"habit": "evergreen", "colours": []}
    doc["genera"]["Testfruit"] = "test-evergreen"
    for pid, w in windows.items():
        doc["profiles"][pid]["fruit"] = w
    monkeypatch.setattr(ph, "profiles", lambda: doc)


def test_fruit_window_from_the_base_and_the_solstice(monkeypatch: pytest.MonkeyPatch) -> None:
    """§5.4 amendment (0.118.0): a profile's ``fruit`` window counts from the blossom
    base, or the solstice; the tree's jitter shifts it; ends included; no ramp."""
    _with_fruit(
        monkeypatch,
        **{"test-evergreen": {"start": -20, "end": 40, "anchor": "solstice"},
           "ulmus": {"start": 30, "end": 90}},
    )  # fmt: skip
    s = _site(CHRISTCHURCH)
    sol = ph.solstice_day(s.lat)
    assert sol == _doy(12, 21)
    on = [d for d in range(ph.YEAR) if ph.fruit_on(d, s, "test-evergreen")]
    # over the year's end: 1 December to 30 January (61 days, ends included)
    assert len(on) == 61 and (sol - 20) % ph.YEAR in on and (sol + 40) % ph.YEAR in on
    assert (sol - 21) % ph.YEAR not in on and (sol + 41) % ph.YEAR not in on
    assert ph.fruit_on((sol + 43) % ph.YEAR, s, "test-evergreen", jitter=3)
    assert not ph.fruit_on((sol - 20) % ph.YEAR, s, "test-evergreen", jitter=3)
    assert s.bloom is not None
    assert ph.fruit_on((s.bloom + 30) % ph.YEAR, s, "ulmus")
    assert not ph.fruit_on((s.bloom + 29) % ph.YEAR, s, "ulmus")
    assert not ph.fruit_on(s.bloom + 60, s, "acer-red-orange")  # no window
    assert not ph.fruit_on(s.bloom + 60, s, None)
    # the tropics: no blossom base, so a base-anchored window never opens; the solstice
    # anchor still does
    t = _site(TROPICAL)
    assert t.bloom is None
    assert not any(ph.fruit_on(d, t, "ulmus") for d in range(ph.YEAR))
    assert ph.fruit_on(ph.solstice_day(t.lat), t, "test-evergreen")


def test_fruit_window_is_checked(monkeypatch: pytest.MonkeyPatch) -> None:
    _with_fruit(monkeypatch, ulmus={"start": 0, "end": 400})
    with pytest.raises(ValueError, match="fruit end"):
        ph.fruit_window("ulmus")
    _with_fruit(monkeypatch, ulmus={"start": 0, "end": 10, "anchor": "equinox"})
    with pytest.raises(ValueError, match="fruit anchor"):
        ph.fruit_window("ulmus")


def test_fruit_profiles_for_evergreens(monkeypatch: pytest.MonkeyPatch) -> None:
    """An evergreen that fruits gets a profile (and so a code) for its fruit node; a
    deciduous profile's fruit never codes an evergreen tree."""
    assert ph.fruit_profile_of("Testfruit") is None  # nothing has fruit yet
    _with_fruit(
        monkeypatch,
        **{"test-evergreen": {"start": 0, "end": 30}, "ulmus": {"start": 0, "end": 30}},
    )
    assert ph.fruit_profile_of("Testfruit indica") == "test-evergreen"
    assert ph.fruit_profile_of("Ulmus glabra") is None
    assert ph.fruit_profile_of("Pinus radiata") is None


def test_viewer_table_rows_carry_fruit_only_where_a_profile_has_it(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    s = _site(CHRISTCHURCH)
    _with_fruit(monkeypatch)  # a table with no fruit window anywhere
    plain = ph.viewer_table(s)
    assert "fruit_flag" not in plain["code"]  # other products stay as they were
    assert not any("fruit" in r for r in plain["profiles"])
    _with_fruit(monkeypatch, ulmus={"start": -10, "end": 200, "anchor": "solstice"})
    t = ph.viewer_table(s)
    assert t["code"]["fruit_flag"] == ph.FRUIT_FLAG
    rows = {r["id"]: r for r in t["profiles"]}
    assert rows["ulmus"]["fruit"] == {"start": -10, "end": 200, "anchor": "solstice"}
    before = {r["id"]: r for r in plain["profiles"]}
    for pid, r in rows.items():  # every other row as it was
        if pid not in ("ulmus", "test-evergreen"):
            assert r == before[pid], pid
    # the flags never collide: the largest plain code is far below the smallest flag,
    # and the fruit code (never combined with another flag) stays exact as a float
    top = (len(ph.profile_ids()) + 1) * ph.CODE_BASE
    assert top < ph.BLOSSOM_FLAG < ph.CARD_FLAG < ph.FRUIT_FLAG
    assert ph.FRUIT_FLAG + top < 2**24
    assert len({ph.BLOSSOM_FLAG, ph.CARD_FLAG, ph.FRUIT_FLAG}) == 3


def test_solstice_blossom_works_in_the_tropics() -> None:
    """A blossom window counted from the solstice needs no blossom base or autumn peak:
    Cassia fistula at 13.7°N (tropical, no peak) flowers about 7 Apr to 11 Jun, and its
    distant tint shows there (the M12 agent's bloom check, 26 Dec 2026)."""
    s = ph.site(
        {"monthly_c": [26.5, 28.0, 29.5, 30.5, 30.0, 29.5, 29.0, 29.0, 28.5, 28.0, 27.5, 26.0]},
        13.7,
    )
    assert s.peak is None and s.bloom is None
    assert ph.blossom_weight(_doy(5, 15), s, "cassia-fistula") > 0.5
    assert ph.blossom_weight(_doy(2, 15), s, "cassia-fistula") == 0.0
    assert ph.blossom_weight(_doy(11, 1), s, "cassia-fistula") == 0.0
    far, _ = ph.tree_state(_doy(5, 15), s, "cassia-fistula")
    assert far is not None  # tinted towards gold from afar
    assert ph.tree_state(_doy(2, 15), s, "cassia-fistula") == (None, 1.0)


def test_flower_flag_never_collides() -> None:
    """§5.4 amendment (hub #47, 25 Dec 2026): FLOWER_FLAG is 2^23, the largest flag; each
    flag is one bit above every plain code, the flower code (a plain code + the flag,
    never with another flag) stays below 2^24 and exact as a float32 feature ID, and
    stripping the flags largest first recovers the plain code."""
    flags = [ph.BLOSSOM_FLAG, ph.CARD_FLAG, ph.FRUIT_FLAG, ph.FLOWER_FLAG]
    assert ph.FLOWER_FLAG == 2**23 and flags == sorted(flags) and len(set(flags)) == 4
    top = (len(ph.profile_ids()) + 1) * ph.CODE_BASE  # above every plain code
    assert top < ph.BLOSSOM_FLAG
    assert all(a & b == 0 for i, a in enumerate(flags) for b in flags[i + 1 :])
    biggest = ph.code(ph.profile_ids()[-1], ph.CODE_BASE - ph.JITTER_OFFSET - 1) + ph.FLOWER_FLAG
    assert biggest < 2**24 and float(np.float32(biggest)) == biggest
    for c in (ph.code("cassia-fistula", -6), ph.code("ulmus", 5)):
        flowered = c + ph.FLOWER_FLAG
        for f in reversed(flags):  # the shader's order
            if f == ph.FLOWER_FLAG:
                assert flowered >= f
                flowered -= f
            else:
                assert flowered < f  # never mistaken for a lower flag once stripped
        assert flowered == c


def test_viewer_table_lists_flower_flag_only_with_flowers() -> None:
    """``code.flower_flag`` only where a tree has a flower node; every row and every
    other key exactly as before otherwise."""
    s = _site(TROPICAL)
    plain, flowered = ph.viewer_table(s), ph.viewer_table(s, flowers=True)
    assert "flower_flag" not in plain["code"]
    assert flowered["code"] == {**plain["code"], "flower_flag": ph.FLOWER_FLAG}
    assert {k: v for k, v in flowered.items() if k != "code"} == {
        k: v for k, v in plain.items() if k != "code"
    }
    assert ph.viewer_table(s, flowers=False) == plain


def test_flower_follows_the_blossom_window_in_the_tropics() -> None:
    """The flower node's rule is the card's (``blossom_weight``): a solstice-anchored
    window (Cassia fistula) opens at a peakless tropical site, with no blossom base."""
    north = ph.site({"monthly_c": [26.5, 28.0, 29.5, 30.5, 30.0, 29.5, 29.0, 29.0, 28.5,
                                   28.0, 27.5, 26.0]}, 13.7)  # fmt: skip
    assert north.peak is None and north.bloom is None
    may15, feb15 = _doy(5, 15), _doy(2, 15)
    assert ph.blossom_weight(may15, north, "cassia-fistula") > 0.5
    assert ph.blossom_weight(feb15, north, "cassia-fistula") == 0.0
    # Cassia is evergreen with a blossom: its trees get a code (the flower node's)
    assert ph.blossom_profile_of("Cassia fistula") == "cassia-fistula"


def test_a_flower_model_codes_a_tree_without_an_autumn(monkeypatch: pytest.MonkeyPatch) -> None:
    """A tree whose candidate models have flowers gets the flower profile as its code
    where that profile has no autumn; an autumn profile never codes it."""
    from three_dgeo_tiles.vegetation import stage

    # the shipped library (library 1.23.0): the golden shower tree's racemes
    assert stage.FLOWER_PROFILES["cassia_fistula"] == "cassia-fistula"
    # the rest are grass tufts (heads on a flower node, grass-<id> profiles)
    rest = {k: v for k, v in stage.FLOWER_PROFILES.items() if k != "cassia_fistula"}
    assert all(v.startswith("grass-") for v in rest.values())
    monkeypatch.setattr(stage, "FLOWER_PROFILES", {"a": "ulmus", "b": "cassia-fistula"})
    assert stage._evergreen_flower_profile(["x", "a", "b"]) == "cassia-fistula"
    assert stage._evergreen_flower_profile(["a", "x"]) is None
