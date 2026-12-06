"""A/B check: render the FULL-RES source GLB from the same front camera
as the LOD2 textured front proof, to decide whether the black crack
lines are genuine texture detail or decimation/UV artifacts. (Own code.)
Usage: blender -b <out.blend> --python render_source_ab.py
Loads the source GLB fresh, links its own textures (source has UVs+materials),
uses the same camera/light framing as render_lod2_proofs.py.
"""
import bpy
from pathlib import Path

SRC = "/home/hatch/workspace/god-molecule/stream2/show-studio/tools/character/Marshead_Tripo_63779a1f.glb"
OUT = Path("/home/hatch/workspace/god-molecule/stream2/derived/proofs/source_front_ab.png")

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=SRC)
mesh = next(o for o in bpy.context.scene.objects if o.type == "MESH")
print("SOURCE MESH:", mesh.name, "verts:", len(mesh.data.vertices))

scene = bpy.context.scene
scene.render.engine = "CYCLES"
scene.cycles.samples = 32
scene.cycles.device = "CPU"
scene.render.resolution_x = 960
scene.render.resolution_y = 720

# Same framing as the LOD2 front proof: camera on -Y axis looking at head centre.
import mathutils
bb = [mesh.matrix_world @ mathutils.Vector(c) for c in mesh.bound_box]
mn = mathutils.Vector((min(p.x for p in bb), min(p.y for p in bb), min(p.z for p in bb)))
mx = mathutils.Vector((max(p.x for p in bb), max(p.y for p in bb), max(p.z for p in bb)))
centre = (mn + mx) / 2
cam_data = bpy.data.cameras.new("Camera_Front_AB")
cam_data.lens = 85
cam = bpy.data.objects.new("Camera_Front_AB", cam_data)
scene.collection.objects.link(cam)
cam.location = (centre.x, mn.y - 1.6, centre.z + 0.05)
d = centre - cam.location
cam.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
scene.camera = cam

sun_data = bpy.data.lights.new("Sun_AB", type="SUN")
sun_data.energy = 3.0
sun = bpy.data.objects.new("Sun_AB", sun_data)
scene.collection.objects.link(sun)
sun.rotation_euler = (0.6, 0.2, 0.8)
world = bpy.data.worlds.new("World_AB")
world.use_nodes = True
world.node_tree.nodes["Background"].inputs[0].default_value = (0.05, 0.05, 0.05, 1)
world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
scene.world = world

scene.render.filepath = str(OUT)
bpy.ops.render.render(write_still=True)
print("SOURCE_AB: DONE", OUT)
