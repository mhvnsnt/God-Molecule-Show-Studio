"""Stage2: nonmanifold cleanup (mouth), Delaunay-aspect edge flips in mouth
ROI, tangential relaxation (capped, boundary fixed), anchored delta/weight
smoothing on welded graph. Loop UVs carried per corner."""
import numpy as np, json
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
s=np.load(f'{OUT}/stage1.npz'); rep=json.load(open(f'{OUT}/solve_report.json'))
pos=s['pos'].astype(float); tris=s['tris'].copy(); loop_uv=s['loop_uv'].astype(float)
wjaw=s['wjaw'].astype(float)
keys=[k[6:] for k in s.files if k.startswith('delta_')]
deltas={k:s[f'delta_{k}'].astype(float) for k in keys}
def edges_mult(t):
    ee=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); es=np.sort(ee,axis=1)
    eu,ec=np.unique(es,axis=0,return_counts=True); return eu,ec
def aspect1(p,a,b,c):
    la=np.linalg.norm(p[b]-p[c]);lb=np.linalg.norm(p[a]-p[c]);lc=np.linalg.norm(p[a]-p[b])
    ar=np.linalg.norm(np.cross(p[b]-p[a],p[c]-p[a]))/2
    return (la*la+lb*lb+lc*lc)/(4*np.sqrt(3)*ar+1e-18)
def aspect_all(p,t):
    a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]]
    la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    return (la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18),ar
def mouth_mask(p): return (np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
def corner_mask(p): return (np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
def stats(tag):
    eu,ec=edges_mult(tris); be=eu[ec==1]
    asp,ar=aspect_all(pos,tris); cent=pos[tris].mean(1)
    mm,cm=mouth_mask(cent),corner_mask(cent)
    e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
    nc,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
    r={'verts':int(len(pos)),'tris':int(len(tris)),'components':int(nc),
      'boundary_edges':int((ec==1).sum()),'nonmanifold_edges':int((ec>2).sum()),
      'boundary_mouth':int((mouth_mask(pos)[be[:,0]]&mouth_mask(pos)[be[:,1]]).sum()),
      'boundary_corner':int((corner_mask(pos)[be[:,0]]&corner_mask(pos)[be[:,1]]).sum()),
      'sliver_mouth':round(float((asp[mm]>4).mean()),4),'sliver_corner':round(float((asp[cm]>4).mean()),4),
      'aspect_p95_corner':round(float(np.percentile(asp[cm],95)),2)}
    rep[tag]=r; print(tag,json.dumps(r),flush=True); return r
stats('stage2_start')
# ---- nonmanifold edges in mouth ROI: remove smallest-area tri sharing edge ----
removed=0
for _ in range(20):
    eu,ec=edges_mult(tris); nm=eu[ec>2]
    mid=(pos[nm[:,0]]+pos[nm[:,1]])/2 if len(nm) else np.zeros((0,3))
    sel=[i for i in range(len(nm)) if mouth_mask(mid[i:i+1])[0]]
    if not sel: break
    e=nm[sel[0]]
    sharing=[ti for ti in range(len(tris)) if e[0] in tris[ti] and e[1] in tris[ti]]
    asp,ar=aspect_all(pos,tris)
    victim=min(sharing,key=lambda ti:ar[ti])
    print('nonmanifold mouth edge',e,'mid',mid[sel[0]].round(3),'sharing',len(sharing),
          'areas_mm2',[round(float(ar[ti]*1e6),2) for ti in sharing],'remove',victim)
    keep=np.ones(len(tris),bool); keep[victim]=False
    tris=tris[keep]; loop_uv=loop_uv[keep]; removed+=1
rep['nonmanifold_mouth_tris_removed']=removed
stats('after_nonmanifold')
# ---- edge flips in expanded mouth ROI ----
def in_roi(p): return (np.abs(p[:,0])<0.20)&(p[:,1]<-0.15)&(p[:,2]>-0.42)&(p[:,2]<-0.13)
total_flips=0
for pas in range(6):
    # edge -> tri list (ROI tris only for candidates, but count all)
    from collections import defaultdict
    emap=defaultdict(list)
    for ti,t in enumerate(tris):
        for a,b in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]:
            emap[(min(a,b),max(a,b))].append(ti)
    cent=pos[tris].mean(1); roi_tri=in_roi(cent)
    flips=0; used_tri=set()
    cand=[(e,ts) for e,ts in emap.items() if len(ts)==2 and roi_tri[ts[0]] and roi_tri[ts[1]]]
    # sort by worst aspect first
    asp,_=aspect_all(pos,tris)
    cand.sort(key=lambda et:-max(asp[et[1][0]],asp[et[1][1]]))
    for (a,b),ts in cand:
        t1,t2=ts
        if t1 in used_tri or t2 in used_tri: continue
        c=[v for v in tris[t1] if v not in (a,b)]
        dd=[v for v in tris[t2] if v not in (a,b)]
        if len(c)!=1 or len(dd)!=1: continue
        c,dd=c[0],dd[0]
        if c==dd: continue
        # new diagonal must not already be an edge
        if (min(c,dd),max(c,dd)) in emap: continue
        old=[aspect1(pos,*tris[t1]),aspect1(pos,*tris[t2])]
        if max(old)<2.0: continue
        # candidate new tris (winding fixed by normal check)
        n_old=np.cross(pos[tris[t1][1]]-pos[tris[t1][0]],pos[tris[t1][2]]-pos[tris[t1][0]])
        n_old=n_old+np.cross(pos[tris[t2][1]]-pos[tris[t2][0]],pos[tris[t2][2]]-pos[tris[t2][0]])
        new_tris=[]
        ok=True
        for tri in [(c,dd,a),(dd,c,b)]:
            nn=np.cross(pos[tri[1]]-pos[tri[0]],pos[tri[2]]-pos[tri[0]])
            if np.dot(nn,n_old)<0: tri=(tri[0],tri[2],tri[1]); nn=-nn
            if np.linalg.norm(nn)<1e-12 or np.dot(nn,n_old)/(np.linalg.norm(nn)*np.linalg.norm(n_old)+1e-18)<0.25:
                ok=False; break
            new_tris.append(tri)
        if not ok: continue
        new=[aspect1(pos,*new_tris[0]),aspect1(pos,*new_tris[1])]
        if max(new)<max(old)*0.92 and min(new)<min(old)*1.05:
            # UV per vert: from tri containing it (prefer t1 for a,c ; t2 for b,dd)
            uvmap={}
            for ti in (t2,t1):
                for ci,v in enumerate(tris[ti]): uvmap[v]=loop_uv[ti,ci]
            # b with dd side: use t2 uv for b in second tri
            uv_b_t2=[loop_uv[t2,ci] for ci,v in enumerate(tris[t2]) if v==b][0]
            for j,tri in enumerate(new_tris):
                tris[ts[j]]=tri
                for ci,v in enumerate(tri):
                    loop_uv[ts[j],ci]=uv_b_t2 if (j==1 and v==b) else uvmap[v]
            used_tri.add(t1); used_tri.add(t2); flips+=1
    total_flips+=flips; print(f'flip pass {pas}: {flips}',flush=True)
    if flips==0: break
rep['edge_flips_mouth_roi']=total_flips
stats('after_flips')
# ---- tangential relaxation, boundary fixed, cap 0.5mm ----
eu,ec=edges_mult(tris); boundary=np.unique(eu[ec==1])
is_b=np.zeros(len(pos),bool); is_b[boundary]=True
roi=in_roi(pos)&~is_b
e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
A=csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(pos),len(pos)))
deg=np.asarray(A.sum(1)).ravel()
# vertex normals
fn=np.cross(pos[tris[:,1]]-pos[tris[:,0]],pos[tris[:,2]]-pos[tris[:,0]])
vn=np.zeros_like(pos)
for i in range(3): np.add.at(vn,tris[:,i],fn)
vn/=np.maximum(np.linalg.norm(vn,axis=1,keepdims=True),1e-12)
pos0=pos.copy()
for it in range(8):
    avg=(A@pos)/np.maximum(deg,1)[:,None]
    move=(avg-pos)*0.35
    move=move-np.sum(move*vn,axis=1,keepdims=True)*vn  # tangential only
    pos=np.where(roi[:,None],pos+move,pos)
    tot=pos-pos0; tn=np.linalg.norm(tot,axis=1); cap=0.0005
    pos=pos0+tot*np.minimum(1,cap/np.maximum(tn,1e-12))[:,None]
