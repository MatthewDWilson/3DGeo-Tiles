# SPDX-License-Identifier: AGPL-3.0-or-later
"""Taxon resolver (ADR 0091, step 1): synthetic names, the shipped tables."""

from __future__ import annotations

import dataclasses

import numpy as np
import pytest

from three_dgeo_tiles.vegetation import taxa
from three_dgeo_tiles.vegetation.archetypes import KINDS
from three_dgeo_tiles.vegetation.stage import MODEL_HEIGHTS, TREE_MODELS

TABLE = taxa.load_table()
INDEX = taxa.model_index(TREE_MODELS)
SHAPES = {m["name"]: tuple(m["shapes"]) for m in TREE_MODELS}
BY_NAME = {m["name"]: m for m in TREE_MODELS}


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
        ("Crataegus crus-galli", taxa.Taxon("Crataegus", "crus-galli")),  # hyphenated
        ("Arctostaphylos uva-ursi L.", taxa.Taxon("Arctostaphylos", "uva-ursi")),
        ("Acer -x", taxa.Taxon("Acer")),  # not an epithet
        ("Acer a--b", taxa.Taxon("Acer")),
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
        ("Quercus robur", "quercus_medium", "species"),  # library 1.14.0
        ("Pinus radiata", "pine_mature", "species"),
        ("Pinus canariensis", "pine_medium", "genus"),
        ("Metrosideros excelsa", "pohutukawa_dome", "species"),  # 1.16.0
        ("Washingtonia robusta", "fan_palm", "genus"),
        ("Cyathea medullaris", "tree_fern", "genus"),
        ("Archontophoenix cunninghamiana", "crownshaft_palm", "genus"),
        ("Salix babylonica", "salix_babylonica", "species"),  # library 1.14.0
        ("Samanea saman", "raintree", "species"),
        ("Parkinsonia florida", "palo_verde", "genus"),
        ("Carnegiea gigantea", "saguaro", "species"),
    ],
)
def test_names_that_pick_a_model(name: str, model: str, via: str) -> None:
    r = res(name)
    assert (r.model, r.via) == (model, via)
    assert r.archetype in SHAPES[model]


def test_contorted_cultivars_are_not_weeping() -> None:
    # library 1.14.0: corkscrew willow and contorted hazel are upright; 'Tortuosa' no
    # longer matches the weeping rule, so they keep their species' model
    assert res("Salix matsudana 'Tortuosa'").models == ("salix_medium",)
    assert res("Corylus avellana 'Contorta'").form != "weeping"


def test_a_cultivar_rule_overrides_the_species() -> None:
    r = res("Quercus robur 'Fastigiata'")
    assert (r.form, r.archetype, r.via) == ("columnar", "columnar", "rule")
    assert r.models == ("aspen_medium", "populus_nigra")
    r = res("Populus nigra 'Italica'")  # #138: the Lombardy poplar reaches its model
    assert (r.form, r.via) == ("columnar", "rule") and "populus_nigra" in r.models
    r = res("Prunus serrulata 'Pendula'")  # a weeping cherry
    assert (r.form, r.models) == ("weeping", ("weeping", "salix_babylonica"))
    # a cultivar with no rule keeps its species' model (library 1.14.0: prunus_serrulata)
    assert res(genus="Prunus", species="serrulata", cultivar="Kanzan").model == "prunus_serrulata"
    # silver birch: upright, not weeping (library 1.7.0: its own model)
    assert res("Betula pendula").model == "betula_medium"


def test_genus_forms_give_an_archetype_and_candidate_models() -> None:
    r = res("Halesia carolina")  # no model of its own: its genus form's models
    assert (r.form, r.archetype, r.via, r.leaf) == ("small_round", "round_broadleaf", "form", "D")
    assert "multistem" in r.models
    r = res("Phoenix roebelenii")  # not listed by the feather palm: its genus form is
    assert (r.form, r.models) == ("palm_feather", ("feather_palm",))
    r = res("Cupressus sempervirens")  # library 1.10.0: its own model, a column
    assert (r.model, r.archetype, r.via) == ("cupressus_sempervirens", "columnar", "species")
    r = res("Avicennia marina")  # grey mangrove: no stilt roots, so not the Rhizophora model
    assert (r.archetype, r.models) == ("mangrove", ())
    r = res("Rhizophora mangle")  # library 1.15.0: the stilt-rooted mangrove, by genus
    assert (r.model, r.archetype) == ("mangrove", "mangrove")


