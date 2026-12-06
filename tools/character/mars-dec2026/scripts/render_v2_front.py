"""Render MARS_LOD2_v2 front / side / 3-4, same framing as lod2_front_textured.png.
Own code, Blender 5.2, Cycles CPU 32 samples. Visual check only — picture wins.
Usage: blender -b derived/MARS_LOD2_v2.blend --factory-startup --python render_v2_front.py
"""
import bpy, math, mathutils
from pathlib import Path
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/proofs_v2")
OUT.mkdir(parents=True, exist_ok=True)
head = bpy.data.objects.get("MARS_LOD2_v2") or max([o for o in bpy.data.objects if o.type=="MESH"], key=lambda o: len(o.data.vertices))
print(f"HEAD {head.name} verts={len(head.data.vertices)} faces={len(head.data.polygons)}")
mn = mathutils.Vector((1e9,)*3); mx = mathutils.Vector((-1e9,)*3)
for v in head.data.vertices:
    w = head.matrix_world @ v.co
    for i in range(3):
        mn[i]=min(mn[i], w[i]); mx[i]=max(mx[i], w[i])
size = mx-mn; centre=(mn+mx)/2
print(f"BOUNDS min={tuple(round(x,4) for x in mn)} max={tuple(round(x,4) for x in mx)} centre={tuple(round(x,4) for x in centre)}")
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
def look_at(obj,tgt):
    d=tgt-obj.location; obj.rotation_euler=d.to_track_quat("-Z","Y").to_euler()
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=960; scene.render.resolution_y=720; scene.render.resolution_percentage=100
target=mathutils.Vector((centre.x,centre.y,centre.z))
views={
 "lod2_v2_front": (centre.x, centre.y-2.2, centre.z+0.03),
 "lod2_v2_side": (centre.x+2.2, centre.y, centre.z+0.03),
 "lod2_v2_threequarter": (centre.x+1.5, centre.y-1.6, centre.z+0.18),
}
for name,loc in views.items():
    cam.location=loc; look_at(cam,target)
    scene.render.filepath=str(OUT/f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED {name}.png")
print("RENDER_V2: DONE")
