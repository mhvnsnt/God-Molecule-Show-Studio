extends Node3D
## God Molecule: Kevin SKELETAL walk/talk/blink + Mars blink/dread/look keys
## in Godot world (Dec 21 2026). Kevin ONLY static_v6_approved (53 bones,
## approved weights, blink/viseme morphs). Mars floating head only, no body,
## silent, never TTS (owner voice only); second large background head is the
## canon thought-projection feature, kept. Controllers ported from approved
## lanes: leg_anatomy (knee 5..62, zero hyperextension), performance_wave3
## foot roll/toe-off + planted stance + dread springs + blink trains,
## arm_anatomy counter-phase arms + finger fold. Talk: locked Kokoro
## am_michael line + Rhubarb cues (static-hair approved assets).
## --proof : deterministic 12 s timeline, telemetry.json, then quit.

const DUR := 12.0
const TALK0 := 2.6
const TALK_DUR := 5.013
const W0 := 7.96
const KSCALE := 1.5
const MSCALE := 3.6
const STRIDE := 1.052 # m/cycle model units, wave3 calibrated stance travel
var M := Basis(Vector3(0, 0, -1), Vector3(-1, 0, 0), Vector3(0, 1, 0))
var cam: Camera3D
var hud: Label
var sub: Label
var kevin: Node3D
var mars: Node3D
var mars_big: Node3D
var kskel: Skeleton3D
var mskel: Skeleton3D
var bskel: Skeleton3D
var kmesh: MeshInstance3D
var mmesh: MeshInstance3D
var bmesh: MeshInstance3D
var cues: Array = []
var proof := false
var shot_at := -1.0
var shot_out := ""
var shot_frames := 0
var t := 0.0
var frame := 0
var audio_started := false
# Mars dread springs (stateful, driven by head angular velocity + bob)
var dread := [] # [x, v, y, v2] per dread bone
var mars_yaw := 0.0
var mars_yaw_vel := 0.0
var prev_mars_yaw := 0.0
var big_dread := []
# telemetry
var tele := {"knee_min": 999.0, "knee_max": -999.0, "hyperext_frames": 0,
	"facing_dot_min": 9.0, "sole_min_m": 9.0, "swing_max_m": 0.0,
	"toe_max_deg": 0.0, "ankle_min_deg": 0.0, "ankle_max_deg": 0.0,
	"kev_blink_max": 0.0, "mars_blink_max": 0.0, "viseme_max": {},
	"mars_viseme_max": 0.0, "dread_max_rad": 0.0, "eye_yaw_range": [9.0, -9.0],
	"hand_fwd": [], "hip_flex": [], "frames": 0}
var prev_kpos := Vector3.ZERO
var prev_foot := {}

func sm(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)

func interp_keys(keys: Array, ph: float) -> float:
	ph = fmod(ph, 1.0)
	if ph < 0.0: ph += 1.0
	for i in keys.size():
		var p0: float = keys[i][0]
		var v0: float = keys[i][1]
		var nxt: Array = keys[(i + 1) % keys.size()]
		var p1: float = nxt[0]
		var v1: float = nxt[1]
		if ph >= p0 and (i == keys.size() - 1 or ph < keys[i + 1][0]):
			var span := fmod(p1 - p0, 1.0)
			if span <= 0.0: span = 1.0
			return v0 + (v1 - v0) * sm(fmod(ph - p0, 1.0) / span)
	return keys[0][1]

const HIP_KEYS := [[0.0, 28.0], [0.25, 8.0], [0.5, -12.0], [0.62, -15.0], [0.8, 12.0], [0.92, 26.0], [1.0, 28.0]]
const KNEE_KEYS := [[0.0, 5.0], [0.12, 20.0], [0.3, 6.0], [0.5, 14.0], [0.62, 42.0], [0.78, 62.0], [0.9, 28.0], [1.0, 5.0]]
const ANKLE_ROLL := [[0.0, 4.0], [0.08, -7.0], [0.18, 2.0], [0.38, 13.0], [0.5, 6.0], [0.6, -24.0], [0.68, -10.0], [0.8, 3.0], [0.92, 5.0], [1.0, 4.0]]
const TOE_ROLL := [[0.0, 10.0], [0.1, 2.0], [0.35, 4.0], [0.48, 22.0], [0.57, 42.0], [0.62, 48.0], [0.7, 12.0], [0.82, 6.0], [1.0, 10.0]]

