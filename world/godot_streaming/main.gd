extends Node3D
## God Molecule wave4B: nested-world settings tour + GTA-class streaming/LOD/culling
## in Godot 4.5.1 Compatibility renderer. GTA honesty: no RAGE code/meshes held or
## claimed; this implements the class of systems (sector streaming ring with
## prefetch + hysteresis, per-frame load budget, LOD instance tiers,
## visibility-range culling, fog-masked pop-in) in-engine, free/open route.
## Kevin voice untouched (not part of this scene).

var cam: Camera3D
var sun: DirectionalLight3D
var env: Environment
var sky_mat: ShaderMaterial
var hud: Label
var title: Label
var sectors: Array = []          # {name, root, center, active, detail:Array, lod_meshes:Array}
var stream_queue: Array = []
var frame_i := 0
var total_frames := 336
var t0 := 0.0
var capture_dir := ""
var last_ms := 0
var frame_ms: Array = []
var rng := RandomNumberGenerator.new()
var rain: GPUParticles3D
var ball: RigidBody3D
var ball_launched := false
var electron_rings: Array = []
var thought_bubbles: Array = []
var clouds_root: Node3D
var lod_tier := 0
var busy := false
var done := false
var stills_mode := false
var no_shadow := false
var no_particles := false
var warmup := 14
var active_instances := 0

var FPS := 24.0
const DURATION := 14.0

func mat(c: Color, rough := 0.85, metal := 0.0, emission := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metal
	if emission > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emission
	return m

func shader_mat(code: String, params := {}) -> ShaderMaterial:
	var sh := Shader.new()
	sh.code = code
	var m := ShaderMaterial.new()
	m.shader = sh
	for k in params:
		m.set_shader_parameter(k, params[k])
	return m

func add_mesh(parent: Node, mesh: Mesh, material: Material, pos: Vector3, scl := Vector3.ONE, rot := Vector3.ZERO) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	if material: mi.material_override = material
	mi.position = pos
	mi.scale = scl
	mi.rotation_degrees = rot
	parent.add_child(mi)
	return mi

func sphere(r: float, seg := 24) -> SphereMesh:
	var s := SphereMesh.new(); s.radius = r; s.height = r * 2.0
	s.radial_segments = seg; s.rings = maxi(6, seg / 2); return s

func box(sx: float, sy: float, sz: float) -> BoxMesh:
	var b := BoxMesh.new(); b.size = Vector3(sx, sy, sz); return b

func cyl(r: float, h: float, seg := 10) -> CylinderMesh:
	var c := CylinderMesh.new(); c.top_radius = r; c.bottom_radius = r; c.height = h; c.radial_segments = seg; return c

func multimesh(parent: Node, mesh: Mesh, material: Material, transforms: Array, colors: Array = []) -> MultiMeshInstance3D:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	if colors.size() == transforms.size():
		mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = transforms.size()
	for i in transforms.size():
		mm.set_instance_transform(i, transforms[i])
		if mm.use_colors: mm.set_instance_color(i, colors[i])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	if material:
		if mm.use_colors and material is StandardMaterial3D:
			(material as StandardMaterial3D).vertex_color_use_as_albedo = true
		mmi.material_override = material
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON
	parent.add_child(mmi)
	return mmi

func xform(pos: Vector3, scl: Vector3, rot_y := 0.0) -> Transform3D:
	return Transform3D(Basis(Vector3.UP, rot_y).scaled(scl), pos)

func sector(name: String, center: Vector3) -> Node3D:
	var root := Node3D.new(); root.name = name; add_child(root)
	sectors.append({"name": name, "root": root, "center": center, "active": true, "lod": []})
	return root

func register_lod(sec_name: String, mmi: MultiMeshInstance3D, full: int) -> void:
	for s in sectors:
		if s.name == sec_name:
			s.lod.append({"mmi": mmi, "full": full})

# ------------------------------------------------------------------ builders
func build_space() -> void:
	var root := sector("SPACE", Vector3(0, 0, -60))
	# planet: solid textured-look sphere (vertex-colour bands via shader noise)
	var planet_mat := shader_mat("""
shader_type spatial; render_mode diffuse_lambert, specular_schlick_ggx;
varying vec3 wp;
void vertex(){ wp = VERTEX; }
float hash(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); }
float noise(vec3 p){ vec3 i=floor(p); vec3 f=fract(p); f=f*f*(3.0-2.0*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
void fragment(){
	float n = noise(normalize(wp)*6.0)*0.6 + noise(normalize(wp)*16.0)*0.4;
	vec3 ocean = vec3(0.05,0.25,0.65); vec3 land = vec3(0.15,0.55,0.25);
	vec3 dry = vec3(0.75,0.6,0.35); vec3 ice = vec3(0.95);
	vec3 col = mix(ocean, land, smoothstep(0.52,0.58,n));
	col = mix(col, dry, smoothstep(0.62,0.75,n)*0.7);
	col = mix(col, ice, smoothstep(0.82,0.95,abs(normalize(wp).y)));
	float cloud = smoothstep(0.58,0.8,noise(normalize(wp)*9.0+vec3(TIME*0.01,0.0,0.0)));
	col = mix(col, vec3(1.0), cloud*0.55);
	ALBEDO = col; ROUGHNESS = 0.55; SPECULAR = 0.6;
}
""")
	var planet := add_mesh(root, sphere(17.0, 48), planet_mat, Vector3(-30, 7, -78))
	planet.name = "Planet"
	# atmosphere fresnel shell
	var atmo := shader_mat("""
shader_type spatial; render_mode blend_add, depth_draw_never, cull_front, unshaded;
void fragment(){ float f = pow(1.0 - abs(dot(NORMAL, VIEW)), 2.5);
 ALBEDO = vec3(0.3,0.6,1.0) * f * 1.6; ALPHA = f; }
""")
	add_mesh(root, sphere(18.4, 40), atmo, Vector3(-30, 7, -78))
	# moon + asteroids
	add_mesh(root, sphere(5.0, 28), mat(Color(0.75, 0.74, 0.72), 0.95), Vector3(34, -6, -105))
	var rock_t: Array = []; var rock_c: Array = []
	for i in 90:
		var p := Vector3(rng.randf_range(-70, 70), rng.randf_range(-28, 30), rng.randf_range(-140, -25))
		if p.distance_to(Vector3(-30, 7, -78)) < 24.0: continue
		var s := rng.randf_range(0.4, 2.2)
		rock_t.append(xform(p, Vector3(s, s * rng.randf_range(0.6, 1.0), s), rng.randf() * 6.28))
		rock_c.append(Color(0.3, 0.27, 0.25).lerp(Color(0.5, 0.44, 0.38), rng.randf()))
	multimesh(root, sphere(1.0, 8), mat(Color.WHITE, 0.95), rock_t, rock_c)
	# stars (solid instanced points, culled with sector)
	var star_t: Array = []; var star_c: Array = []
	for i in 750:
		var d := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.7, 1), rng.randf_range(-1, 0.25)).normalized()
		star_t.append(xform(d * rng.randf_range(180, 260) + Vector3(0, 0, -60), Vector3.ONE * rng.randf_range(0.25, 0.7)))
		star_c.append(Color.WHITE.lerp(Color(0.7, 0.85, 1.0), rng.randf()))
	var stars := multimesh(root, sphere(1.0, 6), mat(Color.WHITE, 1, 0, 2.2), star_t, star_c)
	stars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	register_lod("SPACE", stars, star_t.size())
	# nebula gas particles
	particles(root, Vector3(18, 16, -110), 260, Color(0.55, 0.3, 0.9, 0.16), 2.6, Vector3(46, 18, 10), 0.35)
	particles(root, Vector3(-52, -14, -120), 200, Color(0.1, 0.7, 0.8, 0.14), 3.0, Vector3(36, 14, 10), 0.3)
	portal(root, Vector3(0, 3, -128), Color(0.4, 0.8, 1.0))

