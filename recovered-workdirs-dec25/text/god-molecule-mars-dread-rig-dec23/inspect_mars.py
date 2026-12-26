import numpy as np, json, os
D="/home/hatch/workspace/god-molecule-kevin-approved-rig-dec20/static_v6_approved"
W="/home/hatch/workspace/god-molecule-promo-redo/work"
meta=json.loads(str(np.load(f"{W}/mars_rig.npz",allow_pickle=True)["meta"]))
print("mars meta keys",meta.keys())
print("bones",meta["bones"]); print("parents",meta["bone_parent"])
for k,v in meta.items():
    if k not in ("bones","bone_parent"): print(k, type(v), str(v)[:500])
z=np.load(f"{W}/mars_rig.npz",allow_pickle=True)
print("npz files",z.files)
for f in z.files:
    a=z[f]; print(f,a.shape,a.dtype)
# skin.bin parts
data=open(D+"/skin.bin","rb").read()
NV,NB,nk,nparts,nw,nkidx,nkv=np.frombuffer(data,np.int32,7); print("NV NB nk nparts nw",NV,NB,nk,nparts,nw)
off=28; basis=np.frombuffer(data,np.float32,NV*3,off).reshape(NV,3); off+=NV*12
vn=np.frombuffer(data,np.float32,NV*3,off).reshape(NV,3); off+=NV*12
woff=np.frombuffer(data,np.int32,NV+1,off); off+=(NV+1)*4
wbone=np.frombuffer(data,np.uint8,nw,off); off+=nw+(4-nw%4)%4
wval=np.frombuffer(data,np.float32,nw,off); off+=nw*4
parts=[]
for i in range(nparts):
    p=np.frombuffer(data,np.int32,4,off); off+=80; parts.append(tuple(int(x) for x in p))
print("parts (vstart,vend,parent,rig)")
for i,p in enumerate(parts): print(i,p,"nverts",p[1]-p[0])
mars=[p for p in parts if p[3]==0]
vs,ve=min(p[0] for p in mars),max(p[1] for p in mars)
print("mars verts",vs,ve,ve-vs,"bbox min",basis[vs:ve].min(0),"max",basis[vs:ve].max(0))
# weights per bone for mars
wv=np.repeat(np.arange(vs,ve),np.diff(woff[vs:ve+1]))
wb=wbone[woff[vs]:woff[ve]]; ww=wval[woff[vs]:woff[ve]]
for b in range(12):
    m=wb==b
    if m.sum(): print(f"bone {b} {meta['bones'][b]} weightEntries={m.sum()} verts>0.5={len(np.unique(wv[m&(ww>0.5)]))} maxw={ww[m].max():.3f} centroid={basis[np.unique(wv[m&(ww>0.5)])].mean(0) if (m&(ww>0.5)).any() else None}")
# colors
tri=np.fromfile(D+"/tri.bin",np.int32).reshape(-1,3); lv=np.fromfile(D+"/lv.bin",np.int32); cols=np.fromfile(D+"/cols.bin",np.float32).reshape(-1,3)
print("tri",tri.shape,"lv",lv.shape,"cols",cols.shape,cols.min(0),cols.max(0))
vc=np.zeros((NV,3))
for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=NV)
vc/=np.maximum(np.bincount(lv,minlength=NV),1)[:,None]
np.save("/tmp/mars_basis.npy",basis[vs:ve]); np.save("/tmp/mars_vc.npy",vc[vs:ve])
# color stats mars: quantiles
mvc=vc[vs:ve]
print("mars vc quantiles"); print(np.quantile(mvc,[0,.1,.25,.5,.75,.9,.99,1],axis=0))
