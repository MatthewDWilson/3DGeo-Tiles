# SPDX-License-Identifier: AGPL-3.0-or-later
"""Companion layer (plan §5.6): field dictionary, optional GeoPackage, product join check.

``metadata/features.parquet`` (GeoParquet, EPSG:2193) holds one row per ``feature_id``
across every feature layer. :data:`FIELDS` documents every column; a test fails when a
stage adds a column without documenting it here. :func:`check_product` is the
product-wide integrity check used by QA and by publish: every tileset URI resolves,
every GLB parses, and the GLB feature IDs equal the companion IDs (terrain has none).
"""

from __future__ import annotations

import json
from collections import Counter
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import pyarrow.parquet as pq

from three_dgeo_tiles import crs

TERRAIN_PREFIX = "terrain:"

#: column -> (type, applies to, description). ``*`` means every feature type.
FIELDS: dict[str, tuple[str, str, str]] = {
    # identity and the §5.4 property-table columns
    "feature_id": ("string", "*", "Stable feature ID (§5.5); join key to the tile metadata."),
    "feature_type": ("string", "*", "building, road, water, tree or canopy."),
    "name": ("string", "building, road, water", "Display name from the source, if any."),
    "class": ("string", "*", "Source class (Overture class; tree archetype for trees)."),
    "subtype": ("string", "road, water", "Source subtype (Overture)."),
    "source_provider": ("string", "*", "Provider of the geometry (overture, lidar collection)."),
    "source_record_id": ("string", "*", "ID of the source record (Overture id, LiDAR source)."),
    "height_m": ("float64", "building, tree, canopy", "Feature height above ground, metres."),
    "height_confidence": ("float64", "building, tree, canopy, water", "0–1 confidence."),
    "height_source": (
        "string",
        "building, tree, canopy",
        "lidar_roofer, lidar_percentile, dsm, overture, osm, default, not_observed, "
        "official, procedural or model (measured on a modelled source, ADR 0108).",
    ),
    "lod": ("string", "*", "Level of detail delivered (LoD1, LoD1.2, LoD2.2, ...)."),
    "reconstruction_method": ("string", "*", "How the geometry was made, in words."),
    "synthetic_appearance": ("int8", "*", "1 when colour/material is generated, not observed."),
    "style_profile": ("string", "*", "Style profile used, `<id>@<version>` (§5.10)."),
    # ADR 0150 §3: derived from the fields above by three_dgeo_tiles.evidence
    "evidence_position": ("string", "*", "observed, modelled or invented: where it is."),
    "evidence_shape": ("string", "*", "observed, modelled or invented: its outline or form."),
    "evidence_height": ("string", "*", "observed, modelled or invented: its height."),
    "evidence_appearance": (
        "string",
        "*",
        "observed, modelled or invented: its colour and material.",
    ),
    # geometry and placement
    "geometry": (
        "geometry",
        "*",
        "2D footprint, surface polygon, or trunk point, EPSG:2193 (NZTM2000).",
    ),
    "tile_ids": ("list<string>", "*", "Tiles whose content holds this feature."),
    "area_m2": ("float64", "*", "Plan area (crown area for trees), m²."),
    "vertical_datum": ("string", "*", "EPSG:7839 (NZVD2016) for every *_elev_* column."),
    "ground_elev_m": ("float64", "building, tree, canopy", "Ground elevation (NZVD2016)."),
    "base_elev_m": ("float64", "building, tree, canopy", "Mesh base elevation (NZVD2016)."),
    "roof_elev_max_m": ("float64", "building", "Highest roof point (NZVD2016)."),
    "roof_elev_at_point_m": ("float64", "building", "Roof height at a representative point."),
    "surface_elev_at_point_m": (
        "float64",
        "road, water, tree",
        "Rendered surface height at a representative point (tree: crown top).",
    ),
    "top_elev_m": ("float64", "tree, canopy", "Top of crown or canopy (NZVD2016)."),
    # source and provenance
    "source_release": ("string", "building, road, water", "Source release (Overture release)."),
    "source_properties": ("string", "building, road, water", "Original record as JSON."),
    "licence_refs": ("string", "*", "Source IDs whose licence applies (see ATTRIBUTION.md)."),
    "reconstruction_params": ("string", "*", "Parameters used, as JSON."),
    "algorithm_version": ("string", "*", "`<stage>@<ALGORITHM_VERSION>` that produced it."),
    "fallback_reason": ("string", "*", "Why a fallback was used; empty when none."),
    "style_seed": ("string", "building, tree", "§5.10 seed (decimal) for generated choices."),
    "style_choices": ("string", "building, road, water, tree", "Generated choices, JSON."),
    # buildings
    "roof_colour": ("string", "building", "Roof colour used, `#rrggbb`."),
    "roof_colour_observed": ("bool", "building", "True when sampled from the orthophoto."),
    "roof_dsm_median_abs_m": ("float64", "building", "Median |roof − DSM| inside footprint."),
    "base_gap_max_m": ("float64", "building", "Largest gap between wall base and terrain."),
    # roads
    "width_m": (
        "float64",
        "road",
        "Carriageway width used for the buffer: mapped (OSM/Overture), else measured from "
        "the ground model (ADR 0128), else the style's class width.",
    ),
    "road_surface": ("string", "road", "Source surface tag (paved, unpaved, ...)."),
    "structure": (
        "string",
        "road",
        "'bridge' when part of the segment is built as a bridge deck, else empty.",
    ),
    "deck_length_m": ("float64", "road", "Length of the segment's bridge-deck parts (m)."),
    "deck_height_max_m": (
        "float64",
        "road",
        "Highest deck point above the DEM (m), from the LiDAR DSM profile.",
    ),
    "deck_profile_source": (
        "string",
        "road",
        "dsm_median (profile measured on the LiDAR DSM), fallback (no DSM: flat deck) or"
        " rail_profile (a railway deck on its grade-limited rail profile, ADR 0024).",
    ),
    "deck_parts": (
        "string",
        "road",
        "JSON list of bridge-deck parts: from/to (fractions of the segment), length_m, "
        "height_max_m, mid [x, y, z NZVD2016], bearing_deg, source, grade_clipped_share, "
        "end_step_m (deck end above the DEM), extended_m (ends moved to the abutments).",
    ),
    "tunnel_skipped_m": ("float64", "road", "Length of tunnel parts not built (m)."),
    # water
    "water_level_m": ("float64", "water", "Water level (NZVD2016)."),
    "level_source": (
        "string",
        "water",
        "lidar_class9_median, dem_p5, dem_drape (a channel from a water line, ADR 0023), "
        "or dry_bed (measured dry: an opaque bed, no water level; ADR 0066).",
    ),
    "class9_points": ("int64", "water", "LiDAR class-9 points inside the polygon."),
    "confidence_level": ("float64", "water", "0–1 confidence in the water level."),
    "terrain_above_share": ("float64", "water", "Share of the surface where terrain > level."),
    "draped_vertex_share": ("float64", "water", "Share of vertices lifted onto the terrain."),
    "is_intermittent": ("bool", "water", "Source flag."),
    # barriers (ADR 0038)
    "length_m": ("float64", "barrier", "Length of the line inside the AOI (m)."),
    "barrier_role": (
        "string",
        "barrier",
        "mapped (an OSM barrier), or a rule line of a plot: front, side or edge.",
    ),
    "hedge_evidence_share": (
        "float64",
        "barrier",
        "Share of samples along a rule line where the photo is green and the nDSM is"
        " 0.6-3.5 m (a hedge at 0.6 or more).",
    ),
    # vegetation
    "crown_radius_m": ("float64", "tree", "Crown radius from the watershed region."),
    "crown_area_m2": ("float64", "tree", "Crown area from the watershed region, m²."),
    # ADR 0150 part 2
    "species_source": (
        "string",
        "tree",
        "Where the species came from: user, recorded, city, local_land_cover,"
        " global_land_cover or generic.",
    ),
    "model_name": (
        "string",
        "tree",
        "The library model drawn in the detail tiles; null where the tree has none (a"
        " build without instancing, or an archetype with no detail model).",
    ),
    "model_version": ("string", "tree", "The model's version in the pinned 3DGeo-Flora release."),
    "model_sha256": (
        "string",
        "tree",
        "The model's digest (model_sha256, ADR 0149); empty for a model not yet released."
        " Not in the tile tables: the manifest's models list maps name and version to it.",
    ),
}


