import re,os
p=os.path.expanduser("~/workspace/god-molecule-procedural-fix-dec23/project/main.gd")
s=open(p).read()
def repl_func(src,name,new):
    pat=re.compile(r'\nfunc '+name+r'\(.*?(?=\nfunc |\Z)',re.S)
    assert pat.search(src),name
    return pat.sub("\n"+new.rstrip()+"\n",src,count=1)

s=s.replace('hud.add_theme_font_size_override("font_size", 19)','hud.add_theme_font_size_override("font_size", 13)\n\thud.visible = false  # audit item 1: HUD OFF in proof (key H in game)')
s=s.replace('''	if event is InputEventKey and event.pressed and event.keycode == KEY_C:''','''	if event is InputEventKey and event.pressed and event.keycode == KEY_H:
		hud.visible = not hud.visible
	if event is InputEventKey and event.pressed and event.keycode == KEY_C:''')
# rain box -> capsule
s=s.replace('''		var bm := BoxMesh.new()
		bm.size = Vector3(0.018, 0.42, 0.018)''','''		var bm := CapsuleMesh.new()
		bm.radius = 0.008
		bm.height = 0.42''')
# shaft intensity zero everywhere (shafts no longer built; keep loops harmless)
s=s.replace('set_shader_parameter("intensity", 0.045)','set_shader_parameter("intensity", 0.0)')
s=s.replace('float(u["shaft"])','0.0')
s=s.replace('clamp(0.045 + p["fog_extinction_per_m"] * 7.0, 0.045, 0.14)','clamp(0.10 + p["fog_extinction_per_m"] * 7.0, 0.10, 0.22)')

# ---- helpers appended before _build_world ----
helpers=r'''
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

'''
s=s.replace("\nfunc _build_world() -> void:",helpers+"\nfunc _build_world() -> void:",1)

# ---- trees: species set ----
s=repl_func(s,"_scatter_trees",r'''
func _scatter_trees() -> void:
	# Audit item 10: tree SET, not one tree x544. Island tree LODs +
	# quiver tree + pachira + dead trunks, non-uniform scale per instance.
	var lod_defs = [
		["res://assets/island_tree_02/tree_lod0.glb", 22, "island_near", 11.0, 55.0, 0.85, 1.35],
		["res://assets/island_tree_02/tree_lod1.glb", 95, "island_mid", 18.0, 95.0, 0.8, 1.45],
		["res://assets/island_tree_02/tree_lod2.glb", 165, "island_far", 45.0, 125.0, 0.75, 1.6],
		["res://assets/creatures/quiver_tree_01.glb", 72, "quiver", 16.0, 110.0, 4.5, 8.0],
		["res://assets/creatures/pachira_aquatica_01.glb", 64, "pachira", 13.0, 95.0, 7.0, 12.0],
		["res://assets/dead_tree_trunk_02_dec.glb", 42, "dead_trunk", 14.0, 105.0, 0.9, 1.7],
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
''')
s=s.replace('var tree_counts := {"near": 0, "mid": 0, "far": 0}','var tree_counts := {}')
s=s.replace('"tree_total": tree_counts["near"] + tree_counts["mid"] + tree_counts["far"],',
 '"tree_total": tree_counts.values().reduce(func(a, b): return a + b, 0),')