def test_unknown_and_unmapped_names() -> None:
    assert res("Notagenus whatever") == taxa.NONE
    assert res(None) == taxa.NONE
    r = res("Bambusa vulgaris")  # library 1.15.0: the bamboo model, listed by genus
    assert (r.model, r.archetype) == ("bamboo", "round_broadleaf")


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
    groups = taxa.size_groups(TREE_MODELS)  # a size listing no species: via its partners
    reach |= {m for r in list(reach) for m in groups.get(r, ())}
    # a variant (``variant_of``, the grass tufts with heads all year) through its base
    reach |= {m["name"] for m in TREE_MODELS if m.get("variant_of") in reach}
    states = {m["name"] for m in TREE_MODELS if m.get("state")}
    # a small plant is never reached that way: only taxa.json ``plants`` names one, for a
    # name the model itself lists (ADR 0132 amendment)
    plants = {m["name"] for m in TREE_MODELS if taxa.model_kind(m) != "tree"}
    assert reach | states | plants == names and not reach & states and not reach & plants
    assert taxa.check_plants(TABLE, TREE_MODELS) == []
    for m in TREE_MODELS:  # a variant names a model, never another variant
        v = m.get("variant_of")
        assert v is None or (v in names and not BY_NAME[v].get("variant_of")), m["name"]
    assert {m.get("size") for m in TREE_MODELS} <= {None, "tall"}


def test_a_name_listed_by_two_models_is_an_error() -> None:
    with pytest.raises(ValueError, match="listed by"):
        taxa.model_index(
            [
                {"name": "a", "species": ["Quercus robur"]},
                {"name": "b", "species": ["Quercus robur"]},
            ]
        )


def test_a_small_plant_is_never_a_tree_candidate() -> None:
    """``kind``: a shrub, grass or ground cover model is outside every route a tree takes
    to its model (species, genus, genus model, size group)."""
    models = [
        {"name": "t", "shapes": ["round_broadleaf"], "species": ["Ulmus minor"], "group": "u"},
        {
            "name": "s",
            "kind": "shrub",
            "shapes": ["desert_shrub"],
            "species": ["Ulmus", "Ulmus minor", "Ulmus pumila"],
        },
    ]
    shapes = {str(m["name"]): tuple(m["shapes"]) for m in models}
    index = taxa.model_index(models)
    assert index == {"Ulmus minor": "t"}
    assert taxa.model_index(models, "shrub") == {
        "Ulmus": "s", "Ulmus minor": "s", "Ulmus pumila": "s"
    }  # fmt: skip
    for epithet in (None, "minor", "pumila"):
        r = taxa.resolve(
            taxa.Taxon("Ulmus", epithet), TABLE, index, shapes, taxa.size_groups(models)
        )
        assert "s" not in r.models and r.model != "s", epithet


def test_only_an_explicit_mapping_draws_a_tree_record_as_a_small_plant() -> None:
    """ADR 0132: a flax or toetoe in a tree inventory is drawn as its tuft, because
    taxa.json ``plants`` says so; its genus relatives are not swept along."""
    for name, model in (
        ("Phormium", "harakeke"),
        ("Phormium tenax", "harakeke"),
        ("Cortaderia selloana", "pampas"),
        ("Cortaderia fulvida", "toetoe"),
    ):
        r = res(name)
        assert (r.model, r.models, r.archetype) == (model, (model,), "desert_shrub"), name
    assert res("Cortaderia jubata") == taxa.NONE  # no mapping, no genus fallback


def test_a_plants_entry_comes_before_the_genus_form() -> None:
    """The order in ``resolve``: a tree model that lists the name, then ``plants``, then
    the genus's form. The rest of a genus with only a species entry keeps its form."""
    models = [
        {"name": "t", "shapes": ["round_broadleaf"], "species": ["Ulmus minor"]},
        {"name": "s", "kind": "shrub", "shapes": ["desert_shrub"], "species": ["Tilia"]},
    ]
    shapes = {str(m["name"]): tuple(m["shapes"]) for m in models}
    index = taxa.model_index(models)

    def got(name: str, plants: dict[str, str]) -> tuple[str | None, str]:
        table = dataclasses.replace(TABLE, plants=plants)
        r = taxa.resolve(taxa.parse(name), table, index, shapes)
        return r.model, r.via

    assert "Tilia" in TABLE.genera and "Ulmus" in TABLE.genera
    assert got("Tilia", {}) == (None, "form")
    assert got("Tilia", {"Tilia": "s"}) == ("s", "genus")
    assert got("Tilia zzunknown", {"Tilia": "s"}) == ("s", "genus")
    assert got("Tilia zzunknown", {"Tilia zzother": "s"}) == (None, "form")
    assert got("Ulmus minor", {"Ulmus minor": "s"}) == ("t", "species")