def fields_markdown() -> str:
    lines = [
        "# Companion layer fields",
        "",
        "`metadata/features.parquet`: GeoParquet, EPSG:2193, one row per `feature_id`"
        " (plan §5.6). Elevations are NZVD2016 (EPSG:7839) metres. Columns that do not"
        " apply to a feature type are null.",
        "",
        "| Column | Type | Feature types | Description |",
        "|---|---|---|---|",
    ]
    for name, (typ, applies, desc) in FIELDS.items():
        lines.append(f"| `{name}` | {typ} | {applies} | {desc} |")
    text = "\n".join(lines) + "\n"
    # The descriptions name the NZ CRS; other regions get theirs (ADR 0039).
    reg = crs.region()
    for nz, here in (
        (crs.NZTM, reg.horizontal_crs),
        ("NZTM2000", reg.horizontal_name),
        (crs.NZVD2016, reg.vertical_crs),
        ("NZVD2016", reg.vertical_name),
    ):
        text = text.replace(nz, here)
    return text


def undocumented(columns: list[str]) -> list[str]:
    return sorted(c for c in columns if c not in FIELDS)


def write_gpkg(parquet: Path, dest: Path) -> None:
    """GeoPackage copy of the companion layer; list columns become JSON strings."""
    import geopandas as gpd

    df = gpd.read_parquet(parquet)
    for col in df.columns:
        if col != "geometry" and df[col].map(lambda v: isinstance(v, list | tuple)).any():
            df[col] = df[col].map(lambda v: json.dumps(list(v)) if v is not None else None)
    tmp = dest.with_suffix(".tmp.gpkg")
    tmp.unlink(missing_ok=True)
    df.to_file(tmp, driver="GPKG", layer="features", engine="pyogrio")
    tmp.replace(dest)


