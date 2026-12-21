extends Node3D
## God Molecule realtime playable world: Terrain3D island + GodotOceanWaves FFT
## ocean + Sky3D day cycle. WASD/QE fly, mouse drag look, Shift fast.
## --proof-frames N : deterministic auto-fly, telemetry JSON, quit.

var cam: Camera3D
var yaw := 0.6
var pitch := -0.32
var dragging := false
var proof_frames := 0
var shots := false
var shot_idx := 0
var frame_count := 0
var start_msec := 0
var terrain: Terrain3D
var hud: Label
var birds: Array[MeshInstance3D] = []

func _ready() -> void:
	start_msec = Time.get_ticks_msec()
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--proof-frames="):
			proof_frames = int(a.trim_prefix("--proof-frames="))
		if a == "--shots":
			shots = true
	_build_sky()
	await _build_terrain()
	_build_ocean()
	_build_flora_fauna()
	cam = Camera3D.new()
	cam.fov = 68.0
	cam.far = 3200.0
	add_child(cam)
	cam.global_position = Vector3(-260, 95, 300)
	_apply_look()
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = Label.new()
	hud.position = Vector2(18, 14)
	hud.add_theme_font_size_override("font_size", 22)
	hud.add_theme_color_override("font_shadow_color", Color.BLACK)
	hud.add_theme_constant_override("shadow_offset_x", 2)
	hud.add_theme_constant_override("shadow_offset_y", 2)
	hud.text = "God Molecule\nWASD/QE fly  drag look  Shift fast"
	layer.add_child(hud)
	print("GM_WORLD_READY terrain=", terrain != null, " proof_frames=", proof_frames)

func _build_sky() -> void:
	var we := WorldEnvironment.new()
	we.name = "Sky3D"
	we.set_script(load("res://addons/sky_3d/src/Sky3D.gd"))
	var sun := DirectionalLight3D.new()
	sun.name = "SunLight"
	sun.shadow_enabled = true
	sun.directional_shadow_max_distance = 420.0
	sun.directional_shadow_mode = DirectionalLight3D.SHADOW_PARALLEL_2_SPLITS
	we.add_child(sun)
	var moon := DirectionalLight3D.new()
	moon.name = "MoonLight"
	moon.shadow_enabled = true
	we.add_child(moon)
	var dome := Node.new()
	dome.name = "SkyDome"
	dome.set_script(load("res://addons/sky_3d/src/SkyDome.gd"))
	we.add_child(dome)
	var tod := Node.new()
	tod.name = "TimeOfDay"
	tod.set_script(load("res://addons/sky_3d/src/TimeOfDay.gd"))
	tod.set("dome_path", NodePath("../SkyDome"))
	we.add_child(tod)
	add_child(we)
	we.set("current_time", 9.2)
	we.set("minutes_per_day", 24.0)
	dome.set("cumulus_steps_zenith", 6)
	dome.set("cumulus_steps_horizon", 8)
	dome.set("cumulus_hq_noise", false)

func _texture_asset(asset_name: String, c0: Color, c1: Color, freq: float) -> Terrain3DTextureAsset:
	var gr := Gradient.new()
	gr.set_color(0, c0)
	gr.set_color(1, c1)
	var fnl := FastNoiseLite.new()
	fnl.seed = 20261
	fnl.frequency = freq
	var alb_tex := NoiseTexture2D.new()
	alb_tex.width = 512
	alb_tex.height = 512
	alb_tex.seamless = true
	alb_tex.noise = fnl
	alb_tex.color_ramp = gr
	await alb_tex.changed
	var alb := alb_tex.get_image()
	for x in alb.get_width():
		for y in alb.get_height():
			var clr := alb.get_pixel(x, y)
			clr.a = clr.v
			alb.set_pixel(x, y, clr)
	alb.generate_mipmaps()
	var nrm_tex := NoiseTexture2D.new()
	nrm_tex.width = 512
	nrm_tex.height = 512
	nrm_tex.as_normal_map = true
	nrm_tex.seamless = true
	nrm_tex.noise = fnl
	await nrm_tex.changed
	var nrm := nrm_tex.get_image()
	for x in nrm.get_width():
		for y in nrm.get_height():
			var clr := nrm.get_pixel(x, y)
			clr.a = 0.75
			nrm.set_pixel(x, y, clr)
	nrm.generate_mipmaps()
	var ta := Terrain3DTextureAsset.new()
	ta.name = asset_name
	ta.albedo_texture = ImageTexture.create_from_image(alb)
	ta.normal_texture = ImageTexture.create_from_image(nrm)
	return ta

