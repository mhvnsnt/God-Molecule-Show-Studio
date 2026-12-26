import bpy, json, math, itertools
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree

bpy.ops.wm.open_mainfile(filepath='/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig/peanut_collision_rig.blend')
dg = bpy.context.evaluated_depsgraph_get()

def mesh_arrays(name, pose=None):
    o = bpy.data.objects[name]
    if pose is not None and o.data.shape_keys:
        kb = o.data.shape_keys.key_blocks
        # direct key values (drivers off for measurement)
        for k in kb: k.value = 0.0
        for k, v in pose.items():
            if k in kb: kb[k].value = v
        bpy.context.view_layer.update()
        dg2 = bpy.context.evaluated_depsgraph_get()
        eo = o.evaluated_get(dg2)
    else:
        eo = o.evaluated_get(dg)
    me = eo.to_mesh()
    verts = np.array([tuple(eo.matrix_world @ v.co) for v in me.vertices])
    polys = [tuple(p.vertices) for p in me.polygons]
    eo.to_mesh_clear()
    return verts, polys

skin_v, skin_p = mesh_arrays('Peanut')
skin_tree = BVHTree.FromPolygons([Vector(v) for v in skin_v], skin_p)
# blink skin (blink_L + blink_R keys)
ao = bpy.data.objects['PeanutRig']
for k in ao.keys():
    if isinstance(ao[k], float): ao[k] = 0.0
ao['blink'] = 1.0
bpy.context.view_layer.update()
blink_v, _ = mesh_arrays('Peanut')
ao['blink'] = 0.0
bpy.context.view_layer.update()
print('blink skin moved mm', float(np.abs(blink_v - skin_v).max()) * 1000, flush=True)
blink_tree = BVHTree.FromPolygons([Vector(v) for v in blink_v], skin_p)
# restore
kb = bpy.data.objects['Peanut'].data.shape_keys.key_blocks
for k in kb: k.value = 0.0
bpy.context.view_layer.update()

eyes = {}
for name in ['GNM_Eye_L', 'GNM_Eye_R']:
    v, p = mesh_arrays(name)
    eyes[name] = {'v': v, 'p': p, 'center': (v.min(0) + v.max(0)) / 2, 'size': v.max(0) - v.min(0)}
    print(name, 'center', np.round(eyes[name]['center'], 4), 'size', np.round(eyes[name]['size'], 4), flush=True)

# filler unit sphere
def sphere(nu=48, nv=32):
    verts = []
    for i in range(nv + 1):
        phi = math.pi * i / nv
        for j in range(nu):
            th = 2 * math.pi * j / nu
            verts.append((math.sin(phi) * math.cos(th), math.sin(phi) * math.sin(th), math.cos(phi)))
    polys = []
    for i in range(nv):
        for j in range(nu):
            a = i * nu + j; b = i * nu + (j + 1) % nu; c = (i + 1) * nu + j; d = (i + 1) * nu + (j + 1) % nu
            polys.append((a, c, b)); polys.append((b, c, d))
    return np.array(verts), polys
sph_v, sph_p = sphere()

VIEWS = [('front', (0, 1, 0), (0, 0, 1)), ('side', None, (0, 0, 1)),
         ('3q', None, (0, 0, 1)), ('top', (0, 0.75, -0.66), (0, 1, 0)),
         ('bottom', (0, 0.75, 0.66), (0, -1, 0))]

def scan(eye_name, globe_v, filler_v, tree_skin, half=0.085, n=121):
    """returns dict view -> counts; first-hit classification"""
    side = 1 if eye_name.endswith('_L') else -1
    c = eyes[eye_name]['center']
    trees = {}
    trees['globe'] = BVHTree.FromPolygons([Vector(v) for v in globe_v], eyes[eye_name]['p'])
    if filler_v is not None:
        trees['filler'] = BVHTree.FromPolygons([Vector(v) for v in filler_v], sph_p)
    out = {}
    for label, dirv, up in VIEWS:
        if label == 'side': dirv = (-side, 0.25, 0)
        if label == '3q': dirv = (-side * 0.55, 0.84, 0.1)
        d = Vector(dirv).normalized()
        u = Vector(up).cross(d).normalized(); v = d.cross(u).normalized()
        origin0 = Vector(c) - d * 0.6
        counts = {}
        for i in range(n):
            for j in range(n):
                a = -half + 2 * half * i / (n - 1); b = -half + 2 * half * j / (n - 1)
                if (a / 0.072) ** 2 + (b / 0.048) ** 2 > 1: continue
                o = origin0 + u * a + v * b
                best = None
                loc, norm, idx, dist = tree_skin.ray_cast(o, d, 3.0)
                if loc is not None:
                    best = ('skin_back' if norm.dot(d) > 0.05 else 'skin', dist)
                for nm, t in trees.items():
                    loc, norm, idx, dist = t.ray_cast(o, d, 3.0)
                    if loc is not None and (best is None or dist < best[1]):
                        best = (nm, dist)
                if best and best[0] == 'skin_back':
                    hitp = o + d * best[1]
                    if (hitp - Vector(c)).length > 0.10: best = ('far_back', best[1])
                k = best[0] if best else 'none'
                counts[k] = counts.get(k, 0) + 1
        out[label] = counts
    return out