func particles(parent: Node, pos: Vector3, amount: int, color: Color, size: float, extents: Vector3, speed: float, gravity := Vector3.ZERO) -> GPUParticles3D:
	var p := GPUParticles3D.new()
	p.amount = amount; p.lifetime = 5.0; p.preprocess = 2.5; p.position = pos
	p.visibility_aabb = AABB(-extents - Vector3(10, 10, 10), (extents + Vector3(10, 10, 10)) * 2.0)
	var pm := ParticleProcessMaterial.new()
	pm.emission_shape = ParticleProcessMaterial.EMISSION_SHAPE_BOX
	pm.emission_box_extents = extents
	pm.direction = Vector3(0, 1, 0); pm.spread = 180.0
	pm.initial_velocity_min = speed * 0.4; pm.initial_velocity_max = speed
	pm.gravity = gravity
	pm.scale_min = size * 0.6; pm.scale_max = size * 1.4
	pm.color = color
	p.process_material = pm
	var q := QuadMesh.new(); q.size = Vector2.ONE
	var m := StandardMaterial3D.new()
	m.albedo_texture = soft_dot()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.albedo_color = color
	m.billboard_mode = BaseMaterial3D.BILLBOARD_ENABLED
	m.no_depth_test = false
	q.material = m
	p.draw_pass_1 = q
	if no_particles: p.emitting = false; p.visible = false
	parent.add_child(p)
	return p

var _dot: ImageTexture
func soft_dot() -> ImageTexture:
	if _dot: return _dot
	var img := Image.create(64, 64, false, Image.FORMAT_RGBA8)
	for y in 64:
		for x in 64:
			var d := Vector2(x - 32, y - 32).length() / 32.0
			img.set_pixel(x, y, Color(1, 1, 1, clampf(1.0 - d, 0.0, 1.0) ** 1.6))
	_dot = ImageTexture.create_from_image(img)
	return _dot

func portal(parent: Node, pos: Vector3, color: Color) -> void:
	var t := TorusMesh.new(); t.inner_radius = 7.2; t.outer_radius = 8.0; t.rings = 40; t.ring_segments = 10
	add_mesh(parent, t, mat(color, 0.3, 0, 1.6), pos)
	var disc := shader_mat("""
shader_type spatial; render_mode blend_add, depth_draw_never, cull_disabled, unshaded;
uniform vec4 tint : source_color = vec4(0.4,0.8,1.0,1.0);
void fragment(){ vec2 c = UV - 0.5; float r = length(c)*2.0;
 float swirl = 0.5 + 0.5*sin(atan(c.y,c.x)*6.0 - TIME*2.5 + r*9.0);
 ALBEDO = tint.rgb * (0.25 + swirl*0.5) * smoothstep(1.0,0.55,r);
 ALPHA = smoothstep(1.0,0.6,r)*0.45; }
""", {"tint": color})
	var q := QuadMesh.new(); q.size = Vector2(14.6, 14.6)
	add_mesh(parent, q, disc, pos)

func terrain_height(x: float, z: float) -> float:
	var d := Vector2(x, z).length() / 58.0
	var fall := clampf(1.15 - d * d, 0.0, 1.0)
	var h := (sin(x * 0.11) * cos(z * 0.09) * 3.2 + sin(x * 0.045 + 1.7) * cos(z * 0.06) * 5.0 + sin((x + z) * 0.23) * 0.8)
	return h * fall + fall * 4.5 - 2.2

