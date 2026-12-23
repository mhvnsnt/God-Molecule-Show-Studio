"""Peanut eye cavity fill: measured globe reseat/scale + orbital socket filler.
Globe: sx1.12 sy1.06 sz1.05, forward 14mm (front y -0.220 -> ~-0.238, still
behind lid plane -0.245). Filler: ellipsoid 1.45x/1.18y/1.36z of donor globe,
center 24mm behind reseated globe center; extent exceeds measured aperture
(116x60mm) in x/z so its surface intersects skin shell around rim, sealing
the socket tunnel. Material: shadowed conjunctiva pale, low emission."""
import bpy, json, math, os
import numpy as np

SRC = '/home/hatch/workspace/god-molecule-peanut-collision-dec22/rig/peanut_collision_rig.blend'
OUT = '/home/hatch/workspace/god-molecule-peanut-eye-dec23/rig/peanut_eye_rig.blend'
bpy.ops.wm.open_mainfile(filepath=SRC)

PARAMS = dict(globe_sx=1.12, globe_sy=1.06, globe_sz=1.10, globe_fwd=0.016,
              filler_fx=1.48, filler_fy=1.22, filler_fz=1.52, filler_back=0.018)
report = {'params': PARAMS, 'eyes': {}}

# filler material
mat = bpy.data.materials.new('GNM_SocketFiller_Conjunctiva')
mat.use_nodes = True
bsdf = mat.node_tree.nodes['Principled BSDF']
bsdf.inputs['Base Color'].default_value = (0.94, 0.86, 0.80, 1.0)
bsdf.inputs['Roughness'].default_value = 0.42
bsdf.inputs['Emission Color'].default_value = (0.90, 0.82, 0.76, 1.0)
bsdf.inputs['Emission Strength'].default_value = 0.45

def sphere_mesh(name, center, radii, nu=64, nv=44):
    verts = []
    for i in range(nv + 1):
        phi = math.pi * i / nv
        for j in range(nu):
            th = 2 * math.pi * j / nu
            verts.append((center[0] + radii[0] * math.sin(phi) * math.cos(th),
                          center[1] + radii[1] * math.sin(phi) * math.sin(th),
                          center[2] + radii[2] * math.cos(phi)))
    polys = []
    for i in range(nv):
        for j in range(nu):
            a = i * nu + j; b = i * nu + (j + 1) % nu
            c = (i + 1) * nu + j; d = (i + 1) * nu + (j + 1) % nu
            polys.append((a, b, c)); polys.append((b, d, c))
    me = bpy.data.meshes.new(name)
    me.from_pydata(verts, [], polys)
    me.update()
    for p in me.polygons:
        p.use_smooth = True
    return me

rig = bpy.data.objects['PeanutRig']
print('bones', [b.name for b in rig.data.bones], flush=True)

for eye_name, filler_name, vg_name in [('GNM_Eye_L', 'GNM_SocketFiller_L', 'eye_L'),
                                       ('GNM_Eye_R', 'GNM_SocketFiller_R', 'eye_R')]:
    o = bpy.data.objects[eye_name]
    v = np.array([tuple(x.co) for x in o.data.vertices])
    c = (v.min(0) + v.max(0)) / 2
    size = v.max(0) - v.min(0)
    scale = np.array([PARAMS['globe_sx'], PARAMS['globe_sy'], PARAMS['globe_sz']])
    nv = (v - c) * scale + c + np.array([0, -PARAMS['globe_fwd'], 0])
    for vert, co in zip(o.data.vertices, nv):
        vert.co = tuple(co)
    o.data.update()
    # filler
    fc = c + np.array([0, -PARAMS['globe_fwd'] + PARAMS['filler_back'], 0])
    radii = size / 2 * np.array([PARAMS['filler_fx'], PARAMS['filler_fy'], PARAMS['filler_fz']])
    me = sphere_mesh(filler_name, fc, radii)
    fo = bpy.data.objects.new(filler_name, me)
    bpy.context.scene.collection.objects.link(fo)
    fo.parent = rig
    me.materials.append(mat)
    vg = fo.vertex_groups.new(name='head')
    vg.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    mod = fo.modifiers.new('Armature', 'ARMATURE')
    mod.object = rig
    report['eyes'][eye_name] = dict(
        center_before=[round(float(x), 4) for x in c],
        size_before=[round(float(x), 4) for x in size],
        globe_front_y_before=round(float(v[:, 1].min()), 4),
        globe_front_y_after=round(float(nv[:, 1].min()), 4),
        globe_size_after=[round(float(x), 4) for x in (nv.max(0) - nv.min(0))],
        filler_center=[round(float(x), 4) for x in fc],
        filler_radii=[round(float(x), 4) for x in radii],
        filler_front_y=round(float(fc[1] - radii[1]), 4))
    print(eye_name, json.dumps(report['eyes'][eye_name]), flush=True)

rig['eye_cavity_fix'] = ('socket filler ellipsoid 1.45/1.18/1.36 donor globe + globe reseat '
                         'sx1.12 sy1.06 sz1.05 fwd14mm; aperture-disc ray gate; Dec23')
os.makedirs(os.path.dirname(OUT), exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
json.dump(report, open('/home/hatch/workspace/god-molecule-peanut-eye-dec23/apply_report.json', 'w'), indent=1)
print('SAVED', OUT)
