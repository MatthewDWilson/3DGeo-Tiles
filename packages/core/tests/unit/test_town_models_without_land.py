"""Library trees without the land map still prefer models of the region (ADR 0151
amendment; flora, 1 January 2027): before, ``detailed`` (0.309.0) drew jacarandas and
cabbage trees in Zurich, because the town preference ran only with ``species_from_land``."""

from __future__ import annotations

import pytest
import shapely

from three_dgeo_tiles.vegetation import ranges as ranges_mod
from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS, candidate_models

ZURICH = shapely.box(8.50, 47.35, 8.57, 47.40)
KAIAPOI = shapely.box(172.63, -43.40, 172.68, -43.37)


@pytest.mark.parametrize(
    ("aoi", "unwanted"),
    [(ZURICH, {"jacaranda", "cabbage_tree"}), (KAIAPOI, {"jacaranda"})],
)
def test_generic_round_broadleaf_without_biome(aoi: shapely.Polygon, unwanted: set[str]) -> None:
    areas = ranges_mod.site_areas(aoi)
    lib = set(DETAIL_MODELS["round_broadleaf"])
    tree = {"kind": "round_broadleaf", "models": [], "town": (areas, 0)}
    got = candidate_models(tree, DETAIL_MODELS, lib)
    assert got and not unwanted & set(got)
    assert {"oak_medium", "ash_medium"} <= set(got)


def test_a_tree_without_town_keeps_the_whole_set() -> None:
    tree = {"kind": "round_broadleaf", "models": []}
    names = DETAIL_MODELS["round_broadleaf"]
    assert candidate_models(tree, DETAIL_MODELS, set(names)) == list(names)
