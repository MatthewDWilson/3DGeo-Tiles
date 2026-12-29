# SPDX-License-Identifier: AGPL-3.0-or-later
"""Official 3D buildings from a 3D Tiles source (``tiles3d``, ADR 0042).

Reads the cached b3dm (or glb) leaf tiles of a ``buildings_3d`` lock entry and splits
them into buildings by ``_BATCHID``, with each building's batch-table properties,
triangles in the processing CRS (x, y, H) and, where the source is textured, the
UVs and the tile's image.

Coordinates: 3D Tiles content is ECEF, after the glTF node transforms, the y-up to
z-up rotation and ``RTC_CENTER``. Converting to geodetic gives lon, lat and a height.
With ``height_reference: orthometric`` (the ACT's tileset) that height is already H in
the source's vertical CRS; otherwise it is ellipsoidal and the region's geoid turns it
into H. lon/lat go to the processing CRS with :func:`crs.to_projected`, the same
operation as every other input.
"""

from __future__ import annotations

import json
import math
import struct
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import numpy.typing as npt
import shapely

from three_dgeo_tiles import crs
from three_dgeo_tiles.crs import ecef_to_geodetic

FloatArray = npt.NDArray[np.float64]
IndexArray = npt.NDArray[np.int64]

#: glTF y-up to 3D Tiles z-up (3D Tiles 1.0 §glTF transforms).
Y_UP_TO_Z_UP = np.array([[1.0, 0, 0, 0], [0, 0, -1.0, 0], [0, 1.0, 0, 0], [0, 0, 0, 1.0]])
COMPONENTS = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4, "MAT4": 16}
DTYPES = {5120: "<i1", 5121: "<u1", 5122: "<i2", 5123: "<u2", 5125: "<u4", 5126: "<f4"}


@dataclass
class Part:
    """Triangles of one building from one primitive: one material, maybe textured."""

    xyz: FloatArray  # (n, 3) processing CRS, H
    tris: IndexArray  # (k, 3) into xyz
    uv: FloatArray | None  # (n, 2) or None
    image: str | None  # key into :attr:`OfficialTile.images`


@dataclass
class OfficialBuilding:
    building_id: str
    properties: dict[str, Any]
    parts: list[Part] = field(default_factory=list)
    tile: str = ""

    @property
    def xyz(self) -> FloatArray:
        return np.concatenate([p.xyz for p in self.parts])

    def footprint(self) -> shapely.Geometry:
        """The union of the triangles seen from above (the drawn outline)."""
        polys = []
        for p in self.parts:
            t = p.xyz[p.tris][:, :, :2]
            area = 0.5 * np.abs(
                (t[:, 1, 0] - t[:, 0, 0]) * (t[:, 2, 1] - t[:, 0, 1])
                - (t[:, 2, 0] - t[:, 0, 0]) * (t[:, 1, 1] - t[:, 0, 1])
            )
            polys.extend(shapely.polygons(t[area > 1e-4]))
        return shapely.union_all(polys).buffer(0) if polys else shapely.Polygon()


@dataclass
class OfficialTile:
    images: dict[str, tuple[bytes, str]]  # key -> (bytes, mime)
    buildings: list[OfficialBuilding]


def _accessor(gltf: Mapping[str, Any], binary: bytes, index: int) -> npt.NDArray[Any]:
    acc = gltf["accessors"][index]
    view = gltf["bufferViews"][acc["bufferView"]]
    n, comps = int(acc["count"]), COMPONENTS[acc["type"]]
    dtype = np.dtype(DTYPES[acc["componentType"]])
    start = int(view.get("byteOffset", 0)) + int(acc.get("byteOffset", 0))
    stride = int(view.get("byteStride") or comps * dtype.itemsize)
    if stride == comps * dtype.itemsize:
        flat = np.frombuffer(binary, dtype=dtype, count=n * comps, offset=start)
        out = flat.reshape(n, comps) if comps > 1 else flat
    else:
        rows = np.lib.stride_tricks.as_strided(
            np.frombuffer(binary, dtype=np.uint8, offset=start),
            shape=(n, comps * dtype.itemsize),
            strides=(stride, 1),
        )
        out = rows.copy().view(dtype).reshape(n, comps)
        out = out if comps > 1 else out[:, 0]
    if acc.get("normalized") and dtype.kind in "iu":
        out = out.astype(np.float64) / np.iinfo(dtype).max
    return np.asarray(out)


