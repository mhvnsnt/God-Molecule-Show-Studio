"""God Molecule Ep2 real 3D props, Dec 22. Blender 4.0 headless.
Replaces flat PIL overlays in build_chunks.py (sandwich/restaurant/
waiter/farm/concept/bell) with detailed 3D builds + alpha loops.
Farm Kevins: held kevin_skel.glb (static_v6_approved) linked instances.
Mars: held mars_skel.glb clean alpha, no square crop. Front = -Y.
Loop = 48f @24fps, key at f49 == f1."""
import bpy, math, os, random, time
from mathutils import Vector
random.seed(7)
OUT = os.path.expanduser("~/workspace/god-molecule-ep02-3d-dec22/props")
KEVIN = os.path.expanduser("~/workspace/god-molecule-godot-kevin-mars-dec21/project/assets/kevin_skel.glb")
MARS = os.path.expanduser("~/workspace/god-molecule-godot-kevin-mars-dec21/project/assets/mars_skel.glb")
T0 = time.time()
def log(*a): print(f"[{time.time()-T0:7.1f}s]", *a, flush=True)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.fps = 24; sc.frame_start = 1; sc.frame_end = 48
sc.eevee.taa_render_samples = 12
sc.eevee.shadow_cube_size = '512'
sc.eevee.use_soft_shadows = False
sc.view_settings.view_transform = 'AgX'
sc.view_settings.look = 'AgX - Medium High Contrast'
sc.world = bpy.data.worlds.new('world'); sc.world.use_nodes = True

# ---------- materials ----------
_mats = {}
def mat(name, rgb, rough=0.75, metal=0.0, alpha=1.0, emit=None, emit_s=0.0, noise=0.0):
    if name in _mats: return _mats[name]
    m = bpy.data.materials.new(name); m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (*rgb, 1)
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    bsdf.inputs['Alpha'].default_value = alpha
    if emit:
        bsdf.inputs['Emission Color'].default_value = (*emit, 1)
        bsdf.inputs['Emission Strength'].default_value = emit_s
    if alpha < 1:
        m.blend_method = 'BLEND'; m.shadow_method = 'NONE'
    if noise:
        nt = m.node_tree
        tex = nt.nodes.new('ShaderNodeTexNoise'); tex.inputs['Scale'].default_value = noise
        tex.inputs['Detail'].default_value = 4
        ramp = nt.nodes.new('ShaderNodeValToRGB')
        ramp.color_ramp.elements[0].color = (*(c*0.78 for c in rgb), 1)
        ramp.color_ramp.elements[1].color = (*(min(1, c*1.14) for c in rgb), 1)
        bump = nt.nodes.new('ShaderNodeBump'); bump.inputs['Strength'].default_value = 0.35
        bump.inputs['Distance'].default_value = 0.06
        nt.links.new(tex.outputs['Fac'], ramp.inputs['Fac'])
        nt.links.new(ramp.outputs['Color'], bsdf.inputs['Base Color'])
        nt.links.new(tex.outputs['Fac'], bump.inputs['Height'])
        nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
    _mats[name] = m; return m

def ghost(name, rgb, alpha=0.32):
    return mat(name, rgb, rough=0.25, alpha=alpha, emit=rgb, emit_s=0.35)

# ---------- object helpers ----------
CUR = [None]   # current collection
def coll(name):
    c = bpy.data.collections.new(name); sc.collection.children.link(c); CUR[0] = c; return c
_upd=set()
def reg(o, parent=None):
    for c in list(o.users_collection): c.objects.unlink(o)
    CUR[0].objects.link(o)
    if parent is not None:
        if parent.name not in _upd:
            bpy.context.view_layer.update(); _upd.add(parent.name)
        o.parent = parent
        o.matrix_parent_inverse = parent.matrix_world.inverted()
    return o
def empty(name, loc=(0,0,0), parent=None):
    o = bpy.data.objects.new(name, None); o.empty_display_type = 'PLAIN_AXES'
    o.empty_display_size = 0.18; o.location = loc
    return reg(o, parent)
def finish(o, material, parent=None, smooth=True):
    if material: o.data.materials.append(material)
    if smooth and o.type == 'MESH':
        for p in o.data.polygons: p.use_smooth = True
    return reg(o, parent)
def box(name, loc, dims, material, rot=(0,0,0), bevel=0.0, parent=None):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.dimensions = dims
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        mod = o.modifiers.new('bev', 'BEVEL'); mod.width = bevel; mod.segments = 3
    return finish(o, material, parent, smooth=bool(bevel))
def ellip(name, loc, scale, material, rot=(0,0,0), parent=None, seg=28):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=seg, ring_count=max(10, seg//2),
                                         radius=1, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    return finish(o, material, parent)
def cyl(name, loc, radius, depth, material, rot=(0,0,0), parent=None, verts=24):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=radius, depth=depth,
                                        location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    return finish(o, material, parent)
def between(name, a, b, radius, material, parent=None, cone=False, r2=None):
    a, b = Vector(a), Vector(b); d = b - a; L = d.length
    if cone:
        bpy.ops.mesh.primitive_cone_add(vertices=20, radius1=radius,
            radius2=0.0 if r2 is None else r2, depth=L, location=(a+b)/2)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=16, radius=radius, depth=L,
                                            location=(a+b)/2)
    o = bpy.context.object; o.name = name
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return finish(o, material, parent)
def torus(name, loc, major, minor, material, rot=(math.radians(90),0,0),
          scale=(1,1,1), parent=None):
    bpy.ops.mesh.primitive_torus_add(major_segments=40, minor_segments=14,
        major_radius=major, minor_radius=minor, location=loc, rotation=rot)
    o = bpy.context.object; o.name = name; o.scale = scale
    return finish(o, material, parent)
def tube(name, pts, radius, material, parent=None):
    cu = bpy.data.curves.new(name, 'CURVE'); cu.dimensions = '3D'
    cu.bevel_depth = radius; cu.bevel_resolution = 3
    sp = cu.splines.new('BEZIER'); sp.bezier_points.add(len(pts)-1)
    for bp, p in zip(sp.bezier_points, pts):
        bp.co = p; bp.handle_left_type = bp.handle_right_type = 'AUTO'
    o = bpy.data.objects.new(name, cu); sc.collection.objects.link(o)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.name = name
    o.select_set(False)
    return finish(o, material, parent)
def mesh_obj(name, verts, faces, material, loc=(0,0,0), parent=None, solidify=0.0):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces); me.update()
    o = bpy.data.objects.new(name, me); o.location = loc
    sc.collection.objects.link(o)
    if solidify:
        mod = o.modifiers.new('sol', 'SOLIDIFY'); mod.thickness = solidify
    return finish(o, material, parent)
def wavy_disc(name, loc, rx, ry, material, parent=None, wave=0.07, thick=0.05):
    verts = [(0,0,0)]; faces = []; rings = [(0.45, 14), (0.78, 22), (1.0, 30)]
    idx = []
    for rr, n in rings:
        row = []
        for i in range(n):
            a = 2*math.pi*i/n
            z = wave*math.sin(a*5 + rr*3)*rr
            verts.append((math.cos(a)*rx*rr, math.sin(a)*ry*rr, z)); row.append(len(verts)-1)
        idx.append(row)
    for i in range(len(idx[0])):
        faces.append((0, idx[0][i], idx[0][(i+1) % len(idx[0])]))
    for r in range(2):
        a_, b_ = idx[r], idx[r+1]
        for i in range(len(b_)):
            j = i*len(a_)//len(b_); j2 = (i+1)*len(a_)//len(b_) % len(a_)
            faces.append((a_[j], b_[i], b_[(i+1) % len(b_)]))
            if j2 != j: faces.append((a_[j], b_[(i+1) % len(b_)], a_[j2]))
    return mesh_obj(name, verts, faces, material, loc, parent, solidify=thick)
def feather(name, base, direction, length, width, material, parent=None, thick=0.035):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=16, ring_count=10, radius=1)
    o = bpy.context.object; o.name = name
    for v in o.data.vertices:
        v.co.x *= (1 - 0.5*abs(v.co.z)**1.4)
        v.co.y *= (1 - 0.3*abs(v.co.z))
    d = Vector(direction).normalized()
    o.scale = (width, thick, length/2)
    o.location = Vector(base) + d*(length/2)
    o.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
    return finish(o, material, parent)
def text3d(name, body, loc, size, material, rot=(math.radians(90),0,0), parent=None, extrude=0.025):
    bpy.ops.object.text_add(location=loc, rotation=rot)
    o = bpy.context.object; o.name = name
    o.data.body = body; o.data.size = size; o.data.align_x = 'CENTER'; o.data.align_y = 'CENTER'
    o.data.extrude = extrude; o.data.bevel_depth = 0.006; o.data.bevel_resolution = 2
    o.data.materials.append(material)
    bpy.context.view_layer.objects.active = o; o.select_set(True)
    bpy.ops.object.convert(target='MESH'); o = bpy.context.object; o.name = name
    o.select_set(False)
    return reg(o, parent)
def prism_roof(name, loc, w, d, h, material, parent=None):
    x, y = w/2, d/2
    v = [(-x,-y,0),(x,-y,0),(0,-y,h),(-x,y,0),(x,y,0),(0,y,h)]
    f = [(0,2,5,3),(2,1,4,5),(0,1,2),(5,4,3),(0,3,4,1)]
    return mesh_obj(name, v, f, material, loc, parent)
def key(o, frame, loc=None, rot=None, scale=None):
    if loc is not None: o.location = loc; o.keyframe_insert('location', frame=frame)
    if rot is not None: o.rotation_euler = rot; o.keyframe_insert('rotation_euler', frame=frame)
    if scale is not None: o.scale = scale; o.keyframe_insert('scale', frame=frame)
