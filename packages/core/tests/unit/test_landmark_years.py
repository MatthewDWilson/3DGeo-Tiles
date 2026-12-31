# SPDX-License-Identifier: AGPL-3.0-or-later
"""Register row 47: a landmark look may be limited to the years a building was built in."""

from __future__ import annotations

from typing import Any

import pytest

from three_dgeo_tiles.buildings import landmarks
from three_dgeo_tiles.buildings.packs import load_landmarks

CHURCH = {"building": ["church"], "amenity": ["place_of_worship"]}


def _entry(eid: str, years: list[int | None] | None = None) -> dict[str, Any]:
    e: dict[str, Any] = {"id": eid, "match": CHURCH, "look": {}}
    if years is not None:
        e["built_years"] = years
    return e


OLD, NEW = _entry("church", [None, 1945]), _entry("church-modern", [1946, None])
TAGS = {"building": "church"}


def test_a_1980_church_skips_the_old_look() -> None:
    assert landmarks.match([OLD, NEW], TAGS, 1980) == (1, NEW)


def test_a_church_of_900_takes_the_old_look_with_no_lower_bound() -> None:
    assert landmarks.match([OLD, NEW], TAGS, 900) == (0, OLD)


def test_the_bounds_are_inclusive() -> None:
    assert landmarks.match([OLD, NEW], TAGS, 1945) == (0, OLD)
    assert landmarks.match([OLD, NEW], TAGS, 1946) == (1, NEW)


def test_no_known_year_takes_the_first_as_before() -> None:
    assert landmarks.match([OLD, NEW], TAGS, None) == (0, OLD)


def test_an_entry_without_built_years_ignores_the_year() -> None:
    plain = _entry("church")
    assert landmarks.match([plain], TAGS, 1980) == (0, plain)


@pytest.mark.parametrize(
    ("reg", "start", "year"),
    [
        (1959, "1900", 1959),  # the register first
        (None, "1885", 1885),
        (None, "1885-06-01", 1885),
        (None, "~1885", 1885),
        (None, "1885..1890", 1885),
        (None, "C19", None),
        (None, "late 1800s", None),
        (None, None, None),
    ],
)
def test_built_year(reg: int | None, start: str | None, year: int | None) -> None:
    tags = {"start_date": start} if start else {}
    assert landmarks.built_year(reg, tags) == year


def test_a_reversed_range_is_refused() -> None:
    probs = landmarks.check_built_years([_entry("x", [1945, 1100])], "f")
    assert probs and "ends before it starts" in probs[0]


def test_overlapping_ranges_with_the_same_match_are_refused() -> None:
    probs = landmarks.check_built_years([_entry("a", [None, 1950]), _entry("b", [1946, None])], "f")
    assert probs and "overlapping" in probs[0]
    assert landmarks.check_built_years([OLD, NEW], "f") == []


def test_the_shipped_library_passes() -> None:
    assert load_landmarks()  # loads, with check_built_years applied


@pytest.mark.parametrize(
    ("year", "look"),
    [
        (1100, "church"),
        (1945, "church"),
        (1946, "church-modern"),
        (1980, "church-modern"),
        (None, "church"),
    ],
)
def test_the_shipped_church_looks_split_at_1945(year: int | None, look: str) -> None:
    hit = landmarks.match(load_landmarks(), {"building": "church"}, year)
    assert hit is not None and hit[1]["id"] == look
