import bpy, bmesh, numpy as np, collections, sys, json, math
sys.path.append('/home/hatch/workspace/peanut-loops-jan2/work')
from common import verts, keyverts, hashes, metrics
from mathutils import Vector
from mathutils.bvhtree import BVHTree
argv=sys.argv[sys.argv.index('--')+1:]; out=argv[0]
o=bpy.data.objects['Peanut']; me=o.data
print('HASHES_BEFORE',json.dumps(hashes())); metrics('before')
base=verts(o); n0=len(base)
# BVH of source skin
polys=[tuple(p.vertices) for p in me.polygons]
bvh=BVHTree.FromPolygons([tuple(v) for v in base],polys)
# source UV per vert (first loop)
uvl=me.uv_layers.active.data
poly_uv=[]
for p in me.polygons:
    poly_uv.append(np.array([tuple(uvl[li].uv) for li in p.loop_indices]))
# weights head/jaw
gi={g.name:g.index for g in o.vertex_groups}
W=np.zeros((n0,2))
for i,v in enumerate(me.vertices):
    for g in v.groups:
        if g.group==gi.get('head'): W[i,0]=g.weight
        if g.group==gi.get('jaw'): W[i,1]=g.weight
keys=[k.name for k in me.shape_keys.key_blocks[1:]]
deltas={k.name:keyverts(o,k)-base for k in me.shape_keys.key_blocks[1:]}

CZ=-0.262; SEG=160
# concentric loops: rx, rz, y_offset(back+), project_to_source
loops=[(0.158,0.080,0,True),(0.148,0.070,0,True),(0.139,0.059,0,True),
       (0.130,0.049,0,True),(0.121,0.040,0,True),(0.113,0.030,0,True),
       (0.108,0.026,0.012,False),(0.100,0.022,0.028,False),(0.092,0.019,0.045,False)]
# subdivide control loops x3 for smooth radial flow / vertex-color resolution
_sub=[]
for i in range(len(loops)-1):
    for f in (0,1/3,2/3):
        a,b=loops[i],loops[i+1]
        _sub.append((a[0]+(b[0]-a[0])*f,a[1]+(b[1]-a[1])*f,a[2]+(b[2]-a[2])*f,(a[2]+(b[2]-a[2])*f)<0.001))
_sub.append(loops[-1]); loops=_sub
P=[]; aperture_y=None
for li,(rx,rz,yoff,proj) in enumerate(loops):
    ring=[]
    for s in range(SEG):
        t=2*math.pi*s/SEG; x=rx*math.cos(t); z=CZ+rz*math.sin(t)*(0.65 if math.sin(t)>0 else 1.0)
        if proj:
            loc,norm,fi,dist=bvh.find_nearest(Vector((x,-0.36,z)))
            y=loc.y if loc else -0.36
        else:
            y=aperture_y[s]+yoff
        ring.append([x,y,z])
    ring=np.array(ring)
    if proj:  # smooth y around ring (shrinkwrap relax, keep x/z loop shape)
        for _ in range(6):
            ring[:,1]=0.5*ring[:,1]+0.25*(np.roll(ring[:,1],1)+np.roll(ring[:,1],-1))
    if abs(rx-0.113)<1e-6: aperture_y=ring[:,1].copy()
    P.append(ring)
P=np.array(P)  # loops x seg x 3
patch=P.reshape(-1,3); npatch=len(patch)
print('patch verts',npatch,'y range',patch[:,1].min(),patch[:,1].max())
# transfer UV/weights/deltas via closest face barycentric
def bary(p,a,b,c):
    v0,v1,v2=b-a,c-a,p-a; d00,d01,d11=v0@v0,v0@v1,v1@v1; d20,d21=v2@v0,v2@v1
    den=d00*d11-d01*d01
    if abs(den)<1e-14: return np.array([1.,0,0])
    v=(d11*d20-d01*d21)/den; w=(d00*d21-d01*d20)/den
    return np.clip(np.array([1-v-w,v,w]),0,1)
puv=np.zeros((npatch,2)); pW=np.zeros((npatch,2)); pD={k:np.zeros((npatch,3)) for k in keys}
for i,p in enumerate(patch):
    loc,norm,fi,dist=bvh.find_nearest(Vector(tuple(p)))
    tri=polys[fi][:3]; w=bary(np.array(loc),base[tri[0]],base[tri[1]],base[tri[2]])
    puv[i]=w@poly_uv[fi][:3]; pW[i]=w@W[list(tri)]
    for k in keys: pD[k][i]=w@deltas[k][list(tri)]
