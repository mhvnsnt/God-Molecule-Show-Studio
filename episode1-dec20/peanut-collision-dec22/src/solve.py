import numpy as np, json, itertools
rng=np.random.default_rng(7)
OUT='/home/hatch/workspace/god-molecule-peanut-collision-dec22'
d=np.load(f'{OUT}/rig_extract.npz')
skin=d['Peanut_basis'].astype(float); stris=d['Peanut_tris']; N=len(skin)
def key(o,n):
    k=f'{o}_key_{n}'; return d[k].astype(float) if k in d else np.zeros_like(d[o+'_basis'],dtype=float)
DONORS=['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']
donor={o:(d[o+'_basis'].astype(float),d[o+'_tris']) for o in DONORS}
# ---- graph adjacency + duplicate groups (skin) ----
edges=set()
for a,b,c in stris:
    edges.add((a,b));edges.add((b,c));edges.add((c,a))
adj=[[] for _ in range(N)]
for a,b in edges: adj[a].append(b);adj[b].append(a)
adj=[np.array(x) for x in adj]
# duplicate-position groups via rounding
from collections import defaultdict
groups=defaultdict(list)
for i,p in enumerate(np.round(skin,5)): groups[tuple(p)].append(i)
dup_groups=[np.array(v) for v in groups.values() if len(v)>1]
print('dup groups',len(dup_groups))
_gid=np.arange(N)
for _gi,g in enumerate(dup_groups): _gid[g]=g[0]
_uniq,_inv=np.unique(_gid,return_inverse=True)
from scipy import sparse as _sp
_G=_sp.csr_matrix((np.ones(N),(_inv,np.arange(N))),shape=(len(_uniq),N))
_G=_G.multiply(1.0/np.asarray(_G.sum(1)).ravel()[:,None]).tocsr()
def dup_avg(field):
    return (_G@field)[_inv]
from scipy import sparse
_ei=np.array([i for i in range(N) for _ in adj[i]]); _ej=np.concatenate(adj)
A=sparse.csr_matrix((np.ones(len(_ei)),(_ei,_ej)),shape=(N,N))
A=A.multiply(1.0/np.maximum(np.asarray(A.sum(1)).ravel(),1)[:,None]).tocsr()
def smooth(field,iters,mask=None):
    f=field.copy()
    for _ in range(iters):
        nf=0.5*f+0.5*(A@f)
        if mask is not None: nf[~mask]=f[~mask]
        f=dup_avg(nf)
    return f
# ---- jaw weights: anatomical measured function ----
def smoothstep(t): t=np.clip(t,0,1); return t*t*(3-2*t)
x,y,z=skin[:,0],skin[:,1],skin[:,2]
z_top=-0.275-0.07*np.clip((np.abs(x)-0.13)/0.07,0,1)
mask=np.clip((0.18-y)/0.36,0,1)
w_jaw=smoothstep((z_top-z)/0.04)*mask
w_jaw=smooth(w_jaw.reshape(-1,1),12)[:,0]
w_jaw=np.clip(w_jaw,0,1)
chin=(np.abs(x)<0.05)&(y<-0.25)&(z<-0.40); lowerlip=(np.abs(x)<0.06)&(z<-0.267)&(z>-0.31)&(y<-0.33)
jawline=(np.abs(np.abs(x)-0.17)<0.04)&(z>-0.42)&(z<-0.30)&(y<-0.05)
print('jaw w chin',w_jaw[chin].mean(),'lowerlip',w_jaw[lowerlip].mean(),'jawline',w_jaw[jawline].mean(),
      'upperlip',w_jaw[(np.abs(x)<0.06)&(z>-0.267)&(z<-0.235)&(y<-0.33)].mean())
# donor jaw weights by connected component centroid
def comp_weights(verts,tris):
    parent=list(range(len(verts)))
    def find(a):
        while parent[a]!=a: parent[a]=parent[parent[a]];a=parent[a]
        return a
    for a,b,c in tris:
        for u,v in [(a,b),(b,c)]:
            ru,rv=find(u),find(v)
            if ru!=rv: parent[ru]=rv
    comp=defaultdict(list)
    for i in range(len(verts)): comp[find(i)].append(i)
    w=np.zeros(len(verts))
    for idx in comp.values():
        idx=np.array(idx)
        if verts[idx,2].mean()<-0.262: w[idx]=1.0
    return w,len(comp)
donor_w={}
for o in DONORS:
    v,t=donor[o]
    if o=='GNM_Tongue': donor_w[o]=np.ones(len(v))
    elif o=='GNM_MouthSock': donor_w[o]=smoothstep((-0.267-v[:,2])/0.03)
    else:
        donor_w[o],nc=comp_weights(v,t); print(o,'components',nc,'jaw verts',(donor_w[o]>0.5).sum())
