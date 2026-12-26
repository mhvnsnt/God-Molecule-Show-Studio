import numpy as np, json
d=np.load('/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig_extract.npz')
skin=d['Peanut_basis'].astype(float); stris=d['Peanut_tris']
teeth=d['GNM_Teeth_basis'].astype(float); ttris=d['GNM_Teeth_tris']
gums=d['GNM_Gums_basis'].astype(float); gtris=d['GNM_Gums_tris']
def key(obj,name):
    k=f'{obj}_key_{name}'
    return d[k].astype(float) if k in d else np.zeros_like(d[obj+'_basis'],dtype=float)
# lip region mask on basis
lip = (np.abs(skin[:,0])<0.15)&(skin[:,2]>-0.36)&(skin[:,2]<-0.17)&(skin[:,1]<-0.22)
print('lip verts',lip.sum())
# teeth front surface via ray along y: barycentric in xz
def front_y(pts, verts, tris):
    A=verts[tris[:,0]];B=verts[tris[:,1]];C=verts[tris[:,2]]
    out=np.full(len(pts),np.inf)
    # chunk over points
    for i,p in enumerate(pts):
        # bbox filter
        m=(np.minimum(np.minimum(A[:,0],B[:,0]),C[:,0])<=p[0])&(np.maximum(np.maximum(A[:,0],B[:,0]),C[:,0])>=p[0])&\
          (np.minimum(np.minimum(A[:,2],B[:,2]),C[:,2])<=p[2])&(np.maximum(np.maximum(A[:,2],B[:,2]),C[:,2])>=p[2])
        idx=np.flatnonzero(m)
        if len(idx)==0: continue
        a,b,c=A[idx],B[idx],C[idx]
        den=(b[:,2]-c[:,2])*(a[:,0]-c[:,0])+(c[:,0]-b[:,0])*(a[:,2]-c[:,2])
        ok=np.abs(den)>1e-12
        if not ok.any(): continue
        a,b,c,den=a[ok],b[ok],c[ok],den[ok]
        w0=((b[:,2]-c[:,2])*(p[0]-c[:,0])+(c[:,0]-b[:,0])*(p[2]-c[:,2]))/den
        w1=((c[:,2]-a[:,2])*(p[0]-c[:,0])+(a[:,0]-c[:,0])*(p[2]-c[:,2]))/den
        w2=1-w0-w1
        inside=(w0>=-1e-6)&(w1>=-1e-6)&(w2>=-1e-6)
        if not inside.any(): continue
        y=w0[inside]*a[inside,1]+w1[inside]*b[inside,1]+w2[inside]*c[inside,1]
        out[i]=y.min()
    return out
poses={
 'rest':{},'jaw1':{'jaw_open':1},'AA1':{'mouth_AA':1},'jaw+AA':{'jaw_open':0.6,'mouth_AA':0.9},
 'OH':{'mouth_OH':1,'jaw_open':0.7},'OO':{'mouth_OO':1,'jaw_open':0.25},'EE':{'mouth_EE':0.9},
 'MM':{'mouth_MM':1},'FV':{'mouth_FV':1},'smile':{'smile':0.8},'upper_lip_raise':{'upper_lip_raise':1},
 'AA+upperlip':{'mouth_AA':1,'upper_lip_raise':1},'jaw1+AA1':{'jaw_open':1,'mouth_AA':1},
 'talk_stack':{'jaw_open':0.6,'mouth_AA':0.9,'jawline':0.5,'nostril_flare':0.7,'brow_lower':0.5},
}
for name,pose in poses.items():
    sp=skin.copy(); tp=teeth.copy(); gp=gums.copy()
    for k,v in pose.items():
        sp+=v*key('Peanut',k); tp+=v*key('GNM_Teeth',k); gp+=v*key('GNM_Gums',k)
    pts=sp[lip]
    fy=np.minimum(front_y(pts,tp,ttris),front_y(pts,gp,gtris))
    pen=pts[:,1]-fy  # >0 teeth/gums in front of lip vert
    covered=np.isfinite(fy)
    upper=pts[:,2]>-0.267; lower=~upper
    for lab,m in [('upper',upper),('lower',lower)]:
        p=pen[m&covered]
        print(f"{name:16s} {lab}: covered {(m&covered).sum():5d} pen>0 {(p>0).sum():5d} pen>2mm {(p>0.002).sum():5d} max {p.max()*1000 if len(p) else 0:7.2f}mm p99 {np.percentile(p,99)*1000 if len(p) else 0:7.2f}mm")
