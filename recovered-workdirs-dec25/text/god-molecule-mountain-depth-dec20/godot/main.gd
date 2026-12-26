extends Node3D
# God Molecule mountain-depth fix Dec 20: real 3D terrain/mountains far
# background (never covering Mars foreground), triplanar dual-scale PBR
# ground (CC0 Poly Haven grass_path_3 / forrest_ground_01 4K, held
# rocky_terrain_03), real CC0 fern_02 + grass_medium_01 instanced plants,
# violet water, rain, birds far, colorful atmosphere restored above the
# before plate. Mars exact performance composited in front afterwards.
var frames_total := 206
var frame := 0
var rng := RandomNumberGenerator.new()
var cam: Camera3D
var birds: Array = []
var rain_mm: MultiMesh
var rain_data: Array = []
var H: PackedFloat32Array
var HN := 240
var water_mat: ShaderMaterial

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--frames="):
			frames_total = int(a.trim_prefix("--frames="))
	rng.seed = 7771
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var sm := ProceduralSkyMaterial.new()
	sm.sky_top_color = Color(0.20, 0.13, 0.55)
	sm.sky_horizon_color = Color(0.95, 0.52, 0.70)
	sm.sky_curve = 0.16
	sm.sky_energy_multiplier = 1.35
	sm.ground_bottom_color = Color(0.16, 0.10, 0.30)
	sm.ground_horizon_color = Color(0.78, 0.50, 0.72)
	sm.ground_curve = 0.10
	sm.sun_angle_max = 22.0
	sm.sun_curve = 0.05
	sky.sky_material = sm
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.75
	env.fog_enabled = true
	env.fog_light_color = Color(0.80, 0.58, 0.82)
	env.fog_light_energy = 0.9
	env.fog_density = 0.0016
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.adjustment_enabled = true
	env.adjustment_brightness = 1.04
	env.adjustment_contrast = 1.10
	env.adjustment_saturation = 1.32
	env.glow_enabled = false
	env.glow_intensity = 0.55
	env.glow_strength = 0.9
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-46, -132, 0)
	sun.light_energy = 1.65
	sun.light_color = Color(1.0, 0.80, 0.66)
	sun.shadow_enabled = false
	sun.directional_shadow_max_distance = 420.0
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-58, 38, 0)
	fill.light_energy = 0.38
	fill.light_color = Color(0.60, 0.58, 1.0)
	add_child(fill)
	cam = Camera3D.new()
	cam.fov = 52.0
	cam.far = 1600.0
	add_child(cam)
	make_terrain()
	make_water()
	make_plants()
	make_rocks_crystals()
	make_birds()
	make_rain()
	apply_frame(0.0)

func height_at(x: float, ydepth: float) -> float:
	var fx = clamp((x + 340.0) / 680.0 * (HN - 1), 0.0, HN - 1.001)
	var fy = clamp((ydepth + 50.0) / 530.0 * (HN - 1), 0.0, HN - 1.001)
	var ix = int(fx); var iy = int(fy)
	var tx = fx - ix; var ty = fy - iy
	return H[iy * HN + ix] * (1 - tx) * (1 - ty) + H[iy * HN + ix + 1] * tx * (1 - ty) \
		+ H[(iy + 1) * HN + ix] * (1 - tx) * ty + H[(iy + 1) * HN + ix + 1] * tx * ty

