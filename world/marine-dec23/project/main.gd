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
var tree_counts := {}
var prop_tris := 0
var tree_tris := 0
var prop_min_clearance := 1e9
var leaves_landed := 0
var rng := RandomNumberGenerator.new()
var out_dir := ""
# --- Animal facing fix + HQ quality (Muse Fringe, Dec 23) ---
# Probed native head direction (proof/probe*_contact.jpg, red=+Z):
# all species head +Z except low-poly-butterfly head -Z.
var legacy_facing := false  # true reproduces pre-fix backward walk (before proof)
var quality_on := true
var creature_mats: Array = []
var blob_shadows: Array = []
var gate_recording := false
var gate_stats := {}
const FORWARD_OFFSET := {"low-poly-butterfly": PI, "horseshoe-crab": PI, "blue_crab": PI, "mantis_shrimp": PI, "common-octopus": PI}  # + marine head -Z species (probed Dec 23)
func _forward_offset(species: String) -> float:
	return float(FORWARD_OFFSET.get(species, 0.0))
func _native_forward(species: String) -> Vector3:
	return Vector3(0, 0, -1) if _forward_offset(species) != 0.0 else Vector3(0, 0, 1)
func _yaw_for(dir: Vector3, species: String) -> float:
	# rotation.y = atan2(dir.x, dir.z) maps local +Z onto dir (head-first).
	return atan2(dir.x, dir.z) + _forward_offset(species)
func _record_gate(species: String, node: Node3D, vel: Vector3) -> void:
	if not gate_recording:
		return
	var v := Vector3(vel.x, 0, vel.z)
	if v.length() < 0.01:
		return
	var f: Vector3 = node.transform.basis * _native_forward(species)
	f.y = 0
	if f.length() < 0.001:
		return
	var d: float = f.normalized().dot(v.normalized())
	var st: Dictionary = gate_stats.get(species, {"min": 9.0, "sum": 0.0, "n": 0})
	st["min"] = min(float(st["min"]), d)
	st["sum"] = float(st["sum"]) + d
	st["n"] = int(st["n"]) + 1
	gate_stats[species] = st
func _set_quality(on: bool) -> void:
	quality_on = on
	for m in creature_mats:
		(m as ShaderMaterial).set_shader_parameter("quality", 1.0 if on else 0.0)
var _blob_tex: GradientTexture2D
func _add_blob(target: Node3D, radius: float) -> void:
	if _blob_tex == null:
		var grad := Gradient.new()
		grad.set_color(0, Color(0, 0, 0, 0.42))
		grad.set_color(1, Color(0, 0, 0, 0.0))
		_blob_tex = GradientTexture2D.new()
		_blob_tex.gradient = grad
		_blob_tex.fill = GradientTexture2D.FILL_RADIAL
		_blob_tex.fill_from = Vector2(0.5, 0.5)
		_blob_tex.fill_to = Vector2(1.0, 0.5)
		_blob_tex.width = 128
		_blob_tex.height = 128
	var mi := MeshInstance3D.new()
	var q := QuadMesh.new()
	q.size = Vector2(2, 2)
	q.orientation = QuadMesh.FACE_Y
	mi.mesh = q
	var mat := StandardMaterial3D.new()
	mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mat.albedo_texture = _blob_tex
	mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	mat.render_priority = 1
	mi.material_override = mat
	mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mi.scale = Vector3(radius, 1, radius)
	atmo_root.add_child(mi)
	blob_shadows.append({"node": mi, "target": target, "radius": radius})

func height_at(x: float, z: float) -> float:
	var d := sqrt(x * x + z * z)
	var hill := 7.0 * exp(-d * d / 5200.0)
	var roll := 1.6 * sin(x * 0.045 + 1.7) * cos(z * 0.05 - 0.6) \
		+ 0.8 * sin(x * 0.11) * sin(z * 0.09 + 2.0)
	var shore := -6.0 * smoothstep(70.0, 125.0, d)
	var reef_d2 := (x - 82.0) * (x - 82.0) + (z - 82.0) * (z - 82.0)
	var reef_basin := -3.4 * exp(-reef_d2 / 1352.0)  # marine reef basin (Muse Fringe)
	return hill + roll * clamp(1.0 - d / 110.0, 0.15, 1.0) + shore + 1.2 + reef_basin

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
	if "--legacy-facing" in OS.get_cmdline_user_args():
		legacy_facing = true
		_set_quality(false)
	if "--gate-run" in OS.get_cmdline_user_args():
		await _run_gate()
	elif "--facing-stills" in OS.get_cmdline_user_args():
		await _run_facing_stills()
	elif "--universes" in OS.get_cmdline_user_args():
		await _run_universes()
	elif "--shots" in OS.get_cmdline_user_args():
		await _run_shots()
	elif "--marine-movie" in OS.get_cmdline_user_args():
		await _run_marine_movie()
	elif "--marine-stills" in OS.get_cmdline_user_args():
		await _run_marine_stills()
	elif "--marine-gate" in OS.get_cmdline_user_args():
		await _run_marine_gate()
	elif "--movie" in OS.get_cmdline_user_args():
		await _run_movie()

var creature_shader: Shader
func _shader_mat(orig: Material, mode: float, tint_mul: Color, phase: float, speed: float, leg_top: float, swing: float) -> ShaderMaterial:
	if creature_shader == null:
		creature_shader = load("res://creature.gdshader")
	var sm := ShaderMaterial.new()
	sm.shader = creature_shader
	var alb := Color(1, 1, 1)
	var rough := 0.85
	if orig is StandardMaterial3D:
		alb = (orig as StandardMaterial3D).albedo_color
		rough = (orig as StandardMaterial3D).roughness
		if (orig as StandardMaterial3D).albedo_texture:
			sm.set_shader_parameter("albedo_tex", (orig as StandardMaterial3D).albedo_texture)
			if (orig as StandardMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
				sm.set_shader_parameter("alpha_scissor", 0.35)
	sm.set_shader_parameter("quality", 1.0 if quality_on else 0.0)
	creature_mats.append(sm)
	sm.set_shader_parameter("tint", Color(alb.r * tint_mul.r, alb.g * tint_mul.g, alb.b * tint_mul.b, alb.a))
	sm.set_shader_parameter("roughness_v", rough)
	sm.set_shader_parameter("mode", mode)
	sm.set_shader_parameter("phase", phase)
	sm.set_shader_parameter("speed", speed)
	sm.set_shader_parameter("leg_top", leg_top)
	sm.set_shader_parameter("swing", swing)
	return sm

func _apply_creature_shader(node: Node, mode: float, tint_mul: Color, phase: float, speed: float, leg_top: float, swing: float) -> void:
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		for surf in m.mesh.get_surface_count():
			var orig: Material = m.get_surface_override_material(surf)
			if orig == null:
				orig = m.mesh.surface_get_material(surf)
			m.set_surface_override_material(surf, _shader_mat(orig, mode, tint_mul, phase, speed, leg_top, swing))

func _tint_model(node: Node, tint_mul: Color) -> void:
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		for surf in m.mesh.get_surface_count():
			var orig: Material = m.mesh.surface_get_material(surf)
			if orig is StandardMaterial3D:
				var dup := (orig as StandardMaterial3D).duplicate() as StandardMaterial3D
				var c := dup.albedo_color
				dup.albedo_color = Color(c.r * tint_mul.r, c.g * tint_mul.g, c.b * tint_mul.b, c.a)
				dup.roughness = 0.82
				m.set_surface_override_material(surf, dup)

func _play_anim(node: Node, want: String, speed_scale := 1.0) -> String:
	for ap in node.find_children("*", "AnimationPlayer", true, false):
		var player := ap as AnimationPlayer
		for a in player.get_animation_list():
			if want.to_lower() in a.to_lower():
				var anim := player.get_animation(a)
				if anim:
					anim.loop_mode = Animation.LOOP_LINEAR
				player.speed_scale = speed_scale
				player.play(a)
				return a
	return ""

func _load_model(path: String, scale_v: float) -> Node3D:
	var n: Node3D = load(path).instantiate()
	n.scale = Vector3.ONE * scale_v
	return n

func _load_animal(name: String, scale_v: float) -> Node3D:
	# HQ version (15k-tri budget, 1024 textures) when prepped; the
	# current lower-budget model stays on disk untouched as fallback.
	var hq := "res://assets/creatures_hq/" + name + ".glb"
	if ResourceLoader.exists(hq):
		return _load_model(hq, scale_v)
	return _load_model("res://assets/creatures/" + name + ".glb", scale_v)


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
	sun.directional_shadow_max_distance = 85.0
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
	# --- Kevin inside Mars floating head (ONE Mars default) + marine life ---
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
	# ONE Mars by default (canon lock Dec 23): second background head is
	# an occasional feature only, NOT built in worlds/proofs by default.
	# --- falling leaves (So Real living ambience) ---
	upgrade_root = Node3D.new()
	add_child(upgrade_root)
	_scatter_props_extra()
	atmo_root = Node3D.new()
	add_child(atmo_root)
	_build_atmosphere()
	_build_fauna()
	_build_marine()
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
	hud.add_theme_font_size_override("font_size", 13)
	hud.visible = false  # audit item 1: HUD OFF in proof (key H in game)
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

func _multimesh(parts: Array, transforms: Array, parent: Node, collect_mats := false, cast := true, sway := false) -> int:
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
		if sway and mesh.get_surface_count() == 1:
			mmi.material_override = _shader_mat(mesh.surface_get_material(0), 1.0, Color(1, 1, 1), 0.0, 1.0, 0.0, 0.0)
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
	# Audit item 10: tree SET, not one tree x544. Island tree LODs +
	# quiver tree + pachira + dead trunks, non-uniform scale per instance.
	var lod_defs = [
		["res://assets/island_tree_02/tree_lod0.glb", 22, "island_near", 11.0, 55.0, 0.85, 1.35],
		["res://assets/island_tree_02/tree_lod1.glb", 48, "island_mid", 18.0, 95.0, 0.8, 1.45],
		["res://assets/island_tree_02/tree_lod2.glb", 72, "island_far", 45.0, 125.0, 0.75, 1.6],
		["res://assets/creatures/quiver_tree_01.glb", 38, "quiver", 16.0, 110.0, 4.5, 8.0],
		["res://assets/creatures/pachira_aquatica_01.glb", 34, "pachira", 13.0, 95.0, 7.0, 12.0],
		["res://assets/dead_tree_trunk_02_dec.glb", 24, "dead_trunk", 14.0, 105.0, 0.9, 1.7],
	]
	for def in lod_defs:
		var pts := _scatter_points(def[1], def[3], def[4], 0.85, 0.8, 26)
		var xfs := []
		for p in pts:
			var sc := rng.randf_range(def[5], def[6])
			var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(
				Vector3(sc * rng.randf_range(0.82, 1.2), sc * rng.randf_range(0.85, 1.3), sc * rng.randf_range(0.82, 1.2)))
			xfs.append(Transform3D(basis, Vector3(p.x, height_at(p.x, p.y) - 0.15, p.y)))
		tree_counts[def[2]] = pts.size()
		tree_tris += _multimesh(_parts_of(def[0]), xfs, self, true)


func _scatter_props() -> void:
	# Audit item 8: several scanned plant kinds, varied size, wind sway
	# shader on every instance (mode 1), ground-clamped, clearing kept.
	var defs = [
		["fern_02", "res://assets/fern_02_dec.glb", 35, 1.1, 2.3],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 47, 3.2, 6.8],
		["calathea", "res://assets/creatures/calathea_orbifolia_01.glb", 27, 1.6, 3.0],
		["anthurium", "res://assets/creatures/anthurium_botany_01.glb", 22, 1.5, 2.8],
		["shrub_01", "res://assets/creatures/shrub_01.glb", 20, 3.0, 5.5],
		["dandelion", "res://assets/creatures/dandelion_01.glb", 17, 1.2, 2.2],
		["iceplant", "res://assets/creatures/crystalline_iceplant.glb", 15, 1.4, 2.6],
		["rock_moss_set_01", "res://assets/rock_moss_set_01_dec.glb", 20, 0.5, 1.2],
	]
	for def in defs:
		var pts := _scatter_points(def[2], 6.5, 82.0, 0.7, 0.9, 20)
		var xfs := []
		for p in pts:
			prop_min_clearance = min(prop_min_clearance, p.length())
			var sc := rng.randf_range(def[3], def[4])
			var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(
				Vector3(sc * rng.randf_range(0.8, 1.25), sc * rng.randf_range(0.85, 1.35), sc * rng.randf_range(0.8, 1.25)))
			xfs.append(Transform3D(basis, Vector3(p.x, height_at(p.x, p.y) - 0.08, p.y)))
		prop_counts[def[0]] = pts.size()
		prop_tris += _multimesh(_parts_of(def[1]), xfs, props_root, false, def[0] == "rock_moss_set_01", def[0] != "rock_moss_set_01")