s=pW.sum(1,keepdims=True); pW=np.where(s>1e-6,pW/np.maximum(s,1e-6),np.array([1.,0]))
# smooth transferred deltas around rings (talk follows clean)
for k in keys:
    d=pD[k].reshape(len(loops),SEG,3)
    orig=d.copy()
    for _ in range(60):
        avg=0.25*(np.roll(d,1,axis=1)+np.roll(d,-1,axis=1)+np.vstack([d[:1],d[:-1]])+np.vstack([d[1:],d[-1:]]))
        d=0.45*d+0.55*avg
    blend=np.linspace(0.35,0.9,len(loops))[:,None,None]
    d=orig*(1-blend)+d*blend
    med=np.median(np.stack([np.roll(d,1,axis=1),d,np.roll(d,-1,axis=1)]),axis=0)
    bad=np.linalg.norm(d-med,axis=2)>0.008
    d[bad]=med[bad]
    pD[k]=d.reshape(-1,3)


# polar UV for patch + Cycles bake diffuse source->patch (texture transfer)
ring_frac=np.linspace(1.0,0.45,len(loops))
puv2=np.zeros((npatch,2))
for li in range(len(loops)):
    for sgm in range(SEG):
        t=2*math.pi*sgm/SEG
        puv2[li*SEG+sgm]=[0.5+0.48*ring_frac[li]*math.cos(t),0.5+0.48*ring_frac[li]*math.sin(t)]
puv=puv2
# temp patch object for bake
tme=bpy.data.meshes.new('LoopsBakeTmp'); tfaces=[]
for li in range(len(loops)-1):
    for sgm in range(SEG):
        s2=(sgm+1)%SEG; tfaces.append((li*SEG+sgm,li*SEG+s2,(li+1)*SEG+s2,(li+1)*SEG+sgm))
_bp=patch.copy(); _bp[:,0]*=1.015; _bp[:,2]=CZ+(_bp[:,2]-CZ)*1.03; _bp[:,1]-=0.004
tme.from_pydata([tuple(p) for p in _bp],[],tfaces); tme.update()
tuv=tme.uv_layers.new(name='UVMap')
for loop in tme.loops: tuv.data[loop.index].uv=tuple(puv[loop.vertex_index])
tob=bpy.data.objects.new('LoopsBakeTmp',tme); bpy.context.scene.collection.objects.link(tob)
bimg=bpy.data.images.new('PeanutLoopsBake',2048,2048,alpha=False)
bmat=bpy.data.materials.new('LoopsBakeMat'); bmat.use_nodes=True
btn=bmat.node_tree.nodes.new('ShaderNodeTexImage'); btn.image=bimg; bmat.node_tree.nodes.active=btn
tme.materials.append(bmat)
for ob in bpy.data.objects: ob.select_set(False)
o.select_set(True); tob.select_set(True); bpy.context.view_layer.objects.active=tob
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=8
sc.render.bake.use_selected_to_active=True; sc.render.bake.cage_extrusion=0.012; sc.render.bake.margin=16; sc.render.bake.max_ray_distance=0.06
try:
    bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'})
    print('bake ok')
except Exception as e: print('bake fail',e)
bpy.data.objects.remove(tob,do_unlink=True)
# fill bake misses by dilation inpaint
_bp2=np.empty(2048*2048*4,dtype=np.float32); bimg.pixels.foreach_get(_bp2); _bp2=_bp2.reshape(2048,2048,4)
_mask=_bp2[:,:,:3].max(2)<0.02
for _ in range(80):
    if not _mask.any(): break
    _avg=0.25*(np.roll(_bp2,1,0)+np.roll(_bp2,-1,0)+np.roll(_bp2,1,1)+np.roll(_bp2,-1,1))
    _fill=_mask & (_avg[:,:,:3].max(2)>=0.02)
    _bp2[_fill]=_avg[_fill]; _mask=_mask & ~_fill
print('bake black remaining',int(_mask.sum()))
bimg.pixels.foreach_set(_bp2.ravel()); bimg.update()

# delete source faces inside outer loop (front only), keep verts/keys intact
rx,rz=loops[0][0],loops[0][1]
def ell(v):
    dz=v[:,2]-CZ; rze=np.where(dz>0,rz*0.65,rz); return (v[:,0]/rx)**2+(dz/rze)**2
cent=np.array([base[list(p.vertices)].mean(0) for p in me.polygons])
del_mask=(ell(cent)<0.90)&(cent[:,1]<-0.24)
print('faces deleted ROI',int(del_mask.sum()),'of',len(me.polygons))
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm,geom=[bm.faces[i] for i in np.where(del_mask)[0]],context='FACES_ONLY')
bm.verts.ensure_lookup_table()
# add patch verts/faces
pv=[bm.verts.new(tuple(p)) for p in patch]
new_faces=[]
for li in range(len(loops)-1):
    for s in range(SEG):
        s2=(s+1)%SEG
        a=pv[li*SEG+s]; b=pv[li*SEG+s2]; c=pv[(li+1)*SEG+s2]; d=pv[(li+1)*SEG+s]
        try: new_faces.append(bm.faces.new((a,b,c,d)))
        except ValueError: pass
