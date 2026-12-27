# SPDX-License-Identifier: AGPL-3.0-or-later
"""Convert a CC0 glTF tree (Poly Haven) to the spike's model layout (ADR 0082).

- **Bark:** every primitive except the leaves, merged and simplified with meshoptimizer
  (``meshopt_simplify``, then ``meshopt_simplifySloppy`` if that stalls on the twigs).
- **Leaves:** modelled leaves (millions of triangles) become leaf cards. Leaf triangle
  centroids are binned in a voxel grid; each occupied voxel gets two crossed quads at
  the mean leaf position, sized to the voxel.

Writes ``<name>.json`` plus ``<name>.<part>.<attr>.bin`` (as ``eztree_export.mjs`` does).
The input is untrusted data: run with ``python -I``, the glTF path as an argument.

    pixi run python -I scripts/spike_instancing/convert_gltf_tree.py \\
        <model.gltf> <out-dir> <name> --leaves <material-name> --bark-tris 12000 --cards 4000
"""

from __future__ import annotations

import argparse
import ctypes
import json
import sys
from pathlib import Path

import numpy as np

from three_dgeo_tiles.gltf.meshopt import _lib

COMPONENTS = {5126: ("<f4", 4), 5125: ("<u4", 4), 5123: ("<u2", 2), 5121: ("u1", 1)}
WIDTH = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}


def read_accessor(doc: dict, base: Path, i: int) -> np.ndarray:
    a = doc["accessors"][i]
    v = doc["bufferViews"][a["bufferView"]]
    buf = doc["buffers"][v["buffer"]]
    uri = buf["uri"]
    if "/" in uri or "\\" in uri or uri.startswith("."):
        raise ValueError(f"refusing buffer uri {uri!r}")
    dt, size = COMPONENTS[a["componentType"]]
    n = WIDTH[a["type"]]
    off = v.get("byteOffset", 0) + a.get("byteOffset", 0)
    stride = v.get("byteStride", 0) or size * n
    raw = np.memmap(base / uri, dtype="u1", mode="r")
    if stride == size * n:
        out = np.frombuffer(raw[off : off + a["count"] * stride].tobytes(), dtype=dt)
    else:
        rows = np.lib.stride_tricks.as_strided(
            raw[off:], shape=(a["count"], size * n), strides=(stride, 1)
        )
        out = np.frombuffer(np.ascontiguousarray(rows).tobytes(), dtype=dt)
    return out.reshape(a["count"], n) if n > 1 else out


def simplify(pos: np.ndarray, idx: np.ndarray, target_tris: int) -> np.ndarray:
    lib = _lib()
    p = np.ascontiguousarray(pos, dtype=np.float32)
    i = np.ascontiguousarray(idx, dtype=np.uint32)
    dest = np.empty_like(i)
    err = ctypes.c_float()
    target = target_tris * 3
    lib.meshopt_simplify.restype = ctypes.c_size_t
    n = lib.meshopt_simplify(
        dest.ctypes.data_as(ctypes.c_void_p), i.ctypes.data_as(ctypes.c_void_p),
        ctypes.c_size_t(len(i)), p.ctypes.data_as(ctypes.c_void_p), ctypes.c_size_t(len(p)),
        ctypes.c_size_t(12), ctypes.c_size_t(target), ctypes.c_float(0.05), ctypes.c_uint(0),
        ctypes.byref(err),
    )  # fmt: skip
    if n > target * 1.2:
        lib.meshopt_simplifySloppy.restype = ctypes.c_size_t
        n = lib.meshopt_simplifySloppy(
            dest.ctypes.data_as(ctypes.c_void_p), i.ctypes.data_as(ctypes.c_void_p),
            ctypes.c_size_t(len(i)), p.ctypes.data_as(ctypes.c_void_p), ctypes.c_size_t(len(p)),
            ctypes.c_size_t(12), None, ctypes.c_size_t(target), ctypes.c_float(1.0),
            ctypes.byref(err),
        )  # fmt: skip
    return dest[:n]


def compact(pos, nrm, uv, idx):  # type: ignore[no-untyped-def]
    used, inv = np.unique(idx, return_inverse=True)
    return pos[used], nrm[used], uv[used], inv.astype(np.uint32)