func _scatter_props_extra() -> void:
	# Extra density ring of the same real plant kinds (no star stamps).
	var defs = [
		["fern_02", "res://assets/fern_02_dec.glb", 22, 1.0, 2.0],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 30, 3.0, 6.0],
		["calathea", "res://assets/creatures/calathea_orbifolia_01.glb", 15, 1.4, 2.6],
		["shrub_01", "res://assets/creatures/shrub_01.glb", 12, 2.6, 4.8],
		["rock_moss_set_01", "res://assets/creatures/../rock_moss_set_01_dec.glb", 12, 0.45, 0.95],
	]
	for def in defs:
		var pts := _scatter_points(def[2], 7.5, 88.0, 0.72, 0.9, 24)
		var xfs := []
		for p in pts:
			var sc := rng.randf_range(def[3], def[4])
			var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * sc)
			xfs.append(Transform3D(basis, Vector3(p.x, height_at(p.x, p.y) - 0.08, p.y)))
		extra_prop_counts[def[0]] = pts.size()
		_multimesh(_parts_of(def[1]), xfs, upgrade_root, false, def[0] == "rock_moss_set_01", def[0] != "rock_moss_set_01")


func _build_atmosphere() -> void:
	# Audit items 2 + 11: sunbeam stripe cones DELETED. Volume is real
	# exponential fog + sun scatter (apply_planet) and 80 small soft
	# mist puffs whose alpha reaches 0 before any edge. No square patches.
	shafts = []
	var mist_shader: Shader = load("res://mist.gdshader")
	for i in 80:
		var mi := MeshInstance3D.new()
		var pm := PlaneMesh.new()
		var sz := rng.randf_range(3.0, 8.5)
		pm.size = Vector2(sz, sz * rng.randf_range(0.7, 1.0))
		mi.mesh = pm
		var m := ShaderMaterial.new()
		m.shader = mist_shader
		m.set_shader_parameter("phase", rng.randf() * TAU)
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := rng.randf() * TAU
		var r := rng.randf_range(10.0, 85.0)
		var px := cos(a) * r
		var pz := sin(a) * r
		mi.position = Vector3(px, max(height_at(px, pz), 0.2) + rng.randf_range(0.5, 2.4), pz)
		mi.rotation.y = rng.randf() * TAU
		atmo_root.add_child(mi)
		mists.append({"node": mi, "mat": m, "speed": rng.randf_range(0.2, 0.6)})
	precip = CPUParticles3D.new()
	precip.amount = 350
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
	# Audit items 7 + 12: real bird models. Stork/parrot/flamingo flap
	# from source morph animation, white originals tinted to species
	# colour; eagle/blue-jay/hornbill are real scanned-style bodies
	# gliding with bank + bob (labelled static-source in report).
	var bird_defs = [
		["stork", 2.6, Color(0.94, 0.92, 0.88), "stork"],
		["parrot", 2.2, Color(0.35, 0.95, 0.45), "parrot"],
		["flamingo", 2.3, Color(1.0, 0.55, 0.68), "flamingo"],
		["flying-bald-eagle", 2.6, Color(1, 1, 1), ""],
		["blue-jay", 1.5, Color(1, 1, 1), ""],
		["great-hornbill", 2.4, Color(1, 1, 1), ""],
		["low-poly-owl", 2.0, Color(1, 1, 1), ""],  # added alongside (HQ)
	]
	for i in 21:
		var def = bird_defs[i % bird_defs.size()]
		var bird := _load_animal(def[0], def[1])
		_tint_model(bird, def[2])
		if def[3] != "":
			_play_anim(bird, def[3], rng.randf_range(0.85, 1.1))
		atmo_root.add_child(bird)
		birds.append({"node": bird, "r": rng.randf_range(30.0, 58.0),
			"h": rng.randf_range(16.0, 30.0), "phase": rng.randf() * TAU,
			"speed": rng.randf_range(0.05, 0.09), "dir": 1.0 if i % 5 else -1.0,
			"species": def[0]})
	# Pollen / firefly motes in the clearing light.
	var mote_mat := StandardMaterial3D.new()
	mote_mat.albedo_color = Color(1.0, 0.92, 0.62)
	mote_mat.emission_enabled = true
	mote_mat.emission = Color(1.0, 0.85, 0.45)
	mote_mat.emission_energy_multiplier = 1.6
	mote_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	for i in 70:
		var mi := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.04
		sm.height = 0.08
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
		if legacy_facing:
			node.look_at(pos + vel, Vector3.UP)  # pre-fix: -Z along vel, head +Z = backward
			node.rotation.z = 0.35 * b["dir"] + sin(t * flap + b["phase"]) * 0.06
		else:
			var pitch := -asin(clamp(vel.y / max(vel.length(), 0.001), -1.0, 1.0))
			node.rotation = Vector3(pitch, _yaw_for(vel, b["species"]),
				0.35 * b["dir"] + sin(t * flap + b["phase"]) * 0.06)
		_record_gate(b["species"], node, vel)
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


func _add_grazer(name: String, scale_v: float, tint: Color, leg_top: float,
		swing: float, home: Vector3, speed: float, roam: float,
		bob := 0.05, roll := 0.025, graze_pitch := 0.16) -> void:
	var g := _load_animal(name, scale_v)
	_apply_creature_shader(g, 0.0, tint, rng.randf() * TAU,
		TAU * speed / (0.55 * scale_v), leg_top, swing)
	g.position = Vector3(home.x, height_at(home.x, home.z), home.z)
	atmo_root.add_child(g)
	_add_blob(g, scale_v * 0.62)
	grazers.append({"node": g, "phase": rng.randf() * TAU,
		"heading": rng.randf() * TAU, "home": g.position, "species": name,
		"speed": speed, "scale_v": scale_v, "roam": roam,
		"bob": bob, "roll": roll, "graze_pitch": graze_pitch})