# seam bridge: remaining verts just outside outer ellipse, one per segment by angle
ev=ell(base); cand=np.where((ev>0.95)&(ev<1.45)&(base[:,1]<-0.24))[0]
ang=np.arctan2((base[cand,2]-CZ)/rz,base[cand,0]/rx)
seam=[]
for s in range(SEG):
    t=2*math.pi*s/SEG
    da=np.abs((ang-t+math.pi)%(2*math.pi)-math.pi)
    score=da*3+np.abs(ev[cand]-1.08)
    seam.append(int(cand[np.argmin(score)]))
bm.verts.ensure_lookup_table()
seam_faces=0
for s in range(SEG):
    s2=(s+1)%SEG
    quad=(bm.verts[seam[s]],bm.verts[seam[s2]],pv[s2],pv[s])
    if len(set(quad))<4: continue
    try: bm.faces.new(quad); seam_faces+=1
    except ValueError:
        try: bm.faces.new((quad[0],quad[1],quad[2])); seam_faces+=1
        except ValueError: pass
print('patch faces',len(new_faces),'seam faces',seam_faces,'seam unique',len(set(seam)))
for k in keys:
    sd=deltas[k][seam]
    pD[k][:SEG]=0.2*pD[k][:SEG]+0.8*sd
bm.to_mesh(me); bm.free(); me.update()
print('verts now',len(me.vertices),'polys',len(me.polygons))
# UV for patch loops + weights + shape keys (new verts appended at end)
uvl=me.uv_layers.active.data
for loop in me.loops:
    if loop.vertex_index>=n0: uvl[loop.index].uv=tuple(puv[loop.vertex_index-n0])
for i in range(npatch):
    vi=n0+i
    o.vertex_groups['head'].add([vi],float(pW[i,0]),'REPLACE')
    o.vertex_groups['jaw'].add([vi],float(pW[i,1]),'REPLACE')
for kname in keys:
    k=me.shape_keys.key_blocks[kname]; kv=keyverts(o,k)
    kv[n0:]=patch+pD[kname]; k.data.foreach_set('co',kv.ravel())
me.update()
# smooth shading patch faces
for p in me.polygons:
    if any(v>=n0 for v in p.vertices): p.use_smooth=True
# bake source texture into patch vertex colors (industry texture transfer, no atlas streaks)
img=None
for nd in me.materials[0].node_tree.nodes:
    if nd.type=='TEX_IMAGE' and nd.image: img=nd.image; break
print('texture',img.name,img.size[:])
Wpx,Hpx=img.size; px=np.empty(Wpx*Hpx*4,dtype=np.float32); img.pixels.foreach_get(px); px=px.reshape(Hpx,Wpx,4)
uu=np.clip((puv[:,0]%1.0)*(Wpx-1),0,Wpx-1).astype(int); vv=np.clip((puv[:,1]%1.0)*(Hpx-1),0,Hpx-1).astype(int)
cols=px[vv,uu].copy(); cols[:,:3]=np.power(np.clip(cols[:,:3],0,1),2.2); cols[:,3]=1.0
# smooth colors around rings lightly
c3=cols.reshape(len(loops),SEG,4)
for _ in range(2): c3=0.6*c3+0.2*(np.roll(c3,1,axis=1)+np.roll(c3,-1,axis=1))
cols=c3.reshape(-1,4)
ca=me.color_attributes.new(name='LoopsCol',type='FLOAT_COLOR',domain='POINT')
arr=np.ones((len(me.vertices),4),dtype=np.float32); arr[:,:3]=np.array([0.45,0.28,0.12]); arr[n0:]=cols
for si,sv in enumerate(seam): arr[sv]=cols[si]
ca.data.foreach_set('color',arr.ravel())
mat=bpy.data.materials.new('PeanutLoops_VCol'); mat.use_nodes=True
bsdf=mat.node_tree.nodes['Principled BSDF']; bsdf.inputs['Roughness'].default_value=0.38
vc=mat.node_tree.nodes.new('ShaderNodeTexImage'); vc.image=bimg
mat.node_tree.links.new(vc.outputs['Color'],bsdf.inputs['Base Color'])
me.materials.append(mat); mi=len(me.materials)-1
for p in me.polygons:
    if any(v>=n0 for v in p.vertices): p.material_index=mi
print('HASHES_AFTER',json.dumps(hashes())); metrics('after-loops')
bimg.pack()
bpy.ops.wm.save_as_mainfile(filepath=out); print('saved',out)
