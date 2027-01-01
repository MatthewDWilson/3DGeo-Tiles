"""Low plants from the land map (ADR 0151, section 5): the rules, not the mixes."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace
from typing import Any

import numpy as np
import pytest
import shapely

from three_dgeo_tiles.groundcover import land, place
from three_dgeo_tiles.groundcover import stage as gc_stage
from three_dgeo_tiles.groundcover.stage import GroundcoverStage
from three_dgeo_tiles.landcover import mapping as lcm
from three_dgeo_tiles.landcover.stage import BANDS
from three_dgeo_tiles.vegetation import instancing as inst

SIZES = {"grass_rough": "", "tussock_silver": "", "toetoe": "tall"}


def write_map(
    path: Path, land_names: list[list[str]], cell: float = 10.0, origin: str = "native"
) -> None:
    """A land map like the landcover stage's: one band per property, codes as uint8.
    Every cell has the one ``origin``."""
    import rasterio
    from rasterio.transform import from_origin

    codes = np.array(
        [[lcm.PROPERTIES["land"].index(n) for n in row] for row in land_names], dtype=np.uint8
    )
    h, w = codes.shape
    with rasterio.open(
        path, "w", driver="GTiff", dtype="uint8", count=len(BANDS), width=w, height=h,
        crs="EPSG:2193", transform=from_origin(0.0, h * cell, cell, cell),
    ) as dst:  # fmt: skip
        for i, prop in enumerate(BANDS, start=1):
            other = lcm.PROPERTIES["origin"].index(origin) if prop == "origin" else 0
            dst.write(codes if prop == "land" else np.full_like(codes, other), i)
            dst.set_band_description(i, prop)


def ctx(config: dict[str, Any], doc: dict[str, Any]) -> Any:
    return SimpleNamespace(config=config, style=SimpleNamespace(doc=doc))


def test_the_route_needs_the_switch_and_a_style_that_names_no_plants() -> None:
    on = {"vegetation": {"species_from_land": True}}
    named = {"tufts": {"by_land": {"grass": [{"model": "grass_rough", "spacing_m": 1.0}]}}}
    assert not land.active({}, None)
    assert not land.active({"vegetation": {}}, {"tufts": {}})
    assert land.active(on, None)
    assert land.active(on, {"tufts": {"max_per_tile": 100}})  # budgets only: still the map
    assert not land.active(on, named)  # the style's plants win


def test_weights_are_shares_scaled_to_the_land_classes_cover() -> None:
    es, unknown = land.entries({"tussock_silver": 1.0, "grass_rough": 3.0}, SIZES, 0.6)
    assert unknown == []
    assert [e["model"] for e in es] == ["grass_rough", "tussock_silver"]  # name order
    assert [e["weight"] for e in es] == [0.45, 0.15]
    assert sum(e["weight"] for e in es) == pytest.approx(0.6)
    assert {e["clump"] for e in es} == {"drift"}


def test_a_tall_model_stands_in_groups_and_an_unknown_one_is_named() -> None:
    es, unknown = land.entries({"toetoe": 1.0, "manuka": 1.0}, SIZES, 0.6)
    assert unknown == ["manuka"]
    # the unknown model's share is not planted by another: the known one keeps the cover
    assert es == [{"model": "toetoe", "weight": 0.6, "spacing_m": 2.5, "clump": "group"}]


def test_only_planted_land_gets_entries() -> None:
    lows = {
        "built": {"grass_rough": 1.0},
        "cropland": {"grass_rough": 1.0},
        "forest": {"grass_rough": 1.0},
        "grassland": {"grass_rough": 1.0},
        "scrub": {"manuka": 1.0},
        place.WATER_EDGE: {"toetoe": 1.0},
    }
    out, unknown = land.by_land(lows, SIZES)
    assert sorted(out) == ["forest", "grassland", place.WATER_EDGE]
    assert out["forest"][0]["weight"] == land.COVER["forest"] < out["grassland"][0]["weight"]
    assert unknown == {"scrub": ["manuka"]}


def test_zones_come_from_the_maps_cells(tmp_path: Path) -> None:
    path = tmp_path / "landcover_map.tif"
    write_map(
        path,
        [
            ["grassland", "grassland", "built"],
            ["scrub", "grassland", "water"],
            ["scrub", "cropland", "unknown"],
        ],
    )
    got = land.read_zones(path, {"grassland", "scrub", "wetland"})
    assert sorted(got) == ["grassland", "scrub"]  # no wetland cell: left out
    assert got["grassland"].area == pytest.approx(300.0, abs=1.0)
    assert got["scrub"].area == pytest.approx(200.0, abs=1.0)
    assert got["grassland"].contains(shapely.Point(15.0, 15.0))  # row 1, column 1
    assert got["scrub"].contains(shapely.Point(5.0, 5.0))  # the bottom row is the south


def test_zones_keep_to_the_aoi_and_clear_of_what_is_blocked(tmp_path: Path) -> None:
    path = tmp_path / "landcover_map.tif"
    write_map(path, [["grassland"] * 4] * 4)
    aoi = shapely.box(0, 0, 30, 40)
    water = shapely.box(0, 0, 40, 4)
    blocked = shapely.box(10, 10, 20, 20)
    got = land.zones(path, {"grassland", place.WATER_EDGE}, aoi, water, blocked, 3.0)
    edge = got[place.WATER_EDGE]
    assert edge.area == pytest.approx(30 * 7, abs=1.0)
    assert got["grassland"].area == pytest.approx(30 * 40 - 30 * 7 - 100, abs=2.0)
    assert not got["grassland"].intersects(blocked.buffer(-0.1))
    assert not got["grassland"].intersects(edge.buffer(-0.1))


def test_a_map_without_a_land_band_is_refused(tmp_path: Path) -> None:
    import rasterio
    from rasterio.transform import from_origin

    path = tmp_path / "other.tif"
    with rasterio.open(
        path, "w", driver="GTiff", dtype="uint8", count=1, width=2, height=2,
        crs="EPSG:2193", transform=from_origin(0, 20, 10, 10),
    ) as dst:  # fmt: skip
        dst.write(np.zeros((2, 2), dtype=np.uint8), 1)
    with pytest.raises(ValueError, match="not a land map"):
        land.read_zones(path, {"grassland"})


def test_the_low_lists_carry_their_mixes_ids() -> None:
    mixes = {
        "grassland": SimpleNamespace(id="eco:190/grassland/unknown", low={"grass_rough": 1.0}),
        "scrub": SimpleNamespace(id="biome:4/scrub/unknown", low={}),  # no low plants
    }
    lows, ids = land.site_lows(mixes.get, ("forest", "grassland", "scrub"))
    assert lows == {"grassland": {"grass_rough": 1.0}}
    assert ids == {"grassland": "eco:190/grassland/unknown"}


def test_the_mix_is_asked_for_by_ecoregion_country_biome_and_realm(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    asked: list[dict[str, Any]] = []

    class Table:
        def pick(self, **kw: Any) -> Any:
            asked.append(kw)
            return SimpleNamespace(id="m", low={})

    site = SimpleNamespace(
        country="NZ",
        ecoregion_at=lambda x, y: (np.array([190]), np.array([8])),
        realm_of=lambda eco: "Australasia" if eco == 190 else None,
    )
    monkeypatch.setattr(land, "mixes", SimpleNamespace(load=Table))
    lookup = land.mix_lookup(site, 1.0, 2.0)
    lookup("grassland")
    lookup(place.WATER_EDGE)
    assert asked[0] == {
        "land": "grassland", "origin": "unknown", "leaf_type": "unknown", "eco_id": 190,
        "country": "NZ", "biome": 8, "realm": "Australasia",
    }  # fmt: skip
    assert asked[1]["land"] == "wetland"  # the water edge takes the wetland mix
    # off the ecoregions: no ecoregion, biome or realm, so the country's or no mix
    site.ecoregion_at = lambda x, y: (np.array([0]), np.array([0]))
    land.mix_lookup(site, 1.0, 2.0)("scrub")
    assert (asked[2]["eco_id"], asked[2]["biome"], asked[2]["realm"]) == (None, None, None)


def test_the_stage_is_as_it_was_with_the_switch_off(monkeypatch: pytest.MonkeyPatch) -> None:
    stage = GroundcoverStage()
    monkeypatch.setattr(gc_stage, "style_of", lambda c: c.style)
    off = ctx({}, {})
    assert not gc_stage.enabled(off)
    assert stage.extra_fingerprint(off) is None
    assert not stage.side_tables_wanted(off)  # the land map's digest stays out
    # a style that names its plants: the map is not read, and no land entry is added
    named = {"groundcover": {"tufts": {"by_land": {"grass": []}}}}
    for config in ({}, {"vegetation": {"species_from_land": True}}):
        assert not gc_stage.from_land(ctx(config, named))
    assert not stage.side_tables_wanted(ctx({"vegetation": {"species_from_land": True}}, named))


def test_the_switch_turns_the_stage_on_and_reads_the_map(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    stage = GroundcoverStage()
    monkeypatch.setattr(gc_stage, "style_of", lambda c: c.style)
    on = ctx({"vegetation": {"species_from_land": True}}, {})
    assert gc_stage.enabled(on) and gc_stage.from_land(on)
    assert stage.side_tables_wanted(on)
    assert stage.optional_upstream_outputs == {"landcover": "site"}


def test_the_maps_digest_joins_the_fingerprint_only_on_the_land_route(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    """With the switch off, or a style that names its plants, a land map that exists
    upstream adds nothing to the stage's fingerprint inputs."""
    from three_dgeo_tiles.pipeline import runner

    monkeypatch.setattr(gc_stage, "style_of", lambda c: c.style)
    write_map(tmp_path / "landcover_map.tif", [["grassland"]])
    upstream = {
        "landcover": SimpleNamespace(
            dir=tmp_path, outputs={"site": {"file": "landcover_map.tif"}}, fp="x"
        )
    }
    stage = GroundcoverStage()
    on = {"vegetation": {"species_from_land": True}}
    named = {"groundcover": {"tufts": {"by_land": {"grass": []}}}}
    side = runner._side_tables
    assert side(stage, ctx({}, {}), upstream) == {}  # type: ignore[arg-type]
    assert side(stage, ctx({}, named), upstream) == {}  # type: ignore[arg-type]
    assert side(stage, ctx(on, named), upstream) == {}  # type: ignore[arg-type]
    got = side(stage, ctx(on, {}), upstream)  # type: ignore[arg-type]
    assert list(got["side_tables"]) == ["landcover.site"]
    # and without a site record (the landcover stage found no source) nothing is added either
    none = {"landcover": SimpleNamespace(dir=tmp_path, outputs={}, fp="x")}
    assert side(stage, ctx(on, {}), none) == {}  # type: ignore[arg-type]


