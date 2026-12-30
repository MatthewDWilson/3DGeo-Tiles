# SPDX-License-Identifier: AGPL-3.0-or-later
"""The land map (ADR 0151): mapping files, the fill order, and the stage's off switch."""

from __future__ import annotations

from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest
from pydantic import ValidationError

from three_dgeo_tiles.landcover import landmap
from three_dgeo_tiles.landcover import mapping as lcm
from three_dgeo_tiles.landcover.stage import LandcoverStage, enabled
from three_dgeo_tiles.pipeline.build import default_pipeline

WC = lcm.load(lcm.MAPPINGS_DIR / "esa.worldcover_2021.yml")
FT = lcm.load(lcm.MAPPINGS_DIR / "copernicus.cgls_lc100_forest_type_2019.yml")


def _m(**kw: object) -> lcm.SourceMapping:
    doc = {"source_id": "x", "source_version": "1", "author": "t", "date": "2026-12-30",
           "status": "reviewed", "classes": {1: {"name": "a", "land": "forest"}}} | kw  # fmt: skip
    return lcm.SourceMapping.model_validate(doc)


def test_shipped_mappings_are_reviewed_and_cover_their_products() -> None:
    found = lcm.shipped()
    assert set(found) == {"esa.worldcover_2021", "copernicus.cgls_lc100_forest_type_2019"}
    # every WorldCover class of the product user manual, and every forest type code
    assert set(WC.classes) == {10, 20, 30, 40, 50, 60, 70, 80, 90, 95, 100}
    assert set(FT.classes) == {0, 1, 2, 3, 4, 5}
    assert FT.where_land == ("forest",)
    # the shipped sources the context layer reads are the ones mapped
    from three_dgeo_tiles.context import metrics

    assert set(WC.classes) == set(metrics.WORLDCOVER)
    assert set(FT.classes) == set(metrics.FOREST_TYPE)


def test_mapping_rejects_unknown_values_and_misnamed_files(tmp_path: Path) -> None:
    with pytest.raises(ValidationError):
        _m(classes={1: {"name": "a", "land": "jungle"}})
    with pytest.raises(ValidationError):
        _m(classes={1: {"name": "a", "colour": "red"}})
    with pytest.raises(ValidationError):
        _m(nodata=1)
    p = tmp_path / "wrong.yml"
    p.write_text((lcm.MAPPINGS_DIR / "esa.worldcover_2021.yml").read_text(encoding="utf-8"))
    with pytest.raises(ValueError, match="named after"):
        lcm.load(p)


