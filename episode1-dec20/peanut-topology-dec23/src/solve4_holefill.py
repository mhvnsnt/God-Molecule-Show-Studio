"""Fill small boundary loops in mouth ROI (holes from duplicate/nonmanifold
cleanup) by ear clipping in loop plane. Large loops (mouth aperture, eye
sockets) untouched. UV per vert from existing loops (median)."""
import numpy as np, json
from collections import defaultdict
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
s=np.load(f'{OUT}/solve.npz'); rep=json.load(open(f'{OUT}/solve_report.json'))
pos=s['pos'].astype(float); tris=s['tris'].copy(); loop_uv=s['loop_uv'].astype(float)
wjaw=s['wjaw'].astype(float); keys=[k[6:] for k in s.files if k.startswith('delta_')]
deltas={k:s[f'delta_{k}'].astype(float) for k in keys}
def mouth_mask(p): return (np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
# per-vert median UV
uv_vert=np.zeros((len(pos),2))
lv=tris.ravel(); uvf=loop_uv.reshape(-1,2)
order=np.argsort(lv); lvs=lv[order]; uvs=uvf[order]
bounds=np.searchsorted(lvs,np.arange(len(pos)+1))
for i in range(len(pos)):
    seg=uvs[bounds[i]:bounds[i+1]]
    if len(seg): uv_vert[i]=np.median(seg,axis=0)
def boundary_loops(tris):
    ee=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]])
    eset=set(map(tuple,ee.tolist()))
    bdir=[(a,b) for a,b in ee.tolist() if (b,a) not in eset]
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
    return loops
loops=boundary_loops(tris)
print('loops',sorted([len(l) for l in loops],reverse=True)[:20])
new_tris=[]; filled=[]
for loop in loops:
    verts=loop[:-1] if len(loop)>1 and loop[0]==loop[-1] else loop
    if len(verts)<3 or len(verts)>30: continue
    p=pos[verts]
    if not mouth_mask(p).all(): continue
    per=np.linalg.norm(np.diff(np.vstack([p,p[:1]]),axis=0),axis=1).sum()
    if per>0.035 or (p.max(0)-p.min(0)).max()>0.025: continue
    # ear clip: project to best-fit plane (PCA), loop winding as given;
    # fill tris must reverse boundary direction: boundary edge a->b in mesh,
    # fill tri uses b->a, so triangulate reversed loop
    rev=list(reversed(verts)); pr=pos[rev]
    c=pr.mean(0); u,sv,vt=np.linalg.svd(pr-c,full_matrices=False)
    xy=(pr-c)@vt[:2].T
    # signed area
    area2=np.sum(xy[:,0]*np.roll(xy[:,1],-1)-np.roll(xy[:,0],-1)*xy[:,1])
    idx=list(range(len(rev)))
    tris_idx=[]
    def cross2(o,a,b): return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
    def in_tri(pt,a,b,cc):
        d1=cross2(a,b,pt); d2=cross2(b,cc,pt); d3=cross2(cc,a,pt)
        return d1>1e-12 and d2>1e-12 and d3>1e-12 if area2>0 else d1<-1e-12 and d2<-1e-12 and d3<-1e-12
    guard=0
    while len(idx)>3 and guard<500:
        guard+=1; clipped=False
        for i in range(len(idx)):
            i0,i1,i2=idx[i-1],idx[i],idx[(i+1)%len(idx)]
            cr=cross2(xy[i0],xy[i1],xy[i2])
            if (area2>0 and cr<=1e-12) or (area2<0 and cr>=-1e-12): continue
            if any(in_tri(xy[j],xy[i0],xy[i1],xy[i2]) for j in idx if j not in (i0,i1,i2)): continue
            tris_idx.append((i0,i1,i2)); idx.pop(i); clipped=True; break
        if not clipped: break
    if len(idx)!=3:
        print('earclip fail loop',len(verts),'centroid',p.mean(0).round(3)); continue
    tris_idx.append(tuple(idx))
    for t in tris_idx: new_tris.append([rev[t[0]],rev[t[1]],rev[t[2]]])
    filled.append({'n':len(verts),'perim_mm':round(float(per*1000),1),
                   'centroid':p.mean(0).round(3).tolist(),'fill_tris':len(tris_idx)})
print('filled loops',len(filled),'new tris',len(new_tris))
for f in filled: print(f)
if new_tris:
    nt=np.array(new_tris)
    nuv=uv_vert[nt]
    tris=np.vstack([tris,nt]); loop_uv=np.vstack([loop_uv,nuv])
rep['holefill']={'loops_filled':len(filled),'tris_added':len(new_tris),'details':filled}
# final stats
ee=np.vstack([tris[:,[0,1]],tris[:,[1,2]],tris[:,[2,0]]]); es=np.sort(ee,axis=1)
eu,ec=np.unique(es,axis=0,return_counts=True); be=eu[ec==1]
def corner_mask(p): return (np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
a,b,c=pos[tris[:,0]],pos[tris[:,1]],pos[tris[:,2]]
la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
asp=(la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18); cent=pos[tris].mean(1)
mm,cm=mouth_mask(cent),corner_mask(cent)
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
e=np.unique(es,axis=0)
nc,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(len(pos),len(pos))),directed=False)
rep['final_topology']={'verts':int(len(pos)),'tris':int(len(tris)),'components':int(nc),
  'comp_sizes':sorted(np.bincount(lab).tolist(),reverse=True)[:4],
  'boundary_edges':int((ec==1).sum()),'nonmanifold_edges':int((ec>2).sum()),
  'nonmanifold_mouth':int(((ec>2)&mouth_mask(pos)[eu[:,0]]&mouth_mask(pos)[eu[:,1]]).sum()),
  'boundary_mouth':int((mouth_mask(pos)[be[:,0]]&mouth_mask(pos)[be[:,1]]).sum()),
  'boundary_corner':int((corner_mask(pos)[be[:,0]]&corner_mask(pos)[be[:,1]]).sum()),
  'sliver_mouth':round(float((asp[mm]>4).mean()),4),'sliver_corner':round(float((asp[cm]>4).mean()),4),
  'aspect_p95_corner':round(float(np.percentile(asp[cm],95)),2)}
print('final',json.dumps(rep['final_topology']))
loops=boundary_loops(tris); loops.sort(key=len,reverse=True)
rep['boundary_loops_final']=[]
for l in loops[:10]:
    p=pos[np.array(l[:-1] if l[0]==l[-1] else l)]
    rep['boundary_loops_final'].append({'n':len(l),'centroid':p.mean(0).round(3).tolist(),
        'bbox_mm':((p.max(0)-p.min(0))*1000).round(0).tolist()})
print('loops final',json.dumps(rep['boundary_loops_final']))
np.savez_compressed(f'{OUT}/solve.npz',pos=pos,tris=tris,loop_uv=loop_uv,wjaw=wjaw,
    **{f'delta_{k}':deltas[k].astype(np.float32) for k in keys})
json.dump(rep,open(f'{OUT}/solve_report.json','w'),indent=1)
print('HOLEFILL DONE')
