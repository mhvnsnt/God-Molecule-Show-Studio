import numpy as np, json, sys
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
kev=Rig("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz")
b=kev.parts[0]; pos=b["basis"]; W=b["W"]
cols=np.zeros((len(pos),3),np.float32); cnt=np.zeros(len(pos),np.float32)
np.add.at(cols,b["lv"],b["cols"]); np.add.at(cnt,b["lv"],1); cols/=np.maximum(cnt,1)[:,None]
dark=cols.max(1)<0.12
dom=W.argmax(1)
arm=np.where(np.isin(dom,[kev.bidx[n] for n in ["LeftForeArm","RightForeArm","LeftHand","RightHand"]])&(pos[:,2]<0.55))[0][::25]
core=np.where(dark&(np.abs(pos[:,1])<0.19)&(pos[:,2]>-0.05)&(pos[:,2]<0.42)&~np.isin(dom,[kev.bidx[n] for n in ["LeftArm","LeftForeArm","RightArm","RightForeArm"]]))[0][::10]
print("arm sample",len(arm),"core sample",len(core),flush=True)
poses=json.loads(open("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_poses.json").read()[6:])
def skin_idx(idx,pose):
    skin=np.array([pose[i]@kev.rest_inv[i] for i in range(len(kev.bones))])
    p=pos[idx].astype(np.float64); w=W[idx].astype(np.float64)
    out=np.zeros_like(p)
    for bi in range(len(kev.bones)):
        if w[:,bi].max()<=0: continue
        out+=w[:,bi:bi+1]*(p@skin[bi][:3,:3].T+skin[bi][:3,3])
    return out
def clearance(pd):
    pose=kev.pose_matrices({k:tuple(v) for k,v in pd.items()})
    A=skin_idx(arm,pose); C=skin_idx(core,pose)
    dmin=np.full(len(A),9e9)
    for i in range(0,len(A),256):
        d=np.linalg.norm(A[i:i+256,None,:]-C[None,:,:],axis=2); dmin[i:i+256]=d.min(1)
    return round(float(dmin.min()),4),int((dmin<0.008).sum()),int((dmin<0.02).sum()),len(A)
for name in ["relaxed","gesture"]:
    print(name,clearance(poses[name]),flush=True)
    for axis,dz in [(2,-0.35),(1,0.3),(1,-0.3),(0,0.2),(0,-0.2)]:
        pd={k:list(v) for k,v in poses[name].items()}
        pd["LeftArm"][axis]+=dz; pd["RightArm"][axis]-=dz if axis!=0 else -dz
        print(" axis",axis,dz,clearance(pd),flush=True)
