import bpy, bmesh, numpy as np, collections, sys, json
sys.path.append('/home/hatch/workspace/god-molecule-peanut-bakefix-jan2/work')
from common import verts, keyverts, hashes, metrics, LOCKED

# args after -- : pilotR | full  output.blend
argv=sys.argv[sys.argv.index('--')+1:]
mode=argv[0]; out=argv[1]
o=bpy.data.objects['Peanut']; me=o.data
base0=verts(o)

def roi_mask(v):
    return (np.abs(v[:,0])<0.16)&(v[:,1]<-0.20)&(v[:,2]>-0.36)&(v[:,2]<-0.16)
def side_mask(v):
    if mode=='pilotR':
        return roi_mask(v)&(v[:,0]>0.055)  # right corner + right lower lip segment
    return roi_mask(v)

# ---- 1. Topology cleanup in ROI (Blender industry ops) ----
# select ROI faces on target side
import os
if os.environ.get('TOPOLOGY')=='1':
 bpy.context.view_layer.objects.active=o; o.select_set(True)
 bpy.ops.object.mode_set(mode='EDIT')
 bm=bmesh.from_edit_mesh(me)
 cent=np.array([tuple(f.calc_center_median()) for f in bm.faces])
 sel=side_mask(cent)
 for f,s in zip(bm.faces,sel): f.select=bool(s)
 bmesh.update_edit_mesh(me)
 try:
     bpy.ops.mesh.remove_doubles(threshold=0.0004)
     print('remove_doubles ok')
 except Exception as e: print('remove_doubles fail',e)
 try:
     bpy.ops.mesh.dissolve_degenerate(threshold=0.0002)
     print('dissolve_degenerate ok')
 except Exception as e: print('dissolve fail',e)
 try:
     bpy.ops.mesh.tris_convert_to_quads(face_threshold=0.35, shape_threshold=0.35)
     print('tris_to_quads ok')
 except Exception as e: print('quads fail',e)
 bpy.ops.object.mode_set(mode='OBJECT')
print('verts after topology',len(me.vertices),'polys',len(me.polygons))

base=verts(o)
roi=np.where(roi_mask(base))[0]; roiset=set(roi.tolist())
adj=collections.defaultdict(set); edges=set()
for p in me.polygons:
    vs=list(p.vertices)
    for i in range(len(vs)):
        a,b=vs[i],vs[(i+1)%len(vs)]; edges.add(tuple(sorted((a,b))))
        adj[a].add(b); adj[b].add(a)

# ---- 2. Dent correction: move dent-box verts toward Laplacian-smoothed surface ----
# pinned: mustache band (z>-0.218 and y<-0.30), outside ROI, aperture boundary handled separately
sm=base.copy()
pinned=np.ones(len(base),bool); pinned[roi]=False
mustache=(base[:,2]>-0.218)&(base[:,1]<-0.28)&(np.abs(base[:,0])<0.15)
pinned|=mustache
for _ in range(60):
    new=sm.copy()
    for i in roi:
        if pinned[i]: continue
        nb=[j for j in adj[i]]
        if nb: new[i]=sm[i]*0.45+sm[nb].mean(0)*0.55
    sm=new
corr=np.zeros_like(base)
def falloff(x,lo,hi):
    return np.clip((x-lo)/(hi-lo),0,1)
for side in ([1] if mode=='pilotR' else [1,-1]):
    x=base[:,0]*side
    w=falloff(x,0.075,0.10)*(1-falloff(x,0.125,0.145))
    w*=falloff(base[:,2],-0.265,-0.25)*(1-falloff(base[:,2],-0.228,-0.215))
    w*=falloff(-base[:,1],0.26,0.31)
    d=(sm-base)*w[:,None]*0.85
    n=np.linalg.norm(d,axis=1); cap=0.002
    d[n>cap]*=(cap/n[n>cap])[:,None]
    corr+=d
for _ in range(10):
    nc=corr.copy()
    for i in roi:
        nb=list(adj[i])
        if nb: nc[i]=corr[i]*0.5+corr[nb].mean(0)*0.5
    corr=nc
print('dent corr verts>0.5mm',int((np.linalg.norm(corr,axis=1)>0.0005).sum()),'max mm',round(float(np.linalg.norm(corr,axis=1).max()*1000),2))

# ---- 3. Aperture loop relax (boundary verts, top+bottom lip edge) ----
ecount=collections.Counter(edges)
# recount with multiplicity
ecount=collections.Counter()
for p in me.polygons:
    vs=list(p.vertices)
    for i in range(len(vs)): ecount[tuple(sorted((vs[i],vs[(i+1)%len(vs)])))]+=1
boundary=[e for e,c in ecount.items() if c==1]
badj=collections.defaultdict(set)
for a,b in boundary: badj[a].add(b); badj[b].add(a)
ap=np.array([i for i in badj if abs(base[i,0])<0.14 and base[i,1]<-0.26 and -0.34<base[i,2]<-0.18])
if mode=='pilotR': ap=np.array([i for i in ap if base[i,0]>0.0])
acorr=np.zeros_like(base)
pos=base+corr
for _ in range(8):
    new=pos.copy()
    for i in ap:
        nb=[j for j in badj[i] if j in set(ap.tolist())]
        if len(nb)>=2: new[i]=pos[i]*0.55+pos[nb].mean(0)*0.45
    pos=new
acorr=pos-(base+corr)
n=np.linalg.norm(acorr,axis=1); cap=0.0
acorr[n>cap]*=(cap/n[n>cap])[:,None]
corr+=acorr
print('aperture verts',len(ap),'relax max mm',round(float(np.linalg.norm(acorr,axis=1).max()*1000),2))

# ---- 4. Apply correction to basis + every shape key (talk follows, no new tears) ----
me.vertices.foreach_set('co',(base+corr).ravel())
if me.shape_keys:
    for k in me.shape_keys.key_blocks[1:]:
        kv=keyverts(o,k); k.data.foreach_set('co',(kv+corr).ravel())
me.update()

# ---- 5. Delta repair: smooth talk-key deltas in ROI (jumps down) ----
base2=verts(o)
import os as _os
target_keys=[] if _os.environ.get('DELTA')!='1' else ['jaw_open','mouth_AA','mouth_OO','mouth_EE','mouth_OH']
for kname in target_keys:
    k=me.shape_keys.key_blocks.get(kname)
    if not k: continue
    kv=keyverts(o,k); delta=kv-base2; dsm=delta.copy()
    for _ in range(12):
        new=dsm.copy()
        for i in roi:
            if pinned[i]: continue
            if mode=='pilotR' and base2[i,0]<0.03: continue
            nb=list(adj[i])
            if nb: new[i]=dsm[i]*0.5+dsm[nb].mean(0)*0.5
        dsm=new
    blend=np.zeros(len(base2)); blend[roi]=0.55; blend[pinned]=0
    if mode=='pilotR': blend[base2[:,0]<0.03]=0
    k.data.foreach_set('co',(base2+delta*(1-blend[:,None])+dsm*blend[:,None]).ravel())
me.update()
print('HASHES_AFTER',json.dumps(hashes()))
metrics('after-'+mode)
bpy.ops.wm.save_as_mainfile(filepath=out)
print('saved',out)
