extends Node3D
# God Molecule world quality wave Dec 23 2026 — So Real systems pull.
# Fresh clean build. Systems wired (non-model, owner order):
#  HDRI CC0 sky + reflections, full-PBR ground + grime macro variation,
#  scanned CC0 prop density, compositor-style grade, falling leaves +
#  gust drift, passing-cloud sun dimming, ground-clamp scatter gates.
# Planet colors: DEFAULT regular at startup; noncanonical cartoony is
# opt-in key C only. Kevin approved rig + Mars floating head (+ double
# head feature) unchanged. House/waiter untouched, Ep1 untouched.
# 0 GTA/NMS files held/used/claimed. FFT ocean NOT executed (no Vulkan).

var presets: Array = []
var colors_reg: Dictionary = {}
var planet_idx := 0
var noncanonical := false
var after_mode := true
var upgrade_mode := true
var universe_idx := -1
var upgrade_root: Node3D
var atmo_root: Node3D
var birds: Array = []
var motes: Array = []
var mists: Array = []
var shafts: Array = []
var precip: CPUParticles3D
var grazers: Array = []
var dragonflies: Array = []
var butterflies: Array = []
var beetles: Array = []
var npcs: Array = []
var lod_visible := {}
var extra_prop_counts := {}
var universes: Array = []
var t := 0.0
var sun: DirectionalLight3D
var sun_base := 1.15
var env: Environment
var sky_mat: ShaderMaterial
var ground_mat: ShaderMaterial
var water_mat: ShaderMaterial
var hud: Label
var camera: Camera3D
var props_root: Node3D
var leaves: Array = []
var tree_mats: Array = []
var prop_counts := {}
var tree_counts := {"near": 0, "mid": 0, "far": 0}
var prop_tris := 0
var tree_tris := 0
var prop_min_clearance := 1e9
var leaves_landed := 0
var rng := RandomNumberGenerator.new()
var creatures: Node3D
var fauna_mode := 1  # 0 = Lane E procedural fauna (before), 1 = real models (after)
var moon: DirectionalLight3D
var tod := 0.32  # time of day 0..1, 0.32 = morning; N cycles, movie sweeps
var atmo_science := {}
var out_dir := ""

func height_at(x: float, z: float) -> float:
	var d := sqrt(x * x + z * z)
	var hill := 7.0 * exp(-d * d / 5200.0)
	var roll := 1.6 * sin(x * 0.045 + 1.7) * cos(z * 0.05 - 0.6) \
		+ 0.8 * sin(x * 0.11) * sin(z * 0.09 + 2.0)
	var shore := -6.0 * smoothstep(70.0, 125.0, d)
	return hill + roll * clamp(1.0 - d / 110.0, 0.15, 1.0) + shore + 1.2

func slope_at(x: float, z: float) -> float:
	var e := 1.5
	var dx := height_at(x + e, z) - height_at(x - e, z)
	var dz := height_at(x, z + e) - height_at(x, z - e)
	return sqrt(dx * dx + dz * dz) / (2.0 * e)

func _ready() -> void:
	rng.seed = 20261223
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--out="):
			out_dir = a.trim_prefix("--out=")
	universes = JSON.parse_string(FileAccess.get_file_as_string("res://universes.json"))
	presets = JSON.parse_string(FileAccess.get_file_as_string("res://planet_presets.json"))
	colors_reg = JSON.parse_string(FileAccess.get_file_as_string("res://planet_colors_registry.json"))
	_build_world()
	apply_planet(0)
	if "--universes" in OS.get_cmdline_user_args():
		await _run_universes()
	elif "--shots" in OS.get_cmdline_user_args():
		await _run_shots()
	elif "--movie" in OS.get_cmdline_user_args():
		await _run_movie()

func _build_world() -> void:
	# --- environment / sky (HDRI after, flat procedural before) ---
	env = Environment.new()
	var sky := Sky.new()
	sky_mat = ShaderMaterial.new()
	sky_mat.shader = load("res://sky_hdri.gdshader")
	sky_mat.set_shader_parameter("pano", load("res://assets/sky_hdri_2k.hdr"))
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.set("fog_enabled", false)  # fog mint-washed sky+ground on Compatibility; atmosphere via sky/fog color only
	env.set("fog_mode", 0)  # exponential, not depth (depth fog mint-washed sky+ground)
	env.set("fog_sky_affect", 0.0)
	env.set("fog_density", 0.0012)
	var we := WorldEnvironment.new()
	we.environment = env
	add_child(we)
	# --- sun ---
	sun = DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, -38, 0)
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 170.0
	add_child(sun)
	# --- ground heightfield ---
	var ground := MeshInstance3D.new()
	ground.mesh = _ground_mesh()
	ground_mat = ShaderMaterial.new()
	ground_mat.shader = load("res://ground.gdshader")
	ground_mat.set_shader_parameter("grass_alb", load("res://assets/grass_ground_diff_1k.jpg"))
	ground_mat.set_shader_parameter("grass_nor", load("res://assets/grass_ground_nor_gl_1k.jpg"))
	ground_mat.set_shader_parameter("rock_alb", load("res://assets/rock_face_03_diff_1k.jpg"))
	ground_mat.set_shader_parameter("rock_nor", load("res://assets/rock_face_03_nor_gl_1k.jpg"))
	ground_mat.set_shader_parameter("grass_rough", load("res://assets/grass_ground_rough_1k.jpg"))
	ground.material_override = ground_mat
	add_child(ground)
	# --- water ---
	var water := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(700, 700)
	pm.subdivide_width = 96
	pm.subdivide_depth = 96
	water.mesh = pm
	water.position.y = 0.15
	water_mat = ShaderMaterial.new()
	water_mat.shader = load("res://water.gdshader")
	water.material_override = water_mat
	add_child(water)
	# --- forest: 544 trees, clustered LOD scatter (v2 standard kept) ---
	_scatter_trees()
	# --- scanned CC0 props (So Real density system) ---
	props_root = Node3D.new()
	add_child(props_root)
	_scatter_props()
	# --- Kevin approved rig + Mars floating head + double-head feature ---
	var kevin: Node3D = load("res://assets/kevin_dec.glb").instantiate()
	kevin.scale = Vector3.ONE * 2.3
	kevin.position = Vector3(0, height_at(0, 0) + 0.001, 0)
	kevin.rotation_degrees.y = 155
	add_child(kevin)
	var mars: Node3D = load("res://assets/mars_dec.glb").instantiate()
	mars.scale = Vector3.ONE * 3.4
	mars.position = Vector3(11, height_at(11, -12) + 7.0, -12)
	mars.rotation_degrees.y = -18
	add_child(mars)
	var mars2: Node3D = load("res://assets/mars_dec.glb").instantiate()
	mars2.scale = Vector3.ONE * 7.5
	mars2.position = Vector3(-34, height_at(-34, -58) + 16.0, -58)
	mars2.rotation_degrees.y = -8
	add_child(mars2)
	# --- falling leaves (So Real living ambience) ---
	upgrade_root = Node3D.new()
	add_child(upgrade_root)
	_scatter_props_extra()
	atmo_root = Node3D.new()
	add_child(atmo_root)
	_build_atmosphere()
	_build_fauna()
	creatures = load("res://creatures.gd").new()
	creatures.height_fn = Callable(self, "height_at")
	add_child(creatures)
	creatures.build()
	moon = DirectionalLight3D.new()
	moon.rotation_degrees = Vector3(-38, 142, 0)
	moon.light_color = Color(0.72, 0.82, 1.0)
	moon.light_energy = 0.0
	moon.shadow_enabled = false
	add_child(moon)
	_build_npcs()
	_build_occluders()
	_build_leaves()
	# --- camera + HUD ---
	camera = Camera3D.new()
	camera.fov = 55
	add_child(camera)
	_place_camera(0.0)
	var layer := CanvasLayer.new()
	hud = Label.new()
	hud.position = Vector2(14, 10)
	hud.add_theme_font_size_override("font_size", 19)
	hud.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.85))
	hud.add_theme_constant_override("shadow_offset_x", 2)
	hud.add_theme_constant_override("shadow_offset_y", 2)
	layer.add_child(hud)
	add_child(layer)

