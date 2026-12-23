"""Orientation propagation (winding soup repair), true small-hole fill,
extra corner delta smoothing if measured better, PSD lip-teeth re-solve OO."""
import numpy as np, json, math
from collections import defaultdict, deque
from scipy.sparse import csr_matrix
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
s=np.load(f'{OUT}/solve.npz'); d=np.load(f'{OUT}/extract.npz')
rep=json.load(open(f'{OUT}/solve_report.json'))
pos=s['pos'].astype(float); tris=s['tris'].copy(); loop_uv=s['loop_uv'].astype(float)
wjaw=s['wjaw'].astype(float); keys=[k[6:] for k in s.files if k.startswith('delta_')]
deltas={k:s[f'delta_{k}'].astype(float) for k in keys}
PIV=np.array([0,0.03,-0.14]); TH=0.111; TR=np.array([0,-0.013,-0.003])
COEF={'jaw_open':1.0,'mouth_AA':0.85,'mouth_OH':0.55,'mouth_OO':0.18}
def jaw_s(pose): return float(np.clip(sum(COEF.get(k,0)*v for k,v in pose.items()),-0.2,1.25))
def bone(p,w,sv):
    th=TH*sv; R=np.array([[1,0,0],[0,np.cos(th),-np.sin(th)],[0,np.sin(th),np.cos(th)]])
    q=(p-PIV)@R.T+PIV+TR*sv; return p*(1-w[:,None])+q*w[:,None]
def coll_val(name,pose):
    rest=name[5:]
    if '_x_' in rest:
        a,b=rest.split('_x_'); b=b[:-2] if b.endswith('_b') else b
        return math.sqrt(max(pose.get(a,0)*pose.get(b,0),0))
    return pose.get(rest,0.0)
def skin(pose,dl=None):
    dl=deltas if dl is None else dl; p=pos.copy()
    for k,v in pose.items():
        if k in dl: p=p+v*dl[k]
    for k in dl:
        if k.startswith('coll_'):
            v=coll_val(k,pose)
            if v: p=p+v*dl[k]
    return bone(p,wjaw,jaw_s(pose))
POSES={'talk':{'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'nostril_flare':.7,'brow_lower':.5},
 'AA':{'mouth_AA':1},'jaw1':{'jaw_open':1},'OO':{'mouth_OO':1,'jaw_open':.25,'cheek_suck':.6}}
def corner_stretch(dl=None):
    e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
    corner=(np.abs(np.abs(pos[:,0])-0.11)<0.05)&(pos[:,1]<-0.24)&(pos[:,2]>-0.35)&(pos[:,2]<-0.19)
    ee=e[corner[e[:,0]]&corner[e[:,1]]]
    rest=skin({},dl); l0=np.linalg.norm(rest[ee[:,0]]-rest[ee[:,1]],axis=1)
    keep=l0>0.001; ee,l0=ee[keep],l0[keep]; out={}
    for pn,pose in POSES.items():
        p=skin(pose,dl); r=np.linalg.norm(p[ee[:,0]]-p[ee[:,1]],axis=1)/l0
        out[pn]=round(float(np.percentile(r,95)),3)
    return out
print('corner stretch p95 before extra smooth',corner_stretch(),flush=True)
# ---- 1. orientation BFS ----
emap=defaultdict(list)
for ti,t in enumerate(tris):
    for a,b in [(t[0],t[1]),(t[1],t[2]),(t[2],t[0])]:
        emap[(min(a,b),max(a,b))].append((ti,a,b))
adj=[[] for _ in range(len(tris))]
for e,lst in emap.items():
    if len(lst)==2:
        (t1,a1,b1),(t2,a2,b2)=lst
        same_dir=(a1==a2)
        adj[t1].append((t2,same_dir)); adj[t2].append((t1,same_dir))
flip=np.zeros(len(tris),bool); seen=np.zeros(len(tris),bool)
for start in range(len(tris)):
    if seen[start]: continue
    seen[start]=True; dq=deque([start])
    while dq:
        t=dq.popleft()
        for nb,same in adj[t]:
            want=flip[t]^same
            if not seen[nb]:
                seen[nb]=True; flip[nb]=want; dq.append(nb)
# global orientation per component: majority normal vs centroid direction for main comp
# (keep as-is if already outward: check signed volume of largest comp approx via all tris)
def signed_vol(t):
    a,b,c=pos[t[:,0]],pos[t[:,1]],pos[t[:,2]]
    return np.sum(np.einsum('ij,ij->i',a,np.cross(b,c)))/6
tris_f=tris.copy(); tris_f[flip]=tris_f[flip][:,[0,2,1]]
uv_f=loop_uv.copy(); uv_f[flip]=uv_f[flip][:,[0,2,1]]
print('flipped tris',int(flip.sum()),'signed vol before',round(float(signed_vol(tris)),4),
      'after',round(float(signed_vol(tris_f)),4),flush=True)
# if volume sign flipped vs before, invert all (preserve outward)
if np.sign(signed_vol(tris_f))!=np.sign(signed_vol(tris)):
    tris_f=tris_f[:,[0,2,1]]; uv_f=uv_f[:,[0,2,1]]; flip=~flip
    print('global invert to preserve outward')
tris,loop_uv=tris_f,uv_f
rep['orientation_flipped_tris']=int(flip.sum())
# ---- 2. true hole fill: boundary loops, edges count==1, no existing tri ----
ee=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]); es=np.sort(ee,axis=1)
eu,ec=np.unique(es,axis=0,return_counts=True)
ecount={tuple(e):c for e,c in zip(eu.tolist(),ec.tolist())}
existing=set(map(tuple,np.sort(tris,axis=1).tolist()))
eset=set(map(tuple,ee.tolist()))
bdir=[(a,b) for a,b in ee.tolist() if (b,a) not in eset]
nxt=defaultdict(list)
for a,b in bdir: nxt[a].append(b)
visited=set(); loops=[]
for a,b in bdir:
    if (a,b) in visited: continue
    loop=[a]; cur=a
    while True:
        cand=[x for x in nxt[cur] if (cur,x) not in visited]
        if not cand: break
        nb=cand[0]; visited.add((cur,nb)); loop.append(nb); cur=nb
        if cur==loop[0] or len(loop)>5000: break
    loops.append(loop)
