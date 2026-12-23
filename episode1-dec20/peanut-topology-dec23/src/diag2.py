import numpy as np
from scipy.spatial import cKDTree
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
d=np.load(f'{OUT}/extract.npz'); z=np.load(f'{OUT}/diag_weld.npz')
pos=d['Peanut_basis'].astype(float); tris=d['Peanut_tris']; inv=z['inv']; lab=z['lab']
n=inv.max()+1; cnt=np.bincount(inv)
wpos=np.zeros((n,3)); np.add.at(wpos,inv,pos); wpos/=cnt[:,None]
wt=inv[tris]
# boundary loops per component
for ci in [0,1,2,3]:
    t=wt[lab[wt[:,0]]==ci]
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); es=np.sort(e,axis=1)
    eu,ec=np.unique(es,axis=0,return_counts=True)
    print('comp',ci,'verts',(lab==ci).sum(),'tris',len(t),'boundary',(ec==1).sum(),'nonman',(ec>2).sum())
main=np.flatnonzero(lab==0); tree=cKDTree(wpos[main])
for ci in [1,2,3]:
    idx=np.flatnonzero(lab==ci); dist,near=tree.query(wpos[idx])
    print(f'comp{ci} dist to main verts mm p10/p50/p90/max',np.percentile(dist*1000,[10,50,90,100]).round(2),'frac<1mm',(dist<0.001).mean().round(3),'<3mm',(dist<0.003).mean().round(3))
    # delta diff vs nearest main for mouth keys (averaged welded deltas)
    for key in ['mouth_AA','mouth_OO','jaw_open']:
        delta=d[f'Peanut_delta_{key}'].astype(float)
        wd=np.zeros((n,3)); np.add.at(wd,inv,delta); wd/=cnt[:,None]
        dd=np.linalg.norm(wd[idx]-wd[main[near]],axis=1)*1000
        print(' ',key,'delta diff vs nearest main mm p50/p95/max',np.percentile(dd,[50,95,100]).round(2))
    # jaw weight
    w=d['Peanut_w_jaw'].astype(float); ww=np.bincount(inv,weights=w)/cnt
    print('  jawW mean',ww[idx].mean().round(3),'nearest main mean',ww[main[near]].mean().round(3))
# main boundary loops: trace
t=wt[lab[wt[:,0]]==0]
e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]])
# directed boundary: edge whose reverse absent
eset=set(map(tuple,e.tolist()))
bdir=[(a,b) for a,b in e.tolist() if (b,a) not in eset]
print('main directed boundary edges',len(bdir))
from collections import defaultdict
nxt=defaultdict(list)
for a,b in bdir: nxt[a].append(b)
visited=set(); loops=[]
for a,b in bdir:
    if (a,b) in visited: continue
    loop=[a]; cur=a
    while True:
        cand=[x for x in nxt[cur] if (cur,x) not in visited]
        if not cand: break
        nb=cand[0]; visited.add((cur,nb)); loop.append(nb); cur=nb
        if cur==loop[0]: break
        if len(loop)>5000: break
    loops.append(loop)
loops.sort(key=len,reverse=True)
print('boundary loops',len(loops),'sizes',[len(l) for l in loops[:20]])
for i,l in enumerate(loops[:12]):
    p=wpos[np.array(l[:-1] if l[0]==l[-1] else l)]
    per=np.linalg.norm(np.diff(np.vstack([p,p[:1]]),axis=0),axis=1).sum()*1000
    print(f' loop{i} n={len(l)} perim_mm={per:.0f} centroid={p.mean(0).round(3)} bbox_mm={((p.max(0)-p.min(0))*1000).round(0)}')
