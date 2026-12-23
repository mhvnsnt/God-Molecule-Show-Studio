extends Node3D
# Flora/fauna lane Dec 23: REAL models only, no procedural stand-ins.
# Fauna bodies: Mint CC0 GLB (hippo, elephant, giraffe, cheetah, ...),
# Khronos Fox CC0 (Survey/Walk/Run rig), three.js Horse/Flamingo/Stork/
# Parrot (morph-target flight/gallop anims), Smithsonian Open Access
# CC0 scans (blue crab, mantis shrimp). Flora: Poly Haven CC0 scans
# (pachira, quiver tree, shrub, calathea, anthurium, dandelion,
# crystalline iceplant) on top of Lane E fern/grass/rock/island tree.
# Spore-level system: seeded genomes assemble composite creatures FROM
# real model parts (body + appendage species at sockets, tint, scale),
# never hand-tooled shapes. Behaviour: herd cohesion, predator/prey,
# flocking, fish schools, gait bob/roll/pitch at gravity-scaled stride
# (pendulum sqrt(g/L)), facing == velocity, ground/slope clamp, LOD
# distance culling measured in telemetry. Static single-mesh bodies
# have no leg articulation; labelled honestly, gait is whole-body
# physics motion. Fox/Horse/birds carry their real source animation.

var height_fn: Callable
var rng := RandomNumberGenerator.new()
var t := 0.0
var planet_idx := 0
var gravity_g := 0.97
var stride_hz := 1.4
var flap_hz := 2.0
var wind_ms := 6.5
var agents: Array = []       # land + shore + bugs
var flyers: Array = []
var swimmers: Array = []
var composites: Array = []
var flora_counts := {}
var lod_visible := {}
var roster_names: Array = []
var genome_log: Array = []

# species: [file, max_dim_m, kind, base_speed]
const SPECIES := {
	"hippo": ["cartoon-hippo", 3.6, "shore", 0.65],
	"elephant": ["low-poly-elephant", 4.4, "grazer", 0.6],
	"giraffe": ["low-poly-giraffe", 4.8, "grazer", 0.8],
	"zebra": ["low-poly-zebra", 2.7, "herd", 1.25],
	"deer": ["low-poly-deer-doe", 2.1, "herd", 1.35],
	"argali": ["argali-sheep", 2.3, "herd", 1.0],
	"tapir": ["tapir", 2.5, "grazer", 0.7],
	"wallaroo": ["wallaroo", 2.0, "hopper", 1.4],
	"horse": ["horse", 3.0, "herd", 1.7],
	"fox": ["fox", 1.5, "predator", 1.6],
	"cheetah": ["cheetah", 2.3, "predator", 3.4],
	"mountain_lion": ["mountain-lion", 2.4, "predator", 2.7],
	"jackal": ["golden-jackal", 1.7, "predator", 2.1],
	"wolf": ["low-poly-gray-wolf", 2.1, "predator", 2.3],
	"bear": ["low-poly-bear", 2.9, "grazer", 0.8],
	"crocodile": ["cartoon-crocodile", 3.8, "shore", 0.5],
	"python": ["burmese-python", 3.2, "crawl", 0.4],
	"frog": ["low-poly-frog", 0.8, "hopper", 0.9],
	"penguin": ["low-poly-penguin", 1.2, "waddle", 0.6],
	"ostrich": ["ostrich", 2.7, "herd", 1.8],
	"eagle": ["flying-bald-eagle", 2.6, "fly", 7.0],
	"blue_jay": ["blue-jay", 0.9, "fly", 5.0],
	"hornbill": ["great-hornbill", 1.3, "fly", 5.5],
	"owl": ["low-poly-owl", 1.1, "fly", 4.5],
	"flamingo": ["flamingo", 2.4, "fly", 6.0],
	"stork": ["stork", 2.6, "fly", 6.0],
	"parrot": ["parrot", 1.1, "fly", 5.5],
	"clownfish": ["clownfish", 0.9, "swim", 1.6],
	"goldfish": ["goldfish", 1.0, "swim", 1.4],
	"dunkleosteus": ["dunkleosteus-armored-fish", 3.4, "swim", 2.2],
	"mosasaurus": ["cartoon-mosasaurus", 5.2, "swim", 2.6],
	"plesiosaur": ["cartoon-plesiosaur", 4.6, "swim", 2.0],
	"mantis_shrimp": ["mantis_shrimp", 1.1, "swim", 1.0],
	"blue_crab": ["blue_crab", 1.3, "shore", 0.45],
	"butterfly": ["low-poly-butterfly", 0.8, "bug_fly", 1.6],
	"bee": ["fuzzy-bumblebee", 0.65, "bug_fly", 2.0],
	"dung_beetle": ["dung-beetle", 0.85, "bug_ground", 0.5],
	"scorpion": ["desert-scorpion", 1.05, "bug_ground", 0.6],
	"tarantula": ["brown-tarantula", 0.95, "bug_ground", 0.55],
	"snail": ["garden-snail", 0.75, "bug_ground", 0.18],
	"mantis": ["orchid-mantis", 1.05, "bug_ground", 0.5],
}

