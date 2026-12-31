"""Species mixes by land and region (ADR 0151 §3)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from three_dgeo_tiles.vegetation import instancing as inst
from three_dgeo_tiles.vegetation import mixes
from three_dgeo_tiles.vegetation import stage as vs


def test_shipped_mixes_load_and_every_tree_name_resolves() -> None:
    """Every file loads; every tree name resolves to an archetype in the taxa table;
    each row has a candidate for the common shapes, or says why not."""
    rows = mixes.all_rows()
    assert rows
    for name, rs in rows.items():
        for r in rs:
            ws = vs._weighted(r.trees)  # raises if a name does not resolve
            shapes = {w.resolution.archetype for w in ws}
            for shape in mixes.COMMON_SHAPES:
                assert shape in shapes or shape in r.shapes_missing, (name, r.land, r.realm, shape)
            assert r.evidence


def test_low_plants_are_base_models_of_the_library() -> None:
    """Every low plant is a grass or shrub of the library, never a variant, and the
    shares of a row add to one."""
    doc = json.loads(inst.MODELS_PATH.read_text(encoding="utf-8"))["models"]
    base = {
        m["name"]
        for m in doc
        if m.get("kind") in ("grass", "shrub") and "variant_of" not in m and "low_of" not in m
    }
    listed = 0
    for name, rs in mixes.all_rows().items():
        for r in rs:
            assert set(r.low) <= base, (name, r.land, r.realm)
            assert not r.low or sum(r.low.values()) == pytest.approx(1.0), (name, r.land)
            listed += bool(r.low)
    assert listed


def test_wetlands_have_wetland_plants() -> None:
    """Every wetland row but the mangroves' plants raupo's genus, which grows on every
    continent; bare rows have low plants and no trees. Mountain grassland (biome 10) and
    tundra (biome 11) are exempt: their wet ground is sedge, rush and cottongrass, which
    raupo doesn't stand for, and tundra's are shorter than any wetland plant we have."""
    exempt = {"biome-14.yml", "biome-10.yml", "biome-11.yml"}
    exempt |= {"ecoregion-180.yml", "ecoregion-194.yml"}  # no raupo recorded, or too high
    for name, rs in mixes.all_rows().items():
        for r in rs:
            if "wetland" in r.land and name not in exempt:
                assert "raupo" in r.low, (name, r.land, r.realm)
            if "bare" in r.land:
                assert r.low and not r.trees, (name, r.realm)


def test_forest_has_forest_floor_plants_of_its_climate() -> None:
    """Temperate forest keeps its ferns; tropical plants stay in tropical forest and the
    northern ones out of it; New Zealand's own list is unchanged."""
    ferns = {"crown_fern", "bracken"}
    tropical = {"prayer_plant", "wild_coffee", "understorey_palm", "vegetable_fern"}
    northern = {"bilberry", "bramble", "cottongrass", "sword_fern", "woodland_sedge"}
    for name, rs in mixes.all_rows().items():
        for r in rs:
            low = set(r.low)
            if name not in ("biome-01.yml", "biome-02.yml"):
                assert not low & tropical, (name, r.land, r.realm)
            else:
                assert not low & northern, (name, r.land, r.realm)
            if r.land == ["forest"]:
                if name in ("biome-04.yml", "biome-05.yml"):
                    assert low & ferns, (name, r.realm, r.leaf_type)
                    if r.realm == "Australasia":
                        assert low == ferns, name
                elif name in ("biome-01.yml", "biome-06.yml"):
                    assert low, (name, r.realm)


def _file(tmp: Path, name: str, text: str) -> Path:
    p = tmp / name
    p.write_text(text, encoding="utf-8")
    return p


HEAD = 'author: t\ndate: "2026-12-30"\nstatus: reviewed\n'


def _table(tmp_path: Path) -> mixes.MixTable:
    eco = _file(
        tmp_path, "ecoregion-190.yml",
        "scope: ecoregion\nid: 190\nname: E\n" + HEAD
        + "rows:\n  - land: forest\n    trees: {Fagus: 1}\n    evidence: e\n",
    )  # fmt: skip
    country = _file(
        tmp_path, "country-NZ.yml",
        "scope: country\nid: NZ\nname: C\n" + HEAD
        + "rows:\n  - land: [forest, scrub]\n    trees: {Kunzea: 1}\n    evidence: e\n"
        + "  - land: forest\n    origin: planted\n    trees: {Pinus: 1}\n    evidence: e\n",
    )  # fmt: skip
    biome = _file(
        tmp_path, "biome-04.yml",
        "scope: biome\nid: '04'\nname: B\n" + HEAD
        + "rows:\n  - land: [forest, wetland]\n    trees: {Quercus: 1}\n    evidence: e\n"
        + "  - land: forest\n    realm: Palearctic\n    trees: {Fagus: 1}\n    evidence: e\n"
        + "  - land: forest\n    realm: Palearctic\n    leaf_type: needleleaf\n"
        + "    trees: {Picea: 1}\n    evidence: e\n",
    )  # fmt: skip
    mangrove = _file(
        tmp_path, "biome-14.yml",
        "scope: biome\nid: '14'\nname: M\n" + HEAD
        + "rows:\n  - land: mangrove\n    trees: {Avicennia: 1}\n    evidence: e\n",
    )  # fmt: skip
    return mixes.MixTable([mixes.load_file(p) for p in (eco, country, biome, mangrove)])