const TERRAIN_SHADER = """
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
uniform sampler2D grass_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D forest_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
uniform sampler2D rock_tex : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 wpos;
varying vec3 wnorm;
void vertex() {
	wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wnorm = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}
float hash21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), u.x),
		mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), u.x), u.y);
}
vec3 tri(sampler2D t, vec3 p, vec3 n, float s) {
	vec3 w = pow(abs(n), vec3(4.0));
	w /= (w.x + w.y + w.z);
	vec3 cx = texture(t, p.zy * s).rgb;
	vec3 cy = texture(t, p.xz * s).rgb;
	vec3 cz = texture(t, p.xy * s).rgb;
	return cx * w.x + cy * w.y + cz * w.z;
}
vec3 dual(sampler2D t, vec3 p, vec3 n, float s) {
	float m = vnoise(p.xz * 0.016) * 0.65 + vnoise(p.xz * 0.11) * 0.35;
	vec3 a = tri(t, p, n, s);
	vec3 b = tri(t, p + vec3(37.0, 0.0, 26.0), n, s * 0.117);
	return mix(a, b, clamp(m, 0.0, 1.0));
}
void fragment() {
	vec3 n = normalize(wnorm);
	float mm = vnoise(wpos.xz * 0.016) * 0.65 + vnoise(wpos.xz * 0.11) * 0.35;
	vec3 grass = mix(texture(grass_tex, wpos.xz * 0.42).rgb,
		texture(grass_tex, (wpos.xz + vec2(37.0, 26.0)) * 0.049).rgb, mm) * vec3(0.80, 0.98, 0.70);
	vec3 forest = mix(texture(forest_tex, wpos.xz * 0.30).rgb,
		texture(forest_tex, (wpos.xz + vec2(37.0, 26.0)) * 0.035).rgb, mm) * vec3(0.92, 0.88, 0.98);
	vec3 rock = dual(rock_tex, wpos, n, 0.055) * vec3(0.80, 0.76, 0.95);
	vec3 col = mix(grass, forest, smoothstep(2.0, 26.0, wpos.y));
	col = mix(col, rock, smoothstep(0.86, 0.55, n.y));
	float snow = smoothstep(52.0, 78.0, wpos.y) * smoothstep(0.35, 0.72, n.y);
	col = mix(col, vec3(0.93, 0.95, 1.0), snow);
	float detail = 0.88 + 0.24 * vnoise(wpos.xz * 2.6);
	ALBEDO = col * detail;
	ROUGHNESS = 0.92;
	SPECULAR = 0.28;
}
"""

func make_terrain() -> void:
	var f := FileAccess.open("res://heightfield.bin", FileAccess.READ)
	HN = f.get_32()
	var nv = HN * HN
	var verts := PackedVector3Array(); verts.resize(nv)
	var fv = f.get_buffer(nv * 12).to_float32_array()
	for i in range(nv):
		verts[i] = Vector3(fv[i * 3], fv[i * 3 + 1], fv[i * 3 + 2])
	var norms := PackedVector3Array(); norms.resize(nv)
	var fn = f.get_buffer(nv * 12).to_float32_array()
	for i in range(nv):
		norms[i] = Vector3(fn[i * 3], fn[i * 3 + 1], fn[i * 3 + 2])
	var ntri = (HN - 1) * (HN - 1) * 6
	var idx = f.get_buffer(ntri * 4).to_int32_array()
	H = f.get_buffer(nv * 4).to_float32_array()
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = norms
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mi := MeshInstance3D.new()
	mi.mesh = mesh
	var sh := Shader.new(); sh.code = TERRAIN_SHADER
	var m := ShaderMaterial.new(); m.shader = sh
	m.set_shader_parameter("grass_tex", load("res://textures/grass.jpg"))
	m.set_shader_parameter("forest_tex", load("res://textures/forest.jpg"))
	m.set_shader_parameter("rock_tex", load("res://textures/rock.jpg"))
	mi.material_override = m
	add_child(mi)
	print("TERRAIN verts ", nv, " tris ", ntri / 3)

