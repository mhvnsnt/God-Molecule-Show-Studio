import bpy, bmesh, json
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_test_cut.blend")
head=[o for o in bpy.data.objects if o.type=='MESH'][0]
A=json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/mouth_anatomy.json"))
fr=A["frame"]; origin=Vector(fr["origin"]); Mx=Vector(fr["x"]); My=Vector(fr["y"]); Mz=Vector(fr["z"])
up=A["contours"]["lip_inner_upper"]; lo=A["contours"]["lip_inner_lower"]
loop=[Vector(p) for p in up]+[Vector(p) for p in reversed(lo[1:-1])]
pts2=[((p-origin).dot(Mx),(p-origin).dot(Mz)) for p in loop]
def pip(x,z,poly):
    inside=False; n=len(poly)
    for i in range(n):
        x1,z1=poly[i]; x2,z2=poly[(i+1)%n]
        if ((z1>z)!=(z2>z)):
            xi=x1+(z-z1)*(x2-x1)/(z2-z1)
            if x<xi: inside=not inside
    return inside
bm=bmesh.new(); bm.from_mesh(head.data); bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
bnd=[e for e in bm.edges if e.is_boundary]
print("boundary", len(bnd), "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold))
# faces inside prism now?
inside=0; tot=0
for f in bm.faces:
    c=f.calc_center_median(); d=c-origin; lx,ly,lz=d.dot(Mx),d.dot(My),d.dot(Mz)
    if -0.08<ly<0.085 and abs(lx)<0.12 and abs(lz)<0.02:
        tot+=1
        if pip(lx,lz,pts2): inside+=1
print("faces near mouth prism region:", tot, "with centre inside loop poly:", inside)
# rim loop bbox
vs=[]
for e in bnd:
    for v in e.verts: vs.append(v.co)
print("rim verts", len(vs), "bbox x", round(min(v.x for v in vs),4), round(max(v.x for v in vs),4), "y", round(min(v.y for v in vs),4), round(max(v.y for v in vs),4), "z", round(min(v.z for v in vs),4), round(max(v.z for v in vs),4))
bm.free()
# quick render front closeup: Cycles, wide-ish
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=32; sc.cycles.device='CPU'
sc.render.resolution_x=960; sc.render.resolution_y=720
sc.render.filepath="/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_test_cut_front.png"
cam=bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam")); bpy.context.collection.objects.link(cam)
cam.data.lens=50; cam.location=(0,-1.6,0.30); 
import mathutils
d=Vector((-0.03,-0.43,0.23))-cam.location; cam.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
sc.camera=cam
sun=bpy.data.objects.new("Sun", bpy.data.lights.new("Sun","SUN")); sun.data.energy=3; sun.rotation_euler=(0.5,0,0.3); bpy.context.collection.objects.link(sun)
fill=bpy.data.objects.new("Fill", bpy.data.lights.new("Fill","POINT")); fill.data.energy=200; fill.location=(-1,-1.5,1.0); bpy.context.collection.objects.link(fill)
bpy.ops.render.render(write_still=True)
print("rendered")