func build_island() -> void:
	var root := sector("ISLAND", Vector3(0, 0, -230))
	var cz := -230.0
	# terrain: vertex-coloured dirt/grass/sand/mud/rock, solid mesh
	var st := SurfaceTool.new(); st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var n := 72; var size := 150.0
	for iz in n:
		for ix in n:
			var x0 := -size / 2 + size * ix / n; var x1 := -size / 2 + size * (ix + 1) / n
			var z0 := -size / 2 + size * iz / n; var z1 := -size / 2 + size * (iz + 1) / n
			var pts := [Vector2(x0, z0), Vector2(x1, z0), Vector2(x0, z1), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)]
			for p in pts:
				var h := terrain_height(p.x, p.y)
				var wet := clampf((0.4 - h) / 1.6, 0.0, 1.0)
				var c: Color
				if h < -0.9: c = Color(0.76, 0.68, 0.45)            # sand under shallows
				elif h < 0.25: c = Color(0.45, 0.34, 0.2)          # wet mud shoreline
				elif h < 3.4: c = Color(0.22, 0.52, 0.2).lerp(Color(0.42, 0.66, 0.24), clampf(h / 3.4, 0, 1))  # grass
				elif h < 6.8: c = Color(0.36, 0.27, 0.16)            # dirt
				else: c = Color(0.3, 0.29, 0.27)                   # rock
				c = c.lerp(Color(0.3, 0.22, 0.13), wet * 0.45)
				var jitter := 0.92 + 0.16 * fmod(absf(sin(p.x * 12.9898 + p.y * 78.233) * 43758.5453), 1.0)
				st.set_color(c * jitter)
				st.add_vertex(Vector3(p.x, h, p.y + cz))
	st.generate_normals()
	var tm := StandardMaterial3D.new(); tm.vertex_color_use_as_albedo = true; tm.roughness = 0.94
	var terrain_mi := add_mesh(root, st.commit(), tm, Vector3.ZERO)
	terrain_mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# water: animated shader, fresnel specular, transparency over sand
	var water_mat := shader_mat("""
shader_type spatial; render_mode blend_mix, depth_prepass_alpha, diffuse_lambert;
uniform vec4 deep : source_color = vec4(0.01,0.16,0.36,0.92);
uniform vec4 shallow : source_color = vec4(0.06,0.45,0.58,0.78);
varying vec3 wp;
void vertex(){ wp = (MODEL_MATRIX * vec4(VERTEX,1.0)).xyz;
 VERTEX.y += sin(wp.x*0.35 + TIME*1.4)*0.09 + cos(wp.z*0.3 + TIME*1.1)*0.09; }
void fragment(){
 float fres = pow(1.0 - dot(NORMAL, VIEW), 2.0);
 float sparkle = smoothstep(0.97, 1.0, sin(wp.x*2.7+TIME*2.0)*sin(wp.z*3.1-TIME*1.7));
 vec4 col = mix(shallow, deep, clamp(fres+0.25,0.0,1.0));
 ALBEDO = col.rgb + sparkle*0.35; ALPHA = col.a;
 ROUGHNESS = 0.12; SPECULAR = 0.9; METALLIC = 0.1;
}
""")
	var wp_mesh := PlaneMesh.new(); wp_mesh.size = Vector2(290, 250); wp_mesh.subdivide_width = 48; wp_mesh.subdivide_depth = 36
	var water := add_mesh(root, wp_mesh, water_mat, Vector3(0, -1.05, cz))
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# vegetation: trunks + wind-swayed canopies + grass + rocks (LOD tiers)
	var trunk_t: Array = []; var can_t: Array = []; var can_c: Array = []
	var grass_t: Array = []; var grass_c: Array = []; var rock_t: Array = []; var rock_c: Array = []
	var tries := 0
	while can_t.size() < 400 and tries < 6000:
		tries += 1
		var x := rng.randf_range(-62, 62); var z := rng.randf_range(-62, 62)
		var h := terrain_height(x, z)
		if h < 0.35 or h > 6.2: continue
		var s := rng.randf_range(0.8, 1.7)
		trunk_t.append(xform(Vector3(x, h + 1.1 * s, z + cz), Vector3(s, s, s), rng.randf() * 6.28))
		can_t.append(xform(Vector3(x, h + (2.6 + rng.randf()) * s, z + cz), Vector3(1.7 * s, 1.35 * s, 1.7 * s), rng.randf() * 6.28))
		can_c.append(Color(0.05, 0.3, 0.09).lerp(Color(0.22, 0.52, 0.13), rng.randf()))
	tries = 0
	while grass_t.size() < 2600 and tries < 30000:
		tries += 1
		var x := rng.randf_range(-64, 64); var z := rng.randf_range(-64, 64)
		var h := terrain_height(x, z)
		if h < 0.15 or h > 4.6: continue
		var s := rng.randf_range(0.5, 1.15)
		grass_t.append(xform(Vector3(x, h + 0.32 * s, z + cz), Vector3(s, s, s), rng.randf() * 6.28))
		grass_c.append(Color(0.08, 0.36, 0.1).lerp(Color(0.35, 0.62, 0.18), rng.randf()))
	for i in 170:
		var x := rng.randf_range(-66, 66); var z := rng.randf_range(-66, 66)
		var h := terrain_height(x, z)
		var s := rng.randf_range(0.35, 1.6)
		rock_t.append(xform(Vector3(x, h + s * 0.25, z + cz), Vector3(s, s * 0.7, s), rng.randf() * 6.28))
		rock_c.append(Color(0.42, 0.4, 0.38).lerp(Color(0.68, 0.64, 0.58), rng.randf()))
	var trunks := multimesh(root, cyl(0.16, 2.4, 7), mat(Color(0.36, 0.24, 0.14), 0.95), trunk_t)
	trunks.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var wind := shader_mat("""
shader_type spatial; render_mode diffuse_lambert;
void vertex(){ float ph = MODEL_MATRIX[3].x*0.7 + MODEL_MATRIX[3].z*0.9;
 VERTEX.x += sin(TIME*1.7 + ph) * 0.07 * max(VERTEX.y, 0.0);
 VERTEX.z += cos(TIME*1.3 + ph) * 0.05 * max(VERTEX.y, 0.0); }
void fragment(){ ALBEDO = COLOR.rgb; ROUGHNESS = 0.9; }
""")
	var canopy := multimesh(root, sphere(1.0, 10), wind, can_t, can_c)
	register_lod("ISLAND", canopy, can_t.size())
	var cone := CylinderMesh.new(); cone.top_radius = 0.0; cone.bottom_radius = 0.16; cone.height = 0.75; cone.radial_segments = 5
	var grass := multimesh(root, cone, mat(Color.WHITE, 0.9), grass_t, grass_c)
	grass.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	grass.visibility_range_end = 150.0
	register_lod("ISLAND", grass, grass_t.size())
	multimesh(root, sphere(1.0, 8), mat(Color.WHITE, 0.95), rock_t, rock_c)
	# clouds + god-ray shafts + air dust + rain (weather window)
	clouds_root = Node3D.new(); root.add_child(clouds_root)
	var cloud_t: Array = []
	for i in 18:
		cloud_t.append(xform(Vector3(rng.randf_range(-110, 110), rng.randf_range(34, 50), cz + rng.randf_range(-110, 90)),
			Vector3(rng.randf_range(6, 13), rng.randf_range(2.4, 4.2), rng.randf_range(4, 8)), rng.randf() * 6.28))
	var cm := mat(Color(0.76, 0.83, 0.92, 0.5), 1.0); cm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	var clouds := multimesh(clouds_root, sphere(1.0, 8), cm, cloud_t)
	clouds.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	var ray_mat := shader_mat("""
shader_type spatial; render_mode blend_add, depth_draw_never, cull_disabled, unshaded;
void fragment(){ float v = UV.y; ALBEDO = vec3(1.0,0.88,0.6) * (1.0-v) * 0.028; ALPHA = (1.0-v)*0.028; }
""")
	for i in 5:
		var cone_m := CylinderMesh.new(); cone_m.top_radius = 1.2; cone_m.bottom_radius = 5.5; cone_m.height = 44.0; cone_m.radial_segments = 12
		var r := add_mesh(root, cone_m, ray_mat, Vector3(-34 + i * 11.0, 16, cz - 18 + (i % 3) * 14.0), Vector3.ONE, Vector3(14, 0, 18))
		r.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	particles(root, Vector3(0, 6, cz), 320, Color(1.0, 0.95, 0.8, 0.35), 0.14, Vector3(55, 12, 55), 0.55)  # air pollen/dust
	particles(root, Vector3(0, -2.4, cz + 58), 160, Color(0.75, 0.95, 1.0, 0.5), 0.22, Vector3(40, 1.2, 16), 0.8, Vector3(0, 1.4, 0))  # water bubbles/spray
	rain = particles(root, Vector3(0, 20, cz - 10), 1400, Color(0.75, 0.85, 1.0, 0.55), 0.17, Vector3(60, 4, 60), 2.0, Vector3(1.5, -26, 0))
	rain.emitting = false
	portal(root, Vector3(0, 5, cz - 96), Color(0.35, 1.0, 0.55))