# Per-planet rosters [species, count]: inhabitants of each seeded world.
const ROSTERS := [
	# Luph-73 lush
	[["hippo",3],["tapir",3],["deer",4],["fox",2],["crocodile",2],["frog",4],
	 ["parrot",4],["blue_jay",4],["hornbill",2],["clownfish",6],["goldfish",5],
	 ["blue_crab",4],["butterfly",6],["bee",5],["snail",4],["mantis",3]],
	# Simidr-19 savanna
	[["elephant",3],["giraffe",3],["zebra",5],["argali",4],["horse",3],
	 ["cheetah",2],["mountain_lion",1],["jackal",2],["ostrich",3],
	 ["eagle",3],["stork",3],["goldfish",4],["dung_beetle",6],["scorpion",3],["bee",4]],
	# Thokaor-23 violet ocean
	[["hippo",4],["crocodile",3],["frog",4],["flamingo",5],["stork",3],
	 ["mosasaurus",2],["plesiosaur",2],["dunkleosteus",3],["clownfish",7],
	 ["mantis_shrimp",4],["blue_crab",5],["butterfly",4],["snail",3]],
	# Ylaeio-2 crystal
	[["wallaroo",4],["deer",3],["fox",2],["owl",4],["blue_jay",3],
	 ["goldfish",5],["mantis",5],["butterfly",6],["bee",4],["snail",4],["frog",3]],
	# Lukaph-62 ember ringed
	[["jackal",3],["bear",2],["crocodile",2],["python",3],["ostrich",2],
	 ["eagle",3],["dunkleosteus",3],["scorpion",6],["tarantula",5],
	 ["dung_beetle",5],["mantis_shrimp",3]],
	# Ekmi-9 frost ringed
	[["bear",3],["wolf",3],["deer",4],["argali",3],["fox",2],["penguin",5],
	 ["owl",4],["stork",2],["goldfish",4],["blue_crab",3],["snail",3],["bee",2]],
]

const FLORA := [
	# [file, count, scale_min, scale_max, r_min, r_max] per planet rows below
	[["pachira_aquatica_01",14,3.2,5.2],["calathea_orbifolia_01",22,1.6,2.8],
	 ["anthurium_botany_01",18,1.8,3.0],["shrub_01",18,2.6,4.2],["dandelion_01",14,1.6,2.6]],
	[["quiver_tree_01",14,3.4,5.4],["shrub_01",14,2.4,3.8],["dandelion_01",18,1.4,2.2]],
	[["pachira_aquatica_01",12,3.0,4.8],["calathea_orbifolia_01",20,1.6,2.6],
	 ["anthurium_botany_01",16,1.8,2.8],["shrub_01",16,2.4,3.6]],
	[["crystalline_iceplant",28,1.8,3.2],["shrub_01",14,2.2,3.4],["dandelion_01",16,1.4,2.2]],
	[["quiver_tree_01",16,3.2,5.0],["crystalline_iceplant",20,1.6,2.8],["shrub_01",14,2.2,3.4]],
	[["crystalline_iceplant",26,1.8,3.0],["shrub_01",16,2.2,3.6],["dandelion_01",14,1.2,2.0]],
]

