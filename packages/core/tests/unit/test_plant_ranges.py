# SPDX-License-Identifier: AGPL-3.0-or-later
"""The plants' natural ranges and habitats (ADR 0151, amendment of January 2027)."""

from __future__ import annotations

import importlib.util
import json
from functools import lru_cache
from pathlib import Path
from typing import Any

import pytest
from shapely.geometry import Point, shape

from three_dgeo_tiles.landcover.mapping import PROPERTIES
from three_dgeo_tiles.vegetation import instancing as inst

ROOT = Path(__file__).resolve().parents[4]
LIBRARY = Path(inst.__file__).parent / "library"


@lru_cache
def _json(name: str) -> Any:
    return json.loads((LIBRARY / name).read_text(encoding="utf-8"))


@lru_cache
def _script() -> Any:
    spec = importlib.util.spec_from_file_location("plant_ranges", ROOT / "scripts/plant_ranges.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def _areas_at(lon: float, lat: float) -> set[str]:
    p = Point(lon, lat)
    return {
        f["properties"]["code"]
        for f in _json("areas.geojson")["features"]
        if shape(f["geometry"]).distance(p) < 1e-9
    }


#: Named genera without a range: hybrids, sunk genera and spellings the checklist lacks.
NO_GENUS_RANGE = {"Chordospartium", "Cupressocyparis", "Laburnocytisus", "Mespilus", "Toronia"}


def test_every_model_says_where_it_grows() -> None:
    lands = set(PROPERTIES["land"]) - {"unknown", "built", "water"}
    for name, m in _json("catalogue.json")["models"].items():
        assert isinstance(m.get("habitats"), list), name
        assert set(m["habitats"]) <= lands, name
        assert len(set(m["habitats"])) == len(m["habitats"]), name


def test_a_low_version_grows_where_its_model_does() -> None:
    models = _json("catalogue.json")["models"]
    for e in _json("models.json")["models"]:
        if e.get("low_of"):
            assert models[e["name"]]["habitats"] == models[e["low_of"]]["habitats"], e["name"]


def test_garden_forms_have_no_habitat() -> None:
    models = _json("catalogue.json")["models"]
    for name in ("buxus_ball", "hydrangea", "prunus_serrulata", "platanus_medium"):
        assert models[name]["habitats"] == [], name


def test_ranges_cover_the_catalogue_the_mixes_and_the_taxa() -> None:
    """Every species has a range or is listed as not found: run the script again after
    adding a plant, or naming one in a mix or in ``taxa.json``."""
    r = _json("ranges.json")
    species, genera = _script().named_taxa(LIBRARY)
    assert set(species) == set(r["species"]) | set(r["not_found"])
    assert not set(r["species"]) & set(r["not_found"])
    assert "Olneya" in r["genera"]  # named by a mix, not by the catalogue
    # hybrid genera and names the checklist doesn't have
    assert set(genera) - set(r["genera"]) <= NO_GENUS_RANGE
    assert r["licence"] == "CC-BY-4.0"


@pytest.mark.parametrize(
    ("species", "native", "not_native"),
    [
        ("Phormium tenax", "NZN NZS", "NSW SWI"),
        ("Jacaranda mimosifolia", "AGW", "NZS"),
        ("Carnegiea gigantea", "ARI", "NZS"),
        ("Fagus sylvatica", "SWI GER", "ONT"),
    ],
)
def test_known_ranges(species: str, native: str, not_native: str) -> None:
    got = set(_json("ranges.json")["species"][species]["native"].split())
    assert set(native.split()) <= got
    assert not set(not_native.split()) & got


@pytest.mark.parametrize(
    ("lon", "lat", "areas"),
    [
        (172.66, -43.38, {"NZS"}),  # Kaiapoi
        (8.54, 47.37, {"SWI"}),  # Zurich
        (-110.97, 32.22, {"ARI"}),  # Tucson
        (-54.95, -2.86, {"BZN"}),  # Tapajós
        (139.7, 35.69, {"JAP"}),  # Tokyo, not its far islands
        (-109.35, -27.12, {"EAS"}),  # Easter Island, not Chile
        (-5.93, 54.6, {"IRE"}),  # Belfast
        (114.17, 22.32, {"CHS"}),  # Hong Kong
        (44.8, 41.7, {"TCS"}),  # Tbilisi: the country, not the American state
        (-83.5, 32.8, {"GEO"}),  # Georgia, United States
    ],
)
def test_places_fall_in_their_area(lon: float, lat: float, areas: set[str]) -> None:
    assert _areas_at(lon, lat) == areas


def test_outlines_are_sound() -> None:
    codes = [f["properties"]["code"] for f in _json("areas.geojson")["features"]]
    assert codes == sorted(set(codes))
    for f in _json("areas.geojson")["features"]:
        s = shape(f["geometry"])
        assert s.is_valid and not s.is_empty, f["properties"]["code"]


def test_a_state_takes_its_own_area_and_the_rest_the_countrys() -> None:
    area = _script().area_codes
    assert area("CHN", "CN-SC", "China", {}) == ["CHC"]
    assert area("CHN", "CN-FJ", "China", {}) == ["CHS"]
    assert area("LUX", "LU-L", "Luxembourg", {}) == ["BGM"]
    assert area("CHE", "CH-ZH", "Switzerland", {"switzerland": "SWI"}) == ["SWI"]
    assert area("XXX", "XX-1", "Nowhere", {}) == []


def test_ranges_are_read_from_the_checklist(tmp_path: Path) -> None:
    """A synonym takes its accepted name's range; doubtful and extinct records are out."""
    import zipfile

    (tmp_path / "taxa.json").write_text('{"species": {}, "genera": {}}')
    (tmp_path / "catalogue.json").write_text(
        json.dumps(
            {"models": {"a": {"genus": "Poa", "species": ["Poa cita", "Poa olda", "Poa x"]}}}
        )
    )
    names = (
        "plant_name_id|taxon_status|taxon_rank|genus|taxon_name|accepted_plant_name_id"
        "|climate_description\n"
        "1|Accepted|Species|Poa|Poa cita|1|temperate\n"
        "2|Synonym|Species|Poa|Poa olda|1|\n"
    )
    places = (
        "plant_name_id|area_code_l3|area|introduced|extinct|location_doubtful\n"
        "1|NZS|New Zealand South|0|0|0\n1|TAS|Tasmania|1|0|0\n"
        "1|VIC|Victoria|0|1|0\n1|NSW|New South Wales|0|0|1\n"
    )
    with zipfile.ZipFile(tmp_path / "w.zip", "w") as z:
        z.writestr("wcvp_names.csv", names)
        z.writestr("wcvp_distribution.csv", places)
    got = _script().ranges(tmp_path / "w.zip", tmp_path)
    row = {"native": "NZS", "introduced": "TAS", "climate": "temperate"}
    assert got["species"] == {"Poa cita": row, "Poa olda": row}
    genus = {"native": "NZS", "introduced": "TAS", "climates": ["temperate"]}
    assert got["genera"] == {"Poa": genus}
    assert got["not_found"] == ["Poa x"]


def test_a_split_genus_keeps_the_places_of_its_old_species() -> None:
    """New Zealand's tree ferns and beeches are under other names in the checklist now."""
    genera = _json("ranges.json")["genera"]
    for name in ("Cyathea", "Fuscospora", "Weinmannia", "Prumnopitys", "Dysoxylum", "Nestegis"):
        assert "NZN" in genera[name]["native"].split(), name
    assert genera["Waterhousea"]["native"] == "NSW QLD"  # not all of Syzygium
    # the species that had the old name, not all of Calamagrostis or Nothofagus
    assert "MON" not in genera["Ammophila"]["native"].split()
    assert set(genera["Fuscospora"]["native"].split()) == {"CLC", "NZN", "NZS", "TAS"}


def test_american_mesquite_is_neltuma() -> None:
    genera = _json("ranges.json")["genera"]
    assert "ARI" in genera["Neltuma"]["native"].split()
    assert "ARI" not in genera["Prosopis"]["native"].split()
    m = _json("catalogue.json")["models"]["mesquite"]
    assert m["genus"] == "Neltuma" and "Prosopis" in m["species"]  # inventories' old name


def test_a_genus_has_the_climates_of_a_fifth_of_its_species() -> None:
    from collections import Counter

    few = _script().common_climates
    assert few(Counter({"temperate": 6, "subtropical": 3, "wet tropical": 1})) == [
        "temperate",
        "subtropical",
    ]
    assert _json("ranges.json")["genera"]["Washingtonia"]["climates"] == ["desert or dry shrubland"]
