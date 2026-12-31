import numpy as np
def metrics(p,label):
    d=np.load(p); V=d['Peanut_basis'].astype(np.float64); T=d['Peanut_tris'].astype(np.int64)
    roi=(np.abs(V[:,0])<0.19)&(V[:,2]>-0.40)&(V[:,2]<-0.10)&(V[:,1]<-0.12)
    rt=roi[T].all(1); Tr=T[rt]
    def aspect(P):
        a,b,c=P[Tr[:,0]],P[Tr[:,1]],P[Tr[:,2]]
        la,lb,lc=[np.linalg.norm(x-y,axis=1) for x,y in [(b,c),(a,c),(a,b)]]
        s=(la+lb+lc)/2; ar=np.sqrt(np.maximum(s*(s-la)*(s-lb)*(s-lc),1e-18))
        return (la*lb*lc)/(4*ar*np.maximum(np.minimum(np.minimum(la,lb),lc),1e-9))
    def stretch(P):
        e=lambda X,Y:np.linalg.norm(X-Y,axis=1)
        return np.maximum(np.maximum(e(P[Tr[:,0]],P[Tr[:,1]])/e(V[Tr[:,0]],V[Tr[:,1]]),
          e(P[Tr[:,1]],P[Tr[:,2]])/e(V[Tr[:,1]],V[Tr[:,2]])),
          e(P[Tr[:,2]],P[Tr[:,0]])/e(V[Tr[:,2]],V[Tr[:,0]]))
    key=np.round(V/1e-5).astype(np.int64); _,cnt=np.unique(key,axis=0,return_counts=True)
    a,b,c=V[T[:,0]],V[T[:,1]],V[T[:,2]]
    nrm=np.cross(b-a,c-a); cen=(a+b+c)/3-np.array([0,0,0.05])
    flipped=(np.einsum('ij,ij->i',nrm,cen)<0)
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1)
    _,ec=np.unique(E,axis=0,return_counts=True)
    print(f"== {label} verts {len(V)} tris {len(T)} DUP-SEAM groups {(cnt>1).sum()} FLIPPED radial {flipped.sum()} NON-MANIFOLD edges {(ec>2).sum()} boundary {(ec==1).sum()}")
    print(f"   ROI tris {rt.sum()} SLIVER-TRI% rest {100*(aspect(V)>4).mean():.2f} aspect_p95 {np.percentile(aspect(V),95):.2f}")
    poses={'talk':{'jaw_open':.6,'mouth_AA':.9,'coll_jaw_open_x_mouth_AA':.73,'coll_jaw_open':.6,'coll_mouth_AA':.9},
    'AA':{'mouth_AA':1,'coll_mouth_AA':1},'OO':{'mouth_OO':1,'coll_mouth_OO':1},'EE':{'mouth_EE':1,'coll_mouth_EE':1},
    'MM':{'mouth_MM':1,'coll_mouth_MM':1},'FV':{'mouth_FV':1,'coll_mouth_FV':1}}
    for name,ks in poses.items():
        P=V.copy()
        for k,w in ks.items(): P+=w*d[f'Peanut_delta_{k}']
        st=stretch(P)
        print(f"   {name} TRI-STRETCH p95 {np.percentile(st,95):.3f} p99 {np.percentile(st,99):.3f} SLIVER% {100*(aspect(P)>4).mean():.2f}")
    w=d['Peanut_w_jaw'].astype(np.float64)
    er=roi[E].all(1); dw=np.abs(w[E[er,0]]-w[E[er,1]])
    print(f"   HARD-WEIGHTS jaw dW/edge ROI p95 {np.percentile(dw,95):.4f} max {dw.max():.3f}")
    return d,V,T
d0,V0,T0=metrics('extract.npz','BEFORE collision+eye')
d1,V1,T1=metrics('extract_weld.npz','AFTER cleanup')
from scipy.spatial import cKDTree
roi1=(np.abs(V1[:,0])<0.19)&(V1[:,2]>-0.40)&(V1[:,2]<-0.10)&(V1[:,1]<-0.12)
tree=cKDTree(V0)
for nm,m in [('outside ROI',~roi1),('ROI',roi1)]:
    dist,_=tree.query(V1[m])
    print(f"REST-DRIFT {nm} mm mean {dist.mean()*1000:.3f} p95 {np.percentile(dist,95)*1000:.3f} max {dist.max()*1000:.3f}")
for part in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock']:
    a,b=d0[f'{part}_basis'],d1[f'{part}_basis']
    print(part,'basis identical',bool(np.array_equal(a,b)),'maxdiff mm',float(np.abs(a-b).max()*1000))
# LIP-TEETH-CLIP approx: lip ROI verts vs teeth front surface y at same x,z grid is complex;
# use trimesh proximity signed distance if available via venv separately
