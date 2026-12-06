"""Hair proof stills: Cycles 32sp, 960x720, from the baked hair clip file.
Frames are picked from the performance, not re-posed: f0 rest, f28
mid-swing (head turning back from left, dreads lagging), f50 mid-swing
the other way, f68 overshoot (head stopped, dreads still swinging).
No mouth/eye/jaw changes - jaw stays closed, eyes forward.
"""
import bpy, math, sys, os
from mathutils import Vector

CLIP = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2_hair_clip.blend"
OUTDIR = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders"
os.makedirs(OUTDIR, exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=CLIP)
sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = 32
sc.cycles.device = 'CPU'
sc.render.resolution_x = 960
sc.render.resolution_y = 720
sc.view_settings.view_transform = 'AgX'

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

def camera(name, loc, target, lens=50):
    cam = bpy.data.objects.get(name)
    if cam is None:
        cam = bpy.data.objects.new(name, bpy.data.cameras.new(name))
        bpy.context.collection.objects.link(cam)
    cam.data.lens = lens
    cam.location = Vector(loc)
    d = Vector(target) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    return cam
CAM_FRONT = camera("CamFront", (0, -3.0, 0.45), (0, 0, 0.42), 50)
CAM_TQ = camera("CamTQ", (-1.7, -2.45, 0.55), (0, 0, 0.42), 50)
CAM_BACK = camera("CamBack", (0, 3.0, 0.45), (0, 0, 0.42), 50)

SHOTS = [("hair_rest_front", CAM_FRONT, 0),
         ("hair_rest_threequarter", CAM_TQ, 0),
         ("hair_swing_front", CAM_FRONT, 28),
         ("hair_swing_threequarter", CAM_TQ, 50),
         ("hair_swing_back", CAM_BACK, 28),
         ("hair_overshoot_front", CAM_FRONT, 68)]
for name, cam, frame in SHOTS:
    sc.frame_set(frame)
    bpy.context.view_layer.update()
    sc.camera = cam
    sc.render.filepath = os.path.join(OUTDIR, name + ".png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name, "frame", frame)
