# SPDX-License-Identifier: AGPL-3.0-or-later
"""Each plant's natural range, as a filter on the species mixes (ADR 0151 amendment, 1
January 2027).

One function, :func:`filter_entries`, serves the trees (the vegetation stage) and the low
plants (the ground cover stage). On natural land it takes a mix row's entries and:

1. keeps an entry that is native in one of the site's botanical countries within the
   margin (``in_range``); or introduced there, unless the cell's origin is known to be
   native (``introduced``); or, for a species, whose genus is native there: it stands in
   for its relative (``stand_in``; raupō for Europe's bulrush). Other entries are dropped;
2. adds catalogue models whose range, climate and habitat all fit (``added``): native in
   a botanical country the AOI itself meets, or on grassland and cropland an introduced
   grass (pasture); WCVP's climate for the species suits the cell's biome
   (:data:`CLIMATE_BIOMES`); the cell's land is one of the model's ``habitats``. They
   share a quarter of the row's weight, or all of it when no entry was kept;
3. if nothing is left, uses the row unfiltered (``unfiltered``).

An entry the checklist doesn't know (a garden hybrid, a cultivar) is kept as it is
(``no_range``): there is nothing to judge it by.

The data are files of the tree library, made by ``scripts/plant_ranges.py``:
``ranges.json`` (WCVP, Royal Botanic Gardens, Kew; CC BY 4.0) and ``areas.geojson``
(botanical countries dissolved from Natural Earth, public domain).
"""

from __future__ import annotations

import hashlib
import json
import math
from collections.abc import Mapping
from dataclasses import dataclass, field
from functools import lru_cache
from pathlib import Path
from typing import Literal, cast

import shapely
from pyproj import Transformer
from shapely.geometry.base import BaseGeometry

LIBRARY_DIR = Path(__file__).parent / "library"
RANGES_PATH = LIBRARY_DIR / "ranges.json"
AREAS_PATH = LIBRARY_DIR / "areas.geojson"
#: Areas where a genus the ranges allow is naturally missing (the Westland beech gap).
GAPS_PATH = LIBRARY_DIR / "gaps.geojson"
CATALOGUE_PATH = LIBRARY_DIR / "catalogue.json"
#: The rule's version, for the fingerprint (with the two files' digests).
RULE_VERSION = "3"
#: How far beyond the AOI the site's botanical countries are taken.
MARGIN_M = 50_000.0
#: The added models' share of the row's weight, when some entries were kept.
ADDED_SHARE = 0.25
#: Land where introduced plants count when adding from the catalogue (pasture, field
#: margins).
OPEN_LAND = frozenset({"grassland", "cropland"})
#: the tallest grass that may be added as pasture (a grazed sward, not a bunch grass)
PASTURE_MAX_M = 0.6
#: WCVP's climate to the RESOLVE biomes it suits (an estimate, generous on purpose).
CLIMATE_BIOMES: dict[str, frozenset[int]] = {
    "wet tropical": frozenset({1, 3, 7, 9, 14}),
    "seasonally dry tropical": frozenset({2, 3, 7, 9}),
    "montane tropical": frozenset({1, 3, 10}),
    "subtropical": frozenset({1, 2, 3, 4, 7, 8, 9, 12, 14}),
    "temperate": frozenset({4, 5, 6, 8, 10, 12}),
    "subalpine or subarctic": frozenset({5, 6, 10, 11}),
    "desert or dry shrubland": frozenset({7, 8, 12, 13}),
}
ROUTES = ("in_range", "introduced", "stand_in", "no_range", "added", "unfiltered")
#: Catalogue sizes of trees; every other size (shrub) is a low plant.
TREE_SIZES = frozenset({"large", "medium", "small", "palm"})

Kind = Literal["trees", "low"]


@dataclass(frozen=True)
class Range:
    native: frozenset[str]
    introduced: frozenset[str]
    climate: str | None
    #: a genus's climates (every one at least a fifth of its species grow in); a
    #: species has its one ``climate``
    climates: tuple[str, ...] = ()

    def suits(self, biome: int) -> bool | None:
        """Whether a climate of this plant suits ``biome``; None when it has none."""
        cs = (self.climate,) if self.climate else self.climates
        if not cs:
            return None
        return any(biome in CLIMATE_BIOMES.get(c, frozenset()) for c in cs)


@dataclass(frozen=True)
class Ranges:
    species: Mapping[str, Range]
    genera: Mapping[str, Range]

    def of(self, name: str) -> Range | None:
        """The range of a scientific name: a species, a genus, or ``<Genus> spp.``;
        None for hybrids, cultivars and names the checklist doesn't have."""
        n = " ".join(name.split())
        if not n or "×" in n or "'" in n:
            return None
        if n in self.species:
            return self.species[n]
        words = n.split(" ")
        if len(words) == 1 or (len(words) == 2 and words[1] in ("spp.", "sp.")):
            return self.genera.get(words[0])
        return None

    def genus_of(self, name: str) -> Range | None:
        g = name.split(" ")[0] if name else ""
        return self.genera.get(g)


