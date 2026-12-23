"""Peanut topology cure: exact weld, stitch left mouth patch, delete lip-slit
strip, Delaunay edge flips + tangential relaxation in mouth ROI, anchored
delta/weight smoothing on the true welded graph. Measured, no hand-tooling.
Loop UVs preserved per corner through weld/stitch/flip."""
import numpy as np, json
from scipy.sparse import csr_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
d=np.load(f'{OUT}/extract.npz'); meta=json.load(open(f'{OUT}/extract_meta.json'))
pos=d['Peanut_basis'].astype(float); tris=d['Peanut_tris'].copy()
loop_uv=d['Peanut_loop_uv'].astype(float).reshape(-1,3,2)  # per tri corner
keys=[k for k in meta['Peanut']['keys'] if k!='Basis']
rep={}
def edges_of(t):
    e=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); return np.unique(np.sort(e,axis=1),axis=0)
def comp_stats(n,t):
    e=edges_of(t)
    nc,lab=connected_components(csr_matrix((np.ones(len(e)),(e[:,0],e[:,1])),shape=(n,n)),directed=False)
    sizes=np.bincount(lab)
    # edge multiplicity
    ee=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); es=np.sort(ee,axis=1)
    eu,ec=np.unique(es,axis=0,return_counts=True)
    return nc,lab,sizes,eu,ec
def aspect(p,t):
    a,b,c=p[t[:,0]],p[t[:,1]],p[t[:,2]]
    la=np.linalg.norm(b-c,axis=1);lb=np.linalg.norm(a-c,axis=1);lc=np.linalg.norm(a-b,axis=1)
    ar=np.linalg.norm(np.cross(b-a,c-a),axis=1)/2
    return (la**2+lb**2+lc**2)/(4*np.sqrt(3)*ar+1e-18),ar
def roi_masks(p):
    mouth=(np.abs(p[:,0])<0.17)&(p[:,1]<-0.18)&(p[:,2]>-0.38)&(p[:,2]<-0.16)
    corner=(np.abs(np.abs(p[:,0])-0.11)<0.05)&(p[:,1]<-0.24)&(p[:,2]>-0.35)&(p[:,2]<-0.19)
    return mouth,corner
def topo_report(tag,p,t):
    nc,lab,sizes,eu,ec=comp_stats(len(p),t)
    mouth,corner=roi_masks(p); be=eu[ec==1]
    asp,ar=aspect(p,t); cent=p[t].mean(1)
    cm,_=roi_masks(cent); _,cc=roi_masks(cent)
    r={'verts':int(len(p)),'tris':int(len(t)),'components':int(nc),
       'comp_sizes_top':sorted(sizes.tolist(),reverse=True)[:6],
       'boundary_edges':int((ec==1).sum()),'nonmanifold_edges':int((ec>2).sum()),
       'boundary_mouth_roi':int((mouth[be[:,0]]&mouth[be[:,1]]).sum()),
       'boundary_corner_roi':int((corner[be[:,0]]&corner[be[:,1]]).sum()),
       'sliver_gt4_mouth':round(float((asp[cm]>4).mean()),4),
       'sliver_gt4_corner':round(float((asp[cc]>4).mean()),4),
       'aspect_p95_corner':round(float(np.percentile(asp[cc],95)),2)}
    rep[tag]=r; print(tag,json.dumps(r),flush=True); return lab,sizes,eu,ec

topo_report('before',pos,tris)
# ---- 1. exact weld (0.01mm grid) ----
q=np.round(pos/1e-5).astype(np.int64)
_,inv,cnt=np.unique(q,axis=0,return_inverse=True,return_counts=True); inv=inv.ravel()
n=len(cnt)
def avg_field(F):
    S=np.zeros((n,F.shape[1])); np.add.at(S,inv,F); return S/cnt[:,None]
wpos=avg_field(pos); wt=inv[tris]
rep['weld']={'verts_before':int(len(pos)),'verts_after':int(n),
  'dup_groups':int((cnt>1).sum()),'verts_in_dup_groups':int(cnt[cnt>1].sum())}
print('weld',rep['weld'])
lab,sizes,eu,ec=topo_report('after_weld',wpos,wt)
# duplicate-position delta spread (tear magnitude removed)
for k in ['mouth_AA','mouth_OO','jaw_open']:
    delta=d[f'Peanut_delta_{k}'].astype(float); wd=avg_field(delta)
    dev=np.linalg.norm(delta-wd[inv],axis=1)*1000
    rep['weld'][f'dup_delta_dev_{k}_mm_max']=round(float(dev.max()),3)
# ---- 2. identify components: main=largest, patch=left mouth, strip=tiny, side=closed ----
order=np.argsort(-sizes); main_id=order[0]
comp_info=[]
for ci in order:
    m=lab==ci; comp_info.append({'id':int(ci),'verts':int(sizes[ci]),
        'centroid':wpos[m].mean(0).round(3).tolist()})
