# SPDX-License-Identifier: AGPL-3.0-or-later
"""Species priors from open city tree inventories (ADR 0113).

The tables in ``docs/reference/species-priors/`` (compiled by the M12 agent) give the share
of each genus and species in open city tree inventories, and, kept apart, in GBIF
occurrence records. This module turns the nearest city's shares into a species-area file
(ADR 0104) covering an AOI, so a site without its own tree data gets a plausible genus
and species mix through the existing ``vegetation.species_areas`` input.

**Layers, never merged:**

- ``inventory`` (default): city inventories. Every source has an attribution-only licence
  (CC BY, OGL, Etalab, DL-DE, CC0, PDDL); the file carries each source's credit.
  Notable-tree and arboretum samples are biased and left out.
- ``gbif``: GBIF CC0 and CC BY 4.0 occurrences within 5 km of a city centre, for places
  with no inventory. Biodiversity records, not street trees: a weaker prior.

**Weights:** from tree counts. Each species the taxa table resolves gets its own count;
its genus gets the rest of the genus's trees (identified to genus only, or species the
table does not know). Genera the table cannot resolve are left out, and their share is
reported.
"""

from __future__ import annotations

import csv
import gzip
import math
from collections import defaultdict
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

#: The furthest a city may be from the AOI centre to lend it its species mix (km).
MAX_CITY_KM = 50.0
#: Weights under this share are dropped (the rest are renormalised): long tails of
#: one-off species add nothing visible and make the file large.
MIN_SHARE = 0.001
LAYERS = ("inventory", "gbif")
#: GBIF's derived-dataset citation for the GBIF layer (docs/reference/species-priors).
GBIF_CITATION = "GBIF.org (22 December 2026), GBIF Occurrence Download, doi:10.15468/dd.m3dvkv"


class PriorsError(ValueError):
    """No usable city, or the tables are missing or malformed."""


@dataclass(frozen=True)
class City:
    slug: str
    name: str
    country: str
    lon: float
    lat: float


@dataclass(frozen=True)
class Source:
    source_id: str
    publisher: str
    title: str
    licence: str
    url: str


@dataclass(frozen=True)
class Layer:
    name: str
    cities: Mapping[str, City]
    #: city slug -> rank ("genus" or "species") -> taxon -> tree count
    counts: Mapping[str, Mapping[str, Mapping[str, int]]]
    #: city slug -> the sources behind its counts
    sources: Mapping[str, tuple[Source, ...]]


def distance_km(lon1: float, lat1: float, lon2: float, lat2: float) -> float:
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp, dl = p2 - p1, math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 6371.0088 * 2 * math.asin(math.sqrt(a))


def _rows(path: Path) -> list[dict[str, str]]:
    if not path.exists():
        raise PriorsError(f"{path}: not found (docs/reference/species-priors)")
    opener = gzip.open if path.suffix == ".gz" else open
    with opener(path, "rt", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def load_inventory(folder: Path) -> Layer:
    """The city-inventory layer, without biased samples (notable trees, arboreta)."""
    biased = {
        r["source_id"]
        for r in _rows(folder / "sources.csv")
        if not r["sample_kind"].startswith("street")
    }
    meta = {r["source_id"]: r for r in _rows(folder / "sources.csv")}
    cities: dict[str, City] = {}
    sources: dict[str, tuple[Source, ...]] = {}
    for r in _rows(folder / "city_sources.csv"):
        ids = [s.split(" (")[0].strip() for s in r["sources"].split(";") if s.strip()]
        if not ids or any(i in biased for i in ids):
            continue  # a city whose sample is not a street or park inventory
        cities[r["city_slug"]] = City(
            r["city_slug"], r["city"], r["country"], float(r["lon"]), float(r["lat"])
        )
        sources[r["city_slug"]] = tuple(
            Source(
                i,
                meta[i]["publisher"],
                meta[i]["dataset_title"],
                meta[i]["licence_id"],
                meta[i]["landing_url"],
            )
            for i in sorted(ids)
            if i in meta
        )
    counts: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(dict))
    for r in _rows(folder / "shares_by_city.csv"):
        if r["city_slug"] in cities:
            counts[r["city_slug"]][r["taxon_rank"]][r["taxon_clean"]] = int(r["count"])
    return Layer("inventory", cities, counts, sources)


