# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``tiles`` stage (plan §5.6, §5.8): assemble the product directory.

Collects each mesh stage's layer (its ``tileset.json`` and ``tiles/``), writes the root
``tileset.json`` referencing them, the companion layer (``metadata/features.parquet``,
merged from each layer's ``_companion.parquet``), a copy of the lock, attribution and a
manifest. The QA report and the atomic publish with ``latest.json`` follow in M9;
until then the product lives in this stage's work directory.
"""

from __future__ import annotations

import hashlib
import json
import os
import shutil
from collections.abc import Mapping, Sequence
from pathlib import Path
from typing import Any

import pyarrow as pa
import pyarrow.parquet as pq

from three_dgeo_tiles import __version__, crs
from three_dgeo_tiles.companion import fields_markdown, write_gpkg
from three_dgeo_tiles.gltf.metadata import SCHEMA_ID, SCHEMA_VERSION
from three_dgeo_tiles.licences import product_licence, short_credits
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult, Workspace, style_of
from three_dgeo_tiles.software import software_commit, software_version
from three_dgeo_tiles.terrain.stage import anchor_for
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.tileset import LayerRef, root_tileset, tiles_version, write_json

#: Mesh stages that produce a layer, in product order, with the lock roles they draw on.
LAYER_SOURCES: dict[str, tuple[str, ...]] = {
    # ADR 0033: the ground texture is classified from OSM land and water, with the
    # DSM masking what stands above the ground.
    # Car parks (issue #31) come from base/infrastructure.
    "terrain": (
        "dem",
        "dsm",
        "imagery",
        "geoid",
        "land_use",
        "land_cover",
        "infrastructure",
        "water",
    ),
    # ADR 0072: building styles follow the context labels, which read WorldCover; LCZ
    # and forest type are only checked, but the context stage reads them too.
    "buildings": (
        "buildings",
        "buildings_3d",
        "lidar",
        "dem",
        "dsm",
        "imagery",
        "geoid",
        "land_cover_grid",
        "lcz_grid",
        "forest_type_grid",
        "building_register",  # ADR 0076
        "osm_tags",  # ADR 0131/0133: landmark looks match on OpenStreetMap tags
        "osm_boundaries",  # ADR 0142: the regional style is chosen by these codes
        "admin_boundaries",  # ADR 0144: --style auto places buildings by Natural Earth
    ),
    # ADR 0131: lane counts and kerbside parking read from OpenStreetMap tags.
    "transport": ("transport", "dem", "geoid", "osm_tags"),
    # ADR 0066/0067: the wet-or-dry decision and the dry-bed colour read the imagery
    # and, where locked, the Sentinel-2 series.
    "water": ("water", "lidar", "dem", "geoid", "imagery", "satellite_series"),
    # ADR 0073: tree contexts read land use and cover (parks, woods, wetlands,
    # mangroves), water, the roads and the context labels.
    "vegetation": (
        "lidar",
        "dem",
        "geoid",
        "land_use",
        "land_cover",
        "water",
        "transport",
        "land_cover_grid",
        "lcz_grid",
        "forest_type_grid",
        "ecoregion",  # ADR 0151: the scopes of the species mixes (landcover stage)
        "tree_points",  # ADR 0151, step 2: recorded species
    ),
    # Fences, hedges and walls (issue #31, ADR 0038): mapped OSM barriers, and rule
    # lines from land use, footprints and streets, with photo and nDSM evidence.
    "barriers": (
        "infrastructure",
        "land_use",
        "buildings",
        "transport",
        "imagery",
        "dsm",
        "dem",
        "geoid",
        "parcels",  # #46: plot boundaries, when a parcels source is set
    ),
}


def _link_tree(src: Path, dest: Path) -> None:
    """Hard-link (or copy) every file under ``src`` into ``dest``, skipping ``_*`` paths."""
    for path in sorted(src.rglob("*")):
        rel = path.relative_to(src)
        if any(part.startswith("_") or part.startswith(".") for part in rel.parts):
            continue
        if path.is_dir():
            continue
        target = dest / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        try:
            os.link(path, target)
        except OSError:
            shutil.copyfile(path, target)


def with_evidence(table: pa.Table) -> pa.Table:
    """The companion table with the four evidence columns (ADR 0150 §3), derived from
    each row's fields by :func:`evidence.evidence_of`; existing values are kept."""
    from three_dgeo_tiles.evidence import COLUMNS, evidence_of

    need = ("feature_type", "source_provider", "height_source", "reconstruction_method",
            "synthetic_appearance", "roof_colour_observed")  # fmt: skip
    have = {c: table.column(c).to_pylist() for c in need if c in table.column_names}
    rows = [{c: have[c][i] for c in have} for i in range(table.num_rows)]
    ev = [evidence_of(r) for r in rows]
    for col in COLUMNS:
        if col not in table.column_names:
            table = table.append_column(col, pa.array([e[col] for e in ev], pa.string()))
    return table


def write_companion(parts: list[Path], dest: Path) -> None:
    """Concatenate the layers' companion GeoParquet files (plan §5.6), one row per
    ``feature_id``, sorted."""
    tables = [pq.read_table(p) for p in parts]
    meta = dict(tables[0].schema.metadata or {})
    if len(tables) > 1:  # the per-layer bbox no longer covers every row
        geo = json.loads(meta[b"geo"])
        geo["columns"]["geometry"].pop("bbox", None)
        meta[b"geo"] = json.dumps(geo, sort_keys=True).encode()
    table = pa.concat_tables(tables, promote_options="default")
    ids = table.column("feature_id").to_pylist()
    if len(set(ids)) != len(ids):
        raise ValueError("companion layer: duplicate feature_id")
    table = table.take(pa.array(sorted(range(len(ids)), key=ids.__getitem__)))
    table = with_evidence(table)
    dest.parent.mkdir(parents=True, exist_ok=True)
    pq.write_table(table.replace_schema_metadata(meta), dest, compression="zstd")


def _sha256(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def attribution(ctx: BuildContext, roles: set[str]) -> dict[str, Any]:
    sources = []
    for e in sorted(ctx.lock.entries, key=lambda e: e.source_id):
        if e.role in roles:
            title = str(e.version.get("collection_title") or e.source_id)
            sources.append(
                {
                    "source_id": e.source_id,
                    "title": title,
                    "licence": e.licence,
                    "attribution": e.attribution,
                }
            )
    return {"sources": sources}


def attribution_md(doc: Mapping[str, Any]) -> str:
    lines = ["# Attribution", ""]
    if lic := doc.get("licence"):  # ADR 0150 part 1
        lines += [
            f"**Product licence: {lic['licence']}**, set by {', '.join(lic['reason'])}.",
            "",
        ]
    if mark := doc.get("output_licence"):  # ADR 0105
        lines += [
            "## Output licence",
            "",
            f"**{mark['notice']}**",
            "",
            f"- Licences: {', '.join(mark['licences'])}",
            f"- Restrictions: {', '.join(mark['reasons'])}",
            f"- Sources: {', '.join(mark['sources'])}",
            "",
        ]
    for s in doc["sources"]:
        lines += [f"## {s['title']}", "", f"- Licence: {s['licence']}", f"- {s['attribution']}", ""]
    if doc.get("assets"):  # photo textures in a model library (ADR 0088)
        lines += ["## Tree library textures", ""]
        for a in doc["assets"]:
            licence = a["licence"] + (f" ({a['licence_url']})" if a.get("licence_url") else "")
            if a.get("title"):  # title (link), credit, licence: CC BY 2.0 and 3.0 ask for the title
                lines += [
                    f"- `{a['file']}`: [{a['title']}]({a['source']}), {a['credit']}, {licence}. "
                    f"{a['description']}. Cropped and processed for this product.",
                ]
            else:
                lines += [
                    f"- `{a['file']}`: {a['description']}. {a['author']}; {licence}; "
                    f"{a['source']}. Cropped and processed for this product.",
                ]
        lines.append("")
    return "\n".join(lines)


def asset_credits(outputs: Sequence[Mapping[str, Any]]) -> list[dict[str, Any]]:
    """Every layer's ``asset_credits`` (photo textures, ADR 0088), once each by file."""
    seen = {a["file"]: dict(a) for o in outputs for a in o.get("asset_credits", ())}
    return [seen[k] for k in sorted(seen)]


def product_labels(attr: Mapping[str, Any], product_id: str) -> dict[str, Any]:
    """The root ``tileset.json``'s ``asset.extras`` labels (ADR 0150 part 1): the overall
    licence, the short credits, the software version and commit, and the product ID."""
    return {
        "licence": attr["licence"]["licence"],
        "credits": short_credits(attr["sources"]),
        "software_version": software_version(),
        "software_commit": software_commit(),
        "product_id": product_id,
    }


def credited_roles() -> set[str]:
    """The lock roles the product's attribution credits: those of every layer."""
    return {r for roles in LAYER_SOURCES.values() for r in roles}


def _citymodel_manifest(out: Mapping[str, Any]) -> dict[str, Any]:
    """The manifest's ``citymodel`` block (ADR 0054)."""
    from three_dgeo_tiles.citymodel.cityjson import extension

    ext = extension()
    return {
        "format": "CityJSON 2.0",
        "xml": "CityGML 3.0" if out.get("xml") else None,
        "layers": list(out.get("layers", [])),
        "files": [f for f in out.get("files", []) if f.endswith((".city.json", ".city.gml"))],
        "extension": {"url": ext["url"], "version": ext["version"],
                      "file": "citymodel/3dgeo-tiles.ext.json"},
        "status": out.get("citymodel_status"),
    }  # fmt: skip


class TilesStage:
    name = "tiles"
    # 2: FIELDS.md, optional GPKG, style profile; 3: terrain attributes OSM land (ADR 0033);
    # 4: the barriers layer, optional (ADR 0038); 5: neutral manifest anchor names (ADR 0041)
    algorithm_version = (
        "9"  # 9: the opt-in city model (ADR 0054); 8: sources of empty layers credited (#52)
    )
    writes_tileset = True  # tiles.version enters the fingerprint (ADR 0087)
    # ADR 0054: the opt-in city model is copied in as ``citymodel/``.
    upstream: tuple[str, ...] = (*LAYER_SOURCES, "citymodel")
    # ADR 0112: layers that exist only when the style asks for them. Such a stage enters
    # this stage's fingerprint, the product and the manifest only when it wrote a tileset.
    # Groundcover (ADR 0135) reads land and water, which other layers already credit.
    optional_upstream: tuple[str, ...] = ("furniture", "groundcover")
    # ADR 0051: the product's lock copy and attribution come from these entries, so a
    # change to their titles, licences or credits re-runs this stage.
    lock_roles: tuple[str, ...] = tuple(sorted(credited_roles()))
    config_key = "tiles"
    consumes_style = True  # copies the resolved profile into the product (§5.6)
    records_version = True  # the manifest's ``generator`` (ADR 0051)

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        anchor = anchor_for(ctx)
        refs = []
        layers = []
        for layer in (*LAYER_SOURCES, *self.optional_upstream):
            res = upstream[layer]
            if "tileset" not in res.outputs:
                continue  # an optional layer with no content (barriers, furniture, groundcover)
            layers.append(layer)
            _link_tree(res.dir, ws.path / "layers" / layer)
            box = Box(tuple(res.outputs["box"][0]), tuple(res.outputs["box"][1]))
            refs.append(
                LayerRef(layer, f"layers/{layer}/tileset.json", box, res.outputs["root_error"])
            )
        city = upstream["citymodel"].outputs if "citymodel" in upstream else {}
        if city.get("enabled"):
            _link_tree(upstream["citymodel"].dir / city["dir"], ws.path / "citymodel")
        companions = [
            upstream[layer].dir / upstream[layer].outputs["companion"]
            for layer in layers
            if "companion" in upstream[layer].outputs
        ]
        if companions:
            parquet = ws.path / "metadata" / "features.parquet"
            write_companion(companions, parquet)
            (ws.path / "metadata" / "FIELDS.md").write_text(fields_markdown(), encoding="utf-8")
            if ctx.config.get("tiles", {}).get("gpkg", False):
                write_gpkg(parquet, ws.path / "metadata" / "features.gpkg")
        ctx.lock.write(ws.path / "source_lock.json")
        style = style_of(ctx)
        write_json(ws.path / "style_profile.json", dict(style.doc))
        # Every layer's sources, even an empty layer's: the product's lock lists every
        # source the build read (Northland rural: parcels, but no barriers in the AOI, #52).
        attr = attribution(ctx, credited_roles())
        if assets := asset_credits([upstream[layer].outputs for layer in layers]):
            attr["assets"] = assets  # only when present: other products are unchanged
        # ADR 0104: user files a layer read (species areas), credited like lock sources
        user = {
            u["source_id"]: dict(u)
            for layer in layers
            for u in upstream[layer].outputs.get("user_sources", ())
        }
        if user:
            attr["sources"] = sorted(
                [*attr["sources"], *user.values()], key=lambda u: u["source_id"]
            )
        # ADR 0105: a restricted licence the user accepted marks the product
        if mark := ctx.config.get("tiles", {}).get("output_licence"):
            attr["output_licence"] = dict(mark)
        # ADR 0150 part 1: the overall licence, worked out from the sources used
        mark = attr.get("output_licence")
        lic = product_licence(attr["sources"], mark)
        attr["licence"] = lic
        write_json(ws.path / "attribution.json", attr)
        labels = product_labels(attr, ws.fingerprint16)
        root = root_tileset(refs, anchor, tiles_version(ctx.config))
        root["asset"]["extras"] = {**root["asset"]["extras"], **labels}
        write_json(ws.path / "tileset.json", root)
        (ws.path / "ATTRIBUTION.md").write_text(attribution_md(attr), encoding="utf-8")
        libraries = sorted(
            (
                {k: lib[k] for k in ("id", "version", "sha256")}
                for layer in layers
                for lib in upstream[layer].outputs.get("libraries", ())
            ),
            key=lambda d: (d["id"], d["version"]),
        )
        # ADR 0150 part 2: the library models the trees use, from the vegetation layer
        used = {
            m["name"]: m for layer in layers for m in upstream[layer].outputs.get("tree_models", ())
        }
        tree_models = [used[n] for n in sorted(used)]
        files = {
            str(p.relative_to(ws.path)): _sha256(p)
            for p in sorted(ws.path.rglob("*"))
            if p.is_file() and not p.relative_to(ws.path).parts[0].startswith("_")
        }
        manifest = {
            "kind": "product",
            "aoi_id": ctx.lock.aoi_id,
            "aoi_sha256": ctx.aoi.sha256,
            "generator": f"3dgeo-tiles {__version__}",
            "schema": f"{SCHEMA_ID}@{SCHEMA_VERSION}",
            "style_profile": {"ref": style.ref, "sha256": style.sha256},
            "grid": {"id": ctx.grid.config.id, "sha256": ctx.grid.fingerprint()},
            "anchor": {
                "projected": [anchor.x, anchor.y],
                "projected_crs": crs.region().horizontal_crs,
                "H": anchor.H,
                "vertical_crs": crs.region().vertical_crs,
                "lon": anchor.lon,
                "lat": anchor.lat,
                "h_ellipsoidal": anchor.h,
                # North America: the region's ellipsoid minus the global one, taken off
                # before ECEF (ADR 0153 §4); absent elsewhere.
                **({"ellipsoid_step_m": anchor.step} if anchor.step else {}),
            },
            "layers": sorted(layers),
            # A disabled city model reads nothing and writes nothing: not listed.
            "stages": {
                name: r.fp
                for name, r in sorted(upstream.items())
                if (name != "citymodel" or city.get("enabled"))
                and (name not in self.optional_upstream or name in layers)
            },
            **({"citymodel": _citymodel_manifest(city)} if city.get("enabled") else {}),
            # Shared model libraries the tiles reference, published beside the product
            # (``<output>/libraries/<id>/<version>/``, ADR 0086); only when used.
            **({"libraries": libraries} if libraries else {}),
            **({"models": tree_models} if tree_models else {}),
            # ADR 0105: the restricted licence the user accepted; only when there is one.
            **({"output_licence": attr["output_licence"]} if "output_licence" in attr else {}),
            # ADR 0150 part 1
            "licence": lic,
            "software_version": labels["software_version"],
            "software_commit": labels["software_commit"],
            "files": files,
        }
        write_json(ws.path / "manifest.json", manifest)
        return {"product": ".", "layers": sorted(layers), "files": len(files) + 1}
