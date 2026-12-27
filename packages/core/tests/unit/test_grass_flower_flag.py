# SPDX-License-Identifier: AGPL-3.0-or-later
"""The vegetation layer's flower flag for flowering grass tufts (ADR 0135)."""

from __future__ import annotations

from types import SimpleNamespace
from typing import Any

from three_dgeo_tiles.vegetation.stage import grass_flowers


def _style(doc: dict[str, Any]) -> SimpleNamespace:
    return SimpleNamespace(doc=doc)


def test_flag_only_for_a_flowering_share_above_zero() -> None:
    assert not grass_flowers(_style({}))
    assert not grass_flowers(_style({"groundcover": {"tufts": {}}}))
    assert not grass_flowers(_style({"groundcover": {"tufts": {"flowering_share": {}}}}))
    zero = {"groundcover": {"tufts": {"flowering_share": {"toetoe": 0.0}}}}
    assert not grass_flowers(_style(zero))
    some = {"groundcover": {"tufts": {"flowering_share": {"toetoe": 0.0, "tussock_silver": 0.3}}}}
    assert grass_flowers(_style(some))