# ---- props: plant kinds + sway ----
s=repl_func(s,"_scatter_props",r'''
func _scatter_props() -> void:
	# Audit item 8: several scanned plant kinds, varied size, wind sway
	# shader on every instance (mode 1), ground-clamped, clearing kept.
	var defs = [
		["fern_02", "res://assets/fern_02_dec.glb", 70, 1.1, 2.3],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 95, 3.2, 6.8],
		["calathea", "res://assets/creatures/calathea_orbifolia_01.glb", 55, 1.6, 3.0],
		["anthurium", "res://assets/creatures/anthurium_botany_01.glb", 45, 1.5, 2.8],
		["shrub_01", "res://assets/creatures/shrub_01.glb", 40, 3.0, 5.5],
		["dandelion", "res://assets/creatures/dandelion_01.glb", 35, 1.2, 2.2],
		["iceplant", "res://assets/creatures/crystalline_iceplant.glb", 30, 1.4, 2.6],
		["rock_moss_set_01", "res://assets/rock_moss_set_01_dec.glb", 40, 0.5, 1.2],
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
''')
s=repl_func(s,"_scatter_props_extra",r'''
func _scatter_props_extra() -> void:
	# Extra density ring of the same real plant kinds (no star stamps).
	var defs = [
		["fern_02", "res://assets/fern_02_dec.glb", 45, 1.0, 2.0],
		["grass_medium_01", "res://assets/grass_medium_01_dec.glb", 60, 3.0, 6.0],
		["calathea", "res://assets/creatures/calathea_orbifolia_01.glb", 30, 1.4, 2.6],
		["shrub_01", "res://assets/creatures/shrub_01.glb", 25, 2.6, 4.8],
		["rock_moss_set_01", "res://assets/creatures/../rock_moss_set_01_dec.glb", 18, 0.45, 0.95],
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
''')
# _multimesh sway param
s=s.replace("func _multimesh(parts: Array, transforms: Array, parent: Node, collect_mats := false, cast := true) -> int:",
"func _multimesh(parts: Array, transforms: Array, parent: Node, collect_mats := false, cast := true, sway := false) -> int:")
s=s.replace("\t\tparent.add_child(mmi)\n",
"""\t\tparent.add_child(mmi)
\t\tif sway:
\t\t\tfor surf in mesh.get_surface_count():
\t\t\t\tmmi.set_surface_override_material(surf, _shader_mat(mesh.surface_get_material(surf), 1.0, Color(1, 1, 1), 0.0, 1.0, 0.0, 0.0))
""",1)

# ---- atmosphere: no shafts, small mist puffs, real birds ----
s=repl_func(s,"_build_atmosphere",r'''
func _build_atmosphere() -> void:
	# Audit items 2 + 11: sunbeam stripe cones DELETED. Volume is real
	# exponential fog + sun scatter (apply_planet) and 140 small soft
	# mist puffs whose alpha reaches 0 before any edge. No square patches.
	shafts = []
	var mist_shader: Shader = load("res://mist.gdshader")
	for i in 140:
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
	# Audit items 7 + 12: real bird models. Stork/parrot/flamingo flap
	# from source morph animation, white originals tinted to species
	# colour; eagle/blue-jay/hornbill are real scanned-style bodies
	# gliding with bank + bob (labelled static-source in report).
	var bird_defs = [
		["stork", 3.4, Color(0.94, 0.92, 0.88), "stork"],
		["parrot", 2.2, Color(0.35, 0.95, 0.45), "parrot"],
		["flamingo", 3.0, Color(1.0, 0.55, 0.68), "flamingo"],
		["flying-bald-eagle", 3.2, Color(1, 1, 1), ""],
		["blue-jay", 1.5, Color(1, 1, 1), ""],
		["great-hornbill", 2.4, Color(1, 1, 1), ""],
	]
	for i in 18:
		var def = bird_defs[i % bird_defs.size()]
		var bird := _load_model("res://assets/creatures/" + def[0] + ".glb", def[1])
		_tint_model(bird, def[2])
		if def[3] != "":
			_play_anim(bird, def[3], rng.randf_range(0.85, 1.1))
		atmo_root.add_child(bird)
		birds.append({"node": bird, "r": rng.randf_range(20.0, 52.0),
			"h": rng.randf_range(13.0, 27.0), "phase": rng.randf() * TAU,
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
''')
# bird advance: remove wing children flap, add bank
s=s.replace('''		var flap_a := sin(t * flap * TAU + b["phase"] * 3.0) * 0.75
		(node.get_child(0) as Node3D).rotation.z = flap_a
		(node.get_child(1) as Node3D).rotation.z = -flap_a''',
'''		node.rotation.z = 0.35 * b["dir"] + sin(t * flap + b["phase"]) * 0.06''')