@pytest.mark.parametrize(
    ("key", "model", "want"),
    [
        ("Phormium", "harakeke", ""),
        ("Phormium", "harakeka", "no model 'harakeka'"),  # a typo, or a renamed model
        ("Phormium", "oak_medium", "is a tree model"),
        ("Phormium", "toetoe", "does not list it"),
        ("phormium", "harakeke", "not an accepted"),
        ("Phormium tenax 'Purpureum'", "harakeke", "not an accepted"),
        ("Cerasus", "harakeke", "not an accepted"),  # a genus the fixes rename
        ("Sophora japonica", "harakeke", "not an accepted"),  # and a species
        ("Metrosideros polymorpha", "harakeke", "takes this name first"),
    ],
)
def test_the_library_check_reports_a_bad_plants_entry(key: str, model: str, want: str) -> None:
    problems = taxa.check_plants(dataclasses.replace(TABLE, plants={key: model}), TREE_MODELS)
    assert any(want in p for p in problems) if want else problems == []


def test_an_unknown_kind_is_an_error() -> None:
    with pytest.raises(ValueError, match="kind 'bush'"):
        taxa.model_index([{"name": "a", "kind": "bush", "species": ["Ulmus"]}])


def test_no_small_plant_is_drawn_by_shape() -> None:
    from three_dgeo_tiles.vegetation.stage import DETAIL_MODELS

    by_shape = {n for ns in DETAIL_MODELS.values() for n in ns}
    assert all(taxa.model_kind(BY_NAME[n]) == "tree" for n in by_shape)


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
    assert ("Metrosideros", ("pohutukawa_dome",)) in got
    assert taxa.draw(rng, "palm", 10.0, cs) == ("Washingtonia", ("fan_palm",))
    assert taxa.draw(rng, "conifer", 10.0, cs) is None  # no candidate: shape choice


def test_draw_leaves_out_taxa_whose_models_do_not_fit_the_height() -> None:
    import numpy as np

    cs = candidates({"Prunus cerasifera": 1, "Quercus robur": 1e-9})  # up to 10 m
    rng = np.random.default_rng(2)
    assert taxa.draw(rng, "round_broadleaf", 5.0, cs, MODEL_HEIGHTS)[0] == "Prunus cerasifera"  # type: ignore[index]
    assert {taxa.draw(rng, "round_broadleaf", 20.0, cs, MODEL_HEIGHTS)[0] for _ in range(20)} == {  # type: ignore[index]
        "Quercus robur"
    }


def test_a_weight_that_does_not_resolve_is_an_error() -> None:
    with pytest.raises(ValueError, match="does not resolve"):
        candidates({"Notagenus": 1})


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


def test_a_named_model_brings_its_size_group() -> None:
    """A genus with several sizes (``group`` in models.json): every size is a candidate,
    and the tree's height chooses among them (``instancing.choose_model``)."""
    import numpy as np

    from three_dgeo_tiles.vegetation import instancing as inst

    models = [
        {"name": "plat_m", "shapes": ["round_broadleaf"], "species": ["Platanus"], "group": "p"},
        {
            "name": "plat_s",
            "shapes": ["round_broadleaf"],
            "species": ["Platanus orientalis"],
            "group": "p",
        },
        {"name": "other", "shapes": ["round_broadleaf"], "species": ["Ulmus"]},
    ]
    groups = taxa.size_groups(models)
    assert groups == {"plat_m": ("plat_m", "plat_s"), "plat_s": ("plat_m", "plat_s")}
    index = taxa.model_index(models)
    shapes = {m["name"]: tuple(m["shapes"]) for m in models}
    r = taxa.resolve(taxa.Taxon("Platanus"), TABLE, index, shapes, groups)
    assert (r.model, r.models, r.via) == ("plat_m", ("plat_m", "plat_s"), "genus")
    # without groups, or for a model with none: as before
    assert taxa.resolve(taxa.Taxon("Platanus"), TABLE, index, shapes).models == ("plat_m",)
    assert taxa.resolve(taxa.Taxon("Ulmus"), TABLE, index, shapes, groups).models == ("other",)

    class _M:
        def __init__(self, r: float) -> None:
            self.model = type("m", (), {"crown_radius_m": r})()

    lib = {"plat_m": _M(4.0), "plat_s": _M(4.0)}
    heights = {"plat_m": [9.0, 30.0], "plat_s": [2.0, 9.0]}
    rng = np.random.default_rng(0)
    pick = [inst.choose_model(r.models, lib, h, h * 0.4, rng, heights) for h in (6.0, 15.0)]
    assert pick == ["plat_s", "plat_m"]