func _ground_mesh() -> ArrayMesh:
	var n := 128
	var size := 280.0
	var verts := PackedVector3Array()
	var normals := PackedVector3Array()
	var uvs := PackedVector2Array()
	var tangents := PackedFloat32Array()
	var idx := PackedInt32Array()
	for j in n + 1:
		for i in n + 1:
			var x := -size / 2.0 + size * float(i) / n
			var z := -size / 2.0 + size * float(j) / n
			verts.append(Vector3(x, height_at(x, z), z))
			var e := 1.2
			var dx := height_at(x + e, z) - height_at(x - e, z)
			var dz := height_at(x, z + e) - height_at(x, z - e)
			normals.append(Vector3(-dx, 2.0 * e, -dz).normalized())
			uvs.append(Vector2(x, z) * 0.22)
			var nrm := Vector3(-dx, 2.0 * e, -dz).normalized()
			var tan := (Vector3.RIGHT - nrm * nrm.dot(Vector3.RIGHT)).normalized()
			tangents.append_array([tan.x, tan.y, tan.z, 1.0])
	for j in n:
		for i in n:
			var a := j * (n + 1) + i
			idx.append_array([a, a + 1, a + n + 1, a + 1, a + n + 2, a + n + 1])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_NORMAL] = normals
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_TANGENT] = tangents
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	return mesh

func _parts_of(path: String) -> Array:
	# [(mesh, relative_transform)] for every MeshInstance3D in a GLB.
	var root: Node = load(path).instantiate()
	var parts := []
	_walk_parts(root, Transform3D.IDENTITY, parts)
	root.free()
	return parts

func _walk_parts(node: Node, xf: Transform3D, parts: Array) -> void:
	var local := xf
	if node is Node3D:
		local = xf * (node as Node3D).transform
	if node is MeshInstance3D:
		parts.append([(node as MeshInstance3D).mesh, local])
	for c in node.get_children():
		_walk_parts(c, local, parts)

func _multimesh(parts: Array, transforms: Array, parent: Node, collect_mats := false, cast := true) -> int:
	var tris := 0
	for part in parts:
		var mesh: Mesh = part[0]
		var rel: Transform3D = part[1]
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = mesh
		mm.instance_count = transforms.size()
		for i in transforms.size():
			mm.set_instance_transform(i, transforms[i] * rel)
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_ON if cast else GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		parent.add_child(mmi)
		for s in mesh.get_surface_count():
			tris += mesh.surface_get_arrays(s)[Mesh.ARRAY_INDEX].size() / 3 * transforms.size() \
				if mesh.surface_get_arrays(s)[Mesh.ARRAY_INDEX] != null else 0
			if collect_mats:
				var m := mesh.surface_get_material(s)
				if m is StandardMaterial3D and m not in tree_mats:
					tree_mats.append(m)
	return tris

func _scatter_points(count: int, r_min: float, r_max: float, max_slope: float,
		min_h: float, cluster_n: int) -> Array:
	var centers := []
	for i in cluster_n:
		var a := rng.randf() * TAU
		var r := rng.randf_range(r_min, r_max)
		centers.append(Vector2(cos(a) * r, sin(a) * r))
	var pts := []
	var guard := 0
	while pts.size() < count and guard < count * 60:
		guard += 1
		var c: Vector2 = centers[rng.randi() % centers.size()]
		var p := c + Vector2(rng.randfn(0, 9), rng.randfn(0, 9))
		var d := p.length()
		if d < r_min or d > r_max:
			continue
		if height_at(p.x, p.y) < min_h or slope_at(p.x, p.y) > max_slope:
			continue
		pts.append(p)
	return pts

func _xf(p: Vector2, s: float, sink := 0.15) -> Transform3D:
	var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s)
	return Transform3D(basis, Vector3(p.x, height_at(p.x, p.y) - sink, p.y))

func _scatter_trees() -> void:
	var lod_defs = [
		["res://assets/island_tree_02/tree_lod0.glb", 34, "near", 11.0, 55.0],
		["res://assets/island_tree_02/tree_lod1.glb", 170, "mid", 18.0, 95.0],
		["res://assets/island_tree_02/tree_lod2.glb", 340, "far", 45.0, 125.0],
	]
	for def in lod_defs:
		var pts := _scatter_points(def[1], def[3], def[4], 0.85, 0.8, 26)
		var xfs := []
		for p in pts:
			xfs.append(_xf(p, rng.randf_range(0.85, 1.35)))
		tree_counts[def[2]] = pts.size()
		tree_tris += _multimesh(_parts_of(def[0]), xfs, self, true)

func _scatter_props() -> void:
	# Ground-clamp + slope/height rejection + Kevin clearing clearance
	# (So Real ground-controller lesson: gate to the DRAWN surface).
	var defs = [
		["fern_02", "res://assets/fern_02_dec.glb", 90, 1.4, 2.2],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 120, 4.0, 6.5],
		["rock_moss_set_01", "res://assets/rock_moss_set_01_dec.glb", 45, 0.55, 1.15],
		["dead_tree_trunk_02", "res://assets/dead_tree_trunk_02_dec.glb", 8, 0.9, 1.3],
	]
	for def in defs:
		var pts := _scatter_points(def[2], 6.5, 80.0, 0.7, 0.9, 20)
		var xfs := []
		for p in pts:
			prop_min_clearance = min(prop_min_clearance, p.length())
			xfs.append(_xf(p, rng.randf_range(def[3], def[4]), 0.08))
		prop_counts[def[0]] = pts.size()
		prop_tris += _multimesh(_parts_of(def[1]), xfs, props_root, false, def[0] in ["rock_moss_set_01", "dead_tree_trunk_02"])


func _scatter_props_extra() -> void:
	# Lane E flora density on top of approved 263: +180 scanned CC0 props.
	var defs = [
		["fern_02", "res://assets/fern_02_dec.glb", 70, 1.2, 2.0],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 90, 3.4, 5.8],
		["rock_moss_set_01", "res://assets/rock_moss_set_01_dec.glb", 20, 0.45, 0.95],
	]
	for def in defs:
		var pts := _scatter_points(def[2], 7.5, 88.0, 0.72, 0.9, 24)
		var xfs := []
		for p in pts:
			xfs.append(_xf(p, rng.randf_range(def[3], def[4]), 0.08))
		extra_prop_counts[def[0]] = pts.size()
		_multimesh(_parts_of(def[1]), xfs, upgrade_root, false, def[0] == "rock_moss_set_01")