# ---- fauna ----
s=repl_func(s,"_build_fauna",r'''
func _build_fauna() -> void:
	# Audit items 7 + 9 + 12: ball herd / stick birds / rectangle bugs
	# DELETED. Real models only. Fox walks on its source rig, horse
	# gallops on source morphs; static-source quadrupeds get computed
	# diagonal-pair leg swing in creature.gdshader (legs move, body
	# still) + whole-body gait bob. White originals tinted.
	var grazer_defs = [
		# file, scale, tint, leg_top, swing, speed, home
		["cartoon-hippo", 3.6, Color(0.82, 0.72, 0.78), 0.34, 0.10, 1.7, Vector3(-9, 0, -20)],
		["low-poly-elephant", 4.6, Color(0.78, 0.8, 0.86), 0.42, 0.09, 1.5, Vector3(2, 0, -23)],
		["tapir", 3.0, Color(1, 1, 1), 0.4, 0.11, 1.9, Vector3(11, 0, -19)],
		["low-poly-deer-doe", 2.3, Color(1, 1, 1), 0.5, 0.13, 2.6, Vector3(-16, 0, -13)],
		["low-poly-zebra", 2.9, Color(1, 1, 1), 0.45, 0.12, 2.4, Vector3(17, 0, -12)],
		["argali-sheep", 2.4, Color(1, 1, 1), 0.42, 0.11, 2.2, Vector3(-20, 0, -4)],
		["low-poly-giraffe", 4.8, Color(1, 1, 1), 0.55, 0.1, 1.8, Vector3(21, 0, -22)],
		["ostrich", 2.7, Color(1, 1, 1), 0.5, 0.14, 2.8, Vector3(-13, 0, 4)],
		["low-poly-bear", 2.9, Color(1, 1, 1), 0.4, 0.1, 1.8, Vector3(19, 0, 3)],
		["golden-jackal", 1.8, Color(1, 1, 1), 0.45, 0.13, 3.0, Vector3(-6, 0, 8)],
		["low-poly-gray-wolf", 2.2, Color(1, 1, 1), 0.45, 0.13, 3.0, Vector3(8, 0, 9)],
		["cartoon-crocodile", 3.8, Color(1, 1, 1), 0.3, 0.07, 1.4, Vector3(-24, 0, -18)],
	]
	for i in grazer_defs.size():
		var def = grazer_defs[i]
		var g := _load_model("res://assets/creatures/" + def[0] + ".glb", def[1])
		_apply_creature_shader(g, 0.0, def[2], rng.randf() * TAU, def[5], def[3], def[4])
		var home: Vector3 = def[6]
		g.position = Vector3(home.x, height_at(home.x, home.z), home.z)
		atmo_root.add_child(g)
		grazers.append({"node": g, "phase": rng.randf() * TAU,
			"heading": rng.randf() * TAU, "home": g.position, "species": def[0],
			"speed": 0.45 + def[5] * 0.12})
	# Rigged fox (source Walk) + morph horse (source gallop)
	var fox := _load_model("res://assets/creatures/fox.glb", 1.7)
	_play_anim(fox, "Walk", 1.0)
	fox.position = Vector3(-4, height_at(-4, -14), -14)
	atmo_root.add_child(fox)
	grazers.append({"node": fox, "phase": 0.0, "heading": 0.6, "home": fox.position,
		"species": "fox_rig_walk", "speed": 0.8})
	var horse := _load_model("res://assets/creatures/horse.glb", 3.1)
	_tint_model(horse, Color(0.55, 0.36, 0.22))
	_play_anim(horse, "horse", 0.9)
	horse.position = Vector3(6, height_at(6, -15), -15)
	atmo_root.add_child(horse)
	grazers.append({"node": horse, "phase": 1.0, "heading": -0.6, "home": horse.position,
		"species": "horse_morph_gallop", "speed": 1.1})
	# Mantis close-up hero (white/flat fix: pink-green tint + leg swing)
	var mantis := _load_model("res://assets/creatures/orchid-mantis.glb", 1.6)
	_apply_creature_shader(mantis, 0.0, Color(0.75, 1.0, 0.62), 0.0, 3.2, 0.55, 0.08)
	mantis.position = Vector3(0, height_at(0, -9), -9)
	atmo_root.add_child(mantis)
	grazers.append({"node": mantis, "phase": 2.0, "heading": 0.2, "home": mantis.position,
		"species": "orchid-mantis", "speed": 0.22})
	# Dragonflies: modelled segmented body, compound eyes, veined
	# shaped wings that flap (named wing nodes), 6 legs, antennae.
	for i in 14:
		var d := _load_model("res://assets/npc/dragonfly.glb", 0.85)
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
		var b := _load_model("res://assets/creatures/" + ("fuzzy-bumblebee" if is_bee else "low-poly-butterfly") + ".glb",
			0.55 if is_bee else 0.8)
		_apply_creature_shader(b, 2.0, Color(1, 1, 1), rng.randf() * TAU, 11.0, 0.0, 0.0)
		atmo_root.add_child(b)
		var a := rng.randf() * TAU
		var r := rng.randf_range(7.0, 36.0)
		butterflies.append({"node": b, "wings": [],
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "phase": rng.randf() * TAU})
	# Beetles / snail / crab: real crawlers with leg-swing shader.
	var crawler_defs = [["dung-beetle", 0.75], ["garden-snail", 0.8], ["blue_crab", 1.1], ["low-poly-frog", 0.8]]
	for i in 14:
		var def = crawler_defs[i % crawler_defs.size()]
		var b := _load_model("res://assets/creatures/" + def[0] + ".glb", def[1])
		_apply_creature_shader(b, 0.0, Color(1, 1, 1), rng.randf() * TAU, 5.0, 0.45, 0.05)
		atmo_root.add_child(b)
		var a := rng.randf() * TAU
		var r := rng.randf_range(8.0, 34.0)
		beetles.append({"node": b, "phase": rng.randf() * TAU, "heading": rng.randf() * TAU,
			"pos": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "species": def[0]})
''')

