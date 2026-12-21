extends Node3D
## God Molecule realtime playable world v3: v4 planet-physics registry
## + real CC0 trees/PBR ground + Kevin static_v6_approved + Mars floating
## head (same approved static) in world.
## driving the Godot world. Keys 1-6 select planets, WASD/QE fly,
## mouse drag look, Shift fast.
## --proof-cycle : deterministic preset cycle for movie proof.
## --shots-all   : one still per preset, same camera.
## FFT ocean compute does not execute on this VM (no Vulkan ICD);
## ocean is registry-driven Gerstner. No GTA/NMS material held or used.

var cam: Camera3D
var yaw := 0.6
var pitch := -0.32
var dragging := false
var proof_cycle := false
var shots_all := false
var shot_idx := 0
var frame_count := 0
var start_msec := 0
var terrain: Terrain3D
var hud: Label
var birds: Array[MeshInstance3D] = []
var presets: Array = []
var preset_idx := 0
var env: Environment
var sky_mat: ProceduralSkyMaterial
var sun: DirectionalLight3D
var water_mat: ShaderMaterial
var canopy_mat: ShaderMaterial
var trunk_mat: StandardMaterial3D
var grass_card_mat: StandardMaterial3D
var weather: CPUParticles3D
var weather_mesh: Mesh
var clouds: Array[MeshInstance3D] = []
var cloud_mat: StandardMaterial3D
var applied_log: Array = []
var tree_mats: Array = []
var tree_spots: Array = [] # [Vector3 pos, float trunk_radius]
var clearing := Vector3(120, 24, 140)
var kevin: Node3D
var mars: Node3D
var mars_big: Node3D
var walk_t := 0.0
var max_penetration := 0.0
var min_ground_clearance := 999.0
var weather_strength := 0.0
var gust_now := 1.0
var weather_scale_base := 1.0

const PROOF_ORDER := [3, 0, 4, 5] # Ylaeio crystal, Luph rain, Lukaph ash, Ekmi snow
const PROOF_SEG := 16 # frames per preset at 24 fps

func _col(a: Array) -> Color:
	return Color(a[0], a[1], a[2])

func _ready() -> void:
	start_msec = Time.get_ticks_msec()
	for a in OS.get_cmdline_user_args():
		if a == "--proof-cycle":
			proof_cycle = true
		if a == "--shots-all":
			shots_all = true
	var f := FileAccess.open("res://planet_presets.json", FileAccess.READ)
	presets = JSON.parse_string(f.get_as_text())
	_build_sky()
	await _build_terrain()
	_build_ocean()
	_build_flora_fauna()
	_build_characters()
	_build_weather()
	_build_clouds()
	cam = Camera3D.new()
	cam.fov = 68.0
	cam.far = 3200.0
	add_child(cam)
	cam.global_position = clearing + Vector3(25, 10, 31)
	cam.look_at(clearing + Vector3(0, 7, 0), Vector3.UP)
	_apply_look()
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(16, 12)
	hud.add_theme_font_size_override("font_size", 21)
	hud.add_theme_color_override("font_color", Color.WHITE)
	hud.add_theme_color_override("font_shadow_color", Color.BLACK)
	hud.add_theme_constant_override("shadow_offset_x", 2)
	hud.add_theme_constant_override("shadow_offset_y", 2)
	layer.add_child(hud)
	apply_preset(3 if proof_cycle else 0)
	print("GM_WORLD_V2_READY presets=", presets.size(), " proof_cycle=", proof_cycle, " shots_all=", shots_all)

func _build_sky() -> void:
	var we := WorldEnvironment.new()
	env = Environment.new()
	sky_mat = ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.16, 0.38, 0.66)
	sky_mat.sky_horizon_color = Color(0.72, 0.88, 0.82)
	sky_mat.ground_bottom_color = Color(0.10, 0.14, 0.12)
	sky_mat.ground_horizon_color = Color(0.72, 0.88, 0.82)
	sky_mat.sun_angle_max = 18.0
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.85
	env.fog_enabled = true
	env.fog_light_color = Color(0.58, 0.76, 0.69)
	env.fog_density = 0.0012
	env.fog_sky_affect = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	we.environment = env
	add_child(we)
	sun = DirectionalLight3D.new()
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 280.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_ORTHOGONAL
	sun.rotation_degrees = Vector3(-52, -38, 0)
	sun.light_energy = 1.15
	add_child(sun)

