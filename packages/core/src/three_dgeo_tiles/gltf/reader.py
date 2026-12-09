"""Read back the GLBs this package writes (for QA and tests; not a general reader)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import numpy.typing as npt
from pygltflib import GLTF2

_DTYPES = {5120: "i1", 5121: "u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}
_WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


@dataclass
class GlbPrimitive:
    positions: npt.NDArray[np.float32]  # glTF y-up
    indices: npt.NDArray[np.int64]  # (k, 3)
    texcoords: npt.NDArray[np.float32] | None
    image: bytes | None


def _accessor(g: GLTF2, blob: bytes, index: int) -> npt.NDArray[np.generic]:
    acc = g.accessors[index]
    view = g.bufferViews[acc.bufferView]
    width = _WIDTH[acc.type]
    dtype = np.dtype(_DTYPES[acc.componentType])
    start = (view.byteOffset or 0) + (acc.byteOffset or 0)
    stride = view.byteStride or dtype.itemsize * width
    raw = np.frombuffer(blob, dtype=np.uint8, count=stride * acc.count, offset=start)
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
    for mesh in g.meshes:
        for prim in mesh.primitives:
            pos = _accessor(g, blob, prim.attributes.POSITION).astype(np.float32)
            idx = _accessor(g, blob, prim.indices).astype(np.int64).reshape(-1, 3)
            uv = None
            if prim.attributes.TEXCOORD_0 is not None:
                uv = _accessor(g, blob, prim.attributes.TEXCOORD_0).astype(np.float32)
            out.append(GlbPrimitive(pos, idx, uv, image))
    return out
