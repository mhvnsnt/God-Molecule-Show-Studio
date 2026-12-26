extends Node3D
## God Molecule realtime playable world v2-quality (lane C): denser
## chunked LOD forest, grass-forward ground, storm front + mist,
## water reflection/foam, streaming telemetry, biome transitions.
## Characters untouched (parallel lane). Prior v3: v4 planet-physics registry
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
var forest_chunks: Array = []
var tree_counts := {"near": 0, "mid": 0, "far": 0}
var stream_stats := {"chunks_total": 0, "chunks_active": 0, "instances_active": 0, "instances_culled": 0, "tris_active": 0, "tris_culled": 0, "updates": 0}
var storm_puffs: Array = []
var mist_puffs: Array = []
var storm_mat: StandardMaterial3D
var mist_mat: StandardMaterial3D
var storm_strength := 0.0
var biome_from: Dictionary = {}
var biome_to: Dictionary = {}
var biome_t := 1.0
var hud_base := ""
var planet_colors: Dictionary = {}
var sky_hdri_mat: ShaderMaterial
var sun_base := 1.15
var prop_counts := {}
var prop_tris := 0
var prop_min_clearance := 999.0
var leaves: Array = []
var leaves_landed := 0
var color_mode := false # DEFAULT regular colors; key C toggles NONCANONICAL INTENTIONAL opt-in (owner Dec 21)
const LOD_TRIS := [12858, 3177, 276]

const PROOF_ORDER := [3, 0, 4, 5] # Ylaeio crystal, Luph rain, Lukaph ash, Ekmi snow
const PROOF_SEG := 12 # frames per preset at 24 fps

func _col(a: Array) -> Color:
	return Color(a[0], a[1], a[2])