def loop_keys(o, frames_vals, kind='loc'):
    for fr, val in frames_vals:
        if kind == 'loc': key(o, fr, loc=val)
        elif kind == 'rot': key(o, fr, rot=val)
        else: key(o, fr, scale=val)

# palette
SAND   = mat('sand', (0.85,0.66,0.38), noise=6)
CRUST  = mat('crust', (0.78,0.52,0.24), noise=5)
CRUMB  = mat('crumb', (0.95,0.82,0.55), noise=8)
LETT   = mat('lettuce', (0.35,0.72,0.25), rough=0.55)
LETT2  = mat('lettuce_light', (0.55,0.85,0.35), rough=0.55)
TOM    = mat('tomato', (0.85,0.16,0.10), rough=0.35)
TOMIN  = mat('tomato_in', (0.95,0.42,0.30), rough=0.45)
CHEESE = mat('cheese', (0.98,0.72,0.14), rough=0.4)
MEAT   = mat('meat', (0.62,0.30,0.22), rough=0.6, noise=7)
ONION  = mat('onion', (0.92,0.85,0.95), rough=0.35)
PICKLE = mat('pickle', (0.30,0.55,0.20), rough=0.4)
CREAM  = mat('cream', (0.97,0.93,0.82))
DARK   = mat('dark', (0.10,0.08,0.10))
WHITE  = mat('white', (0.98,0.97,0.94), rough=0.4)
TEETH  = mat('teeth', (1.0,0.98,0.92), rough=0.3)
LIPS   = mat('lips', (0.72,0.14,0.20), rough=0.45)
MOUTH  = mat('mouth_cavity', (0.28,0.03,0.08), rough=0.9)
TONGUE = mat('tongue', (0.88,0.38,0.45), rough=0.5)
GOLD   = mat('gold', (0.95,0.72,0.25), rough=0.28, metal=0.9)
CHROME = mat('chrome', (0.92,0.94,0.96), rough=0.12, metal=1.0)
WOOD   = mat('wood', (0.55,0.36,0.20), noise=4)
WOODD  = mat('wood_dark', (0.38,0.24,0.14), noise=4)

# ================= SANDWICH MIRAGE =================
def build_sandwich(root, ox, oy, oz, ghosted=False):
    g = (lambda n, c: ghost(n+'_mirage', c, 0.30)) if ghosted else (lambda n, c: mat(n, c))
    crust = ghost('crust_m', (0.95,0.75,0.45), .34) if ghosted else CRUST
    crumb = ghost('crumb_m', (1.0,0.9,0.65), .34) if ghosted else CRUMB
    lett  = ghost('lett_m', (0.55,0.95,0.45), .30) if ghosted else LETT
    lett2 = ghost('lett2_m', (0.7,1.0,0.55), .30) if ghosted else LETT2
    tom   = ghost('tom_m', (1.0,0.4,0.3), .32) if ghosted else TOM
    tomin = ghost('tomin_m', (1.0,0.6,0.45), .32) if ghosted else TOMIN
    cheese= ghost('cheese_m', (1.0,0.85,0.3), .32) if ghosted else CHEESE
    meat  = ghost('meat_m', (0.85,0.5,0.4), .32) if ghosted else MEAT
    w = (lambda z: 0.10*math.sin(z*2.6)) if ghosted else (lambda z: 0.0)
    P = root
    # bottom bread + crumb face
    box('bread_bottom', (ox+w(0.3), oy, oz+0.30), (3.2,2.2,0.55), crust, bevel=0.24, parent=P)
    box('crumb_bottom', (ox+w(0.55), oy-0.06, oz+0.56), (2.95,2.0,0.14), crumb, bevel=0.07, parent=P)
    # meat layer wavy + folds
    wavy_disc('meat_layer', (ox+w(0.72), oy, oz+0.72), 1.62, 1.12, meat, parent=P, wave=0.09, thick=0.10)
    for i in range(7):
        a = i/7*2*math.pi
        ellip('meat_fold', (ox+math.cos(a)*1.45, oy+math.sin(a)*0.98, oz+0.68),
              (0.30,0.22,0.10), meat, parent=P, seg=16)
    # cheese droop sheet (grid, corners fall)
    verts, faces = [], []
    N = 8
    for j in range(N+1):
        for i in range(N+1):
            x = (i/N-0.5)*3.3; y = (j/N-0.5)*2.3
            edge = max(abs(x)/1.65, abs(y)/1.15)
            z = -0.34*max(0, edge-0.72)**1.5*3 + 0.03*math.sin(x*4)
            verts.append((x, y, z))
    for j in range(N):
        for i in range(N):
            a = j*(N+1)+i; faces.append((a, a+1, a+N+2, a+N+1))
    ch = mesh_obj('cheese_sheet', verts, faces, cheese, (ox+w(0.9), oy, oz+0.92), P, solidify=0.05)
    ch.rotation_euler = (0, 0, math.radians(7))
    # tomato slices x3 with inner + seeds
    for k, tx in enumerate((-1.0, 0.0, 1.0)):
        cyl('tomato', (ox+tx+w(1.05), oy+(0.18 if k==1 else -0.15), oz+1.06), 0.56, 0.20, tom, parent=P)
        cyl('tomato_in', (ox+tx+w(1.05), oy+(0.18 if k==1 else -0.15), oz+1.17), 0.44, 0.03, tomin, parent=P)
        for s in range(6):
            a = s/6*2*math.pi
            ellip('tomato_seed', (ox+tx+math.cos(a)*0.27, oy+(0.18 if k==1 else -0.15)+math.sin(a)*0.27, oz+1.19),
                  (0.07,0.045,0.02), crumb, parent=P, seg=10)
    # onion rings + pickles
    for i, (px, py) in enumerate([(-1.25,-0.55),(0.55,0.62),(1.3,-0.4)]):
        torus('onion_ring', (ox+px, oy+py, oz+1.22), 0.30, 0.045,
              ghost('onion_m',(0.95,0.9,1),.3) if ghosted else ONION,
              rot=(0,0,0), parent=P)
    for px, py in [(-0.55,0.55),(0.95,0.35),(-1.35,0.25)]:
        cyl('pickle', (ox+px, oy+py, oz+1.24), 0.26, 0.09,
            ghost('pickle_m',(0.5,0.9,0.4),.3) if ghosted else PICKLE, parent=P)
    # lettuce ruffle: wavy disc + edge frills
    wavy_disc('lettuce_layer', (ox+w(1.35), oy, oz+1.34), 1.78, 1.28, lett, parent=P, wave=0.13, thick=0.045)
    for i in range(18):
        a = i/18*2*math.pi
        ellip('lettuce_frill', (ox+math.cos(a)*1.66, oy+math.sin(a)*1.18, oz+1.34+0.10*math.sin(a*5)),
              (0.24,0.20,0.09), lett2 if i % 2 else lett, parent=P, seg=14)
    # top bread dome + crumb underside + sesame
    box('crumb_top', (ox+w(1.5), oy-0.05, oz+1.50), (2.95,2.0,0.14), crumb, bevel=0.07, parent=P)
    ellip('bread_top_dome', (ox+w(1.75), oy, oz+1.72), (1.62,1.12,0.52), crust, parent=P)
    box('bread_top_base', (ox+w(1.62), oy, oz+1.60), (3.2,2.2,0.34), crust, bevel=0.16, parent=P)
    if not ghosted:
        for i in range(26):
            a = random.uniform(0, 2*math.pi); r = random.uniform(0.15, 0.92)
            sx, sy = math.cos(a)*1.45*r, math.sin(a)*0.98*r
            sz = oz+1.72+0.52*math.sqrt(max(0.02, 1-r*r))
            ellip('sesame', (ox+sx, oy+sy, sz), (0.075,0.045,0.03), CREAM,
                  rot=(0,0,a), parent=P, seg=10)
    return oz+2.24

coll('sandwich_mirage')
sw_root = empty('sandwich_root')
# sand pile + grains
ellip('sand_pile', (0,0,-0.18), (2.5,1.9,0.55), SAND, parent=sw_root)
ellip('sand_pile2', (1.7,0.7,-0.28), (1.3,1.0,0.4), SAND, parent=sw_root)
for i in range(40):
    a = random.uniform(0,2*math.pi); r = random.uniform(1.2,2.6)
    ellip('sand_grain', (math.cos(a)*r, math.sin(a)*r*0.75, 0.05),
          (0.06,0.05,0.04), SAND, parent=sw_root, seg=8)
top_z = build_sandwich(sw_root, 0, 0, 0.18)
# toothpick + wavy flag + 3D text
between('toothpick', (0,0,top_z-0.7), (0.06,0,top_z+0.95), 0.035, WOOD, parent=sw_root)
ellip('toothpick_olive', (0.03,0,top_z+0.28), (0.17,0.17,0.20),
      mat('olive',(0.35,0.5,0.15),rough=0.35), parent=sw_root)
torus('olive_pimento', (0.03,-0.16,top_z+0.28), 0.07, 0.035, TOM, parent=sw_root)
verts, faces = [], []; N = 10
for j in range(5):
    for i in range(N+1):
        x = i/N*1.55; z = (j/4-0.5)*0.62
        verts.append((x, 0.10*math.sin(x*4.2)*(i/N), z))
for j in range(4):
    for i in range(N):
        a = j*(N+1)+i; faces.append((a,a+1,a+N+2,a+N+1))
flag = mesh_obj('flag', verts, faces, CREAM, (0.06,0,top_z+0.62), sw_root, solidify=0.02)
text3d('flag_text', 'DESERT\nSANDWICH', (0.84,-0.10,top_z+0.62), 0.21,
       mat('flag_ink',(0.45,0.22,0.08)), parent=sw_root, extrude=0.015)
