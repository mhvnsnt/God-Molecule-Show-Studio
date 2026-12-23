#!/usr/bin/env python3
"""GNM -> Peanut mapping, Mars method.

Measured Peanut landmarks (measure_peanut.py, texture-white almond clusters,
dark mouth seam band, nose tip, chin) define local frames. GNM OpenXR named
expression basis deltas are transferred by normalized-coordinate nearest
correspondence inside each frame (eye L/R, mouth), scaled by the head-height
ratio. No gaussian sculpting, no lid shells, no ellipsoid cavity, no box teeth:
donor geometry is GNM mouth_sock / teeth / gums / tongue / eyeballs.
"""
import json
import numpy as np
from scipy.spatial import cKDTree

OUT = '/home/hatch/workspace/god-molecule-peanut-gnm-dec22'
GNM = '/home/hatch/workspace/god-molecule-wave5-gnm/data/gnm_openxr_head.npz'
S = 0.981 / 0.342  # Peanut head height / GNM template height = 2.868

# Measured landmarks, Blender coords (x side, y fwd=-, z up)
EYE_L = dict(c=(0.1276, -0.2425, 0.0164), hw=0.0486, hh=0.0179, front_y=-0.2496)
EYE_R = dict(c=(-0.1414, -0.2381, 0.0185), hw=0.0523, hh=0.0177, front_y=-0.2495)
MOUTH = dict(c=(0.0, -0.370, -0.267), hw=0.120, hh=0.050, front_y=-0.376)
# GNM frame anchors (x side, y up, z fwd)
G_EYE_L = dict(c=(0.0308, 0.3031), hw=0.0215, hh=0.0075)
G_EYE_R = dict(c=(-0.0309, 0.3031), hw=0.0215, hh=0.0075)
G_MOUTH = dict(c=(0.0, 0.2315), hw=0.0243, hh=0.0200)

z = np.load(GNM)
gv = z['template_vertex_positions'].astype(float)
basis = z['expression_basis'].astype(float)
enames = list(z['expression_names'])
groups = z['vertex_groups']; gnames = list(z['vertex_group_names'])
tris = z['triangles'].astype(np.int32)

def grp(name): return groups[gnames.index(name)] > 0.5
def delta_of(*terms):
    """terms: (name, weight) -> GNM-space delta (V,3)"""
    d = np.zeros_like(gv)
    for name, w in terms:
        d += basis[enames.index(name)] * w
    return d

p = np.load(f'{OUT}/peanut_measured.npz')
pv, pn = p['verts'], p['norms']

def transfer(gdelta, frame, gframe, cand_mask, radius, k=8, eps=0.05, dscale=1.0):
    """Map GNM delta onto Peanut verts via normalized (u,w) nearest neighbour."""
    cand = np.flatnonzero(cand_mask)
    gu = (gv[cand, 0] - gframe['c'][0]) / gframe['hw']
    gw = (gv[cand, 1] - gframe['c'][1]) / gframe['hh']
    tree = cKDTree(np.stack([gu, gw], 1))
    pu = (pv[:, 0] - frame['c'][0]) / frame['hw']
    pw = (pv[:, 2] - frame['c'][2]) / frame['hh']
    r = np.hypot(pu, pw)
    sel = (r < radius) & (pn[:, 1] < -0.10) & (pv[:, 1] < -0.08)
    out = np.zeros_like(pv)
    idx = np.flatnonzero(sel)
    dist, nn = tree.query(np.stack([pu[idx], pw[idx]], 1), k=k)
    wgt = 1.0 / (dist + eps) ** 2
    wgt /= wgt.sum(1, keepdims=True)
    gd = np.einsum('nk,nkc->nc', wgt, gdelta[cand[nn]]) * S * dscale
    # GNM (x side, y up, z fwd) -> Blender (x, -z, y)
    out[idx, 0] = gd[:, 0]; out[idx, 1] = -gd[:, 2]; out[idx, 2] = gd[:, 1]
    # taper at frame edge so the transfer window never tears
    t = np.clip((radius - r[idx]) / (0.35 * radius), 0, 1)
    out[idx] *= (t * t * (3 - 2 * t))[:, None]
    return out

skin = grp('skin')
eyeL_cand = skin & (gv[:, 0] > 0.0) & (np.abs(gv[:, 1] - 0.3031) < 0.045)
eyeR_cand = skin & (gv[:, 0] < 0.0) & (np.abs(gv[:, 1] - 0.3031) < 0.045)
mouth_cand = skin & (gv[:, 1] < 0.285)

def eye_key(terms, side, hh_g=None, **kw):
    gl = dict(G_EYE_L); gr = dict(G_EYE_R)
    if hh_g: gl['hh'] = hh_g; gr['hh'] = hh_g
    if side == 'L':
        return transfer(delta_of(*terms), EYE_L, gl, eyeL_cand, 3.2, **kw)
    return transfer(delta_of(*terms), EYE_R, gr, eyeR_cand, 3.2, **kw)