def _range(d: Mapping[str, object]) -> Range:
    return Range(
        native=frozenset(str(d.get("native") or "").split()),
        introduced=frozenset(str(d.get("introduced") or "").split()),
        climate=str(d["climate"]) if d.get("climate") else None,
        climates=tuple(str(c) for c in cast("list[object]", d.get("climates") or [])),
    )


@lru_cache(maxsize=1)
def load() -> Ranges:
    doc = json.loads(RANGES_PATH.read_text(encoding="utf-8"))
    return Ranges(
        species={k: _range(v) for k, v in doc["species"].items()},
        genera={k: _range(v) for k, v in doc["genera"].items()},
    )


def digests() -> dict[str, str]:
    """The sha256 of the data files, for the fingerprint."""
    return {
        p.name: hashlib.sha256(p.read_bytes()).hexdigest()
        for p in (RANGES_PATH, AREAS_PATH, GAPS_PATH)
        if p.exists()
    }


@dataclass(frozen=True)
class Gap:
    """An area where ``genera`` are naturally missing, in CRS84."""

    id: str
    genera: frozenset[str]
    geometry: BaseGeometry
    source: str


def gaps(aoi_crs84: BaseGeometry, path: Path | None = None) -> tuple[Gap, ...]:
    """The gaps meeting the AOI (none when the library has no gaps file)."""
    p = path or GAPS_PATH
    if not p.exists():
        return ()
    doc = json.loads(p.read_text(encoding="utf-8"))
    out = []
    for f in doc.get("features") or ():
        g = shapely.make_valid(shapely.geometry.shape(f["geometry"]))
        if not g.intersects(aoi_crs84):
            continue
        pr = f.get("properties") or {}
        raw = pr.get("genera") or pr.get("genus") or ()
        genera = [raw] if isinstance(raw, str) else list(raw)
        out.append(
            Gap(str(pr.get("id", "")), frozenset(map(str, genera)), g, str(pr.get("source", "")))
        )
    return tuple(out)


def gaps_at(site_gaps: tuple[Gap, ...], lon: object, lat: object) -> list[frozenset[str]]:
    """For points in CRS84, the genera missing at each (an empty set where none)."""
    import numpy as np

    xs, ys = np.asarray(lon, dtype=float), np.asarray(lat, dtype=float)
    out: list[set[str]] = [set() for _ in range(xs.size)]
    for gp in site_gaps:
        for i in np.flatnonzero(shapely.contains_xy(gp.geometry, xs, ys)):
            out[int(i)] |= gp.genera
    return [frozenset(o) for o in out]


def credit() -> dict[str, str]:
    doc = json.loads(RANGES_PATH.read_text(encoding="utf-8"))
    return {
        "source": str(doc.get("source", "")),
        "citation": str(doc.get("citation", "")),
        "licence": str(doc.get("licence", "")),
        "version": str(doc.get("version", "")),
    }


@dataclass(frozen=True)
class SiteAreas:
    """A site's botanical countries: ``near``, those within the margin (entries of a mix
    are judged by these, since plants don't stop at a border), and ``home``, those the
    AOI itself meets (models added from the catalogue must be native in one of these,
    so a model native only in the south of a large area isn't added in its north)."""

    near: tuple[str, ...]
    home: tuple[str, ...]


def asset_credit() -> dict[str, str]:
    """WCVP's credit for a product whose plants were chosen by range, in the form of the
    layers' ``asset_credits`` (ADR 0088), so it reaches ``ATTRIBUTION.md``."""
    c = credit()
    return {
        "file": "ranges.json",
        "description": "natural ranges of the plants, used to choose species (ADR 0151)",
        "author": c["citation"],
        "licence": c["licence"],
        "licence_url": "https://creativecommons.org/licenses/by/4.0/",
        "source": "https://doi.org/10.48580/d4nz",
    }


