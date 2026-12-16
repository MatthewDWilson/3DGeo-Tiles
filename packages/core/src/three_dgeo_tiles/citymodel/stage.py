# SPDX-License-Identifier: AGPL-3.0-or-later
"""The ``citymodel`` stage (ADR 0053, ADR 0054): buildings, water and terrain as CityJSON 2.0.

Opt-in (``citymodel.enabled``). It reads the buildings, water and terrain stage
outputs, as the tiles do, and writes one CityJSON file per level-1 tile, with an
object in the tile that holds its representative point (terrain: its level-3 mesh):

- ``citymodel/<level>/<ix>_<iy>.city.json``;
- ``citymodel/<level>/<ix>_<iy>.city.gml`` (CityGML 3.0) with ``citymodel.xml``;
- ``citymodel/3dgeo-tiles.ext.json``, a copy of the Extension schema the files name.

The tiles stage copies ``citymodel/`` into the product. QA (``citymodel_qa.json``):
val3dity on every file, by object type and error code; cjval (0 errors); with XML, the
CityGML schema validation. An invalid LoD2.2 or LoD1.2 solid is kept and flagged
(option (a), the human on #12): ``lod22_valid``, ``lod12_valid`` and the val3dity
codes of the invalid ones.
"""

from __future__ import annotations

import json
import shutil
import tempfile
from collections import Counter, defaultdict
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import geopandas as gpd

from three_dgeo_tiles import crs
from three_dgeo_tiles.citymodel import cityjson, objects, tools
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.pipeline.runner import BuildContext, StageError, StageResult, Workspace
from three_dgeo_tiles.tiles.grid import Cell
from three_dgeo_tiles.tiles.tileset import write_json

log = get_logger(__name__)

#: Level of the tiles each file covers (1024 m cells on every grid in use).
FILE_LEVEL = 1
LAYERS = ("buildings", "water", "terrain")
DEFAULTS: dict[str, Any] = {
    "enabled": False,
    "layers": list(LAYERS),
    "xml": False,
    "materials": True,
    "material_palette": None,
    "include_procedural": True,
    "validity": True,
}


def settings(config: Mapping[str, Any]) -> dict[str, Any]:
    cfg = {**DEFAULTS, **dict(config.get("citymodel") or {})}
    unknown = set(cfg["layers"]) - set(LAYERS)
    if unknown:
        raise StageError(f"citymodel.layers: unknown {sorted(unknown)}; known: {list(LAYERS)}")
    return cfg


def _sources(ctx: BuildContext, layers: list[str]) -> list[dict[str, Any]]:
    from three_dgeo_tiles.tiles.stage import LAYER_SOURCES, attribution

    roles = {r for layer in layers for r in LAYER_SOURCES[layer]}
    sources: list[dict[str, Any]] = attribution(ctx, roles)["sources"]
    return sources


def _decode_official(ctx: BuildContext, ids: set[str]) -> objects.Official:
    from three_dgeo_tiles.buildings.official import load_entry

    out = objects.Official()
    if not ids:
        return out
    transformer = crs.vertical_transformer()
    for entry in sorted(
        (e for e in ctx.lock.entries if e.role == "buildings_3d"), key=lambda e: e.source_id
    ):
        files = [
            (a.id, ctx.asset_file(entry, i)) for i, a in enumerate(entry.assets) if a.role == "data"
        ]
        images, found = load_entry(entry, files, transformer)
        out.images.update(images)
        out.buildings.update({k: v for k, v in found.items() if k in ids})
    return out


