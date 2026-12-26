import sys, json, numpy as np, time
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-trap-dec20")
sys.path.insert(0,"/home/hatch/workspace/god-molecule-promo-redo/work")
from common import k, basis, W2, band, bidx, bedges, stretch, grad, mkposes, skin_idx, poses, B
from common2 import region, ridx, redges, stretch_region, grad_region
from choreo import pose_at, FPS, DUR
from scipy import ndimage
D="/home/hatch/workspace/god-molecule-kevin-trap-dec20"
W3=np.load(f"{D}/kevin_body_weights_v4_trap.npy").astype(np.float32)
res={"exact_region":"TOP of shoulder above clavicle to trapezius neck-shoulder connection: z 0.50-0.635, |y| 0.03-0.32, ForeArm/Hand-dominant excluded, Arm-dominant cap INCLUDED",
     "exact_region_verts":int(len(ridx)),"exact_region_edges":int(len(redges)),"band":"z 0.38-0.635, |y|<0.32, core(Spine1/2,Neck,Head,Shoulders)>0.5, arm/hand-dominant excluded",
     "band_verts":int(len(bidx)),"band_edges":int(len(bedges)),
     "poses":"down_solver=B2 down+0.25 push-out; raise=down+1.35 arm, clavicle follow -0.18; head_turn=yaw comp1 0.55; head_nod=comp0 0.35; shrug=Shoulder comp0 +0.30"}
ps=mkposes(clav=-0.18,neck_follow=0.0)
for label,Wx in [("before_B2",W2),("after_v4",W3)]:
    res[label]={"weight_grad_band":grad(Wx),"weight_grad_exact_region":grad_region(Wx),
                "exact_region_top_shoulder":{n:stretch_region(Wx,p) for n,p in ps.items()},
                "band":{n:stretch(Wx,p) for n,p in ps.items()}}
    print(label,res[label],flush=True)
# displacement change (how far the fix moves band surface vs B2, mm)
res["disp_change_mm"]={}
for n,p in ps.items():
    d=np.linalg.norm(skin_idx(p,bidx,W3)-skin_idx(p,bidx,W2),axis=1)*1000
    res["disp_change_mm"][n]={"mean":round(float(d.mean()),2),"p99":round(float(np.percentile(d,99)),2),"max":round(float(d.max()),2)}
print("disp",res["disp_change_mm"],flush=True)
# penetration gate over the proof choreo, B2 occupancy method rebuilt per weights
Wfix=np.load("/home/hatch/workspace/god-molecule-charfix-dec20/kevin_body_weights_fixed.npy").astype(np.float32)
dom=Wfix.argmax(1)
torso_b=[B[b] for b in ["Hips","Spine","Spine1","Spine2","LeftShoulder","RightShoulder"]]
torso_idx=np.where(np.isin(dom,torso_b)&(basis[:,2]>-0.05)&(basis[:,2]<0.60)&(np.abs(basis[:,1])<0.26))[0]
arm_idx={}
for side in ["Left","Right"]:
    ab=[B[side+s] for s in ["Arm","ForeArm","Hand"]]+[B[b] for b in k.bones if b.startswith(side+"Hand") and b!=side+"Hand"]
    arm_idx[side]=np.where(np.isin(dom,ab)&(np.abs(basis[:,1])>=0.21))[0][::3]
CELL=0.004; LO=np.array([-0.22,-0.30,-0.06],np.float32); HI=np.array([0.22,0.30,0.62],np.float32)
shape=np.ceil((HI-LO)/CELL).astype(int)
def build_occ(Wx):
    pos=skin_idx(poses["down"],torso_idx,Wx)
    grid=np.zeros(shape,bool); ijk=np.floor((pos-LO)/CELL).astype(int)
    ok=np.all((ijk>=0)&(ijk<shape),axis=1); ijk=ijk[ok]
    grid[ijk[:,0],ijk[:,1],ijk[:,2]]=True
    grid=ndimage.binary_closing(grid,structure=np.ones((3,3,1)),iterations=1)
    filled=np.zeros_like(grid)
    for z in range(shape[2]): filled[:,:,z]=ndimage.binary_fill_holes(grid[:,:,z])
    din=(ndimage.distance_transform_edt(filled)*CELL).astype(np.float32)
    return filled,din
def pen(pos,filled,din):
    ijk=np.floor((pos-LO)/CELL).astype(int); ok=np.all((ijk>=0)&(ijk<shape),axis=1)
    depth=np.zeros(len(pos),np.float32); ii=ijk[ok]
    inside=filled[ii[:,0],ii[:,1],ii[:,2]]; d=np.zeros(ok.sum(),np.float32)
    d[inside]=din[ii[inside,0],ii[inside,1],ii[inside,2]]; depth[ok]=d; return depth
NF=int(DUR*FPS)
for label,Wx in [("before_B2",W2),("after_v4",W3)]:
    filled,din=build_occ(Wx); maxpen=0; tot2=0; frames_pen=0
    for i in range(NF):
        kp=pose_at(i/FPS,poses); fp=0
        for side in ["Left","Right"]:
            dep=pen(skin_idx(kp,arm_idx[side],Wx),filled,din)
            maxpen=max(maxpen,float(dep.max())); fp+=int((dep>0.002).sum())
        tot2+=fp; frames_pen+= 1 if fp else 0
    res[label]["penetration_choreo"]={"frames":NF,"max_pen_mm":round(maxpen*1000,2),
        "vert_frames_gt2mm":tot2,"frames_with_pen_gt2mm":frames_pen,
        "note":"every 3rd arm vert, sleeve-root |y|<0.21 excluded, occupancy rebuilt from same weights, B2 delta schedule"}
    print(label,"pen",res[label]["penetration_choreo"],flush=True)
# head-part stray Arm/Shoulder verts at trap ridge (the dashed strip)
hp=k.parts[1]; hb=hp["basis"]
for label,HW in [("before_B2",hp["W"].astype(np.float32)),
                 ("after_v4",np.load(f"{D}/kevin_head_weights_v4.npy").astype(np.float32))]:
    bad=[B[x] for x in ["LeftArm","RightArm","LeftShoulder","RightShoulder"]]
    amt=HW[:,bad].sum(1)
    res[label]["head_part_stray_arm_shoulder"]={
        "verts_amt_gt0.5":int((amt>0.5).sum()),"verts_amt_gt0.01":int((amt>0.01).sum()),
        "max_amt":round(float(amt.max()),3),
        "note":"before: 32 Arm=1.0 verts at z 0.619-0.625 |y| 0.105-0.11 + 352 Shoulder=1.0 neck-side verts in KEVIN_head"}
    print(label,"head stray",res[label]["head_part_stray_arm_shoulder"],flush=True)
json.dump(res,open(f"{D}/gate.json","w"),indent=1)
print("gate.json written")