def site_areas(aoi_crs84: BaseGeometry, margin_m: float = MARGIN_M) -> SiteAreas:
    """The botanical countries within ``margin_m`` of the AOI (those meeting a disc
    around its centre, of the AOI's own radius plus the margin) and those meeting the AOI
    (sorted codes)."""
    c = aoi_crs84.centroid
    aeqd = f"+proj=aeqd +lat_0={c.y} +lon_0={c.x} +datum=WGS84 +units=m"
    to_local = Transformer.from_crs("OGC:CRS84", aeqd, always_xy=True)
    local = shapely.transform(aoi_crs84, lambda xy: _tx(to_local, xy))
    reach = max(math.hypot(x, y) for x, y in local.exterior.coords) + margin_m
    disc = shapely.Point(0.0, 0.0).buffer(reach, 64)
    # a rough box first: a degree of latitude is at least 110 km
    dlat = reach / 110_000.0 + 0.5
    dlon = dlat / max(math.cos(math.radians(min(abs(c.y) + dlat, 89.0))), 0.01)
    box = shapely.box(c.x - dlon, c.y - dlat, c.x + dlon, c.y + dlat)
    near, home = set(), set()
    for code, geom in _areas():
        if not geom.intersects(box) and not _wraps(geom, c.x, dlon):
            continue
        g = shapely.make_valid(shapely.transform(geom, lambda xy: _tx(to_local, xy)))
        if g.intersects(disc):
            near.add(code)
            if g.intersects(local):
                home.add(code)
    if not home and near:  # an AOI in a gap between coarse outlines: the nearest
        home.add(min(near, key=lambda k: _dist(k, local, to_local)))
    return SiteAreas(tuple(sorted(near)), tuple(sorted(home)))


def _dist(code: str, local: BaseGeometry, to_local: Transformer) -> float:
    for k, geom in _areas():
        if k == code:
            g = shapely.make_valid(shapely.transform(geom, lambda xy: _tx(to_local, xy)))
            return float(g.distance(local))
    return math.inf


def _tx(t: Transformer, xy: object) -> object:
    import numpy as np

    a = np.asarray(xy, dtype=float)
    x, y = t.transform(a[:, 0], a[:, 1])
    return np.column_stack([x, y])


def _wraps(geom: BaseGeometry, lon: float, dlon: float) -> bool:
    """A box that crosses the antimeridian: test the other side too."""
    if lon + dlon <= 180.0 and lon - dlon >= -180.0:
        return False
    shift = -360.0 if lon > 0 else 360.0
    return bool(geom.intersects(shapely.box(lon - dlon + shift, -90, lon + dlon + shift, 90)))


@lru_cache(maxsize=1)
def _areas() -> tuple[tuple[str, BaseGeometry], ...]:
    doc = json.loads(AREAS_PATH.read_text(encoding="utf-8"))
    out = []
    for f in doc["features"]:
        g = shapely.geometry.shape(f["geometry"])
        shapely.prepare(g)
        out.append((str(f["properties"]["code"]), g))
    return tuple(out)


@dataclass(frozen=True)
class Candidate:
    """A catalogue entry that may be added: the name a mix would give it (a scientific
    name for trees, the model name for low plants), its scientific name and habitats."""

    name: str
    scientific_name: str
    habitats: frozenset[str]
    #: a short true grass (Poaceae, at most PASTURE_MAX_M tall): on open land an
    #: introduced one may be added as pasture; tall bunch grasses such as pampas may not
    grass: bool = False


@lru_cache(maxsize=2)
def candidates(kind: Kind) -> tuple[Candidate, ...]:
    """The catalogue's trees (by scientific name) or low plants (by model name), once per
    species, with a scientific name and habitats. A low plant's variants (``_flowering``,
    ``_low``) share its species and are left out: the stage that places it picks them, so
    the shortest model name stands for the species."""
    doc = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
    seen: dict[str, Candidate] = {}
    for name, e in sorted(doc["models"].items(), key=lambda kv: (len(kv[0]), kv[0])):
        sci = str(e.get("scientific_name") or "")
        habitats = frozenset(e.get("habitats") or ())
        if not sci or not habitats:
            continue
        is_tree = e.get("size") in TREE_SIZES
        if (kind == "trees") != is_tree:
            continue
        height = e.get("height_m")
        grass = e.get("family") == "Poaceae" and (
            isinstance(height, int | float) and height <= PASTURE_MAX_M
        )
        if sci in seen:
            c = seen[sci]
            seen[sci] = Candidate(c.name, sci, c.habitats | habitats, c.grass)
        else:
            seen[sci] = Candidate(sci if kind == "trees" else name, sci, habitats, grass)
    return tuple(sorted(seen.values(), key=lambda c: c.name))


@lru_cache(maxsize=1)
def _scientific() -> dict[str, str]:
    doc = json.loads(CATALOGUE_PATH.read_text(encoding="utf-8"))
    return {k: str(e.get("scientific_name") or "") for k, e in doc["models"].items()}


