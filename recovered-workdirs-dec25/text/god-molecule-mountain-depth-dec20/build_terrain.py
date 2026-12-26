import bpy, numpy as np, math, os, random, sys
random.seed(7771); np.random.seed(7771)
D = os.path.expanduser("~/workspace/god-molecule-mountain-depth-dec20")
A = os.path.join(D, "assets")
HELD = os.path.expanduser("~/workspace/god-molecule-pulls/textures")
bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene
sc.render.engine = 'BLENDER_EEVEE'
sc.render.resolution_x, sc.render.resolution_y = 854, 480
sc.render.fps = 12
sc.frame_start, sc.frame_end = 1, 206
sc.render.image_settings.file_format = 'PNG'
sc.view_settings.view_transform = 'Standard'
sc.view_settings.look = 'Medium High Contrast'
if hasattr(sc, 'eevee'):
    sc.eevee.taa_render_samples = 8
    sc.eevee.use_bloom = True
    sc.eevee.bloom_threshold = 0.85
    sc.eevee.bloom_intensity = 0.25
    sc.eevee.use_ssr = False
    sc.eevee.use_soft_shadows = True
    sc.eevee.volumetric_tile_size = '8'
    sc.eevee.volumetric_samples = 32

# ---------- heightfield: ridged fbm + thermal talus erosion ----------
def fbm(x, y, octs=6, lac=2.03, gain=0.5):
    v = np.zeros_like(x); amp = 1.0; f = 1.0; tot = 0.0
    for o in range(octs):
        # value noise via sin hash lattice, smooth interp
        xi = np.floor(x*f); yi = np.floor(y*f)
        xf = x*f-xi; yf = y*f-yi
        u = xf*xf*(3-2*xf); w = yf*yf*(3-2*yf)
        def h(a, b):
            s = np.sin(a*127.1 + b*311.7 + o*74.7)*43758.5453
            return s - np.floor(s)
        v += amp*((h(xi, yi)*(1-u) + h(xi+1, yi)*u)*(1-w) +
                  (h(xi, yi+1)*(1-u) + h(xi+1, yi+1)*u)*w)
        tot += amp; amp *= gain; f *= lac
    return v/tot

N = 240
xs = np.linspace(-340, 340, N); ys = np.linspace(-50, 480, N)
X, Y = np.meshgrid(xs, ys)
ridge = 1-np.abs(2*fbm(X*0.004+9, Y*0.004+3, 6)-1)
ridge = ridge**2.2
mount_mask = np.clip((Y-130)/240, 0, 1)**1.6
valley = np.exp(-(X/95.0)**2)
H = (fbm(X*0.012, Y*0.012, 6)-0.5)*7.0*np.clip((Y+20)/160, 0.15, 1)
H += mount_mask*(14 + ridge*105)*(1-0.45*valley)
H += np.clip((Y-60)/300, 0, 1)*10
H += (fbm(X*0.05+31, Y*0.05, 4)-0.5)*1.6
shore = np.clip((Y+50)/90, 0, 1)
H = H*shore - (1-shore)*2.5
# thermal erosion: talus relaxation
for _ in range(60):
    d = np.zeros_like(H)
    for ax in (0, 1):
        diff = np.diff(H, axis=ax)
        move = np.clip(np.abs(diff)-1.15, 0, None)*0.22*np.sign(diff)
        sl1 = [slice(None)]*2; sl2 = [slice(None)]*2
        sl1[ax] = slice(0, -1); sl2[ax] = slice(1, None)
        d[tuple(sl1)] -= move; d[tuple(sl2)] += move
    H += d
np.save(os.path.join(D, "heightfield.npy"), H)
print("HEIGHTFIELD", H.shape, float(H.min()), float(H.max()))

verts = np.stack([X.ravel(), Y.ravel(), H.ravel()], 1)
faces = []
idx = np.arange(N*N).reshape(N, N)
a = idx[:-1, :-1].ravel(); b = idx[:-1, 1:].ravel()
c = idx[1:, 1:].ravel(); d = idx[1:, :-1].ravel()
faces = np.stack([a, b, c, d], 1)
me = bpy.data.meshes.new("terrain")
me.from_pydata([tuple(v) for v in verts], [], [tuple(f) for f in faces])
me.update()
terrain = bpy.data.objects.new("TerrainMountains", me)
sc.collection.objects.link(terrain)
for p in me.polygons:
    p.use_smooth = True

