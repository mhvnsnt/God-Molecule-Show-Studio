"""Fix Mars mouth + eye apertures, v2. Own code, Blender 5.2 LTS.
Method (standard Blender, no homebrew mouth model):
- Face-delete (not boolean) a real aperture through the fused lips and
  eyelids, using measured anatomy (mouth frame, eye centres/fissures).
  Face-delete keeps vertex count / shape keys intact; boolean on a torn
  non-manifold mesh was not trusted.
- Mouth cut: ellipse centred on measured mouth frame, width = inner
  aperture width 0.212 m, height 0.018 m closed (lips separate when jaw
  drops). Front-facing faces only.
- Eye cuts: ellipses centred on measured eye centres, width = fissure,
  height = opening (0.025 m).
- Fix oral materials: Principled BSDF Base Color (diffuse_color alone
  does NOT colour Cycles renders - that was a bug).
- Scale GNM jaw_open delta for lower teeth/gums/tongue by 0.37 so
  jaw_open=1.0 drops lower teeth ~38 mm (v1 rig chin drop), not 102 mm.
- Hide the GNM sock from render: it is a closed pocket that occludes
  the teeth. Cavity interior faces on the repaired surface remain.
- Add glowing-white eyeball spheres at measured eye centres, recessed
  14.24 mm behind the lid plane (MARS_appearance.json DRAFT spec).
Input: derived/MARS_LOD2_oral.blend
Output: derived/MARS_LOD2_mouth_v2.blend + derived/artifacts/evidence/mouth_eye_cut_v2.json
"""
import bpy, bmesh, json, math
from mathutils import Vector
from pathlib import Path

SRC = Path("/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_oral.blend")
DST = Path("/home/hatch/workspace/god-molecule/stream2/derived/MARS_LOD2_mouth_v2.blend")
REP = Path("/home/hatch/workspace/god-molecule/stream2/derived/artifacts/evidence/mouth_eye_cut_v2.json")
REP.parent.mkdir(parents=True, exist_ok=True)

bpy.ops.wm.open_mainfile(filepath=str(SRC))
report = {"input": str(SRC), "output": str(DST)}