const WATER_SHADER = """
shader_type spatial;
render_mode diffuse_burley, specular_schlick_ggx;
varying vec3 wpos;
void vertex() { wpos = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz; }
float hash21(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float vnoise(vec2 p) {
	vec2 i = floor(p); vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash21(i), hash21(i + vec2(1, 0)), u.x),
		mix(hash21(i + vec2(0, 1)), hash21(i + vec2(1, 1)), u.x), u.y);
}
void fragment() {
	float w1 = vnoise(wpos.xz * 0.55 + vec2(TIME * 0.55, TIME * 0.34));
	float w2 = vnoise(wpos.xz * 1.7 - vec2(TIME * 0.8, TIME * 0.2));
	vec3 col = mix(vec3(0.13, 0.08, 0.36), vec3(0.42, 0.22, 0.72), w1 * 0.7 + w2 * 0.3);
	ALBEDO = col;
	ROUGHNESS = 0.07;
	SPECULAR = 1.0;
	METALLIC = 0.25;
	EMISSION = vec3(0.10, 0.05, 0.22) * w2;
}
"""

func make_water() -> void:
	var pm := PlaneMesh.new()
	pm.size = Vector2(900, 300)
	var mi := MeshInstance3D.new()
	mi.mesh = pm
	mi.position = Vector3(0, 0.35, -40)
	var sh := Shader.new(); sh.code = WATER_SHADER
	water_mat = ShaderMaterial.new(); water_mat.shader = sh
	mi.material_override = water_mat
	add_child(mi)

func load_gltf_meshes(path: String) -> Array:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err = doc.append_from_file(path, state)
	if err != OK:
		push_error("gltf fail " + path + " " + str(err))
		return []
	var scene = doc.generate_scene(state)
	var out: Array = []
	var stack: Array = [scene]
	while not stack.is_empty():
		var n = stack.pop_back()
		if n is MeshInstance3D:
			out.append(n)
		for c in n.get_children():
			stack.append(c)
	return out

func scatter_mm(mesh: Mesh, mats: Array, count: int, smin: float, smax: float,
		yrange: Vector2, xmax: float, zmin: float, zmax: float) -> int:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.mesh = mesh
	var xforms: Array = []
	var tries := 0
	while xforms.size() < count and tries < count * 40:
		tries += 1
		var x = rng.randf_range(-xmax, xmax)
		var yd = rng.randf_range(yrange.x, yrange.y)
		var z = height_at(x, yd)
		if z < zmin or z > zmax:
			continue
		var s = rng.randf_range(smin, smax)
		var basis = Basis(Vector3.UP, rng.randf_range(0, TAU)).scaled(
			Vector3(s, s * rng.randf_range(0.85, 1.2), s))
		xforms.append(Transform3D(basis, Vector3(x, z - 0.05, -yd)))
	mm.instance_count = xforms.size()
	for k in range(xforms.size()):
		mm.set_instance_transform(k, xforms[k])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	if mats.size() > 0 and mats[0] != null:
		mmi.material_override = mats[0]
	add_child(mmi)
	return xforms.size()

func make_plants() -> void:
	var total := 0
	for slug in ["grass_medium_01", "fern_02"]:
		var nodes = load_gltf_meshes("res://models/%s/%s_2k.gltf" % [slug, slug])
		print(slug, " mesh nodes ", nodes.size())
		var per = 22 if slug == "grass_medium_01" else 12
		for n in nodes:
			var mesh: Mesh = n.mesh
			var mats: Array = []
			for si in range(mesh.get_surface_count()):
				var mt = mesh.surface_get_material(si)
				if mt is StandardMaterial3D:
					mt = mt.duplicate()
					mt.cull_mode = BaseMaterial3D.CULL_DISABLED
					mt.alpha_scissor_threshold = 0.42
					mt.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
				mats.append(mt)
			total += scatter_mm(mesh, mats, per, 0.9, 1.9, Vector2(6, 200), 215, 0.6, 34.0)
	print("PLANTS instanced ", total)