def mouth_key(terms):
    return transfer(delta_of(*terms), MOUTH, G_MOUTH, mouth_cand, 3.0)

def both_eyes(l_terms, r_terms):
    return eye_key(l_terms, 'L') + eye_key(r_terms, 'R')

keys = {}
keys['blink_L'] = eye_key([('eyes_closed_l', 1.0)], 'L', hh_g=0.0022, k=3, eps=0.02, dscale=1.35)
keys['blink_R'] = eye_key([('eyes_closed_r', 1.0)], 'R', hh_g=0.0022, k=3, eps=0.02, dscale=1.35)
keys['jaw_open'] = mouth_key([('jaw_drop', 1.0)])
keys['mouth_AA'] = mouth_key([('jaw_drop', 0.85), ('lip_stretcher_l', 0.4), ('lip_stretcher_r', 0.4)])
keys['mouth_OH'] = mouth_key([('jaw_drop', 0.55), ('lip_funneler_lb', 0.7), ('lip_funneler_lt', 0.7),
                              ('lip_funneler_rb', 0.7), ('lip_funneler_rt', 0.7)])
keys['mouth_OO'] = mouth_key([('lip_pucker_l', 1.0), ('lip_pucker_r', 1.0), ('jaw_drop', 0.18)])
keys['mouth_EE'] = mouth_key([('lip_stretcher_l', 1.0), ('lip_stretcher_r', 1.0), ('jaw_drop', 0.15)])
keys['mouth_MM'] = mouth_key([('lip_pressor_l', 1.0), ('lip_pressor_r', 1.0), ('lips_toward', 0.7)])
keys['mouth_FV'] = mouth_key([('lip_suck_lb', 1.0), ('lip_suck_rb', 1.0), ('chin_raiser_b', 0.6)])
keys['smile'] = mouth_key([('lip_corner_puller_l', 1.0), ('lip_corner_puller_r', 1.0),
                            ('cheek_raiser_l', 0.6), ('cheek_raiser_r', 0.6)])
keys['frown'] = mouth_key([('lip_corner_depressor_l', 1.0), ('lip_corner_depressor_r', 1.0)])
keys['brow_raise'] = both_eyes([('inner_brow_raiser_l', 1.0), ('outer_brow_raiser_l', 1.0)],
                               [('inner_brow_raiser_r', 1.0), ('outer_brow_raiser_r', 1.0)])
keys['brow_furrow'] = both_eyes([('brow_lowerer_l', 1.0)], [('brow_lowerer_r', 1.0)])
keys['squint'] = both_eyes([('lid_tightener_l', 1.0), ('cheek_raiser_l', 0.7)],
                           [('lid_tightener_r', 1.0), ('cheek_raiser_r', 0.7)])
keys['cheek_raise'] = mouth_key([('cheek_raiser_l', 1.0), ('cheek_raiser_r', 1.0)])
keys['nose_wrinkle'] = mouth_key([('nose_wrinkler_l', 1.0), ('nose_wrinkler_r', 1.0)])

# Donor geometry subsets (GNM topology preserved exactly)
def submesh(mask):
    f = tris[np.all(mask[tris], axis=1)]
    used = np.unique(f)
    remap = np.full(len(gv), -1, dtype=np.int32); remap[used] = np.arange(len(used))
    return used, remap[f]

donors = {}
for name, mask in [('mouth_sock', grp('mouth_sock')), ('teeth', grp('teeth')),
                   ('gums', grp('gums')), ('tongue', grp('tongue')),
                   ('eye_L', grp('left_eye')), ('eye_R', grp('right_eye')),
                   ('upper_teeth_gums', grp('upper_teeth_and_gums')),
                   ('lower_teeth_gums', grp('lower_teeth_and_gums')),
                   ('lid_L', grp('skin') & (gv[:,0] > 0) &
                    (np.hypot((gv[:,0]-0.0308)/0.0215, (gv[:,1]-0.3031)/0.0075) < 2.4)),
                   ('lid_R', grp('skin') & (gv[:,0] < 0) &
                    (np.hypot((gv[:,0]+0.0309)/0.0215, (gv[:,1]-0.3031)/0.0075) < 2.4))]:
    used, faces = submesh(mask)
    donors[name] = (used, faces)
    print(name, 'verts', len(used), 'faces', len(faces))