class UnsupportedContentError(ValueError):
    """Content this release cannot read, e.g. a glTF 2.1 64-bit GLB (ADR 0087)."""


#: GLB container versions read. glTF 2.1 adds a 64-bit GLB (version 3) whose header the
#: 32-bit parsing below would misread (ADR 0087).
GLB_VERSIONS = (2,)


def _glb(data: bytes) -> tuple[dict[str, Any], bytes]:
    if data[:4] != b"glTF":
        raise ValueError("not a GLB")
    if len(data) < 20:
        raise ValueError("truncated GLB")
    version = struct.unpack("<I", data[4:8])[0]
    if version not in GLB_VERSIONS:
        raise UnsupportedContentError(
            f"GLB container version {version} is not supported (version 2 only; a 64-bit "
            "glTF 2.1 GLB is version 3; ADR 0087)"
        )
    jlen = struct.unpack("<I", data[12:16])[0]
    gltf = json.loads(data[20 : 20 + jlen])
    rest = data[20 + jlen :]
    binary = rest[8:] if len(rest) >= 8 else b""
    return gltf, binary


def read_b3dm(data: bytes) -> tuple[dict[str, Any], dict[str, Any], dict[str, Any], bytes]:
    """Feature table, batch table, glTF JSON and its binary chunk of a b3dm (or GLB)."""
    if data[:4] == b"glTF":
        gltf, binary = _glb(data)
        return {}, {}, gltf, binary
    if data[:4] != b"b3dm":
        raise ValueError("not a b3dm")
    ftj, ftb, btj, btb = struct.unpack("<IIII", data[12:28])
    o = 28
    ft = json.loads(data[o : o + ftj]) if ftj else {}
    o += ftj + ftb
    bt = json.loads(data[o : o + btj]) if btj else {}
    o += btj + btb
    gltf, binary = _glb(data[o:])
    return ft, bt, gltf, binary


def batch_properties(bt: Mapping[str, Any], n: int) -> list[dict[str, Any]]:
    """Per-batch properties: plain arrays, or a VCS-style ``attributes`` list of dicts."""
    out: list[dict[str, Any]] = [{} for _ in range(n)]
    for key, values in bt.items():
        if not isinstance(values, list) or len(values) != n:
            continue
        for i, v in enumerate(values):
            if key == "attributes" and isinstance(v, dict):
                out[i].update(v)
            elif not isinstance(v, (dict, list)):
                out[i][key] = v
    return out


def _draco_arrays(
    gltf: Mapping[str, Any], binary: bytes, prim: Mapping[str, Any]
) -> dict[str, npt.NDArray[Any]] | None:
    """Attributes and indices of a ``KHR_draco_mesh_compression`` primitive (swisstopo)."""
    ext = (prim.get("extensions") or {}).get("KHR_draco_mesh_compression")
    if ext is None:
        return None
    import DracoPy

    view = gltf["bufferViews"][ext["bufferView"]]
    start = int(view.get("byteOffset", 0))
    mesh = DracoPy.decode(binary[start : start + int(view["byteLength"])])
    by_id = {int(a["unique_id"]): np.asarray(a["data"]) for a in getattr(mesh, "attributes", [])}
    out: dict[str, npt.NDArray[Any]] = {"indices": np.asarray(mesh.faces).reshape(-1)}
    for name, uid in ext["attributes"].items():
        if name == "POSITION":
            out[name] = np.asarray(mesh.points, dtype=np.float64).reshape(-1, 3)
        elif int(uid) in by_id:
            data = by_id[int(uid)]
            out[name] = data.reshape(len(data), -1) if data.ndim > 1 else data
    return out


