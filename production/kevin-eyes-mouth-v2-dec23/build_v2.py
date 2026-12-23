"""Kevin eyes/mouth v2 candidate NOT APPROVED. Real assets only:
GNM donor eyeballs (subdivided, measured seat, Kevin iris exact), GNM donor
mouth sock full topology fitted to measured Kevin sock seat, existing Kevin
GNM teeth/gums/tongue kept, BodyParts3D brain/skull (held obj), BP3D
palate/uvula/pharynx if extracted. Approved rig read-only."""
import numpy as np, json, os, hashlib, collections
W="/home/hatch/workspace/god-molecule-kevin-eyes-mouth-dec23"
d=np.load("/home/hatch/workspace/god-molecule-promo-redo/work/kevin_rig.npz",allow_pickle=True)
meta=json.loads(str(d["meta"])); bones=meta["bones"]
head=d["p1_basis"].astype(float); lv=d["p1_lv"]; cols=d["p1_cols"].astype(float); tri=d["p1_tri"]
vc=np.zeros((len(head),3)); cnt=np.zeros(len(head)); np.add.at(vc,lv,cols); np.add.at(cnt,lv,1); vc/=cnt[:,None]
parts={meta["parts"][i]["name"]:d[f"p{i}_basis"].astype(float) for i in range(len(meta["parts"]))}
donor=np.load("/home/hatch/workspace/god-molecule-peanut-fix-dec22/gnm_donor_pack.npz",allow_pickle=True)
gnm=donor["gnm_verts"].astype(float)
out={}; report={}
# ---- audit: mouth aperture boundary loop ----
V=lv[tri]; edges=np.vstack([V[:,[0,1]],V[:,[1,2]],V[:,[2,0]]]); edges=np.sort(edges,axis=1)
uniq,counts=np.unique(edges,axis=0,return_counts=True); bnd=uniq[counts==1]
adj=collections.defaultdict(list)
for a,b in bnd: adj[int(a)].append(int(b)); adj[int(b)].append(int(a))
seen=set(); comps=[]
for s in adj:
    if s in seen: continue
    stack=[s]; comp=[]
    while stack:
        u=stack.pop()
        if u in seen: continue
        seen.add(u); comp.append(u); stack+=adj[u]
    comps.append(comp)
mouth_loop=max([c for c in comps if 0.68<head[c,2].mean()<0.72],key=len)
mp=head[mouth_loop]
report["mouth_aperture_loop"]={"verts":len(mouth_loop),"width_mm":float((mp[:,1].max()-mp[:,1].min())*1000),
 "height_mm":float((mp[:,2].max()-mp[:,2].min())*1000),"depth_x_mm":[float(mp[:,0].min()*1000),float(mp[:,0].max()*1000)],
 "centroid":[float(x) for x in mp.mean(0)]}
report["eye_aperture_boundary"]="none (no boundary loop at eyes; painted)"
lip=head[(head[:,0]>0.12)&(head[:,2]>0.685)&(head[:,2]<0.715)]
report["lip_front_x_mm"]=float(lip[:,0].max()*1000)
report["upper_teeth_front_x_mm"]=float(parts["KEVIN_TEETH_UPPER"][:,0].max()*1000)
report["teeth_behind_lip_mm"]=report["lip_front_x_mm"]-report["upper_teeth_front_x_mm"]
# ---- eyes: measured landmarks from very-dark painted cluster ----
def subdivide(v,f):
    # midpoint subdivision, project later onto sphere-ish donor shape via smoothing? keep linear (donor dense enough after 2x)
    cache={}; verts=list(v); faces=[]
    def mid(a,b):
        k=(min(a,b),max(a,b))
        if k not in cache:
            cache[k]=len(verts); verts.append((v[a]+v[b])/2)
        return cache[k]
    for a,b,c in f:
        ab,bc,ca=mid(a,b),mid(b,c),mid(c,a)
        faces+=[[a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]]
    return np.array(verts),np.array(faces)
