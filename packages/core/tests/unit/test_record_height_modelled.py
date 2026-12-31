# SPDX-License-Identifier: AGPL-3.0-or-later
"""Record heights that a model estimated say ``model``, so their evidence is modelled."""

from __future__ import annotations

import json

from three_dgeo_tiles.buildings.lod1 import record_height_modelled
from three_dgeo_tiles.evidence import evidence_of


def _props(*sources: tuple[str, str]) -> str:
    return json.dumps({"sources": [{"property": p, "dataset": d} for p, d in sources]})


def test_a_microsoft_height_is_modelled() -> None:
    props = _props(("", "OpenStreetMap"), ("/properties/height", "Microsoft ML Buildings"))
    assert record_height_modelled(props)


def test_a_mapped_height_is_not() -> None:
    assert not record_height_modelled(_props(("", "OpenStreetMap")))
    assert not record_height_modelled(_props(("/properties/height", "Esri Community Maps")))
    assert not record_height_modelled(None) and not record_height_modelled("not json")


def test_the_evidence_follows_the_height_source() -> None:
    row = {"feature_type": "building", "source_provider": "overture"}
    assert evidence_of({**row, "height_source": "model"})["evidence_height"] == "modelled"
    assert evidence_of({**row, "height_source": "overture"})["evidence_height"] == "observed"


def test_under_procedural_an_estimated_height_gives_way() -> None:
    """Review on #467: an estimated record height says ``model``, so under
    ``unobserved: {mode: procedural}`` the pack's storeys or neighbours replace it."""
    from three_dgeo_tiles.buildings.stage import modelled_unobserved

    rec = {"height_source": "model", "reconstruction_method": "record height (Microsoft)"}
    assert modelled_unobserved(rec, {"mode": "procedural"})
    assert not modelled_unobserved(rec, {"mode": "drop"})
