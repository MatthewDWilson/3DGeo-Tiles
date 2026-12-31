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
    assert geo.choose(idx, "FR", "FR-GES", "FR-68") == ("fra-grand-est", "subdivision")
    assert geo.choose(idx, "FR", "FR-COR") == ("fra-country", "country")
    assert geo.choose(idx, "IT", "IT-52") == ("ita-tuscany-umbria", "subdivision")
    assert geo.choose(idx, "JP", "JP-47") == ("jpn-okinawa", "subdivision")
    assert geo.choose(idx, "MX", "MX-YUC") == ("mex-yucatan", "subdivision")
    assert geo.choose(idx, "TR", "TR-34") == ("tur-istanbul", "subdivision")
    assert geo.choose(idx, "TR", "TR-47") == ("tur-southeast", "subdivision")
    assert geo.choose(idx, "GB", "GB-ENG", "GB-LND", "E09000033")[0] == "gbr-london"


def test_buildings_take_the_piece_their_point_falls_in() -> None:
    from shapely.geometry import Point, box

    pieces = [
        (box(0, 0, 10, 10), {"iso3166_1": "CH", "iso3166_2": "CH-BS"}),
        (box(10, 0, 20, 10),
         {"iso3166_1": "FR", "iso3166_2": "FR-GES", "iso3166_2_local": "FR-68"}),
    ]  # fmt: skip
    pts = {"a": Point(5, 5), "b": Point(15, 5), "c": Point(50, 50)}
    got = geo.assign(pts, pieces, INDEX)
    assert got["a"] == {"iso3166_1": "CH", "iso3166_2": "CH-BS", "pack_by": "subdivision",
                        "pack": "che-mittelland"}  # fmt: skip
    assert got["b"]["pack"] == "fra-country" and got["b"]["iso3166_2_local"] == "FR-68"
    assert got["c"] == {"pack_by": "none"}


def test_an_auto_build_fingerprints_the_library_and_the_boundary_set() -> None:
    from types import SimpleNamespace

    from three_dgeo_tiles.buildings.stage import BuildingsStage

    def extra(**pack: str) -> Any:
        ctx = SimpleNamespace(style=_auto_style(**pack), config={"buildings": {}})
        return BuildingsStage().extra_fingerprint(ctx)  # type: ignore[arg-type]

    got = extra()
    assert got["building_pack"]["id"] == "auto" and got["building_pack"]["boundaries"] == "osm"
    assert len(got["building_pack"]["library"]) == 64 and "building_templates" in got
    assert extra(boundaries="naturalearth") != got
    # ADR 0143: any pack may be chosen, so the porch renderer's settings are carried
    assert _auto_style().pack_has_porch and got["porch"]["version"]
    # ADR 0137, 0139: likewise for parapets and balconies
    assert _auto_style().pack_has_parapet and got["parapet"]["version"]
    assert _auto_style().pack_has_balcony and got["balcony"]["version"]


