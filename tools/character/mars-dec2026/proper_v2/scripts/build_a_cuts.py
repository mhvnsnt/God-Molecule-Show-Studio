"""STEP 2a — clean aperture cuts on the CLEAN head (proper_v1).
Method (NOT face-delete): Blender Exact boolean with a prism cutter built
from the MEASURED lip / eyelid contour, then delete ONLY the faces the
boolean cutter itself created (tunnel walls + back cap, identified because
every one of their verts lies on the cutter prism surface). The cut edge is
therefore the boolean intersection — a smooth loop at 4.5 mm mesh density —
never a triangle-centre-in-ellipse selection. Rim is then lightly relaxed
and given a short inward lip wall for thickness.
Own script, written for this job. No repo script is executed.
"""
import bpy, bmesh, json, math, time
from mathutils import Vector, Matrix
import numpy as np

OUT = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/_work_cut.blend"
BASE = "/home/hatch/workspace/god-molecule/stream2/derived/proper_v1/MARS_LOD2_proper.blend"
MEAS = "/home/hatch/workspace/god-molecule/stream2/derived/renders/_rig_measure/"
t0 = time.time()
LOG = {}

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.wm.open_mainfile(filepath=BASE)
head = [o for o in bpy.data.objects if o.type == 'MESH'][0]
print("head", head.name, len(head.data.vertices), "faces", len(head.data.polygons))

def point_in_poly(x, z, poly):
    inside = False; n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % n]
        if (z1 > z) != (z2 > z):
            xi = x1 + (z - z1) * (x2 - x1) / (z2 - z1)
            if x < xi: inside = not inside
    return inside

def dist_to_poly(x, z, poly):
    best = 1e9; n = len(poly)
    for i in range(n):
        x1, z1 = poly[i]; x2, z2 = poly[(i + 1) % n]
        dx, dz = x2 - x1, z2 - z1
        L2 = dx * dx + dz * dz
        t = 0.0 if L2 == 0 else max(0.0, min(1.0, ((x - x1) * dx + (z - z1) * dz) / L2))
        px, pz = x1 + t * dx, z1 + t * dz
        best = min(best, math.hypot(x - px, z - pz))
    return best