# mirage duplicate behind, raised, transparent, flattened
mir = empty('mirage_root', (0.4, 3.1, 0.85), parent=sw_root)
build_sandwich(mir, 0.4, 3.1, 1.0, ghosted=True)
mir.scale = (1.18, 1.0, 0.72)
# heat shimmer tubes between real and mirage
shim = ghost('shimmer', (0.75,0.95,1.0), 0.16)
for i, sx in enumerate((-1.5,-0.75,0.0,0.75,1.5)):
    pts = [(sx+0.16*math.sin(t*5+i), 1.55, 0.25+t*2.5) for t in (0,0.25,0.5,0.75,1.0)]
    tube('heat_shimmer', pts, 0.032, shim, parent=sw_root)
    pts = [(sx+0.13*math.sin(t*6+i*2), -1.35, 0.2+t*1.9) for t in (0,0.33,0.66,1.0)]
    tube('heat_shimmer_front', pts, 0.026, shim, parent=sw_root)
loop_keys(mir, [(1,(0.4,3.1,0.85)),(24,(0.55,3.1,1.02)),(49,(0.4,3.1,0.85))], 'loc')
log('sandwich done')

# ================= LIVING RESTAURANT =================
coll('living_restaurant')
WALL  = mat('wall', (0.82,0.60,0.40), noise=3)
WALLD = mat('wall_dark', (0.68,0.47,0.30), noise=3)
ROOFM = mat('roof', (0.55,0.22,0.16), noise=5)
ROOFD = mat('roof_dark', (0.42,0.16,0.12), noise=5)
STONE = mat('stone', (0.55,0.52,0.50), noise=6)
GLOWW = mat('window_glow', (1.0,0.82,0.45), emit=(1.0,0.75,0.35), emit_s=1.6)
re_root = empty('restaurant_root')          # breathing scale
# foundation + walls + siding planks (real depth)
box('foundation', (0,0,0.22), (5.0,3.9,0.45), STONE, bevel=0.06, parent=re_root)
for i in range(9):
    box('foundation_stone', (-2.2+i*0.55, -1.96, 0.22), (0.46,0.08,0.34), STONE, bevel=0.04, parent=re_root)
box('walls', (0,0,1.95), (4.6,3.5,3.1), WALL, bevel=0.08, parent=re_root)
for i in range(7):
    z = 0.72+i*0.42
    box('siding_front', (0,-1.77,z), (4.62,0.07,0.16), WALLD, parent=re_root)
    box('siding_left', (-2.32,0,z), (0.07,3.52,0.16), WALLD, parent=re_root)
    box('siding_right', (2.32,0,z), (0.07,3.52,0.16), WALLD, parent=re_root)
    box('siding_back', (0,1.77,z), (4.62,0.07,0.16), WALLD, parent=re_root)
for sx in (-2.28, 2.28):
    for sy in (-1.73, 1.73):
        cyl('corner_post', (sx,sy,1.95), 0.13, 3.15, WOODD, parent=re_root)
# roof prism + shingle rows + ridge + chimney + smoke
prism_roof('roof', (0,0,3.48), 5.5, 4.3, 1.85, ROOFM, parent=re_root)
for side in (-1, 1):
    for i in range(5):
        t = i/5
        x = side*(2.62-2.45*t); z = 3.62+1.62*t
        box('shingle_row', (x,0,z), (0.62,4.34,0.09), ROOFD if i%2 else ROOFM,
            rot=(0, side*math.radians(34), 0), parent=re_root)
cyl('ridge', (0,0,5.36), 0.14, 4.4, ROOFD, rot=(math.radians(90),0,0), parent=re_root)
box('chimney', (1.55,0.9,5.15), (0.62,0.62,1.25), mat('brick',(0.62,0.30,0.22),noise=6),
    bevel=0.04, parent=re_root)
box('chimney_cap', (1.55,0.9,5.82), (0.82,0.82,0.16), STONE, bevel=0.04, parent=re_root)
smoke_m = ghost('smoke', (0.92,0.93,0.96), 0.4)
smokes = []
for i in range(4):
    s = ellip('smoke_puff', (1.55+0.16*i, 0.9, 6.15+0.42*i),
              (0.24+0.09*i,)*3, smoke_m, parent=re_root, seg=16)
    smokes.append(s)
# gable trim
between('gable_trim_l', (-2.72,-2.16,3.5), (0,-2.16,5.36), 0.09, WOODD, parent=re_root)
between('gable_trim_r', (2.72,-2.16,3.5), (0,-2.16,5.36), 0.09, WOODD, parent=re_root)
# --- mouth sign (front gable): plaque, lips, cavity, teeth, jaw, tongue
ellip('mouth_plaque', (0,-1.84,4.28), (1.24,0.18,0.70), CREAM, parent=re_root)
ellip('mouth_cavity', (0,-2.02,4.28), (1.12,0.22,0.52), MOUTH, parent=re_root)
torus('mouth_lips', (0,-2.06,4.28), 0.92, 0.20, LIPS, scale=(1.28,0.62,1), parent=re_root)
for i in range(7):
    x = -0.84+i*0.28
    box('upper_tooth', (x,-2.14,4.58-0.10*abs(i-3)/3), (0.22,0.14,0.34), TEETH, bevel=0.05, parent=re_root)
jaw = empty('mouth_jaw', (0,-2.02,3.98), parent=re_root)
ellip('tongue', (0,-2.10,3.98), (0.62,0.16,0.20), TONGUE, parent=jaw)
for i in range(6):
    x = -0.70+i*0.28
    box('lower_tooth', (x,-2.14,4.06-0.06*abs(i-2.5)/2.5), (0.20,0.13,0.26), TEETH, bevel=0.05, parent=jaw)
torus('lower_lip', (0,-2.08,3.92), 0.80, 0.15, LIPS, scale=(1.28,0.5,1), parent=jaw)
# --- window eyes (blink lids + moving pupils)
eye_parts = []
for side, ex in (('l',-1.45),('r',1.45)):
    box('eye_frame', (ex,-1.80,2.72), (1.24,0.18,1.24), WOODD, bevel=0.08, parent=re_root)
    ellip('eyeball', (ex,-1.88,2.72), (0.52,0.30,0.52), WHITE, parent=re_root)
    pup = empty(f'pupil_{side}', (ex,-2.14,2.72), parent=re_root)
    cyl('iris', (ex,-2.14,2.72), 0.24, 0.08, mat('iris',(0.20,0.35,0.75),rough=0.3),
        rot=(math.radians(90),0,0), parent=pup)
    cyl('pupil', (ex,-2.19,2.72), 0.12, 0.06, DARK, rot=(math.radians(90),0,0), parent=pup)
    ellip('eye_glint', (ex+0.09,-2.24,2.84), (0.055,)*3,
          mat('glint',(1,1,1),emit=(1,1,1),emit_s=2), parent=pup, seg=10)
    lid = ellip('eyelid', (ex,-1.94,3.20), (0.54,0.22,0.15), WALLD, parent=re_root)
    box('brow', (ex,-1.92,3.42), (1.05,0.14,0.18), WOODD,
        rot=(0,0,math.radians(-8 if side=='l' else 8)), bevel=0.06, parent=re_root)
    # flower box under eye
    box('flower_box', (ex,-1.98,1.98), (1.2,0.34,0.30), WOOD, bevel=0.05, parent=re_root)
    for i in range(5):
        ellip('flower', (ex-0.44+i*0.22, -2.02, 2.22), (0.11,0.11,0.11),
              mat(f'flower{i%3}', [(0.9,0.25,0.35),(0.98,0.75,0.2),(0.85,0.45,0.85)][i%3]),
              parent=re_root, seg=12)
        ellip('leaf', (ex-0.33+i*0.22, -1.96, 2.16), (0.10,0.07,0.06), LETT, parent=re_root, seg=10)
    eye_parts.append((pup, lid, ex))
# --- door (hinged), arch, awning, lanterns, steps
box('door_frame', (0,-1.80,1.28), (1.36,0.20,2.30), WOODD, bevel=0.07, parent=re_root)
cyl('door_arch_frame', (0,-1.80,2.42), 0.68, 0.20, WOODD, rot=(math.radians(90),0,0), parent=re_root)
ellip('door_glow', (0,-1.86,1.30), (0.55,0.10,1.02), GLOWW, parent=re_root)
door = empty('door_hinge', (-0.56,-1.92,0.30), parent=re_root)
box('door', (0,-1.92,1.28), (1.12,0.12,1.96), mat('door_red',(0.62,0.18,0.16),noise=4),
    bevel=0.05, parent=door)
cyl('door_arch', (0,-1.92,2.26), 0.56, 0.12, mat('door_red2',(0.62,0.18,0.16)),
    rot=(math.radians(90),0,0), parent=door)
cyl('door_window', (0,-2.00,1.86), 0.30, 0.06, GLOWW, rot=(math.radians(90),0,0), parent=door)
torus('door_window_rim', (0,-2.01,1.86), 0.31, 0.045, GOLD, parent=door)
for i in range(3):
    box('door_plank', (-0.36+i*0.36,-1.99,1.05), (0.07,0.05,1.5), WOODD, parent=door)
ellip('door_knob', (0.42,-2.04,1.22), (0.09,)*3, GOLD, parent=door, seg=14)
# awning stripes
for i in range(4):
    box('awning', (-0.63+i*0.42, -2.18, 2.82), (0.42,0.95,0.07),
        mat('awning_red',(0.78,0.20,0.20)) if i%2 else CREAM,
        rot=(math.radians(-32),0,0), parent=re_root)