func _ready() -> void:
	start_msec = Time.get_ticks_msec()
	for a in OS.get_cmdline_user_args():
		if a == "--proof-cycle":
			proof_cycle = true
		if a == "--shots-all":
			shots_all = true
		if a == "--noncanonical":
			color_mode = true
	var f := FileAccess.open("res://planet_presets.json", FileAccess.READ)
	presets = JSON.parse_string(f.get_as_text())
	var cf := FileAccess.open("res://planet_colors_registry.json", FileAccess.READ)
	if cf:
		var reg: Dictionary = JSON.parse_string(cf.get_as_text())
		for pl in reg.get("planets", []):
			planet_colors[pl["name"]] = pl["palette"]
	var pf := FileAccess.open("res://planet_color_presets.json", FileAccess.READ)
	if pf:
		var preg: Dictionary = JSON.parse_string(pf.get_as_text())
		print("GM_COLOR_PRESETS default_mode=", preg.get("default_mode", "?"), " planets=", preg.get("planets", []).size(), " toggle_key=", preg.get("toggle_key", "?"))
	print("GM_PLANET_COLORS default_mode=regular noncanonical_opt_in palettes=", planet_colors.size(), " active=", "noncanonical" if color_mode else "regular")
	_build_sky()
	await _build_terrain()
	_build_ocean()
	_build_flora_fauna()
	_build_props()
	_build_leaves()
	_build_characters()
	_build_weather()
	_build_clouds()
	_build_storm()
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
	print("GM_QUALITY_DEC23 hdri_sky=polyhaven_cc0_2k props=", prop_counts, " prop_tris=", prop_tris, " leaves=", leaves.size())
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
	sky_hdri_mat = ShaderMaterial.new()
	sky_hdri_mat.shader = load("res://sky_hdri.gdshader")
	sky_hdri_mat.set_shader_parameter("pano", load("res://assets/sky_hdri_2k.hdr"))
	sky_hdri_mat.set_shader_parameter("energy", 1.35)
	var sky := Sky.new()
	sky.sky_material = sky_hdri_mat
	sky.process_mode = Sky.PROCESS_MODE_AUTOMATIC
	env.sky = sky
	env.sky_rotation = Vector3(0, 2.35, 0)
	env.reflected_light_source = Environment.REFLECTION_SOURCE_SKY
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.85
	env.fog_enabled = true
	env.fog_light_color = Color(0.58, 0.76, 0.69)
	env.fog_density = 0.0012
	env.fog_sky_affect = 0.35
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.tonemap_exposure = 1.12
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.22
	env.adjustment_contrast = 1.06
	env.glow_enabled = true
	env.glow_intensity = 0.35
	env.glow_strength = 0.7
	env.glow_bloom = 0.04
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
	grass_asset = _pbr_asset("GrassGroundPBR", "grass_ground", 0.22)
	rock_asset = _pbr_asset("RockFacePBR", "rock_face_03", 0.14)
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
	terrain.material.set_shader_param("auto_slope", 3.4) # overlay(grass) weight falls with slope; rock only steep
	terrain.material.set_shader_param("blend_sharpness", 0.55) # soft grass/rock ecotone, no hard rock slab edge
	# Terrain3D auto-shader: base texture weight rises on slopes, overlay
	# weight is highest flat. Prior lane had grass=base/rock=overlay, so
	# flat ground went rock and steep went grass (rock foreground defect).
	# Swap slots: rock base (steep), grass overlay (flat/gentle).
	terrain.assets.set_texture_asset(0, rock_asset)
	terrain.assets.set_texture_asset(1, grass_asset)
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
	plane.subdivide_width = 180
	plane.subdivide_depth = 180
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
	# Clustered forest scatter (lane C): grove centres + gaussian falloff,
	# slope rejection, 8m spacing grid, clearing kept open at 26m.
	# Tiers by distance to clearing: LOD0 12858 tris near, LOD1 3177 mid,
	# LOD2 276 far (build_lod2.py recluster of same CC0 island_tree_02).
	# Mid/far are split into 160m streaming chunks (see _update_streaming).
	rng.seed = 777
	var centres: Array = []
	for i in 52:
		var a := rng.randf() * TAU
		var r := sqrt(rng.randf()) * 430.0
		centres.append(Vector3(cos(a) * r, 0, sin(a) * r))
	var tiers: Array = [[], [], []]
	var caps := [24, 170, 520]
	var spacing := {}
	var tries := 0
	while tries < 90000 and (tiers[0].size() < caps[0] or tiers[1].size() < caps[1] or tiers[2].size() < caps[2]):
		tries += 1
		var c: Vector3 = centres[rng.randi() % centres.size()]
		var pos := c + Vector3(rng.randfn(0.0, 34.0), 0, rng.randfn(0.0, 34.0))
		if Vector2(pos.x, pos.z).length() > 470.0:
			continue
		if pos.distance_to(Vector3(clearing.x, 0, clearing.z)) < 26.0:
			continue
		pos.y = terrain.data.get_height(pos)
		if pos.y < 2.5 or pos.y > 52.0:
			continue
		var slope := absf(terrain.data.get_height(pos + Vector3(6, 0, 0)) - terrain.data.get_height(pos - Vector3(6, 0, 0))) + absf(terrain.data.get_height(pos + Vector3(0, 0, 6)) - terrain.data.get_height(pos - Vector3(0, 0, 6)))
		if slope > 8.5:
			continue
		var cell := Vector2i(int(floor(pos.x / 8.0)), int(floor(pos.z / 8.0)))
		var clash := false
		for dx in [-1, 0, 1]:
			for dz in [-1, 0, 1]:
				var k := cell + Vector2i(dx, dz)
				if spacing.has(k):
					for q in spacing[k]:
						if Vector2(pos.x - q.x, pos.z - q.z).length() < 7.0:
							clash = true
		if clash:
			continue
		var d := pos.distance_to(clearing)
		var tier := 0 if d < 150.0 else (1 if d < 400.0 else 2)
		if tiers[tier].size() >= caps[tier]:
			continue
		tiers[tier].append(pos)
		if not spacing.has(cell):
			spacing[cell] = []
		spacing[cell].append(pos)
	tree_counts = {"near": tiers[0].size(), "mid": tiers[1].size(), "far": tiers[2].size()}
	var tex_names := ["island_tree_02_diff_1k.jpg", "island_tree_02_leaves_diff_1k.jpg", "island_tree_02_branches_diff_1k.jpg"]
	var lod_meshes: Array = []
	for lod in 3:
		var mesh := _tree_mesh(lod)
		for surf in mesh.get_surface_count():
			var mat := ShaderMaterial.new()
			mat.shader = load("res://tree_sway.gdshader")
			mat.set_shader_parameter("albedo_tex", load("res://assets/island_tree_02/textures/" + tex_names[surf]))
			if surf == 1:
				mat.set_shader_parameter("alpha_cut", 0.35)
			mesh.surface_set_material(surf, mat)
			tree_mats.append(mat)
		lod_meshes.append(mesh)
	for tier in 3:
		var spots: Array = tiers[tier]
		if tier == 0:
			_add_tree_chunk(lod_meshes[0], spots, tier, rng, clearing)
		else:
			var chunks := {}
			for pos in spots:
				var k := Vector2i(int(floor(pos.x / 160.0)), int(floor(pos.z / 160.0)))
				if not chunks.has(k):
					chunks[k] = []
				chunks[k].append(pos)
			for k in chunks:
				var centre := Vector3((float(k.x) + 0.5) * 160.0, clearing.y, (float(k.y) + 0.5) * 160.0)
				_add_tree_chunk(lod_meshes[tier], chunks[k], tier, rng, centre)
	# Foreground balance: deterministic LOD0 framing trees on the camera
	# side corners + clearing edge (outside Kevin walk circle, height and
	# slope sampled; skipped if water or too steep).
	var fg_spots: Array = []
	for off in [Vector2(42, 14), Vector2(34, 36), Vector2(52, 30), Vector2(16, 48), Vector2(-40, 22), Vector2(-34, -30), Vector2(30, -42), Vector2(-52, -8), Vector2(58, -18), Vector2(-18, 52)]:
		var pos := clearing + Vector3(off.x, 0, off.y)
		pos.y = terrain.data.get_height(pos)
		if pos.y < 2.5 or pos.y > 52.0:
			continue
		fg_spots.append(pos)
	if not fg_spots.is_empty():
		_add_tree_chunk(lod_meshes[0], fg_spots, 0, rng, clearing)
		tree_counts["near"] = int(tree_counts["near"]) + fg_spots.size()
	print("GM_FOREGROUND framing_trees=", fg_spots.size())
	print("GM_FLORA clustered_trees near=", tiers[0].size(), " mid=", tiers[1].size(), " far=", tiers[2].size(), " total=", tiers[0].size() + tiers[1].size() + tiers[2].size(), " chunks=", forest_chunks.size(), " lod_tris=12858/3177/276 tries=", tries)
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