def test_bare_land_is_planted_only_near_the_sea(tmp_path: Path) -> None:
    """The mixes' bare plants are dune plants; a riverbed or a quarry gets none."""
    path = tmp_path / "landcover_map.tif"
    write_map(path, [["bare"] * 200], cell=10.0)  # a strip 2 km long, 10 m wide
    aoi = shapely.box(0, 0, 2000, 10)
    none = shapely.Polygon()
    assert "bare" not in land.zones(path, {"bare"}, aoi, none, none, 3.0)
    assert "bare" not in land.zones(path, {"bare"}, aoi, none, none, 3.0, sea=none)
    sea = shapely.box(-100, -50, 0, 50)  # west of the strip
    got = land.zones(path, {"bare"}, aoi, none, none, 3.0, sea=sea)["bare"]
    assert got.bounds[2] == pytest.approx(land.SEA_REACH_M, abs=1.0)
    assert got.area == pytest.approx(land.SEA_REACH_M * 10, rel=0.01)


def test_the_sea_is_salt_water_or_classed_as_sea() -> None:
    assert land.is_sea({"class": "ocean", "subtype": "ocean", "is_salt": None})
    assert land.is_sea({"class": "water", "subtype": "sea"})
    assert land.is_sea({"class": "lagoon", "subtype": "lake", "is_salt": True})
    assert not land.is_sea({"class": "river", "subtype": "river", "is_salt": False})
    assert not land.is_sea({"class": "basin", "subtype": "reservoir"})


