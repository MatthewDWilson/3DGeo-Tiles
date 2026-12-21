# SPDX-License-Identifier: AGPL-3.0-or-later
"""Taxon resolver (ADR 0091, step 1): synthetic names, the shipped tables."""

from __future__ import annotations

import pytest

from three_dgeo_tiles.vegetation import taxa
from three_dgeo_tiles.vegetation.archetypes import KINDS
from three_dgeo_tiles.vegetation.stage import MODEL_HEIGHTS, TREE_MODELS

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
    # Every model is reachable from some taxon or form, or is a state of a tree (dying,
    # dead, cut; ADR 0096), chosen by its state rather than a taxon
    reach = set(INDEX.values()) | {m for f in TABLE.forms.values() for m in f["models"]}
    states = {m["name"] for m in TREE_MODELS if m.get("state")}
    assert reach | states == names and not reach & states


def test_a_name_listed_by_two_models_is_an_error() -> None:
    with pytest.raises(ValueError, match="listed by"):
        taxa.model_index(
            [
                {"name": "a", "species": ["Quercus robur"]},
                {"name": "b", "species": ["Quercus robur"]},
            ]
        )


# -- style species weights (ADR 0091, step 2) --------------------------------------------


def candidates(weights: dict[str, float]) -> tuple[taxa.Weighted, ...]:
    return taxa.weighted(weights, TABLE, INDEX, SHAPES)


def test_draw_stays_within_the_archetype_and_follows_the_weights() -> None:
    import numpy as np

    cs = candidates({"Metrosideros": 3, "Quercus robur": 1, "Washingtonia": 5})
    rng = np.random.default_rng(1)
    got = [taxa.draw(rng, "round_broadleaf", 10.0, cs) for _ in range(4000)]
    names = [g[0] for g in got if g]
    assert set(names) == {"Metrosideros", "Quercus robur"}  # the palm is another archetype
    assert 0.70 < names.count("Metrosideros") / len(names) < 0.80  # 3 : 1
    assert ("Metrosideros", ("pohutukawa",)) in got
    assert taxa.draw(rng, "palm", 10.0, cs) == ("Washingtonia", ("fan_palm",))
    assert taxa.draw(rng, "conifer", 10.0, cs) is None  # no candidate: shape choice


def test_draw_leaves_out_taxa_whose_models_do_not_fit_the_height() -> None:
    import numpy as np

    cs = candidates({"Pittosporum": 1, "Quercus robur": 1e-9})  # multistem: up to 8 m
    rng = np.random.default_rng(2)
    assert taxa.draw(rng, "round_broadleaf", 5.0, cs, MODEL_HEIGHTS)[0] == "Pittosporum"  # type: ignore[index]
    assert {taxa.draw(rng, "round_broadleaf", 20.0, cs, MODEL_HEIGHTS)[0] for _ in range(20)} == {  # type: ignore[index]
        "Quercus robur"
    }


def test_a_weight_that_does_not_resolve_is_an_error() -> None:
    with pytest.raises(ValueError, match="does not resolve"):
        candidates({"Notagenus": 1})
    with pytest.raises(ValueError, match="does not resolve"):
        candidates({"Bambusa": 1})  # a form with no archetype


def test_shipped_style_weights_resolve() -> None:
    import json
    from pathlib import Path

    styles = Path(__file__).resolve().parents[4] / "styles"
    for p in sorted(styles.glob("*.json")):
        if p.name == "schema.json":
            continue
        w = json.loads(p.read_text())["tree"].get("species_weights")
        if w:
            assert candidates(w), p.name