func _add_tree_chunk(mesh: Mesh, spots: Array, tier: int, rng: RandomNumberGenerator, centre: Vector3) -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	mm.use_colors = true
	mm.mesh = mesh
	mm.instance_count = spots.size()
	mm.custom_aabb = AABB(centre - Vector3(220, 160, 220), Vector3(440, 320, 440))
	for i in spots.size():
		var sc := rng.randf_range(3.4, 5.4) * (1.12 if tier == 2 else 1.0)
		var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc * rng.randf_range(0.92, 1.18), sc))
		mm.set_instance_transform(i, Transform3D(b, spots[i] + Vector3(0, -0.15, 0)))
		var v := rng.randf_range(0.72, 1.14)
		mm.set_instance_color(i, Color(v, v * rng.randf_range(0.9, 1.08), v * rng.randf_range(0.85, 1.0)))
		if tier == 0:
			tree_spots.append([spots[i], 0.16 * sc])
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = [0.0, 460.0, 900.0][tier]
	mmi.visibility_range_end_margin = 60.0
	add_child(mmi)
	forest_chunks.append({"node": mmi, "centre": centre, "tier": tier, "count": spots.size(), "tris": spots.size() * LOD_TRIS[tier], "range": [100000.0, 460.0, 900.0][tier]})

func _update_streaming() -> void:
	# Chunk streaming/culling telemetry: mid chunks stream out past 460m,
	# far past 900m; near tier always resident. Counts are exact instances
	# and triangles resident vs culled at the current camera.
	if cam == null:
		return
	var active := 0
	var inst_a := 0
	var inst_c := 0
	var tris_a := 0
	var tris_c := 0
	for ch in forest_chunks:
		var on: bool = cam.global_position.distance_to(ch["centre"]) < float(ch["range"])
		(ch["node"] as MultiMeshInstance3D).visible = on
		if on:
			active += 1
			inst_a += int(ch["count"])
			tris_a += int(ch["tris"])
		else:
			inst_c += int(ch["count"])
			tris_c += int(ch["tris"])
	stream_stats = {"chunks_total": forest_chunks.size(), "chunks_active": active, "instances_active": inst_a, "instances_culled": inst_c, "tris_active": tris_a, "tris_culled": tris_c, "updates": int(stream_stats["updates"]) + 1}

