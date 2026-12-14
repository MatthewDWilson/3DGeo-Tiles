# SPDX-License-Identifier: AGPL-3.0-or-later
"""M2 walking skeleton: a synthetic product at the real AOI location (plan §7 M2).

Twenty boxes are placed on a regular lattice inside the AOI, at real NZTM positions,
with their base at H = 5 m NZVD2016. They go through the real pipeline end to end:
NZTM -> ellipsoidal (geoid grid) -> ENU -> glTF, the GLB writer with metadata, the
quadtree tileset writer, the companion GeoParquet and the product layout of §5.6.

New Zealand only: it uses NZTM and NZVD2016 directly, not the region profile
(ADR 0039), so the AOI must lie in New Zealand.

The ``buildings`` layer follows §5.3: L1 holds every box (LoD1 blocks, geometric
error 4 m) and L3 holds the same boxes per owning cell (geometric error 0).
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import geopandas as gpd
import numpy as np
import shapely
from pyproj import Transformer

from three_dgeo_tiles import __version__, crs
from three_dgeo_tiles.crs import (
    CRS84,
    NZTM,
    Anchor,
    anchor_from_aoi,
    enu_to_gltf,
    nztm_to_enu,
    vertical_transformer,
)
from three_dgeo_tiles.geometry import FlatMesh, merge, prism
from three_dgeo_tiles.gltf.metadata import SCHEMA_ID, SCHEMA_VERSION, build_property_table
from three_dgeo_tiles.gltf.writer import MaterialSpec, PrimitiveSpec, write_glb
from three_dgeo_tiles.logging import get_logger
from three_dgeo_tiles.tiles.bounds import Box
from three_dgeo_tiles.tiles.grid import Cell, Grid
from three_dgeo_tiles.tiles.tileset import (
    LAYERS,
    LayerRef,
    TileContent,
    content_uri,
    layer_tileset,
    root_tileset,
    write_json,
)

ALGORITHM_VERSION = "synthetic-boxes-1"
AOI_ID = "kaiapoi-poc"
#: Default output root of the skeleton: never the real product root (``build/``).
DEFAULT_OUTPUT = Path("build/skeleton")
#: ``manifest.kind`` of a skeleton product.
KIND = "synthetic-skeleton"


class SkeletonError(RuntimeError):
    pass


def _guard_real_products(aoi_dir: Path) -> None:
    """Refuse to write next to a real product (one whose manifest kind is not the
    skeleton's): the skeleton would repoint its ``latest.json``."""
    for manifest in sorted(aoi_dir.glob("*/manifest.json")):
        try:
            kind = json.loads(manifest.read_text(encoding="utf-8")).get("kind")
        except (OSError, ValueError):
            kind = None
        if kind != KIND:
            raise SkeletonError(
                f"{aoi_dir} holds a real product ({manifest.parent.name}); the synthetic "
                f"skeleton must go to its own output root (default {DEFAULT_OUTPUT})"
            )


N_BOXES = 20
BASE_H = 5.0  # metres NZVD2016 (plan §7 M2)
CLASSES = ("residential", "commercial", "industrial", "other")
#: Muted, distinguishable class colours (RGBA); synthetic appearance.
CLASS_RGBA = {
    "residential": (214, 170, 120, 255),
    "commercial": (110, 150, 205, 255),
    "industrial": (170, 170, 170, 255),
    "other": (190, 120, 150, 255),
}

log = get_logger(__name__)


@dataclass(frozen=True)
class SyntheticBox:
    index: int
    x: float  # NZTM centre
    y: float
    width: float  # along NZTM x
    depth: float  # along NZTM y
    height: float
    cls: str

    @property
    def feature_id(self) -> str:
        return f"bldg:synthetic:{self.index:02d}"

    def footprint(self) -> shapely.Polygon:
        return shapely.box(
            self.x - self.width / 2,
            self.y - self.depth / 2,
            self.x + self.width / 2,
            self.y + self.depth / 2,
        )


def load_aoi_nztm(aoi_path: Path) -> shapely.Polygon:
    doc = json.loads(aoi_path.read_text(encoding="utf-8"))
    geom = doc
    if doc.get("type") == "FeatureCollection":
        geom = doc["features"][0]["geometry"]
    elif doc.get("type") == "Feature":
        geom = doc["geometry"]
    poly = shapely.geometry.shape(geom)
    to_nztm = Transformer.from_crs(CRS84, NZTM, always_xy=True)
    out = shapely.transform(poly, lambda xy: np.column_stack(to_nztm.transform(xy[:, 0], xy[:, 1])))
    if not isinstance(out, shapely.Polygon) or not out.is_valid:
        raise ValueError("AOI must be a single valid polygon")
    return out


def lattice_boxes(aoi: shapely.Polygon, n: int = N_BOXES) -> list[SyntheticBox]:
    """``n`` boxes on a regular lattice whose footprints lie fully inside the AOI."""
    minx, miny, maxx, maxy = aoi.bounds
    inner = aoi.buffer(-40.0)
    spacing = min(maxx - minx, maxy - miny) / 4
    pts: list[tuple[float, float]] = []
    while True:
        xs = np.arange(minx + spacing / 2, maxx, spacing)
        ys = np.arange(miny + spacing / 2, maxy, spacing)
        pts = [(float(x), float(y)) for y in ys for x in xs if inner.contains(shapely.Point(x, y))]
        if len(pts) >= n:
            break
        spacing *= 0.9
    pick = np.linspace(0, len(pts) - 1, n).round().astype(int)
    boxes = []
    for i, k in enumerate(pick):
        x, y = pts[k]
        boxes.append(
            SyntheticBox(
                index=i,
                x=round(x, 2),
                y=round(y, 2),
                width=18.0 + 4.0 * (i % 4),
                depth=12.0 + 4.0 * (i % 3),
                height=6.0 + float((7 * i) % 25),
                cls=CLASSES[i % len(CLASSES)],
            )
        )
    return boxes


def _box_mesh(b: SyntheticBox, anchor: Anchor, transformer: Transformer) -> FlatMesh:
    ring = np.asarray(b.footprint().exterior.coords)[:-1]
    bottom = np.column_stack([ring, np.full(len(ring), BASE_H)])
    top = np.column_stack([ring, np.full(len(ring), BASE_H + b.height)])
    enu = nztm_to_enu(np.vstack([bottom, top]), anchor, transformer)
    return prism(enu[: len(ring)], enu[len(ring) :])


def _row(b: SyntheticBox) -> dict[str, Any]:
    return {
        "feature_id": b.feature_id,
        "feature_type": "building",
        "name": f"Synthetic box {b.index:02d}",
        "class": b.cls,
        "source_provider": "synthetic",
        "source_record_id": f"{b.index:02d}",
        "product_version": __version__,
        "height_m": b.height,
        "height_confidence": 0.0,
        "height_source": "default",
        "lod": "LoD1",
        "reconstruction_method": "synthetic_box",
        "synthetic_appearance": 1,
    }


def _write_tile(
    path: Path, boxes: list[SyntheticBox], meshes: dict[int, FlatMesh]
) -> tuple[Box, int]:
    boxes = sorted(boxes, key=lambda b: b.feature_id)
    mesh, owner = merge([meshes[b.index] for b in boxes])
    colors = np.array([CLASS_RGBA[boxes[o].cls] for o in owner], dtype=np.uint8)
    spec = PrimitiveSpec(
        positions=enu_to_gltf(mesh.positions),
        normals=enu_to_gltf(mesh.normals),
        indices=mesh.indices,
        feature_ids=owner,
        colors=colors,
        material=MaterialSpec("buildings", roughness=0.85),
        label="buildings",
    )
    size = write_glb(path, [spec], build_property_table([_row(b) for b in boxes]))
    return Box.from_points(mesh.positions), size


def _sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def product_fingerprint(aoi_sha: str, grid: Grid) -> str:
    canon = json.dumps(
        {
            "aoi_sha256": aoi_sha,
            "algorithm_version": ALGORITHM_VERSION,
            "generator": __version__,
            "grid": grid.fingerprint(),
            "schema": f"{SCHEMA_ID}@{SCHEMA_VERSION}",
        },
        sort_keys=True,
    )
    return hashlib.sha256(canon.encode()).hexdigest()


def build_skeleton(aoi_path: Path, output_root: Path, grid: Grid | None = None) -> Path:
    """Build the synthetic product. Returns the immutable product directory."""
    grid = grid or Grid.load()
    transformer = vertical_transformer()
    anchor = anchor_from_aoi(aoi_path, transformer)
    aoi = load_aoi_nztm(aoi_path)
    aoi_sha = _sha256(aoi_path)
    fp = product_fingerprint(aoi_sha, grid)
    _guard_real_products(output_root / AOI_ID)
    product = output_root / AOI_ID / fp[:16]
    layer_dir = product / "layers" / "buildings"

    boxes = lattice_boxes(aoi)
    meshes = {b.index: _box_mesh(b, anchor, transformer) for b in boxes}
    owner_l3: dict[int, Cell] = {}
    for b in boxes:
        rp = b.footprint().representative_point()
        if not aoi.contains(rp):
            raise ValueError(f"{b.feature_id} lies outside the AOI")
        owner_l3[b.index] = grid.cell_at(grid.max_level, rp.x, rp.y)

    groups: dict[Cell, list[SyntheticBox]] = {}
    for b in boxes:
        groups.setdefault(owner_l3[b.index], []).append(b)
        groups.setdefault(owner_l3[b.index].ancestor(1), []).append(b)

    contents: dict[Cell, TileContent] = {}
    sizes: dict[str, int] = {}
    for cell in sorted(groups):
        uri = content_uri(cell)
        box, size = _write_tile(layer_dir / uri, groups[cell], meshes)
        contents[cell] = TileContent(uri, box)
        sizes[uri] = size

    spec = LAYERS["buildings"]
    layer_doc = layer_tileset(spec, contents, grid, anchor)
    write_json(layer_dir / "tileset.json", layer_doc)
    layer_box = Box.union(c.box for c in contents.values())
    write_json(
        product / "tileset.json",
        root_tileset(
            [LayerRef("buildings", "layers/buildings/tileset.json", layer_box, spec.root_error)],
            anchor,
        ),
    )
    _write_companion(product, boxes, owner_l3, grid)
    write_json(product / "attribution.json", ATTRIBUTION)
    (product / "ATTRIBUTION.md").write_text(_attribution_md(), encoding="utf-8")
    manifest = {
        "kind": KIND,
        "aoi_id": AOI_ID,
        "aoi_sha256": aoi_sha,
        "product_fp": fp,
        "generator": f"3dgeo-tiles {__version__}",
        "algorithm_version": ALGORITHM_VERSION,
        "schema": f"{SCHEMA_ID}@{SCHEMA_VERSION}",
        "grid": {"id": grid.config.id, "sha256": grid.fingerprint()},
        "anchor": {
            "projected": [anchor.x, anchor.y],
            "projected_crs": crs.region().horizontal_crs,
            "H": anchor.H,
            "vertical_crs": crs.region().vertical_crs,
            "lon": anchor.lon,
            "lat": anchor.lat,
            "h_ellipsoidal": anchor.h,
        },
        "layers": ["buildings"],
        "files": {
            str(p.relative_to(product)): _sha256(p)
            for p in sorted(product.rglob("*"))
            if p.is_file() and p.name != "manifest.json"
        },
    }
    write_json(product / "manifest.json", manifest)
    write_json(output_root / AOI_ID / "latest.json", {"product": fp[:16]})
    log.info("skeleton built", product=str(product), boxes=len(boxes), tiles=len(contents))
    return product


ATTRIBUTION: dict[str, Any] = {
    "sources": [
        {
            "source_id": "synthetic",
            "title": "Synthetic boxes (M2 walking skeleton)",
            "licence": "AGPL-3.0-or-later (generated by 3DGeo-Tiles; no source data)",
            "attribution": "Synthetic geometry generated by 3DGeo-Tiles. Not real buildings.",
        }
    ]
}


def _attribution_md() -> str:
    lines = ["# Attribution", ""]
    for s in ATTRIBUTION["sources"]:
        lines += [f"## {s['title']}", "", f"- Licence: {s['licence']}", f"- {s['attribution']}", ""]
    return "\n".join(lines)


def _write_companion(
    product: Path, boxes: list[SyntheticBox], owner_l3: dict[int, Cell], grid: Grid
) -> None:
    rows = []
    for b in sorted(boxes, key=lambda b: b.feature_id):
        l3 = owner_l3[b.index]
        rows.append(
            {
                **_row(b),
                "style_profile": "",
                "geometry": b.footprint(),
                "tile_ids": [grid.tile_id(l3.ancestor(1)), grid.tile_id(l3)],
                "ground_elev_m": BASE_H,
                "roof_elev_max_m": BASE_H + b.height,
                "vertical_datum": "EPSG:7839",
                "source_release": "",
                "source_properties": "{}",
                "licence_refs": ["synthetic"],
                "reconstruction_params": "{}",
                "algorithm_version": ALGORITHM_VERSION,
                "fallback_reason": "",
            }
        )
    gdf = gpd.GeoDataFrame(rows, geometry="geometry", crs=NZTM)
    out = product / "metadata" / "features.parquet"
    out.parent.mkdir(parents=True, exist_ok=True)
    gdf.to_parquet(out, index=False)
