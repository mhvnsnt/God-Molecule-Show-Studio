#!/usr/bin/env python3
"""Living-world part 2: traffic, NPCs, birds/flags/awnings, metrics."""
import pathlib
p = pathlib.Path(__file__).parent / "godot/main.gd"
s = p.read_text()
def span(start, end):
    i = s.index(start); j = s.index(end, i)
    return i, j
def replace_span(start, end, new):
    global s
    i, j = span(start, end)
    s = s[:i] + new + s[j:]

CARS = '''func _build_cars() -> void:
	# Traffic life: 22 cars, 2 lanes each way, varied Miami colors/scale/speed,
	# spinning wheels with visible spokes, brake-light logic, dusk headlight
	# cones + road light pools. Analytic motion (chunk-render safe).
	var cols := [Color(.55,.05,.05), Color(.05,.16,.5), Color(.88,.88,.90), Color(.03,.03,.04),
		Color(.85,.52,.04), Color(.04,.5,.45), Color(.62,.62,.66), Color(.35,.08,.45),
		Color(.95,.75,.78), Color(.10,.65,.75), Color(.95,.85,.20), Color(.75,.15,.35)]
	var glass := col_mat(Color(0.05, 0.09, 0.14), 0.08, 0.4)
	var tyre := col_mat(Color(0.015, 0.015, 0.015), 0.4)
	var hub := col_mat(Color(0.75, 0.76, 0.8), 0.25, 0.7)
	var defs := []
	var lane_offs := [1.9, 4.7, -1.9, -4.7]
	for li in 4:
		var lane_sign := 1.0 if lane_offs[li] > 0 else -1.0
		var n_in_lane := 6 if li % 2 == 0 else 5
		for k in n_in_lane:
			defs.append([lane_sign, lane_offs[li],
				-88.0 + k * (176.0 / n_in_lane) + rng.randf_range(-4, 4),
				rng.randf_range(6.5, 11.0) * (1.0 if li % 2 == 0 else 0.82)])
	for i in defs.size():
		var car := Node3D.new()
		var col: Color = cols[i % cols.size()]
		var paint := col_mat(col, 0.16, 0.35)
		var len_mul := rng.randf_range(0.88, 1.22)
		var wid_mul := rng.randf_range(0.94, 1.08)
		var van := i % 7 == 3
		var smear_m := col_mat(col, 0.05, 0.4, 0.35)
		smear_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smear_m.albedo_color.a = 0.45
		car.add_child(_box_node(Vector3(1.7 * wid_mul, 0.02, 6.6 * len_mul), smear_m, Vector3(0, 0.05, 0)))
		var blob_m := col_mat(Color(0.01, 0.01, 0.03, 0.5), 1.0)
		blob_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		blob_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		car.add_child(_box_node(Vector3(2.3 * wid_mul, 0.015, 5.4 * len_mul), blob_m, Vector3(0, 0.035, 0)))
		var body := _box_node(Vector3(1.9 * wid_mul, 0.72, 4.8 * len_mul), paint, Vector3(0, 0.56, 0))
		car.add_child(body)
		car.add_child(_box_node(Vector3(1.68 * wid_mul, 0.95 if van else 0.55,
			(3.4 if van else 2.35) * len_mul), glass,
			Vector3(0, 1.32 if van else 1.12, (0.45 if van else 0.18) * len_mul)))
		var brake_m := col_mat(Color(1, .04, .03), .3, 0, 2.0)
		car.add_child(_box_node(Vector3(1.5 * wid_mul, 0.16, 0.07), brake_m,
			Vector3(0, 0.72, 2.41 * len_mul)))
		var head_m := col_mat(Color(1, .93, .75), .3, 0, 9.0)
		car.add_child(_box_node(Vector3(1.5 * wid_mul, 0.15, 0.07), head_m,
			Vector3(0, 0.66, -2.41 * len_mul)))
		# dusk headlight cone + pool (additive, no shadow, cheap)
		var cone_m := StandardMaterial3D.new()
		cone_m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
		cone_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		cone_m.blend_mode = BaseMaterial3D.BLEND_MODE_ADD
		cone_m.albedo_color = Color(1.0, 0.85, 0.55, 0.07)
		cone_m.depth_draw_mode = BaseMaterial3D.DEPTH_DRAW_DISABLED
		cone_m.cull_mode = BaseMaterial3D.CULL_DISABLED
		var cone := MeshInstance3D.new()
		var cm2 := CylinderMesh.new()
		cm2.top_radius = 0.14; cm2.bottom_radius = 1.25; cm2.height = 7.5
		cm2.radial_segments = 10
		cone.mesh = cm2
		cone.material_override = cone_m
		cone.rotation_degrees = Vector3(-93, 0, 0)
		cone.position = Vector3(0, 0.45, -2.4 * len_mul - 3.6)
		cone.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		car.add_child(cone)
		var pool_m := cone_m.duplicate()
		pool_m.albedo_color = Color(1.0, 0.85, 0.55, 0.13)
		var pool := _box_node(Vector3(2.6 * wid_mul, 0.012, 6.5), pool_m,
			Vector3(0, 0.06, -2.4 * len_mul - 3.2))
		pool.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
		car.add_child(pool)
		var wheels := []
		for dx in [0.85 * wid_mul, -0.85 * wid_mul]:
			for dz in [1.6 * len_mul, -1.6 * len_mul]:
				var pivot := Node3D.new()
				pivot.position = Vector3(dx, 0.34, dz)
				var w := MeshInstance3D.new()
				var cm := CylinderMesh.new()
				cm.top_radius = 0.34; cm.bottom_radius = 0.34; cm.height = 0.24
				cm.radial_segments = 12
				w.mesh = cm
				w.material_override = tyre
				w.rotation_degrees = Vector3(0, 0, 90)
				w.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				pivot.add_child(w)
				var spoke := _box_node(Vector3(0.27, 0.58, 0.1), hub, Vector3.ZERO)
				spoke.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				pivot.add_child(spoke)
				car.add_child(pivot)
				wheels.append(pivot)
		add_child(car)
		cars.append({"node": car, "lane": float(defs[i][0]), "off": float(defs[i][1]),
			"s0": float(defs[i][2]), "sp": float(defs[i][3]),
			"phase": rng.randf_range(0, TAU), "brake_m": brake_m, "wheels": wheels})
	print("GATE traffic_cars_moving=", cars.size(), " lanes=4 wheel_spin=spokes brake_lights=logic headlights=dusk_cones")

'''
replace_span("func _build_cars() -> void:", "func _find_skeleton", CARS)