func build_city() -> void:
	var root := sector("CITY", Vector3(0, 0, -440))
	var cz := -440.0
	# wet reflective road + sidewalks (rain just passed)
	var road := mat(Color(0.09, 0.1, 0.13), 0.16, 0.55)
	add_mesh(root, box(17, 0.3, 190), road, Vector3(0, -0.15, cz))
	add_mesh(root, box(7, 0.5, 190), mat(Color(0.42, 0.43, 0.45), 0.7), Vector3(-12, 0.0, cz))
	add_mesh(root, box(7, 0.5, 190), mat(Color(0.42, 0.43, 0.45), 0.7), Vector3(12, 0.0, cz))
	var dash_t: Array = []
	for i in 26: dash_t.append(xform(Vector3(0, 0.06, cz - 88 + i * 7.0), Vector3.ONE))
	multimesh(root, box(0.35, 0.05, 3.2), mat(Color(0.95, 0.85, 0.3), 0.5, 0, 0.25), dash_t)
	# buildings with lit windows
	var b_t: Array = []; var b_c: Array = []; var win_t: Array = []; var win_c: Array = []
	for side in [-1.0, 1.0]:
		var z := cz - 88.0
		while z < cz + 88.0:
			var w := rng.randf_range(13, 22); var h := rng.randf_range(13, 36); var d := rng.randf_range(12, 18)
			var x: float = side * (16.0 + d / 2.0)
			b_t.append(xform(Vector3(x, h / 2.0, z + w / 2.0), Vector3(d, h, w)))
			b_c.append(Color(0.16, 0.18, 0.26).lerp(Color(0.4, 0.34, 0.28), rng.randf()))
			var rows := int(h / 3.2); var cols := int(w / 2.6)
			for r in rows:
				for c in cols:
					if rng.randf() < 0.42: continue
					win_t.append(xform(Vector3(side * 15.9, 2.4 + r * 3.2, z + 1.6 + c * 2.6), Vector3.ONE))
					win_c.append(Color(1.0, 0.82, 0.45).lerp(Color(0.65, 0.85, 1.0), rng.randf()))
			z += w + rng.randf_range(1.5, 4.0)
	multimesh(root, box(1, 1, 1), mat(Color.WHITE, 0.82), b_t, b_c)
	var wins := multimesh(root, box(0.14, 1.5, 1.5), mat(Color.WHITE, 0.4, 0, 1.7), win_t, win_c)
	wins.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	wins.visibility_range_end = 210.0
	register_lod("CITY", wins, win_t.size())
	# street lamps (emissive heads + fake glow cones)
	var pole_t: Array = []; var head_t: Array = []
	for i in 14:
		var side := -1.0 if i % 2 == 0 else 1.0
		var z := cz - 84.0 + i * 13.0
		pole_t.append(xform(Vector3(side * 8.6, 3.4, z), Vector3.ONE))
		head_t.append(xform(Vector3(side * 7.6, 6.9, z), Vector3.ONE))
	multimesh(root, cyl(0.09, 6.8, 7), mat(Color(0.2, 0.2, 0.22), 0.6, 0.4), pole_t)
	var heads := multimesh(root, sphere(0.42, 12), mat(Color(1, 0.85, 0.55), 0.3, 0, 3.0), head_t)
	heads.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# parked cars: body + cabin, glossy paint reflections
	var car_cols := [Color(0.75, 0.12, 0.12), Color(0.1, 0.25, 0.8), Color(0.9, 0.75, 0.1), Color(0.15, 0.7, 0.45), Color(0.85, 0.85, 0.88)]
	for i in 10:
		var side := -1.0 if i % 2 == 0 else 1.0
		var z := cz - 72.0 + i * 15.5
		var cc: Color = car_cols[i % car_cols.size()]
		add_mesh(root, box(2.0, 0.75, 4.6), mat(cc, 0.22, 0.65), Vector3(side * 5.9, 0.72, z))
		add_mesh(root, box(1.8, 0.65, 2.4), mat(Color(0.08, 0.12, 0.18), 0.12, 0.7), Vector3(side * 5.9, 1.35, z - 0.2))
		for wz in [-1.55, 1.55]:
			for wx in [-0.95, 0.95]:
				add_mesh(root, cyl(0.42, 0.3, 14), mat(Color(0.05, 0.05, 0.05), 0.9), Vector3(side * 5.9 + wx, 0.42, z + wz), Vector3.ONE, Vector3(0, 0, 90))
	# physics-breaking crate wall + wrecking ball
	var ground := StaticBody3D.new(); ground.position = Vector3(0, -0.3, cz - 18)
	var gs := CollisionShape3D.new(); var gshape := BoxShape3D.new(); gshape.size = Vector3(30, 0.6, 60)
	gs.shape = gshape; ground.add_child(gs); root.add_child(ground)
	var crate_mat := mat(Color(0.62, 0.44, 0.24), 0.9)
	for row in 5:
		for col in 7:
			var rb := RigidBody3D.new()
			rb.position = Vector3(-4.2 + col * 1.42, 0.75 + row * 1.42, cz - 22)
			rb.mass = 2.0
			var cs := CollisionShape3D.new(); var sh := BoxShape3D.new(); sh.size = Vector3(1.35, 1.35, 1.35)
			cs.shape = sh; rb.add_child(cs)
			var mi := MeshInstance3D.new(); mi.mesh = box(1.35, 1.35, 1.35); mi.material_override = crate_mat
			rb.add_child(mi); root.add_child(rb)
	ball = RigidBody3D.new(); ball.position = Vector3(0, 3.2, cz - 2); ball.mass = 40.0
	var bcs := CollisionShape3D.new(); var bs := SphereShape3D.new(); bs.radius = 1.15
	bcs.shape = bs; ball.add_child(bcs)
	var bmi := MeshInstance3D.new(); bmi.mesh = sphere(1.15, 24); bmi.material_override = mat(Color(0.25, 0.27, 0.32), 0.35, 0.8)
	ball.add_child(bmi); root.add_child(ball)
	particles(root, Vector3(0, 7, cz), 220, Color(0.9, 0.9, 0.95, 0.25), 0.12, Vector3(16, 7, 80), 0.4)  # city air dust
	portal(root, Vector3(0, 6, cz - 100), Color(1.0, 0.55, 0.25))