func _build_atmosphere() -> void:
	# God-ray shafts: additive soft cones slanted with the sun, grounded
	# at the forest edge. Compatibility renderer has no volumetric fog,
	# so shafts + mist + exponential fog carry the volume honestly.
	var shaft_shader: Shader = load("res://shaft.gdshader")
	for i in 8:
		var mi := MeshInstance3D.new()
		var cm := CylinderMesh.new()
		cm.top_radius = 0.55
		cm.bottom_radius = 2.1
		cm.height = 30.0
		cm.radial_segments = 20
		mi.mesh = cm
		var m := ShaderMaterial.new()
		m.shader = shaft_shader
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := rng.randf() * TAU
		var r := rng.randf_range(13.0, 42.0)
		var px := cos(a) * r
		var pz := sin(a) * r - 8.0
		mi.position = Vector3(px, height_at(px, pz) + 12.5, pz)
		mi.rotation_degrees = Vector3(-24, 0, 34)
		atmo_root.add_child(mi)
		shafts.append(m)
	# Drifting mist layers: radial-falloff discs (no square edges visible),
	# grounded over shore and low forest, slow wind drift.
	var mist_shader: Shader = load("res://mist.gdshader")
	for i in 16:
		var mi := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		var sz := rng.randf_range(22.0, 44.0)
		pm.size = Vector2(sz, sz)
		mi.mesh = pm
		var m := ShaderMaterial.new()
		m.shader = mist_shader
		m.set_shader_parameter("phase", rng.randf() * TAU)
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := rng.randf() * TAU
		var r := rng.randf_range(16.0, 78.0)
		var px := cos(a) * r
		var pz := sin(a) * r
		mi.position = Vector3(px, max(height_at(px, pz), 0.2) + rng.randf_range(1.0, 3.2), pz)
		atmo_root.add_child(mi)
		mists.append({"node": mi, "mat": m, "speed": rng.randf_range(0.25, 0.7)})
	# Precipitation / airborne particles per planet (rain, dust, crystal
	# dust, ash, snow) from the physics registry precip_type.
	precip = CPUParticles3D.new()
	precip.amount = 800
	precip.lifetime = 2.6
	precip.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	precip.emission_box_extents = Vector3(42, 14, 42)
	precip.position = Vector3(0, 20, -6)
	precip.direction = Vector3(0.18, -1, 0.05)
	precip.spread = 7.0
	precip.initial_velocity_min = 7.0
	precip.initial_velocity_max = 11.0
	precip.gravity = Vector3(0, -6, 0)
	atmo_root.add_child(precip)
	# Birds: boid-lite orbiting flock, wings flap at registry bird_flap_hz,
	# facing == velocity. Dark silhouettes against sky.
	var wing_mat := StandardMaterial3D.new()
	wing_mat.albedo_color = Color(0.08, 0.09, 0.13)
	wing_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	wing_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in 18:
		var bird := Node3D.new()
		for side in [-1.0, 1.0]:
			var verts := PackedVector3Array([Vector3(0, 0, 0.16), Vector3(side * 0.95, 0, -0.08), Vector3(0, 0, -0.30)])
			var arrays := []
			arrays.resize(Mesh.ARRAY_MAX)
			arrays[Mesh.ARRAY_VERTEX] = verts
			var mesh := ArrayMesh.new()
			mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
			mesh.surface_set_material(0, wing_mat)
			var w := MeshInstance3D.new()
			w.mesh = mesh
			w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			bird.add_child(w)
		var body := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.13
		sm.height = 0.26
		sm.radial_segments = 10
		sm.rings = 6
		body.mesh = sm
		body.scale = Vector3(0.8, 0.8, 2.4)
		body.material_override = wing_mat
		body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		bird.add_child(body)
		atmo_root.add_child(bird)
		birds.append({"node": bird, "r": rng.randf_range(24.0, 58.0),
			"h": rng.randf_range(15.0, 30.0), "phase": rng.randf() * TAU,
			"speed": rng.randf_range(0.055, 0.10), "dir": 1.0 if i % 5 else -1.0})
	# Pollen / firefly motes in the clearing light.
	var mote_mat := StandardMaterial3D.new()
	mote_mat.albedo_color = Color(1.0, 0.92, 0.62)
	mote_mat.emission_enabled = true
	mote_mat.emission = Color(1.0, 0.85, 0.45)
	mote_mat.emission_energy_multiplier = 1.6
	mote_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in 90:
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.045
		sm.height = 0.09
		sm.radial_segments = 6
		sm.rings = 4
		mi.mesh = sm
		mi.material_override = mote_mat
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		atmo_root.add_child(mi)
		var px := rng.randf_range(-24, 24)
		var pz := rng.randf_range(-30, 14)
		motes.append({"node": mi, "base": Vector3(px, height_at(px, pz) + rng.randf_range(0.6, 5.5), pz),
			"phase": rng.randf() * TAU})

func _advance_atmo(dt: float) -> void:
	if atmo_root:
		atmo_root.visible = upgrade_mode
	# After mode: real-model fauna replaces Lane E procedural birds/
	# grazers/bugs (kept only as the before baseline). NPCs/motes/
	# mist/shafts/precip stay.
	var legacy_on := fauna_mode == 0
	for b in birds: (b["node"] as Node3D).visible = legacy_on
	for g in grazers: (g["node"] as Node3D).visible = legacy_on
	for d in dragonflies: (d["node"] as Node3D).visible = legacy_on
	for b in butterflies: (b["node"] as Node3D).visible = legacy_on
	for b in beetles: (b["node"] as Node3D).visible = legacy_on
	if upgrade_root:
		upgrade_root.visible = upgrade_mode
	if not upgrade_mode:
		return
	var flap: float = presets[planet_idx]["bird_flap_hz"]
	for b in birds:
		var ang: float = b["phase"] + t * b["speed"] * b["dir"] * TAU * 0.16
		var pos := Vector3(cos(ang) * b["r"], b["h"] + sin(t * 0.7 + b["phase"]) * 1.6, sin(ang) * b["r"] - 10.0)
		var vel := Vector3(-sin(ang) * b["dir"], 0.06 * cos(t * 0.7 + b["phase"]), cos(ang) * b["dir"])
		var node: Node3D = b["node"]
		node.position = pos
		node.look_at(pos + vel, Vector3.UP)
		var flap_a := sin(t * flap * TAU + b["phase"] * 3.0) * 0.75
		(node.get_child(0) as Node3D).rotation.z = flap_a
		(node.get_child(1) as Node3D).rotation.z = -flap_a
	for mo in motes:
		var base: Vector3 = mo["base"]
		(mo["node"] as Node3D).position = base + Vector3(
			sin(t * 0.6 + mo["phase"]) * 1.4, sin(t * 0.9 + mo["phase"] * 2.0) * 0.45,
			cos(t * 0.5 + mo["phase"]) * 1.4)
	for ms in mists:
		var node: Node3D = ms["node"]
		node.position.x += ms["speed"] * dt
		if node.position.x > 95.0:
			node.position.x = -95.0


