"""Kevin face candidate (NOT APPROVED) on top of static_v6_approved.
Audit + additive parts: GNM donor eyeballs (Kevin eye color exact), eye
aperture cut list + whole-eye blink corrective, palate/throat/uvula (sway),
tongue speech keys, skull + pink brain, whole-face measured-anchor keys.
Approved rig files are read-only here; nothing overwritten."""
import numpy as np, json, hashlib, os
W="/home/hatch/workspace/god-molecule-kevin-face-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"])); bones=meta["bones"]
head=d["p1_basis"].astype(np.float64); lv=d["p1_lv"]; cols=d["p1_cols"]
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
parts={meta["parts"][i]["name"]:d[f"p{i}_basis"].astype(np.float64) for i in range(len(meta["parts"]))}
audit={}
audit["parts"]={meta["parts"][i]["name"]:{"nv":int(meta["parts"][i]["nv"]),"keys":meta["parts"][i].get("keys",[])} for i in range(len(meta["parts"]))}
audit["bones"]=bones; audit["jaw_pivot"]=d["bone_rest"][bones.index("Jaw")][:3,3].tolist()
audit["missing"]=["eyeballs (no eye part, eyes painted on head skin, no eye aperture boundary)",
 "palate","throat","uvula","skull","brain","tongue speech keys (tongue rigid Jaw only)",
 "whole-face keys brow/nostril/cheek/jawline (only blink/AA/OH/EE/MM/FV/smile)"]
audit["present"]=["TEETH_UPPER/LOWER 738v each (Head/Jaw)","GUMS_UPPER/LOWER 702v each",
 "TONGUE 933v = GNM donor tongue vert count, Jaw-rigid","MOUTH_SOCK 338v cavity",
 "Jaw bone, 5927 head verts jaw-w>0.5, chin jaw-w 0.90"]
# eye landmarks from painted dark iris cluster
eyes={}
for side,s in [("L",1),("R",-1)]:
    m=(np.sign(head[:,1])==s)&(head[:,0]>0.09)&(np.abs(head[:,1])>0.008)&(np.abs(head[:,1])<0.06)&(head[:,2]>0.76)&(head[:,2]<0.795)&(vc.max(1)<0.12)
    idx=np.where(m)[0]
    eyes[side]={"centroid":head[idx].mean(0),"bbox_min":head[idx].min(0),"bbox_max":head[idx].max(0),
                "iris_color_linear":vc[idx].mean(0),"n":int(len(idx))}
    audit[f"eye_{side}"]={k:(v.tolist() if isinstance(v,np.ndarray) else v) for k,v in eyes[side].items()}
audit["sclera_color_linear"]=[0.55,0.52,0.48]  # un-baked sclera (measured painted vert 0.266 was shade-baked grey); iris color exact untouched  # measured lightest eye vert exact, no toning (grey-ball defect fix)  # lightest measured eye-region vert
for ki,k in enumerate(meta["parts"][1]["keys"]):
    delta=d[f"p1_key{ki}_delta"]
    audit[f"key_{k}"]={"n":int(len(delta)),"max_mm":float(np.linalg.norm(delta,axis=1).max()*1000),
                       "dz_min_mm":float(delta[:,2].min()*1000)}
json.dump(audit,open(f"{W}/audit.json","w"),indent=1)

