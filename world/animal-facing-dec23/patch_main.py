#!/usr/bin/env python3
# Muse Fringe: animal facing fix + HQ quality upgrade patch for main.gd.
# Root cause: every probed species' head is native +Z (butterfly -Z),
# old code used rotation.y = heading + PI (and birds look_at, which
# points -Z along velocity) => facing . velocity = -1, walking backward.
import pathlib
P = pathlib.Path.home() / "workspace/god-molecule-animal-facing-dec23/project/main.gd"
s = P.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) >= n, f"NOT FOUND: {old[:90]!r} count={s.count(old)}"
    s = s.replace(old, new, n)

# --- state vars ---
rep("var out_dir := \"\"\n", """var out_dir := ""
# --- Animal facing fix + HQ quality (Muse Fringe, Dec 23) ---
# Probed native head direction (proof/probe*_contact.jpg, red=+Z):
# all species head +Z except low-poly-butterfly head -Z.
var legacy_facing := false  # true reproduces pre-fix backward walk (before proof)
var quality_on := true
var creature_mats: Array = []
var blob_shadows: Array = []
var gate_recording := false
var gate_stats := {}
const FORWARD_OFFSET := {"low-poly-butterfly": PI}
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
""")

# --- cmdline modes ---
rep("""	if "--universes" in OS.get_cmdline_user_args():""",
"""	if "--legacy-facing" in OS.get_cmdline_user_args():
		legacy_facing = true
		_set_quality(false)
	if "--gate-run" in OS.get_cmdline_user_args():
		await _run_gate()
	elif "--facing-stills" in OS.get_cmdline_user_args():
		await _run_facing_stills()
	elif "--universes" in OS.get_cmdline_user_args():""")

# --- shader mat quality param + registry ---
rep("""	sm.set_shader_parameter("alpha_scissor", 0.35)""",
"""	sm.set_shader_parameter("alpha_scissor", 0.35)
	sm.set_shader_parameter("quality", 1.0 if quality_on else 0.0)
	creature_mats.append(sm)""")

# --- HQ loader ---
rep("""func _load_model(path: String, scale_v: float) -> Node3D:
	var n: Node3D = load(path).instantiate()
	n.scale = Vector3.ONE * scale_v
	return n
""",
"""func _load_model(path: String, scale_v: float) -> Node3D:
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
""")

# --- birds: owl added alongside, HQ load ---
rep("""		["great-hornbill", 2.4, Color(1, 1, 1), ""],
	]""",
"""		["great-hornbill", 2.4, Color(1, 1, 1), ""],
		["low-poly-owl", 2.0, Color(1, 1, 1), ""],  # added alongside (HQ)
	]""")
rep("""		var bird := _load_model("res://assets/creatures/" + def[0] + ".glb", def[1])""",
"""		var bird := _load_animal(def[0], def[1])""")
rep("	for i in 18:\n		var def = bird_defs", "	for i in 21:\n		var def = bird_defs")

# --- birds advance: yaw from velocity, not look_at ---
rep("""		node.position = pos
		node.look_at(pos + vel, Vector3.UP)
		node.rotation.z = 0.35 * b["dir"] + sin(t * flap + b["phase"]) * 0.06""",
"""		node.position = pos
		if legacy_facing:
			node.look_at(pos + vel, Vector3.UP)  # pre-fix: -Z along vel, head +Z = backward
			node.rotation.z = 0.35 * b["dir"] + sin(t * flap + b["phase"]) * 0.06
		else:
			var pitch := -asin(clamp(vel.y / max(vel.length(), 0.001), -1.0, 1.0))
			node.rotation = Vector3(pitch, _yaw_for(vel, b["species"]),
				0.35 * b["dir"] + sin(t * flap + b["phase"]) * 0.06)
		_record_gate(b["species"], node, vel)""")

# --- grazers: HQ load, speed-matched stride, blob shadow, scale stored ---
rep("""		var g := _load_model("res://assets/creatures/" + def[0] + ".glb", def[1])
		_apply_creature_shader(g, 0.0, def[2], rng.randf() * TAU, def[5], def[3], def[4])
		var home: Vector3 = def[6]
		g.position = Vector3(home.x, height_at(home.x, home.z), home.z)
		atmo_root.add_child(g)
		grazers.append({"node": g, "phase": rng.randf() * TAU,
			"heading": rng.randf() * TAU, "home": g.position, "species": def[0],
			"speed": 0.45 + def[5] * 0.12})""",
"""		var g := _load_animal(def[0], def[1])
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
			"speed": spd, "scale_v": def[1]})""")