def _node_meshes(gltf: Mapping[str, Any]) -> Iterator[tuple[int, FloatArray]]:
    """(mesh index, world matrix) for every mesh node of the default scene."""
    nodes = gltf.get("nodes", [])

    def local(n: Mapping[str, Any]) -> FloatArray:
        if "matrix" in n:
            return np.asarray(n["matrix"], dtype=np.float64).reshape(4, 4).T
        m = np.eye(4)
        if "scale" in n:
            m = np.diag([*n["scale"], 1.0]) @ m
        if "rotation" in n:
            x, y, z, w = n["rotation"]
            r = np.array(
                [
                    [1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                    [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                    [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)],
                ]
            )
            rm = np.eye(4)
            rm[:3, :3] = r
            m = rm @ m
        if "translation" in n:
            t = np.eye(4)
            t[:3, 3] = n["translation"]
            m = t @ m
        return m

    def walk(i: int, parent: FloatArray) -> Iterator[tuple[int, FloatArray]]:
        world = parent @ local(nodes[i])
        if "mesh" in nodes[i]:
            yield int(nodes[i]["mesh"]), world
        for c in nodes[i].get("children", []):
            yield from walk(c, world)

    scene = gltf.get("scenes", [{}])[int(gltf.get("scene", 0))]
    for root in scene.get("nodes", range(len(nodes))):
        yield from walk(root, np.eye(4))


def _image_key(gltf: Mapping[str, Any], material: int | None) -> int | None:
    if material is None:
        return None
    m = gltf["materials"][material]
    tex = (m.get("pbrMetallicRoughness") or {}).get("baseColorTexture")
    if tex is None:
        return None
    src = gltf["textures"][tex["index"]].get("source")
    return None if src is None else int(src)


def decode_tile(
    data: bytes, tile: str, id_property: str, orthometric: bool, vertical: Any = None
) -> OfficialTile:
    """Split one content tile into buildings (processing CRS, H)."""
    ft, bt, gltf, binary = read_b3dm(data)
    rtc = np.asarray(ft.get("RTC_CENTER", [0.0, 0.0, 0.0]), dtype=np.float64)
    images: dict[str, tuple[bytes, str]] = {}
    for i, img in enumerate(gltf.get("images", [])):
        view = gltf["bufferViews"][img["bufferView"]]
        start = int(view.get("byteOffset", 0))
        images[f"{tile}#{i}"] = (
            binary[start : start + int(view["byteLength"])],
            str(img.get("mimeType", "image/jpeg")),
        )
    n_batch = int(ft.get("BATCH_LENGTH", 0))
    props = batch_properties(bt, n_batch)
    to_proj = crs.to_projected("EPSG:4326")
    found: dict[int, OfficialBuilding] = {}
    for mesh_i, world in _node_meshes(gltf):
        m = Y_UP_TO_Z_UP @ world
        for prim in gltf["meshes"][mesh_i]["primitives"]:
            if prim.get("mode", 4) != 4:
                continue
            attrs = prim["attributes"]
            draco = _draco_arrays(gltf, binary, prim)

            def attr(
                name: str,
                draco: dict[str, npt.NDArray[Any]] | None = draco,
                attrs: Mapping[str, int] = attrs,
            ) -> npt.NDArray[Any]:
                if draco is not None and name in draco:
                    return draco[name]
                return _accessor(gltf, binary, attrs[name])

            pos = attr("POSITION").astype(np.float64)
            ecef = pos @ m[:3, :3].T + m[:3, 3] + rtc
            lon, lat, h = ecef_to_geodetic(ecef).T
            x, y = to_proj.transform(lon, lat)
            if orthometric:
                z = h
            else:
                # the inverse goes from lon, lat and ellipsoidal height to x, y, H
                _, _, z = vertical.transform(lon, lat, h, direction="INVERSE", errcheck=True)
            xyz = np.column_stack([x, y, z])
            if draco is not None:
                idx = draco["indices"].astype(np.int64)
            elif "indices" in prim:
                idx = _accessor(gltf, binary, prim["indices"]).astype(np.int64)
            else:
                idx = np.arange(len(pos), dtype=np.int64)
            tris = idx.reshape(-1, 3)
            bid_key = "_BATCHID" if "_BATCHID" in attrs else "_FEATURE_ID_0"
            batch = (
                np.rint(attr(bid_key)).astype(np.int64).reshape(-1)
                if bid_key in attrs
                else np.zeros(len(pos), dtype=np.int64)
            )
            uv = attr("TEXCOORD_0").astype(np.float64) if "TEXCOORD_0" in attrs else None
            img = _image_key(gltf, prim.get("material"))
            key = None if img is None or uv is None else f"{tile}#{img}"
            tri_batch = batch[tris[:, 0]]
            for b in np.unique(tri_batch):
                sel = tris[tri_batch == b]
                used, inv = np.unique(sel, return_inverse=True)
                if b not in found:
                    p = props[b] if b < len(props) else {}
                    raw = p.get(id_property)
                    bid = f"{tile}#{b}" if raw in (None, "") else str(raw)
                    found[int(b)] = OfficialBuilding(bid, p, tile=tile)
                found[int(b)].parts.append(
                    Part(
                        xyz=xyz[used],
                        tris=inv.reshape(-1, 3).astype(np.int64),
                        uv=None if key is None or uv is None else uv[used],
                        image=key,
                    )
                )
    return OfficialTile(images, [found[b] for b in sorted(found)])


def load_entry(
    entry: Any, files: list[tuple[str, Path]], vertical: Any = None
) -> tuple[dict[str, tuple[bytes, str]], dict[str, OfficialBuilding]]:
    """Every building in ``files`` (asset id, checked path) of a ``buildings_3d`` entry.

    A building split across tiles keeps all its parts under one id.
    """
    orthometric = entry.query.get("height_reference") == "orthometric"
    id_property = str(entry.query.get("id_property", "id"))
    images: dict[str, tuple[bytes, str]] = {}
    buildings: dict[str, OfficialBuilding] = {}
    for asset_id, path in sorted(files):
        try:
            tile = decode_tile(path.read_bytes(), asset_id, id_property, orthometric, vertical)
        except UnsupportedContentError as e:
            raise UnsupportedContentError(f"{asset_id}: {e}") from e
        images.update(tile.images)
        for b in tile.buildings:
            if b.building_id in buildings:
                buildings[b.building_id].parts.extend(b.parts)
            else:
                buildings[b.building_id] = b
    return images, buildings


# ------------------------------------------------------------- buildings stage helpers


def triangle_kinds(xyz: FloatArray, tris: IndexArray, roof_min_nz: float = 0.3) -> Any:
    """``RoofSurface`` for triangles facing up, ``GroundSurface`` down, else walls."""
    from three_dgeo_tiles.buildings.cityjson import GROUND, ROOF, WALL

    p = xyz[tris]
    n = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
    nz = n[:, 2] / np.maximum(np.linalg.norm(n, axis=1), 1e-12)
    return np.where(nz > roof_min_nz, ROOF, np.where(nz < -roof_min_nz, GROUND, WALL))


def to_trimesh(b: OfficialBuilding) -> Any:
    """All of a building's parts as one :class:`TriMesh` (for outlines and QA)."""
    from three_dgeo_tiles.buildings.cityjson import TriMesh

    xyz, tris, start = [], [], 0
    for p in b.parts:
        xyz.append(p.xyz)
        tris.append(p.tris + start)
        start += len(p.xyz)
    v = np.concatenate(xyz)
    t = np.concatenate(tris)
    return TriMesh(v, t, triangle_kinds(v, t))


def texture_colour(
    b: OfficialBuilding, images: Mapping[str, tuple[bytes, str]], kind: str
) -> tuple[int, int, int, int] | None:
    """Mean texture colour at the centroids of the building's ``kind`` triangles."""
    samples = []
    for p in b.parts:
        if p.uv is None or p.image is None or p.image not in images:
            continue
        sel = triangle_kinds(p.xyz, p.tris) == kind
        if not sel.any():
            continue
        uv = p.uv[p.tris[sel]].mean(axis=1) % 1.0
        img = _decoded(images, p.image)
        h, w = img.shape[:2]
        px = img[(uv[:, 1] * (h - 1)).astype(int), (uv[:, 0] * (w - 1)).astype(int)]
        samples.append(px[:, :3])
    if not samples:
        return None
    m = np.concatenate(samples).mean(axis=0)
    return (int(m[0]), int(m[1]), int(m[2]), 255)


_DECODED: dict[str, Any] = {}


def _decoded(images: Mapping[str, tuple[bytes, str]], key: str) -> Any:
    import io

    from PIL import Image

    if key not in _DECODED:
        if len(_DECODED) > 64:
            _DECODED.clear()
        _DECODED[key] = np.asarray(Image.open(io.BytesIO(images[key][0])).convert("RGB"))
    return _DECODED[key]


def covered_share(geoms: Any, covers: list[shapely.Geometry]) -> FloatArray:
    """Per geometry, the share of its area under the union of ``covers``."""
    out = np.zeros(len(geoms))
    if not covers:
        return out
    tree = shapely.STRtree(covers)
    for i, g in enumerate(geoms):
        if g is None or g.is_empty or g.area <= 0:
            continue
        hits = tree.query(g, predicate="intersects")
        if len(hits):
            under = shapely.union_all([covers[j] for j in hits])
            out[i] = shapely.intersection(g, under).area / g.area
    return out


#: One texture atlas per output tile (ADR 0042): the used part of each source atlas,
#: packed in shelves and scaled down together if they do not fit.
ATLAS_MAX_PX = 2048
ATLAS_PAD_PX = 2
ATLAS_QUALITY = 85


def pack_atlas(
    entries: list[tuple[bytes, list[FloatArray]]],
    max_px: int = ATLAS_MAX_PX,
    pad: int = ATLAS_PAD_PX,
    quality: int = ATLAS_QUALITY,
) -> tuple[bytes, list[list[FloatArray]], float]:
    """Pack the UV-used window of each (image, UV arrays) into one JPEG atlas.

    Returns the atlas, each entry's UV arrays mapped into it, and the scale applied
    (1.0 when every window fits at full resolution).
    """
    import io

    from PIL import Image

    crops = []
    for data, uvs in entries:
        im = Image.open(io.BytesIO(data)).convert("RGB")
        w, h = im.size
        allv = np.concatenate([u.reshape(-1, 2) for u in uvs]) if uvs else np.zeros((1, 2))
        x0 = max(0, math.floor(allv[:, 0].min() * w) - pad)
        y0 = max(0, math.floor(allv[:, 1].min() * h) - pad)
        x1 = min(w, math.ceil(allv[:, 0].max() * w) + pad)
        y1 = min(h, math.ceil(allv[:, 1].max() * h) + pad)
        crops.append((im.crop((x0, y0, max(x1, x0 + 1), max(y1, y0 + 1))), (x0, y0), (w, h)))

    def shelves(s: float) -> tuple[list[tuple[int, int]], int, int] | None:
        order = sorted(range(len(crops)), key=lambda i: -crops[i][0].size[1])
        pos: list[tuple[int, int]] = [(0, 0)] * len(crops)
        x = y = row_h = width = 0
        for i in order:
            cw = max(1, math.ceil(crops[i][0].size[0] * s))
            ch = max(1, math.ceil(crops[i][0].size[1] * s))
            if cw > max_px:
                return None
            if x + cw > max_px:
                x, y, row_h = 0, y + row_h, 0
            pos[i] = (x, y)
            x, row_h, width = x + cw, max(row_h, ch), max(width, x + cw)
        height = y + row_h
        return (pos, width, height) if height <= max_px else None

    scale = 1.0
    packed = shelves(scale)
    while packed is None:
        scale *= 0.9
        packed = shelves(scale)
    pos, width, height = packed
    atlas = Image.new("RGB", (width, height))
    out: list[list[FloatArray]] = []
    for (crop, (x0, y0), (w, h)), (px, py), (_, uvs) in zip(crops, pos, entries, strict=True):
        cw = max(1, math.ceil(crop.size[0] * scale))
        ch = max(1, math.ceil(crop.size[1] * scale))
        part = crop if (cw, ch) == crop.size else crop.resize((cw, ch), Image.Resampling.LANCZOS)
        atlas.paste(part, (px, py))
        sx, sy = cw / crop.size[0], ch / crop.size[1]
        mapped = []
        for uv in uvs:
            m = np.empty_like(uv, dtype=np.float64)
            m[..., 0] = ((uv[..., 0] * w - x0) * sx + px) / width
            m[..., 1] = ((uv[..., 1] * h - y0) * sy + py) / height
            mapped.append(m)
        out.append(mapped)
    buf = io.BytesIO()
    atlas.save(buf, format="JPEG", quality=quality, optimize=True)
    return buf.getvalue(), out, scale


def roof_top_at(xyz: FloatArray, tris: Any, x: FloatArray, y: FloatArray) -> FloatArray:
    """Height of the highest roof triangle above each (x, y); NaN where none is."""
    from three_dgeo_tiles.buildings.cityjson import ROOF

    out = np.full(len(x), np.nan)
    roof = tris[triangle_kinds(xyz, tris) == ROOF]
    for a, b, c in xyz[roof]:
        lo, hi = np.minimum(np.minimum(a, b), c), np.maximum(np.maximum(a, b), c)
        sel = np.flatnonzero((x >= lo[0]) & (x <= hi[0]) & (y >= lo[1]) & (y <= hi[1]))
        if not len(sel):
            continue
        det = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(det) < 1e-12:
            continue
        px, py = x[sel] - c[0], y[sel] - c[1]
        la = ((b[1] - c[1]) * px + (c[0] - b[0]) * py) / det
        lb = ((c[1] - a[1]) * px + (a[0] - c[0]) * py) / det
        lc = 1.0 - la - lb
        inside = (la >= -1e-9) & (lb >= -1e-9) & (lc >= -1e-9)
        z = la * a[2] + lb * b[2] + lc * c[2]
        idx = sel[inside]
        out[idx] = np.fmax(out[idx], z[inside])
    return out