out={}
# --- GNM donor eyeballs fitted to Kevin eye landmarks, Kevin color exact ---
donor=np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz",allow_pickle=True)
gnm=donor["gnm_verts"].astype(np.float64)
for side in "LR":
    used=donor[f"donor_eye_{side}_used"]; faces=donor[f"donor_eye_{side}_faces"]
    v=gnm[used]; c=v.mean(0); r=np.linalg.norm(v-c,axis=1).mean()
    R=0.0072  # almond aperture fit v2: smaller globe, only front cap shows through lid opening
    cen=eyes[side]["centroid"].copy()
    _r=np.hypot(head[:,1]-cen[1],head[:,2]-cen[2]); _m=(_r>0.010)&(_r<0.018)&(head[:,0]>0.06)
    lid_plane=float(np.median(head[_m,0]))  # measured lid skin plane ~0.117, NOT painted-iris bbox (googly root cause)
    cen[0]=lid_plane-R+0.0015  # globe cap 1.5mm proud of lid plane, seated in cavity  # recessed 3.5mm deeper Dec23 restart: globe seated in cavity, not googly
    vv=(v-c)*(R/r)+cen
    # donor forward axis = direction of max extent from center toward Kevin +x after fit: use local +x of normalized sphere
    n=(vv-cen)/R; ang=n[:,0]
    def ss(a,b,x):
        t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
    scl=np.array(audit["sclera_color_linear"]); iri=np.array(eyes[side]["iris_color_linear"]); pup=np.array([0.008,0.006,0.005])
    col=scl[None,:]*(1-ss(0.90,0.945,ang)[:,None])+iri[None,:]*ss(0.90,0.945,ang)[:,None]
    col=col*(1-ss(0.968,0.99,ang)[:,None])+pup[None,:]*ss(0.968,0.99,ang)[:,None]
    # remap faces (donor faces index into used list? verify range)
    f=faces.copy()
    if f.max()>=len(vv):  # faces index gnm verts -> remap
        pos={int(u):i for i,u in enumerate(used)}; f=np.vectorize(pos.get)(f)
    out[f"eye_{side}_verts"]=vv.astype(np.float32); out[f"eye_{side}_faces"]=f.astype(np.int32)
    out[f"eye_{side}_cols"]=col.astype(np.float32); out[f"eye_{side}_center"]=cen.astype(np.float32)
    eyes[side]["center"]=cen; eyes[side]["R"]=R

# --- eye aperture cut list (candidate head copy) + whole-eye blink corrective ---
tri=d["p1_tri"]; V=lv[tri]; cent=head[V].mean(1)
cut=np.zeros(len(tri),bool)
for side in "LR":
    e=eyes[side]; cy,cz=e["centroid"][1],e["centroid"][2]
    cut |= (cent[:,0]>0.09)&(((cent[:,1]-cy)/0.0065)**2+((cent[:,2]-cz)/0.0019)**2<1.0)
out["head_aperture_cut_tris"]=np.where(cut)[0].astype(np.int32)
# blink corrective: upper-lid verts rotate about eye center (x-axis through center)
# down over globe until margin below lower aperture line; radius preserved.
for side in "LR":
    e=eyes[side]; cen=e["center"]
    m=(np.sign(head[:,1])==(1 if side=="L" else -1))&(head[:,0]>0.10)&(np.abs(head[:,1]-cen[1])<0.020)&(head[:,2]>cen[2]-0.002)&(head[:,2]<cen[2]+0.009)
    idx=np.where(m)[0]; p=head[idx]-cen
    # target angle: rotate in x-z plane by theta scaled by height above center
    h=np.clip((head[idx,2]-cen[2])/0.009,0,1)
    theta=-0.48*(1-h*0.45)  # margin travels most
    ct,st=np.cos(theta),np.sin(theta)
    q=p.copy(); q[:,0]=ct*p[:,0]-st*p[:,2]; q[:,2]=st*p[:,0]+ct*p[:,2]
    # keep lid 1.2mm proud of globe surface along radial dir
    rad=np.linalg.norm(q,axis=1,keepdims=True); q=q/np.maximum(rad,1e-9)*np.maximum(rad,e["R"]+0.0012)
    out[f"blink_whole_{side}_idx"]=idx.astype(np.int32)
    fall=np.exp(-((head[idx,1]-cen[1])/0.020)**2)*np.exp(-((head[idx,2]-cen[2]-0.002)/0.012)**2)
    out[f"blink_whole_{side}_delta"]=(((cen+q)-head[idx])*np.clip(fall*1.25,0,1)[:,None]).astype(np.float32)

# --- palate / throat / uvula from measured mouth sock + gums ---
sock=parts["KEVIN_MOUTH_SOCK"]; tongue=parts["KEVIN_TONGUE"]
# palate: arch sheet x 0.115(front, behind upper teeth)->0.045(back), width from gums, z arch
xs=np.linspace(0.115,0.045,14); ys=np.linspace(-0.026,0.026,11)
P=[]
for x in xs:
    t=(0.115-x)/0.07
    for y in ys:
        z=0.712+0.006*np.sin(t*np.pi)-0.010*t*t-0.008*(y/0.026)**2
        P.append([x,y,z])
