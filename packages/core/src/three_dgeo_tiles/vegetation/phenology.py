"""Autumn phenology for the time slider (ADR 0092).

A site's dates come from twelve monthly mean temperatures (climate normals, cited in the
source or region profile) and its latitude:

* **Peak colour** (the temperature-threshold rule, "Model T"): the first day after
  midsummer on which the climatological daily mean falls to
  ``T* = a + b * (45 - |lat|)`` (°C; a = 10.5, b = 0.2 fitted on ERA5 1991-2020 normals
  at ten temperate sites, RMSE 6.4 days). Daily values are interpolated linearly
  between mid-month normals. Southern sites are computed on the series shifted by half
  a year, so their dates fall in the opposite months.
* **Spring base** (leaf-out of the earliest genera; lower confidence): the day the
  daily mean rises through 10 °C, plus seven days.
* **Blossom base** (hub #47, level 1): the spring base, or where the daily mean never
  crosses 10 °C (a mild winter) the coldest day of the 31-day smoothed series plus
  ``MILD_BLOOM_LAG`` days. A profile's optional ``blossom`` window counts from it, or
  with ``"anchor": "solstice"`` from the summer solstice (pōhutukawa flower in summer).
  Only blossoms with ``"tint": "distant"`` (large trees whose flowers read from afar)
  colour the crown, and only beyond ``BLOOM_NEAR_M`` from the eye; near trees, and every
  other flowering species, show their flowers as cards (level 2).
* **Dry-season leaf-off:** a profile's optional ``dry`` window (days from the summer
  solstice, a climatological stand-in for the dry season of the seasonally dry tropics
  and subtropics) thins the crown to its ``cover``, with a linear ramp of ``ramp`` days
  (default ``DRY_RAMP``) at each end. It applies with or without an autumn (it works at
  tropical sites) and leaves the leaf colour alone.
* **Fruit** (§5.4 amendment, 0.118.0): a profile's optional ``fruit`` window (days,
  anchored like ``blossom``: from the blossom base, or with ``"anchor": "solstice"`` from
  the summer solstice) is when a tree whose library model has a fruit part shows it, in
  the near detail tiles only (:func:`fruit_on`). No window in the tropics for the base
  anchor (no blossom base there).
* **Flowers** (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026): a tree
  whose library model has a flower part (flowers clear of the leaves, such as the hanging
  racemes of *Cassia fistula*) shows it in the near detail tiles through its profile's
  ``blossom`` window, exactly as a flower card does (:func:`blossom_weight`, the ramp
  and the shader's hash dither).
* **Regime**, by the coldest month: ``continental`` (full colour), ``maritime``
  (weaker), ``mild`` (weak, drawn out) or ``tropical`` (no autumn colour).

Each deciduous genus has a profile (``phenology_profiles.json``): colours, and day
offsets from the site's dates. :func:`tree_state` gives a tree's leaf colour and leaf
cover on a day of the year; the viewer's shader does the same sum, so a build-time
date and the viewer's slider agree. Evergreen trees never change.

Everything here is a pure function of the normals, the latitude and the parameters, so
a user can override any of them (dates, thresholds, a fixed day) at build time or in
the viewer. A future "live" view would pass observed temperatures in place of normals
(:func:`peak_day` takes any 365-day series); that is a hook, not built.
"""

from __future__ import annotations

import json
import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from functools import lru_cache
from importlib import resources
from typing import Any

import numpy as np

from three_dgeo_tiles.gltf.metadata import (
    SEASON_SCHEMA_VERSION,
    PropertyTable,
    PropertyType,
    build_property_table,
    feature_schema,
)