def height_at(x, y):
    fx = (x+340)/680*(N-1); fy = (y+50)/530*(N-1)
    ix = int(np.clip(fx, 0, N-2)); iy = int(np.clip(fy, 0, N-2))
    tx, ty = fx-ix, fy-iy
    return float(H[iy, ix]*(1-tx)*(1-ty) + H[iy, ix+1]*tx*(1-ty) +
                 H[iy+1, ix]*(1-tx)*ty + H[iy+1, ix+1]*tx*ty)

# ---------- triplanar PBR material (box projection, dual-scale anti-tile) ----------
def img_node(nt, path, loc, srgb=True):
    n = nt.nodes.new('ShaderNodeTexImage'); n.location = loc
    n.image = bpy.data.images.load(path)
    n.projection = 'BOX'; n.projection_blend = 0.4
    if not srgb:
        n.image.colorspace_settings.name = 'Non-Color'
    return n

def triplanar_layer(nt, diff, rough, disp, scale, loc, tint=(1, 1, 1)):
    """Two box-projected scales blended by large noise = no visible tiling/seams."""
    out_mix = None
    tc = nt.nodes.new('ShaderNodeTexCoord'); tc.location = (loc[0]-700, loc[1])
    noise = nt.nodes.new('ShaderNodeTexNoise'); noise.location = (loc[0]-700, loc[1]-260)
    noise.inputs['Scale'].default_value = 0.012
    noise.inputs['Detail'].default_value = 3.0
    nt.links.new(tc.outputs['Object'], noise.inputs['Vector'])
    cols = []
    for i, (s, off) in enumerate([(scale, 0.0), (scale*0.117, 37.0)]):
        mp = nt.nodes.new('ShaderNodeMapping'); mp.location = (loc[0]-480, loc[1]-i*240)
        mp.inputs['Scale'].default_value = (s, s, s)
        mp.inputs['Location'].default_value = (off, off*0.7, 0)
        mp.inputs['Rotation'].default_value = (0, 0, 0.61*i)
        nt.links.new(tc.outputs['Object'], mp.inputs['Vector'])
        im = img_node(nt, diff, (loc[0]-260, loc[1]-i*240))
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector'])
        cols.append(im.outputs['Color'])
    mix = nt.nodes.new('ShaderNodeMixRGB'); mix.location = loc
    mix.blend_type = 'MIX'
    nt.links.new(noise.outputs['Fac'], mix.inputs['Fac'])
    nt.links.new(cols[0], mix.inputs[1]); nt.links.new(cols[1], mix.inputs[2])
    if tint != (1, 1, 1):
        mul = nt.nodes.new('ShaderNodeMixRGB'); mul.location = (loc[0]+200, loc[1])
        mul.blend_type = 'MULTIPLY'; mul.inputs['Fac'].default_value = 1.0
        mul.inputs[2].default_value = (*tint, 1)
        nt.links.new(mix.outputs['Color'], mul.inputs[1])
        return mul.outputs['Color']
    return mix.outputs['Color']

mat = bpy.data.materials.new("TerrainPBR"); mat.use_nodes = True
nt = mat.node_tree; nt.nodes.clear()
out = nt.nodes.new('ShaderNodeOutputMaterial'); out.location = (900, 0)
bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled'); bsdf.location = (620, 0)
bsdf.inputs['Roughness'].default_value = 0.92
nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
geo = nt.nodes.new('ShaderNodeNewGeometry'); geo.location = (-1600, 500)
sep = nt.nodes.new('ShaderNodeSeparateXYZ'); sep.location = (-1400, 500)
nt.links.new(geo.outputs['Position'], sep.inputs['Vector'])
# slope factor from normal Z
sepN = nt.nodes.new('ShaderNodeSeparateXYZ'); sepN.location = (-1400, 300)
nt.links.new(geo.outputs['Normal'], sepN.inputs['Vector'])
def ramp(loc, stops):
    n = nt.nodes.new('ShaderNodeValToRGB'); n.location = loc
    els = n.color_ramp.elements
    els[0].position, els[0].color = stops[0][0], (*stops[0][1], 1)
    els[1].position, els[1].color = stops[1][0], (*stops[1][1], 1)
    for pos, col in stops[2:]:
        e = els.new(pos); e.color = (*col, 1)
    return n
