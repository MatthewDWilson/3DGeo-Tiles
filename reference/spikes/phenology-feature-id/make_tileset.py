"""Spike: does a labelled instance feature-ID set reach a CustomShader (CesiumJS 1.148)?"""
import json, struct, sys
from pathlib import Path
import numpy as np

out = Path(sys.argv[1])
# a 4 m cube
v = np.array([[x, y, z] for x in (-2, 2) for y in (-2, 2) for z in (0, 4)], dtype=np.float32)
f = np.array([0,1,3,0,3,2, 4,6,7,4,7,5, 0,4,5,0,5,1, 2,3,7,2,7,6, 0,2,6,0,6,4, 1,5,7,1,7,3], dtype=np.uint16)
n = 3
tr = np.array([[-8, 0, 0], [0, 0, 0], [8, 0, 0]], dtype=np.float32)   # glTF y-up: spread on x
fid0 = np.arange(n, dtype=np.float32)
fid1 = np.array([10, 20, 30], dtype=np.float32)
blobs = [v.tobytes(), f.tobytes(), tr.tobytes(), fid0.tobytes(), fid1.tobytes()]
buf = b""; views = []
for b in blobs:
    while len(buf) % 4: buf += b"\0"
    views.append({"buffer": 0, "byteOffset": len(buf), "byteLength": len(b)}); buf += b
acc = [
    {"bufferView": 0, "componentType": 5126, "count": 8, "type": "VEC3", "min": v.min(0).tolist(), "max": v.max(0).tolist()},
    {"bufferView": 1, "componentType": 5123, "count": len(f), "type": "SCALAR"},
    {"bufferView": 2, "componentType": 5126, "count": n, "type": "VEC3"},
    {"bufferView": 3, "componentType": 5126, "count": n, "type": "SCALAR"},
    {"bufferView": 4, "componentType": 5126, "count": n, "type": "SCALAR"},
]
gltf = {
    "asset": {"version": "2.0"},
    "extensionsUsed": ["EXT_mesh_gpu_instancing", "EXT_instance_features"],
    "extensionsRequired": ["EXT_mesh_gpu_instancing"],
    "scene": 0, "scenes": [{"nodes": [0]}],
    "nodes": [{"mesh": 0, "extensions": {
        "EXT_mesh_gpu_instancing": {"attributes": {"TRANSLATION": 2, "_FEATURE_ID_0": 3, "_FEATURE_ID_1": 4}},
        "EXT_instance_features": {"featureIds": [
            {"featureCount": n, "attribute": 0, "label": "tree"},
            {"featureCount": n, "attribute": 1, "label": "phenology"}]}}}],
    "meshes": [{"primitives": [{"attributes": {"POSITION": 0}, "indices": 1, "material": 0}]}],
    "materials": [{"pbrMetallicRoughness": {"baseColorFactor": [0.5, 0.5, 0.5, 1]}}],
    "buffers": [{"byteLength": len(buf)}], "bufferViews": views, "accessors": acc,
}
j = json.dumps(gltf).encode(); j += b" " * (-len(j) % 4); buf += b"\0" * (-len(buf) % 4)
glb = struct.pack("<III", 0x46546C67, 2, 12 + 8 + len(j) + 8 + len(buf)) + struct.pack("<II", len(j), 0x4E4F534A) + j + struct.pack("<II", len(buf), 0x004E4942) + buf
(out / "cubes.glb").write_bytes(glb)
# ECEF transform at Christchurch, z up
import math
lon, lat, h = math.radians(172.63), math.radians(-43.53), 20.0
a, e2 = 6378137.0, 6.69437999014e-3
N = a / math.sqrt(1 - e2 * math.sin(lat) ** 2)
X = (N + h) * math.cos(lat) * math.cos(lon); Y = (N + h) * math.cos(lat) * math.sin(lon); Z = (N * (1 - e2) + h) * math.sin(lat)
east = [-math.sin(lon), math.cos(lon), 0]; up = [math.cos(lat) * math.cos(lon), math.cos(lat) * math.sin(lon), math.sin(lat)]
north = [-math.sin(lat) * math.cos(lon), -math.sin(lat) * math.sin(lon), math.cos(lat)]
m = east + [0] + north + [0] + up + [0] + [X, Y, Z, 1]
ts = {"asset": {"version": "1.1"}, "geometricError": 100, "root": {"transform": m, "boundingVolume": {"sphere": [0, 0, 0, 30]}, "geometricError": 0, "refine": "ADD", "content": {"uri": "cubes.glb"}}}
(out / "tileset.json").write_text(json.dumps(ts))
# A plain (not instanced) copy of the cube beside them: the shader must leave it alone.
import struct as _st
_b = (out / "cubes.glb").read_bytes()
_jl = _st.unpack("<I", _b[12:16])[0]
_j = json.loads(_b[20:20 + _jl]); _rest = _b[20 + _jl:]
_j["nodes"][0].pop("extensions"); _j["nodes"][0]["translation"] = [0, 0, -12]
_j["extensionsUsed"] = []; _j.pop("extensionsRequired")
_jb = json.dumps(_j).encode(); _jb += b" " * (-len(_jb) % 4)
(out / "plain.glb").write_bytes(_st.pack("<III", 0x46546C67, 2, 12 + 8 + len(_jb) + len(_rest)) + _st.pack("<II", len(_jb), 0x4E4F534A) + _jb + _rest)
ts["root"]["contents"] = [ts["root"].pop("content"), {"uri": "plain.glb"}]
(out / "tileset.json").write_text(json.dumps(ts))