#: Days in the (non-leap) year used for climatology.
YEAR = 365
#: Day of year (0-based) of the middle of each month, non-leap year.
MID_MONTH = np.array(
    [15.0, 45.0, 74.0, 105.0, 135.0, 166.0, 196.0, 227.0, 258.0, 288.0, 319.0, 349.0]
)
#: Half a year: southern sites are computed on the series shifted by this.
HALF_YEAR = 182
#: Threshold rule, T* = A + B * (45 - |lat|) (°C), fitted on ERA5 1991-2020 normals.
THRESHOLD_A = 10.5
THRESHOLD_B = 0.2
#: Spring base: the daily mean rises through this (°C), plus SPRING_LAG days.
SPRING_C = 10.0
SPRING_LAG = 7
#: Blossom base where the daily mean never crosses SPRING_C: the coldest day plus this.
MILD_BLOOM_LAG = 50  # from the smoothed minimum (M12's check against sources, 24 Dec)
#: Days of the running mean the mild-site minimum is taken on: the interpolated series
#: is nearly flat in winter, and its raw minimum flips between months (Northland).
BLOOM_SMOOTH_DAYS = 31
#: The summer solstice (0-based day of year): 21 June in the north, 21 December south.
SOLSTICE_NORTH = 171
SOLSTICE_SOUTH = 354
#: Share of a blossom window spent opening (and again fading): a linear ramp each end.
BLOOM_RAMP = 0.3
#: Days of a dry window's linear ramp at each end (down to its cover, and back), where
#: the profile names none; never more than half the window.
DRY_RAMP = 21
#: A ``"tint": "distant"`` blossom colours the crown only from afar (owner, hub #47, 24
#: Dec 2026: a tint looks wrong up close): none nearer than BLOOM_NEAR_M from the eye,
#: full beyond BLOOM_FAR_M, smoothstep between. Near trees show flowers as cards only.
BLOOM_NEAR_M = 300.0
BLOOM_FAR_M = 600.0
#: Search for the autumn crossing from this north-equivalent day (mid July).
SEARCH_FROM = 200

#: Regimes by the coldest month's mean (°C): (lower bound, name, colour intensity, spread).
REGIMES: tuple[tuple[float, str, float, float], ...] = (
    (18.0, "tropical", 0.0, 1.0),
    (10.0, "mild", 0.3, 2.0),
    (6.0, "maritime", 0.7, 1.0),
    (-273.15, "continental", 1.0, 1.0),
)


def daily(monthly: Sequence[float]) -> np.ndarray:
    """A 365-day series from twelve monthly means, linear between mid-month days
    (periodic, so December joins January)."""
    if len(monthly) != 12:
        raise ValueError(f"need 12 monthly means, got {len(monthly)}")
    x = np.concatenate([MID_MONTH - YEAR, MID_MONTH, MID_MONTH + YEAR])
    y = np.tile(np.asarray(monthly, dtype=float), 3)
    out: np.ndarray = np.interp(np.arange(YEAR, dtype=float), x, y)
    return out


def threshold(lat: float, a: float = THRESHOLD_A, b: float = THRESHOLD_B) -> float:
    """The autumn threshold T* (°C) at latitude ``lat``."""
    return a + b * (45.0 - abs(lat))


def _north(series: np.ndarray, lat: float) -> np.ndarray:
    """The series as a northern site sees it: southern sites shifted by half a year."""
    return np.roll(series, -HALF_YEAR) if lat < 0 else series


def _calendar(day_n: int, lat: float) -> int:
    return (day_n + (HALF_YEAR if lat < 0 else 0)) % YEAR


def peak_day(
    series: np.ndarray, lat: float, a: float = THRESHOLD_A, b: float = THRESHOLD_B
) -> int | None:
    """The day of year (0-based) of peak colour: the first day from mid-July
    (north-equivalent) on which ``series`` falls to the threshold. None where it never
    does (no autumn: the tropics)."""
    t_star = threshold(lat, a, b)
    s = _north(series, lat)
    days = (SEARCH_FROM + np.arange(YEAR)) % YEAR  # may run past the year's end
    below = np.nonzero(s[days] <= t_star)[0]
    return None if below.size == 0 else _calendar(int(days[below[0]]), lat)


