extends Node3D
## God Molecule realtime playable world v2: v4 planet-physics registry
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

const PROOF_ORDER := [3, 0, 4, 5] # Ylaeio crystal, Luph rain, Lukaph ash, Ekmi snow
const PROOF_SEG := 48 # frames per preset at 24 fps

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
	_build_weather()
	_build_clouds()
	cam = Camera3D.new()
	cam.fov = 68.0
	cam.far = 3200.0
	add_child(cam)
	cam.global_position = Vector3(-260, 95, 300)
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
	sun.directional_shadow_max_distance = 520.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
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

func _build_terrain() -> void:
	grass_asset = await _texture_asset("Ground", Color(0.05, 0.13, 0.04), Color(0.22, 0.34, 0.13), 0.008, 20261)
	grass_asset.uv_scale = 0.06
	rock_asset = await _texture_asset("Rock", Color(0.13, 0.11, 0.09), Color(0.34, 0.30, 0.25), 0.010, 777)
	rock_asset.uv_scale = 0.04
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
	print("GM_TERRAIN grass_cards=0 speckled_ground=true candidates=", xforms.size(), " centre_h=", terrain.data.get_height(Vector3.ZERO))

func _build_ocean() -> void:
	var plane := PlaneMesh.new()
	plane.size = Vector2(4200, 4200)
	plane.subdivide_width = 200
	plane.subdivide_depth = 200
	water_mat = ShaderMaterial.new()
	water_mat.shader = load("res://water_fallback.gdshader")
	plane.material = water_mat
	var fb := MeshInstance3D.new()
	fb.name = "OceanGerstnerRegistry"
	fb.mesh = plane
	fb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	add_child(fb)
	print("GM_OCEAN mode=gerstner_registry fft_executed=false no_vulkan_icd")