func build_head() -> void:
	var root := sector("INSIDE_THE_HEAD", Vector3(0, 0, -650))
	var cz := -650.0
	# skull interior shell (seen from inside)
	var shell_m := mat(Color(0.55, 0.3, 0.42), 0.9); shell_m.cull_mode = BaseMaterial3D.CULL_FRONT
	var shell := add_mesh(root, sphere(52.0, 40), shell_m, Vector3(0, 2, cz))
	shell.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	# brain folds: clustered pink blobs
	var blob_t: Array = []; var blob_c: Array = []
	for i in 170:
		var a := rng.randf() * TAU; var b := rng.randf_range(-0.9, 0.9)
		var r := rng.randf_range(34, 46)
		var p := Vector3(cos(a) * cos(b) * r, 2 + sin(b) * r * 0.8, cz + sin(a) * cos(b) * r)
		if absf(p.x) < 13.0 and absf(p.y - 2.0) < 13.0: continue  # keep flight corridor
		var s := rng.randf_range(2.2, 5.2)
		blob_t.append(xform(p, Vector3(s, s * 0.75, s), rng.randf() * 6.28))
		blob_c.append(Color(0.85, 0.45, 0.55).lerp(Color(0.95, 0.62, 0.62), rng.randf()))
	multimesh(root, sphere(1.0, 12), mat(Color.WHITE, 0.65), blob_t, blob_c)
	# neuron sparks: emissive nodes + thought bubbles with mini worlds
	var node_t: Array = []; var node_c: Array = []
	for i in 240:
		node_t.append(xform(Vector3(rng.randf_range(-30, 30), rng.randf_range(-20, 26), cz + rng.randf_range(-42, 42)), Vector3.ONE * rng.randf_range(0.12, 0.4)))
		node_c.append(Color(0.5, 0.9, 1.0).lerp(Color(1.0, 0.6, 0.9), rng.randf()))
	var nodes := multimesh(root, sphere(1.0, 8), mat(Color.WHITE, 0.4, 0, 2.6), node_t, node_c)
	nodes.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	register_lod("INSIDE_THE_HEAD", nodes, node_t.size())
	var bubble_m := mat(Color(0.8, 0.92, 1.0, 0.22), 0.08, 0.2)
	bubble_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	for i in 9:
		var holder := Node3D.new()
		holder.position = Vector3(sin(i * 2.4) * 17.0, 4.0 + cos(i * 1.7) * 8.0, cz + 34.0 - i * 9.0)
		root.add_child(holder)
		var b := add_mesh(holder, sphere(3.1, 24), bubble_m, Vector3.ZERO)
		b.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		# mini world inside each bubble: island cone + tree / planet
		if i % 2 == 0:
			var cone := CylinderMesh.new(); cone.top_radius = 0.2; cone.bottom_radius = 2.0; cone.height = 1.6; cone.radial_segments = 14
			add_mesh(holder, cone, mat(Color(0.3, 0.6, 0.3), 0.9), Vector3(0, -0.9, 0))
			add_mesh(holder, sphere(0.85, 12), mat(Color(0.15, 0.55, 0.2), 0.9), Vector3(0, 0.55, 0))
			add_mesh(holder, cyl(0.12, 0.9, 7), mat(Color(0.4, 0.26, 0.14), 0.95), Vector3(0, -0.1, 0))
		else:
			add_mesh(holder, sphere(1.5, 20), mat(Color(0.15, 0.4, 0.85), 0.5), Vector3.ZERO)
			var ring := TorusMesh.new(); ring.inner_radius = 2.0; ring.outer_radius = 2.25; ring.rings = 28; ring.ring_segments = 6
			add_mesh(holder, ring, mat(Color(0.9, 0.8, 0.55), 0.4, 0.3, 0.4), Vector3.ZERO, Vector3.ONE, Vector3(72, 0, 12))
		thought_bubbles.append(holder)
	particles(root, Vector3(0, 2, cz), 420, Color(1.0, 0.75, 0.9, 0.4), 0.16, Vector3(30, 18, 44), 0.7)  # thought gas
	portal(root, Vector3(0, 3, cz - 58), Color(1.0, 0.45, 0.85))