func make_rocks_crystals() -> void:
	var rock_mesh := SphereMesh.new()
	rock_mesh.radius = 1.0; rock_mesh.height = 1.7
	rock_mesh.radial_segments = 14; rock_mesh.rings = 9
	var rm := StandardMaterial3D.new()
	rm.albedo_texture = load("res://textures/rock.jpg")
	rm.uv1_scale = Vector3(2.2, 2.2, 2.2)
	rm.roughness = 0.95
	rm.albedo_color = Color(0.82, 0.80, 0.96)
	print("ROCKS ", scatter_mm(rock_mesh, [rm], 130, 0.7, 3.4, Vector2(4, 270), 265, -0.5, 60.0))
	var cry := PrismMesh.new()
	cry.size = Vector3(0.8, 2.8, 0.8)
	var cm := StandardMaterial3D.new()
	cm.albedo_color = Color(0.85, 0.38, 0.98)
	cm.roughness = 0.15
	cm.emission_enabled = true
	cm.emission = Color(0.62, 0.20, 0.95)
	cm.emission_energy_multiplier = 0.85
	print("CRYSTALS ", scatter_mm(cry, [cm], 110, 0.8, 2.8, Vector2(14, 210), 235, 0.6, 40.0))

func make_birds() -> void:
	var bm := StandardMaterial3D.new()
	bm.albedo_color = Color(0.06, 0.05, 0.11)
	bm.cull_mode = BaseMaterial3D.CULL_DISABLED
	for i in range(16):
		var arrays := []
		arrays.resize(Mesh.ARRAY_MAX)
		arrays[Mesh.ARRAY_VERTEX] = PackedVector3Array([
			Vector3(0, 0, -0.9), Vector3(-1.6, 0, 0.45),
			Vector3(0, 0.14, 0.25), Vector3(1.6, 0, 0.45)])
		arrays[Mesh.ARRAY_INDEX] = PackedInt32Array([0, 1, 2, 0, 2, 3])
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.material_override = bm
		mi.scale = Vector3.ONE * 1.9
		add_child(mi)
		birds.append(mi)

func make_rain() -> void:
	var bm := BoxMesh.new()
	bm.size = Vector3(0.035, 2.4, 0.035)
	var m := StandardMaterial3D.new()
	m.albedo_color = Color(0.75, 0.85, 1.0, 0.34)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.emission_enabled = true
	m.emission = Color(0.5, 0.65, 1.0)
	m.emission_energy_multiplier = 0.5
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	rain_mm = MultiMesh.new()
	rain_mm.transform_format = MultiMesh.TRANSFORM_3D
	rain_mm.mesh = bm
	rain_mm.instance_count = 320
	for i in range(320):
		rain_data.append(Vector3(rng.randf_range(-95, 95), rng.randf_range(0, 58),
			rng.randf_range(-95, 45)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = rain_mm
	mmi.material_override = m
	add_child(mmi)

func apply_frame(t: float) -> void:
	var u = clamp(t / 17.1667, 0.0, 1.0)
	cam.position = Vector3(-16 + 34 * u, 15.5 + 4.5 * sin(u * PI), 62 - 26 * u)
	cam.look_at(Vector3(6 - 14 * u, 26 + 10 * u, -230), Vector3.UP)
	for i in range(birds.size()):
		var ph = i * 0.7
		birds[i].position = Vector3(-195 + t * 27 + 14 * sin(ph),
			98 + 9 * sin(ph + t * 0.23), -(305 + 26 * sin(ph * 2 + t * 0.11)))
		birds[i].rotation = Vector3(0.55 * sin(t * 7 + ph), 0, -0.12)
	for i in range(rain_data.size()):
		var p: Vector3 = rain_data[i]
		var y = fmod(p.y - t * 34.0, 58.0)
		if y < 0: y += 58.0
		var x = p.x + fmod(t * 4.0, 12.0) - 6.0
		var basis = Basis(Vector3.FORWARD, 0.14)
		rain_mm.set_instance_transform(i, Transform3D(basis, Vector3(x, y, p.z)))

func _process(_delta: float) -> void:
	frame += 1
	apply_frame(frame / 12.0)
	if frame >= frames_total:
		get_tree().quit()
