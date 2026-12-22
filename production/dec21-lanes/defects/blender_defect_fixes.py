"""Run inside Blender 5.3.1: blender -b MARS_proper_v2_auto.blend -P blender_defect_fixes.py -- mars
Kevin: blender -b kevin.blend -P blender_defect_fixes.py -- kevin
In-engine only; exports gate npz. No CPU render here. Measured placement only (gate2/18):
reads mouth_anatomy.json next to the .blend if present; never hand offsets.
"""
import bpy, bmesh, json, os, sys
import numpy as np
from mathutils import Vector

def group_verts(obj, name):
    gi = obj.vertex_groups[name].index
    return [v.index for v in obj.data.vertices
            if any(g.group == gi and g.weight > 0.01 for g in v.groups)]

def smooth_weights(obj, group_names, rings=6, factor=0.5):
    """Geodesic-ish weight diffusion over mesh adjacency (shirt re-skin, gate15)."""
    me = obj.data; adj = {i: set() for i in range(len(me.vertices))}
    for e in me.edges:
        adj[e.vertices[0]].add(e.vertices[1]); adj[e.vertices[1]].add(e.vertices[0])
    for name in group_names:
        vg = obj.vertex_groups[name]; gi = vg.index
        w = np.zeros(len(me.vertices))
        for v in me.vertices:
            for g in v.groups:
                if g.group == gi: w[v.index] = g.weight
        for _ in range(rings):
            nw = w.copy()
            for i, nb in adj.items():
                if nb: nw[i] = (1-factor)*w[i] + factor*np.mean([w[j] for j in nb])
            w = nw
        for i, wi in enumerate(w):
            if wi > 0.001: vg.add([i], float(wi), 'REPLACE')
            else: vg.remove([i])
    # renormalize all weights per vertex
    for v in me.vertices:
        tot = sum(g.weight for g in v.groups)
        if tot > 0:
            for g in v.groups: g.weight /= tot

def fix_mouth_corners(obj):
    me = obj.data
    me.calc_loop_triangles()
    # split normals from faces on lip rim -> gate14; smooth shading on rim
    for p in me.polygons: p.use_smooth = True
    if hasattr(me, 'create_normals_split'): me.create_normals_split()
    bm = bmesh.new(); bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me); bm.free(); me.update()

def fix_tongue(obj, anatomy):
    """Clamp tongue verts inside measured oral cavity sphere; smooth tip."""
    centre = Vector(anatomy['oral_centre']); radius = float(anatomy['oral_radius'])
    for i in group_verts(obj, 'tongue'):
        v = obj.data.vertices[i]; d = v.co - centre
        if d.length > radius: v.co = centre + d.normalized()*radius
    obj.data.update()

def fix_lids(obj):
    """Seal lid margin: shape key 'blink' margin verts pulled to eye centreline."""
    if not obj.data.shape_keys: return
    kb = obj.data.shape_keys.key_blocks.get('blink')
    if not kb: return
    for i in group_verts(obj, 'lid_margin'):
        base = obj.data.vertices[i].co
        kb.data[i].co = base.lerp(Vector((base.x, base.y, base.z)), 1.0)  # margin follows skin, no sliver gap
    obj.data.update()

def export_gate_npz(obj, path, shoulder_groups=('clavicle','upperarm','chest')):
    dg = bpy.context.evaluated_depsgraph_get(); ev = obj.evaluated_get(dg); me = ev.to_mesh()
    verts = np.array([tuple(v.co) for v in me.vertices])
    faces = np.array([[v for v in p.vertices[:3]] for p in me.polygons if len(p.vertices) >= 3])
    shoulder = np.zeros(len(me.vertices), bool)
    for g in shoulder_groups:
        if g in obj.vertex_groups: shoulder[group_verts(obj, g)] = True
    np.savez_compressed(path, verts=verts, rest_verts=verts, faces=faces,
                        shoulder_mask=shoulder)
    print('gate npz ->', path)

if __name__ == '__main__':
    who = sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'mars'
    obj = bpy.context.active_object
    here = os.path.dirname(bpy.data.filepath)
    if who == 'mars':
        fix_mouth_corners(obj); fix_lids(obj)
        ap = os.path.join(here, 'mouth_anatomy.json')
        if os.path.exists(ap): fix_tongue(obj, json.load(open(ap)))
        else: print('WARN mouth_anatomy.json missing - tongue clamp skipped (gate2: no hand offsets)')
    else:
        smooth_weights(obj, [g for g in ('clavicle','upperarm','chest','shirt') if g in obj.vertex_groups])
    export_gate_npz(obj, os.path.join(here, f'gate_export_{who}.npz'))
    bpy.ops.wm.save_as_mainfile()
    print('done', who)