func _build_storm() -> void:
	# Volumetric-ish weather within Compatibility: layered soft alpha
	# storm-front puffs advecting downwind at registry wind, plus a low
	# ground-mist ring. No true volumetrics in Compatibility/llvmpipe;
	# labelled as such in telemetry. Depth-write off, unshaded.
	storm_mat = StandardMaterial3D.new()
	storm_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	storm_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	storm_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	storm_mat.albedo_color = Color(0.55, 0.6, 0.68, 0.16)
	mist_mat = StandardMaterial3D.new()
	mist_mat.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	mist_mat.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	mist_mat.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
	mist_mat.albedo_color = Color(0.85, 0.9, 0.92, 0.07)
	var rng := RandomNumberGenerator.new()
	rng.seed = 9091
	for i in 16:
		var m := SphereMesh.new()
		m.radius = 1.0
		m.height = 1.4
		m.radial_segments = 12
		m.rings = 7
		m.material = storm_mat
		var c := MeshInstance3D.new()
		c.mesh = m
		c.scale = Vector3(rng.randf_range(55, 100), rng.randf_range(13, 24), rng.randf_range(34, 62))
		var a := rng.randf() * TAU
		var r := rng.randf_range(170, 430)
		c.position = clearing + Vector3(cos(a) * r, rng.randf_range(48, 92), sin(a) * r)
		c.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(c)
		storm_puffs.append(c)
	for i in 26:
		var m2 := SphereMesh.new()
		m2.radius = 1.0
		m2.height = 1.2
		m2.radial_segments = 10
		m2.rings = 5
		m2.material = mist_mat
		var c2 := MeshInstance3D.new()
		c2.mesh = m2
		c2.scale = Vector3(rng.randf_range(22, 46), rng.randf_range(3.5, 7), rng.randf_range(15, 30))
		var a2 := rng.randf() * TAU
		var r2 := rng.randf_range(38, 135)
		c2.position = clearing + Vector3(cos(a2) * r2, rng.randf_range(2.5, 8.5), sin(a2) * r2)
		c2.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(c2)
		mist_puffs.append(c2)
	print("GM_STORM puffs=", storm_puffs.size(), " mist=", mist_puffs.size(), " mode=layered_alpha_compatibility")

func _capture_visual() -> Dictionary:
	return {"sky_top": sky_mat.sky_top_color, "sky_hor": sky_mat.sky_horizon_color,
		"fog_col": env.fog_light_color, "fog_density": env.fog_density,
		"ambient": env.ambient_light_energy, "sun_col": sun.light_color,
		"sun_energy": sun.light_energy, "cloud_a": cloud_mat.albedo_color.a,
		"grass_tint": grass_asset.albedo_color, "rock_tint": rock_asset.albedo_color,
		"water_deep": water_mat.get_shader_parameter("deep_color"),
		"water_shallow": water_mat.get_shader_parameter("shallow_color"),
		"foam": water_mat.get_shader_parameter("foam_amount"),
		"storm_col": storm_mat.albedo_color, "mist_col": mist_mat.albedo_color}

func _apply_visual(d: Dictionary) -> void:
	sky_mat.sky_top_color = d["sky_top"]
	sky_mat.sky_horizon_color = d["sky_hor"]
	sky_mat.ground_horizon_color = d["sky_hor"]
	env.fog_light_color = d["fog_col"]
	env.fog_density = d["fog_density"]
	env.ambient_light_energy = d["ambient"]
	sun.light_color = d["sun_col"]
	sun.light_energy = d["sun_energy"]
	cloud_mat.albedo_color = Color(1, 1, 1, d["cloud_a"])
	grass_asset.albedo_color = d["grass_tint"]
	rock_asset.albedo_color = d["rock_tint"]
	water_mat.set_shader_parameter("deep_color", d["water_deep"])
	water_mat.set_shader_parameter("shallow_color", d["water_shallow"])
	water_mat.set_shader_parameter("foam_amount", d["foam"])
	water_mat.set_shader_parameter("sky_color", d["sky_hor"])
	storm_mat.albedo_color = d["storm_col"]
	mist_mat.albedo_color = d["mist_col"]

func _lerp_visual(a: Dictionary, b: Dictionary, t: float) -> Dictionary:
	var out := {}
	for k in b:
		if b[k] is Color:
			out[k] = (a[k] as Color).lerp(b[k], t)
		else:
			out[k] = lerpf(float(a[k]), float(b[k]), t)
	return out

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

func rate_storm(p: Dictionary) -> float:
	return clampf(float(p["precip_rate_mm_h"]) * 0.035, 0.0, 0.3)

func _hex(s: String) -> Color:
	return Color.html(s)

