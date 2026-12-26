import sys, numpy as np, json, copy, os
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
from scipy import ndimage
Wdir="/home/hatch/workspace/god-molecule-promo-redo/work"
k=Rig(f"{Wdir}/kevin_rig.npz"); basis=k.parts[0]["basis"].astype(np.float32)
Wfix=np.load("/home/hatch/workspace/god-molecule-charfix-dec20/kevin_body_weights_fixed.npy").astype(np.float32)
dom=Wfix.argmax(1)
torso_b=[k.bidx[b] for b in ["Hips","Spine","Spine1","Spine2","LeftShoulder","RightShoulder"]]
torso_idx=np.where(np.isin(dom,torso_b)&(basis[:,2]>-0.05)&(basis[:,2]<0.60)&(np.abs(basis[:,1])<0.26))[0]
arm_idx={}
for side in ["Left","Right"]:
    ab=[k.bidx[side+s] for s in ["Arm","ForeArm","Hand"]]+[k.bidx[b] for b in k.bones if b.startswith(side+"Hand") and b!=side+"Hand"]
    arm_idx[side]=np.where(np.isin(dom,ab)&(np.abs(basis[:,1])>=0.21))[0]
poses=json.loads(open(f"{Wdir}/kevin_poses.json").read()[6:])
def skin(pose,idx,Wx=None):
    Wx=Wfix if Wx is None else Wx
    pm=k.pose_matrices(pose); sk=np.array([pm[i]@k.rest_inv[i] for i in range(len(k.bones))],dtype=np.float32)
    pts=basis[idx]; Wsub=Wx[idx]; out=np.zeros_like(pts)
    for bi in range(len(k.bones)):
        sel=np.where(Wsub[:,bi]>0)[0]
        if len(sel): out[sel]+=Wsub[sel,bi,None]*(pts[sel]@sk[bi][:3,:3].T+sk[bi][:3,3])
    return out,pm
CELL=0.004; LO=np.array([-0.22,-0.30,-0.06],np.float32); HI=np.array([0.22,0.30,0.62],np.float32)
shape=np.ceil((HI-LO)/CELL).astype(int)
CACHE="/home/hatch/workspace/god-molecule-upgradeB2-dec20/occupancy.npz"
def build_occupancy():
    if os.path.exists(CACHE):
        d=np.load(CACHE); return d["filled"],d["din"],d["dout"]
    pos,_=skin(poses["down"],torso_idx)
    grid=np.zeros(shape,bool); ijk=np.floor((pos-LO)/CELL).astype(int)
    ok=np.all((ijk>=0)&(ijk<shape),axis=1); ijk=ijk[ok]
    grid[ijk[:,0],ijk[:,1],ijk[:,2]]=True
    grid=ndimage.binary_closing(grid,structure=np.ones((3,3,1)),iterations=1)
    filled=np.zeros_like(grid)
    for z in range(shape[2]): filled[:,:,z]=ndimage.binary_fill_holes(grid[:,:,z])
    din=(ndimage.distance_transform_edt(filled)*CELL).astype(np.float32)
    dout=(ndimage.distance_transform_edt(~filled)*CELL).astype(np.float32)
    np.savez_compressed(CACHE,filled=filled,din=din,dout=dout)
    return filled,din,dout
FILLED,DIN,DOUT=build_occupancy()
def pen_stats(pos):
    ijk=np.floor((pos-LO)/CELL).astype(int); ok=np.all((ijk>=0)&(ijk<shape),axis=1)
    depth=np.zeros(len(pos),np.float32); clear=np.full(len(pos),9.9,np.float32)
    ii=ijk[ok]; inside=FILLED[ii[:,0],ii[:,1],ii[:,2]]
    d=np.zeros(ok.sum(),np.float32); c=np.full(ok.sum(),9.9,np.float32)
    d[inside]=DIN[ii[inside,0],ii[inside,1],ii[inside,2]]
    c[~inside]=DOUT[ii[~inside,0],ii[~inside,1],ii[~inside,2]]
    depth[ok]=d; clear[ok]=c; return depth,clear