def cut_aperture(head, loop_world, frame_origin, Mx, My, Mz, y0, y1, name):
    """loop_world: ordered closed loop of Vector points on the surface.
    Returns (rim_vert_indices, rim_loop_edges) after boolean + tunnel delete."""
    origin = frame_origin
    M = Matrix((Mx, My, Mz)).transposed()
    pts2 = [((p - origin).dot(Mx), (p - origin).dot(Mz)) for p in loop_world]
    n = len(pts2)
    me = bpy.data.meshes.new(name + "_cutter")
    verts = [(x, y0, z) for (x, z) in pts2] + [(x, y1, z) for (x, z) in pts2]
    faces = [tuple(reversed(range(n))), tuple(range(n, 2 * n))]
    for i in range(n):
        j = (i + 1) % n
        faces.append((i, j, n + j, n + i))
    me.from_pydata(verts, [], faces); me.update()
    cut = bpy.data.objects.new(name + "_cutter", me)
    bpy.context.collection.objects.link(cut)
    cut.matrix_world = Matrix.Translation(origin) @ M.to_4x4()
    bpy.context.view_layer.objects.active = head
    head.select_set(True)
    mod = head.modifiers.new(name + "_cut", "BOOLEAN")
    mod.operation = 'DIFFERENCE'; mod.solver = 'EXACT'; mod.object = cut
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.data.objects.remove(cut, do_unlink=True)
    # delete tunnel faces: every vert of the face lies on/inside the prism
    bm = bmesh.new(); bm.from_mesh(head.data)
    bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table()
    def local(p):
        d = p - origin
        return (d.dot(Mx), d.dot(My), d.dot(Mz))
    tunnel = []
    for f in bm.faces:
        ok = True
        for v in f.verts:
            lx, ly, lz = local(v.co)
            if not (y0 - 0.002 < ly < y1 + 0.002):
                ok = False; break
            if not (point_in_poly(lx, lz, pts2) or dist_to_poly(lx, lz, pts2) < 0.0025):
                ok = False; break
        if ok:
            tunnel.append(f)
    print(f"[{name}] tunnel faces deleted: {len(tunnel)}")
    bmesh.ops.delete(bm, geom=tunnel, context='FACES')
    bm.to_mesh(head.data); bm.free()
    # boundary loops
    bm = bmesh.new(); bm.from_mesh(head.data)
    bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table()
    bnd = [e for e in bm.edges if e.is_boundary]
    print(f"[{name}] boundary edges now: {len(bnd)}  nonmanifold: {sum(1 for e in bm.edges if not e.is_manifold)}")
    # the new rim is the boundary loop whose verts are near the cutter loop;
    # identify rim verts: boundary verts within 3mm of the loop plane region
    rim_idx = set()
    for e in bnd:
        for v in e.verts:
            lx, ly, lz = local(v.co)
            if y0 - 0.01 < ly < 0.02 and (point_in_poly(lx, lz, pts2) or dist_to_poly(lx, lz, pts2) < 0.006):
                rim_idx.add(v.index)
    print(f"[{name}] rim verts: {len(rim_idx)}")
    # light relax of the rim loop (boundary neighbours only)
    adj = {i: [] for i in rim_idx}
    for e in bnd:
        a, b = e.verts[0].index, e.verts[1].index
        if a in adj and b in adj:
            adj[a].append(b); adj[b].append(a)
    for _ in range(2):
        new = {}
        for i in rim_idx:
            nb = adj[i]
            if nb:
                avg = sum((bm.verts[j].co for j in nb), Vector()) / len(nb)
                new[i] = bm.verts[i].co.lerp(avg, 0.35)
        for i, co in new.items():
            bm.verts[i].co = co
    bm.to_mesh(head.data); bm.free()
    return rim_idx

# ---------- MOUTH ----------
A = json.load(open(MEAS + "mouth_anatomy.json"))
fr = A["frame"]; origin = Vector(fr["origin"])
Mx, My, Mz = Vector(fr["x"]), Vector(fr["y"]), Vector(fr["z"])
loop = [Vector(p) for p in A["contours"]["lip_inner_upper"]] + \
       [Vector(p) for p in reversed(A["contours"]["lip_inner_lower"][1:-1])]
mouth_rim = cut_aperture(head, loop, origin, Mx, My, Mz, -0.080, 0.085, "mouth")
LOG["mouth_rim_verts"] = len(mouth_rim)

