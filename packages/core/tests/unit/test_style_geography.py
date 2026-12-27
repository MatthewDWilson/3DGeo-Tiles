# SPDX-License-Identifier: AGPL-3.0-or-later
"""--style auto: a building's codes → its style pack (P2-57)."""

from __future__ import annotations

import copy
import json
from pathlib import Path
from typing import Any

import pytest

from three_dgeo_tiles.buildings import geography as geo

GEO = {
    **{
        "che-mittelland": {"iso3166_1": "CH", "iso3166_2": ["CH-BS", "CH-BL"]},
        "che-country": {"iso3166_1": "CH"},
        "deu-southwest": {"iso3166_1": "DE", "iso3166_2": ["DE-BW"]},
        "fra-country": {"iso3166_1": "FR"},
        "gbr-london": {"iso3166_1": "GB", "gss": ["E09000001", "E09000033"]},
        "aus-arid-interior": {"iso3166_1": "AU", "auto": False},
    }
}
INDEX = geo.pack_index(GEO)


@pytest.mark.parametrize(
    ("codes", "want"),
    [
        (("CH", "CH-BS", None, None), ("che-mittelland", "subdivision")),
        (("CH", "CH-ZH", None, None), ("che-country", "country")),  # no regional pack
        (("FR", "FR-GES", "FR-68", None), ("fra-country", "country")),  # Basel's Alsace
        (("DE", None, "DE-BW", None), ("deu-southwest", "local")),
        (("GB", "GB-ENG", "GB-LND", "E09000033"), ("gbr-london", "gss")),
        (("GB", "GB-ENG", None, "E06000057"), (None, "generic")),  # no country pack
        (("AU", "AU-NT", None, None), (None, "generic")),  # auto: false is never chosen
        ((None, None, None, None), (None, "generic")),  # outside every piece
    ],
)
def test_a_building_takes_the_most_local_pack(codes: tuple, want: tuple) -> None:
    assert geo.choose(INDEX, *codes) == want


def test_a_code_claimed_twice_is_an_error() -> None:
    bad = {"a-x": {"iso3166_1": "CH", "iso3166_2": ["CH-BS"]},
           "b-x": {"iso3166_1": "CH", "iso3166_2": ["CH-BS"]}}  # fmt: skip
    with pytest.raises(ValueError, match="CH-BS is claimed by a-x and b-x"):
        geo.pack_index(bad)


def _auto_style(**pack: str) -> Any:
    from three_dgeo_tiles.style import Style, load_style, validate_style

    base = load_style()
    doc = copy.deepcopy(dict(base.doc))
    doc["building"]["pack"] = {"id": "auto", **pack}
    schema = json.loads((Path(base.path).parent / "schema.json").read_text(encoding="utf-8"))
    validate_style(doc, schema)
    return Style(doc, base.path)


def test_an_auto_style_has_no_pack_of_its_own_and_lends_one_per_building() -> None:
    s = _auto_style()
    assert s.pack_auto and s.pack_id is None and s.pack_sha256 is None
    assert s.pack_boundaries == "osm"
    one = s.with_pack("che-mittelland")
    assert (one.pack_id, one.pack_auto) == ("che-mittelland", False)
    assert one.pack_sha256  # the chosen pack is loaded and hashed as when named
    assert s.with_pack(None).pack_id is None and not s.with_pack(None).pack_auto
    assert _auto_style(boundaries="naturalearth").pack_boundaries == "naturalearth"


def test_boundaries_belong_to_auto_only() -> None:
    from three_dgeo_tiles.style import StyleError, load_style, validate_style

    base = load_style()
    doc = copy.deepcopy(dict(base.doc))
    doc["building"]["pack"] = {"id": "che-mittelland", "boundaries": "osm"}
    schema = json.loads((Path(base.path).parent / "schema.json").read_text(encoding="utf-8"))
    with pytest.raises(StyleError):
        validate_style(doc, schema)


def test_the_shipped_geography_places_basel_and_london() -> None:
    idx = geo.library_index()
    assert geo.choose(idx, "CH", "CH-BS") == ("che-mittelland", "subdivision")
    assert geo.choose(idx, "DE", "DE-BW") == ("deu-southwest", "subdivision")
    assert geo.choose(idx, "FR", "FR-GES", "FR-68") == ("fra-country", "country")
    assert geo.choose(idx, "GB", "GB-ENG", "GB-LND", "E09000033")[0] == "gbr-london"
