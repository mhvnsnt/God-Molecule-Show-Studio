import numpy as np, sys
def load(p): return np.load(p)
def metrics(d,label):
    V=d['Peanut_basis'].astype(np.float64); T=d['Peanut_tris'].astype(np.int64)
    roi=(np.abs(V[:,0])<0.19)&(V[:,2]>-0.40)&(V[:,2]<-0.10)&(V[:,1]<-0.12)
    rt=roi[T].all(1); Tr=T[rt]
    def aspect(P):
        a,b,c=P[Tr[:,0]],P[Tr[:,1]],P[Tr[:,2]]
        la,lb,lc=[np.linalg.norm(x-y,axis=1) for x,y in [(b,c),(a,c),(a,b)]]
        s=(la+lb+lc)/2; ar=np.sqrt(np.maximum(s*(s-la)*(s-lb)*(s-lc),1e-18))
        return (la*lb*lc)/(4*ar*np.maximum(np.minimum(np.minimum(la,lb),lc),1e-9))
    def stretch(P):
        e=lambda X,Y:np.linalg.norm(X[A]-X[B],axis=1) if False else None
        r=[]
        for A,B in [(0,1),(1,2),(2,0)]:
            r.append(np.linalg.norm(P[Tr[:,A]]-P[Tr[:,B]],axis=1)/np.linalg.norm(V[Tr[:,A]]-V[Tr[:,B]],axis=1))
        return np.maximum(np.maximum(r[0],r[1]),r[2])
    key=np.round(V/1e-5).astype(np.int64); _,cnt=np.unique(key,axis=0,return_counts=True)
    E=np.sort(np.vstack([T[:,[0,1]],T[:,[1,2]],T[:,[2,0]]]),axis=1)
    eu,ec=np.unique(E,axis=0,return_counts=True)
    bnd=eu[ec==1]
    # mouth boundary edges
    bc=(V[bnd[:,0]]+V[bnd[:,1]])/2
    mb=((np.abs(bc[:,0])<0.13)&(bc[:,2]>-0.30)&(bc[:,2]<-0.23)&(bc[:,1]<-0.25)).sum()
    # corner gap: max |x| skin mouth loop vs sock max |x|
    S=d['GNM_MouthSock_basis']
    print(f"== {label} verts {len(V)} tris {len(T)} DUP-SEAM {(cnt>1).sum()} boundary {(ec==1).sum()} mouth-boundary {mb} NONMAN {(ec>2).sum()}")
    print(f"   ROI tris {rt.sum()} SLIVER% {100*(aspect(V)>4).mean():.2f}")
    poses={'talk':{'jaw_open':.6,'mouth_AA':.9,'jawline':.5,'nostril_flare':.7,'brow_lower':.5,'coll_jaw_open':.6,'coll_mouth_AA':.9,'coll_jaw_open_x_mouth_AA':.73,'coll_corner_smooth':.73},
    'AA':{'mouth_AA':1,'coll_mouth_AA':1},'OO':{'mouth_OO':1,'cheek_suck':.6,'jaw_open':.25,'coll_mouth_OO':1,'coll_cheek_suck':.6,'coll_jaw_open':.25,'coll_mouth_OO_x_cheek_suck':.6},
    'EE':{'mouth_EE':.9,'smile':.6,'dimpler':.7,'jaw_open':.15,'coll_mouth_EE':.9,'coll_smile':.6,'coll_dimpler':.7,'coll_jaw_open':.15,'coll_mouth_EE_x_smile':.54},
    'MM':{'mouth_MM':1,'coll_mouth_MM':1},'FV':{'mouth_FV':1,'coll_mouth_FV':1}}
    out={}
    for name,ks in poses.items():
        P=V.copy()
        for k,w in ks.items():
            if f'Peanut_delta_{k}' in d: P+=w*d[f'Peanut_delta_{k}']
        st=stretch(P); out[name]=P
        print(f"   {name} TRI-STRETCH p95 {np.percentile(st,95):.3f} p99 {np.percentile(st,99):.3f} max {st.max():.2f} tris>5x {(st>5).sum()} SLIVER% {100*(aspect(P)>4).mean():.2f}")
        # delta jump short edges
        e=np.vstack([Tr[:,[0,1]],Tr[:,[1,2]],Tr[:,[2,0]]])
        el=np.linalg.norm(V[e[:,0]]-V[e[:,1]],axis=1)
        dd=np.linalg.norm((P-V)[e[:,0]]-(P-V)[e[:,1]],axis=1)
        print(f"      short-edge(<1mm) delta jump>5mm {((el<0.001)&(dd>0.005)).sum()} maxjump {dd[el<0.001].max()*1000:.1f}mm")
    w=d['Peanut_w_jaw'].astype(np.float64)
    er=roi[E].all(1); dw=np.abs(w[E[er,0]]-w[E[er,1]])
    print(f"   HARD-WEIGHTS jaw p95 {np.percentile(dw,95):.4f} max {dw.max():.3f}")
    return V,T,out
d0=load('extract_before.npz'); V0,T0,P0=metrics(d0,'BEFORE Dec31 cleanup')
d1=load(sys.argv[1]); V1,T1,P1=metrics(d1,'AFTER tearfix')
# rest drift: original verts are first len(V0) if extrude appended
n=min(len(V0),len(V1))
diff=np.linalg.norm(V1[:n]-V0[:n],axis=1)*1000
print(f"REST-DRIFT original verts mm mean {diff.mean():.4f} p95 {np.percentile(diff,95):.4f} max {diff.max():.4f} new verts {len(V1)-len(V0)}")
for part in ['GNM_Teeth','GNM_Gums','GNM_Tongue','GNM_MouthSock','GNM_Eye_L','GNM_Eye_R']:
    a,b=d0[part+'_basis'],d1[part+'_basis']
    print(part,'identical',bool(np.array_equal(a,b)),'maxdiff mm',float(np.abs(a-b).max()*1000))
# LIP-TEETH penetration: trimesh contains_points lip ROI verts in teeth mesh, poses
try:
    import trimesh
    for pose in ['talk','OO','EE']:
        # teeth posed approx with its own keys
        TV=d1['GNM_Teeth_basis'].astype(np.float64).copy()
        ks={'talk':{'jaw_open':.6,'mouth_AA':.9},'OO':{'mouth_OO':1,'jaw_open':.25},'EE':{'jaw_open':.15}}[pose]
        for k,w in ks.items():
            if f'GNM_Teeth_delta_{k}' in d1: TV+=w*d1[f'GNM_Teeth_delta_{k}']
        mesh=trimesh.Trimesh(TV,d1['GNM_Teeth_tris'],process=False)
        P=P1[pose]; roi=(np.abs(V1[:,0])<0.13)&(V1[:,2]>-0.34)&(V1[:,2]<-0.20)&(V1[:,1]<-0.25)
        pts=P[roi]
        inside=mesh.ray.contains_points(pts)
        print(f"LIP-TEETH {pose}: lip ROI verts {roi.sum()} inside teeth {inside.sum()}")
except Exception as e:
    print('LIP-TEETH gate failed',repr(e))
