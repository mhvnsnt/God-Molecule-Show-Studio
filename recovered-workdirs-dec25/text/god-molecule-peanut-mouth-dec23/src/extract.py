import bpy, numpy as np, json
OUT='/home/hatch/workspace/god-molecule-peanut-mouth-dec23'
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig/peanut_collision_rig.blend')
data={}; meta={}
for o in bpy.context.scene.objects:
    print('OBJ',o.name,o.type, 'mats',[m.name if m else None for m in o.data.materials] if o.type=='MESH' else '')
    if o.type!='MESH': continue
    me=o.data; me.calc_loop_triangles()
    n=len(me.vertices); co=np.empty(n*3,np.float32); me.vertices.foreach_get('co',co)
    data[o.name+'_basis']=co.reshape(n,3)
    tris=np.empty(len(me.loop_triangles)*3,np.int64); me.loop_triangles.foreach_get('vertices',tris)
    data[o.name+'_tris']=tris.reshape(-1,3)
    keys=[]
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            if kb.name=='Basis': continue
            kco=np.empty(n*3,np.float32); kb.data.foreach_get('co',kco)
            data[f'{o.name}_key_{kb.name}']=kco.reshape(n,3)-co.reshape(n,3)  # delta
            keys.append(kb.name)
    # jaw weight
    if 'jaw' in o.vertex_groups:
        gi=o.vertex_groups['jaw'].index; w=np.zeros(n,np.float32)
        for i,v in enumerate(me.vertices):
            for g in v.groups:
                if g.group==gi: w[i]=g.weight
        data[o.name+'_wjaw']=w
    # boundary edges
    from collections import Counter
    ec=Counter()
    for p in me.polygons:
        vs=list(p.vertices)
        for a,b in zip(vs,vs[1:]+vs[:1]): ec[tuple(sorted((a,b)))]+=1
    bnd=[e for e,c in ec.items() if c==1]
    data[o.name+'_boundary']=np.array(bnd,np.int64).reshape(-1,2)
    meta[o.name]={'verts':n,'tris':len(me.loop_triangles),'keys':keys,'boundary_edges':len(bnd),
      'bbox_min':co.reshape(n,3).min(0).tolist(),'bbox_max':co.reshape(n,3).max(0).tolist(),
      'materials':[m.name if m else None for m in me.materials],
      'modifiers':[(m.name,m.type) for m in o.modifiers],
      'parent':o.parent.name if o.parent else None}
ao=bpy.data.objects['PeanutRig']
meta['props']={k:float(ao[k]) for k in ao.keys() if isinstance(ao[k],float)}
meta['bones']=[b.name for b in ao.data.bones]
jb=ao.data.bones['jaw']; meta['jaw_head_local']=list(jb.head_local); meta['jaw_tail_local']=list(jb.tail_local)
np.savez_compressed(f'{OUT}/extract.npz',**data)
json.dump(meta,open(f'{OUT}/extract_meta.json','w'),indent=1)
print(json.dumps(meta,indent=1)[:4000])