rep("""	var fox := _load_model("res://assets/creatures/fox.glb", 1.7)""",
"""	var fox := _load_animal("fox", 1.7)""")
rep("""	var horse := _load_model("res://assets/creatures/horse.glb", 3.1)""",
"""	var horse := _load_animal("horse", 3.1)""")
rep("""	var mantis := _load_model("res://assets/creatures/orchid-mantis.glb", 1.6)""",
"""	var mantis := _load_animal("orchid-mantis", 1.6)""")
rep("""	grazers.append({"node": mantis, "phase": 2.0, "heading": 0.2, "home": mantis.position,
		"species": "orchid-mantis", "speed": 0.22})""",
"""	grazers.append({"node": mantis, "phase": 2.0, "heading": 0.2, "home": mantis.position,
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
	_add_grazer("desert-scorpion", 1.5, Color(1, 1, 1), 0.45, 0.08, Vector3(0.5, 0, -4.2), 0.4, 3.5, 0.03, 0.02, 0.02)""")

# helper _add_grazer before _build_fauna
rep("func _build_fauna() -> void:",
"""func _add_grazer(name: String, scale_v: float, tint: Color, leg_top: float,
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

func _build_fauna() -> void:""")

# --- butterflies/bees: HQ, species stored ---
rep("""		var b := _load_model("res://assets/creatures/" + ("fuzzy-bumblebee" if is_bee else "low-poly-butterfly") + ".glb",
			0.4 if is_bee else 0.55)""",
"""		var b := _load_animal("fuzzy-bumblebee" if is_bee else "low-poly-butterfly",
			0.4 if is_bee else 0.55)""")
rep("""		butterflies.append({"node": b, "wings": [],
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "phase": rng.randf() * TAU})""",
"""		butterflies.append({"node": b, "wings": [],
			"species": "fuzzy-bumblebee" if is_bee else "low-poly-butterfly",
			"base": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "phase": rng.randf() * TAU})""")

# --- crawlers: HQ + blob ---
rep("""		var b := _load_model("res://assets/creatures/" + def[0] + ".glb", def[1])""",
"""		var b := _load_animal(def[0], def[1])""")
rep("""		beetles.append({"node": b, "phase": rng.randf() * TAU, "heading": rng.randf() * TAU,
			"pos": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "species": def[0]})""",
"""		_add_blob(b, float(def[1]) * 0.62)
		beetles.append({"node": b, "phase": rng.randf() * TAU, "heading": rng.randf() * TAU,
			"pos": Vector3(cos(a) * r, 0, sin(a) * r - 6.0), "species": def[0]})""")

# --- grazer advance: facing fix + roam/bob/roll/pitch + gate ---
rep("""		if to_home.length() > 16.0:""",
"""		if to_home.length() > float(g.get("roam", 16.0)):""")
rep("""		node.position.y = height_at(node.position.x, node.position.z) + (0.0 if grazing else abs(sin(t * stride * 2.0 + g["phase"])) * 0.05)
		node.rotation.y = g["heading"] + PI
		node.rotation.x = lerpf(node.rotation.x, 0.16 if grazing else sin(t * stride * TAU + g["phase"]) * 0.02, 0.04)
		node.rotation.z = sin(t * stride * TAU + g["phase"]) * (0.0 if grazing else 0.025)""",
"""		node.position.y = height_at(node.position.x, node.position.z) + (0.0 if grazing else abs(sin(t * stride * 2.0 + g["phase"])) * float(g.get("bob", 0.05)))
		# FACING FIX: head is native +Z, so yaw = heading (was heading + PI = backward)
		node.rotation.y = g["heading"] + _forward_offset(g["species"]) + (PI if legacy_facing else 0.0)
		node.rotation.x = lerpf(node.rotation.x, float(g.get("graze_pitch", 0.16)) if grazing else sin(t * stride * TAU + g["phase"]) * 0.02, 0.04)
		node.rotation.z = sin(t * stride * TAU + g["phase"]) * (0.0 if grazing else float(g.get("roll", 0.025)))
		if not grazing:
			_record_gate(g["species"], node, dir)""")

# --- dragonflies: derivative yaw ---
rep("""		node.rotation.y = t * 1.7 + d["phase"]""",
"""		var dvel := Vector3(cos(t * 1.7 + d["phase"]) * 1.7 * 3.2, 0,
			-sin(t * 1.3 + d["phase"]) * 1.3 * 3.2)
		node.rotation.y = (t * 1.7 + d["phase"]) if legacy_facing else _yaw_for(dvel, "dragonfly")
		_record_gate("dragonfly", node, dvel)""")

# --- butterflies: derivative yaw ---
rep("""		node.rotation.y = sin(t * 0.55 + b["phase"]) * 1.2
		node.rotation.z = sin(t * 3.0 + b["phase"]) * 0.18""",
"""		var bvel := Vector3(cos(t * 0.55 + b["phase"]) * 0.55 * 4.5, 0,
			-sin(t * 0.42 + b["phase"]) * 0.42 * 4.5)
		node.rotation.y = sin(t * 0.55 + b["phase"]) * 1.2 if legacy_facing else _yaw_for(bvel, b["species"])
		node.rotation.z = sin(t * 3.0 + b["phase"]) * 0.18
		_record_gate(b["species"], node, bvel)""")

