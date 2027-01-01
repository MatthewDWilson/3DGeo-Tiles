# SPDX-License-Identifier: AGPL-3.0-or-later
"""Low plants from the land map (ADR 0151, section 5): the second way the ground cover
stage chooses its models.

- **When:** ``vegetation.species_from_land`` is on and the build's style names no
  plants of its own (``groundcover.tufts.by_land``). A style that names them wins.
- **Where:** the land map's scrub, wetland and bare cells, grassland the map calls
  native, and forest as a thin understorey. Built land, cropland, water and unknown
  cells are not planted. The water edge stays a zone of its own, without drains,
  ditches, pools and the sea, and plants that grow in shallow water stand only at the
  margin of wide water.
- **What:** the ``low`` list of the plant mix for that land (model name to weight). The
  list says which plants and in what shares; how densely a land class is planted, and
  how a model is arranged, are set here.

No files are written here, and nothing is read but the land map.
"""

from __future__ import annotations

import hashlib
from collections.abc import Callable, Mapping
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import rasterio
import shapely
from rasterio.windows import from_bounds
from scipy import ndimage
from shapely.geometry.base import BaseGeometry

from three_dgeo_tiles.groundcover import place
from three_dgeo_tiles.landcover import mapping as lcm
from three_dgeo_tiles.landcover import reader as lc_reader
from three_dgeo_tiles.vegetation import mixes, ranges