def test_a_grass_only_style_keeps_its_fingerprint_inputs(monkeypatch: pytest.MonkeyPatch) -> None:
    """With the switch off and a style of grasses, the stage's fingerprint inputs are
    the keys and the generator value they have always been: no cached layer is rebuilt."""
    import hashlib

    from three_dgeo_tiles.groundcover import models
    from three_dgeo_tiles.vegetation import grass_models

    own = hashlib.sha256(Path(grass_models.__file__).read_bytes()).hexdigest()
    assert models.generator_digest() == own
    assert models.other_generators_digest(["grass_rough", "tussock_red"]) is None
    monkeypatch.setattr(gc_stage, "style_of", lambda c: c.style)
    monkeypatch.setattr(GroundcoverStage, "_textures_dir", staticmethod(lambda c: None))
    monkeypatch.setattr(GroundcoverStage, "_seasonal", staticmethod(lambda c: False))
    stage = GroundcoverStage()

    def keys(config: dict[str, Any], doc: dict[str, Any]) -> dict[str, Any]:
        c = ctx(config, doc)
        c.style.section = lambda name: {}
        return stage.extra_fingerprint(c) or {}

    def style(model: str) -> dict[str, Any]:
        entry = {"model": model, "spacing_m": 1.0}
        return {"groundcover": {"tufts": {"by_land": {"grass": [entry]}}}}

    old = ["generator", "library", "library_version", "placement", "seasonal", "textures"]
    on = {"vegetation": {"species_from_land": True}}
    for config in ({}, on):  # the style names its plants, so the switch changes nothing
        got = keys(config, style("grass_rough"))
        assert sorted(got) == old and got["generator"] == own
    if "wetland_models" in inst.FORM_MODULES:
        wet = keys({}, style("raupo"))  # a style that names a wetland plant
        assert sorted(wet) == sorted([*old, "generators_more"]) and wet["generator"] == own
        land_route = keys(on, {})
        assert sorted(land_route) == sorted([*old, "generators_more", "land", "mixes", "ranges"])
        # a style's own modules only; the land route can use every tuft module
        assert wet["generators_more"] == models.other_generators_digest(["raupo"])
        assert land_route["generators_more"] == models.other_generators_digest(None)
    forms = models.tuft_forms()
    assert set(forms) == set(models.tuft_entries())
    assert all(f.height_m > 0 for f in forms.values())