# --- crawlers advance ---
rep("""		node.rotation.y = b["heading"] + PI""",
"""		node.rotation.y = b["heading"] + _forward_offset(b["species"]) + (PI if legacy_facing else 0.0)
		_record_gate(b["species"], node, dir)""")

# --- blob shadow follow at end of _advance_fauna (before LOD block) ---
rep("""	# LOD distance culling, measured:""",
"""	for sh in blob_shadows:
		var tgt: Node3D = sh["target"]
		var sn: Node3D = sh["node"]
		sn.visible = quality_on and tgt.visible
		sn.position = Vector3(tgt.position.x,
			height_at(tgt.position.x, tgt.position.z) + 0.05, tgt.position.z)
	# LOD distance culling, measured:""")

# --- telemetry additions ---
rep("""		"grazer_species": grazers.map(func(g): return g.get("species", "?")),""",
"""		"grazer_species": grazers.map(func(g): return g.get("species", "?")),
		"facing_fix": "head native +Z (butterfly -Z probed); yaw=atan2(dir.x,dir.z)+offset, was heading+PI / look_at = facing.velocity -1",
		"legacy_facing": legacy_facing,
		"quality_hq": "current animals kept + HQ re-prep 15k tri / 1024 tex (crab 20k), added cheetah/mountain-lion/wallaroo/penguin/owl/python/tarantula/scorpion, rim+detail+AO shader, blob contact shadows, speed-matched stride",""")

# --- gate + stills runners, movie rework ---
rep("func _run_movie() -> void:", """func _run_gate() -> void:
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
	f.store_string(JSON.stringify(out, "\\t"))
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
		["crawlers", Vector3(0, 1.8, -0.5), Vector3(0, 0.4, -7.5)],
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

func _run_movie() -> void:""")

# movie shots: before segment then after, new species framings
rep("""	var shots = [
		# seconds, cam pos, look at, planet
		[3.0, Vector3(0, 9, 34), Vector3(0, 3, -14), 0],
		[2.6, Vector3(-9.5, 2.0, 5.5), Vector3(-15, 1.5, 1), 0],
		[2.6, Vector3(7, 2.6, 7), Vector3(15.5, 1.4, -1), 0],
		[2.6, Vector3(-5, 2.6, -3), Vector3(-12.5, 1.8, -12), 0],
		[2.6, Vector3(6, 2.6, -6), Vector3(13.5, 1.8, -15), 0],
		[3.4, Vector3(0, 3.0, -6), Vector3(0, 1.2, -21), 0],
		[2.6, Vector3(0, 2.0, -4), Vector3(0, 0.8, -10), 0],
		[2.6, Vector3(-14, 4, 14), Vector3(6, 2, -18), 1],
		[2.6, Vector3(18, 4.5, 16), Vector3(-8, 1.5, -16), 2],
		[3.0, Vector3(0, 10, 52), Vector3(0, 0.5, -60), 0],
		[2.6, Vector3(30, 7, 30), Vector3(0, 2.5, -20), 3],
	]""",
"""	var shots = [
		# seconds, cam pos, look at, planet, legacy_backward_before
		[3.0, Vector3(0, 3.0, -6), Vector3(0, 1.2, -21), 0, true],
		[3.0, Vector3(0, 3.0, -6), Vector3(0, 1.2, -21), 0, false],
		[3.0, Vector3(0, 3.4, -3), Vector3(0, 1.0, -16), 0, false],
		[2.6, Vector3(0, 1.8, -0.5), Vector3(0, 0.4, -7.5), 0, false],
		[2.6, Vector3(-16, 3, 12), Vector3(8, 1.5, -12), 1, false],
		[2.6, Vector3(18, 4.5, 16), Vector3(-8, 1.5, -16), 2, false],
		[2.6, Vector3(0, 9, 34), Vector3(0, 3, -14), 0, false],
		[2.6, Vector3(30, 7, 30), Vector3(0, 2.5, -20), 3, false],
	]""")
rep("""	for shot in shots:
		if int(shot[3]) != planet_idx:
			apply_planet(int(shot[3]))""",
"""	for shot in shots:
		legacy_facing = bool(shot[4])
		_set_quality(not legacy_facing)
		if int(shot[3]) != planet_idx:
			apply_planet(int(shot[3]))""")
# end movie in fixed state
rep("""	var f2 := FileAccess.open(out_dir + "/telemetry_proof.json", FileAccess.WRITE)""",
"""	legacy_facing = false
	_set_quality(true)
	var f2 := FileAccess.open(out_dir + "/telemetry_proof.json", FileAccess.WRITE)""")

P.write_text(s)
print("patched main.gd", len(s))
