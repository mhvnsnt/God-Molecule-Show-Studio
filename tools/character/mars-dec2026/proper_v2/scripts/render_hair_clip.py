"""Hair proof clip: 96 frames @ 24 fps, Cycles 16sp, 480x270, from the baked
hair clip file. Head turns left/right + nod; dreads move on the baked
spring bones. Output frames to renders/hair_clip_frames/, then ffmpeg
to renders/mars_hair_proof.mp4 (run ffmpeg after, see bottom).
"""
import bpy, math, sys, os
from mathutils import Vector

CLIP = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_hair_clip.blend"
OUTDIR = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/hair_clip_frames"
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=CLIP)
sc = bpy.context.scene
sc.render.fps = 24
sc.frame_start = 0
sc.frame_end = 95
sc.render.resolution_x = 480
sc.render.resolution_y = 270
sc.view_settings.view_transform = 'AgX'
sc.render.engine = 'CYCLES'
sc.cycles.samples = 16
sc.cycles.device = 'CPU'
sc.render.filepath = os.path.join(OUTDIR, "frame_")
sc.render.image_settings.file_format = 'PNG'

def light(name, typ, loc, energy, rot=None):
    o = bpy.data.objects.get(name)
    if o is None:
        o = bpy.data.objects.new(name, bpy.data.lights.new(name, typ))
        bpy.context.collection.objects.link(o)
    o.data.energy = energy
    o.location = Vector(loc)
    if rot:
        o.rotation_euler = rot
    return o
light("Key", 'SUN', (0, 0, 0), 3.0, (math.radians(35), 0, math.radians(25)))
light("Fill", 'POINT', (-1.8, -2.0, 1.2), 250)
light("Rim", 'POINT', (1.5, 2.0, 2.2), 300)
light("MouthLight", 'POINT', (0, -1.2, 0.25), 60)
sc.world = bpy.data.worlds.new("World")
sc.world.use_nodes = True
sc.world.node_tree.nodes["Background"].inputs[0].default_value = (0.04, 0.04, 0.05, 1)
sc.world.node_tree.nodes["Background"].inputs[1].default_value = 1.0
cam = bpy.data.objects.new("CamClip", bpy.data.cameras.new("CamClip"))
cam.data.lens = 50
cam.location = Vector((0, -3.0, 0.45))
d = Vector((0, 0, 0.42)) - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
bpy.context.collection.objects.link(cam)
sc.camera = cam
for f in range(96):
    sc.frame_set(f)
    sc.render.filepath = os.path.join(OUTDIR, f"frame_{f:04d}.png")
    bpy.ops.render.render(write_still=True)
print("CLIP FRAMES DONE")