# ---- jaw bone: pivot, calibrated angle, condyle translation ----
PIVOT=np.array([0,0.03,-0.14]); THETA=0.111; TRANS=np.array([0,-0.013,-0.003])
def bone_delta(pts,w,s=1.0):
    th=THETA*s; c,sn=np.cos(th),np.sin(th)
    rel=pts-PIVOT
    rot=np.empty_like(rel); rot[:,0]=rel[:,0]
    rot[:,1]=rel[:,1]*c-rel[:,2]*sn; rot[:,2]=rel[:,1]*sn+rel[:,2]*c
    return w[:,None]*((rot+PIVOT+TRANS*s)-pts)
bd_skin=bone_delta(skin,w_jaw,1.0)
print('bone chin delta',bd_skin[chin].mean(0),'jawline',bd_skin[jawline].mean(0),'lowerlip',bd_skin[lowerlip].mean(0))
# residualize jaw-carrying morphs (projection decomposition)
JAW_KEYS=['jaw_open','mouth_AA','mouth_OH','mouth_OO']
resid_skin={}; alphas={}
for k in JAW_KEYS:
    m=key('Peanut',k); denom=(bd_skin**2).sum(1)
    alpha=np.where(denom>1e-8,(m*bd_skin).sum(1)/np.maximum(denom,1e-12),0)
    alpha=np.clip(alpha,0,1); alpha[w_jaw<0.02]=0
    alphas[k]={'lowerlip':float(alpha[lowerlip].mean()),'chin':float(alpha[chin].mean())}
    resid_skin[k]=dup_avg(m-alpha[:,None]*bd_skin)
print('skin residual alphas',alphas)
resid_donor={}
for o in DONORS:
    v,t=donor[o]; bd=bone_delta(v,donor_w[o],1.0); resid_donor[o]={}
    for k in JAW_KEYS:
        m=key(o,k); denom=(bd**2).sum(1)
        alpha=np.where(denom>1e-8,(m*bd).sum(1)/np.maximum(denom,1e-12),0)
        alpha=np.clip(alpha,0,1); alpha[donor_w[o]<0.02]=0
        resid_donor[o][k]=m-alpha[:,None]*bd
_lipzone=smoothstep((0.16-np.abs(x))/0.05)*smoothstep((z+0.38)/0.06)*smoothstep((-y-0.15)/0.1)
resid_skin['jawline']=dup_avg(key('Peanut','jawline')*(1-_lipzone)[:,None])
print('jawline key tapered in lip zone, lipzone verts',int((_lipzone>0.5).sum()))
# donor seat: teeth/gums back 2mm; sock back 8mm + x shrink 0.92 (rim poked cheeks)
seat={'GNM_Teeth':np.array([0,0.002,0]),'GNM_Gums':np.array([0,0.002,0]),
      'GNM_Tongue':np.zeros(3),'GNM_MouthSock':np.array([0,0.008,0])}
sock_scale=np.array([0.92,1,1])
def donor_basis(o):
    v=donor[o][0].copy()
    if o=='GNM_MouthSock': v=v*sock_scale
    return v+seat[o]
# ---- posed positions ----
COEF={'jaw_open':1.0,'mouth_AA':0.85,'mouth_OH':0.55,'mouth_OO':0.18}
def jaw_s(pose): return float(np.clip(sum(COEF.get(k,0)*v for k,v in pose.items()),-0.2,1.25))
def posed_skin(pose,correctives=None,basis_delta=None):
    p=skin.copy()
    if basis_delta is not None: p=p+basis_delta
    for k,v in pose.items():
        p=p+v*(resid_skin[k] if k in resid_skin else key('Peanut',k))
    p=p+bone_delta(p,w_jaw,jaw_s(pose)) if False else p
    # bone applied to basis+ morph sum approx: use basis positions for delta field scaled
    p=p+bone_delta(skin,w_jaw,jaw_s(pose))
    if correctives:
        for name,field,drv in correctives:
            val=drv(pose)
            if val: p=p+val*field
    return p
def posed_donor(o,pose):
    v=donor_basis(o); p=v.copy()
    for k,val in pose.items():
        if k in JAW_KEYS: p=p+val*resid_donor[o][k]
        elif k=='tongue_out' and o=='GNM_Tongue': p=p+val*key(o,k)
    p=p+bone_delta(v,donor_w[o],jaw_s(pose))
    return p
