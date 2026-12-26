import sys,os,json,struct,io,math
import numpy as np
from PIL import Image
sys.path.insert(0,os.path.expanduser("~/workspace/god-molecule-upgradeB-dec20"))
# reuse FullChar acc logic by importing module would load CAPE/PAN heavy; instead copy minimal
class G:
 def __init__(s,path):
  d=open(os.path.expanduser(path),'rb').read(); ln=struct.unpack("<I",d[12:16])[0]
  s.g=json.loads(d[20:20+ln]); off=20+ln; bln=struct.unpack("<I",d[off:off+4])[0]; s.BIN=d[off+8:off+8+bln]
 def acc(s,i):
  g=s.g;a=g["accessors"][i];dt={5126:"f4",5123:"u2",5125:"u4",5121:"u1",5120:"i1",5122:"i2"}[a["componentType"]]
  n={"SCALAR":1,"VEC2":2,"VEC3":3,"VEC4":4,"MAT4":16}[a["type"]]
  if "bufferView" in a:
   bv=g["bufferViews"][a["bufferView"]]
   stride=bv.get("byteStride")
   if stride and stride!=np.dtype(dt).itemsize*n:
    raw=np.frombuffer(s.BIN,dtype=np.uint8,count=stride*a["count"],offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],stride)
    v=raw[:,:np.dtype(dt).itemsize*n].copy().view(dt).reshape(a["count"],n).astype(np.float32)
   else:
    v=np.frombuffer(s.BIN,dtype=dt,count=a["count"]*n,offset=bv.get("byteOffset",0)+a.get("byteOffset",0)).reshape(a["count"],n).astype(np.float32)
  else: v=np.zeros((a["count"],n),np.float32)
  if a.get("normalized"): v=v/ (127 if dt=="i1" else 32767 if dt=="i2" else 255 if dt=="u1" else 65535)
  if "sparse" in a:
   sp=a["sparse"];ibv=g["bufferViews"][sp["indices"]["bufferView"]]
   idx=np.frombuffer(s.BIN,dtype={5123:"u2",5125:"u4",5121:"u1"}[sp["indices"]["componentType"]],count=sp["count"],offset=ibv.get("byteOffset",0)+sp["indices"].get("byteOffset",0))
   vbv=g["bufferViews"][sp["values"]["bufferView"]]
   v[idx]=np.frombuffer(s.BIN,dtype=dt,count=sp["count"]*n,offset=vbv.get("byteOffset",0)+sp["values"].get("byteOffset",0)).reshape(sp["count"],n)
  return v
for name,path in [("Adri","~/workspace/3d-show-ep1/models/Adri-served.glb"),("Pond","~/workspace/3d-show-casting/pond-bikini/work/pond-bikini.glb"),("Tobi","~/workspace/3d-show-casting/tobi-fix/tobi-hero.glb"),("Kiriko","~/workspace/3d-show-casting/ryusan-megami-fix/kiriko-tattooed.glb"),("Daree","~/workspace/3d-show-casting/daree-fix/work/Daree-fixed.glb")]:
 try:
  c=G(path); g=c.g
  node_of={}
  for ni,n in enumerate(g["nodes"]):
   if "mesh" in n: node_of.setdefault(n["mesh"],[]).append(ni)
  print(name,"skins",[len(s["joints"]) for s in g.get("skins",[])],"meshes",len(g["meshes"]))
  for mi,m in enumerate(g["meshes"]):
   for pr in m["primitives"]:
    at=pr["attributes"]; pos=c.acc(at["POSITION"])
    print(" ",mi,m.get("name"),"verts",len(pos),"attrs",list(at.keys()),"mat",pr.get("material"),"nodes",node_of.get(mi),"posmin",np.round(pos.min(0),2),"max",np.round(pos.max(0),2))
  print(" node names sample",[n.get("name") for n in g["nodes"] if any(k in (n.get("name") or "").lower() for k in ("upper_arm","shoulder","hips","spine","head"))][:14])
 except Exception as e: print(name,"ERR",repr(e))