def maprange(loc, fmin, fmax):
    n = nt.nodes.new('ShaderNodeMapRange'); n.location = loc
    n.inputs['From Min'].default_value = fmin; n.inputs['From Max'].default_value = fmax
    n.inputs['To Min'].default_value = 0.0; n.inputs['To Max'].default_value = 1.0
    n.clamp = True
    return n
grass = triplanar_layer(nt, f"{A}/grass_path_3_diff_4k.jpg", None, None, 0.42, (-900, 700), tint=(0.82, 0.95, 0.72))
forest = triplanar_layer(nt, f"{A}/forrest_ground_01_diff_4k.jpg", None, None, 0.30, (-900, 60), tint=(0.9, 0.88, 0.95))
rock = triplanar_layer(nt, f"{HELD}/rocky_terrain_03/rocky_terrain_03_diff_2k.jpg", None, None, 0.055, (-900, -580), tint=(0.78, 0.74, 0.92))
# height blend grass->forest
mr_h = maprange((-1150, 760), 2.0, 26.0); nt.links.new(sep.outputs['Z'], mr_h.inputs['Value'])
mix1 = nt.nodes.new('ShaderNodeMixRGB'); mix1.location = (-420, 620)
nt.links.new(mr_h.outputs['Result'], mix1.inputs['Fac'])
nt.links.new(grass, mix1.inputs[1]); nt.links.new(forest, mix1.inputs[2])
# slope blend -> rock
mr_s = maprange((-1150, 300), 0.86, 0.55); nt.links.new(sepN.outputs['Z'], mr_s.inputs['Value'])
mix2 = nt.nodes.new('ShaderNodeMixRGB'); mix2.location = (-140, 420)
nt.links.new(mr_s.outputs['Result'], mix2.inputs['Fac'])
nt.links.new(mix1.outputs['Color'], mix2.inputs[1]); nt.links.new(rock, mix2.inputs[2])
# snow caps: high + not too steep
mr_snow = maprange((-1150, 120), 52.0, 78.0); nt.links.new(sep.outputs['Z'], mr_snow.inputs['Value'])
mr_flat = maprange((-1150, -40), 0.35, 0.72); nt.links.new(sepN.outputs['Z'], mr_flat.inputs['Value'])
mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; mul.location = (-900, 40)
nt.links.new(mr_snow.outputs['Result'], mul.inputs[0]); nt.links.new(mr_flat.outputs['Result'], mul.inputs[1])
mix3 = nt.nodes.new('ShaderNodeMixRGB'); mix3.location = (140, 300)
mix3.inputs[2].default_value = (0.92, 0.94, 1.0, 1)
nt.links.new(mul.outputs['Value'], mix3.inputs['Fac'])
nt.links.new(mix2.outputs['Color'], mix3.inputs[1])
nt.links.new(mix3.outputs['Color'], bsdf.inputs['Base Color'])
# bump from rocky displacement, box projected
tc2 = nt.nodes.new('ShaderNodeTexCoord'); tc2.location = (-900, -1050)
mp2 = nt.nodes.new('ShaderNodeMapping'); mp2.location = (-700, -1050)
mp2.inputs['Scale'].default_value = (0.09, 0.09, 0.09)
nt.links.new(tc2.outputs['Object'], mp2.inputs['Vector'])
disp = img_node(nt, f"{HELD}/rocky_terrain_03/rocky_terrain_03_disp_2k.jpg", (-480, -1050), srgb=False)
nt.links.new(mp2.outputs['Vector'], disp.inputs['Vector'])
bump = nt.nodes.new('ShaderNodeBump'); bump.location = (380, -220)
bump.inputs['Strength'].default_value = 0.55; bump.inputs['Distance'].default_value = 1.4
nt.links.new(disp.outputs['Color'], bump.inputs['Height'])
nt.links.new(bump.outputs['Normal'], bsdf.inputs['Normal'])
terrain.data.materials.append(mat)