# Donor jaw/viseme deltas in GNM space (applied on donor topology, Mars law:
# upper teeth/gums rigid zero, lower follows jaw_drop)
donor_keys = {
    'jaw_open': delta_of(('jaw_drop', 1.0)),
    'mouth_AA': delta_of(('jaw_drop', 0.85)),
    'mouth_OH': delta_of(('jaw_drop', 0.55)),
    'mouth_OO': delta_of(('jaw_drop', 0.18)),
    'tongue_out': delta_of(('tongue_out', 1.0)),
    'blink_L': delta_of(('eyes_closed_l', 1.0)),
    'blink_R': delta_of(('eyes_closed_r', 1.0)),
}
upper = grp('upper_teeth_and_gums')
for k in donor_keys:
    donor_keys[k][upper] = 0.0

# Laplacian smoothing over production-mesh adjacency (corrective smoothing,
# removes mapping-gradient tearing around mouth/eyes; computed, not sculpted)
import struct as _st, json as _js
_buf = open('/home/hatch/workspace/god-molecule-peanut-dec22/model/peanut_production.glb','rb').read()
_jl = _st.unpack('<I', _buf[12:16])[0]; _g = _js.loads(_buf[20:20+_jl]); _bin = _buf[20+_jl+8:]
_prim = _g['meshes'][0]['primitives'][0]; _ai = _prim['indices']
_a = _g['accessors'][_ai]; _bv = _g['bufferViews'][_a['bufferView']]
_faces = np.frombuffer(_bin, dtype='u4', count=_a['count'],
                       offset=_bv.get('byteOffset',0)+_a.get('byteOffset',0)).reshape(-1,3)
from scipy.sparse import coo_matrix
_e = np.vstack([_faces[:,[0,1]], _faces[:,[1,2]], _faces[:,[2,0]]])
_e = np.vstack([_e, _e[:,::-1]])
_adj = coo_matrix((np.ones(len(_e)), (_e[:,0], _e[:,1])), shape=(len(pv), len(pv))).tocsr()
_adj.data[:] = 1.0
_deg = np.asarray(_adj.sum(1)).ravel(); _deg[_deg==0] = 1
for _name in list(keys):
    _d = keys[_name].copy()
    _iters = 4 if _name.startswith('blink') else 10
    for _ in range(_iters):
        _avg = (_adj @ _d) / _deg[:,None]
        _d = _d + 0.35 * (_avg - _d)
    keys[_name] = _d
    print('smoothed', _name, 'max travel', round(float(np.linalg.norm(_d,axis=1).max()),4))

# Blink: GNM eyes_closed field weights a lid-over-globe spherical slide.
# Lid skin rotates around the measured donor eyeball center (anatomical lid
# motion over the globe), weighted per-vertex by the transferred GNM blink
# delta. No shells: Peanut's own lid skin closes over the donor eyeball.
for _side, _cx, _cy, _cz in [('L', 0.1276, -0.205, 0.0164), ('R', -0.1414, -0.202, 0.0185)]:
    _d = keys[f'blink_{_side}']
    _w = np.clip(-_d[:,2] / 0.030, 0, 1)
    _sel = (_w > 0.02) & (np.abs(pv[:,0]-_cx) < 0.085) & (pv[:,1] < -0.15)
    _dy = pv[_sel,1] - _cy; _dz = pv[_sel,2] - _cz
    _r = np.hypot(_dy, _dz) * 0.99
    _phi = np.arctan2(_dz, -_dy)
    _theta = 0.72 * _w[_sel]          # measured almond angular height ~0.68 rad
    _phi2 = _phi - _theta
    _new = pv[_sel].copy()
    _new[:,1] = _cy - _r * np.cos(_phi2)
    _new[:,2] = _cz + _r * np.sin(_phi2)
    _d2 = np.zeros_like(_d)
    _d2[_sel] = _new - pv[_sel]
    # keep GNM lateral/depth nuance at 25%
    _d2[_sel,0] += _d[_sel,0] * 0.25
    keys[f'blink_{_side}'] = _d2
    print('blink globe slide', _side, 'verts', int(_sel.sum()),
          'max travel', round(float(np.linalg.norm(_d2,axis=1).max()),4))

save = {f'key_{k}': v.astype(np.float32) for k, v in keys.items()}
save.update({f'donor_{k}_used': v[0] for k, v in donors.items()})
save.update({f'donor_{k}_faces': v[1] for k, v in donors.items()})
save.update({f'donorkey_{k}': v.astype(np.float32) for k, v in donor_keys.items()})
save['gnm_verts'] = gv.astype(np.float32)
np.savez(f'{OUT}/gnm_donor_pack.npz', **save)

report = {'scale': S, 'eye_L': EYE_L, 'eye_R': EYE_R, 'mouth': MOUTH,
          'key_max_travel': {k: float(np.linalg.norm(v, axis=1).max()) for k, v in keys.items()},
          'key_moving_verts': {k: int((np.linalg.norm(v, axis=1) > 0.001).sum()) for k, v in keys.items()}}
json.dump(report, open(f'{OUT}/gnm_mapping_report.json', 'w'), indent=1)
print(json.dumps(report, indent=1))
