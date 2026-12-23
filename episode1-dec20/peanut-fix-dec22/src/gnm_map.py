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

OUT = '/home/hatch/workspace/god-molecule-peanut-fix-dec22'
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

# ---- Whole-face anatomy transfer (Dec22 owner: talk whole face) ----
# Global measured-anchor affine correspondence GNM<->Peanut, kNN transfer of
# named GNM basis for brows / cheeks / nose / jawline / chin / lips, so talk
# moves the whole face, not only eye+mouth windows. Anchors measured above
# plus nose tip / chin / jaw angles computed from the mesh itself.
def _nose_tip(v, nrm):
    m=(np.abs(v[:,0])<0.05)&(v[:,2]>-0.20)&(v[:,2]<0.05)
    return v[np.argmin(np.where(m, v[:,1], 9))]
def _chin(v):
    m=(np.abs(v[:,0])<0.06)&(v[:,1]<-0.10)
    return v[np.argmin(np.where(m, v[:,2], 9))]
_p_nose=_nose_tip(pv,pn); _p_chin=_chin(pv)
_g_skin=gv[skin]
_g_nose=_g_skin[np.argmax(np.where((np.abs(_g_skin[:,0])<0.01)&(_g_skin[:,1]>0.24)&(_g_skin[:,1]<0.30),_g_skin[:,2],-9))]
_g_chin=_g_skin[np.argmin(np.where((np.abs(_g_skin[:,0])<0.02)&(_g_skin[:,2]>0.05),_g_skin[:,1],9))]
# anchor pairs: Peanut (x,y fwd=-,z up) <-> GNM (x,y up,z fwd)
_anch_p=np.array([[0.1276,-0.2496,0.0164],[-0.1414,-0.2495,0.0185],
                  [0.0,-0.376,-0.267],_p_nose,_p_chin,
                  [0.1276,-0.24,0.085],[-0.1414,-0.24,0.085],   # brow L/R above eyes
                  [0.24,-0.18,-0.16],[-0.24,-0.18,-0.16],       # cheek/zygomatic
                  [0.20,-0.10,-0.34],[-0.20,-0.10,-0.34]])      # jaw angles
_anch_g=np.array([[0.0308,0.3031,0.1217],[-0.0309,0.3031,0.1217],
                  [0.0,0.2315,0.1261],_g_nose,_g_chin,
                  [0.0308,0.325,0.118],[-0.0309,0.325,0.118],
                  [0.062,0.265,0.085],[-0.062,0.265,0.085],
                  [0.055,0.205,0.045],[-0.055,0.205,0.045]])
print('anchors nose peanut',_p_nose.round(4),'gnm',_g_nose.round(4),'chin peanut',_p_chin.round(4),'gnm',_g_chin.round(4))
# affine Peanut->GNM least squares
_A=np.hstack([_anch_p,np.ones((len(_anch_p),1))])
_coef,_res,_,_=np.linalg.lstsq(_A,_anch_g,rcond=None)
_pv_g=np.hstack([pv,np.ones((len(pv),1))])@_coef
print('affine anchor residual max',float(np.abs(_A@_coef-_anch_g).max()))
_g_cand=np.flatnonzero(skin)
_norm=np.array([1/0.075,1/0.16,1/0.14])
_tree=cKDTree(gv[_g_cand]*_norm)
_dist,_nn=_tree.query(_pv_g*_norm,k=8)
_wgt=1.0/(_dist+0.02)**2; _wgt/=_wgt.sum(1,keepdims=True)
_front=np.clip((-pn[:,1]-0.02)/0.45,0,1)
_face=np.clip((0.16-np.abs(_pv_g[:,1]-0.26))/0.06,0,1)  # face band taper
_taper=_front*_face
def global_key(terms):
    gd=delta_of(*terms)
    out=np.zeros_like(pv)
    d=np.einsum('nk,nkc->nc',_wgt,gd[_g_cand[_nn]])*S
    out[:,0]=d[:,0]; out[:,1]=-d[:,2]; out[:,2]=d[:,1]
    return out*_taper[:,None]
