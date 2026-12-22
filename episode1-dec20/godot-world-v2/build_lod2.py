"""LOD2 tree from held LOD1 GLB (Poly Haven CC0 island_tree_02, cluster
decimated in prior lane). Re-cluster at coarser cell for far forest tier.
No new source material; same CC0 mesh, fewer tris."""
import numpy as np, json, struct, os
SRC=os.path.expanduser("~/workspace/god-molecule-godot-world-v2-dec21/project/assets/island_tree_02/tree_lod1.glb")
DST=os.path.expanduser("~/workspace/god-molecule-godot-world-v2-dec21/project/assets/island_tree_02/tree_lod2.glb")
data=open(SRC,'rb').read()
jlen=struct.unpack('<I',data[12:16])[0]
g=json.loads(data[20:20+jlen])
off=20+jlen; blen=struct.unpack('<I',data[off:off+4])[0]; blob=data[off+8:off+8+blen]
def acc(ai):
    a=g['accessors'][ai]; v=g['bufferViews'][a['bufferView']]
    comp={5126:np.float32,5125:np.uint32,5123:np.uint16}[a['componentType']]
    n={'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    arr=np.frombuffer(blob,comp,a['count']*n,v.get('byteOffset',0)+a.get('byteOffset',0))
    return arr.reshape(a['count'],n) if n>1 else arr
def cluster(pos,idx,cell,attrs):
    key=np.floor(pos/cell).astype(np.int64); key-=key.min(0); dims=key.max(0)+1
    code=(key[:,0]*dims[1]+key[:,1])*dims[2]+key[:,2]
    uniq,inv=np.unique(code,return_inverse=True); n=len(uniq)
    cnt=np.bincount(inv).astype(np.float64); out={}
    for name,arr in attrs.items():
        a=np.zeros((n,arr.shape[1]))
        for c in range(arr.shape[1]): a[:,c]=np.bincount(inv,weights=arr[:,c])
        out[name]=(a/cnt[:,None]).astype(np.float32)
    tri=inv[idx]; keep=(tri[:,0]!=tri[:,1])&(tri[:,1]!=tri[:,2])&(tri[:,0]!=tri[:,2]); tri=tri[keep]
    s=np.sort(tri,axis=1); _,ui=np.unique(s,axis=0,return_index=True); tri=tri[np.sort(ui)]
    return out,tri
texmap=["textures/island_tree_02_diff_1k.jpg","textures/island_tree_02_leaves_diff_1k.jpg","textures/island_tree_02_branches_diff_1k.jpg"]
for cell in (0.30,0.38,0.46,0.55):
    tot=0
    for prim in g['meshes'][0]['primitives']:
        pos=acc(prim['attributes']['POSITION']).astype(np.float64)
        idx=acc(prim['indices']).reshape(-1,3).astype(np.int64)
        _,dt=cluster(pos,idx,cell,{'pos':pos}); tot+=len(dt)
    print('cell',cell,'tris',tot)
CELL=0.46; prims=[]; total=0
for pi,prim in enumerate(g['meshes'][0]['primitives']):
    pos=acc(prim['attributes']['POSITION']).astype(np.float64)
    nor=acc(prim['attributes']['NORMAL']).astype(np.float64)
    uv=acc(prim['attributes']['TEXCOORD_0']).astype(np.float64)
    idx=acc(prim['indices']).reshape(-1,3).astype(np.int64)
    out,dt=cluster(pos,idx,CELL,{'pos':pos,'nor':nor,'uv':uv})
    n=out['nor']; n/=np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1e-9)
    prims.append((out['pos'],n,out['uv'],dt,pi)); total+=len(dt)
    print('prim',pi,len(idx),'->',len(dt))
# write glb (same writer shape as prior build_assets.py)
parts=[];views=[];accessors=[];mprims=[];materials=[]
def add_view(d):
    o=sum(len(b) for b in parts); pad=(4-o%4)%4
    if pad: parts.append(b'\0'*pad); o+=pad
    parts.append(d); views.append({'buffer':0,'byteOffset':o,'byteLength':len(d)}); return len(views)-1
def add_acc(d,comp,typ,count,mn=None,mx=None):
    a={'bufferView':add_view(d),'componentType':comp,'type':typ,'count':count}
    if mn is not None: a['min']=mn; a['max']=mx
    accessors.append(a); return len(accessors)-1
for pos,nor,uv,idx,pi in prims:
    attrs={'POSITION':add_acc(pos.tobytes(),5126,'VEC3',len(pos),pos.min(0).tolist(),pos.max(0).tolist()),
           'NORMAL':add_acc(nor.astype(np.float32).tobytes(),5126,'VEC3',len(pos)),
           'TEXCOORD_0':add_acc(uv.astype(np.float32).tobytes(),5126,'VEC2',len(pos))}
    ia=add_acc(idx.astype(np.uint32).ravel().tobytes(),5125,'SCALAR',idx.size)
    materials.append({'name':g['materials'][pi]['name'],'pbrMetallicRoughness':{'metallic':0.0,'roughness':0.92,'baseColorTexture':{'index':pi}},'doubleSided':True})
    mprims.append({'attributes':attrs,'indices':ia,'material':pi})
gltf={'asset':{'version':'2.0','generator':'god-molecule build_lod2.py'},'scene':0,'scenes':[{'nodes':[0]}],
 'nodes':[{'mesh':0,'name':'tree_lod2'}],'meshes':[{'primitives':mprims}],'materials':materials,
 'images':[{'uri':t,'name':t} for t in texmap],'textures':[{'source':i} for i in range(3)],
 'accessors':accessors,'bufferViews':views,'buffers':[{'byteLength':sum(len(b) for b in parts)}]}
js=json.dumps(gltf).encode(); js+=b' '*((4-len(js)%4)%4)
blob2=b''.join(parts); blob2+=b'\0'*((4-len(blob2)%4)%4)
open(DST,'wb').write(struct.pack('<III',0x46546C67,2,12+8+len(js)+8+len(blob2))+struct.pack('<II',len(js),0x4E4F534A)+js+struct.pack('<II',len(blob2),0x004E4942)+blob2)
json.dump({'tree_lod2_tris':int(total),'cell_m':CELL,'source':'tree_lod1.glb CC0 island_tree_02 recluster'},
 open(os.path.expanduser('~/workspace/god-molecule-godot-world-v2-dec21/lod2_report.json'),'w'),indent=1)
print('LOD2 tris',total,'bytes',os.path.getsize(DST))