#: Bump when anything here changes what is placed, so that cached layers are rebuilt.
LAND_VERSION = "11"
#: The landcover stage's output that this stage reads: its site record, which carries
#: the digests of the map and the ecoregions, and the country. The map's band of land
#: classes.
SITE_OUTPUT = "site"
LAND_BAND = "land"
ORIGIN_BAND = "origin"
BARE = "bare"
#: Land classes planted only where the map gives one of these origins. Grassland of
#: unknown origin is mostly grazed pasture, and tufts scattered on a paddock look worse
#: than plain ground: it is planted only where a source says it is native.
ORIGIN_NEEDED: dict[str, tuple[str, ...]] = {"grassland": ("native",)}
#: The exception (the owner, hub #65, 31 December 2026): in the grassland biomes
#: (tropical, temperate and montane grasslands) grassland of unknown origin is planted
#: too, from the grasses whose range takes in the site. It is a zone of its own
#: (``GRASS_UNKNOWN``), because it is mostly pasture: it is planted more thinly
#: (``PASTURE_COVER``, an estimate) and it yields to every other plant when the site's
#: limit is reached (:func:`yields`). Its features are grassland features.
GRASS_BIOMES = frozenset({7, 8, 10})
GRASS_UNKNOWN = "grassland_unknown"
GRASSLAND = "grassland"
PASTURE_COVER = 0.3
#: A site that touches several ecoregions is planted part by part, each from its own
#: mixes. The zone of a land class in the ecoregion ``e`` is keyed ``<land>@<e>``; a
#: site in one ecoregion keeps the plain land class as its key.
ZONE_SEP = "@"
#: An ecoregion with less than this share of the site is planted as the largest one.
MIN_PART_SHARE = 0.02
#: The margin of wide water: a zone beside the water edge for the plants that grow in
#: shallow water. Not a land class; a feature id carries it as the edge's is carried.
WATER_MARGIN = "water_margin"
#: Models that stand only there (raupō and kuawa grow in shallow water, not on a bank).
EMERGENT = frozenset({"kuawa", "raupo"})
#: Water at least this wide has a margin, this far out from its edge (estimates).
WIDE_WATER_M = 5.0
MARGIN_M = 2.0
#: Water classes that are kept clear: no plant stands beside them. Drains and ditches
#: are mown or cleared; pools, fountains and treatment ponds are built.
KEPT_CLEAR = frozenset(
    {"ditch", "drain", "fountain", "reflecting_pool", "swimming_pool", "wastewater"}
)
#: The land classes that are planted, each with the share of its lattice cells that hold
#: a plant when the mix's weights add to one. Forest is an understorey: under half of
#: the floor, which is in shade (0.2 before PR #542; the owner found that too thin).
COVER: dict[str, float] = {
    "bare": 0.15,
    "forest": 0.45,
    "grassland": 0.7,
    "scrub": 0.6,
    "wetland": 0.7,
}
#: How a model is arranged, by its size in the library: (clump, spacing in metres).
FORM: dict[str, tuple[str, float]] = {"tall": ("group", 2.5), "": ("drift", 0.8)}
#: Models arranged otherwise. Pūrei is a tussock 1.4 m across that stands at the water's
#: edge: wider apart than a drift of grass, closer than a tall model's groups.
#: The ferns of the forest floor (the flora agent's values): a bracken model is a patch
#: of fronds about 2 m across, a crown fern one plant that stands in groups.
FORM_OF: dict[str, tuple[str, float]] = {
    "purei": ("drift", 1.5),
    "bracken": ("drift", 2.0),
    "crown_fern": ("group", 1.0),
    # The forest-floor plants: about one plant's width apart (twice the radius the flora
    # agent gives). Plants that spread as a carpet or thicket are drifts, the others
    # stand in groups.
    "bilberry": ("drift", 0.6),
    "bramble": ("drift", 2.4),
    "cottongrass": ("drift", 0.6),
    "prayer_plant": ("drift", 1.4),
    "sword_fern": ("group", 1.4),
    "understorey_palm": ("group", 2.0),
    "vegetable_fern": ("drift", 1.8),
    "wild_coffee": ("group", 1.2),
    "woodland_sedge": ("drift", 1.0),
}
#: Mapped land uses that are mown, grazed, cropped, paved or built on. The land map can
#: call such ground grassland (a lawn, a playing field), and knee-high grass there would
#: be wrong, so the land route plants none of it.
KEPT_SHORT = frozenset(
    {
        "aerodrome", "airfield", "allotments", "brownfield", "bunker", "cemetery", "college",
        "commercial", "construction", "dog_park", "driving_range", "fairway", "farmland",
        "farmyard", "garden", "golf_course", "grass", "green", "hospital", "industrial",
        "kindergarten", "landfill", "military", "orchard", "park", "parking", "pitch",
        "plant_nursery", "playground", "quarry", "railway", "recreation_ground",
        "residential", "retail", "school", "sports_centre", "stadium", "tee", "track",
        "university", "village_green", "vineyard",
    }
)  # fmt: skip
#: Bare land is planted only this near the mapped sea: the mixes' bare plants are dune
#: plants, and the map's bare class is also riverbed, quarry and rock.
SEA_REACH_M = 500.0
#: Water classes and subtypes that are the sea.
SEA_NAMES = frozenset({"bay", "ocean", "sea", "strait"})
#: The share of a model's plants that take its flowering form, where the style sets none
#: (an estimate; raupō's is the flora agent's).
FLOWERING: dict[str, float] = {"raupo": 0.4}
#: A map cell's polygon is grown by this before the cells of a class are joined, so that
#: cells touching at a corner make one zone. Far below a cell's size.
JOIN_M = 0.01


def switch(config: Mapping[str, Any]) -> bool:
    """The ADR 0151 switch: ``vegetation.species_from_land``."""
    return bool((config.get("vegetation") or {}).get("species_from_land", False))


def style_names_plants(spec: Mapping[str, Any] | None) -> bool:
    """Whether a style's ``groundcover`` section lists plants for any land."""
    return bool(((spec or {}).get("tufts") or {}).get("by_land"))


def active(config: Mapping[str, Any], spec: Mapping[str, Any] | None) -> bool:
    """Whether the stage takes its plants from the land map."""
    return switch(config) and not style_names_plants(spec)


def entries(
    low: Mapping[str, float], sizes: Mapping[str, str], cover: float
) -> tuple[list[dict[str, Any]], list[str]]:
    """A mix's ``low`` list as placement entries, in name order, and the names left out
    because the stage has no such model. ``sizes``: the known models and their size
    (``tall`` or empty). The weights are shares: they are scaled to add to ``cover``."""
    known = {n: float(w) for n, w in low.items() if n in sizes and float(w) > 0}
    unknown = sorted(n for n in low if n not in sizes)
    total = sum(known.values())
    out = []
    for name in sorted(known):
        clump, spacing = FORM_OF.get(name) or FORM.get(sizes[name], FORM[""])
        out.append(
            {
                "model": name,
                "weight": round(cover * known[name] / total, 6),
                "spacing_m": spacing,
                "clump": clump,
            }
        )
    return out, unknown