between('awning_rod_l', (-0.85,-1.8,2.58), (-0.85,-2.55,2.56), 0.035, WOODD, parent=re_root)
between('awning_rod_r', (0.85,-1.8,2.58), (0.85,-2.55,2.56), 0.035, WOODD, parent=re_root)
for lx in (-0.95, 0.95):
    between('lantern_arm', (lx,-1.8,2.30), (lx,-2.25,2.30), 0.035, DARK, parent=re_root)
    ellip('lantern', (lx,-2.25,2.05), (0.17,0.17,0.22),
          mat('lantern_glow',(1,0.8,0.4),emit=(1,0.72,0.3),emit_s=2.2), parent=re_root, seg=16)
    cyl('lantern_cap', (lx,-2.25,2.30), 0.20, 0.08, DARK, parent=re_root)
box('step1', (0,-2.25,0.16), (1.9,0.85,0.32), STONE, bevel=0.05, parent=re_root)
box('step2', (0,-2.55,0.07), (2.3,0.7,0.15), STONE, bevel=0.04, parent=re_root)
# side glowing windows with mullions
for sx in (-2.34, 2.34):
    for wy in (-0.85, 0.85):
        box('side_window_frame', (sx,wy,2.15), (0.14,1.05,1.25), WOODD, bevel=0.05, parent=re_root)
        box('side_window_glow', (sx*1.035,wy,2.15), (0.08,0.88,1.08), GLOWW, parent=re_root)
        box('mullion_v', (sx*1.05,wy,2.15), (0.06,0.08,1.08), WOODD, parent=re_root)
        box('mullion_h', (sx*1.05,wy,2.15), (0.06,0.88,0.08), WOODD, parent=re_root)
# menu A-board
mb = empty('menu_board', (1.95,-2.45,0), parent=re_root)
box('menu_panel', (1.95,-2.52,0.62), (0.95,0.08,1.25), WOODD, rot=(math.radians(14),0,0), bevel=0.03, parent=mb)
box('menu_panel_back', (1.95,-2.30,0.62), (0.95,0.08,1.25), WOODD, rot=(math.radians(-14),0,0), bevel=0.03, parent=mb)
box('menu_face', (1.95,-2.60,0.66), (0.80,0.05,1.05), CREAM, rot=(math.radians(14),0,0), parent=mb)
text3d('menu_text', 'MENU', (1.95,-2.74,0.96), 0.28, mat('menu_ink',(0.3,0.15,0.08)),
       rot=(math.radians(90+14),0,0), parent=mb, extrude=0.012)
for i in range(3):
    box('menu_line', (1.95,-2.65+0.012*i,0.62-i*0.20), (0.55-0.1*i,0.03,0.05),
        mat('menu_line_m',(0.45,0.35,0.25)), rot=(math.radians(14),0,0), parent=mb)
# animation: breathing, blink, pupil look, jaw chomp, door sway, smoke rise
loop_keys(re_root, [(1,(1,1,1)),(24,(1.028,1.035,1.012)),(49,(1,1,1))], 'scale')
for pup, lid, ex in eye_parts:
    loop_keys(pup, [(1,(ex,-2.14,2.72)),(12,(ex-0.16,-2.14,2.78)),(24,(ex+0.16,-2.14,2.66)),
                    (36,(ex,-2.14,2.82)),(49,(ex,-2.14,2.72))], 'loc')
    base_loc, base_scl = tuple(lid.location), tuple(lid.scale)
    closed_loc = (base_loc[0], base_loc[1]-0.06, 2.74); closed_scl = (0.58,0.26,0.54)
    for fr, l, s in [(1,base_loc,base_scl),(29,base_loc,base_scl),(33,closed_loc,closed_scl),
                     (37,base_loc,base_scl),(49,base_loc,base_scl)]:
        key(lid, fr, loc=l, scale=s)
loop_keys(jaw, [(1,(0,-2.02,3.98)),(10,(0,-2.06,3.84)),(18,(0,-2.02,3.98)),
                (30,(0,-2.06,3.86)),(40,(0,-2.02,3.98)),(49,(0,-2.02,3.98))], 'loc')
loop_keys(door, [(1,(0,0,0)),(16,(0,0,math.radians(-13))),(30,(0,0,math.radians(-4))),
                 (42,(0,0,math.radians(-10))),(49,(0,0,0))], 'rot')
for i, s in enumerate(smokes):
    bl, bs = tuple(s.location), tuple(s.scale)
    loop_keys(s, [(1,bl),(24,(bl[0]+0.22,bl[1],bl[2]+0.30)),(49,bl)], 'loc')
    loop_keys(s, [(1,bs),(24,tuple(v*1.22 for v in bs)),(49,bs)], 'scale')
log('restaurant done')

# ================= VULTURE WAITER =================
coll('vulture_waiter')
FEATH  = mat('feather', (0.23,0.20,0.27), noise=7)
FEATH2 = mat('feather2', (0.34,0.29,0.38), noise=7)
FEATH3 = mat('feather3', (0.15,0.13,0.19), noise=7)
SKIN   = mat('vulture_skin', (0.88,0.62,0.52), rough=0.6, noise=9)
SKIND  = mat('vulture_skin_dark', (0.72,0.45,0.40), rough=0.65)
BEAK   = mat('beak', (0.92,0.76,0.48), rough=0.45)
BEAKT  = mat('beak_tip', (0.45,0.36,0.30), rough=0.5)
RUFFM  = mat('ruff', (0.94,0.90,0.82), rough=0.9, noise=8)
VEST   = mat('vest', (0.16,0.14,0.22), rough=0.8)
BOW    = mat('bowtie', (0.72,0.08,0.16), rough=0.55)
wa_root = empty('waiter_root')
# legs + scaly rings + feet/claws
for lx in (-0.34, 0.34):
    between('leg', (lx,0.05,1.05), (lx,-0.02,0.22), 0.085, SKIND, parent=wa_root)
    for i in range(4):
        torus('leg_ring', (lx, 0.03-i*0.015, 0.85-i*0.19), 0.095, 0.028, SKIN,
              rot=(0,0,0), parent=wa_root)
    for t, ang in enumerate((-38,-13,13,38)):
        a = math.radians(ang)
        tip = (lx+math.sin(a)*0.42, -0.02-math.cos(a)*0.46, 0.05)
        between('toe', (lx,-0.02,0.14), tip, 0.055, SKIND, parent=wa_root)
        between('claw', tip, (tip[0]+math.sin(a)*0.16, tip[1]-math.cos(a)*0.16, 0.015),
                0.045, BEAKT, parent=wa_root, cone=True)
    between('back_toe', (lx,-0.02,0.14), (lx,0.34,0.05), 0.05, SKIND, parent=wa_root)
# body: hunched ellipsoid + belly shirt + vest + feather rows
body = ellip('body', (0,0.12,1.78), (0.78,0.66,0.98), FEATH,
             rot=(math.radians(14),0,0), parent=wa_root)
ellip('shirt_front', (0,-0.48,1.72), (0.52,0.34,0.82), CREAM,
      rot=(math.radians(12),0,0), parent=wa_root)
for sx in (-1,1):
    ellip('vest_side', (sx*0.52,-0.34,1.80), (0.34,0.36,0.85), VEST,
          rot=(math.radians(12),0,sx*math.radians(10)), parent=wa_root)
    box('lapel', (sx*0.30,-0.72,2.28), (0.30,0.08,0.72), VEST,
        rot=(math.radians(16),0,sx*math.radians(24)), bevel=0.03, parent=wa_root)
for i in range(4):
    ellip('shirt_button', (0,-0.80+0.035*i,2.30-i*0.34), (0.055,)*3, DARK, parent=wa_root, seg=10)
# layered body feathers (back + sides, pointing down-back)
for row in range(5):
    z = 2.45-row*0.34; n = 9
    for i in range(n):
        a = math.radians(-125+i*(250/(n-1)))   # around back/sides, skip front
        x = math.sin(a)*0.74; y = 0.12+math.cos(a)*0.60
        if y < -0.42: continue
        feather('body_feather', (x,y,z), (math.sin(a)*0.55, math.cos(a)*0.55+0.25, -1),
                0.52, 0.17, [FEATH,FEATH2,FEATH3][(row+i)%3], parent=wa_root)
# tail fan
for i in range(7):
    a = math.radians(-42+i*14)
    feather('tail_feather', (math.sin(a)*0.25, 0.62, 1.18),
            (math.sin(a)*0.8, 0.95, -0.55), 1.05, 0.20,
            FEATH3 if i%2 else FEATH, parent=wa_root)
# duty plaque + extruded text on belly
box('duty_plaque', (0,-0.88,1.42), (1.94,0.10,0.46), CREAM,
    rot=(math.radians(10),0,0), bevel=0.06, parent=wa_root)
text3d('duty_text', 'I SERVE WHO WAITS', (0,-0.97,1.42), 0.163,
       mat('duty_ink',(0.16,0.12,0.20)), rot=(math.radians(100),0,0),
       parent=wa_root, extrude=0.02)
