import bpy, math, json, os
import numpy as np
from mathutils import Matrix, Vector

BASE = '/home/hatch/workspace/god-molecule-peanut-dec22'
OUT = '/home/hatch/workspace/god-molecule-peanut-fix-dec22'
BLINK_GAIN = 1.0  # calibrated by white-pixel closure gate in proof
pack = np.load(f'{OUT}/gnm_donor_pack.npz')
gv = pack['gnm_verts'].astype(float)

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=f'{BASE}/model/peanut_production.glb')
obj = [o for o in bpy.context.scene.objects if o.type == 'MESH'][0]
obj.name = 'Peanut'; obj.data.name = 'PeanutMesh'
obj.data.transform(Matrix.Rotation(-math.pi/2, 4, 'Z')); obj.data.update()
for im in bpy.data.images:
    if im.size[0] > 1024: im.scale(1024, 1024)
me = obj.data
n = len(me.vertices)
verts = np.empty(n*3, dtype=np.float32); me.vertices.foreach_get('co', verts); verts = verts.reshape(n, 3)

# ---- cut almond eye apertures + mouth aperture (measured ellipses) ----
EYES = {'L': ((0.1276, 0.0164), 0.0486, 0.0179), 'R': ((-0.1414, 0.0185), 0.0523, 0.0177)}
np_ = len(me.polygons)
cent = np.empty(np_*3, dtype=np.float32); me.polygons.foreach_get('center', cent); cent = cent.reshape(np_, 3)
cut = np.zeros(np_, bool)
for (cx, cz), hw, hh in EYES.values():
    cut |= (((cent[:,0]-cx)/(hw*1.12))**2 + ((cent[:,2]-cz)/(hh*1.30))**2 < 1.0) & (cent[:,1] < -0.18)
cut |= (((cent[:,0])/0.112)**2 + ((cent[:,2]+0.267)/0.019)**2 < 1.0) & (cent[:,1] < -0.26)
print('faces cut eye+mouth apertures:', int(cut.sum()), 'of', np_)
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bm.verts.ensure_lookup_table()
id_layer = bm.verts.layers.int.new('orig_id')
for i, v in enumerate(bm.verts): v[id_layer] = i
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(cut)], context='FACES_ONLY')
loose = [v for v in bm.verts if len(v.link_faces) == 0]
print('loose verts inside apertures removed:', len(loose))
bmesh.ops.delete(bm, geom=loose, context='VERTS')
bm.verts.ensure_lookup_table()
kept_ids = np.array([v[id_layer] for v in bm.verts], dtype=np.int64)
# boundary loops: project eye/mouth boundary verts onto measured ellipses,
# smooth y along the loop (kills jagged aperture triangles)
bnd = [v for v in bm.verts if any(len(e.link_faces) == 1 for e in v.link_edges)]
print('boundary verts:', len(bnd))
for v in bnd:
    x, y, z = v.co
    for (cx, cz), hw, hh in EYES.values():
        if abs(x-cx) < hw*1.25 and abs(z-cz) < hh*1.6 and y < -0.18:
            ang = math.atan2((z-cz)/(hh*1.30), (x-cx)/(hw*1.12))
            v.co.x = cx + math.cos(ang)*hw*1.12
            v.co.z = cz + math.sin(ang)*hh*1.30
    if abs(x) < 0.125 and abs(z+0.267) < 0.035 and y < -0.26:
        ang = math.atan2((z+0.267)/0.019, x/0.112)
        v.co.x = math.cos(ang)*0.112
        v.co.z = -0.267 + math.sin(ang)*0.019
# sliver-triangle cleanup in eye/mouth ROI: flip interior edges when the
# flip measurably improves worst triangle quality (computed, automatic)
def tri_q(a, b, c):
    ab = (b-a).length; bc = (c-b).length; ca = (a-c).length
    area = ((b-a).cross(c-a)).length * 0.5
    per = ab+bc+ca
    return 4*math.sqrt(3)*area/(per*per) if per > 0 else 0.0
def in_roi(co):
    if co.y > -0.12: return False
    for (cx, cz), hw, hh in EYES.values():
        if abs(co.x-cx) < hw*2.3 and abs(co.z-cz) < hh*4.2: return True
    return abs(co.x) < 0.17 and abs(co.z+0.267) < 0.11