func build_molecule() -> void:
	var root := sector("MOLECULE", Vector3(0, 0, -845))
	var cz := -845.0
	# atom cluster: solid spheres + bonds, gas particles, electron rings
	var atom_cols := [Color(0.9, 0.2, 0.2), Color(0.2, 0.45, 0.95), Color(0.95, 0.85, 0.25), Color(0.25, 0.85, 0.45), Color(0.75, 0.4, 0.95), Color(0.95, 0.55, 0.2)]
	var centers: Array = [Vector3(0, 1, cz)]
	for i in 26:
		var a := i * 2.39996; var y := lerpf(-14.0, 16.0, float(i) / 25.0)
		var r := 9.0 + 13.0 * sin(float(i) * 0.7) * sin(float(i) * 0.7)
		centers.append(Vector3(cos(a) * r, y * 0.75, cz + sin(a) * r * 0.8))
	for i in centers.size():
		var r := 3.4 if i == 0 else rng.randf_range(1.3, 2.6)
		add_mesh(root, sphere(r, 28), mat(atom_cols[i % atom_cols.size()], 0.32, 0.15, 0.35), centers[i])
		if i > 0:
			var a: Vector3 = centers[i]; var b: Vector3 = centers[maxi(0, i - 3)]
			var mid := (a + b) / 2.0; var dir := (b - a)
			var bond := add_mesh(root, cyl(0.32, dir.length(), 10), mat(Color(0.85, 0.87, 0.92), 0.4, 0.3), mid)
			bond.look_at_from_position(mid, b, Vector3.UP)
			bond.rotate_object_local(Vector3.RIGHT, PI / 2.0)
	for i in 3:
		var ring := TorusMesh.new(); ring.inner_radius = 6.4 + i * 1.7; ring.outer_radius = 6.65 + i * 1.7; ring.rings = 48; ring.ring_segments = 6
		var rm := add_mesh(root, ring, mat(Color(0.5, 0.9, 1.0), 0.3, 0, 2.0), Vector3(0, 1, cz), Vector3.ONE, Vector3(62 + i * 38, i * 55, 0))
		rm.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		electron_rings.append(rm)
		var e := add_mesh(rm, sphere(0.55, 14), mat(Color(0.7, 0.95, 1.0), 0.3, 0, 3.0), Vector3(6.5 + i * 1.7, 0, 0))
		e.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	particles(root, Vector3(0, 0, cz), 420, Color(0.65, 0.9, 1.0, 0.3), 0.15, Vector3(34, 22, 34), 1.1)  # gas
	portal(root, Vector3(0, 2, cz - 62), Color(0.55, 0.95, 1.0))

func build_loop() -> void:
	var root := sector("FULL_CIRCLE", Vector3(0, 0, -1010))
	var cz := -1010.0
	# inside the atom: a whole world again — island planet + stars = full circle
	var mini := shader_mat("""
shader_type spatial; render_mode diffuse_lambert;
varying vec3 wp;
void vertex(){ wp = VERTEX; }
float hash(vec3 p){ return fract(sin(dot(p, vec3(127.1,311.7,74.7)))*43758.5453); }
float noise(vec3 p){ vec3 i=floor(p); vec3 f=fract(p); f=f*f*(3.0-2.0*f);
 return mix(mix(mix(hash(i),hash(i+vec3(1,0,0)),f.x),mix(hash(i+vec3(0,1,0)),hash(i+vec3(1,1,0)),f.x),f.y),
            mix(mix(hash(i+vec3(0,0,1)),hash(i+vec3(1,0,1)),f.x),mix(hash(i+vec3(0,1,1)),hash(i+vec3(1,1,1)),f.x),f.y),f.z); }
void fragment(){ float n = noise(normalize(wp)*7.0)*0.6+noise(normalize(wp)*18.0)*0.4;
 vec3 col = mix(vec3(0.04,0.3,0.7), vec3(0.2,0.6,0.28), smoothstep(0.5,0.57,n));
 col = mix(col, vec3(1.0), smoothstep(0.6,0.82,noise(normalize(wp)*10.0+TIME*0.008))*0.5);
 ALBEDO = col; ROUGHNESS = 0.5; SPECULAR = 0.6; }
""")
	add_mesh(root, sphere(19.0, 44), mini, Vector3(-6, 2, cz - 46))
	var atmo := shader_mat("""
shader_type spatial; render_mode blend_add, depth_draw_never, cull_front, unshaded;
void fragment(){ float f = pow(1.0-abs(dot(NORMAL,VIEW)),2.5); ALBEDO = vec3(0.35,0.65,1.0)*f*1.7; ALPHA = f; }
""")
	add_mesh(root, sphere(20.5, 36), atmo, Vector3(-6, 2, cz - 46))
	var star_t: Array = []; var star_c: Array = []
	for i in 550:
		var d := Vector3(rng.randf_range(-1, 1), rng.randf_range(-0.7, 1), rng.randf_range(-1, 0.2)).normalized()
		star_t.append(xform(d * rng.randf_range(150, 230) + Vector3(0, 0, cz - 30), Vector3.ONE * rng.randf_range(0.22, 0.6)))
		star_c.append(Color.WHITE.lerp(Color(0.75, 0.88, 1.0), rng.randf()))
	var stars := multimesh(root, sphere(1.0, 6), mat(Color.WHITE, 1, 0, 2.2), star_t, star_c)
	stars.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	register_lod("FULL_CIRCLE", stars, star_t.size())
	particles(root, Vector3(24, 14, cz - 70), 200, Color(0.9, 0.45, 0.8, 0.15), 2.8, Vector3(38, 15, 10), 0.3)

# ------------------------------------------------------------------ streaming
func update_streaming() -> void:
	if frame_i < warmup or stills_mode:
		# warmup/stills: force every sector resident so all shaders compile and
		# eye-check stills show the dressed set; the captured tour itself runs
		# the real streaming ring below.
		for s in sectors:
			s.active = true; s.root.visible = true
			s.root.process_mode = Node.PROCESS_MODE_INHERIT
		stream_queue.clear()
	else:
		# GTA-class sector ring: prefetch inside 300, unload past 380 (hysteresis),
		# at most ONE sector state change per frame (load budget, no hitch spike).
		for s in sectors:
			var d: float = cam.global_position.distance_to(s.center)
			var want: bool = s.active
			if not s.active and d < 235.0: want = true
			if s.active and d > 305.0: want = false
			if want != s.active and not stream_queue.has(s.name):
				stream_queue.append(s.name)
		if stream_queue.size() > 0:
			var name0: String = stream_queue.pop_front()
			for s in sectors:
				if s.name == name0:
					var d: float = cam.global_position.distance_to(s.center)
					s.active = d < 270.0
					s.root.visible = s.active
					s.root.process_mode = Node.PROCESS_MODE_INHERIT if s.active else Node.PROCESS_MODE_DISABLED
	# LOD tiers by nearest-sector distance: instance-count scaling (grass/windows/
	# stars/neurons thin out far away, full density near — solid quality retained
	# where the camera actually is).
	var nearest := 1e9
	for s in sectors:
		if s.active:
			nearest = minf(nearest, cam.global_position.distance_to(s.center))
	lod_tier = 0 if nearest < 150.0 else (1 if nearest < 230.0 else 2)
	active_instances = 0
	for s in sectors:
		if not s.active: continue
		var sd: float = cam.global_position.distance_to(s.center)
		var frac: float = 1.0 if sd < 150.0 else (0.55 if sd < 230.0 else 0.28)
		for entry in s.lod:
			var mm: MultiMesh = entry.mmi.multimesh
			var want_count := int(entry.full * frac)
			if mm.visible_instance_count != want_count:
				mm.visible_instance_count = want_count
			active_instances += want_count

