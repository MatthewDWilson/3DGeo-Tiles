# SPDX-License-Identifier: AGPL-3.0-or-later
"""Seasonal tree palette (ADR 0081): capture date, leaf state, deciduous draw."""

from __future__ import annotations

import copy
import datetime as dt
import json
from types import SimpleNamespace

import numpy as np
import pytest

from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.style import StyleError, validate_style
from three_dgeo_tiles.vegetation import season as s

D = dt.date


def _lock(version: dict[str, str]) -> SimpleNamespace:
    return SimpleNamespace(entries=[SimpleNamespace(role="imagery", version=version)])


def test_capture_window_from_the_lock() -> None:
    lock = _lock({"capture_start": "2025-02-08T11:00:00Z", "capture_end": "2025-02-16T11:00:00Z"})
    w = s.capture_window(lock)
    assert w == (D(2025, 2, 8), D(2025, 2, 16))
    assert s.mid_date(w) == D(2025, 2, 12)
    assert s.capture_window(_lock({})) is None


@pytest.mark.parametrize(
    ("day", "lat", "state"),
    [
        (D(2025, 7, 15), -43.5, s.LEAF_OFF),  # southern winter
        (D(2025, 1, 15), -43.5, s.LEAF_ON),
        (D(2025, 4, 20), -43.5, s.TRANSITION),  # southern autumn
        (D(2025, 1, 15), 47.4, s.LEAF_OFF),  # northern winter
        (D(2025, 7, 15), 47.4, s.LEAF_ON),
        (D(2025, 7, 15), 10.0, s.LEAF_ON),  # tropics
    ],
)
def test_calendar_state(day: dt.date, lat: float, state: str) -> None:
    assert s.calendar_state(day, lat) == state


def test_scene_date() -> None:
    assert s.scene_date("S2B_59GPM_20230115_0_L2A") == D(2023, 1, 15)
    assert s.scene_date("no-date") is None


def _southern_year() -> list[tuple[dt.date, float, int]]:
    """Greenness high in January, low in July, every 10 days."""
    out = []
    for k in range(37):
        d = D(2023, 1, 1) + dt.timedelta(days=10 * k)
        g = 0.45 + 0.25 * np.cos(2 * np.pi * (d.timetuple().tm_yday - 15) / 365)
        out.append((d, float(g), 5000))
    return out


def test_series_state_follows_the_curve() -> None:
    cfg = s.DEFAULTS
    winter = s.series_state(_southern_year(), D(2025, 7, 20), cfg)
    summer = s.series_state(_southern_year(), D(2025, 1, 20), cfg)
    assert winter is not None and winter["state"] == s.LEAF_OFF
    assert summer is not None and summer["state"] == s.LEAF_ON
    assert winter["ratio"] < cfg["leaf_off_ratio"] <= summer["ratio"]


def test_series_state_needs_scenes_near_the_date() -> None:
    few = [x for x in _southern_year() if x[0].month in (1, 2)]
    assert s.series_state(few, D(2025, 7, 20), s.DEFAULTS) is None
    thin = [(d, g, 10) for d, g, _ in _southern_year()]  # too few vegetation pixels
    assert s.series_state(thin, D(2025, 7, 20), s.DEFAULTS) is None


def test_is_deciduous_follows_the_share() -> None:
    shares = {"round_broadleaf": 0.6}
    draws = [
        s.is_deciduous(np.random.Generator(np.random.PCG64(i)), "round_broadleaf", shares)
        for i in range(2000)
    ]
    assert 0.55 < np.mean(draws) < 0.65
    rng = np.random.Generator(np.random.PCG64(1))
    assert not s.is_deciduous(rng, "conifer", shares)


ROOT = repo_root()
assert ROOT is not None
SCHEMA = json.loads((ROOT / "styles" / "schema.json").read_text())


def _style_with(season: object) -> dict[str, object]:
    doc = copy.deepcopy(json.loads((ROOT / "styles" / "default.json").read_text()))
    doc["tree"]["season"] = season
    return doc


def test_style_accepts_a_season() -> None:
    validate_style(
        _style_with(
            {
                "mode": "imagery",
                "deciduous_share": {"round_broadleaf": 0.6, "columnar": 0.9},
                "leaf_off_palette": [{"colour": "#8a7f70", "weight": 1}],
            }
        ),
        SCHEMA,
    )


def test_style_rejects_a_bad_season() -> None:
    with pytest.raises(StyleError):
        validate_style(
            _style_with(
                {
                    "mode": "winter",
                    "deciduous_share": {"round_broadleaf": 0.6},
                    "leaf_off_palette": [{"colour": "#8a7f70", "weight": 1}],
                }
            ),
            SCHEMA,
        )


def _ctx(version: dict[str, str], lat: float) -> SimpleNamespace:
    import shapely

    return SimpleNamespace(
        lock=_lock(version),
        config={},
        entry_by_role=lambda role, required=True: None,
        aoi=SimpleNamespace(crs84=shapely.Point(172.6, lat).buffer(0.01)),
    )


@pytest.mark.parametrize(
    ("version", "lat", "source", "drawn"),
    [
        # Christchurch 2020-21: summer, no Sentinel-2 locked: the calendar
        (
            {"capture_start": "2020-12-14", "capture_end": "2021-02-11"},
            -43.5,
            "calendar",
            "leaf_on",
        ),
        # a winter flight in the south
        (
            {"capture_start": "2024-07-01", "capture_end": "2024-07-20"},
            -43.5,
            "calendar",
            "leaf_off",
        ),
        # Northland 2023-25: two summers, no single season
        (
            {"capture_start": "2023-11-12", "capture_end": "2025-03-24"},
            -35.7,
            "window_too_long",
            "leaf_on",
        ),
        ({}, -43.5, "none", "leaf_on"),
    ],
)
def test_stage_season_state(version: dict[str, str], lat: float, source: str, drawn: str) -> None:
    from three_dgeo_tiles.vegetation.stage import VegetationStage

    cfg = {"mode": "imagery", "deciduous_share": {"round_broadleaf": 1}, "leaf_off_palette": []}
    got = VegetationStage()._season(_ctx(version, lat), None, cfg)  # type: ignore[arg-type]
    assert (got["source"], got["drawn"]) == (source, drawn)


def test_stage_season_transition_drawn_as_style_says() -> None:
    from three_dgeo_tiles.vegetation.stage import VegetationStage

    cfg = {"mode": "imagery", "transition_as": "leaf_off", "deciduous_share": {"x": 1}}
    v = {"capture_start": "2024-04-10", "capture_end": "2024-04-30"}  # southern autumn
    got = VegetationStage()._season(_ctx(v, -43.5), None, cfg)  # type: ignore[arg-type]
    assert (got["state"], got["drawn"]) == ("transition", "leaf_off")