def by_land(
    lows: Mapping[str, Mapping[str, float]], sizes: Mapping[str, str]
) -> tuple[dict[str, list[dict[str, Any]]], dict[str, list[str]]]:
    """``by_land`` for the placement, from the ``low`` list of each land class's mix
    (and of the water edge, when there is one). Returns it with the unknown model names
    of each class. A class that is not planted, or has no known model, is left out."""
    out: dict[str, list[dict[str, Any]]] = {}
    unknown: dict[str, list[str]] = {}
    for land in sorted(lows):
        if land == place.WATER_EDGE:
            # the shallow-water plants to the margin of wide water, the others to the edge
            low = lows[land]
            parts = {
                WATER_MARGIN: {n: w for n, w in low.items() if n in EMERGENT},
                place.WATER_EDGE: {n: w for n, w in low.items() if n not in EMERGENT},
            }
        elif land in COVER:
            parts = {land: dict(lows[land])}
        else:
            continue
        for key in sorted(parts):
            es, missing = entries(
                parts[key], sizes, 1.0 if land == place.WATER_EDGE else COVER[land]
            )
            if missing:
                unknown[key] = missing
            if es:
                out[key] = es
    return out, unknown


def read_zones(path: Path, wanted: set[str] | frozenset[str]) -> dict[str, BaseGeometry]:
    """The ground of each wanted land class, as the union of its map cells, in the map's
    CRS (the processing CRS). A class with no cell is left out. The codes are read
    through the land map's reader, at the centre of every cell."""
    import rasterio
    from rasterio import features

    with rasterio.open(path) as src:
        transform, height, width = src.transform, src.height, src.width
        if src.count < len(lc_reader.BANDS):
            raise ValueError(f"{path.name}: not a land map ({src.count} bands)")
    cols, rows = np.meshgrid(np.arange(width), np.arange(height))
    xs, ys = rasterio.transform.xy(transform, rows.ravel(), cols.ravel())
    codes = lc_reader.Site(country=None, map_path=path).properties_at(xs, ys)
    grid = codes[LAND_BAND].reshape(height, width)
    origin = codes[ORIGIN_BAND].reshape(height, width)
    names = lcm.PROPERTIES[LAND_BAND]
    origins = lcm.PROPERTIES[ORIGIN_BAND]
    zones: dict[str, BaseGeometry] = {}

    def ground(mask: npt.NDArray[np.bool_]) -> BaseGeometry:
        parts = [
            shapely.geometry.shape(g).buffer(JOIN_M)
            for g, v in features.shapes(mask.astype(np.uint8), mask=mask, transform=transform)
            if v
        ]
        return shapely.union_all(parts)

    for code, name in enumerate(names):
        if name not in wanted:
            continue
        mask = grid == code
        if name in ORIGIN_NEEDED:
            mask &= np.isin(origin, [origins.index(o) for o in ORIGIN_NEEDED[name]])
        if not mask.any():
            continue
        zones[name] = ground(mask)
    if GRASS_UNKNOWN in wanted and GRASSLAND in names and "unknown" in origins:
        mask = (grid == names.index(GRASSLAND)) & (origin == origins.index("unknown"))
        if mask.any():
            zones[GRASS_UNKNOWN] = ground(mask)
    return zones


def wide_part(area: BaseGeometry) -> BaseGeometry:
    """The part of a water area at least ``WIDE_WATER_M`` across (a narrow reach of a
    river is dropped, a pond or a wide reach kept)."""
    half = WIDE_WATER_M / 2
    return area.buffer(-half).buffer(half)