func _build_fauna() -> void:
	# Audit items 7 + 9 + 12: ball herd / stick birds / rectangle bugs
	# DELETED. Real models only. Fox walks on its source rig, horse
	# gallops on source morphs; static-source quadrupeds get computed
	# diagonal-pair leg swing in creature.gdshader (legs move, body
	# still) + whole-body gait bob. White originals tinted.
	var grazer_defs = [
		# file, scale, tint, leg_top, swing, speed, home
		["cartoon-hippo", 3.6, Color(0.6, 0.56, 0.64), 0.34, 0.10, 1.7, Vector3(-9, 0, -20)],
		["low-poly-elephant", 4.6, Color(0.5, 0.54, 0.6), 0.42, 0.09, 1.5, Vector3(2, 0, -23)],
		["tapir", 3.0, Color(1, 1, 1), 0.4, 0.11, 1.9, Vector3(11, 0, -19)],
		["low-poly-deer-doe", 2.3, Color(1, 1, 1), 0.5, 0.13, 2.6, Vector3(-16, 0, -13)],
		["low-poly-zebra", 2.9, Color(1, 1, 1), 0.45, 0.12, 2.4, Vector3(17, 0, -12)],
		["argali-sheep", 2.4, Color(1, 1, 1), 0.42, 0.11, 2.2, Vector3(-20, 0, -4)],
		["low-poly-giraffe", 4.8, Color(1, 1, 1), 0.55, 0.1, 1.8, Vector3(21, 0, -22)],
		["ostrich", 2.7, Color(1, 1, 1), 0.5, 0.14, 2.8, Vector3(-19, 0, 9)],
		["low-poly-bear", 2.9, Color(1, 1, 1), 0.4, 0.1, 1.8, Vector3(19, 0, 3)],
		["golden-jackal", 1.8, Color(1, 1, 1), 0.45, 0.13, 3.0, Vector3(-6, 0, 8)],
		["low-poly-gray-wolf", 2.2, Color(1, 1, 1), 0.45, 0.13, 3.0, Vector3(8, 0, 9)],
		["cartoon-crocodile", 3.8, Color(1, 1, 1), 0.3, 0.07, 1.4, Vector3(-24, 0, -18)],
	]
	for i in grazer_defs.size():
		var def = grazer_defs[i]
		var g := _load_animal(def[0], def[1])
		var spd: float = 0.45 + def[5] * 0.12
		# stride frequency matched to ground speed / leg length (no skating)
		var stride_param: float = TAU * spd / (0.55 * float(def[1]))
		_apply_creature_shader(g, 0.0, def[2], rng.randf() * TAU, stride_param, def[3], def[4])
		var home: Vector3 = def[6]
		g.position = Vector3(home.x, height_at(home.x, home.z), home.z)
		atmo_root.add_child(g)
		_add_blob(g, float(def[1]) * 0.62)
		grazers.append({"node": g, "phase": rng.randf() * TAU,
			"heading": rng.randf() * TAU, "home": g.position, "species": def[0],
			"speed": spd, "scale_v": def[1]})
	# Rigged fox (source Walk) + morph horse (source gallop)
	var fox := _load_animal("fox", 1.7)
	_play_anim(fox, "Walk", 1.0)
	fox.position = Vector3(-4, height_at(-4, -14), -14)
	atmo_root.add_child(fox)
	grazers.append({"node": fox, "phase": 0.0, "heading": 0.6, "home": fox.position,
		"species": "fox_rig_walk", "speed": 0.8})
	var horse := _load_animal("horse", 3.1)
	_tint_model(horse, Color(0.55, 0.36, 0.22))
	_play_anim(horse, "horse", 0.9)
	horse.position = Vector3(6, height_at(6, -15), -15)
	atmo_root.add_child(horse)
	grazers.append({"node": horse, "phase": 1.0, "heading": -0.6, "home": horse.position,
		"species": "horse_morph_gallop", "speed": 1.1})
	# Mantis close-up hero (white/flat fix: pink-green tint + leg swing)
	var mantis := _load_animal("orchid-mantis", 1.6)
	_apply_creature_shader(mantis, 0.0, Color(0.5, 0.95, 0.42), 0.0, 3.2, 0.55, 0.08)
	mantis.position = Vector3(0, height_at(0, -9), -9)
	atmo_root.add_child(mantis)
	grazers.append({"node": mantis, "phase": 2.0, "heading": 0.2, "home": mantis.position,
		"species": "orchid-mantis", "speed": 0.22, "roam": 5.0})
	_add_blob(fox, 1.1)
	_add_blob(horse, 2.0)
	_add_blob(mantis, 1.0)
	# Added alongside at HQ (current set kept): predators, wallaroo,
	# penguin, and hero crawlers in the foreground clearing.
	_add_grazer("cheetah", 2.4, Color(1, 1, 1), 0.48, 0.14, Vector3(-8, 0, -16), 1.15, 9.0)
	_add_grazer("mountain-lion", 2.5, Color(1, 1, 1), 0.46, 0.13, Vector3(9, 0, -17), 1.0, 9.0)
	_add_grazer("wallaroo", 2.2, Color(1, 1, 1), 0.42, 0.10, Vector3(-21, 0, 5), 0.9, 10.0, 0.22)
	_add_grazer("low-poly-penguin", 1.5, Color(1, 1, 1), 0.3, 0.08, Vector3(22, 0, 6), 0.55, 9.0, 0.05, 0.09)
	_add_grazer("burmese-python", 1.7, Color(1, 1, 1), 0.3, 0.06, Vector3(-4.5, 0, -6.5), 0.3, 3.5, 0.02, 0.01, 0.02)
	_add_grazer("brown-tarantula", 1.3, Color(1, 1, 1), 0.5, 0.09, Vector3(4.5, 0, -7), 0.35, 3.5, 0.03, 0.02, 0.02)
	_add_grazer("desert-scorpion", 1.5, Color(1, 1, 1), 0.45, 0.08, Vector3(0.5, 0, -4.2), 0.4, 3.5, 0.03, 0.02, 0.02)
	# Dragonflies: modelled segmented body, compound eyes, veined
	# shaped wings that flap (named wing nodes), 6 legs, antennae.
	for i in 14:
		var d := _load_model("res://assets/npc/dragonfly.glb", 0.45)
		var wings := []
		for wname in ["WingFL", "WingFR", "WingBL", "WingBR"]:
			var w := d.find_child(wname, true, false)
			if w:
				wings.append(w)
		atmo_root.add_child(d)
		var a := rng.randf() * TAU
		var r := rng.randf_range(8.0, 42.0)
		dragonflies.append({"node": d, "wings": wings,
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 8.0), "phase": rng.randf() * TAU})
	# Butterflies + bees: real models, wing-bend flap shader, antennae
	# are part of the source bodies. No rectangles.
	for i in 16:
		var is_bee := i % 4 == 3
		var b := _load_animal("fuzzy-bumblebee" if is_bee else "low-poly-butterfly",
			0.4 if is_bee else 0.55)
		_apply_creature_shader(b, 2.0, Color(1, 1, 1), rng.randf() * TAU, 11.0, 0.0, 0.0)
		atmo_root.add_child(b)
		var a := rng.randf() * TAU
		var r := rng.randf_range(7.0, 36.0)
		butterflies.append({"node": b, "wings": [],
			"species": "fuzzy-bumblebee" if is_bee else "low-poly-butterfly",
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "phase": rng.randf() * TAU})
	# Beetles / snail / crab: real crawlers with leg-swing shader.
	var crawler_defs = [["dung-beetle", 0.75], ["garden-snail", 0.8], ["blue_crab", 1.1], ["low-poly-frog", 0.8]]
	for i in 14:
		var def = crawler_defs[i % crawler_defs.size()]
		var b := _load_animal(def[0], def[1])
		_apply_creature_shader(b, 0.0, Color(1, 1, 1), rng.randf() * TAU, 5.0, 0.45, 0.05)
		atmo_root.add_child(b)
		var a := rng.randf() * TAU
		var r := rng.randf_range(8.0, 34.0)
		_add_blob(b, float(def[1]) * 0.62)
		beetles.append({"node": b, "phase": rng.randf() * TAU, "heading": rng.randf() * TAU,
			"pos": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "species": def[0]})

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
	# Audit items 4-6: modelled living-object characters (Blender lathe /
	# extruded arch / tube arms, wood + ceramic + brass + glass), duty
	# printed on a plaque, eye/knob facing the clearing camera.
	var defs = [
		["Rain Carrier", "I CARRY RAIN", Vector3(-12.5, 0, -12), "rain_carrier", 1.15],
		["Lantern Keeper", "I KEEP THE DARK SMALL", Vector3(13.5, 0, -15), "lantern_keeper", 1.2],
		["Door Tender", "I OPEN FOR WHO KNOCKS", Vector3(-15, 0, 1), "door_tender", 1.15],
		["Bell Cousin", "I RING WHEN READY", Vector3(15.5, 0, -1), "bell_cousin", 1.2],
	]
	for i in defs.size():
		var n := _load_model("res://assets/npc/" + defs[i][3] + ".glb", defs[i][4])
		var pos: Vector3 = defs[i][2]
		n.position = Vector3(pos.x, height_at(pos.x, pos.z), pos.z)
		atmo_root.add_child(n)
		n.look_at(Vector3(0, n.position.y + 1.4, -4), Vector3.UP)
		n.rotate_y(PI)  # modelled front (-Y in Blender) faces clearing
		if i == 1:
			var glow := OmniLight3D.new()
			glow.light_color = Color(1.0, 0.72, 0.35)
			glow.light_energy = 1.6
			glow.omni_range = 10.0
			glow.position = Vector3(0, 1.6, 0)
			n.add_child(glow)
		_plaque(n, defs[i][1], Vector3(0, 0.55, -1.05))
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
		if to_home.length() > float(g.get("roam", 16.0)):
			dir = to_home.normalized()
			g["heading"] = atan2(dir.x, dir.z)
		var grazing := sin(t * 0.23 + g["phase"] * 2.0) > 0.25
		if not grazing:
			node.position += dir * float(g.get("speed", 0.55)) * dt
		node.position.y = height_at(node.position.x, node.position.z) + (0.0 if grazing else abs(sin(t * stride * 2.0 + g["phase"])) * float(g.get("bob", 0.05)))
		# FACING FIX: head is native +Z, so yaw = heading (was heading + PI = backward)
		node.rotation.y = g["heading"] + _forward_offset(g["species"]) + (PI if legacy_facing else 0.0)
		node.rotation.x = lerpf(node.rotation.x, float(g.get("graze_pitch", 0.16)) if grazing else sin(t * stride * TAU + g["phase"]) * 0.02, 0.04)
		node.rotation.z = sin(t * stride * TAU + g["phase"]) * (0.0 if grazing else float(g.get("roll", 0.025)))
		if not grazing:
			_record_gate(g["species"], node, dir)
	for d in dragonflies:
		var base: Vector3 = d["base"]
		var node: Node3D = d["node"]
		node.position = base + Vector3(sin(t * 1.7 + d["phase"]) * 3.2,
			max(height_at(base.x, base.z), 0.3) + 1.1 + sin(t * 3.1 + d["phase"] * 2.0) * 0.45,
			cos(t * 1.3 + d["phase"]) * 3.2)
		var dvel := Vector3(cos(t * 1.7 + d["phase"]) * 1.7 * 3.2, 0,
			-sin(t * 1.3 + d["phase"]) * 1.3 * 3.2)
		node.rotation.y = (t * 1.7 + d["phase"]) if legacy_facing else _yaw_for(dvel, "dragonfly")
		_record_gate("dragonfly", node, dvel)
		for wi in d["wings"].size():
			(d["wings"][wi] as Node3D).rotation.x = sin(t * 42.0 + d["phase"]) * 0.5
	for b in butterflies:
		var base: Vector3 = b["base"]
		var node: Node3D = b["node"]
		node.position = base + Vector3(sin(t * 0.55 + b["phase"]) * 4.5,
			height_at(base.x, base.z) + 1.0 + sin(t * 1.9 + b["phase"] * 3.0) * 0.5,
			cos(t * 0.42 + b["phase"]) * 4.5)
		var bvel := Vector3(cos(t * 0.55 + b["phase"]) * 0.55 * 4.5, 0,
			-sin(t * 0.42 + b["phase"]) * 0.42 * 4.5)
		node.rotation.y = sin(t * 0.55 + b["phase"]) * 1.2 if legacy_facing else _yaw_for(bvel, b["species"])
		node.rotation.z = sin(t * 3.0 + b["phase"]) * 0.18
		_record_gate(b["species"], node, bvel)
	for b in beetles:
		b["heading"] += sin(t * 0.8 + b["phase"]) * 0.5 * dt
		var dir := Vector3(sin(b["heading"]), 0, cos(b["heading"]))
		b["pos"] += dir * 0.35 * dt
		if (b["pos"] as Vector3).length() > 46.0:
			b["heading"] += PI
		var node: Node3D = b["node"]
		node.position = Vector3(b["pos"].x, height_at(b["pos"].x, b["pos"].z) + 0.02 + abs(sin(t * 14.0 + b["phase"])) * 0.015, b["pos"].z)
		node.rotation.y = b["heading"] + _forward_offset(b["species"]) + (PI if legacy_facing else 0.0)
		_record_gate(b["species"], node, dir)
	for n in npcs:
		var node: Node3D = n["node"]
		node.position.y = n["base_y"] + abs(sin(t * 1.6 + n["phase"])) * 0.07
		node.rotation.z = sin(t * 1.1 + n["phase"]) * 0.025
	for sh in blob_shadows:
		var tgt: Node3D = sh["target"]
		var sn: Node3D = sh["node"]
		sn.visible = quality_on and tgt.visible
		sn.position = Vector3(tgt.position.x,
			height_at(tgt.position.x, tgt.position.z) + 0.05, tgt.position.z)
	# LOD distance culling, measured: small fauna/bugs culled far,
	# grazers/NPCs mid, birds far. Counts land in telemetry.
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
	# Audit item 9: shaped leaf outline (pointed oval, stem, vein
	# texture with alpha), three colourways. No rectangles.
	var outline := []
	var n := 14
	for i in n + 1:
		var tt := float(i) / n
		outline.append(Vector2(sin(tt * PI) * 0.13, lerpf(-0.2, 0.22, tt)))
	for i in range(n - 1, -1, -1):
		var tt := float(i) / n
		outline.append(Vector2(-sin(tt * PI) * 0.13, lerpf(-0.2, 0.22, tt)))
	var verts := PackedVector3Array()
	var uvs := PackedVector2Array()
	var idx := PackedInt32Array()
	verts.append(Vector3(0, 0.01, 0)); uvs.append(Vector2(0.5, 0.5))
	for v in outline:
		verts.append(Vector3(v.x, v.y, 0))
		uvs.append(Vector2(v.x / 0.26 + 0.5, v.y / 0.42 + 0.5))
	for i in outline.size():
		idx.append_array([0, 1 + i, 1 + (i + 1) % outline.size()])
	var arrays := []
	arrays.resize(Mesh.ARRAY_MAX)
	arrays[Mesh.ARRAY_VERTEX] = verts
	arrays[Mesh.ARRAY_TEX_UV] = uvs
	arrays[Mesh.ARRAY_INDEX] = idx
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arrays)
	var cols = [Color(0.55, 0.75, 0.3), Color(0.95, 0.62, 0.2), Color(0.75, 0.35, 0.25)]
	for i in 36:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		var mat := StandardMaterial3D.new()
		mat.albedo_texture = load("res://assets/npc/leaf.png")
		mat.albedo_color = cols[i % 3]
		mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA_SCISSOR
		mat.alpha_scissor_threshold = 0.4
		mat.cull_mode = BaseMaterial3D.CULL_DISABLED
		mi.material_override = mat
		mi.scale = Vector3.ONE * rng.randf_range(1.4, 2.4)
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
	_advance_atmo(dt)
	_advance_fauna(dt)
	_advance_marine(dt)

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
	if event is InputEventKey and event.pressed and event.keycode == KEY_H:
		hud.visible = not hud.visible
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
	water_mat.set_shader_parameter("deep", water_deep * 0.55)  # marine water upgrade
	water_mat.set_shader_parameter("shallow", water_shallow * 0.85)
	water_mat.set_shader_parameter("sky_tint", _col(pal["sky_top"]).lerp(Color(0.62,0.7,0.78),0.55) * 0.8)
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
	env.set("fog_density", clamp(p["fog_extinction_per_m"] * 0.28, 0.0007, 0.0042) if upgrade_mode else 0.0)
	sky_mat.set_shader_parameter("upgrade_amt", up)
	sky_mat.set_shader_parameter("horizon_color", fog_c)
	sky_mat.set_shader_parameter("sun_color", _col(pal["sun"]))
	ground_mat.set_shader_parameter("upgrade_amt", up)
	water_mat.set_shader_parameter("upgrade_amt", up)
	water_mat.set_shader_parameter("foam_color", Color(0.96, 0.99, 1.0))
	for m in shafts:
		(m as ShaderMaterial).set_shader_parameter("tint", _col(pal["sun"]))
		(m as ShaderMaterial).set_shader_parameter("intensity", 0.0)
	for ms in mists:
		(ms["mat"] as ShaderMaterial).set_shader_parameter("tint", fog_c.lerp(Color(1, 1, 1), 0.45))
		(ms["mat"] as ShaderMaterial).set_shader_parameter("intensity", clamp(0.10 + p["fog_extinction_per_m"] * 7.0, 0.10, 0.22))
	# precip character from registry
	var ptype: String = p["precip_type"]
	var pcol := _col(pal["particle"])
	var pmat := StandardMaterial3D.new()
	pmat.albedo_color = Color(pcol.r, pcol.g, pcol.b, 0.55)
	pmat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pmat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if ptype == "rain":
		var bm := CapsuleMesh.new()
		bm.radius = 0.008
		bm.height = 0.42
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
	precip.emitting = upgrade_mode and not OS.get_cmdline_user_args().has("--movie")
	_marine_apply_planet(idx)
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
		(m as ShaderMaterial).set_shader_parameter("intensity", 0.0)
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
	var wave := "AFTER LaneE atmosphere+fauna+density" if upgrade_mode else "BEFORE approved Dec23 SoReal base"
	hud.text = "God Molecule — %d %s (%s)\n%.2fg wind %.1f m/s %s %.1f mm/h waves %.2f m\nKevin inside Mars floating head (ONE Mars default) + marine life\nplanet colors %s ... key C toggles\n%s ... keys 1-6 planets, WASD/QE fly, Shift fast" % [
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
		"tree_total": tree_counts.values().reduce(func(a, b): return a + b, 0),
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
		"volumetric_note": "Compatibility renderer: no volumetric fog; exponential fog + sun scatter + 80 small soft mist puffs; sunbeam cones deleted",
		"hud_visible_in_proof": hud.visible if hud else false,
		"audit_fix_dec23": "12 items: hud off, shafts deleted, gerstner foam+haze water, modelled door/rain/bell/lantern, real fauna rig+morph+leg-swing shader, plant kinds+sway, shaped wings/leaves, tree species set, small mist puffs, tinted white models",
		"grazer_species": grazers.map(func(g): return g.get("species", "?")),
		"facing_fix": "head native +Z (butterfly -Z probed); yaw=atan2(dir.x,dir.z)+offset, was heading+PI / look_at = facing.velocity -1",
		"legacy_facing": legacy_facing,
		"quality_hq": "current animals kept + HQ re-prep 15k tri / 1024 tex (crab 20k), added cheetah/mountain-lion/wallaroo/penguin/owl/python/tarantula/scorpion, rim+detail+AO shader, blob contact shadows, speed-matched stride",
		"bird_species": birds.map(func(b): return b.get("species", "?")),
		"quality_wave_dec23": "soreal_v15_v17_systems_hdri_sky_cc0+scanned_props+grime_macro+grade+leaves+cloud_dim",
	}