func _mat(c: Color, rough := 0.85, emis := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	if emis > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emis
	return m

func _ball(parent: Node, pos: Vector3, scl: Vector3, mat: Material) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var sm := SphereMesh.new()
	sm.radius = 0.5
	sm.height = 1.0
	sm.radial_segments = 20
	sm.rings = 12
	mi.mesh = sm
	mi.position = pos
	mi.scale = scl
	mi.material_override = mat
	parent.add_child(mi)
	return mi

func _build_fauna() -> void:
	# Grazing herd: grounded quadrupeds, wander + graze head-bob, stride
	# from registry fauna_stride_hz. Background fauna, not characters.
	var hide := _mat(Color(0.45, 0.33, 0.22))
	var hide2 := _mat(Color(0.34, 0.28, 0.24))
	var dark := _mat(Color(0.16, 0.13, 0.11))
	for i in 12:
		var g := Node3D.new()
		var m: Material = hide if i % 2 == 0 else hide2
		_ball(g, Vector3(0, 1.05, 0), Vector3(0.95, 0.85, 1.7), m)
		var head := Node3D.new()
		head.position = Vector3(0, 1.35, -0.95)
		g.add_child(head)
		_ball(head, Vector3(0, 0, -0.25), Vector3(0.42, 0.45, 0.62), m)
		_ball(head, Vector3(-0.16, 0.12, -0.1), Vector3(0.10, 0.10, 0.10), dark)
		_ball(head, Vector3(0.16, 0.12, -0.1), Vector3(0.10, 0.10, 0.10), dark)
		for sx in [-0.30, 0.30]:
			for sz in [-0.55, 0.55]:
				var leg := MeshInstance3D.new()
				var cm := CylinderMesh.new()
				cm.top_radius = 0.13
				cm.bottom_radius = 0.10
				cm.height = 0.95
				leg.mesh = cm
				leg.position = Vector3(sx, 0.48, sz)
				leg.material_override = m
				g.add_child(leg)
		var tail := MeshInstance3D.new()
		var tm := CylinderMesh.new()
		tm.top_radius = 0.04
		tm.bottom_radius = 0.02
		tm.height = 0.8
		tail.mesh = tm
		tail.position = Vector3(0, 1.15, 0.9)
		tail.rotation_degrees.x = 28
		tail.material_override = dark
		g.add_child(tail)
		var a := rng.randf() * TAU
		var r := rng.randf_range(17.0, 46.0)
		g.position = Vector3(cos(a) * r, 0, sin(a) * r - 6.0)
		g.scale = Vector3.ONE * rng.randf_range(0.85, 1.25)
		atmo_root.add_child(g)
		grazers.append({"node": g, "head": head, "phase": rng.randf() * TAU,
			"heading": rng.randf() * TAU, "home": g.position})
	# Dragonflies over shore and clearing: darting hover, 4 clear wings.
	var wing_m := _mat(Color(0.85, 0.95, 1.0, 0.35), 0.2)
	wing_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	wing_m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var df_body := _mat(Color(0.10, 0.45, 0.55), 0.35, 0.25)
	for i in 24:
		var d := Node3D.new()
		_ball(d, Vector3.ZERO, Vector3(0.07, 0.07, 0.55), df_body)
		_ball(d, Vector3(0, 0.02, -0.30), Vector3(0.13, 0.11, 0.13), df_body)
		var wings := []
		for sx in [-1.0, 1.0]:
			for sz in [-0.08, 0.10]:
				var w := MeshInstance3D.new()
				var pm := PlaneMesh.new()
				pm.size = Vector2(0.55, 0.14)
				w.mesh = pm
				w.position = Vector3(sx * 0.30, 0.05, sz)
				w.material_override = wing_m
				w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				d.add_child(w)
				wings.append(w)
		atmo_root.add_child(d)
		var a := rng.randf() * TAU
		var r := rng.randf_range(10.0, 55.0)
		dragonflies.append({"node": d, "wings": wings,
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 8.0), "phase": rng.randf() * TAU})
	# Butterflies: two wing planes flapping, flower-height wander.
	var bf_cols = [Color(0.95, 0.55, 0.15), Color(0.55, 0.35, 0.95), Color(0.95, 0.85, 0.25), Color(0.35, 0.75, 0.95)]
	for i in 30:
		var b := Node3D.new()
		_ball(b, Vector3.ZERO, Vector3(0.05, 0.05, 0.30), dark)
		var wm := _mat(bf_cols[i % 4], 0.6, 0.15)
		wm.cull_mode = BaseMaterial3D.CULL_DISABLED
		var wings := []
		for sx in [-1.0, 1.0]:
			var w := MeshInstance3D.new()
			var pm := PlaneMesh.new()
			pm.size = Vector2(0.42, 0.34)
			w.mesh = pm
			w.position = Vector3(sx * 0.22, 0.03, 0)
			w.material_override = wm
			w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			b.add_child(w)
			wings.append(w)
		atmo_root.add_child(b)
		var a := rng.randf() * TAU
		var r := rng.randf_range(8.0, 40.0)
		butterflies.append({"node": b, "wings": wings,
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "phase": rng.randf() * TAU})
	# Beetles: glossy ground crawlers, grounded, leg-scuttle bob.
	var beetle_m := _mat(Color(0.12, 0.10, 0.16), 0.25)
	for i in 20:
		var b := Node3D.new()
		_ball(b, Vector3(0, 0.10, 0), Vector3(0.22, 0.16, 0.34), beetle_m)
		_ball(b, Vector3(0, 0.10, -0.24), Vector3(0.13, 0.11, 0.13), beetle_m)
		atmo_root.add_child(b)
		var a := rng.randf() * TAU
		var r := rng.randf_range(9.0, 38.0)
		beetles.append({"node": b, "phase": rng.randf() * TAU, "heading": rng.randf() * TAU,
			"pos": Vector3(cos(a) * r, 0, sin(a) * r - 6.0)})

func _plaque(parent: Node, text: String, pos: Vector3) -> void:
	var l := Label3D.new()
	l.text = text
	l.font_size = 64
	l.pixel_size = 0.0035
	l.modulate = Color(1.0, 0.96, 0.86)
	l.outline_size = 10
	l.outline_modulate = Color(0.12, 0.08, 0.05)
	l.billboard = BaseMaterial3D.BILLBOARD_ENABLED
	l.position = pos
	parent.add_child(l)

func _build_npcs() -> void:
	# Background side inhabitants ONLY, in the living-house / vulture
	# waiter / desert sandwich style language: living objects and aliens
	# with a duty printed on them. Main characters are owner-made; none
	# invented here. All grounded, bob/sway idle, LOD distance culled.
	var defs = [
		["Rain Carrier", "I CARRY RAIN", Vector3(-12.5, 0, -12)],
		["Lantern Keeper", "I KEEP THE DARK SMALL", Vector3(13.5, 0, -15)],
		["Door Tender", "I OPEN FOR WHO KNOCKS", Vector3(-15, 0, 1)],
		["Bell Cousin", "I RING WHEN READY", Vector3(15.5, 0, -1)],
	]
	for i in defs.size():
		var n := Node3D.new()
		var pos: Vector3 = defs[i][2]
		n.position = Vector3(pos.x, height_at(pos.x, pos.z), pos.z)
		n.look_at(Vector3(0, n.position.y + 1.4, -4), Vector3.UP)
		if i == 0:
			var glass := _mat(Color(0.35, 0.65, 0.95, 0.72), 0.15)
			glass.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
			_ball(n, Vector3(0, 1.25, 0), Vector3(0.85, 1.35, 0.85), glass)
			_ball(n, Vector3(0, 2.15, 0), Vector3(0.28, 0.55, 0.28), glass)
			_ball(n, Vector3(-0.20, 1.55, -0.38), Vector3(0.11, 0.14, 0.08), _mat(Color(0.05, 0.08, 0.14)))
			_ball(n, Vector3(0.20, 1.55, -0.38), Vector3(0.11, 0.14, 0.08), _mat(Color(0.05, 0.08, 0.14)))
			var cap := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.12
			cm.bottom_radius = 1.25
			cm.height = 0.42
			cap.mesh = cm
			cap.position = Vector3(0, 2.55, 0)
			cap.material_override = _mat(Color(0.75, 0.25, 0.30))
			n.add_child(cap)
			_ball(n, Vector3(0.85, 0.45, -0.2), Vector3(0.42, 0.55, 0.42), _mat(Color(0.45, 0.48, 0.52), 0.4))
		elif i == 1:
			_ball(n, Vector3(0, 1.30, 0), Vector3(0.95, 1.15, 0.95), _mat(Color(1.0, 0.72, 0.30), 0.5, 1.15))
			_ball(n, Vector3(-0.22, 1.45, -0.44), Vector3(0.12, 0.16, 0.08), _mat(Color(0.20, 0.10, 0.04)))
			_ball(n, Vector3(0.22, 1.45, -0.44), Vector3(0.12, 0.16, 0.08), _mat(Color(0.20, 0.10, 0.04)))
			var cap := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.30
			cm.bottom_radius = 0.85
			cm.height = 0.5
			cap.mesh = cm
			cap.position = Vector3(0, 2.15, 0)
			cap.material_override = _mat(Color(0.25, 0.22, 0.28), 0.5)
			n.add_child(cap)
			for sx in [-0.30, 0.30]:
				_ball(n, Vector3(sx, 0.22, 0), Vector3(0.16, 0.45, 0.16), _mat(Color(0.25, 0.22, 0.28)))
			var glow := OmniLight3D.new()
			glow.light_color = Color(1.0, 0.72, 0.35)
			glow.light_energy = 1.4
			glow.omni_range = 9.0
			glow.position = Vector3(0, 1.4, 0)
			n.add_child(glow)
		elif i == 2:
			var door := MeshInstance3D.new()
			var bm := BoxMesh.new()
			bm.size = Vector3(1.25, 2.5, 0.22)
			door.mesh = bm
			door.position = Vector3(0, 1.45, 0)
			door.material_override = _mat(Color(0.42, 0.26, 0.15))
			n.add_child(door)
			_ball(n, Vector3(0, 1.95, -0.16), Vector3(0.34, 0.40, 0.16), _mat(Color(0.96, 0.94, 0.90)))
			_ball(n, Vector3(0, 1.95, -0.28), Vector3(0.15, 0.18, 0.08), _mat(Color(0.08, 0.06, 0.10)))
			_ball(n, Vector3(0.42, 1.25, -0.22), Vector3(0.13, 0.13, 0.13), _mat(Color(0.85, 0.68, 0.25), 0.3))
			for sx in [-0.38, 0.38]:
				_ball(n, Vector3(sx, 0.14, 0), Vector3(0.20, 0.28, 0.30), _mat(Color(0.30, 0.20, 0.13)))
		else:
			_ball(n, Vector3(0, 0.95, 0), Vector3(1.15, 1.0, 1.15), _mat(Color(0.82, 0.70, 0.32), 0.28))
			_ball(n, Vector3(0, 1.62, 0), Vector3(0.30, 0.30, 0.30), _mat(Color(0.75, 0.20, 0.22), 0.4))
			_ball(n, Vector3(-0.24, 1.05, -0.52), Vector3(0.12, 0.15, 0.08), _mat(Color(0.10, 0.08, 0.05)))
			_ball(n, Vector3(0.24, 1.05, -0.52), Vector3(0.12, 0.15, 0.08), _mat(Color(0.10, 0.08, 0.05)))
			var base := MeshInstance3D.new()
			var cm := CylinderMesh.new()
			cm.top_radius = 0.95
			cm.bottom_radius = 1.05
			cm.height = 0.22
			base.mesh = cm
			base.position = Vector3(0, 0.30, 0)
			base.material_override = _mat(Color(0.35, 0.30, 0.26), 0.45)
			n.add_child(base)
			for sx in [-0.42, 0.42]:
				_ball(n, Vector3(sx, 0.12, 0), Vector3(0.17, 0.24, 0.26), _mat(Color(0.30, 0.25, 0.20)))
		n.scale = Vector3.ONE * 1.35
		_plaque(n, defs[i][1], Vector3(0, 0.62 if i != 2 else 0.55, -0.75))
		atmo_root.add_child(n)
		npcs.append({"node": n, "name": defs[i][0], "duty": defs[i][1],
			"phase": rng.randf() * TAU, "base_y": n.position.y})