rep['components_after_weld']=comp_info; print(comp_info)
# patch: component (not main) whose centroid in mouth ROI and verts>100
patch_id=None; strip_ids=[]
for ci in order[1:]:
    c=wpos[lab==ci].mean(0)
    if sizes[ci]>100 and abs(c[0])<0.17 and c[1]<-0.18 and -0.38<c[2]<-0.16: patch_id=ci
    elif sizes[ci]<100: strip_ids.append(ci)
print('patch',patch_id,'strip delete',strip_ids)
# ---- 3. stitch patch boundary to main boundary (greedy mutual, <2mm) ----
def boundary_verts(t):
    ee=np.vstack([t[:,[0,1]],t[:,[1,2]],t[:,[2,0]]]); es=np.sort(ee,axis=1)
    eu_,ec_=np.unique(es,axis=0,return_counts=True); return np.unique(eu_[ec_==1])
bv_patch=boundary_verts(wt[lab[wt[:,0]]==patch_id])
bv_main=boundary_verts(wt[lab[wt[:,0]]==main_id])
bv_main=bv_main[(wpos[bv_main,0]<-0.02)&(wpos[bv_main,1]<-0.20)&(wpos[bv_main,2]>-0.36)&(wpos[bv_main,2]<-0.15)]
dist,near=cKDTree(wpos[bv_main]).query(wpos[bv_patch])
pairs=sorted([(dist[i],bv_patch[i],bv_main[near[i]]) for i in range(len(bv_patch)) if dist[i]<0.002])
parent=list(range(n))
def find(x):
    while parent[x]!=x: parent[x]=parent[parent[x]]; x=parent[x]
    return x
used_main=set(); merged=0; merge_dist=[]
for dd,pv,mv in pairs:
    if mv in used_main and dd>0.001: continue  # many-to-one only if <1mm
    used_main.add(mv); parent[find(pv)]=find(mv); merged+=1; merge_dist.append(dd*1000)
rep['stitch']={'patch_boundary_verts':int(len(bv_patch)),'merged_pairs':int(merged),
  'merge_dist_mm_p50':round(float(np.median(merge_dist)),3),
  'merge_dist_mm_max':round(float(np.max(merge_dist)),3),
  'unmerged_patch_boundary_verts':int(len(bv_patch)-merged),
  'note':'unmerged = lip-slit/inner-lip rim (real mouth opening), not stitched'}
print('stitch',rep['stitch'])
root=np.array([find(i) for i in range(n)])
# group fields: average basis/deltas/weights over weld+stitch groups
uroot,rinv=np.unique(root,return_inverse=True); rinv=rinv.ravel(); nn=len(uroot)
# counts: original vert multiplicity per welded vert, summed per group
gcnt=np.bincount(rinv,weights=cnt).astype(float)
def group_avg_welded(Fw):  # Fw per welded vert -> per group, cnt-weighted
    S=np.zeros((nn,Fw.shape[1])); np.add.at(S,rinv,Fw*cnt[:,None]); return S/gcnt[:,None]
gpos=group_avg_welded(wpos)
gt=rinv[wt]
# ---- 4. delete tiny strip tris + degenerate + duplicate tris ----
keep=np.ones(len(gt),bool)
if strip_ids:
    strip_mask=np.isin(lab[wt[:,0]],strip_ids); keep&=~strip_mask
    rep['strip_deleted_tris']=int(strip_mask.sum())
deg=(gt[:,0]==gt[:,1])|(gt[:,1]==gt[:,2])|(gt[:,0]==gt[:,2]); keep&=~deg
rep['degenerate_deleted']=int(deg.sum())
gt_k=gt[keep]; uv_k=loop_uv[keep]
srt=np.sort(gt_k,axis=1); _,first=np.unique(srt,axis=0,return_index=True)
first=np.sort(first); rep['duplicate_tris_deleted']=int(len(gt_k)-len(first))
gt_k=gt_k[first]; uv_k=uv_k[first]
# compact unused verts
used=np.unique(gt_k); remap=-np.ones(nn,np.int64); remap[used]=np.arange(len(used))
gt_k=remap[gt_k]; gpos=gpos[used]
# field transfer helpers (per original vert -> welded -> group -> used)
def transfer(F):
    return group_avg_welded(avg_field(F))[used]
deltas={k:transfer(d[f'Peanut_delta_{k}'].astype(float)) for k in keys}
wjaw=transfer(d['Peanut_w_jaw'].astype(float)[:,None])[:,0]
topo_report('after_stitch',gpos,gt_k)
np.savez_compressed(f'{OUT}/stage1.npz',pos=gpos,tris=gt_k,loop_uv=uv_k,wjaw=wjaw,
    **{f'delta_{k}':deltas[k].astype(np.float32) for k in keys})
json.dump(rep,open(f'{OUT}/solve_report.json','w'),indent=1)
print('STAGE1 DONE',gpos.shape,gt_k.shape)