func _apply_planet_colors(p: Dictionary) -> void:
	# NONCANONICAL INTENTIONAL designed palettes, opt-in only (owner
	# Dec 21: worlds stay default regular; key C goes noncanonical).
	# Overrides visual palette only; registry physics stays exact.
	# Ground/flora tints are boosted per-channel to counter the PBR
	# texture hue they multiply, so the designed colour reads on screen.
	if not color_mode or not planet_colors.has(p["name"]):
		return
	var c: Dictionary = planet_colors[p["name"]]
	sky_mat.sky_top_color = _hex(c["sky_zenith"])
	sky_mat.sky_horizon_color = _hex(c["sky_horizon"])
	sky_mat.ground_horizon_color = _hex(c["sky_horizon"])
	sky_mat.ground_bottom_color = _hex(c["ground_shadow"])
	env.fog_light_color = _hex(c["atmosphere_fog"])
	env.fog_sky_affect = 0.12
	env.adjustment_saturation = 1.30
	sky_hdri_mat.set_shader_parameter("tint", _hex(c["sky_horizon"]) * 1.7)
	sky_hdri_mat.set_shader_parameter("tint_strength", 0.72)
	var g := _hex(c["ground"])
	grass_asset.albedo_color = Color(g.r * 1.9, g.g * 1.35, g.b * 2.0)
	var gs := _hex(c["ground_shadow"])
	rock_asset.albedo_color = Color(gs.r * 1.8, gs.g * 1.3, gs.b * 1.9)
	terrain.material.set_shader_param("macro_variation1", Color(1.05, 0.92, 1.0))
	terrain.material.set_shader_param("macro_variation2", Color(0.95, 1.0, 0.95))
	var fl := _hex(c["flora"])
	var leaf := Color(fl.r * 2.2, fl.g * 1.9, fl.b * 2.2)
	for i in tree_mats.size():
		if i % 3 == 1:
			(tree_mats[i] as ShaderMaterial).set_shader_parameter("tint", leaf)
	grass_card_mat.albedo_color = fl
	var w := _hex(c["water"])
	water_mat.set_shader_parameter("deep_color", w.darkened(0.35))
	water_mat.set_shader_parameter("shallow_color", w.lightened(0.15))
	water_mat.set_shader_parameter("sky_color", _hex(c["sky_horizon"]))
	storm_mat.albedo_color = Color(_hex(c["atmosphere_fog"]).lerp(Color(0.25, 0.3, 0.28), 0.4), storm_mat.albedo_color.a)
	mist_mat.albedo_color = Color(_hex(c["atmosphere_fog"]), mist_mat.albedo_color.a)