# ---------- violet water ----------
bpy.ops.mesh.primitive_plane_add(size=900, location=(0, 40, 0.35))
water = bpy.context.object; water.name = "VioletWater"
wm = bpy.data.materials.new("Water"); wm.use_nodes = True
wn = wm.node_tree; wb = wn.nodes["Principled BSDF"]
wb.inputs['Base Color'].default_value = (0.16, 0.10, 0.38, 1)
wb.inputs['Roughness'].default_value = 0.08
wb.inputs['Metallic'].default_value = 0.0
try:
    wb.inputs['Specular IOR Level'].default_value = 1.0
except Exception:
    pass
noise = wn.nodes.new('ShaderNodeTexNoise'); noise.location = (-500, -200)
noise.inputs['Scale'].default_value = 0.35; noise.inputs['Detail'].default_value = 5
noise.noise_dimensions = '4D'
bumpw = wn.nodes.new('ShaderNodeBump'); bumpw.location = (-200, -200)
bumpw.inputs['Strength'].default_value = 0.35; bumpw.inputs['Distance'].default_value = 0.6
wn.links.new(noise.outputs['Fac'], bumpw.inputs['Height'])
wn.links.new(bumpw.outputs['Normal'], wb.inputs['Normal'])
water.data.materials.append(wm)
for f in range(1, 208, 12):
    noise.inputs['W'].default_value = f*0.045
    noise.inputs['W'].keyframe_insert('default_value', frame=f)

# ---------- plants: real CC0 fern_02 + grass_medium_01, instanced scatter ----------
def import_gltf(slug):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=os.path.join(A, "models", slug, f"{slug}_2k.gltf"))
    return [o for o in bpy.data.objects if o not in before]
fern_objs = [o for o in import_gltf('fern_02') if o.type == 'MESH']
grass_objs = [o for o in import_gltf('grass_medium_01') if o.type == 'MESH']
print("FERN", [(o.name, o.dimensions[:]) for o in fern_objs])
print("GRASS", [(o.name, tuple(round(v,2) for v in o.dimensions)) for o in grass_objs][:6])
for o in fern_objs + grass_objs:
    o.hide_render = True; o.hide_viewport = True

def scatter(sources, count, smin, smax, yrange, xmax, zmin=0.6):
    made = 0; tries = 0
    while made < count and tries < count*30:
        tries += 1
        x = random.uniform(-xmax, xmax); y = random.uniform(*yrange)
        z = height_at(x, y)
        if z < zmin or z > 34:
            continue
        src = random.choice(sources)
        o = bpy.data.objects.new(src.name + "_i", src.data)
        sc.collection.objects.link(o)
        s = random.uniform(smin, smax)
        o.scale = (s, s, s*random.uniform(0.85, 1.2))
        o.rotation_euler = (0, 0, random.uniform(0, 6.283))
        o.location = (x, y, z-0.05)
        made += 1
    print("SCATTER", made)
    return made
scatter(grass_objs, 380, 1.6, 3.4, (6, 190), 210)
scatter(fern_objs, 100, 1.8, 3.6, (10, 210), 220)

# rocks: displaced icospheres, rocky triplanar
bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1.0, location=(0, 0, -50))
rock_src = bpy.context.object; rock_src.name = "RockSrc"; rock_src.hide_render = True
for v in rock_src.data.vertices:
    n = 1 + 0.38*math.sin(v.co.x*5.1)*math.sin(v.co.y*4.3+2)*math.sin(v.co.z*6.2)
    v.co = v.co*n
rm = bpy.data.materials.new("RockPBR"); rm.use_nodes = True
rn = rm.node_tree; rb = rn.nodes["Principled BSDF"]; rb.inputs['Roughness'].default_value = 0.95
rc = triplanar_layer(rn, f"{HELD}/rocky_terrain_03/rocky_terrain_03_diff_2k.jpg", None, None, 0.5, (-300, 300), tint=(0.8, 0.78, 0.95))
rn.links.new(rc, rb.inputs['Base Color'])
rock_src.data.materials.append(rm)
scatter([rock_src], 70, 0.7, 3.2, (4, 260), 260, zmin=-0.5)

