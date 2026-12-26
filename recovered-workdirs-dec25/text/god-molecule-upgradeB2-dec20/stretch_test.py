import sys, numpy as np, copy
sys.path.insert(0,"/home/hatch/workspace/god-molecule-upgradeB2-dec20")
from collision import k,basis,Wfix,poses
from render_b2 import base_pose, apply_solver
D="/home/hatch/workspace/god-molecule-upgradeB2-dec20"
W2=np.load(f"{D}/kevin_body_weights_v2.npy").astype(np.float32)
part=k.parts[0]; verts=part["lv"][part["tri"]]
edges=np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
band=(basis[:,2]>0.30)&(basis[:,2]<0.64)&(np.abs(basis[:,1])>0.08)&(np.abs(basis[:,1])<0.40)
m=band[edges[:,0]]&band[edges[:,1]]; e=edges[m][::2]; bidx=np.where(band)[0]
def stretch(Wx,pose):
    pm=k.pose_matrices(pose); sk=np.array([pm[i]@k.rest_inv[i] for i in range(len(k.bones))],dtype=np.float32)
    pts=basis[bidx]; Wsub=Wx[bidx]; out=np.zeros_like(pts)
    for bi in range(len(k.bones)):
        sel=np.where(Wsub[:,bi]>0)[0]
        if len(sel): out[sel]+=Wsub[sel,bi,None]*(pts[sel]@sk[bi][:3,:3].T+sk[bi][:3,3])
    full=np.zeros((len(basis),3),np.float32); full[bidx]=out
    e0=np.linalg.norm(basis[e[:,0]]-basis[e[:,1]],axis=1); e1=np.linalg.norm(full[e[:,0]]-full[e[:,1]],axis=1)
    ok=e0>1e-6; r=e1[ok]/e0[ok]
    return round(float(np.percentile(r,99)),3),round(float(np.percentile(r,99.9)),3),round(float((r>2).mean()),5)
def grad(Wx):
    d=np.abs(Wx[e[:,0]]-Wx[e[:,1]]).sum(1); return round(float(d.mean()),4),round(float(np.percentile(d,99)),3)
raise_pose=base_pose(2.75)
for label,Wx,pose in [("Wfix raise",Wfix,raise_pose),("Wfix+follow raise",Wfix,apply_solver(raise_pose,0,0)),
                      ("W2 raise nofollow",W2,raise_pose),("W2+follow raise",W2,apply_solver(raise_pose,0,0)),
                      ("Wfix down",Wfix,base_pose(0.5)),("W2 down+solver",W2,apply_solver(base_pose(0.5),0.25,0.25))]:
    print(label,"stretch",stretch(Wx,pose),"grad",grad(Wx),flush=True)
# lighter smoothing variants from Wfix
src=np.concatenate([edges[:,0],edges[:,1]]); dst=np.concatenate([edges[:,1],edges[:,0]])
deg=np.bincount(src,minlength=len(basis)).astype(np.float32)
def smooth(W0,iters,alpha):
    Wm=W0.copy()
    for it in range(iters):
        acc=np.zeros_like(Wm)
        for c in range(Wm.shape[1]):
            if Wm[:,c].max()>0: acc[:,c]=np.bincount(src,weights=Wm[dst,c],minlength=len(basis))
        avg=acc/np.maximum(deg,1)[:,None]
        new=Wm.copy(); new[band]=(1-alpha)*Wm[band]+alpha*avg[band]; Wm=new
    Wm[~band]=W0[~band]; Wm[Wm<0.006]=0
    s=Wm.sum(1,keepdims=True); bad=s[:,0]<=0; Wm[bad]=W0[bad]; s=Wm.sum(1,keepdims=True)
    return (Wm/s).astype(np.float32)
for iters,alpha in [(2,0.3),(3,0.3),(4,0.35)]:
    Wv=smooth(Wfix,iters,alpha)
    print(f"smooth {iters}x{alpha} raise",stretch(Wv,raise_pose),"raise+follow",stretch(Wv,apply_solver(raise_pose,0,0)),
          "down+solver",stretch(Wv,apply_solver(base_pose(0.5),0.25,0.25)),"grad",grad(Wv),flush=True)
    np.save(f"{D}/kevin_weights_smooth{iters}_{alpha}.npy",Wv)
for f in [-0.18,-0.1,0.1]:
    p2=copy.deepcopy(raise_pose)
    for side in ["Left","Right"]: p2[side+"Shoulder"]=[f*0.97,0,0]
    print("W2 raise shoulder comp0",f,stretch(W2,p2),flush=True)
