"""GLB writer with EXT_mesh_features + EXT_structural_metadata (plan §5.4, D9).

Built from ``reference/spikes/make_glb_with_metadata.py``. Rules it enforces:

- one buffer, one scene; one mesh and node per primitive (one material each);
- POSITION is FLOAT VEC3 with exact ``min``/``max``;
- indices are UNSIGNED_SHORT below 65,536 vertices, else UNSIGNED_INT;
- ``_FEATURE_ID_0`` is UNSIGNED_SHORT with ``byteStride`` 4 (each element padded to
  4 bytes; the validator rejects tightly packed UINT16), or FLOAT when a table has
  65,535 rows or more;
- every bufferView starts on an 8-byte boundary and its ``byteLength`` is exactly
  ``count * elementSize`` (no oversize views);
- no timestamps; the generator string is ``3dgeo-tiles <version>``.

Final GLBs must never pass through trimesh export or gltfpack (C13, C14).
"""

from __future__ import annotations

import os
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from pygltflib import (
    ARRAY_BUFFER,
    ELEMENT_ARRAY_BUFFER,
    FLOAT,
    GLTF2,
    UNSIGNED_BYTE,
    UNSIGNED_INT,
    UNSIGNED_SHORT,
    Accessor,
    Asset,
    Attributes,
    Buffer,
    BufferView,
    Image,
    Material,
    Mesh,
    Node,
    PbrMetallicRoughness,
    Primitive,
    Sampler,
    Scene,
    Texture,
    TextureInfo,
)

from three_dgeo_tiles import __version__
from three_dgeo_tiles.gltf.metadata import PropertyTable, feature_schema

GENERATOR = f"3dgeo-tiles {__version__}"
ALIGN = 8
#: Above this many features the feature-id attribute switches from UINT16 to FLOAT.
UINT16_FEATURE_LIMIT = 65535
#: glTF sampler constants
LINEAR = 9729
LINEAR_MIPMAP_LINEAR = 9987
CLAMP_TO_EDGE = 33071
REPEAT = 10497


class GlbError(ValueError):
    """Inputs cannot be written as a valid GLB."""


@dataclass(frozen=True)
class TextureSpec:
    """An embedded base-colour image (§5.4 as amended in M10, ADR 0021).

    ``repeat`` tiles it (REPEAT wrap, for shared procedural textures addressed in
    metres); otherwise it is clamped (per-tile images such as terrain or a roof atlas).
    """

    data: bytes
    mime: str = "image/jpeg"
    repeat: bool = False


@dataclass(frozen=True)
class MaterialSpec:
    """A material. ``textured`` uses the GLB-wide ``texture`` argument (terrain);
    ``texture`` carries the material's own image. On a lit layer the texture multiplies
    COLOR_0, which stays the fallback colour."""

    name: str
    base_color: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)
    metallic: float = 0.0
    roughness: float = 0.9
    unlit: bool = False
    textured: bool = False
    double_sided: bool = False
    alpha_blend: bool = False
    texture: TextureSpec | None = None


@dataclass
class PrimitiveSpec:
    """One triangle primitive in glTF space (y-up, metres about the anchor).

    ``feature_ids`` holds, per vertex, the row index into the GLB's property table.
    """

    positions: npt.NDArray[np.floating[Any]]
    indices: npt.NDArray[np.integer[Any]]
    feature_ids: npt.NDArray[np.integer[Any]]
    material: MaterialSpec
    label: str
    normals: npt.NDArray[np.floating[Any]] | None = None
    colors: npt.NDArray[np.uint8] | None = None  # (n, 4) RGBA 0..255
    texcoords: npt.NDArray[np.floating[Any]] | None = None
    name: str | None = None
    extras: dict[str, Any] = field(default_factory=dict)


class _BufferBuilder:
    def __init__(self) -> None:
        self.data = bytearray()
        self.views: list[BufferView] = []

    def add(self, blob: bytes, *, target: int | None = None, stride: int | None = None) -> int:
        if not blob:
            raise GlbError("bufferViews must not be empty")
        self.data += b"\0" * ((-len(self.data)) % ALIGN)
        self.views.append(
            BufferView(
                buffer=0,
                byteOffset=len(self.data),
                byteLength=len(blob),
                target=target,
                byteStride=stride,
            )
        )
        self.data += blob
        return len(self.views) - 1

    def finish(self) -> bytes:
        self.data += b"\0" * ((-len(self.data)) % 4)
        return bytes(self.data)


