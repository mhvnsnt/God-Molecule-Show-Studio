import sys, numpy as np, json, copy, os, time
sys.path.insert(0,"/home/hatch/workspace/god-molecule-upgradeB2-dec20")
from collision import k,basis,Wfix,poses,arm_idx,torso_idx,pen_stats,FILLED,DIN,DOUT,CELL,LO,shape
import math
FPS=24; DUR=13.1
def smooth(u): u=min(1,max(0,u)); return u*u*(3-2*u)
def lerp_pose(a,b,u):
    return {k:tuple(np.array(a.get(k,[0,0,0]),float)+(np.array(b.get(k,[0,0,0]),float)-np.array(a.get(k,[0,0,0]),float))*u) for k in set(a)|set(b)}
def base_pose(t):
    if t<4.0:
        kp={k:tuple(v) for k,v in poses["down"].items()}
        raise_amt=1.35*(smooth((t-1.0)/1.5)-smooth((t-3.0)/1.0))
        for b in ["LeftArm","RightArm"]:
            e=list(kp[b]); e[0]+=raise_amt; kp[b]=tuple(e)
        kp["Head"]=(0,0,0); kp["Jaw"]=(0.02,0,0); return kp
    u=smooth((t-4.0)/1.0); gest=0.5+0.5*math.sin(t*1.7)
    talk=lerp_pose(poses["relaxed"],poses["gesture"],gest*0.8)
    kp=lerp_pose(poses["down"],talk,u)
    he=np.array(kp.get("Head",[0,0,0]),float); he[2]+=0.05*math.sin(t*0.8)*u; he[0]+=0.03*math.sin(t*1.1+1)*u
    kp["Head"]=tuple(he); return kp
def apply_solver(kp,dL,dR):
    kp={k:tuple(v) for k,v in kp.items()}
    for side,d in [("Left",dL),("Right",dR)]:
        for bone in [side+"Arm",side+"ForeArm"]:
            e=list(kp.get(bone,[0,0,0])); e[0]+=d; kp[bone]=tuple(e)
        armx=kp[side+"Arm"][0]
        kp[side+"Shoulder"]=(-0.18*min(1.0,max(0.0,armx+0.62)),0,0)
    return kp
from scipy import ndimage
D="/home/hatch/workspace/god-molecule-upgradeB2-dec20"
W2=np.load(f"{D}/kevin_body_weights_v2.npy").astype(np.float32)
# fast skin for subsets
def make_fast(idx,Wx):
    pts=basis[idx]; Wsub=Wx[idx]; lst=[]
    for bi in range(len(k.bones)):
        sel=np.where(Wsub[:,bi]>0)[0]
        if len(sel): lst.append((bi,sel,Wsub[sel,bi]))
    def f(pose):
        pm=k.pose_matrices(pose); sk=np.array([pm[i]@k.rest_inv[i] for i in range(len(k.bones))],dtype=np.float32)
        out=np.zeros_like(pts)
        for bi,sel,w in lst: out[sel]+=w[:,None]*(pts[sel]@sk[bi][:3,:3].T+sk[bi][:3,3])
        return out
    return f
sub={s:arm_idx[s][::3] for s in ["Left","Right"]}
fast_before={s:make_fast(sub[s],Wfix) for s in sub}
fast_after={s:make_fast(sub[s],W2) for s in sub}
# occupancy v2 (after shirt volume)
def build_occ(Wx,cache):
    if os.path.exists(cache):
        d=np.load(cache); return d["filled"],d["din"]
    f=make_fast(torso_idx,Wx); pos=f(poses["down"])
    grid=np.zeros(shape,bool); ijk=np.floor((pos-LO)/CELL).astype(int)
    ok=np.all((ijk>=0)&(ijk<shape),axis=1); ijk=ijk[ok]
    grid[ijk[:,0],ijk[:,1],ijk[:,2]]=True
    grid=ndimage.binary_closing(grid,structure=np.ones((3,3,1)),iterations=1)
    filled=np.zeros_like(grid)
    for z in range(shape[2]): filled[:,:,z]=ndimage.binary_fill_holes(grid[:,:,z])
    din=(ndimage.distance_transform_edt(filled)*CELL).astype(np.float32)
    np.savez_compressed(cache,filled=filled,din=din); return filled,din
FILLED2,DIN2=build_occ(W2,f"{D}/occupancy_v2.npz")
def pen(pos,filled,din):
    ijk=np.floor((pos-LO)/CELL).astype(int); ok=np.all((ijk>=0)&(ijk<shape),axis=1)
    depth=np.zeros(len(pos),np.float32); ii=ijk[ok]
    inside=filled[ii[:,0],ii[:,1],ii[:,2]]; d=np.zeros(ok.sum(),np.float32)
    d[inside]=din[ii[inside,0],ii[inside,1],ii[inside,2]]; depth[ok]=d; return depth
