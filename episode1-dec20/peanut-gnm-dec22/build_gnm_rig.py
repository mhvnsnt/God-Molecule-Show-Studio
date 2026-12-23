import bpy, math, json, os
import numpy as np
from mathutils import Matrix, Vector

BASE = '/home/hatch/workspace/god-molecule-peanut-dec22'
OUT = '/home/hatch/workspace/god-molecule-peanut-gnm-dec22'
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
    cut |= (((cent[:,0]-cx)/(hw*0.97))**2 + ((cent[:,2]-cz)/(hh*0.88))**2 < 1.0) & (cent[:,1] < -0.18)
cut |= (((cent[:,0])/0.105)**2 + ((cent[:,2]+0.267)/0.016)**2 < 1.0) & (cent[:,1] < -0.26)
print('faces cut eye+mouth apertures:', int(cut.sum()), 'of', np_)
import bmesh
bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
bmesh.ops.delete(bm, geom=[bm.faces[i] for i in np.flatnonzero(cut)], context='FACES_ONLY')
bm.to_mesh(me); bm.free(); me.update()
print('verts after cut', len(me.vertices), 'polys', len(me.polygons))
# vertex order is preserved by FACES_ONLY delete; verify count
assert len(me.vertices) == n, 'vertex order/count changed by cut'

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

vg = obj.vertex_groups.new(name='head'); vg.add(list(range(n)), 1.0, 'REPLACE')
mod = obj.modifiers.new('Armature', 'ARMATURE'); mod.object = ao
obj.parent = ao

# ---- GNM-transferred shape keys on Peanut skin ----
obj.shape_key_add(name='Basis')
key_names = [k[4:] for k in pack.files if k.startswith('key_')]
for name in key_names:
    sk = obj.shape_key_add(name=name)
    delta = pack[f'key_{name}'].astype(np.float32)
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
TEETH_FRONT_Y = -0.355            # 14mm behind measured lip front -0.376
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
           lambda g: np.array([0,-0.24,-0.32]) + (mouth_xform(g) + np.array([0, 0.045, -0.028]) - np.array([0,-0.24,-0.32])) * 0.78, MATS['tongue'])

# donor eyes seated in measured almond apertures, front recessed 4mm behind lid plane
for side, (cx, cz), hw, hh in [('L', EYES['L'][0], EYES['L'][1], EYES['L'][2]),
                               ('R', EYES['R'][0], EYES['R'][1], EYES['R'][2])]:
    used = pack[f'donor_eye_{side}_used']
    g = gv[used]
    s_e = (hw*2) / (g[:,0].max() - g[:,0].min())
    gc = g.mean(0)
    front_y = -0.2496 + 0.010
    cy = front_y + (g[:,2].max() - gc[2]) * s_e
    def eye_xform(gg, s_e=s_e, gc=gc, cx=cx, cz=cz, cy=cy):
        out = np.empty_like(gg)
        out[:,0] = cx + (gg[:,0]-gc[0]) * s_e
        out[:,1] = cy - (gg[:,2]-gc[2]) * s_e
        out[:,2] = cz + (gg[:,1]-gc[1]) * s_e
        return out
    make_donor(f'GNM_Eye_{side}', f'eye_{side}', eye_xform, MATS['eye'], bone_name=f'eye_{side}')
    print(f'eye {side} scale {s_e:.3f} center_y {cy:.4f}')

# ---- GNM eyelid skin patches: anatomical lid material seated in the
# measured almond apertures, edges tucked behind Peanut skin. Blink is the
# GNM eyes_closed delta on donor topology. Not shells: real GNM skin mesh.
lid_mat = mat('GNM_LidSkin_Gold', (0.48,0.25,0.04), 0.45)
try: lid_mat.surface_render_method = 'DITHERED'
except Exception: pass
_vc = lid_mat.node_tree.nodes.new('ShaderNodeVertexColor'); _vc.layer_name = 'patch_alpha'
lid_mat.node_tree.links.new(_vc.outputs['Alpha'],
    lid_mat.node_tree.nodes['Principled BSDF'].inputs['Alpha'])
for side, (cx, cz), hw, hh in [('L', EYES['L'][0], EYES['L'][1], EYES['L'][2]),
                               ('R', EYES['R'][0], EYES['R'][1], EYES['R'][2])]:
    gcx = 0.0308 if side == 'L' else -0.0309
    sx = (hw*2) / 0.043; sz = (hh*2) / 0.014; sy = 2.87
    def lid_xform(gg, sx=sx, sz=sz, sy=sy, gcx=gcx, cx=cx, cz=cz):
        out = np.empty_like(gg)
        out[:,0] = cx + (gg[:,0]-gcx) * sx
        out[:,1] = -0.247 + (0.1217-gg[:,2]) * sy
        out[:,2] = cz + (gg[:,1]-0.3031) * sz
        return out
    o = make_donor(f'GNM_Lid_{side}', f'lid_{side}', lid_xform, lid_mat, bone_name=f'eye_{side}')
    sol = o.modifiers.new('LidThickness', 'SOLIDIFY'); sol.thickness = 0.004; sol.offset = 1.0
    _used = pack[f'donor_lid_{side}_used']; _g = gv[_used]
    _rn = np.hypot((_g[:,0]-gcx)/0.0215, (_g[:,1]-0.3031)/0.0075)
    _alpha = np.clip((2.35-_rn)/0.75, 0, 1).astype(np.float32)
    _ca = o.data.color_attributes.new(name='patch_alpha', type='FLOAT_COLOR', domain='POINT')
    _cols = np.ones((len(_used),4), dtype=np.float32); _cols[:,3] = _alpha
    _ca.data.foreach_set('color', _cols.ravel())
    used = pack[f'donor_lid_{side}_used']; v = lid_xform(gv[used])
    o.shape_key_add(name='Basis')
    sk = o.shape_key_add(name=f'blink_{side}'); sk.slider_max = 2.5
    d = pack[f'donorkey_blink_{side}'].astype(float)[used]
    dd = np.empty_like(d); dd[:,0] = d[:,0]*sx; dd[:,1] = -d[:,2]*sy; dd[:,2] = d[:,1]*sz
    sk.data.foreach_set('co', (v + dd).astype(np.float32).ravel()); sk.value = 0.0
    print(f'lid {side} sx {sx:.2f} sz {sz:.2f} blink travel {np.linalg.norm(dd,axis=1).max():.4f}')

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
for side in ('L','R'):
    drive(donor_objs[f'GNM_Lid_{side}'][0].data, f'blink_{side}',
          '1.45*(v if v>b else b)', [('v', f'blink_{side}'), ('b', 'blink')])
# jaw bone follows jaw_open (visual controller; deformation is GNM shape keys)
pb = ao.pose.bones['jaw']; pb.rotation_mode = 'XYZ'
fc = pb.driver_add('rotation_euler', 0)
var = fc.driver.variables.new(); var.name = 'v'; var.type = 'SINGLE_PROP'
var.targets[0].id = ao; var.targets[0].data_path = '["jaw_open"]'
fc.driver.expression = 'v*0.38'

ao['rig_method'] = 'GNM OpenXR basis transfer + GNM donor mouth_sock/teeth/gums/tongue/eyeballs, Mars oral-bridge law'
ao['lid_shells'] = False; ao['sphere_cavity'] = False; ao['box_teeth'] = False
os.makedirs(f'{OUT}/rig', exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=f'{OUT}/rig/peanut_gnm_rig.blend')
print('SAVED', f'{OUT}/rig/peanut_gnm_rig.blend')
print('objects', [o.name for o in bpy.context.scene.objects])
