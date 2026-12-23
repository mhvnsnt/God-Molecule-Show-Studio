import sys,json; sys.path.insert(0,'/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/src')
from glb import load; import numpy as np
g,acc=load('/home/hatch/workspace/god-molecule-peanut-mouth-dec23/rig/peanut_mouth_rigged.glb')
meshes={m['name'].replace('Mesh','').replace('.001',''):m for m in g['meshes']}
def get(name):
    pr=meshes[name]['primitives'][0]; a=pr['attributes']
    pos=acc(a['POSITION']).astype(float); pos=np.c_[pos[:,0],-pos[:,2],pos[:,1]]  # blender
    idx=acc(pr['indices']).ravel().reshape(-1,3)
    joints=acc(a['JOINTS_0']); w=acc(a['WEIGHTS_0']).astype(float)
    # joints order root,head,eye_L,eye_R,jaw
    W=np.zeros((len(pos),5))
    for k in range(4): W[np.arange(len(pos)),joints[:,k]]+=w[:,k]
    tg={}
    for nm,t in zip(meshes[name]['extras']['targetNames'],pr.get('targets',[])):
        d=acc(t['POSITION']).astype(float); tg[nm]=np.c_[d[:,0],-d[:,2],d[:,1]]
    return pos,idx,W,tg
out={}
for name in ['Peanut','GNM_Gums','GNM_Teeth','GNM_Tongue','GNM_MouthSock']:
    pos,idx,W,tg=get(name)
    out[name]={'verts':len(pos),'bbox_mm':((pos.max(0)-pos.min(0))*1000).round(1).tolist(),
      'wmean':W.mean(0).round(4).tolist(),'wmax_jaw':float(W[:,4].max()),
      'jaw_w_gt01':int((W[:,4]>0.01).sum()),'jaw_w_mid':int(((W[:,4]>0.05)&(W[:,4]<0.95)).sum())}
    # morph displacement upper/lower halves by z median split for gums/teeth
    for k,d in tg.items():
        dn=np.linalg.norm(d,axis=1)*1000
        out[name][f'morph_{k}_mm']={'max':round(float(dn.max()),2),'mean_gt1':int((dn>1).sum())}
    if name in ('GNM_Gums','GNM_Teeth'):
        # upper = z > -0.265 (above mouth center approx), report
        for zc in [-0.26,-0.27]:
            up=pos[:,2]>zc
            out[name][f'upper_z>{zc}']={'n':int(up.sum()),
              **{k:{'max_mm':round(float(np.linalg.norm(d[up],axis=1).max()*1000),2),
                    'jaw_w_max':round(float(W[up,4].max()),3)} for k,d in tg.items()}}
print(json.dumps(out,indent=1))
# skin mouth ROI weight gradient along edges
pos,idx,W,tg=get('Peanut')
edges=np.unique(np.sort(np.vstack([idx[:,[0,1]],idx[:,[1,2]],idx[:,[2,0]]]),axis=1),axis=0)
roi=(np.abs(pos[:,0])<0.17)&(pos[:,1]<-0.18)&(pos[:,2]>-0.38)&(pos[:,2]<-0.16)
e_roi=roi[edges[:,0]]&roi[edges[:,1]]
dw=np.abs(W[edges[e_roi,0],4]-W[edges[e_roi,1],4])
el=np.linalg.norm(pos[edges[e_roi,0]]-pos[edges[e_roi,1]],axis=1)*1000
print('ROI verts',roi.sum(),'edges',e_roi.sum(),'jawW in ROI: min/max/mean',W[roi,4].min(),W[roi,4].max(),W[roi,4].mean())
print('edge |dWjaw| p50/p95/p99/max',np.percentile(dw,[50,95,99,100]).round(3),'edges dW>0.25:',(dw>0.25).sum(),' >0.5:',(dw>0.5).sum())
print('grad per mm p95/max',np.percentile(dw/np.maximum(el,0.1),[95,100]).round(3))
# jaw weight vs z in lip band front
for zlo,zhi in [(-0.22,-0.24),(-0.24,-0.26),(-0.26,-0.28),(-0.28,-0.30),(-0.30,-0.34)]:
    m=roi&(pos[:,2]<=zlo)&(pos[:,2]>zhi)
    if m.sum(): print(f'z {zlo}..{zhi} n={m.sum()} jawW mean {W[m,4].mean():.3f} p95 {np.percentile(W[m,4],95):.3f} max {W[m,4].max():.3f}')
# corner ROI tri aspect + stretch talk
def aspect(p,idx,mask):
    t=idx[mask]; a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]]
    la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
    s=(la+lb+lc)/2; area=np.sqrt(np.maximum(s*(s-la)*(s-lb)*(s-lc),1e-18))
    asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*area+1e-18)  # 1=equilateral
    return asp
corner=(np.abs(np.abs(pos[:,0])-0.115)<0.055)&(pos[:,1]<-0.22)&(pos[:,2]>-0.34)&(pos[:,2]<-0.20)
tm=corner[idx].all(1)
print('corner verts',corner.sum(),'tris',tm.sum())
for pose,coef in [('rest',{}),('talk',{'jaw_open':.6,'mouth_AA':.9}),('OO',{'mouth_OO':1,'jaw_open':.25}),('EEsmile',{'mouth_EE':1,'smile':1}),('MM',{'mouth_MM':1})]:
    p=pos.copy()
    for k,v in coef.items(): p=p+v*tg[k]
    asp=aspect(p,idx,tm)
    # edge stretch vs rest
    e=edges[corner[edges[:,0]]&corner[edges[:,1]]]
    st=np.linalg.norm(p[e[:,0]]-p[e[:,1]],axis=1)/np.maximum(np.linalg.norm(pos[e[:,0]]-pos[e[:,1]],axis=1),1e-9)
    print(pose,'aspect p50/p95/max',np.percentile(asp,[50,95,100]).round(2),'sliver>4 frac',round(float((asp>4).mean()),4),
          'edge stretch p95/max',np.percentile(st,[95,100]).round(3),'compress p5/min',np.percentile(st,[5,0]).round(3))
np.savez('/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/diag_roi.npz',roi=roi,corner=corner)