# ---------- birds far background ----------
bird_mat = bpy.data.materials.new("Bird"); bird_mat.use_nodes = True
bird_mat.node_tree.nodes["Principled BSDF"].inputs['Base Color'].default_value = (0.05, 0.04, 0.09, 1)
birds = []
for i in range(16):
    me_b = bpy.data.meshes.new(f"bird{i}")
    me_b.from_pydata([(0, 0.9, 0), (-1.5, -0.4, 0), (0, -0.2, 0.12), (1.5, -0.4, 0)],
                     [], [(0, 1, 2), (0, 2, 3)])
    me_b.update(); me_b.materials.append(bird_mat)
    o = bpy.data.objects.new(f"Bird{i}", me_b); sc.collection.objects.link(o)
    o.scale = (1.6, 1.6, 1.6)
    birds.append(o)
for f in range(1, 208, 6):
    t = f/12.0
    for i, o in enumerate(birds):
        ph = i*0.7
        o.location = (-190 + t*26 + 14*math.sin(ph), 300 + 26*math.sin(ph*2+t*0.11),
                      96 + 9*math.sin(ph+t*0.23))
        o.rotation_euler = (0.55*math.sin(t*7+ph), 0, -0.12)
        o.keyframe_insert('location', frame=f)
        o.keyframe_insert('rotation_euler', frame=f)

# ---------- rain streaks foreground volume ----------
rain_verts = []; rain_faces = []
for i in range(420):
    x = random.uniform(-90, 90); y = random.uniform(-45, 90); z = random.uniform(0, 55)
    ln = random.uniform(1.6, 3.0); wdt = 0.035
    base = len(rain_verts)
    rain_verts += [(x-wdt, y, z), (x+wdt, y, z), (x+wdt-0.35, y, z-ln), (x-wdt-0.35, y, z-ln)]
    rain_faces.append((base, base+1, base+2, base+3))
rme = bpy.data.meshes.new("rain"); rme.from_pydata(rain_verts, [], rain_faces); rme.update()
rain = bpy.data.objects.new("Rain", rme); sc.collection.objects.link(rain)
rainm = bpy.data.materials.new("RainMat"); rainm.use_nodes = True
rainm.blend_method = 'BLEND'
rbn = rainm.node_tree.nodes["Principled BSDF"]
rbn.inputs['Base Color'].default_value = (0.75, 0.85, 1.0, 1)
rbn.inputs['Alpha'].default_value = 0.34
rbn.inputs['Roughness'].default_value = 0.1
try:
    rbn.inputs['Emission Color'].default_value = (0.5, 0.65, 1.0, 1)
    rbn.inputs['Emission Strength'].default_value = 0.55
except Exception:
    pass
rme.materials.append(rainm)
for f in range(1, 208):
    rain.location.z = -((f*2.6) % 26)
    rain.location.x = ((f*0.55) % 6)
    rain.keyframe_insert('location', frame=f)

