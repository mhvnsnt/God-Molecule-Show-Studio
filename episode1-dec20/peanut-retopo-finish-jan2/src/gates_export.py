import bpy, numpy as np, os, json
from collections import Counter,defaultdict
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_final.blend')
o=bpy.data.objects['Peanut']; me=o.data
deg=Counter(len(p.vertices) for p in me.polygons)
count=defaultdict(int)
for p in me.polygons:
 vs=list(p.vertices)
 for a,b in zip(vs,vs[1:]+vs[:1]): count[tuple(sorted((a,b)))]+=1
boundary=sum(1 for c in count.values() if c==1); nonman=sum(1 for c in count.values() if c>2)
# stretch talk: basis vs jaw+AA evaluated approx key combo
basis=np.empty(len(me.vertices)*3,np.float32); me.shape_keys.key_blocks['Basis'].data.foreach_get('co',basis); basis=basis.reshape(-1,3)
talk=basis.copy()
for name,w in [('jaw_open',0.7),('mouth_AA',0.8)]:
 v=np.empty(len(me.vertices)*3,np.float32); me.shape_keys.key_blocks[name].data.foreach_get('co',v); talk+=w*(v.reshape(-1,3)-basis)
edges=np.array(list(count.keys()))
def elen(pts): return np.linalg.norm(pts[edges[:,0]]-pts[edges[:,1]],axis=1)
ratio=elen(talk)/np.maximum(elen(basis),1e-9)
# weights
sums=[]
for v in me.vertices: sums.append(sum(g.weight for g in v.groups))
gates=dict(verts=len(me.vertices),polys=len(me.polygons),face_degrees={str(k):v for k,v in deg.items()},boundary_edges=boundary,nonmanifold_edges=nonman,
 stretch_talk_p95=float(np.percentile(ratio,95)),stretch_talk_max=float(ratio.max()),stretch_gt5=int((ratio>5).sum()),
 weight_sum_min=float(np.min(sums)),weight_sum_max=float(np.max(sums)),keys=len(me.shape_keys.key_blocks))
print('GATES',json.dumps(gates))
open('gates.json','w').write(json.dumps(gates,indent=2))
for k in me.shape_keys.key_blocks: k.value=0
bpy.ops.export_scene.gltf(filepath=os.path.abspath('peanut_retopo_final.glb'),export_format='GLB',export_apply=False,export_morph=True,export_skins=True)
print('GLB DONE')
