# SPDX-License-Identifier: AGPL-3.0-or-later
"""Taxon resolver (ADR 0091, step 1): synthetic names, the shipped tables."""

from __future__ import annotations

import pytest

from three_dgeo_tiles.vegetation import taxa
from three_dgeo_tiles.vegetation.archetypes import KINDS
from three_dgeo_tiles.vegetation.stage import TREE_MODELS

TABLE = taxa.load_table()
INDEX = taxa.model_index(TREE_MODELS)
SHAPES = {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}


def res(name: str | None = None, **kw: str) -> taxa.Resolution:
    return taxa.resolve(taxa.parse(name, fixes=TABLE.fixes, **kw), TABLE, INDEX, SHAPES)


@pytest.mark.parametrize(
    ("text", "want"),
    [
        ("Quercus robur", taxa.Taxon("Quercus", "robur")),
        ("quercus ROBUR", taxa.Taxon("Quercus", "robur")),
        ("Quercus robur L.", taxa.Taxon("Quercus", "robur")),
        ("Quercus robur 'Fastigiata'", taxa.Taxon("Quercus", "robur", "Fastigiata")),
        ("Prunus sp.", taxa.Taxon("Prunus")),
        ("Prunus spp.", taxa.Taxon("Prunus")),
        ("Acer", taxa.Taxon("Acer")),
        ("× Cupressocyparis leylandii", taxa.Taxon("Cupressocyparis", "leylandii")),
        ("Salix × sepulcralis", taxa.Taxon("Salix", "sepulcralis")),
        ("Platanus x acerifolia", taxa.Taxon("Platanus", "acerifolia")),
        ("Pittosporum tenuifolium subsp. colensoi", taxa.Taxon("Pittosporum", "tenuifolium")),
        ("Copromsa robusta", taxa.Taxon("Coprosma", "robusta")),  # genus fix
    ],
)
def test_parse_normalises_names(text: str, want: taxa.Taxon) -> None:
    assert taxa.parse(text, fixes=TABLE.fixes) == want


def test_parse_from_fields_and_rejects_non_names() -> None:
    assert taxa.parse(genus="Quercus", species="robur", cultivar="Fastigiata") == taxa.Taxon(
        "Quercus", "robur", "Fastigiata"
    )
    assert taxa.parse(genus="Quercus", species="Quercus robur") == taxa.Taxon("Quercus", "robur")
    for bad in ("", "  ", "123", "? unknown", None):
        assert taxa.parse(bad) is None


@pytest.mark.parametrize(
    ("name", "model", "via"),
    [
        ("Quercus robur", "oak_medium", "species"),
        ("Pinus radiata", "pine_mature", "species"),
        ("Pinus canariensis", "pine_medium", "genus"),
        ("Metrosideros excelsa", "pohutukawa", "species"),
        ("Washingtonia robusta", "fan_palm", "genus"),
        ("Cyathea medullaris", "tree_fern", "genus"),
        ("Archontophoenix cunninghamiana", "crownshaft_palm", "genus"),
        ("Salix babylonica", "weeping", "species"),
        ("Samanea saman", "raintree", "species"),
        ("Parkinsonia florida", "palo_verde", "genus"),
        ("Carnegiea gigantea", "saguaro", "species"),
    ],
)
def test_names_that_pick_a_model(name: str, model: str, via: str) -> None:
    r = res(name)
    assert (r.model, r.via) == (model, via)
    assert r.archetype in SHAPES[model]


def test_a_cultivar_rule_overrides_the_species() -> None:
    r = res("Quercus robur 'Fastigiata'")
    assert (r.form, r.archetype, r.via) == ("columnar", "columnar", "rule")
    assert r.models == ("aspen_medium",)
    r = res("Prunus serrulata 'Pendula'")  # a weeping cherry
    assert (r.form, r.models) == ("weeping", ("weeping",))
    assert res(genus="Prunus", species="serrulata", cultivar="Kanzan").form == "small_round"
    assert res("Betula pendula").form == "broad_round"  # silver birch: upright, not weeping


def test_genus_forms_give_an_archetype_and_candidate_models() -> None:
    r = res("Prunus serrulata")
    assert (r.form, r.archetype, r.via, r.leaf) == ("small_round", "round_broadleaf", "form", "D")
    assert "multistem" in r.models
    r = res("Phoenix roebelenii")  # not listed by the feather palm: its genus form is
    assert (r.form, r.models) == ("palm_feather", ("feather_palm",))
    r = res("Cupressus sempervirens")  # a species rule
    assert (r.form, r.archetype, r.via) == ("columnar", "columnar", "rule")
    r = res("Avicennia marina")
    assert (r.archetype, r.models) == ("mangrove", ())


def test_unknown_and_unmapped_names() -> None:
    assert res("Notagenus whatever") == taxa.NONE
    assert res(None) == taxa.NONE
    r = res("Bambusa vulgaris")  # a form with no archetype yet: keep the shape rules
    assert (r.form, r.archetype, r.models) == ("bamboo_clump", None, ())


def test_tables_are_consistent() -> None:
    names = set(SHAPES)
    for form, f in TABLE.forms.items():
        assert f["archetype"] is None or f["archetype"] in KINDS, form
        for m in f["models"]:
            assert m in names, (form, m)
            assert f["archetype"] in SHAPES[m], (form, m)
    for g, e in TABLE.genera.items():
        assert e["form"] in TABLE.forms, g
        assert e["leaf"] in {"E", "D", "-"}, g
    for s, e in TABLE.species.items():
        assert e["form"] in TABLE.forms, s
    for s in INDEX:  # every name a model lists is readable and unique (model_index)
        assert taxa.parse(s) is not None
    # Every model is reachable from some taxon or form
    reach = set(INDEX.values()) | {m for f in TABLE.forms.values() for m in f["models"]}
    assert reach == names


def test_a_name_listed_by_two_models_is_an_error() -> None:
    with pytest.raises(ValueError, match="listed by"):
        taxa.model_index(
            [
                {"name": "a", "species": ["Quercus robur"]},
                {"name": "b", "species": ["Quercus robur"]},
            ]
        )
