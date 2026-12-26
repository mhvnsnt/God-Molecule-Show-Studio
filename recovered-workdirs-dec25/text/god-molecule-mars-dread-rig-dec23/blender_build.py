"""Build Mars dread-rig .blend (proxy render scene + optional full-res)
and bake sim animation. Run: blender -b --python blender_build.py -- proxy|full"""
import bpy, numpy as np, json, math, os, sys
from mathutils import Matrix, Vector, Quaternion
MODE = sys.argv[sys.argv.index("--")+1] if "--" in sys.argv else "proxy"
ROOT = os.path.dirname(os.path.abspath(__file__))
os.chdir(ROOT)
sim = json.load(open("work/sim_frames.json")); curves = np.array(sim["curves"])
NAMES = ["root","neck","head","jaw","eye.L","eye.R"] + \
        [f"dread{i:02d}_{s}" for i in range(18) for s in ("root","mid","tip")]
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
scene.render.fps = 24; scene.frame_start = 1; scene.frame_end = 240

def mat(name, tint, rough=0.55, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes["Principled BSDF"]
    vc = m.node_tree.nodes.new("ShaderNodeVertexColor")
    mix = m.node_tree.nodes.new("ShaderNodeMixRGB"); mix.blend_type = 'MULTIPLY'
    mix.inputs[0].default_value = 1.0; mix.inputs[2].default_value = (*tint, 1)
    m.node_tree.links.new(vc.outputs["Color"], mix.inputs[1])
    m.node_tree.links.new(mix.outputs["Color"], bsdf.inputs["Base Color"])
    bsdf.inputs["Roughness"].default_value = rough
    if emit:
        bsdf.inputs["Emission Color"].default_value = (1,1,1,1)
        bsdf.inputs["Emission Strength"].default_value = emit
    return m
SKIN = mat("MarsCobalt", (1,1,1), 0.5)
HAIR = mat("MarsIndigoDreads", (1,1,1), 0.62)
EYE  = mat("MarsGlowEyes", (2.2, 2.2, 2.2), 0.3, emit=1.6)
PART = mat("MarsMouth", (1.2, 1.0, 1.1), 0.45)

def make_armature(name):
    arm = bpy.data.armatures.new(name); obj = bpy.data.objects.new(name, arm)
    scene.collection.objects.link(obj); bpy.context.view_layer.objects.active = obj
    bpy.ops.object.mode_set(mode='EDIT')
    def bone(n, head, tail, parent=None):
        b = arm.edit_bones.new(n); b.head = head; b.tail = tail
        if parent: b.parent = arm.edit_bones[parent]
        b.use_connect = False; return b
    bone("root", (0,0,0.42), (0,0,0.55))
    bone("neck", (0,0,0.30), (0,0,0.42), "root")
    bone("head", (0,0,0.42), (0,0,0.62), "neck")
    bone("jaw", (-0.03,-0.13,0.35), (-0.03,-0.30,0.22), "head")
    bone("eye.L", (-0.1485,-0.2185,0.4313), (-0.1485,-0.30,0.4313), "head")
    bone("eye.R", (0.1035,-0.2118,0.4475), (0.1035,-0.30,0.4475), "head")
    for i in range(18):
        pts = [tuple(curves[i,s]) for s in range(3)]
        end = tuple(curves[i,2] + (curves[i,2]-curves[i,1])*0.8)
        bone(f"dread{i:02d}_root", pts[0], pts[1], "head")
        bone(f"dread{i:02d}_mid", pts[1], pts[2], f"dread{i:02d}_root")
        bone(f"dread{i:02d}_tip", pts[2], end, f"dread{i:02d}_mid")
    bpy.ops.object.mode_set(mode='OBJECT')
    for pb in obj.pose.bones: pb.rotation_mode = 'QUATERNION'
    return obj

def make_mesh(name, pos, tri, vc, weights=None, rigid_bone=None, hair=None, morphs=None, arm_obj=None):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(p) for p in pos], [], [tuple(t) for t in tri]); me.update()
    col = np.clip(np.sqrt(np.clip(vc,0,4))*1.45, 0, 1)
    if hair is not None:
        # canon tint baked into vertex colour: cobalt skin, indigo-violet dreads
        col = col * np.where(hair[:,None], np.array([2.4,0.55,1.7]), np.array([0.5,0.85,1.75]))
        col = np.clip(col, 0, 1)
    attr = me.color_attributes.new(name="Col", type='FLOAT_COLOR', domain='POINT')
    rgba = np.concatenate([col, np.ones((len(col),1), np.float32)], 1)
    attr.data.foreach_set("color", rgba.astype(np.float32).ravel())
    obj = bpy.data.objects.new(name, me); scene.collection.objects.link(obj)
    if hair is not None:
        me.materials.append(SKIN); me.materials.append(HAIR)
        tri_hair = (hair[tri].mean(1) > 0.5).astype(np.int32)
        me.polygons.foreach_set("material_index", tri_hair)
    elif "EYE" in name: me.materials.append(EYE)
    else: me.materials.append(PART)
    if weights is not None:
        for bi, bn in enumerate(NAMES):
            idx = np.where(weights[:,bi] > 0.005)[0]
            if len(idx)==0: continue
            vg = obj.vertex_groups.new(name=bn)
            bins = np.round(weights[idx,bi]*100).astype(int)
            for b in np.unique(bins):
                vg.add(idx[bins==b].tolist(), float(b)/100.0, 'REPLACE')
    elif rigid_bone is not None:
        vg = obj.vertex_groups.new(name=NAMES[rigid_bone])
        vg.add(list(range(len(pos))), 1.0, 'REPLACE')
    if morphs:
        obj.shape_key_add(name="Basis")
        for kname, delta in morphs.items():
            sk = obj.shape_key_add(name=kname)
            coords = (pos + delta).astype(np.float32)
            sk.data.foreach_set("co", coords.ravel())
    if arm_obj:
        mod = obj.modifiers.new("Armature", 'ARMATURE'); mod.object = arm_obj
        obj.parent = arm_obj
    return obj