flips = 0
for _pass in range(6):
    bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    todo = []
    for e in bm.edges:
        if len(e.link_faces) != 2: continue
        f1, f2 = e.link_faces
        if len(f1.verts) != 3 or len(f2.verts) != 3: continue
        quad = list({v.index: v for v in list(f1.verts)+list(f2.verts)}.values())
        if len(quad) != 4: continue
        if not in_roi(e.verts[0].co): continue
        others = [v for v in quad if v not in e.verts]
        if len(others) != 2: continue
        a, b = e.verts; c, d = others
        before = min(tri_q(a.co,b.co,c.co), tri_q(a.co,b.co,d.co))
        after = min(tri_q(c.co,d.co,a.co), tri_q(c.co,d.co,b.co))
        if after > before + 0.04 and before < 0.42:
            todo.append(e)
    if not todo: break
    done = 0
    for e in todo:
        try:
            bmesh.ops.flip_edges(bm, edges=[e]); done += 1
        except Exception:
            pass
    flips += done
    print('sliver flip pass', _pass, 'flipped', done)
    if done == 0: break
print('total edge flips:', flips)
# Taubin relax removed: per-vertex relax tore UV-seam duplicates apart.
bm.to_mesh(me); bm.free(); me.update()
n = len(me.vertices)
verts = np.empty(n*3, dtype=np.float32); me.vertices.foreach_get('co', verts); verts = verts.reshape(n, 3)
print('verts after cleanup', n, 'polys', len(me.polygons), 'kept_ids', len(kept_ids))
# triangle quality audit ROI + whole mesh
me.calc_loop_triangles()
qs = []
for t in me.loop_triangles:
    a, b, c = [me.vertices[i].co for i in t.vertices]
    qs.append(tri_q(a, b, c))
qs = np.array(qs)
print('tri quality min', round(float(qs.min()),4), 'p1', round(float(np.percentile(qs,1)),4),
      'median', round(float(np.median(qs)),4), 'slivers q<0.1:', int((qs<0.1).sum()), 'of', len(qs))
for p_ in me.polygons: p_.use_smooth = True

# ---- armature: root -> head -> jaw / eye_L / eye_R (Mars floating head) ----
arm = bpy.data.armatures.new('PeanutArmature')
ao = bpy.data.objects.new('PeanutRig', arm); bpy.context.scene.collection.objects.link(ao)
bpy.context.view_layer.objects.active = ao; ao.select_set(True); obj.select_set(False)
bpy.ops.object.mode_set(mode='EDIT')
def bone(name, head, tail, parent=None):
    b = arm.edit_bones.new(name); b.head = head; b.tail = tail
    if parent: b.parent = arm.edit_bones[parent]
    return b
bone('root', (0,0,-0.55), (0,0,-0.35))
bone('head', (0,0,-0.30), (0,0,0.25), 'root')
bone('jaw', (0,0.03,-0.16), (0,-0.30,-0.34), 'head')
bone('eye_L', (0.1276,-0.19,0.0164), (0.1276,-0.30,0.0164), 'head')
bone('eye_R', (-0.1414,-0.19,0.0185), (-0.1414,-0.30,0.0185), 'head')
bpy.ops.object.mode_set(mode='OBJECT')

vg = obj.vertex_groups.new(name='head')
_jw = np.clip((-0.267 - verts[:,2]) / 0.16, 0, 1)
_jw = _jw*_jw*(3-2*_jw)
_jw[verts[:,1] > -0.05] *= 0.35
for i in range(n):
    vg.add([i], float(1.0-_jw[i]), 'REPLACE')
jvg = obj.vertex_groups.new(name='jaw')
for i in range(n):
    if _jw[i] > 0.001: jvg.add([i], float(_jw[i]), 'REPLACE')
print('skin weights head+jaw normalized, jaw-weighted verts', int((_jw>0.001).sum()),
      'max jaw w', round(float(_jw.max()),3))
mod = obj.modifiers.new('Armature', 'ARMATURE'); mod.object = ao
obj.parent = ao