def test_drafts_are_used_only_when_asked(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    (tmp_path / "x.yml").write_text(
        "source_id: x\nsource_version: '1'\nauthor: t\ndate: '2026-12-30'\nstatus: draft\n"
        "classes:\n  1: {name: a, land: forest}\n",
        encoding="utf-8",
    )
    monkeypatch.setattr(lcm, "MAPPINGS_DIR", tmp_path)
    assert lcm.shipped() == {}
    assert set(lcm.shipped(drafts=True)) == {"x"}


def test_worldcover_sets_land_and_forest_type_only_leaf_in_forest() -> None:
    wc = np.array([[10, 10, 30], [50, 0, 99]], dtype=np.uint8)  # 0 nodata, 99 unmapped
    ft = np.array([[1, 4, 2], [2, 255, 5]], dtype=np.uint8)  # 100 m cells overrun the edge
    lm = landmap.build([(FT, ft), (WC, wc)])
    names = lm.at(np.array([0, 0, 0, 1, 1, 1]), np.array([0, 1, 2, 0, 1, 2]))
    assert names["land"] == ["forest", "forest", "grassland", "built", "unknown", "unknown"]
    # leaf type and habit only where the land is forest, never on the grassland or road
    assert names["leaf_type"] == [
        "needleleaf",
        "broadleaf",
        "unknown",
        "unknown",
        "unknown",
        "unknown",
    ]
    assert names["leaf_habit"] == [
        "evergreen",
        "deciduous",
        "unknown",
        "unknown",
        "unknown",
        "unknown",
    ]
    # global data cannot say native or planted
    assert set(names["origin"]) == {"unknown"}
    assert lm.unmapped == {"esa.worldcover_2021": {99: 1}}
    assert lm.filled["esa.worldcover_2021"]["land"] == 4
    assert lm.filled["copernicus.cgls_lc100_forest_type_2019"]["leaf_type"] == 2
    # ADR 0151 §9: which source gave each cell, for the trees' licence_refs
    assert lm.order == ["copernicus.cgls_lc100_forest_type_2019", "esa.worldcover_2021"]
    assert lm.source_of["land"].tolist() == [[2, 2, 2], [2, 0, 0]]
    assert lm.source_of["leaf_type"].tolist() == [[1, 1, 0], [0, 0, 0]]
    assert lm.source_of["origin"].tolist() == [[0, 0, 0], [0, 0, 0]]


def test_an_earlier_source_wins_and_a_later_one_fills_its_gaps() -> None:
    local = _m(source_id="local", nodata=0, classes={
        1: {"name": "native forest", "land": "forest", "origin": "native"},
        2: {"name": "plantation", "land": "forest", "origin": "planted", "leaf_type": "needleleaf"},
    })  # fmt: skip
    g_local = np.array([[1, 2, 0]], dtype=np.int32)
    g_wc = np.array([[30, 10, 40]], dtype=np.uint8)
    g_ft = np.array([[2, 2, 2]], dtype=np.uint8)
    lm = landmap.build([(local, g_local), (FT, g_ft), (WC, g_wc)])
    n = lm.at(np.array([0, 0, 0]), np.array([0, 1, 2]))
    assert n["land"] == ["forest", "forest", "cropland"]  # local beats WorldCover's grass
    assert n["origin"] == ["native", "planted", "unknown"]
    # the plantation keeps its own needleleaf; the native forest takes the forest type
    assert n["leaf_type"] == ["broadleaf", "needleleaf", "unknown"]
    assert n["leaf_habit"] == ["evergreen", "evergreen", "unknown"]


def test_off_the_map_is_unknown_and_shares_add_up() -> None:
    lm = landmap.build([(WC, np.array([[10, 30], [30, 30]], dtype=np.uint8))])
    assert lm.at(np.array([-1, 5]), np.array([0, 0]))["land"] == ["unknown", "unknown"]
    assert lm.shares()["land"] == {"forest": 0.25, "grassland": 0.75}


def test_grids_must_share_a_shape() -> None:
    with pytest.raises(ValueError, match="shape"):
        landmap.build([(FT, np.zeros((2, 2), np.uint8)), (WC, np.zeros((3, 2), np.uint8))])
    with pytest.raises(ValueError, match="no land cover"):
        landmap.build([])


def test_stage_is_off_by_default_and_fingerprints_nothing_extra(tmp_path: Path) -> None:
    ctx = SimpleNamespace(config={"vegetation": {}})
    stage = LandcoverStage()
    assert not enabled(ctx)  # type: ignore[arg-type]
    assert stage.extra_fingerprint(ctx) is None  # type: ignore[arg-type]
    assert stage.run(ctx, {}, SimpleNamespace(path=tmp_path)) == {}  # type: ignore[arg-type]
    assert list(tmp_path.iterdir()) == []
    on = SimpleNamespace(config={"vegetation": {"species_from_land": True}})
    fp = stage.extra_fingerprint(on)  # type: ignore[arg-type]
    assert fp is not None and set(fp["mappings"]) == set(lcm.shipped())


def test_landcover_is_no_stages_plain_upstream() -> None:
    """No stage lists landcover as plain or optional upstream: that would change its
    fingerprint with the switch off. Readers take the site record as a side table
    (ADR 0134), wanted only when species come from land (ADR 0151 §6)."""
    stages = default_pipeline().stages
    names = [s.name for s in stages]
    assert names.index("landcover") > names.index("prepare")
    readers = {"vegetation", "groundcover"}
    for s in stages:
        assert "landcover" not in (*s.upstream, *getattr(s, "optional_upstream", ()))
        side = getattr(s, "optional_upstream_outputs", {})
        if "landcover" in side:
            assert s.name in readers and side["landcover"] == "site"
            assert names.index(s.name) > names.index("landcover")


def _resolve_zip(tmp_path: Path) -> Path:
    """A RESOLVE-shaped shapefile in a zip: two ecoregions side by side, one in two parts."""
    import zipfile

    import geopandas as gpd
    import shapely

    t = gpd.GeoDataFrame(
        {
            "ECO_ID": [190, 180, 180],
            "ECO_NAME": ["Grassland A", "Forest B", "Forest B"],
            "BIOME_NUM": [8.0, 4.0, 4.0],
            "BIOME_NAME": ["Temperate Grasslands", "Temperate Broadleaf", "Temperate Broadleaf"],
            "REALM": ["Australasia"] * 3,
            "LICENSE": ["CC-BY 4.0"] * 3,
        },
        geometry=[
            shapely.box(172.0, -44.0, 172.5, -43.0),
            shapely.box(172.5, -44.0, 173.0, -43.5),
            shapely.box(172.5, -43.5, 173.0, -43.0),
        ],
        crs=4326,
    )
    d = tmp_path / "shp"
    d.mkdir()
    t.to_file(d / "Ecoregions2017.shp")
    z = tmp_path / "Ecoregions2017.zip"
    with zipfile.ZipFile(z, "w") as zf:
        for f in sorted(d.iterdir()):
            zf.write(f, f.name)
    return z


def test_ecoregions_are_clipped_merged_and_shared(tmp_path: Path) -> None:
    """ADR 0151 §3: the ecoregions meeting the frame, one piece each (parts merged),
    sorted by id, with their biome and share of the frame."""
    import shapely

    from three_dgeo_tiles.landcover import ecoregion

    z = _resolve_zip(tmp_path)
    frame = shapely.box(172.25, -43.75, 172.75, -43.25)  # half in each
    ps = ecoregion.pieces(z, (172.2, -43.8, 172.8, -43.2), frame, 4326)
    assert [p.eco_id for p in ps] == [180, 190]
    assert ps[0].biome == 4 and ps[1].biome_name == "Temperate Grasslands"
    shares = ecoregion.shares(ps, frame)
    assert [s["share"] for s in shares] == [0.5, 0.5]
    doc = ecoregion.to_geojson(ps)
    assert [f["properties"]["eco_id"] for f in doc["features"]] == [180, 190]
    assert doc["features"][0]["geometry"]["type"] == "Polygon"  # the two parts merged
    away = ecoregion.pieces(z, (10.0, 10.0, 10.1, 10.1), shapely.box(10, 10, 10.1, 10.1), 4326)
    assert away == []


def test_ecoregion_role_is_credited_with_the_vegetation() -> None:
    """The ecoregion source is credited (ADR 0151 §6) and has a short credit."""
    from typing import get_args

    from three_dgeo_tiles import licences
    from three_dgeo_tiles.sources.config import Role
    from three_dgeo_tiles.tiles.stage import LAYER_SOURCES

    assert "ecoregion" in get_args(Role) and "ecoregion" in LAYER_SOURCES["vegetation"]
    assert "ecoregion" in LandcoverStage.lock_roles
    assert licences.SHORT_CREDITS["resolve"].startswith("RESOLVE")


def test_the_site_gives_each_points_source(tmp_path: Path) -> None:
    """ADR 0151 §9: the map's source bands name, per point and property, the source
    that gave the value; a map without them (older builds) names none."""
    import rasterio
    from rasterio.transform import from_origin

    from three_dgeo_tiles.landcover.reader import BANDS, Site

    wc = np.array([[10, 30]], dtype=np.uint8)
    ft = np.array([[4, 4]], dtype=np.uint8)
    lm = landmap.build([(FT, ft), (WC, wc)])
    tf = from_origin(0.0, 10.0, 10.0, 10.0)
    full, old = tmp_path / "full.tif", tmp_path / "old.tif"
    for path, count in ((full, 2 * len(BANDS)), (old, len(BANDS))):
        with rasterio.open(
            path, "w", driver="GTiff", dtype="uint8", count=count, width=2, height=1,
            crs="EPSG:2193", transform=tf,
        ) as dst:  # fmt: skip
            for i, prop in enumerate(BANDS, start=1):
                dst.write(lm.grids[prop], i)
                if count > len(BANDS):
                    dst.write(lm.source_of[prop], len(BANDS) + i)
    site = Site(country="NZ", map_path=full, sources=lm.order)
    got = site.sources_at([5.0, 15.0], [5.0, 5.0])
    assert got["land"] == ["esa.worldcover_2021", "esa.worldcover_2021"]
    assert got["leaf_type"] == ["copernicus.cgls_lc100_forest_type_2019", ""]  # grass: none
    assert got["origin"] == ["", ""]
    old_site = Site(country="NZ", map_path=old, sources=lm.order)
    assert old_site.sources_at([5.0], [5.0])["land"] == [""]
