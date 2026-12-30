# SPDX-License-Identifier: AGPL-3.0-or-later
"""``build --season time-slider``: the season time slider from one switch (ADR 0103).

It needs three things, which the switch supplies where the build lacks them:

1. Detailed trees: ``vegetation.instancing.enabled``.
2. The style's ``tree.season.mode: time_slider``. A style with a season block keeps its
   deciduous shares and leaf-off palette; one without gets :data:`DEFAULT_SEASON`.
3. The site's monthly temperatures, ``vegetation.phenology``: kept if the profile or
   config gives them, else looked up by :func:`three_dgeo_tiles.climatology.resolve`.

The style keeps its id and version, so every tree keeps its seed, position and model; only
the season changes.
"""

from __future__ import annotations

import copy
import dataclasses
from collections.abc import Callable, Mapping
from typing import Any

from three_dgeo_tiles.style import Style

MODES = ("time-slider",)

#: The season block for a style without one: Canterbury's shares and leaf-off palette.
#: Where a tree's taxon is drawn (ADR 0091), its leaf habit decides instead.
DEFAULT_SEASON: dict[str, Any] = {
    "mode": "time_slider",
    "transition_as": "leaf_on",
    "deciduous_share": {"round_broadleaf": 0.6, "columnar": 0.8},
    "leaf_off_palette": [
        {"colour": "#857a6a", "weight": 0.35},
        {"colour": "#766c5e", "weight": 0.3},
        {"colour": "#968c7b", "weight": 0.2},
        {"colour": "#665e53", "weight": 0.15},
    ],
}


class SeasonSetupError(ValueError):
    """The build cannot have the slider as configured (for example, no tree models)."""


def slider_style(style: Style) -> Style:
    """The style with ``tree.season.mode`` set to ``time_slider``."""
    doc = copy.deepcopy(dict(style.doc))
    tree = doc.setdefault("tree", {})
    season = tree.get("season")
    tree["season"] = {**season, "mode": "time_slider"} if season else copy.deepcopy(DEFAULT_SEASON)
    return dataclasses.replace(style, doc=doc)


def slider_config(
    config: Mapping[str, Any],
    lat: float,
    lon: float,
    *,
    resolve: Callable[[float, float], tuple[dict[str, Any] | None, str]] | None = None,
) -> tuple[dict[str, Any], str]:
    """The build config with instancing on and the site's phenology, and where the
    temperatures came from (``config``, ``cache``, ``bundled``, ``fetched`` or
    ``latitude``)."""
    veg = dict(config.get("vegetation") or {})
    inst = dict(veg.get("instancing") or {})
    from three_dgeo_tiles.config import data_dir
    from three_dgeo_tiles.vegetation import flora

    try:
        flora.source_dirs(inst, data_dir())
    except flora.LibraryError as exc:
        raise SeasonSetupError(
            f"--season time-slider needs the detailed trees' models: {exc}"
        ) from exc
    inst["enabled"] = True
    veg["instancing"] = inst
    how = "config"
    if not veg.get("phenology"):
        if resolve is None:
            from three_dgeo_tiles.climatology import resolve as resolve_site

            resolve = resolve_site
        block, how = resolve(lat, lon)
        if block is not None:
            veg["phenology"] = block
    return {**config, "vegetation": veg}, how