def _check_primitive(p: PrimitiveSpec, feature_count: int) -> None:
    n = len(p.positions)
    if p.positions.ndim != 2 or p.positions.shape[1] != 3 or n == 0:
        raise GlbError(f"{p.label}: positions must be (n>0, 3)")
    if p.indices.size == 0 or p.indices.size % 3:
        raise GlbError(f"{p.label}: indices must be a non-empty multiple of 3")
    if p.indices.min() < 0 or p.indices.max() >= n:
        raise GlbError(f"{p.label}: index out of range")
    if p.feature_ids.shape != (n,):
        raise GlbError(f"{p.label}: feature_ids must have one value per vertex")
    if feature_count and (p.feature_ids.min() < 0 or p.feature_ids.max() >= feature_count):
        raise GlbError(f"{p.label}: feature id outside the property table (0..{feature_count - 1})")
    for attr, width in (("normals", 3), ("colors", 4), ("texcoords", 2)):
        arr = getattr(p, attr)
        if arr is not None and arr.shape != (n, width):
            raise GlbError(f"{p.label}: {attr} must be ({n}, {width})")
    if not np.isfinite(p.positions).all():
        raise GlbError(f"{p.label}: non-finite positions")


def build_glb(
    primitives: Sequence[PrimitiveSpec],
    property_table: PropertyTable | None,
    schema: dict[str, Any] | None = None,
    texture: bytes | None = None,
    texture_mime: str = "image/jpeg",
) -> bytes:
    """Return GLB bytes. See :func:`write_glb`."""
    if not primitives:
        raise GlbError("at least one primitive is required")
    count = property_table.count if property_table is not None else 0
    for p in primitives:
        _check_primitive(p, count)
    if any(p.material.textured for p in primitives) and texture is None:
        raise GlbError("a textured material needs texture bytes")
    for p in primitives:
        if (p.material.textured or p.material.texture is not None) and p.texcoords is None:
            raise GlbError(f"{p.label}: a textured material needs texcoords")

    buf = _BufferBuilder()
    accessors: list[Accessor] = []

    def accessor(view: int, ctype: int, n: int, atype: str, **kw: Any) -> int:
        accessors.append(Accessor(bufferView=view, componentType=ctype, count=n, type=atype, **kw))
        return len(accessors) - 1

    # Materials: dedupe by spec, keep first-seen order (deterministic).
    material_index: dict[MaterialSpec, int] = {}
    materials: list[Material] = []
    texture_index: dict[TextureSpec, int] = {}
    sampler_index: dict[bool, int] = {}
    images: list[Image] = []
    textures: list[Texture] = []
    samplers: list[Sampler] = []
    extensions_used: set[str] = set()

    for p in primitives:
        m = p.material
        if m in material_index:
            continue
        pbr = PbrMetallicRoughness(
            baseColorFactor=list(m.base_color),
            metallicFactor=m.metallic,
            roughnessFactor=m.roughness,
        )
        tex: TextureSpec | None = m.texture
        if m.textured:
            assert texture is not None
            tex = TextureSpec(texture, texture_mime, repeat=False)
        if tex is not None:
            if tex not in texture_index:
                if tex.repeat not in sampler_index:
                    wrap = REPEAT if tex.repeat else CLAMP_TO_EDGE
                    sampler_index[tex.repeat] = len(samplers)
                    samplers.append(
                        Sampler(
                            magFilter=LINEAR,
                            minFilter=LINEAR_MIPMAP_LINEAR,
                            wrapS=wrap,
                            wrapT=wrap,
                        )
                    )
                images.append(Image(bufferView=buf.add(tex.data), mimeType=tex.mime))
                textures.append(Texture(sampler=sampler_index[tex.repeat], source=len(images) - 1))
                texture_index[tex] = len(textures) - 1
            pbr.baseColorTexture = TextureInfo(index=texture_index[tex])
        mat = Material(
            name=m.name,
            pbrMetallicRoughness=pbr,
            doubleSided=m.double_sided,
            alphaMode="BLEND" if m.alpha_blend else "OPAQUE",
        )
        if m.unlit:
            mat.extensions = {"KHR_materials_unlit": {}}
            extensions_used.add("KHR_materials_unlit")
        material_index[m] = len(materials)
        materials.append(mat)

    meshes: list[Mesh] = []
    nodes: list[Node] = []
    use_float_ids = count >= UINT16_FEATURE_LIMIT
    for p in primitives:
        n = len(p.positions)
        pos = np.ascontiguousarray(p.positions, dtype="<f4")
        attrs = Attributes()
        attrs.POSITION = accessor(
            buf.add(pos.tobytes(), target=ARRAY_BUFFER),
            FLOAT,
            n,
            "VEC3",
            min=[float(v) for v in pos.min(axis=0)],
            max=[float(v) for v in pos.max(axis=0)],
        )
        if p.normals is not None:
            nrm = np.ascontiguousarray(p.normals, dtype="<f4")
            attrs.NORMAL = accessor(buf.add(nrm.tobytes(), target=ARRAY_BUFFER), FLOAT, n, "VEC3")
        if p.texcoords is not None:
            uv = np.ascontiguousarray(p.texcoords, dtype="<f4")
            attrs.TEXCOORD_0 = accessor(
                buf.add(uv.tobytes(), target=ARRAY_BUFFER), FLOAT, n, "VEC2"
            )
        if p.colors is not None:
            col = np.ascontiguousarray(p.colors, dtype=np.uint8)
            attrs.COLOR_0 = accessor(
                buf.add(col.tobytes(), target=ARRAY_BUFFER),
                UNSIGNED_BYTE,
                n,
                "VEC4",
                normalized=True,
            )
        prim_ext: dict[str, Any] = {}
        if property_table is not None:
            if use_float_ids:
                fid_blob = p.feature_ids.astype("<f4").tobytes()
                fid_acc = accessor(buf.add(fid_blob, target=ARRAY_BUFFER), FLOAT, n, "SCALAR")
            else:
                padded = np.zeros((n, 2), dtype="<u2")
                padded[:, 0] = p.feature_ids
                fid_acc = accessor(
                    buf.add(padded.tobytes(), target=ARRAY_BUFFER, stride=4),
                    UNSIGNED_SHORT,
                    n,
                    "SCALAR",
                )
            attrs._FEATURE_ID_0 = fid_acc
            prim_ext["EXT_mesh_features"] = {
                "featureIds": [
                    {"featureCount": count, "attribute": 0, "propertyTable": 0, "label": p.label}
                ]
            }
            extensions_used.add("EXT_mesh_features")
        idx = p.indices.ravel()
        if n < 65536:
            idx_blob, idx_type = idx.astype("<u2").tobytes(), UNSIGNED_SHORT
        else:
            idx_blob, idx_type = idx.astype("<u4").tobytes(), UNSIGNED_INT
        ind = accessor(buf.add(idx_blob, target=ELEMENT_ARRAY_BUFFER), idx_type, idx.size, "SCALAR")
        prim = Primitive(
            attributes=attrs,
            indices=ind,
            material=material_index[p.material],
            mode=4,
            extensions=prim_ext or None,
        )
        mesh = Mesh(name=p.name or p.label, primitives=[prim])
        if p.extras:
            mesh.extras = p.extras
        meshes.append(mesh)
        nodes.append(Node(mesh=len(meshes) - 1))

    root_ext: dict[str, Any] = {}
    if property_table is not None:
        props: dict[str, Any] = {}
        for pcol in property_table.columns:
            entry: dict[str, Any] = {"values": buf.add(pcol.values)}
            if pcol.string_offsets is not None:
                entry["stringOffsets"] = buf.add(pcol.string_offsets)
                entry["stringOffsetType"] = "UINT32"
            props[pcol.name] = entry
        root_ext["EXT_structural_metadata"] = {
            "schema": schema if schema is not None else feature_schema(),
            "propertyTables": [
                {"class": property_table.class_name, "count": count, "properties": props}
            ],
        }
        extensions_used.add("EXT_structural_metadata")

    blob = buf.finish()
    g = GLTF2(asset=Asset(version="2.0", generator=GENERATOR))
    g.buffers = [Buffer(byteLength=len(blob))]
    g.bufferViews = buf.views
    g.accessors = accessors
    g.materials = materials
    g.meshes = meshes
    g.nodes = nodes
    g.scenes = [Scene(nodes=list(range(len(nodes))))]
    g.scene = 0
    if images:
        g.images, g.samplers, g.textures = images, samplers, textures
    if root_ext:
        g.extensions = root_ext
    g.extensionsUsed = sorted(extensions_used)
    g.set_binary_blob(blob)
    out: bytes = b"".join(g.save_to_bytes())
    return out


def write_glb(
    path: Path,
    primitives: Sequence[PrimitiveSpec],
    property_table: PropertyTable | None,
    schema: dict[str, Any] | None = None,
    texture: bytes | None = None,
) -> int:
    """Write a GLB atomically (tmp + ``os.replace``). Returns its size in bytes."""
    data = build_glb(primitives, property_table, schema, texture)
    path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(dir=path.parent, prefix=".tmp-", suffix=".glb")
    try:
        with os.fdopen(fd, "wb") as fh:
            fh.write(data)
        Path(tmp).replace(path)
    except BaseException:
        Path(tmp).unlink(missing_ok=True)
        raise
    return len(data)