# wings: shoulder group, coverts + primaries. Left hangs, right raised to tray.
def wing(side, raised):
    sx = 1 if side=='r' else -1
    g = empty(f'wing_{side}', (sx*0.66,-0.05,2.42), parent=wa_root)
    ellip('wing_shoulder', (sx*0.74,-0.02,2.40), (0.34,0.42,0.52), FEATH2, parent=g)
    for row in range(3):
        for i in range(5):
            t = i/4
            base = (sx*(0.82+0.30*t), 0.10+0.22*t, 2.42-row*0.30-0.18*t)
            if raised:
                direction = (sx*(0.75+0.4*t), 0.35, 0.28-0.75*t-row*0.12)
            else:
                direction = (sx*(0.45+0.35*t), 0.42, -1.0+0.25*t)
            feather('wing_covert', base, direction, 0.72-row*0.08, 0.27,
                    [FEATH2,FEATH,FEATH3][(row+i)%3], parent=g)
    for i in range(6):
        t = i/5
        base = (sx*(0.88+0.42*t), 0.30+0.18*t, 2.05-0.55*t)
        if raised:
            direction = (sx*(0.95), 0.30, 0.05-0.85*t)
        else:
            direction = (sx*(0.30+0.30*t), 0.55, -1.15+0.35*t)
        feather('wing_primary', base, direction, 1.02, 0.25,
                FEATH3 if i%2 else FEATH, parent=g)
    return g
wing_l = wing('l', raised=False)
wing_r = wing('r', raised=True)
# tray + cloche + steam, held at right wingtip
tray = empty('tray', (1.78,-0.55,2.52), parent=wa_root)
cyl('tray_disc', (1.78,-0.55,2.52), 0.58, 0.06, mat('tray_metal',(0.72,0.74,0.78),rough=0.38,metal=0.85), parent=tray)
torus('tray_rim', (1.78,-0.55,2.56), 0.58, 0.035, GOLD, rot=(0,0,0), parent=tray)
ellip('cloche', (1.78,-0.55,2.56), (0.44,0.44,0.34), mat('cloche_metal',(0.80,0.82,0.86),rough=0.32,metal=0.85), parent=tray)
ellip('cloche_knob', (1.78,-0.55,2.96), (0.09,)*3, GOLD, parent=tray, seg=14)
steam_m = ghost('steam', (0.95,0.97,1.0), 0.28)
for i, sx in enumerate((-0.2,0.05,0.28)):
    pts = [(1.78+sx+0.09*math.sin(t*6+i*2), -0.55, 3.0+t*0.75) for t in (0,0.33,0.66,1.0)]
    tube('tray_steam', pts, 0.028, steam_m, parent=tray)
# neck (segmented curve) + ruff ring of fluffy spheres/cones
neck_pts = [(0,-0.28,2.55),(0,-0.52,2.85),(0,-0.62,3.12),(0,-0.60,3.38)]
for a, b in zip(neck_pts, neck_pts[1:]):
    between('neck', a, b, 0.21, SKIN, parent=wa_root)
for i in range(16):
    a = i/16*2*math.pi
    x, y = math.cos(a)*0.44, -0.34+math.sin(a)*0.40
    ellip('ruff_fluff', (x,y,2.62+0.07*math.sin(a*3)), (0.20,0.18,0.24), RUFFM,
          parent=wa_root, seg=14)
    feather('ruff_point', (x*0.9,y,2.72), (math.cos(a)*0.8, math.sin(a)*0.8, -0.75),
            0.42, 0.13, RUFFM, parent=wa_root, thick=0.06)
torus('ruff_base', (0,-0.34,2.58), 0.42, 0.17, RUFFM, rot=(math.radians(78),0,0),
      scale=(1,0.9,1), parent=wa_root)
# bowtie at throat
bow = empty('bowtie', (0,-0.80,2.72), parent=wa_root)
for sx in (-1,1):
    between('bow_wing', (0,-0.80,2.72), (sx*0.35,-0.84,2.72), 0.155, BOW,
            parent=bow, cone=True, r2=0.05)
    # flatten bow wings
    bpy.context.view_layer.objects.active = None
ellip('bow_knot', (0,-0.86,2.72), (0.13,0.10,0.15), mat('bow_dark',(0.5,0.05,0.11)), parent=bow, seg=14)
# head group: bald skull, brow, eyes, hooked beak, jaw
head = empty('head', (0,-0.60,3.42), parent=wa_root)
ellip('skull', (0,-0.62,3.68), (0.40,0.46,0.50), SKIN, parent=head)
ellip('crown', (0,-0.52,4.05), (0.34,0.38,0.28), SKIN, parent=head)
ellip('cheek_l', (-0.30,-0.88,3.52), (0.18,0.22,0.26), SKIND, parent=head, seg=16)
ellip('cheek_r', (0.30,-0.88,3.52), (0.18,0.22,0.26), SKIND, parent=head, seg=16)
for i in range(5):  # bald head wrinkles
    torus('head_wrinkle', (0,-0.66,3.92-i*0.11), 0.36-0.015*i, 0.022, SKIND,
          rot=(math.radians(82),0,0), scale=(1,1.08,1), parent=head)
wa_lids = []
for sx in (-1,1):
    ellip('brow_ridge', (sx*0.22,-1.00,3.90), (0.20,0.12,0.10), SKIND,
          rot=(0,0,sx*math.radians(-18)), parent=head, seg=16)
    ellip('eye_white', (sx*0.22,-1.02,3.74), (0.13,0.09,0.13), WHITE, parent=head, seg=18)
    ellip('eye_iris', (sx*0.22,-1.10,3.74), (0.075,0.05,0.075),
          mat('vulture_iris',(0.85,0.55,0.10),rough=0.3), parent=head, seg=14)
    ellip('eye_pupil', (sx*0.22,-1.145,3.74), (0.04,0.03,0.04), DARK, parent=head, seg=10)
    ellip('eye_glint', (sx*0.22+0.035,-1.16,3.80), (0.02,)*3,
          mat('glint2',(1,1,1),emit=(1,1,1),emit_s=2), parent=head, seg=8)
    lid = ellip('vulture_eyelid', (sx*0.22,-1.03,3.86), (0.145,0.10,0.07), SKIND, parent=head, seg=14)
    wa_lids.append(lid)
# hooked upper beak: base cone forward-down, hook tip cone down-back
between('beak_base', (0,-0.92,3.66), (0,-1.42,3.48), 0.24, BEAK, parent=head, cone=True, r2=0.13)
between('beak_hook', (0,-1.40,3.50), (0,-1.52,3.12), 0.13, BEAKT, parent=head, cone=True, r2=0.015)
ellip('cere', (0,-1.02,3.78), (0.20,0.18,0.14), mat('cere',(0.95,0.72,0.30),rough=0.5), parent=head, seg=16)
for sx in (-1,1):
    ellip('nostril', (sx*0.10,-1.12,3.72), (0.045,0.06,0.045), DARK, parent=head, seg=10)
wjaw = empty('waiter_jaw', (0,-0.88,3.34), parent=head)
between('lower_beak', (0,-0.90,3.32), (0,-1.36,3.24), 0.15, BEAK, parent=wjaw, cone=True, r2=0.04)
ellip('waiter_tongue', (0,-1.08,3.30), (0.11,0.22,0.05), TONGUE, parent=wjaw, seg=14)
ellip('wattle', (0,-0.82,3.18), (0.16,0.14,0.22), SKIND, parent=head, seg=14)
# animation: bob, head tilt/nod, jaw talk, blink, wing sway, tray bob
loop_keys(wa_root, [(1,(0,0,0)),(12,(0,0,0.07)),(24,(0,0,0)),(36,(0,0,0.07)),(49,(0,0,0))], 'loc')
loop_keys(head, [(1,(0,0,0)),(12,(math.radians(5),0,math.radians(-6))),
                 (24,(math.radians(-3),0,math.radians(5))),
                 (36,(math.radians(5),0,math.radians(6))),(49,(0,0,0))], 'rot')
loop_keys(wjaw, [(1,(0,0,0)),(8,(math.radians(16),0,0)),(16,(0,0,0)),
                 (24,(math.radians(14),0,0)),(32,(0,0,0)),
                 (40,(math.radians(16),0,0)),(49,(0,0,0))], 'rot')
for lid in wa_lids:
    bl, bs = tuple(lid.location), tuple(lid.scale)
    cl = (bl[0], bl[1]-0.02, 3.75); cs = (0.15,0.105,0.14)
    for fr, l, s in [(1,bl,bs),(27,bl,bs),(31,cl,cs),(35,bl,bs),(49,bl,bs)]:
        key(lid, fr, loc=l, scale=s)
loop_keys(wing_l, [(1,(0,0,0)),(24,(0,0,math.radians(6))),(49,(0,0,0))], 'rot')
loop_keys(wing_r, [(1,(0,0,0)),(24,(0,0,math.radians(-5))),(49,(0,0,0))], 'rot')
loop_keys(tray, [(1,(1.78,-0.55,2.52)),(12,(1.78,-0.55,2.60)),
                 (24,(1.78,-0.55,2.52)),(36,(1.78,-0.55,2.60)),
                 (49,(1.78,-0.55,2.52))], 'loc')
loop_keys(bow, [(1,(1,1,1)),(12,(1.12,1.12,1.12)),(24,(1,1,1)),
                (36,(1.12,1.12,1.12)),(49,(1,1,1))], 'scale')
log('waiter done')