func _build_occluders() -> void:
	# Occlusion culling: box occluders inside the central hill and far
	# forest ring so off-screen/behind-hill instances can be culled by
	# the renderer. Measured in telemetry, no pop-in claim without proof.
	for spec in [[Vector3(0, 2, -30), Vector3(46, 9, 26)], [Vector3(-52, 4, -52), Vector3(30, 14, 30)],
			[Vector3(52, 4, -52), Vector3(30, 14, 30)]]:
		var occ := OccluderInstance3D.new()
		var box := BoxOccluder3D.new()
		box.size = spec[1]
		occ.occluder = box
		occ.position = spec[0]
		add_child(occ)

func _advance_fauna(dt: float) -> void:
	if not upgrade_mode:
		return
	var stride: float = presets[planet_idx]["fauna_stride_hz"]
	for g in grazers:
		var node: Node3D = g["node"]
		g["heading"] += sin(t * 0.11 + g["phase"]) * 0.12 * dt
		var dir := Vector3(sin(g["heading"]), 0, cos(g["heading"]))
		var to_home: Vector3 = g["home"] - node.position
		to_home.y = 0
		if to_home.length() > 16.0:
			dir = to_home.normalized()
			g["heading"] = atan2(dir.x, dir.z)
		var grazing := sin(t * 0.23 + g["phase"] * 2.0) > 0.25
		if not grazing:
			node.position += dir * 0.55 * dt
		node.position.y = height_at(node.position.x, node.position.z)
		node.rotation.y = g["heading"] + PI
		(g["head"] as Node3D).rotation.x = lerpf((g["head"] as Node3D).rotation.x,
			0.85 if grazing else 0.08 + sin(t * stride * TAU + g["phase"]) * 0.05, 0.04)
	for d in dragonflies:
		var base: Vector3 = d["base"]
		var node: Node3D = d["node"]
		node.position = base + Vector3(sin(t * 1.7 + d["phase"]) * 3.2,
			max(height_at(base.x, base.z), 0.3) + 1.1 + sin(t * 3.1 + d["phase"] * 2.0) * 0.45,
			cos(t * 1.3 + d["phase"]) * 3.2)
		node.rotation.y = t * 1.7 + d["phase"]
		for wi in d["wings"].size():
			(d["wings"][wi] as Node3D).rotation.z = sin(t * 42.0 + d["phase"]) * 0.55 * (1.0 if wi % 2 == 0 else -1.0)
	for b in butterflies:
		var base: Vector3 = b["base"]
		var node: Node3D = b["node"]
		node.position = base + Vector3(sin(t * 0.55 + b["phase"]) * 4.5,
			height_at(base.x, base.z) + 1.0 + sin(t * 1.9 + b["phase"] * 3.0) * 0.5,
			cos(t * 0.42 + b["phase"]) * 4.5)
		node.rotation.y = sin(t * 0.55 + b["phase"]) * 1.2
		var flap := sin(t * 11.0 + b["phase"] * 4.0) * 0.95
		(b["wings"][0] as Node3D).rotation.z = flap
		(b["wings"][1] as Node3D).rotation.z = -flap
	for b in beetles:
		b["heading"] += sin(t * 0.8 + b["phase"]) * 0.5 * dt
		var dir := Vector3(sin(b["heading"]), 0, cos(b["heading"]))
		b["pos"] += dir * 0.35 * dt
		if (b["pos"] as Vector3).length() > 46.0:
			b["heading"] += PI
		var node: Node3D = b["node"]
		node.position = Vector3(b["pos"].x, height_at(b["pos"].x, b["pos"].z) + 0.02 + abs(sin(t * 14.0 + b["phase"])) * 0.015, b["pos"].z)
		node.rotation.y = b["heading"] + PI
	for n in npcs:
		var node: Node3D = n["node"]
		node.position.y = n["base_y"] + abs(sin(t * 1.6 + n["phase"])) * 0.07
		node.rotation.z = sin(t * 1.1 + n["phase"]) * 0.025
	# LOD distance culling, measured: small fauna/bugs culled far,
	# grazers/NPCs mid, birds far. Counts land in telemetry.
	if fauna_mode == 1:
		# legacy LOD counts not applicable; creatures telemetry carries LOD
		for n in npcs:
			(n["node"] as Node3D).visible = camera.global_position.distance_to((n["node"] as Node3D).position) < 120.0 if camera else true
		return
	lod_visible = {"grazers": 0, "dragonflies": 0, "butterflies": 0, "beetles": 0, "npcs": 0, "birds": 0, "motes": 0}
	var cam := camera.global_position if camera else Vector3.ZERO
	for g in grazers:
		var v: bool = cam.distance_to((g["node"] as Node3D).position) < 130.0
		(g["node"] as Node3D).visible = v
		lod_visible["grazers"] += 1 if v else 0
	for d in dragonflies:
		var v: bool = cam.distance_to((d["node"] as Node3D).position) < 70.0
		(d["node"] as Node3D).visible = v
		lod_visible["dragonflies"] += 1 if v else 0
	for b in butterflies:
		var v: bool = cam.distance_to((b["node"] as Node3D).position) < 70.0
		(b["node"] as Node3D).visible = v
		lod_visible["butterflies"] += 1 if v else 0
	for b in beetles:
		var v: bool = cam.distance_to((b["node"] as Node3D).position) < 55.0
		(b["node"] as Node3D).visible = v
		lod_visible["beetles"] += 1 if v else 0
	for n in npcs:
		var v: bool = cam.distance_to((n["node"] as Node3D).position) < 120.0
		(n["node"] as Node3D).visible = v
		lod_visible["npcs"] += 1 if v else 0
	for b in birds:
		var v: bool = cam.distance_to((b["node"] as Node3D).position) < 220.0
		(b["node"] as Node3D).visible = v
		lod_visible["birds"] += 1 if v else 0
	for mo in motes:
		var v: bool = cam.distance_to((mo["node"] as Node3D).position) < 80.0
		(mo["node"] as Node3D).visible = v
		lod_visible["motes"] += 1 if v else 0

func _build_leaves() -> void:
	var verts := PackedVector3Array([Vector3(0, 0.16, 0), Vector3(0.11, 0, 0),
		Vector3(0, -0.16, 0), Vector3(-0.11, 0, 0)])
	var idx := PackedInt32Array([0, 1, 2, 0, 2, 3])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.45, 0.55, 0.18)
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mesh.surface_set_material(0, mat)
	for i in 36:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mi)
		leaves.append({"node": mi, "pos": _leaf_spawn(), "phase": rng.randf() * TAU,
			"fall": rng.randf_range(0.55, 1.0)})