def is_sea(row: Mapping[str, Any]) -> bool:
    """Whether a water feature is the sea: salt water, or classed as ocean or sea."""
    return bool(row.get("is_salt")) or bool(
        {str(row.get("class")), str(row.get("subtype"))} & SEA_NAMES
    )


def has_planted_edge(row: Mapping[str, Any]) -> bool:
    """Whether plants may stand beside a water feature: not beside the classes that are
    kept clear, and not beside the sea, because the edge plants are freshwater plants."""
    return str(row.get("class")) not in KEPT_CLEAR and not is_sea(row)


def zones(
    path: Path,
    wanted: set[str] | frozenset[str],
    aoi: BaseGeometry,
    water: BaseGeometry,
    blocked: BaseGeometry,
    water_edge_m: float,
    sea: BaseGeometry | None = None,
    kept_short: BaseGeometry | None = None,
    edge_water: BaseGeometry | None = None,
    wide_water: BaseGeometry | None = None,
) -> dict[str, BaseGeometry]:
    """For each wanted key, the ground its plants may stand on, inside the AOI. As with
    mapped land (ADR 0135), the water edge comes first: land beside water is not also
    planted as its class. Bare land is planted only within ``SEA_REACH_M`` of ``sea``
    (nowhere when there is none). ``kept_short``: mapped land that no land class is
    planted on (lawns, fields, yards); the water edge inside it still is.

    ``water`` is all mapped water. ``edge_water`` is the water that has a planted edge
    (default: all of it; the stage leaves out the kept-clear classes, the sea), and ``wide_water``
    the water wide enough for a margin of shallow-water plants (default: none). The
    margin is not also planted as the edge."""
    out: dict[str, BaseGeometry] = {}
    edge: BaseGeometry = shapely.Polygon()
    beside = water if edge_water is None else edge_water
    margin: BaseGeometry = shapely.Polygon()
    if WATER_MARGIN in wanted and wide_water is not None and not wide_water.is_empty:
        margin = shapely.intersection(wide_water.buffer(MARGIN_M), aoi)
        out[WATER_MARGIN] = shapely.difference(margin, blocked)
    if place.WATER_EDGE in wanted and not beside.is_empty:
        edge = shapely.intersection(beside.buffer(water_edge_m), aoi)
        out[place.WATER_EDGE] = shapely.difference(edge, shapely.union_all([blocked, margin]))
    edge = shapely.union_all([edge, margin])
    taken = shapely.union_all([blocked, edge, *([] if kept_short is None else [kept_short])])
    for land, ground in sorted(read_zones(path, wanted).items()):
        if land == BARE:
            if sea is None or sea.is_empty:
                continue
            ground = shapely.intersection(ground, sea.buffer(SEA_REACH_M))
        out[land] = shapely.difference(shapely.intersection(ground, aoi), taken)
    return out


#: The land class whose plants are an understorey: they stand only under or beside trees.
FOREST = "forest"
#: A surface this far above the ground is a tree crown (buildings are kept clear anyway).
CANOPY_MIN_M = 3.0
#: How far from a crown's edge an understorey plant may still stand.
CANOPY_REACH_M = 2.0


