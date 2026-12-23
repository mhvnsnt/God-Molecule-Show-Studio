"""Repair flip-pass artifacts: duplicate tris, mouth nonmanifold, tiny
isolated component from nonmanifold cleanup. Measured, reported."""
import numpy as np, json
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
s=np.load(f'{OUT}/solve.npz'); rep=json.load(open(f'{OUT}/solve_report.json'))
pos=s['pos'].astype(float); tris=s['tris'].copy(); loop_uv=s['loop_uv'].astype(float)
wjaw=s['wjaw'].astype(float); keys=[k[6:] for k in s.files if k.startswith('delta_')]
deltas={k:s[f'delta_{k}'].astype(float) for k in keys}
def edges_mult(t):
    ee=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); es=np.sort(ee,axis=1)
    eu,ec=np.unique(es,axis=0,return_counts=True); return eu,ec
def mouth_mask(p): return (np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
def corner_mask(p): return (np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
def stats(tag):
    eu,ec=edges_mult(tris); be=eu[ec==1]
    a,b,c=pos[tris[:,0]],pos[tris[:,1]],pos[tris[:,2]]
    la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18); cent=pos[tris].mean(1)
    mm,cm=mouth_mask(cent),corner_mask(cent)
    e=np.unique(np.sort(np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]),axis=1),axis=0)
    nc,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
    sizes=sorted(np.bincount(lab).tolist(),reverse=True)
    r={'verts':int(len(pos)),'tris':int(len(tris)),'components':int(nc),'comp_sizes':sizes[:6],
      'boundary_edges':int((ec==1).sum()),'nonmanifold_edges':int((ec>2).sum()),
      'nonmanifold_mouth':int(((ec>2)&mouth_mask(pos)[eu[:,0]]&mouth_mask(pos)[eu[:,1]]).sum()),
      'boundary_mouth':int((mouth_mask(pos)[be[:,0]]&mouth_mask(pos)[be[:,1]]).sum()),
      'boundary_corner':int((corner_mask(pos)[be[:,0]]&corner_mask(pos)[be[:,1]]).sum()),
      'sliver_mouth':round(float((asp[mm]>4).mean()),4),'sliver_corner':round(float((asp[cm]>4).mean()),4),
      'aspect_p95_corner':round(float(np.percentile(asp[cm],95)),2)}
    rep[tag]=r; print(tag,json.dumps(r),flush=True); return lab
lab=stats('repair_start')
# duplicate tris
srt=np.sort(tris,axis=1); _,first=np.unique(srt,axis=0,return_index=True); first=np.sort(first)
rep['repair_duplicate_tris_removed']=int(len(tris)-len(first))
tris=tris[first]; loop_uv=loop_uv[first]
print('dup removed',rep['repair_duplicate_tris_removed'])
# mouth nonmanifold: remove smallest-area sharing tri, iterate
removed=0
for _ in range(60):
    eu,ec=edges_mult(tris); nm=eu[ec>2]
    if len(nm)==0: break
    mid=(pos[nm[:,0]]+pos[nm[:,1]])/2
    sel=[i for i in range(len(nm)) if mouth_mask(mid[i:i+1])[0]]
    if not sel: break
    e=nm[sel[0]]
    sharing=np.flatnonzero(((tris==e[0]).any(1))&((tris==e[1]).any(1)))
    a,b,c=pos[tris[:,0]],pos[tris[:,1]],pos[tris[:,2]]
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    victim=sharing[np.argmin(ar[sharing])]
    keep=np.ones(len(tris),bool); keep[victim]=False
    tris=tris[keep]; loop_uv=loop_uv[keep]; removed+=1
rep['repair_nonmanifold_mouth_tris_removed']=removed
print('nonmanifold mouth removed',removed)
lab=stats('repair_after_nonmanifold')
# tiny components (<100 verts) delete tris
sizes=np.bincount(lab); tiny=[i for i in range(len(sizes)) if sizes[i]<100]
if tiny:
    info=[{'id':int(i),'verts':int(sizes[i]),'centroid':pos[lab==i].mean(0).round(3).tolist()} for i in tiny]
    rep['repair_tiny_components_deleted']=info; print('tiny comps',info)
    keep=~np.isin(lab[tris[:,0]],tiny); tris=tris[keep]; loop_uv=loop_uv[keep]
# compact unused verts
used=np.unique(tris); remap=-np.ones(len(pos),np.int64); remap[used]=np.arange(len(used))
tris=remap[tris]; pos=pos[used]; wjaw=wjaw[used]
deltas={k:v[used] for k,v in deltas.items()}
stats('final_topology')
# boundary loops summary (main component)
ee=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
eset=set(map(tuple,ee.tolist()))
bdir=[(a,b) for a,b in ee.tolist() if (b,a) not in eset]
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
        if cur==loop[0] or len(loop)>5000: break
    loops.append(loop)
loops.sort(key=len,reverse=True)
rep['boundary_loops_final']=[]
for l in loops[:10]:
    p=pos[np.array(l[:-1] if l[0]==l[-1] else l)]
    rep['boundary_loops_final'].append({'n':len(l),'centroid':p.mean(0).round(3).tolist(),
        'bbox_mm':((p.max(0)-p.min(0))*1000).round(0).tolist()})
print('boundary loops',json.dumps(rep['boundary_loops_final']))
np.savez_compressed(f'{OUT}/solve.npz',pos=pos,tris=tris,loop_uv=loop_uv,wjaw=wjaw,
    **{f'delta_{k}':deltas[k].astype(np.float32) for k in keys})
json.dump(rep,open(f'{OUT}/solve_report.json','w'),indent=1)
print('REPAIR DONE')
