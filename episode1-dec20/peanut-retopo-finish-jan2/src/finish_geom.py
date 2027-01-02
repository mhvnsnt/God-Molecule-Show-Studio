import bpy, bmesh, numpy as np, os, json
from collections import defaultdict
bpy.ops.wm.open_mainfile(filepath='peanut_retopo_final.blend')
o=bpy.data.objects['Peanut']; me=o.data
for k in me.shape_keys.key_blocks: k.value=0
# remove existing keys (re-added after transfer for all verts incl new)
bpy.context.view_layer.objects.active=o
o.shape_key_clear()
bm=bmesh.new(); bm.from_mesh(me)
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bnd=[e for e in bm.edges if len(e.link_faces)==1]
adj=defaultdict(list)
for e in bnd:
    a,b=e.verts; adj[a.index].append(e); adj[b.index].append(e)
seen=set(); comps=[]
for e in bnd:
    if e.index in seen: continue
    stack=[e]; comp=[]
    while stack:
        x=stack.pop()
        if x.index in seen: continue
        seen.add(x.index); comp.append(x)
        for v in x.verts:
            for e2 in adj[v.index]:
                if e2.index not in seen: stack.append(e2)
    comps.append(comp)
def center(comp):
    pts=np.array([v.co[:] for e in comp for v in e.verts]); return pts.mean(0),pts
comps.sort(key=len,reverse=True)
mouth=None; filled=[]
for comp in comps:
    c,pts=center(comp)
    # mouth loop: z<-0.2 ; eyes: |x|>0.07 and z -0.02..0.06 and y<-0.18 and len 26/38
    is_mouth = c[2] < -0.2
    is_eye = (-0.02 < c[2] < 0.06) and c[1] < -0.18 and len(comp) in (26,38)
    if is_mouth: mouth=comp; print('MOUTH loop',len(comp),c); continue
    if is_eye: print('EYE loop keep',len(comp),c); continue
    # ear/top/small: grid fill (even) else holes fill
    edges=comp[:]
    if len(edges)%2==1:
        # collapse shortest edge to make even
        e=min(edges,key=lambda e:e.calc_length())
        bmesh.ops.collapse(bm,edges=[e]); bm.edges.ensure_lookup_table()
        edges=[e2 for e2 in bm.edges if len(e2.link_faces)==1 and e2 not in mouth]
        # recompute this comp approx: boundary edges near center
        edges=[e2 for e2 in edges if np.linalg.norm(np.array(e2.verts[0].co[:])-c)<0.08]
        print('odd loop collapsed, near edges',len(edges))
    r=bmesh.ops.holes_fill(bm,edges=edges,sides=0)
    nf=r.get('faces',[])
    print('HOLESFILL',len(comp),'faces',len(nf),c.round(3))
    if nf:
        bmesh.ops.triangulate(bm,faces=nf)
        bm.faces.ensure_lookup_table()
        tris=[f for f in bm.faces if len(f.verts)==3]
        bmesh.ops.join_triangles(bm,faces=tris,angle_face_threshold=3.0,angle_shape_threshold=3.0)
        print(' joined tris, faces now',len(bm.faces))
# mouth inner roll: extrude mouth boundary two rings inward (+Y back, shrink xz to center)
bm.edges.ensure_lookup_table()
bnd=[e for e in bm.edges if len(e.link_faces)==1]
# mouth edges = those with center z<-0.2
medges=[e for e in bnd if np.mean([v.co.z for v in e.verts])<-0.2]
print('mouth boundary edges',len(medges))
center_m=np.array([0.0,-0.32,-0.263])
cur=medges
for ring,(dy,shrink) in enumerate([(0.022,0.93),(0.05,0.84)]):
    r=bmesh.ops.extrude_edge_only(bm,edges=cur)
    new_verts=[g for g in r['geom'] if isinstance(g,bmesh.types.BMVert)]
    new_edges=[g for g in r['geom'] if isinstance(g,bmesh.types.BMEdge)]
    for v in new_verts:
        p=np.array(v.co[:]); p[1]+=dy
        p[0]=center_m[0]+(p[0]-center_m[0])*shrink
        p[2]=center_m[2]+(p[2]-center_m[2])*shrink
        v.co=p
    # boundary edges of new ring
    cur=[e for e in new_edges if len(e.link_faces)==1]
    print('ROLL ring',ring,'new verts',len(new_verts),'boundary',len(cur))
bm.to_mesh(me); bm.free(); me.update()
# weights for new verts: copy nearest original (first 15484)
from mathutils import kdtree
kd=kdtree.KDTree(15484)
for i in range(15484): kd.insert(me.vertices[i].co,i)
kd.balance()
gidx={g.name:g.index for g in o.vertex_groups}
for i in range(15484,len(me.vertices)):
    _,j,_=kd.find(me.vertices[i].co)
    for g in me.vertices[j].groups:
        o.vertex_groups[g.group].add([i],g.weight,'REPLACE')
# sock/gums widen more for corner coverage
for name,sx in [('GNM_MouthSock',1.16),('GNM_Gums',1.12)]:
    ob=bpy.data.objects[name]
    if ob.data.shape_keys:
        for kb in ob.data.shape_keys.key_blocks:
            for d in kb.data: d.co.x*=sx
    else:
        for v in ob.data.vertices: v.co.x*=sx
    print('widened',name,sx)
print('verts',len(me.vertices),'polys',len(me.polygons))
np.save('retopo_basis.npy',np.array([v.co[:] for v in me.vertices],np.float32))
bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath('peanut_finish_geom.blend'))