CROWD = '''var tint_cache := {}
func _tint_inst(inst: Node3D, outfit: Color, hair: Color, skin_mul: Color) -> void:
	# varied tint per NPC: outfit/hair/boots recolored, skin tone multiplied
	for ch in inst.get_children():
		if ch is MeshInstance3D:
			var mi := ch as MeshInstance3D
			mi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			mi.visibility_range_end = NPC_SPAWN_R
			mi.visibility_range_end_margin = 40.0
			if mi.mesh and mi.mesh.get_surface_count() > 0:
				var base: Material = mi.mesh.surface_get_material(0)
				if base is StandardMaterial3D:
					var nm: String = base.resource_name.to_lower()
					var key := nm + str(outfit) + str(hair) + str(skin_mul)
					if not tint_cache.has(key):
						var m: StandardMaterial3D = base.duplicate()
						if "bikini" in nm or "boots" in nm:
							m.albedo_color = outfit
						elif "hair" in nm:
							m.albedo_color = hair
						elif "skin" in nm or "material" in nm:
							m.albedo_color = m.albedo_color * skin_mul
						tint_cache[key] = m
					mi.material_override = tint_cache[key]
		_tint_inst(ch, outfit, hair, skin_mul)

func _build_crowd() -> void:
	# NPC life: 18 sidewalk walkers both directions (varied tint/scale/speed,
	# pause + look-around cycles), 6 crosswalk crossers at s=2, 6 idle/chat
	# pairs near verges. Denser near hero road. Held Pond rig clones, named.
	var template: Node3D = load_gltf("res://assets/pond_lite.glb")
	var outfits := [Color(1,.25,.3), Color(.15,.5,1), Color(1,.8,.15), Color(.2,.9,.45),
		Color(.95,.45,.9), Color(1,.55,.1), Color(.3,.85,.9), Color(.95,.95,.95),
		Color(.55,.25,.95), Color(.1,.75,.6)]
	var hairs := [Color(.08,.05,.04), Color(.45,.25,.1), Color(.9,.75,.4), Color(.7,.15,.1),
		Color(.15,.15,.2), Color(.95,.5,.75)]
	var skins := [Color(1,1,1), Color(.82,.68,.58), Color(.62,.47,.38), Color(1.05,.92,.85)]
	var idx := 0
	var mk := func() -> Dictionary:
		var inst: Node3D = template.duplicate()
		add_child(inst)
		_tint_inst(inst, outfits[idx % outfits.size()], hairs[idx % hairs.size()],
			skins[idx % skins.size()])
		var sk := _find_skeleton(inst)
		var r := _aabb(inst, AABB(), true)
		var a: AABB = r[0]
		var height := rng.randf_range(1.52, 1.88)
		var sc := height / maxf(a.size.y, 0.01)
		inst.scale = Vector3(sc * rng.randf_range(0.92, 1.14), sc, sc * rng.randf_range(0.92, 1.1))
		var bones := {}
		if sk:
			for bn in ["thigh.L","shin.L","foot.L","upper_arm.L","forearm.L",
					"thigh.R","shin.R","foot.R","upper_arm.R","forearm.R","spine.004","spine.005"]:
				bones[bn] = sk.find_bone(bn)
		idx += 1
		return {"node": inst, "sk": sk, "bones": bones, "miny": a.position.y * sc,
			"idx": idx - 1, "phase0": rng.randf_range(0, TAU)}
	# walkers: both sidewalks, both directions, 3 lane offsets per side
	for i in 18:
		var pd: Dictionary = mk.call()
		var side := 1.0 if i % 2 == 0 else -1.0
		pd["kind"] = "walk"
		pd["off"] = side * [6.9, 7.6, 8.4][i % 3]
		pd["sgn"] = 1.0 if (i / 2) % 2 == 0 else -1.0
		pd["s0"] = -78.0 + i * 8.6 + rng.randf_range(-2, 2)
		pd["speed"] = rng.randf_range(0.95, 1.85)
		pd["pause_period"] = rng.randf_range(9.0, 15.0)
		pd["pause_dur"] = rng.randf_range(1.8, 3.6) if i % 3 != 2 else 0.0
		pd["pause_off"] = rng.randf_range(0, 12.0)
		peds.append(pd)
	# crosswalk group at s=2 (zebra stripes there), staggered starts
	for i in 6:
		var pd: Dictionary = mk.call()
		pd["kind"] = "cross"
		pd["s_cross"] = 2.0 + (i % 3 - 1) * 0.85
		pd["from"] = 8.7 if i % 2 == 0 else -8.7
		pd["cycle"] = 21.0
		pd["cycle_off"] = i * 2.7
		pd["speed"] = rng.randf_range(1.25, 1.6)
		peds.append(pd)
	# idle/chat pairs near verges, facing each other, look-around + gestures
	for i in 6:
		var pd: Dictionary = mk.call()
		var pair := i / 2
		var side := 1.0 if pair % 2 == 0 else -1.0
		pd["kind"] = "idle"
		pd["s0"] = [-30.0, 12.0, 34.0][pair] + (0.75 if i % 2 else -0.75)
		pd["off"] = side * 9.3 + (0.35 if i % 2 else -0.35)
		pd["face"] = side * (1.0 if i % 2 else -1.0)
		peds.append(pd)
	print("GATE crowd_rigged_walkers=", peds.size(),
		" npc_walkers=18 npc_crosswalk=6 npc_idle=6 tint_scale_speed=varied")

'''
replace_span("func _build_crowd() -> void:", "func _build_ship", CROWD)