func _build_flora_fauna() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 777
	# Trees v2: tapered trunk, angled branches, 3 offset canopy lobes per
	# tree with per-instance colour variation and registry sway shader.
	var trunk_mesh := CylinderMesh.new()
	trunk_mesh.top_radius = 0.14
	trunk_mesh.bottom_radius = 0.34
	trunk_mesh.height = 3.6
	trunk_mesh.radial_segments = 7
	trunk_mat = StandardMaterial3D.new()
	trunk_mat.albedo_color = Color(0.28, 0.18, 0.10)
	trunk_mat.roughness = 0.95
	trunk_mesh.material = trunk_mat
	var branch_mesh := CylinderMesh.new()
	branch_mesh.top_radius = 0.05
	branch_mesh.bottom_radius = 0.11
	branch_mesh.height = 2.2
	branch_mesh.radial_segments = 6
	branch_mesh.material = trunk_mat
	var canopy_mesh := SphereMesh.new()
	canopy_mesh.radius = 1.9
	canopy_mesh.height = 3.4
	canopy_mesh.radial_segments = 12
	canopy_mesh.rings = 8
	canopy_mat = ShaderMaterial.new()
	canopy_mat.shader = load("res://canopy_sway.gdshader")
	canopy_mesh.material = canopy_mat
	var spots: Array[Vector3] = []
	var tries := 0
	while spots.size() < 620 and tries < 9000:
		tries += 1
		var pos := Vector3(rng.randf_range(-380, 380), 0, rng.randf_range(-380, 380))
		pos.y = terrain.data.get_height(pos)
		if pos.y > 2.0 and pos.y < 48.0:
			spots.append(pos)
	var trunk_mm := MultiMesh.new()
	trunk_mm.transform_format = MultiMesh.TRANSFORM_3D
	trunk_mm.mesh = trunk_mesh
	trunk_mm.instance_count = spots.size()
	var branch_mm := MultiMesh.new()
	branch_mm.transform_format = MultiMesh.TRANSFORM_3D
	branch_mm.mesh = branch_mesh
	branch_mm.instance_count = spots.size() * 3
	var canopy_mm := MultiMesh.new()
	canopy_mm.transform_format = MultiMesh.TRANSFORM_3D
	canopy_mm.use_colors = true
	canopy_mm.mesh = canopy_mesh
	canopy_mm.instance_count = spots.size() * 3
	for i in spots.size():
		var s := rng.randf_range(1.1, 2.2)
		var rot := rng.randf() * TAU
		var lean := Basis(Vector3(rng.randf_range(-1, 1), 0, rng.randf_range(-1, 1)).normalized(), rng.randf_range(0.0, 0.07))
		var tb := (lean * Basis(Vector3.UP, rot)).scaled(Vector3(s, s * rng.randf_range(0.95, 1.35), s))
		trunk_mm.set_instance_transform(i, Transform3D(tb, spots[i] + Vector3(0, 1.8 * s, 0)))
		for j in 3:
			var ba := rot + float(j) * TAU / 3.0 + rng.randf_range(-0.4, 0.4)
			var tilt := Basis(Vector3(cos(ba), 0, sin(ba)).cross(Vector3.UP).normalized(), rng.randf_range(0.55, 0.95))
			var bb := tilt.scaled(Vector3.ONE * s * rng.randf_range(0.8, 1.1))
			branch_mm.set_instance_transform(i * 3 + j, Transform3D(bb, spots[i] + Vector3(cos(ba) * 0.7 * s, 3.4 * s, sin(ba) * 0.7 * s)))
			var off := Vector3(cos(ba) * rng.randf_range(1.0, 1.9) * s, (4.4 + rng.randf_range(-0.5, 0.7)) * s, sin(ba) * rng.randf_range(1.0, 1.9) * s)
			if j == 0:
				off = Vector3(0, 5.3 * s, 0)
			var cs := s * (1.05 if j == 0 else rng.randf_range(0.62, 0.85))
			var cb := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(cs * rng.randf_range(0.9, 1.15), cs * rng.randf_range(0.75, 0.95), cs))
			canopy_mm.set_instance_transform(i * 3 + j, Transform3D(cb, spots[i] + off))
			var v := rng.randf_range(0.72, 1.22)
			canopy_mm.set_instance_color(i * 3 + j, Color(v, v * rng.randf_range(0.9, 1.08), v * rng.randf_range(0.85, 1.0)))
	for mm in [trunk_mm, branch_mm, canopy_mm]:
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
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
	print("GM_FLORA trees=", spots.size(), " canopy_lobes=", spots.size() * 3, " birds=", birds.size())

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
	canopy_mat.set_shader_parameter("base_color", _col(pal["canopy"]))
	canopy_mat.set_shader_parameter("sway_hz", float(p["flora_sway_hz"]))
	canopy_mat.set_shader_parameter("sway_amp", clampf(float(p["wind_ms"]) * 0.022, 0.05, 0.34))
	canopy_mat.set_shader_parameter("wind_dir", wind_vec)
	trunk_mat.albedo_color = _col(pal["trunk"])
	grass_card_mat.albedo_color = _col(pal["grass"])
	var gt := _col(pal["grass"])
	var tint := Color(clampf(sqrt(gt.r / 0.22), 0.35, 1.85), clampf(sqrt(gt.g / 0.34), 0.35, 1.85), clampf(sqrt(gt.b / 0.13), 0.35, 1.85))
	terrain.material.set_shader_param("macro_variation1", tint)
	terrain.material.set_shader_param("macro_variation2", tint * 0.82)
	grass_asset.albedo_color = tint
	rock_asset.albedo_color = Color(0.9, 0.9, 0.95).lerp(tint, 0.35)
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
	weather.amount = int(clampf(500.0 + rate * 420.0, 700.0, 3600.0))
	weather.lifetime = clampf(70.0 / maxf(fall, 0.35), 4.0, 26.0)
	var pm := StandardMaterial3D.new()
	pm.albedo_color = _col(pal["particle"])
	pm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	if ptype == "rain":
		var bm := BoxMesh.new()
		bm.size = Vector3(0.055, 1.7, 0.055)
		bm.material = pm
		weather.mesh = bm
		weather.scale_amount_min = 0.8
		weather.scale_amount_max = 1.3
	else:
		var sm := SphereMesh.new()
		sm.radius = 0.13 if ptype in ["snow", "crystal_dust"] else 0.10
		sm.height = sm.radius * 2.0
		sm.radial_segments = 6
		sm.rings = 4
		sm.material = pm
		weather.mesh = sm
		weather.scale_amount_min = 0.7
		weather.scale_amount_max = 1.6
	weather.emission_box_extents = Vector3(75, 5, 75)
	# HUD physics line. Pauses are "..." and show text carries no em dashes.
	var atm: Dictionary = p["atmosphere"]
	var atm_keys := atm.keys()
	atm_keys.sort_custom(func(a, b): return float(atm[a]) > float(atm[b]))
	var atm_str := "%s %d%% %s %d%%" % [atm_keys[0], int(round(float(atm[atm_keys[0]]) * 100.0)), atm_keys[1], int(round(float(atm[atm_keys[1]]) * 100.0))]
	hud.text = "God Molecule ... %d %s (%s)\n%.2fg ... wind %.1f m/s Beaufort %d ... %s %.1f mm/h fall %.2f m/s\nwaves %.2f m / %.1f s ... air %s ... %d kPa %d C\nKeys 1-6 planets ... WASD/QE fly ... drag look ... Shift fast" % [
		preset_idx + 1, p["name"], p["biome"], float(p["g_rel"]), float(p["wind_ms"]), int(p["beaufort"]),
		ptype.replace("_", " "), rate, fall, float(p["wave_hs_m"]), float(p["wave_period_s"]),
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
		"gta_nms_files": 0}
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
	# Weather emitter follows the camera so precipitation surrounds view.
	if cam:
		weather.global_position = cam.global_position + Vector3(-wind_push.x * 2.2, 34, -wind_push.z * 2.2)
	if shots_all:
		if frame_count % 10 == 1 and shot_idx < 6:
			apply_preset(shot_idx)
			cam.global_position = Vector3(215, 52, 245)
			cam.look_at(Vector3(0, 24, 0), Vector3.UP)
		if frame_count % 10 == 8 and shot_idx < 6:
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
		var rad := lerpf(330.0, 205.0, f)
		cam.global_position = Vector3(sin(ang) * rad, lerpf(48.0, 82.0, f), cos(ang) * rad)
		cam.look_at(Vector3(0, 26, 0), Vector3.UP)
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
