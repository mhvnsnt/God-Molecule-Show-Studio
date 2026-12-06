"""Diagnostic: are the black lines geometry holes, or UV/texture?
Render v1 LOD2 front twice in one Blender run (same camera/light):
 A) textured material as-is (control, should match lod2_front_textured.png)
 B) solid blue Principled, no textures, smooth shading
If B has no black lines -> UV/texture seam, not holes.
If B still has black lines -> geometry holes / flipped normals.
Saves to derived/proofs_diag/
"""
import bpy, math, mathutils
from pathlib import Path
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/proofs_diag")
OUT.mkdir(parents=True, exist_ok=True)
ob = bpy.data.objects.get("MARS_LOD2") or max([o for o in bpy.data.objects if o.type=="MESH"], key=lambda o: len(o.data.vertices))
print(f"HEAD {ob.name} verts={len(ob.data.vertices)} faces={len(ob.data.polygons)}", flush=True)
# bounds / camera
mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in ob.data.vertices:
    w = ob.matrix_world @ v.co
    for i in range(3):
        mn[i]=min(mn[i], w[i]); mx[i]=max(mx[i], w[i])
size=mx-mn; centre=(mn+mx)/2
scene=bpy.context.scene
scene.world=bpy.data.worlds.new("ProofWorld"); scene.world.use_nodes=True
scene.world.node_tree.nodes["Background"].inputs[0].default_value=(0.05,0.05,0.06,1)
scene.world.node_tree.nodes["Background"].inputs[1].default_value=1.0
def light(name, loc, energy, rx, rz):
    ld=bpy.data.lights.new(name,"SUN"); ld.energy=energy
    lo=bpy.data.objects.new(name,ld); scene.collection.objects.link(lo)
    lo.location=loc; lo.rotation_euler=(math.radians(rx),0,math.radians(rz)); return lo
light("ProofKey",(2.0,-3.0,3.0),3.0,50,35)
light("ProofFill",(-2.5,-1.0,1.0),1.2,60,-50)
cam_data=bpy.data.cameras.new("ProofCam"); cam_data.lens=85
cam=bpy.data.objects.new("ProofCam",cam_data); scene.collection.objects.link(cam); scene.camera=cam
def look_at(o,t):
    d=t-o.location; o.rotation_euler=d.to_track_quat("-Z","Y").to_euler()
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=960; scene.render.resolution_y=720; scene.render.resolution_percentage=100
target=mathutils.Vector((centre.x,centre.y,centre.z))
cam.location=(centre.x, centre.y-2.2, centre.z+0.03); look_at(cam,target)
# A) textured as-is
scene.render.filepath=str(OUT/"diag_A_textured_front.png")
bpy.ops.render.render(write_still=True)
print("RENDERED diag_A_textured_front.png", flush=True)
# B) solid blue, smooth shading, no textures
for p in ob.data.polygons:
    p.use_smooth = True
mat = bpy.data.materials.new("DIAG_SOLID_BLUE")
mat.use_nodes=True
bsdf = mat.node_tree.nodes.get("Principled BSDF")
bsdf.inputs["Base Color"].default_value=(0.08,0.25,0.85,1.0)
bsdf.inputs["Roughness"].default_value=0.6
ob.data.materials.clear()
ob.data.materials.append(mat)
scene.render.filepath=str(OUT/"diag_B_solidblue_front.png")
bpy.ops.render.render(write_still=True)
print("RENDERED diag_B_solidblue_front.png", flush=True)
print("DIAGNOSE_CRACKS: DONE", flush=True)