def town_rank(model: str, areas: SiteAreas, biome: int) -> int:
    """How well a library model suits a town tree with no species here (ADR 0151
    amendment, "Where it doesn't apply"): 2 if it or its genus grows in the region
    (native or introduced within the margin), 1 if its climate suits the biome or nothing
    is known of it, 0 if neither. The generic choice keeps the best-ranked of its models."""
    sci = _scientific().get(model, "")
    rg, genus = load().of(sci), load().genus_of(sci)
    if rg is None and genus is None:
        return 1
    near = frozenset(areas.near)
    # the genus too: the checklist misses many planted trees (radiata pine in New Zealand)
    if any(g is not None and (g.native | g.introduced) & near for g in (rg, genus)):
        return 2
    return 0 if biome and rg is not None and rg.suits(biome) is False else 1


def prefer_for_town(names: list[str], areas: SiteAreas, biome: int) -> list[str]:
    """The best-ranked of ``names`` by :func:`town_rank` (all of them on a tie)."""
    if not names:
        return names
    ranks = {n: town_rank(n, areas, biome) for n in names}
    best = max(ranks.values())
    return [n for n in names if ranks[n] == best]


@dataclass(frozen=True)
class Filtered:
    """A row after the filter: the weights to draw from, each name's route, the entries
    dropped, the row's route (``filtered``, or ``unfiltered`` when nothing fitted), and the
    catalogue species not added for want of a climate."""

    weights: dict[str, float]
    routes: dict[str, str]
    dropped: tuple[str, ...] = ()
    row_route: str = "filtered"
    no_climate: tuple[str, ...] = field(default=())


def filter_entries(
    entries: Mapping[str, float],
    *,
    kind: Kind,
    land: str,
    origin: str,
    biome: int | None,
    areas: SiteAreas,
    absent: frozenset[str] = frozenset(),
) -> Filtered:
    """A mix row's ``entries`` (taxon names for trees, model names for low plants)
    filtered by natural range, with catalogue models added (module docstring).
    ``absent``: genera naturally missing where the plant stands (:func:`gaps_at`); their
    entries are dropped and none of their models added."""
    return _filter(
        tuple(sorted(entries.items())), kind, land, origin, int(biome or 0), areas, absent
    )


@lru_cache(maxsize=4096)
def _filter(
    entries: tuple[tuple[str, float], ...],
    kind: Kind,
    land: str,
    origin: str,
    biome: int,
    areas: SiteAreas,
    absent: frozenset[str] = frozenset(),
) -> Filtered:
    r = load()
    here, home = frozenset(areas.near), frozenset(areas.home)
    strict = origin == "native"
    sci = _scientific() if kind == "low" else {}
    weights: dict[str, float] = {}
    routes: dict[str, str] = {}
    dropped: list[str] = []

    def genus(name: str) -> str:
        return (sci.get(name, "") if kind == "low" else name).split(" ")[0]

    for name, w in entries:
        rg = r.of(sci.get(name, "") if kind == "low" else name)
        if genus(name) in absent:
            dropped.append(name)
        elif rg is None:
            weights[name], routes[name] = w, "no_range"
        elif rg.native & here:
            weights[name], routes[name] = w, "in_range"
        elif not strict and rg.introduced & here:
            weights[name], routes[name] = w, "introduced"
        else:
            g = r.genus_of(sci.get(name, "") if kind == "low" else name)
            if g is not None and g.native & here and rg is not g:
                weights[name], routes[name] = w, "stand_in"  # a relative of the natives
            else:
                dropped.append(name)
    # the catalogue's models that fit here, other than the entries
    added: list[str] = []
    no_climate: list[str] = []
    named = {n for n, _ in entries} | {sci.get(n, "") for n, _ in entries}
    for c in candidates(kind):
        c_genus = c.scientific_name.split(" ")[0]
        if c.name in named or c.scientific_name in named or c_genus in named:
            continue
        if c_genus in absent:
            continue
        if land not in c.habitats:
            continue
        rg = r.of(c.scientific_name)
        if rg is None:
            continue
        native = bool(rg.native & home)
        pasture = c.grass and land in OPEN_LAND and not strict and bool(rg.introduced & home)
        if not native and not pasture:
            continue
        fits = rg.suits(biome) if biome else True
        if fits is None:
            no_climate.append(c.name)
            continue
        if not fits:
            continue
        added.append(c.name)
    total = sum(w for _, w in entries) or 1.0
    if added:
        share = (ADDED_SHARE * total if weights else total) / len(added)
        for n in added:
            weights[n], routes[n] = share, "added"
    if weights:
        return Filtered(weights, routes, tuple(dropped), "filtered", tuple(no_climate))
    # nothing fits: the row as it was, but for genera missing here (unless that is all)
    full = {n: w for n, w in entries if genus(n) not in absent} or dict(entries)
    return Filtered(full, dict.fromkeys(full, "unfiltered"), (), "unfiltered", tuple(no_climate))