def under_canopy(
    x: npt.NDArray[np.float64], y: npt.NDArray[np.float64], dsm: Path, dem: Path
) -> npt.NDArray[np.bool_]:
    """Which points stand under a tree crown or within ``CANOPY_REACH_M`` of one: where
    the surface model is at least ``CANOPY_MIN_M`` above the ground. The land map's
    forest cells are coarse (10 m to 100 m) and take in clearings, verges and paddock
    edges, and a fern in an open paddock is wrong. Where either model has no value (a
    hole, or off its grid) nothing is known, and the point stays, as it does at a site
    without a surface model."""
    if not len(x):
        return np.zeros(0, dtype=bool)
    pad = CANOPY_REACH_M + 2.0
    box = (float(x.min()) - pad, float(y.min()) - pad, float(x.max()) + pad, float(y.max()) + pad)
    with rasterio.open(dsm) as top, rasterio.open(dem) as ground:
        win = from_bounds(*box, transform=top.transform).round_offsets().round_lengths()
        tf = top.window_transform(win)
        surface = top.read(1, window=win, boundless=True, fill_value=np.nan, out_dtype="float64")
        if top.nodata is not None:
            surface[surface == top.nodata] = np.nan
        gwin = from_bounds(*rasterio.windows.bounds(win, top.transform), transform=ground.transform)
        earth = ground.read(
            1, window=gwin, boundless=True, fill_value=np.nan, out_dtype="float64",
            out_shape=surface.shape,
        )  # fmt: skip
        if ground.nodata is not None:
            earth[earth == ground.nodata] = np.nan
    above = surface - earth
    tall = np.nan_to_num(above, nan=0.0) >= CANOPY_MIN_M
    cells = max(1, round(CANOPY_REACH_M / abs(tf.a)))
    near = ndimage.binary_dilation(tall, iterations=cells) | np.isnan(above)
    col = np.floor((x - tf.c) / tf.a).astype(np.int64)
    row = np.floor((y - tf.f) / tf.e).astype(np.int64)
    inside = (row >= 0) & (row < near.shape[0]) & (col >= 0) & (col < near.shape[1])
    out = np.ones(len(x), dtype=bool)
    out[inside] = near[row[inside], col[inside]]
    return out


def site_lows(
    lookup: Callable[[str], Any], lands: tuple[str, ...]
) -> tuple[dict[str, dict[str, float]], dict[str, str]]:
    """The ``low`` list for each land class, from ``lookup(land)`` (a plant mix or
    None), and the id of the mix it came from. Classes without a mix, or whose mix has
    no low plants, are left out."""
    lows: dict[str, dict[str, float]] = {}
    ids: dict[str, str] = {}
    for land in lands:
        mix = lookup(land)
        low = dict(getattr(mix, "low", None) or {})
        if low:
            lows[land] = low
            ids[land] = str(getattr(mix, "id", ""))
    return lows, ids


def map_roles() -> tuple[str, ...]:
    """The lock roles of the sources the land map is made from."""
    from three_dgeo_tiles.landcover.stage import GRID_ROLES

    return tuple(role for role, _ in GRID_ROLES)


def mixes_digest() -> str:
    """A digest of the plant mixes' files (their code and tables), for the fingerprint."""
    h = hashlib.sha256()
    root = Path(str(mixes.__file__)).parent
    for f in sorted(p for p in root.rglob("*") if p.is_file() and "__pycache__" not in p.parts):
        h.update(f.relative_to(root).as_posix().encode())
        h.update(f.read_bytes())
    return h.hexdigest()


def open_site(landcover: Any) -> lc_reader.Site | None:
    """The landcover stage's site (its map, ecoregions and country), or None: the stage
    was off or found no source."""
    return lc_reader.open_site(landcover)


def zone_class(key: str) -> str:
    """A zone key without its ecoregion (``forest@123`` -> ``forest``)."""
    return key.split(ZONE_SEP, 1)[0]


def base_land(key: str) -> str:
    """The land class of a zone key, which names its features: the zone's class, with
    grassland of unknown origin as grassland."""
    cls = zone_class(key)
    return GRASSLAND if cls == GRASS_UNKNOWN else cls


def yields(key: str) -> bool:
    """Whether a zone's plants give way to every other zone's at the site's limit."""
    return zone_class(key) == GRASS_UNKNOWN


def pasture(
    lows: Mapping[str, Mapping[str, float]], sizes: Mapping[str, str], biome: int | None
) -> list[dict[str, Any]]:
    """The placement entries for grassland of unknown origin: the grassland list at
    ``PASTURE_COVER``, in a grassland biome; none elsewhere."""
    if biome not in GRASS_BIOMES or GRASSLAND not in lows:
        return []
    return entries(lows[GRASSLAND], sizes, PASTURE_COVER)[0]


@dataclass(frozen=True)
class Part:
    """The part of a site in one ecoregion: its id, its biome, and its ground (None:
    the whole site). ``suffix`` is what its zone keys end with."""

    eco_id: int | None
    biome: int | None
    ground: BaseGeometry | None = None

    @property
    def suffix(self) -> str:
        return "" if self.ground is None else f"{ZONE_SEP}{self.eco_id}"