def spring_day(series: np.ndarray, lat: float, celsius: float = SPRING_C) -> int | None:
    """The spring base (0-based day): the daily mean rises through ``celsius``, plus
    SPRING_LAG days. None where it never crosses (always above or always below)."""
    s = _north(series, lat)
    days = (SEARCH_FROM + np.arange(YEAR)) % YEAR  # from midsummer: winter, then spring
    v = s[days]
    up = np.nonzero((v[:-1] < celsius) & (v[1:] >= celsius))[0]
    if up.size == 0:
        return None
    return _calendar((int(days[up[0] + 1]) + SPRING_LAG) % YEAR, lat)


def bloom_day(series: np.ndarray, lat: float, spring: int | None) -> int:
    """The blossom base (0-based day): the spring base, else the coldest day of the
    (north-equivalent) series plus MILD_BLOOM_LAG."""
    if spring is not None:
        return spring
    n = _north(series, lat)
    half = BLOOM_SMOOTH_DAYS // 2
    padded = np.concatenate([n[-half:], n, n[:half]])
    smooth = np.convolve(padded, np.ones(BLOOM_SMOOTH_DAYS) / BLOOM_SMOOTH_DAYS, "valid")
    return _calendar((int(np.argmin(smooth)) + MILD_BLOOM_LAG) % YEAR, lat)


def solstice_day(lat: float) -> int:
    """The summer solstice (0-based day of year) at latitude ``lat``."""
    return SOLSTICE_SOUTH if lat < 0 else SOLSTICE_NORTH


def regime(monthly: Sequence[float]) -> tuple[str, float, float]:
    """(name, colour intensity, spread factor) from the coldest month."""
    cold = min(monthly)
    for lower, name, intensity, spread in REGIMES:
        if cold >= lower:
            return name, intensity, spread
    raise AssertionError("unreachable")


@dataclass(frozen=True)
class Site:
    """A site's phenology: what the viewer and the build need, all in days of year."""

    lat: float
    peak: int | None
    spring: int | None
    regime: str
    intensity: float
    spread: float
    threshold_c: float
    source: str
    bloom: int | None = None

    def as_dict(self) -> dict[str, Any]:
        return {
            "lat": round(self.lat, 4),
            "peak_day": self.peak,
            "spring_day": self.spring,
            "regime": self.regime,
            "intensity": self.intensity,
            "spread": self.spread,
            "threshold_c": round(self.threshold_c, 2),
            "source": self.source,
            "bloom_day": self.bloom,
            "solstice_day": solstice_day(self.lat),
        }


def site(cfg: Mapping[str, Any], lat: float) -> Site:
    """A site from a ``phenology`` block: ``monthly_c`` (twelve means, °C) and
    ``source`` (the citation), with optional overrides: ``threshold`` (``a``, ``b``),
    ``spring_c``, and ``peak_day`` / ``spring_day`` (0-based) to fix the dates."""
    monthly = [float(v) for v in cfg["monthly_c"]]
    series = daily(monthly)
    th = cfg.get("threshold") or {}
    a = float(th.get("a", THRESHOLD_A))
    b = float(th.get("b", THRESHOLD_B))
    name, intensity, spread = regime(monthly)
    peak = cfg.get("peak_day")
    if peak is not None:
        peak = int(peak)
    elif name != "tropical":
        peak = peak_day(series, lat, a, b)
    spring = cfg.get("spring_day")
    if spring is None:
        spring = spring_day(series, lat, float(cfg.get("spring_c", SPRING_C)))
    spring = None if spring is None else int(spring)
    bloom = cfg.get("bloom_day")
    if bloom is None and peak is not None:  # no blossom in the tropics (level 1)
        bloom = bloom_day(series, lat, spring)
    return Site(
        lat=lat,
        peak=peak,
        spring=spring,
        regime=name,
        intensity=intensity,
        spread=spread,
        threshold_c=threshold(lat, a, b),
        source=str(cfg.get("source", "")),
        bloom=None if bloom is None else int(bloom),
    )


@lru_cache(maxsize=1)
def profiles() -> dict[str, Any]:
    """The genus phenology profiles (``phenology_profiles.json``)."""
    text = resources.files(__package__).joinpath("phenology_profiles.json").read_text("utf-8")
    return dict(json.loads(text))