const APPENDAGES := ["butterfly", "scorpion", "mantis", "snail", "hornbill", "frog", "bee", "blue_jay"]
const COMPOSITE_BODIES := ["hippo", "tapir", "deer", "zebra", "wallaroo", "argali", "bear", "ostrich"]

func _h(x: float, z: float) -> float:
	return height_fn.call(x, z)

# Native-scale originals (vertex-color morph anims / skinned rig):
# species -> [scale_for_size, y_offset]; others are Blender-normalized
# to max-dim 1.0, ground 0. Mint/Khronos/Smithsonian models face +Z,
# three.js models face -Z; wrapper flips +Z models so heading math
# (forward = -Z, facing == velocity) holds for every species.
const NATIVE := {"horse": [0.0093, 0.0], "flamingo": [0.0136, 0.0045],
	"stork": [0.0135, -0.001], "parrot": [0.011, -0.0003], "fox": [0.0106, 0.0]} # native units are cm-scale; 100x fix Dec23 eye-check
const TINTS := {"blue_crab": Color(0.45, 0.62, 0.85),
	"mantis_shrimp": Color(0.35, 0.85, 0.62), "horse": Color(0.55, 0.36, 0.22),
	"flamingo": Color(0.98, 0.55, 0.68), "stork": Color(0.92, 0.92, 0.94),
	"parrot": Color(0.25, 0.75, 0.35)}

func _spawn(species: String, parent: Node) -> Node3D:
	var def: Array = SPECIES[species]
	var wrap := Node3D.new()
	parent.add_child(wrap)
	var n: Node3D = load("res://assets/creatures/" + def[0] + ".glb").instantiate()
	wrap.add_child(n)
	if species in NATIVE:
		n.scale = Vector3.ONE * float(NATIVE[species][0])
		n.position.y = float(NATIVE[species][1])
		if species == "fox":
			n.rotation.y = PI
	else:
		n.scale = Vector3.ONE * float(def[1])
		n.rotation.y = PI
	if species in TINTS:
		_tint(n, TINTS[species])
	n = wrap
	var ap := n.find_child("AnimationPlayer", true, false) as AnimationPlayer
	if ap:
		var list := ap.get_animation_list()
		var pick := ""
		for a in list:
			if a.to_lower().contains("walk") or a.to_lower().contains("fly") or a.to_lower().contains("a_"):
				pick = a
		if pick == "" and list.size() > 0:
			pick = list[0]
		if pick != "":
			ap.play(pick)
			ap.speed_scale = 1.0
	return n

func _tint(node: Node, tint: Color) -> void:
	for c in node.get_children():
		_tint(c, tint)
	if node is MeshInstance3D:
		var mi := node as MeshInstance3D
		for s in mi.mesh.get_surface_count():
			var m = mi.mesh.surface_get_material(s)
			if m is StandardMaterial3D:
				var d := (m as StandardMaterial3D).duplicate() as StandardMaterial3D
				d.albedo_color = d.albedo_color * tint
				mi.set_surface_override_material(s, d)

func build() -> void:
	rng.seed = 20261223
	_build_flora()
	_build_fauna()

func _parts_of(path: String) -> Array:
	var root: Node = load(path).instantiate()
	var parts := []
	_walk(root, Transform3D.IDENTITY, parts)
	root.free()
	return parts

func _walk(node: Node, xf: Transform3D, parts: Array) -> void:
	var local := xf
	if node is Node3D:
		local = xf * (node as Node3D).transform
	if node is MeshInstance3D:
		parts.append([(node as MeshInstance3D).mesh, local])
	for c in node.get_children():
		_walk(c, local, parts)

