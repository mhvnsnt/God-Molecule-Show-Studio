import sys, numpy as np, json, copy
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from rig import Rig
k=Rig("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz")
p=k.parts[0]; basis=p["basis"].astype(float)
W=np.load("/home/hatch/workspace/god-molecule-charfix-dec20/kevin_body_weights_fixed.npy").astype(float)
dom=W.argmax(1)
torso_b=[k.bidx[b] for b in ["Hips","Spine","Spine1","Spine2","LeftShoulder","RightShoulder"]]
torso=np.isin(dom,torso_b)&(basis[:,2]>-0.05)&(basis[:,2]<0.60)&(np.abs(basis[:,1])<0.24)
arm_idx={}
for side in ["Left","Right"]:
    ab=[k.bidx[side+s] for s in ["Arm","ForeArm","Hand"]]+[k.bidx[b] for b in k.bones if b.startswith(side+"Hand") and b!=side+"Hand"]
    arm_idx[side]=np.where(np.isin(dom,ab))[0]
def skin(pose,idx=None):
    pm=k.pose_matrices(pose); sk=np.array([pm[i]@k.rest_inv[i] for i in range(len(k.bones))])
    pts=basis if idx is None else basis[idx]; Wx=W if idx is None else W[idx]
    out=np.zeros_like(pts)
    for bi in range(len(k.bones)):
        sel=Wx[:,bi]>0
        if sel.any(): out[sel]+=Wx[sel,bi,None]*(pts[sel]@sk[bi][:3,:3].T+sk[bi][:3,3])
    return out,pm
# torso ellipse radii per z from REST torso verts (shirt included, dominant spine)
zbins=np.linspace(-0.05,0.60,27); rx=np.zeros(26); ry=np.zeros(26); cx=np.zeros(26)
tb=basis[torso]
for i in range(26):
    m=(tb[:,2]>=zbins[i])&(tb[:,2]<zbins[i+1])
    if m.sum()>50:
        rx[i]=np.percentile(np.abs(tb[m,0]-np.median(tb[m,0])),99.5); ry[i]=np.percentile(np.abs(tb[m,1]),99.5); cx[i]=np.median(tb[m,0])
    print(f"z {zbins[i]:.2f} rx {rx[i]:.3f} ry {ry[i]:.3f} cx {cx[i]:.3f} n {m.sum()}")
np.savez("/home/hatch/workspace/god-molecule-upgradeB2-dec20/torso_ellipse.npz",zbins=zbins,rx=rx,ry=ry,cx=cx)
def penetration(pos_arm):
    # ellipse norm per vert using its z slice; exclude shoulder junction z>0.50
    zi=np.clip(np.searchsorted(zbins,pos_arm[:,2])-1,0,25)
    norm=np.sqrt(((pos_arm[:,0]-cx[zi])/np.maximum(rx[zi],1e-4))**2+(pos_arm[:,1]/np.maximum(ry[zi],1e-4))**2)
    depth=np.maximum(0,1-norm)*np.minimum(rx[zi],ry[zi])
    m=(pos_arm[:,2]<0.50)&(pos_arm[:,2]>-0.05)
    return depth[m],norm[m]
poses=json.loads(open("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_poses.json").read()[6:])
for name in ["down","relaxed","gesture"]:
    for side in ["Left","Right"]:
        pos,_=skin(poses[name],arm_idx[side]); dep,norm=penetration(pos)
        print(name,side,"maxpen mm",round(dep.max()*1000,2),"verts pen>1mm",int((dep>0.001).sum()),"pen>5mm",int((dep>0.005).sum()))
# axis sweep on down pose: vary each euler comp of LeftArm
for comp in range(3):
    for delta in [-0.3,-0.15,0.15,0.3]:
        pose=copy.deepcopy(poses["down"]); e=list(pose["LeftArm"]); e[comp]+=delta; pose["LeftArm"]=e
        pos,pm=skin(pose,arm_idx["Left"]); dep,_=penetration(pos)
        print("LeftArm comp",comp,"delta",delta,"maxpen mm",round(dep.max()*1000,2),"hand",pm[k.bidx["LeftHand"]][:3,3].round(3))
