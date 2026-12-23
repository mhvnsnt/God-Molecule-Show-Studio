"""Aperture-disc ray gate: sample points on lid-plane ellipse per eye, cast from
view directions; classify first hit. Gap = first hit is skin backface (interior
of head) or nothing, for rays through the aperture disc."""
import bpy, json, math, sys
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

SRC = sys.argv[sys.argv.index('--') + 1] if '--' in sys.argv else \
    '/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig/peanut_collision_rig.blend'
bpy.ops.wm.open_mainfile(filepath=SRC)
ao = bpy.data.objects['PeanutRig']
props = [k for k in ao.keys() if isinstance(ao[k], float)]

def evaluated(name):
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    o = bpy.data.objects[name]
    eo = o.evaluated_get(dg)
    me = eo.to_mesh()
    verts = np.array([tuple(eo.matrix_world @ v.co) for v in me.vertices])
    polys = [tuple(p.vertices) for p in me.polygons]
    eo.to_mesh_clear()
    return verts, polys

def setpose(pose):
    for p in props: ao[p] = float(pose.get(p, 0.0))
    ao.update_tag(); bpy.context.view_layer.update()

# aperture disc measured from front gap extent (measure_before): center xz = eye
# bbox center, lid plane y=-0.245, radii x 0.058 z 0.030
DISC = {'GNM_Eye_L': (0.1276, -0.245, 0.0165), 'GNM_Eye_R': (-0.1414, -0.245, 0.0186)}
RADII = (0.058, 0.030)

def disc_points(center, n=121):
    pts = []
    for i in range(n):
        for j in range(n):
            a = -1 + 2 * i / (n - 1); b = -1 + 2 * j / (n - 1)
            if a * a + b * b <= 1:
                pts.append((center[0] + a * RADII[0], center[1], center[2] + b * RADII[1]))
    cell = (2 * RADII[0] / (n - 1)) * (2 * RADII[1] / (n - 1)) * 1e6
    return pts, cell

def gate(pose, label):
    setpose(pose)
    trees = dict(STATIC)
    v, p = evaluated('Peanut')
    trees['Peanut'] = BVHTree.FromPolygons([Vector(x) for x in v], p)
    out = {}
    for eye, center in DISC.items():
        side = 1 if eye.endswith('_L') else -1
        views = {'front': (0, 1, 0), 'side': (-side, 0.30, 0), '3q': (-side * 0.55, 0.84, 0.08),
                 'top': (0, 0.72, -0.69), 'bottom': (0, 0.72, 0.69), 'inner': (side * 0.55, 0.84, 0.08)}
        pts, cell = disc_points(center)
        out[eye] = {}
        for vn, dirv in views.items():
            d = Vector(dirv).normalized()
            counts = {}
            for pt in pts:
                o = Vector(pt) - d * 0.55
                best = None
                for nm, t in trees.items():
                    loc, norm, idx, dist = t.ray_cast(o, d, 3.0)
                    if loc is not None and (best is None or dist < best[1]):
                        if nm == 'Peanut':
                            k = 'skin_back' if norm.dot(d) > 0.05 else 'skin'
                        elif 'Filler' in nm:
                            k = 'filler'
                        elif nm == eye:
                            k = 'globe'
                        else:
                            k = 'other'
                        best = (k, dist)
                k = best[0] if best else 'none'
                counts[k] = counts.get(k, 0) + 1
            out[eye][vn] = {k: round(v * cell) for k, v in counts.items()}
    print('GATE', label, json.dumps(out), flush=True)
    return out

setpose({})
STATIC = {}
for name in ['GNM_Eye_L', 'GNM_Eye_R', 'GNM_SocketFiller_L', 'GNM_SocketFiller_R']:
    if name in bpy.data.objects:
        v, p = evaluated(name)
        STATIC[name] = BVHTree.FromPolygons([Vector(x) for x in v], p)
res = {}
res['rest'] = gate({}, 'rest')
res['blink'] = gate({'blink': 1.0}, 'blink')
res['talk'] = gate({'jaw_open': 0.6, 'mouth_AA': 0.9, 'jawline': 0.5, 'nostril_flare': 0.7, 'brow_lower': 0.5}, 'talk')
res['squint_smile'] = gate({'squint': 0.8, 'smile': 0.8, 'cheek_raise': 0.6}, 'squint_smile')
setpose({})
out = sys.argv[sys.argv.index('--') + 2] if '--' in sys.argv and len(sys.argv) > sys.argv.index('--') + 2 else '/tmp/gate_disc.json'
json.dump(res, open(out, 'w'), indent=1)
print('GATE DONE', out)
