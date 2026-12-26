import numpy as np, json, math
from collections import defaultdict
OUT='/home/hatch/workspace/god-molecule-peanut-mouth-dec23'
d=np.load(f'{OUT}/extract.npz'); s=np.load(f'{OUT}/solve_stage1.npz')
skin=d['Peanut_basis'].astype(float); tris=d['Peanut_tris']; N=len(skin); wjaw=d['Peanut_wjaw'].astype(float)
basis=s['basis_new'].astype(float)
spec=json.load(open('/home/hatch/workspace/god-molecule-peanut-collision-dec22/collision_spec.json'))
# graph
edges=set()
for a,b,c in tris: edges.add((a,b));edges.add((b,c));edges.add((c,a))
adj=[[] for _ in range(N)]
for a,b in edges: adj[a].append(b);adj[b].append(a)
adj=[np.array(v) for v in adj]
groups=defaultdict(list)
for i,p in enumerate(np.round(skin,5)): groups[tuple(p)].append(i)
_gid=np.arange(N)
for g in groups.values():
    if len(g)>1: _gid[g]=g[0]
_uniq,_inv=np.unique(_gid,return_inverse=True)
from scipy import sparse
_G=sparse.csr_matrix((np.ones(N),(_inv,np.arange(N))),shape=(len(_uniq),N))
_G=_G.multiply(1.0/np.asarray(_G.sum(1)).ravel()[:,None]).tocsr()
def dup_avg(f): return (_G@f)[_inv]
_ei=np.array([i for i in range(N) for _ in adj[i]]); _ej=np.concatenate(adj)
A=sparse.csr_matrix((np.ones(len(_ei)),(_ei,_ej)),shape=(N,N))
A=A.multiply(1.0/np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]).tocsr()
# mutable deltas
deltas={}
import json as _j
meta=_j.load(open(f'{OUT}/extract_meta.json'))
for k in meta['Peanut']['keys']:
    kk=f'newdelta_{k}'
    deltas[k]=(s[kk] if kk in s else d[f'Peanut_key_{k}']).astype(float).copy()
PIVOT=np.array([0,0.03,-0.14]); THETA=0.111; TRANS=np.array([0,-0.013,-0.003])
COEF={'jaw_open':1.0,'mouth_AA':0.85,'mouth_OH':0.55,'mouth_OO':0.18}
def jaw_s(pose): return float(np.clip(sum(COEF.get(k,0)*v for k,v in pose.items()),-0.2,1.25))
def bone_delta(pts,w,sv):
    th=THETA*sv; c,sn=np.cos(th),np.sin(th); rel=pts-PIVOT
    rot=np.empty_like(rel); rot[:,0]=rel[:,0]
    rot[:,1]=rel[:,1]*c-rel[:,2]*sn; rot[:,2]=rel[:,1]*sn+rel[:,2]*c
    return w[:,None]*((rot+PIVOT+TRANS*sv)-pts)
def coll_val(name,pose):
    rest=name[5:]
    if '_x_' in rest:
        a_,b_=rest.split('_x_'); b_=b_[:-2] if b_.endswith('_b') else b_
        return math.sqrt(max(pose.get(a_,0)*pose.get(b_,0),0))
    return pose.get(rest,0.0)
def posed_skin(pose,extra=None):
    p=basis.copy()
    for k,v in pose.items():
        if k in deltas: p=p+v*deltas[k]
    p=p+bone_delta(basis,wjaw,jaw_s(pose))
    for name in spec['correctives']:
        val=coll_val(name,pose)
        if val: p=p+val*deltas[name]
    if extra is not None: p=p+extra
    return p
DONORS=['GNM_Teeth','GNM_Gums','GNM_Tongue']  # sock is cavity wall behind lips, not a lip collider
def posed_donor(o,pose):
    b=s[f'donor_{o}_basis'].astype(float); p=b.copy()
    for k,v in pose.items():
        kk=f'donor_{o}_key_{k}'
        if kk in s: p=p+v*s[kk].astype(float)
    return p+bone_delta(b,(s['sock_wjaw'] if o=='GNM_MouthSock' else d[o+'_wjaw']).astype(float),jaw_s(pose))
def front_y(pts,verts,tris_):
    out=np.full(len(pts),np.inf); lo=verts.min(0);hi=verts.max(0)
    sel=np.flatnonzero((pts[:,0]>=lo[0])&(pts[:,0]<=hi[0])&(pts[:,2]>=lo[2])&(pts[:,2]<=hi[2]))
    if len(sel)==0: return out
    Av=verts[tris_[:,0]];Bv=verts[tris_[:,1]];Cv=verts[tris_[:,2]]
    den=(Bv[:,2]-Cv[:,2])*(Av[:,0]-Cv[:,0])+(Cv[:,0]-Bv[:,0])*(Av[:,2]-Cv[:,2])
    ok=np.abs(den)>1e-12; Av,Bv,Cv,den=Av[ok],Bv[ok],Cv[ok],den[ok]
    P=pts[sel]; res=np.full(len(P),np.inf)
    for s0 in range(0,len(P),200):
        Q=P[s0:s0+200]; px=Q[:,0:1];pz=Q[:,2:3]
        w0=((Bv[:,2]-Cv[:,2])*(px-Cv[:,0])+(Cv[:,0]-Bv[:,0])*(pz-Cv[:,2]))/den
        w1=((Cv[:,2]-Av[:,2])*(px-Cv[:,0])+(Av[:,0]-Cv[:,0])*(pz-Cv[:,2]))/den
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w0+w1<=1+1e-6)
        yy=np.where(inside,w0*Av[:,1]+w1*Bv[:,1]+(1-w0-w1)*Cv[:,1],np.inf)
        res[s0:s0+200]=yy.min(1)
    out[sel]=res; return out