# ---------- sky, sun, fog ----------
world = bpy.data.worlds.new("World"); sc.world = world; world.use_nodes = True
wn2 = world.node_tree
bg = wn2.nodes["Background"]
tc = wn2.nodes.new('ShaderNodeTexCoord'); tc.location = (-700, 0)
sepw = wn2.nodes.new('ShaderNodeSeparateXYZ'); sepw.location = (-500, 0)
wn2.links.new(tc.outputs['Generated'], sepw.inputs['Vector'])
rampw = ramp_world = wn2.nodes.new('ShaderNodeValToRGB'); rampw.location = (-300, 0)
rampw.color_ramp.elements[0].position = 0.32
rampw.color_ramp.elements[0].color = (0.98, 0.55, 0.72, 1)
rampw.color_ramp.elements[1].position = 0.62
rampw.color_ramp.elements[1].color = (0.24, 0.16, 0.62, 1)
wn2.links.new(sepw.outputs['Z'], rampw.inputs['Fac'])
wn2.links.new(rampw.outputs['Color'], bg.inputs['Color'])
bg.inputs['Strength'].default_value = 1.15
sun_data = bpy.data.lights.new("Sun", 'SUN'); sun_data.energy = 4.2
sun_data.color = (1.0, 0.82, 0.68); sun_data.angle = 0.035
sun = bpy.data.objects.new("Sun", sun_data); sc.collection.objects.link(sun)
sun.rotation_euler = (math.radians(58), math.radians(-18), math.radians(-128))
fill_data = bpy.data.lights.new("Fill", 'SUN'); fill_data.energy = 0.55
fill_data.color = (0.62, 0.58, 1.0)
fill = bpy.data.objects.new("Fill", fill_data); sc.collection.objects.link(fill)
fill.rotation_euler = (math.radians(70), 0, math.radians(40))

# sun glow disc far background + emissive crystal clusters (color accents)
bpy.ops.mesh.primitive_circle_add(vertices=32, radius=26, fill_type='NGON', location=(-150, 430, 105))
sundisc=bpy.context.object; sundisc.name="SunGlow"; sundisc.rotation_euler=(math.radians(90),0,0)
sm=bpy.data.materials.new("SunGlowMat"); sm.use_nodes=True
sn=sm.node_tree; sn.nodes.clear()
so=sn.nodes.new('ShaderNodeOutputMaterial'); em=sn.nodes.new('ShaderNodeEmission')
em.inputs['Color'].default_value=(1.0,0.62,0.78,1); em.inputs['Strength'].default_value=3.2
sn.links.new(em.outputs['Emission'], so.inputs['Surface'])
sundisc.data.materials.append(sm)
cry_mat=bpy.data.materials.new("Crystal"); cry_mat.use_nodes=True
cb=cry_mat.node_tree.nodes["Principled BSDF"]
cb.inputs['Base Color'].default_value=(0.85,0.35,0.95,1); cb.inputs['Roughness'].default_value=0.15
try:
    cb.inputs['Emission Color'].default_value=(0.65,0.2,0.95,1); cb.inputs['Emission Strength'].default_value=0.7
except Exception: pass
bpy.ops.mesh.primitive_cone_add(vertices=6, radius1=0.5, radius2=0.02, depth=2.6, location=(0,0,-50))
cry_src=bpy.context.object; cry_src.name="CrystalSrc"; cry_src.hide_render=True
cry_src.data.materials.append(cry_mat)
scatter([cry_src], 90, 0.8, 2.6, (14, 200), 230)

# ---------- camera traversal: dolly + pan, mountains far = slow parallax ----------
cam_data = bpy.data.cameras.new("Cam"); cam_data.lens = 42
cam_data.clip_end = 1600
cam = bpy.data.objects.new("Cam", cam_data); sc.collection.objects.link(cam)
sc.camera = cam
def look_at(obj, target):
    d = np.array(target) - np.array(obj.location)
    obj.rotation_euler = (math.atan2(math.hypot(d[0], d[1]), d[2]) if False else 0, 0, 0)
    # use track: -Z toward target, Y up
    import mathutils
    direction = mathutils.Vector(target) - obj.location
    obj.rotation_euler = direction.to_track_quat('-Z', 'Y').to_euler()
for f in range(1, 208, 6):
    u = (f-1)/205.0
    cam.location = (-16 + 34*u, -62 + 26*u, 15.5 + 4.5*math.sin(u*math.pi))
    look_at(cam, (6-14*u, 230, 26+10*u))
    cam.keyframe_insert('location', frame=f)
    cam.keyframe_insert('rotation_euler', frame=f)

bpy.ops.wm.save_as_mainfile(filepath=os.path.join(D, "terrain_scene.blend"))
print("SCENE SAVED objects", len(bpy.data.objects))
if '--test' in sys.argv:
    sc.frame_set(100)
    sc.render.filepath = os.path.join(D, "check", "terrain-test.png")
    bpy.ops.render.render(write_still=True)
    print("TEST RENDER DONE")
