"""Each plant's natural range as a filter on the mixes (ADR 0151 amendment, 1 January 2027)."""

from __future__ import annotations

from collections.abc import Iterator
from pathlib import Path

import pytest
import shapely

from three_dgeo_tiles.vegetation import ranges as rg_mod
from three_dgeo_tiles.vegetation import stage as vs

HOME = rg_mod.SiteAreas(near=("AAA", "BBB"), home=("AAA",))


def _rg(native: str = "", introduced: str = "", climate: str | None = "temperate") -> rg_mod.Range:
    return rg_mod.Range(frozenset(native.split()), frozenset(introduced.split()), climate)


@pytest.fixture
def fake(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    """A small checklist and catalogue: the filter's own data, not the library's."""
    species = {
        "Nativus localis": _rg("AAA"),
        "Nativus borderi": _rg("BBB"),
        "Exoticus plantatus": _rg("ZZZ", "AAA"),
        "Exoticus farus": _rg("ZZZ"),
        "Relativus farus": _rg("ZZZ"),
        "Addus fitting": _rg("AAA"),
        "Addus nearonly": _rg("BBB"),
        "Addus noclimate": _rg("AAA", climate=None),
        "Addus tropical": _rg("AAA", climate="wet tropical"),
        "Grassus pasturus": _rg("ZZZ", "AAA"),
        "Weedus gardenus": _rg("ZZZ", "AAA"),
    }
    genera = {
        "Nativus": _rg("AAA BBB", climate=None),
        "Exoticus": _rg("ZZZ", "AAA", climate=None),
        "Relativus": _rg("AAA ZZZ", climate=None),
    }
    cands = {
        "trees": (
            rg_mod.Candidate("Addus fitting", "Addus fitting", frozenset({"forest"})),
            rg_mod.Candidate("Addus nearonly", "Addus nearonly", frozenset({"forest"})),
            rg_mod.Candidate("Addus noclimate", "Addus noclimate", frozenset({"forest"})),
            rg_mod.Candidate("Addus tropical", "Addus tropical", frozenset({"forest"})),
        ),
        "low": (
            rg_mod.Candidate("pasture_grass", "Grassus pasturus", frozenset({"grassland"}), True),
            rg_mod.Candidate("garden_weed", "Weedus gardenus", frozenset({"grassland"}), False),
        ),
    }
    monkeypatch.setattr(rg_mod, "load", lambda: rg_mod.Ranges(species, genera))
    monkeypatch.setattr(rg_mod, "candidates", lambda kind: cands[kind])
    monkeypatch.setattr(
        rg_mod,
        "_scientific",
        lambda: {"pasture_grass": "Grassus pasturus", "low_native": "Nativus localis"},
    )
    rg_mod._filter.cache_clear()
    yield
    rg_mod._filter.cache_clear()


def _f(entries: dict[str, float], **kw: object) -> rg_mod.Filtered:
    args: dict[str, object] = {"kind": "trees", "land": "forest", "origin": "unknown", "biome": 4}
    args.update(kw)
    return rg_mod.filter_entries(entries, areas=HOME, **args)  # type: ignore[arg-type]


def test_native_and_introduced_are_kept_unless_the_cell_is_known_native(fake: None) -> None:
    f = _f({"Nativus localis": 1.0, "Nativus borderi": 1.0, "Exoticus plantatus": 1.0})
    assert f.routes["Nativus localis"] == "in_range"
    assert f.routes["Nativus borderi"] == "in_range"  # within the margin is enough
    assert f.routes["Exoticus plantatus"] == "introduced"  # pines at Kaiapoi
    strict = _f({"Nativus localis": 1.0, "Exoticus plantatus": 1.0}, origin="native")
    assert "Exoticus plantatus" in strict.dropped


def test_a_species_whose_genus_is_native_stands_in_and_others_are_dropped(fake: None) -> None:
    f = _f({"Nativus localis": 1.0, "Relativus farus": 1.0, "Exoticus farus": 1.0})
    assert f.routes["Relativus farus"] == "stand_in"  # raupō for Europe's bulrush
    assert f.dropped == ("Exoticus farus",)


def test_models_are_added_only_where_range_climate_and_habitat_fit(fake: None) -> None:
    f = _f({"Nativus localis": 2.0, "Exoticus farus": 2.0})
    added = {n for n, r in f.routes.items() if r == "added"}
    # native at home; not one native only beyond the border, nor without a climate,
    # nor one whose climate doesn't suit a temperate broadleaf forest (biome 4)
    assert added == {"Addus fitting"}
    assert f.no_climate == ("Addus noclimate",)
    assert f.weights["Addus fitting"] == pytest.approx(0.25 * 4.0)  # a quarter of the row
    assert _f({"Nativus localis": 1.0}, land="grassland").routes == {"Nativus localis": "in_range"}
    assert "Addus tropical" in _f({"Nativus localis": 1.0}, biome=1).weights


def test_introduced_grasses_are_added_on_open_land_only(fake: None) -> None:
    low = {"low_native": 1.0}
    f = _f(low, kind="low", land="grassland")
    assert f.routes.get("pasture_grass") == "added"
    assert "garden_weed" not in f.weights  # introduced, but not a grass
    assert "pasture_grass" not in _f(low, kind="low", land="grassland", origin="native").weights
    assert "pasture_grass" not in _f(low, kind="low", land="forest").weights


def test_a_row_with_nothing_left_is_used_unfiltered(fake: None) -> None:
    f = _f({"Exoticus farus": 1.0}, land="wetland")
    assert f.row_route == "unfiltered"
    assert f.weights == {"Exoticus farus": 1.0}
    assert f.dropped == ()


def test_names_the_checklist_lacks_are_kept_unjudged(fake: None) -> None:
    f = _f({"Platanus × hispanica": 1.0, "Unknownia": 1.0})
    assert f.routes == {
        "Platanus × hispanica": "no_range",
        "Unknownia": "no_range",
        "Addus fitting": "added",
    }


def _box(lon: float, lat: float, d: float = 0.02) -> shapely.Polygon:
    return shapely.box(lon - d, lat - d, lon + d, lat + d)


def test_site_areas_from_the_library_outlines() -> None:
    kaiapoi = rg_mod.site_areas(_box(172.66, -43.38))
    assert kaiapoi.near == ("NZS",) and kaiapoi.home == ("NZS",)
    wellington = rg_mod.site_areas(_box(174.78, -41.29))
    assert wellington.home == ("NZN",)
    assert "NZS" in wellington.near  # across Cook Strait, within 50 km
    basel = rg_mod.site_areas(_box(7.59, 47.56))
    assert {"FRA", "GER", "SWI"} <= set(basel.near)


def test_the_library_data_load_and_every_tree_candidate_resolves() -> None:
    r = rg_mod.load()
    assert r.of("Fagus sylvatica") is not None and r.of("Fagus") is not None
    assert r.of("Platanus × hispanica") is None
    trees = rg_mod.candidates("trees")
    assert trees and all(vs._recorded_of(c.name) is not None for c in trees)
    assert rg_mod.candidates("low")
    assert set(rg_mod.digests()) == {"ranges.json", "areas.geojson", "gaps.geojson"}
    assert rg_mod.asset_credit()["licence"] == "CC-BY-4.0"


def test_qa_reports_routes_areas_and_the_introduced_share() -> None:
    qa = vs.ranges_qa(HOME, {"in_range": 3, "introduced": 1}, {"Exoticus farus": 2}, {"Addus"})
    assert qa is not None
    assert qa["areas"] == {"near": ["AAA", "BBB"], "home": ["AAA"]}
    assert qa["trees"]["in_range"] == 3 and qa["trees"]["added"] == 0
    assert qa["introduced_share"] == 0.25
    assert qa["dropped"] == {"Exoticus farus": 2} and qa["no_climate"] == ["Addus"]
    assert vs.ranges_qa(None, {}, {}, set()) is None


def test_a_genus_model_is_added_by_any_of_its_climates() -> None:
    """``<Genus> spp.`` models: a genus has a list of climates (ADR 0151 amendment)."""
    g = rg_mod.Range(frozenset({"AAA"}), frozenset(), None, ("wet tropical", "temperate"))
    assert g.suits(4) is True and g.suits(13) is False
    assert rg_mod.Range(frozenset(), frozenset(), None).suits(4) is None


def test_a_generic_town_tree_prefers_models_of_the_region(
    fake: None, monkeypatch: pytest.MonkeyPatch
) -> None:
    """ADR 0151 amendment: a tree with no species takes the archetype's models that grow
    in the region (or whose genus does), then those whose climate suits, then any."""
    monkeypatch.setattr(
        rg_mod,
        "_scientific",
        lambda: {
            "local": "Nativus localis",
            "planted": "Exoticus plantatus",
            "tropical": "Addus tropical",
            "far": "Exoticus farus",
        },
    )
    far = rg_mod.SiteAreas(near=("QQQ",), home=("QQQ",))
    assert rg_mod.town_rank("local", HOME, 4) == 2
    assert rg_mod.town_rank("planted", HOME, 4) == 2  # introduced: planted trees count
    assert rg_mod.town_rank("tropical", far, 4) == 0  # no such climate here
    assert rg_mod.town_rank("multistem", far, 4) == 1  # nothing known
    names = ["local", "tropical", "far", "multistem"]
    # "far" by its genus, which is introduced here (the checklist misses many planted trees)
    assert rg_mod.prefer_for_town(names, HOME, 4) == ["local", "tropical", "far"]
    assert rg_mod.prefer_for_town(["tropical", "multistem"], far, 4) == ["multistem"]
    tree = {"kind": "round", "town": (HOME, 4)}
    assert vs.candidate_models(tree, {"round": names}, set(names)) == ["local", "tropical", "far"]
    named = {**tree, "models": ("multistem",)}  # a drawn species is never overruled
    assert vs.candidate_models(named, {"round": names}, set(names)) == ["multistem"]


def test_jacaranda_is_not_a_generic_choice_at_kaiapoi() -> None:
    kaiapoi = rg_mod.site_areas(_box(172.66, -43.38))
    names = ["oak_medium", "ash_medium", "jacaranda", "cabbage_tree", "multistem"]
    got = rg_mod.prefer_for_town(names, kaiapoi, 4)
    assert "jacaranda" not in got and "cabbage_tree" in got


def test_a_genus_missing_in_a_gap_is_dropped_and_never_added(fake: None) -> None:
    """ranges.GAPS_PATH: inside a gap the genus's entries are dropped, its models are not
    added, and a row left with nothing keeps its other entries."""
    f = _f({"Nativus localis": 1.0, "Relativus farus": 1.0}, absent=frozenset({"Nativus"}))
    assert "Nativus localis" in f.dropped and "Nativus localis" not in f.weights
    g = _f({"Nativus localis": 1.0}, absent=frozenset({"Addus"}))
    assert not any(n.startswith("Addus") for n in g.weights)
    h = _f({"Nativus localis": 1.0, "Exoticus farus": 1.0}, land="wetland", origin="native",
           absent=frozenset({"Nativus"}))  # fmt: skip
    assert h.row_route == "unfiltered" and h.weights == {"Exoticus farus": 1.0}


def test_gaps_file_and_points(tmp_path: Path) -> None:
    import json

    p = tmp_path / "gaps.geojson"
    p.write_text(json.dumps({"type": "FeatureCollection", "features": [{
        "type": "Feature", "geometry": shapely.geometry.mapping(_box(170.0, -43.0, 0.5)),
        "properties": {"id": "westland-beech", "genera": ["Nothofagus", "Fuscospora"],
                       "source": "test"},
    }]}))  # fmt: skip
    assert rg_mod.gaps(_box(100.0, 0.0), p) == ()
    gs = rg_mod.gaps(_box(170.2, -43.0), p)
    assert [g.id for g in gs] == ["westland-beech"]
    at = rg_mod.gaps_at(gs, [170.1, 171.0], [-43.0, -43.0])
    assert at == [frozenset({"Nothofagus", "Fuscospora"}), frozenset()]
    assert rg_mod.gaps(_box(170.2, -43.0), tmp_path / "none.geojson") == ()


def test_westland_loses_its_beech_only_inside_the_gap() -> None:
    """The shipped gap: Franz Josef and Hokitika are in it, Haast and Arthur's Pass aren't.
    The rest of the forest row stays."""
    from three_dgeo_tiles.vegetation import mixes

    table = mixes.load()
    places = {
        "Franz Josef": (170.18, -43.39, 194, 10, False),
        "Hokitika": (170.97, -42.72, 180, 4, False),
        "Haast": (169.04, -43.88, 180, 4, True),
        "Arthur's Pass": (171.56, -42.94, 194, 10, True),
    }
    for name, (lon, lat, eco, biome, beech) in places.items():
        box = _box(lon, lat, 0.05)
        absent = rg_mod.gaps_at(rg_mod.gaps(box), [lon], [lat])
        row = table.pick(land="forest", origin="unknown", leaf_type=None, eco_id=eco,
                         biome=biome, realm="Australasia", country="NZ")  # fmt: skip
        assert row is not None and "Nothofagus" in row.trees
        f = rg_mod.filter_entries(row.trees, kind="trees", land="forest", origin="unknown",
                                  biome=biome, areas=rg_mod.site_areas(box),
                                  absent=absent[0] if absent else frozenset())  # fmt: skip
        assert any(n.startswith("Nothofagus") for n in f.weights) is beech, name
        assert {"Metrosideros", "Weinmannia", "Podocarpus"} <= set(f.weights), name


def test_low_candidates_leave_out_variants_and_tall_grasses() -> None:
    """A low plant's variants share its species and are not added on their own; only
    short grasses count as pasture, so pampas is never added to a paddock."""
    low = {c.name: c for c in rg_mod.candidates("low")}
    assert "tussock_red" in low and "tussock_red_flowering" not in low
    assert "toetoe" in low and "toetoe_flowering" not in low
    sci = [c.scientific_name for c in low.values()]
    assert len(sci) == len(set(sci))
    assert low["paspalum"].grass and low["kikuyu"].grass
    assert not low["pampas"].grass
    assert all(c.grass is False for c in low.values() if "flowering" in c.name)