def load_proxy(arm_obj, prefix=""):
    objs = []
    d = np.load("work/proxy_p0.npz")
    morphs = {k[6:]: d[k] for k in d.files if k.startswith("morph_")}
    objs.append(make_mesh(prefix+"MARS_head_dreads", d["pos"], d["tri"], d["vc"],
                          weights=d["W"], hair=d["hair"], morphs=morphs, arm_obj=arm_obj))
    part_names = ["MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER",
                  "MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"]
    for pi in range(1,9):
        d = np.load(f"work/proxy_p{pi}.npz")
        morphs = {k[6:]: d[k] for k in d.files if k.startswith("morph_")} or None
        objs.append(make_mesh(prefix+part_names[pi-1], d["pos"], d["tri"], d["vc"],
                              rigid_bone=int(d["bone"]), morphs=morphs, arm_obj=arm_obj))
    return objs

def load_full(arm_obj):
    z = np.load("/home/hatch/workspace/god-molecule-promo-redo/work/mars_rig.npz", allow_pickle=True)
    r = np.load("work/rig_weights.npz"); W = r["W"]; hair = r["hair"]
    pos = z["p0_basis"].astype(np.float64); lv = z["p0_lv"]; tri = lv[z["p0_tri"]]
    cols = z["p0_cols"].astype(np.float64); vc = np.zeros((len(pos),3))
    for c in range(3): vc[:,c] = np.bincount(lv, weights=cols[:,c], minlength=len(pos))
    vc /= np.maximum(np.bincount(lv, minlength=len(pos)),1)[:,None]
    morphs = {}
    for ki, name in enumerate(["blink_L","blink_R","AA","OH","EE","MM","smile"]):
        delta = np.zeros((len(pos),3)); delta[z[f"p0_key{ki}_idx"]] = z[f"p0_key{ki}_delta"]
        morphs[name] = delta
    objs = [make_mesh("MARS_head_dreads_FULL", pos, tri, vc, weights=W, hair=hair,
                      morphs=morphs, arm_obj=arm_obj)]
    part_names = ["MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER",
                  "MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"]
    part_bone = [4,5,2,3,2,3,3,2]
    for pi in range(1,9):
        p = z[f"p{pi}_basis"].astype(np.float64); lv2 = z[f"p{pi}_lv"]; tr = lv2[z[f"p{pi}_tri"]]
        c2 = z[f"p{pi}_cols"].astype(np.float64); v2 = np.zeros((len(p),3))
        for c in range(3): v2[:,c] = np.bincount(lv2, weights=c2[:,c], minlength=len(p))
        v2 /= np.maximum(np.bincount(lv2, minlength=len(p)),1)[:,None]
        morphs = None
        if pi == 7:
            morphs = {}
            for ki, name in enumerate(["tongue_up","tongue_out"]):
                delta = np.zeros((len(p),3)); delta[z[f"p7_key{ki}_idx"]] = z[f"p7_key{ki}_delta"]
                morphs[name] = delta
        objs.append(make_mesh(part_names[pi-1], p, tr, v2, rigid_bone=part_bone[pi-1],
                              morphs=morphs, arm_obj=arm_obj))
    return objs

