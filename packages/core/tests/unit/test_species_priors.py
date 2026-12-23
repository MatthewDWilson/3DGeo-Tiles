# SPDX-License-Identifier: AGPL-3.0-or-later
"""Species priors from open city inventories (ADR 0113): synthetic tables, then the
shipped ones."""

from __future__ import annotations

import gzip
from pathlib import Path

import pytest

from three_dgeo_tiles.config import repo_root
from three_dgeo_tiles.vegetation import priors

KNOWN = {"Acer", "Acer platanoides", "Tilia", "Quercus robur", "Quercus"}


def known(name: str) -> bool:
    return name in KNOWN


def _write(folder: Path) -> Path:
    (folder / "gbif").mkdir(parents=True)
    (folder / "sources.csv").write_text(
        "source_id,publisher,dataset_title,licence_id,landing_url,sample_kind\n"
        "a-street,City A,A street trees,CC-BY-4.0,https://a.example/trees,street and/or park inventory\n"  # noqa: E501
        "b-notable,City B,B notable trees,CC0-1.0,https://b.example/trees,notable or significant trees only (biased sample)\n"  # noqa: E501
        "c-street,City C,C trees,OGL-UK-3.0,https://c.example/t,street and/or park inventory\n",
        encoding="utf-8",
    )  # fmt: skip
    (folder / "city_sources.csv").write_text(
        "city_slug,city,country,lat,lon,sources,centre_source\n"
        "a,Alpha,Testland,-43.53,172.63,a-street (CC-BY-4.0),x\n"
        "b,Beta,Testland,-43.50,172.60,b-notable (CC0-1.0),x\n"
        "c,Gamma,Testland,51.5,-0.12,c-street (OGL-UK-3.0),x\n",
        encoding="utf-8",
    )
    (folder / "shares_by_city.csv").write_text(
        "city_slug,taxon_rank,taxon_clean,count,n_rank_total,share\n"
        "a,genus,Acer,600,1000,0.6\n"
        "a,genus,Tilia,300,1000,0.3\n"
        "a,genus,Mystery,100,1000,0.1\n"
        "a,species,Acer platanoides,400,700,0.57\n"
        "a,species,Acer obscurum,100,700,0.14\n"
        "a,species,Tilia cordata,200,700,0.29\n"
        "b,genus,Quercus,50,50,1.0\n"
        "c,genus,Quercus,10,10,1.0\n",
        encoding="utf-8",
    )
    (folder / "cities.csv").write_text(
        "city,country,city_slug,lat,lon\nAlpha,Testland,a,-43.53,172.63\nNowhere,Testland,n,,\n",
        encoding="utf-8",
    )
    with gzip.open(folder / "gbif" / "shares_gbif.csv.gz", "wt", encoding="utf-8") as f:
        f.write(
            "source_id,city,taxon_rank,taxon,taxon_clean,count,share,n_total,n_unidentified\n"
            "gbif-cc0-ccby-a,Alpha,genus,Quercus,Quercus,30,1.0,30,0\n"
            "gbif-cc0-ccby-a,Alpha,species,Quercus robur,Quercus robur,30,1.0,30,0\n"
        )
    return folder


AOI = {"type": "Polygon", "coordinates": [[[172.6, -43.5], [172.7, -43.5], [172.7, -43.6],
                                          [172.6, -43.6], [172.6, -43.5]]]}  # fmt: skip


def test_inventory_leaves_out_biased_samples(tmp_path: Path) -> None:
    lay = priors.load_inventory(_write(tmp_path))
    assert set(lay.cities) == {"a", "c"}  # Beta holds notable trees only


def test_weights_split_species_from_their_genus() -> None:
    lay_counts = {
        "genus": {"Acer": 600, "Tilia": 300, "Mystery": 100},
        "species": {"Acer platanoides": 400, "Acer obscurum": 100, "Tilia cordata": 200},
    }
    w, left_out = priors.weights(lay_counts, known)
    # Acer platanoides keeps its 400; Acer keeps the other 200 (genus-only and unknown
    # species); Tilia cordata is not known, so all 300 go to Tilia; Mystery is left out
    assert w == {"Acer": pytest.approx(2 / 9), "Acer platanoides": pytest.approx(4 / 9),
                 "Tilia": pytest.approx(3 / 9)}  # fmt: skip
    assert left_out == pytest.approx(0.1)


def test_species_areas_for_the_nearest_city(tmp_path: Path) -> None:
    lay = priors.load(_write(tmp_path), "inventory")
    doc, summary = priors.species_areas(lay, AOI, (172.65, -43.55), known)
    (feat,) = doc["features"]
    assert feat["geometry"] == AOI
    assert set(feat["properties"]["species_weights"]) == {"Acer", "Acer platanoides", "Tilia"}
    assert summary["city"] == "Alpha" and summary["licence"] == "CC-BY-4.0"
    assert "A street trees (City A)" in summary["attribution"]
    with pytest.raises(priors.PriorsError, match="km away"):
        priors.species_areas(lay, AOI, (0.0, 0.0), known)
    _, s = priors.species_areas(lay, AOI, (0.0, 0.0), known, city="Gamma")
    assert s["licence"] == "OGL-UK-3.0"


def test_gbif_layer_skips_cities_without_a_centre(tmp_path: Path) -> None:
    lay = priors.load(_write(tmp_path), "gbif")
    assert set(lay.cities) == {"a"}
    _, s = priors.species_areas(lay, AOI, (172.65, -43.55), known)
    assert s["layer"] == "gbif" and "doi:10.15468/dd.m3dvkv" in s["attribution"]
    with pytest.raises(priors.PriorsError, match="unknown layer"):
        priors.load(tmp_path, "osm")


def test_shipped_tables_give_christchurch_its_own_mix() -> None:
    root = repo_root()
    assert root is not None
    lay = priors.load(root / "docs" / "reference" / "species-priors", "inventory")
    city, dist = priors.nearest(lay, 172.636, -43.531)
    assert city.name == "Christchurch" and dist < 5
    assert {"Boroondara", "Honolulu"}.isdisjoint(c.name for c in lay.cities.values())
    w, left_out = priors.weights(lay.counts[city.slug], lambda n: True)
    assert abs(sum(w.values()) - 1) < 1e-3 and left_out < 0.05


def test_written_areas_pass_the_vegetation_stage_checks(tmp_path: Path) -> None:
    """The file the CLI writes loads as species areas, and the stage resolves every
    weight (as for a style, ADR 0091)."""
    import json

    from typer.testing import CliRunner

    from three_dgeo_tiles.cli import app
    from three_dgeo_tiles.vegetation import leaf_habit
    from three_dgeo_tiles.vegetation.stage import _weighted

    root = repo_root()
    assert root is not None
    out = tmp_path / "chc.geojson"
    res = CliRunner().invoke(
        app,
        ["species-priors", "--aoi", str(root / "aois" / "christchurch-central.geojson"),
         "--out", str(out)],
    )  # fmt: skip
    assert res.exit_code == 0, res.output
    assert "Christchurch" in res.output and '"species_areas"' in res.output
    cfg = {"path": str(out), "licence": "CC-BY-4.0", "attribution": "x"}
    (area,) = leaf_habit.load_species_areas(cfg, "EPSG:2193").areas
    assert len(_weighted(area.species_weights)) == len(area.species_weights) > 50
    assert json.loads(out.read_text())["features"][0]["properties"]["name"].endswith(
        "Christchurch, New Zealand"
    )
