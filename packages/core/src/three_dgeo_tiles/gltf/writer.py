# SPDX-License-Identifier: AGPL-3.0-or-later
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

With a :class:`GltfEncoding` (ADR 0026), ``quantize`` stores POSITION as SHORT
(uniform scale and offset on the node) and NORMAL as normalized BYTE, both padded to
4-byte elements (``KHR_mesh_quantization``); ``meshopt`` encodes every vertex and
index bufferView with ``EXT_meshopt_compression`` (images and property tables stay
plain). Both extensions are then required.

Final GLBs must never pass through trimesh export or gltfpack (C13, C14).
"""

from __future__ import annotations

import os
import struct
import tempfile
from collections.abc import Sequence
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
from pygltflib import (
    ARRAY_BUFFER,
    BYTE,
    ELEMENT_ARRAY_BUFFER,
    FLOAT,
    GLTF2,
    SHORT,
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
    NormalMaterialTexture,
    OcclusionTextureInfo,
    PbrMetallicRoughness,
    Primitive,
    Sampler,
    Scene,
    Texture,
    TextureInfo,
)

from three_dgeo_tiles import __version__
from three_dgeo_tiles.gltf import meshopt
from three_dgeo_tiles.gltf.metadata import PropertyTable, feature_schema
from three_dgeo_tiles.logging import get_logger

log = get_logger(__name__)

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
class GltfEncoding:
    """How vertex data is stored (ADR 0026); the default is plain FLOAT, uncompressed."""

    quantize: bool = False
    meshopt: bool = False

    @classmethod
    def from_config(cls, cfg: Any) -> GltfEncoding:
        """The effective encoding: meshopt falls back to off (quantization only) when
        the library cannot be used (:func:`meshopt.available`)."""
        eff = effective_config(cfg)
        return cls(bool(eff.get("quantize", False)), bool(eff.get("meshopt", False)))


def effective_config(cfg: Any) -> dict[str, Any]:
    """The ``gltf`` config as it will be applied: ``meshopt`` is turned off, with a
    warning, when libmeshoptimizer is missing or fails its self-test (#24). Stage
    fingerprints use this, so a fallback build never reuses meshopt tiles."""
    eff = dict(cfg or {})
    if eff.get("meshopt"):
        reason = meshopt.available()
        if reason is not None:
            _warn_fallback(reason)
            eff["meshopt"] = False
    return eff


@cache
def _warn_fallback(reason: str) -> None:
    log.warning("meshopt unavailable, writing quantization only", reason=reason)


#: Quantized positions use this many steps either side of the centre.
POSITION_STEPS = 32767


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
class TextureSlot:
    """A texture in a material's normal or occlusion slot (workstream H, ADR 0109).

    ``texcoord`` is the UV set it reads: 0, or 1 for ``PrimitiveSpec.texcoords1``.
    ``scale`` multiplies that UV set (``KHR_texture_transform``), so a tiling map can
    reuse a tile-wide UV set with no extra vertex data. ``strength`` is the normal
    map's ``scale`` or the occlusion map's ``strength``.
    """

    texture: TextureSpec
    texcoord: int = 0
    scale: tuple[float, float] | None = None
    strength: float = 1.0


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
    #: ``alphaMode: MASK`` with this cutoff (leaf cards); None: opaque or blend.
    alpha_cutoff: float | None = None
    texture: TextureSpec | None = None
    #: Tangent-space normal map and occlusion map (red channel); None writes nothing.
    normal_texture: TextureSlot | None = None
    occlusion_texture: TextureSlot | None = None
    #: The share of the base colour shown whatever the light, per channel
    #: (``emissiveFactor``; the base-colour texture, if any, is also the emissive
    #: texture, at no cost in bytes). None writes nothing.
    self_lit: tuple[float, float, float] | None = None


@dataclass
class PrimitiveSpec:
    """One triangle primitive in glTF space (y-up, metres about the anchor).

    ``feature_ids`` holds, per vertex, the row index into the GLB's property table.
    ``extra_feature_ids`` (label, per-vertex values) adds a second set, ``_FEATURE_ID_1``,
    with no property table: the season code of ADR 0092 on the vegetation layer's
    non-instanced primitives (ADR 0095). ``None`` (the default) writes nothing more.
    """

    positions: npt.NDArray[np.floating[Any]]
    indices: npt.NDArray[np.integer[Any]]
    feature_ids: npt.NDArray[np.integer[Any]]
    material: MaterialSpec
    label: str
    normals: npt.NDArray[np.floating[Any]] | None = None
    colors: npt.NDArray[np.uint8] | None = None  # (n, 4) RGBA 0..255
    texcoords: npt.NDArray[np.floating[Any]] | None = None
    #: A second UV set (``TEXCOORD_1``), for a :class:`TextureSlot` with ``texcoord=1``.
    texcoords1: npt.NDArray[np.floating[Any]] | None = None
    #: Unit tangents with handedness, (n, 4), for a normal map (``TANGENT``). Without
    #: them a viewer derives the tangent space itself, and the validator warns.
    tangents: npt.NDArray[np.floating[Any]] | None = None
    name: str | None = None
    extras: dict[str, Any] = field(default_factory=dict)
    extra_feature_ids: tuple[str, npt.NDArray[np.integer[Any]]] | None = None


class _BufferBuilder:
    def __init__(self, compress: bool = False) -> None:
        self.data = bytearray()
        self.views: list[BufferView] = []
        self.compress = compress
        self.fallback = 0  # byte length of the (data-less) fallback buffer 1

    def add(
        self,
        blob: bytes,
        *,
        target: int | None = None,
        stride: int | None = None,
        element: int | None = None,
        count: int | None = None,
    ) -> int:
        """Add a bufferView. With compression on, views given an ``element`` size and
        ``count`` (vertex attributes, or indices with ``target`` ELEMENT_ARRAY_BUFFER)
        are meshopt-encoded into buffer 0 and point into the fallback buffer 1."""
        if not blob:
            raise GlbError("bufferViews must not be empty")
        self.data += b"\0" * ((-len(self.data)) % ALIGN)
        if self.compress and element is not None and count is not None:
            if target == ELEMENT_ARRAY_BUFFER:
                idx = np.frombuffer(blob, dtype="<u2" if element == 2 else "<u4")
                enc, mode = meshopt.encode_triangles(idx, int(idx.max()) + 1), "TRIANGLES"
            else:
                enc, mode = meshopt.encode_vertices(blob, count, element), "ATTRIBUTES"
            self.fallback += (-self.fallback) % ALIGN
            view = BufferView(
                buffer=1,
                byteOffset=self.fallback,
                byteLength=len(blob),
                target=target,
                byteStride=stride,
            )
            view.extensions = {
                "EXT_meshopt_compression": {
                    "buffer": 0,
                    "byteOffset": len(self.data),
                    "byteLength": len(enc),
                    "byteStride": element,
                    "count": count,
                    "mode": mode,
                }
            }
            self.views.append(view)
            self.fallback += len(blob)
            self.data += enc
            return len(self.views) - 1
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
    for attr, width in (
        ("normals", 3),
        ("colors", 4),
        ("texcoords", 2),
        ("texcoords1", 2),
        ("tangents", 4),
    ):
        arr = getattr(p, attr)
        if arr is not None and arr.shape != (n, width):
            raise GlbError(f"{p.label}: {attr} must be ({n}, {width})")
    if not np.isfinite(p.positions).all():
        raise GlbError(f"{p.label}: non-finite positions")
    for name in ("normal_texture", "occlusion_texture"):
        slot: TextureSlot | None = getattr(p.material, name)
        if slot is None:
            continue
        if slot.texcoord not in (0, 1):
            raise GlbError(f"{p.label}: {name} texcoord must be 0 or 1")
        if (p.texcoords if slot.texcoord == 0 else p.texcoords1) is None:
            raise GlbError(f"{p.label}: {name} needs UV set {slot.texcoord}")
        if slot.scale is not None and not all(np.isfinite(v) and v > 0 for v in slot.scale):
            raise GlbError(f"{p.label}: {name} scale must be positive")
    lit = p.material.self_lit
    if lit is not None and not (len(lit) == 3 and all(0.0 <= float(v) <= 1.0 for v in lit)):
        raise GlbError(f"{p.label}: self_lit must be three values in 0..1")
    if p.material.normal_texture is not None and p.normals is None:
        raise GlbError(f"{p.label}: a normal map needs normals")
    if p.tangents is not None:
        if p.normals is None:
            raise GlbError(f"{p.label}: tangents need normals")
        if not np.isin(p.tangents[:, 3], (-1.0, 1.0)).all():
            raise GlbError(f"{p.label}: tangent handedness (w) must be 1 or -1")


def build_glb(
    primitives: Sequence[PrimitiveSpec],
    property_table: PropertyTable | None,
    schema: dict[str, Any] | None = None,
    texture: bytes | None = None,
    texture_mime: str = "image/jpeg",
    encoding: GltfEncoding | None = None,
    extra_table: PropertyTable | None = None,
) -> bytes:
    """Return GLB bytes. See :func:`write_glb`.

    ``extra_table`` is property table 1, the one the primitives' extra feature-ID set
    points to (ADR 0095; ``schema`` must declare its class). Without it the extra set
    has no property table.
    """
    enc = encoding or GltfEncoding()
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

    buf = _BufferBuilder(compress=enc.meshopt)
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

    def add_texture(tex: TextureSpec) -> int:
        """Index of the texture for ``tex``; the image is embedded once per GLB."""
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
        return texture_index[tex]

    def slot_fields(slot: TextureSlot, strength_key: str) -> dict[str, Any]:
        """The textureInfo fields of a slot; UV set 0 and no transform are left out."""
        out: dict[str, Any] = {strength_key: slot.strength}
        if slot.texcoord:
            out["texCoord"] = slot.texcoord
        if slot.scale is not None:
            out["extensions"] = {"KHR_texture_transform": {"scale": list(slot.scale)}}
            extensions_used.add("KHR_texture_transform")
        return out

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
            pbr.baseColorTexture = TextureInfo(index=add_texture(tex))
        mat = Material(
            name=m.name,
            pbrMetallicRoughness=pbr,
            doubleSided=m.double_sided,
            alphaMode="BLEND" if m.alpha_blend else "OPAQUE",
        )
        if m.normal_texture is not None:
            slot = m.normal_texture
            mat.normalTexture = NormalMaterialTexture(
                index=add_texture(slot.texture), **slot_fields(slot, "scale")
            )
        if m.occlusion_texture is not None:
            slot = m.occlusion_texture
            mat.occlusionTexture = OcclusionTextureInfo(
                index=add_texture(slot.texture), **slot_fields(slot, "strength")
            )
        if m.self_lit is not None:
            mat.emissiveFactor = list(m.self_lit)
            if pbr.baseColorTexture is not None:
                mat.emissiveTexture = TextureInfo(index=pbr.baseColorTexture.index)
        if m.alpha_cutoff is not None:
            mat.alphaMode = "MASK"
            mat.alphaCutoff = m.alpha_cutoff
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
        attrs = Attributes()
        node = Node(mesh=len(meshes))
        if enc.quantize:
            p64 = np.asarray(p.positions, dtype=np.float64)
            lo, hi = p64.min(axis=0), p64.max(axis=0)
            centre = (lo + hi) / 2
            scale = max(float((hi - lo).max()) / 2 / POSITION_STEPS, 1e-6)
            q = np.rint((p64 - centre) / scale).astype("<i2")
            padded = np.zeros((n, 4), dtype="<i2")
            padded[:, :3] = q
            attrs.POSITION = accessor(
                buf.add(padded.tobytes(), target=ARRAY_BUFFER, stride=8, element=8, count=n),
                SHORT,
                n,
                "VEC3",
                min=[int(v) for v in q.min(axis=0)],
                max=[int(v) for v in q.max(axis=0)],
            )
            node.translation = [float(v) for v in centre]
            node.scale = [scale, scale, scale]
            extensions_used.add("KHR_mesh_quantization")
        else:
            pos = np.ascontiguousarray(p.positions, dtype="<f4")
            attrs.POSITION = accessor(
                buf.add(pos.tobytes(), target=ARRAY_BUFFER, element=12, count=n),
                FLOAT,
                n,
                "VEC3",
                min=[float(v) for v in pos.min(axis=0)],
                max=[float(v) for v in pos.max(axis=0)],
            )
        if p.normals is not None:
            if enc.quantize:
                nb = np.zeros((n, 4), dtype="i1")
                # A zero-area triangle has no normal (NaN); write 0 for it explicitly, as the
                # cast did on x86, so the bytes are defined on every platform.
                unit = np.nan_to_num(np.asarray(p.normals, dtype=np.float64), nan=0.0)
                nb[:, :3] = np.clip(np.rint(unit * 127), -127, 127)
                attrs.NORMAL = accessor(
                    buf.add(nb.tobytes(), target=ARRAY_BUFFER, stride=4, element=4, count=n),
                    BYTE,
                    n,
                    "VEC3",
                    normalized=True,
                )
            else:
                nrm = np.ascontiguousarray(p.normals, dtype="<f4")
                attrs.NORMAL = accessor(
                    buf.add(nrm.tobytes(), target=ARRAY_BUFFER, element=12, count=n),
                    FLOAT,
                    n,
                    "VEC3",
                )
        if p.texcoords is not None:
            uv = np.ascontiguousarray(p.texcoords, dtype="<f4")
            attrs.TEXCOORD_0 = accessor(
                buf.add(uv.tobytes(), target=ARRAY_BUFFER, element=8, count=n), FLOAT, n, "VEC2"
            )
        if p.texcoords1 is not None:
            uv1 = np.ascontiguousarray(p.texcoords1, dtype="<f4")
            attrs.TEXCOORD_1 = accessor(
                buf.add(uv1.tobytes(), target=ARRAY_BUFFER, element=8, count=n), FLOAT, n, "VEC2"
            )
        if p.tangents is not None:
            tan = np.ascontiguousarray(p.tangents, dtype="<f4")
            attrs.TANGENT = accessor(
                buf.add(tan.tobytes(), target=ARRAY_BUFFER, element=16, count=n), FLOAT, n, "VEC4"
            )
        if p.colors is not None:
            col = np.ascontiguousarray(p.colors, dtype=np.uint8)
            attrs.COLOR_0 = accessor(
                buf.add(col.tobytes(), target=ARRAY_BUFFER, element=4, count=n),
                UNSIGNED_BYTE,
                n,
                "VEC4",
                normalized=True,
            )
        prim_ext: dict[str, Any] = {}
        if property_table is not None:
            if use_float_ids:
                fid_blob = p.feature_ids.astype("<f4").tobytes()
                fid_acc = accessor(
                    buf.add(fid_blob, target=ARRAY_BUFFER, element=4, count=n), FLOAT, n, "SCALAR"
                )
            else:
                fids = np.zeros((n, 2), dtype="<u2")
                fids[:, 0] = p.feature_ids
                fid_acc = accessor(
                    buf.add(fids.tobytes(), target=ARRAY_BUFFER, stride=4, element=4, count=n),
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
            if p.extra_feature_ids is not None:
                xlabel, xvals = p.extra_feature_ids
                xv = np.asarray(xvals).ravel()
                if xv.shape[0] != n:
                    raise ValueError(f"extra feature IDs: {xv.shape[0]} values for {n} vertices")
                if use_float_ids:
                    x_acc = accessor(
                        buf.add(
                            xv.astype("<f4").tobytes(), target=ARRAY_BUFFER, element=4, count=n
                        ),
                        FLOAT,
                        n,
                        "SCALAR",
                    )
                else:
                    xf = np.zeros((n, 2), dtype="<u2")
                    xf[:, 0] = xv
                    x_acc = accessor(
                        buf.add(xf.tobytes(), target=ARRAY_BUFFER, stride=4, element=4, count=n),
                        UNSIGNED_SHORT,
                        n,
                        "SCALAR",
                    )
                attrs._FEATURE_ID_1 = x_acc
                xset: dict[str, Any] = {
                    "featureCount": max(1, len(np.unique(xv))),
                    "attribute": 1,
                    "label": xlabel,
                }
                if extra_table is not None:
                    if xv.size and (xv.min() < 0 or xv.max() >= extra_table.count):
                        raise GlbError(
                            f"{xlabel}: feature id outside its property table "
                            f"(0..{extra_table.count - 1})"
                        )
                    xset["propertyTable"] = 1
                prim_ext["EXT_mesh_features"]["featureIds"].append(xset)
        idx = p.indices.ravel()
        if n < 65536:
            idx_blob, idx_type, isize = idx.astype("<u2").tobytes(), UNSIGNED_SHORT, 2
        else:
            idx_blob, idx_type, isize = idx.astype("<u4").tobytes(), UNSIGNED_INT, 4
        ind = accessor(
            buf.add(idx_blob, target=ELEMENT_ARRAY_BUFFER, element=isize, count=idx.size),
            idx_type,
            idx.size,
            "SCALAR",
        )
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
        nodes.append(node)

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
        if extra_table is not None:
            xprops: dict[str, Any] = {}
            for pcol in extra_table.columns:
                xentry: dict[str, Any] = {"values": buf.add(pcol.values)}
                if pcol.string_offsets is not None:
                    xentry["stringOffsets"] = buf.add(pcol.string_offsets)
                    xentry["stringOffsetType"] = "UINT32"
                xprops[pcol.name] = xentry
            root_ext["EXT_structural_metadata"]["propertyTables"].append(
                {"class": extra_table.class_name, "count": extra_table.count, "properties": xprops}
            )
        extensions_used.add("EXT_structural_metadata")

    blob = buf.finish()
    g = GLTF2(asset=Asset(version="2.0", generator=GENERATOR))
    g.buffers = [Buffer(byteLength=len(blob))]
    if buf.fallback:
        fallback = Buffer(byteLength=buf.fallback + (-buf.fallback) % 4)
        fallback.extensions = {"EXT_meshopt_compression": {"fallback": True}}
        g.buffers.append(fallback)
        extensions_used.add("EXT_meshopt_compression")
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
    required = sorted(extensions_used & {"KHR_mesh_quantization", "EXT_meshopt_compression"})
    if required:
        g.extensionsRequired = required
    if buf.fallback:
        # pygltflib's save_to_bytes merges buffers, which would drop the fallback
        # buffer; pack the two chunks directly (same JSON serialization and padding).
        return _pack_glb(g.gltf_to_json(separators=(",", ":"), indent=None), blob)
    g.set_binary_blob(blob)
    out: bytes = b"".join(g.save_to_bytes())
    return out


def _pack_glb(json_text: str, blob: bytes) -> bytes:
    """GLB container: 12-byte header, JSON chunk padded with spaces so that the BIN
    data starts 8-byte aligned, then the BIN chunk (already 4-byte padded)."""
    js = json_text.encode("utf-8")
    js += b" " * ((-(12 + 8 + len(js))) % ALIGN)
    total = 12 + 8 + len(js) + 8 + len(blob)
    return b"".join(
        [
            b"glTF",
            struct.pack("<II", 2, total),
            struct.pack("<I", len(js)),
            b"JSON",
            js,
            struct.pack("<I", len(blob)),
            b"BIN\x00",
            blob,
        ]
    )


def write_glb(
    path: Path,
    primitives: Sequence[PrimitiveSpec],
    property_table: PropertyTable | None,
    schema: dict[str, Any] | None = None,
    texture: bytes | None = None,
    encoding: GltfEncoding | None = None,
    extra_table: PropertyTable | None = None,
) -> int:
    """Write a GLB atomically (tmp + ``os.replace``). Returns its size in bytes."""
    data = build_glb(
        primitives, property_table, schema, texture, encoding=encoding, extra_table=extra_table
    )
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