func _run_shots() -> void:
	set_process(false)
	for i in 6:
		after_mode = true
		upgrade_mode = false
		apply_planet(i)
		_place_camera(0.0)
		_advance(0.5)
		await _capture(out_dir + "/before_" + presets[i]["name"] + ".png")
	for i in 6:
		after_mode = true
		upgrade_mode = true
		apply_planet(i)
		_place_camera(0.0)
		for k in 12:
			_advance(1.0 / 24.0)
		await _capture(out_dir + "/after_" + presets[i]["name"] + ".png")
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


func _run_gate() -> void:
	set_process(false)
	gate_recording = true
	for k in 900:
		_advance(1.0 / 60.0)
	gate_recording = false
	var rows := {}
	var worst := 9.0
	for sp in gate_stats:
		var st: Dictionary = gate_stats[sp]
		var mean: float = float(st["sum"]) / max(int(st["n"]), 1)
		rows[sp] = {"min_dot": float(st["min"]), "mean_dot": mean, "samples": int(st["n"])}
		worst = min(worst, float(st["min"]))
	var out := {"mode": "legacy_backward" if legacy_facing else "fixed_forward",
		"frames": 900, "dt": 1.0 / 60.0, "species": rows,
		"worst_min_dot": worst, "species_count": rows.size(),
		"gate": "facing . velocity per animal per moving frame; law = 1"}
	var path := out_dir + "/facing_gate_" + ("legacy" if legacy_facing else "fixed") + ".json"
	var f := FileAccess.open(path, FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "\t"))
	print("GATE DONE ", path, " worst_min_dot=", worst, " species=", rows.size())
	get_tree().quit()