@dataclass
class ProductCheck:
    tilesets: int = 0
    glbs: int = 0
    glb_bytes: dict[str, int] = field(default_factory=dict)  # rel path -> bytes
    missing_uris: list[str] = field(default_factory=list)
    unreadable_glbs: list[str] = field(default_factory=list)
    glb_ids: Counter[str] = field(default_factory=Counter)
    companion_ids: int = 0
    duplicate_companion_ids: int = 0
    not_in_companion: list[str] = field(default_factory=list)
    not_in_tiles: list[str] = field(default_factory=list)
    undocumented_fields: list[str] = field(default_factory=list)
    tile_ids_mismatch: int = 0

    @property
    def ok(self) -> bool:
        return not (
            self.missing_uris
            or self.unreadable_glbs
            or self.not_in_companion
            or self.not_in_tiles
            or self.duplicate_companion_ids
            or self.tile_ids_mismatch
        )

    def summary(self) -> dict[str, Any]:
        return {
            "ok": self.ok,
            "tilesets": self.tilesets,
            "glbs": self.glbs,
            "missing_uris": self.missing_uris[:20],
            "missing_uri_count": len(self.missing_uris),
            "unreadable_glbs": self.unreadable_glbs[:20],
            "unreadable_glb_count": len(self.unreadable_glbs),
            "glb_feature_ids": len(self.glb_ids),
            "companion_ids": self.companion_ids,
            "duplicate_companion_ids": self.duplicate_companion_ids,
            "not_in_companion": self.not_in_companion[:20],
            "not_in_companion_count": len(self.not_in_companion),
            "not_in_tiles": self.not_in_tiles[:20],
            "not_in_tiles_count": len(self.not_in_tiles),
            "tile_ids_mismatch": self.tile_ids_mismatch,
            "undocumented_fields": self.undocumented_fields,
        }


def _grid_id(product: Path) -> str:
    """The product's grid ID from its manifest (``nztm-q`` for products without one)."""
    manifest = product / "manifest.json"
    if manifest.is_file():
        grid = json.loads(manifest.read_text(encoding="utf-8")).get("grid") or {}
        if grid.get("id"):
            return str(grid["id"])
    return "nztm-q"


