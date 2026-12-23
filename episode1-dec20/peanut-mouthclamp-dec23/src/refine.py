"""PSD corrective re-solve: push lip verts out of teeth/gums/tongue front
surface (+1.2mm clearance) in every named pose, smoothed push field added
to the pose's primary key delta. Iterate until 0 pen >0.5mm."""
import numpy as np, json, math, sys
sys.path.insert(0,'/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src')
exec(open('/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src/gate.py').read().split("pos=d['Peanut_basis']")[0])
from scipy.sparse import csr_matrix
# welded graph for push smoothing
pos0=d['Peanut_basis']; tris=d['Peanut_tris']; e=edges_of(tris)
key=np.round(pos0/2e-5).astype(np.int64); _,inv,cnt=np.unique(key,axis=0,return_inverse=True,return_counts=True)
ge=np.unique(np.sort(np.c_[inv[e[:,0]],inv[e[:,1]]],axis=1),axis=0); ge=ge[ge[:,0]!=ge[:,1]]
ng=inv.max()+1
A=csr_matrix((np.ones(len(ge)*2),(np.r_[ge[:,0],ge[:,1]],np.r_[ge[:,1],ge[:,0]])),shape=(ng,ng))
deg=np.asarray(A.sum(1)).ravel()
def gsmooth(F,iters=30,lam=0.5,anchor=0.05):
    S=np.zeros((ng,F.shape[1])); np.add.at(S,inv,F); G=S/np.bincount(inv)[:,None]; G0=G.copy()
    for _ in range(iters):
        avg=(A@G)/np.maximum(deg,1e-9)[:,None]; G=G+lam*(avg-G); G=G*(1-anchor)+G0*anchor
    return G[inv]
mouth_ellipse=((pos0[:,0]/0.13)**2+((pos0[:,2]+0.27)/0.055)**2<1)&(pos0[:,1]<-0.24)
# load solve mutable
solve={k:s[k].copy() for k in s.files}
PRIMARY={'OO':'mouth_OO','talk':'mouth_AA','AA':'mouth_AA','OH':'mouth_OH','jaw1':'jaw_open',
 'EE':'mouth_EE','smile':'smile','FV':'mouth_FV','MM':'mouth_MM','upperlip':'upper_lip_raise','rest':None}
for it in range(6):
    np.savez_compressed(f'{OUT}/solve.npz',**solve)
    s=np.load(f'{OUT}/solve.npz'); rig=Rig(True); total_pen=0
    for pn,pose in POSES.items():
        if pn=='blink': continue
        p=rig.skin(pose); pen=np.full(mouth_ellipse.sum(),-np.inf)
        for dn in ['GNM_Teeth','GNM_Gums','GNM_Tongue']:
            dv=rig.donor(dn,pose); fy=front_y(p[mouth_ellipse],dv,d[f'{dn}_tris'])
            pen=np.maximum(pen,(p[mouth_ellipse][:,1]-fy)*1000)
        bad=pen>0.5; total_pen+=int(bad.sum())
        print(it,pn,'pen>0.5',int(bad.sum()),'max',round(float(pen[np.isfinite(pen)].max()),2),flush=True)
        if bad.sum()==0 or PRIMARY.get(pn) is None: continue
        push=np.zeros_like(pos0); idx=np.flatnonzero(mouth_ellipse)[bad]
        push[idx,1]=-(pen[bad]+1.2)/1000.0  # forward (-y) to clearance
        push=gsmooth(push,iters=24,anchor=0.08)
        # re-assert at bad verts at least needed (smoothing dilutes)
        need=np.zeros(len(pos0)); need[idx]=(pen[bad]+1.2)/1000.0
        push[:,1]=-np.maximum(-push[:,1],need*0.92)
        k=PRIMARY[pn]; coef=pose.get(k,1.0)
        solve[f'skin_delta_{k}']=solve[f'skin_delta_{k}']+push/max(coef,0.25)
    if total_pen==0: break
np.savez_compressed(f'{OUT}/solve.npz',**solve)
print('REFINE DONE')