#: Summer leaf colour the intensity blends towards (a mild site's colour is weak).
SUMMER = np.array([0x4A, 0x6B, 0x35], dtype=float) / 255.0
#: Bare days after leaf fall where the site has no spring crossing (always above 10 °C).
MILD_BARE_DAYS = 60

#: The profile for a deciduous tree with no known genus (a share-drawn archetype).
GENERIC = "generic"
GENERIC_PROFILE: dict[str, Any] = {
    "habit": "deciduous",
    "colours": ["#B8B44A", "#D8B840", "#A8803A"],
    "leafout": 0,
    "colour_start": -7,
    "peak": 3,
    "fall_end": 18,
}


def blossom_profile_of(taxon: str | None) -> str | None:
    """The profile for an evergreen tree that flowers (``habit: evergreen`` with a
    ``blossom``), else None: an evergreen of a deciduous genus (cherry laurel) gets no
    deciduous seasons."""
    pid = profile_of(taxon)
    p = profile(pid)
    return pid if p.get("habit") == "evergreen" and p.get("blossom") else None


def steady_profile_of(taxon: str | None) -> str | None:
    """The profile for a tree drawn non-deciduous that still changes, else None: an
    evergreen that flowers (:func:`blossom_profile_of`), or any profile with a ``dry``
    window (a dry season's leaf-off does not depend on the evergreen/deciduous draw,
    and dry profiles carry no autumn window)."""
    pid = blossom_profile_of(taxon)
    if pid is not None:
        return pid
    pid = profile_of(taxon)
    return pid if pid != GENERIC and profile(pid).get("dry") else None


def fruit_profile_of(taxon: str | None) -> str | None:
    """The profile for a non-deciduous tree that fruits (a ``fruit`` window and no
    autumn, ``peak`` None: evergreen or a dry-season semi-evergreen), else None: such a
    tree needs a phenology code for its fruit node, though it never colours (as
    :func:`blossom_profile_of`). A profile with an autumn never codes one, which would
    give it an autumn."""
    pid = profile_of(taxon)
    if pid == GENERIC:
        return None
    p = profile(pid)
    return pid if p.get("fruit") and p.get("peak") is None else None


def profile_of(taxon: str | None) -> str:
    """The profile id for a taxon name (``Genus`` or ``Genus species``): the species
    group where named, else the genus, else GENERIC."""
    doc = profiles()
    if taxon:
        if taxon in doc["species"]:
            return str(doc["species"][taxon])
        genus = taxon.split()[0]
        if genus in doc["genera"]:
            return str(doc["genera"][genus])
    return GENERIC


def profile(pid: str) -> Mapping[str, Any]:
    return GENERIC_PROFILE if pid == GENERIC else profiles()["profiles"][pid]


def _hex(c: str) -> np.ndarray:
    c = c.lstrip("#")
    return np.array([int(c[i : i + 2], 16) for i in (0, 2, 4)], dtype=float) / 255.0


def blossom_weight(
    day: int, s: Site, pid: str | None, jitter: int = 0, cards: bool = False
) -> float:
    """How far into flower a tree of profile ``pid`` is on ``day`` (0-1): the profile's
    ``strength`` through its window, ramping up and down over the first and last
    BLOOM_RAMP of it; 0 outside it, without a blossom, or, for a window counted from the
    blossom base, without one (the tropics; a window from the solstice works there).
    Whatever the tint: flower cards follow this too. With ``cards`` the profile's
    optional ``card_strength`` replaces ``strength``: the card share of a crown in full
    flower, where the tint's strength (set for a distant colour) would show too few cards
    (horse chestnut, black locust)."""
    if pid is None:
        return 0.0
    b = profile(pid).get("blossom")
    if not b:
        return 0.0
    base = solstice_day(s.lat) if b.get("anchor") == "solstice" else s.bloom
    if base is None:
        return 0.0
    start = base + jitter + int(b["start"])
    span = max(1, (int(b["end"]) - int(b["start"])) % YEAR)
    t = (day - start) % YEAR
    if t > span:
        return 0.0
    ramp = max(1.0, BLOOM_RAMP * span)
    strength = float(b.get("card_strength", b["strength"]) if cards else b["strength"])
    return max(0.0, strength * min(1.0, t / ramp, (span - t) / ramp))