def _tile_id(product: Path, glb: Path, grid_id: str = "nztm-q") -> str | None:
    """``layers/<layer>/tiles/<level>/<ix>_<iy>.glb`` -> ``<grid>/<level>/<ix>/<iy>``."""
    rel = glb.relative_to(product)
    if len(rel.parts) != 5 or rel.parts[2] != "tiles":
        return None
    ix, iy = rel.name.split(".")[0].split("_")  # detail tiles: <ix>_<iy>.<part>.glb
    return f"{grid_id}/{rel.parts[3]}/{ix}/{iy}"


def _external_files(glb: Path) -> list[tuple[Path, int]] | None:
    """The library files an instanced detail GLB links to (ADR 0082), as (file, least
    size): its model buffers and its textures. None for a self-contained GLB."""
    import struct

    data = glb.read_bytes()
    (n,) = struct.unpack("<I", data[12:16])
    doc = json.loads(data[20 : 20 + n])
    ext = [(glb.parent / b["uri"], int(b["byteLength"])) for b in doc["buffers"] if "uri" in b]
    ext += [(glb.parent / i["uri"], 1) for i in doc.get("images", ()) if "uri" in i]
    return ext or None


def _walk_tileset(path: Path, check: ProductCheck, product: Path, glbs: set[Path]) -> None:
    check.tilesets += 1
    doc = json.loads(path.read_text(encoding="utf-8"))
    stack = [doc["root"]]
    while stack:
        node = stack.pop()
        stack.extend(node.get("children", []))
        contents = list(node.get("contents", []))
        if "content" in node:
            contents.append(node["content"])
        for c in contents:
            target = (path.parent / c["uri"]).resolve()
            if not target.is_file():
                check.missing_uris.append(str(target.relative_to(product.resolve())))
            elif target.suffix == ".json":
                _walk_tileset(target, check, product, glbs)
            else:
                glbs.add(target)


def check_product(product: Path) -> ProductCheck:
    """Integrity and join check over a product dir (§5.6, POC acceptance 2 and 5)."""
    from three_dgeo_tiles.gltf.reader import read_glb, read_property_table

    check = ProductCheck()
    glbs: set[Path] = set()
    _walk_tileset(product / "tileset.json", check, product, glbs)
    by_tile: dict[str, set[str]] = {}
    root = product.resolve()
    grid_id = _grid_id(root)
    for glb in sorted(glbs):
        rel = str(glb.relative_to(root))
        check.glbs += 1
        check.glb_bytes[rel] = glb.stat().st_size
        try:
            external = _external_files(glb)
            if external is None:
                read_glb(glb)  # parses every primitive and accessor
            elif any(not f.is_file() or f.stat().st_size < n for f, n in external):
                raise ValueError("external model or texture missing or short")
            table = read_property_table(glb)
        except Exception:  # any parse failure is reported, never raised
            check.unreadable_glbs.append(rel)
            continue
        # Terrain tiles carry one ``terrain:<tile>`` ID each; the plan excludes them.
        ids = [i for i in table.get("feature_id", []) if not str(i).startswith(TERRAIN_PREFIX)]
        check.glb_ids.update(ids)
        tid = _tile_id(root, glb, grid_id)
        if tid is not None:
            for fid in ids:
                by_tile.setdefault(fid, set()).add(tid)
    comp_path = product / "metadata" / "features.parquet"
    if comp_path.is_file():
        t = pq.read_table(comp_path, columns=["feature_id", "tile_ids"])
        ids = t.column("feature_id").to_pylist()
        check.companion_ids = len(ids)
        check.duplicate_companion_ids = len(ids) - len(set(ids))
        comp = set(ids)
        check.not_in_companion = sorted(set(check.glb_ids) - comp)
        check.not_in_tiles = sorted(comp - set(check.glb_ids))
        for fid, tiles in zip(ids, t.column("tile_ids").to_pylist(), strict=True):
            if fid in by_tile and set(tiles or []) != by_tile[fid]:
                check.tile_ids_mismatch += 1
        check.undocumented_fields = undocumented(pq.read_schema(comp_path).names)
    elif check.glb_ids:
        check.not_in_companion = sorted(check.glb_ids)
    return check