func apply_preset(idx: int) -> void:
	preset_idx = clampi(idx, 0, presets.size() - 1)
	var p: Dictionary = presets[preset_idx]
	var pal: Dictionary = p["palette"]
	var visual_from := _capture_visual() if not biome_to.is_empty() else {}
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
	cloud_mat.albedo_color = Color(1, 1, 1, clampf(0.04 + float(p["humidity"]) * 0.09, 0.05, 0.13))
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
	var tint := Color.WHITE.lerp(hue, 0.42) * 0.56
	terrain.material.set_shader_param("macro_variation1", Color(0.80, 0.86, 0.78).lerp(hue, 0.16))
	terrain.material.set_shader_param("macro_variation2", Color(1.09, 1.05, 0.97))
	grass_asset.albedo_color = tint
	rock_asset.albedo_color = Color(0.78, 0.78, 0.82).lerp(hue, 0.15)
	# Ocean: registry Gerstner components, colours, whitecap foam.
	water_mat.set_shader_parameter("deep_color", _col(pal["water_deep"]))
	water_mat.set_shader_parameter("shallow_color", _col(pal["water_shallow"]))
	water_mat.set_shader_parameter("foam_amount", clampf(0.15 + float(p["whitecap_fraction"]) * 9.0, 0.15, 0.95))
	water_mat.set_shader_parameter("sky_color", _col(pal["sky_horizon"]))
	water_mat.set_shader_parameter("sun_dir", Vector3(0.45, 0.78, 0.35).normalized())
	water_mat.set_shader_parameter("glint_strength", clampf(0.5 + float(pal["sun_energy"]) * 0.45, 0.6, 1.2))
	storm_strength = clampf(float(p["humidity"]) * 0.65 + rate_storm(p) + float(p["wind_ms"]) / 60.0, 0.05, 1.0)
	storm_mat.albedo_color = Color(_col(pal["fog"]).lerp(Color(0.32, 0.34, 0.4), 0.45), clampf(0.05 + storm_strength * 0.22, 0.06, 0.28))
	mist_mat.albedo_color = Color(_col(pal["fog"]).lerp(Color.WHITE, 0.35), clampf(0.012 + float(p["humidity"]) * 0.035, 0.015, 0.05))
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
	env.fog_sky_affect = 0.35
	env.adjustment_saturation = 1.22
	sun_base = sun.light_energy
	# HDRI sky tinted toward planet palette (regular); noncanonical in
	# _apply_planet_colors pushes strength. Reflections follow sky.
	var hor := _col(pal["sky_horizon"])
	var top := _col(pal["sky_top"])
	var tint_c := Color.WHITE.lerp(hor.lerp(top, 0.5) * 1.6, 0.55)
	sky_hdri_mat.set_shader_parameter("tint", tint_c)
	sky_hdri_mat.set_shader_parameter("tint_strength", 0.34)
	_apply_planet_colors(p)
	# HUD physics line. Pauses are "..." and show text carries no em dashes.
	var atm: Dictionary = p["atmosphere"]
	var atm_keys := atm.keys()
	atm_keys.sort_custom(func(a, b): return float(atm[a]) > float(atm[b]))
	var atm_str := "%s %d%% %s %d%%" % [atm_keys[0], int(round(float(atm[atm_keys[0]]) * 100.0)), atm_keys[1], int(round(float(atm[atm_keys[1]]) * 100.0))]
	hud_base = "God Molecule ... %d %s (%s)\n%.2fg ... wind %.1f m/s Beaufort %d ... %s %.1f mm/h fall %.2f m/s strength %d%%\nwaves %.2f m / %.1f s ... air %s ... %d kPa %d C\nKevin approved rig + Mars floating head ... CC0 forest LOD chunks ... storm front\nplanet colors %s ... key C toggles regular default / noncanonical\nKeys 1-6 planets ... WASD/QE fly ... drag look ... Shift fast" % [
		preset_idx + 1, p["name"], p["biome"], float(p["g_rel"]), float(p["wind_ms"]), int(p["beaufort"]),
		ptype.replace("_", " "), rate, fall, int(round(weather_strength * 100.0)), float(p["wave_hs_m"]), float(p["wave_period_s"]),
		atm_str, int(p["pressure_kpa"]), int(p["temperature_c"]), "NONCANONICAL INTENTIONAL" if color_mode else "DEFAULT regular"]
	hud.text = hud_base
	biome_to = _capture_visual()
	if visual_from.is_empty() or shots_all:
		biome_from = biome_to
		biome_t = 1.0
	else:
		biome_from = visual_from
		biome_t = 0.0
		_apply_visual(biome_from)
	applied_log.append({"preset": p["name"], "g_rel": p["g_rel"], "wind_ms": p["wind_ms"],
		"precip_type": ptype, "precip_fall_ms": fall, "wave_hs_m": p["wave_hs_m"],
		"wave_period_s": p["wave_period_s"], "fog_density_applied": env.fog_density,
		"flora_sway_hz": p["flora_sway_hz"], "bird_flap_hz": p["bird_flap_hz"],
		"cloud_drift_ms": p["cloud_drift_ms"], "gravity_ms2": p["gravity_ms2"], "storm_strength": storm_strength, "biome_transition_s": 0.5 if proof_cycle else 1.8})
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
		elif event.keycode == KEY_C:
			color_mode = not color_mode
			apply_preset(preset_idx)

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
		"trees": "polyhaven_cc0_island_tree_02_clustered_lod0_12858_lod1_3177_lod2_276",
		"tree_counts": tree_counts, "streaming": stream_stats,
		"storm": {"mode": "layered_alpha_puffs_compatibility_not_true_volumetric", "puffs": storm_puffs.size(), "mist_puffs": mist_puffs.size(), "strength": storm_strength},
		"ground_blend": "slots_swapped_rock_base_grass_overlay_auto_slope_3.4_blend_sharpness_0.55_grass_forward",
		"water": "gerstner_registry+fresnel_sky_reflection+sun_glint+detail_normal+crest_and_shore_foam_lace",
		"biome_transition": "visual_palette_fog_sun_water_storm_lerp_1.8s_playable_0.5s_proof_registry_exact_at_end",
		"planet_colors": "regular_default_saved_noncanonical_opt_in_key_C_toggle_owner_dec21",
		"planet_color_default_mode": "regular", "planet_color_active_mode": "noncanonical" if color_mode else "regular",
		"planet_colors_on": color_mode, "planet_color_palettes": planet_colors.size(),
		"ground": "polyhaven_cc0_grass_ground+rock_face_03_1k_pbr_md5_verified",
		"kevin": "static_v6_approved_389329v_775630t_decimated_26031v_58153t_scale2.3",
		"mars": "approved_static_rig0_floating_head_185099v_decimated_46817t_double_head_feature",
		"collision_max_penetration_m": max_penetration,
		"kevin_min_ground_clearance_m": min_ground_clearance,
		"weather_strength": weather_strength,
		"quality_wave_dec23": "soreal_v15_v17_systems_hdri_sky_cc0+scanned_props+grime_macro+grade+leaves+cloud_dim",
		"sky": "polyhaven_cc0_kloofendal_48d_partly_cloudy_puresky_2k_hdri_tinted_per_planet_reflection_source_sky",
		"props": prop_counts, "prop_tris": prop_tris,
		"prop_min_clearance_m": prop_min_clearance,
		"leaves": leaves.size(), "leaves_landed": leaves_landed,
		"grade": "filmic_exposure1.12_saturation1.22_contrast1.06_glow0.35",
		"ground_uv_scale": "grass0.22_rock0.14_detail_density_up"}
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
	# Storm front advects downwind at 0.45x registry wind, wraps upwind;
	# ground mist drifts slowly. Biome visual transition lerps palette,
	# fog, sun, water and storm colours; registry physics is exact at end.
	var storm_v := Vector3(cos(wind_rad), 0, sin(wind_rad)) * float(p["wind_ms"]) * 0.45
	for c in storm_puffs:
		c.position += storm_v * delta
		if Vector2(c.position.x - clearing.x, c.position.z - clearing.z).length() > 540.0:
			c.position -= storm_v.normalized() * 950.0
	for c in mist_puffs:
		c.position += storm_v * 0.16 * delta
		if Vector2(c.position.x - clearing.x, c.position.z - clearing.z).length() > 175.0:
			c.position -= storm_v.normalized() * 320.0
	if biome_t < 1.0:
		biome_t = clampf(biome_t + delta / (0.5 if proof_cycle else 1.8), 0.0, 1.0)
		var bt := biome_t * biome_t * (3.0 - 2.0 * biome_t)
		_apply_visual(_lerp_visual(biome_from, biome_to, bt))
	if frame_count % 30 == 1:
		_update_streaming()
	if frame_count % 15 == 0 and hud_base != "":
		hud.text = hud_base + "\nforest %d trees ... chunks %d/%d active ... %dk tris resident %dk culled ... storm %d%%" % [int(tree_counts["near"]) + int(tree_counts["mid"]) + int(tree_counts["far"]), int(stream_stats["chunks_active"]), int(stream_stats["chunks_total"]), int(stream_stats["tris_active"]) / 1000, int(stream_stats["tris_culled"]) / 1000, int(round(storm_strength * 100.0))]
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
	# Passing-cloud sun dimming (So Real v3/v4 ambience), frame-time based.
	var dim := 0.84 + 0.16 * sin(t * 0.23 + 1.7) * sin(t * 0.071)
	if biome_t >= 1.0:
		sun.light_energy = sun_base * dim
	_update_leaves(delta, t, Vector2(cos(wind_rad), sin(wind_rad)), float(p["wind_ms"]))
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
		var rad := lerpf(34.0, 27.0, f)
		cam.global_position = clearing + Vector3(sin(ang) * rad, lerpf(13.0, 20.0, f), cos(ang) * rad)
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