eyes={}
for side,s in [("L",1),("R",-1)]:
    m=(np.sign(head[:,1])==s)&(head[:,0]>0.07)&(np.abs(head[:,1])>0.005)&(np.abs(head[:,1])<0.065)&(head[:,2]>0.755)&(head[:,2]<0.805)&(vc.max(1)<0.06)
    idx=np.where(m)[0]; cen_yz=head[idx].mean(0)
    iris_col=np.array([0.07080878241778596,0.02755125195585411,0.015793318581129076]) if side=="L" else np.array([0.066502053518619,0.026702687880506032,0.014666174310821525])
    # lid plane: median x of skin annulus 10-18mm from centroid in yz
    r=np.hypot(head[:,1]-cen_yz[1],head[:,2]-cen_yz[2])
    ann=(r>0.011)&(r<0.019)&(head[:,0]>0.06)&(np.sign(head[:,1])==s)
    lid_plane=float(np.median(head[ann,0]))
    R=0.0095  # 21mm globe, measured to Kevin socket (donor 29.2mm is GNM-frame stylized; Kevin fissure ~26x7mm)
    cen=np.array([lid_plane-0.0008-R, cen_yz[1], cen_yz[2]-0.0012])
    used=donor[f"donor_eye_{side}_used"]; faces=donor[f"donor_eye_{side}_faces"].copy()
    v=gnm[used]; c=v.mean(0)
    if faces.max()>=len(v):
        pos={int(u):i for i,u in enumerate(used)}; faces=np.vectorize(pos.get)(faces)
    # donor frame x=lat,y=up,z=fwd -> Kevin x=fwd,y=lat,z=up ; normalize to sphere R (donor globe near-spherical)
    vv=np.stack([v[:,2]-c[2],v[:,0]-c[0],v[:,1]-c[1]],1)
    vv=vv/np.linalg.norm(vv,axis=1,keepdims=True)*R+cen
    vv,faces=subdivide(vv,faces); vv,faces=subdivide(vv,faces)
    vv=cen+(vv-cen)/np.linalg.norm(vv-cen,axis=1,keepdims=True)*R
    n=(vv-cen)/R; ang=n[:,0]
    def ss(a,b,x):
        t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
    scl=np.array([0.17,0.155,0.135]); pup=np.array([0.006,0.005,0.004])
    iris_r=0.0050; cos_i=np.sqrt(1-(iris_r/R)**2)   # 11mm iris
    pup_r=0.0020; cos_p=np.sqrt(1-(pup_r/R)**2)     # 4mm pupil
    col=scl[None,:]*(1-ss(cos_i-0.03,cos_i+0.015,ang)[:,None])+iris_col[None,:]*ss(cos_i-0.03,cos_i+0.015,ang)[:,None]
    col=col*(1-ss(cos_p-0.015,cos_p+0.015,ang)[:,None])+pup[None,:]*ss(cos_p-0.015,cos_p+0.015,ang)[:,None]
    out[f"eye_{side}_verts"]=vv.astype(np.float32); out[f"eye_{side}_faces"]=faces.astype(np.int32)
    out[f"eye_{side}_cols"]=col.astype(np.float32); out[f"eye_{side}_center"]=cen.astype(np.float32)
    eyes[side]={"center":cen,"R":R,"lid_plane":lid_plane,"centroid_yz":cen_yz}
    report[f"eye_{side}"]={"center":[float(x) for x in cen],"R_mm":R*1000,"lid_plane_x_mm":lid_plane*1000,
      "apex_proud_of_lid_mm":-0.8,"iris_dia_mm":10.0,"pupil_dia_mm":4.0,"iris_color_linear":iris_col.tolist(),
      "sclera_linear":scl.tolist(),"verts":int(len(vv)),"faces":int(len(faces))}
# aperture cut almond + lid drape + blink
cent=head[V].mean(1); cut=np.zeros(len(tri),bool)
for side in "LR":
    e=eyes[side]; cy,cz=e["center"][1],e["center"][2]
    cut|=(cent[:,0]>0.09)&(((cent[:,1]-cy)/0.013)**2+((cent[:,2]-(cz-0.0005))/0.0030)**2<1.0)
out["head_aperture_cut_tris"]=np.where(cut)[0].astype(np.int32)
report["eye_aperture_cut_tris"]=int(cut.sum()); report["fissure_mm"]=[26.0,6.0]
# lid drape rest corrective: skin near aperture pulled onto globe offset shell (almond wrap)
drape_idx=[]; drape_delta=[]
for side,s in [("L",1),("R",-1)]:
    e=eyes[side]; cen=e["center"]; R=e["R"]
    ell=np.sqrt(((head[:,1]-cen[1])/0.016)**2+((head[:,2]-cen[2])/0.0075)**2)
    m=(np.sign(head[:,1])==s)&(head[:,0]>0.095)&(ell>0.45)&(ell<1.55)
    idx=np.where(m)[0]; p=head[idx]-cen; rad=np.linalg.norm(p,axis=1)
    target=R+0.0011
    # only pull verts that are inside shell (would clip globe) or far proud in lid band above/below
    q=p.copy()
    inside=rad<target
    q[inside]=p[inside]/rad[inside,None]*target
    w=np.exp(-((ell[idx]-0.85)/0.45)**2)
    delta=(q-p)*w[:,None]
    keep=np.linalg.norm(delta,axis=1)>0.00015
    drape_idx.append(idx[keep]); drape_delta.append(delta[keep])
    report[f"lid_drape_{side}"]={"verts":int(keep.sum()),"max_move_mm":float(np.linalg.norm(delta,axis=1).max()*1000)}