# --- 1. Materials: set Principled BSDF base colour (Cycles) ---
MAT_COLOURS = {
    "MARS_ORAL_TEETH":  ((0.82, 0.76, 0.60, 1.0), 0.34),
    "MARS_ORAL_GUMS":   ((0.24, 0.018, 0.025, 1.0), 0.52),
    "MARS_ORAL_TONGUE": ((0.42, 0.045, 0.065, 1.0), 0.48),
    "MARS_ORAL_CAVITY": ((0.012, 0.002, 0.003, 1.0), 0.78),
}
for name, (col, rough) in MAT_COLOURS.items():
    m = bpy.data.materials.get(name)
    if not m:
        report.setdefault("materials_missing", []).append(name); continue
    m.use_nodes = True
    bsdf = next((n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = col
        bsdf.inputs["Roughness"].default_value = rough
        report.setdefault("materials_fixed", []).append(name)
print("MATERIALS:", report.get("materials_fixed"))

# --- 2. Jaw delta scale for lower oral parts ---
JAW_SCALE = 0.37
for oname in ["MARS_ORAL_TEETH", "MARS_ORAL_GUMS", "MARS_ORAL_TONGUE"]:
    o = bpy.data.objects.get(oname)
    if not o or not o.data.shape_keys: continue
    kb = o.data.shape_keys.key_blocks.get("jaw_open")
    basis = o.data.shape_keys.key_blocks.get("Basis")
    if not kb or not basis: continue
    max_before = 0.0
    for i, v in enumerate(o.data.vertices):
        d = kb.data[i].co - basis.data[i].co
        max_before = max(max_before, d.length)
        kb.data[i].co = basis.data[i].co + d * JAW_SCALE
    report.setdefault("jaw_scaled", {})[oname] = {"scale": JAW_SCALE, "max_delta_before_m": round(max_before, 4), "max_delta_after_m": round(max_before*JAW_SCALE, 4)}
print("JAW:", report.get("jaw_scaled"))

# --- 3. Hide sock from render (closed pocket occludes teeth) ---
sock = bpy.data.objects.get("MARS_ORAL_SOCK")
if sock:
    sock.hide_render = True
    sock.hide_viewport = True
    report["sock_render_hidden"] = True

# --- 4. Face-delete apertures on repaired surface ---
repaired = bpy.data.objects.get("MARS_ORAL_REPAIRED_SURFACE")
assert repaired, "no repaired surface"
# shape keys to rest for editing
for kb in repaired.data.shape_keys.key_blocks:
    kb.value = 0.0
bpy.context.view_layer.update()

# Ellipse in X-Z plane, centred C, width W, height H, roll deg (in-plane)
def inside_ellipse(px, pz, cx, cz, w, h, roll_deg):
    a = math.radians(roll_deg)
    dx, dz = px - cx, pz - cz
    # rotate point by -roll into ellipse frame
    ca, sa = math.cos(a), math.sin(a)
    rx = dx * ca + dz * sa
    rz = -dx * sa + dz * ca
    return (rx / (w/2))**2 + (rz / (h/2))**2 <= 1.0

APERTURES = [
    # name, centre (x,y,z), width, height, roll_deg, max_y (front only), min_normal_dot
    ("mouth", (-0.036, -0.432, 0.237), 0.212, 0.018, 4.37, -0.35, 0.2),
    ("eye_L", (-0.157, -0.255, 0.427), 0.1109, 0.0252, 0.0, -0.20, 0.2),  # L in file = +x side
    ("eye_R", (0.102, -0.253, 0.448), 0.1071, 0.0251, 0.0, -0.20, 0.2),
]
# Note: file naming eye_L/eye_R follows mouth_anatomy.json (eye_L_upper x +0.06..+0.14)
# Mars' own left/right is flipped in that file; centres are used as measured, no mirroring.
mesh = repaired.data
bm = bmesh.new()
bm.from_mesh(mesh)
bm.faces.ensure_lookup_table()
deleted = {}
for name, (cx, cy, cz), w, h, roll, ymax, ndot in APERTURES:
    n = 0
    faces_to_del = []
    for f in bm.faces:
        c = f.calc_center_median()
        # world = local here (repaired object matrix is identity)
        if c.y > ymax:  # not front surface
            continue
        if f.normal.y > -ndot:  # normal must point roughly outward (-Y)
            continue
        if inside_ellipse(c.x, c.z, cx, cz, w, h, roll):
            faces_to_del.append(f)
    for f in faces_to_del:
        bm.faces.remove(f)
        n += 1
    deleted[name] = n
    print(f"CUT {name}: deleted {n} faces")
bm.to_mesh(mesh)
bm.free()
mesh.update()
report["faces_deleted"] = deleted
report["apertures"] = [
    {"name": n, "centre": list(c), "width_m": w, "height_m": h, "roll_deg": r}
    for n, c, w, h, r, _, _ in [(a[0], a[1], a[2], a[3], a[4], a[5], a[6]) for a in APERTURES]
]
# boundary count after cut (bmesh, lightweight)
bm2 = bmesh.new(); bm2.from_mesh(mesh)
boundary = sum(1 for e in bm2.edges if e.is_boundary)
report["boundary_edges_after_cut"] = boundary
bm2.free()
print("BOUNDARY AFTER CUT:", boundary)

# --- 5. Eyeballs: glowing white spheres, recessed 14.24 mm ---
eye_mat = bpy.data.materials.get("MARS_EYE_WHITE")
if not eye_mat:
    eye_mat = bpy.data.materials.new("MARS_EYE_WHITE")
    eye_mat.use_nodes = True
    bsdf = next((n for n in eye_mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED"), None)
    if bsdf:
        bsdf.inputs["Base Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Emission Color"].default_value = (1.0, 1.0, 1.0, 1.0)
        bsdf.inputs["Emission Strength"].default_value = 2.0
        bsdf.inputs["Roughness"].default_value = 0.25
    report["eye_material_created"] = True
for name, centre in [("MARS_EYE_L", (-0.157, -0.255+0.01424, 0.427)), ("MARS_EYE_R", (0.102, -0.253+0.01424, 0.448))]:
    old = bpy.data.objects.get(name)
    if old: bpy.data.objects.remove(old, do_unlink=True)
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, radius=0.045, location=centre)
    ob = bpy.context.active_object
    ob.name = name
    ob.scale = (1.0, 0.9, 0.8)
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    ob.data.materials.append(eye_mat)
    report.setdefault("eyeballs", []).append({"name": name, "centre": list(centre), "radius_m": 0.045})
print("EYES:", report.get("eyeballs"))

bpy.ops.wm.save_as_mainfile(filepath=str(DST))
REP.write_text(json.dumps(report, indent=2))
print("SAVED", DST)
print(json.dumps(report, indent=2))
