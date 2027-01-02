# SPDX-License-Identifier: AGPL-3.0-or-later
"""Seasonal tree palette (ADR 0081, Phase 2 plan D3).

The orthophoto shows the trees in the season it was flown. Where a style asks for it
(``tree.season``), deciduous trees are drawn leaf-off when the imagery was:

1. **Capture date:** from the imagery entry of the source lock (``capture_start`` and
   ``capture_end``, as LINZ collections give them). The middle of the window is used.
   A window longer than ``MAX_WINDOW_DAYS`` (some regional surveys take two summers)
   spans seasons, so no state is read from it.
2. **Leaf state at that date:** temperate deciduous months by hemisphere, and always
   leaf-on within the tropics.

Why not a measured phenology: MODIS phenology needs an Earthdata login, and Sentinel-2
greenness over the AOI was measured and rejected (the spike in ADR 0081;
``scripts/spike_season_s2.py``). At 20 m it follows lawns, which brown in a Canterbury
summer; over LiDAR crowns at 10 m the winter drop is real but weak, and 10 to 14
cloud-free scenes a year are too few to date it.
"""

from __future__ import annotations

import datetime as dt
from collections.abc import Mapping
from typing import Any

import numpy as np

LEAF_ON = "leaf_on"
TRANSITION = "transition"
LEAF_OFF = "leaf_off"
#: One seasonal tileset: the viewer draws the season (ADR 0092).
TIME_SLIDER = "time_slider"

#: Months (1-12) of temperate deciduous trees by hemisphere.
CALENDAR = {
    "north": {LEAF_OFF: (12, 1, 2, 3), TRANSITION: (4, 10, 11)},
    "south": {LEAF_OFF: (6, 7, 8, 9), TRANSITION: (4, 5, 10)},
}
TROPIC_DEG = 23.44
#: A longer capture window spans seasons: no single state.
MAX_WINDOW_DAYS = 92


def capture_window(lock: Any) -> tuple[dt.date, dt.date] | None:
    """The imagery's capture window from the lock, or None where it is not recorded."""
    for e in lock.entries:
        if e.role != "imagery":
            continue
        v = e.version or {}
        start, end = v.get("capture_start"), v.get("capture_end")
        if start and end:
            return _date(start), _date(end)
    return None


def _date(s: str) -> dt.date:
    return dt.datetime.fromisoformat(str(s).replace("Z", "+00:00")).date()


def mid_date(window: tuple[dt.date, dt.date]) -> dt.date:
    a, b = window
    return a + (b - a) / 2


def calendar_state(day: dt.date, lat: float) -> str:
    """Leaf state of temperate deciduous trees from the month and the hemisphere."""
    if abs(lat) < TROPIC_DEG:
        return LEAF_ON
    months = CALENDAR["north" if lat >= 0 else "south"]
    for state in (LEAF_OFF, TRANSITION):
        if day.month in months[state]:
            return state
    return LEAF_ON


def imagery_state(lock: Any, lat: float) -> dict[str, Any]:
    """The leaf state at the imagery's capture date, with its evidence. Without a usable
    capture window the state is None and the trees are drawn leaf-on."""
    window = capture_window(lock)
    if window is None:
        return {"state": None, "source": "no_capture_date"}
    out: dict[str, Any] = {"capture": [window[0].isoformat(), window[1].isoformat()]}
    if (window[1] - window[0]).days > MAX_WINDOW_DAYS:
        return {**out, "state": None, "source": "window_too_long"}
    return {**out, "state": calendar_state(mid_date(window), lat), "source": "calendar"}


def drawn_state(cfg: Mapping[str, Any], lock: Any, lat: float) -> dict[str, Any]:
    """What a style's ``tree.season`` draws (``drawn``: leaf-on or leaf-off), and why."""
    mode = str(cfg["mode"])
    if mode != "imagery":
        return {"mode": mode, "drawn": mode}
    out = {"mode": mode, **imagery_state(lock, lat)}
    state = out["state"] or LEAF_ON
    if state == TRANSITION:
        state = str(cfg.get("transition_as", LEAF_ON))
    return {**out, "drawn": state}


def time_slider(cfg: Mapping[str, Any] | None, lock: Any, lat: float) -> bool:
    """Whether a style's ``tree.season`` gives the product the viewer's season slider
    (ADR 0092). Every instanced tile of such a product carries the phenology feature-ID
    set, since the viewer's season shader reads it on all of them (ADR 0092, update)."""
    return bool(cfg) and drawn_state(cfg or {}, lock, lat)["drawn"] == TIME_SLIDER


def is_deciduous(rng: np.random.Generator, kind: str, shares: Mapping[str, float]) -> bool:
    """Whether a tree of archetype ``kind`` is deciduous: a draw against the style's share
    for that archetype (0 where the style names none)."""
    share = float(shares.get(kind, 0.0))
    return share > 0 and float(rng.random()) < share


def deciduous_of(
    rng: np.random.Generator, kind: str, shares: Mapping[str, float], leaf: str = ""
) -> bool:
    """Whether a tree is deciduous, the same in every season (so its model is too): a
    drawn taxon's leaf habit (``"D"`` or ``"E"``, ADR 0091 §1) where known, else the
    archetype's share. The share is drawn either way, so the stream stays where it was."""
    drawn = is_deciduous(rng, kind, shares)
    return leaf == "D" if leaf else drawn