func _prop_meshes(path: String) -> Array:
	var scene: PackedScene = load(path)
	var inst = scene.instantiate()
	var out: Array = []
	var stack: Array = [inst]
	while not stack.is_empty():
		var n = stack.pop_back()
		if n is MeshInstance3D:
			out.append((n as MeshInstance3D).mesh)
		for ch in n.get_children():
			stack.append(ch)
	inst.queue_free()
	return out

func _build_props() -> void:
	# So Real v16/v17 density route: real scanned Poly Haven CC0 props,
	# baked-decimated (decimate_props.py), clustered scatter with slope/
	# height rejection, ground-clamped to terrain height (ground
	# controller), Kevin walk circle kept clear, visibility-ranged.
	var specs := [
		["fern_02", "res://assets/fern_02_dec.glb", 90, 4.2, 1556],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 120, 7.0, 1966],
		["rock_moss_set_01", "res://assets/rock_moss_set_01_dec.glb", 45, 2.1, 5790],
		["dead_tree_trunk_02", "res://assets/dead_tree_trunk_02_dec.glb", 8, 1.4, 8312],
	]
	var rng := RandomNumberGenerator.new()
	rng.seed = 23117
	for spec in specs:
		var meshes := _prop_meshes(spec[1])
		var spots: Array = []
		var tries := 0
		while spots.size() < int(spec[2]) and tries < 20000:
			tries += 1
			var a := rng.randf() * TAU
			var r := 15.0 + sqrt(rng.randf()) * 115.0
			var pos := clearing + Vector3(cos(a) * r, 0, sin(a) * r)
			pos.y = terrain.data.get_height(pos)
			if pos.y < 2.5 or pos.y > 52.0:
				continue
			var slope := absf(terrain.data.get_height(pos + Vector3(3, 0, 0)) - terrain.data.get_height(pos - Vector3(3, 0, 0))) + absf(terrain.data.get_height(pos + Vector3(0, 0, 3)) - terrain.data.get_height(pos - Vector3(0, 0, 3)))
			if slope > 4.5:
				continue
			spots.append(pos)
			prop_min_clearance = minf(prop_min_clearance, r - 10.0)
		var xforms: Array = []
		for pos in spots:
			var sc := float(spec[3]) * rng.randf_range(0.75, 1.35)
			var b := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3(sc, sc * rng.randf_range(0.85, 1.15), sc))
			var lift := 0.38 * sc if String(spec[0]) == "rock_moss_set_01" else (0.16 * sc if String(spec[0]) == "dead_tree_trunk_02" else -0.06)
			xforms.append(Transform3D(b, pos + Vector3(0, lift, 0)))
		for mesh in meshes:
			var mm := MultiMesh.new()
			mm.transform_format = MultiMesh.TRANSFORM_3D
			mm.mesh = mesh
			mm.instance_count = xforms.size()
			mm.custom_aabb = AABB(clearing - Vector3(180, 80, 180), Vector3(360, 160, 360))
			for i in xforms.size():
				mm.set_instance_transform(i, xforms[i])
			var mmi := MultiMeshInstance3D.new()
			mmi.multimesh = mm
			mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mmi.visibility_range_end = 300.0
			mmi.visibility_range_end_margin = 40.0
			add_child(mmi)
		prop_counts[spec[0]] = spots.size()
		prop_tris += spots.size() * int(spec[4])
		print("GM_PROP ", spec[0], " count=", spots.size(), " tris_each=", spec[4], " meshes=", meshes.size())