keys['brow_inner_raise']=global_key([('inner_brow_raiser_l',1.0),('inner_brow_raiser_r',1.0)])
keys['brow_outer_raise']=global_key([('outer_brow_raiser_l',1.0),('outer_brow_raiser_r',1.0)])
keys['brow_lower']=global_key([('brow_lowerer_l',1.0),('brow_lowerer_r',1.0)])
keys['cheek_puff']=global_key([('cheek_puff_l',1.0),('cheek_puff_r',1.0)])
keys['cheek_suck']=global_key([('cheek_suck_l',1.0),('cheek_suck_r',1.0)])
keys['cheek_raise']=global_key([('cheek_raiser_l',1.0),('cheek_raiser_r',1.0)])
keys['nose_wrinkle']=global_key([('nose_wrinkler_l',1.0),('nose_wrinkler_r',1.0)])
keys['upper_lip_raise']=global_key([('upper_lip_raiser_l',1.0),('upper_lip_raiser_r',1.0)])
keys['lower_lip_depress']=global_key([('lower_lip_depressor_l',1.0),('lower_lip_depressor_r',1.0)])
keys['chin_raise']=global_key([('chin_raiser_b',1.0),('chin_raiser_t',0.6)])
keys['jawline']=global_key([('jaw_drop',1.0),('chin_raiser_b',0.35)])
keys['jaw_thrust']=global_key([('jaw_thrust',1.0)])
keys['jaw_side_L']=global_key([('jaw_sideways_left',1.0)])
keys['jaw_side_R']=global_key([('jaw_sideways_right',1.0)])
keys['dimpler']=global_key([('dimpler_l',1.0),('dimpler_r',1.0)])
keys['lip_tighten']=global_key([('lip_tightener_l',1.0),('lip_tightener_r',1.0)])
keys['upper_lid_raise']=global_key([('upper_lid_raiser_l',1.0),('upper_lid_raiser_r',1.0)])
# Nostril flare: GNM/OpenXR has no nostril-flare basis (Mars precedent:
# authored from measured anatomy). Wing centers measured from mesh band
# below nose tip; flare = outward+up+forward falloff, magnitude from
# measured wing width. Laplacian smoothed with the other keys below.
for _side,_sgn in [('L',1.0),('R',-1.0)]:
    _band=(np.sign(pv[:,0])==_sgn)&(np.abs(pv[:,0])>0.015)&(np.abs(pv[:,0])<0.092)&\
          (pv[:,2]<_p_nose[2]-0.01)&(pv[:,2]>_p_nose[2]-0.13)&(pn[:,1]<-0.15)
    _q=pv[_band]
    _wing=_q[np.argmax(np.abs(_q[:,0]))]
    _ww=float(np.abs(_q[:,0]).max()-np.abs(_q[:,0]).min())
    _r=np.hypot((pv[:,0]-_wing[0])/0.036,(pv[:,2]-_wing[2])/0.040)
    _fall=np.exp(-_r**2)*np.clip((-pn[:,1])/0.5,0,1)
    _d=np.zeros_like(pv)
    _mag=max(0.006,_ww*0.16)
    _d[:,0]=_sgn*_mag*_fall
    _d[:,2]=_mag*0.45*_fall
    _d[:,1]=-_mag*0.35*_fall
    keys[f'nostril_flare_{_side}']=_d
    print('nostril',_side,'wing',_wing.round(4),'width',round(_ww,4),'flare mag',round(_mag,4))
keys['nostril_flare']=keys['nostril_flare_L']+keys['nostril_flare_R']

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

# Blink v2 (Dec22 owner fix): full-width measured lid-over-globe slide.
# Weight field is computed from measured almond coordinates (u across the
# whole eye width incl. corners, w vertical), C1 smoothstep tapers, so the
# lid margin travels past the lower almond line at every x across the eye,
# not only where the GNM delta happened to be large. Theta is measured:
# angular travel from upper margin (w=+0.88) to below lower margin (w=-1.25)
# around the measured eyeball center.
def _ss(a,b,x):
    t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
