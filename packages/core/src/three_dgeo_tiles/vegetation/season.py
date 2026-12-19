# SPDX-License-Identifier: AGPL-3.0-or-later
"""Seasonal tree palette (ADR 0081, Phase 2 plan D3).

The orthophoto shows the trees in the season it was flown. Where a style asks for it
(``tree.season``), deciduous trees are drawn leaf-off when the imagery was:

1. **Capture date:** from the imagery entry of the source lock (``capture_start`` and
   ``capture_end``, as LINZ collections give them). The middle of the window is used.
   A window longer than ``max_window_days`` (some regional surveys take two summers)
   spans seasons, so no state is read from it.
2. **Leaf state at that date**, in order of evidence:
   - **Sentinel-2** (where the profile locks a ``satellite_series``): the green NDVI
     ``(NIR - green) / (NIR + green)`` of the vegetation pixels (SCL class 4), per
     scene. The state is the ratio of the scenes near the capture day of year (within
     ``window_days``) to the year's high (90th percentile).
   - **Calendar**, otherwise: temperate leaf-off months by hemisphere, and always
     leaf-on within the tropics.

The Sentinel-2 series is of another year than the imagery, so it describes the usual
seasonal cycle at the site (a climatology of one year), not the day itself.
"""

from __future__ import annotations

import datetime as dt
import re
from collections.abc import Mapping, Sequence
from typing import Any

import numpy as np

LEAF_ON = "leaf_on"
TRANSITION = "transition"
LEAF_OFF = "leaf_off"

#: Months (1-12) by hemisphere for the calendar fallback.
CALENDAR = {
    "north": {LEAF_OFF: (12, 1, 2, 3), TRANSITION: (4, 10, 11)},
    "south": {LEAF_OFF: (6, 7, 8, 9), TRANSITION: (4, 5, 10)},
}
TROPIC_DEG = 23.44

DEFAULTS: dict[str, Any] = {
    "max_window_days": 92,  # a longer capture window spans seasons: no single state
    "window_days": 20,  # scenes within this many days of the capture day of year
    "min_scenes": 2,  # near the capture date, with enough vegetation pixels
    "min_pixels": 200,  # vegetation pixels for a scene to count
    "leaf_on_ratio": 0.9,  # greenness / year high at or above: leaf-on
    "leaf_off_ratio": 0.75,  # below: leaf-off; in between: transition
}

_DATE_IN_ID = re.compile(r"_(\d{8})(?:T\d{6})?_")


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
    """Leaf state from the month and the hemisphere (the fallback)."""
    if abs(lat) < TROPIC_DEG:
        return LEAF_ON
    months = CALENDAR["north" if lat >= 0 else "south"]
    for state in (LEAF_OFF, TRANSITION):
        if day.month in months[state]:
            return state
    return LEAF_ON


def scene_date(item_id: str) -> dt.date | None:
    """The acquisition date in a Sentinel-2 item ID (``..._20230115_...``)."""
    m = _DATE_IN_ID.search(f"_{item_id}_")
    return dt.datetime.strptime(m.group(1), "%Y%m%d").date() if m else None


def scene_greenness(job: Mapping[str, Any]) -> dict[str, Any]:
    """Median green NDVI of one scene's vegetation pixels over the AOI window."""
    from three_dgeo_tiles.water.satellite import read_bands

    green, nir, scl = read_bands(job)
    veg = (scl == 4) & (green > 0) & (nir > 0)
    n = int(veg.sum())
    if n == 0:
        return {"pixels": 0, "gndvi": None}
    g = (nir[veg] - green[veg]) / (nir[veg] + green[veg])
    return {"pixels": n, "gndvi": round(float(np.median(g)), 4)}


def _doy_distance(a: int, b: int) -> int:
    d = abs(a - b) % 365
    return min(d, 365 - d)


def series_state(
    samples: Sequence[tuple[dt.date, float, int]], day: dt.date, cfg: Mapping[str, Any]
) -> dict[str, Any] | None:
    """Leaf state at ``day`` from ``(scene date, greenness, pixels)``, or None where too
    few scenes are near that day of the year."""
    good = [(d, g) for d, g, n in samples if g is not None and n >= int(cfg["min_pixels"])]
    if not good:
        return None
    high = float(np.percentile([g for _, g in good], 90))
    target = day.timetuple().tm_yday
    near = [
        g
        for d, g in good
        if _doy_distance(d.timetuple().tm_yday, target) <= int(cfg["window_days"])
    ]
    if len(near) < int(cfg["min_scenes"]) or high <= 0:
        return None
    ratio = float(np.median(near)) / high
    if ratio >= float(cfg["leaf_on_ratio"]):
        state = LEAF_ON
    elif ratio < float(cfg["leaf_off_ratio"]):
        state = LEAF_OFF
    else:
        state = TRANSITION
    return {"state": state, "ratio": round(ratio, 3), "scenes_near": len(near), "scenes": len(good)}


def is_deciduous(rng: np.random.Generator, kind: str, shares: Mapping[str, float]) -> bool:
    """Whether a tree of archetype ``kind`` is deciduous: a draw against the style's share
    for that archetype (0 where the style names none)."""
    share = float(shares.get(kind, 0.0))
    return share > 0 and float(rng.random()) < share
