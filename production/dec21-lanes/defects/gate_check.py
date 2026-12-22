#!/usr/bin/env python3
"""Gate metrics for God Molecule defects (GATES.md 1,9,14,15 + dread sanity).
Input npz exported from Blender: verts, faces, rest_verts, corner_mask,
face_normals, vert_normals, oral_mask, head_center, head_radius,
posed_verts (arms-down), shoulder_mask.
Usage: gate_check.py mesh.npz  |  gate_check.py --selftest
"""
import sys, numpy as np

def edge_stretch(rest, posed, faces, mask):
    e = np.vstack([faces[:, [0,1]], faces[:, [1,2]], faces[:, [2,0]]])
    e = np.unique(np.sort(e, axis=1), axis=0)
    sel = mask[e].any(axis=1)
    e = e[sel]
    r = np.linalg.norm(rest[e[:,0]]-rest[e[:,1]], axis=1)
    p = np.linalg.norm(posed[e[:,0]]-posed[e[:,1]], axis=1)
    ok = r > 1e-9
    return p[ok]/r[ok]

def flipped(rest, posed, faces, mask):
    sel = mask[faces].any(axis=1); f = faces[sel]
    def n(v): 
        a,b,c = v[f[:,0]], v[f[:,1]], v[f[:,2]]
        return np.cross(b-a, c-a)
    nr, npd = n(rest), n(posed)
    d = np.einsum('ij,ij->i', nr, npd)
    return float((d < 0).mean()*100) if len(f) else 0.0

def check(d):
    out = {}
    # Gate 15 shoulder: p99 stretch <=3, flipped <=1%
    if 'posed_verts' in d:
        s = edge_stretch(d['rest_verts'], d['posed_verts'], d['faces'], d['shoulder_mask'])
        out['gate15_p99_stretch'] = float(np.percentile(s, 99))
        out['gate15_flipped_pct'] = flipped(d['rest_verts'], d['posed_verts'], d['faces'], d['shoulder_mask'])
        out['gate15_PASS'] = out['gate15_p99_stretch'] <= 3.0 and out['gate15_flipped_pct'] <= 1.0
    # Gate 14 lip corner normals agree with faces
    if 'vert_normals' in d and 'corner_mask' in d:
        vn = d['vert_normals'][d['corner_mask']]
        fn = d['face_normals']  # per-corner-vert nearest face normal, exported aligned
        cos = np.einsum('ij,ij->i', vn, fn) / (np.linalg.norm(vn,axis=1)*np.linalg.norm(fn,axis=1)+1e-12)
        out['gate14_min_cos'] = float(cos.min()); out['gate14_PASS'] = bool((cos > 0.5).all())
    # Gate 1/11 oral inside head sphere proxy (ray parity done in Blender; sphere = fast pre-check)
    if 'oral_mask' in d:
        dist = np.linalg.norm(d['verts'][d['oral_mask']] - d['head_center'], axis=1)
        out['gate1_oral_outside'] = int((dist > d['head_radius']).sum())
        out['gate1_PASS'] = out['gate1_oral_outside'] == 0
        # self-test: 40mm push must be caught
        pushed = d['verts'][d['oral_mask']] + np.array([0,0,0.04])
        out['gate1_selftest_caught'] = bool((np.linalg.norm(pushed-d['head_center'],axis=1) > d['head_radius']).any())
    return out

def selftest():
    rng = np.random.default_rng(7)
    n = 400; rest = rng.normal(size=(n,3))*0.1
    faces = rng.integers(0, n, size=(600,3))
    posed = rest.copy(); posed[:80] *= 1.8  # pinched shoulder
    d = dict(verts=rest, rest_verts=rest, posed_verts=posed, faces=faces,
             shoulder_mask=np.arange(n)<80, oral_mask=np.arange(n)<20,
             head_center=np.zeros(3), head_radius=0.35,
             corner_mask=np.arange(n)<10,
             vert_normals=np.tile([0,0,1.0],(n,1)), face_normals=np.tile([0,0,1.0],(10,1)))
    r = check(d); print(r)
    assert r['gate14_PASS'] and r['gate1_PASS']
    print('selftest OK (gate15 on synthetic pinch:', r['gate15_PASS'], ')')

if __name__ == '__main__':
    if '--selftest' in sys.argv: selftest()
    else:
        d = dict(np.load(sys.argv[1]))
        r = check(d)
        for k,v in r.items(): print(k, v)
        sys.exit(0 if all(v for k,v in r.items() if k.endswith('_PASS')) else 1)
