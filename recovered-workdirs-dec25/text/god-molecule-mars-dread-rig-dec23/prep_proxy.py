"""Decimated render/GLB proxy: cluster within hair/skin separately so the
hair boundary and weights survive. Full-res rig stays in the .blend."""
import numpy as np, json
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=True)
r=np.load("work/rig_weights.npz"); W=r["W"].astype(np.float64); hair=r["hair"]
def cluster(pos,tri,cell,group):
    key=np.floor(pos/cell).astype(np.int64); key-=key.min(0)
    dims=key.max(0)+1
    code=((key[:,0]*dims[1]+key[:,1])*dims[2]+key[:,2])*4+group
    uniq,inv=np.unique(code,return_inverse=True)
    t=inv[tri]; keep=(t[:,0]!=t[:,1])&(t[:,1]!=t[:,2])&(t[:,0]!=t[:,2]); t=t[keep]
    s=np.sort(t,axis=1); _,ui=np.unique(s,axis=0,return_index=True); t=t[np.sort(ui)]
    return inv,len(uniq),t
def mean_attr(inv,n,arr):
    cnt=np.bincount(inv,minlength=n).astype(np.float64)
    out=np.zeros((n,arr.shape[1]))
    for c in range(arr.shape[1]): out[:,c]=np.bincount(inv,weights=arr[:,c],minlength=n)
    return out/np.maximum(cnt,1)[:,None]
pos=z["p0_basis"].astype(np.float64); lv=z["p0_lv"]; tri=lv[z["p0_tri"]]
cols=z["p0_cols"].astype(np.float64)
vc=np.zeros((len(pos),3))
for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None]
inv,n,dt=cluster(pos,tri,0.009,hair.astype(np.int64))
dpos=mean_attr(inv,n,pos); dvc=mean_attr(inv,n,vc); dW=mean_attr(inv,n,W)
dhair=np.bincount(inv,weights=hair.astype(float),minlength=n)/np.bincount(inv,minlength=n)>0.5
keys=["blink_L","blink_R","AA","OH","EE","MM","smile"]; morphs={}
for ki,name in enumerate(keys):
    idx=z[f"p0_key{ki}_idx"]; delta=np.zeros((len(pos),3)); delta[idx]=z[f"p0_key{ki}_delta"]
    dm=np.zeros((n,3)); order=np.argsort(np.linalg.norm(delta,axis=1)); dm[inv[order]]=delta[order]
    morphs[name]=dm.astype(np.float32)
    print(name,"src max mm",np.linalg.norm(delta,axis=1).max()*1000,"proxy",np.linalg.norm(dm,axis=1).max()*1000)
np.savez_compressed("work/proxy_p0.npz",pos=dpos.astype(np.float32),tri=dt.astype(np.int32),
  vc=dvc.astype(np.float32),W=dW.astype(np.float32),hair=dhair,**{f"morph_{k}":v for k,v in morphs.items()})
print("proxy p0",n,"verts",len(dt),"tris hair verts",int(dhair.sum()))
# parts p1..p8 decimate 5mm, keep weights mapped: eyes rigid eye bones(4,5), teeth/gums head/jaw, tongue jaw+morphs
part_bone=[4,5,2,3,2,3,3,2]
for pi in range(1,9):
    p=z[f"p{pi}_basis"].astype(np.float64); lv2=z[f"p{pi}_lv"]; tr=lv2[z[f"p{pi}_tri"]]
    c2=z[f"p{pi}_cols"].astype(np.float64); v2=np.zeros((len(p),3))
    for c in range(3): v2[:,c]=np.bincount(lv2,weights=c2[:,c],minlength=len(p))
    v2/=np.maximum(np.bincount(lv2,minlength=len(p)),1)[:,None]
    inv2,n2,dt2=cluster(p,tr,0.005,np.zeros(len(p),np.int64))
    extra={}
    if pi==7:
        for ki,name in enumerate(["tongue_up","tongue_out"]):
            idx=z[f"p7_key{ki}_idx"]; delta=np.zeros((len(p),3)); delta[idx]=z[f"p7_key{ki}_delta"]
            dm=np.zeros((n2,3)); order=np.argsort(np.linalg.norm(delta,axis=1)); dm[inv2[order]]=delta[order]
            extra[f"morph_{name}"]=dm.astype(np.float32)
    np.savez_compressed(f"work/proxy_p{pi}.npz",pos=mean_attr(inv2,n2,p).astype(np.float32),
      tri=dt2.astype(np.int32),vc=mean_attr(inv2,n2,v2).astype(np.float32),
      bone=np.int32(part_bone[pi-1]),**extra)
    print(f"part{pi}",n2,len(dt2))
