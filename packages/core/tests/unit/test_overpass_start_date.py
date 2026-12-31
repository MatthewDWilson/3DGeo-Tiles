# SPDX-License-Identifier: AGPL-3.0-or-later
"""Register row 47: the areas source keeps ``start_date``; older locks fetch as locked."""

from __future__ import annotations

from three_dgeo_tiles.sources import overpass as op


def test_areas_keep_start_date() -> None:
    assert {"start_date", "man_made"} <= set(op._keys("areas", {}))


def test_an_older_lock_is_fetched_with_its_own_keys() -> None:
    old = op.OLDER_AREA_KEYS[0]
    locked = op._key_digest({"area_keys": old})
    assert locked != op._key_digest({})  # the default changed
    assert op.as_locked({}, locked) == {"area_keys": old}


def test_a_lock_with_todays_keys_or_its_own_is_unchanged() -> None:
    assert op.as_locked({}, op._key_digest({})) == {}
    own = {"area_keys": ["building"]}
    assert op.as_locked(own, "whatever") == own
    assert op.as_locked({}, "") == {}
