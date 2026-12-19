import numpy as np, os, sys
sys.path.insert(0,os.path.dirname(__file__))
from rig import Rig
W=os.path.dirname(__file__)
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
mtri,mlv,mcols=mars.static_arrays()
ktri,klv,kcols=kev.static_arrays(voff=mars.nv,loff=mars.nloop)
# Kevin torso-first tri order: head/oral all + body tris with centroid z>0.02 first
body=kev.parts[0]; btri=body["tri"]; blv=body["lv"]; bpos=body["basis"]
cent=bpos[blv[btri]].mean(1)  # (ntri,3)? blv[btri] shape (ntri,3) vert idx
torso_mask=cent[:,2]>0.02
n_body=len(btri)
order=np.concatenate([np.where(torso_mask)[0],np.arange(n_body,len(ktri)),np.where(~torso_mask)[0]])
ktri=ktri[order]
nt_torso=len(mtri)+int(torso_mask.sum())+(len(ktri)-n_body)
out=os.path.join(W,"static"); os.makedirs(out,exist_ok=True)
tri=np.vstack([mtri,ktri]).astype(np.int32); lv=np.concatenate([mlv,klv]).astype(np.int32)
cols=np.vstack([mcols,kcols]).astype(np.float32)
tri.tofile(os.path.join(out,"tri.bin")); lv.tofile(os.path.join(out,"lv.bin")); cols.tofile(os.path.join(out,"cols.bin"))
NV=mars.nv+kev.nv; NL=mars.nloop+kev.nloop
open(os.path.join(out,"meta.txt"),"w").write(f"{NV} {NL} {len(tri)} {len(mtri)} {mars.nv} {nt_torso}\n")
print("NV",NV,"NL",NL,"NT",len(tri),"mars tri",len(mtri),"kev torso tri end",nt_torso,"mars nv",mars.nv,"kev nv",kev.nv)
# dive frames -> memmap npy
from PIL import Image
dive_dir="/home/hatch/workspace/god-molecule-wave4d/work/diveframes"
files=sorted(os.listdir(dive_dir))
arr=np.lib.format.open_memmap(os.path.join(W,"dive.npy"),mode="w+",dtype=np.uint8,shape=(len(files),480,854,3))
for i,f in enumerate(files): arr[i]=np.asarray(Image.open(os.path.join(dive_dir,f)).convert("RGB"))
del arr; print("dive",len(files))
