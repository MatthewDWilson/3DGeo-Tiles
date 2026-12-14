# SPDX-License-Identifier: AGPL-3.0-or-later
"""Mid-level canopy surfaces (#52, ADR 0049)."""

from __future__ import annotations

import numpy as np

from three_dgeo_tiles.vegetation.midcanopy import Mosaic, block_mean, cell_blocks, surface


def _mosaic(share: np.ndarray, height: np.ndarray, ground: float = 10.0) -> Mosaic:
    return Mosaic(share, height, np.full(share.shape, ground), 0.0, 40.0, 4.0)


def _face_normals(xyz: np.ndarray, tris: np.ndarray) -> np.ndarray:
    return np.cross(xyz[tris[:, 1]] - xyz[tris[:, 0]], xyz[tris[:, 2]] - xyz[tris[:, 0]])


def test_block_mean() -> None:
    a = np.arange(16, dtype=float).reshape(4, 4)
    assert block_mean(a, 2).tolist() == [[2.5, 4.5], [10.5, 12.5]]


def test_cell_blocks_share_and_height() -> None:
    chm = np.zeros((8, 8))
    chm[:4, :4] = 12.0  # NW quarter is bush
    chm[0, 7] = 1.0  # below the minimum height
    keep = np.ones((2, 2), dtype=bool)
    b = cell_blocks(chm, (0, 0, 8, 8), 0.5, 2.0, 2.0, keep, np.full((2, 2), 5.0))
    m = Mosaic.build({(0.0, 4.0): b}, (0.0, 0.0, 4.0, 4.0), 2.0)
    assert m.share.tolist() == [[1.0, 0.0], [0.0, 0.0]]
    assert m.height[0, 0] == 12.0 and m.ground[1, 1] == 5.0


def test_no_canopy_no_mesh() -> None:
    m = _mosaic(np.zeros((10, 10)), np.zeros((10, 10)))
    assert surface(m, (0.0, 0.0, 40.0, 40.0), 2.0) is None


def test_surface_faces_up_and_walls_face_out() -> None:
    share = np.zeros((10, 10))
    share[3:7, 3:7] = 1.0
    m = _mosaic(share, share * 15.0)
    s = surface(m, (0.0, 0.0, 40.0, 40.0), 2.0)
    assert s is not None
    assert s.canopy_area == 16 * 16.0 and s.mean_height == 15.0
    n = _face_normals(s.xyz, s.tris)
    flat = np.abs(n[:, 2]) > 1e-9
    assert (n[flat, 2] > 0).all()  # tops and rounded edges face up
    centre = s.xyz.mean(axis=0)
    walls = ~flat
    mid = s.xyz[s.tris[walls]].mean(axis=1)
    outward = np.einsum("ij,ij->i", n[walls][:, :2], (mid - centre)[:, :2])
    assert walls.sum() == 16 * 2 and (outward > 0).all()
    # Interior nodes are ground + canopy; the walls reach below the ground.
    assert s.xyz[:, 2].max() == 25.0 and s.xyz[:, 2].min() == 10.0 - 0.5


def test_neighbouring_cells_share_edge_heights() -> None:
    share = np.zeros((10, 10))
    share[2:8, 2:8] = 1.0
    height = share * np.linspace(5, 20, 10)[None, :]
    m = _mosaic(share, height)
    west = surface(m, (0.0, 0.0, 20.0, 40.0), 2.0)
    east = surface(m, (20.0, 0.0, 40.0, 40.0), 2.0)
    assert west is not None and east is not None

    def edge(s: object) -> dict[float, float]:
        xyz = s.xyz  # type: ignore[attr-defined]
        on = np.isclose(xyz[:, 0], 20.0) & (xyz[:, 2] > 10.0)
        return {round(y, 3): round(z, 3) for y, z in zip(xyz[on, 1], xyz[on, 2], strict=True)}

    assert edge(west) == edge(east) and edge(west)


def test_level_averages_blocks() -> None:
    share = np.ones((4, 4))
    m = _mosaic(share, share * 8.0).level(2)
    assert m.res == 8.0 and m.share.shape == (2, 2) and (m.height == 8.0).all()


def test_tree_mean_colour_weights_by_crown_area() -> None:
    """#52: the surface takes the trees' crown colours, crown-area weighted over the
    point's cell and its neighbours; points with no tree nearby keep the palette."""
    import numpy as np

    from three_dgeo_tiles.vegetation.stage import tree_mean_colour

    xy = np.array([[1.0, 1.0], [2.0, 1.0], [100.0, 100.0]])
    rgb = np.array([[100.0, 0, 0], [0, 100.0, 0], [0, 0, 200.0]])
    w = np.array([3.0, 1.0, 1.0])
    pts = np.array([[1.5, 1.5], [5.0, 1.5], [50.0, 50.0], [101.0, 101.0]])
    col, have = tree_mean_colour((xy, rgb, w), pts, 4.0)
    assert have.tolist() == [True, True, False, True]
    assert col[0].tolist() == [75, 25, 0]
    assert col[1].tolist() == [75, 25, 0]  # a neighbouring cell
    assert col[3].tolist() == [0, 0, 200]
