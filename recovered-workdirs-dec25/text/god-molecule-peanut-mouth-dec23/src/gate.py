import numpy as np, json, math, sys
OUT='/home/hatch/workspace/god-molecule-peanut-mouth-dec23'
d=np.load(f'{OUT}/extract.npz'); s=np.load(f'{OUT}/solve_stage1.npz')
skin=d['Peanut_basis'].astype(float); tris=d['Peanut_tris']; wjaw=d['Peanut_wjaw'].astype(float)
basis_new=s['basis_new'].astype(float)
spec=json.load(open('/home/hatch/workspace/god-molecule-peanut-collision-dec22/collision_spec.json'))
def skey(n):
    k=f'newdelta_{n}'
    return s[k].astype(float) if k in s else d[f'Peanut_key_{n}'].astype(float)
PIVOT=np.array([0,0.03,-0.14]); THETA=0.111; TRANS=np.array([0,-0.013,-0.003])
COEF={'jaw_open':1.0,'mouth_AA':0.85,'mouth_OH':0.55,'mouth_OO':0.18}
def jaw_s(pose): return float(np.clip(sum(COEF.get(k,0)*v for k,v in pose.items()),-0.2,1.25))
def bone_delta(pts,w,sv):
    th=THETA*sv; c,sn=np.cos(th),np.sin(th); rel=pts-PIVOT
    rot=np.empty_like(rel); rot[:,0]=rel[:,0]
    rot[:,1]=rel[:,1]*c-rel[:,2]*sn; rot[:,2]=rel[:,1]*sn+rel[:,2]*c
    return w[:,None]*((rot+PIVOT+TRANS*sv)-pts)
def posed_skin(pose,basis=None,old=False):
    b=skin if old else basis_new
    p=b.copy()
    for k,v in pose.items():
        p=p+v*(d[f'Peanut_key_{k}'].astype(float) if old else skey(k))
    p=p+bone_delta(b,wjaw,jaw_s(pose))
    for name in spec['correctives']:
        rest=name[5:]
        if '_x_' in rest:
            a_,b_=rest.split('_x_'); b_=b_[:-2] if b_.endswith('_b') else b_
            val=math.sqrt(max(pose.get(a_,0)*pose.get(b_,0),0))
        else: val=pose.get(rest,0.0)
        if val: p=p+val*d[f'Peanut_key_{name}'].astype(float)
    return p
DONORS=['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']
def posed_donor(o,pose,old=False):
    if old: b=d[o+'_basis'].astype(float)
    else: b=s[f'donor_{o}_basis'].astype(float)
    p=b.copy()
    for k,v in pose.items():
        kk=f'donor_{o}_key_{k}' if not old else f'{o}_key_{k}'
        if kk in (s if not old else d): p=p+v*(s[kk] if not old else d[kk]).astype(float)
    p=p+bone_delta(b,d[o+'_wjaw'].astype(float),jaw_s(pose))
    return p
def front_y(pts,verts,tris_):
    out=np.full(len(pts),np.inf); lo=verts.min(0);hi=verts.max(0)
    sel=np.flatnonzero((pts[:,0]>=lo[0])&(pts[:,0]<=hi[0])&(pts[:,2]>=lo[2])&(pts[:,2]<=hi[2]))
    if len(sel)==0: return out
    A=verts[tris_[:,0]];B=verts[tris_[:,1]];C=verts[tris_[:,2]]
    den=(B[:,2]-C[:,2])*(A[:,0]-C[:,0])+(C[:,0]-B[:,0])*(A[:,2]-C[:,2])
    ok=np.abs(den)>1e-12; A,B,C,den=A[ok],B[ok],C[ok],den[ok]
    P=pts[sel]; res=np.full(len(P),np.inf)
    for s0 in range(0,len(P),40):
        Q=P[s0:s0+40]; px=Q[:,0:1];pz=Q[:,2:3]
        w0=((B[:,2]-C[:,2])*(px-C[:,0])+(C[:,0]-B[:,0])*(pz-C[:,2]))/den
        w1=((C[:,2]-A[:,2])*(px-C[:,0])+(A[:,0]-C[:,0])*(pz-C[:,2]))/den
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w0+w1<=1+1e-6)
        yy=np.where(inside,w0*A[:,1]+w1*B[:,1]+(1-w0-w1)*C[:,1],np.inf)
        res[s0:s0+40]=yy.min(1)
    out[sel]=res; return out
lip=(np.abs(skin[:,0])<0.15)&(skin[:,2]>-0.36)&(skin[:,2]<-0.17)&(skin[:,1]<-0.22)
lip_idx=np.flatnonzero(lip)
POSES={'rest':{},'jaw1':{'jaw_open':1},'AA':{'mouth_AA':1},
 'talk':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
 'OH':{'mouth_OH':1,'jaw_open':0.7,'chin_raise':0.5,'lower_lip_depress':0.6},
 'OO':{'mouth_OO':1,'cheek_suck':0.6,'jaw_open':0.25},'OO_pure':{'mouth_OO':1},
 'EE':{'mouth_EE':0.9,'smile':0.8,'dimpler':0.7,'cheek_raise':0.6},
 'MM':{'mouth_MM':1,'cheek_puff':0.7},'FV':{'mouth_FV':1,'jaw_open':0.1},
 'upperlip':{'mouth_AA':0.7,'upper_lip_raise':1,'jaw_open':0.4},
 'smile':{'smile':0.8},'jawAA':{'jaw_open':1,'mouth_AA':1}}
