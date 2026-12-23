"""Peanut mouth clamp solve: welded-graph delta/weight smoothing, rigid lower
teeth/gums, sock reweight, tongue delta smoothing. Measured, anchored."""
import numpy as np, json
from scipy.sparse import csr_matrix, diags
from scipy.sparse.csgraph import connected_components
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
d=np.load(f'{OUT}/extract.npz'); meta=json.load(open(f'{OUT}/extract_meta.json'))
PIV=np.array([0,0.03,-0.14]); TH=0.111; TR=np.array([0,-0.013,-0.003])
COEF={'jaw_open':1.0,'mouth_AA':0.85,'mouth_OH':0.55,'mouth_OO':0.18}
def bone_R(s):
    th=TH*s; return np.array([[1,0,0],[0,np.cos(th),-np.sin(th)],[0,np.sin(th),np.cos(th)]])
def bone(p,w,s):
    R=bone_R(s); q=(p-PIV)@R.T+PIV+TR*s; return p*(1-w[:,None])+q*w[:,None]
def edges_of(tris):
    e=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
    return np.unique(np.sort(e,axis=1),axis=0)
def laplacian(n,edges,weights=None):
    w=np.ones(len(edges)) if weights is None else weights
    A=csr_matrix((np.r_[w,w],(np.r_[edges[:,0],edges[:,1]],np.r_[edges[:,1],edges[:,0]])),shape=(n,n))
    deg=np.asarray(A.sum(1)).ravel(); return A,deg
def smooth_field(F,edges,roi,iters,lam,anchor_w=None):
    """Anchored Laplacian smoothing of field F (n,k) inside roi; outside fixed.
    anchor_w: per-vertex pull to original (0..1) inside roi."""
    n=len(F); A,deg=laplacian(n,edges); X=F.copy(); F0=F.copy()
    aw=np.zeros(n) if anchor_w is None else anchor_w
    for _ in range(iters):
        avg=(A@X)/np.maximum(deg,1e-9)[:,None]
        Xn=X+lam*(avg-X)
        Xn=Xn*(1-aw[:,None])+F0*aw[:,None]
        X=np.where(roi[:,None],Xn,X)
    return X
def weld_groups(pos,tol=2e-5):
    key=np.round(pos/tol).astype(np.int64)
    _,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True)
    return inv,cnt
def dup_average(F,inv):
    n=F.shape[0]; ng=inv.max()+1
    S=np.zeros((ng,F.shape[1])); np.add.at(S,inv,F)
    c=np.bincount(inv).astype(float); return (S/c[:,None])[inv]

