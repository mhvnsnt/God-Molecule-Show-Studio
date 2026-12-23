"""Mouth seal skirt: inward ring from every mouth boundary loop (aperture +
inner cheek rims), deltas/weights/UV copied from rim verts so skirt moves
exactly with skin in every pose. Closes corner black holes vs sock gap."""
import numpy as np, json
from collections import defaultdict
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
s=np.load(f'{OUT}/solve.npz'); rep=json.load(open(f'{OUT}/solve_report.json'))
pos=s['pos'].astype(float); tris=s['tris'].copy(); loop_uv=s['loop_uv'].astype(float)
wjaw=s['wjaw'].astype(float); keys=[k[6:] for k in s.files if k.startswith('delta_')]
deltas={k:s[f'delta_{k}'].astype(float) for k in keys}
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
loops.sort(key=len,reverse=True)
# per-vert median UV
uv_vert=np.zeros((len(pos),2)); lv=tris.ravel(); uvf=loop_uv.reshape(-1,2)
order=np.argsort(lv); lvs=lv[order]; uvs=uvf[order]
bounds=np.searchsorted(lvs,np.arange(len(pos)+1))
for i in range(len(pos)):
    seg=uvs[bounds[i]:bounds[i+1]]
    if len(seg): uv_vert[i]=np.median(seg,axis=0)
C=np.array([0,-0.08,-0.27])
new_pos=[]; new_w=[]; new_uv=[]; new_tris=[]
new_deltas={k:[] for k in keys}
skirt_loops=[]
for li,loop in enumerate(loops):
    verts=loop[:-1] if len(loop)>1 and loop[0]==loop[-1] else loop
    if len(verts)<8: continue
    p=pos[verts]; cen=p.mean(0)
    # mouth loops only: centroid front, z in mouth band, not eyes
    if not (cen[1]<-0.24 and -0.36<cen[2]<-0.16 and abs(cen[0])<0.16): continue
    # skip tiny dense zigzag clusters (bbox <8mm): skirt would fold; holefill territory
    if (p.max(0)-p.min(0)).max()<0.008: 
        print('skip tiny loop',li,len(verts),cen.round(3)); continue
    ring_start=len(pos)+len(new_pos)
    for v in verts:
        dirv=C-pos[v]; dirv/=np.linalg.norm(dirv)
        t=np.clip((abs(pos[v,0])-0.05)/0.06,0,1); depth=0.018+0.022*t*t*(3-2*t)
        new_pos.append(pos[v]+dirv*depth); new_w.append(wjaw[v]); new_uv.append(uv_vert[v])
        for k in keys: new_deltas[k].append(deltas[k][v])
    n=len(verts)
    for i in range(n):
        v0,v1=verts[i],verts[(i+1)%n]
        r0,r1=ring_start+i,ring_start+(i+1)%n
        new_tris.append([v1,v0,r0]); new_tris.append([v1,r0,r1])
    skirt_loops.append({'loop':li,'n':n,'centroid':cen.round(3).tolist()})
    print('skirt loop',li,'n',n,'centroid',cen.round(3))
new_pos=np.array(new_pos); new_tris=np.array(new_tris)
# loop UV for skirt tris: rim verts uv_vert, ring verts their uv
all_uv_vert=np.vstack([uv_vert,np.array(new_uv)])
skirt_uv=all_uv_vert[new_tris]
pos2=np.vstack([pos,new_pos]); tris2=np.vstack([tris,new_tris])
loop_uv2=np.vstack([loop_uv,skirt_uv]); wjaw2=np.r_[wjaw,np.array(new_w)]
deltas2={k:np.vstack([deltas[k],np.array(new_deltas[k])]) for k in keys}
rep['seal_skirt']={'loops':skirt_loops,'verts_added':int(len(new_pos)),'tris_added':int(len(new_tris)),
  'depth_mm':'18 center lip -> 40 corner, toward mouth interior (0,-0.08,-0.27)',
  'deltas_weights_uv':'copied from rim verts (moves exactly with skin)'}
# stats
ee=np.vstack([tris2[:,[0,1]],tris2[:,[1,2]],tris2[:,[2,0]]]); es=np.sort(ee,axis=1)
eu,ec=np.unique(es,axis=0,return_counts=True); be=eu[ec==1]
def mouth_mask(p): return (np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
def corner_mask(p): return (np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
print('verts',len(pos2),'tris',len(tris2),'boundary',int((ec==1).sum()),
      'boundary_mouth',int((mouth_mask(pos2)[be[:,0]]&mouth_mask(pos2)[be[:,1]]).sum()),
      'boundary_corner',int((corner_mask(pos2)[be[:,0]]&corner_mask(pos2)[be[:,1]]).sum()),
      'nonmanifold',int((ec>2).sum()))
rep['final_topology'].update({'verts':int(len(pos2)),'tris':int(len(tris2)),
  'boundary_edges':int((ec==1).sum()),'nonmanifold_edges':int((ec>2).sum()),
  'boundary_mouth':int((mouth_mask(pos2)[be[:,0]]&mouth_mask(pos2)[be[:,1]]).sum()),
  'boundary_corner':int((corner_mask(pos2)[be[:,0]]&corner_mask(pos2)[be[:,1]]).sum())})
np.savez_compressed(f'{OUT}/solve.npz',pos=pos2,tris=tris2,loop_uv=loop_uv2,wjaw=wjaw2,
    **{f'delta_{k}':deltas2[k].astype(np.float32) for k in keys})
json.dump(rep,open(f'{OUT}/solve_report.json','w'),indent=1)
print('SKIRT DONE')
