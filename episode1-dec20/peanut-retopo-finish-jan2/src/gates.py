import bpy, numpy as np, json, os
from collections import Counter,defaultdict
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_finish.blend')
o=bpy.data.objects['Peanut']; me=o.data
deg=Counter(len(p.vertices) for p in me.polygons)
cnt=defaultdict(int)
for p in me.polygons:
    vs=list(p.vertices)
    for a,b in zip(vs,vs[1:]+vs[:1]): cnt[tuple(sorted((a,b)))]+=1
basis=np.empty(len(me.vertices)*3,np.float32); me.shape_keys.key_blocks['Basis'].data.foreach_get('co',basis); basis=basis.reshape(-1,3)
edges=np.array(list(cnt.keys()))
def elen(pts): return np.linalg.norm(pts[edges[:,0]]-pts[edges[:,1]],axis=1)
def stretch(vals):
    pts=basis.copy()
    for name,w in vals.items():
        v=np.empty(len(me.vertices)*3,np.float32); me.shape_keys.key_blocks[name].data.foreach_get('co',v)
        pts+=w*(v.reshape(-1,3)-basis)
    r=elen(pts)/np.maximum(elen(basis),1e-9)
    return dict(p95=float(np.percentile(r,95)),max=float(r.max()),gt5=int((r>5).sum()))
sums=np.array([sum(g.weight for g in v.groups) for v in me.vertices])
ngroups=np.array([len([g for g in v.groups if g.weight>0.001]) for v in me.vertices])
gates=dict(verts=len(me.vertices),polys=len(me.polygons),face_degrees={str(k):v for k,v in deg.items()},
 quad_pct=round(100*deg.get(4,0)/len(me.polygons),2),
 boundary_edges=sum(1 for c in cnt.values() if c==1),nonmanifold_edges=sum(1 for c in cnt.values() if c>2),
 keys=len(me.shape_keys.key_blocks),drivers=len(me.shape_keys.animation_data.drivers),
 stretch_talk=stretch({'jaw_open':0.7,'mouth_AA':0.8}),stretch_OO=stretch({'jaw_open':0.3,'mouth_OO':1.0}),
 stretch_EE=stretch({'mouth_EE':1.0}),
 weight_sum_min=float(sums.min()),weight_sum_max=float(sums.max()),max_groups=int(ngroups.max()),
 bake_px=[4096,4096])
print('GATES',json.dumps(gates))
json.dump(gates,open('gates_finish.json','w'),indent=2)
for k in me.shape_keys.key_blocks: k.value=0
bpy.ops.export_scene.gltf(filepath=os.path.abspath('peanut_retopo_finish.glb'),export_format='GLB',export_apply=False,export_morph=True,export_skins=True)
print('GLB DONE')