def test_a_size_without_species_is_drawn_through_its_group() -> None:
    """A grouped model may list no species: it is a candidate for its partners' names."""
    models = [
        {"name": "pp", "shapes": ["conifer"], "species": ["Pinus pinea"], "group": "pp"},
        {"name": "pp_small", "shapes": ["conifer"], "group": "pp"},
    ]
    index = taxa.model_index(models)
    assert index == {"Pinus pinea": "pp"}
    shapes = {m["name"]: tuple(m["shapes"]) for m in models}
    r = taxa.resolve(taxa.Taxon("Pinus", "pinea"), TABLE, index, shapes, taxa.size_groups(models))
    assert r.models == ("pp", "pp_small")


def test_shipped_groups_are_consistent() -> None:
    """Every model in a shipped size group has a height range, and a group's models
    share their archetypes, so a size choice never changes a tree's shape class."""
    for name, members in taxa.size_groups(TREE_MODELS).items():
        assert name in MODEL_HEIGHTS, name
        assert len({SHAPES[m][0] for m in members}) == 1, members


def test_species_synonyms_move_a_name_before_any_lookup() -> None:
    """taxa.json species_fixes: the Japanese pagoda tree is no longer a Sophora, so it
    must not take a kōwhai model listed under the bare genus."""
    models = [{"name": "kowhai", "shapes": ["round_broadleaf"], "species": ["Sophora"]}]
    index = taxa.model_index(models)
    shapes = {"kowhai": ("round_broadleaf",)}
    r = taxa.resolve(taxa.parse("Sophora japonica"), TABLE, index, shapes)
    assert r.model is None and r.form == TABLE.genera["Styphnolobium"]["form"]
    assert taxa.resolve(taxa.parse("Sophora microphylla"), TABLE, index, shapes).model == ("kowhai")
    for old, new in TABLE.species_fixes.items():  # every target genus is in the table
        assert len(old.split()) == len(new.split()) == 2 and new.split()[0] in TABLE.genera


def test_columnar_conifers_and_stone_pine_use_their_models() -> None:
    """#126 follow-up: cypresses and incense cedars draw the Italian cypress model, the
    stone pine form its own models; broadleaf fastigiate cultivars keep 'columnar'."""
    from three_dgeo_tiles.vegetation import stage, taxa

    table = taxa.load_table()
    assert table.forms["columnar_conifer"]["models"] == ["cupressus_sempervirens"]
    assert table.forms["umbrella_pine"]["models"] == ["pinus_pinea", "pinus_pinea_small"]
    for g in ("Calocedrus", "Libocedrus"):
        assert table.genera[g]["form"] == "columnar_conifer"
    shapes = {m["name"]: tuple(m["shapes"]) for m in stage.TREE_MODELS}
    for form in ("columnar_conifer", "umbrella_pine"):
        f = table.forms[form]
        assert all(f["archetype"] in shapes[m] for m in f["models"])


def test_yew_crowns_are_darker() -> None:
    from three_dgeo_tiles.vegetation import stage

    assert stage.CROWN_GAIN["taxus_medium"] == stage.CROWN_GAIN["taxus_small"] == 0.7
    assert stage.scaled_hex("#64a050", 0.7) == "#467038"
    assert stage.scaled_hex("#ffffff", 1.2) == "#ffffff"
    assert stage._draws_species({"species_weights": {"Taxus": 1}})
    assert stage._draws_species({"context_rules": [{"tree": {"species_weights": {"A": 1}}}]})
    assert not stage._draws_species({"crown_palette": []})