NF=int(round(DUR*FPS)); t0=time.time()
# solver deltas every 2nd frame, search upward from prev-0.05
deltas=np.zeros((NF,2)); prev=np.zeros(2)
for i in range(NF):
    t=i/FPS; kp=base_pose(t)
    for si,side in enumerate(["Left","Right"]):
        d=max(0.0,prev[si]-0.05); found=0.35
        while d<=0.351:
            trial=apply_solver(kp,d if si==0 else prev[0],d if si==1 else prev[1])
            dep=pen(fast_after[side](trial),FILLED2,DIN2)
            if (dep>0).sum()==0: found=d; break
            d+=0.025
        deltas[i,si]=found; prev[si]=found
    if i%48==0: print("solve",i,round(time.time()-t0,1),deltas[i],flush=True)
# interpolate odd frames + temporal smooth (3-tap, keep max-ish: smooth then +0.01 margin cap .35)
for si in range(2):
    dil=np.maximum(np.maximum(np.roll(deltas[:,si],1),deltas[:,si]),np.roll(deltas[:,si],-1))
    dil[0]=max(deltas[0,si],deltas[1,si]); dil[-1]=max(deltas[-1,si],deltas[-2,si])
    deltas[:,si]=np.minimum(0.35,dil)
np.savez(f"{D}/deltas.npz",deltas=deltas)
print("deltas max",deltas.max(0),"mean",deltas.mean(0),flush=True)
# full gate all frames, subsampled arm verts, both sides
res={"frames":NF,"subsample":"every 3rd arm vert, sleeve-root |y|<0.21 excluded"}
for label,fast,filled,din,use_solver in [("before",fast_before,FILLED,DIN,False),("after",fast_after,FILLED2,DIN2,True)]:
    maxpen=0; tot2=0; tot5=0; frames_pen=0; worst=[]
    for i in range(NF):
        t=i/FPS; kp=base_pose(t)
        if use_solver: kp=apply_solver(kp,float(deltas[i,0]),float(deltas[i,1]))
        fp=0
        for side in ["Left","Right"]:
            dep=pen(fast[side](kp),filled,din)
            maxpen=max(maxpen,float(dep.max())); tot2+=int((dep>0.002).sum()); tot5+=int((dep>0.005).sum()); fp+=int((dep>0.002).sum())
        if fp: frames_pen+=1; worst.append((fp,i,round(t,2)))
    worst.sort(reverse=True)
    res[label]={"max_pen_mm":round(maxpen*1000,2),"vert_frames_pen_gt2mm":tot2,"vert_frames_pen_gt5mm":tot5,
                "frames_with_pen_gt2mm":frames_pen,"worst_frames":worst[:5]}
    print(label,res[label],round(time.time()-t0,1),flush=True)
# shoulder stretch at raise + down, band edges subsampled
part=k.parts[0]; verts=part["lv"][part["tri"]]
edges=np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
band=(basis[:,2]>0.30)&(basis[:,2]<0.64)&(np.abs(basis[:,1])>0.08)&(np.abs(basis[:,1])<0.40)
m=band[edges[:,0]]&band[edges[:,1]]; e=edges[m][::2]
bidx=np.where(band)[0]
def stretch(Wx,pose):
    f=make_fast(bidx,Wx); full=np.zeros((len(basis),3),np.float32); full[bidx]=f(pose)
    e0=np.linalg.norm(basis[e[:,0]]-basis[e[:,1]],axis=1); e1=np.linalg.norm(full[e[:,0]]-full[e[:,1]],axis=1)
    ok=e0>1e-6; r=e1[ok]/e0[ok]
    return {"p99":round(float(np.percentile(r,99)),3),"p999":round(float(np.percentile(r,99.9)),3),
            "frac_gt2":round(float((r>2).mean()),5),"frac_gt3":round(float((r>3).mean()),5)}
raise_pose=base_pose(2.75)
res["stretch_raise_before"]=stretch(Wfix,raise_pose)
res["stretch_raise_after"]=stretch(W2,apply_solver(raise_pose,0,0))
res["stretch_down_before"]=stretch(Wfix,base_pose(0.5))
res["stretch_down_after"]=stretch(W2,apply_solver(base_pose(0.5),float(deltas[12,0]),float(deltas[12,1])))
res["delta_max_rad"]=deltas.max(0).tolist(); res["delta_mean_rad"]=deltas.mean(0).tolist()
print(json.dumps(res,indent=1),flush=True)
json.dump(res,open(f"{D}/gate.json","w"),indent=1)
