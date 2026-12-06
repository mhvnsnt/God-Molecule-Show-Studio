import bpy, bmesh, json, math, time
from mathutils import Vector, Matrix
t0=time.time()
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/MARS_LOD2_proper.blend")
head=[o for o in bpy.data.objects if o.type=='MESH'][0]
print("head", head.name, len(head.data.vertices))
# mouth frame from mouth_anatomy.json
A=json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/mouth_anatomy.json"))
fr=A["frame"]; origin=Vector(fr["origin"])
Mx=Vector(fr["x"]); My=Vector(fr["y"]); Mz=Vector(fr["z"])
M=Matrix((Mx,My,Mz)).transposed()  # columns = local axes in world
print("frame origin", tuple(origin), "det", M.determinant())
# inner lip contour loop in local coords
up=A["contours"]["lip_inner_upper"]; lo=A["contours"]["lip_inner_lower"]
loop=[Vector(p) for p in up]+[Vector(p) for p in reversed(lo[1:-1])]
# local 2D coords of loop points (x along frame x, z along frame z)
pts2=[]
for p in loop:
    d=p-origin
    pts2.append((d.dot(Mx), d.dot(Mz)))
print("local y of contour:", [round((Vector(p)-origin).dot(My),4) for p in loop])
print("loop pts", len(pts2), "x range", min(p[0] for p in pts2), max(p[0] for p in pts2), "z range", min(p[1] for p in pts2), max(p[1] for p in pts2))
# build cutter: prism from loop, extruded in local y from -0.01 (forward) to +0.08 (into head)
def cutter_mesh(name, pts2, y0, y1):
    me=bpy.data.meshes.new(name)
    n=len(pts2)
    verts=[]
    for (x,z) in pts2: verts.append((x, y0, z))
    for (x,z) in pts2: verts.append((x, y1, z))
    faces=[]
    faces.append(tuple(reversed(range(n))))       # front cap
    faces.append(tuple(range(n,2*n)))              # back cap
    for i in range(n):
        j=(i+1)%n
        faces.append((i,j,n+j,n+i))
    me.from_pydata(verts,[],faces); me.update()
    return me
me=cutter_mesh("mouth_cutter", pts2, -0.080, 0.085)
cut=bpy.data.objects.new("mouth_cutter", me)
bpy.context.collection.objects.link(cut)
# transform cutter into world: local (x,y,z) -> origin + M @ local ; object matrix = T * M (with local axes as columns, plus scale 1)
cut.matrix_world = Matrix.Translation(origin) @ M.to_4x4()
bpy.context.view_layer.objects.active=head
head.select_set(True); cut.select_set(True)
print("boolean start", round(time.time()-t0,1),"s")
mod=head.modifiers.new("mouth_cut","BOOLEAN")
mod.operation='DIFFERENCE'; mod.solver='EXACT'; mod.object=cut
bpy.ops.object.modifier_apply(modifier=mod.name)
print("boolean done", round(time.time()-t0,1),"s  verts", len(head.data.vertices), "faces", len(head.data.polygons))
bpy.data.objects.remove(cut, do_unlink=True)
# boundary loops
bm=bmesh.new(); bm.from_mesh(head.data)
bnd=[e for e in bm.edges if e.is_boundary]
print("boundary edges:", len(bnd), "nonmanifold:", sum(1 for e in bm.edges if not e.is_manifold))
# group boundary edges into loops
seen=set(); loops=[]
adj={}
for e in bnd:
    for v in e.verts: adj.setdefault(v.index,[]).append(e.index)
# walk
edges={e.index:(e.verts[0].index,e.verts[1].index) for e in bnd}
unused=set(edges)
while unused:
    start=next(iter(unused)); loop=[start]; unused.remove(start)
    # walk both directions simply: follow from end vert
    cur=edges[start][1]; prev=edges[start][0]
    while True:
        nxt=[ei for ei in adj.get(cur,[]) if ei in unused and edges[ei][0]!=prev and edges[ei][1]!=prev]
        # pick edge containing cur
        cands=[ei for ei in adj.get(cur,[]) if ei in unused]
        if not cands: break
        ei=cands[0]; unused.remove(ei); loop.append(ei)
        a,b=edges[ei]; prev,cur=cur,(b if a==cur else a)
        if cur==edges[start][0]: break
    loops.append(loop)
    if len(loops)>10: break
for i,L in enumerate(loops):
    vs=[head.data.vertices[edges[ei][0]].co for ei in L]
    xs=[v.x for v in vs]; ys=[v.y for v in vs]; zs=[v.z for v in vs]
    print(f"loop {i}: {len(L)} edges bbox x {min(xs):.3f}..{max(xs):.3f} y {min(ys):.3f}..{max(ys):.3f} z {min(zs):.3f}..{max(zs):.3f}")
bm.free()
bpy.ops.wm.save_as_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_test_boolean.blend")
print("saved, total", round(time.time()-t0,1),"s")
