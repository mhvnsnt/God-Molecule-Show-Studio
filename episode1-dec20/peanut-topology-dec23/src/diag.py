import numpy as np, json
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
d=np.load(f'{OUT}/extract.npz'); pos=d['Peanut_basis'].astype(float); tris=d['Peanut_tris']
def weld(pos,eps):
    q=np.round(pos/eps).astype(np.int64)
    # unique rows
    u,inv=np.unique(q,axis=0,return_inverse=True); inv=inv.ravel()
    return u,inv
for eps in [1e-7,1e-6,1e-5,5e-5,1e-4,2.5e-4,5e-4,1e-3]:
    u,inv=weld(pos,eps)
    cnt=np.bincount(inv)
    print(f'eps {eps*1000:.3f}mm welded {len(u)} dup_groups {(cnt>1).sum()} dup_verts {cnt[cnt>1].sum()} maxcnt {cnt.max()}')
# exact-ish weld 0.01mm
u,inv=weld(pos,1e-5); n=len(u)
wt=inv[tris]
deg=(wt[:,0]==wt[:,1])|(wt[:,1]==wt[:,2])|(wt[:,0]==wt[:,2])
print('degenerate tris after weld',deg.sum(),'of',len(tris))
wt2=wt[~deg]
# duplicate tris (sorted)
s=np.sort(wt2,axis=1); su,sc=np.unique(s,axis=0,return_counts=True)
print('unique tris',len(su),'dup tri groups',(sc>1).sum(),'extra',(sc-1).sum())
def components(n,t):
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
    g=csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n))
    nc,lab=connected_components(g,directed=False)
    sizes=np.bincount(lab)
    return nc,lab,sizes
for label,nn,t in [('orig',len(pos),tris),('welded',n,wt2),('welded_dedup',n,su)]:
    nc,lab,sizes=components(nn,t)
    order=np.argsort(-sizes)
    print(label,'components',nc,'largest',sizes[order[:15]].tolist(),'isolated verts',(sizes==1).sum())
    if label=='welded_dedup':
        np.savez(f'{OUT}/diag_weld.npz',inv=inv,lab=lab,sizes=sizes,order=order)
        # component details: centroid, bbox, area, mouth ROI overlap (using welded pos mean)
        wpos=np.zeros((n,3)); np.add.at(wpos,inv,pos); wpos/=np.bincount(inv)[:,None]
        # tri area per component
        a,b,c=wpos[su[:,0]],wpos[su[:,1]],wpos[su[:,2]]
        area=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
        tlab=lab[su[:,0]]
        for rank,ci in enumerate(order[:40]):
            m=lab==ci; p=wpos[m]
            print(f' comp{rank} id{ci} verts{sizes[ci]} tris{(tlab==ci).sum()} area_cm2 {area[tlab==ci].sum()*1e4:.1f} centroid {p.mean(0).round(3)} bbox_mm {((p.max(0)-p.min(0))*1000).round(0)} ymin {p[:,1].min():.3f}')
        # edge manifold stats
        e=np.vstack([su[:,[0,1]],su[:,[1,2]],su[:,[2,0]]]); es=np.sort(e,axis=1)
        eu,ec=np.unique(es,axis=0,return_counts=True)
        print('edges',len(eu),'boundary(1)',(ec==1).sum(),'manifold(2)',(ec==2).sum(),'nonmanifold(>2)',(ec>2).sum(),'max',ec.max())
        # boundary in mouth ROI
        mouth=lambda p:(np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
        corner=lambda p:(np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
        for nm,f in [('mouth',mouth),('corner',corner)]:
            m=f(wpos); be=eu[ec==1]; sel=m[be[:,0]]&m[be[:,1]]
            print(nm,'verts',m.sum(),'boundary edges in ROI',sel.sum(),'nonmanifold in ROI',((ec>2)&m[eu[:,0]]&m[eu[:,1]]).sum())
            bl=np.linalg.norm(wpos[be[sel,0]]-wpos[be[sel,1]],axis=1)*1000
            if len(bl): print(' boundary edge len mm p50/p95/max',np.percentile(bl,[50,95,100]).round(2),'total mm',bl.sum().round(1))
        # edge lengths overall / ROI
        el=np.linalg.norm(wpos[eu[:,0]]-wpos[eu[:,1]],axis=1)*1000
        print('edge len mm p5/p50/p95',np.percentile(el,[5,50,95]).round(2))
        m=mouth(wpos); sel=m[eu[:,0]]&m[eu[:,1]]
        print('mouth edge len mm p5/p50/p95',np.percentile(el[sel],[5,50,95]).round(2),'edges',sel.sum())
        # aspect
        la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
        asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*area+1e-18)
        print('aspect all p50/p95 sliver>4',np.percentile(asp,[50,95]).round(2),(asp>4).mean().round(4))
        tm=m[su].all(1); print('aspect mouth p50/p95 sliver',np.percentile(asp[tm],[50,95]).round(2),(asp[tm]>4).mean().round(4),'tris',tm.sum())
        cm=corner(wpos); tm=cm[su].all(1); print('aspect corner p50/p95 sliver',np.percentile(asp[tm],[50,95]).round(2),(asp[tm]>4).mean().round(4),'tris',tm.sum())
        # duplicate delta/weight spread among welded groups (tear magnitude in talk)
        cnt=np.bincount(inv)
        for key in ['mouth_AA','mouth_OO','jaw_open','blink_L']:
            delta=d[f'Peanut_delta_{key}'].astype(float)
            mean=np.zeros((n,3)); np.add.at(mean,inv,delta); mean/=cnt[:,None]
            dev=np.linalg.norm(delta-mean[inv],axis=1)*1000
            dup=cnt[inv]>1
            print(key,'dup delta dev mm p95/max',np.percentile(dev[dup],[95,100]).round(3))
        w=d['Peanut_w_jaw'].astype(float); wm=np.bincount(inv,weights=w)/cnt
        print('jaw weight dup dev p95/max',np.percentile(np.abs(w-wm[inv])[cnt[inv]>1],[95,100]).round(4))
