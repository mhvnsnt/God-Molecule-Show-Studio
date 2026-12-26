# revert clamp4 strip pull + sock already reverted; restore strip basis source+offset
import numpy as np, json, sys
sys.path.insert(0,'/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src')
exec(open('/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src/clamp3.py').read().split("print('strip basis")[0])
solve['skin_basis'][strip]=pos[strip]+np.einsum('ij,ijk->ik',wgt,offset[big_idx])
np.savez_compressed(f'{OUT}/solve.npz',**solve)
print('strip basis restored again')
# --- identify flap verts by camera projection in talk pose ---
exec(open(f'{OUT}/src/gate.py').read().split("pos=d['Peanut_basis']")[0])
# gate.py loads solve.npz at import time into s; reload
s=np.load(f'{OUT}/solve.npz'); rig=Rig(True)
p=rig.skin(POSES['talk'])
cam=np.array([0.55,-0.75,-0.18]); tgt=np.array([0.10,-0.28,-0.27])
fwd=(tgt-cam); fwd/=np.linalg.norm(fwd)
right=np.cross(fwd,[0,0,1]); right/=np.linalg.norm(right); up=np.cross(right,fwd)
rel=p-cam; zc=rel@fwd; xc=rel@right; yc=rel@up
f=55/36*576  # lens mm / sensor width * px approx
px=288+f*xc/np.maximum(zc,1e-6); py=288-f*yc/np.maximum(zc,1e-6)
box=(px>240)&(px<330)&(py>235)&(py<330)&(zc>0.3)&(zc<0.75)
print('flap pixel box verts',box.sum(),'depth range',zc[box].min(),zc[box].max())
from scipy.sparse import csr_matrix; from scipy.sparse.csgraph import connected_components
tris=d['Peanut_tris']; e=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
n,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(p),len(p))),directed=False)
sizes=np.bincount(lab)
# frontmost verts in box (smallest depth) are the flap surface
order=np.argsort(zc[box])[:400]; front=np.flatnonzero(box)[order]
for c in np.unique(lab[front]):
    m=lab==c; print('comp',c,'size',sizes[c],'front verts',int((lab[front]==c).sum()),
      'cen rest',d['Peanut_basis'][m].mean(0).round(3),'bboxmm',((d['Peanut_basis'][m].max(0)-d['Peanut_basis'][m].min(0))*1000).round(0))
np.save(f'{OUT}/flap_front.npy',front)
