# SPDX-License-Identifier: AGPL-3.0-or-later
"""Tiling grid, bounding volumes and tileset writers (plan §5.1–5.3)."""

from __future__ import annotations

import math

import pytest
import shapely

from three_dgeo_tiles.crs import Anchor, geodetic_to_ecef
from three_dgeo_tiles.tiles.bounds import Box, region_from_box
from three_dgeo_tiles.tiles.grid import Cell, Grid, GridConfig
from three_dgeo_tiles.tiles.tileset import (
    DEFAULT_TILES_VERSION,
    LAYERS,
    ROOT_GEOMETRIC_ERROR,
    LayerRef,
    TileContent,
    content_uri,
    layer_tileset,
    root_tileset,
)


@pytest.fixture(scope="module")
def grid() -> Grid:
    return Grid.load()


@pytest.fixture(scope="module")
def anchor() -> Anchor:
    lon, lat, h = 172.652590, -43.382565, 12.168
    e = geodetic_to_ecef(lon, lat, h)
    return Anchor(1571859.47, 5196641.98, 0.0, lon, lat, h, (e[0], e[1], e[2]))


def test_grid_config(grid: Grid) -> None:
    assert [grid.cell_size(i) for i in grid.iter_levels()] == [2048, 1024, 512, 256]
    assert grid.max_level == 3
    assert len(grid.fingerprint()) == 64
    with pytest.raises(ValueError, match="halve"):
        GridConfig(
            id="x",
            crs="EPSG:2193",
            origin=(0, 0),
            levels=({"level": 0, "cell_size_m": 100}, {"level": 1, "cell_size_m": 60}),  # type: ignore[arg-type]
            tile_id_format="{level}",
        )


