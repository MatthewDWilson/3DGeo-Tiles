# SPDX-License-Identifier: AGPL-3.0-or-later
"""Small mesh helpers shared by the mesh stages (flat-shaded prisms, normals).

All coordinates here are local ENU metres (z-up). Triangles are counter-clockwise
seen from outside. :func:`three_dgeo_tiles.crs.enu_to_gltf` is a proper rotation,
so winding survives the axis swap to glTF.
"""

from __future__ import annotations

from dataclasses import dataclass

import mapbox_earcut
import numpy as np
import numpy.typing as npt

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.uint32]


@dataclass(frozen=True)
class FlatMesh:
    """Flat-shaded triangles: vertices are duplicated per face."""

    positions: FloatArray  # (n, 3) ENU
    normals: FloatArray  # (n, 3)
    indices: IndexArray  # (m,)

    def __len__(self) -> int:
        return len(self.positions)


def signed_area(ring: npt.ArrayLike) -> float:
    """Shoelace area of a 2D ring (positive when counter-clockwise)."""
    p = np.asarray(ring, dtype=np.float64)[:, :2]
    x, y = p[:, 0], p[:, 1]
    return float(0.5 * (np.dot(x, np.roll(y, -1)) - np.dot(np.roll(x, -1), y)))


def triangulate_ring(ring_xy: npt.ArrayLike) -> IndexArray:
    """Earcut a simple polygon ring (no holes); triangles come out counter-clockwise."""
    p = np.asarray(ring_xy, dtype=np.float64)[:, :2]
    tris = mapbox_earcut.triangulate_float64(p, np.array([len(p)], dtype=np.uint32))
    tris = np.asarray(tris, dtype=np.uint32).reshape(-1, 3)
    a, b, c = p[tris[:, 0]], p[tris[:, 1]], p[tris[:, 2]]
    cross = (b[:, 0] - a[:, 0]) * (c[:, 1] - a[:, 1]) - (b[:, 1] - a[:, 1]) * (c[:, 0] - a[:, 0])
    flip = cross < 0
    tris[flip] = tris[flip][:, [0, 2, 1]]
    return tris.ravel()


def prism(bottom: npt.ArrayLike, top: npt.ArrayLike, *, with_bottom: bool = True) -> FlatMesh:
    """Flat-shaded prism between two rings of the same footprint.

    ``bottom`` and ``top`` are (k, 3) ENU rings (not closed), vertex i of ``top``
    directly above vertex i of ``bottom``. Either orientation is accepted.
    """
    b = np.asarray(bottom, dtype=np.float64)
    t = np.asarray(top, dtype=np.float64)
    if b.shape != t.shape or b.ndim != 2 or b.shape[1] != 3 or len(b) < 3:
        raise ValueError("bottom and top must both be (k>=3, 3)")
    if signed_area(b) < 0:
        b, t = b[::-1].copy(), t[::-1].copy()
    pos: list[FloatArray] = []
    nrm: list[FloatArray] = []
    idx: list[IndexArray] = []
    base = 0

    def face(verts: FloatArray, tris: IndexArray) -> None:
        nonlocal base
        tri = verts[tris.reshape(-1, 3)]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]).sum(axis=0)
        n = n / (np.linalg.norm(n) or 1.0)
        pos.append(verts)
        nrm.append(np.tile(n, (len(verts), 1)))
        idx.append((tris + base).astype(np.uint32))
        base += len(verts)

    cap = triangulate_ring(t[:, :2])
    face(t, cap)  # roof, normal up
    if with_bottom:
        face(b, cap.reshape(-1, 3)[:, [0, 2, 1]].ravel())  # floor, normal down
    k = len(b)
    quad = np.array([0, 1, 2, 0, 2, 3], dtype=np.uint32)
    for i in range(k):
        j = (i + 1) % k
        face(np.array([b[i], b[j], t[j], t[i]]), quad)
    return FlatMesh(np.vstack(pos), np.vstack(nrm), np.concatenate(idx))


def merge(meshes: list[FlatMesh]) -> tuple[FlatMesh, npt.NDArray[np.int64]]:
    """Concatenate meshes; also return, per vertex, the index of its source mesh."""
    offsets = np.cumsum([0, *[len(m) for m in meshes[:-1]]])
    positions = np.vstack([m.positions for m in meshes])
    normals = np.vstack([m.normals for m in meshes])
    indices = np.concatenate([m.indices + o for m, o in zip(meshes, offsets, strict=True)])
    owner = np.repeat(np.arange(len(meshes)), [len(m) for m in meshes])
    return FlatMesh(positions, normals, indices.astype(np.uint32)), owner
