# SPDX-License-Identifier: AGPL-3.0-or-later
"""Read back the GLBs this package writes (for QA and tests; not a general reader)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from pygltflib import GLTF2

from three_dgeo_tiles.gltf import meshopt

_DTYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


@dataclass
class GlbPrimitive:
    positions: npt.NDArray[np.float32]  # glTF y-up
    indices: npt.NDArray[np.int64]  # (k, 3)
    texcoords: npt.NDArray[np.float32] | None
    image: bytes | None
    feature_ids: npt.NDArray[np.int64] | None = None  # per vertex
    colors: npt.NDArray[np.uint8] | None = None  # per vertex RGBA
    texcoords1: npt.NDArray[np.float32] | None = None  # TEXCOORD_1


def _view_data(g: GLTF2, blob: bytes, index: int) -> tuple[bytes, int]:
    """The bytes holding bufferView ``index`` and the view's offset in them; an
    ``EXT_meshopt_compression`` view is decoded first (ADR 0026)."""
    view = g.bufferViews[index]
    ext = (view.extensions or {}).get("EXT_meshopt_compression")
    if ext is None:
        return blob, view.byteOffset or 0
    start = ext.get("byteOffset", 0)
    data = blob[start : start + ext["byteLength"]]
    return meshopt.decode(data, ext["count"], ext["byteStride"], ext["mode"]), 0


def _accessor(g: GLTF2, blob: bytes, index: int) -> npt.NDArray[np.generic]:
    acc = g.accessors[index]
    view = g.bufferViews[acc.bufferView]
    width = _WIDTH[acc.type]
    dtype = np.dtype(_DTYPES[acc.componentType])
    data, offset = _view_data(g, blob, acc.bufferView)
    start = offset + (acc.byteOffset or 0)
    stride = view.byteStride or dtype.itemsize * width
    raw = np.frombuffer(data, dtype=np.uint8, count=stride * acc.count, offset=start)
    rows = raw.reshape(acc.count, stride)[:, : dtype.itemsize * width]
    values = np.ascontiguousarray(rows).view(dtype).reshape(acc.count, width)
    return values[:, 0] if width == 1 else values


def read_glb(path: Path) -> list[GlbPrimitive]:
    g = GLTF2.load_binary(str(path))
    blob = g.binary_blob()
    image = None
    if g.images:
        view = g.bufferViews[g.images[0].bufferView]
        image = blob[view.byteOffset : view.byteOffset + view.byteLength]
    out = []
    # Quantized positions carry their scale and offset on the node (KHR_mesh_quantization).
    node_of = {n.mesh: n for n in g.nodes or [] if n.mesh is not None}
    for m, mesh in enumerate(g.meshes):
        node = node_of.get(m)
        for prim in mesh.primitives:
            pos64 = _accessor(g, blob, prim.attributes.POSITION).astype(np.float64)
            if node is not None and (node.scale or node.translation):
                pos64 = pos64 * np.asarray(node.scale or [1.0, 1.0, 1.0])
                pos64 = pos64 + np.asarray(node.translation or [0.0, 0.0, 0.0])
            pos = pos64.astype(np.float32)
            idx = _accessor(g, blob, prim.indices).astype(np.int64).reshape(-1, 3)
            uv = None
            if prim.attributes.TEXCOORD_0 is not None:
                uv = _accessor(g, blob, prim.attributes.TEXCOORD_0).astype(np.float32)
            fid = getattr(prim.attributes, "_FEATURE_ID_0", None)
            fids = None if fid is None else _accessor(g, blob, fid).astype(np.int64)
            col = None
            if prim.attributes.COLOR_0 is not None:
                col = _accessor(g, blob, prim.attributes.COLOR_0).astype(np.uint8)
            uv1 = None
            if prim.attributes.TEXCOORD_1 is not None:
                uv1 = _accessor(g, blob, prim.attributes.TEXCOORD_1).astype(np.float32)
            out.append(GlbPrimitive(pos, idx, uv, image, fids, col, uv1))
    return out


def read_property_table(path: Path) -> dict[str, list[Any]]:
    """Columns of the GLB's first EXT_structural_metadata property table (STRING,
    FLOAT32, UINT32 and UINT8 properties)."""
    g = GLTF2.load_binary(str(path))
    blob = g.binary_blob()
    ext = (g.extensions or {}).get("EXT_structural_metadata")
    if not ext or not ext.get("propertyTables"):
        return {}
    props = ext["schema"]["classes"]
    table = ext["propertyTables"][0]
    cls = props[table["class"]]["properties"]

    def view(i: int) -> bytes:
        v = g.bufferViews[i]
        return bytes(blob[(v.byteOffset or 0) : (v.byteOffset or 0) + v.byteLength])

    out: dict[str, list[Any]] = {}
    for name, p in table["properties"].items():
        ptype = cls[name].get("componentType") or cls[name]["type"]
        if ptype == "STRING":
            offs = np.frombuffer(view(p["stringOffsets"]), "<u4")
            vals = view(p["values"])
            out[name] = [vals[offs[i] : offs[i + 1]].decode() for i in range(len(offs) - 1)]
        else:
            dtype = {"FLOAT32": "<f4", "UINT32": "<u4", "UINT8": "u1"}[ptype]
            out[name] = np.frombuffer(view(p["values"]), dtype)[: table["count"]].tolist()
    return out