def leaf_cards(cent: np.ndarray, nrm: np.ndarray, cards: int, seed: int = 3):  # type: ignore[no-untyped-def]
    rng = np.random.default_rng(seed)
    lo, hi = cent.min(0), cent.max(0)
    vol = float(np.prod(hi - lo))
    # voxel size giving about ``cards`` occupied voxels (leaves fill a shell, so refine)
    size = (vol / cards) ** (1 / 3)
    for _ in range(12):
        keys = np.floor((cent - lo) / size).astype(np.int64)
        uniq = np.unique(keys, axis=0)
        if abs(len(uniq) - cards) < 0.1 * cards:
            break
        size *= (len(uniq) / cards) ** 0.5
    keys = np.floor((cent - lo) / size).astype(np.int64)
    uniq, inv = np.unique(keys, axis=0, return_inverse=True)
    inv = inv.ravel()
    k = len(uniq)
    centre = np.zeros((k, 3))
    np.add.at(centre, inv, cent)
    count = np.bincount(inv, minlength=k)[:, None]
    centre /= count
    pos, nr, uv, idx = [], [], [], []
    half = size * 0.75
    for c in range(k):
        az = rng.uniform(0, np.pi)
        for a in (az, az + np.pi / 2):  # two crossed quads
            u = np.array([np.cos(a), 0.0, np.sin(a)]) * half
            v = np.array([0.0, 1.0, 0.0]) * half
            tilt = rng.normal(0, 0.3, 3) * half
            q = centre[c] + np.array([-u - v + tilt, u - v + tilt, u + v - tilt, -u + v - tilt])
            n = np.cross(u, v)
            n /= np.linalg.norm(n)
            b = len(pos) * 4
            pos.append(q)
            nr.append(np.tile(n, (4, 1)))
            # glTF: v = 0 is the image's top (the card's top)
            uv.append([[0, 1], [1, 1], [1, 0], [0, 0]])
            idx.append([b, b + 1, b + 2, b, b + 2, b + 3])
    return (
        np.concatenate(pos).astype(np.float32),
        np.concatenate(nr).astype(np.float32),
        np.asarray(uv, dtype=np.float32).reshape(-1, 2),
        np.asarray(idx, dtype=np.uint32).ravel(),
    )


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("gltf", type=Path)
    ap.add_argument("out", type=Path)
    ap.add_argument("name")
    ap.add_argument("--leaves", required=True, help="material name of the leaves")
    ap.add_argument("--bark-tris", type=int, default=12000)
    ap.add_argument("--cards", type=int, default=4000)
    ap.add_argument("--source", default="")
    a = ap.parse_args()
    doc = json.loads(a.gltf.read_text(encoding="utf-8"))
    base = a.gltf.parent
    mats = [m["name"] for m in doc["materials"]]
    bark = ([], [], [], [])
    leaves_c, leaves_n = [], []
    for mesh in doc["meshes"]:
        for prim in mesh["primitives"]:
            at = prim["attributes"]
            pos = read_accessor(doc, base, at["POSITION"]).astype(np.float32)
            idx = read_accessor(doc, base, prim["indices"]).astype(np.uint32).ravel()
            if mats[prim["material"]] == a.leaves:
                tri = pos[idx.reshape(-1, 3)]
                leaves_c.append(tri.mean(axis=1))
                leaves_n.append(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]))
                continue
            off = sum(len(x) for x in bark[0])
            bark[0].append(pos)
            bark[1].append(read_accessor(doc, base, at["NORMAL"]).astype(np.float32))
            bark[2].append(read_accessor(doc, base, at["TEXCOORD_0"]).astype(np.float32))
            bark[3].append(idx + off)
    bp, bn, bu, bi = (np.concatenate(x) for x in bark)
    bi = simplify(bp, bi, a.bark_tris)
    bp, bn, bu, bi = compact(bp, bn, bu, bi)
    lp, ln, lu, li = leaf_cards(np.concatenate(leaves_c), np.concatenate(leaves_n), a.cards)
    a.out.mkdir(parents=True, exist_ok=True)
    meta = {"preset": a.name, "seed": 0, "generator": a.source or str(a.gltf.name),
            "licence": "CC0-1.0 (Poly Haven); simplified and leaf cards generated here",
            "parts": {}}  # fmt: skip
    for part, arrays in (("branches", (bp, bn, bu, bi)), ("leaves", (lp, ln, lu, li))):
        files = {}
        for key, arr in zip(("position", "normal", "uv", "index"), arrays, strict=True):
            f = f"{a.name}.{part}.{key}.bin"
            (a.out / f).write_bytes(np.ascontiguousarray(arr).tobytes())
            files[key] = f
        meta["parts"][part] = {"vertices": len(arrays[0]), "triangles": len(arrays[3]) // 3,
                               "files": files}  # fmt: skip
    (a.out / f"{a.name}.json").write_text(json.dumps(meta, indent=2))
    sys.stdout.write(f"{a.name}: bark {len(bi) // 3} tris, leaves {len(li) // 3} tris (cards)\n")


if __name__ == "__main__":
    main()