def test_lookup_order_ecoregion_country_biome(tmp_path: Path) -> None:
    t = _table(tmp_path)
    kw = {"origin": "unknown", "leaf_type": "unknown", "biome": 4}
    pick = t.pick(land="forest", eco_id=190, country="NZ", **kw)
    assert pick is not None and pick.scope == "ecoregion" and pick.trees == {"Fagus": 1}
    pick = t.pick(land="scrub", eco_id=190, country="NZ", **kw)
    assert pick is not None and pick.id == "country:NZ/scrub/native"
    pick = t.pick(land="wetland", eco_id=190, country="NZ", **kw)
    assert pick is not None and pick.id == "biome:04/wetland/native"
    assert t.pick(land="grassland", eco_id=190, country="NZ", **kw) is None


def test_origin_leaf_type_and_realm(tmp_path: Path) -> None:
    """Unknown origin takes the native row, a planted cell its planted row; the most
    specific biome row wins (realm, then leaf type)."""
    t = _table(tmp_path)
    planted = t.pick(
        land="forest", origin="planted", leaf_type=None, eco_id=None, country="NZ", biome=4
    )
    assert planted is not None and planted.trees == {"Pinus": 1}
    base = {"land": "forest", "origin": "unknown", "eco_id": None, "biome": 4}
    any_realm = t.pick(leaf_type=None, realm="Nearctic", **base)  # type: ignore[arg-type]
    assert any_realm is not None and any_realm.trees == {"Quercus": 1}
    pal = t.pick(leaf_type="broadleaf", realm="Palearctic", **base)  # type: ignore[arg-type]
    assert pal is not None and pal.trees == {"Fagus": 1}
    needle = t.pick(leaf_type="needleleaf", realm="Palearctic", **base)  # type: ignore[arg-type]
    assert needle is not None and needle.id == "biome:04/forest/native/needleleaf/Palearctic"


def test_mangrove_cells_fall_to_the_mangrove_biome(tmp_path: Path) -> None:
    t = _table(tmp_path)
    pick = t.pick(
        land="mangrove", origin="unknown", leaf_type=None, eco_id=190, country="NZ", biome=4
    )
    assert pick is not None and pick.id == "biome:14/mangrove/native"
    # ADR 0151 §9: this fallback is the cell's land, not the ecoregions
    assert not pick.by_ecoregions


def test_a_pick_says_whether_leaf_type_or_ecoregions_chose_it(tmp_path: Path) -> None:
    """ADR 0151 §9: for the tree's licence_refs."""
    t = _table(tmp_path)
    kw = {"origin": "unknown", "leaf_type": None, "country": "NZ"}
    eco = t.pick(land="forest", eco_id=190, biome=4, **kw)  # type: ignore[arg-type]
    assert eco is not None and eco.by_ecoregions and not eco.by_leaf_type
    country = t.pick(land="scrub", eco_id=None, biome=4, **kw)  # type: ignore[arg-type]
    assert country is not None and not country.by_ecoregions
    biome = t.pick(land="wetland", eco_id=None, biome=4, **kw)  # type: ignore[arg-type]
    assert biome is not None and biome.by_ecoregions
    base = {"land": "forest", "origin": "unknown", "eco_id": None, "biome": 4}
    needle = t.pick(leaf_type="needleleaf", realm="Palearctic", **base)  # type: ignore[arg-type]
    assert needle is not None and needle.by_leaf_type and needle.by_ecoregions