# ---------- EYES ----------
# Full fissure from face_anatomy.json (outer/inner corners + top/bottom),
# NOT the semantic contours (those cover only the middle of the lid).
FA = json.load(open("/home/hatch/workspace/god-molecule/stream2/derived/rig_measure/face_anatomy.json"))["landmarks"]
# NOTE: renders/_rig_measure/face_anatomy.json is internally inconsistent — its
# eye_left/right corners belong to the opposite eye from its top/bottom points.
# rig_measure/face_anatomy.json is consistent (eye_left = -X eye throughout).
def V(p): return Vector(p)
eye_defs = {
    "eye_negX": dict(  # Mars's left eye, -X side
        outer=V(FA["eye_left_outer"]), inner=V(FA["eye_left_inner"]),
        top=V(FA["eye_left_top"]), bottom=V(FA["eye_left_bottom"])),
    "eye_posX": dict(  # Mars's right eye, +X side
        outer=V(FA["eye_right_outer"]), inner=V(FA["eye_right_inner"]),
        top=V(FA["eye_right_top"]), bottom=V(FA["eye_right_bottom"])),
}
eye_frames = {}
for name, d in eye_defs.items():
    pts = np.array([d["outer"], d["inner"], d["top"], d["bottom"]], dtype=float)
    centre = Vector(pts.mean(axis=0))
    # plane fit by SVD
    _, _, vt = np.linalg.svd(pts - pts.mean(axis=0))
    normal = Vector(vt[-1])
    if normal.y < 0: normal = -normal  # into head is +Y
    ey = normal
    ex = (d["inner"] - d["outer"]); ex = Vector(ex - ey * ex.dot(ey)); ex.normalize()
    ez = ey.cross(ex); ez.normalize()
    # re-orthogonalise ex
    ex = ez.cross(ey); ex.normalize()
    hw = (d["inner"] - d["outer"]).length / 2.0
    hh = (d["top"] - d["bottom"]).length / 2.0
    # gaze frame (horizontal): the eyeball axis is level, the lids slope.
    # The CUT uses this frame too. First pass cut with the tilted lid-plane
    # normal (SVD plane, up to 10 mm off the measured top lid); the tilted
    # prism shifted the hole down off the iris, so the iris sat hidden
    # behind the upper lid and the corners showed black void.
    ex0 = (d["inner"] - d["outer"]); ex0 = Vector(ex0 - ey * ex0.dot(ey)); ex0.normalize()
    ez_up = Vector((0, 0, 1)) - ex0 * ex0.dot(Vector((0, 0, 1))); ez_up.normalize()
    ey_gaze = ez_up.cross(ex0); ey_gaze.normalize()
    if ey_gaze.y < 0: ey_gaze = -ey_gaze  # into head is +Y (sign flips with ex)
    assert ey_gaze.y > 0.9, f"{name}: gaze axis not into head {ey_gaze}"
    ex = ey_gaze.cross(ez_up); ex.normalize()
    if ex.dot(ex0) < 0: ex = -ex
    loop = []
    for k in range(28):
        t = 2 * math.pi * k / 28
        loop.append(centre + ex * (hw * math.cos(t)) + ez_up * (hh * math.sin(t)))
    # sanity: all four points must be on the SAME side of the face
    xs = [p.x for p in (d["outer"], d["inner"], d["top"], d["bottom"])]
    assert all(x * xs[0] > 0 for x in xs), f"{name}: eye points span both sides {xs}"
    assert abs(centre.x) > 0.07, f"{name}: centre too close to nose {centre}"
    assert 0.09 < 2 * hw < 0.12 and 0.015 < 2 * hh < 0.035, f"{name}: fissure/opening out of range {2*hw:.3f}/{2*hh:.3f}"
    # check the 4 measured points against the tilted lid plane (documents the
    # lid slope; the cut itself is level, see above)
    devs = [abs((p - centre).dot(ey)) * 1000 for p in (d["outer"], d["inner"], d["top"], d["bottom"])]
    print(f"[{name}] centre {tuple(round(v,4) for v in centre)} fissure {2*hw:.4f} opening {2*hh:.4f} lid-plane dev mm {[round(v,1) for v in devs]}")
    rim = cut_aperture(head, loop, centre, ex, ey_gaze, ez_up, -0.060, 0.070, name)
    eye_frames[name] = dict(centre=[round(float(v), 5) for v in centre],
                            ex=[round(float(v), 5) for v in ex],
                            # cut frame is the level gaze frame (ey_gaze/ez_up);
                            # ey/ez below are the tilted lid plane, kept for reference
                            ey=[round(float(v), 5) for v in ey_gaze],
                            ez=[round(float(v), 5) for v in ez_up],
                            ey_gaze=[round(float(v), 5) for v in ey_gaze],
                            ez_up=[round(float(v), 5) for v in ez_up],
                            fissure=round(2 * hw, 5), opening=round(2 * hh, 5),
                            rim_verts=len(rim))
    LOG[name] = eye_frames[name]

