"""DIAG RENDER — tight closeup of the LEFT eye, camera on the eye axis,
so the iris (if visible through the aperture) fills the frame. Cycles,
same lighting as render_stills.
"""
import bpy, math
from mathutils import Vector

BLEND = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/MARS_proper_v2.blend"
bpy.ops.wm.open_mainfile(filepath=BLEND)
scene = bpy.context.scene
scene.render.engine = 'CYCLES'
scene.cycles.samples = 32
scene.cycles.device = 'CPU'
scene.render.resolution_x = 960; scene.render.resolution_y = 720
scene.render.filepath = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/renders/diag_eye_left_tight.png"
scene.world = bpy.data.worlds.new("W"); scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.02, 0.02, 0.03, 1.0)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.6
sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", 'SUN'))
sun.data.energy = 3.0; sun.rotation_euler = (math.radians(50), 0, math.radians(20))
scene.collection.objects.link(sun)
fill = bpy.data.objects.new("Fill", bpy.data.lights.new("Fill", 'POINT'))
fill.data.energy = 60; fill.location = (-0.6, -1.2, 0.6)
scene.collection.objects.link(fill)
cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
cam.data.lens = 85
scene.collection.objects.link(cam)
scene.camera = cam
# left eye centre + on-axis camera (eye axis = -ey_gaze = fwd)
centre = Vector((-0.1497, -0.2561, 0.4313))
fwd = Vector((0.0315, 0.9995, 0.0))  # ey_gaze (into head); camera is opposite
cam.location = centre - fwd * 0.55 + Vector((0, 0, 0.01))
d = centre - cam.location
cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
print("cam", tuple(round(v, 3) for v in cam.location), "looking at", tuple(round(v, 3) for v in centre))
bpy.ops.render.render(write_still=True)
print("RENDERED diag_eye_left_tight")