func _leaf_spawn() -> Vector3:
	var x := rng.randf_range(-26, 26)
	var z := rng.randf_range(-30, 16)
	return Vector3(x, height_at(x, z) + rng.randf_range(3.5, 9.0), z)

func _advance(dt: float) -> void:
	t += dt
	var wind: float = presets[planet_idx]["wind_ms"]
	for leaf in leaves:
		var p: Vector3 = leaf["pos"]
		p.y -= leaf["fall"] * dt
		p.x += (wind * 0.22 + sin(t * 2.1 + leaf["phase"]) * 0.7) * dt
		p.z += cos(t * 1.7 + leaf["phase"]) * 0.5 * dt
		var ground_y := height_at(p.x, p.z) + 0.05
		if p.y <= ground_y:
			leaves_landed += 1
			p = _leaf_spawn()
		leaf["pos"] = p
		var node: MeshInstance3D = leaf["node"]
		node.visible = after_mode
		node.position = p
		node.rotation = Vector3(t * 1.9 + leaf["phase"], t * 1.3, leaf["phase"])
	# passing-cloud sun dimming (after only; before = constant sun)
	var dim := 1.0
	if after_mode:
		dim = 0.84 + 0.16 * (0.5 + 0.5 * sin(t * 0.45))
	_apply_day_night(dim)
	_advance_atmo(dt)
	_advance_fauna(dt)
	if creatures:
		creatures.visible = upgrade_mode and fauna_mode == 1
		if creatures.visible:
			creatures.advance(dt, camera.global_position if camera else Vector3.ZERO)

func _apply_day_night(cloud_dim: float) -> void:
	# Sun/moon orbit from tod; moonlight is a real second directional
	# light (blue, low energy), sky shader gets sun/moon dirs + day
	# factor for Rayleigh/Mie scattering and the moon disc.
	var ang := (tod - 0.25) * TAU  # sunrise 0.25, noon 0.5, sunset 0.75
	var sun_dir := Vector3(cos(ang) * 0.62, sin(ang), -0.45).normalized()
	var day := clampf(sun_dir.y * 2.6 + 0.25, 0.0, 1.0)
	if fauna_mode == 0:
		day = 1.0
		sun_dir = Vector3(0.62, 0.72, -0.45).normalized()
	sun.rotation_degrees = Vector3(rad_to_deg(asin(clamp(-sun_dir.y, -1.0, 1.0))) - 90.0 + 52.0, -38.0 - (tod - 0.32) * 160.0, 0) if fauna_mode == 1 else Vector3(-52, -38, 0)
	sun.light_energy = sun_base * cloud_dim * clamp(day, 0.04, 1.0)
	sun.light_color = _col(presets[planet_idx]["palette"]["sun"]).lerp(Color(1.0, 0.45, 0.22), clamp(1.0 - day, 0.0, 0.85) if fauna_mode == 1 else 0.0)
	var moon_dir := Vector3(-sun_dir.x, maxf(0.25, -sun_dir.y + 0.55), 0.45).normalized()
	moon.light_energy = 0.42 * (1.0 - day) if fauna_mode == 1 else 0.0
	moon.rotation_degrees = Vector3(-38.0 - (1.0 - day) * 18.0, 142.0, 0)
	sky_mat.set_shader_parameter("sun_dir", sun_dir)
	sky_mat.set_shader_parameter("moon_dir", moon_dir)
	sky_mat.set_shader_parameter("day_factor", day)
	water_mat.set_shader_parameter("sun_dir", sun_dir)
	water_mat.set_shader_parameter("moon_dir", moon_dir)
	water_mat.set_shader_parameter("day_factor", day)
	env.ambient_light_energy = lerpf(0.10, 0.25, day) if fauna_mode == 1 else 0.25
	env.tonemap_exposure = (lerpf(0.82, 1.04, day) if upgrade_mode else 1.12) if after_mode else 1.0

func _atmosphere_science(p: Dictionary) -> Dictionary:
	# Rayleigh scattering from composition (relative cross-sections:
	# N2 1.0, O2 0.85, Ar 0.9, CO2 2.5, CH4 2.2, SO2 4.0, H2O 0.9,
	# He 0.03), Mie from humidity/aerosol load, scale height RT/(mu g).
	var sigma := {"N2": 1.0, "O2": 0.85, "Ar": 0.9, "CO2": 2.5, "CH4": 2.2, "SO2": 4.0, "H2O": 0.9, "He": 0.03}
	var mu_gas := {"N2": 28.0, "O2": 32.0, "Ar": 40.0, "CO2": 44.0, "CH4": 16.0, "SO2": 64.0, "H2O": 18.0, "He": 4.0}
	var ray := 0.0
	var mu := 0.0
	for gas in p["atmosphere"]:
		var frac: float = p["atmosphere"][gas]
		ray += frac * sigma.get(gas, 1.0)
		mu += frac * mu_gas.get(gas, 29.0)
	ray *= p["pressure_kpa"] / 101.325
	var mie: float = clamp(0.25 + p["humidity"] * 1.4 + p["precip_rate_mm_h"] * 0.08, 0.2, 2.4)
	var scale_h: float = 8.314 * (p["temperature_c"] + 273.15) / (mu / 1000.0 * p["gravity_ms2"]) / 1000.0
	return {"rayleigh_beta_rel": ray, "mie_beta_rel": mie, "mean_molar_mass": mu,
		"scale_height_km": scale_h, "pressure_kpa": p["pressure_kpa"],
		"composition": p["atmosphere"]}

func _process(delta: float) -> void:
	_advance(min(delta, 0.05))
	# playable: keys 1-6 planets, C noncanonical toggle, WASD/QE fly
	for i in 6:
		if Input.is_key_pressed(KEY_1 + i) and planet_idx != i:
			apply_planet(i)
	if Input.is_action_just_pressed("ui_accept"):
		pass
	var speed := 14.0 * (3.0 if Input.is_key_pressed(KEY_SHIFT) else 1.0)
	var move := Vector3.ZERO
	if Input.is_key_pressed(KEY_W): move -= camera.global_transform.basis.z
	if Input.is_key_pressed(KEY_S): move += camera.global_transform.basis.z
	if Input.is_key_pressed(KEY_A): move -= camera.global_transform.basis.x
	if Input.is_key_pressed(KEY_D): move += camera.global_transform.basis.x
	if Input.is_key_pressed(KEY_E): move += Vector3.UP
	if Input.is_key_pressed(KEY_Q): move -= Vector3.UP
	camera.position += move * speed * delta

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and event.keycode == KEY_C:
		noncanonical = not noncanonical
		apply_planet(planet_idx)
	if event is InputEventKey and event.pressed and event.keycode == KEY_N:
		tod = fmod(tod + 0.125, 1.0)
		_update_hud()
	if event is InputEventKey and event.pressed and event.keycode == KEY_F:
		fauna_mode = 1 - fauna_mode
		apply_planet(planet_idx)

func _col(arr: Array) -> Color:
	return Color(arr[0], arr[1], arr[2])

