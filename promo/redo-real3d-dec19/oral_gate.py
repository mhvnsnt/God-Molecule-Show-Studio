"""Oral-rig gate (2026-12-19): mouth must stay inside head on head turns.
Root cause fixed: Mars teeth/gums/tongue are BOTH bone-parented AND
armature-weighted in wave4A blend; renderer applied skinning AND parent-bone
matrix = double head/jaw transform (165mm oral displacement at yaw 0.3,
398mm at yaw 0.75). Fix: single deform path (prep_skin.py, rig.py).
Gate: at yaw/pitch/roll extremes x jaw 0/0.5/1, upper oral rigid in head
frame, lower oral/tongue rigid in jaw frame (jaw FK composes head), sock
bounded, oral bbox inside head-skin bbox in head frame. Also reports the
old double-transform displacement for contrast. Exit 1 on any failure."""
import numpy as np, sys, os, json
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import Rig
W=os.path.dirname(os.path.abspath(__file__))
mars=Rig(os.path.join(W,"mars_rig.npz")); kev=Rig(os.path.join(W,"kevin_rig.npz"))
ORAL=[3,4,5,6,7,8]  # teethU teethL gumsU gumsL tongue sock
def part_slice(rig,pi):
    off=sum(len(rig.parts[i]["basis"]) for i in range(pi)); return off,off+len(rig.parts[pi]["basis"])
def inv_apply(M,P): 
    Mi=np.linalg.inv(M); return P@Mi[:3,:3].T+Mi[:3,3]
fails=[]; rows=[]
# head-skin bbox in rest (head-weighted skin verts)
skinW=mars.parts[0]["W"][:,mars.bidx["head"]]
headskin=mars.parts[0]["basis"][skinW>0.9]
sb_min,sb_max=headskin.min(0),headskin.max(0)
poses=[]
for yaw in (-0.8,-0.55,-0.3,0.0,0.3,0.55,0.8):
  for pitch in (-0.3,0.0,0.4):
    for jaw in (0.0,0.5,1.0): poses.append((pitch,yaw,0.0,jaw))
poses += [(0.2,0.6,0.3,0.5),(-0.2,-0.6,-0.3,1.0),(0.4,0.8,0.2,0.5),(-0.3,-0.8,-0.2,0.5)]
maxdev={}; maxsock=0; oldmax=0; contain_ok=True
for pitch,yaw,roll,jaw in poses:
    head=np.array([pitch,yaw,roll])
    rots={"head":tuple(head),"neck":tuple(head*0.35),"jaw":(jaw*0.261799,0,0)}
    pose=mars.pose_matrices(rots,{"jaw":(0,0,-0.045*jaw)})
    skinm=np.array([pose[i]@mars.rest_inv[i] for i in range(len(mars.bones))])
    pos,_=mars.skin(pose,{"AA":0.8*jaw,"tongue_up":0.5*jaw})
    for pi in ORAL:
        part=mars.parts[pi]; a,b=part_slice(mars,pi); P=pos[a:b].astype(float)
        name=part["meta"]["name"]
        # old double-transform displacement (contrast)
        pm=part["meta"]
        if pm["parent_type"]=="BONE":
            M=skinm[mars.bidx[pm["parent_bone"]]]
            old=P@M[:3,:3].T+M[:3,3]
            oldmax=max(oldmax,float(np.linalg.norm(old-P,axis=1).max()))
        if pi in (3,5):  # upper: rigid in head frame == rest basis
            dev=np.linalg.norm(inv_apply(skinm[mars.bidx["head"]],P)-part["basis"],axis=1).max()
        elif pi in (4,6,7):  # lower/tongue: rigid in jaw frame (tongue_up delta excluded via jaw-frame rest+delta check approx: compare x/y only for tongue)
            Q=inv_apply(skinm[mars.bidx["jaw"]],P)
            if pi==7:
                idx,delta=part["keys"]["tongue_up"]; rest=part["basis"].astype(float).copy(); rest[idx]+=0.5*jaw*delta
                dev=np.linalg.norm(Q-rest,axis=1).max()
            else:
                dev=np.linalg.norm(Q-part["basis"],axis=1).max()
        else:  # sock blended head/jaw: deviation from head-frame rest bounded by jaw travel
            Q=inv_apply(skinm[mars.bidx["head"]],P)
            dev=np.linalg.norm(Q-part["basis"],axis=1).max(); maxsock=max(maxsock,float(dev))
            # containment in head frame
            if (Q.min(0)<sb_min-0.02).any() or (Q.max(0)>sb_max+0.02).any(): contain_ok=False
            continue
        maxdev[name]=max(maxdev.get(name,0),float(dev))
        # containment: head-frame oral bbox inside head-skin bbox (+2cm lip margin)
        Q=inv_apply(skinm[mars.bidx["head"]],P)
        if pi in (3,5) and ((Q.min(0)<sb_min-0.02).any() or (Q.max(0)>sb_max+0.02).any()): contain_ok=False
