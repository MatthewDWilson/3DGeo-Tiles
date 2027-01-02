# SPDX-License-Identifier: AGPL-3.0-or-later
"""tileset.json writers (plan §5.2–5.3, D10).

- A **layer tileset** (``layers/<layer>/tileset.json``) has a content-less root that
  carries the ENU->ECEF ``transform`` at the anchor, then an explicit quadtree of the
  grid cells that hold content. Bounding volumes are ENU boxes computed from the
  actual vertices of everything below each node.
- The **root tileset** references each layer tileset as external content and uses
  ``region`` volumes (which ignore transforms).

Geometric error: a node with content gets its measured error (terrain) or its level's
error from the layer spec. A content-less node below the layer root is not written:
its children take its place under the nearest ancestor with content (ADR 0016 item
13, ADR 0025), so a viewer never stops refining at an empty node and leaves a gap.

:data:`LAYERS` gives each layer's default refinement and errors. The vegetation stage
replaces its entry when the mid-level canopy is on (the default, ADR 0049): REPLACE,
with canopy surfaces at L1 and L2 and the trees at L3.
"""

from __future__ import annotations

import json
import os
import tempfile
from collections.abc import Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Literal

from three_dgeo_tiles.crs import Anchor, enu_to_ecef_matrix
from three_dgeo_tiles.gltf.metadata import tileset_schema
from three_dgeo_tiles.tiles.bounds import Box, region_from_box
from three_dgeo_tiles.tiles.grid import Cell, Grid

#: The 3D Tiles version written by default, and the versions this writer supports
#: (``tiles.version`` in the pipeline config). 2.0 output waits for the conditions in
#: ADR 0087.
DEFAULT_TILES_VERSION = "1.1"
SUPPORTED_TILES_VERSIONS = ("1.1",)
TILES_VERSION = DEFAULT_TILES_VERSION  # the default; builds read tiles_version(config)


def tiles_version(config: Mapping[str, Any] | None) -> str:
    """The configured output ``asset.version`` (``tiles.version``), checked."""
    v = str(((config or {}).get("tiles") or {}).get("version", DEFAULT_TILES_VERSION))
    if v not in SUPPORTED_TILES_VERSIONS:
        raise ValueError(
            f"tiles.version {v!r} is not supported: this release writes 3D Tiles "
            f"{', '.join(SUPPORTED_TILES_VERSIONS)} only. 3D Tiles 2.0 output waits for the "
            "conditions in ADR 0087 (docs/decisions/0087-3d-tiles-2-0-position.md)."
        )
    return v


ROOT_GEOMETRIC_ERROR = 1000.0


@dataclass(frozen=True)
class LayerSpec:
    """Per-layer LOD rules (plan §5.3)."""

    name: str
    refine: Literal["ADD", "REPLACE"]
    root_error: float
    level_errors: Mapping[int, float]


#: Starting values from plan §5.3 (tuned in M9).
LAYERS: dict[str, LayerSpec] = {
    "terrain": LayerSpec("terrain", "REPLACE", 0.0, {}),  # measured per tile (§5.3)
    "buildings": LayerSpec("buildings", "REPLACE", 60.0, {1: 4.0, 3: 0.0}),
    "transport": LayerSpec("transport", "ADD", 30.0, {2: 0.0}),
    # Water lies on the terrain, so it must load wherever the terrain is drawn. With the
    # §5.3 start value (60) the content-less root stopped refining beyond ~2 km: far
    # water tiles were missing in tile-shaped steps, and none showed from above, leaving
    # the terrain's water bed (Mamirauá, hub #24). Like the terrain root (ADR 0015), it
    # now always refines.
    "water": LayerSpec("water", "ADD", ROOT_GEOMETRIC_ERROR, {2: 0.0}),
    "vegetation": LayerSpec("vegetation", "ADD", 40.0, {3: 0.0}),
    "barriers": LayerSpec("barriers", "ADD", 20.0, {3: 0.0}),  # ADR 0038
    # ADR 0112: small objects, so they load from nearer than the barriers do
    "furniture": LayerSpec("furniture", "ADD", 15.0, {3: 0.0}),
    # ADR 0135: grass tufts, for close views only. A leaf tile holds the tall clumps and a
    # thin share of the rest; the others are two levels finer and load within about
    # 120 m (the leaf tile's error against a 16-pixel threshold on a 1080-pixel view).
    "groundcover": LayerSpec("groundcover", "ADD", 8.0, {3: 2.0, 5: 0.0}),
}


@dataclass(frozen=True)
class TileContent:
    """One written content file: URI relative to the layer tileset, and its ENU bounds."""

    uri: str
    box: Box
    geometric_error: float | None = None  # overrides the level error (measured terrain)


@dataclass
class _Node:
    cell: Cell
    content: TileContent | None = None
    children: dict[Cell, _Node] = field(default_factory=dict)

    def subtree_box(self) -> Box:
        boxes = [c.subtree_box() for c in self.children.values()]
        if self.content is not None:
            boxes.append(self.content.box)
        return Box.union(boxes)


def content_uri(cell: Cell) -> str:
    return f"tiles/{cell.path}.glb"