def dry_cover(day: int, s: Site, pid: str | None, jitter: int = 0) -> float:
    """A tree's leaf cover from its profile's ``dry`` window on ``day`` (0-1): 1 outside
    the window or without one; inside, down to the window's ``cover`` over its first
    ``ramp`` days (default DRY_RAMP, at most half the window) and back over its last.
    The window counts from the summer solstice (:func:`solstice_day`), so it needs no
    autumn peak and works at tropical sites."""
    if pid is None:
        return 1.0
    d = profile(pid).get("dry")
    if not d:
        return 1.0
    start = solstice_day(s.lat) + jitter + int(d["start"])
    span = max(1, (int(d["end"]) - int(d["start"])) % YEAR)
    t = (day - start) % YEAR
    if t > span:
        return 1.0
    ramp = max(1.0, min(float(d.get("ramp", DRY_RAMP)), span / 2))
    f = min(1.0, t / ramp, (span - t) / ramp)
    return 1.0 - (1.0 - float(d["cover"])) * f


def fruit_window(pid: str) -> Mapping[str, Any] | None:
    """The ``fruit`` window of profile ``pid`` (``start``, ``end``: days, within a year
    either way; ``anchor``: ``"base"``, the default, or ``"solstice"``), checked; None
    without one."""
    f = profile(pid).get("fruit")
    if not f:
        return None
    for key in ("start", "end"):
        if not -YEAR < int(f[key]) < YEAR:
            raise ValueError(f"phenology profile {pid!r}: fruit {key} {f[key]} out of range")
    if f.get("anchor", "base") not in ("base", "solstice"):
        raise ValueError(f"phenology profile {pid!r}: fruit anchor {f.get('anchor')!r}")
    return dict(f)


def fruit_on(day: int, s: Site, pid: str | None, jitter: int = 0) -> bool:
    """Whether a tree of profile ``pid`` shows its fruit on ``day`` (0-based): inside the
    profile's ``fruit`` window, counted from the blossom base or the summer solstice
    (``anchor``) and shifted by the tree's ``jitter``, ends included; the window may run
    over the year's end. False without a window, or for the base anchor without a
    blossom base (the tropics). No ramp: fruit is on or off; the trees' jitter staggers
    it. The viewer's shader does the same sum on the fruit node."""
    if pid is None:
        return False
    f = fruit_window(pid)
    if f is None:
        return False
    base = solstice_day(s.lat) if f.get("anchor", "base") == "solstice" else s.bloom
    if base is None:
        return False
    start = base + jitter + int(f["start"])
    span = max(1, (int(f["end"]) - int(f["start"])) % YEAR)
    return (day - start) % YEAR <= span


def distance_fade(distance_m: float) -> float:
    """The share of a distant blossom tint shown at ``distance_m`` from the eye: 0 up to
    BLOOM_NEAR_M, 1 from BLOOM_FAR_M, smoothstep between (as GLSL's)."""
    x = min(1.0, max(0.0, (distance_m - BLOOM_NEAR_M) / (BLOOM_FAR_M - BLOOM_NEAR_M)))
    return x * x * (3.0 - 2.0 * x)