# ---- NPCs ----
s=repl_func(s,"_build_npcs",r'''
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
''')

# ---- fauna advance adapt ----
s=s.replace('''		if not grazing:
			node.position += dir * 0.55 * dt
		node.position.y = height_at(node.position.x, node.position.z)
		node.rotation.y = g["heading"] + PI
		(g["head"] as Node3D).rotation.x = lerpf((g["head"] as Node3D).rotation.x,
			0.85 if grazing else 0.08 + sin(t * stride * TAU + g["phase"]) * 0.05, 0.04)''',
'''		if not grazing:
			node.position += dir * float(g.get("speed", 0.55)) * dt
		node.position.y = height_at(node.position.x, node.position.z) + (0.0 if grazing else abs(sin(t * stride * 2.0 + g["phase"])) * 0.05)
		node.rotation.y = g["heading"] + PI
		node.rotation.x = lerpf(node.rotation.x, 0.16 if grazing else sin(t * stride * TAU + g["phase"]) * 0.02, 0.04)
		node.rotation.z = sin(t * stride * TAU + g["phase"]) * (0.0 if grazing else 0.025)''')
s=s.replace('''		for wi in d["wings"].size():
			(d["wings"][wi] as Node3D).rotation.z = sin(t * 42.0 + d["phase"]) * 0.55 * (1.0 if wi % 2 == 0 else -1.0)''',
'''		for wi in d["wings"].size():
			(d["wings"][wi] as Node3D).rotation.x = sin(t * 42.0 + d["phase"]) * 0.5''')