func _run_facing_stills() -> void:
	# Same positions, only facing+quality toggled: honest side-by-side.
	set_process(false)
	get_window().size = Vector2i(960, 540)
	env.glow_enabled = false
	after_mode = true
	upgrade_mode = true
	apply_planet(0)
	var framings = [
		["herd", Vector3(0, 3.0, -6), Vector3(0, 1.2, -21)],
		["crawlers", Vector3(6.0, 2.8, 1.5), Vector3(-1.0, 0.4, -7.5)],
		["predators", Vector3(0, 3.4, -3), Vector3(0, 1.0, -16)],
	]
	for fr in framings:
		legacy_facing = true
		_set_quality(false)
		for k in 30:
			_advance(1.0 / 24.0)
		var cp: Vector3 = fr[1]
		cp.y = height_at(cp.x, cp.z) + cp.y
		camera.position = cp
		var lp: Vector3 = fr[2]
		lp.y = height_at(lp.x, lp.z) + lp.y
		camera.look_at(lp, Vector3.UP)
		await _capture(out_dir + "/still_" + fr[0] + "_before.png")
		legacy_facing = false
		_set_quality(true)
		_advance_fauna(0.0)
		_advance_atmo(0.0)
		await _capture(out_dir + "/still_" + fr[0] + "_after.png")
	print("STILLS DONE")
	get_tree().quit()

func _run_movie() -> void:
	# Normal-speed proof tour: dt = 1/8 per frame, played at 8 fps (normal speed, CPU render).
	# HUD off. Plain labels are burned in by the proof script, not HUD.
	set_process(false)
	get_window().size = Vector2i(720, 405)
	env.glow_enabled = false  # llvmpipe proof render cost; grade kept
	after_mode = true
	upgrade_mode = true
	apply_planet(0)
	var shots = [
		# seconds, cam pos, look at, planet, legacy_backward_before
		[3.0, Vector3(0, 3.0, -6), Vector3(0, 1.2, -21), 0, true],
		[3.0, Vector3(0, 3.0, -6), Vector3(0, 1.2, -21), 0, false],
		[3.0, Vector3(0, 3.4, -3), Vector3(0, 1.0, -16), 0, false],
		[2.6, Vector3(6.0, 2.8, 1.5), Vector3(-1.0, 0.4, -7.5), 0, false],
		[2.6, Vector3(-16, 3, 12), Vector3(8, 1.5, -12), 1, false],
		[2.6, Vector3(18, 4.5, 16), Vector3(-8, 1.5, -16), 2, false],
		[2.6, Vector3(0, 9, 34), Vector3(0, 3, -14), 0, false],
		[2.6, Vector3(30, 7, 30), Vector3(0, 2.5, -20), 3, false],
	]
	var frame := 0
	for shot in shots:
		legacy_facing = bool(shot[4])
		_set_quality(not legacy_facing)
		if int(shot[3]) != planet_idx:
			apply_planet(int(shot[3]))
		var frames := int(float(shot[0]) * 8.0)
		var cam0: Vector3 = shot[1]
		var look0: Vector3 = shot[2]
		for k in frames:
			var f: float = float(k) / float(max(frames - 1, 1))
			var cp := cam0 + Vector3(sin(f * 1.2) * 2.2, sin(f * PI) * 0.8, -f * 2.0)
			cp.y = height_at(cp.x, cp.z) + cam0.y
			camera.position = cp
			var lp := look0 + Vector3(sin(f * 2.0) * 1.2, 0, 0)
			lp.y = height_at(lp.x, lp.z) + look0.y
			camera.look_at(lp, Vector3.UP)
			_advance(1.0 / 8.0)
			await _capture(out_dir + "/frame_%03d.png" % frame)
			frame += 1
	legacy_facing = false
	_set_quality(true)
	var f2 := FileAccess.open(out_dir + "/telemetry_proof.json", FileAccess.WRITE)
	f2.store_string(JSON.stringify(_telemetry("movie"), "	"))
	print("MOVIE DONE frames=", frame)
	get_tree().quit()

# ================= MARINE LIFE SYSTEM (Muse Fringe, Dec 23 2026) =================
# Owner order: fish/marine/sea creatures/fauna HQ, water GTA6 quality,
# everything GTA6 quality, lawful any way. Real models only (Mint CC0 +
# Smithsonian CC0 held), NO flat procedural shapes, 0 GTA/NMS files.
# Schools = boids (separation/alignment/cohesion) + orbit target.
# Facing = velocity for every mover (gate recorded per frame).
# Reef basin offshore SE; violet ocean Thokaor-23 is the hero roster.
var marine_root: Node3D
var marine_agents: Array = []   # boid school fish
var marine_singles: Array = []  # orbit swimmers / jelly / shore
var marine_benthic: Array = []  # seabed wanderers
var marine_reef: Array = []     # coral/anemone/sand-dollar (sway only)
var marine_mats: Array = []
var marine_counts := {}
var marine_under := false
var marine_gate := {}
const REEF := Vector3(82.0, 0.0, 82.0)
const WATER_Y := 0.15
# species, plain name, shader mode, length m, count, orbit r, depth y,
# speed m/s, planets (0 lush,1 savanna,2 violet_ocean,3 crystal,4 ember,5 frost)
const MARINE_SCHOOLS := [
	["clownfish", "Clownfish", 0.0, 0.55, 22, 13.0, -1.6, 1.5, [0, 2, 3]],
	["yellow-tang", "Yellow tang", 0.0, 0.5, 24, 16.0, -2.0, 1.7, [0, 2, 3]],
	["goldfish", "Goldfish", 0.0, 0.5, 18, 11.0, -1.3, 1.3, [0, 1, 2]],
	["koi-fish", "Koi", 0.0, 0.85, 16, 18.0, -1.1, 1.4, [0, 2, 5]],
	["parrotfish", "Parrotfish", 0.0, 0.8, 14, 15.0, -2.4, 1.5, [0, 2, 3]],
	["discus-fish", "Discus fish", 0.0, 0.55, 14, 12.0, -1.9, 1.2, [0, 2, 4]],
	["betta-fish", "Betta fish", 0.0, 0.45, 10, 10.0, -1.4, 1.1, [0, 2, 4]],
	["pufferfish", "Pufferfish", 0.0, 0.6, 10, 14.0, -2.2, 1.0, [1, 2, 3]],
	["lionfish", "Lionfish", 0.0, 0.7, 8, 17.0, -2.8, 0.9, [2, 3, 4]],
]
const MARINE_SINGLES := [
	["great-white-shark", "Great white shark", 0.0, 5.2, 1, 24.0, -2.6, 2.6, [0, 1, 2, 3]],
	["hammerhead-shark", "Hammerhead shark", 0.0, 4.2, 2, 21.0, -2.2, 2.3, [0, 2, 3]],
	["tiger-shark", "Tiger shark", 0.0, 4.6, 1, 26.0, -3.0, 2.4, [1, 2, 4]],
	["whale-shark", "Whale shark", 0.0, 8.5, 1, 30.0, -2.4, 1.8, [0, 2, 3]],
	["swordfish", "Swordfish", 0.0, 3.6, 1, 20.0, -1.8, 3.4, [1, 2]],
	["sailfish", "Sailfish", 0.0, 3.2, 2, 19.0, -1.6, 3.6, [0, 2, 3]],
	["halibut", "Halibut", 0.0, 1.8, 2, 12.0, -4.6, 0.9, [2, 3, 5]],
	["dunkleosteus-armored-fish", "Dunkleosteus", 0.0, 4.4, 1, 23.0, -3.4, 2.0, [2, 4]],
	["giant-manta-ray", "Giant manta ray", 2.0, 6.5, 1, 22.0, -2.0, 2.0, [0, 2, 3]],
	["spotted-eagle-ray", "Spotted eagle ray", 2.0, 3.4, 2, 18.0, -2.6, 2.1, [0, 2, 3]],
	["green-sea-turtle", "Green sea turtle", 3.0, 1.7, 3, 15.0, -1.5, 1.2, [0, 1, 2, 3]],
	["humpback-whale", "Humpback whale", 1.0, 13.0, 1, 36.0, -3.2, 2.2, [0, 2, 3, 5]],
	["sperm-whale", "Sperm whale", 1.0, 12.0, 1, 38.0, -4.2, 2.0, [2, 3, 5]],
	["beluga-whale", "Beluga whale", 1.0, 4.6, 2, 24.0, -1.9, 2.2, [2, 3, 5]],
	["bottlenose-dolphin", "Bottlenose dolphin", 1.0, 2.9, 4, 20.0, -1.2, 3.8, [0, 1, 2, 3]],
	["spinner-dolphin", "Spinner dolphin", 1.0, 2.4, 4, 22.0, -1.1, 4.0, [0, 2, 3]],
	["orca", "Orca", 1.0, 7.5, 2, 30.0, -2.2, 3.2, [2, 3, 5]],
	["narwhal", "Narwhal", 1.0, 4.8, 1, 26.0, -2.8, 2.1, [2, 5]],
	["manatee", "Manatee", 1.0, 3.6, 2, 16.0, -1.7, 1.0, [0, 1, 2]],
	["common-octopus", "Common octopus", 5.0, 1.9, 2, 13.0, -4.4, 0.7, [0, 2, 3, 4]],
	["giant-squid", "Giant squid", 5.0, 6.0, 1, 28.0, -3.8, 2.4, [2, 4, 5]],
	["cuttlefish", "Cuttlefish", 5.0, 0.9, 3, 14.0, -2.9, 1.1, [0, 2, 3]],
	["moon-jellyfish", "Moon jellyfish", 4.0, 1.1, 7, 15.0, -1.8, 0.35, [0, 2, 3, 5]],
	["box-jellyfish", "Box jellyfish", 4.0, 0.9, 5, 18.0, -2.3, 0.4, [1, 2, 4]],
	["cartoon-mosasaurus", "Mosasaurus", 0.0, 7.0, 1, 32.0, -3.0, 2.5, [2, 4]],
	["cartoon-plesiosaur", "Plesiosaur", 3.0, 5.5, 1, 29.0, -2.5, 1.9, [2, 3]],
	["low-poly-penguin", "Penguin (swimming)", 3.0, 1.1, 4, 17.0, -0.9, 2.6, [3, 5, 2]],
	["cartoon-crocodile", "Crocodile (surface swim)", 0.0, 3.8, 1, 14.0, -0.35, 1.2, [0, 1, 2]],
	["cartoon-hippo", "Hippo (surface swim)", 3.0, 3.4, 1, 12.0, -0.55, 0.9, [0, 1, 2]],
	["low-poly-frog", "Frog (surface swim)", 3.0, 0.55, 4, 9.0, -0.25, 0.8, [0, 2]],
]
const MARINE_BENTHIC := [
	["blue_crab", "Blue crab", 7.0, 0.85, 5, [0, 1, 2, 3]],
	["red-crab", "Red crab", 7.0, 0.8, 4, [1, 2, 4]],
	["fiddler-crab", "Fiddler crab", 7.0, 0.6, 5, [0, 2, 3]],
	["hermit-crab", "Hermit crab", 7.0, 0.65, 4, [0, 2, 3]],
	["horseshoe-crab", "Horseshoe crab", 7.0, 0.9, 3, [2, 3, 5]],
	["shrimp", "Shrimp", 7.0, 0.5, 7, [0, 2, 3]],
	["mantis_shrimp", "Mantis shrimp", 7.0, 0.75, 3, [2, 3, 4]],
]
const MARINE_REEF := [
	["brain-coral", "Brain coral", 1.6, 10, [0, 2, 3]],
	["staghorn-coral", "Staghorn coral", 2.0, 12, [0, 2, 3]],
	["sea-anemone", "Sea anemone", 1.1, 10, [0, 2, 3, 4]],
	["sand-dollar", "Sand dollar", 0.55, 8, [0, 1, 2, 3, 5]],
]
# Pitch corrections from probe eye-check: posed/upright source bodies
# levelled so the head/spine leads along velocity (radians about local X).
const MARINE_PITCH := {"giant-squid": 1.5708, "cartoon-crocodile": 1.35,
	"low-poly-penguin": 1.35, "beluga-whale": 0.45, "humpback-whale": -0.30,
	"orca": 0.35, "bottlenose-dolphin": 0.18, "spinner-dolphin": 0.15}