# ---- GNM-transferred shape keys on Peanut skin ----
obj.shape_key_add(name='Basis')
key_names = [k[4:] for k in pack.files if k.startswith('key_')]
for name in key_names:
    sk = obj.shape_key_add(name=name)
    delta = pack[f'key_{name}'].astype(np.float32)[kept_ids]
    co = (verts + delta).ravel()
    sk.data.foreach_set('co', co)
    sk.value = 0.0
    if name.startswith('blink'): sk.slider_max = 2.5
print('skin shape keys', key_names)

# ---- donor materials ----
def mat(name, color, rough=0.5, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color, 1); bs.inputs['Roughness'].default_value = rough
    if emit:
        bs.inputs['Emission Color'].default_value = (1,1,1,1)
        bs.inputs['Emission Strength'].default_value = emit
    return m
MATS = {'mouth_sock': mat('GNM_MouthSock_Cavity', (0.030,0.005,0.008), 0.9),
        'teeth': mat('GNM_Teeth_White', (0.92,0.90,0.84), 0.32),
        'gums': mat('GNM_Gums', (0.35,0.05,0.06), 0.55),
        'tongue': mat('GNM_Tongue', (0.32,0.06,0.08), 0.55),
        'eye': mat('GNM_Eye_WhiteGlow', (1,1,1), 0.15, emit=1.1)}

# ---- donor transforms (measured fit, Mars oral-bridge law) ----
S_MOUTH = 0.88 * 0.240 / 0.0829          # measured mouth width / GNM sock width
TEETH_FRONT_Y = -0.366            # 14mm behind measured lip front -0.376
def mouth_xform(g):
    """GNM (x,y up,z fwd) -> Blender, donor seated behind lip plane."""
    out = np.empty_like(g)
    out[:,0] = g[:,0] * S_MOUTH
    out[:,1] = TEETH_FRONT_Y + (0.1261 - g[:,2]) * S_MOUTH
    out[:,2] = -0.267 + (g[:,1] - 0.2315) * S_MOUTH
    return out
def mouth_delta(d):
    out = np.empty_like(d)
    out[:,0] = d[:,0] * S_MOUTH; out[:,1] = -d[:,2] * S_MOUTH; out[:,2] = d[:,1] * S_MOUTH
    return out

donor_objs = {}
def make_donor(name, pack_name, xform, material, bone_name='head'):
    used = pack[f'donor_{pack_name}_used']; faces = pack[f'donor_{pack_name}_faces']
    v = xform(gv[used])
    m = bpy.data.meshes.new(name + 'Mesh')
    m.from_pydata([tuple(x) for x in v], [], [tuple(f) for f in faces]); m.update()
    o = bpy.data.objects.new(name, m); bpy.context.scene.collection.objects.link(o)
    o.data.materials.append(material)
    for p in m.polygons: p.use_smooth = True
    g = o.vertex_groups.new(name=bone_name); g.add(list(range(len(v))), 1.0, 'REPLACE')
    mm = o.modifiers.new('Armature', 'ARMATURE'); mm.object = ao
    o.parent = ao
    donor_objs[name] = (o, used, v)
    print(name, 'verts', len(v), 'y front', round(float(v[:,1].min()),4), 'y back', round(float(v[:,1].max()),4))
    return o

make_donor('GNM_MouthSock', 'mouth_sock', mouth_xform, MATS['mouth_sock'])
make_donor('GNM_Teeth', 'teeth', mouth_xform, MATS['teeth'])
make_donor('GNM_Gums', 'gums', mouth_xform, MATS['gums'])
make_donor('GNM_Tongue', 'tongue',
           lambda g: np.array([0,-0.235,-0.325]) + (mouth_xform(g) + np.array([0, 0.055, -0.034]) - np.array([0,-0.235,-0.325])) * 0.60, MATS['tongue'])

# donor eyes seated in measured almond apertures, front recessed 4mm behind lid plane
for side, (cx, cz), hw, hh in [('L', EYES['L'][0], EYES['L'][1], EYES['L'][2]),
                               ('R', EYES['R'][0], EYES['R'][1], EYES['R'][2])]:
    used = pack[f'donor_eye_{side}_used']
    g = gv[used]
    s_e = (hw*2) / (g[:,0].max() - g[:,0].min())
    gc = g.mean(0)
    front_y = -0.2496 + 0.030
    cy = front_y + (g[:,2].max() - gc[2]) * s_e
    def eye_xform(gg, s_e=s_e, gc=gc, cx=cx, cz=cz, cy=cy):
        out = np.empty_like(gg)
        out[:,0] = cx + (gg[:,0]-gc[0]) * s_e
        out[:,1] = cy - (gg[:,2]-gc[2]) * s_e
        out[:,2] = cz + (gg[:,1]-gc[1]) * s_e
        return out
    make_donor(f'GNM_Eye_{side}', f'eye_{side}', eye_xform, MATS['eye'], bone_name=f'eye_{side}')
    print(f'eye {side} scale {s_e:.3f} center_y {cy:.4f}')