def tree_state(
    day: int, s: Site, pid: str | None, jitter: int = 0, distance_m: float = math.inf
) -> tuple[np.ndarray | None, float]:
    """A tree's leaves on ``day`` (0-based), with ``pid`` its profile (None: evergreen):
    (colour as RGB 0-1, or None for summer green; leaf cover 0-1). ``jitter`` (days)
    shifts this tree's dates.

    Autumn runs from the profile's colour start to the end of leaf fall around the
    site's peak (offsets stretched by the regime's spread); colours blend through the
    profile's list by the regime's intensity, and cover falls from the peak to zero at
    the end of leaf fall. Leaves are back from the spring base plus the profile's
    leaf-out offset. Without a site peak (tropics) there is no autumn: the tree stays
    green.

    A profile's ``dry`` window then caps the cover (:func:`dry_cover`; the minimum of
    the two), at every site, with or without a peak; the colour stays as it is.

    A profile's ``blossom`` with ``"tint": "distant"`` then lays its colour over the
    leaves by :func:`blossom_weight` times :func:`distance_fade` of ``distance_m`` (the
    eye's distance; the default, infinity, is the far view); on a bare crown the flowers
    show at that share of the leaf cover. Other blossoms (``"tint": "none"``) never tint
    the leaves: they show as flower cards."""
    if pid is None:
        return None, 1.0  # evergreen: never changes
    p = profile(pid)
    # no site peak (the tropics): no autumn, but a blossom from the solstice still shows
    colour, cover = (None, 1.0) if s.peak is None else _leaf_state(day, s, p, jitter)
    # a dry season caps the cover at every site (the flowers below still show on a bare crown)
    cover = min(cover, dry_cover(day, s, pid, jitter))
    b = p.get("blossom")
    if not b or b.get("tint", "none") != "distant":
        return colour, cover  # flowers as cards only (level 2)
    w = blossom_weight(day, s, pid, jitter) * distance_fade(distance_m)
    if w <= 0:
        return colour, cover
    leaf = SUMMER if colour is None else colour
    return leaf * (1 - w) + _hex(b["colour"]) * w, max(cover, w)


def _leaf_state(
    day: int, s: Site, p: Mapping[str, Any], jitter: int
) -> tuple[np.ndarray | None, float]:
    """The autumn and winter part of :func:`tree_state` (``s.peak`` is set)."""
    assert s.peak is not None
    if p.get("colour_start") is None or p.get("fall_end") is None:
        return None, 1.0  # no autumn window (evergreen blossom, jacaranda)
    k = s.spread
    start = s.peak + jitter + round(k * p["colour_start"])
    peak = s.peak + jitter + round(k * (p.get("peak") or 0))
    end = s.peak + jitter + round(k * p["fall_end"])
    span = max(1, (end - start) % YEAR)
    t = (day - start) % YEAR
    if t <= span:  # autumn: colour, then leaf fall from the peak
        cols = [_hex(c) for c in p["colours"]] or [_hex(GENERIC_PROFILE["colours"][0])]
        x = t / span * (len(cols) - 1)
        i = min(int(x), max(0, len(cols) - 2))
        c = cols[i] if len(cols) == 1 else cols[i] * (1 - (x - i)) + cols[i + 1] * (x - i)
        to_peak = min((peak - start) % YEAR, span)
        cover = 1.0 if t <= to_peak else max(0.0, 1.0 - (t - to_peak) / max(1, span - to_peak))
        return c * s.intensity + SUMMER * (1 - s.intensity), cover
    if s.spring is not None:
        leafout = s.spring + jitter + int(p.get("leafout") or 0)
    else:
        leafout = end + MILD_BARE_DAYS
    if 0 < (day - end) % YEAR < (leafout - end) % YEAR:
        return None, 0.0  # winter: bare until leaf-out
    return None, 1.0


# -- the viewer's encoding (ADR 0092) ---------------------------------------------------

