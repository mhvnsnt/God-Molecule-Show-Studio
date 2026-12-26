import sys, numpy as np
sys.path.insert(0,"/home/hatch/workspace/god-molecule-kevin-trap-dec20")
from common import *
# EXACT owner region: top of shoulder above clavicle -> trapezius -> neck connection
# includes the Arm-dominant shoulder cap (z 0.60-0.626, |y| 0.098-0.178) that
# the first band wrongly excluded.
dom2=W2.argmax(1)
fh_dom=np.isin(dom2,[B[b] for b in k.bones if ("ForeArm" in b or "Hand" in b)])
region=(basis[:,2]>0.50)&(basis[:,2]<0.635)&(np.abs(basis[:,1])>0.03)&(np.abs(basis[:,1])<0.32)&(~fh_dom)
ridx=np.where(region)[0]
verts=part["lv"][part["tri"]]
alledges=np.unique(np.sort(np.vstack([verts[:,[0,1]],verts[:,[1,2]],verts[:,[2,0]]]),axis=1),axis=0)
def edge_set(mask):
    m=mask[alledges[:,0]]&mask[alledges[:,1]]; e=alledges[m]
    e0=np.linalg.norm(basis[e[:,0]]-basis[e[:,1]],axis=1); ok=e0>1e-6
    return e[ok],e0[ok]
redges,re0=edge_set(region)
rloc=np.full(len(basis),-1,np.int32); rloc[ridx]=np.arange(len(ridx)); re_loc=rloc[redges]
def stretch_region(Wx,pose):
    pos=skin_idx(pose,ridx,Wx)
    r=np.linalg.norm(pos[re_loc[:,0]]-pos[re_loc[:,1]],axis=1)/re0
    return dict(p99=round(float(np.percentile(r,99)),3),p999=round(float(np.percentile(r,99.9)),3),
                frac_gt2=round(float((r>2).mean()),5),frac_gt3=round(float((r>3).mean()),5),max=round(float(r.max()),2))
def grad_region(Wx):
    d=np.abs(Wx[redges[:,0]]-Wx[redges[:,1]]).sum(1)
    return dict(mean=round(float(d.mean()),4),p99=round(float(np.percentile(d,99)),3),p999=round(float(np.percentile(d,99.9)),3))
# extended treatment band: original band + top-shoulder cap
band2=band|((basis[:,2]>0.50)&(np.abs(basis[:,1])<0.34)&(~fh_dom))
b2idx=np.where(band2)[0]
b2edges,_=edge_set(band2)
b2loc=np.full(len(basis),-1,np.int32); b2loc[b2idx]=np.arange(len(b2idx)); b2e_loc=b2loc[b2edges]
