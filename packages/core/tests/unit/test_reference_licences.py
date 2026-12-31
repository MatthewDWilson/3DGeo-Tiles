# SPDX-License-Identifier: AGPL-3.0-or-later
"""Every source of a plant model is openly licensed, or recorded as a judgement call
(ADR 0158; the owner, hub #65, 30 December 2026)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any
from urllib.parse import urlparse

import pytest

from three_dgeo_tiles.vegetation.instancing import LIBRARY_DIR

REPO = Path(__file__).resolve().parents[4]
CATALOGUE = json.loads((LIBRARY_DIR / "catalogue.json").read_text(encoding="utf-8"))["models"]
DOC: dict[str, Any] = json.loads(
    (LIBRARY_DIR / "reference_licences.json").read_text(encoding="utf-8")
)


def _own(ref: str) -> bool:
    """A path in this repository (an ADR, a module): our own work."""
    return not urlparse(ref).scheme


def _entry(ref: str) -> dict[str, Any] | None:
    return DOC["urls"].get(ref) or DOC["hosts"].get(urlparse(ref).netloc)


def test_the_file_matches_its_schema() -> None:
    jsonschema = pytest.importorskip("jsonschema")
    schema = json.loads(
        (LIBRARY_DIR / "reference_licences.schema.json").read_text(encoding="utf-8")
    )
    jsonschema.Draft202012Validator(schema).validate(DOC)
    # CC BY in any version, ported ones included, as the owner ruled (hub #65, 31 December 2026)
    assert DOC["allowed"] == [
        "CC-BY-2.0",
        "CC-BY-2.5",
        "CC-BY-3.0",
        "CC-BY-3.0-NZ",
        "CC-BY-4.0",
        "CC0-1.0",
        "public-domain",
    ]


def test_the_file_is_written_sorted() -> None:
    text = (LIBRARY_DIR / "reference_licences.json").read_text(encoding="utf-8")
    want = {
        **DOC,
        **{k: dict(sorted(DOC[k].items())) for k in ("hosts", "urls", "judgements", "unchecked")},
    }
    want["unchecked"] = {m: sorted(r) for m, r in want["unchecked"].items()}
    assert text == json.dumps(want, indent=1, ensure_ascii=False) + "\n"


def test_repository_references_exist() -> None:
    missing = [
        (m, r)
        for m, e in CATALOGUE.items()
        for r in e["references"]
        if _own(r) and not (REPO / r).exists()
    ]
    assert not missing


@pytest.mark.parametrize("model", sorted(CATALOGUE))
def test_every_reference_is_open_or_still_unchecked(model: str) -> None:
    unchecked = set(DOC["unchecked"].get(model, ()))
    refs = [r for r in CATALOGUE[model]["references"] if not _own(r) and r not in unchecked]
    allowed = set(DOC["allowed"])
    no_entry = [r for r in refs if _entry(r) is None]
    assert not no_entry, f"{model}: give these a licence in reference_licences.json"
    entries = {r: _entry(r) or {} for r in refs}
    open_refs = [r for r, e in entries.items() if e["licence"] in allowed]
    for r, e in entries.items():
        if e["licence"] in allowed:
            continue
        # a closed page (Wikipedia) may stand only beside an open source, never alone
        assert e.get("alongside_only") and open_refs, f"{model}: {r} is {e['licence']}"
    if model not in DOC["unchecked"]:
        assert open_refs or model in DOC["judgements"], (
            f"{model}: cite an open source, or record the judgement call"
        )


def test_nothing_stale() -> None:
    """Entries name models and references the catalogue still has."""
    every = {r for e in CATALOGUE.values() for r in e["references"]}
    assert set(DOC["judgements"]) <= set(CATALOGUE)
    assert set(DOC["unchecked"]) <= set(CATALOGUE)
    for m, refs in DOC["unchecked"].items():
        assert set(refs) <= set(CATALOGUE[m]["references"]), m
    assert set(DOC["urls"]) <= every
    used = {urlparse(r).netloc for r in every}
    assert set(DOC["hosts"]) <= used