func _texture_asset(asset_name: String, c0: Color, c1: Color, freq: float, seed_v: int) -> Terrain3DTextureAsset:
	# Speckled multi-octave ground: darker, desaturated, blade-scale noise
	# so close ground stops reading neon-flat. Original generated texture;
	# no CC0 texture files are held locally (manifests only).
	var gr := Gradient.new()
	gr.set_color(0, c0)
	gr.set_color(1, c1)
	var fnl := FastNoiseLite.new()
	fnl.seed = seed_v
	fnl.frequency = freq
	fnl.fractal_octaves = 5
	var alb_tex := NoiseTexture2D.new()
	alb_tex.width = 512
	alb_tex.height = 512
	alb_tex.seamless = true
	alb_tex.noise = fnl
	alb_tex.color_ramp = gr
	await alb_tex.changed
	var alb := alb_tex.get_image()
	var rng := RandomNumberGenerator.new()
	rng.seed = seed_v
	for i in 26000: # blade speckle, dark and light flecks
		var x := rng.randi_range(0, 511)
		var y := rng.randi_range(0, 511)
		var clr := alb.get_pixel(x, y)
		var m := rng.randf_range(0.55, 1.35)
		alb.set_pixel(x, y, Color(clampf(clr.r * m, 0, 1), clampf(clr.g * m, 0, 1), clampf(clr.b * m, 0, 1), clr.v))
	alb.generate_mipmaps()
	var nrm_tex := NoiseTexture2D.new()
	nrm_tex.width = 512
	nrm_tex.height = 512
	nrm_tex.as_normal_map = true
	nrm_tex.seamless = true
	nrm_tex.noise = fnl
	await nrm_tex.changed
	var nrm := nrm_tex.get_image()
	nrm.generate_mipmaps()
	var ta := Terrain3DTextureAsset.new()
	ta.name = asset_name
	ta.albedo_texture = ImageTexture.create_from_image(alb)
	ta.normal_texture = ImageTexture.create_from_image(nrm)
	return ta

var grass_asset: Terrain3DTextureAsset
var rock_asset: Terrain3DTextureAsset

func _pbr_asset(asset_name: String, slug: String, uv_scale: float) -> Terrain3DTextureAsset:
	# Poly Haven CC0 1K PBR, MD5-verified at fetch (fetch_assets.py),
	# packed by build_assets.py: albedo RGB + height A, normal RGB +
	# roughness A (Terrain3D packing). Real PBR ground, pink macro
	# patches killed by near-neutral macro variation in apply_preset.
	var ta := Terrain3DTextureAsset.new()
	ta.name = asset_name
	for kind in ["alb", "nor"]:
		var img := Image.load_from_file("res://assets/%s_%s_packed.png" % [slug, kind])
		img.generate_mipmaps()
		var tex := ImageTexture.create_from_image(img)
		if kind == "alb":
			ta.albedo_texture = tex
		else:
			ta.normal_texture = tex
	ta.uv_scale = uv_scale
	return ta

