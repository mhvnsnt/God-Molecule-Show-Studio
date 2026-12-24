"""God Molecule Ep2 fix lane A: living-restaurant alpha loop, no square crop.

Opens the official house blend (passed on the Blender command line), hides the
preview_ground slab from render, refits the camera (same angle/rotation:
translate along camera right/up + pull back along view axis only) so the full
prop incl. chimney smoke fits every frame 1-48 with >=5% margin, saves a
fitted copy as official/living-restaurant-official.blend (original untouched),
and renders frames 1,3,...,47 as sequential RGBA PNGs to anim-v2/.
House materials/lighting/animation are not touched.
"""
import bpy
import os
import sys
import time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view

BASE = os.path.expanduser("~/workspace/god-molecule-ep02-3d-dec22/props")
OUT_DIR = os.path.join(BASE, "anim-v2", "living-restaurant-loop")
OFFICIAL = os.path.join(BASE, "official", "living-restaurant-official.blend")
TARGET_SPAN = 0.895  # bound-box span target -> >=5.25% margin when centered
FIT_ONLY = "--fit-only" in sys.argv

scene = bpy.context.scene
cam = scene.camera
assert cam is not None

# --- hide stage ground slab(s) from render; house itself untouched ---
hidden = []
for obj in bpy.data.objects:
    if obj.name == "preview_ground" or obj.name.startswith("preview_ground."):
        obj.hide_render = True
        hidden.append(obj.name)
print("HIDDEN_FROM_RENDER", hidden, flush=True)

# --- collect bound-box world points for every frame 1-48 ---
points = []
for frame in range(1, 49):
    scene.frame_set(frame)
    dg = bpy.context.evaluated_depsgraph_get()
    dg.update()
    for obj in bpy.data.objects:
        if obj.type != "MESH" or obj.hide_render:
            continue
        mw = obj.matrix_world
        for corner in obj.bound_box:
            points.append(mw @ Vector(corner))
print("POINTS", len(points), flush=True)


def projected_bbox():
    xs, ys, zs = [], [], []
    for p in points:
        v = world_to_camera_view(scene, cam, p)
        xs.append(v.x)
        ys.append(v.y)
        zs.append(v.z)
    zs_sorted = sorted(zs)
    return (min(xs), max(xs), min(ys), max(ys),
            zs_sorted[len(zs_sorted) // 2])


def report(tag):
    xmin, xmax, ymin, ymax, depth = projected_bbox()
    print(f"{tag} x {xmin:.4f}..{xmax:.4f} y {ymin:.4f}..{ymax:.4f} "
          f"span_x {xmax-xmin:.4f} span_y {ymax-ymin:.4f} "
          f"center {(xmin+xmax)/2:.4f},{(ymin+ymax)/2:.4f} "
          f"margins L{xmin:.4f} R{1-xmax:.4f} B{ymin:.4f} T{1-ymax:.4f} "
          f"cam {tuple(round(v,4) for v in cam.location)} depth_med {depth:.3f}",
          flush=True)
    return xmin, xmax, ymin, ymax, depth


print("CAM_BEFORE", tuple(cam.location), "rot", tuple(cam.rotation_euler),
      "lens", cam.data.lens, flush=True)
report("BBOX_BEFORE")

# camera axes (rotation never changes -> same angle)
mw = cam.matrix_world
right = mw.col[0].xyz.normalized()
up = mw.col[1].xyz.normalized()
back = mw.col[2].xyz.normalized()  # camera looks down -Z; back = pull-back dir

frame_corners = cam.data.view_frame(scene=scene)
w_ratio = (max(c.x for c in frame_corners) - min(c.x for c in frame_corners)) / abs(frame_corners[0].z)
h_ratio = (max(c.y for c in frame_corners) - min(c.y for c in frame_corners)) / abs(frame_corners[0].z)
print("VIEW_RATIOS w", round(w_ratio, 4), "h", round(h_ratio, 4), flush=True)

for it in range(80):
    xmin, xmax, ymin, ymax, depth = projected_bbox()
    cx, cy = (xmin + xmax) / 2, (ymin + ymax) / 2
    span = max(xmax - xmin, ymax - ymin)
    if abs(cx - 0.5) < 0.001 and abs(cy - 0.5) < 0.001 and abs(span - TARGET_SPAN) < 0.002:
        print("FIT_CONVERGED iter", it, flush=True)
        break
    # pull back / push in along view axis to hit target span (damped)
    delta_back = depth * (span / TARGET_SPAN - 1.0) * 0.9
    # shift along camera right/up to recenter (damped)
    shift_r = (cx - 0.5) * depth * w_ratio * 0.9
    shift_u = (cy - 0.5) * depth * h_ratio * 0.9
    cam.location = cam.location + back * delta_back + right * shift_r + up * shift_u
    bpy.context.view_layer.update()
else:
    print("FIT_NOT_CONVERGED", flush=True)

print("CAM_AFTER", tuple(cam.location), "rot", tuple(cam.rotation_euler),
      "lens", cam.data.lens, flush=True)
xmin, xmax, ymin, ymax, depth = report("BBOX_AFTER")
assert xmin >= 0.05 and xmax <= 0.95 and ymin >= 0.05 and ymax <= 0.95, \
    "projection margin <5% after fit"

if FIT_ONLY:
    print("FIT_ONLY_DONE", flush=True)
    sys.exit(0)

# --- render settings: exactly as blend, asserted not changed ---
assert scene.render.engine == "BLENDER_EEVEE", scene.render.engine
assert scene.eevee.taa_render_samples == 4, scene.eevee.taa_render_samples
scene.render.resolution_x = 854
scene.render.resolution_y = 480
scene.render.resolution_percentage = 100
scene.render.film_transparent = True
scene.render.image_settings.file_format = "PNG"
scene.render.image_settings.color_mode = "RGBA"
scene.frame_start = 1
scene.frame_end = 48

os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(os.path.dirname(OFFICIAL), exist_ok=True)

# save fitted copy; copy=True leaves the original blend file untouched
bpy.ops.wm.save_as_mainfile(filepath=OFFICIAL, copy=True)
print("SAVED_OFFICIAL", OFFICIAL, flush=True)

t0 = time.time()
seq = 0
for frame in range(1, 48, 2):  # 1,3,...,47 -> 24 frames
    seq += 1
    scene.frame_set(frame)
    scene.render.filepath = os.path.join(OUT_DIR, f"frame_{seq:04d}.png")
    tf = time.time()
    bpy.ops.render.render(write_still=True)
    print(f"RENDERED seq {seq:04d} src_frame {frame} "
          f"{time.time()-tf:.1f}s elapsed {time.time()-t0:.1f}s", flush=True)
print("RENDER_DONE total_s", round(time.time() - t0, 1), "frames", seq, flush=True)
