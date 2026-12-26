import bpy, math, json
import numpy as np
from mathutils import Matrix
BASE='/home/hatch/workspace/god-molecule-peanut-dec22'
OUT='/home/hatch/workspace/god-molecule-peanut-fix-dec22'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{BASE}/model/peanut_production.glb')
obj=[o for o in bpy.context.scene.objects if o.type=='MESH'][0]
obj.data.transform(Matrix.Rotation(-math.pi/2,4,'Z')); obj.data.update()
me=obj.data
verts=np.array([tuple(v.co) for v in me.vertices],dtype=np.float64)
norms=np.array([tuple(v.normal) for v in me.vertices],dtype=np.float64)
# sample base color per vertex (first loop wins), Blender image pixels bottom-up, uv origin bottom-left
img=[im for im in bpy.data.images if im.name.startswith('Color')][0]
img.scale(1024,1024)
W,H=img.size; px=np.empty(W*H*4,dtype=np.float32); img.pixels.foreach_get(px); px=px.reshape(H,W,4)
uvl=me.uv_layers.active.data
col=np.zeros((len(verts),3),dtype=np.float32); seen=np.zeros(len(verts),bool)
for loop in me.loops:
    vi=loop.vertex_index
    if seen[vi]: continue
    seen[vi]=True
    u,v=uvl[loop.index].uv
    x=int((u%1)*(W-1)); y=int((v%1)*(H-1))
    col[vi]=px[y,x,:3]
np.savez(f'{OUT}/peanut_measured.npz',verts=verts,norms=norms,col=col)
print('verts',verts.shape,'bbox min',verts.min(0),'max',verts.max(0))
mx=col.max(1); mn=col.min(1); sat=(mx-mn)/np.maximum(mx,1e-6)
front=norms[:,1]<-0.45
for thr in (0.55,0.65,0.72):
    eye=front&(mx>thr)&(sat<0.30)&(verts[:,2]>-0.05)&(verts[:,2]<0.30)
    print('white thr',thr,'total',int(eye.sum()))
    for side,m in [('x>0.03',eye&(verts[:,0]>0.03)),('x<-0.03',eye&(verts[:,0]<-0.03))]:
        if m.sum():
            q=verts[m]; print(' ',side,int(m.sum()),'cent',q.mean(0).round(4),'min',q.min(0).round(4),'max',q.max(0).round(4),
                  'pct5',np.percentile(q,5,axis=0).round(4),'pct95',np.percentile(q,95,axis=0).round(4))
# nose tip: most forward (-y) near center, z in [-0.2,0.05]
m=(np.abs(verts[:,0])<0.05)&(verts[:,2]>-0.20)&(verts[:,2]<0.05)
i=np.argmin(np.where(m,verts[:,1],9)); print('nose tip',verts[i].round(4))
# chin: lowest front center
m=(np.abs(verts[:,0])<0.06)&(verts[:,1]<-0.10)
i=np.argmin(np.where(m,verts[:,2],9)); print('chin',verts[i].round(4))
# mouth seam: dark/red lip band. Print front-center profile: for z bins, mean color + forward extent
for z0 in np.arange(-0.45,0.31,0.025):
    m=(np.abs(verts[:,0])<0.035)&(verts[:,2]>=z0)&(verts[:,2]<z0+0.025)&front
    if m.sum()>5:
        print(f'z {z0:.3f} minY {verts[m,1].min():.3f} meanCol {col[m].mean(0).round(3)} n {int(m.sum())}')
# lip-colored region extent (red-dominant, darker than gold skin)
lip=front&(verts[:,2]>-0.42)&(verts[:,2]<-0.15)&(np.abs(verts[:,0])<0.20)&(col[:,0]>col[:,1]+0.10)&(mx<0.60)
q=verts[lip]; print('lip count',int(lip.sum()),'cent',q.mean(0).round(4),'min',q.min(0).round(4),'max',q.max(0).round(4),
      'pct2',np.percentile(q,2,axis=0).round(4),'pct98',np.percentile(q,98,axis=0).round(4))