func _marine_native_fwd(species: String) -> Vector3:
	var base := Vector3(0, 0, -1) if _forward_offset(species) != 0.0 else Vector3(0, 0, 1)
	var pitch: float = MARINE_PITCH.get(species, 0.0)
	if pitch != 0.0:
		return (Basis(Vector3.RIGHT, -pitch) * base).normalized()
	return base
var marine_shader: Shader
func _apply_marine_shader(node: Node, mode: float, phase: float, speed: float, amp: float, species: String) -> void:
	if marine_shader == null:
		marine_shader = load("res://marine.gdshader")
	for mi in node.find_children("*", "MeshInstance3D", true, false):
		var m := mi as MeshInstance3D
		if m.mesh == null:
			continue
		m.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		for surf in m.mesh.get_surface_count():
			var orig: Material = m.get_surface_override_material(surf)
			if orig == null:
				orig = m.mesh.surface_get_material(surf)
			var sm := ShaderMaterial.new()
			sm.shader = marine_shader
			var alb := Color(1, 1, 1)
			if orig is StandardMaterial3D:
				alb = (orig as StandardMaterial3D).albedo_color
				if (orig as StandardMaterial3D).albedo_texture:
					sm.set_shader_parameter("albedo_tex", (orig as StandardMaterial3D).albedo_texture)
				if (orig as StandardMaterial3D).transparency != BaseMaterial3D.TRANSPARENCY_DISABLED:
					sm.set_shader_parameter("alpha_scissor", 0.35)
			sm.set_shader_parameter("tint", alb)
			sm.set_shader_parameter("mode", mode)
			sm.set_shader_parameter("phase", phase)
			sm.set_shader_parameter("speed", speed)
			sm.set_shader_parameter("amp", amp)
			sm.set_shader_parameter("head_sign", -1.0 if _forward_offset(species) != 0.0 else 1.0)
			m.set_surface_override_material(surf, sm)
			marine_mats.append(sm)
func _load_marine(species: String, scale_v: float) -> Node3D:
	var n: Node3D = load("res://assets/marine/" + species + ".glb").instantiate()
	n.scale = Vector3.ONE * scale_v
	return n
func _marine_basis(dir: Vector3, species: String, bank: float) -> Basis:
	# Local head axis (+Z probed, -Z for offset species) aligned to velocity.
	var fwd := dir.normalized()
	var z_ax := -fwd if _forward_offset(species) != 0.0 else fwd
	var x_ax := Vector3.UP.cross(z_ax)
	if x_ax.length() < 0.01:
		x_ax = Vector3.RIGHT
	x_ax = x_ax.normalized()
	var y_ax := z_ax.cross(x_ax).normalized()
	var b := Basis(x_ax, y_ax, z_ax)
	if bank != 0.0:
		b = b.rotated(fwd, bank)
	var pitch: float = MARINE_PITCH.get(species, 0.0)
	if pitch != 0.0:
		b = b * Basis(Vector3.RIGHT, pitch)
	return b
func _record_marine_gate(species: String, node: Node3D, vel: Vector3, native_fwd: Vector3) -> void:
	if not gate_recording:
		return
	if vel.length() < 0.01:
		return
	var f: Vector3 = (node.transform.basis * native_fwd).normalized()
	var d: float = f.dot(vel.normalized())
	var st: Dictionary = marine_gate.get(species, {"min": 9.0, "sum": 0.0, "n": 0})
	st["min"] = min(float(st["min"]), d)
	st["sum"] = float(st["sum"]) + d
	st["n"] = int(st["n"]) + 1
	marine_gate[species] = st
func _build_marine() -> void:
	marine_root = Node3D.new()
	marine_root.name = "MarineLife"
	add_child(marine_root)
	# --- boid schools ---
	for def in MARINE_SCHOOLS:
		var species: String = def[0]
		var mode: float = def[2]
		var scale_v: float = def[3]
		var count: int = def[4]
		marine_counts[species] = count
		for i in count:
			var n := _load_marine(species, scale_v * rng.randf_range(0.85, 1.15))
			var und_hz: float = clamp(def[7] / max(scale_v, 0.2) * 1.35, 2.2, 7.5)
			_apply_marine_shader(n, mode, rng.randf() * TAU, TAU * und_hz * 0.5, 0.085, species)
			var a := rng.randf() * TAU
			var r: float = def[5] + rng.randfn(0, 2.5)
			n.position = REEF + Vector3(cos(a) * r, def[6] + rng.randfn(0, 0.5), sin(a) * r)
			n.set_meta("planets", def[8])
			marine_root.add_child(n)
			var tang := Vector3(-sin(a), 0, cos(a))
			marine_agents.append({"node": n, "species": species, "vel": tang * def[7],
				"orbit_r": def[5], "depth": def[6], "speed": def[7],
				"phase": rng.randf() * TAU, "amp": 0.085, "und_hz": und_hz})
	# --- singles: orbit swimmers, jelly, shore surface swimmers ---
	for def in MARINE_SINGLES:
		var species: String = def[0]
		var mode: float = def[2]
		var scale_v: float = def[3]
		var count: int = def[4]
		marine_counts[species] = count
		for i in count:
			var n := _load_marine(species, scale_v * rng.randf_range(0.9, 1.1))
			var und_hz: float = clamp(def[7] / max(scale_v, 0.3) * 1.1, 0.55, 5.5)
			if mode == 4.0:
				und_hz = 0.85
			var amp_v := 0.075
			if mode == 2.0:
				amp_v = 0.10
			elif mode == 4.0:
				amp_v = 0.06
			_apply_marine_shader(n, mode, rng.randf() * TAU, TAU * und_hz * 0.5, amp_v, species)
			n.set_meta("planets", def[8])
			marine_root.add_child(n)
			marine_singles.append({"node": n, "species": species, "mode": mode,
				"orbit_r": def[5] * rng.randf_range(0.92, 1.08), "depth": def[6],
				"speed": def[7], "phase": rng.randf() * TAU,
				"dir_sign": 1.0 if i % 2 == 0 else -1.0, "amp": amp_v, "und_hz": und_hz,
				"breach": species in ["bottlenose-dolphin", "spinner-dolphin", "orca", "humpback-whale"]})
	# --- benthic wanderers on the seabed ---
	for def in MARINE_BENTHIC:
		var species: String = def[0]
		marine_counts[species] = def[4]
		for i in def[4]:
			var n := _load_marine(species, def[3] * rng.randf_range(0.85, 1.2))
			_apply_marine_shader(n, def[2], rng.randf() * TAU, 7.0, 0.05, species)
			var a := rng.randf() * TAU
			var r := rng.randf_range(6.0, 26.0)
			var px := REEF.x + cos(a) * r
			var pz := REEF.z + sin(a) * r
			n.position = Vector3(px, height_at(px, pz) + def[3] * 0.32, pz)
			n.set_meta("planets", def[5])
			marine_root.add_child(n)
			marine_benthic.append({"node": n, "species": species,
				"heading": rng.randf() * TAU, "phase": rng.randf() * TAU,
				"scale_v": def[3], "speed": 0.32})
	# --- reef: coral / anemone / sand dollar, current sway ---
	for def in MARINE_REEF:
		var species: String = def[0]
		marine_counts[species] = def[3]
		for i in def[3]:
			var n := _load_marine(species, def[2] * rng.randf_range(0.7, 1.5))
			_apply_marine_shader(n, 6.0, rng.randf() * TAU, 1.0, 0.03, species)
			var a := rng.randf() * TAU
			var r := rng.randf_range(4.0, 27.0)
			var px := REEF.x + cos(a) * r
			var pz := REEF.z + sin(a) * r
			n.position = Vector3(px, height_at(px, pz) + def[2] * 0.30, pz)
			n.rotation.y = rng.randf() * TAU
			if species == "sand-dollar":
				n.rotation.z = PI / 2.0  # disc normal X in source; lie flat
			n.set_meta("planets", def[4])
			marine_root.add_child(n)
			marine_reef.append({"node": n, "species": species})
	_build_underwater_fx()
	_advance_marine(0.0)