report={}
# ---------- SKIN ----------
pos=d['Peanut_basis']; tris=d['Peanut_tris']; wjaw=d['Peanut_w_jaw'].copy()
inv,cnt=weld_groups(pos)
# welded graph: map edges to group ids, keep intra+inter
e=edges_of(tris); ge=np.unique(np.sort(np.c_[inv[e[:,0]],inv[e[:,1]]],axis=1),axis=0); ge=ge[ge[:,0]!=ge[:,1]]
# ROI: mouth/lips/corners front + falloff
def roi_weight(p):
    # smooth box falloff around mouth: |x|<0.19, y<-0.16, z in (-0.40,-0.15)
    def ss(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
    wx=1-ss(0.15,0.20,np.abs(p[:,0])); wy=ss(-0.14,-0.22,p[:,1]) if False else 1-ss(-0.22,-0.14,p[:,1])
    wz=ss(-0.42,-0.36,p[:,2])*(1-ss(-0.20,-0.14,p[:,2]))
    return wx*wy*wz
rw=roi_weight(pos); roi=rw>0.01
# group-level ROI (max) + group positions
ng=inv.max()+1; grw=np.zeros(ng); np.maximum.at(grw,inv,rw); groi=grw>0.01
report['skin']={'verts':len(pos),'weld_groups':int(ng),'dup_groups':int((cnt>1).sum()),
  'verts_in_dup':int(cnt[cnt>1].sum()),'roi_verts':int(roi.sum())}
ncomp,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
report['skin']['components']=int(ncomp)
solve={}
# basis clamp: dup-average (already same) + Taubin-ish smoothing in corner/lip ROI, cap 3mm,
# applied identically to all keys later (deltas preserved except smoothed keys)
gpos=dup_average(pos,inv)
# group field smoothing helper
def gsmooth(Fv,iters,lam,anchor):
    Fg=dup_average(Fv,inv)  # group values broadcast; extract unique rows
    # build group array
    G=np.zeros((ng,Fv.shape[1])); G[inv]=Fv  # last wins; use averaged:
    S=np.zeros((ng,Fv.shape[1])); np.add.at(S,inv,Fv); G=S/np.bincount(inv)[:,None]
    aw=(1-grw)*anchor+0.02  # strong anchor at ROI edge, weak center
    Gs=smooth_field(G,ge,groi,iters,lam,anchor_w=np.clip(aw,0,0.9))
    return Gs[inv]
basis_new=pos.copy()
sm=gsmooth(pos,iters=24,lam=0.5,anchor=0.85)
move=sm-pos; mn=np.linalg.norm(move,axis=1); cap=0.003
move*=np.minimum(1,cap/np.maximum(mn,1e-12))[:,None]
basis_new=pos+move*rw[:,None]
report['skin']['basis_move_mm']={'mean_roi':round(float(np.linalg.norm(move[roi],axis=1).mean()*1000),2),
  'max':round(float(np.linalg.norm(move,axis=1).max()*1000),2)}
solve['skin_basis']=basis_new
# weights: dup-average + smooth ROI + anatomical upper-lip clamp (jaw w ->0 above z=-0.252 front)
w0=wjaw.copy()
wg=gsmooth(wjaw[:,None],iters=40,lam=0.5,anchor=0.9)[:,0]
w_new=wjaw*(1-rw)+wg*rw
upper=(pos[:,2]>-0.252)&(pos[:,1]<-0.20)&(np.abs(pos[:,0])<0.16)
w_new[upper]=np.minimum(w_new[upper],wjaw[upper])  # never add jaw weight to upper lip
w_new=np.clip(w_new,0,1)
# chin anchor: verts w>0.95 keep exact (chin travel unchanged)
w_new[wjaw>0.95]=wjaw[wjaw>0.95]
solve['skin_w_jaw']=w_new
def wgrad(w):
    dw=np.abs(w[e[:,0]]-w[e[:,1]]); m=roi[e[:,0]]&roi[e[:,1]]
    el=np.linalg.norm(pos[e[m,0]]-pos[e[m,1]],axis=1)*1000
    return {'p95_dW':round(float(np.percentile(dw[m],95)),4),'max_dW':round(float(dw[m].max()),4),
            'edges_dW_gt_0.25':int((dw[m]>0.25).sum()),'p95_grad_per_mm':round(float(np.percentile(dw[m]/np.maximum(el,0.1),95)),4)}
report['skin']['wgrad_before']=wgrad(wjaw); report['skin']['wgrad_after']=wgrad(w_new)
report['skin']['w_change']={'max':round(float(np.abs(w_new-wjaw).max()),4),
  'mean_roi':round(float(np.abs(w_new-wjaw)[roi].mean()),4),'upper_lip_max_w':round(float(w_new[upper].max()),4)}
# deltas: talk keys + correctives smoothed on welded graph; blink untouched byte-exact
TALK=['jaw_open','mouth_AA','mouth_OH','mouth_OO','mouth_EE','mouth_MM','mouth_FV','smile','frown',
 'upper_lip_raise','lower_lip_depress','chin_raise','jawline','jaw_thrust','jaw_side_L','jaw_side_R',
 'dimpler','lip_tighten','cheek_puff','cheek_suck']
keys=[k for k in meta['Peanut']['keys'] if k!='Basis']
for k in keys:
    delta=d[f'Peanut_delta_{k}']
    if k.startswith('blink') or k=='upper_lid_raise' or k.startswith('brow') or k in ('squint','cheek_raise','nose_wrinkle') or k.startswith('nostril'):
        solve[f'skin_delta_{k}']=delta; continue
    iters=36 if not k.startswith('coll') else 24
    ds=gsmooth(delta,iters=iters,lam=0.5,anchor=0.88)
    dn=delta*(1-rw[:,None])+ds*rw[:,None]
    # preserve ROI mean delta (pose/volume): add back mean difference weighted
    if roi.sum():
        dm=(delta[roi]-dn[roi]).mean(0); dn=dn+dm[None,:]*rw[:,None]
    solve[f'skin_delta_{k}']=dn
report['skin']['blink_delta_unchanged']=bool(np.array_equal(solve['skin_delta_blink_L'],d['Peanut_delta_blink_L'])
  and np.array_equal(solve['skin_delta_blink_R'],d['Peanut_delta_blink_R']))
# ---------- TEETH / GUMS rigid lower, static upper, basis untouched ----------
def kabsch(P,Q):
    pc,qc=P.mean(0),Q.mean(0); H=(P-pc).T@(Q-qc)
    U,S,Vt=np.linalg.svd(H); R=Vt.T@U.T
    if np.linalg.det(R)<0: Vt[-1]*=-1; R=Vt.T@U.T
    return R,qc-R@pc
for name in ['GNM_Teeth','GNM_Gums']:
    p=d[f'{name}_basis']; w=d[f'{name}_w_jaw']; lo=w>=0.5
    solve[f'{name}_basis']=p.copy(); solve[f'{name}_w_jaw']=np.where(lo,1.0,0.0)
    rep={'bbox_mm':((p.max(0)-p.min(0))*1000).round(2).tolist(),
         'upper_bbox_mm':((p[~lo].max(0)-p[~lo].min(0))*1000).round(2).tolist(),
         'lower_bbox_mm':((p[lo].max(0)-p[lo].min(0))*1000).round(2).tolist(),'keys':{}}
    for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']:
        delta=d[f'{name}_delta_{k}']; s=COEF[k]
        total=bone(p+delta,w,s)          # intended final
        R,t=kabsch(p[lo],total[lo])      # rigid fit lower
        rigid=p.copy(); rigid[lo]=p[lo]@R.T+t
        # morph delta s.t. bone(p+delta_new)=rigid for lo (w=1): p+dn = R_bone^-1(rigid-PIV-TR*s)+PIV
        Rb=bone_R(s); pre=(rigid[lo]-PIV-TR*s)@Rb+PIV  # Rb orthogonal: inv=Rb.T, row form @Rb
        dn=np.zeros_like(p); dn[lo]=pre-p[lo]
        resid=np.linalg.norm(total[lo]-rigid[lo],axis=1)*1000
        rep['keys'][k]={'rigid_fit_resid_mm_mean':round(float(resid.mean()),3),'max':round(float(resid.max()),3),
                        'upper_delta_max_mm':0.0}
        solve[f'{name}_delta_{k}']=dn
    report[name]=rep
# ---------- TONGUE: smooth morph deltas, keep basis/weights ----------
p=d['GNM_Tongue_basis']; tr=d['GNM_Tongue_tris']; te=edges_of(tr)
solve['GNM_Tongue_basis']=p.copy(); solve['GNM_Tongue_w_jaw']=d['GNM_Tongue_w_jaw'].copy()
for k in [k for k in meta['GNM_Tongue']['keys'] if k!='Basis']:
    delta=d[f'GNM_Tongue_delta_{k}']
    ds=smooth_field(delta,te,np.ones(len(p),bool),iters=18,lam=0.5,anchor_w=np.full(len(p),0.06))
    ds=ds+(delta-ds).mean(0)[None,:]
    solve[f'GNM_Tongue_delta_{k}']=ds
report['GNM_Tongue']={'bbox_mm':((p.max(0)-p.min(0))*1000).round(2).tolist()}
# ---------- SOCK interior: anatomical smooth reweight ----------
p=d['GNM_MouthSock_basis']; tr=d['GNM_MouthSock_tris']; se=edges_of(tr); w_old=d['GNM_MouthSock_w_jaw']
# jaw weight by height relative to mouth plane z=-0.27, widened band 90mm, smoothstep;
# front rim follows lips: shift plane by y (front lower lip lower)
plane=-0.272+0.10*np.clip((-0.30-p[:,1]),0,0.25)  # deeper inside -> plane rises (palate head, floor jaw)
t=np.clip((plane-p[:,2])/0.09+0.5,0,1); w_t=t*t*(3-2*t)
w_s=smooth_field(w_t[:,None],se,np.ones(len(p),bool),iters=60,lam=0.5,anchor_w=np.full(len(p),0.03))[:,0]
# rim verts (front y<-0.33): blend toward old to keep seal with lips
rim=np.clip((-0.30-p[:,1])/0.05,0,1)
w_sock=np.clip(w_s*(1-0.5*rim)+w_old*0.5*rim,0,1)
solve['GNM_MouthSock_basis']=p.copy(); solve['GNM_MouthSock_w_jaw']=w_sock
for k in ['jaw_open','mouth_AA','mouth_OH','mouth_OO']:
    solve[f'GNM_MouthSock_delta_{k}']=np.zeros_like(p)
def sgrad(w):
    dw=np.abs(w[se[:,0]]-w[se[:,1]]); return {'p95_dW':round(float(np.percentile(dw,95)),4),'max_dW':round(float(dw.max()),4)}
report['GNM_MouthSock']={'bbox_mm':((p.max(0)-p.min(0))*1000).round(2).tolist(),
  'wgrad_before':sgrad(w_old),'wgrad_after':sgrad(w_sock),
  'w_change_max':round(float(np.abs(w_sock-w_old).max()),3)}
np.savez_compressed(f'{OUT}/solve.npz',**solve)
json.dump(report,open(f'{OUT}/solve_report.json','w'),indent=1)
print(json.dumps(report,indent=1))