def load_gbif(folder: Path) -> Layer:
    """The GBIF layer: CC0 and CC BY 4.0 occurrences near each city centre."""
    cities = {
        r["city_slug"]: City(
            r["city_slug"], r["city"], r["country"], float(r["lon"]), float(r["lat"])
        )
        for r in _rows(folder / "cities.csv")
        if r["lat"] and r["lon"]  # a few cities could not be geocoded
    }
    prefix = "gbif-cc0-ccby-"
    counts: dict[str, dict[str, dict[str, int]]] = defaultdict(lambda: defaultdict(dict))
    for r in _rows(folder / "gbif" / "shares_gbif.csv.gz"):
        slug = r["source_id"].removeprefix(prefix)
        if slug in cities:
            counts[slug][r["taxon_rank"]][r["taxon_clean"]] = int(r["count"])
    src = Source(
        "gbif-cc0-ccby",
        "GBIF.org",
        GBIF_CITATION,
        "CC-BY-4.0",
        "https://doi.org/10.15468/dd.m3dvkv",
    )
    have = {s: c for s, c in cities.items() if counts.get(s)}
    return Layer("gbif", have, counts, {s: (src,) for s in have})


def load(folder: Path, layer: str) -> Layer:
    if layer == "inventory":
        return load_inventory(folder)
    if layer == "gbif":
        return load_gbif(folder)
    raise PriorsError(f"unknown layer {layer!r}; one of {', '.join(LAYERS)}")


def nearest(layer: Layer, lon: float, lat: float) -> tuple[City, float]:
    if not layer.cities:
        raise PriorsError(f"the {layer.name} layer has no cities")
    return min(
        ((c, distance_km(lon, lat, c.lon, c.lat)) for c in layer.cities.values()),
        key=lambda cd: (cd[1], cd[0].slug),
    )


def weights(
    counts: Mapping[str, Mapping[str, int]], known: Callable[[str], bool]
) -> tuple[dict[str, float], float]:
    """Species and genus weights (shares summing to 1) and the share left out."""
    genus = dict(counts.get("genus", {}))
    raw: dict[str, float] = {}
    for sp, n in counts.get("species", {}).items():
        g = sp.split(" ")[0]
        if known(sp) and g in genus:
            raw[sp] = float(n)
            genus[g] -= n
    for g, n in genus.items():
        if n > 0 and known(g):
            raw[g] = raw.get(g, 0.0) + float(n)
    total = float(sum(counts.get("genus", {}).values()))
    if not raw or total <= 0:
        return {}, 1.0
    left_out = max(0.0, 1.0 - sum(raw.values()) / total)
    kept = {k: v for k, v in raw.items() if v / total >= MIN_SHARE}
    s = sum(kept.values())
    return {k: round(v / s, 6) for k, v in sorted(kept.items())}, round(left_out, 4)


def attribution(layer: Layer, city: City) -> tuple[str, str]:
    """(licence, attribution) for the config: each source's licence and credit."""
    srcs = layer.sources[city.slug]
    licence = "; ".join(sorted({s.licence for s in srcs}))
    credit = "; ".join(f"{s.title} ({s.publisher}), {s.licence}, {s.url}" for s in srcs)
    if layer.name == "inventory":
        credit = (
            f"Species shares for {city.name} from: {credit}. "
            "Compiled in 3DGeo-Tiles docs/reference/species-priors."
        )
    return licence, credit


def species_areas(
    layer: Layer,
    aoi_geometry: Mapping[str, Any],
    centre: tuple[float, float],
    known: Callable[[str], bool],
    *,
    city: str | None = None,
    max_km: float = MAX_CITY_KM,
) -> tuple[dict[str, Any], dict[str, Any]]:
    """A species-area FeatureCollection covering the AOI, and a summary."""
    if city is not None:
        match = [c for c in layer.cities.values() if city in (c.slug, c.name)]
        if not match:
            raise PriorsError(f"{city!r} is not in the {layer.name} layer")
        c = match[0]
        dist = distance_km(*centre, c.lon, c.lat)
    else:
        c, dist = nearest(layer, *centre)
        if dist > max_km:
            raise PriorsError(
                f"the nearest {layer.name} city, {c.name} ({c.country}), is {dist:.0f} km "
                f"away (more than {max_km:.0f} km); name one with --city if it fits"
            )
    w, left_out = weights(layer.counts.get(c.slug, {}), known)
    if not w:
        raise PriorsError(f"none of {c.name}'s taxa is in the taxa table")
    licence, credit = attribution(layer, c)
    doc = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "name": f"species priors ({layer.name}): {c.name}, {c.country}",
                    "species_weights": w,
                },
                "geometry": dict(aoi_geometry),
            }
        ],
    }
    summary = {
        "layer": layer.name,
        "city": c.name,
        "country": c.country,
        "distance_km": round(dist, 1),
        "taxa": len(w),
        "left_out_share": left_out,
        "licence": licence,
        "attribution": credit,
        "top": sorted(w.items(), key=lambda kv: (-kv[1], kv[0]))[:8],
    }
    return doc, summary