# ------------------------------------------------------------------ camera/env
func keyframes() -> Array:
	# [t, cam_pos, look_at, title]
	return [
		[0.0, Vector3(0, 9, 34), Vector3(-16, 4, -70), "SPACE — a world inside a world"],
		[1.6, Vector3(16, 12, -38), Vector3(-24, 5, -78), "SPACE — planet, moon, nebula gas"],
		[2.8, Vector3(2, 6, -104), Vector3(0, 4, -170), "through the portal…"],
		[4.0, Vector3(0, 11, -152), Vector3(0, 0, -238), "ISLAND — water, grass, dirt, mud"],
		[5.4, Vector3(-26, 21, -196), Vector3(4, 0, -258), "ISLAND — trees in wind, god rays"],
		[6.6, Vector3(6, 9, -268), Vector3(0, 5, -345), "rain shower — weather rolling in"],
		[7.8, Vector3(0, 5.5, -372), Vector3(0, 4, -445), "CITY — wet streets, lit windows"],
		[9.0, Vector3(3.5, 6.5, -428), Vector3(0, 3, -478), "CITY — physics: the wall breaks"],
		[10.0, Vector3(0, 5, -508), Vector3(0, 3, -590), "through the portal…"],
		[11.0, Vector3(0, 4, -606), Vector3(0, 3, -675), "INSIDE THE HEAD — thought worlds"],
		[12.0, Vector3(2, 4, -762), Vector3(0, 1, -840), "MOLECULE — atoms, bonds, gas"],
		[13.0, Vector3(-11, 8, -800), Vector3(0, 1, -848), "MOLECULE — solid, not specks"],
		[14.0, Vector3(0, 7, -982), Vector3(-6, 2, -1056), "FULL CIRCLE — a world inside the atom"],
	]

func sample_path(t: float) -> Array:
	var ks := keyframes()
	if t <= ks[0][0]: return ks[0]
	for i in ks.size() - 1:
		if t <= ks[i + 1][0]:
			var a: Array = ks[i]; var b: Array = ks[i + 1]
			var u := clampf((t - a[0]) / (b[0] - a[0]), 0.0, 1.0)
			u = u * u * (3.0 - 2.0 * u)
			return [t, a[1].lerp(b[1], u), a[2].lerp(b[2], u), a[3] if u < 0.5 else b[3]]
	return ks[ks.size() - 1]

func update_env(t: float) -> void:
	# [t, sky_top, sky_horizon, fog_density, sun_energy, sun_color, ambient]
	var keys := [
		[0.0, Color(0.01, 0.02, 0.08), Color(0.05, 0.1, 0.25), 0.0012, 1.5, Color(1, 0.97, 0.9), 0.35],
		[2.7, Color(0.01, 0.02, 0.08), Color(0.05, 0.1, 0.25), 0.0012, 1.5, Color(1, 0.97, 0.9), 0.35],
		[3.9, Color(0.1, 0.34, 0.8), Color(0.62, 0.78, 0.95), 0.0052, 1.6, Color(1, 0.95, 0.82), 0.75],
		[6.2, Color(0.2, 0.34, 0.62), Color(0.5, 0.6, 0.75), 0.0058, 1.1, Color(0.95, 0.93, 0.9), 0.65],
		[7.6, Color(0.1, 0.16, 0.38), Color(0.85, 0.5, 0.3), 0.0045, 0.95, Color(1, 0.72, 0.45), 0.5],
		[10.2, Color(0.22, 0.08, 0.2), Color(0.5, 0.2, 0.38), 0.005, 0.8, Color(1, 0.75, 0.85), 0.55],
		[12.0, Color(0.02, 0.08, 0.18), Color(0.1, 0.3, 0.45), 0.0035, 1.2, Color(0.85, 0.95, 1), 0.5],
		[14.0, Color(0.01, 0.02, 0.09), Color(0.06, 0.12, 0.3), 0.0012, 1.5, Color(1, 0.97, 0.9), 0.4],
	]
	var a: Array = keys[0]; var b: Array = keys[keys.size() - 1]
	for i in keys.size() - 1:
		if t >= keys[i][0] and t <= keys[i + 1][0]:
			a = keys[i]; b = keys[i + 1]; break
	var u := clampf((t - a[0]) / maxf(b[0] - a[0], 0.001), 0.0, 1.0)
	var top_c: Color = a[1].lerp(b[1], u)
	var hor_c: Color = a[2].lerp(b[2], u)
	sky_mat.set_shader_parameter("top", top_c)
	sky_mat.set_shader_parameter("horizon", hor_c)
	env.fog_density = lerpf(a[3], b[3], u)
	env.fog_light_color = hor_c
	sun.light_energy = lerpf(a[4], b[4], u) * 0.72
	sun.light_color = a[5].lerp(b[5], u)
	env.ambient_light_energy = lerpf(a[6], b[6], u) * 0.55
	env.ambient_light_color = hor_c.lerp(Color.WHITE, 0.35)