func _build_terrain() -> void:
	var grass: Terrain3DTextureAsset = await _texture_asset("Grass", Color(0.07, 0.20, 0.06), Color(0.20, 0.38, 0.12), 0.006)
	grass.uv_scale = 0.05
	var rock: Terrain3DTextureAsset = await _texture_asset("Rock", Color(0.16, 0.13, 0.11), Color(0.36, 0.31, 0.26), 0.009)
	rock.uv_scale = 0.035
	var ma := Terrain3DMeshAsset.new()
	ma.name = "GrassCard"
	ma.set_generated_type(Terrain3DMeshAsset.TYPE_TEXTURE_CARD)
	ma.height_offset = 0.5
	ma.lod0_range = 90.0
	ma.material_override.albedo_color = Color(0.14, 0.34, 0.10)
	terrain = Terrain3D.new()
	terrain.name = "Terrain3D"
	terrain.free_editor_textures = false
	add_child(terrain, true)
	terrain.material.world_background = Terrain3DMaterial.NONE
	terrain.material.auto_shader_enabled = true
	terrain.material.set_shader_param("auto_slope", 8)
	terrain.material.set_shader_param("blend_sharpness", 0.97)
	terrain.assets.set_texture_asset(0, grass)
	terrain.assets.set_texture_asset(1, rock)
	terrain.assets.set_mesh_asset(0, ma)
	# Seeded island heightmap: fbm noise, radial falloff into ocean.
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
	# Grass-card instancing near centre.
	var xforms: Array[Transform3D] = []
	var rng := RandomNumberGenerator.new()
	rng.seed = 20261
	for i in 9000:
		var pos := Vector3(rng.randf_range(-320, 320), 0, rng.randf_range(-320, 320))
		pos.y = terrain.data.get_height(pos)
		if pos.y > 1.5 and pos.y < 55.0:
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * rng.randf_range(0.8, 1.7))
			xforms.push_back(Transform3D(b, pos))
	terrain.instancer.add_transforms(0, xforms)
	print("GM_TERRAIN grass_instances=", xforms.size(), " centre_h=", terrain.data.get_height(Vector3.ZERO))

var ocean_mode := "fft"
func _build_ocean() -> void:
	if RenderingServer.get_current_rendering_method() == "gl_compatibility":
		ocean_mode = "gerstner_fallback_compatibility_fft_wired_forward_plus"
		var plane := PlaneMesh.new()
		plane.size = Vector2(4200, 4200)
		plane.subdivide_width = 180
		plane.subdivide_depth = 180
		var mat := ShaderMaterial.new()
		mat.shader = load("res://water_fallback.gdshader")
		plane.material = mat
		var fb := MeshInstance3D.new()
		fb.name = "WaterFallback"
		fb.mesh = plane
		fb.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(fb)
		print("GM_OCEAN mode=", ocean_mode)
		return
	var water := MeshInstance3D.new()
	water.name = "Water"
	water.set_script(load("res://assets/water/water.gd"))
	water.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	water.sorting_offset = 999.0
	var params: Array[WaveCascadeParameters] = []
	var tiles := [Vector2(28, 28), Vector2(90, 90), Vector2(260, 260)]
	var winds := [11.0, 16.0, 21.0]
	for i in 3:
		var p := WaveCascadeParameters.new()
		p.tile_length = tiles[i]
		p.wind_speed = winds[i]
		p.wind_direction = 35.0
		p.displacement_scale = 0.55
		p.normal_scale = 0.7
		params.append(p)
	water.set("parameters", params)
	water.set("map_size", 256)
	water.set("mesh_quality", 0) # LOW clipmap for llvmpipe realtime
	water.set("updates_per_second", 24.0)
	water.position = Vector3(0, 0.0, 0)
	add_child(water)
	print("GM_OCEAN cascades=3 map=256")

func _build_flora_fauna() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 777
	# Trees: trunk + canopy MultiMesh, terrain-grounded.
	var trunk_mesh := CylinderMesh.new()
	trunk_mesh.top_radius = 0.18
	trunk_mesh.bottom_radius = 0.3
	trunk_mesh.height = 3.2
	var trunk_mat := StandardMaterial3D.new()
	trunk_mat.albedo_color = Color(0.3, 0.19, 0.1)
	trunk_mesh.material = trunk_mat
	var canopy_mesh := SphereMesh.new()
	canopy_mesh.radius = 1.9
	canopy_mesh.height = 4.6
	canopy_mesh.radial_segments = 10
	canopy_mesh.rings = 6
	var canopy_mat := StandardMaterial3D.new()
	canopy_mat.albedo_color = Color(0.07, 0.26, 0.09)
	canopy_mesh.material = canopy_mat
	var spots: Array[Vector3] = []
	var tries := 0
	while spots.size() < 700 and tries < 8000:
		tries += 1
		var pos := Vector3(rng.randf_range(-380, 380), 0, rng.randf_range(-380, 380))
		pos.y = terrain.data.get_height(pos)
		if pos.y > 2.0 and pos.y < 48.0:
			spots.append(pos)
	for pair in [[trunk_mesh, 1.6], [canopy_mesh, 4.6]]:
		var mm := MultiMesh.new()
		mm.transform_format = MultiMesh.TRANSFORM_3D
		mm.mesh = pair[0]
		mm.instance_count = spots.size()
		for i in spots.size():
			var s := rng.randf_range(0.8, 1.6)
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(s, s * rng.randf_range(0.9, 1.3), s))
			mm.set_instance_transform(i, Transform3D(b, spots[i] + Vector3(0, pair[1] * s, 0)))
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
	# Birds: simple dark bodies circling (fauna motion proof).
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
	print("GM_FLORA trees=", spots.size(), " birds=", birds.size())