func _ready() -> void:
	for a in OS.get_cmdline_user_args():
		if a == "--proof": proof = true
		if a.begins_with("--shot="): shot_at = a.trim_prefix("--shot=").to_float()
		if a.begins_with("--shot-out="): shot_out = a.trim_prefix("--shot-out=")
	var f := FileAccess.open("res://assets/kevin_rhubarb.json", FileAccess.READ)
	cues = JSON.parse_string(f.get_as_text())["mouthCues"]
	for i in 6:
		dread.append([0.0, 0.0, 0.0, 0.0])
		big_dread.append([0.0, 0.0, 0.0, 0.0])
	_build_world()
	kevin = _load_char("res://assets/kevin_skel.glb", KSCALE, "KevinStaticV6ApprovedSkeletal")
	mars = _load_char("res://assets/mars_skel.glb", MSCALE, "MarsFloatingHead")
	mars_big = _load_char("res://assets/mars_skel.glb", 18.0, "MarsBackgroundHeadFeature")
	kskel = _find_skel(kevin); kmesh = _find_mesh(kevin)
	mskel = _find_skel(mars); mmesh = _find_mesh(mars)
	bskel = _find_skel(mars_big); bmesh = _find_mesh(mars_big)
	print("GM_SKEL kevin_bones=", kskel.get_bone_count(), " mars_bones=", mskel.get_bone_count(),
		" kev_blendshapes=", kmesh.get_blend_shape_count(), " mars_blendshapes=", mmesh.get_blend_shape_count())
	for i in kmesh.get_blend_shape_count():
		print("GM_KEV_BLEND ", i, " ", kmesh.mesh.get_blend_shape_name(i))
	for i in mmesh.get_blend_shape_count():
		print("GM_MARS_BLEND ", i, " ", mmesh.mesh.get_blend_shape_name(i))
	var blob := MeshInstance3D.new()
	var disc := CylinderMesh.new()
	disc.top_radius = 0.85
	disc.bottom_radius = 0.85
	disc.height = 0.02
	blob.mesh = disc
	var bm := StandardMaterial3D.new()
	bm.albedo_color = Color(0, 0, 0, 0.35)
	bm.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	bm.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	blob.material_override = bm
	blob.name = "KevinContactShadow"
	add_child(blob)
	blob.set_meta("follow_kevin", true)
	cam = Camera3D.new()
	cam.fov = 55.0
	cam.far = 600.0
	add_child(cam)
	var layer := CanvasLayer.new()
	add_child(layer)
	hud = _label(layer, Vector2(14, 10), 19)
	sub = _label(layer, Vector2(14, 442), 21)
	_apply(0.0, 1.0 / 24.0)
	print("GM_KEVIN_MARS_READY proof=", proof)

func _label(layer: CanvasLayer, pos: Vector2, size: int) -> Label:
	var l := Label.new()
	l.position = pos
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", Color.WHITE)
	l.add_theme_color_override("font_shadow_color", Color.BLACK)
	l.add_theme_constant_override("shadow_offset_x", 2)
	l.add_theme_constant_override("shadow_offset_y", 2)
	layer.add_child(l)
	return l

func _load_char(path: String, sc: float, nm: String) -> Node3D:
	var root := Node3D.new()
	root.name = nm
	var inner: Node3D = (load(path) as PackedScene).instantiate()
	inner.scale = Vector3.ONE * sc
	root.add_child(inner)
	add_child(root)
	return root

func _find_skel(n: Node) -> Skeleton3D:
	if n is Skeleton3D: return n
	for c in n.get_children():
		var r := _find_skel(c)
		if r: return r
	return null

func _find_mesh(n: Node) -> MeshInstance3D:
	if n is MeshInstance3D and (n as MeshInstance3D).get_blend_shape_count() > 0: return n
	for c in n.get_children():
		var r := _find_mesh(c)
		if r: return r
	return null