func _build_underwater_fx() -> void:
	# God-ray shafts: soft additive quads tilted along the sun, reef only.
	var shaft_shader: Shader = load("res://shaft.gdshader")
	for i in 12:
		var mi := MeshInstance3D.new()
		var q := QuadMesh.new()
		q.size = Vector2(rng.randf_range(1.6, 3.6), 9.0)
		mi.mesh = q
		var m := ShaderMaterial.new()
		m.shader = shaft_shader
		m.set_shader_parameter("tint", Color(0.75, 0.92, 1.0))
		m.set_shader_parameter("intensity", 0.075)
		mi.material_override = m
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := rng.randf() * TAU
		var r := rng.randf_range(3.0, 24.0)
		mi.position = REEF + Vector3(cos(a) * r, -2.6, sin(a) * r)
		mi.rotation_degrees = Vector3(18, rng.randf() * 180.0, 12)
		mi.set_meta("planets", [0, 1, 2, 3, 4, 5])
		marine_root.add_child(mi)
	# Bubbles from reef vents + marine snow (particles, not shapes-as-animals).
	for vent in 3:
		var p := CPUParticles3D.new()
		p.amount = 90
		p.lifetime = 4.5
		p.emission_shape = CPUParticles3D.EMISSION_SHAPE_SPHERE
		p.emission_sphere_radius = 0.7
		p.direction = Vector3(0, 1, 0)
		p.spread = 14.0
		p.initial_velocity_min = 0.7
		p.initial_velocity_max = 1.4
		p.gravity = Vector3(0, 0.55, 0)
		p.scale_amount_min = 0.02
		p.scale_amount_max = 0.07
		var sm := SphereMesh.new()
		sm.radius = 0.5
		sm.height = 1.0
		sm.radial_segments = 8
		sm.rings = 6
		var bm := StandardMaterial3D.new()
		bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		bm.albedo_color = Color(0.85, 0.95, 1.0, 0.35)
		bm.roughness = 0.05
		bm.metallic = 0.1
		sm.material = bm
		p.mesh = sm
		var a := vent * TAU / 3.0 + 0.6
		var px := REEF.x + cos(a) * 11.0
		var pz := REEF.z + sin(a) * 11.0
		p.position = Vector3(px, height_at(px, pz) + 0.6, pz)
		p.set_meta("planets", [0, 1, 2, 3, 4, 5])
		marine_root.add_child(p)
	var snow := CPUParticles3D.new()
	snow.amount = 420
	snow.lifetime = 9.0
	snow.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	snow.emission_box_extents = Vector3(30, 3.2, 30)
	snow.direction = Vector3(0, -1, 0)
	snow.spread = 25.0
	snow.initial_velocity_min = 0.05
	snow.initial_velocity_max = 0.22
	snow.gravity = Vector3(0.03, -0.035, 0.02)
	snow.scale_amount_min = 0.012
	snow.scale_amount_max = 0.035
	var sm2 := SphereMesh.new()
	sm2.radius = 0.5
	sm2.height = 1.0
	sm2.radial_segments = 6
	sm2.rings = 4
	var nm := StandardMaterial3D.new()
	nm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	nm.albedo_color = Color(0.9, 0.97, 1.0, 0.5)
	nm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	sm2.material = nm
	snow.mesh = sm2
	snow.position = REEF + Vector3(0, -1.6, 0)
	snow.set_meta("planets", [0, 1, 2, 3, 4, 5])
	marine_root.add_child(snow)
func _marine_apply_planet(idx: int) -> void:
	# Per-planet water roster: violet ocean (2) carries the full hero set.
	if marine_root == null:
		return
	for child in marine_root.get_children():
		if child.has_meta("planets"):
			child.visible = idx in child.get_meta("planets")
	var clarity: float = [0.82, 0.68, 0.95, 0.9, 0.55, 0.78][idx]
	water_mat.set_shader_parameter("clarity", clarity)
	var pal: Dictionary = presets[idx]["palette"]
	var caustic := _col(pal["water_shallow"]).lerp(Color(0.8, 0.95, 1.0), 0.55)
	ground_mat.set_shader_parameter("caustic_tint", caustic)
	for m in marine_mats:
		(m as ShaderMaterial).set_shader_parameter("caustic_tint", caustic)
		(m as ShaderMaterial).set_shader_parameter("caustic_amt", 0.42 if idx == 2 else 0.3)
func _advance_marine(dt: float) -> void:
	if marine_root == null:
		return
	# --- boids: separation / alignment / cohesion + reef orbit + depth ---
	var by_species := {}
	for ag in marine_agents:
		if not by_species.has(ag["species"]):
			by_species[ag["species"]] = []
		by_species[ag["species"]].append(ag)
	for ag in marine_agents:
		var node: Node3D = ag["node"]
		if not node.visible:
			continue
		var pos: Vector3 = node.position
		var vel: Vector3 = ag["vel"]
		var sep := Vector3.ZERO
		var ali := Vector3.ZERO
		var coh := Vector3.ZERO
		var nb := 0
		for other in by_species[ag["species"]]:
			if other == ag:
				continue
			var op: Vector3 = (other["node"] as Node3D).position
			var d := pos.distance_to(op)
			if d < 3.2 and d > 0.001:
				ali += other["vel"]
				coh += op
				nb += 1
				if d < 0.85:
					sep += (pos - op).normalized() * (0.85 - d) * 2.4
		var steer := sep * 2.2
		if nb > 0:
			steer += ((ali / nb).normalized() * ag["speed"] - vel) * 0.55
			steer += ((coh / nb) - pos).normalized() * 0.5
		# orbit target: tangential flow around reef at preferred radius/depth
		var rel := Vector3(pos.x - REEF.x, 0, pos.z - REEF.z)
		var dist: float = maxf(rel.length(), 0.1)
		var tang := Vector3(-rel.z, 0, rel.x).normalized()
		var radial_err: float = dist - float(ag["orbit_r"])
		var target_vel: Vector3 = tang * ag["speed"] - rel.normalized() * clamp(radial_err * 0.35, -0.8, 0.8)
		target_vel.y = clamp((ag["depth"] + sin(t * 0.7 + ag["phase"]) * 0.35 - pos.y) * 0.8, -0.7, 0.7)
		steer += (target_vel - vel) * 0.85
		vel += steer * dt
		var sp := vel.length()
		var want: float = ag["speed"]
		if sp > 0.01:
			vel = vel.normalized() * clamp(sp, want * 0.65, want * 1.45)
		ag["vel"] = vel
		pos += vel * dt
		pos.y = clamp(pos.y, height_at(pos.x, pos.z) + 0.45, WATER_Y - 0.35)
		node.position = pos
		var bank: float = clamp(-steer.dot(Vector3.UP.cross(vel.normalized())) * 0.12, -0.5, 0.5)
		node.transform.basis = _marine_basis(vel, ag["species"], bank).scaled(node.scale)
		_record_marine_gate(ag["species"], node, vel, _marine_native_fwd(ag["species"]))
	# --- singles: analytic orbit, velocity = derivative, facing = velocity ---
	for sg in marine_singles:
		var node: Node3D = sg["node"]
		if not node.visible:
			continue
		var mode: float = sg["mode"]
		var r: float = sg["orbit_r"]
		var omega: float = sg["speed"] / max(r, 1.0) * sg["dir_sign"]
		var a: float = sg["phase"] + t * omega
		var y: float = sg["depth"] + sin(t * 0.55 + sg["phase"] * 2.0) * 0.4
		var vy := cos(t * 0.55 + sg["phase"] * 2.0) * 0.22
		if sg["breach"]:
			# porpoising: periodic arc breaking the surface, nose along arc
			var bp: float = fmod(t * 0.14 + sg["phase"], 1.0)
			if bp < 0.22:
				var f: float = bp / 0.22
				y = lerpf(sg["depth"], 0.55, sin(f * PI))
				vy = cos(f * PI) * PI * (0.55 - sg["depth"]) / (0.22 / 0.14)
		if mode == 4.0:
			# jellyfish: slow drift + bell-pulse vertical bob, bell (+Y) leads
			y = sg["depth"] + sin(t * 0.85 + sg["phase"]) * 0.55
			vy = cos(t * 0.85 + sg["phase"]) * 0.47
		var pos := REEF + Vector3(cos(a) * r, y, sin(a) * r)
		var vel := Vector3(-sin(a) * r * omega, vy, cos(a) * r * omega)
		node.position = pos
		if mode == 4.0:
			var up := vel.normalized()
			var x_ax := Vector3(0, 0, 1).cross(up)
			if x_ax.length() < 0.01:
				x_ax = Vector3.RIGHT
			x_ax = x_ax.normalized()
			var z_ax := x_ax.cross(up).normalized()
			node.transform.basis = Basis(x_ax, up, z_ax).scaled(node.scale)
			_record_marine_gate(sg["species"], node, vel, Vector3.UP)
		else:
			var bank2: float = 0.16 * sg["dir_sign"]
			node.transform.basis = _marine_basis(vel, sg["species"], bank2).scaled(node.scale)
			_record_marine_gate(sg["species"], node, vel, _marine_native_fwd(sg["species"]))
	# --- benthic: wander seabed; crabs walk sideways (real crab gait) ---
	for bt in marine_benthic:
		var node: Node3D = bt["node"]
		if not node.visible:
			continue
		var heading: float = bt["heading"] + sin(t * 0.23 + bt["phase"]) * dt * 0.6
		# steer back toward reef if straying
		var rel := Vector2(node.position.x - REEF.x, node.position.z - REEF.z)
		if rel.length() > 27.0:
			var home_a := atan2(-rel.y, -rel.x)
			heading = lerp_angle(heading, home_a, dt * 0.8)
		bt["heading"] = heading
		var dir := Vector3(cos(heading), 0, sin(heading))
		var pos: Vector3 = node.position + dir * bt["speed"] * dt
		pos.y = height_at(pos.x, pos.z) + bt["scale_v"] * 0.32
		node.position = pos
		var crab_sideways: bool = bt["species"] in ["blue_crab", "red-crab", "fiddler-crab", "hermit-crab", "horseshoe-crab"]
		if crab_sideways:
			# body faces outward, travel along local +X (sideways, as crabs do)
			var x_ax := dir
			var z_ax := x_ax.cross(Vector3.UP).normalized()
			node.transform.basis = Basis(x_ax, Vector3.UP, z_ax).scaled(node.scale)
			_record_marine_gate(bt["species"], node, dir, Vector3.RIGHT)
		else:
			node.transform.basis = _marine_basis(dir, bt["species"], 0.0).scaled(node.scale)
			_record_marine_gate(bt["species"], node, dir, _marine_native_fwd(bt["species"]))
	# --- underwater environment: depth fog + blue-green absorption ---
	var under_now: bool = camera != null and camera.position.y < WATER_Y
	if under_now != marine_under:
		marine_under = under_now
		if marine_under:
			var pal: Dictionary = presets[planet_idx]["palette"]
			var fog_c := _col(pal["water_deep"]).lerp(_col(pal["water_shallow"]), 0.45)
			env.background_mode = Environment.BG_COLOR
			env.background_color = fog_c
			env.ambient_light_source = Environment.AMBIENT_SOURCE_COLOR
			env.ambient_light_color = fog_c.lerp(Color(0.7, 0.9, 1.0), 0.4)
			env.ambient_light_energy = 0.75
			env.set("fog_enabled", true)
			env.set("fog_light_color", fog_c)
			env.set("fog_density", 0.038)
			env.set("fog_sky_affect", 1.0)
		else:
			apply_planet(planet_idx)
