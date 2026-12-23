import numpy as np, json, hashlib
SRC="/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz"
DREAD="/home/hatch/workspace/god-molecule-mars-dread-rig-dec23/work"
z=np.load(SRC,allow_pickle=False); pos=z["p0_basis"].astype(np.float64); w=z["p0_weights"].astype(np.float64)
lv=z["p0_lv"]; tri=lv[z["p0_tri"]]
r=np.load(f"{DREAD}/rig_weights.npz",allow_pickle=False); W=r["W"].astype(np.float64); hair=r["hair"]; t=r["t"].astype(np.float64)
out={}
# --- proxy cluster displacement (recompute assignment, 9mm cells, hair/skin split)
cell=0.009; key=np.floor(pos/cell).astype(np.int64); key-=key.min(0); dims=key.max(0)+1
code=((key[:,0]*dims[1]+key[:,1])*dims[2]+key[:,2])*4+hair.astype(np.int64)
uniq,inv=np.unique(code,return_inverse=True)
p=np.load(f"{DREAD}/proxy_p0.npz",allow_pickle=False); ppos=p["pos"].astype(np.float64)
disp=np.linalg.norm(pos-ppos[inv],axis=1)*1000
def roi(name,m):
    out[name]={"n":int(m.sum()),"proxy_disp_mean_mm":float(disp[m].mean()),"proxy_disp_p95_mm":float(np.percentile(disp[m],95)),"proxy_disp_max_mm":float(disp[m].max())}
fore=(~hair)&(pos[:,2]>0.50)&(pos[:,2]<0.72)&(pos[:,1]<-0.12)
mouth=(~hair)&(pos[:,2]>0.15)&(pos[:,2]<0.40)&(pos[:,1]<-0.15)
roi("forehead_nonhair",fore); roi("mouth_jaw_nonhair",mouth); roi("all",np.ones(len(pos),bool)); roi("hair",hair)
out["verts_full"]=len(pos); out["verts_proxy"]=len(ppos); out["tris_full"]=len(tri); out["tris_proxy"]=len(p["tri"])
# --- boundary hair verts (edge to non-hair) dread weight
e=np.vstack([tri[:,[0,1]],tri[:,[1,2]],tri[:,[2,0]]]); e=np.unique(np.sort(e,axis=1),axis=0)
bnd=np.zeros(len(pos),bool); cross=e[hair[e[:,0]]!=hair[e[:,1]]]
bnd[np.unique(cross[hair[cross[:,0]],0])]=True; bnd[np.unique(cross[hair[cross[:,1]],1])]=True
# hair verts near forehead: front half, high z
fh=hair&(pos[:,1]<-0.02)&(pos[:,2]>0.52)
for name,m in [("boundary_hair",bnd),("front_high_hair",fh),("hair_all",hair)]:
    out[name]={"n":int(m.sum()),"dread_w_mean":float(W[m,6:].sum(1).mean()),"dread_w_max":float(W[m,6:].sum(1).max()),
               "head_w_mean":float(W[m,2].mean()),"src_dread_w_mean":float(w[m,6:].sum(1).mean())}
out["nonhair_weight_maxdiff"]=float(np.abs(W[~hair,:6]-w[~hair,:6]).max())
out["nonhair_changed_gt1e-4"]=int((np.abs(W[~hair,:6]-w[~hair,:6]).max(1)>1e-4).sum())
out["mouth_jaw_w_quant_err_max"]=float(np.abs(np.round(w[mouth,3]*100)/100-w[mouth,3]).max())
out["jaw_w_dropped_le0.005_n"]=int(((w[:,3]>0)&(w[:,3]<=0.005)).sum())
# --- jaw: prior driver vs dread bake, chin displacement
meta=json.loads(str(z["meta"])); out["prior_drivers"]=meta["drivers"]; out["prior_bones"]=meta["bones"]
br=z["bone_rest"].astype(np.float64)  # 12 bones
print("bone_rest translations:\n",np.round(br[:,:3,3],3))
# chin point: jaw-weighted verts lowest front
jw=w[:,3]>0.9; chin=pos[jw][np.argmin(pos[jw,2]+pos[jw,1])]
out["chin_point"]=chin.tolist()
# prior: jaw_open=0.6 -> euler X 0.157 rad about jaw bone local X + loc z -0.027 (bone local)
# approximate world: rotate about jaw rest origin, axis = bone_rest jaw X column
def rot(axis,ang):
    axis=axis/np.linalg.norm(axis); K=np.array([[0,-axis[2],axis[1]],[axis[2],0,-axis[0]],[-axis[1],axis[0],0]])
    return np.eye(3)+np.sin(ang)*K+(1-np.cos(ang))*(K@K)
jaw_o=br[3,:3,3]; jaw_x=br[3,:3,0]; jaw_z=br[3,:3,2]
for jo in (0.25,0.6,1.0):
    c2=jaw_o+rot(jaw_x,0.261799*jo)@(chin-jaw_o)+jaw_z*(-0.045*jo)
    out[f"prior_chin_disp_jawopen{jo}_mm"]=float(np.linalg.norm(c2-chin)*1000)
    out[f"prior_chin_dz_jawopen{jo}_mm"]=float((c2[2]-chin[2])*1000)
# dread bake: world X rotation -0.30*jaw_a about (-0.03,-0.13,0.35), no drop; jaw_a .45-.85
for ja in (0.45,0.65,0.85):
    c2=np.array([-0.03,-0.13,0.35])+rot(np.array([1.,0,0]),-0.30*ja)@(chin-np.array([-0.03,-0.13,0.35]))
    out[f"dread_chin_disp_jawa{ja}_mm"]=float(np.linalg.norm(c2-chin)*1000)
    out[f"dread_chin_dz_jawa{ja}_mm"]=float((c2[2]-chin[2])*1000)
# tint bake factors
out["tint_hair_factor"]=[2.4,0.55,1.7]; out["tint_skin_factor"]=[0.5,0.85,1.75]
cols=z["p0_cols"].astype(np.float64); vc=np.zeros((len(pos),3))
for c in range(3): vc[:,c]=np.bincount(lv,weights=cols[:,c],minlength=len(pos))
vc/=np.maximum(np.bincount(lv,minlength=len(pos)),1)[:,None]
out["vc_median_hair"]=np.median(vc[hair],axis=0).tolist(); out["vc_median_skin"]=np.median(vc[~hair],axis=0).tolist()
print(json.dumps(out,indent=1))
json.dump(out,open("/home/hatch/workspace/god-molecule-mars-restored-dec23/work/analysis.json","w"),indent=1)