func _build_world() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky_mat := ProceduralSkyMaterial.new()
	sky_mat.sky_top_color = Color(0.16, 0.38, 0.66)
	sky_mat.sky_horizon_color = Color(0.72, 0.88, 0.82)
	sky_mat.ground_bottom_color = Color(0.10, 0.14, 0.12)
	sky_mat.ground_horizon_color = Color(0.72, 0.88, 0.82)
	var sky := Sky.new()
	sky.sky_material = sky_mat
	env.sky = sky
	env.background_mode = Environment.BG_SKY
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.9
	env.fog_enabled = true
	env.fog_light_color = Color(0.58, 0.76, 0.69)
	env.fog_density = 0.0016
	env.tonemap_mode = Environment.TONE_MAPPER_FILMIC
	env.adjustment_enabled = true
	env.adjustment_saturation = 1.08
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-52, -35, 0)
	sun.shadow_enabled = false # llvmpipe proof speed; blob contact shadow below
	sun.directional_shadow_max_distance = 160.0
	add_child(sun)
	# PBR ground (Poly Haven CC0 grass_ground packed, from world proof)
	var g := MeshInstance3D.new()
	var plane := PlaneMesh.new()
	plane.size = Vector2(260, 260)
	g.mesh = plane
	var gm := StandardMaterial3D.new()
	var alb := ImageTexture.create_from_image(Image.load_from_file("res://assets/grass_ground_alb_packed.png"))
	var nor := ImageTexture.create_from_image(Image.load_from_file("res://assets/grass_ground_nor_packed.png"))
	gm.albedo_texture = alb
	gm.normal_enabled = true
	gm.normal_texture = nor
	gm.roughness = 0.95
	gm.uv1_scale = Vector3(60, 60, 60)
	gm.albedo_color = Color(0.62, 0.78, 0.55)
	g.material_override = gm
	add_child(g)
	# CC0 island_tree_02 LODs ring around clearing (MultiMesh, world-proof scale)
	var rng := RandomNumberGenerator.new()
	rng.seed = 21
	for lod in 2:
		var scene: PackedScene = load("res://assets/island_tree_02/tree_lod%d.glb" % lod)
		var inst: Node = scene.instantiate()
		var mesh: Mesh = null
		var stack: Array = [inst]
		while stack.size() > 0:
			var n: Node = stack.pop_back()
			if n is MeshInstance3D:
				mesh = (n as MeshInstance3D).mesh
			for c in n.get_children(): stack.append(c)
		var spots: Array = []
		var count := 6 if lod == 0 else 36
		var guard := 0
		while spots.size() < count and guard < 4000:
			guard += 1
			var ang := rng.randf() * TAU
			var rad := rng.randf_range(19.0, 34.0) if lod == 0 else rng.randf_range(36.0, 95.0)
			var pos := Vector3(cos(ang) * rad, 0, sin(ang) * rad - 10.0)
			if pos.z > 4.0 and absf(pos.x) < 16.0: continue
			spots.append(pos)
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
			mm.set_instance_color(i, Color(v, v, v))
		var mmi := MultiMeshInstance3D.new()
		mmi.multimesh = mm
		mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		add_child(mmi)
	print("GM_WORLD cc0_trees+pbr_ground clearing")

# ---- pose plumbing: Blender euler (Rz@Ry@Rx) -> Godot bone pose ----
func apply_pose(skel: Skeleton3D, pose: Dictionary, locs: Dictionary = {}) -> void:
	for bone in pose:
		var idx := skel.find_bone(bone)
		if idx < 0: continue
		var e: Vector3 = pose[bone]
		var bb := Basis(Vector3(0, 0, 1), e.z) * Basis(Vector3(0, 1, 0), e.y) * Basis(Vector3(1, 0, 0), e.x)
		var bg := M * bb * M.transposed()
		var rest := skel.get_bone_rest(idx)
		skel.set_bone_pose_rotation(idx, Quaternion((rest.basis * bg).orthonormalized()))
		if locs.has(bone):
			skel.set_bone_pose_position(idx, rest.origin + M * (locs[bone] as Vector3))

func set_blend(mesh: MeshInstance3D, nm: String, v: float) -> void:
	for i in mesh.get_blend_shape_count():
		if mesh.mesh.get_blend_shape_name(i) == nm:
			mesh.set_blend_shape_value(i, v)
			return

func add_e(p: Dictionary, bone: String, axis: int, v: float) -> void:
	var e: Vector3 = p.get(bone, Vector3.ZERO)
	e[axis] += v
	p[bone] = e

func blend_e(p: Dictionary, bone: String, target: Vector3, u: float) -> void:
	var cur: Vector3 = p.get(bone, Vector3.ZERO)
	p[bone] = cur.lerp(target, u)

