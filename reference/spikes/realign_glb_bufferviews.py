# SPDX-License-Identifier: AGPL-3.0-or-later
import json,struct,sys
src,dst=sys.argv[1],sys.argv[2]
b=open(src,'rb').read(); L=struct.unpack('<I',b[12:16])[0]; j=json.loads(b[20:20+L]); o=20+L
BL=struct.unpack('<I',b[o:o+4])[0]; bin_=b[o+8:o+8+BL]
out=b''
for bv in j['bufferViews']:
    if bv.get('buffer',0)!=0: continue
    s=bv.get('byteOffset',0); chunk=bin_[s:s+bv['byteLength']]
    out+=b'\0'*((-len(out))%8); bv['byteOffset']=len(out); out+=chunk
out+=b'\0'*((-len(out))%4); j['buffers'][0]['byteLength']=len(out)
js=json.dumps(j,separators=(',',':')).encode(); js+=b' '*((-len(js))%4)
glb=struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(out))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(out),0x004E4942)+out
open(dst,'wb').write(glb)
