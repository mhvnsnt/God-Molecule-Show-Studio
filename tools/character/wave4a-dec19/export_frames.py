"""Export evaluated mesh frames (pos/colour/normal per loop-vertex) for raster.c.
Real material only: texture sampled at UVs in Blender, flat oral colours from
the materials, emissive eyes flagged >1.5. Modes: mars | kevin.
Usage: blender -b FILE.blend --python export_frames.py -- MODE OUTDIR
"""
import bpy, sys, os, math, json
import numpy as np
a = sys.argv[sys.argv.index("--") + 1:]
MODE, OUT = a[0], a[1]
os.makedirs(OUT, exist_ok=True)

def mat_colour(mat):
    if mat is None: return (0.5, 0.5, 0.5), None
    img = None; base = (0.5, 0.5, 0.5)
    if mat.node_tree:
        for n in mat.node_tree.nodes:
            if n.type == 'BSDF_PRINCIPLED':
                base = tuple(n.inputs['Base Color'].default_value[:3])
                # follow Base Color link chain to the actual colour texture
                # (never the normal/roughness map)
                sock = n.inputs['Base Color']
                seen = set()
                while sock.links and sock.links[0].from_node.name not in seen:
                    src = sock.links[0].from_node; seen.add(src.name)
                    if src.type == 'TEX_IMAGE' and src.image:
                        img = src.image; break
                    nxt = None
                    for inp in src.inputs:
                        if inp.links: nxt = inp; break
                    if nxt is None: break
                    sock = nxt
            if n.type == 'EMISSION': base = tuple(x * 2.4 for x in n.inputs['Color'].default_value[:3])
        for n in mat.node_tree.nodes:
            if n.type == 'TEX_IMAGE' and n.image and n.image.colorspace_settings.name == 'sRGB':
                img = n.image
    return base, img

class Part:
    def __init__(self, obj):
        self.obj = obj
        dg = bpy.context.evaluated_depsgraph_get()
        ev = obj.evaluated_get(dg); me = ev.to_mesh()
        me.calc_loop_triangles()
        self.nv = len(me.loops)
        self.loop_vert = np.array([l.vertex_index for l in me.loops], np.int32)
        self.tri = np.array([[l for l in t.loops] for t in me.loop_triangles], np.int32)
        # colours per loop
        cols = np.zeros((self.nv, 3), np.float32)
        uv = me.uv_layers.active.data if me.uv_layers.active else None
        # lid tint attrs if present (Mars)
        tint = me.color_attributes.get("lid_tint"); lidw = me.color_attributes.get("lid_w")
        mats = [mat_colour(m) for m in me.materials] or [((0.5,)*3, None)]
        imgcache = {}
        for p in me.polygons:
            base, img = mats[p.material_index] if p.material_index < len(mats) else ((0.5,)*3, None)
            if img is not None and img.name not in imgcache:
                w, h = img.size
                px = np.array(img.pixels[:], np.float32).reshape(h, w, 4)
                imgcache[img.name] = px
            for li in p.loop_indices:
                if img is not None and uv is not None:
                    px = imgcache[img.name]; h, w = px.shape[:2]
                    u, v = uv[li].uv
                    c = px[min(h-1, max(0, int(v*h))), min(w-1, max(0, int(u*w))), :3]
                    cols[li] = np.where(c <= 0.04045, c/12.92, ((c+0.055)/1.055)**2.4)  # sRGB->linear, matches lid_tint storage
                else:
                    cols[li] = base
                if tint is not None and lidw is not None:
                    vi = me.loops[li].vertex_index
                    wgt = lidw.data[vi].color[0]
                    if wgt > 0:
                        cols[li] = cols[li] * (1-wgt) + np.array(tint.data[vi].color[:3]) * wgt
        self.cols = cols
        ev.to_mesh_clear()
    def frame(self):
        dg = bpy.context.evaluated_depsgraph_get()
        ev = self.obj.evaluated_get(dg); me = ev.to_mesh()
        V = np.zeros(len(me.vertices)*3); me.vertices.foreach_get("co", V); V = V.reshape(-1, 3)
        M = np.array(ev.matrix_world)
        Vw = V @ M[:3, :3].T + M[:3, 3]
        me.calc_loop_triangles()
        N = np.zeros(len(me.loops)*3); me.loops.foreach_get("normal", N); N = N.reshape(-1, 3)
        Nw = N @ M[:3, :3].T
        n = np.linalg.norm(Nw, axis=1, keepdims=True); Nw = Nw / np.maximum(n, 1e-9)
        ev.to_mesh_clear()
        return Vw[self.loop_vert].astype(np.float32), Nw.astype(np.float32)