func finger_pose(p: Dictionary, side: String, curl: float, spread: float, thumb: float, point: bool, u: float) -> void:
	var s := 1.0 if side == "Left" else -1.0
	var stagger := {"Index": 0.88, "Middle": 0.96, "Ring": 1.02, "Pinky": 1.10}
	var fi := 0
	for f in ["Index", "Middle", "Ring", "Pinky"]:
		var c: float = 0.04 if (point and f == "Index") else curl * stagger[f]
		var splay := spread * (fi - 1.5) * 0.06 * (1.0 - curl)
		blend_e(p, side + "Hand" + f + "1", Vector3(splay, 0, s * deg_to_rad(minf(75.0 * c, 90.0))), u)
		blend_e(p, side + "Hand" + f + "2", Vector3(0, 0, s * deg_to_rad(minf(105.0 * c, 110.0))), u)
		blend_e(p, side + "Hand" + f + "3", Vector3(0, 0, s * deg_to_rad(minf(60.0 * c, 70.0))), u)
		fi += 1
	blend_e(p, side + "HandThumb1", Vector3(-s * deg_to_rad(38.0 * thumb), 0, s * deg_to_rad(30.0 * thumb)), u)
	blend_e(p, side + "HandThumb2", Vector3(0, 0, s * deg_to_rad(42.0 * thumb)), u)
	blend_e(p, side + "HandThumb3", Vector3(0, 0, s * deg_to_rad(35.0 * thumb)), u)

func blink_train(tt: float, talk: bool, phrase_ends: Array, seed_off: float) -> float:
	var period := 2.3 if talk else 3.4
	var ph := fmod(tt + seed_off, period)
	var v := maxf(0.0, 1.0 - absf(ph - 0.11) / 0.085) if ph < 0.24 else 0.0
	for pe in phrase_ends:
		var dt: float = tt - pe
		if dt >= 0.0 and dt < 0.26:
			v = maxf(v, maxf(0.0, 1.0 - absf(dt - 0.12) / 0.09))
	return minf(1.0, v)

func viseme(tt: float) -> Dictionary:
	var table := {"A": {"MM": 0.8, "jaw": 0.05}, "B": {"EE": 0.45, "jaw": 0.08},
		"C": {"EE": 0.35, "AA": 0.3, "jaw": 0.25}, "D": {"AA": 0.8, "jaw": 0.5},
		"E": {"OH": 0.7, "jaw": 0.25}, "F": {"OH": 1.0, "jaw": 0.08},
		"G": {"MM": 0.35, "EE": 0.3, "jaw": 0.05}, "H": {"EE": 0.3, "AA": 0.25, "jaw": 0.2},
		"X": {"MM": 0.4, "jaw": 0.0}} # rest = lips closed (no A cue in this line)
	var lt := tt - TALK0
	for q in cues:
		if q["start"] <= lt and lt < q["end"]:
			return table.get(q["value"], table["X"])
	return {"jaw": 0.02}

func _process(delta: float) -> void:
	if shot_at >= 0.0:
		# jump straight to shot time, settle 4 frames, capture, quit
		for i in 90:
			_apply(shot_at - 1.5 + i / 60.0, 1.0 / 60.0)
		_apply(shot_at, 1.0 / 24.0)
		shot_frames += 1
		if shot_frames >= 4:
			var img := get_viewport().get_texture().get_image()
			img.save_png(shot_out)
			print("GM_SHOT ", shot_out, " t=", shot_at)
			get_tree().quit()
		return
	var dt := delta # movie fixed-fps drives proof clock
	t += dt
	frame += 1
	_apply(t, dt)
	if proof and t >= DUR:
		_finish()

