import numpy as np, json, math, sys
sys.path.insert(0,"/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23/src")
from softrender import render
from PIL import Image, ImageDraw
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
exec(open(f"{ROOT}/src/render_proof.py").read().split('os.makedirs')[0])
# restored clump skinning for comparison panel
rw=np.load("/home/hatch/workspace/god-molecule-mars-restored-dec23/work/restored_weights.npz",allow_pickle=False)
W60=rw["W"].astype(float); curves=rw["curves"]
rsim=json.load(open("/home/hatch/workspace/god-molecule-mars-restored-dec23/work/sim_frames.json"))
def skin_restored(fr,rfr):
    pos=parts[0][0].copy()
    vals={"blink_L":fr["blink"],"blink_R":fr["blink"],**fr["vis"]}
    for ki,kn in enumerate(["blink_L","blink_R","AA","OH","EE","MM","smile"]):
        v=vals.get(kn,0.0)
        if v: pos[z[f"p0_key{ki}_idx"]]+=v*z[f"p0_key{ki}_delta"].astype(float)
    Jr,Jt=jaw_local(fr["jaw_open"])
    out=W60[:,2:3]*pos+W60[:,3:4]*(pos@Jr.T+Jt)
    rots=np.array(rfr["seg_rots"]).reshape(-1,3,3); ploc=np.array(rfr["particles_local"])[:,:3].reshape(-1,3)
    piv=curves.reshape(-1,3)
    for b in range(54):
        wcol=W60[:,6+b]; sel=wcol>1e-6
        if sel.any(): out[sel]+=wcol[sel][:,None]*((pos[sel]-piv[b])@rots[b].T+ploc[b])
    return out
def frame_with_p0(fr,p0_local):
    # build_frame but replace p0: monkey via copy of build logic simplified: use build_frame then swap first part verts
    p,c,t=build_frame(fr,True)
    R=rot([0,0,1],fr["yaw"])@rot([1,0,0],fr["pitch"])@rot([0,1,0],fr["roll"])
    C=np.array([0,0,0.42]); T=C+np.array([0,0,fr["bob"]])-R@C
    p[:len(p0_local)]=p0_local@R.T+T
    return p,c,t
def prior_p0(fr):
    pos=parts[0][0].copy()
    vals={"blink_L":fr["blink"],"blink_R":fr["blink"],**fr["vis"]}
    for ki,kn in enumerate(["blink_L","blink_R","AA","OH","EE","MM","smile"]):
        v=vals.get(kn,0.0)
        if v: pos[z[f"p0_key{ki}_idx"]]+=v*z[f"p0_key{ki}_delta"].astype(float)
    Jr,Jt=jaw_local(fr["jaw_open"]); wp=z["p0_weights"].astype(float)
    # prior: head + jaw + dread bones identity (rigid with head)
    return (wp[:,2:3]+wp[:,6:].sum(1,keepdims=True))*pos+wp[:,3:4]*(pos@Jr.T+Jt)
rows=[("rest forehead",0,(0.35,-1.55,0.62),(0,-0.05,0.55)),
      ("swing+gust f73",72,(1.3,-1.9,0.58),(0,0,0.44)),
      ("talk f145",144,(0.32,-1.65,0.50),(-0.02,-0.05,0.42))]
sheet=Image.new("RGB",(1536,1536),(15,15,20)); d=ImageDraw.Draw(sheet); stats={}
for ri,(label,f,loc,tgt) in enumerate(rows):
    fr=sim["frames"][f]; rfr=rsim["frames"][f]
    panels=[("prior rigid",prior_p0(fr)),("restored 18-clump",skin_restored(fr,rfr)),("strand 52",skin_p0(fr,True))]
    imgs=[]
    for ci,(name,p0) in enumerate(panels):
        p,c,t=frame_with_p0(fr,p0); img=render(p,c,t,loc,tgt,W=512,H=512); imgs.append(img)
        sheet.paste(Image.fromarray(img),(ci*512,ri*512))
        d.rectangle([ci*512,ri*512,ci*512+260,ri*512+20],fill=(0,0,0))
        d.text((ci*512+6,ri*512+5),f"{label} | {name}",fill=(255,255,255))
    # face ROI diff strand vs prior (center crop)
    a=imgs[0][150:400,150:362].astype(int); b=imgs[2][150:400,150:362].astype(int)
    stats[label]={"face_roi_maxdiff":int(np.abs(a-b).max()),"face_roi_changed_px":int((np.abs(a-b).max(2)>1).sum()),
                  "full_changed_px":int((np.abs(imgs[0].astype(int)-imgs[2].astype(int)).max(2)>1).sum())}
sheet.save(f"{ROOT}/proof/sidebyside.jpg",quality=90)
json.dump(stats,open(f"{ROOT}/work/sidebyside_gates.json","w"),indent=1)
print(json.dumps(stats,indent=1))