# ---------- lip / lid wall: extrude each rim inward for thickness ----------
# (done here for the mouth; eye rims get the same treatment)
# We need the rim loops as ordered boundary edges — rebuild from boundary set.
bm = bmesh.new(); bm.from_mesh(head.data)
bm.verts.ensure_lookup_table(); bm.edges.ensure_lookup_table(); bm.faces.ensure_lookup_table()
print("final boundary edges:", sum(1 for e in bm.edges if e.is_boundary),
      "nonmanifold:", sum(1 for e in bm.edges if not e.is_manifold))
# cavity material slot for the mouth wall
mat_cav = bpy.data.materials.new("MARS_CAVITY")
mat_cav.use_nodes = True
bsdf = mat_cav.node_tree.nodes["Principled BSDF"]
bsdf.inputs["Base Color"].default_value = (0.10, 0.02, 0.02, 1.0)
bsdf.inputs["Roughness"].default_value = 0.9
head.data.materials.append(mat_cav)
cav_idx = len(head.data.materials) - 1
LOG["cavity_material_slot"] = cav_idx
# extrude ALL boundary edges inward: mouth wall gets cavity material, eye walls skin.
# Distinguish by position: mouth rim is near z~0.23 / y~-0.43; eye rims z~0.43-0.45.
mouth_c = Vector((-0.036, -0.432, 0.237))
bnd_edges = [e for e in bm.edges if e.is_boundary]
# group boundary edges into loops by walking
def loops_from_edges(edges):
    adj = {}
    for e in edges:
        a, b = e.verts[0].index, e.verts[1].index
        adj.setdefault(a, []).append(e); adj.setdefault(b, []).append(e)
    unused = set(edges); loops = []
    while unused:
        e0 = next(iter(unused)); unused.remove(e0)
        loop = [e0]; cur = e0.verts[1].index; prev = e0.verts[0].index
        while True:
            cands = [e for e in adj.get(cur, []) if e in unused]
            if not cands: break
            e = cands[0]; unused.remove(e); loop.append(e)
            a, b = e.verts[0].index, e.verts[1].index
            prev, cur = cur, (b if a == cur else a)
            if cur == loop[0].verts[0].index: break
        loops.append(loop)
    return loops
loops = loops_from_edges(bnd_edges)
print("boundary loops:", [len(L) for L in loops])
for L in loops:
    pts = [v.co for e in L for v in e.verts]
    c = sum(pts, Vector()) / len(pts)
    is_mouth = (c - mouth_c).length < 0.12
    depth = 0.005 if is_mouth else 0.003
    # inward direction: mouth -> +My (into head); eyes -> eye gaze axis (level, into head)
    if is_mouth:
        direction = My
    else:
        # nearest eye frame
        direction = None; best = 1e9
        for nm, ef in eye_frames.items():
            ec = Vector(ef["centre"]); dd = (c - ec).length
            if dd < best: best = dd; direction = Vector(ef["ey_gaze"])
    ret = bmesh.ops.extrude_edge_only(bm, edges=L)
    new_verts = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMVert)]
    new_faces = [g for g in ret['geom'] if isinstance(g, bmesh.types.BMFace)]
    for v in new_verts:
        v.co += direction * depth
    for f in new_faces:
        f.material_index = cav_idx if is_mouth else 0
    print(f"wall extruded: loop {len(L)} edges, mouth={is_mouth}, depth {depth}, new faces {len(new_faces)}")
bm.to_mesh(head.data); bm.free()
bm = bmesh.new(); bm.from_mesh(head.data)
print("after walls: boundary", sum(1 for e in bm.edges if e.is_boundary),
      "nonmanifold", sum(1 for e in bm.edges if not e.is_manifold),
      "verts", len(head.data.vertices), "faces", len(head.data.polygons))
bm.free()
LOG["time_s"] = round(time.time() - t0, 1)
json.dump(LOG, open("/home/hatch/workspace/god-molecule/stream2/derived/proper_v2/scripts/build_a_log.json", "w"), indent=2)
bpy.ops.wm.save_as_mainfile(filepath=OUT)
print("SAVED", OUT, "log", LOG)
