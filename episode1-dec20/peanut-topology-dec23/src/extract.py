import bpy, numpy as np, json
OUT='/home/hatch/workspace/god-molecule-peanut-topology-dec23'
bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-mouthclamp-dec23/rig/peanut_mouthclamp_rig.blend')
def get_co(obj,kb=None):
    me=obj.data; n=len(me.vertices); src=me.shape_keys.key_blocks[kb].data if kb else me.vertices
    co=np.empty(n*3,np.float32); src.foreach_get('co',co); return co.reshape(n,3)
data={}; meta={}
for name in ['Peanut','GNM_Gums','GNM_Teeth','GNM_Tongue','GNM_MouthSock']:
    o=bpy.data.objects[name]; me=o.data
    tris=np.empty(len(me.polygons)*3,np.int32)
    # polys are tris; loop_start sequential
    loops=np.empty(len(me.loops),np.int32); me.loops.foreach_get('vertex_index',loops)
    tris=loops.reshape(-1,3)
    data[f'{name}_basis']=get_co(o,'Basis'); data[f'{name}_tris']=tris
    if me.uv_layers:
        uv=np.empty(len(me.loops)*2,np.float32); me.uv_layers.active.data.foreach_get('uv',uv)
        data[f'{name}_loop_uv']=uv.reshape(-1,2)
    keys=[kb.name for kb in me.shape_keys.key_blocks] if me.shape_keys else []
    for k in keys:
        if k!='Basis': data[f'{name}_delta_{k}']=(get_co(o,k)-data[f'{name}_basis']).astype(np.float32)
    for g in o.vertex_groups:
        w=np.zeros(len(me.vertices),np.float32)
        for v in me.vertices:
            for ge in v.groups:
                if ge.group==g.index: w[v.index]=ge.weight
        data[f'{name}_w_{g.name}']=w
    meta[name]={'verts':len(me.vertices),'keys':keys,'groups':[g.name for g in o.vertex_groups]}
    print(name,meta[name],flush=True)
np.savez_compressed(f'{OUT}/extract.npz',**data)
json.dump(meta,open(f'{OUT}/extract_meta.json','w'),indent=1)
print('EXTRACT DONE')
