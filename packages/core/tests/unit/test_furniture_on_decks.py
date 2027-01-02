# SPDX-License-Identifier: AGPL-3.0-or-later
"""Street furniture on a bridge stands on its deck (ADR 0112, amendment)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.furniture import on_decks
from three_dgeo_tiles.furniture.rules import MAPPED, RULE, Item
from three_dgeo_tiles.transport.bridges import DeckLine, DeckProfile

LINE = shapely.LineString([(0, 0), (100, 0)])  # the deck: 8 m wide, 20 m up
ROAD = shapely.LineString([(-100, 0), (200, 0)])  # its street, with both approaches


def _flat(z: float) -> Any:
    return lambda x, y: np.full(len(np.asarray(x)), z)


def _deck(z: float, level: int = 1, line: shapely.LineString = LINE) -> on_decks.Deck:
    n = int(line.length // 2) + 1
    s = np.linspace(0.0, line.length, n)
    prof = DeckProfile(s, np.full(n, z), np.zeros(n), "dsm_median", 1.0)
    return DeckLine(line, 8.0, level), prof


def _item(fid: str, x: float, y: float, road: str = "", source: str = MAPPED) -> Item:
    return Item(fid, "street_lamp", "street_lamp", x, y, (0.0, 1.0), source, fid, road)


def _lift(items: list[Item], levels: dict[str, int], **kw: Any) -> tuple[Any, list[str]]:
    deck = _deck(20.0)
    streets = kw.pop("streets", {"road": (ROAD, [deck])})
    z = np.zeros(len(items))
    return on_decks.lift(items, z, levels, streets, [deck], _flat(0.0), 2.0, 6.0)


def test_a_mapped_item_with_a_level_over_a_deck_stands_on_it() -> None:
    items = [
        _item("on", 50, 3),  # on the deck, level 1
        _item("no-level", 50, -3),  # over the deck, but the source gives no level
        _item("beside", 50, 30),  # level 1, but not over a deck
        _item("at-the-edge", 50, 5.5),  # within the margin of the deck's edge
    ]
    z, raised = _lift(items, {"on": 1, "beside": 1, "at-the-edge": 1})
    assert z.tolist() == pytest.approx([20.0, 0.0, 0.0, 20.0])
    assert raised == ["at-the-edge", "on"]


def test_an_item_of_a_street_follows_its_deck_and_never_hovers() -> None:
    """A rule lamp at the kerb is as high as the carriageway; past the deck's end it comes
    down to the ground within the blend, and it is never above the deck."""
    items = [
        _item("mid", 50, 6.5, "road", RULE),  # at the kerb, beyond the deck's margin
        _item("end", 100, 5, "road", RULE),
        _item("just-past", 106, 5, "road", RULE),
        _item("approach", 150, 5, "road", RULE),
        _item("other-street", 50, 0, "under", RULE),  # a street below the bridge
    ]
    z, raised = _lift(items, {})
    assert z[0] == pytest.approx(20.0)
    assert z[1] == pytest.approx(20.0)
    assert 0.0 < z[2] < 20.0
    assert z[3] == 0.0 and z[4] == 0.0
    assert raised == ["end", "just-past", "mid"]


def test_a_street_item_keeps_its_own_ground_not_the_gully_under_the_centreline() -> None:
    """Past the deck the item returns to the terrain under itself."""
    items = [_item("bank", 140, 5, "road", RULE)]
    z, raised = on_decks.lift(
        items, np.array([7.0]), {}, {"road": (ROAD, [_deck(20.0)])}, [], _flat(-30.0), 2.0, 6.0
    )
    assert z.tolist() == [7.0] and raised == []


def test_nothing_changes_without_decks_and_the_result_is_repeatable() -> None:
    items = [_item("a", 50, 0), _item("b", 50, 0, "road", RULE)]
    z, raised = on_decks.lift(items, np.array([1.0, 2.0]), {"a": 1}, {}, [], _flat(0.0), 2.0, 6.0)
    assert z.tolist() == [1.0, 2.0] and raised == []
    assert _lift(items, {"a": 1})[0].tolist() == _lift(items, {"a": 1})[0].tolist()


def test_over_decks_and_the_decks_of_a_street() -> None:
    deck, other = _deck(20.0), _deck(9.0, line=shapely.LineString([(0, 50), (100, 50)]))
    over = on_decks.over_decks(
        np.array([50.0, 50.0, 50.0]), np.array([0.0, 5.9, 6.1]), [deck[0]], 2.0
    )
    assert over.tolist() == [True, True, False]
    assert on_decks.over_decks(np.array([1.0]), np.array([1.0]), [], 2.0).tolist() == [False]
    assert on_decks.decks_of([deck, other], [DeckLine(LINE, 5.0)]) == [deck]


def test_a_mapped_item_takes_the_deck_at_its_level() -> None:
    """Two decks, one above the other: an item at level 1 stands on the lower one."""
    low, high = _deck(10.0, 1), _deck(20.0, 2)
    items = [_item("l1", 50, 0), _item("l2", 50, 1)]
    z, _ = on_decks.lift(
        items, np.zeros(2), {"l1": 1, "l2": 2}, {}, [low, high], _flat(0.0), 2.0, 6.0
    )
    assert z.tolist() == pytest.approx([10.0, 20.0])