lip=(np.abs(skin[:,0])<0.15)&(skin[:,2]>-0.36)&(skin[:,2]<-0.17)&(skin[:,1]<-0.22)
lip_idx=np.flatnonzero(lip); CLEAR=0.0012
def penetration(pose,extra=None):
    sp=posed_skin(pose,extra)
    fy=np.full(len(lip_idx),np.inf)
    for o in DONORS: fy=np.minimum(fy,front_y(sp[lip_idx],posed_donor(o,pose),s['sock_tris'] if o=='GNM_MouthSock' else d[o+'_tris']))
    return sp[lip_idx,1]-fy,np.isfinite(fy),sp
def solve_push(pose):
    pen,cov,sp=penetration(pose)
    push=np.zeros((N,3)); need=np.maximum(pen+CLEAR,0); need[~cov]=0; need=np.minimum(need,0.035)
    if need.max()<0.0003: return push
    upper=sp[lip_idx,2]>-0.267
    push[lip_idx,1]=-need*0.85; push[lip_idx,2]=np.where(upper,need*0.45,-need*0.35)
    roi=np.zeros(N,bool); roi[lip_idx]=True
    for _ in range(2): roi=roi|((A@roi.astype(float))>0)
    f=push.copy()
    for _ in range(30):
        nf=0.55*f+0.45*(A@f); nf[~roi]=0; f=dup_avg(nf); f[:,1]=np.minimum(f[:,1],0); f[~roi]=0
    for _r in range(4):
        pen2,cov2,sp2=penetration(pose,extra=f)
        need2=np.maximum(pen2+CLEAR,0); need2[~cov2]=0; need2=np.minimum(need2,0.035)
        if need2.max()<0.0002: break
        upper=sp2[lip_idx,2]>-0.267
        f[lip_idx,1]-=need2*0.9; f[lip_idx,2]+=np.where(upper,need2*0.35,-need2*0.25)
        f=dup_avg(f)
    return f
# 1 basis
f=solve_push({}); basis=basis+f; basis_push=f
print('basis push max mm',round(float(-f[:,1].min())*1000,2),flush=True)
# 2 single props
for prop in ['jaw_open','mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV','smile',
 'upper_lip_raise','lower_lip_depress','lip_tighten','dimpler','cheek_puff','cheek_suck','frown']:
    f=solve_push({prop:1.0}); deltas[f'coll_{prop}']=deltas[f'coll_{prop}']+f
    print('coll adj',prop,'max push mm',round(float(-f[:,1].min())*1000,2),flush=True)
# 3 combos
for name in spec['correctives']:
    rest=name[5:]
    if '_x_' not in rest: continue
    a_,b_=rest.split('_x_'); b_=b_[:-2] if b_.endswith('_b') else b_
    f=solve_push({a_:1.0,b_:1.0}); deltas[name]=deltas[name]+f
    if -f[:,1].min()>0.0005: print('combo adj',name,'max push mm',round(float(-f[:,1].min())*1000,2),flush=True)
# OO named-pose residual into OO x cheek_suck combo
f=solve_push({'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25})
deltas['coll_mouth_OO_x_cheek_suck']=deltas['coll_mouth_OO_x_cheek_suck']+f/0.775
print('OO pose residual push mm',round(float(-f[:,1].min())*1000,2),flush=True)
# gate named + random
POSES={'rest':{},'jaw1':{'jaw_open':1},'AA':{'mouth_AA':1},
 'talk':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
 'OH':{'mouth_OH':1,'jaw_open':0.7,'chin_raise':0.5,'lower_lip_depress':0.6},
 'OO':{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},'OO_pure':{'mouth_OO':1},
 'EE':{'mouth_EE':0.9,'smile':0.8,'dimpler':0.7,'cheek_raise':0.6},
 'MM':{'mouth_MM':1,'cheek_puff':0.7},'FV':{'mouth_FV':1,'jaw_open':0.1},
 'upperlip':{'mouth_AA':0.7,'upper_lip_raise':1,'jaw_open':0.4},
 'smile':{'smile':0.8},'jawAA':{'jaw_open':1,'mouth_AA':1},'blink':{'blink':1}}
gate={}
for name,pose in POSES.items():
    pen,cov,_=penetration(pose)
    gate[name]={'pen_gt_0p5mm':int((pen[cov]>0.0005).sum()),'max_mm':round(float(pen[cov].max())*1000,2)}
    print('GATE',name,gate[name],flush=True)
rng=np.random.default_rng(7); worst=0; tot=0; wp=None
for _ in range(60):
    vis=rng.choice(['mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV',None])
    p={'jaw_open':float(rng.uniform(0,0.9))}
    if vis: p[vis]=float(rng.uniform(0.4,1.0))
    for extra in ['smile','upper_lip_raise','lower_lip_depress','dimpler','cheek_puff','jawline']:
        if rng.random()<0.3: p[extra]=float(rng.uniform(0,0.8))
    pen,cov,_=penetration(p); m=pen[cov].max()*1000; tot+=(pen[cov]>0.0005).sum()
    if m>worst: worst=m; wp=p
print('RANDOM60 worst mm',round(float(worst),2),'verts>0.5 total',int(tot),'worst pose',wp)
gate['random60']={'worst_mm':round(float(worst),2),'verts_gt_0p5_total':int(tot)}
np.savez_compressed(f'{OUT}/solve_final.npz',basis_new=basis.astype(np.float32),basis_push=basis_push.astype(np.float32),
  **{f'delta_{k}':v.astype(np.float32) for k,v in deltas.items()})
json.dump(gate,open(f'{OUT}/collision_gate.json','w'),indent=1)
print('SAVED final')