def transform(eye_name, sx, sy, sz, fwd, dx=0.0, dz=0.0):
    e = eyes[eye_name]; c = e['center']
    v = (e['v'] - c) * np.array([sx, sy, sz]) + c + np.array([dx, -fwd, dz])
    return v

def filler(eye_name, fx, fz, fy, back, dx=0.0, dz=0.0):
    e = eyes[eye_name]; c = e['center']; s = e['size'] / 2
    v = sph_v * np.array([s[0] * fx, s[1] * fy, s[2] * fz]) + c + np.array([dx, back, dz])
    return v

# baseline (coarser grid cell = (170/120)^2 = 2.007 mm2)
cell = (170 / 120) ** 2
for name in eyes:
    base = scan(name, eyes[name]['v'], None, skin_tree)
    print('BASE', name, {k: {kk: round(vv * cell) for kk, vv in v.items()} for k, v in base.items()}, flush=True)
    bl = scan(name, eyes[name]['v'], None, blink_tree)
    print('BASE_BLINK', name, {k: {kk: round(vv * cell) for kk, vv in v.items()} for k, v in bl.items()}, flush=True)

# search per eye: globe scale/fwd + filler size/back. Objective:
# gap = skin_back area summed front*3 + 3q*2 + side + top + bottom (mm2)
# bust = globe+filler first-hit where baseline was skin-front is hard per-cell here;
# proxy: blink-pose globe+filler visible area (must stay ~0) + globe front y limit.
# We also record front globe/filler/skin areas.
import sys
results = {}
for name in eyes:
    best = []
    for sx, sz, fwd in [(1.0,1.0,0.0),(1.10,1.04,0.012),(1.16,1.06,0.016),(1.22,1.08,0.020),(1.16,1.10,0.012),(1.28,1.12,0.024)]:
        gv = transform(name, sx, 1.05, sz, fwd)
        for fx, fz, back in [(1.30,1.22,0.028),(1.42,1.34,0.036),(1.55,1.45,0.045),(1.42,1.34,0.024)]:
            fv = filler(name, fx, fz, 1.05, back)
            r = scan(name, gv, fv, skin_tree)
            gap = sum(r[v].get('skin_back', 0) for v in r) * cell
            gap_w = (3*r['front'].get('skin_back',0) + 2*r['3q'].get('skin_back',0) + r['side'].get('skin_back',0)
                     + r['top'].get('skin_back',0) + r['bottom'].get('skin_back',0)) * cell
            bl = scan(name, gv, fv, blink_tree)
            blink_vis = sum(bl[v].get('globe',0)+bl[v].get('filler',0) for v in ['front','3q','side']) * cell
            front_y = float(gv[:,1].min())
            score = gap_w + 4 * blink_vis
            rec = dict(sx=sx, sz=sz, fwd=fwd, fx=fx, fz=fz, back=back, gap_mm2=round(gap), gap_w=round(gap_w),
                       blink_vis_mm2=round(blink_vis), globe_front_y=round(front_y,4),
                       front={k: round(v*cell) for k,v in r['front'].items()},
                       side={k: round(v*cell) for k,v in r['side'].items()},
                       tq={k: round(v*cell) for k,v in r['3q'].items()})
            best.append((score, rec))
            print('CAND', name, round(score), rec, flush=True)
    best.sort(key=lambda t: t[0])
    results[name] = [r for _, r in best[:6]]
    print('BEST', name, json.dumps(results[name][:3]), flush=True)
json.dump(results, open('/home/hatch/workspace/god-molecule-peanut-eye-dec23/search_eye.json','w'), indent=1)
print('SEARCH DONE')