def test_purei_stands_wider_than_a_drift_of_grass() -> None:
    es, _ = land.entries({"purei": 1.0, "raupo": 1.0}, {"purei": "", "raupo": ""}, 0.7)
    by = {e["model"]: (e["clump"], e["spacing_m"]) for e in es}
    assert by == {"purei": ("drift", 1.5), "raupo": ("drift", 0.8)}


def test_mapped_lawns_and_fields_are_not_planted(tmp_path: Path) -> None:
    """The map can call a park's lawn grassland; the water edge inside it still grows."""
    path = tmp_path / "landcover_map.tif"
    write_map(path, [["grassland"] * 4] * 4)
    aoi = shapely.box(0, 0, 40, 40)
    park = shapely.box(0, 0, 20, 40)
    water = shapely.box(0, 0, 40, 2)
    none = shapely.Polygon()
    got = land.zones(path, {"grassland", place.WATER_EDGE}, aoi, water, none, 3.0, kept_short=park)
    assert got["grassland"].area == pytest.approx(20 * 35, abs=1.0)
    assert not got["grassland"].intersects(park.buffer(-0.1))
    assert got[place.WATER_EDGE].area == pytest.approx(40 * 5, abs=1.0)
    assert {"park", "grass", "pitch", "residential", "farmland"} <= land.KEPT_SHORT
    assert not {"grassland", "scrub", "wetland", "meadow", "heath"} & land.KEPT_SHORT


def test_grassland_is_planted_only_where_the_map_calls_it_native(tmp_path: Path) -> None:
    """Grassland of unknown origin is mostly paddock: it stays plain. Other classes do
    not need an origin."""
    rows = [["grassland", "scrub"], ["grassland", "wetland"]]
    for origin, want in (
        ("unknown", ["scrub", "wetland"]),
        ("planted", ["scrub", "wetland"]),
        ("native", ["grassland", "scrub", "wetland"]),
    ):
        path = tmp_path / f"{origin}.tif"
        write_map(path, rows, origin=origin)
        assert sorted(land.read_zones(path, {"grassland", "scrub", "wetland"})) == want


