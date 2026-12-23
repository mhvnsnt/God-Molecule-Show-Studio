import bpy, numpy as np, json, os
OUT='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23'
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-mouth-dec23/rig/peanut_mouth_rig.blend')
def get_co(obj,kb=None):
    me=obj.data; n=len(me.vertices); src=me.shape_keys.key_blocks[kb].data if (kb and me.shape_keys) else me.vertices
    co=np.empty(n*3,np.float32); src.foreach_get('co',co); return co.reshape(n,3).astype(float)
data={}; meta={}
for name in ['Peanut','GNM_Gums','GNM_Teeth','GNM_Tongue','GNM_MouthSock','GNM_Eye_L','GNM_Eye_R']:
    o=bpy.data.objects[name]; me=o.data
    me.calc_loop_triangles()
    tris=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',tris)
    data[f'{name}_basis']=get_co(o,'Basis'); data[f'{name}_tris']=tris.reshape(-1,3)
    keys=[kb.name for kb in me.shape_keys.key_blocks] if me.shape_keys else []
    for k in keys:
        if k!='Basis': data[f'{name}_delta_{k}']=get_co(o,k)-data[f'{name}_basis']
    W={}
    for g in o.vertex_groups:
        w=np.zeros(len(me.vertices))
        for v in me.vertices:
            for ge in v.groups:
                if ge.group==g.index: w[v.index]=ge.weight
        W[g.name]=w
    for gn,w in W.items(): data[f'{name}_w_{gn}']=w
    meta[name]={'verts':len(me.vertices),'keys':keys,'groups':list(W.keys()),
                'matrix_world':np.array(o.matrix_world).tolist(),'parent':o.parent.name if o.parent else None}
    print(name,meta[name]['verts'],keys,list(W.keys()))
ao=bpy.data.objects['PeanutRig']
meta['props']={k:float(ao[k]) for k in ao.keys() if isinstance(ao[k],float)}
meta['objects']=[o.name for o in bpy.data.objects]
np.savez_compressed(f'{OUT}/extract.npz',**data)
json.dump(meta,open(f'{OUT}/extract_meta.json','w'),indent=1)
print('EXTRACT DONE')