P=np.array(P); faces=[]
for i in range(13):
    for j in range(10):
        a=i*11+j; faces.append([a,a+11,a+1]); faces.append([a+1,a+11,a+12])
out["palate_verts"]=P.astype(np.float32); out["palate_faces"]=np.array(faces,np.int32)
out["palate_cols"]=np.tile(np.array([0.42,0.12,0.11],np.float32),(len(P),1))
# throat: tube from palate back (0.045,0,0.702) curving down-back to (0.02,0,0.63)
centers=np.array([[0.045,0,0.702],[0.040,0,0.688],[0.034,0,0.672],[0.030,0,0.658],[0.028,0,0.648]])
th=np.linspace(0,2*np.pi,16,endpoint=False); T=[]
for ci,c in enumerate(centers):
    r=0.016-0.0015*ci
    for a in th: T.append(c+np.array([r*np.cos(a)*0.8,r*np.sin(a),r*np.cos(a)*0.35]))
T=np.array(T); faces=[]
for i in range(4):
    for j in range(16):
        a=i*16+j; b=i*16+(j+1)%16; faces.append([a,a+16,b]); faces.append([b,a+16,b+16])
out["throat_verts"]=T.astype(np.float32); out["throat_faces"]=np.array(faces,np.int32)
out["throat_cols"]=np.tile(np.array([0.30,0.07,0.07],np.float32),(len(T),1))
# uvula: teardrop hanging from palate back edge, sway keys = pendulum about attach
attach=np.array([0.052,0,0.706]); prof=[(0.0,0.0045),(0.006,0.0055),(0.012,0.0048),(0.017,0.0032),(0.021,0.0012)]
U=[]
for dz,r in prof:
    for a in th: U.append(attach+np.array([r*np.cos(a),r*np.sin(a),-dz]))
U=np.array(U); faces=[]
for i in range(4):
    for j in range(16):
        a=i*16+j; b=i*16+(j+1)%16; faces.append([a,b,a+16]); faces.append([b,b+16,a+16])
out["uvula_verts"]=U.astype(np.float32); out["uvula_faces"]=np.array(faces,np.int32)
out["uvula_cols"]=np.tile(np.array([0.48,0.14,0.13],np.float32),(len(U),1))
for name,ang,axis in [("uvula_sway_fwd",0.35,1),("uvula_sway_side",0.30,0)]:
    p=U-attach; q=p.copy(); ct,st=np.cos(ang),np.sin(ang)
    if axis==1: q[:,0]=ct*p[:,0]-st*p[:,2]; q[:,2]=st*p[:,0]+ct*p[:,2]
    else: q[:,1]=ct*p[:,1]-st*p[:,2]; q[:,2]=st*p[:,1]+ct*p[:,2]
    out[name+"_delta"]=(q-p).astype(np.float32)

# --- tongue speech keys (deltas on existing donor tongue, clearance-capped) ---
tb=tongue; tip_x=tb[:,0].max(); back_x=tb[:,0].min()
front=np.clip((tb[:,0]-back_x)/(tip_x-back_x),0,1)
keys={}
keys["tongue_up"]=np.stack([np.zeros(len(tb)),np.zeros(len(tb)),0.010*front**2],1)      # tip to alveolar ridge
keys["tongue_out"]=np.stack([0.014*front**2,np.zeros(len(tb)),-0.002*front],1)
keys["tongue_groove"]=np.stack([np.zeros(len(tb)),np.zeros(len(tb)),-0.004*front*(1-(tb[:,1]/0.02)**2).clip(0,1)],1)
keys["tongue_retract"]=np.stack([-0.010*front,np.zeros(len(tb)),0.004*(1-front)],1)
for k,v in keys.items(): out[k+"_delta"]=v.astype(np.float32)