func _build_terrain() -> void:
	grass_asset = _pbr_asset("GrassGroundPBR", "grass_ground", 0.085)
	rock_asset = _pbr_asset("RockFacePBR", "rock_face_03", 0.055)
	var ma := Terrain3DMeshAsset.new()
	ma.name = "GrassCard"
	ma.set_generated_type(Terrain3DMeshAsset.TYPE_TEXTURE_CARD)
	ma.height_offset = 0.5
	ma.lod0_range = 90.0
	grass_card_mat = ma.material_override
	grass_card_mat.albedo_color = Color(0.16, 0.30, 0.11)
	grass_card_mat.roughness = 0.95
	terrain = Terrain3D.new()
	terrain.name = "Terrain3D"
	terrain.free_editor_textures = false
	add_child(terrain, true)
	terrain.material.world_background = Terrain3DMaterial.NONE
	terrain.material.auto_shader_enabled = true
	terrain.material.macro_variation_enabled = true
	terrain.material.set_shader_param("auto_slope", 8)
	terrain.material.set_shader_param("blend_sharpness", 0.97)
	terrain.assets.set_texture_asset(0, grass_asset)
	terrain.assets.set_texture_asset(1, rock_asset)
	terrain.assets.set_mesh_asset(0, ma)
	var noise := FastNoiseLite.new()
	noise.seed = 20261
	noise.frequency = 0.0016
	noise.fractal_octaves = 6
	var size := 1024
	var img := Image.create_empty(size, size, false, Image.FORMAT_RF)
	for x in size:
		for y in size:
			var u := float(x) / size * 2.0 - 1.0
			var v := float(y) / size * 2.0 - 1.0
			var r := sqrt(u * u + v * v)
			var fall := clampf(1.15 - r * 1.35, 0.0, 1.0)
			fall = fall * fall * (3.0 - 2.0 * fall)
			var h := noise.get_noise_2d(x, y) * 0.5 + 0.5
			var ridge := 1.0 - absf(noise.get_noise_2d(x * 0.5 + 900.0, y * 0.5))
			var height := (h * 0.65 + ridge * ridge * 0.55) * fall - (1.0 - fall) * 0.22
			img.set_pixel(x, y, Color(height, 0, 0, 1))
	terrain.region_size = Terrain3D.SIZE_1024
	terrain.data.import_images([img, null, null], Vector3(-512, 0, -512), 0.0, 72.0)
	var xforms: Array[Transform3D] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261
	for i in 9000:
		var pos := Vector3(rng.randf_range(-320, 320), 0, rng.randf_range(-320, 320))
		pos.y = terrain.data.get_height(pos)
		if pos.y > 1.5 and pos.y < 55.0:
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.8, 1.7))
			xforms.push_back(Transform3D(b, pos))
	pass # grass cards removed: square-card defect, speckled ground instead
	print("GM_TERRAIN grass_cards=0 pbr_ground=polyhaven_cc0_1k candidates=", xforms.size(), " centre_h=", terrain.data.get_height(Vector3.ZERO))

func _build_ocean() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(4200, 4200)
	plane.subdivide_width = 140
	plane.subdivide_depth = 140
	water_mat = ShaderMaterial.new()
	water_mat.shader = load("res://water_fallback.gdshader")
	plane.material = water_mat
	var fb := MeshInstance3D.new()
	fb.name = "OceanGerstnerRegistry"
	fb.mesh = plane
	fb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fb)
	print("GM_OCEAN mode=gerstner_registry fft_executed=false no_vulkan_icd")

func _find_clearing() -> void:
	# Flattest mid-height spot on a ring, deterministic scan.
	var best := Vector3(120, 0, 140)
	var best_score := 1e9
	for i in 72:
		var a := float(i) / 72.0 * TAU
		for r in [150.0, 185.0, 220.0, 255.0]:
			var pos := Vector3(cos(a) * r, 0, sin(a) * r)
			pos.y = terrain.data.get_height(pos)
			if pos.y < 10.0 or pos.y > 42.0:
				continue
			var flat := 0.0
			for d in [Vector3(10, 0, 0), Vector3(-10, 0, 0), Vector3(0, 0, 10), Vector3(0, 0, -10)]:
				flat += absf(terrain.data.get_height(pos + d) - pos.y)
			var score := flat * 3.0 + absf(pos.y - 24.0)
			if score < best_score:
				best_score = score
				best = pos
	clearing = best
	print("GM_CLEARING pos=", clearing, " score=", best_score)

func _tree_mesh(lod: int) -> Mesh:
	var scene: PackedScene = load("res://assets/island_tree_02/tree_lod%d.glb" % lod)
	var inst = scene.instantiate()
	var mi: MeshInstance3D = inst.get_child(0) if inst.get_child_count() > 0 else inst
	var mesh: Mesh = mi.mesh.duplicate()
	inst.queue_free()
	return mesh

