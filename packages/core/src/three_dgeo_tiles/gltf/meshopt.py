# SPDX-License-Identifier: AGPL-3.0-or-later
"""meshoptimizer encoders for ``EXT_meshopt_compression`` (ADR 0026), via ctypes.

The library is the conda-forge ``meshoptimizer`` package (MIT), pinned in
``pixi.lock``. ``EXT_meshopt_compression`` defines vertex codec version 0 and index
codec version 1; both are set explicitly so that a library default can never change
what we write. Encoding is deterministic: the same bytes in give the same bytes out.

If the library is missing, does not load or fails :func:`available`'s round trip,
builds fall back to quantization only (option A on #24): :class:`GltfEncoding` turns
meshopt off with a warning, and the stage fingerprints use the effective encoding.
"""

from __future__ import annotations

import ctypes
import sys
from functools import cache
from pathlib import Path

import numpy as np
import numpy.typing as npt

VERTEX_VERSION = 0
INDEX_VERSION = 1


class MeshoptError(RuntimeError):
    pass


@cache
def _lib() -> ctypes.CDLL:
    candidates = [Path(sys.prefix) / "lib" / "libmeshoptimizer.so"]
    for path in candidates:
        if path.exists():
            lib = ctypes.CDLL(str(path))
            break
    else:
        raise MeshoptError("libmeshoptimizer.so not found in the environment (pixi install)")
    size_t = ctypes.c_size_t
    lib.meshopt_encodeVertexBufferBound.restype = size_t
    lib.meshopt_encodeVertexBufferBound.argtypes = [size_t, size_t]
    lib.meshopt_encodeVertexBuffer.restype = size_t
    lib.meshopt_encodeVertexBuffer.argtypes = [
        ctypes.c_void_p,
        size_t,
        ctypes.c_void_p,
        size_t,
        size_t,
    ]
    lib.meshopt_encodeIndexBufferBound.restype = size_t
    lib.meshopt_encodeIndexBufferBound.argtypes = [size_t, size_t]
    lib.meshopt_encodeIndexBuffer.restype = size_t
    lib.meshopt_encodeIndexBuffer.argtypes = [ctypes.c_void_p, size_t, ctypes.c_void_p, size_t]
    lib.meshopt_encodeVertexVersion.restype = None
    lib.meshopt_encodeVertexVersion.argtypes = [ctypes.c_int]
    lib.meshopt_encodeIndexVersion.restype = None
    lib.meshopt_encodeIndexVersion.argtypes = [ctypes.c_int]
    lib.meshopt_encodeVertexVersion(VERTEX_VERSION)
    lib.meshopt_encodeIndexVersion(INDEX_VERSION)
    return lib


def encode_vertices(data: bytes, count: int, stride: int) -> bytes:
    """``ATTRIBUTES`` mode: ``count`` elements of ``stride`` bytes (a multiple of 4)."""
    if stride % 4 or not 0 < stride <= 256 or len(data) != count * stride:
        raise MeshoptError(f"bad vertex buffer: {len(data)} bytes, {count} x {stride}")
    lib = _lib()
    cap = lib.meshopt_encodeVertexBufferBound(count, stride)
    out = ctypes.create_string_buffer(cap)
    src = ctypes.create_string_buffer(data, len(data))
    n = lib.meshopt_encodeVertexBuffer(out, cap, src, count, stride)
    if n == 0:
        raise MeshoptError("meshopt_encodeVertexBuffer failed")
    return out.raw[:n]


def encode_triangles(indices: npt.NDArray[np.integer], vertex_count: int) -> bytes:
    """``TRIANGLES`` mode for a triangle list (the encoder works on 32-bit indices; the
    byte stride of the decoded data is set by the bufferView, 2 or 4)."""
    idx = np.ascontiguousarray(indices.ravel(), dtype="<u4")
    if idx.size % 3:
        raise MeshoptError("index count must be a multiple of 3")
    lib = _lib()
    cap = lib.meshopt_encodeIndexBufferBound(idx.size, vertex_count)
    out = ctypes.create_string_buffer(cap)
    n = lib.meshopt_encodeIndexBuffer(out, cap, idx.ctypes.data, idx.size)
    if n == 0:
        raise MeshoptError("meshopt_encodeIndexBuffer failed")
    return out.raw[:n]


@cache
def _decoders() -> ctypes.CDLL:
    lib = _lib()
    size_t = ctypes.c_size_t
    for name in ("meshopt_decodeVertexBuffer", "meshopt_decodeIndexBuffer"):
        fn = getattr(lib, name)
        fn.restype = ctypes.c_int
        fn.argtypes = [ctypes.c_void_p, size_t, size_t, ctypes.c_void_p, size_t]
    return lib


def decode(data: bytes, count: int, stride: int, mode: str) -> bytes:
    """Decode one ``EXT_meshopt_compression`` bufferView (``ATTRIBUTES`` or ``TRIANGLES``;
    for this package's QA reader and tests)."""
    lib = _decoders()
    out = ctypes.create_string_buffer(count * stride)
    src = ctypes.create_string_buffer(data, len(data))
    if mode == "ATTRIBUTES":
        rc = lib.meshopt_decodeVertexBuffer(out, count, stride, src, len(data))
    elif mode == "TRIANGLES":
        rc = lib.meshopt_decodeIndexBuffer(out, count, stride, src, len(data))
    else:
        raise MeshoptError(f"unsupported mode {mode}")
    if rc != 0:
        raise MeshoptError(f"meshopt decode failed ({mode}, rc={rc})")
    return out.raw


@cache
def available() -> str | None:
    """None if the library loads and round-trips a small vertex and index buffer;
    otherwise the reason it cannot be used."""
    try:
        data = np.arange(64, dtype="<u4").tobytes()  # 16 vertices x 16 bytes
        if decode(encode_vertices(data, 16, 16), 16, 16, "ATTRIBUTES") != data:
            return "vertex round trip differs"
        tris = np.array([[0, 1, 2], [2, 1, 3]], dtype=np.uint32)
        out = np.frombuffer(decode(encode_triangles(tris, 4), 6, 4, "TRIANGLES"), "<u4")
        got = sorted(tuple(np.roll(t, -int(np.argmin(t)))) for t in out.reshape(-1, 3))
        want = sorted(tuple(np.roll(t, -int(np.argmin(t)))) for t in tris)
        if got != want:
            return "index round trip differs"
    except (OSError, AttributeError, MeshoptError) as exc:
        return f"{type(exc).__name__}: {exc}"
    return None