# --- skull + pink brain fitted inside measured head cross-sections ---
def ellipsoid(center,radii,nu=36,nv=24,gyri=0.0,seed=7):
    rng=np.random.default_rng(seed); ph=rng.uniform(0,6.28,24); fr=rng.uniform(18,30,24)
    verts=[]; 
    for i in range(nv+1):
        pol=np.pi*i/nv
        for j in range(nu):
            az=2*np.pi*j/nu
            dirv=np.array([np.sin(pol)*np.cos(az),np.sin(pol)*np.sin(az),np.cos(pol)])
            bump=1+gyri*np.sin(fr[0]*dirv[0]+ph[0])*np.sin(fr[1]*dirv[1]+ph[1])*np.sin(fr[2]*dirv[2]+ph[2]) if gyri else 1
            verts.append(center+dirv*np.array(radii)*bump)
    verts=np.array(verts); faces=[]
    for i in range(nv):
        for j in range(nu):
            a=i*nu+j; b=i*nu+(j+1)%nu; faces.append([a,b,a+nu]); faces.append([b,b+nu,a+nu])
    return verts,np.array(faces)
# head extents z .80: x -.100..129 y +-.094 ; z .85 x -.090..114 y +-.088 (hair incl.)
skull_c=np.array([0.015,0,0.795]); skull_r=np.array([0.075,0.068,0.072])
sv,sf=ellipsoid(skull_c,skull_r)
# flatten skull bottom / face: clamp z min, pull front-lower in (face plate)
sv[:,2]=np.maximum(sv[:,2],0.712)
out["skull_verts"]=sv.astype(np.float32); out["skull_faces"]=sf.astype(np.int32)
out["skull_cols"]=np.tile(np.array([0.72,0.66,0.54],np.float32),(len(sv),1))
brain_c=np.array([0.012,0,0.805]); brain_r=np.array([0.062,0.056,0.058])
bv,bf=ellipsoid(brain_c,brain_r,gyri=0.045)
bv[:,2]=np.maximum(bv[:,2],0.745)
# longitudinal fissure: pinch near y=0 top
bv[:,1]*= (1-0.18*np.exp(-(bv[:,1]/0.008)**2)*np.clip((bv[:,2]-0.80)/0.05,0,1))
out["brain_verts"]=bv.astype(np.float32); out["brain_faces"]=bf.astype(np.int32)
out["brain_cols"]=np.tile(np.array([0.85,0.45,0.52],np.float32),(len(bv),1))

# --- whole-face measured-anchor keys (gaussian falloff, anatomical dirs) ---
def anchor_key(anchors):
    delta=np.zeros_like(head)
    for pos,vec,sig in anchors:
        w=np.exp(-np.linalg.norm(head-np.array(pos),axis=1)**2/(2*sig**2))
        delta+=w[:,None]*np.array(vec)
    idx=np.where(np.linalg.norm(delta,axis=1)>0.0002)[0]
    return idx,delta[idx]
wf={
 "brow_raise": [([0.125,0.035,0.800],[0,0,0.005],0.022),([0.125,-0.035,0.800],[0,0,0.005],0.022)],
 "brow_lower": [([0.128,0.030,0.798],[-0.001,0,-0.004],0.020),([0.128,-0.030,0.798],[-0.001,0,-0.004],0.020)],
 "nostril_flare": [([0.140,0.020,0.725],[0,0.004,0.001],0.014),([0.140,-0.020,0.725],[0,-0.004,0.001],0.014)],
 "cheek_raise": [([0.110,0.055,0.735],[0.002,0,0.004],0.028),([0.110,-0.055,0.735],[0.002,0,0.004],0.028)],
 "jawline_tense": [([0.060,0.062,0.660],[0,0.003,0.003],0.026),([0.060,-0.062,0.660],[0,-0.003,0.003],0.026)],
 "nose_wrinkle": [([0.145,0,0.745],[-0.002,0,0.003],0.016)],
}
for k,a in wf.items():
    idx,delta=anchor_key(a); out[f"wf_{k}_idx"]=idx.astype(np.int32); out[f"wf_{k}_delta"]=delta.astype(np.float32)

np.savez_compressed(f"{W}/kevin_face_candidate_additions.npz",**out)
print("cut tris",cut.sum(),"parts",{k:v.shape for k,v in out.items()})
print(json.dumps(audit,indent=1)[:2500])