def test_cells_and_ids(grid: Grid) -> None:
    c = grid.cell_at(3, 1571859.47, 5196641.98)
    assert c == Cell(3, 1571859 // 256, 5196641 // 256)
    assert grid.tile_id(c) == f"nztm-q/3/{c.ix}/{c.iy}"
    assert c.ancestor(0) == grid.cell_at(0, 1571859.47, 5196641.98)
    assert c.parent() in [Cell(2, c.ix // 2, c.iy // 2)]
    assert c in c.parent().children()
    x0, y0, x1, _y1 = grid.bounds(c)
    assert x1 - x0 == 256 and x0 <= 1571859.47 < x1
    # half-open: a point on the boundary belongs to the upper cell
    assert grid.cell_at(3, x1, y0).ix == c.ix + 1
    with pytest.raises(ValueError):
        Cell(0, 0, 0).parent()


def test_cells_intersecting(grid: Grid) -> None:
    poly = shapely.box(1024.0 * 3 + 10, 1024.0 * 5 + 10, 1024.0 * 4 + 10, 1024.0 * 5 + 20)
    cells = grid.cells_intersecting(1, poly)
    assert cells == [Cell(1, 3, 5), Cell(1, 4, 5)]
    # touching only along an edge is not an intersection
    edge = shapely.box(1024.0 * 3, 0, 1024.0 * 4, 10)
    assert grid.cells_intersecting(1, edge) == [Cell(1, 3, 0)]


def test_box_json_and_union() -> None:
    a = Box((0, 0, 0), (10, 4, 2))
    b = Box((-5, 1, 1), (1, 2, 8))
    u = Box.union([a, b])
    assert u.min == (-5, 0, 0) and u.max == (10, 4, 8)
    assert u.contains(a) and u.contains(b) and not a.contains(u)
    j = a.to_3dtiles()
    assert len(j) == 12
    assert j[:3] == [5.0, 2.0, 1.0]
    assert j[3] >= 5.0 and j[7] >= 2.0 and j[11] >= 1.0  # padded, never smaller


def test_region_encloses_box(anchor: Anchor) -> None:
    box = Box((-1200, -1200, -5), (1200, 1200, 60))
    w, s, e, n, lo, hi = region_from_box(box, anchor)
    assert w < math.radians(anchor.lon) < e and s < math.radians(anchor.lat) < n
    assert lo < anchor.h - 5 and hi > anchor.h + 60
    assert hi - lo < 70


def _contents(grid: Grid) -> dict[Cell, TileContent]:
    l3a = grid.cell_at(3, 1571000, 5196000)
    l3b = grid.cell_at(3, 1572200, 5197000)
    out = {}
    for i, c in enumerate([l3a, l3b, l3a.ancestor(1), l3b.ancestor(1)]):
        out[c] = TileContent(content_uri(c), Box((i * 10.0, 0, 0), (i * 10.0 + 5, 5, 5)))
    return out


def _walk(node: dict) -> list[dict]:  # type: ignore[type-arg]
    return [node, *[n for c in node.get("children", []) for n in _walk(c)]]


def test_layer_tileset_structure(grid: Grid, anchor: Anchor) -> None:
    doc = layer_tileset(LAYERS["buildings"], _contents(grid), grid, anchor)
    root = doc["root"]
    assert doc["asset"]["version"] == DEFAULT_TILES_VERSION
    assert doc["schema"]["id"] == "three_dgeo_tiles"
    assert len(root["transform"]) == 16 and root["transform"][15] == 1.0
    assert "content" not in root and root["refine"] == "REPLACE"
    assert root["geometricError"] == 60.0
    nodes = _walk(root)
    with_content = [n for n in nodes if "content" in n]
    assert len(with_content) == 4
    errs = {n["content"]["uri"].split("/")[1]: n["geometricError"] for n in with_content}
    assert errs == {"1": 4.0, "3": 0.0}
    for n in nodes:  # child errors never exceed the parent's
        for c in n.get("children", []):
            assert c["geometricError"] <= n["geometricError"]
    # Below the layer root every node has content: empty L0 and L2 nodes are collapsed,
    # because a viewer stops refining at an empty node and draws nothing (ADR 0016).
    assert all("content" in n for n in nodes[1:])
    for l1 in root["children"]:
        assert l1["content"]["uri"].startswith("tiles/1/")
        assert [c["content"]["uri"][:8] for c in l1["children"]] == ["tiles/3/"]


def test_water_always_refines_like_the_terrain(grid: Grid, anchor: Anchor) -> None:
    """Hub #24 (Mamirauá): water with the §5.3 start error vanished beyond ~2 km."""
    c = grid.cell_at(2, 1571000, 5196000)
    doc = layer_tileset(
        LAYERS["water"], {c: TileContent("tiles/2/a.glb", Box((0, 0, 0), (1, 1, 1)))}, grid, anchor
    )
    assert doc["root"]["geometricError"] == ROOT_GEOMETRIC_ERROR == doc["geometricError"]
    assert LAYERS["water"].root_error >= LAYERS["terrain"].root_error


def test_layer_tileset_rejects_unknown_level(grid: Grid, anchor: Anchor) -> None:
    c = grid.cell_at(2, 1571000, 5196000)
    with pytest.raises(ValueError, match="level 2"):
        layer_tileset(
            LAYERS["buildings"], {c: TileContent("x.glb", Box((0, 0, 0), (1, 1, 1)))}, grid, anchor
        )


def test_root_tileset(anchor: Anchor) -> None:
    refs = [
        LayerRef("water", "layers/water/tileset.json", Box((0, 0, 0), (5, 5, 1)), 60.0),
        LayerRef("buildings", "layers/buildings/tileset.json", Box((0, 0, 0), (9, 9, 9)), 60.0),
    ]
    doc = root_tileset(refs, anchor)
    assert doc["geometricError"] == 1000.0
    kids = doc["root"]["children"]
    assert [k["extras"]["layer"] for k in kids] == ["buildings", "water"]
    assert all(len(k["boundingVolume"]["region"]) == 6 for k in kids)
    assert "transform" not in doc["root"]