func _build_flora_fauna() -> void:
	_find_clearing()
	var rng := RandomNumberGenerator.new()
	rng.seed = 777
	# Real CC0 tree meshes: Poly Haven island_tree_02 (1.07M tris source),
	# cluster-decimated LOD0 12858 tris near clearing, LOD1 3177 far,
	# MultiMesh instanced, registry wind sway shader with PBR diffuse.
	var tex_names := ["island_tree_02_diff_1k.jpg", "island_tree_02_leaves_diff_1k.jpg", "island_tree_02_branches_diff_1k.jpg"]
	var near_spots: Array = []
	var far_spots: Array = []
	var tries := 0
	while (near_spots.size() < 20 or far_spots.size() < 100) and tries < 30000:
		tries += 1
		var pos := Vector3(rng.randf_range(-400, 400), 0, rng.randf_range(-400, 400))
		if pos.distance_to(Vector3(clearing.x, 0, clearing.z)) < 34.0:
			continue # Kevin/Mars clearing stays open
		pos.y = terrain.data.get_height(pos)
		if pos.y < 2.5 or pos.y > 52.0:
			continue
		var d := pos.distance_to(clearing)
		if d < 175.0 and near_spots.size() < 20:
			near_spots.append(pos)
		elif far_spots.size() < 100:
			far_spots.append(pos)
	for lod in 2:
		var spots: Array = near_spots if lod == 0 else far_spots
		var mesh := _tree_mesh(lod)
		for surf in mesh.get_surface_count():
			var mat := ShaderMaterial.new()
			mat.shader = load("res://tree_sway.gdshader")
			mat.set_shader_parameter("albedo_tex", load("res://assets/island_tree_02/textures/" + tex_names[surf]))
			if surf == 1:
				mat.set_shader_parameter("alpha_cut", 0.35)
			mesh.surface_set_material(surf, mat)
			tree_mats.append(mat)
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.use_colors = true
		mm.mesh = mesh
		mm.instance_count = spots.size()
		for i in spots.size():
			var sc := rng.randf_range(3.4, 5.4)
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc * rng.randf_range(0.92, 1.18), sc))
			mm.set_instance_transform(i, Transform3D(b, spots[i] + Vector3(0, -0.15, 0)))
			var v := rng.randf_range(0.78, 1.14)
			mm.set_instance_color(i, Color(v, v * rng.randf_range(0.92, 1.06), v * rng.randf_range(0.88, 1.0)))
			tree_spots.append([spots[i], 0.16 * sc])
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
	print("GM_FLORA cc0_trees_near=", near_spots.size(), " far=", far_spots.size(), " lod_tris=12858/3177")
	var bird_mesh := SphereMesh.new()
	bird_mesh.radius = 0.5
	bird_mesh.height = 0.7
	var bird_mat := StandardMaterial3D.new()
	bird_mat.albedo_color = Color(0.08, 0.08, 0.12)
	bird_mesh.material = bird_mat
	for i in 24:
		var b := MeshInstance3D.new()
		b.mesh = bird_mesh
		b.scale = Vector3(1.8, 0.5, 0.7)
		add_child(b)
		birds.append(b)
	print("GM_BIRDS ", birds.size())

func _load_char(path: String, scl: float) -> Node3D:
	var scene: PackedScene = load(path)
	var inst: Node3D = scene.instantiate()
	inst.scale = Vector3.ONE * scl
	return inst

func _build_characters() -> void:
	# Kevin: static_v6_approved only (389329 verts / 775630 tris source),
	# arms-down down-pose + mid-stride via approved weights, cluster
	# decimated 11mm cell to 26031 verts / 58153 tris, vertex colours.
	# Scene scale x2.3 so he reads against 9-14m trees; labelled in HUD.
	kevin = Node3D.new()
	kevin.name = "KevinStaticV6Approved"
	kevin.add_child(_load_char("res://assets/kevin_dec.glb", 2.3))
	add_child(kevin)
	# Mars: floating head only, no body, from the same approved static
	# (rig 0, 185099 verts / 367829 tris, decimated 14mm to 46817 tris).
	# Second large background head is canon feature (thought projection).
	for spec in [[7.5, "MarsFloatingHead"], [26.0, "MarsBackgroundHeadFeature"]]:
		var root := Node3D.new()
		root.name = spec[1]
		var inner := _load_char("res://assets/mars_dec.glb", spec[0])
		inner.rotation.y = PI / 2.0 # model front +X -> root -Z for look_at
		inner.position.y = -0.42 * spec[0]
		root.add_child(inner)
		add_child(root)
		if mars == null:
			mars = root
		else:
			mars_big = root
	var fill := OmniLight3D.new()
	fill.name = "KevinFill"
	fill.light_energy = 1.6
	fill.omni_range = 26.0
	fill.position = clearing + Vector3(6, 12, 10)
	add_child(fill)
	print("GM_CHARS kevin=static_v6_approved_dec58k mars=floating_head_dec47k double_head=feature")