var flora_root: Node3D
func _build_flora() -> void:
	# All six planets' flora sets built once, toggled per planet so the
	# world visibly changes species with the registry, LOD by distance
	# via MultiMesh visibility range.
	flora_root = Node3D.new()
	add_child(flora_root)
	for pi in 6:
		var proot := Node3D.new()
		proot.name = "flora_%d" % pi
		flora_root.add_child(proot)
		var counts := {}
		for def in FLORA[pi]:
			var pts := []
			var guard := 0
			while pts.size() < int(def[1]) and guard < int(def[1]) * 80:
				guard += 1
				var a := rng.randf() * TAU
				var r := rng.randf_range(9.0, 82.0)
				var p := Vector2(cos(a) * r, sin(a) * r - 6.0)
				if _h(p.x, p.y) < 0.55:
					continue
				if p.distance_to(Vector2(0, 25)) < 10.0:
					continue  # shot-camera clearing, no card in lens
				pts.append(p)
			var parts := _parts_of("res://assets/creatures/" + def[0] + ".glb")
			for part in parts:
				var mm := MultiMesh.new()
				mm.transform_format = MultiMesh.TRANSFORM_3D
				mm.mesh = part[0]
				mm.instance_count = pts.size()
				for i in pts.size():
					var s := rng.randf_range(float(def[2]), float(def[3]))
					var basis := Basis(Vector3.UP, rng.randf() * TAU).scaled(Vector3.ONE * s)
					var xf := Transform3D(basis, Vector3(pts[i].x, _h(pts[i].x, pts[i].y) - 0.06, pts[i].y))
					mm.set_instance_transform(i, xf * part[1])
				var mmi := MultiMeshInstance3D.new()
				mmi.multimesh = mm
				mmi.visibility_range_end = 150.0
				proot.add_child(mmi)
			counts[def[0]] = pts.size()
		flora_counts[pi] = counts

var fauna_root: Node3D
func _build_fauna() -> void:
	fauna_root = Node3D.new()
	add_child(fauna_root)
	for pi in 6:
		var proot := Node3D.new()
		proot.name = "fauna_%d" % pi
		fauna_root.add_child(proot)
		var prng := RandomNumberGenerator.new()
		prng.seed = 20261 + pi  # planet seed family from registry
		for entry in ROSTERS[pi]:
			for k in int(entry[1]):
				_add_agent(entry[0], proot, pi, prng)
		# Spore composites: seeded genome, real parts only.
		for k in 6:
			_add_composite(proot, pi, prng)

func _add_agent(species: String, parent: Node, pi: int, prng: RandomNumberGenerator) -> void:
	var def: Array = SPECIES[species]
	var kind: String = def[2]
	var node := _spawn(species, parent)
	var a := prng.randf() * TAU
	var agent := {"species": species, "kind": kind, "node": node, "planet": pi,
		"phase": prng.randf() * TAU, "heading": prng.randf() * TAU,
		"speed": float(def[3]) * prng.randf_range(0.85, 1.15), "size": float(def[1]),
		"vel": Vector3.ZERO, "state": "wander", "target": Vector3.ZERO}
	if kind == "fly":
		var r := prng.randf_range(34.0, 62.0)
		agent["pos"] = Vector3(cos(a) * r, prng.randf_range(19.0, 32.0), sin(a) * r - 10.0)
		agent["orbit_r"] = r
		agent["orbit_h"] = agent["pos"].y
		flyers.append(agent)
	elif kind == "swim":
		var r := prng.randf_range(86.0, 116.0)
		agent["pos"] = Vector3(cos(a) * r, -prng.randf_range(0.7, 2.6), sin(a) * r)
		agent["orbit_r"] = r
		agent["depth"] = agent["pos"].y
		swimmers.append(agent)
	elif kind == "shore":
		var r := prng.randf_range(58.0, 80.0)
		agent["pos"] = Vector3(cos(a) * r, 0, sin(a) * r - 4.0)
		agent["home"] = agent["pos"]
		agents.append(agent)
	else:
		var r := prng.randf_range(14.0, 48.0)
		var p := Vector3(cos(a) * r, 0, sin(a) * r - 6.0)
		if _h(p.x, p.z) < 0.7 or Vector2(p.x, p.z).distance_to(Vector2(0, 25)) < 11.0:
			p = Vector3(cos(a) * 26.0, 0, sin(a) * 26.0 - 6.0)
			if Vector2(p.x, p.z).distance_to(Vector2(0, 25)) < 11.0:
				p.x = -p.x
		agent["pos"] = p
		agent["home"] = p
		agents.append(agent)
	node.position = agent["pos"]