class CitymodelStage:
    name = "citymodel"
    algorithm_version = "2"  # 2: water valid on the 1 mm grid
    upstream: tuple[str, ...] = ("terrain", "buildings", "water")
    # The files' +sources credit these layers' sources; official buildings are decoded
    # again from the buildings_3d entries.
    lock_roles: tuple[str, ...] = tuple(
        sorted(
            {
                "dem", "dsm", "imagery", "geoid", "land_use", "land_cover", "infrastructure",
                "water", "buildings", "buildings_3d", "lidar",
            }
        )
    )  # fmt: skip
    config_key = "citymodel"

    def extra_fingerprint(self, ctx: BuildContext) -> dict[str, Any]:
        """The QA tools' versions: val3dity's report sets the validity attributes."""
        if not settings(ctx.config)["enabled"]:
            return {}
        return {tool: tools.version(tool) for tool in sorted(tools.PINNED)}

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        cfg = settings(ctx.config)
        if not cfg["enabled"]:
            return {"enabled": False}
        if cfg["validity"] and tools.find("val3dity") is None:
            raise StageError(
                "citymodel.validity needs val3dity: run scripts/install_citymodel_tools.sh"
                " (or set citymodel.validity: false)"
            )
        layers = [layer for layer in LAYERS if layer in cfg["layers"]]
        out_dir = ws.path / "citymodel"
        raw_dir = ws.path / "_raw"
        ws.step("objects", lambda: self._objects(ctx, upstream, cfg, layers, raw_dir))
        raw = sorted(raw_dir.glob(f"{FILE_LEVEL}/*.city.json"))
        region = crs.region()
        hcrs = int(region.horizontal_crs.split(":")[1])
        vcrs = int(region.vertical_crs.split(":")[1])
        jobs = {
            f"tile/{p.stem.removesuffix('.city')}": {
                "raw": str(p),
                "out": str(out_dir / str(FILE_LEVEL) / p.name),
                "qa": str(ws.path / "_qa" / p.name.removesuffix(".city.json")),
                "extension": str(cityjson.extension_path()),
                "validity": bool(cfg["validity"]),
                "xml": bool(cfg["xml"]),
                # Always the two-part compound URN: older EPSG databases (citygml-tools,
                # 3DCityDB) lack newer compound codes such as 11460 (NZTM + NZVD2016).
                "crs_name": f"urn:ogc:def:crs,crs:EPSG::{hcrs},crs:EPSG::{vcrs}",
            }
            for p in raw
        }
        results = ws.parallel_steps(jobs, finish_tile, ctx.workers)
        shutil.copyfile(cityjson.extension_path(), out_dir / "3dgeo-tiles.ext.json")
        shutil.rmtree(raw_dir, ignore_errors=True)
        qa = summarise(ws.done("objects") or {}, results, cfg)
        write_json(ws.path / "citymodel_qa.json", qa)
        files = sorted(p.relative_to(ws.path).as_posix() for p in out_dir.rglob("*") if p.is_file())
        return {
            "enabled": True,
            "dir": "citymodel",
            "qa": "citymodel_qa.json",
            "files": files,
            "layers": layers,
            "xml": bool(cfg["xml"]),
            **qa["summary"],
        }

    # ------------------------------------------------------------------ objects
    def _objects(
        self,
        ctx: BuildContext,
        upstream: Mapping[str, StageResult],
        cfg: Mapping[str, Any],
        layers: list[str],
        raw_dir: Path,
    ) -> dict[str, Any]:
        """Every object of every layer, grouped by level-1 tile and written per tile
        (``_raw/<level>/<ix>_<iy>.city.json``, before validation)."""
        grid = ctx.grid
        by_tile: dict[Cell, list[tuple[str, str, dict[str, Any]]]] = defaultdict(list)
        stats: dict[str, Any] = {}
        official = objects.Official()
        roofer: objects.RooferIndex | None = None

        def tile_of(x: float, y: float) -> Cell:
            return grid.cell_at(FILE_LEVEL, x, y)

        # Rows and terrain files are grouped first; geometry is built per tile so that
        # vertices stay local to their file.
        if "buildings" in layers:
            res = upstream["buildings"]
            comp = gpd.read_parquet(res.dir / res.outputs["companion"])
            if not cfg["include_procedural"]:
                comp = comp[comp["height_source"] != "procedural"]
            for row in objects.iter_rows(comp):
                by_tile[tile_of(*objects.representative_xy(row["geometry"]))].append(
                    ("buildings", row["feature_id"], row)
                )
            off_ids = set(comp.loc[comp["height_source"] == "official", "source_record_id"])
            official = _decode_official(ctx, {str(i) for i in off_ids})
            roofer = objects.RooferIndex(res.dir)
        if "water" in layers:
            res = upstream["water"]
            if "companion" in res.outputs:
                comp = gpd.read_parquet(res.dir / res.outputs["companion"])
                for row in objects.iter_rows(comp):
                    by_tile[tile_of(*objects.representative_xy(row["geometry"]))].append(
                        ("water", row["feature_id"], row)
                    )
        if "terrain" in layers:
            level, meshes = objects.terrain_meshes(upstream["terrain"].dir)
            for path in meshes:
                ix, iy = objects.mesh_cell(path)
                cell = Cell(level, ix, iy)
                fid = f"terrain:{grid.tile_id(cell)}"
                by_tile[cell.ancestor(FILE_LEVEL)].append(
                    ("terrain", fid, {"path": path, "level": level})
                )

        sources = _sources(ctx, layers)
        aoi = ctx.lock.aoi_id
        region = crs.region()
        hcrs = int(region.horizontal_crs.split(":")[1])
        vcrs = int(region.vertical_crs.split(":")[1])
        kinds: Counter[str] = Counter()
        counts: Counter[str] = Counter()
        dropped = 0
        n_materials = 0
        n_palette = 0
        palette_error = 0
        for cell in sorted(by_tile):
            x0, y0, _, _ = grid.bounds(cell)
            vx = cityjson.Vertices(cityjson.translate_for(x0, y0))
            mats = cityjson.Materials() if cfg["materials"] else None
            objs: dict[str, Any] = {}
            for layer, fid, item in sorted(by_tile[cell], key=lambda t: t[1]):
                if layer == "buildings":
                    assert roofer is not None
                    obj, kind, roof_c, wall_c, d = objects.building(item, vx, roofer, official)
                    dropped += d
                    kinds[kind] += 1
                    if mats is not None:
                        objects.materials_for(obj["geometry"], mats.add(roof_c), mats.add(wall_c))
                elif layer == "water":
                    water = objects.water_body(item, vx)
                    if water is None:
                        counts["water_without_level"] += 1
                        continue
                    obj = water
                else:
                    obj, n = objects.tin_relief(item["path"], fid, item["level"], vx)
                    counts["terrain_triangles"] += n
                counts[layer] += 1
                objs[fid] = obj
            if not objs:
                continue
            n_materials += len(mats.items) if mats is not None else 0
            tile = grid.tile_id(cell)
            doc = cityjson.document(
                objs,
                vx,
                mats,
                identifier=f"{aoi}.{tile}".replace("/", "."),
                title=f"3DGeo-Tiles {aoi}, tile {tile}",
                hcrs=hcrs,
                vcrs=vcrs,
                sources=sources,
            )
            if mats is not None and cfg["material_palette"]:
                pal = cityjson.palette(doc, int(cfg["material_palette"]))
                palette_error = max(palette_error, pal["max_error"])
                n_palette += pal["after"]
            cityjson.write(doc, raw_dir / str(FILE_LEVEL) / f"{cell.ix}_{cell.iy}.city.json")
        stats.update(
            {
                "objects": dict(sorted(counts.items())),
                "buildings_by_kind": dict(sorted(kinds.items())),
                "official_triangles_dropped": dropped,
                "materials": n_materials,
                **(
                    {"materials_palette": n_palette, "palette_max_channel_error": palette_error}
                    if cfg["material_palette"]
                    else {}
                ),
                "files": len(list(raw_dir.glob(f"{FILE_LEVEL}/*.city.json"))),
            }
        )
        log.info("citymodel objects", **{k: v for k, v in stats.items() if k != "objects"})
        return stats