def build(parts):
    tris, off = [], 0
    for p in parts:
        tris.append(p.tri + off); off += p.nv
    return np.vstack(tris), off

def write(parts, frames_pose, cam, lens, bg=(0.0, 0.0, 0.0)):
    tri, nv = build(parts)
    tri.astype(np.int32).tofile(os.path.join(OUT, "tri.bin"))
    with open(os.path.join(OUT, "meta.txt"), "w") as f: f.write(f"{nv} {len(tri)} {len(frames_pose)}\n")
    with open(os.path.join(OUT, "cam.txt"), "w") as f:
        f.write(" ".join(str(x) for x in [*cam[0], *cam[1], lens, *bg]) + "\n")
    cols = np.vstack([p.cols for p in parts])
    cols.tofile(os.path.join(OUT, "cols.bin"))
    with open(os.path.join(OUT, "frames.bin"), "wb") as f:
        for i, pose in enumerate(frames_pose):
            pose(i)
            bpy.context.view_layer.update()
            fr = [p.frame() for p in parts]
            pos = np.vstack([x[0] for x in fr]); nrm = np.vstack([x[1] for x in fr])
            pos.tofile(f); nrm.tofile(f)
            print("EXPORT", i+1, "/", len(frames_pose), flush=True)

if MODE in ("mars_cols", "kevin_cols"):
    names = (["MARS_LOD2_proper","MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER",
              "MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"] if MODE=="mars_cols" else
             ["KEVIN_body","KEVIN_head","KEVIN_TEETH_UPPER","KEVIN_TEETH_LOWER",
              "KEVIN_GUMS_UPPER","KEVIN_GUMS_LOWER","KEVIN_TONGUE","KEVIN_MOUTH_SOCK"])
    parts = [Part(bpy.data.objects[n]) for n in names]
    np.vstack([p.cols for p in parts]).tofile(os.path.join(OUT, "cols.bin"))
    print("COLS", sum(p.nv for p in parts))
elif MODE == "mars":
    arm = bpy.data.objects["MARS_rig_v2"]; head = bpy.data.objects["MARS_LOD2_proper"]
    KB = head.data.shape_keys.key_blocks
    names = ["MARS_LOD2_proper","MARS_EYE_L","MARS_EYE_R","MARS_TEETH_UPPER","MARS_TEETH_LOWER",
             "MARS_GUMS_UPPER","MARS_GUMS_LOWER","MARS_TONGUE","MARS_MOUTH_SOCK"]
    parts = [Part(bpy.data.objects[n]) for n in names]
    # dread spring state (same law as perform_line.py, plus gravity sag)
    DREADS = ["dread_T","dread_L","dread_R","dread_BL","dread_BR","dread_B"]
    st = {d: np.zeros(4) for d in DREADS}; prevv_state = [np.zeros(3), np.zeros(3)]
    FPS = 24; NF = 96
    def pose(i):
        prev, prevv = prevv_state
        t = i / FPS
        # timeline: rest -> blink x2 -> AA open -> OH -> EE -> head turn (dreads)
        jaw, keys = 0.0, {}
        if 24 <= i < 48:  # mouth open cycle
            ph = (i-24)/24.0; jaw = 0.55*math.sin(ph*math.pi)
            keys = {"AA": 0.8*math.sin(ph*math.pi)}
        elif 48 <= i < 60:
            jaw, keys = 0.25, {"OH": 1.0}
        elif 60 <= i < 72:
            jaw, keys = 0.15, {"EE": 1.0}
        blink = 0.0
        for c in (12, 84):
            blink = max(blink, max(0.0, 1-abs(i-c)/3.0))
        arm["jaw_open"] = jaw
        for kb in KB: kb.value = 0.0
        for k, v in keys.items(): KB[k].value = v
        KB["blink_L"].value = blink; KB["blink_R"].value = blink
        # head motion: gentle float, bigger turn in last third for dreads
        turn = 0.35*math.sin((i-72)/24.0*math.pi) if i >= 72 else 0.0
        pitch = 0.03*math.sin(t*1.3); yaw = 0.05*math.sin(t*0.7+1.0) + turn
        roll = 0.02*math.sin(t*0.9+2.0)
        arm.pose.bones["head"].rotation_euler = (pitch, roll, yaw)
        ang = np.array([pitch, roll, yaw]); vel = (ang-prev)*FPS; acc = (vel-prevv)*FPS
        prevv_state[0], prevv_state[1] = ang, vel
        for d in DREADS:
            s = st[d]
            for _ in range(8):
                dt = 1/FPS/8
                ax = -120*s[0] - 9*s[2] - 0.9*acc[0] - 2.0  # gravity sag bias
                az = -120*s[1] - 9*s[3] - 0.9*acc[2]
                s[2] += ax*dt; s[3] += az*dt; s[0] += s[2]*dt; s[1] += s[3]*dt
            arm.pose.bones[d].rotation_euler = (float(np.clip(s[0],-0.4,0.4)), 0, float(np.clip(s[1],-0.4,0.4)))
    write(parts, [pose]*NF, ((-0.02,-2.9,0.38), (-0.02,-0.2,0.36)), 50)