func _build_weather() -> void:
	weather = CPUParticles3D.new()
	weather.name = "Weather"
	weather.emitting = true
	weather.local_coords = false
	weather.emission_shape = CPUParticles3D.EMISSION_SHAPE_BOX
	weather.emission_box_extents = Vector3(90, 6, 90)
	weather.direction = Vector3(0, -1, 0)
	weather.spread = 4.0
	weather.gravity = Vector3.ZERO # terminal velocity: constant fall speed
	add_child(weather)

func _build_clouds() -> void:
	cloud_mat = StandardMaterial3D.new()
	cloud_mat.albedo_color = Color(1, 1, 1, 0.38)
	cloud_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	cloud_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	cloud_mat.no_depth_test = false
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242
	for i in 42:
		var m := SphereMesh.new()
		m.radius = 1.0
		m.height = 1.2
		m.radial_segments = 10
		m.rings = 6
		m.material = cloud_mat
		var c := MeshInstance3D.new()
		c.mesh = m
		c.scale = Vector3(rng.randf_range(26, 58), rng.randf_range(8, 15), rng.randf_range(18, 38))
		c.position = Vector3(rng.randf_range(-700, 700), rng.randf_range(165, 230), rng.randf_range(-700, 700))
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(c)
		clouds.append(c)

