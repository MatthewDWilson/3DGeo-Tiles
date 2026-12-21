"""The GUTI add-in (ADR 0105 §5): a species-area file (ADR 0104) for an AOI from the
Global Urban Tree Inventory, the tree species recorded in 473 cities.

GUTI is CC BY-NC 4.0, so a build that uses the file must accept that licence and the
product is marked non-commercial. It is never in a registered profile: a user runs
``scripts/guti_species_areas.py`` and names the file in their own config.

The spreadsheet is read with the standard library (an .xlsx is XML in a zip), so the
add-in needs no extra dependency.
"""

from __future__ import annotations

import hashlib
import math
import zipfile
from collections.abc import Callable, Iterator, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any
from xml.etree import ElementTree as ET

#: The figshare file (doi:10.6084/m9.figshare.12062634.v1), checked 2026-12-22.
MD5 = "3a21a00fbb9bbe0475159b56aa2b0f01"
URL = "https://figshare.com/articles/dataset/Global_Urban_Tree_Inventory_GUTI_vers_1_0_/12062634"
LICENCE = "CC-BY-NC-4.0"
ATTRIBUTION = (
    "Ossola, A., Hoeppner, M. J., Burley, H. M., Gallagher, R. V., Beaumont, L. J. & "
    "Leishman, M. R. (2020). The Global Urban Tree Inventory: a database of the diverse "
    "tree flora that inhabits the world's cities. Global Ecology and Biogeography 29, "
    "1907-1914 (doi:10.1111/geb.13169). Data: GUTI v1.0, figshare, "
    "doi:10.6084/m9.figshare.12062634.v1. Licence: CC BY-NC 4.0."
)
#: The nearest GUTI city is used only within this distance of the AOI's centre.
MAX_CITY_KM = 50.0

_NS = "{http://schemas.openxmlformats.org/spreadsheetml/2006/main}"
_CITIES = "xl/worksheets/sheet1.xml"  # Appendix 3.1
_MATRIX = "xl/worksheets/sheet5.xml"  # Appendix 3.5


class GutiError(ValueError):
    pass


@dataclass(frozen=True)
class City:
    name: str
    country: str
    lon: float
    lat: float
    column: str  # its column in the occurrence matrix


def md5_file(path: Path) -> str:
    h = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def _col(ref: str) -> str:
    return ref.rstrip("0123456789")


def _rows(z: zipfile.ZipFile, sheet: str, strings: list[str]) -> Iterator[dict[str, str]]:
    """Each row as column letter → text; empty cells left out."""
    for _, el in ET.iterparse(z.open(sheet)):
        if el.tag != _NS + "row":
            continue
        row = {}
        for c in el.findall(_NS + "c"):
            v = c.find(_NS + "v")
            if v is None or v.text is None:
                continue
            row[_col(c.get("r", ""))] = strings[int(v.text)] if c.get("t") == "s" else v.text
        el.clear()
        yield row


def _strings(z: zipfile.ZipFile) -> list[str]:
    root = ET.fromstring(z.read("xl/sharedStrings.xml"))
    return ["".join(t.text or "" for t in si.iter(_NS + "t")) for si in root.findall(_NS + "si")]


def distance_km(c: City, lon: float, lat: float) -> float:
    """Great-circle distance from ``c``'s centre (haversine)."""
    p1, p2 = math.radians(lat), math.radians(c.lat)
    dp, dl = p2 - p1, math.radians(c.lon - lon)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0 * 2 * math.asin(math.sqrt(a))


@dataclass(frozen=True)
class Guti:
    cities: list[City]
    #: species → (number of GUTI cities it is in, the matrix columns where present)
    species: dict[str, tuple[int, frozenset[str]]]

    def nearest(self, lon: float, lat: float) -> tuple[City, float]:
        best = min(self.cities, key=lambda c: distance_km(c, lon, lat))
        return best, distance_km(best, lon, lat)

    def city(self, name: str) -> City:
        hits = [c for c in self.cities if c.name.casefold() == name.casefold()]
        if len(hits) != 1:
            raise GutiError(f"{len(hits)} GUTI cities named {name!r}")
        return hits[0]

    def weights(self, city: City) -> dict[str, int]:
        """The city's species, each weighted by how many GUTI cities it is in."""
        return {s: n for s, (n, cols) in sorted(self.species.items()) if city.column in cols}


def read(path: Path, *, check_md5: bool = True) -> Guti:
    """Appendices 3.1 (cities) and 3.5 (occurrence) of the GUTI v1.0 spreadsheet."""
    if check_md5 and (got := md5_file(path)) != MD5:
        raise GutiError(f"{path.name}: md5 {got}, expected GUTI v1.0's {MD5}")
    with zipfile.ZipFile(path) as z:
        strings = _strings(z)
        coords: dict[tuple[str, str], tuple[float, float]] = {}
        header = None
        for row in _rows(z, _CITIES, strings):
            if header is None:
                if row.get("B") == "City" and row.get("E") == "Longitude":
                    header = row
                continue
            if "B" in row and "E" in row and "F" in row:
                coords[(row["B"], row.get("C", ""))] = (float(row["E"]), float(row["F"]))
        countries: dict[str, str] = {}
        names: dict[str, str] = {}
        species: dict[str, tuple[int, frozenset[str]]] = {}
        for row in _rows(z, _MATRIX, strings):
            if row.get("B") == "Country":
                countries = {k: v for k, v in row.items() if k not in ("A", "B")}
            elif row.get("A") == "GUTI.binomial":
                names = {k: v for k, v in row.items() if k not in ("A", "B")}
            elif names and "A" in row and "B" in row:
                present = frozenset(k for k, v in row.items() if k in names and v == "1")
                species[row["A"].strip()] = (int(float(row["B"])), present)
    cities = []
    for col, name in names.items():
        key = (name, countries.get(col, ""))
        if key in coords:
            cities.append(City(name, key[1], *coords[key], column=col))
    if not cities or not species:
        raise GutiError(f"{path.name}: no cities or species found; is it GUTI v1.0?")
    return Guti(sorted(cities, key=lambda c: (c.country, c.name)), species)


def species_areas(
    guti: Guti,
    aoi_geometry: Mapping[str, Any],
    centre: tuple[float, float],
    known: Callable[[str], bool],
    *,
    city: str | None = None,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A species-area FeatureCollection covering the AOI, and a summary. ``known``
    says whether the taxa table resolves a name (others are left out and counted)."""
    if city is not None:
        c = guti.city(city)
        dist = distance_km(c, *centre)
    else:
        c, dist = guti.nearest(*centre)
        if dist > MAX_CITY_KM:
            raise GutiError(
                f"the nearest GUTI city, {c.name} ({c.country}), is {dist:.0f} km away; "
                "name one with --city if it fits"
            )
    all_w = guti.weights(c)
    weights = {s: n for s, n in all_w.items() if known(s)}
    if not weights:
        raise GutiError(f"none of {c.name}'s {len(all_w)} GUTI species is in the taxa table")
    doc = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": f"GUTI v1.0: {c.name}, {c.country}",
                    "species_weights": weights,
                },
                "geometry": dict(aoi_geometry),
            }
        ],
    }
    summary = {
        "city": c.name,
        "country": c.country,
        "distance_km": round(dist, 1),
        "species": len(all_w),
        "used": len(weights),
        "left_out": sorted(set(all_w) - set(weights)),
    }
    return doc, summary