elif MODE == "kevin":
    rig = bpy.data.objects["KEVIN_rig"]; head = bpy.data.objects["KEVIN_head"]
    KB = head.data.shape_keys.key_blocks; PB = rig.pose.bones
    from mathutils import Matrix, Vector
    AWi = rig.matrix_world.to_3x3().inverted()
    names = ["KEVIN_body","KEVIN_head","KEVIN_TEETH_UPPER","KEVIN_TEETH_LOWER",
             "KEVIN_GUMS_UPPER","KEVIN_GUMS_LOWER","KEVIN_TONGUE","KEVIN_MOUTH_SOCK"]
    parts = [Part(bpy.data.objects[n]) for n in names]
    for b in PB:
        if b.name != "Jaw": b.rotation_mode = 'QUATERNION'
    def rot(bn, axis, ang):
        if abs(ang) < 1e-7: return
        pb = PB[bn]; M = pb.matrix.copy(); p = M.translation.copy()
        ax = (AWi @ Vector(axis)).normalized()
        pb.matrix = Matrix.Translation(p) @ Matrix.Rotation(ang, 4, ax) @ Matrix.Translation(-p) @ M
        bpy.context.view_layer.update()
    FPS = 24; NF = 12  # stepped x8 key poses for proof under VM load
    def pose(i):
        i = i*8
        t = i/FPS
        for b in PB:
            if b.name != "Jaw": b.rotation_quaternion = (1,0,0,0)
        bpy.context.view_layer.update()
        # arms: T-pose -> down 1.0 rad (gate pose) -> relaxed 0.62 -> gesture
        if i < 36: down = 1.0*(i/36.0)
        elif i < 60: down = 1.0 - 0.38*((i-36)/24.0)
        else: down = 0.62
        gest = 0.35*max(0.0, math.sin((i-60)/36.0*math.pi)) if i >= 60 else 0.0
        for side, sg in (("Left",1),("Right",-1)):
            rot(side+"Arm", (1,0,0), sg*down)
            rot(side+"Arm", (0,0,1), sg*0.12)
            rot(side+"ForeArm", (0,1,0), -(0.25 + (gest if side=="Right" else 0)))
        # face: blink + jaw/viseme cycle
        blink = max(0.0, 1-abs(i-20)/3.0)
        jaw = 0.4*max(0.0, math.sin(t*2*math.pi*1.1)) if i >= 48 else 0.0
        rig["jaw_open"] = jaw
        for kb in KB[1:]: kb.value = 0.0
        KB["blink_L"].value = blink; KB["blink_R"].value = blink
        if i >= 48: KB["AA"].value = jaw
    # camera: torso framing to show shirt/shoulders (Kevin ~0.9 unit rig in perform scale? measure)
    V = np.array([head.matrix_world @ v.co for v in head.data.vertices])
    c = V.mean(0); print("KEVIN head centre", c, "extent", V.max(0)-V.min(0), flush=True)
    cam = (tuple(c + np.array([0.55,-1.15,0.05])), tuple(c + np.array([0,0,-0.28])))
    write(parts, [pose]*NF, cam, 50, bg=(0.012,0.014,0.022))
print("DONE", MODE)