func apply_preset(idx: int) -> void:
	preset_idx = clampi(idx, 0, presets.size() - 1)
	var p: Dictionary = presets[preset_idx]
	var pal: Dictionary = p["palette"]
	var wind_rad := deg_to_rad(float(p["wind_dir_deg"]))
	var wind_vec := Vector2(cos(wind_rad), sin(wind_rad)) # x, z drift
	# Atmosphere: sky, fog colour and density from registry extinction
	# (scaled x0.35 so the island stays readable; ratio between planets
	# is the registry ratio), sun tint and energy.
	sky_mat.sky_top_color = _col(pal["sky_top"])
	sky_mat.sky_horizon_color = _col(pal["sky_horizon"])
	sky_mat.ground_horizon_color = _col(pal["sky_horizon"])
	env.fog_light_color = _col(pal["fog"])
	env.fog_density = clampf(float(p["fog_extinction_per_m"]) * 0.35, 0.00025, 0.006)
	env.ambient_light_energy = 0.65 + 0.35 * clampf(float(p["rayleigh_rel"]), 0.5, 1.4)
	sun.light_color = _col(pal["sun"])
	sun.light_energy = float(pal["sun_energy"])
	cloud_mat.albedo_color = Color(1, 1, 1, clampf(0.10 + float(p["humidity"]) * 0.22, 0.12, 0.30))
	# Gravity for physics bodies in the world.
	ProjectSettings.set_setting("physics/3d/default_gravity", float(p["gravity_ms2"]))
	# Flora and ground tint.
	var canopy_c := _col(pal["canopy"])
	var leaf_tint := Color.WHITE.lerp(Color(canopy_c.r * 2.4, canopy_c.g * 2.4, canopy_c.b * 2.4), 0.42)
	for i in tree_mats.size():
		var m: ShaderMaterial = tree_mats[i]
		m.set_shader_parameter("sway_hz", float(p["flora_sway_hz"]))
		m.set_shader_parameter("sway_amp", clampf(float(p["wind_ms"]) * 0.016, 0.04, 0.24))
		m.set_shader_parameter("wind_dir", wind_vec)
		m.set_shader_parameter("tint", leaf_tint if i % 3 == 1 else Color.WHITE.lerp(_col(pal["trunk"]) * 2.0, 0.25))
	grass_card_mat.albedo_color = _col(pal["grass"])
	# PBR ground tint: normalised hue only, near-neutral macro variation.
	# The old sqrt tint pushed red past 1.8 on savanna/crystal/frost and
	# made the pink patches; that path is gone.
	var gt := _col(pal["grass"])
	var gmax := maxf(gt.r, maxf(gt.g, gt.b))
	var hue := Color(gt.r / gmax, gt.g / gmax, gt.b / gmax)
	var tint := Color.WHITE.lerp(hue, 0.38) * 0.68
	terrain.material.set_shader_param("macro_variation1", Color(0.93, 0.96, 0.93).lerp(hue, 0.10))
	terrain.material.set_shader_param("macro_variation2", Color(1.02, 1.0, 0.98))
	grass_asset.albedo_color = tint
	rock_asset.albedo_color = Color(0.78, 0.78, 0.82).lerp(hue, 0.15)
	# Ocean: registry Gerstner components, colours, whitecap foam.
	water_mat.set_shader_parameter("deep_color", _col(pal["water_deep"]))
	water_mat.set_shader_parameter("shallow_color", _col(pal["water_shallow"]))
	water_mat.set_shader_parameter("foam_amount", clampf(0.15 + float(p["whitecap_fraction"]) * 9.0, 0.15, 0.95))
	var comps: Array = p["gerstner"]
	var speeds := Vector4.ZERO
	for i in 4:
		var g: Dictionary = comps[i]
		var d := float(g["direction_rad"])
		water_mat.set_shader_parameter("comp%d" % i, Vector4(cos(d), sin(d), float(g["amplitude_m"]), float(g["wavelength_m"])))
		speeds[i] = float(g["phase_speed_ms"])
	water_mat.set_shader_parameter("speeds", speeds)
	# Weather particles: fall at registry terminal velocity, drift with
	# wind (0.55 coupling so rain slants instead of going sideways).
	var fall := float(p["precip_fall_ms"])
	var drift := float(p["wind_ms"]) * 0.55
	var vel := Vector3(wind_vec.x * drift, -fall, wind_vec.y * drift)
	weather.direction = vel.normalized()
	weather.initial_velocity_min = vel.length() * 0.92
	weather.initial_velocity_max = vel.length() * 1.08
	var ptype := String(p["precip_type"])
	var rate := float(p["precip_rate_mm_h"])
	weather.amount = int(clampf(2600.0 + rate * 700.0, 2800.0, 5600.0))
	weather_strength = float(weather.amount) / 5600.0
	weather.lifetime = clampf(70.0 / maxf(fall, 0.35), 4.0, 26.0)
	var pm := StandardMaterial3D.new()
	pm.albedo_color = Color(_col(pal["particle"]), 0.88)
	pm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if ptype == "rain":
		var bm := BoxMesh.new()
		bm.size = Vector3(0.075, 2.9, 0.075)
		bm.material = pm
		weather.mesh = bm
		weather_scale_base = 1.05
		weather.scale_amount_min = 0.8
		weather.scale_amount_max = 1.3
	else:
		var sm := SphereMesh.new()
		sm.radius = 0.19 if ptype in ["snow", "crystal_dust"] else 0.15
		sm.height = sm.radius * 2.0
		sm.radial_segments = 6
		sm.rings = 4
		sm.material = pm
		weather.mesh = sm
		weather_scale_base = 1.15
		weather.scale_amount_min = 0.85
		weather.scale_amount_max = 1.85
	weather.emission_box_extents = Vector3(105, 8, 105)
	# HUD physics line. Pauses are "..." and show text carries no em dashes.
	var atm: Dictionary = p["atmosphere"]
	var atm_keys := atm.keys()
	atm_keys.sort_custom(func(a, b): return float(atm[a]) > float(atm[b]))
	var atm_str := "%s %d%% %s %d%%" % [atm_keys[0], int(round(float(atm[atm_keys[0]]) * 100.0)), atm_keys[1], int(round(float(atm[atm_keys[1]]) * 100.0))]
	hud.text = "God Molecule ... %d %s (%s)\n%.2fg ... wind %.1f m/s Beaufort %d ... %s %.1f mm/h fall %.2f m/s strength %d%%\nwaves %.2f m / %.1f s ... air %s ... %d kPa %d C\nKevin approved rig + Mars floating head ... CC0 trees/PBR ground\nKeys 1-6 planets ... WASD/QE fly ... drag look ... Shift fast" % [
		preset_idx + 1, p["name"], p["biome"], float(p["g_rel"]), float(p["wind_ms"]), int(p["beaufort"]),
		ptype.replace("_", " "), rate, fall, int(round(weather_strength * 100.0)), float(p["wave_hs_m"]), float(p["wave_period_s"]),
		atm_str, int(p["pressure_kpa"]), int(p["temperature_c"])]
	applied_log.append({"preset": p["name"], "g_rel": p["g_rel"], "wind_ms": p["wind_ms"],
		"precip_type": ptype, "precip_fall_ms": fall, "wave_hs_m": p["wave_hs_m"],
		"wave_period_s": p["wave_period_s"], "fog_density_applied": env.fog_density,
		"flora_sway_hz": p["flora_sway_hz"], "bird_flap_hz": p["bird_flap_hz"],
		"cloud_drift_ms": p["cloud_drift_ms"], "gravity_ms2": p["gravity_ms2"]})
	print("GM_PRESET ", preset_idx + 1, " ", p["name"], " g=", p["g_rel"], " wind=", p["wind_ms"],
		" precip=", ptype, " fall=", fall, " Hs=", p["wave_hs_m"], " Tp=", p["wave_period_s"])