def test_shallow_water_plants_go_to_the_margin_and_the_rest_to_the_edge() -> None:
    sizes = {"raupo": "", "kuawa": "", "wiwi": "", "purei": "", "toetoe": "tall"}
    low = {"raupo": 3.0, "kuawa": 1.0, "wiwi": 2.0, "purei": 1.0, "toetoe": 1.0}
    out, unknown = land.by_land({place.WATER_EDGE: low}, sizes)
    assert unknown == {}
    assert [e["model"] for e in out[land.WATER_MARGIN]] == ["kuawa", "raupo"]
    assert [e["model"] for e in out[place.WATER_EDGE]] == ["purei", "toetoe", "wiwi"]
    for key in (land.WATER_MARGIN, place.WATER_EDGE):  # each zone is fully planted
        assert sum(e["weight"] for e in out[key]) == pytest.approx(1.0)
    assert out[land.WATER_MARGIN][1]["weight"] == pytest.approx(0.75)


def test_the_margin_is_beside_wide_water_only_and_drains_have_no_edge(tmp_path: Path) -> None:
    path = tmp_path / "landcover_map.tif"
    write_map(path, [["scrub"] * 10] * 10)  # 100 m square
    aoi = shapely.box(0, 0, 100, 100)
    river = shapely.box(0, 40, 100, 50)  # 10 m wide
    stream = shapely.box(0, 70, 100, 72)  # 2 m wide
    drain = shapely.box(0, 90, 100, 92)
    water = shapely.union_all([river, stream, drain])
    blocked = water  # no plant in the water itself
    wide = land.wide_part(shapely.union_all([river, stream]))
    assert wide.area == pytest.approx(river.area, rel=0.01)  # the stream is too narrow
    got = land.zones(
        path, {"scrub", place.WATER_EDGE, land.WATER_MARGIN}, aoi, water, blocked, 3.0,
        edge_water=shapely.union_all([river, stream]), wide_water=wide,
    )  # fmt: skip
    margin, edge = got[land.WATER_MARGIN], got[place.WATER_EDGE]
    assert margin.area == pytest.approx(2 * 100 * land.MARGIN_M, rel=0.02)  # the river's banks
    assert not margin.intersects(stream.buffer(1.5))
    assert edge.intersects(shapely.Point(50, 74))  # the stream has an edge
    assert not edge.intersects(margin.buffer(-0.01))  # the margin is not planted twice
    assert not edge.intersects(shapely.Point(50, 94))  # the drain has none
    assert got["scrub"].contains(shapely.Point(50, 94))  # so its bank is scrub
    assert not got["scrub"].intersects(edge.buffer(-0.01))


def test_pools_and_the_sea_have_no_planted_edge() -> None:
    """The edge plants are freshwater plants of natural banks: none beside a swimming
    pool, a fountain or a treatment pond, and none along salt water."""
    planted = land.has_planted_edge
    assert planted({"class": "river", "subtype": "river"})
    assert planted({"class": "pond", "subtype": "pond"})
    assert planted({"class": "lake", "subtype": "lake", "is_salt": False})
    for cls in ("swimming_pool", "reflecting_pool", "fountain", "wastewater", "drain", "ditch"):
        assert not planted({"class": cls, "subtype": "human_made"}), cls
    assert not planted({"class": "bay", "subtype": "ocean"})  # a salt bay
    assert not planted({"class": "lagoon", "subtype": "lake", "is_salt": True})


def test_ferns_are_tufts_with_their_own_spacing() -> None:
    """The forest floor's two ferns: a bracken patch stands wider apart than a tuft."""
    from three_dgeo_tiles.groundcover import models

    assert {"bracken", "crown_fern"} <= set(models.tuft_entries())
    assert models.tuft_forms()["bracken"].height_m > models.tuft_forms()["crown_fern"].height_m
    sizes = {"bracken": "", "crown_fern": ""}
    es, unknown = land.entries({"bracken": 0.6, "crown_fern": 0.4}, sizes, land.COVER["forest"])
    assert unknown == []
    by = {e["model"]: (e["clump"], e["spacing_m"]) for e in es}
    assert by == {"bracken": ("drift", 2.0), "crown_fern": ("group", 1.0)}