def test_model_crown_palettes_are_valid_and_fingerprinted(monkeypatch: pytest.MonkeyPatch) -> None:
    """m12 batch 8 (blue spruce): a model's own crown palette replaces the style's."""
    import re

    from three_dgeo_tiles.vegetation import stage

    names = {m["name"] for m in stage.TREE_MODELS}
    for name, palette in stage.CROWN_PALETTE.items():
        assert name in names and palette
        for c in palette:
            assert set(c) == {"colour", "weight"}
            assert re.fullmatch(r"#[0-9A-Fa-f]{6}", c["colour"]) and c["weight"] > 0
    before = stage._crown_colours_sha()
    monkeypatch.setitem(stage.CROWN_PALETTE, "x", [{"colour": "#7A97A3", "weight": 1}])
    assert stage._crown_colours_sha() != before
    # the same number of draws as a style palette, so other trees keep their colours
    rng_a, rng_b = np.random.default_rng(7), np.random.default_rng(7)
    stage.pick_colour(rng_a, [{"colour": "#7A97A3", "weight": 1}])
    stage.pick_colour(
        rng_b, [{"colour": "#000000", "weight": 1}, {"colour": "#ffffff", "weight": 2}]
    )
    assert rng_a.random() == rng_b.random()


@pytest.mark.parametrize(
    "name",
    [
        "Populus nigra 'Italica'",
        "Populus nigra var. italica",
        "Populus nigra Italica",
        "Populus nigra italica",
        "Populus nigra cv. Italica",
    ],
)
def test_lombardy_poplar_spellings_reach_the_column(name: str) -> None:
    """Review on #140: unquoted forms after the epithet reach the cultivar rules."""
    r = res(name)
    assert (r.form, r.via) == ("columnar", "rule") and "populus_nigra" in r.models


def test_authors_and_plain_names_are_unchanged() -> None:
    from three_dgeo_tiles.vegetation.taxa import parse

    assert parse("Populus nigra L.") == parse("Populus nigra")
    assert res("Quercus robur L.").via == res("Quercus robur").via
    assert parse("Quercus robur Linnaeus").epithet == "robur"


@pytest.mark.parametrize(
    ("name", "model"),
    [
        ("Ceiba pentandra", "ceiba_emergent"),
        ("Ceiba speciosa", "silk_floss"),  # silk floss tree: its own form (library 1.24.0)
        ("Adansonia za", "baobab_grandidieri"),
        ("Adansonia digitata", "baobab_digitata"),
        ("Swietenia macrophylla", "swietenia_macrophylla"),
        ("Swietenia mahagoni", None),  # small spherical crown: not the emergent
        ("Hevea braziliensis", "hevea_brasiliensis"),  # species fix
        ("Dinizia excelsa", "dinizia_emergent"),
        ("Parkia pendula", "umbrella_emergent"),
        ("Socratea exorrhiza", "socratea_palm"),
    ],
)
def test_iconic_species_resolve(name: str, model: str | None) -> None:
    """Library 1.16.0 (hub #47): the owner's iconic species, and their close relatives."""
    assert res(name).model == model


@pytest.mark.parametrize(
    ("name", "models"),
    [
        ("Fraxinus", ("ash_medium",)),  # hub #41: a bare genus takes its modelled species
        ("Fraxinus americana", ("ash_medium",)),  # an unmodelled species of the genus
        ("Metrosideros", ("pohutukawa_dome",)),  # the form's own list wins: not the ohia
        ("Euterpe edulis", ("acai_palm", "euterpe_palm")),
        ("Leptospermum laevigatum", ("manuka",)),  # the other tea trees: mānuka stands in
    ],
)
def test_a_genus_takes_its_modelled_species(name: str, models: tuple[str, ...]) -> None:
    r = res(name)
    assert (r.via, r.models) == ("genus_model", models)
    assert all(r.archetype in SHAPES[m] for m in models)


def test_the_genus_model_step_keeps_to_the_genus_form_archetype() -> None:
    # taxa 1.23.0: Agathis is a tall emergent (round_broadleaf), so the kauri stands in
    r = res("Agathis robusta")
    assert (r.via, r.form) == ("genus_model", "tall_emergent")
    assert "kauri_mature" in r.models
    # a synthetic index: an unmodelled species never reaches another archetype's model
    index = {"Fraxinus excelsior": "fan_palm"}
    r = taxa.resolve(taxa.parse("Fraxinus ornus"), TABLE, index, SHAPES)
    assert r.via == "form" and "fan_palm" not in r.models


def test_genus_models_lists_only_species_entries() -> None:
    got = taxa.genus_models({"Quercus robur": "a", "Quercus rubra": "b", "Acer": "c"})
    assert got == {"Quercus": ("a", "b")}