# Lid patch removed Dec22 fix: nonuniform-scaled donor patch sheared into
# shards. Blink = Peanut own lid skin (GNM-weighted globe slide in
# gnm_map.py) closing over GNM donor eyeballs. No patch, no shell.

# ---- donor shape keys: jaw/visemes from GNM basis on donor topology ----
for name in ['GNM_MouthSock', 'GNM_Teeth', 'GNM_Gums', 'GNM_Tongue']:
    o, used, v = donor_objs[name]
    o.shape_key_add(name='Basis')
    for dk in ['jaw_open', 'mouth_AA', 'mouth_OH', 'mouth_OO']:
        sk = o.shape_key_add(name=dk)
        d = mouth_delta(pack[f'donorkey_{dk}'].astype(float)[used])
        sk.data.foreach_set('co', (v + d).astype(np.float32).ravel()); sk.value = 0.0
o, used, v = donor_objs['GNM_Tongue']
sk = o.shape_key_add(name='tongue_out')
d = mouth_delta(pack['donorkey_tongue_out'].astype(float)[used])
sk.data.foreach_set('co', (v + d).astype(np.float32).ravel()); sk.value = 0.0

# ---- controllers + drivers ----
props = ['blink', 'tongue_out'] + key_names
for p in props: ao[p] = 0.0
def drive(sk_owner_mesh, key_name, expr, var_props):
    sk = sk_owner_mesh.shape_keys.key_blocks[key_name]
    fc = sk.driver_add('value')
    for nm, prop in var_props:
        var = fc.driver.variables.new(); var.name = nm; var.type = 'SINGLE_PROP'
        var.targets[0].id = ao; var.targets[0].data_path = f'["{prop}"]'
    fc.driver.expression = expr
for name in key_names:
    if name in ('blink_L', 'blink_R'):
        drive(me, name, f'{BLINK_GAIN}*(v if v>b else b)', [('v', name), ('b', 'blink')])
    else:
        drive(me, name, 'v', [('v', name)])
for name in ['GNM_MouthSock', 'GNM_Teeth', 'GNM_Gums', 'GNM_Tongue']:
    o = donor_objs[name][0]
    for dk in ['jaw_open', 'mouth_AA', 'mouth_OH', 'mouth_OO']:
        drive(o.data, dk, 'v', [('v', dk)])
drive(donor_objs['GNM_Tongue'][0].data, 'tongue_out', 'v', [('v', 'tongue_out')])
# jaw bone follows jaw_open (visual controller; deformation is GNM shape keys)
pb = ao.pose.bones['jaw']; pb.rotation_mode = 'XYZ'
fc = pb.driver_add('rotation_euler', 0)
var = fc.driver.variables.new(); var.name = 'v'; var.type = 'SINGLE_PROP'
var.targets[0].id = ao; var.targets[0].data_path = '["jaw_open"]'
fc.driver.expression = 'v*0.0'  # morph jaw; bone weights ready, no double deform

for _o in [obj] + [v[0] for v in donor_objs.values()]:
    _wn = _o.modifiers.new('WeightedNormal', 'WEIGHTED_NORMAL')
    _wn.weight = 50; _wn.keep_sharp = True
ao['rig_method'] = 'GNM OpenXR basis transfer + GNM donor mouth_sock/teeth/gums/tongue/eyeballs, Mars oral-bridge law'
ao['lid_shells'] = False; ao['sphere_cavity'] = False; ao['box_teeth'] = False
os.makedirs(f'{OUT}/rig', exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
print('SAVED', f'{OUT}/rig/peanut_gnm_rig.blend')
print('objects', [o.name for o in bpy.context.scene.objects])