def rotm(axis, ang):
    return Matrix.Rotation(ang, 4, axis)
def smooth(a,b,x):
    u = min(1,max(0,(x-a)/(b-a))); return u*u*(3-2*u)
def talk_keys(f):
    """jaw 0..1, visemes dict, blink 0..1 for frame f (0-based)."""
    blink = 0.0
    for c in (30, 96, 170, 228):
        blink = max(blink, math.exp(-((f-c)/2.2)**2))
    vis = {k:0.0 for k in ("AA","OH","EE","MM","smile")}; jaw = 0.0
    if 156 <= f <= 216:
        ph = (f-156)/60.0
        jaw = 0.45+0.4*math.sin(ph*math.pi*7)**2
        seq = ["AA","EE","OH","MM","AA","OH","EE","smile"]
        k = seq[min(7,int(ph*8))]; vis[k] = 0.85
        vis["smile"] = max(vis["smile"], 0.25*smooth(200,216,f))
    return jaw, vis, blink

def bake(arm_obj, head_obj, tongue_obj, frame_offset=0, talk=True, yaw_scale=1.0):
    rest = {b.name: b.matrix_local.copy() for b in arm_obj.data.bones}
    parent = {b.name: (b.parent.name if b.parent else None) for b in arm_obj.data.bones}
    C = Vector((0,0,0.42))
    for f in range(240):
        fr = sim["frames"][(f+frame_offset) % 240]
        yaw, pitch, bob = fr["yaw"]*yaw_scale, fr["pitch"], fr["bob"]
        roll = 0.06*math.sin(((f+frame_offset)%240)/24*2*math.pi*0.35)
        R = rotm('Z',yaw) @ rotm('X',pitch) @ rotm('Y',roll)
        T = C + Vector((0,0,bob)) - R @ C
        P = {}
        P["root"] = rest["root"]; P["neck"] = rest["neck"]
        P["head"] = Matrix.Translation(T) @ R @ rest["head"]
        jaw_a, vis, blink = talk_keys(f if talk else -100)
        if not talk: jaw_a, vis = 0.0, {k:0.0 for k in vis}
        Rjaw = rotm('X', -0.30*jaw_a)  # sign checked on proof frames
        jaw_c = Vector((-0.03,-0.13,0.35))
        P["jaw"] = P["head"] @ rest["head"].inverted() @ \
            (Matrix.Translation(jaw_c) @ Rjaw @ Matrix.Translation(-jaw_c)) @ rest["jaw"]
        for en in ("eye.L","eye.R"):
            P[en] = P["head"] @ rest["head"].inverted() @ rest[en]
        Pparts = np.array(fr["particles_local"]); rots = np.array(fr["seg_rots"])
        for i in range(18):
            for s, sn in enumerate(("root","mid","tip")):
                bn = f"dread{i:02d}_{sn}"
                Rb = Matrix(rots[i,s].tolist()).to_4x4()
                anchor = Vector(curves[i,s]); p = Vector(Pparts[i,s])
                skin_m = Matrix.Translation(p) @ Rb @ Matrix.Translation(-anchor)
                # dread bones live under head: pose = head_pose * head_rest^-1 * skin * rest
                P[bn] = P["head"] @ rest["head"].inverted() @ skin_m @ rest[bn]
        scene.frame_set(f+1)
        for bn in NAMES:
            pb = arm_obj.pose.bones[bn]
            par = parent[bn]
            rest_local = (rest[par].inverted() @ rest[bn]) if par else rest[bn]
            p_par = P[par] if par else Matrix.Identity(4)
            basis = rest_local.inverted() @ p_par.inverted() @ P[bn]
            loc, quat, _ = basis.decompose()
            pb.location = loc; pb.rotation_quaternion = quat
            pb.keyframe_insert("location", frame=f+1)
            pb.keyframe_insert("rotation_quaternion", frame=f+1)
        if head_obj and head_obj.data.shape_keys:
            kb = head_obj.data.shape_keys.key_blocks
            vals = {"blink_L":blink,"blink_R":blink, **vis}
            for k,v in vals.items():
                if k in kb:
                    kb[k].value = v; kb[k].keyframe_insert("value", frame=f+1)
        if tongue_obj and tongue_obj.data.shape_keys:
            kb = tongue_obj.data.shape_keys.key_blocks
            if "tongue_out" in kb:
                kb["tongue_out"].value = 0.3*jaw_a
                kb["tongue_out"].keyframe_insert("value", frame=f+1)