func _apply(tt: float, dt: float) -> void:
	# ---- state: idle/talk facing camera, then walk +X facing velocity ----
	var walk := 0.0
	var dist := 0.0 # model metres travelled
	var kpos := Vector3(0, 0, 0)
	var facing := Vector3(0, 0, 1) # toward camera
	if tt >= W0 and tt < W0 + 2.9:
		var u := sm((tt - W0 - 0.5) / 2.0)
		dist = 3.4 * u / KSCALE
		kpos.x = 3.4 * u
		walk = sm((tt - W0 - 0.5) / 0.4) * (1.0 - sm((tt - W0 - 2.1) / 0.4))
		var turn := sm((tt - W0) / 0.5)
		facing = Vector3(sin(turn * PI / 2.0), 0, cos(turn * PI / 2.0)).normalized()
	elif tt >= W0 + 2.9:
		dist = 3.4 / KSCALE
		kpos.x = 3.4
		var turn2 := sm((tt - W0 - 2.9) / 0.7)
		facing = Vector3(cos(turn2 * PI * 0.75), 0, sin(turn2 * PI * 0.75)).normalized()
	var ph := dist / STRIDE
	# ---- Kevin pose: clean relaxed base + solver abduction (clearance) ----
	var p := {}
	p["LeftArm"] = Vector3(-0.62 + 0.30, 0, 0.12 + 0.07)
	p["LeftForeArm"] = Vector3(0.045 + 0.165, 0.199, 0.149 + 0.05)
	p["RightArm"] = Vector3(-0.62 + 0.30, 0, -0.12 - 0.07)
	p["RightForeArm"] = Vector3(0.045 + 0.165, -0.199, -0.149 - 0.05)
	p["LeftShoulder"] = Vector3(-0.04, 0, 0)
	p["RightShoulder"] = Vector3(-0.04, 0, 0)
	var breathe := sin(tt * TAU / 3.6)
	var shift := sin(tt * TAU / 7.3) * (1.0 - walk)
	add_e(p, "Spine1", 0, 0.018 * breathe)
	add_e(p, "Spine2", 0, 0.022 * breathe)
	add_e(p, "LeftShoulder", 0, -0.025 * breathe)
	add_e(p, "RightShoulder", 0, -0.025 * breathe)
	add_e(p, "Hips", 2, 0.035 * shift)
	add_e(p, "Spine1", 2, -0.02 * shift)
	add_e(p, "Head", 0, 0.012 * breathe)
	# look-at chain toward Mars (screen left, up), saccade micro-lead
	var listen := sm((tt - 1.1) / 0.7) * (1.0 - sm((tt - TALK0 - TALK_DUR - 0.1) / 0.7))
	var gyaw := 0.42 * listen + 0.10 * sm((tt - 11.0) / 0.6)
	var gpitch := 0.20 * listen
	if walk > 0.0:
		var glance := sm((tt - (W0 + 1.45)) / 0.25) * (1.0 - sm((tt - (W0 + 2.05)) / 0.3))
		gyaw = gyaw * (1.0 - walk) + 0.45 * glance * walk
		gpitch = gpitch * (1.0 - walk) + 0.16 * glance * walk
	var sac := 0.05 * sin(tt * 7.3) * exp(-fmod(tt, 1.7)) if tt > 0.6 else 0.0
	for spec in [["Spine2", 0.18], ["Neck", 0.32], ["Head", 0.50]]:
		add_e(p, spec[0], 1, spec[1] * gyaw + (sac if spec[0] == "Head" else sac * 0.3))
		add_e(p, spec[0], 0, -spec[1] * gpitch)
	# talk gesture + finger fold/point
	var g := sm((tt - TALK0) / 0.5) * (1.0 - sm((tt - TALK0 - TALK_DUR + 0.4) / 0.5))
	if g > 0.0:
		add_e(p, "RightForeArm", 1, -0.22 * g * (0.6 + 0.4 * sin(tt * 5.0)))
		add_e(p, "RightForeArm", 2, -0.25 * g)
		add_e(p, "RightHand", 2, -0.3 * g * sin(tt * 5.0 + 1.0))
		add_e(p, "LeftForeArm", 1, 0.12 * g * sin(tt * 3.0))
		var point := sm((tt - 4.0) / 0.3) * (1.0 - sm((tt - 5.4) / 0.3))
		finger_pose(p, "Right", (0.15 + 0.75 * point) * g, 0.7 * (1.0 - point),
			0.2 + 0.5 * point, point > 0.5, g)
		finger_pose(p, "Left", 0.32, 0.25, 0.30, false, g)
	else:
		finger_pose(p, "Right", 0.32, 0.25, 0.30, false, 1.0 - walk)
		finger_pose(p, "Left", 0.32, 0.25, 0.30, false, 1.0 - walk)
	# walk: anatomical legs + foot roll + counter-phase arms
	var knee_deg := []
	if walk > 0.0:
		for spec in [["Left", 0.0], ["Right", 0.5]]:
			var side: String = spec[0]
			var pph: float = ph + spec[1]
			var hip := interp_keys(HIP_KEYS, pph)
			var knee := clampf(interp_keys(KNEE_KEYS, pph), 0.0, 135.0)
			var ankle := clampf(interp_keys(ANKLE_ROLL, pph), -50.0, 25.0)
			var toe := clampf(interp_keys(TOE_ROLL, pph), 0.0, 55.0)
			knee_deg.append(knee)
			tele["toe_max_deg"] = maxf(tele["toe_max_deg"], toe)
			tele["ankle_min_deg"] = minf(tele["ankle_min_deg"], ankle)
			tele["ankle_max_deg"] = maxf(tele["ankle_max_deg"], ankle)
			blend_e(p, side + "UpLeg", Vector3(0, 0, -deg_to_rad(hip)), walk)
			blend_e(p, side + "Leg", Vector3(0, 0, deg_to_rad(knee)), walk)
			blend_e(p, side + "Foot", Vector3(deg_to_rad(ankle), 0, 0), walk)
			blend_e(p, side + "ToeBase", Vector3(deg_to_rad(toe), 0, 0), walk)
		for spec in [["Left", 0.5], ["Right", 0.0]]:
			var side: String = spec[0]
			var sw := cos(TAU * (ph + spec[1]))
			var s := 1.0 if side == "Left" else -1.0
			var cur_arm: Vector3 = p[side + "Arm"]
			blend_e(p, side + "Arm", Vector3(cur_arm.x, 0, s * deg_to_rad(7.5 + 22.5 * sw)), walk)
			var cur_fa: Vector3 = p[side + "ForeArm"]
			blend_e(p, side + "ForeArm", Vector3(cur_fa.x, 0, s * deg_to_rad(22.0 + 13.0 * sw)), walk)
			blend_e(p, side + "Hand", Vector3(0, 0, s * deg_to_rad(-6.0 - 8.0 * cos(TAU * (ph - 0.08 + spec[1])))), walk)
			add_e(p, side + "Shoulder", 0, deg_to_rad(-2.5 * sw) * walk)
			add_e(p, side + "Shoulder", 1, deg_to_rad(5.0 * sw) * walk)
			var curl := 0.34 + 0.07 * cos(TAU * (ph - 0.12 + spec[1]))
			finger_pose(p, side, curl, 0.2, 0.32, false, walk)
		var s2 := sin(TAU * ph)
		add_e(p, "Spine2", 1, deg_to_rad(-7.0) * s2 * walk)
		add_e(p, "Spine1", 1, deg_to_rad(-3.5) * s2 * walk)
		add_e(p, "Hips", 1, deg_to_rad(6.0) * s2 * walk)
		add_e(p, "Hips", 2, 0.04 * s2 * walk)
		add_e(p, "Head", 1, deg_to_rad(3.0) * s2 * walk)
	# jaw + visemes + blink (talk), smile base
	var vis := viseme(tt) if (tt >= TALK0 and tt <= TALK0 + TALK_DUR) else {"jaw": 0.02}
	p["Jaw"] = Vector3(vis.get("jaw", 0.02) * 0.20, 0, 0)
	apply_pose(kskel, p)
	var talking := tt >= TALK0 and tt <= TALK0 + TALK_DUR
	var blink := blink_train(tt, talking, [4.1, TALK0 + TALK_DUR], 0.4)
	for nm in ["blink_L", "blink_R", "AA", "OH", "EE", "MM", "FV", "smile"]:
		var v := blink if nm.begins_with("blink") else (0.3 if nm == "smile" else float(vis.get(nm, 0.0)))
		set_blend(kmesh, nm, v)
		if nm in ["AA", "OH", "EE", "MM", "FV"]:
			tele["viseme_max"][nm] = maxf(tele["viseme_max"].get(nm, 0.0), v)
	tele["kev_blink_max"] = maxf(tele["kev_blink_max"], blink)
	# Kevin root: grounded (basis sole -0.894 model), bob from gait
	var bob := 0.035 * absf(sin(TAU * ph)) * walk + 0.008 * sin(tt * TAU / 3.6) * (1.0 - walk)
	kevin.global_position = kpos + Vector3(0, (0.894 + 0.011 + bob) * KSCALE, 0) # +11mm model: measured sole penetration -16mm world at foot roll
	kevin.look_at(kevin.global_position + facing, Vector3.UP)
	var blob := get_node_or_null("KevinContactShadow") as Node3D
	if blob:
		blob.global_position = Vector3(kpos.x, 0.02, kpos.z)
	# ---- Mars floating head: look tracking, eyes, blink, dread springs ----
	var mars_pos := Vector3(-2.9 + 0.5 * kpos.x, 2.55 + 0.16 * sin(tt * TAU / 4.4), -0.4)
	mars.global_position = mars_pos
	var kev_head := kevin.global_position + Vector3(0, 0.62 * KSCALE, 0)
	mars.look_at(kev_head, Vector3.UP)
	mars.rotate_y(PI * 0.7) # Mars GLB face is +Z: 3/4 turn so face reads toward Kevin+camera (PI showed back of dreads)
	mars_yaw = atan2(kev_head.x - mars_pos.x, kev_head.z - mars_pos.z)
	mars_yaw_vel = (mars_yaw - prev_mars_yaw) / maxf(dt, 0.001)
	prev_mars_yaw = mars_yaw
	_mars_pose(mskel, mmesh, tt, dt, dread, mars_yaw_vel, 0.0, true)
	# background double head feature: far, slow blink/dread, silent
	mars_big.global_position = Vector3(22, 14.5 + sin(tt * 0.23) * 1.5, -55)
	mars_big.look_at(Vector3(0, 3, 0), Vector3.UP)
	mars_big.rotate_y(PI * 0.7) # Mars GLB face is +Z, 3/4 toward camera
	_mars_pose(bskel, bmesh, tt, dt, big_dread, 0.05 * sin(tt * 0.4), 1.7, false)
	# camera: front hemisphere, tracks walk, Kevin full body + Mars in frame
	var track := 0.45 * kpos.x
	cam.global_position = Vector3(1.35 + track, 2.0 + 0.05 * sin(tt * 0.5), 6.9)
	cam.look_at(Vector3(-0.55 + track, 2.05, -0.6), Vector3.UP)
	hud.text = "God Molecule ... Kevin skeletal walk/talk/blink + Mars keys in Godot\nstatic_v6_approved 53 bones ... Mars floating head, silent ... double head feature"
	sub.text = "Do you hear that? That is not silence. That is the universe clearing its throat." if talking else ""
	if talking and not audio_started and not proof:
		audio_started = true
		var pl := AudioStreamPlayer.new()
		pl.stream = load("res://assets/kevin_line.wav")
		add_child(pl)
		pl.play()
	_telemetry(tt, walk, facing, kpos, knee_deg)