def _build_tree(contents: Mapping[Cell, TileContent]) -> dict[Cell, _Node]:
    roots: dict[Cell, _Node] = {}
    for cell in sorted(contents):
        chain = [cell]
        while chain[-1].level > 0:
            chain.append(chain[-1].parent())
        chain.reverse()
        level = roots
        node: _Node | None = None
        for c in chain:
            node = level.setdefault(c, _Node(c))
            level = node.children
        assert node is not None
        node.content = contents[cell]
    return roots


def _node_json(
    node: _Node, spec: LayerSpec, parent_error: float, grid: Grid
) -> list[dict[str, Any]]:
    """JSON for ``node``'s subtree. A content-less node is replaced by its children
    (ADR 0016): a viewer that stops refining at an empty node draws nothing there.
    With buildings (content at L1 and L3 only) the empty L2 node's own screen-space
    error could fall below the threshold just as its L1 parent's rose above it,
    leaving a hole in the view."""
    if node.content is None:
        return [
            j
            for c in sorted(node.children)
            for j in _node_json(node.children[c], spec, parent_error, grid)
        ]
    err = node.content.geometric_error
    if err is None:
        if node.cell.level not in spec.level_errors:
            raise ValueError(f"{spec.name}: no geometric error for level {node.cell.level}")
        err = spec.level_errors[node.cell.level]
    if err > parent_error:
        raise ValueError(f"{spec.name} {node.cell}: geometricError {err} exceeds parent")
    out: dict[str, Any] = {
        "boundingVolume": {"box": node.subtree_box().to_3dtiles()},
        "geometricError": err,
        "content": {"uri": node.content.uri},
    }
    children = [
        j for c in sorted(node.children) for j in _node_json(node.children[c], spec, err, grid)
    ]
    if children:
        out["children"] = children
    out["extras"] = {"tile_id": grid.tile_id(node.cell)}
    return [out]


def layer_tileset(
    spec: LayerSpec,
    contents: Mapping[Cell, TileContent],
    grid: Grid,
    anchor: Anchor,
    version: str = DEFAULT_TILES_VERSION,
) -> dict[str, Any]:
    """Build a layer tileset dict. ``contents`` maps each content cell to its file."""
    if not contents:
        raise ValueError(f"{spec.name}: no content")
    roots = _build_tree(contents)
    root_box = Box.union(n.subtree_box() for n in roots.values())
    root_error = spec.root_error
    extras: dict[str, Any] = {"layer": spec.name}
    if root_error <= 0:
        # Measured layers (terrain). Plan §5.3 suggests 2x the largest L0 error, but the
        # layer root has no content: a viewer stops refining at it once its screen-space
        # error falls below the threshold, and then draws nothing (with 2x L0 = 12 m the
        # terrain vanished beyond ~0.5 km). So the root always refines (ADR 0015); the
        # 2x L0 value is kept for reference.
        measured = 2 * max(
            c.geometric_error or 0.0 for cell, c in contents.items() if cell.level == 0
        )
        extras["measured_root_error"] = round(measured, 4)
        root_error = ROOT_GEOMETRIC_ERROR
    children = [j for c in sorted(roots) for j in _node_json(roots[c], spec, root_error, grid)]
    return {
        "asset": {"version": version, "extras": {"generator": _generator()}},
        "schema": tileset_schema(),
        "geometricError": root_error,
        "root": {
            "transform": enu_to_ecef_matrix(anchor),
            "boundingVolume": {"box": root_box.to_3dtiles()},
            "geometricError": root_error,
            "refine": spec.refine,
            "children": children,
        },
        "extras": extras,
    }


@dataclass(frozen=True)
class LayerRef:
    name: str
    uri: str  # relative to the root tileset, e.g. layers/buildings/tileset.json
    box: Box  # ENU bounds of the whole layer
    geometric_error: float


def root_tileset(
    layers: list[LayerRef], anchor: Anchor, version: str = DEFAULT_TILES_VERSION
) -> dict[str, Any]:
    """The product's root ``tileset.json`` referencing each layer as external content."""
    if not layers:
        raise ValueError("no layers")
    children = []
    for ref in sorted(layers, key=lambda r: r.name):
        children.append(
            {
                "boundingVolume": {"region": region_from_box(ref.box, anchor)},
                "geometricError": ref.geometric_error,
                "content": {"uri": ref.uri},
                "extras": {"layer": ref.name},
            }
        )
    whole = Box.union(r.box for r in layers)
    return {
        "asset": {"version": version, "extras": {"generator": _generator()}},
        "schema": tileset_schema(),
        "geometricError": ROOT_GEOMETRIC_ERROR,
        "root": {
            "boundingVolume": {"region": region_from_box(whole, anchor)},
            "geometricError": ROOT_GEOMETRIC_ERROR,
            "refine": "ADD",
            "children": children,
        },
    }


def _generator() -> str:
    from three_dgeo_tiles import __version__

    return f"3dgeo-tiles {__version__}"


def write_json(path: Path, doc: dict[str, Any]) -> None:
    """Write JSON deterministically and atomically (tmp + ``os.replace``)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    text = json.dumps(doc, indent=1, ensure_ascii=False, allow_nan=False) + "\n"
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".json")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as fh:
            fh.write(text)
        Path(tmp).replace(path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
