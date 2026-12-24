import bpy, sys, os, json
from bpy_extras.object_utils import world_to_camera_view
from mathutils import Vector

argv = sys.argv[sys.argv.index('--')+1:]
prop = argv[0]
base = os.path.expanduser('~/workspace/god-molecule-ep02-3d-dec22/props')
outdir = os.path.join(base, 'anim-v2', prop+'-loop')
official = os.path.join(base, 'official', prop+'-official.blend')
os.makedirs(outdir, exist_ok=True); os.makedirs(os.path.dirname(official), exist_ok=True)
sc = bpy.context.scene; cam = sc.camera
orig_loc = Vector(cam.location); orig_rot = tuple(cam.rotation_euler); orig_lens = cam.data.lens
hidden = []
for o in list(sc.objects):
    if o.name == 'preview_ground':
        o.hide_render = True; o.hide_viewport = True; hidden.append(o.name)
print('HIDDEN', hidden, flush=True)

# collect evaluated bound-box corners over all rendered source frames (odd 1..47)
pts = []
for fr in range(1, 48, 2):
    sc.frame_set(fr)
    dg = bpy.context.evaluated_depsgraph_get()
    for o in sc.objects:
        if o.type not in ('MESH','CURVE','FONT','SURFACE','META'): continue
        if o.hide_render or o.name == 'preview_ground': continue
        eo = o.evaluated_get(dg)
        for c in eo.bound_box:
            pts.append(eo.matrix_world @ Vector(c))
print('PTS', len(pts), flush=True)

def proj_bounds():
    bpy.context.view_layer.update()
    xs=[]; ys=[]
    for p in pts:
        q = world_to_camera_view(sc, cam, p); xs.append(q.x); ys.append(q.y)
    return min(xs), max(xs), min(ys), max(ys)

aspect = sc.render.resolution_x / sc.render.resolution_y
forward = cam.matrix_world.to_3x3() @ Vector((0,0,-1)); forward.normalize()
print('BEFORE x %.4f-%.4f y %.4f-%.4f' % proj_bounds(), flush=True)
TARGET = 0.88
pullback = 0.0
for it in range(6):
    xmin,xmax,ymin,ymax = proj_bounds()
    cx, cy = (xmin+xmax)/2, (ymin+ymax)/2
    span = max(xmax-xmin, ymax-ymin)
    print(f'ITER {it} x {xmin:.4f}-{xmax:.4f} y {ymin:.4f}-{ymax:.4f} span {span:.4f} shift {cam.data.shift_x:.4f},{cam.data.shift_y:.4f} pull {pullback:.3f}', flush=True)
    # center via lens shift (same angle/position)
    cam.data.shift_x += (cx - 0.5)
    cam.data.shift_y += (cy - 0.5) / aspect
    if span > TARGET:
        # approx subject distance from camera along forward to pts centroid
        cen = sum(pts, Vector()) / len(pts)
        dist = (cen - Vector(cam.location)).dot(forward)
        extra = dist * (span/TARGET - 1.0)
        pullback += extra
        cam.location = Vector(cam.location) - forward * extra
    else:
        break
xmin,xmax,ymin,ymax = proj_bounds()
print(f'FITTED x {xmin:.4f}-{xmax:.4f} y {ymin:.4f}-{ymax:.4f}', flush=True)
print('CAM orig', list(orig_loc), 'new', list(cam.location), 'rot', list(cam.rotation_euler), 'lens', cam.data.lens, 'shift', cam.data.shift_x, cam.data.shift_y, 'pullback', pullback, flush=True)
assert tuple(cam.rotation_euler) == orig_rot and cam.data.lens == orig_lens
assert xmin >= 0.05 and xmax <= 0.95 and ymin >= 0.05 and ymax <= 0.95, 'geometry fit failed'

# render settings: keep engine/AgX/samples; ensure PNG RGBA transparent 854x480
sc.render.resolution_x = 854; sc.render.resolution_y = 480; sc.render.resolution_percentage = 100
sc.render.film_transparent = True
sc.render.image_settings.file_format = 'PNG'
sc.render.image_settings.color_mode = 'RGBA'
sc.render.use_file_extension = True
print('ENGINE', sc.render.engine, 'view', sc.view_settings.view_transform, sc.view_settings.look, 'taa', sc.eevee.taa_render_samples, flush=True)

bpy.ops.wm.save_as_mainfile(filepath=official)
print('SAVED', official, flush=True)

seq = 0
for fr in range(1, 48, 2):
    seq += 1
    sc.frame_set(fr)
    sc.render.filepath = os.path.join(outdir, 'frame_%04d.png' % seq)
    bpy.ops.render.render(write_still=True)
    print(f'RENDERED seq {seq}/24 source_frame {fr}', flush=True)
print('DONE', prop, seq, flush=True)