# ---- collider front surface (vectorized ray along y) ----
def front_y(pts,verts,tris):
    out=np.full(len(pts),np.inf)
    lo=verts.min(0);hi=verts.max(0)
    sel=np.flatnonzero((pts[:,0]>=lo[0])&(pts[:,0]<=hi[0])&(pts[:,2]>=lo[2])&(pts[:,2]<=hi[2]))
    if len(sel)==0: return out
    A=verts[tris[:,0]];B=verts[tris[:,1]];C=verts[tris[:,2]]
    den=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2])
    ok=np.abs(den)>1e-12
    A,B,C,den=A[ok],B[ok],C[ok],den[ok]
    P=pts[sel]
    res=np.full(len(P),np.inf)
    for s0 in range(0,len(P),300):
        Q=P[s0:s0+300]; px=Q[:,0:1];pz=Q[:,2:3]
        w0=((B[:,2]-C[:,2])*(px-C[:,0])+(C[:,0]-B[:,0])*(pz-C[:,2]))/den
        w1=((C[:,2]-A[:,2])*(px-C[:,0])+(A[:,0]-C[:,0])*(pz-C[:,2]))/den
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w0+w1<=1+1e-6)
        yy=np.where(inside,w0*A[:,1]+w1*B[:,1]+(1-w0-w1)*C[:,1],np.inf)
        res[s0:s0+300]=yy.min(1)
    out[sel]=res
    return out
lip=(np.abs(skin[:,0])<0.15)&(skin[:,2]>-0.36)&(skin[:,2]<-0.17)&(skin[:,1]<-0.22)
lip_idx=np.flatnonzero(lip)
CLEAR=0.0012
def penetration(pose,correctives=None,basis_delta=None):
    sp=posed_skin(pose,correctives,basis_delta)
    fy=np.full(len(lip_idx),np.inf)
    for o in DONORS:
        fy=np.minimum(fy,front_y(sp[lip_idx],posed_donor(o,pose),donor[o][1]))
    pen=sp[lip_idx,1]-fy
    return pen,np.isfinite(fy),sp
def solve_push(pose,correctives=None,basis_delta=None):
    pen,cov,sp=penetration(pose,correctives,basis_delta)
    push=np.zeros((N,3))
    need=np.maximum(pen+CLEAR,0); need[~cov]=0; need=np.minimum(need,0.03)
    upper=sp[lip_idx,2]>-0.267
    push[lip_idx,1]=-need*0.85
    push[lip_idx,2]=np.where(upper,need*0.45,-need*0.35)
    # smooth push field over lip ROI graph, keep sign (forward only), dup avg
    roi=np.zeros(N,bool); roi[lip_idx]=True
    # expand roi by 2 rings for falloff
    for _ in range(2):
        roi = roi | ((A@roi.astype(float))>0)
    f=push.copy()
    for _ in range(30):
        nf=0.55*f+0.45*(A@f); nf[~roi]=0
        f=dup_avg(nf); f[:,1]=np.minimum(f[:,1],0); f[~roi]=0
    # after smoothing some verts under-pushed: add back residual need unsmoothed fraction
    for _round in range(3):
        pen2,cov2,sp2=penetration(pose,(correctives or [])+[('tmp',f,lambda p:1.0)],basis_delta)
        need2=np.maximum(pen2+CLEAR,0); need2[~cov2]=0; need2=np.minimum(need2,0.03)
        if need2.max()<0.0002: break
        upper=sp2[lip_idx,2]>-0.267
        f[lip_idx,1]-=need2*0.9
        f[lip_idx,2]+=np.where(upper,need2*0.35,-need2*0.25)
        f=dup_avg(f)
    return f
# basis corrective at rest
basis_delta=solve_push({})
print('basis push max mm',-basis_delta[:,1].min()*1000,'verts pushed',(basis_delta[:,1]<-0.0005).sum())
pen,cov,_=penetration({},None,basis_delta)
print('rest after basis: pen>0',(pen[cov]>0).sum(),'max mm',pen[cov].max()*1000)
# basis pose correctives
BASIS_PROPS=['jaw_open','mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV','smile',
 'upper_lip_raise','lower_lip_depress','lip_tighten','dimpler','cheek_puff','cheek_suck','frown']
correctives=[]
for prop in BASIS_PROPS:
    f=solve_push({prop:1.0},None,basis_delta)
    correctives.append((f'coll_{prop}',f,(lambda pr: (lambda pose: pose.get(pr,0.0)))(prop)))
    print('corrective',prop,'max push mm',round(float(-f[:,1].min())*1000,2),'verts',(f[:,1]<-0.0005).sum())
