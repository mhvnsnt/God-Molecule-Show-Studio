import numpy as np, json, math, os, sys, time
sys.path.insert(0,"/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23/src")
from softrender import render
from PIL import Image, ImageDraw
ROOT="/home/hatch/workspace/god-molecule-mars-strand-dreads-dec23"
z=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz",allow_pickle=False)
st=np.load(f"{ROOT}/work/strands.npz",allow_pickle=False); guides=st["guides"]; K=len(guides)
wt=np.load(f"{ROOT}/work/weights.npz",allow_pickle=False)
verts,bones,ws=wt["verts"],wt["bones"],wt["ws"].astype(float)
sim=json.load(open(f"{ROOT}/work/sim_frames.json"))
def rot(axis,ang):
    axis=np.asarray(axis,float); axis/=np.linalg.norm(axis)
    Kx=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+math.sin(ang)*Kx+(1-math.cos(ang))*(Kx@Kx)
def part(pi):
    pos=z[f"p{pi}_basis"].astype(float); lv=z[f"p{pi}_lv"]; tri=lv[z[f"p{pi}_tri"]]
    cols=z[f"p{pi}_cols"].astype(float); vc=np.zeros((len(pos),3))
    for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
    vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None]
    disp=np.clip(np.sqrt(np.clip(vc,0,4))*1.35,0,1)
    return pos,tri,disp,z[f"p{pi}_vn"].astype(float)
parts=[part(i) for i in range(9)]
rest_jaw=z["bone_rest"][3].astype(float)
def jaw_local(jo):
    basis=np.eye(4); basis[:3,:3]=rot([1,0,0],0.261799*jo); basis[2,3]=-0.045*jo
    M=rest_jaw@basis@np.linalg.inv(rest_jaw); return M[:3,:3],M[:3,3]
# sparse influence groups
is_head=bones==2; is_jaw=bones==3; is_dread=bones>=6
dv,db,dw=verts[is_dread],bones[is_dread]-6,ws[is_dread]
_o=np.argsort(db); dv,db,dw=dv[_o],db[_o],dw[_o]
db_bounds=np.searchsorted(db,np.arange(K*4+1))
hv,hw=verts[is_head],ws[is_head]; jv,jw=verts[is_jaw],ws[is_jaw]
pivots=guides[:,:4].reshape(-1,3)
def skin_p0(fr,talk=True):
    pos=parts[0][0].copy()
    vals={"blink_L":fr["blink"],"blink_R":fr["blink"],**(fr["vis"] if talk else {})}
    for ki,kn in enumerate(["blink_L","blink_R","AA","OH","EE","MM","smile"]):
        v=vals.get(kn,0.0)
        if v: pos[z[f"p0_key{ki}_idx"]]+=v*z[f"p0_key{ki}_delta"].astype(float)
    jo=fr["jaw_open"] if talk else 0.0
    Jr,Jt=jaw_local(jo)
    out=np.zeros_like(pos)
    contrib=[pos[hv]*hw[:,None],(pos[jv]@Jr.T+Jt)*jw[:,None]]
    vlist=[hv,jv]
    rots=np.array(fr["seg_rots"]).reshape(-1,3,3); ploc=np.array(fr["particles_local"])[:,:4].reshape(-1,3)
    for b in range(K*4):
        lo,hi=db_bounds[b],db_bounds[b+1]
        if lo==hi: continue
        vv=dv[lo:hi]
        tr=(pos[vv]-pivots[b])@rots[b].T+ploc[b]
        contrib.append(tr*dw[lo:hi][:,None]); vlist.append(vv)
    contrib=np.vstack(contrib); vall=np.concatenate(vlist)
    for c in range(3): out[:,c]=np.bincount(vall,weights=contrib[:,c],minlength=len(pos))
    return out