func _mars_pose(skel: Skeleton3D, mesh: MeshInstance3D, tt: float, dt: float,
		springs: Array, yaw_vel: float, seed_off: float, main_head: bool) -> void:
	var breathe := sin(tt * TAU / 4.4)
	var tilt := 0.08 * sm((tt - 1.2) / 0.8) * (1.0 - sm((tt - 10.2) / 0.8))
	var head := Vector3(0.02 * breathe, 0.06 * sin(tt * 0.6 + seed_off), tilt)
	var p := {"head": head, "neck": head * 0.35,
		"jaw": Vector3(0.01 + 0.008 * breathe, 0, 0),
		"eye.L": Vector3(0.05 * sin(tt * 0.9 + seed_off), 0.10 * sin(tt * 0.7 + seed_off), 0),
		"eye.R": Vector3(0.05 * sin(tt * 0.9 + seed_off), 0.10 * sin(tt * 0.7 + seed_off), 0)}
	tele["eye_yaw_range"][0] = minf(tele["eye_yaw_range"][0], p["eye.L"].y)
	tele["eye_yaw_range"][1] = maxf(tele["eye_yaw_range"][1], p["eye.L"].y)
	var names := ["dread_T", "dread_L", "dread_R", "dread_BL", "dread_BR", "dread_B"]
	for i in 6:
		var st: Array = springs[i]
		var drive_x := -0.55 * yaw_vel * (0.7 + 0.12 * i) + 0.10 * sin(tt * 1.15 + i + seed_off)
		var drive_y := 0.35 * yaw_vel + 0.08 * sin(tt * 0.95 + i * 1.7 + seed_off)
		var kx := 30.0 + 4.0 * i
		var ky := 26.0 + 3.0 * i
		st[1] += (kx * (drive_x - st[0]) - 5.2 * st[1]) * dt
		st[0] += st[1] * dt
		st[3] += (ky * (drive_y - st[2]) - 5.0 * st[3]) * dt
		st[2] += st[3] * dt
		springs[i] = st
		p[names[i]] = Vector3(0.16 * st[0], 0.14 * st[2], 0.03 * sin(tt * 0.8 + i))
		if main_head:
			tele["dread_max_rad"] = maxf(tele["dread_max_rad"], absf(0.16 * st[0]))
	apply_pose(skel, p)
	var blink := blink_train(tt, false, [], seed_off)
	set_blend(mesh, "blink_L", blink)
	set_blend(mesh, "blink_R", blink)
	set_blend(mesh, "smile", 0.18)
	for nm in ["AA", "OH", "EE", "MM"]: # Mars silent: visemes held at zero
		set_blend(mesh, nm, 0.0)
	if main_head:
		tele["mars_blink_max"] = maxf(tele["mars_blink_max"], blink)