def test_an_understorey_stands_only_under_or_beside_a_crown(tmp_path: Path) -> None:
    """The land map's forest cells take in open ground; the surface model says where
    the trees are."""
    import rasterio
    from rasterio.transform import from_origin

    def grid(name: str, values: np.ndarray) -> Path:
        path = tmp_path / name
        with rasterio.open(
            path, "w", driver="GTiff", width=40, height=40, count=1, dtype="float32",
            crs="EPSG:2193", transform=from_origin(1000.0, 2040.0, 1.0, 1.0), nodata=-9999.0,
        ) as dst:  # fmt: skip
            dst.write(values.astype("float32"), 1)
        return path

    ground = np.full((40, 40), 5.0)
    surface = ground.copy()
    surface[10:20, 10:20] = 15.0  # a crown: x 1010 to 1020, y 2020 to 2030
    surface[30, 30] = 6.5  # a bush, lower than a tree
    dsm, dem = grid("dsm.tif", surface), grid("dem.tif", ground)
    x = np.array([1015.0, 1021.5, 1024.5, 1030.5, 990.0])
    y = np.array([2025.0, 2025.0, 2025.0, 2009.5, 2025.0])
    got = land.under_canopy(x, y, dsm, dem)
    # Under the crown; 1.5 m from its edge; 4.5 m from it; at the bush; off the grid
    # (nothing known there, so it stays).
    assert got.tolist() == [True, True, False, False, True]
    surface[25:30, 5:10] = -9999.0  # a hole in the surface model: nothing known
    holed = grid("dsm_hole.tif", surface)
    assert land.under_canopy(np.array([1007.5]), np.array([2012.5]), holed, dem).tolist() == [True]
    assert land.under_canopy(np.zeros(0), np.zeros(0), dsm, dem).tolist() == []


def test_every_forest_floor_plant_has_its_own_spacing() -> None:
    """The forest-floor plants differ tenfold in size, so none takes the default form;
    a wider plant stands further apart."""
    names = inst.FORM_MODULES["floor_models"]
    assert len(names) == 9 and set(names) <= set(land.FORM_OF)
    assert land.FORM_OF["bramble"][1] > land.FORM_OF["woodland_sedge"][1] > 0.5
    es, unknown = land.entries({"bramble": 1, "bilberry": 1}, dict.fromkeys(names, ""), 0.45)
    assert not unknown and sum(e["weight"] for e in es) == pytest.approx(0.45)
    assert land.COVER["forest"] == 0.45


def _eco_site(boxes: list[tuple[int, int, tuple[float, float, float, float]]]) -> Any:
    """A site whose ecoregions are boxes: (eco_id, biome, bounds)."""
    ecos = [(shapely.box(*b), {"eco_id": e, "biome": bm, "realm": "AA"}) for e, bm, b in boxes]

    def at(x: Any, y: Any) -> tuple[Any, Any]:
        eco, biome = np.zeros(len(x), dtype=np.int64), np.zeros(len(x), dtype=np.int64)
        for geom, props in ecos:
            hit = shapely.contains_xy(geom, x, y) & (eco == 0)
            eco[hit], biome[hit] = props["eco_id"], props["biome"]
        return eco, biome

    return SimpleNamespace(ecoregions=ecos, ecoregion_at=at)


def test_a_site_in_one_ecoregion_is_one_part_with_plain_keys() -> None:
    """One ecoregion, or a second with under 2% of the site: the part has no ground of
    its own, so the zone keys stay the land classes and nothing moves."""
    aoi = shapely.box(0, 0, 100, 100)
    for boxes in (
        [(7, 4, (-10, -10, 200, 200))],
        [(7, 4, (-10, -10, 99, 200)), (9, 8, (99, -10, 200, 200))],  # 1% of the site
    ):
        parts = land.site_parts(_eco_site(boxes), aoi)
        assert [(p.eco_id, p.biome, p.ground, p.suffix) for p in parts] == [(7, 4, None, "")]
    zones = {"forest": shapely.box(0, 0, 50, 50)}
    assert land.split_zones(zones, parts) == zones