# ================= KEVIN FARM (held model instanced) =================
coll('kevin_farm')
SOIL  = mat('soil', (0.42,0.28,0.16), noise=6)
SOILD = mat('soil_dark', (0.32,0.20,0.12), noise=6)
GRASS = mat('grass', (0.32,0.62,0.24), noise=6)
BARNM = mat('barn_red', (0.66,0.20,0.16), noise=4)
BARNW = mat('barn_white', (0.95,0.93,0.88))
fa_root = empty('farm_root')
box('farm_base', (0,0,-0.16), (11.5,7.6,0.34), GRASS, bevel=0.14, parent=fa_root)
box('field_soil', (0,0.15,0.03), (10.6,5.6,0.14), SOIL, bevel=0.08, parent=fa_root)
# furrow ridges along X, crop plants between Kevin rows
for r, fy in enumerate((-2.05,-0.7,0.65,2.0)):
    cyl('furrow', (0,fy,0.10), 0.30, 10.4, SOILD, rot=(0,math.radians(90),0), parent=fa_root)
    for i in range(13):
        x = -4.9+i*0.82+random.uniform(-0.08,0.08)
        h = random.uniform(0.55,0.95)
        between('crop_stem', (x,fy,0.25), (x+random.uniform(-0.06,0.06),fy,0.25+h),
                0.035, mat('stem',(0.25,0.55,0.20)), parent=fa_root)
        for lf in range(2):
            a = random.uniform(0,2*math.pi)
            feather('crop_leaf', (x,fy,0.45+h*0.45),
                    (math.cos(a)*0.8, math.sin(a)*0.8, 0.45), 0.42, 0.13,
                    LETT if lf%2 else LETT2, parent=fa_root, thick=0.03)
        if (i+r) % 3 == 0:
            ellip('corn_cob', (x+0.14,fy-0.08,0.55+h*0.5), (0.09,0.09,0.24),
                  mat('corn',(0.98,0.80,0.25),rough=0.5), rot=(math.radians(24),0,0),
                  parent=fa_root, seg=12)
        if (i+r) % 4 == 1:
            between('wheat_head', (x,fy,0.25+h), (x,fy,0.55+h), 0.07,
                    mat('wheat',(0.90,0.72,0.35)), parent=fa_root, cone=True)
# barn (back right) with gambrel-ish roof, X doors, loft, forehead symbol
barn = empty('barn', (3.9,2.55,0), parent=fa_root)
box('barn_walls', (3.9,2.55,1.15), (2.7,2.0,2.3), BARNM, bevel=0.05, parent=barn)
for i in range(6):
    box('barn_plank', (2.78+i*0.45,1.53,1.15), (0.09,0.06,2.28), mat('barn_dark',(0.52,0.15,0.12)), parent=barn)
prism_roof('barn_roof', (3.9,2.55,2.30), 3.3, 2.5, 1.25, mat('barn_roof_m',(0.40,0.26,0.20),noise=5), parent=barn)
cyl('barn_ridge', (3.9,2.55,3.58), 0.11, 2.6, WOODD, rot=(math.radians(90),0,0), parent=barn)
box('barn_door_l', (3.45,1.50,0.95), (0.82,0.10,1.75), mat('barn_door',(0.55,0.16,0.13)), bevel=0.03, parent=barn)
box('barn_door_r', (4.35,1.50,0.95), (0.82,0.10,1.75), mat('barn_door2',(0.55,0.16,0.13)), bevel=0.03, parent=barn)
for dx in (3.45,4.35):
    for sgn in (-1,1):
        box('barn_x', (dx,1.43,0.95), (0.13,0.06,2.05), BARNW,
            rot=(0,sgn*math.radians(24),0), parent=barn)
    box('barn_door_frame', (dx,1.44,1.80), (0.88,0.06,0.13), BARNW, parent=barn)
box('loft_window', (3.9,1.50,2.62), (0.62,0.10,0.62), GLOWW, bevel=0.03, parent=barn)
box('loft_frame_v', (3.9,1.43,2.62), (0.08,0.06,0.62), BARNW, parent=barn)
box('loft_frame_h', (3.9,1.43,2.62), (0.62,0.06,0.08), BARNW, parent=barn)
# forehead-symbol brand: glowing ring + bar above loft
torus('barn_symbol', (3.9,1.38,3.22), 0.30, 0.05,
      mat('symbol_glow',(1,0.85,0.45),emit=(1,0.8,0.4),emit_s=1.8), parent=barn)
box('barn_symbol_bar', (3.9,1.38,3.22), (0.08,0.06,0.56),
    mat('symbol_glow2',(1,0.85,0.45),emit=(1,0.8,0.4),emit_s=1.8), parent=barn)
# silo back left
cyl('silo', (-4.55,2.7,1.65), 0.78, 3.3, mat('silo_m',(0.78,0.80,0.82),rough=0.45,metal=0.55), parent=fa_root)
ellip('silo_dome', (-4.55,2.7,3.30), (0.80,0.80,0.55), mat('silo_top',(0.62,0.30,0.22),rough=0.6), parent=fa_root)
for i in range(4):
    torus('silo_band', (-4.55,2.7,0.7+i*0.8), 0.80, 0.035, STONE, rot=(0,0,0), parent=fa_root)
# fences: front with gate gap, sides receding
def fence_run(a, b):
    a, b = Vector(a), Vector(b); n = max(2, int((b-a).length/1.15))
    for i in range(n+1):
        p = a.lerp(b, i/n)
        box('fence_post', (p.x,p.y,0.52), (0.14,0.14,1.05), WOOD, bevel=0.03, parent=fa_root)
        ellip('fence_cap', (p.x,p.y,1.08), (0.11,0.11,0.08), WOODD, parent=fa_root, seg=10)
    for z in (0.38, 0.78):
        between('fence_rail', (a.x,a.y,z), (b.x,b.y,z), 0.055, WOOD, parent=fa_root)
fence_run((-5.5,-3.15,0), (-1.1,-3.15,0)); fence_run((1.1,-3.15,0), (5.5,-3.15,0))
fence_run((-5.5,-3.15,0), (-5.5,3.3,0));  fence_run((5.5,-3.15,0), (5.5,3.3,0))
fence_run((-5.5,3.3,0), (5.5,3.3,0))
# gate ajar
gate = empty('gate', (-1.1,-3.15,0), parent=fa_root)
for z in (0.38,0.78):
    between('gate_rail', (-1.1,-3.15,z), (0.95,-2.72,z), 0.055, WOODD, parent=gate)
for gx in (-0.55, 0.15, 0.85):
    box('gate_slat', (gx,-3.15+(gx+1.1)*0.21,0.55), (0.13,0.10,0.95), WOOD, bevel=0.03, parent=gate)
# hay bales + crates + scarecrow
for hx, hy, rz in [(-3.4,-2.55,20),(2.6,-2.6,70),(-4.7,0.9,40)]:
    cyl('hay_bale', (hx,hy,0.48), 0.48, 0.85, mat('hay',(0.88,0.70,0.32),noise=8),
        rot=(math.radians(90),0,math.radians(rz)), parent=fa_root)
    torus('hay_band', (hx,hy,0.48), 0.49, 0.03, WOODD,
          rot=(0,math.radians(rz),0), parent=fa_root)
for cx, cy, cz in [(5.0,-2.2,0.3),(5.0,-2.2,0.92),(4.35,-2.35,0.3)]:
    box('crate', (cx,cy,cz), (0.62,0.62,0.62), WOOD, bevel=0.04, parent=fa_root)
between('scarecrow_pole', (-2.9,2.35,0), (-2.9,2.35,2.5), 0.06, WOODD, parent=fa_root)
between('scarecrow_arms', (-3.65,2.35,2.05), (-2.15,2.35,2.05), 0.05, WOODD, parent=fa_root)
box('scarecrow_shirt', (-2.9,2.35,1.85), (0.85,0.34,0.95), mat('plaid',(0.70,0.30,0.25),noise=6),
    bevel=0.08, parent=fa_root)
ellip('scarecrow_head', (-2.9,2.35,2.62), (0.27,0.27,0.30), mat('burlap',(0.78,0.66,0.45),noise=7), parent=fa_root)
cyl('scarecrow_hat_brim', (-2.9,2.35,2.88), 0.46, 0.05, mat('straw',(0.88,0.72,0.35)), parent=fa_root)
cyl('scarecrow_hat_top', (-2.9,2.35,3.05), 0.27, 0.32, mat('straw2',(0.88,0.72,0.35)), parent=fa_root)
# --- held Kevin instanced rows (linked mesh data, varied bob/chant)
before = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=KEVIN)
imported = [o for o in bpy.context.scene.objects if o not in before]
kev_src = None
for o in imported:
    if o.name.startswith('kevin_mesh'): kev_src = o
    else: bpy.data.objects.remove(o, do_unlink=True)
assert kev_src, 'kevin_mesh not found in held GLB'
kev_src.modifiers.clear()
kev_src.rotation_mode='XYZ'  # glTF imports QUATERNION; euler writes silently no-op
log('kevin verts', len(kev_src.data.vertices), 'dims', tuple(round(v,2) for v in kev_src.dimensions))
rows = [(1.35, 5, 2.05), (0.0, 7, 1.55), (-1.35, 9, 1.22)]  # y, count, spacing
kevins = []
first = True
for ri, (ry, count, spacing) in enumerate(rows):
    for i in range(count):
        x = (i-(count-1)/2)*spacing + (0.18 if ri == 1 else 0)
        if first:
            k = kev_src; first = False
            for c in list(k.users_collection): c.objects.unlink(k)
            CUR[0].objects.link(k)
        else:
            k = kev_src.copy()          # linked duplicate: shares mesh data
            CUR[0].objects.link(k)
        k.name = f'kevin_farm_r{ri}_{i}'
        k.animation_data_clear()
        k.parent = fa_root
        k.matrix_parent_inverse.identity()
        base_z = 1.00  # held mesh origin at body center, feet at -0.90
        k.location = (x, ry, base_z)
        k.rotation_euler = (0, 0, math.pi + random.uniform(-0.07, 0.07))  # held Kevin faces +Y; turn to -Y camera
        s = random.uniform(0.96, 1.04); k.scale = (s, s, s)
        kevins.append(k)
        # chant bob: phase-varied, sampled loop keys
        phase = random.uniform(0, 2*math.pi); amp = random.uniform(0.05, 0.11)
        for fr in range(1, 50, 4):
            t = (fr-1)/48*2*math.pi*2 + phase
            z = base_z + amp*(0.5-0.5*math.cos(t))
            rock = 0.045*math.sin(t)
            key(k, fr, loc=(x, ry, z),
                rot=(rock, 0, math.pi + 0.05*math.sin(t*0.5)))