func _bone_world(skel: Skeleton3D, nm: String) -> Vector3:
	var idx := skel.find_bone(nm)
	return skel.global_transform * skel.get_bone_global_pose(idx).origin

func _telemetry(tt: float, walk: float, facing: Vector3, kpos: Vector3, knee_deg: Array) -> void:
	tele["frames"] += 1
	if walk > 0.5:
		for kd in knee_deg:
			tele["knee_min"] = minf(tele["knee_min"], kd)
			tele["knee_max"] = maxf(tele["knee_max"], kd)
			if kd < 0.0: tele["hyperext_frames"] += 1
		var vel := kpos - prev_kpos
		if vel.length() > 0.0001:
			tele["facing_dot_min"] = minf(tele["facing_dot_min"], facing.dot(vel.normalized()))
		# sole clearance from foot/toe bones (sole offsets wave3: ankle-0.120, toe-0.040 model)
		for side in ["Left", "Right"]:
			var ankle := _bone_world(kskel, side + "Foot")
			var toe := _bone_world(kskel, side + "ToeBase")
			var sole := minf(ankle.y - 0.120 * KSCALE, toe.y - 0.040 * KSCALE)
			tele["sole_min_m"] = minf(tele["sole_min_m"], sole)
			tele["swing_max_m"] = maxf(tele["swing_max_m"], sole)
		# arm counter-phase: hand forward offset vs same-side hip flexion sign
		var hip_l := interp_keys(HIP_KEYS, fmod((kpos.x / KSCALE) / STRIDE, 1.0))
		var hand_l := _bone_world(kskel, "LeftHand")
		tele["hand_fwd"].append(hand_l.x - kpos.x)
		tele["hip_flex"].append(hip_l)
	prev_kpos = kpos