func apply_planet(idx: int) -> void:
	planet_idx = idx
	var p: Dictionary = presets[idx]
	var pal: Dictionary = p["palette"]
	sun_base = pal["sun_energy"] * 1.65
	sun.light_color = _col(pal["sun"])
	var gp := _col(pal["grass"])
	var grass_tint := Color(1, 1, 1).lerp(gp * 2.2, 0.38) * 1.12
	var sky_tint := Color(1, 1, 1)
	var fog_c := _col(pal["fog"])
	var water_deep := _col(pal["water_deep"])
	var water_shallow := _col(pal["water_shallow"])
	var flora := Color(1, 1, 1)
	if noncanonical:
		var cp: Dictionary = colors_reg["planets"][idx]["palette"]
		grass_tint = Color.html(cp["ground"]) * 1.15
		sky_tint = Color.html(cp["sky_zenith"]) * 1.6
		fog_c = Color.html(cp["atmosphere_fog"])
		water_deep = Color.html(cp["water"]) * 0.55
		water_shallow = Color.html(cp["water"])
		flora = Color.html(cp["flora"]) * 1.7
	else:
		# regular per-planet sky tint: gentle, sky stays a real sky
		sky_tint = _col(pal["sky_top"]).lerp(Color(1, 1, 1), 0.72) * 1.12
		flora = _col(pal["canopy"]).lerp(Color(1, 1, 1), 0.62) * 1.25
	sky_mat.set_shader_parameter("tint", sky_tint)
	sky_mat.set_shader_parameter("energy", 0.85 if after_mode else 0.0)
	ground_mat.set_shader_parameter("grass_tint", grass_tint)
	ground_mat.set_shader_parameter("rock_tint", Color(0.95, 0.92, 0.88))
	ground_mat.set_shader_parameter("flat_mode", 0.0 if after_mode else 1.0)
	ground_mat.set_shader_parameter("grime_amt", 1.0 if after_mode else 0.0)
	water_mat.set_shader_parameter("deep", water_deep)
	water_mat.set_shader_parameter("shallow", water_shallow)
	water_mat.set_shader_parameter("sky_tint", _col(pal["sky_top"]) * 0.9)
	water_mat.set_shader_parameter("amp", clamp(p["wave_hs_m"] * 0.28 * sqrt(9.81 / p["gravity_ms2"]), 0.08, 0.62))
	water_mat.set_shader_parameter("whitecap", p["whitecap_fraction"])
	water_mat.set_shader_parameter("flat_mode", 0.0 if after_mode else 1.0)
	for m in tree_mats:
		(m as StandardMaterial3D).albedo_color = flora
	env.set("fog_light_color", fog_c)
	env.set("fog_density", clamp(p["fog_extinction_per_m"] * 0.20, 0.0003, 0.0022))
	# grade (So Real v15 compositor method): filmic + saturation/contrast
	env.adjustment_enabled = after_mode
	env.adjustment_saturation = 1.40 if upgrade_mode else 1.22
	env.adjustment_contrast = 1.06
	env.adjustment_brightness = 1.03
	env.glow_enabled = after_mode
	env.set("glow_intensity", 0.35)
	env.tonemap_exposure = (1.04 if upgrade_mode else 1.12) if after_mode else 1.0
	props_root.visible = after_mode
	if not after_mode:
		# before baseline: flat procedural-style sky via tinted solid
		sky_mat.set_shader_parameter("tint", _col(pal["sky_top"]) * 2.2)
		sky_mat.set_shader_parameter("energy", 0.0)
		env.background_mode = Environment.BG_COLOR
		env.background_color = _col(pal["sky_horizon"]).lerp(_col(pal["sky_top"]), 0.45)
		env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
		env.ambient_light_color = _col(pal["sky_horizon"])
		env.ambient_light_energy = 0.45
	else:
		env.background_mode = Environment.BG_SKY
		env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
		env.ambient_light_energy = 0.25

	# --- Lane E upgrade layer (off = approved Dec23 SoReal base exactly) ---
	var up := 1.0 if upgrade_mode else 0.0
	env.set("fog_enabled", upgrade_mode)
	env.set("fog_mode", 0)
	env.set("fog_sky_affect", 0.0)
	env.set("fog_light_energy", 0.85)
	env.set("fog_sun_scatter", 0.55)
	env.set("fog_density", clamp(p["fog_extinction_per_m"] * 0.10, 0.00025, 0.0019) if upgrade_mode else 0.0)
	sky_mat.set_shader_parameter("upgrade_amt", up)
	sky_mat.set_shader_parameter("horizon_color", fog_c)
	sky_mat.set_shader_parameter("sun_color", _col(pal["sun"]))
	ground_mat.set_shader_parameter("upgrade_amt", up)
	water_mat.set_shader_parameter("upgrade_amt", up)
	water_mat.set_shader_parameter("foam_color", Color(0.96, 0.99, 1.0))
	for m in shafts:
		(m as ShaderMaterial).set_shader_parameter("tint", _col(pal["sun"]))
		(m as ShaderMaterial).set_shader_parameter("intensity", 0.045)
	for ms in mists:
		(ms["mat"] as ShaderMaterial).set_shader_parameter("tint", fog_c.lerp(Color(1, 1, 1), 0.45))
		(ms["mat"] as ShaderMaterial).set_shader_parameter("intensity", clamp(0.045 + p["fog_extinction_per_m"] * 7.0, 0.045, 0.14))
	# precip character from registry
	var ptype: String = p["precip_type"]
	var pcol := _col(pal["particle"])
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(pcol.r, pcol.g, pcol.b, 0.55)
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if ptype == "rain":
		var bm := BoxMesh.new()
		bm.size = Vector3(0.018, 0.42, 0.018)
		bm.material = pmat
		precip.mesh = bm
		precip.amount = 900
		precip.initial_velocity_min = 13.0
		precip.initial_velocity_max = 17.0
		precip.gravity = Vector3(0, -9.8 * p["g_rel"], 0)
	elif ptype == "snow" or ptype == "crystal_dust":
		var sm := SphereMesh.new()
		sm.radius = 0.05
		sm.height = 0.10
		sm.radial_segments = 6
		sm.rings = 4
		sm.material = pmat
		precip.mesh = sm
		precip.amount = 700
		precip.initial_velocity_min = 1.2
		precip.initial_velocity_max = 2.4
		precip.gravity = Vector3(0, -0.7, 0)
	else:
		var sm2 := SphereMesh.new()
		sm2.radius = 0.035
		sm2.height = 0.07
		sm2.radial_segments = 6
		sm2.rings = 4
		sm2.material = pmat
		precip.mesh = sm2
		precip.amount = 650
		precip.initial_velocity_min = 2.0
		precip.initial_velocity_max = 4.0
		precip.gravity = Vector3(0, -1.4, 0)
	precip.emitting = upgrade_mode
	atmo_science = _atmosphere_science(p)
	sky_mat.set_shader_parameter("rayleigh_beta", atmo_science["rayleigh_beta_rel"])
	sky_mat.set_shader_parameter("mie_beta", atmo_science["mie_beta_rel"])
	water_mat.set_shader_parameter("wave_speed", clamp(p["wave_phase_speed_ms"] / 8.0, 0.5, 2.2))
	water_mat.set_shader_parameter("wind_ms", p["wind_ms"])
	if creatures:
		creatures.apply_planet(idx, p)
	if universe_idx >= 0:
		_apply_universe(universes[universe_idx])
	_update_hud()

func _apply_universe(u: Dictionary) -> void:
	sky_mat.set_shader_parameter("tint", Color.html(u["sky_tint"]) * float(u["sky_energy"]))
	sky_mat.set_shader_parameter("horizon_color", Color.html(u["fog"]))
	ground_mat.set_shader_parameter("grass_tint", Color.html(u["ground_tint"]))
	water_mat.set_shader_parameter("deep", Color.html(u["water_deep"]))
	water_mat.set_shader_parameter("shallow", Color.html(u["water_shallow"]))
	sun.light_color = Color.html(u["sun"])
	sun_base = float(u["sun_energy"])
	env.set("fog_light_color", Color.html(u["fog"]))
	env.set("fog_density", float(u["fog_density"]))
	env.adjustment_saturation = float(u["saturation"])
	env.tonemap_exposure = float(u["exposure"])
	for m in shafts:
		(m as ShaderMaterial).set_shader_parameter("intensity", float(u["shaft"]))
		(m as ShaderMaterial).set_shader_parameter("tint", Color.html(u["sun"]))
	for ms in mists:
		(ms["mat"] as ShaderMaterial).set_shader_parameter("intensity", float(u["mist"]))
		(ms["mat"] as ShaderMaterial).set_shader_parameter("tint", Color.html(u["fog"]).lerp(Color(1,1,1), 0.3))
	precip.amount = int(u["precip_amount"])
	hud.text = "God Molecule DRAFT universe: %s (seed %d)\n%s\nDraft not canon until owner approves. Mars floating head + double-head feature." % [u["name"], int(u["seed"]), u["tagline"]]