func _build_leaves() -> void:
	# Falling leaves (So Real v3/v4): diamond leaf shape (no square
	# cards), wind-gust drift + flutter, land on terrain surface.
	var verts := PackedVector3Array([Vector3(0, 0, -0.32), Vector3(0.16, 0.03, 0), Vector3(0, 0, 0.32), Vector3(-0.16, 0.03, 0)])
	var idx := PackedInt32Array([0, 1, 2, 0, 2, 3])
	var arr := []
	arr.resize(Mesh.ARRAY_MAX)
	arr[Mesh.ARRAY_VERTEX] = verts
	arr[Mesh.ARRAY_INDEX] = idx
	var normals := PackedVector3Array([Vector3.UP, Vector3.UP, Vector3.UP, Vector3.UP])
	arr[Mesh.ARRAY_NORMAL] = normals
	var mesh := ArrayMesh.new()
	mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
	var mat := StandardMaterial3D.new()
	mat.albedo_color = Color(0.16, 0.30, 0.10)
	mat.roughness = 0.9
	mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	mesh.surface_set_material(0, mat)
	var rng := RandomNumberGenerator.new()
	rng.seed = 517
	for i in 36:
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		var a := rng.randf() * TAU
		var r := rng.randf_range(16.0, 60.0)
		mi.position = clearing + Vector3(cos(a) * r, rng.randf_range(6.0, 20.0), sin(a) * r)
		mi.scale = Vector3.ONE * rng.randf_range(0.45, 0.8)
		add_child(mi)
		leaves.append({"node": mi, "phase": rng.randf() * TAU, "fall": rng.randf_range(0.55, 1.05), "rest": 0.0})
	print("GM_LEAVES ", leaves.size())

func _update_leaves(delta: float, t: float, wind_vec: Vector2, wind_ms: float) -> void:
	for leaf in leaves:
		var mi: MeshInstance3D = leaf["node"]
		if float(leaf["rest"]) > 0.0:
			leaf["rest"] = float(leaf["rest"]) - delta
			if float(leaf["rest"]) <= 0.0:
				mi.position = clearing + Vector3(sin(leaf["phase"] * 7.0) * 38.0, 16.0, cos(leaf["phase"] * 5.0) * 38.0)
			continue
		var ph := float(leaf["phase"])
		mi.position += Vector3(wind_vec.x * wind_ms * 0.16 * gust_now + sin(t * 2.1 + ph) * 0.7,
			-float(leaf["fall"]), wind_vec.y * wind_ms * 0.16 * gust_now + cos(t * 1.7 + ph) * 0.7) * delta
		mi.rotation = Vector3(sin(t * 2.6 + ph) * 0.9, ph + t * 0.8, cos(t * 2.2 + ph) * 0.9)
		var ground_h := terrain.data.get_height(mi.position)
		if mi.position.y <= ground_h + 0.05:
			mi.position.y = ground_h + 0.05
			mi.rotation = Vector3(0, ph, 0)
			leaf["rest"] = 2.5
			leaves_landed += 1
