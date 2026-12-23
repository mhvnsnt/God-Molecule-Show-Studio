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
	presets = JSON.parse_string(FileAccess.get_file_as_string("res://planet_presets.json"))
	colors_reg = JSON.parse_string(FileAccess.get_file_as_string("res://planet_colors_registry.json"))
	_build_world()
	apply_planet(0)
	if "--shots" in OS.get_cmdline_user_args():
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
	sun.light_energy = sun_base * dim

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
	water_mat.set_shader_parameter("amp", clamp(p["wave_hs_m"] * 0.28, 0.08, 0.5))
	water_mat.set_shader_parameter("flat_mode", 0.0 if after_mode else 1.0)
	for m in tree_mats:
		(m as StandardMaterial3D).albedo_color = flora
	env.set("fog_light_color", fog_c)
	env.set("fog_density", clamp(p["fog_extinction_per_m"] * 0.20, 0.0003, 0.0022))
	# grade (So Real v15 compositor method): filmic + saturation/contrast
	env.adjustment_enabled = after_mode
	env.adjustment_saturation = 1.22
	env.adjustment_contrast = 1.06
	env.adjustment_brightness = 1.03
	env.glow_enabled = after_mode
	env.set("glow_intensity", 0.35)
	env.tonemap_exposure = 1.12 if after_mode else 1.0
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
	_update_hud()

func _update_hud() -> void:
	var p: Dictionary = presets[planet_idx]
	var mode := "NONCANONICAL cartoony (key C)" if noncanonical else "DEFAULT regular"
	var wave := "AFTER Dec23 HDRI+props+grade" if after_mode else "BEFORE flat sky, no props, ungraded"
	hud.text = "God Molecule — %d %s (%s)\n%.2fg wind %.1f m/s %s %.1f mm/h waves %.2f m\nKevin approved rig + Mars floating head + double-head feature\nplanet colors %s ... key C toggles\n%s ... keys 1-6 planets, WASD/QE fly, Shift fast" % [
		planet_idx + 1, p["name"], p["biome"], p["g_rel"], p["wind_ms"],
		p["precip_type"], p["precip_rate_mm_h"], p["wave_hs_m"], mode, wave]

func _place_camera(angle: float) -> void:
	var r := 25.0
	var cx := sin(angle) * r
	var cz := cos(angle) * r
	camera.position = Vector3(cx, height_at(cx, cz) + 6.5, cz)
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
		"quality_wave_dec23": "soreal_v15_v17_systems_hdri_sky_cc0+scanned_props+grime_macro+grade+leaves+cloud_dim",
	}

func _run_shots() -> void:
	set_process(false)
	for i in 6:
		after_mode = false
		apply_planet(i)
		_place_camera(0.0)
		_advance(0.5)
		await _capture(out_dir + "/before_" + presets[i]["name"] + ".png")
	for i in 6:
		after_mode = true
		apply_planet(i)
		_place_camera(0.0)
		for k in 12:
			_advance(1.0 / 24.0)
		await _capture(out_dir + "/after_" + presets[i]["name"] + ".png")
	# noncanonical opt-in proof (planet 1, key C state)
	noncanonical = true
	apply_planet(0)
	_place_camera(0.0)
	await _capture(out_dir + "/after_noncanonical_Luph-73.png")
	noncanonical = false
	apply_planet(0)
	var f := FileAccess.open(out_dir + "/telemetry_shots.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(_telemetry("shots"), "\t"))
	print("SHOTS DONE")
	get_tree().quit()

func _run_movie() -> void:
	set_process(false)
	get_window().size = Vector2i(854, 480)
	after_mode = true
	for frame in 24:
		var idx := frame / 4
		if idx != planet_idx or frame == 0:
			apply_planet(idx)
		_place_camera(lerpf(-0.55, 0.55, float(frame) / 23.0))
		_advance(1.0 / 24.0)
		await _capture(out_dir + "/frame_%03d.png" % frame)
	var f := FileAccess.open(out_dir + "/telemetry_proof.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(_telemetry("movie"), "\t"))
	print("MOVIE DONE")
	get_tree().quit()