func _marine_telemetry() -> Dictionary:
	var total := 0
	for k in marine_counts:
		total += int(marine_counts[k])
	var roster := {}
	for i in 6:
		var names: Array = []
		var n_ind := 0
		for def in MARINE_SCHOOLS + MARINE_SINGLES + MARINE_BENTHIC + MARINE_REEF:
			var planets: Array = def[def.size() - 1]
			if i in planets:
				names.append(def[1])
				n_ind += int(marine_counts.get(def[0], 0))
		roster[presets[i]["name"]] = {"species": names, "species_count": names.size(), "individuals": n_ind}
	return {"species_total": marine_counts.size(), "individuals_total": total,
		"counts": marine_counts, "per_planet_roster": roster,
		"reef_center": [REEF.x, REEF.z], "water_y": WATER_Y,
		"seahorse": "NOT HELD - no lawful CC0 model found on Mint (probed 7 slugs, all 404); not faked with a procedural shape"}
func _run_marine_gate() -> void:
	set_process(false)
	apply_planet(2)  # violet ocean hero roster = all 50 species
	gate_recording = true
	marine_gate = {}
	for k in 900:
		_advance(1.0 / 60.0)
	gate_recording = false
	var rows := {}
	var worst := 9.0
	for sp in marine_gate:
		var st: Dictionary = marine_gate[sp]
		var mean: float = float(st["sum"]) / max(int(st["n"]), 1)
		rows[sp] = {"min_dot": float(st["min"]), "mean_dot": mean, "samples": int(st["n"])}
		worst = min(worst, float(st["min"]))
	# undulation gate: tail-tip lateral displacement / body length (shader amp)
	var und := {}
	for ag in marine_agents:
		und[ag["species"]] = {"amp_ratio": ag["amp"], "undulation_hz": ag["und_hz"]}
	for sg in marine_singles:
		und[sg["species"]] = {"amp_ratio": sg["amp"], "undulation_hz": sg["und_hz"]}
	var out := {"gate": "facing . velocity per marine animal per moving frame; law = 1 (crabs: sideways axis, jelly: bell axis)",
		"frames": 900, "dt": 1.0 / 60.0, "planet": presets[planet_idx]["name"],
		"species": rows, "species_count": rows.size(), "worst_min_dot": worst,
		"undulation": und, "telemetry": _marine_telemetry()}
	var f := FileAccess.open(out_dir + "/marine_gate.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(out, "\t"))
	print("MARINE GATE DONE worst_min_dot=", worst, " species=", rows.size())
	get_tree().quit()
func _run_marine_stills() -> void:
	set_process(false)
	get_window().size = Vector2i(960, 540)
	env.glow_enabled = false
	var framings = [
		["violet_surface", 2, REEF + Vector3(-20, 7.0, -16), REEF + Vector3(4, -1.0, 4)],
		["violet_under_schools", 2, REEF + Vector3(-15, -1.4, -13), REEF + Vector3(4, -2.0, 4)],
		["violet_under_heroes", 2, REEF + Vector3(-20, -2.2, 6), REEF + Vector3(6, -2.4, -2)],
		["violet_reef_floor", 2, REEF + Vector3(-9, -3.4, -9), REEF + Vector3(3, -5.2, 3)],
		["lush_surface", 0, REEF + Vector3(-21, 6.0, -17), REEF + Vector3(4, -0.5, 4)],
		["frost_under", 5, REEF + Vector3(-16, -1.8, -12), REEF + Vector3(5, -2.2, 3)],
		["island_mars_kevin", 2, Vector3(15, 6.5, 21), Vector3(3, 5, -9)],
	]
	for fr in framings:
		apply_planet(int(fr[1]))
		for k in 40:
			_advance(1.0 / 24.0)
		camera.position = fr[2]
		camera.look_at(fr[3], Vector3.UP)
		_advance_marine(0.0)
		await _capture(out_dir + "/still_" + fr[0] + ".png")
	print("MARINE STILLS DONE")
	get_tree().quit()
func _run_marine_movie() -> void:
	# Normal-speed proof: dt = 1/8 per frame, played at 8 fps. HUD off.
	set_process(false)
	get_window().size = Vector2i(720, 405)
	env.glow_enabled = false
	var shots = [
		# seconds, planet, cam from, cam to, look at (reef-relative offsets)
		[3.0, 2, Vector3(-22, 7, -18), Vector3(-17, 5.0, -13), Vector3(4, -1, 4)],
		[3.5, 2, Vector3(-16, -1.3, -14), Vector3(-11, -1.7, -9), Vector3(5, -2.0, 5)],
		[3.5, 2, Vector3(-21, -2.0, 8), Vector3(-15, -2.4, 3), Vector3(7, -2.4, -3)],
		[3.0, 2, Vector3(-10, -3.2, -10), Vector3(-6.5, -3.8, -6.5), Vector3(4, -5.4, 4)],
		[3.0, 2, Vector3(14, -1.0, -18), Vector3(10, -1.4, -12), Vector3(-6, -1.8, 4)],
		[3.0, 0, Vector3(-22, 6, -18), Vector3(-17, 4.5, -13), Vector3(4, -0.5, 4)],
		[3.0, 5, Vector3(-17, -1.7, -13), Vector3(-12, -2.1, -8), Vector3(6, -2.2, 4)],
		[3.0, 2, Vector3(-40, 10, -38), Vector3(-33, 8, -30), Vector3(-30, 2, -30)],
	]
	var frame := 0
	for shot in shots:
		apply_planet(int(shot[1]))
		var frames := int(float(shot[0]) * 8.0)
		for k in frames:
			var f: float = float(k) / float(max(frames - 1, 1))
			var cp: Vector3 = (shot[2] as Vector3).lerp(shot[3], f)
			# final wide shot looks back at island/Mars/Kevin instead of reef
			if frame >= 200:
				camera.position = Vector3(17, 7.5, 24).lerp(Vector3(14, 6.5, 20), f)
				camera.look_at(Vector3(3, 5, -9), Vector3.UP)
			else:
				camera.position = REEF + cp
				camera.look_at(REEF + (shot[4] as Vector3), Vector3.UP)
			_advance(1.0 / 8.0)
			await _capture(out_dir + "/frame_%03d.png" % frame)
			frame += 1
	var f2 := FileAccess.open(out_dir + "/telemetry_marine.json", FileAccess.WRITE)
	f2.store_string(JSON.stringify(_marine_telemetry(), "\t"))
	print("MARINE MOVIE DONE frames=", frame)
	get_tree().quit()