arm = make_armature("MARS_dread_rig")
if MODE == "full":
    objs = load_full(arm)
    bake(arm, objs[0], objs[6])
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"work/mars_dread_rig_full.blend"))
    print("SAVED full blend")
else:
    objs = load_proxy(arm)
    bake(arm, objs[0], objs[6])
    # background double-head FEATURE (canon, never removed): phase-offset, silent
    arm2 = make_armature("MARS_double_head_bg")
    objs2 = load_proxy(arm2, prefix="BG_")
    bake(arm2, objs2[0], objs2[6], frame_offset=70, talk=False, yaw_scale=0.35)
    arm2.location = (0.98, 1.85, 0.72); arm2.scale = (0.68,0.68,0.68)
    arm2.rotation_euler = (0,0,-0.25)
    # lights / world / camera
    world = bpy.data.worlds.new("W"); scene.world = world; world.use_nodes = True
    bg = world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.015,0.01,0.05,1); bg.inputs[1].default_value = 1.0
    def light(name, typ, loc, energy, color, rot=(0,0,0)):
        ld = bpy.data.lights.new(name, typ); ld.energy = energy; ld.color = color
        o = bpy.data.objects.new(name, ld); o.location = loc; o.rotation_euler = rot
        scene.collection.objects.link(o); return o
    light("Key", 'AREA', (-1.6,-2.2,1.8), 260, (0.85,0.9,1.0), (math.radians(55),0,math.radians(-30)))
    light("Rim", 'AREA', (1.8,1.6,1.4), 200, (0.55,0.35,1.0), (math.radians(60),0,math.radians(140)))
    light("Fill", 'POINT', (0.4,-2.4,0.2), 60, (0.5,0.65,1.0))
    cam_d = bpy.data.cameras.new("Cam"); cam_d.lens = 42
    cam = bpy.data.objects.new("Cam", cam_d); scene.collection.objects.link(cam)
    scene.camera = cam
    target = bpy.data.objects.new("Target", None); scene.collection.objects.link(target)
    con = cam.constraints.new('TRACK_TO'); con.target = target
    con.track_axis = 'TRACK_NEGATIVE_Z'; con.up_axis = 'UP_Y'
    # camera path: front 3/4 -> side closeup (sway) -> back 3/4 -> front talk close
    keys = [(1,(0.85,-2.35,0.62),(0,0,0.44)), (60,(1.15,-2.1,0.60),(0,0,0.44)),
            (96,(2.05,-0.85,0.55),(0,0.05,0.42)), (126,(1.9,1.15,0.70),(0,0.1,0.44)),
            (156,(0.55,-2.15,0.58),(0,0,0.44)), (196,(0.35,-1.75,0.52),(-0.02,-0.05,0.42)),
            (240,(0.7,-2.2,0.60),(0,0,0.44))]
    for fr, loc, tgt in keys:
        scene.frame_set(fr); cam.location = loc; target.location = tgt
        cam.keyframe_insert("location", frame=fr); target.keyframe_insert("location", frame=fr)
    scene.render.engine = 'BLENDER_WORKBENCH'
    sh = scene.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_cavity = True
    sh.cavity_type = 'BOTH'; sh.curvature_ridge_factor = 1.5
    sh.studiolight_rotate_z = 0.6; sh.background_type = 'VIEWPORT'
    sh.background_color = (0.02,0.015,0.06)
    scene.display.render_aa = 'FXAA'
    scene.render.resolution_x = 854; scene.render.resolution_y = 480
    scene.render.image_settings.file_format = 'PNG'
    scene.render.filepath = os.path.join(ROOT, "work/frames/frame_")
    scene.view_settings.view_transform = 'Standard'
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(ROOT,"work/mars_dread_rig.blend"))
    # GLB: main rig only
    bpy.ops.object.select_all(action='DESELECT')
    for o in [arm]+objs: o.select_set(True)
    bpy.context.view_layer.objects.active = arm
    bpy.ops.export_scene.gltf(filepath=os.path.join(ROOT,"work/mars_dread_rig.glb"),
        export_format='GLB', use_selection=True, export_animations=True,
        export_morph=True, export_skins=True, export_yup=True)
    print("SAVED proxy blend + glb")