func _ready() -> void:
	rng.seed = 20261219
	for arg in OS.get_cmdline_user_args():
		if arg.begins_with("--frames="): capture_dir = arg.trim_prefix("--frames=")
		if arg.begins_with("--total="): total_frames = int(arg.trim_prefix("--total="))
		if arg.begins_with("--t0="): t0 = float(arg.trim_prefix("--t0="))
		if arg.begins_with("--fps="): FPS = float(arg.trim_prefix("--fps="))
		if arg == "--noshadow": no_shadow = true
		if arg == "--noparticles": no_particles = true
		if arg == "--stills": stills_mode = true; warmup = 14; total_frames = 0
	cam = Camera3D.new(); cam.fov = 62.0; cam.far = 900.0; cam.near = 0.1
	add_child(cam); cam.current = true
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-48, -32, 0)
	sun.shadow_enabled = not no_shadow
	sun.directional_shadow_max_distance = 170.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	add_child(sun)
	env = Environment.new()
	var sky := Sky.new()
	var sky_sh := Shader.new()
	sky_sh.code = "shader_type sky; uniform vec4 top : source_color; uniform vec4 horizon : source_color; void sky(){ float h = clamp(EYEDIR.y*1.6+0.12, 0.0, 1.0); COLOR = mix(horizon.rgb, top.rgb, pow(h,0.75)); }"
	sky_mat = ShaderMaterial.new(); sky_mat.shader = sky_sh
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
	env.tonemap_mode = Environment.TONE_MAPPER_ACES
	env.glow_enabled = false  # llvmpipe software GL: glow blur passes cost seconds/frame; emissive+ACES carry the look
	env.glow_intensity = 0.55
	env.fog_enabled = true
	env.fog_sky_affect = 0.35
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.18
	env.adjustment_brightness = 0.94
	env.adjustment_contrast = 1.06
	var we := WorldEnvironment.new(); we.environment = env; add_child(we)
	build_space(); build_island(); build_city(); build_head(); build_molecule(); build_loop()
	# HUD
	var layer := CanvasLayer.new(); add_child(layer)
	hud = Label.new(); hud.position = Vector2(14, 10)
	hud.add_theme_font_size_override("font_size", 17)
	hud.add_theme_color_override("font_color", Color(1, 1, 1, 0.92))
	hud.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85))
	hud.add_theme_constant_override("shadow_offset_x", 2); hud.add_theme_constant_override("shadow_offset_y", 2)
	layer.add_child(hud)
	title = Label.new(); title.position = Vector2(14, get_viewport().get_visible_rect().size.y - 48)
	title.add_theme_font_size_override("font_size", 27)
	title.add_theme_color_override("font_color", Color(1, 0.96, 0.85))
	title.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.9))
	title.add_theme_constant_override("shadow_offset_x", 2); title.add_theme_constant_override("shadow_offset_y", 2)
	layer.add_child(title)
	last_ms = Time.get_ticks_msec()
	print("WAVE4B_READY sectors=", sectors.size())

func _process(_delta: float) -> void:
	if busy or done: return
	busy = true
	var now := Time.get_ticks_msec()
	if frame_i > warmup: frame_ms.append(now - last_ms)
	last_ms = now
	var t := t0 + frame_i / FPS
	if frame_i < warmup:
		t = [1.0, 4.6, 6.4, 8.2, 11.0, 12.6, 13.8][frame_i % 7]
	var s := sample_path(minf(t, DURATION))
	cam.position = s[1]
	cam.look_at(s[2], Vector3.UP)
	title.text = s[3]
	update_env(minf(t, DURATION))
	update_streaming()
	# weather + life
	if rain: rain.emitting = t > 5.9 and t < 7.4
	if clouds_root: clouds_root.position.x = sin(t * 0.05) * 6.0
	for i in electron_rings.size():
		electron_rings[i].rotate_object_local(Vector3.UP, 0.021 + i * 0.008)
	for i in thought_bubbles.size():
		thought_bubbles[i].position.y += sin(t * 1.4 + i * 1.3) * 0.006
		thought_bubbles[i].rotate_y(0.004)
	if not ball_launched and t >= 8.55:
		ball_launched = true
		ball.apply_central_impulse(Vector3(0, 2.5, -46.0) * ball.mass * 0.55)
	var active_names: Array = []
	for sec in sectors:
		if sec.active: active_names.append(sec.name)
	var avg := 0.0
	if frame_ms.size() > 0:
		var tail: Array = frame_ms.slice(maxi(0, frame_ms.size() - 24))
		for v in tail: avg += v
		avg /= tail.size()
	hud.text = "wave4B • %s • LOD %d • inst %d • %.1f ms/frame (llvmpipe)" % [
		"+".join(active_names), lod_tier, active_instances, avg]
	if capture_dir != "" and ((frame_i >= warmup and not stills_mode) or (stills_mode and frame_i >= 7)):
		await RenderingServer.frame_post_draw
		var img := get_viewport().get_texture().get_image()
		if stills_mode:
			img.save_png("%s/still_t%.1f.png" % [capture_dir, t])
		else:
			img.save_png("%s/frame_%04d.png" % [capture_dir, frame_i - warmup])
	frame_i += 1
	if frame_i == warmup:
		frame_ms.clear(); last_ms = Time.get_ticks_msec()
	busy = false
	if frame_i >= total_frames + warmup:
		done = true
		var sorted := frame_ms.duplicate(); sorted.sort()
		var mean := 0.0
		for v in frame_ms: mean += v
		mean /= maxf(frame_ms.size(), 1)
		var p95: float = sorted[int(sorted.size() * 0.95)] if sorted.size() > 0 else 0.0
		print("WAVE4B_METRICS frames=%d mean_ms=%.2f p95_ms=%.1f max_ms=%s renderer=Godot4.5.1-Compatibility-Mesa-llvmpipe" % [
			frame_i, mean, p95, str(sorted[sorted.size() - 1]) if sorted.size() > 0 else "0"])
		if capture_dir != "":
			var f := FileAccess.open(capture_dir + "/metrics.json", FileAccess.WRITE)
			f.store_string(JSON.stringify({"frames": frame_i, "mean_ms": mean, "p95_ms": p95,
				"max_ms": sorted[sorted.size() - 1] if sorted.size() > 0 else 0,
				"renderer": "Godot 4.5.1 Compatibility / Mesa llvmpipe (software GL, this VM)",
				"resolution": "%dx%d" % [get_viewport().get_visible_rect().size.x, get_viewport().get_visible_rect().size.y], "fps_capture": FPS}, "\t"))
			f.close()
		get_tree().quit()
