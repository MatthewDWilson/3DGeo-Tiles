# SPDX-License-Identifier: AGPL-3.0-or-later
import sys, json, struct, math
sys.path.insert(0, sys.argv[1])
import numpy as np
from pygltflib import (GLTF2, Scene, Node, Mesh, Primitive, Attributes, Buffer, BufferView, Accessor,
                       Asset, ARRAY_BUFFER, ELEMENT_ARRAY_BUFFER, FLOAT, UNSIGNED_INT, UNSIGNED_SHORT, Material)
out = sys.argv[2]
# Two extruded "buildings" as simple boxes in local ENU metres (E,N,U)
def box(x0,y0,w,d,h):
    v=[(x0,y0,0),(x0+w,y0,0),(x0+w,y0+d,0),(x0,y0+d,0),(x0,y0,h),(x0+w,y0,h),(x0+w,y0+d,h),(x0,y0+d,h)]
    f=[(0,2,1),(0,3,2),(4,5,6),(4,6,7),(0,1,5),(0,5,4),(1,2,6),(1,6,5),(2,3,7),(2,7,6),(3,0,4),(3,4,7)]
    return np.array(v,float),np.array(f)
vs=[];fs=[];fid=[];off=0
for i,(x,y,h) in enumerate([(0,0,10),(20,0,25.5),(40,10,6)]):
    v,f=box(x,y,10,10,h); vs.append(v); fs.append(f+off); fid+= [i]*len(v); off+=len(v)
enu=np.vstack(vs); idx=np.vstack(fs).astype(np.uint32).ravel()
# glTF is y-up: (E,N,U) -> (E,U,-N); 3D Tiles clients apply the y-up->z-up rotation
pos=np.stack([enu[:,0],enu[:,2],-enu[:,1]],1).astype(np.float32)
fidarr=np.array(fid,np.uint16)
# property table columns
names=["Bldg A","Bldg B","Bldg C"]; classes=["residential","commercial","shed"]; heights=np.array([10,25.5,6],np.float32); ids=np.array([1001,1002,1003],np.uint32)
def strcol(vals):
    b=b"".join(s.encode() for s in vals); o=[0]
    for s in vals: o.append(o[-1]+len(s.encode()))
    return b, np.array(o,np.uint32).tobytes()
nb,no=strcol(names); cb,co=strcol(classes)
fid_padded=np.zeros((len(fidarr),2),np.uint16); fid_padded[:,0]=fidarr
blobs=[pos.tobytes(), fid_padded.tobytes(), idx.tobytes(), ids.tobytes(), heights.tobytes(), nb, no, cb, co]
targets=[ARRAY_BUFFER,ARRAY_BUFFER,ELEMENT_ARRAY_BUFFER,None,None,None,None,None,None]
data=b""; bvs=[]
for b,t in zip(blobs,targets):
    pad=(-len(data))%8; data+=b"\0"*pad
    bvs.append(BufferView(buffer=0,byteOffset=len(data),byteLength=len(b),target=t,byteStride=(4 if len(bvs)==1 else None))); data+=b
data+=b"\0"*((-len(data))%4)
g=GLTF2(asset=Asset(version="2.0",generator="pygltflib test"))
g.bufferViews=bvs; g.buffers=[Buffer(byteLength=len(data))]
g.accessors=[Accessor(bufferView=0,componentType=FLOAT,count=len(pos),type="VEC3",min=pos.min(0).tolist(),max=pos.max(0).tolist()),
             Accessor(bufferView=1,componentType=UNSIGNED_SHORT,count=len(fidarr),type="SCALAR"),
             Accessor(bufferView=2,componentType=UNSIGNED_INT,count=len(idx),type="SCALAR")]
g.materials=[Material(name="default")]
prim=Primitive(attributes=Attributes(POSITION=0,_FEATURE_ID_0=1),indices=2,material=0,
    extensions={"EXT_mesh_features":{"featureIds":[{"featureCount":int(sys.argv[3]) if len(sys.argv)>3 else 3,"attribute":0,"propertyTable":0,"label":"building"}]}})
g.meshes=[Mesh(primitives=[prim])]; g.nodes=[Node(mesh=0)]; g.scenes=[Scene(nodes=[0])]; g.scene=0
g.extensionsUsed=["EXT_mesh_features","EXT_structural_metadata"]
g.extensions={"EXT_structural_metadata":{
  "schema":{"id":"city","classes":{"building":{"properties":{
      "feature_id":{"type":"SCALAR","componentType":"UINT32"},
      "height":{"type":"SCALAR","componentType":"FLOAT32"},
      "name":{"type":"STRING"},"class":{"type":"STRING"}}}}},
  "propertyTables":[{"class":"building","count":3,"properties":{
      "feature_id":{"values":3},"height":{"values":4},
      "name":{"values":5,"stringOffsets":6,"stringOffsetType":"UINT32"},
      "class":{"values":7,"stringOffsets":8,"stringOffsetType":"UINT32"}}}]}}
g.set_binary_blob(data); g.save_binary(out+"/content/buildings.glb")
# tileset.json with root transform = ENU frame at lon/lat/h (ECEF)
lon,lat,h=math.radians(172.62),math.radians(-43.53),20.0
a=6378137.0; e2=6.69437999014e-3; N=a/math.sqrt(1-e2*math.sin(lat)**2)
X=(N+h)*math.cos(lat)*math.cos(lon); Y=(N+h)*math.cos(lat)*math.sin(lon); Z=(N*(1-e2)+h)*math.sin(lat)
east=[-math.sin(lon),math.cos(lon),0]; north=[-math.sin(lat)*math.cos(lon),-math.sin(lat)*math.sin(lon),math.cos(lat)]; up=[math.cos(lat)*math.cos(lon),math.cos(lat)*math.sin(lon),math.sin(lat)]
T=east+[0]+north+[0]+up+[0]+[X,Y,Z,1]  # column-major
mn=enu.min(0); mx=enu.max(0); c=(mn+mx)/2; hs=(mx-mn)/2
box_=[*c, hs[0],0,0, 0,hs[1],0, 0,0,hs[2]]
ts={"asset":{"version":"1.1"},"geometricError":100,
    "schema":{"id":"city","classes":{"building":{"properties":{"feature_id":{"type":"SCALAR","componentType":"UINT32"},"height":{"type":"SCALAR","componentType":"FLOAT32"},"name":{"type":"STRING"},"class":{"type":"STRING"}}}}},
    "root":{"transform":T,"boundingVolume":{"box":[float(x) for x in box_]},"geometricError":0,"refine":"ADD","content":{"uri":"content/buildings.glb"}}}
json.dump(ts,open(out+"/tileset.json","w"),indent=1)
print("ok",len(pos),"verts")