def test_natural_earth_pieces_give_country_and_subdivision(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    import zipfile
    from types import SimpleNamespace

    import geopandas as gpd
    from pyproj import Transformer
    from shapely.geometry import box

    from three_dgeo_tiles import crs
    from three_dgeo_tiles.buildings import stage

    monkeypatch.setattr(crs, "horizontal_crs", lambda: "EPSG:2056")
    shp = tmp_path / "ne"
    shp.mkdir()
    gpd.GeoDataFrame(
        {"iso_a2": ["CH", "-1"], "iso_3166_2": ["CH-BS", "FR-68"]},
        geometry=[box(7.55, 47.5, 7.60, 47.6), box(7.50, 47.5, 7.55, 47.6)],
        crs=4326,
    ).to_file(shp / "ne_10m_admin_1_states_provinces.shp")
    zpath = tmp_path / "ne.zip"
    with zipfile.ZipFile(zpath, "w") as z:
        for f in shp.iterdir():
            z.write(f, f.name)
    x, y = Transformer.from_crs(4326, 2056, always_xy=True).transform(7.55, 47.55)
    aoi = box(x - 200, y - 200, x + 200, y + 200)
    entry = object()
    ctx = SimpleNamespace(
        entry_by_role=lambda role, required=True: entry,
        asset_file=lambda e, i=0: zpath,
        aoi=SimpleNamespace(nztm=aoi, halo_crs84=lambda m: box(7.53, 47.53, 7.57, 47.57)),
        halo_m=50.0,
    )
    got = stage.naturalearth_pieces(ctx)  # type: ignore[arg-type]
    codes = sorted((c["iso3166_1"], c["iso3166_2"]) for _, c in got)
    assert codes == [("CH", "CH-BS"), ("FR", "FR-68")]  # "-1" country from the subdivision
    assert all(p.within(aoi.buffer(50.001).envelope) for p, _ in got)


@pytest.mark.parametrize(
    ("name", "boundaries"), [("auto", "osm"), ("auto-naturalearth", "naturalearth")]
)
def test_style_auto_names_load_the_default_with_a_pack_per_building(
    name: str, boundaries: str
) -> None:
    from three_dgeo_tiles.jobs import style_path
    from three_dgeo_tiles.style import load_style

    s = load_style(Path(name))
    assert s.id == name and s.pack_auto and s.pack_boundaries == boundaries
    assert load_style(style_path(name)).sha256 == s.sha256  # the API takes the same names


def test_an_auto_style_adds_its_boundary_source_to_the_profile(tmp_path: Path) -> None:
    from three_dgeo_tiles.sources.config import repo_root, resolve_profile, style_sources

    prof = repo_root() / "config" / "sources" / "profiles"
    path = sorted(prof.glob("*.yml"))[0]
    base, _ = resolve_profile(path)
    assert style_sources("default") == [] and style_sources(None) == []
    for name, sid in (("auto", "osm.boundaries"), ("auto-naturalearth", "naturalearth.admin1_10m")):
        extra = style_sources(name)
        assert extra == [sid, "osm.way_tags"]  # the landmark looks' tags too
        p, d = resolve_profile(path, extra=extra)
        added = [s for s in extra if s not in base.sources]
        assert p.sources == [*base.sources, *added] and d[-1].id == added[-1]


def test_the_detailed_preset_is_default_plus_street_detail_and_a_pack_by_region() -> None:
    """ADR 0155: every default value is kept; the preset only adds keys."""
    import json

    from three_dgeo_tiles.sources.config import repo_root, style_sources
    from three_dgeo_tiles.style import load_style

    styles = repo_root() / "styles"
    base = json.loads((styles / "default.json").read_text(encoding="utf-8"))
    pre = json.loads((styles / "detailed.json").read_text(encoding="utf-8"))

    def kept(a: object, b: object, path: str) -> None:
        if isinstance(a, dict):
            assert isinstance(b, dict), path
            for k, v in a.items():
                kept(v, b[k], f"{path}.{k}")
        else:
            assert a == b, path

    kept({k: v for k, v in base.items() if k not in ("id", "description")}, pre, "")
    assert pre["building"]["pack"] == {"id": "auto", "boundaries": "osm"}
    assert "furniture" in pre and "rule_lamps" not in pre["furniture"]
    # vehicles are transitory: left out, added with --vehicles (owner, 31 December 2026)
    assert "parked_cars" not in pre["furniture"]
    assert "groundcover" not in pre and "season" not in pre["tree"]
    s = load_style(Path("detailed"))
    assert s.id == "detailed" and s.pack_auto
    assert style_sources("detailed") == ["osm.boundaries", "osm.way_tags"]
    assert style_sources(str(styles / "detailed.json")) == ["osm.boundaries", "osm.way_tags"]


def test_vehicles_are_a_separate_switch() -> None:
    """ADR 0155: --vehicles adds parked cars to a style with street furniture, says so in
    the style's id, and is an error on a style without furniture."""
    import pytest

    from three_dgeo_tiles.style import VEHICLES, StyleError, load_style

    s = load_style(Path("detailed"), vehicles=True)
    assert s.id == "detailed-vehicles"
    assert s.doc["furniture"]["parked_cars"] == VEHICLES
    assert "parked_cars" not in load_style(Path("detailed")).doc["furniture"]
    with pytest.raises(StyleError, match="street furniture"):
        load_style(vehicles=True)  # the default style has no furniture


def test_vehicles_keep_a_styles_own_cars_and_do_not_share_the_block() -> None:
    from three_dgeo_tiles.style import VEHICLES, with_vehicles

    own = {"id": "x", "furniture": {"parked_cars": {"occupancy": 0.1}}}
    assert with_vehicles(own) is own
    out = with_vehicles({"id": "y", "furniture": {}})
    assert out["id"] == "y-vehicles"
    out["furniture"]["parked_cars"]["occupancy"] = 0.0
    assert VEHICLES["occupancy"] != 0.0


def test_acquire_with_detail_fetches_the_packs_sources() -> None:
    """``acquire --style styles/sonoran.json --detail`` fetches what ``--detail``'s
    building packs need (docs on #477), as ``--style detailed`` does."""
    from three_dgeo_tiles.sources.config import style_sources
    from three_dgeo_tiles.style import default_style_path

    sonoran = str(default_style_path().with_name("sonoran.json"))
    assert style_sources(sonoran, detail=True) == ["osm.boundaries", "osm.way_tags"]
    assert style_sources(None, detail=True) == ["osm.boundaries", "osm.way_tags"]
    assert style_sources(sonoran) == style_sources(sonoran, detail=False)