#: The feature-ID label of the season set (= instancing.PHENOLOGY_LABEL; ADR 0092, 0095).
LABEL = "phenology"
#: A tree's phenology code: (profile index + 1) * CODE_BASE + jitter + JITTER_OFFSET; 0 is
#: a tree that never changes (evergreen). Integers below 2^24, exact as float feature IDs.
CODE_BASE = 64
JITTER_OFFSET = 32
#: Blossom cards (level 2, spike): the card node's code is the tree's code plus
#: BLOSSOM_FLAG; the leaf node of a model with a card adds CARD_FLAG. Both far above any
#: plain code ((profiles + 1) * CODE_BASE) and exact as float feature IDs.
BLOSSOM_FLAG = 1 << 20
CARD_FLAG = 1 << 21
#: Fruit (§5.4 amendment, 0.118.0): the fruit node's code is the code of the model's
#: fruit profile with the tree's jitter, plus FRUIT_FLAG (FRUIT_FLAG alone: a tree with
#: no seasons, no fruit). Never added to another flag: at most 2^22 + a plain code, below
#: 2^24. The shader strips it after FLOWER_FLAG.
FRUIT_FLAG = 1 << 22
#: Flowers (§5.4 amendment, the owner's approval on hub #47, 25 Dec 2026): the flower
#: node's code is the code of the model's flower profile with the tree's jitter, plus
#: FLOWER_FLAG (FLOWER_FLAG alone: a tree with no seasons, no flowers). Never added to
#: another flag: at most 2^23 + a plain code, below 2^24. The largest flag, so the shader
#: strips it first.
FLOWER_FLAG = 1 << 23
#: A tree's own shift of its dates (days), drawn uniformly in ±JITTER_DAYS.
JITTER_DAYS = 6


def profile_ids() -> list[str]:
    """Profiles in code order: GENERIC first, then the table's ids sorted."""
    return [GENERIC, *sorted(profiles()["profiles"])]


def code(pid: str | None, jitter: int = 0) -> int:
    """The phenology code for a profile (None: evergreen, 0) and a jitter in days."""
    if pid is None:
        return 0
    if not -JITTER_OFFSET <= jitter < CODE_BASE - JITTER_OFFSET:
        raise ValueError(f"jitter {jitter} out of range")
    return (profile_ids().index(pid) + 1) * CODE_BASE + jitter + JITTER_OFFSET


#: The class of the season set's property table on merged vegetation (ADR 0095).
TABLE_CLASS = "phenology"
TABLE_COLUMNS: dict[str, PropertyType] = {"profile": "UINT8", "jitter_days": "INT8"}


def season_table(max_code: int) -> PropertyTable:
    """Property table of the season set on merged vegetation (ADR 0095): row ``c``
    decodes code ``c``, so any code up to ``max_code`` is a valid feature ID. Cesium
    needs a table behind every per-vertex feature-ID set once a custom shader is set."""
    rows = []
    for c in range(max(0, int(max_code)) + 1):
        p = c // CODE_BASE
        rows.append({"profile": p, "jitter_days": c % CODE_BASE - JITTER_OFFSET if p else 0})
    return build_property_table(rows, TABLE_COLUMNS, class_name=TABLE_CLASS)


def season_schema() -> dict[str, Any]:
    """The feature schema plus the season table's class (schema 1.3.0, ADR 0095)."""
    schema = feature_schema()
    schema["version"] = SEASON_SCHEMA_VERSION
    schema["classes"][TABLE_CLASS] = {
        "description": "A season code (ADR 0092): row c decodes code c.",
        "properties": {
            "profile": {
                "type": "SCALAR",
                "componentType": "UINT8",
                "description": "0: never changes; else 1 + the index into the layer's "
                "extras.phenology.profiles",
            },
            "jitter_days": {
                "type": "SCALAR",
                "componentType": "INT8",
                "description": "This code's shift of the profile's dates, in days",
            },
        },
    }
    return schema