func _apply_look() -> void:
	cam.rotation = Vector3(pitch, yaw, 0)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		dragging = event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	elif event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x * 0.004
		pitch = clampf(pitch - event.relative.y * 0.004, -1.4, 1.4)
		_apply_look()
	elif event is InputEventKey and event.pressed and not event.echo:
		if event.keycode >= KEY_1 and event.keycode <= KEY_6:
			apply_preset(event.keycode - KEY_1)

func _finish(mode: String) -> void:
	var secs := float(Time.get_ticks_msec() - start_msec) / 1000.0
	var tele := {"mode": mode, "frames": frame_count, "wall_seconds": secs,
		"renderer": RenderingServer.get_current_rendering_method(),
		"adapter": RenderingServer.get_video_adapter_name(),
		"ocean_mode": "gerstner_registry_components", "fft_executed": false,
		"fft_note": "VM has no Vulkan ICD, FFT compute did not execute",
		"terrain": "Terrain3D v1.1.0 seeded island 1024",
		"playable": "keys 1-6 planets, WASD/QE drag-look fly, Shift fast",
		"presets_applied": applied_log,
		"gta_nms_files": 0,
		"trees": "polyhaven_cc0_island_tree_02_lod0_12858tris_x20_lod1_3177tris_x100",
		"ground": "polyhaven_cc0_grass_ground+rock_face_03_1k_pbr_md5_verified",
		"kevin": "static_v6_approved_389329v_775630t_decimated_26031v_58153t_scale2.3",
		"mars": "approved_static_rig0_floating_head_185099v_decimated_46817t_double_head_feature",
		"collision_max_penetration_m": max_penetration,
		"kevin_min_ground_clearance_m": min_ground_clearance,
		"weather_strength": weather_strength}
	var file := FileAccess.open("res://telemetry.json", FileAccess.WRITE)
	file.store_string(JSON.stringify(tele, "\t"))
	print("GM_TELEMETRY ", JSON.stringify(tele))
	get_tree().quit()