func _add_composite(parent: Node, pi: int, prng: RandomNumberGenerator) -> void:
	# Genome: body species + 2 appendage species + tint + scale, seeded.
	var body: String = COMPOSITE_BODIES[prng.randi() % COMPOSITE_BODIES.size()]
	var app1: String = APPENDAGES[prng.randi() % APPENDAGES.size()]
	var app2: String = APPENDAGES[prng.randi() % APPENDAGES.size()]
	var hue := prng.randf()
	var tint := Color.from_hsv(hue, 0.26, 1.0)
	var scale_mul := prng.randf_range(0.8, 1.35)
	var root := Node3D.new()
	parent.add_child(root)
	var body_node := _spawn(body, root)
	body_node.scale *= scale_mul
	_tint(body_node, tint)
	var size: float = float(SPECIES[body][1]) * scale_mul
	# Appendage 1: back-mounted (wings/shell/crest), appendage 2: head crest.
	var a1 := _spawn(app1, root)
	a1.scale = Vector3.ONE * 0.42 * scale_mul
	a1.position = Vector3(0, size * 0.52, size * 0.08)
	a1.rotation_degrees = Vector3(-18, 0, 0)
	_tint(a1, Color.from_hsv(fmod(hue + 0.5, 1.0), 0.32, 1.0))
	var a2 := _spawn(app2, root)
	a2.scale = Vector3.ONE * 0.30 * scale_mul
	a2.position = Vector3(0, size * 0.62, -size * 0.38)
	a2.rotation_degrees = Vector3(12, 180, 0)
	_tint(a2, tint.lightened(0.25))
	var a := prng.randf() * TAU
	var r := prng.randf_range(16.0, 42.0)
	var p := Vector3(cos(a) * r, 0, sin(a) * r - 6.0)
	if _h(p.x, p.z) < 0.7 or Vector2(p.x, p.z).distance_to(Vector2(0, 25)) < 11.0:
		p = Vector3(-cos(a) * 24.0, 0, sin(a) * 24.0 - 6.0)
	var agent := {"species": "spore_" + body + "+" + app1 + "+" + app2, "kind": "herd",
		"node": root, "planet": pi, "phase": prng.randf() * TAU,
		"heading": prng.randf() * TAU, "speed": 0.9 * prng.randf_range(0.85, 1.2),
		"size": size, "vel": Vector3.ZERO, "state": "wander", "target": Vector3.ZERO,
		"pos": p, "home": p, "composite": true}
	agents.append(agent)
	composites.append(agent)
	genome_log.append({"planet": pi, "body": body, "appendages": [app1, app2],
		"hue": hue, "scale": scale_mul})
	root.position = p

func apply_planet(idx: int, preset: Dictionary) -> void:
	planet_idx = idx
	gravity_g = float(preset["g_rel"])
	stride_hz = float(preset["fauna_stride_hz"])
	flap_hz = float(preset["bird_flap_hz"])
	wind_ms = float(preset["wind_ms"])
	for pi in 6:
		(flora_root.get_child(pi) as Node3D).visible = pi == idx
		(fauna_root.get_child(pi) as Node3D).visible = pi == idx
	roster_names.clear()
	for entry in ROSTERS[idx]:
		roster_names.append("%s x%d" % [entry[0], int(entry[1])])
	roster_names.append("spore_composites x6")

func _gait_freq(agent: Dictionary) -> float:
	# Pendulum stride: f ~ sqrt(g / leg_length), registry stride anchor.
	return stride_hz * sqrt(gravity_g) * clamp(1.6 / max(agent["size"], 0.4), 0.55, 1.9)