log('farm kevins', len(kevins))

# ================= CONCEPT OF FOOD =================
coll('concept_of_food')
co_root = empty('concept_root')
GLOWLIP = mat('concept_lips', (1.0,0.62,0.35), rough=0.35, emit=(1.0,0.5,0.22), emit_s=1.5)
ellip('concept_halo', (0,0.35,1.55), (2.15,0.55,1.25), ghost('halo',(1,0.8,0.45),0.20), parent=co_root)
ellip('concept_cavity', (0,0.12,1.55), (1.45,0.55,0.78),
      mat('concept_cavity_m',(0.30,0.08,0.42),emit=(0.35,0.1,0.5),emit_s=0.7), parent=co_root)
torus('concept_lips_outer', (0,-0.28,1.55), 1.18, 0.30, GLOWLIP, scale=(1.38,0.72,1), parent=co_root)
torus('concept_lips_inner', (0,-0.42,1.55), 1.02, 0.17,
      mat('concept_lips2',(1,0.45,0.55),emit=(1,0.35,0.45),emit_s=1.8),
      scale=(1.38,0.72,1), parent=co_root)
for i in range(8):
    x = -1.12+i*0.32
    box('concept_tooth_u', (x,-0.52,1.98-0.14*abs(i-3.5)/3.5), (0.26,0.16,0.40),
        mat('concept_teeth',(1,0.97,0.9),emit=(1,0.95,0.85),emit_s=0.55), bevel=0.06, parent=co_root)
    if i < 7:
        box('concept_tooth_l', (x+0.16,-0.52,1.14+0.10*abs(i-3)/3), (0.24,0.15,0.32),
            mat('concept_teeth2',(1,0.97,0.9),emit=(1,0.95,0.85),emit_s=0.55), bevel=0.06, parent=co_root)
ellip('concept_tongue', (0,-0.40,1.18), (0.78,0.30,0.24),
      mat('concept_tongue_m',(0.95,0.42,0.62),emit=(0.9,0.3,0.5),emit_s=0.8), parent=co_root)
# steam spirals from nothing
for i, sx in enumerate((-1.15,-0.55,0.05,0.65,1.2)):
    pts = [(sx+0.14*math.sin(t*7+i*1.7), -0.25, 2.45+t*1.05) for t in (0,0.33,0.66,1.0)]
    tube('concept_steam', pts, 0.05, ghost('concept_steam_m',(0.95,0.97,1),0.4), parent=co_root)
# atoms -> molecule (atoms first, bonds, orbit rings)
atoms = empty('atoms', (0,0,3.95), parent=co_root)
atom_cols = [(0.35,0.65,1.0),(1.0,0.55,0.30),(0.45,0.95,0.55),(1.0,0.80,0.30),
             (0.85,0.45,1.0),(1.0,0.45,0.60)]
ellip('atom_center', (0,0,3.95), (0.34,)*3,
      mat('atom_c', atom_cols[0], rough=0.3, emit=atom_cols[0], emit_s=1.2), parent=atoms, seg=24)
sat_pos = []
for i in range(5):
    a = i/5*2*math.pi + 0.4
    p = (math.cos(a)*1.05, math.sin(a)*0.42, 3.95+math.sin(a*1.0)*0.55)
    sat_pos.append(p)
    between('atom_bond', (0,0,3.95), p, 0.055,
            mat('bond',(0.80,0.90,1.0),emit=(0.6,0.8,1),emit_s=0.9), parent=atoms)
    ellip('atom_sat', p, (0.23,)*3,
          mat(f'atom_{i}', atom_cols[i+1], rough=0.3, emit=atom_cols[i+1], emit_s=1.2),
          parent=atoms, seg=20)
    ellip('atom_sat_core', (p[0],p[1]-0.16,p[2]+0.08), (0.09,)*3,
          mat('atom_core',(1,1,1),emit=(1,1,1),emit_s=1.6), parent=atoms, seg=12)
for i, p in enumerate(sat_pos):
    q = sat_pos[(i+1) % len(sat_pos)]
    between('atom_bond_ring', p, q, 0.032,
            mat('bond2',(0.70,0.85,1.0),emit=(0.5,0.7,1),emit_s=0.7), parent=atoms)
for i, rot in enumerate([(math.radians(72),0,0),(math.radians(20),math.radians(55),0),
                         (math.radians(105),math.radians(-40),0)]):
    torus('electron_orbit', (0,0,3.95), 1.32, 0.028,
          mat(f'orbit{i}',(0.65,0.85,1.0),emit=(0.5,0.75,1),emit_s=1.4),
          rot=rot, parent=atoms)
# molecule umbrella canopy above atoms
umb = empty('molecule_umbrella', (0,0,5.15), parent=co_root)
bpy.ops.mesh.primitive_cone_add(vertices=36, radius1=1.85, radius2=0.12, depth=0.72,
                                location=(0,0,5.15))
canopy = bpy.context.object; canopy.name = 'umbrella_canopy'
finish(canopy, ghost('canopy',(0.55,0.85,1.0),0.42), umb)
for i in range(8):
    a = i/8*2*math.pi
    rim = (math.cos(a)*1.85, math.sin(a)*1.85, 4.82)
    between('umbrella_rib', (0,0,5.48), rim, 0.035,
            mat('rib',(0.75,0.92,1.0),emit=(0.6,0.85,1),emit_s=1.0), parent=umb)
    ellip('umbrella_tip', rim, (0.07,)*3,
          mat('umb_tip',(1,0.85,0.5),emit=(1,0.8,0.4),emit_s=1.6), parent=umb, seg=10)
between('umbrella_shaft', (0,0,5.55), (0,0,4.35), 0.045, CHROME, parent=umb)
ellip('umbrella_top_atom', (0,0,5.62), (0.16,)*3,
      mat('umb_atom',(1,0.6,0.35),emit=(1,0.55,0.3),emit_s=1.5), parent=umb, seg=16)
# sparkles
for i in range(22):
    a = random.uniform(0,2*math.pi); r = random.uniform(1.7,2.6); z = random.uniform(0.5,4.6)
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=random.uniform(0.05,0.11),
        location=(math.cos(a)*r, math.sin(a)*r*0.5-0.3, z))
    sp = bpy.context.object; sp.name = 'sparkle'
    finish(sp, mat('sparkle_m',(1,0.9,0.6),emit=(1,0.85,0.5),emit_s=2.0), co_root)
loop_keys(co_root, [(1,(1,1,1)),(24,(1.045,1.045,1.045)),(49,(1,1,1))], 'scale')
loop_keys(atoms, [(1,(0,0,0)),(24,(0,0,math.radians(28))),(49,(0,0,0))], 'rot')
loop_keys(umb, [(1,(0,0,5.15)),(24,(0,0,5.32)),(49,(0,0,5.15))], 'loc')
log('concept done')

# ================= SERVICE BELL =================
coll('service_bell')
be_root = empty('bell_root')
cyl('bell_base', (0,0,0.10), 0.95, 0.20, mat('bell_base_m',(0.16,0.14,0.18),rough=0.4,metal=0.4), parent=be_root)
torus('bell_base_rim', (0,0,0.20), 0.92, 0.07, GOLD, rot=(0,0,0), parent=be_root)
cyl('bell_plate', (0,0,0.24), 0.80, 0.08, CHROME, parent=be_root)
bell_dome_g = empty('bell_dome_group', (0,0,0.28), parent=be_root)
ellip('bell_dome', (0,0,0.30), (0.78,0.78,0.62),
      mat('bell_metal',(0.98,0.78,0.32),rough=0.18,metal=1.0), parent=bell_dome_g, seg=36)
torus('bell_dome_rim', (0,0,0.30), 0.78, 0.06, GOLD, rot=(0,0,0), parent=bell_dome_g)
torus('bell_dome_groove', (0,0,0.52), 0.70, 0.028,
      mat('bell_groove',(0.72,0.52,0.18),rough=0.3,metal=1.0), rot=(0,0,0), parent=bell_dome_g)
bell_btn = empty('bell_button', (0,0,0.92), parent=be_root)
cyl('bell_stem', (0,0,0.92), 0.09, 0.30, CHROME, parent=bell_btn)
cyl('bell_button_top', (0,0,1.10), 0.24, 0.12,
    mat('bell_button_m',(0.80,0.12,0.16),rough=0.35), parent=bell_btn)
ellip('bell_button_cap', (0,0,1.16), (0.24,0.24,0.09),
      mat('bell_button_cap_m',(0.88,0.18,0.20),rough=0.3), parent=bell_btn, seg=24)
# ring waves: 3 expanding fading torus rings, phase offset
ring_mats = []
for i in range(3):
    rm = ghost(f'ring_wave_{i}', (1.0,0.88,0.55), 0.8)
    ring_mats.append(rm)
    ring = torus(f'ring_wave_{i}', (0,0,0.85), 0.85, 0.035, rm, rot=(0,0,0), parent=be_root)
    for fr in range(1, 50, 4):
        phase = (((fr-1)/24) + i/3) % 1.0
        s = 0.55 + phase*2.1
        key(ring, fr, scale=(s,s,1), loc=(0,0,0.85+phase*0.55))
        bsdf = rm.node_tree.nodes['Principled BSDF']
        bsdf.inputs['Alpha'].default_value = 0.85*(1-phase)**1.5
        bsdf.inputs['Alpha'].keyframe_insert('default_value', frame=fr)