# ----------------------------------------------------------------------- per tile


def validity_attributes(
    doc: dict[str, Any], errors: Mapping[str, Mapping[int, list[int]]]
) -> dict[str, int]:
    """Option (a): flag LoD2.2 and LoD1.2 solids val3dity finds invalid; keep them.

    Sets ``lod22_valid`` (and ``lod12_valid``) on every building with that LoD, and
    ``lod22_val3dity_errors`` (``lod12_val3dity_errors``) on the invalid ones."""
    counts: Counter[str] = Counter()
    for fid, obj in doc["CityObjects"].items():
        if obj["type"] != "Building":
            continue
        errs = errors.get(fid, {})
        attrs = obj.setdefault("attributes", {})
        state: dict[str, bool] = {}
        for lod in ("2.2", "1.2"):
            idx = [i for i, g in enumerate(obj.get("geometry", [])) if g["lod"] == lod]
            if not idx:
                continue
            bad = sorted({c for i in idx for c in errs.get(i, [])})
            key = lod.replace(".", "")
            attrs[f"lod{key}_valid"] = not bad
            state[lod] = not bad
            if bad:
                attrs[f"lod{key}_val3dity_errors"] = ",".join(str(c) for c in bad)
        if state.get("2.2") is False:
            counts["lod22_invalid"] += 1
            if "1.2" not in state:
                counts["lod22_invalid_no_lod12"] += 1
            elif state["1.2"]:
                counts["lod22_invalid_lod12_valid"] += 1
            else:
                counts["lod22_invalid_lod12_invalid"] += 1
        if state.get("1.2") is False:
            counts["lod12_invalid"] += 1
    return dict(counts)


def _invalid_by_type(doc: Mapping[str, Any], report: Mapping[str, Any]) -> dict[str, Any]:
    types = {fid: obj["type"] for fid, obj in doc["CityObjects"].items()}
    by_type: Counter[str] = Counter()
    codes: Counter[str] = Counter()
    ids: list[str] = []
    for f in report.get("features") or []:
        if f.get("validity") is False:
            t = types.get(str(f["id"]), str(f.get("type")))
            by_type[t] += 1
            ids.append(str(f["id"]))
            for e in f.get("errors") or []:
                codes[f"{t}:{e['code']}"] += 1
    total = Counter(types.values())
    return {
        "objects": dict(sorted(total.items())),
        "invalid": dict(sorted(by_type.items())),
        "codes": dict(sorted(codes.items())),
        "invalid_ids": sorted(ids),
    }