def build_frame(fr,talk=True):
    yaw,pitch,bob,roll=fr["yaw"],fr["pitch"],fr["bob"],fr["roll"]
    R=rot([0,0,1],yaw)@rot([1,0,0],pitch)@rot([0,1,0],roll)
    C=np.array([0,0,0.42]); T=C+np.array([0,0,bob])-R@C
    jo=fr["jaw_open"] if talk else 0.0; Jr,Jt=jaw_local(jo)
    poss=[];cols=[];tris=[];off=0
    light=np.array([-0.35,-0.75,0.55]); light/=np.linalg.norm(light)
    for pi in range(9):
        pos,tri,disp,vn=parts[pi]
        if pi==0: lp=skin_p0(fr,talk)
        elif pi in (1,2,3,5): lp=pos.copy()
        elif pi in (4,6,7):
            lp=pos.copy()
            if pi==7 and talk and jo:
                lp=lp.copy(); lp[z["p7_key1_idx"]]+=0.3*jo*z["p7_key1_delta"].astype(float)
            lp=lp@Jr.T+Jt
        else: # mouth sock head/jaw
            pw=z["p8_weights"].astype(float); lp=pw[:,2:3]*pos+pw[:,3:4]*(pos@Jr.T+Jt)
        wp=lp@R.T+T
        n=vn@R.T; shade=0.38+0.72*np.clip(n@light,0,1)
        col=disp*shade[:,None]
        if pi in (1,2): col=np.tile(np.array([0.92,0.95,1.0]),(len(pos),1))*(0.85+0.3*np.clip(n@light,0,1))[:,None]
        poss.append(wp); cols.append(np.clip(col,0,1)); tris.append(tri+off); off+=len(pos)
    return np.vstack(poss),np.vstack(cols),np.vstack(tris)
def with_bg(fr,fr_bg):
    p,c,t=build_frame(fr,True)
    pb,cb,tb=build_frame(fr_bg,False)
    Rb=rot([0,0,1],-0.25); pb=pb@Rb.T*0.68+np.array([0.98,1.85,0.72])
    return np.vstack([p,pb]),np.vstack([c,cb*0.85]),np.vstack([t,tb+len(p)])
# camera path (restored keys, smoothstep interp)
keys=[(1,(0.85,-2.35,0.62),(0,0,0.44)),(60,(1.15,-2.1,0.60),(0,0,0.44)),
      (96,(2.0,-0.9,0.55),(0,0.05,0.42)),(120,(0.55,-2.0,0.56),(0,0,0.44)),
      (156,(0.32,-1.65,0.50),(-0.02,-0.05,0.42)),(192,(0.7,-2.2,0.60),(0,0,0.44))]
def ss(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def cam_at(f):
    f=f+1
    for (f0,l0,t0),(f1,l1,t1) in zip(keys,keys[1:]):
        if f0<=f<=f1:
            a=ss((f-f0)/(f1-f0)); return tuple(np.array(l0)*(1-a)+np.array(l1)*a),tuple(np.array(t0)*(1-a)+np.array(t1)*a)
    return keys[-1][1],keys[-1][2]
os.makedirs(f"{ROOT}/work/frames",exist_ok=True)
t0=time.time(); contact_idx=[0,36,72,96,120,144,156,180]; contact={}
for f in range(192):
    fr=sim["frames"][f]; fr_bg=dict(sim["frames"][(f+60)%192]); fr_bg["yaw"]*=0.35
    p,c,t=with_bg(fr,fr_bg); loc,tgt=cam_at(f)
    img=render(p,c,t,loc,tgt,W=768,H=432)
    Image.fromarray(img).save(f"{ROOT}/work/frames/f{f:03d}.png")
    if f in contact_idx: contact[f]=img
    if f%48==0: print("frame",f,round(time.time()-t0,1),flush=True)
sheet=Image.new("RGB",(1536,864),(15,15,20)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(contact_idx):
    sheet.paste(Image.fromarray(contact[f]),((i%2)*768,(i//2)*216))
    d.rectangle([ (i%2)*768,(i//2)*216,(i%2)*768+90,(i//2)*216+18],fill=(0,0,0))
    d.text(((i%2)*768+6,(i//2)*216+4),f"frame {f+1}",fill=(255,255,255))
# contact frames are 768x432, sheet rows overlap: rebuild properly scaled
sheet=Image.new("RGB",(1024,1152),(15,15,20)); d=ImageDraw.Draw(sheet)
for i,f in enumerate(contact_idx):
    im=Image.fromarray(contact[f]).resize((512,288))
    sheet.paste(im,((i%2)*512,(i//2)*288)); d.text(((i%2)*512+8,(i//2)*288+6),f"frame {f+1}",fill=(255,255,255))
sheet.save(f"{ROOT}/proof/contact.jpg",quality=90)
print("frames done",round(time.time()-t0,1))