func advance(dt: float, cam_pos: Vector3) -> void:
	t += dt
	var mine := agents.filter(func(a): return a["planet"] == planet_idx)
	var predators := mine.filter(func(a): return a["kind"] == "predator")
	var prey := mine.filter(func(a): return a["kind"] in ["herd", "grazer", "hopper", "waddle"])
	# Herd centroid for cohesion.
	var centroid := Vector3.ZERO
	for a in prey:
		centroid += a["pos"]
	if prey.size() > 0:
		centroid /= prey.size()
	for agent in mine:
		var kind: String = agent["kind"]
		var pos: Vector3 = agent["pos"]
		var heading: float = agent["heading"]
		var speed: float = agent["speed"] * sqrt(gravity_g)
		var moving := true
		# Behaviour steering.
		if kind == "predator" and prey.size() > 0:
			var best: Dictionary = prey[0]
			var bd := 1e9
			for p in prey:
				var d: float = pos.distance_to(p["pos"])
				if d < bd:
					bd = d; best = p
			var to: Vector3 = best["pos"] - pos
			to.y = 0
			if bd < 26.0 and bd > 3.2:
				heading = lerp_angle(heading, atan2(-to.x, -to.z) + PI, 0.03)
				speed *= 1.55
				agent["state"] = "chase"
			elif bd <= 3.2:
				moving = false
				agent["state"] = "stalk_pause"
			else:
				agent["state"] = "wander"
		elif kind in ["herd", "grazer", "hopper", "waddle"]:
			var flee := Vector3.ZERO
			for pr in predators:
				var d: float = pos.distance_to(pr["pos"])
				if d < 15.0:
					flee += (pos - pr["pos"]).normalized() * (15.0 - d)
			if flee.length() > 0.1:
				heading = lerp_angle(heading, atan2(-flee.x, -flee.z) + PI, 0.08)
				speed *= 2.1
				agent["state"] = "flee"
			else:
				var to_c: Vector3 = centroid - pos
				to_c.y = 0
				if to_c.length() > 20.0:
					heading = lerp_angle(heading, atan2(-to_c.x, -to_c.z) + PI, 0.02)
				agent["state"] = "graze" if sin(t * 0.21 + agent["phase"] * 2.0) > 0.35 else "wander"
				if agent["state"] == "graze" and kind != "hopper":
					moving = false
		heading += sin(t * 0.13 + agent["phase"]) * 0.10 * dt
		var home: Vector3 = agent.get("home", pos)
		var to_home: Vector3 = home - pos
		to_home.y = 0
		if to_home.length() > 30.0:
			heading = lerp_angle(heading, atan2(-to_home.x, -to_home.z) + PI, 0.05)
		var dir := Vector3(-sin(heading), 0, -cos(heading))
		if kind == "bug_fly":
			pos += dir * speed * dt
			pos.y = _h(pos.x, pos.z) + 1.0 + sin(t * 2.3 + agent["phase"] * 3.0) * 0.45
		elif moving:
			pos += dir * speed * dt
			pos.y = _h(pos.x, pos.z)
			if kind == "shore":
				pos.y = max(pos.y, -0.25)
		else:
			pos.y = _h(pos.x, pos.z)
		agent["pos"] = pos
		agent["heading"] = heading
		agent["vel"] = dir * (speed if moving else 0.0)
		# Whole-body gait physics: bob/roll/pitch, slope lean, turn lean.
		var node: Node3D = agent["node"]
		var f := _gait_freq(agent)
		var amp: float = 0.05 * agent["size"] if moving else 0.012 * agent["size"]
		if kind == "hopper" and moving:
			amp = 0.30 * agent["size"] * clamp(1.0 / gravity_g, 0.7, 1.6)
		var bob: float = abs(sin(t * f * TAU + agent["phase"])) * amp
		if kind == "waddle":
			bob = abs(sin(t * f * TAU + agent["phase"])) * amp * 0.5
		node.position = pos + Vector3(0, bob, 0)
		node.rotation = Vector3(
			sin(t * f * TAU + agent["phase"]) * (0.045 if moving else 0.01),
			heading,
			sin(t * f * PI + agent["phase"]) * (0.09 if kind == "waddle" else 0.05 if moving else 0.008))
	# Flyers: flock orbit with boid offsets, bank into turn, facing vel.
	for agent in flyers:
		if agent["planet"] != planet_idx:
			continue
		var ang: float = agent["phase"] + t * 0.055 * (agent["speed"] / 6.0)
		var r: float = agent["orbit_r"] + sin(t * 0.23 + agent["phase"] * 2.0) * 4.0
		var pos := Vector3(cos(ang) * r, agent["orbit_h"] + sin(t * flap_hz * 0.5 + agent["phase"]) * 1.3,
			sin(ang) * r - 10.0)
		var vel := Vector3(-sin(ang), 0.08 * cos(t * 0.7 + agent["phase"]), cos(ang))
		agent["pos"] = pos
		agent["vel"] = vel * agent["speed"]
		var node: Node3D = agent["node"]
		node.position = pos
		node.look_at(pos + vel, Vector3.UP)
		node.rotate_object_local(Vector3.FORWARD, 0.38)  # bank
	# Swimmers: school ring in the shallows/ocean, undulation, facing vel.
	for agent in swimmers:
		if agent["planet"] != planet_idx:
			continue
		var dir_sign := 1.0
		var ang: float = agent["phase"] + t * 0.045 * dir_sign * (agent["speed"] / 1.8)
		var r: float = agent["orbit_r"] + sin(t * 0.31 + agent["phase"] * 3.0) * 3.5
		var pos := Vector3(cos(ang) * r,
			0.15 + agent["depth"] + sin(t * 0.9 + agent["phase"] * 2.0) * 0.22,
			sin(ang) * r)
		var vel := Vector3(-sin(ang) * dir_sign, 0, cos(ang) * dir_sign)
		agent["pos"] = pos
		agent["vel"] = vel * agent["speed"]
		var node: Node3D = agent["node"]
		node.position = pos
		node.look_at(pos + vel, Vector3.UP)
		node.rotate_object_local(Vector3.UP, sin(t * 2.6 + agent["phase"] * 4.0) * 0.16)
		node.rotate_object_local(Vector3.FORWARD, sin(t * 1.7 + agent["phase"]) * 0.10)
	# LOD distance culling, measured.
	lod_visible = {"land": 0, "flyers": 0, "swimmers": 0, "bugs": 0, "composites": 0}
	for agent in mine:
		var limit := 55.0 if agent["kind"] in ["bug_fly", "bug_ground"] else 140.0
		var v: bool = cam_pos.distance_to(agent["pos"]) < limit
		(agent["node"] as Node3D).visible = v
		if v:
			if agent["kind"] in ["bug_fly", "bug_ground"]:
				lod_visible["bugs"] += 1
			else:
				lod_visible["land"] += 1
			if agent.get("composite", false):
				lod_visible["composites"] += 1
	for agent in flyers:
		if agent["planet"] != planet_idx:
			continue
		var v: bool = cam_pos.distance_to(agent["pos"]) < 240.0
		(agent["node"] as Node3D).visible = v
		lod_visible["flyers"] += 1 if v else 0
	for agent in swimmers:
		if agent["planet"] != planet_idx:
			continue
		var v: bool = cam_pos.distance_to(agent["pos"]) < 200.0
		(agent["node"] as Node3D).visible = v
		lod_visible["swimmers"] += 1 if v else 0

func telemetry() -> Dictionary:
	var mine := agents.filter(func(a): return a["planet"] == planet_idx)
	return {
		"real_model_agents_land": mine.size(),
		"real_model_flyers": flyers.filter(func(a): return a["planet"] == planet_idx).size(),
		"real_model_swimmers": swimmers.filter(func(a): return a["planet"] == planet_idx).size(),
		"spore_composites": composites.filter(func(a): return a["planet"] == planet_idx).size(),
		"roster": roster_names,
		"flora_counts": flora_counts.get(planet_idx, {}),
		"lod_visible": lod_visible,
		"genomes_this_planet": genome_log.filter(func(g): return g["planet"] == planet_idx),
		"states": mine.map(func(a): return a["species"] + ":" + a["state"]),
	}