# button press + dome squash, twice per loop
for fr, bz, ds in [(1,0.92,1),(6,0.80,0.94),(12,0.92,1),(25,0.92,1),
                   (30,0.80,0.94),(36,0.92,1),(49,0.92,1)]:
    key(bell_btn, fr, loc=(0,0,bz))
    key(bell_dome_g, fr, scale=(2-ds,2-ds,ds) if ds < 1 else (1,1,1))
log('bell done')

# ================= MARS HEAD (held, clean alpha) =================
coll('mars_head')
ma_root = empty('mars_root', (0,0,0.55))
before = set(bpy.context.scene.objects)
bpy.ops.import_scene.gltf(filepath=MARS)
imported = [o for o in bpy.context.scene.objects if o not in before]
mars_src = None
for o in imported:
    if o.name.startswith('mars_mesh'): mars_src = o
    else: bpy.data.objects.remove(o, do_unlink=True)
assert mars_src, 'mars_mesh not found in held GLB'
mars_src.modifiers.clear()
mars_src.rotation_mode='XYZ'  # glTF QUATERNION trap
for c in list(mars_src.users_collection): c.objects.unlink(mars_src)
CUR[0].objects.link(mars_src)
mars_src.name = 'mars_head_held'
mars_src.parent = ma_root; mars_src.matrix_parent_inverse.identity()
mars_src.location = (0,0,0); mars_src.rotation_euler = (0,0,-math.pi/2)  # held Mars faces +X; turn to -Y
mars_src.scale = (1.6,1.6,1.6)
log('mars verts', len(mars_src.data.vertices))
loop_keys(ma_root, [(1,(0,0,0.55)),(24,(0,0,0.72)),(49,(0,0,0.55))], 'loc')
loop_keys(ma_root, [(1,(0,0,0)),(12,(math.radians(3),0,math.radians(-4))),
                    (24,(0,0,0)),(36,(math.radians(-3),0,math.radians(4))),
                    (49,(0,0,0))], 'rot')

# ================= STAGE / RENDER / EXPORT =================
stage = coll('_stage')
bpy.ops.object.light_add(type='SUN', location=(6,-7,10))
sun = bpy.context.object; sun.name = 'sun'; sun.data.energy = 3.0
sun.rotation_euler = (math.radians(52), math.radians(18), math.radians(-32))
reg(sun)
bpy.ops.object.light_add(type='AREA', location=(-6,-8,6))
fill = bpy.context.object; fill.name = 'fill'; fill.data.energy = 380; fill.data.size = 7
fill.rotation_euler = (math.radians(65), 0, math.radians(-28)); reg(fill)
bpy.ops.object.light_add(type='POINT', location=(0,-3.5,3.2))
glow_pt = bpy.context.object; glow_pt.name = 'warm_point'; glow_pt.data.energy = 60
glow_pt.data.color = (1,0.8,0.55); reg(glow_pt)
bpy.ops.mesh.primitive_cylinder_add(vertices=48, radius=1, depth=0.12, location=(0,0,-0.06))
ground = bpy.context.object; ground.name = 'preview_ground'
ground.data.materials.append(mat('ground_m',(0.80,0.72,0.60),noise=5)); reg(ground)
bpy.ops.object.camera_add(); cam = bpy.context.object; cam.name = 'camera'
cam.data.lens = 42; reg(cam); sc.camera = cam

PROPS = {
 'sandwich-mirage':   dict(coll='sandwich_mirage', cam=(4.6,-8.6,3.4), tgt=(0,0.9,1.35),
                           bg=(0.98,0.80,0.55), ground=(4.6,3.6), gcol=(0.88,0.72,0.45)),
 'living-restaurant': dict(coll='living_restaurant', cam=(5.2,-11.5,4.2), tgt=(0,0,2.55),
                           bg=(0.62,0.78,0.94), ground=(5.2,4.2), gcol=(0.55,0.68,0.45)),
 'vulture-waiter':    dict(coll='vulture_waiter', cam=(3.1,-8.2,2.6), tgt=(0.25,-0.2,2.05),
                           bg=(0.55,0.62,0.80), ground=(3.2,2.8), gcol=(0.62,0.58,0.55)),
 'kevin-farm':        dict(coll='kevin_farm', cam=(5.6,-13.5,5.6), tgt=(0,0.2,1.15),
                           bg=(0.60,0.80,0.95), ground=(7.5,5.5), gcol=(0.45,0.66,0.36)),
 'concept-of-food':   dict(coll='concept_of_food', cam=(3.4,-9.5,3.6), tgt=(0,0,2.9),
                           bg=(0.13,0.10,0.30), ground=(3.6,3.0), gcol=(0.24,0.20,0.42)),
 'service-bell':      dict(coll='service_bell', cam=(2.3,-5.2,2.0), tgt=(0,0,0.72),
                           bg=(0.92,0.86,0.78), ground=(2.6,2.6), gcol=(0.72,0.62,0.50)),
 'mars-head':         dict(coll='mars_head', cam=(1.0,-5.4,1.45), tgt=(0,0,1.15),
                           bg=(0.16,0.14,0.34), ground=(2.2,2.2), gcol=(0.30,0.26,0.48)),
}
def show_only(coll_name):
    def walk(lc):
        lc.exclude = lc.name not in (coll_name, '_stage', 'Scene Collection')
        for ch in lc.children: walk(ch)
    walk(bpy.context.view_layer.layer_collection)
def look(pos, tgt):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()
def set_bg(rgb):
    sc.world.node_tree.nodes['Background'].inputs[0].default_value = (*rgb, 1)
    sc.world.node_tree.nodes['Background'].inputs[1].default_value = 0.85

os.makedirs(OUT, exist_ok=True)
sc.frame_set(12)
# previews (opaque, ground) + side depth proof for key props
sc.render.resolution_x, sc.render.resolution_y = 960, 640
sc.render.film_transparent = False
sc.eevee.use_bloom = False
for name, cfg in PROPS.items():
    show_only(cfg['coll']); set_bg(cfg['bg']); look(cfg['cam'], cfg['tgt'])
    ground.scale = (cfg['ground'][0], cfg['ground'][1], 1)
    ground.location = (0, 0.4 if name=='sandwich-mirage' else 0, -0.06)
    gm = ground.data.materials[0]
    gm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (*cfg['gcol'],1)
    sc.render.filepath = os.path.join(OUT, f'{name}-preview.png')
    bpy.ops.render.render(write_still=True)
    log('preview', name)
SIDE = {'sandwich-mirage': ((9.5,-1.5,3.2),(0,0.9,1.3)),
        'living-restaurant': ((12.5,-3.5,4.4),(0,0,2.5)),
        'vulture-waiter': ((8.6,-1.8,2.7),(0.2,0,2.0)),
        'service-bell': ((5.4,-1.2,1.7),(0,0,0.7))}
for name, (pos, tgt) in SIDE.items():
    cfg = PROPS[name]; show_only(cfg['coll']); set_bg(cfg['bg']); look(pos, tgt)
    sc.render.filepath = os.path.join(OUT, f'{name}-preview-side.png')
    bpy.ops.render.render(write_still=True)
    log('preview side', name)
# alpha hero stills (clean cutout, no square crop)
sc.render.film_transparent = True
for name in ('mars-head','vulture-waiter','living-restaurant','service-bell'):
    cfg = PROPS[name]; show_only(cfg['coll']); look(cfg['cam'], cfg['tgt'])
    ground.hide_render = True
    sc.render.filepath = os.path.join(OUT, f'{name}-alpha.png')
    bpy.ops.render.render(write_still=True)
    log('alpha still', name)
ground.hide_render = False

# alpha animation loops (48f; farm 24f step2 chant loop)
LOOPS = {'living-restaurant': 1, 'vulture-waiter': 1, 'service-bell': 1,
         'mars-head': 1, 'kevin-farm': 2, 'concept-of-food': 2, 'sandwich-mirage': 2}
sc.render.resolution_x, sc.render.resolution_y = 854, 480
sc.eevee.taa_render_samples = 4; sc.eevee.use_bloom = False
ground.hide_render = True
for name, step in LOOPS.items():
    cfg = PROPS[name]; show_only(cfg['coll']); look(cfg['cam'], cfg['tgt'])
    d = os.path.join(OUT, 'anim', f'{name}-loop'); os.makedirs(d, exist_ok=True)
    sc.frame_step = step
    sc.render.filepath = os.path.join(d, 'frame_')
    sc.render.image_settings.file_format = 'PNG'
    sc.render.image_settings.color_mode = 'RGBA'
    bpy.ops.render.render(animation=True)
    log('loop', name, 'step', step)
sc.frame_step = 1
ground.hide_render = False
def walk_all(lc):
    lc.exclude = False
    for ch in lc.children: walk_all(ch)
walk_all(bpy.context.view_layer.layer_collection)
bpy.context.view_layer.update()
sc.frame_set(12)

# GLB per prop (meshes + empties, animations)
for name, cfg in PROPS.items():
    bpy.ops.object.select_all(action='DESELECT')
    for o in bpy.data.collections[cfg['coll']].objects:
        o.select_set(True)
    bpy.ops.export_scene.gltf(filepath=os.path.join(OUT, f'{name}.glb'),
        export_format='GLB', use_selection=True, export_apply=True,
        export_animations=True)
    log('glb', name)
# master blend (all props + stage)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(OUT, 'ep02-props-master.blend'))
# inventory
inv = {}
for name, cfg in PROPS.items():
    objs = list(bpy.data.collections[cfg['coll']].objects)
    inv[name] = dict(objects=len(objs),
        meshes=sum(1 for o in objs if o.type=='MESH'),
        verts=sum(len(o.data.vertices) for o in objs if o.type=='MESH'))
import json
json.dump(inv, open(os.path.join(OUT,'inventory.json'),'w'), indent=1)
log('INVENTORY', inv)
log('ALL DONE')