rep['relax_move_mm']={'mean_roi':round(float(np.linalg.norm(pos-pos0,axis=1)[roi].mean()*1000),3),
  'max':round(float(np.linalg.norm(pos-pos0,axis=1).max()*1000),3)}
print('relax',rep['relax_move_mm'])
stats('after_relax')
# ---- anchored delta/weight smoothing on welded graph (mouth ROI) ----
def roi_weight(p):
    def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
    wx=1-ss(0.15,0.20,np.abs(p[:,0])); wy=1-ss(-0.22,-0.14,p[:,1])
    wz=ss(-0.42,-0.36,p[:,2])*(1-ss(-0.20,-0.14,p[:,2]))
    return wx*wy*wz
rw=roi_weight(pos); roi2=rw>0.01
def smooth(F,iters,lam=0.5):
    X=F.copy(); F0=F.copy(); aw=np.clip((1-rw)*0.88+0.02,0,0.9)
    for _ in range(iters):
        avg=(A@X)/np.maximum(deg,1e-9)[:,None]
        Xn=X+lam*(avg-X); Xn=Xn*(1-aw[:,None])+F0*aw[:,None]
        X=np.where(roi2[:,None],Xn,X)
    return X
SKIP=lambda k:k.startswith('blink') or k=='upper_lid_raise' or k.startswith('brow') or k in ('squint','cheek_raise','nose_wrinkle') or k.startswith('nostril')
for k in keys:
    if SKIP(k): continue
    ds=smooth(deltas[k],36 if not k.startswith('coll') else 24)
    dn=deltas[k]*(1-rw[:,None])+ds*rw[:,None]
    dm=(deltas[k][roi2]-dn[roi2]).mean(0); dn=dn+dm[None,:]*rw[:,None]
    deltas[k]=dn
w_old=wjaw.copy()
ws=smooth(wjaw[:,None],40)[:,0]
wjaw=np.clip(wjaw*(1-rw)+ws*rw,0,1)
upper=(pos[:,2]>-0.252)&(pos[:,1]<-0.20)&(np.abs(pos[:,0])<0.16)
wjaw[upper]=np.minimum(wjaw[upper],w_old[upper])
wjaw[w_old>0.95]=w_old[w_old>0.95]
def wgrad(w):
    dw=np.abs(w[e[:,0]]-w[e[:,1]]); m=roi2[e[:,0]]&roi2[e[:,1]]
    return {'p95':round(float(np.percentile(dw[m],95)),4),'max':round(float(dw[m].max()),4)}
rep['wgrad']={'before':wgrad(w_old),'after':wgrad(wjaw)}
print('wgrad',rep['wgrad'])
stats('final_topology')
np.savez_compressed(f'{OUT}/solve.npz',pos=pos,tris=tris,loop_uv=loop_uv,wjaw=wjaw,
    **{f'delta_{k}':deltas[k].astype(np.float32) for k in keys})
json.dump(rep,open(f'{OUT}/solve_report.json','w'),indent=1)
print('STAGE2 DONE')