func _update_hud() -> void:
	if universe_idx >= 0:
		return
	var p: Dictionary = presets[planet_idx]
	var mode := "NONCANONICAL cartoony (key C)" if noncanonical else "DEFAULT regular"
	var wave := ("AFTER real-model flora/fauna + Spore composites" if fauna_mode == 1 else "BEFORE LaneE procedural fauna") if upgrade_mode else "BEFORE approved Dec23 SoReal base"
	hud.text = "God Molecule — %d %s (%s)\n%.2fg wind %.1f m/s %s %.1f mm/h waves %.2f m\nKevin approved rig + Mars floating head + double-head feature\nplanet colors %s ... key C toggles\n%s ... keys 1-6 planets, N time-of-day %.2f, F before/after fauna, WASD/QE fly" % [
		planet_idx + 1, p["name"], p["biome"], p["g_rel"], p["wind_ms"],
		p["precip_type"], p["precip_rate_mm_h"], p["wave_hs_m"], mode, wave, tod]

func _place_camera(angle: float) -> void:
	var r := 33.0
	var cx := sin(angle) * r
	var cz := cos(angle) * r
	camera.position = Vector3(cx, height_at(cx, cz) + 15.0, cz)
	camera.look_at(Vector3(2, height_at(0, 0) + 3.0, -6), Vector3.UP)

func _capture(path: String) -> void:
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(path)
	print("CAPTURED ", path, " ", img.get_width(), "x", img.get_height())

func _telemetry(mode: String) -> Dictionary:
	return {
		"mode": mode,
		"renderer": "gl_compatibility (llvmpipe, no Vulkan ICD)",
		"fft_executed": false,
		"fft_note": "VM has no Vulkan ICD, FFT compute did not execute",
		"gta_nms_files": 0,
		"planet_color_default_mode": "regular",
		"planet_color_active_mode": "noncanonical" if noncanonical else "regular",
		"planet_colors_on": noncanonical,
		"sky": "polyhaven_cc0_kloofendal_48d_partly_cloudy_puresky_2k_hdri_tinted_per_planet_reflection_source_sky",
		"grade": "filmic_exposure1.12_saturation1.22_contrast1.06_glow0.35",
		"trees": tree_counts,
		"tree_total": tree_counts["near"] + tree_counts["mid"] + tree_counts["far"],
		"tree_tris": tree_tris,
		"props": prop_counts,
		"prop_total": prop_counts.values().reduce(func(a, b): return a + b, 0),
		"prop_tris": prop_tris,
		"prop_min_clearance_m": prop_min_clearance,
		"leaves": leaves.size(),
		"leaves_landed": leaves_landed,
		"kevin": "static_v6_approved_dec_glb_unchanged_scale2.3",
		"mars": "floating_head_dec_glb_unchanged_double_head_feature",
		"laneE_upgrade": upgrade_mode,
		"extra_props": extra_prop_counts,
		"extra_prop_total": extra_prop_counts.values().reduce(func(a, b): return a + b, 0),
		"birds": birds.size(), "grazers": grazers.size(),
		"dragonflies": dragonflies.size(), "butterflies": butterflies.size(),
		"beetles": beetles.size(), "npc_background": npcs.size(),
		"lod_visible": lod_visible,
		"draw_calls": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		"primitives": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME), "motes": motes.size(), "mists": mists.size(),
		"shafts": shafts.size(), "precip_amount": precip.amount if precip else 0,
		"fog": "exponential_sky_affect0_sun_scatter0.55" if upgrade_mode else "off_approved_base",
		"volumetric_note": "Compatibility renderer: no volumetric fog; shafts+mist+exp fog carry volume",
		"quality_wave_dec23": "soreal_v15_v17_systems_hdri_sky_cc0+scanned_props+grime_macro+grade+leaves+cloud_dim",
		"fauna_mode": "real_models" if fauna_mode == 1 else "laneE_procedural_before",
		"creatures": creatures.telemetry() if creatures else {},
		"atmosphere_science": atmo_science,
		"time_of_day": tod,
		"moonlight": "second directional light, blue, energy from day factor",
		"water_model": "gerstner_4wave_registry+foam_shore_whitecap_jacobian_proxy; FFT NOT executed (no Vulkan)",
	}

func _run_shots() -> void:
	set_process(false)
	for i in 6:
		after_mode = true
		upgrade_mode = true
		fauna_mode = 0
		tod = 0.32
		apply_planet(i)
		_place_camera(0.0)
		_advance(0.5)
		await _capture(out_dir + "/before_" + presets[i]["name"] + ".png")
	for i in 6:
		after_mode = true
		upgrade_mode = true
		fauna_mode = 1
		tod = 0.32
		apply_planet(i)
		_place_camera(0.0)
		for k in 12:
			_advance(1.0 / 24.0)
		await _capture(out_dir + "/after_" + presets[i]["name"] + ".png")
	# moonlight night proof + dawn proof (planet 1 and ocean planet 3)
	fauna_mode = 1
	tod = 0.98
	apply_planet(0)
	_place_camera(0.35)
	for k in 12:
		_advance(1.0 / 24.0)
	await _capture(out_dir + "/after_night_Luph-73.png")
	tod = 0.80
	apply_planet(2)
	_place_camera(-0.3)
	for k in 12:
		_advance(1.0 / 24.0)
	await _capture(out_dir + "/after_dusk_Thokaor-23.png")
	tod = 0.32
	# noncanonical opt-in proof (planet 1, key C state)
	upgrade_mode = true
	noncanonical = true
	apply_planet(0)
	_place_camera(0.0)
	await _capture(out_dir + "/after_noncanonical_Luph-73.png")
	noncanonical = false
	apply_planet(0)
	# LOD / distance rendering measurement at 3 camera distances
	var lod_rows := []
	for dist in [25.0, 60.0, 120.0]:
		upgrade_mode = true
		apply_planet(0)
		camera.position = Vector3(0, height_at(0, dist) + 7.0 + dist * 0.12, dist)
		camera.look_at(Vector3(0, height_at(0, 0) + 3.0, -10), Vector3.UP)
		for k in 10:
			_advance(1.0 / 24.0)
		await _capture(out_dir + "/lod_%dm.png" % int(dist))
		lod_rows.append({"distance_m": dist, "lod_visible": lod_visible.duplicate(),
			"draw_calls": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
			"primitives": RenderingServer.get_rendering_info(RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME)})
	var lf := FileAccess.open(out_dir + "/lod_telemetry.json", FileAccess.WRITE)
	lf.store_string(JSON.stringify({"rows": lod_rows,
		"occlusion": "BoxOccluder3D x3 + project occlusion culling on; renderer culls behind-hill instances",
		"lod_rule": "beetles<55m bugs<70m motes<80m npcs<120m grazers<130m birds<220m; tree LOD 34/170/340 MultiMesh"}, "\t"))
	var f := FileAccess.open(out_dir + "/telemetry_shots.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(_telemetry("shots"), "\t"))
	print("SHOTS DONE")
	get_tree().quit()

func _run_universes() -> void:
	set_process(false)
	after_mode = true
	upgrade_mode = true
	for i in universes.size():
		universe_idx = i
		apply_planet(0)
		_place_camera(-0.25 + 0.09 * i)
		for k in 16:
			_advance(1.0 / 24.0)
		await _capture(out_dir + "/universe_" + universes[i]["id"] + ".png")
	universe_idx = -1
	print("UNIVERSES DONE")
	get_tree().quit()

func _run_movie() -> void:
	set_process(false)
	get_window().size = Vector2i(854, 480)
	after_mode = true
	upgrade_mode = true
	fauna_mode = 1
	for frame in 36:
		var idx := frame / 6
		tod = 0.30 + 0.11 * float(frame % 6)  # morning -> dusk -> night
		if idx != planet_idx or frame == 0:
			apply_planet(idx)
		_place_camera(lerpf(-0.55, 0.55, float(frame % 6) / 5.0))
		for k in 6:
			_advance(1.0 / 24.0)
		await _capture(out_dir + "/frame_%03d.png" % frame)
	var f := FileAccess.open(out_dir + "/telemetry_proof.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(_telemetry("movie"), "\t"))
	print("MOVIE DONE")
	get_tree().quit()
