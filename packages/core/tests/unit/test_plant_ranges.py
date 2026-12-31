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


def test_ranges_cover_the_catalogue() -> None:
    """Every species has a range or is listed as not found: run the script again after
    adding a plant."""
    r = _json("ranges.json")
    species, _ = _script().catalogue_names(LIBRARY)
    assert set(species) == set(r["species"]) | set(r["not_found"])
    assert not set(r["species"]) & set(r["not_found"])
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

    (tmp_path / "catalogue.json").write_text(
        json.dumps(
            {"models": {"a": {"genus": "Poa", "species": ["Poa cita", "Poa olda", "Poa x"]}}}
        )
    )
    names = (
        "plant_name_id|taxon_status|genus|taxon_name|accepted_plant_name_id|climate_description\n"
        "1|Accepted|Poa|Poa cita|1|temperate\n"
        "2|Synonym|Poa|Poa olda|1|\n"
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
    assert got["genera"] == {"Poa": {"native": "NZS", "introduced": "TAS"}}
    assert got["not_found"] == ["Poa x"]