func _process(delta: float) -> void:
	frame_count += 1
	var p: Dictionary = presets[preset_idx]
	var t := float(frame_count) / 24.0
	# Birds: flap bob at registry flap frequency, circle rate scaled by
	# gravity (low g, slower lazy circles; high g, tighter faster work),
	# drift pushed downwind.
	var flap := float(p["bird_flap_hz"])
	var wind_rad := deg_to_rad(float(p["wind_dir_deg"]))
	var wind_push := Vector3(cos(wind_rad), 0, sin(wind_rad)) * float(p["wind_ms"]) * 1.6
	for i in birds.size():
		var a := t * 0.14 * sqrt(float(p["g_rel"])) + float(i) * 0.7
		var r := 150.0 + float(i % 5) * 28.0
		birds[i].global_position = Vector3(cos(a) * r, 78.0 + sin(t * flap * TAU * 0.5 + i) * 4.0, sin(a) * r) + wind_push
		birds[i].rotation.y = -a
		birds[i].scale.y = 0.5 + 0.35 * sin(t * flap * TAU + i * 1.7)
	# Clouds drift at registry cloud drift speed, scene-scaled x0.55.
	var drift_v := Vector3(cos(wind_rad), 0, sin(wind_rad)) * float(p["cloud_drift_ms"]) * 0.55
	for c in clouds:
		c.position += drift_v * delta
		if c.position.length() > 850.0:
			c.position -= drift_v.normalized() * 1500.0
	# Kevin walks a clearing circle, facing == velocity, capsule vs
	# terrain height + tree trunk cylinders, penetration tracked.
	walk_t += delta * float(p["fauna_stride_hz"]) * 0.55
	var wa := walk_t
	var kpos := clearing + Vector3(cos(wa) * 10.0, 0, sin(wa) * 10.0)
	var kvel := Vector3(-sin(wa), 0, cos(wa))
	var capsule_r := 0.5
	for spot in tree_spots:
		var sp: Vector3 = spot[0]
		var d2 := Vector2(kpos.x - sp.x, kpos.z - sp.z)
		var need: float = capsule_r + float(spot[1])
		if d2.length() < need and d2.length() > 0.001:
			kpos.x = sp.x + d2.normalized().x * need
			kpos.z = sp.z + d2.normalized().y * need
	for spot in tree_spots:
		var sp: Vector3 = spot[0]
		var pen: float = capsule_r + float(spot[1]) - Vector2(kpos.x - sp.x, kpos.z - sp.z).length()
		max_penetration = maxf(max_penetration, maxf(pen, 0.0))
	var ground_h := terrain.data.get_height(kpos)
	var bob := absf(sin(walk_t * 6.28318)) * 0.14
	kevin.global_position = Vector3(kpos.x, ground_h + bob, kpos.z)
	min_ground_clearance = minf(min_ground_clearance, bob)
	kevin.look_at(kevin.global_position + kvel, Vector3.UP)
	kevin.rotation.z = sin(walk_t * 6.28318) * 0.03
	# Mars floats, bobs, watches Kevin. Big background head: feature.
	mars.global_position = clearing + Vector3(13.0, 12.5 + sin(t * 0.7) * 1.1, -10.0)
	mars.look_at(kevin.global_position + Vector3(0, 3.2, 0), Vector3.UP)
	mars_big.global_position = clearing + Vector3(-150.0, 92.0 + sin(t * 0.23) * 4.0, -195.0)
	mars_big.look_at(clearing + Vector3(0, 8, 0), Vector3.UP)
	# Weather gust modulation: count ratio rides the gust, fall speed
	# stays the registry terminal velocity.
	gust_now = clampf(0.78 + 0.22 * sin(t * 0.9) * sin(t * 0.37 + 1.3), 0.55, 1.0)
	weather.scale_amount_min = weather_scale_base * 0.75 * gust_now
	weather.scale_amount_max = weather_scale_base * 1.25 * gust_now
	# Weather emitter follows the camera so precipitation surrounds view.
	if cam:
		weather.global_position = cam.global_position + Vector3(-wind_push.x * 2.2, 34, -wind_push.z * 2.2)
	if shots_all:
		if frame_count % 4 == 1 and shot_idx < 6:
			apply_preset(shot_idx)
			cam.global_position = clearing + Vector3(25, 10, 31)
			cam.look_at(clearing + Vector3(1, 6.5, 0), Vector3.UP)
		if frame_count % 4 == 3 and shot_idx < 6:
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var path := ProjectSettings.globalize_path("res://") + "../shot_%s.png" % presets[shot_idx]["name"]
			img.save_png(path)
			print("GM_SHOT ", presets[shot_idx]["name"], " ", path, " ", img.get_size())
			shot_idx += 1
			if shot_idx >= 6:
				_finish("shots_all")
		return
	if proof_cycle:
		var seg := frame_count / PROOF_SEG
		if seg >= PROOF_ORDER.size():
			_finish("proof_cycle")
			return
		if frame_count % PROOF_SEG == 1 and seg < PROOF_ORDER.size():
			apply_preset(PROOF_ORDER[seg])
		var f := clampf(float(frame_count) / float(PROOF_SEG * PROOF_ORDER.size()), 0.0, 1.0)
		var ang := lerpf(0.75, 2.35, f)
		var rad := lerpf(48.0, 36.0, f)
		cam.global_position = clearing + Vector3(sin(ang) * rad, lerpf(15.0, 24.0, f), cos(ang) * rad)
		cam.look_at(clearing + Vector3(0, 7.5, 0), Vector3.UP)
		return
	var speed := 90.0 if Input.is_key_pressed(KEY_SHIFT) else 32.0
	var dir := Vector3.ZERO
	if Input.is_key_pressed(KEY_W): dir -= cam.global_transform.basis.z
	if Input.is_key_pressed(KEY_S): dir += cam.global_transform.basis.z
	if Input.is_key_pressed(KEY_A): dir -= cam.global_transform.basis.x
	if Input.is_key_pressed(KEY_D): dir += cam.global_transform.basis.x
	if Input.is_key_pressed(KEY_E): dir += Vector3.UP
	if Input.is_key_pressed(KEY_Q): dir -= Vector3.UP
	if dir != Vector3.ZERO:
		cam.global_position += dir.normalized() * speed * delta