def decode(c: int) -> tuple[str | None, int]:
    """(profile id or None, jitter) from a code."""
    if c == 0:
        return None, 0
    return profile_ids()[c // CODE_BASE - 1], c % CODE_BASE - JITTER_OFFSET


def latitude_site(lat: float) -> dict[str, Any]:
    """A ``phenology`` block from latitude alone, where a site has no normals: the M12
    scan's eastern North America fit (peak 288.3 - 2.1 (lat - 45) north-equivalent,
    spring 125 + 3 (lat - 45)). Continental climates only; flagged as low confidence."""
    a = abs(lat)
    peak_n = round(288.3 - 2.1 * (a - 45.0)) - 1  # 0-based
    spring_n = max(74, round(125 + 3 * (a - 45.0))) - 1
    shift = HALF_YEAR if lat < 0 else 0
    return {
        "monthly_c": [0.0, 0.0, 5.0, 10.0, 15.0, 20.0, 22.0, 21.0, 16.0, 10.0, 4.0, 0.0],
        "peak_day": (peak_n + shift) % YEAR,
        "spring_day": (spring_n + shift) % YEAR,
        "source": "latitude only (no normals for this site): low confidence",
    }


def viewer_table(s: Site, flowers: bool = False) -> dict[str, Any]:
    """What the viewer's shader needs (``extras.phenology`` of the vegetation layer
    tileset): the site's dates, the code layout, and every profile in code order.
    ``flowers``: some tree of the product has a flower node, so the code layout lists
    ``flower_flag`` (absent otherwise, so other products stay as they were). The flower
    node reads the profiles' blossom windows, which every row already carries.

    A window's ``start`` and ``end`` are signed days from its base and may lie anywhere in
    the year. ``viewer/season.js`` (``profileTexture``, row 7) packs them as days 0-364,
    each a low byte (red, green) and a high bit in the alpha: 252 from the blossom base or
    128 from the solstice, plus 1 (start) and 2 (end). Change both together."""
    rows = []
    for pid in profile_ids():
        p = profile(pid)
        b = p.get("blossom")
        d = p.get("dry")
        f = fruit_window(pid)
        rows.append(
            {
                "id": pid,
                "colours": [c.upper() for c in p.get("colours") or []],
                "leafout": p.get("leafout"),
                "colour_start": p.get("colour_start"),
                "peak": p.get("peak"),
                "fall_end": p.get("fall_end"),
                # only where a profile has one: a shrub's leaves fall in smaller pieces than
                # the 0.25 m of a tree's
                **({"leaf_piece_m": float(p["leaf_piece_m"])} if "leaf_piece_m" in p else {}),
                "blossom": None
                if not b
                else {
                    "colour": str(b["colour"]).upper(),
                    "start": int(b["start"]),
                    "end": int(b["end"]),
                    "strength": float(b["strength"]),
                    "anchor": str(b.get("anchor", "base")),
                    "tint": str(b.get("tint", "none")),
                    # only where a profile has one, so the other rows stay as they were
                    **(
                        {"card_strength": float(b["card_strength"])} if "card_strength" in b else {}
                    ),
                },
                # only where a profile has one, so the other rows stay as they were
                **(
                    {}
                    if not d
                    else {
                        "dry": {
                            "start": int(d["start"]),
                            "end": int(d["end"]),
                            "cover": float(d["cover"]),
                            "ramp": int(d.get("ramp", DRY_RAMP)),
                        }
                    }
                ),
                **(
                    {}
                    if not f
                    else {
                        "fruit": {
                            "start": int(f["start"]),
                            "end": int(f["end"]),
                            "anchor": str(f.get("anchor", "base")),
                        }
                    }
                ),
            }
        )
    return {
        "version": str(profiles()["version"]),
        "site": s.as_dict(),
        "summer": "#4A6B35",
        "mild_bare_days": MILD_BARE_DAYS,
        "bloom_ramp": BLOOM_RAMP,
        "bloom_near_m": BLOOM_NEAR_M,
        "bloom_far_m": BLOOM_FAR_M,
        "code": {
            "base": CODE_BASE,
            "jitter_offset": JITTER_OFFSET,
            "blossom_flag": BLOSSOM_FLAG,
            "card_flag": CARD_FLAG,
            # only where a profile has a fruit window, so other products stay as they were
            **({"fruit_flag": FRUIT_FLAG} if any("fruit" in r for r in rows) else {}),
            # only where a tree has a flower node (§5.4 amendment, hub #47, 25 Dec 2026)
            **({"flower_flag": FLOWER_FLAG} if flowers else {}),
        },
        "profiles": rows,
    }