def test_a_tree_credits_the_sources_that_chose_its_mix() -> None:
    """ADR 0151 §9: the land's source always, the origin's where known, the leaf type's
    where the row asked for one, the ecoregions where they chose."""
    import numpy as np

    from three_dgeo_tiles.landcover.reader import Site

    site = Site(country="NZ", map_path=None, sources=["a", "b"], ecoregion_source="eco")
    props = {"land": np.array([1, 1]), "origin": np.array([0, 2]), "leaf_type": np.array([1, 1])}
    srcs = {"land": ["b", "b"], "origin": ["", "a"], "leaf_type": ["a", "a"]}

    def mix(**kw: bool) -> mixes.Mix:
        return mixes.Mix(id="m", scope="biome", trees={}, low={}, evidence="", status="", **kw)

    assert vs._mix_refs(site, mix(), props, srcs, 0) == {"b"}  # type: ignore[arg-type]
    assert vs._mix_refs(site, mix(), props, srcs, 1) == {"a", "b"}  # type: ignore[arg-type]
    both = mix(by_leaf_type=True, by_ecoregions=True)
    assert vs._mix_refs(site, both, props, srcs, 0) == {"a", "b", "eco"}  # type: ignore[arg-type]
    no_eco = Site(country="NZ", map_path=None, sources=["a", "b"])
    assert vs._mix_refs(no_eco, both, props, srcs, 0) == {"a", "b"}  # type: ignore[arg-type]


def test_bad_files_are_refused(tmp_path: Path) -> None:
    with pytest.raises(mixes.MixError, match="name it"):
        mixes.load_file(_file(tmp_path, "nz.yml", "scope: country\n"))
    with pytest.raises(mixes.MixError, match="scope and id"):
        mixes.load_file(
            _file(
                tmp_path,
                "country-AU.yml",
                "scope: country\nid: NZ\nname: C\n" + HEAD + "rows: []\n",
            )
        )
    with pytest.raises(mixes.MixError, match="unknown land"):
        mixes.load_file(
            _file(
                tmp_path,
                "country-NZ.yml",
                "scope: country\nid: NZ\nname: C\n"
                + HEAD
                + "rows:\n  - land: jungle\n    trees: {Fagus: 1}\n    evidence: e\n",
            )
        )


def test_species_from_land_is_off_by_default_and_fingerprints_nothing() -> None:
    """With the switch off the vegetation stage wants no side table and adds nothing
    to its fingerprint (ADR 0151: byte-identical products)."""
    from types import SimpleNamespace

    off = SimpleNamespace(config={"vegetation": {}})
    on = SimpleNamespace(config={"vegetation": {"species_from_land": True}})
    stage = vs.VegetationStage()
    assert stage.side_tables_wanted(off) is False  # type: ignore[arg-type]
    assert stage.side_tables_wanted(on) is True  # type: ignore[arg-type]
    assert stage.optional_upstream_outputs == {"landcover": "site"}


def test_land_qa_says_skipped_when_on_without_a_land_map(tmp_path: Path) -> None:
    from three_dgeo_tiles.landcover.reader import Site
    from three_dgeo_tiles.vegetation import stage as vs

    assert vs.land_qa(False, None, {}, {}, {}) == {}
    assert vs.land_qa(True, None, {}, {}, {}) == {"species_from_land": {"skipped": vs.NO_LAND_MAP}}
    no_map = Site(country="NZ", map_path=None, ecoregions=[])
    qa = vs.land_qa(True, no_map, {"generic": 3}, {}, {})["species_from_land"]
    assert qa["skipped"] == vs.NO_LAND_MAP and qa["trees"] == {"generic": 3}
    with_map = Site(country="NZ", map_path=tmp_path / "landcover_map.tif", ecoregions=[])
    qa = vs.land_qa(True, with_map, {"global_land_cover": 1, "generic": 1}, {"m": 1}, {})
    assert "skipped" not in qa["species_from_land"]
    assert qa["species_from_land"]["species_source"] == {"generic": 0.5, "global_land_cover": 0.5}


def test_new_zealands_west_has_its_own_forests() -> None:
    """The Southern Alps (RESOLVE 194) and Westland (180) don't take the lists written for
    other places: no eucalypts or New Guinea trees, and little beech in Westland."""
    table = mixes.load(drafts=True)
    for eco, biome in ((194, 10), (180, 4)):
        for land in ("forest", "scrub", "grassland", "wetland"):
            m = table.pick(
                land=land, origin="unknown", leaf_type=None, eco_id=eco, biome=biome,
                realm="Australasia", country="NZ",
            )  # fmt: skip
            assert m is not None and m.scope == "ecoregion", (eco, land)
            assert not {"Eucalyptus", "Papuacedrus", "Beilschmiedia"} & set(m.trees), (eco, land)
            assert sum(m.trees.values()) == pytest.approx(1.0), (eco, land)
            if eco == 180:
                assert m.trees.get("Nothofagus", 0) <= 0.05