print('boundary loops sizes',sorted([len(l) for l in loops],reverse=True)[:15])
def mouth_mask(p): return (np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
uv_vert=np.zeros((len(pos),2)); lv=tris.ravel(); uvf=loop_uv.reshape(-1,2)
order=np.argsort(lv); lvs=lv[order]; uvs=uvf[order]
bounds=np.searchsorted(lvs,np.arange(len(pos)+1))
for i in range(len(pos)):
    seg=uvs[bounds[i]:bounds[i+1]]
    if len(seg): uv_vert[i]=np.median(seg,axis=0)
new_tris=[]; filled=[]
for loop in loops:
    verts=loop[:-1] if len(loop)>1 and loop[0]==loop[-1] else loop
    if len(verts)<3 or len(verts)>24: continue
    p=pos[verts]
    if not mouth_mask(p).all(): continue
    per=np.linalg.norm(np.diff(np.vstack([p,p[:1]]),axis=0),axis=1).sum()
    if per>0.035 or (p.max(0)-p.min(0)).max()>0.025: continue
    # all loop edges true boundary?
    if any(ecount.get(tuple(sorted((verts[i],verts[(i+1)%len(verts)]))),0)!=1 for i in range(len(verts))): continue
    if len(verts)==3 and tuple(sorted(verts)) in existing: continue
    rev=list(reversed(verts)); pr=pos[rev]; c=pr.mean(0)
    u,sv,vt=np.linalg.svd(pr-c,full_matrices=False); xy=(pr-c)@vt[:2].T
    area2=np.sum(xy[:,0]*np.roll(xy[:,1],-1)-np.roll(xy[:,0],-1)*xy[:,1])
    idx=list(range(len(rev))); tris_idx=[]
    def cross2(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def in_tri(pt,a,b,cc):
        d1=cross2(a,b,pt); d2=cross2(b,cc,pt); d3=cross2(cc,a,pt)
        return (d1>1e-12 and d2>1e-12 and d3>1e-12) if area2>0 else (d1<-1e-12 and d2<-1e-12 and d3<-1e-12)
    guard=0
    while len(idx)>3 and guard<500:
        guard+=1; clipped=False
        for i in range(len(idx)):
            i0,i1,i2=idx[i-1],idx[i],idx[(i+1)%len(idx)]
            cr=cross2(xy[i0],xy[i1],xy[i2])
            if (area2>0 and cr<=1e-12) or (area2<0 and cr>=-1e-12): continue
            if any(in_tri(xy[j],xy[i0],xy[i1],xy[i2]) for j in idx if j not in (i0,i1,i2)): continue
            tris_idx.append((i0,i1,i2)); idx.pop(i); clipped=True; break
        if not clipped: break
    if len(idx)!=3: continue
    tris_idx.append(tuple(idx))
    cand=[[rev[t[0]],rev[t[1]],rev[t[2]]] for t in tris_idx]
    if any(tuple(sorted(t)) in existing for t in cand): continue
    new_tris+=cand
    filled.append({'n':len(verts),'perim_mm':round(float(per*1000),1),'centroid':p.mean(0).round(3).tolist()})
print('true holes filled',len(filled),'tris added',len(new_tris),filled)
if new_tris:
    nt=np.array(new_tris); tris=np.vstack([tris,nt]); loop_uv=np.vstack([loop_uv,uv_vert[nt]])
rep['holefill']={'loops_filled':len(filled),'tris_added':len(new_tris),'details':filled}
# ---- 3. extra corner delta smoothing (measured keep/revert) ----
e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
A=csr_matrix((np.ones(len(e)*2),(np.r_[e[:,0],e[:,1]],np.r_[e[:,1],e[:,0]])),shape=(len(pos),len(pos)))
deg=np.asarray(A.sum(1)).ravel()
def roi_weight(p):
    def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
    return (1-ss(0.15,0.20,np.abs(p[:,0])))*(1-ss(-0.22,-0.14,p[:,1]))*ss(-0.42,-0.36,p[:,2])*(1-ss(-0.20,-0.14,p[:,2]))
rw=roi_weight(pos); roi=rw>0.01
def smooth(F,iters,anchor_base=0.02):
    X=F.copy(); F0=F.copy(); aw=np.clip((1-rw)*0.88+anchor_base,0,0.9)
    for _ in range(iters):
        avg=(A@X)/np.maximum(deg,1e-9)[:,None]
        Xn=X+0.5*(avg-X); Xn=Xn*(1-aw[:,None])+F0*aw[:,None]
        X=np.where(roi[:,None],Xn,X)
    return X
base_stretch=corner_stretch()
for trial_iters in [24,60]:
    trial=dict(deltas)
    for k in keys:
        if k.startswith('blink') or k.startswith('brow') or k.startswith('nostril') or k in ('upper_lid_raise','squint','cheek_raise','nose_wrinkle'): continue
        ds=smooth(deltas[k],trial_iters)
        dn=deltas[k]*(1-rw[:,None])+ds*rw[:,None]
        dm=(deltas[k][roi]-dn[roi]).mean(0); trial[k]=dn+dm[None,:]*rw[:,None]
    st=corner_stretch(trial)
    print(f'extra smooth {trial_iters} iters stretch',st,'base',base_stretch,flush=True)
    if st['talk']+st['AA']<base_stretch['talk']+base_stretch['AA']:
        deltas=trial; base_stretch=st; rep['extra_delta_smooth_iters']=trial_iters
        print('kept')
# ---- 4. PSD lip-teeth OO ----
def donor(name,pose):
    b=d[f'{name}_basis'].astype(float); w=d[f'{name}_w_jaw'].astype(float); p=b.copy()
    for k,v in pose.items():
        key=f'{name}_delta_{k}'
        if key in d: p=p+v*d[key].astype(float)
    return bone(p,w,jaw_s(pose))
def front_y(pts,verts,tris_):
    out=np.full(len(pts),np.inf); lo=verts.min(0);hi=verts.max(0)
    sel=np.flatnonzero((pts[:,0]>=lo[0])&(pts[:,0]<=hi[0])&(pts[:,2]>=lo[2])&(pts[:,2]<=hi[2]))
    if len(sel)==0: return out
    A_,B_,C_=verts[tris_[:,0]],verts[tris_[:,1]],verts[tris_[:,2]]
    den=(B_[:,2]-C_[:,2])*(A_[:,0]-C_[:,0])+(C_[:,0]-B_[:,0])*(A_[:,2]-C_[:,2]); ok=np.abs(den)>1e-12
    A_,B_,C_,den=A_[ok],B_[ok],C_[ok],den[ok]; P=pts[sel]; res=np.full(len(P),np.inf)
    for i in range(0,len(P),200):
        Q=P[i:i+200]; px,pz=Q[:,0:1],Q[:,2:3]
        w0=((B_[:,2]-C_[:,2])*(px-C_[:,0])+(C_[:,0]-B_[:,0])*(pz-C_[:,2]))/den
        w1=((C_[:,2]-A_[:,2])*(px-C_[:,0])+(A_[:,0]-C_[:,0])*(pz-C_[:,2]))/den
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w0+w1<=1+1e-6)
        yy=np.where(inside,w0*A_[:,1]+w1*B_[:,1]+(1-w0-w1)*C_[:,1],np.inf); res[i:i+200]=yy.min(1)
    out[sel]=res; return out
ellipse=((pos[:,0]/0.13)**2+((pos[:,2]+0.27)/0.055)**2<1)&(pos[:,1]<-0.24)
eidx=np.flatnonzero(ellipse)
for it in range(4):
    pose=POSES['OO']; p=skin(pose)
    pen=np.full(len(eidx),-np.inf)
    for dn in ['GNM_Teeth','GNM_Gums','GNM_Tongue']:
        dv=donor(dn,pose); fy=front_y(p[eidx],dv,d[f'{dn}_tris'])
        pen=np.maximum(pen,(p[eidx][:,1]-fy)*1000)
    fin=np.isfinite(pen)
    print(f'PSD OO iter{it} pen>0.5 {(pen[fin]>0.5).sum()} max {pen[fin].max():.2f}mm',flush=True)
    if (pen[fin]>0.5).sum()==0: break
    push=np.zeros(len(pos))
    need=np.where(fin,np.maximum(pen+1.2,0),0)/1000.0
    push[eidx]=need
    # smooth push field over graph, keep max at source verts
    pf=push.copy()
    for _ in range(30):
        avg=(A@pf)/np.maximum(deg,1e-9)
        pf=np.maximum(push,pf+0.5*(avg-pf)*roi)
    deltas['mouth_OO']=deltas['mouth_OO'].copy()
    deltas['mouth_OO'][:,1]-=pf  # forward = -y
    rep.setdefault('psd_oo',[]).append({'iter':it,'pen_gt_0p5':int((pen[fin]>0.5).sum()),
        'max_mm':round(float(pen[fin].max()),2),'push_max_mm':round(float(pf.max()*1000),2)})
print('corner stretch final',corner_stretch())
# final topology stats
ee=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]); es=np.sort(ee,axis=1)
eu,ec=np.unique(es,axis=0,return_counts=True); be=eu[ec==1]
def corner_mask(p): return (np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
a,b,c=pos[tris[:,0]],pos[tris[:,1]],pos[tris[:,2]]
la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18); cent=pos[tris].mean(1)
mm,cm=mouth_mask(cent),corner_mask(cent)
from scipy.sparse.csgraph import connected_components
e2=np.unique(es,axis=0)
nc,lab=connected_components(csr_matrix((np.ones(len(e2)),(e2[:,0],e2[:,1])),shape=(len(pos),len(pos))),directed=False)
rep['final_topology']={'verts':int(len(pos)),'tris':int(len(tris)),'components':int(nc),
  'comp_sizes':sorted(np.bincount(lab).tolist(),reverse=True)[:4],
  'boundary_edges':int((ec==1).sum()),'nonmanifold_edges':int((ec>2).sum()),
  'nonmanifold_mouth':int(((ec>2)&mouth_mask(pos)[eu[:,0]]&mouth_mask(pos)[eu[:,1]]).sum()),
  'boundary_mouth':int((mouth_mask(pos)[be[:,0]]&mouth_mask(pos)[be[:,1]]).sum()),
  'boundary_corner':int((corner_mask(pos)[be[:,0]]&corner_mask(pos)[be[:,1]]).sum()),
  'sliver_mouth':round(float((asp[mm]>4).mean()),4),'sliver_corner':round(float((asp[cm]>4).mean()),4),
  'aspect_p95_corner':round(float(np.percentile(asp[cm],95)),2)}
print('final',json.dumps(rep['final_topology']))
np.savez_compressed(f'{OUT}/solve.npz',pos=pos,tris=tris,loop_uv=loop_uv,wjaw=wjaw,
    **{f'delta_{k}':deltas[k].astype(np.float32) for k in keys})
json.dump(rep,open(f'{OUT}/solve_report.json','w'),indent=1)
print('SOLVE5 DONE')