out["lid_drape_idx"]=np.concatenate(drape_idx).astype(np.int32)
out["lid_drape_delta"]=np.vstack(drape_delta).astype(np.float32)
# blink: rotate upper-lid band about y-axis through globe center, margin to below lower fissure
for side,s in [("L",1),("R",-1)]:
    e=eyes[side]; cen=e["center"]
    m=(np.sign(head[:,1])==s)&(head[:,0]>0.10)&(np.abs(head[:,1]-cen[1])<0.017)&(head[:,2]>cen[2]-0.001)&(head[:,2]<cen[2]+0.007)
    idx=np.where(m)[0]; p=head[idx]-cen
    h=np.clip((head[idx,2]-cen[2])/0.007,0,1); theta=-0.78*(1-h*0.30)
    ct,st=np.cos(theta),np.sin(theta); q=p.copy()
    q[:,0]=ct*p[:,0]-st*p[:,2]; q[:,2]=st*p[:,0]+ct*p[:,2]
    rad=np.linalg.norm(q,axis=1,keepdims=True); q=q/np.maximum(rad,1e-9)*np.maximum(rad,e["R"]+0.0011)
    fall=np.exp(-((head[idx,1]-cen[1])/0.017)**2)*np.exp(-((head[idx,2]-cen[2]-0.001)/0.0045)**2)
    out[f"blink_whole_{side}_idx"]=idx.astype(np.int32)
    out[f"blink_whole_{side}_delta"]=(((cen+q)-head[idx])*np.clip(fall*1.3,0,1)[:,None]).astype(np.float32)
    report[f"blink_{side}_max_travel_mm"]=float(np.linalg.norm(out[f"blink_whole_{side}_delta"],axis=1).max()*1000)

# lid margin rim sealing aperture edge to globe (almond loop on shell)
for side in "LR":
    e=eyes[side]; cen=e["center"]; R=e["R"]
    th=np.linspace(0,2*np.pi,64,endpoint=False)
    loop=np.stack([np.zeros(64),cen[1]+0.0132*np.cos(th),cen[2]-0.0005+0.0029*np.sin(th)],1)
    dirc=loop-cen; dirc[:,0]=np.sqrt(np.maximum((R+0.0007)**2-dirc[:,1]**2-dirc[:,2]**2,1e-8))
    loop=cen+dirc
    # tube radius 1.1mm in radial/loop-normal plane
    verts=[];faces=[]
    for i,p in enumerate(loop):
        radial=(p-cen)/np.linalg.norm(p-cen)
        tang=loop[(i+1)%64]-loop[(i-1)%64]; tang/=np.linalg.norm(tang)
        nrm=np.cross(tang,radial)
        for a in np.linspace(0,2*np.pi,8,endpoint=False):
            verts.append(p+0.0007*(np.cos(a)*radial+np.sin(a)*nrm))
    verts=np.array(verts)
    for i in range(64):
        for j in range(8):
            a=i*8+j;b=((i+1)%64)*8+j;c=((i+1)%64)*8+(j+1)%8;dd=i*8+(j+1)%8
            faces.append([a,b,dd]);faces.append([b,c,dd])
    out[f"lid_rim_{side}_verts"]=verts.astype(np.float32)
    out[f"lid_rim_{side}_faces"]=np.array(faces,np.int32)
    out[f"lid_rim_{side}_cols"]=np.tile(np.array([0.09,0.05,0.035],np.float32),(len(verts),1))

# ---- GNM donor mouth sock full, fitted to measured Kevin sock seat ----
sock_k=parts["KEVIN_MOUTH_SOCK"]
used=donor["donor_mouth_sock_used"]; faces=donor["donor_mouth_sock_faces"].copy(); v=gnm[used]
if faces.max()>=len(v):
    pos={int(u):i for i,u in enumerate(used)}; faces=np.vectorize(pos.get)(faces)
vv=np.stack([v[:,2],v[:,0],v[:,1]],1)  # to Kevin frame
# affine bbox fit to Kevin sock bbox
lo_k,hi_k=sock_k.min(0),sock_k.max(0); lo,hi=vv.min(0),vv.max(0)
vv=lo_k+(vv-lo)*(hi_k-lo_k)/(hi-lo)
out["gnm_sock_verts"]=vv.astype(np.float32); out["gnm_sock_faces"]=faces.astype(np.int32)
out["gnm_sock_cols"]=np.tile(np.array([0.085,0.018,0.018],np.float32),(len(vv),1))
report["gnm_sock"]={"verts":int(len(vv)),"faces":int(len(faces)),"kevin_sock_verts":int(len(sock_k)),
 "fit":"affine bbox to measured Kevin sock seat","bbox_min":lo_k.tolist(),"bbox_max":hi_k.tolist()}
# tongue speech + whole-face keys carried from PR124 pack (measured-anchor, labelled)
prev=np.load("/home/hatch/workspace/god-molecule-kevin-face-dec23/kevin_face_candidate_additions.npz")
for k in prev.files:
    if k.startswith("tongue_") or k.startswith("wf_") or k.startswith("uvula_sway"):
        out[k]=prev[k]
np.savez_compressed(f"{W}/kevin_v2_additions.npz",**out)
json.dump(report,open(f"{W}/report_v2.json","w"),indent=1)
print(json.dumps(report,indent=1))