COMBOS=[('jaw_open','mouth_AA'),('jaw_open','mouth_OH'),('mouth_AA','upper_lip_raise'),
 ('mouth_EE','smile'),('mouth_MM','cheek_puff'),('jaw_open','smile'),('mouth_OO','cheek_suck'),
 ('mouth_FV','lower_lip_depress'),('jaw_open','mouth_OO')]
for a,b in COMBOS:
    f=solve_push({a:1.0,b:1.0},correctives,basis_delta)
    correctives.append((f'coll_{a}_x_{b}',f,(lambda a,b: (lambda pose: pose.get(a,0.0)*pose.get(b,0.0)))(a,b)))
    print('combo corrective',a,b,'max push mm',round(float(-f[:,1].min())*1000,2),'verts',(f[:,1]<-0.0005).sum())
# ---- gate: pose grid + random talk ----
def gate(correctives,basis_delta,label):
    poses=[{},{'jaw_open':1},{'mouth_AA':1},{'jaw_open':0.6,'mouth_AA':0.9},{'mouth_OH':1,'jaw_open':0.7},
     {'mouth_OO':1,'jaw_open':0.25},{'mouth_EE':0.9},{'mouth_MM':1},{'mouth_FV':1},{'smile':0.8},
     {'upper_lip_raise':1},{'mouth_AA':1,'upper_lip_raise':1},{'jaw_open':1,'mouth_AA':1},
     {'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
     {'mouth_EE':0.9,'smile':0.8,'cheek_raise':0.6},{'mouth_MM':1,'cheek_puff':0.7}]
    for _ in range(60):
        vis=rng.choice(['mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV',None])
        p={'jaw_open':float(rng.uniform(0,0.9))}
        if vis: p[vis]=float(rng.uniform(0.4,1.0))
        for extra in ['smile','upper_lip_raise','lower_lip_depress','dimpler','cheek_puff','jawline']:
            if rng.random()<0.3: p[extra]=float(rng.uniform(0,0.8))
        poses.append(p)
    worst=0; worst_pose=None; total_pen=0
    for p in poses:
        pen,cov,_=penetration(p,correctives,basis_delta)
        m=pen[cov].max()*1000; total_pen+=(pen[cov]>0.0005).sum()
        if m>worst: worst=m;worst_pose=p
    print(label,'poses',len(poses),'worst pen mm',round(float(worst),3),'verts>0.5mm total',int(total_pen),'worst pose',worst_pose)
    return worst
gate(None,None,'BEFORE (old morphs approx via new jaw, no correctives)')
gate(correctives,basis_delta,'AFTER correctives')
# chin/jawline/lowerlip/teeth travel at jaw_open=1 and talk pose
for label,pose in [('jaw1',{'jaw_open':1}),('talk',{'jaw_open':0.6,'mouth_AA':0.9}),('AA',{'mouth_AA':1})]:
    sp=posed_skin(pose,correctives,basis_delta); rest=posed_skin({},correctives,basis_delta)
    tp=posed_donor('GNM_Teeth',pose); tr=posed_donor('GNM_Teeth',{})
    lt=donor_w['GNM_Teeth']>0.5; ut=~lt
    print(label,'chin d mm',((sp[chin]-rest[chin]).mean(0)*1000).round(1),
          'jawline d',((sp[jawline]-rest[jawline]).mean(0)*1000).round(1),
          'lowerlip d',((sp[lowerlip]-rest[lowerlip]).mean(0)*1000).round(1),
          'lowerTeeth d',((tp[lt]-tr[lt]).mean(0)*1000).round(1),
          'upperTeeth d',((tp[ut]-tr[ut]).mean(0)*1000).round(1))
np.savez_compressed(f'{OUT}/collision_solve.npz',
  basis_delta=basis_delta.astype(np.float32),w_jaw=w_jaw.astype(np.float32),
  theta=THETA,pivot=PIVOT,trans=TRANS,
  **{f'resid_skin_{k}':v.astype(np.float32) for k,v in resid_skin.items()},
  **{f'corr_{name}':f.astype(np.float32) for name,f,_ in correctives},
  **{f'donor_w_{o}':donor_w[o].astype(np.float32) for o in DONORS},
  **{f'donor_seat_{o}':seat[o] for o in DONORS},
  **{f'resid_donor_{o}_{k}':resid_donor[o][k].astype(np.float32) for o in DONORS for k in JAW_KEYS})
json.dump({'correctives':[n for n,_,_ in correctives],'theta':THETA,'pivot':PIVOT.tolist(),'trans':TRANS.tolist(),
 'coef':COEF,'alphas':alphas},open(f'{OUT}/collision_spec.json','w'),indent=1)
print('SAVED solve')