for old in (True,False):
    print('=== OLD' if old else '=== NEW')
    for name,pose in POSES.items():
        sp=posed_skin(pose,old=old)
        fy=np.full(len(lip_idx),np.inf)
        for o in DONORS:
            fy=np.minimum(fy,front_y(sp[lip_idx],posed_donor(o,pose,old=old),d[o+'_tris']))
        pen=sp[lip_idx,1]-fy; cov=np.isfinite(fy)
        print(f"{name:9s} pen>0.5mm {(pen[cov]>0.0005).sum():4d} max {pen[cov].max()*1000:6.2f}mm")
# donor poke-through skin front (outside mouth opening ellipse)
for old in (True,False):
    print('poke OLD' if old else 'poke NEW')
    sp=posed_skin({},old=old)
    for o in DONORS:
        dp=posed_donor(o,{},old=old)
        cen=sp[tris].mean(1); mtr=tris[(np.abs(cen[:,0])<0.28)&(cen[:,2]>-0.48)&(cen[:,2]<-0.02)&(cen[:,1]<-0.05)]
        fy=front_y(dp,sp,mtr)
        ell=(dp[:,0]/0.125)**2+((dp[:,2]+0.267)/0.065)**2
        bad=np.isfinite(fy)&(dp[:,1]<fy-0.002)&(ell>1.0)
        print(o,'poke verts outside mouth ellipse',int(bad.sum()),
              'max poke mm',round(float((fy[bad]-dp[bad,1]).max()*1000),1) if bad.any() else 0)
# rim aperture: verts seal moved >8mm = lip rim band
rim=np.linalg.norm(s['seal'].astype(float),axis=1)>0.008
print('rim verts',rim.sum())
for lab,pts in [('rest old',skin),('rest new',basis_new),
                ('OO old',posed_skin({'mouth_OO':1},old=True)),('OO new',posed_skin({'mouth_OO':1})),
                ('talk new',posed_skin(POSES['talk'])),('AA new',posed_skin({'mouth_AA':1}))]:
    p=pts[rim]
    print(lab,'rim x',round(p[:,0].min(),3),round(p[:,0].max(),3),'z',round(p[:,2].min(),3),round(p[:,2].max(),3),
          'front y',round(p[:,1].min(),3))
# corner smoothness: dihedral + stretch in corner ROI tris
cw=s['corner_w'].astype(float)
ctris=tris[cw[tris].min(1)>0.3]
print('corner tris',len(ctris))
def metrics(pts,rest_pts,label):
    A=pts[ctris[:,0]];B=pts[ctris[:,1]];C=pts[ctris[:,2]]
    n=np.cross(B-A,C-A); ln=np.linalg.norm(n,axis=1); ok=ln>1e-12
    n=n[ok]/ln[ok,None]
    # dihedral via edge-adjacent approx: angle between tri normal and smoothed vertex-normal field? use normal variation vs neighbors sharing verts: simpler report tri aspect + stretch
    e1=np.linalg.norm(B-A,axis=1);e2=np.linalg.norm(C-B,axis=1);e3=np.linalg.norm(A-C,axis=1)
    aspect=np.maximum(np.maximum(e1,e2),e3)/np.maximum(np.minimum(np.minimum(e1,e2),e3),1e-9)
    Ar=rest_pts[ctris[:,0]];Br=rest_pts[ctris[:,1]];Cr=rest_pts[ctris[:,2]]
    area=np.linalg.norm(np.cross(B-A,C-A),axis=1); arear=np.linalg.norm(np.cross(Br-Ar,Cr-Ar),axis=1)
    stretch=area/np.maximum(arear,1e-12)
    print(label,'aspect p50/p95/max',np.round(np.percentile(aspect,[50,95]),2),round(aspect.max(),1),
          'area-stretch p5/p95',np.round(np.percentile(stretch,[5,95]),2),
          'sliver aspect>8 frac',round(float((aspect>8).mean()),4))
metrics(skin,skin,'corner rest OLD'); metrics(basis_new,basis_new,'corner rest NEW')
metrics(posed_skin(POSES['talk'],old=True),skin,'corner talk OLD')
metrics(posed_skin(POSES['talk']),basis_new,'corner talk NEW')
metrics(posed_skin(POSES['EE'],old=True),skin,'corner EE OLD')
metrics(posed_skin(POSES['EE']),basis_new,'corner EE NEW')
# chin arc
chin=(np.abs(skin[:,0])<0.05)&(skin[:,1]<-0.25)&(skin[:,2]<-0.40)
for lab,pose in [('jaw1',{'jaw_open':1}),('talk',POSES['talk'])]:
    dd=(posed_skin(pose)[chin]-basis_new[chin]).mean(0)*1000
    print(lab,'chin d mm',dd.round(1),'back/down ratio',round(dd[1]/-dd[2],3))
# blink unchanged check: basis delta at eyelids
delta=basis_new-skin
eye=(np.abs(np.abs(skin[:,0])-0.135)<0.07)&(np.abs(skin[:,2]-0.02)<0.08)&(skin[:,1]<-0.08)
print('eye ROI basis delta max mm',np.linalg.norm(delta[eye],axis=1).max()*1000,'verts',eye.sum())
for k in ['blink_L','blink_R']:
    print(k,'delta max mm',np.linalg.norm(d[f'Peanut_key_{k}'].astype(float),axis=1).max()*1000)
