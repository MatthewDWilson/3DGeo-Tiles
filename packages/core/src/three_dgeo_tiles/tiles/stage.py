"""The ``tiles`` stage (plan §5.6, §5.8): assemble the product directory.

Collects each mesh stage's layer (its ``tileset.json`` and ``tiles/``), writes the root
``tileset.json`` referencing them, a copy of the lock, attribution and a manifest. The
companion layer, the QA report and the atomic publish with ``latest.json`` follow in M9;
until then the product lives in this stage's work directory.
"""

from __future__ import annotations

import hashlib
import os
import shutil
from collections.abc import Mapping
from pathlib import Path
from typing import Any

from three_dgeo_tiles import __version__
from three_dgeo_tiles.gltf.metadata import SCHEMA_ID, SCHEMA_VERSION
from three_dgeo_tiles.pipeline.runner import BuildContext, StageResult, Workspace
from three_dgeo_tiles.terrain.stage import anchor_for
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.tileset import LayerRef, root_tileset, write_json

#: Mesh stages that produce a layer, in product order, with the lock roles they draw on.
LAYER_SOURCES: dict[str, tuple[str, ...]] = {
    "terrain": ("dem", "imagery", "geoid"),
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
    for s in doc["sources"]:
        lines += [f"## {s['title']}", "", f"- Licence: {s['licence']}", f"- {s['attribution']}", ""]
    return "\n".join(lines)


class TilesStage:
    name = "tiles"
    algorithm_version = "1"
    upstream: tuple[str, ...] = tuple(LAYER_SOURCES)
    lock_roles: tuple[str, ...] = ()
    config_key = "tiles"

    def run(
        self, ctx: BuildContext, upstream: Mapping[str, StageResult], ws: Workspace
    ) -> dict[str, Any]:
        anchor = anchor_for(ctx)
        refs = []
        roles: set[str] = set()
        for layer, layer_roles in LAYER_SOURCES.items():
            res = upstream[layer]
            _link_tree(res.dir, ws.path / "layers" / layer)
            box = Box(tuple(res.outputs["box"][0]), tuple(res.outputs["box"][1]))
            refs.append(
                LayerRef(layer, f"layers/{layer}/tileset.json", box, res.outputs["root_error"])
            )
            roles.update(layer_roles)
        write_json(ws.path / "tileset.json", root_tileset(refs, anchor))
        ctx.lock.write(ws.path / "source_lock.json")
        attr = attribution(ctx, roles)
        write_json(ws.path / "attribution.json", attr)
        (ws.path / "ATTRIBUTION.md").write_text(attribution_md(attr), encoding="utf-8")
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
            "grid": {"id": ctx.grid.config.id, "sha256": ctx.grid.fingerprint()},
            "anchor": {
                "nztm": [anchor.x, anchor.y],
                "H_nzvd2016": anchor.H,
                "lon": anchor.lon,
                "lat": anchor.lat,
                "h_ellipsoidal": anchor.h,
            },
            "layers": sorted(LAYER_SOURCES),
            "stages": {name: r.fp for name, r in sorted(upstream.items())},
            "files": files,
        }
        write_json(ws.path / "manifest.json", manifest)
        return {"product": ".", "layers": sorted(LAYER_SOURCES), "files": len(files) + 1}
