"""Render v2 head (orbs visible, as-shipped) front/side/3-4, and project marker points to 2D.
Markers (3D, metres, Blender world):
  orb_A / orb_B : actual v2 orb centres from blend dump
  seated_A / seated_B : correct seated centres (see eye_placement_measurement.json logic, computed here from authoritative iris/aperture + orb radius)
  aperture_A / aperture_B : cut aperture centres
  iris_A / iris_B : MediaPipe iris surface points (old intact LOD2, most trusted)
Seated centre = iris X/Z, Y = lid_plane_Y + orb_radius_Y + 0.003 clearance (front pole 3mm behind lid).
  lid_plane_Y: A -0.256, B -0.254 (mean lid surface Y from face_anatomy / semantic)
  orb_radius_Y = 0.0405
"""
import bpy, json, math
from pathlib import Path
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view
OUT=Path("/home/hatch/workspace/god-molecule/stream2/derived/eye_measurement")
bpy.ops.wm.open_mainfile(filepath="/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v2.blend")
# ensure v2 default visibility: orbs visible, oral visible, MARS_LOD2 hidden (it was hidden in file)
for n in ["MARS_EYE_L","MARS_EYE_R","MARS_ORAL_REPAIRED_SURFACE"]:
    o=bpy.data.objects.get(n)
    if o: o.hide_render=False; o.hide_viewport=False
scene=bpy.context.scene
scene.render.engine="CYCLES"; scene.cycles.device="CPU"; scene.cycles.samples=32; scene.cycles.use_denoising=False
scene.render.resolution_x=960; scene.render.resolution_y=720
scene.render.image_settings.file_format="PNG"
centre=Vector((-0.000186, 0.000334, 0.42225))
markers={
 "orb_A": Vector((-0.157,-0.24076,0.427)),
 "orb_B": Vector((0.102,-0.23876,0.448)),
 "aperture_A": Vector((-0.157,-0.255,0.427)),
 "aperture_B": Vector((0.102,-0.253,0.448)),
 "iris_A": Vector((-0.151,-0.256,0.434)),
 "iris_B": Vector((0.106,-0.254,0.451)),
 # seated: iris X/Z, Y = lidY + 0.0405 + 0.003
 "seated_A": Vector((-0.151,-0.256+0.0435,0.434)),
 "seated_B": Vector((0.106,-0.254+0.0435,0.451)),
}
# add small marker spheres for the render itself (visible, emissive, at the points - seated markers will be inside head and mostly hidden, which is itself informative; 2D overlay below is the proof)
def add_marker(name, loc, colour):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=8, radius=0.007, location=loc)
    o=bpy.context.active_object; o.name=name
    m=bpy.data.materials.new(name+"_mat"); m.use_nodes=True
    bsdf=next(n for n in m.node_tree.nodes if n.type=="BSDF_PRINCIPLED")
    bsdf.inputs["Base Color"].default_value=(*colour,1.0); bsdf.inputs["Emission Color"].default_value=(*colour,1.0); bsdf.inputs["Emission Strength"].default_value=3.0
    o.data.materials.append(m)
    return o
add_marker("MARK_orb_A", markers["orb_A"], (1,0,0))
add_marker("MARK_orb_B", markers["orb_B"], (1,0,0))
add_marker("MARK_seated_A", markers["seated_A"], (0,1,0))
add_marker("MARK_seated_B", markers["seated_B"], (0,1,0))
add_marker("MARK_iris_A", markers["iris_A"], (0,0.5,1))
add_marker("MARK_iris_B", markers["iris_B"], (0,0.5,1))

cam_data=bpy.data.cameras.new("EyeCam"); cam=bpy.data.objects.new("EyeCam", cam_data); scene.collection.objects.link(cam); scene.camera=cam; cam_data.lens=85
def look_at(obj, tgt):
    d=tgt-obj.location; obj.rotation_euler=d.to_track_quat("-Z","Y").to_euler()
views={
 "eye_v2_front": (centre.x, centre.y-2.2, centre.z+0.03),
 "eye_v2_side": (centre.x+2.2, centre.y, centre.z+0.03),
 "eye_v2_threequarter": (centre.x+1.5, centre.y-1.6, centre.z+0.18),
}
proj={}
for name, loc in views.items():
    cam.location=loc; look_at(cam, centre)
    scene.render.filepath=str(OUT/f"{name}.png")
    bpy.ops.render.render(write_still=True)
    print("RENDERED", name)
    # project markers
    proj[name]={}
    for mname, mp in markers.items():
        v=world_to_camera_view(scene, cam, mp)
        proj[name][mname]={"x_px": round(v.x*960,1), "y_px": round((1-v.y)*720,1), "depth": round(v.z,4), "behind": bool(v.z<0 or v.z>1)}
    print(name, proj[name])
(OUT/"marker_projection.json").write_text(json.dumps({"markers":{k:[round(c,5) for c in v] for k,v in markers.items()},"projections":proj},indent=2))
print("MARKER RENDER DONE")