s=s.replace('''		var flap := sin(t * 11.0 + b["phase"] * 4.0) * 0.95
		(b["wings"][0] as Node3D).rotation.z = flap
		(b["wings"][1] as Node3D).rotation.z = -flap''',
'''		node.rotation.z = sin(t * 3.0 + b["phase"]) * 0.18''')
# butterfly node var exists? in loop: var node defined yes

# ---- leaves shaped ----
s=repl_func(s,"_build_leaves",r'''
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
''')

# ---- telemetry additions ----
s=s.replace('"volumetric_note": "Compatibility renderer: no volumetric fog; shafts+mist+exp fog carry volume",',
'''"volumetric_note": "Compatibility renderer: no volumetric fog; exponential fog + sun scatter + 140 small soft mist puffs; sunbeam cones deleted",
		"hud_visible_in_proof": hud.visible if hud else false,
		"audit_fix_dec23": "12 items: hud off, shafts deleted, gerstner foam+haze water, modelled door/rain/bell/lantern, real fauna rig+morph+leg-swing shader, plant kinds+sway, shaped wings/leaves, tree species set, small mist puffs, tinted white models",
		"grazer_species": grazers.map(func(g): return g.get("species", "?")),
		"bird_species": birds.map(func(b): return b.get("species", "?")),''')

# ---- movie tour ----
s=repl_func(s,"_run_movie",r'''
func _run_movie() -> void:
	# Normal-speed proof tour: dt = 1/12 per frame, played at 12 fps.
	# HUD off. Plain labels are burned in by the proof script, not HUD.
	set_process(false)
	get_window().size = Vector2i(960, 540)
	after_mode = true
	upgrade_mode = true
	apply_planet(0)
	var shots = [
		# seconds, cam pos, look at, planet
		[3.0, Vector3(0, 14, 34), Vector3(0, 6, -14), 0],
		[3.0, Vector3(-7, 4.5, 8), Vector3(-15, 2.5, 1), 0],
		[3.0, Vector3(7, 4.5, 7), Vector3(15.5, 2.2, -1), 0],
		[3.0, Vector3(-5, 4.5, -3), Vector3(-12.5, 2.6, -12), 0],
		[3.0, Vector3(6, 4.5, -6), Vector3(13.5, 2.6, -15), 0],
		[4.0, Vector3(0, 5, -6), Vector3(0, 2.0, -21), 0],
		[3.0, Vector3(0, 3.2, -4), Vector3(0, 1.2, -10), 0],
		[3.0, Vector3(-14, 6, 14), Vector3(6, 4, -18), 1],
		[3.0, Vector3(18, 7, 16), Vector3(-8, 3, -16), 2],
		[3.0, Vector3(0, 16, 52), Vector3(0, 4, -60), 0],
		[3.0, Vector3(30, 10, 30), Vector3(0, 5, -20), 3],
	]
	var frame := 0
	for shot in shots:
		if int(shot[3]) != planet_idx:
			apply_planet(int(shot[3]))
		var frames := int(float(shot[0]) * 12.0)
		var cam0: Vector3 = shot[1]
		var look0: Vector3 = shot[2]
		for k in frames:
			var f := float(k) / max(frames - 1, 1)
			camera.position = cam0 + Vector3(sin(f * 1.2) * 2.2, sin(f * PI) * 0.8, -f * 2.0)
			camera.look_at(look0 + Vector3(sin(f * 2.0) * 1.2, 0, 0), Vector3.UP)
			_advance(1.0 / 12.0)
			await _capture(out_dir + "/frame_%03d.png" % frame)
			frame += 1
	var f2 := FileAccess.open(out_dir + "/telemetry_proof.json", FileAccess.WRITE)
	f2.store_string(JSON.stringify(_telemetry("movie"), "\t"))
	print("MOVIE DONE frames=", frame)
	get_tree().quit()
''')
open(p,"w").write(s)
print("patched",len(s))