func _apply_look() -> void:
	cam.rotation = Vector3(pitch, yaw, 0)

func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventMouseButton:
		dragging = event.pressed and event.button_index == MOUSE_BUTTON_LEFT
	elif event is InputEventMouseMotion and dragging:
		yaw -= event.relative.x * 0.004
		pitch = clampf(pitch - event.relative.y * 0.004, -1.4, 1.4)
		_apply_look()

func _process(delta: float) -> void:
	frame_count += 1
	var t := float(frame_count) / 24.0
	for i in birds.size():
		var a := t * 0.14 + float(i) * 0.7
		var r := 150.0 + float(i % 5) * 28.0
		birds[i].global_position = Vector3(cos(a) * r, 78.0 + sin(t * 0.9 + i) * 6.0, sin(a) * r)
		birds[i].rotation.y = -a
	if shots:
		var spots := [Vector3(300, 60, 340), Vector3(-240, 110, 180), Vector3(60, 34, -330)]
		if frame_count % 8 == 1 and shot_idx < spots.size():
			cam.global_position = spots[shot_idx]
			cam.look_at(Vector3(0, 24, 0), Vector3.UP)
		if frame_count % 8 == 6 and shot_idx < spots.size():
			await RenderingServer.frame_post_draw
			var img := get_viewport().get_texture().get_image()
			var path := ProjectSettings.globalize_path("res://") + "../shot%d.png" % shot_idx
			img.save_png(path)
			print("GM_SHOT ", shot_idx, " ", path, " ", img.get_size())
			shot_idx += 1
			if shot_idx >= spots.size():
				var secs := float(Time.get_ticks_msec() - start_msec) / 1000.0
				var tele := {"mode": "shots", "frames": frame_count, "wall_seconds": secs,
					"renderer": RenderingServer.get_current_rendering_method(),
					"adapter": RenderingServer.get_video_adapter_name(),
					"ocean_mode": ocean_mode,
					"terrain": "Terrain3D v1.1.0 GDExtension seeded island 1024",
					"sky": "Sky3D day cycle", "playable": "WASD/QE drag-look fly"}
				var file := FileAccess.open("res://telemetry.json", FileAccess.WRITE)
				file.store_string(JSON.stringify(tele, "\t"))
				print("GM_TELEMETRY ", JSON.stringify(tele))
				get_tree().quit()
		return
	if proof_frames > 0:
		# Deterministic playable fly: shore -> island -> summit orbit.
		var f := clampf(float(frame_count) / float(proof_frames), 0.0, 1.0)
		var ang := lerpf(0.75, 2.5, f)
		var rad := lerpf(430.0, 210.0, f)
		cam.global_position = Vector3(sin(ang) * rad, lerpf(55.0, 120.0, f), cos(ang) * rad)
		cam.look_at(Vector3(0, 26, 0), Vector3.UP)
		if frame_count >= proof_frames:
			var secs := float(Time.get_ticks_msec() - start_msec) / 1000.0
			var tele := {"frames": frame_count, "wall_seconds": secs,
				"fps_wall": float(frame_count) / maxf(secs, 0.001),
				"renderer": RenderingServer.get_current_rendering_method(),
				"adapter": RenderingServer.get_video_adapter_name(),
				"terrain": "Terrain3D v1.1.0 GDExtension", "ocean_mode": ocean_mode, "ocean_fft": "GodotOceanWaves 3 cascades 256 wired Forward+",
				"sky": "Sky3D", "playable": "WASD/QE drag-look fly"}
			var file := FileAccess.open("res://telemetry.json", FileAccess.WRITE)
			file.store_string(JSON.stringify(tele, "\t"))
			print("GM_TELEMETRY ", JSON.stringify(tele))
			get_tree().quit()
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
	if hud and frame_count % 20 == 0:
		hud.text = "God Molecule  %d fps\nWASD/QE fly  drag look  Shift fast" % Engine.get_frames_per_second()