def site_parts(site: Any, aoi: BaseGeometry) -> list[Part]:
    """The site's parts by ecoregion, largest first. One part, with no ground of its
    own, when the site lies in one ecoregion (or every other takes less than
    ``MIN_PART_SHARE`` of it): the ecoregion at the site's centre, as before there were
    parts. Otherwise one part for each ecoregion with that share; ground in a smaller
    one, or in none, goes to the largest. Where ecoregions overlap the first listed
    wins, as in the land map's reader."""
    centre = aoi.centroid
    eco, biome = site.ecoregion_at(np.array([centre.x]), np.array([centre.y]))
    whole = Part(int(eco[0]) or None, int(biome[0]) or None)
    found: list[tuple[float, int, int, BaseGeometry]] = []
    taken: list[BaseGeometry] = []
    for geom, props in site.ecoregions:
        g = shapely.intersection(geom, aoi)
        if taken:
            g = shapely.difference(g, shapely.union_all(taken))
        taken.append(geom)
        if g.area >= MIN_PART_SHARE * aoi.area:
            found.append((float(g.area), int(props["eco_id"]), int(props["biome"]), g))
    if len(found) < 2:
        return [whole]
    found.sort(key=lambda f: (-f[0], f[1]))
    rest = shapely.union_all([f[3] for f in found[1:]])
    out = [Part(found[0][1], found[0][2] or None, shapely.difference(aoi, rest))]
    out += [Part(e, b or None, g) for _, e, b, g in found[1:]]
    return out


def split_zones(zones: Mapping[str, BaseGeometry], parts: list[Part]) -> dict[str, BaseGeometry]:
    """The zones of :func:`zones` by part. Grassland of unknown origin
    (``GRASS_UNKNOWN``) is kept only in the parts in a grassland biome. With one part
    the keys stay as they are."""
    out: dict[str, BaseGeometry] = {}
    for part in parts:
        for land, zone in zones.items():
            if land == GRASS_UNKNOWN and part.biome not in GRASS_BIOMES:
                continue
            if part.ground is not None:
                zone = shapely.intersection(zone, part.ground)
            if not zone.is_empty:
                out[f"{land}{part.suffix}"] = zone
    return out


def ranged(low: Mapping[str, float], land: str, biome: int | None, areas: Any) -> Any:
    """A mix row's ``low`` list filtered by natural range (the shared filter of the
    plant library, ADR 0151 amendment of 1 January 2027): entries out of range are
    dropped, and in-range models of the land's habitat are added. Low plants have no
    origin of their own, so the origin asked for is unknown: on grassland that lets
    introduced pasture grasses in, and on forest, scrub and wetland the additions stay
    native. The water edge is asked as wetland."""
    return ranges.filter_entries(
        low,
        kind="low",
        land="wetland" if land == place.WATER_EDGE else land,
        origin="unknown",
        biome=biome,
        areas=areas,
    )


def mix_lookup(site: Any, x: float, y: float) -> Callable[[str], Any]:
    """``land class -> plant mix`` for a site, chosen at one point (its centre) in the
    order ecoregion, country, biome (the biome's row for the ecoregion's realm). Low
    plants have no origin of their own yet, so the mix for an unknown origin is asked
    for, which is the native one. The water edge takes the wetland mix."""
    eco, biome = site.ecoregion_at(np.array([x]), np.array([y]))
    return mix_lookup_for(site, int(eco[0]) or None, int(biome[0]) or None)


def mix_lookup_for(site: Any, eco_id: int | None, biome_id: int | None) -> Callable[[str], Any]:
    """:func:`mix_lookup` for a known ecoregion and biome (a part of a site)."""
    realm = site.realm_of(eco_id) if eco_id is not None else None
    table = mixes.load()

    def pick(land: str) -> Any:
        return table.pick(
            land="wetland" if land == place.WATER_EDGE else land,
            origin="unknown",
            leaf_type="unknown",
            eco_id=eco_id,
            country=site.country,
            biome=biome_id,
            realm=realm,
        )

    return pick
