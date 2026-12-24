import numpy as np, json, sys
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
kev=Rig("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz")
b=kev.parts[0]; pos=b["basis"]; W=b["W"].copy()
cols=np.zeros((len(pos),3),np.float32); cnt=np.zeros(len(pos),np.float32)
np.add.at(cols,b["lv"],b["cols"]); np.add.at(cnt,b["lv"],1); cols/=np.maximum(cnt,1)[:,None]
dark=cols.max(1)<0.12
print("dark",dark.sum(),"pos y=lat z=up x=depth")
for z0 in np.arange(-0.2,0.65,0.1):
    m=dark&(pos[:,2]>=z0)&(pos[:,2]<z0+0.1)
    if m.sum(): print(f"z{z0:.1f} n{m.sum()} y[{pos[m,1].min():.3f},{pos[m,1].max():.3f}] x[{pos[m,0].min():.3f},{pos[m,0].max():.3f}]")
poses=json.loads(open("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_poses.json").read()[6:])
# arm verts by dominant bone, torso shirt core verts
dom=W.argmax(1)
arm=np.isin(dom,[kev.bidx[n] for n in ["LeftArm","LeftForeArm","RightArm","RightForeArm"]]) & (pos[:,2]<0.55)
core=dark&(np.abs(pos[:,1])<0.20)&(pos[:,2]>-0.05)&(pos[:,2]<0.48)
print("arm verts",arm.sum(),"core shirt",core.sum())
def clearance(pose_dict,Wm=None):
    old=b["W"]
    if Wm is not None:
        b["W"]=Wm; b["bone_sel"]=[(bi,np.where(Wm[:,bi]>0)[0],Wm[Wm[:,bi]>0,bi]) for bi in b["bone_idx"]]
    pose=kev.pose_matrices({k:tuple(v) for k,v in pose_dict.items()})
    p,_=kev.skin(pose,{}); p=p[:len(pos)]
    if Wm is not None:
        b["W"]=old; b["bone_sel"]=[(bi,np.where(old[:,bi]>0)[0],old[old[:,bi]>0,bi]) for bi in b["bone_idx"]]
    A=p[arm][::7]; C=p[core][::3]
    dmin=np.full(len(A),9e9)
    for i in range(0,len(A),512):
        d=np.linalg.norm(A[i:i+512,None,:]-C[None,:,:],axis=2); dmin[i:i+512]=d.min(1)
    return float(dmin.min()), int((dmin<0.008).sum()), int((dmin<0.02).sum()), len(A)
for name in ["relaxed","gesture"]:
    print(name,"clearance min/<8mm/<20mm/n",clearance(poses[name]))
    for dz in [0.1,0.2,0.3,0.4]:
        pd={k:list(v) for k,v in poses[name].items()}
        pd["LeftArm"][2]+=dz; pd["RightArm"][2]-=dz
        print(" dz",dz,clearance(pd))
# shoulder weight jaggedness: edges in shoulder band
tri=b["tri"]; lv=b["lv"]
vt=lv[tri]  # vert idx per tri corner
edges=np.unique(np.sort(np.vstack([vt[:,[0,1]],vt[:,[1,2]],vt[:,[2,0]]]),axis=1),axis=0)
band=(np.abs(pos[:,1])>0.10)&(np.abs(pos[:,1])<0.40)&(pos[:,2]>0.30)&(pos[:,2]<0.62)&dark
eb=band[edges[:,0]]&band[edges[:,1]]
cols_idx=[kev.bidx[n] for n in ["Spine1","Spine2","Neck","LeftShoulder","LeftArm","RightShoulder","RightArm"]]
g=np.abs(W[edges[eb,0]][:,cols_idx]-W[edges[eb,1]][:,cols_idx]).sum(1)
print("shoulder band verts",band.sum(),"edges",eb.sum(),"weight grad mean",float(g.mean()),"p95",float(np.percentile(g,95)),"max",float(g.max()))
np.savez_compressed("shirt_masks.npz",dark=dark,arm=arm,core=core,band=band,edges=edges)