# update: traffic + crowd
i = s.index("\t# traffic both lanes, facing == velocity")
j = s.index("\tif blade_mat:", i)
UPDATE = '''	# traffic: 4 lanes, platoon speed waves, brake lights when slowing,
	# wheel spin from distance, spawn/despawn radius vs camera
	for c in cars:
		var lane: float = c["lane"]
		var w := 0.55
		var dist: float = c["sp"] * tt + 1.35 * sin(w * tt + c["phase"])
		var speed_now: float = c["sp"] + 1.35 * w * cos(w * tt + c["phase"])
		var slowing: bool = sin(w * tt + c["phase"]) > 0.25 and speed_now < c["sp"] - 0.15
		var s := fposmod(c["s0"] + lane * dist + 92.0, 184.0) - 92.0
		var p := road_pos(s, c["off"])
		var node: Node3D = c["node"]
		node.position = Vector3(p.x, GZ, p.y)
		var hd := DIR * lane
		node.rotation.y = atan2(-hd.x, -hd.y) # local -Z = heading (headlights at -Z)
		node.visible = cam.position.distance_to(node.position) < CAR_SPAWN_R
		(c["brake_m"] as StandardMaterial3D).emission_energy_multiplier = 9.0 if slowing else 2.0
		for wh in c["wheels"]:
			(wh as Node3D).rotation.x = dist / 0.34
	# NPC life: walkers with pauses/look-around, crosswalk group, idle pairs
	for pd in peds:
		var node: Node3D = pd["node"]
		var sk: Skeleton3D = pd["sk"]
		var bones: Dictionary = pd["bones"]
		var pos2 := Vector2.ZERO
		var heading := Vector2.ZERO
		var move_speed := 0.0
		var look_yaw := 0.0
		var gesture := 0.0
		if pd["kind"] == "walk":
			var act := _active_time(tt, pd["pause_period"], pd["pause_dur"], pd["pause_off"])
			var traveled: float = pd["speed"] * act
			var s := fposmod(pd["s0"] + pd["sgn"] * traveled + 84.0, 168.0) - 84.0
			pos2 = road_pos(s, pd["off"])
			heading = DIR * pd["sgn"]
			var eps := 0.06
			move_speed = pd["speed"] * (_active_time(tt + eps, pd["pause_period"],
				pd["pause_dur"], pd["pause_off"]) - act) / eps
			if move_speed < 0.25: # paused: look around
				look_yaw = sin(tt * 0.9 + pd["phase0"]) * 42.0
				gesture = 0.5 + 0.5 * sin(tt * 1.7 + pd["phase0"])
		elif pd["kind"] == "cross":
			var u := fposmod(tt + pd["cycle_off"], pd["cycle"])
			var from_off: float = pd["from"]
			var cross_dur := 17.4 / pd["speed"]
			var off_now := from_off
			if u < 2.0:
				off_now = from_off
				look_yaw = sin(tt * 1.1 + pd["phase0"]) * 50.0 # check traffic
			elif u < 2.0 + cross_dur:
				off_now = lerpf(from_off, -from_off, smooth((u - 2.0) / cross_dur))
			elif u < 4.5 + cross_dur:
				off_now = -from_off
			else:
				var back_dur: float = pd["cycle"] - 4.5 - cross_dur
				off_now = lerpf(-from_off, from_off, smooth((u - 4.5 - cross_dur) / back_dur))
			pos2 = road_pos(pd["s_cross"], off_now)
			var u2 := fposmod(tt + 0.06 + pd["cycle_off"], pd["cycle"])
			var off2 := off_now
			if u2 >= 2.0 and u2 < 2.0 + cross_dur:
				off2 = lerpf(from_off, -from_off, smooth((u2 - 2.0) / cross_dur))
			elif u2 >= 4.5 + cross_dur:
				off2 = lerpf(-from_off, from_off,
					smooth((u2 - 4.5 - cross_dur) / (pd["cycle"] - 4.5 - cross_dur)))
			elif u2 >= 2.0 + cross_dur and u2 < 4.5 + cross_dur:
				off2 = -from_off
			move_speed = absf(off2 - off_now) / 0.06
			var dir_sign := signf(off2 - off_now)
			if dir_sign == 0.0:
				dir_sign = -signf(from_off)
			heading = PERP * dir_sign
		else: # idle/chat
			pos2 = road_pos(pd["s0"], pd["off"])
			heading = PERP * pd["face"]
			look_yaw = sin(tt * 0.6 + pd["phase0"]) * 30.0
			gesture = 0.5 + 0.5 * sin(tt * 2.1 + pd["phase0"])
		var phase: float = tt * 2.6 + pd["idx"] * 1.7
		if move_speed > 0.05:
			phase = (pd["s0"] if pd.has("s0") else pd["s_cross"]) * 2.2 + tt * move_speed / 0.72 * PI
		var amp := clampf(move_speed / 1.4, 0.0, 1.15)
		node.position = Vector3(pos2.x, GZ - pd["miny"] + absf(sin(phase)) * 0.025 * amp, pos2.y)
		node.rotation.y = atan2(heading.x, heading.y)
		node.visible = cam.position.distance_to(node.position) < NPC_SPAWN_R
		if sk:
			for side_name in ["L", "R"]:
				var ph: float = phase + (0.0 if side_name == "L" else PI)
				var swing := sin(ph) * 30.0 * amp
				var knee := (maxf(0.0, -sin(ph - 0.6)) * 34.0 + 2.0) * amp + 2.0
				_bone_i(sk, bones["thigh." + side_name], -swing)
				_bone_i(sk, bones["shin." + side_name], knee)
				_bone_i(sk, bones["foot." + side_name], swing - knee + 4.0)
				var arm := -66.0 + sin(ph + PI) * 20.0 * amp
				if side_name == "R" and gesture > 0.0:
					arm += gesture * 26.0 * sin(tt * 2.4 + pd["phase0"])
				_bone_i(sk, bones["upper_arm." + side_name], arm)
				_bone_i(sk, bones["forearm." + side_name], -14.0 - gesture * 18.0)
			_bone_yaw_i(sk, bones["spine.005"], look_yaw)
			_bone_yaw_i(sk, bones["spine.004"], look_yaw * 0.45)
	# birds flock crossing + flag wave + palm sway
	for b in birds:
		var bt := fposmod(tt * b["speed"] + b["off"], 1.0)
		var bp: Vector3 = b["a"].lerp(b["b"], bt)
		bp.y += sin(tt * 0.8 + b["phase"]) * 2.2
		var bnode: Node3D = b["node"]
		bnode.position = bp
		bnode.rotation.y = b["yaw"]
		var flap := sin(tt * 9.0 + b["phase"]) * 0.75
		(b["wl"] as Node3D).rotation.z = flap
		(b["wr"] as Node3D).rotation.z = -flap
	for f in flags:
		(f["node"] as Node3D).rotation.y = f["yaw0"] + sin(tt * 2.3 + f["phase"]) * 0.35
		(f["node"] as Node3D).rotation.z = sin(tt * 3.1 + f["phase"]) * 0.12
	for pt in palm_tops:
		(pt["node"] as Node3D).rotation.z = sin(tt * 1.15 + pt["phase"]) * 0.045
		(pt["node"] as Node3D).rotation.x = cos(tt * 0.9 + pt["phase"]) * 0.035
	if frame % 36 == 0:
		_log_metrics(tt)
'''
s = s[:i] + UPDATE + s[j:]

