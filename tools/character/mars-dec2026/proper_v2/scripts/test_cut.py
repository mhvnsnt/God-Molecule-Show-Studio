import bpy, bmesh, json, math, time
from mathutils import Vector, Matrix
t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/MARS_LOD2_proper.blend")
head=[o for o in bpy.data.objects if o.type=='MESH'][0]
A=json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/mouth_anatomy.json"))
fr=A["frame"]; origin=Vector(fr["origin"])
Mx=Vector(fr["x"]); My=Vector(fr["y"]); Mz=Vector(fr["z"])
M=Matrix((Mx,My,Mz)).transposed()
up=A["contours"]["lip_inner_upper"]; lo=A["contours"]["lip_inner_lower"]
loop=[Vector(p) for p in up]+[Vector(p) for p in reversed(lo[1:-1])]
pts2=[((p-origin).dot(Mx),(p-origin).dot(Mz)) for p in loop]
def point_in_poly(x,z,poly):
    inside=False; n=len(poly)
    for i in range(n):
        x1,z1=poly[i]; x2,z2=poly[(i+1)%n]
        if ((z1>z)!=(z2>z)):
            xi=x1+(z-z1)*(x2-x1)/(z2-z1)
            if x<xi: inside=not inside
    return inside
def cutter_mesh(name, pts2, y0, y1):
    me=bpy.data.meshes.new(name); n=len(pts2); verts=[]
    for (x,z) in pts2: verts.append((x,y0,z))
    for (x,z) in pts2: verts.append((x,y1,z))
    faces=[tuple(reversed(range(n))), tuple(range(n,2*n))]
    for i in range(n):
        j=(i+1)%n; faces.append((i,j,n+j,n+i))
    me.from_pydata(verts,[],faces); me.update(); return me
me=cutter_mesh("mouth_cutter", pts2, -0.080, 0.085)
cut=bpy.data.objects.new("mouth_cutter", me); bpy.context.collection.objects.link(cut)
cut.matrix_world = Matrix.Translation(origin) @ M.to_4x4()
bpy.context.view_layer.objects.active=head; head.select_set(True)
mod=head.modifiers.new("mouth_cut","BOOLEAN"); mod.operation='DIFFERENCE'; mod.solver='EXACT'; mod.object=cut
bpy.ops.object.modifier_apply(modifier=mod.name)
bpy.data.objects.remove(cut, do_unlink=True)
print("after boolean verts", len(head.data.vertices), "faces", len(head.data.polygons), f"{time.time()-t0:.1f}s")
# delete tunnel faces: face centre inside prism (local y in [-0.08,0.085], (x,z) inside loop poly)
Minv=M.inverted()
def to_local(p):
    d=p-origin; return Vector((d.dot(Mx), d.dot(My), d.dot(Mz)))
bm=bmesh.new(); bm.from_mesh(head.data)
tunnel=[]
for f in bm.faces:
    c=to_local(f.calc_center_median())
    if -0.081 < c.y < 0.086 and point_in_poly(c.x, c.z, pts2):
        tunnel.append(f)
print("tunnel faces to delete:", len(tunnel))
bmesh.ops.delete(bm, geom=tunnel, context='FACES')
bm.to_mesh(head.data); bm.free()
bm=bmesh.new(); bm.from_mesh(head.data); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bnd=[e for e in bm.edges if e.is_boundary]
print("boundary edges:", len(bnd), "nonmanifold:", sum(1 for e in bm.edges if not e.is_manifold))
# rim loop verts: boundary verts, ordered
bnd_verts=set()
for e in bnd:
    for v in e.verts: bnd_verts.add(v.index)
print("rim verts:", len(bnd_verts))
vs=[bm.verts[i].co.copy() for i in bnd_verts]
print("rim bbox x", min(v.x for v in vs), max(v.x for v in vs), "z", min(v.z for v in vs), max(v.z for v in vs), "y", min(v.y for v in vs), max(v.y for v in vs))
# light relax of rim loop: average with boundary neighbours
adj={i:[] for i in bnd_verts}
for e in bnd:
    a,b=e.verts[0].index, e.verts[1].index
    adj[a].append(b); adj[b].append(a)
for it in range(2):
    new={}
    for i in bnd_verts:
        nb=adj[i]
        if nb:
            avg=sum((bm.verts[j].co for j in nb), Vector())/len(nb)
            new[i]=bm.verts[i].co.lerp(avg, 0.35)
    for i,co in new.items(): bm.verts[i].co=co
bm.to_mesh(head.data); bm.free()
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_test_cut.blend")
print("saved", f"{time.time()-t0:.1f}s")