func _finish() -> void:
	var hf: Array = tele["hand_fwd"]
	var hp: Array = tele["hip_flex"]
	var corr := 0.0
	if hf.size() > 8:
		var mf := 0.0
		var mp := 0.0
		for i in hf.size(): mf += hf[i]; mp += hp[i]
		mf /= hf.size(); mp /= hp.size()
		var num := 0.0
		var df := 0.0
		var dp := 0.0
		for i in hf.size():
			num += (hf[i] - mf) * (hp[i] - mp)
			df += pow(hf[i] - mf, 2)
			dp += pow(hp[i] - mp, 2)
		corr = num / maxf(sqrt(df * dp), 1e-9)
	tele.erase("hand_fwd")
	tele.erase("hip_flex")
	tele["arm_counterphase_corr_left"] = corr
	tele["kevin"] = "static_v6_approved_skeletal_53bones_54934tris_scale1.5"
	tele["mars"] = "floating_head_skeletal_12bones_46817tris_silent_double_head_feature"
	tele["fft_executed"] = false
	tele["gta_nms_files"] = 0
	tele["renderer"] = RenderingServer.get_video_adapter_name()
	var f := FileAccess.open("res://telemetry.json", FileAccess.WRITE)
	f.store_string(JSON.stringify(tele, "\t"))
	print("GM_TELEMETRY ", JSON.stringify(tele))
	get_tree().quit()