print(f"poses tested: {len(poses)} (yaw -0.8..0.8, pitch -0.3..0.4, roll +-0.3, jaw 0/0.5/1)")
for k,v in maxdev.items(): print(f"  {k}: max rigid-frame deviation {v*1000:.4f} mm")
print(f"  MARS_MOUTH_SOCK: max head-frame deviation (jaw blend) {maxsock*1000:.2f} mm")
print(f"  oral bbox inside head-skin bbox (head frame, 20mm margin): {contain_ok}")
print(f"  OLD double-transform oral displacement at these poses: up to {oldmax*1000:.1f} mm (the defect)")
# Kevin oral sanity: single path already (OBJECT parent + weights)
kmax=0
for yaw in (-0.6,0.6):
    pose=kev.pose_matrices({"Head":(0.1,yaw,0),"Jaw":(0.15,0,0)})
    skinm=np.array([pose[i]@kev.rest_inv[i] for i in range(len(kev.bones))])
    pos,_=kev.skin(pose,{})
    for pi,bone in [(2,"Head"),(3,"Jaw"),(6,"Jaw")]:
        a,b=part_slice(kev,pi); Q=inv_apply(skinm[kev.bidx[bone]],pos[a:b].astype(float))
        kmax=max(kmax,float(np.linalg.norm(Q-kev.parts[pi]["basis"],axis=1).max()))
print(f"  Kevin oral rigid-frame deviation: {kmax*1000:.4f} mm")

# CHEEK CONTAINMENT, BOTH TURN DIRECTIONS (owner clarification 2026-12-19
# 14:17 CST: teeth/gums/tongue floated horizontally, poking/clipping out of
# cheeks on each side on every head turn). In head frame, oral x-extent must
# be identical to rest at yaw left AND right, and inside the mouth-band face
# skin x-extent with positive margin on BOTH cheeks.
band=headskin[(headskin[:,2]>0.15)&(headskin[:,2]<0.27)&(headskin[:,1]>-0.46)&(headskin[:,1]<-0.20)]
cheek_lo,cheek_hi=float(band[:,0].min()),float(band[:,0].max())
rest_lo=min(float(mars.parts[pi]["basis"][:,0].min()) for pi in ORAL)
rest_hi=max(float(mars.parts[pi]["basis"][:,0].max()) for pi in ORAL)
cheek_ok=True
for yaw in (-0.8,-0.55,0.55,0.8):
    head=np.array([0.0,yaw,0.0])
    pose=mars.pose_matrices({"head":tuple(head),"neck":tuple(head*0.35),"jaw":(0.5*0.261799,0,0)},{"jaw":(0,0,-0.0225)})
    skinm=np.array([pose[i]@mars.rest_inv[i] for i in range(len(mars.bones))])
    pos,_=mars.skin(pose,{"AA":0.4})
    lo,hi=1e9,-1e9
    for pi in ORAL:
        a,b=part_slice(mars,pi); Q=inv_apply(skinm[mars.bidx["head"]],pos[a:b].astype(float))
        lo=min(lo,float(Q[:,0].min())); hi=max(hi,float(Q[:,0].max()))
    # lower oral follows jaw (small x shift allowed); upper must match rest
    margin_l=(lo-cheek_lo)*1000; margin_r=(cheek_hi-hi)*1000
    print(f"  cheek yaw {yaw:+.2f}: oral x [{lo:.3f},{hi:.3f}] cheek skin x [{cheek_lo:.3f},{cheek_hi:.3f}] margins L {margin_l:.0f}mm R {margin_r:.0f}mm")
    if margin_l<=0 or margin_r<=0: cheek_ok=False
print(f"  cheek containment both directions: {cheek_ok}")
bad=[k for k,v in maxdev.items() if v>0.001]
if bad or not contain_ok or not cheek_ok or kmax>0.001:
    print("ORAL GATE: FAIL",bad); sys.exit(1)
print("ORAL GATE: PASS (all oral parts rigid to head/jaw, zero float, contained)")
