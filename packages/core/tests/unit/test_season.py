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


@pytest.mark.parametrize(
    ("version", "lat", "source", "drawn"),
    [
        # Christchurch 2020-21: summer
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
        # NAIP and SWISSIMAGE locks carry no capture window
        ({}, 47.4, "no_capture_date", "leaf_on"),
    ],
)
def test_drawn_state_from_imagery(
    version: dict[str, str], lat: float, source: str, drawn: str
) -> None:
    cfg = {"mode": "imagery", "deciduous_share": {"round_broadleaf": 1}}
    got = s.drawn_state(cfg, _lock(version), lat)
    assert (got["source"], got["drawn"]) == (source, drawn)


def test_transition_drawn_as_the_style_says() -> None:
    v = {"capture_start": "2024-04-10", "capture_end": "2024-04-30"}  # southern autumn
    got = s.drawn_state({"mode": "imagery", "transition_as": "leaf_off"}, _lock(v), -43.5)
    assert (got["state"], got["drawn"]) == ("transition", "leaf_off")
    assert s.drawn_state({"mode": "imagery"}, _lock(v), -43.5)["drawn"] == "leaf_on"


def test_fixed_modes_ignore_the_imagery() -> None:
    assert s.drawn_state({"mode": "leaf_off"}, _lock({}), -43.5) == {
        "mode": "leaf_off",
        "drawn": "leaf_off",
    }


def test_deciduous_is_the_same_in_every_season_and_follows_the_taxon() -> None:
    """A tree's deciduousness is drawn in every season (so its model is the same leaf-on
    and leaf-off); a drawn taxon's leaf habit decides, and the draw is made either way."""
    from three_dgeo_tiles.vegetation.season import deciduous_of

    shares = {"round_broadleaf": 0.6}
    for seed in range(50):
        plain = deciduous_of(np.random.default_rng(seed), "round_broadleaf", shares)
        again = deciduous_of(np.random.default_rng(seed), "round_broadleaf", shares)
        assert plain == again
        for leaf, want in (("D", True), ("E", False), ("", plain)):
            rng = np.random.default_rng(seed)
            assert deciduous_of(rng, "round_broadleaf", shares, leaf) is want
            ref = np.random.default_rng(seed)
            ref.random()  # the share's draw: the stream moves the same with or without
            assert rng.random() == ref.random()
    # a deciduous taxon in an archetype with no share (a larch drawn as a conifer)
    assert deciduous_of(np.random.default_rng(0), "conifer", shares, "D") is True
    assert deciduous_of(np.random.default_rng(0), "conifer", shares) is False