for _side,_cx,_cy,_cz,_hw,_hh in [('L',0.1276,-0.205,0.0164,0.0486,0.0179),
                                   ('R',-0.1414,-0.202,0.0185,0.0523,0.0177)]:
    _d=keys[f'blink_{_side}']
    _u=(pv[:,0]-_cx)/_hw; _w=(pv[:,2]-_cz)/_hh
    _across=1.0-_ss(1.05,1.95,np.abs(_u))          # full across whole eye
    _vert=_ss(-0.35,0.55,_w)*(1.0-_ss(1.30,3.6,_w)) # margin full, brow taper
    _gnm=np.clip(-_d[:,2]/0.030,0,1)
    _weight=np.clip(np.maximum(_across*_vert, 0.55*_gnm*_across),0,1)
    _sel=(_weight>0.01)&(pv[:,1]<-0.13)&(np.abs(_u)<2.2)&(_w>-0.6)&(_w<3.4)
    _dy=pv[_sel,1]-_cy; _dz=pv[_sel,2]-_cz
    _r=np.hypot(_dy,_dz)*1.0
    _phi=np.arctan2(_dz,-_dy)
    _phi_top=np.arctan2(_hh*0.88, -(-0.2496-_cy))
    _phi_bot=np.arctan2(-_hh*1.30, -(-0.2496-_cy))
    _theta_full=float(_phi_top-_phi_bot)*1.38  # Peanut own lid skin full closure over donor globe
    _theta=_theta_full*_weight[_sel]
    _phi2=_phi-_theta
    _new=pv[_sel].copy()
    _new[:,1]=_cy-_r*np.cos(_phi2)
    _new[:,2]=_cz+_r*np.sin(_phi2)
    _d2=np.zeros_like(_d)
    _d2[_sel]=_new-pv[_sel]
    _d2[_sel,0]+=_d[_sel,0]*0.20*_weight[_sel]
    # lower-lid raise: measured 18% of almond height, corners included
    _low=(np.abs(_u)<1.25)&(_w>-2.2)&(_w<-0.55)&(pv[:,1]<-0.15)
    _lw=(1.0-_ss(0.95,1.25,np.abs(_u)))*_ss(-2.2,-1.15,_w)*(1.0-_ss(-0.95,-0.55,_w))
    _d2[_low,2]+=_hh*0.58*_lw[_low]
    _d2[_low,1]-=0.002*_lw[_low]
    # margin tuck: lid edge settles back onto lower lid, no see-through slit
    _tuck=_sel&(np.abs(_u)<1.15)&(_w>0.35)&(_w<1.75)
    _d2[_tuck,1]-=0.024  # margin stays in front of lower lid*(1.0-_ss(0.85,1.15,np.abs(_u[_tuck])))
    # Laplacian-smooth the slide delta (topology cleanup, no crumple),
    # margin verts keep >=92% travel so closure is not smoothed away
    _margin=_sel&(np.abs(_u)<1.02)&(_w>0.45)&(_w<1.35)
    _keep=_d2.copy()
    for _ in range(22):
        _avg=(_adj@_d2)/_deg[:,None]
        _d2=_d2+0.38*(_avg-_d2)
        _d2[_margin]=np.where(np.abs(_keep[_margin])>np.abs(_d2[_margin])*0.92,
                               _keep[_margin]*0.96,_d2[_margin])
    keys[f'blink_{_side}']=_d2
    _mz=pv[_margin,2]+_d2[_margin,2]
    print('blink v2',_side,'verts',int(_sel.sum()),'theta_full',round(_theta_full,3),
          'margin z max after',round(float(_mz.max()),4),'lower line',round(_cz-_hh,4),
          'max travel',round(float(np.linalg.norm(_d2,axis=1).max()),4))

# Weld-duplicate delta averaging: production mesh has ~10k UV-seam duplicate
# verts; Laplacian smoothing per-vertex gave duplicates different deltas and
# seams tore open in blink (white globe shards). Force identical deltas for
# identical positions on every key.
_q=np.round(pv/1e-5).astype(np.int64)
_,_inv,_counts=np.unique(_q,axis=0,return_inverse=True,return_counts=True)
print('duplicate position groups:',int((_counts>1).sum()),'verts in dup groups:',int(_counts[_counts>1].sum()))
for _name in list(keys):
    _d=keys[_name]
    _sum=np.zeros((len(_counts),3))
    np.add.at(_sum,_inv,_d)
    keys[_name]=(_sum/_counts[:,None])[_inv]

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