def finish_tile(job: Mapping[str, Any]) -> dict[str, Any]:
    """Validate one tile file, add the validity attributes, write it (and its XML).

    A module-level function (run in worker processes)."""
    raw, out, qa_dir = Path(job["raw"]), Path(job["out"]), Path(job["qa"])
    qa_dir.mkdir(parents=True, exist_ok=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc = json.loads(raw.read_text(encoding="utf-8"))
    result: dict[str, Any] = {"file": out.name}
    if job["validity"]:
        report = tools.val3dity(raw, qa_dir / "val3dity.json")
        result["validity"] = validity_attributes(doc, tools.errors_by_geometry(report))
        result["val3dity"] = _invalid_by_type(doc, report)
    result["bytes"] = cityjson.write(doc, out)
    if tools.find("cjval") is not None:
        rep = tools.cjval(out, Path(job["extension"]))
        write_json(qa_dir / "cjval.json", rep)
        result["cjval"] = {
            "valid": bool(rep.get("valid")),
            "warnings": bool(rep.get("has_warnings")),
        }
    else:
        result["cjval"] = None
    if job["xml"]:
        with tempfile.TemporaryDirectory(dir=qa_dir) as tmp:
            src = Path(tmp) / out.name
            xml_doc = dict(doc)
            xml_doc["CityObjects"] = {
                cityjson.ncname(k): v for k, v in sorted(doc["CityObjects"].items())
            }
            cityjson.write(xml_doc, src)
            gml = tools.to_citygml(src, job["crs_name"], qa_dir / "citygml.log")
            dest = out.with_suffix(".gml")
            shutil.move(gml, dest)
        result["xml"] = {
            "file": dest.name,
            "bytes": dest.stat().st_size,
            "valid": tools.validate_citygml(dest, qa_dir / "validate.log"),
        }
    return result


def summarise(
    objects_stats: Mapping[str, Any], tiles: Mapping[str, Mapping[str, Any]], cfg: Mapping[str, Any]
) -> dict[str, Any]:
    """The stage's QA: totals over the tile files, and what fails."""
    invalid: Counter[str] = Counter()
    total: Counter[str] = Counter()
    codes: Counter[str] = Counter()
    validity: Counter[str] = Counter()
    invalid_ids: list[str] = []
    cj_errors = cj_warn = cj_missing = 0
    xml_invalid = 0
    size = xml_size = 0
    for name in sorted(tiles):
        t = tiles[name]
        size += int(t["bytes"])
        if t.get("val3dity"):
            total.update(t["val3dity"]["objects"])
            invalid.update(t["val3dity"]["invalid"])
            codes.update(t["val3dity"]["codes"])
            invalid_ids += t["val3dity"]["invalid_ids"]
        validity.update(t.get("validity") or {})
        cj = t.get("cjval")
        if cj is None:
            cj_missing += 1
        else:
            cj_errors += 0 if cj["valid"] else 1
            cj_warn += 1 if cj["warnings"] else 0
        if t.get("xml"):
            xml_size += int(t["xml"]["bytes"])
            xml_invalid += 0 if t["xml"]["valid"] else 1
    failures = []
    if cj_errors:
        failures.append(f"cjval: {cj_errors} files not valid")
    if xml_invalid:
        failures.append(f"CityGML: {xml_invalid} files not schema-valid")
    for kind in ("WaterBody", "TINRelief"):
        if invalid.get(kind):
            failures.append(f"val3dity: {invalid[kind]} invalid {kind}")
    warnings = []
    if cj_missing:
        warnings.append(f"cjval not installed: {cj_missing} files not schema-checked")
    if cj_warn:
        warnings.append(f"cjval: warnings in {cj_warn} files")
    buildings = total.get("Building", 0)
    summary = {
        "citymodel_files": len(tiles),
        "citymodel_bytes": size,
        "citymodel_xml_bytes": xml_size if cfg["xml"] else None,
        "citymodel_buildings_invalid": invalid.get("Building", 0),
        "citymodel_buildings_invalid_share": round(invalid.get("Building", 0) / buildings, 4)
        if buildings
        else None,
        "citymodel_status": "fail" if failures else "pass",
    }
    return {
        "summary": summary,
        "objects": objects_stats,
        "val3dity": {
            "objects": dict(sorted(total.items())),
            "invalid": dict(sorted(invalid.items())),
            "codes": dict(sorted(codes.items())),
            "invalid_ids": sorted(invalid_ids),
        }
        if cfg["validity"]
        else None,
        "validity": dict(sorted(validity.items())),
        "failures": failures,
        "warnings": warnings,
        "tiles": {k: {x: v for x, v in tiles[k].items() if x != "val3dity"} for k in sorted(tiles)},
    }