def test_a_site_in_two_ecoregions_is_planted_part_by_part() -> None:
    """Each ecoregion with at least 2% of the site is a part, largest first; its zones
    are the land's ground inside it, keyed ``land@eco``; together they cover the site."""
    aoi = shapely.box(0, 0, 100, 100)
    site = _eco_site([(7, 4, (-10, -10, 30, 200)), (9, 8, (30, -10, 200, 200))])
    parts = land.site_parts(site, aoi)
    assert [(p.eco_id, p.biome, p.suffix) for p in parts] == [(9, 8, "@9"), (7, 4, "@7")]
    assert parts[0].ground.area == pytest.approx(7000) and parts[1].ground.area == pytest.approx(
        3000
    )
    zones = land.split_zones({"forest": shapely.box(20, 0, 40, 10)}, parts)
    assert sorted(zones) == ["forest@7", "forest@9"]
    assert zones["forest@7"].area == pytest.approx(100) and zones["forest@9"].area == pytest.approx(
        100
    )
    assert land.base_land("forest@7") == "forest" and land.base_land("water_edge") == "water_edge"


def test_grassland_of_unknown_origin_is_planted_in_a_grassland_biome(tmp_path: Path) -> None:
    """The owner's rule (31 December 2026): in biomes 7, 8 and 10 grassland of unknown
    origin is planted too, as a zone of its own that is thinner, yields at the site's
    limit and is named grassland; elsewhere it stays plain, part by part."""
    path = tmp_path / "unknown.tif"
    write_map(path, [["grassland", "scrub"]], origin="unknown")
    read = land.read_zones(path, {"grassland", "scrub", land.GRASS_UNKNOWN})
    assert sorted(read) == [land.GRASS_UNKNOWN, "scrub"]
    assert land.GRASS_UNKNOWN not in land.read_zones(path, {"grassland", "scrub"})
    steppe, wood = land.Part(1, 8), land.Part(2, 4)
    assert sorted(land.split_zones(read, [steppe])) == [land.GRASS_UNKNOWN, "scrub"]
    assert sorted(land.split_zones(read, [wood])) == ["scrub"]
    west, east = shapely.box(0, 0, 5, 10), shapely.box(5, 0, 20, 10)
    two = land.split_zones(read, [land.Part(1, 8, west), land.Part(2, 4, east)])
    assert sorted(two) == ["grassland_unknown@1", "scrub@2"]  # scrub lies in the east half
    assert land.base_land("grassland_unknown@1") == "grassland"
    assert land.zone_class("grassland_unknown@1") == land.GRASS_UNKNOWN
    assert land.yields("grassland_unknown@1") and not land.yields("grassland@1")
    lows = {"grassland": {"grass_rough": 1.0, "tussock_silver": 3.0}}
    es = land.pasture(lows, SIZES, 8)
    assert sum(e["weight"] for e in es) == pytest.approx(land.PASTURE_COVER)
    assert land.pasture(lows, SIZES, 4) == [] and land.pasture({}, SIZES, 8) == []


def test_the_low_list_is_filtered_by_range_as_unknown_origin(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """The shared range filter is asked for low plants of unknown origin, on the land
    class (the water edge as wetland), with the part's biome and the site's areas."""
    asked: list[dict[str, Any]] = []

    def filter_entries(entries: Any, **kw: Any) -> Any:
        asked.append({"entries": dict(entries), **kw})
        return SimpleNamespace(weights={"grass_rough": 1.0})

    monkeypatch.setattr(land.ranges, "filter_entries", filter_entries)
    out = land.ranged({"wiwi": 1.0}, place.WATER_EDGE, 8, "areas")
    land.ranged({"tussock_red": 1.0}, "grassland", None, "areas")
    assert out.weights == {"grass_rough": 1.0}
    assert asked[0] == {
        "entries": {"wiwi": 1.0}, "kind": "low", "land": "wetland", "origin": "unknown",
        "biome": 8, "areas": "areas",
    }  # fmt: skip
    assert asked[1]["land"] == "grassland" and asked[1]["biome"] is None