HELPERS = '''
func _active_time(tt: float, period: float, dur: float, off: float) -> float:
	# analytic walk time with periodic pauses (chunk-render safe, stateless)
	if dur <= 0.0 or period <= dur:
		return tt
	var x := tt + off
	var cycles := floor(x / period)
	var rem := x - cycles * period
	var paused := cycles * dur + clampf(rem - (period - dur), 0.0, dur)
	var paused0 := clampf(off - (period - dur), 0.0, dur) if off < period else 0.0
	return tt - (paused - paused0)

func _bone_i(sk: Skeleton3D, bi: int, deg: float) -> void:
	if bi >= 0:
		sk.set_bone_pose_rotation(bi, Quaternion(Vector3.RIGHT, deg_to_rad(deg)))

func _bone_yaw_i(sk: Skeleton3D, bi: int, deg: float) -> void:
	if bi >= 0:
		sk.set_bone_pose_rotation(bi, Quaternion(Vector3.UP, deg_to_rad(deg)))

func _build_living_env() -> void:
	# birds: 2 flocks crossing the sunset sky, flapping V formations
	var bird_m := col_mat(Color(0.05, 0.04, 0.09), 0.9)
	bird_m.cull_mode = BaseMaterial3D.CULL_DISABLED
	var flocks := [[Vector3(-260, 118, -190), Vector3(300, 132, 60), 13],
		[Vector3(280, 96, -260), Vector3(-300, 110, -40), 11]]
	for fi in flocks.size():
		var a: Vector3 = flocks[fi][0]
		var b: Vector3 = flocks[fi][1]
		var n: int = flocks[fi][2]
		var dirv := (b - a).normalized()
		var yaw := atan2(-dirv.x, -dirv.z)
		for i in n:
			var row := (i + 1) / 2
			var side := 1.0 if i % 2 else -1.0
			var bird := Node3D.new()
			var body := _box_node(Vector3(0.32, 0.22, 1.15), bird_m, Vector3.ZERO)
			body.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			bird.add_child(body)
			var wings := []
			for ws in [1.0, -1.0]:
				var wp := Node3D.new()
				var wing := _box_node(Vector3(1.5, 0.05, 0.55), bird_m,
					Vector3(ws * 0.85, 0.05, 0.08))
				wing.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
				wp.add_child(wing)
				bird.add_child(wp)
				wings.append(wp)
			var sc := rng.randf_range(1.1, 1.7)
			bird.scale = Vector3.ONE * sc
			add_child(bird)
			birds.append({"node": bird, "wl": wings[0], "wr": wings[1],
				"a": a + Vector3(-dirv.x, 0, -dirv.z) * row * 7.0
					+ Vector3(-dirv.z, 0, dirv.x) * side * row * 6.0,
				"b": b + Vector3(-dirv.x, 0, -dirv.z) * row * 7.0
					+ Vector3(-dirv.z, 0, dirv.x) * side * row * 6.0,
				"speed": 1.0 / rng.randf_range(26.0, 34.0),
				"off": rng.randf_range(0.05, 0.45) + fi * 0.35,
				"phase": rng.randf_range(0, TAU), "yaw": yaw + PI})
	# flags + storefront awnings along hero road (color life, waving)
	var flag_cols := [Color(.9,.2,.25), Color(.15,.45,.95), Color(.95,.8,.15),
		Color(.2,.85,.5), Color(.95,.45,.85), Color(.95,.55,.1)]
	var pole_m := col_mat(Color(0.35, 0.36, 0.4), 0.4, 0.6)
	var n_flag := 0
	var fs := -58.0
	while fs < 62.0:
		for off in [10.6, -10.6]:
			var p := road_pos(fs, off)
			var pole := _box_node(Vector3(0.09, 7.6, 0.09), pole_m,
				Vector3(p.x, GZ + 3.8, p.y))
			pole.visibility_range_end = 300.0
			add_child(pole)
			var pivot := Node3D.new()
			pivot.position = Vector3(p.x, GZ + 7.15, p.y)
			var flag_m := col_mat(flag_cols[n_flag % flag_cols.size()], 0.7, 0.0, 0.35)
			flag_m.cull_mode = BaseMaterial3D.CULL_DISABLED
			var flag := _box_node(Vector3(1.9, 1.05, 0.04), flag_m, Vector3(0.98, -0.1, 0))
			flag.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
			flag.visibility_range_end = 300.0
			pivot.add_child(flag)
			add_child(pivot)
			flags.append({"node": pivot, "yaw0": atan2(DIR.x, DIR.y) + (0.4 if off > 0 else -0.4),
				"phase": rng.randf_range(0, TAU)})
			n_flag += 1
		fs += 15.0
	var n_awn := 0
	var aws := -52.0
	while aws < 58.0:
		for off in [12.9, -12.9]:
			if rng.randf() < 0.8:
				var p := road_pos(aws + rng.randf_range(-2, 2), off)
				var awn_m := col_mat(flag_cols[n_awn % flag_cols.size()], 0.75, 0.0, 0.18)
				var awn := _box_node(Vector3(5.2, 0.12, 2.0), awn_m,
					Vector3(p.x, GZ + 3.35, p.y))
				awn.rotation.y = atan2(DIR.x, DIR.y)
				awn.rotation.x = 0.32 * (1.0 if off > 0 else -1.0)
				awn.visibility_range_end = 280.0
				add_child(awn)
				n_awn += 1
		aws += 11.0
	print("GATE birds=", birds.size(), " flags_waving=", flags.size(), " awnings=", n_awn)

func _log_metrics(tt: float) -> void:
	# drawn-count metrics (log only, never on screen): culling/LOD proof
	var b_drawn := 0
	var b_culled := 0
	var far_drawn := 0
	for tc in tile_centers:
		var d := cam.position.distance_to(tc["center"])
		if d < TILE_VIS_END + 140.0:
			b_drawn += tc["buildings"]
			if tc["far"]:
				far_drawn += tc["buildings"]
		else:
			b_culled += tc["buildings"]
	var grass_drawn := 0
	for gc in grass_chunks:
		if cam.position.distance_to(gc["center"]) < 215.0 + 55.0:
			grass_drawn += gc["count"]
	var npc_active := 0
	for pd in peds:
		if (pd["node"] as Node3D).visible:
			npc_active += 1
	var car_active := 0
	for c in cars:
		if (c["node"] as Node3D).visible:
			car_active += 1
	print("LIVING_METRICS t=", snappedf(tt, 0.01),
		" buildings_drawn=", b_drawn, "/", tile_stats["buildings"],
		" buildings_culled=", b_culled, " far_lod_drawn=", far_drawn,
		" grass_drawn=", grass_drawn, "/6000",
		" npc_active=", npc_active, "/", peds.size(),
		" cars_active=", car_active, "/", cars.size(),
		" draw_calls=", RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_DRAW_CALLS_IN_FRAME),
		" prims=", RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_PRIMITIVES_IN_FRAME),
		" objects=", RenderingServer.get_rendering_info(
			RenderingServer.RENDERING_INFO_TOTAL_OBJECTS_IN_FRAME))

'''
s = s.replace("\nvar max_frames := NF", HELPERS + "\nvar max_frames := NF")
# rain shadow off + visibility
s = s.replace('	mmi.name = "Rain1400"',
'''	mmi.name = "Rain1400"
	mmi.cast_shadow = GeometryInstance3D.SHADOW_CASTING_SETTING_OFF
	mmi.visibility_range_end = 420.0''')
p.write_text(s)
print("part2 ok", len(s.splitlines()))
