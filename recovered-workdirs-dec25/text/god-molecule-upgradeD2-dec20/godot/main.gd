extends Node3D
# God Molecule D2: Leonida LIVE in-world render (not plates).
# Held truth: Leonida layout only, 40,750 footprints in leonida.npz, crop shown.
# No GTA meshes/textures claimed. Facades original PBR, streets CC0 asphalt_03,
# ship held CC0 glTF, crowd held Pond rig clones (placeholder casting, named).
# Exact chunk beats: ship side 0-6, back-3/4 6-9, straight back 9-12, side opp 12-18.
# Traversal camera dollies through street (parallax), title only 16.4-18.
const FPS := 24.0
const NF := 432
const GZ := 2.53
# blender (x,y) -> godot (x,-y); hero road dir blender (18,42)/45.7
const DIR := Vector2(18.0 / 45.7, -42.0 / 45.7)
var PERP := Vector2(-DIR.y, DIR.x)
var t := 0.0
var frame := 0
var cam: Camera3D
var ship: Node3D
var ship_inner: Node3D
var glows: Array = []
var cars: Array = []
var peds: Array = []
var title_label: Label
var rng := RandomNumberGenerator.new()

func road_pos(s: float, off: float) -> Vector2:
	return DIR * s + PERP * off

func smooth(u: float) -> float:
	u = clampf(u, 0.0, 1.0)
	return u * u * (3.0 - 2.0 * u)

func tex(p: String) -> Texture2D:
	# runtime load: no editor import step (import OOM/hang under parallel load Dec20)
	var img := Image.load_from_file(ProjectSettings.globalize_path(p))
	img.generate_mipmaps()
	return ImageTexture.create_from_image(img)

func load_gltf(p: String) -> Node3D:
	var doc := GLTFDocument.new()
	var state := GLTFState.new()
	var err := doc.append_from_file(ProjectSettings.globalize_path(p), state)
	if err != OK:
		push_error("gltf load failed %s err=%d" % [p, err])
		return Node3D.new()
	return doc.generate_scene(state)

func pbr(name: String, diff: String, rough: String, nor: String, emis: String,
		tile: float, rough_mul: float, emis_energy: float, metallic: float) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.resource_name = name
	m.albedo_texture = tex(diff)
	m.albedo_color = Color(0.46, 0.46, 0.50)
	m.set('texture_repeat', 1)
	m.uv1_triplanar = true
	m.uv1_scale = Vector3.ONE / tile
	m.roughness = rough_mul
	m.metallic = metallic
	m.metallic_specular = 0.7
	if rough != "":
		m.roughness_texture = tex(rough)
	if nor != "":
		m.normal_enabled = true
		m.normal_texture = tex(nor)
		m.normal_scale = 0.9
	if emis != "":
		m.emission_enabled = true
		m.emission_texture = tex(emis)
		m.emission = Color(1, 1, 1)
		m.emission_energy_multiplier = emis_energy
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	return m

func col_mat(c: Color, rough: float, metallic := 0.0, emis := 0.0) -> StandardMaterial3D:
	var m := StandardMaterial3D.new()
	m.albedo_color = c
	m.roughness = rough
	m.metallic = metallic
	m.metallic_specular = 0.8
	if emis > 0.0:
		m.emission_enabled = true
		m.emission = c
		m.emission_energy_multiplier = emis
	return m

# merged quad builder: arrays per surface
class Surf:
	var v := PackedVector3Array()
	var n := PackedVector3Array()
	var c := PackedColorArray()
	var idx := PackedInt32Array()
	func quad(a: Vector3, b: Vector3, cc: Vector3, d: Vector3, col: Color) -> void:
		var i := v.size()
		var nor := (b - a).cross(d - a).normalized()
		v.append_array([a, b, cc, d])
		for k in 4:
			n.append(nor)
			c.append(col)
		idx.append_array([i, i + 1, i + 2, i, i + 2, i + 3])
	func box(center: Vector3, size: Vector3, col: Color) -> void:
		var h := size * 0.5
		var p := []
		for sx in [-1, 1]:
			for sy in [-1, 1]:
				for sz in [-1, 1]:
					p.append(center + Vector3(sx * h.x, sy * h.y, sz * h.z))
		# p index: sx,sy,sz nested
		quad(p[2], p[6], p[7], p[3], col) # top +y
		quad(p[0], p[1], p[5], p[4], col) # bottom -y
		quad(p[4], p[5], p[7], p[6], col) # +x
		quad(p[1], p[0], p[2], p[3], col) # -x
		quad(p[1], p[5], p[7], p[3], col) # +z
		quad(p[4], p[0], p[2], p[6], col) # -z
	func build(mat: Material) -> MeshInstance3D:
		var arr := []
		arr.resize(Mesh.ARRAY_MAX)
		arr[Mesh.ARRAY_VERTEX] = v
		arr[Mesh.ARRAY_NORMAL] = n
		arr[Mesh.ARRAY_COLOR] = c
		arr[Mesh.ARRAY_INDEX] = idx
		var mesh := ArrayMesh.new()
		mesh.add_surface_from_arrays(Mesh.PRIMITIVE_TRIANGLES, arr)
		mesh.surface_set_material(0, mat)
		var mi := MeshInstance3D.new()
		mi.mesh = mesh
		return mi

func _ready() -> void:
	rng.seed = 40750
	for a in OS.get_cmdline_user_args():
		if a.begins_with("--frames="):
			max_frames = int(a.trim_prefix("--frames="))
		if a.begins_with("--start="):
			frame = int(a.trim_prefix("--start="))
			max_frames = frame + 2
	_build_env()
	_build_city()
	_build_street_props()
	_build_cars()
	var args := OS.get_cmdline_user_args()
	if not "--nocrowd" in args: _build_crowd()
	if not "--noship" in args: _build_ship()
	if not "--norain" in args: _build_rain()
	cam = Camera3D.new()
	cam.fov = 52.0
	cam.current = true
	cam.far = 6000.0
	add_child(cam)
	var layer := CanvasLayer.new()
	add_child(layer)
	title_label = Label.new()
	title_label.text = "God Molecule"
	title_label.add_theme_font_size_override("font_size", 44)
	title_label.add_theme_color_override("font_color", Color(1, 0.94, 0.84, 0))
	title_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0))
	title_label.add_theme_constant_override("shadow_offset_x", 2)
	title_label.add_theme_constant_override("shadow_offset_y", 2)
	title_label.set_anchors_preset(Control.PRESET_CENTER_BOTTOM)
	title_label.position = Vector2(-110, -74)
	layer.add_child(title_label)
	_update(0.0)

func _build_env() -> void:
	var we := WorldEnvironment.new()
	var env := Environment.new()
	var sky := Sky.new()
	var ps := ProceduralSkyMaterial.new()
	ps.sky_top_color = Color(0.16, 0.14, 0.38)
	ps.sky_horizon_color = Color(0.85, 0.45, 0.38)
	ps.ground_bottom_color = Color(0.10, 0.08, 0.16)
	ps.ground_horizon_color = Color(0.55, 0.32, 0.55)
	ps.sun_angle_max = 30.0
	sky.sky_material = ps
	env.background_mode = Environment.BG_SKY
	env.sky = sky
	env.ambient_light_source = Environment.AMBIENT_SOURCE_SKY
	env.ambient_light_energy = 0.55
	env.tonemap_mode = Environment.TONE_MAPPER_AGX
	env.glow_enabled = false
	env.glow_intensity = 0.55
	env.fog_enabled = true
	env.fog_light_color = Color(0.42, 0.30, 0.45)
	env.fog_density = 0.0009
	we.environment = env
	add_child(we)
	var sun := DirectionalLight3D.new()
	sun.rotation_degrees = Vector3(-38, -115, 0)
	sun.light_color = Color(1.0, 0.62, 0.42)
	sun.light_energy = 1.7
	sun.shadow_enabled = false
	add_child(sun)
	var fill := DirectionalLight3D.new()
	fill.rotation_degrees = Vector3(-50, 60, 0)
	fill.light_color = Color(0.55, 0.65, 1.0)
	fill.light_energy = 0.35
	add_child(fill)
	# wet ground / sea sheen
	var g := MeshInstance3D.new()
	var pm := PlaneMesh.new()
	pm.size = Vector2(1800, 1800)
	g.mesh = pm
	g.position.y = -0.4
	g.material_override = col_mat(Color(0.05, 0.07, 0.09), 0.35, 0.10)
	add_child(g)

func _build_city() -> void:
	var data: Dictionary = JSON.parse_string(FileAccess.get_file_as_string("res://data/leonida.json"))
	var facades := []
	for ch in ["a", "b", "c"]:
		facades.append(pbr("facade " + ch + " PBR triplanar", "res://assets/facade_%s_diff.jpg" % ch,
			"res://assets/facade_%s_rough.jpg" % ch, "res://assets/facade_%s_nor.jpg" % ch,
			"res://assets/facade_%s_emis.jpg" % ch, 13.0, 0.62, 0.35, 0.05))
	var store := pbr("storefront PBR triplanar", "res://assets/store_diff.jpg", "", "",
		"res://assets/store_emis.jpg", 9.0, 0.5, 0.5, 0.05)
	var roof := pbr("roof wet concrete PBR triplanar", "res://assets/concrete_diff.jpg",
		"res://assets/concrete_rough.jpg", "", "", 9.0, 0.32, 0.0, 0.12)
	roof.albedo_color = Color(2.4, 2.2, 1.9)
	roof.emission_enabled = true
	roof.emission_texture = tex("res://assets/concrete_diff.jpg")
	roof.emission = Color(0.55, 0.48, 0.40)
	roof.emission_energy_multiplier = 0.55
	var asphalt := pbr("wet asphalt_03 CC0 PBR triplanar", "res://assets/asphalt_diff.jpg",
		"res://assets/asphalt_rough.jpg", "res://assets/asphalt_nor.jpg", "", 7.0, 0.20, 0.0, 0.30)
	var walk := pbr("sidewalk wet concrete PBR triplanar", "res://assets/concrete_diff.jpg",
		"res://assets/concrete_rough.jpg", "res://assets/concrete_nor.jpg", "", 9.0, 0.38, 0.0, 0.10)
	var surfs := [Surf.new(), Surf.new(), Surf.new(), Surf.new(), Surf.new()]
	var palette := [Color(1, .88, .78), Color(.92, .96, 1), Color(1, .80, .72),
		Color(.85, .95, .92), Color(.98, .90, .70), Color(.90, .85, 1)]
	var rooftops := 0
	var buildings: Array = data["buildings"]
	for b in buildings:
		# blender x0,y(top),w,dep,roof,base -> godot x, z=-y..-(y-dep)
		var x0: float = b[0]; var x1: float = b[0] + b[2]
		var z1: float = -b[1]; var z0: float = -(b[1] - b[3])
		var top: float = b[4]; var base: float = b[5]
		var col: Color = palette[absi(int(b[0]) * 31 + int(b[1])) % palette.size()]
		var fi := absi(int(b[0]) * 7 + int(b[1])) % 3
		var near := absf(b[0]) < 300.0 and absf(b[1]) < 300.0
		var store_h := 4.2 if (top - base > 9.0 and near) else 0.0
		var corners := [Vector2(x0, z0), Vector2(x1, z0), Vector2(x1, z1), Vector2(x0, z1)]
		for k in 4:
			var a2: Vector2 = corners[k]
			var b2: Vector2 = corners[(k + 1) % 4]
			var z := base
			if store_h > 0.0:
				surfs[3].quad(Vector3(a2.x, z, a2.y), Vector3(b2.x, z, b2.y),
					Vector3(b2.x, z + store_h, b2.y), Vector3(a2.x, z + store_h, a2.y), col)
				z += store_h
			surfs[fi].quad(Vector3(a2.x, z, a2.y), Vector3(b2.x, z, b2.y),
				Vector3(b2.x, top, b2.y), Vector3(a2.x, top, a2.y), col)
		surfs[4].quad(Vector3(x0, top, z1), Vector3(x1, top, z1), Vector3(x1, top, z0),
			Vector3(x0, top, z0), Color(0.62, 0.62, 0.65))
		if near and top > 14.0 and b[2] > 6.0 and b[3] > 6.0 and rooftops < 90:
			rooftops += 1
			var rc := Color(0.7, 0.7, 0.72)
			surfs[4].box(Vector3((x0 + x1) / 2, top + 0.45, z0 + 0.3), Vector3(b[2], 0.9, 0.6), rc)
			surfs[4].box(Vector3((x0 + x1) / 2, top + 0.45, z1 - 0.3), Vector3(b[2], 0.9, 0.6), rc)
			surfs[4].box(Vector3(x0 + 0.3, top + 0.45, (z0 + z1) / 2), Vector3(0.6, 0.9, b[3]), rc)
			surfs[4].box(Vector3(x1 - 0.3, top + 0.45, (z0 + z1) / 2), Vector3(0.6, 0.9, b[3]), rc)
			surfs[4].box(Vector3(x0 + b[2] * 0.3, top + 0.8, (z0 + z1) / 2), Vector3(2.2, 1.6, 1.6), rc)
			surfs[4].box(Vector3(x0 + b[2] * 0.7, top + 0.8, (z0 + z1) / 2), Vector3(2.2, 1.6, 1.6), rc)
	var mats := [facades[0], facades[1], facades[2], store, roof]
	for i in 5:
		add_child(surfs[i].build(mats[i]))
	# roads + sidewalks from held graph
	var widths := {0: 22.0, 1: 14.0, 2: 10.0}
	for extra in [7.0, 0.0]:
		var sf := Surf.new()
		var zoff := 0.01 if extra > 0.0 else 0.03
		for r in data["roads"]:
			var wid: float = (widths[int(r[0])] + extra) / 2.0
			var p1 := Vector2(r[1], -r[2]); var p2 := Vector2(r[4], -r[5])
			var d := p2 - p1
			if d.length() < 0.5: continue
			var pp := Vector2(-d.y, d.x).normalized() * wid
			sf.quad(Vector3(p1.x + pp.x, r[3] + zoff, p1.y + pp.y),
				Vector3(p1.x - pp.x, r[3] + zoff, p1.y - pp.y),
				Vector3(p2.x - pp.x, r[6] + zoff, p2.y - pp.y),
				Vector3(p2.x + pp.x, r[6] + zoff, p2.y + pp.y), Color.WHITE)
		add_child(sf.build(walk if extra > 0.0 else asphalt))
	print("GATE buildings_in_crop=", buildings.size(), " rooftops_parapet_ac=", rooftops,
		" road_segs=", data["roads"].size())

func _box_node(size: Vector3, mat: Material, pos: Vector3) -> MeshInstance3D:
	var mi := MeshInstance3D.new()
	var bm := BoxMesh.new()
	bm.size = size
	mi.mesh = bm
	mi.material_override = mat
	mi.position = pos
	return mi

func _build_street_props() -> void:
	var yaw := atan2(DIR.x, -DIR.y) # rotation.y so local -Z? handled per-node below
	var dash := Surf.new()
	var s := -70.0
	while s < 75.0:
		var p := road_pos(s, 0)
		dash.box(Vector3(p.x, GZ + 0.06, p.y), Vector3(0.18, 0.02, 3.0), Color(0.9, 0.85, 0.6))
		s += 6.0
	var dash_mi := dash.build(col_mat(Color(0.9, 0.85, 0.6), 0.35, 0.0, 0.25))
	add_child(dash_mi)
	# puddles: near-mirror discs merged
	var pud := Surf.new()
	var npud := 0
	s = -66.0
	while s < 72.0:
		for off in [3.8, -3.8, 6.8, -6.8]:
			var p := road_pos(s + rng.randf_range(-2, 2), off + rng.randf_range(-0.8, 0.8))
			var r := rng.randf_range(0.9, 1.9)
			var c := Vector3(p.x, GZ + 0.055, p.y)
			var prev := c + Vector3(r, 0, 0)
			for k in range(1, 13):
				var a := k / 12.0 * TAU
				var cur := c + Vector3(cos(a) * r, 0, sin(a) * r * 1.7)
				pud.quad(c, prev, cur, cur, Color.WHITE)
				prev = cur
			npud += 1
		s += 7.0
	add_child(pud.build(col_mat(Color(0.16, 0.22, 0.34), 0.03, 0.55)))
	# lamps + palms
	var pole := Surf.new(); var bulb := Surf.new(); var trunk := Surf.new(); var leaf := Surf.new()
	var nlights := 0
	s = -60.0
	var li := 0
	while s < 70.0:
		for off in [8.2, -8.2]:
			var p := road_pos(s, off)
			pole.box(Vector3(p.x, GZ + 3, p.y), Vector3(0.14, 6, 0.14), Color.WHITE)
			bulb.box(Vector3(p.x, GZ + 6.05, p.y), Vector3(0.34, 0.34, 0.34), Color.WHITE)
			if li % 2 == 0 and nlights < 8:
				var om := OmniLight3D.new()
				om.position = Vector3(p.x, GZ + 5.9, p.y)
				om.light_color = Color(1.0, 0.72, 0.42)
				om.light_energy = 1.6
				om.omni_range = 26.0
				add_child(om)
				nlights += 1
		li += 1
		s += 18.0
	s = -55.0
	while s < 65.0:
		for off in [9.5, -9.5]:
			var p := road_pos(s + rng.randf_range(-2, 2), off)
			trunk.box(Vector3(p.x, GZ + 3.75, p.y), Vector3(0.3, 7.5, 0.3), Color.WHITE)
			for k in 8:
				var a := k / 8.0 * TAU
				var tip := Vector3(p.x + cos(a) * 2.6, GZ + 6.9, p.y + sin(a) * 2.6)
				var top := Vector3(p.x, GZ + 7.7, p.y)
				var side := Vector3(-sin(a), 0, cos(a)) * 0.3
				leaf.quad(top - side, top + side, tip, tip, Color.WHITE)
		s += 13.0
	add_child(pole.build(col_mat(Color(0.12, 0.13, 0.16), 0.5, 0.6)))
	add_child(bulb.build(col_mat(Color(1.0, 0.75, 0.45), 0.3, 0.0, 6.0)))
	add_child(trunk.build(col_mat(Color(0.16, 0.12, 0.09), 0.55)))
	var leaf_mat := col_mat(Color(0.03, 0.16, 0.07), 0.5)
	leaf_mat.cull_mode = BaseMaterial3D.CULL_DISABLED
	add_child(leaf.build(leaf_mat))
	print("GATE puddles=", npud, " streetlights_point=", nlights)

func _build_cars() -> void:
	var cols := [Color(.55,.05,.05), Color(.05,.16,.5), Color(.85,.85,.88), Color(.03,.03,.04),
		Color(.8,.5,.04), Color(.04,.45,.4), Color(.6,.6,.65), Color(.3,.05,.4)]
	var glass := col_mat(Color(0.05, 0.09, 0.14), 0.08, 0.4)
	var tyre := col_mat(Color(0.015, 0.015, 0.015), 0.4)
	var defs := [[1,-68,9],[1,-48,8],[1,-30,9.5],[1,-12,8.5],[1,8,9],[1,30,8.2],[1,54,9.3],
		[-1,66,9],[-1,46,8.2],[-1,26,9.2],[-1,6,8.6],[-1,-16,9],[-1,-38,8.4],[-1,-60,9.1]]
	for i in defs.size():
		var car := Node3D.new()
		var paint := col_mat(cols[i % cols.size()], 0.16, 0.35)
		var smear_m := col_mat(cols[i % cols.size()], 0.05, 0.4, 0.35)
		smear_m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
		smear_m.albedo_color.a = 0.45
		car.add_child(_box_node(Vector3(1.7, 0.02, 6.6), smear_m, Vector3(0, 0.05, 0)))
		car.add_child(_box_node(Vector3(1.9, 0.72, 4.8), paint, Vector3(0, 0.56, 0)))
		car.add_child(_box_node(Vector3(1.68, 0.55, 2.35), glass, Vector3(0, 1.12, 0.18)))
		car.add_child(_box_node(Vector3(1.5, 0.16, 0.07), col_mat(Color(1,.04,.03), .3, 0, 5), Vector3(0, 0.72, 2.41)))
		car.add_child(_box_node(Vector3(1.5, 0.15, 0.07), col_mat(Color(1,.93,.75), .3, 0, 7), Vector3(0, 0.66, -2.41)))
		for dx in [0.85, -0.85]:
			for dz in [1.6, -1.6]:
				var w := MeshInstance3D.new()
				var cm := CylinderMesh.new()
				cm.top_radius = 0.34; cm.bottom_radius = 0.34; cm.height = 0.24
				w.mesh = cm
				w.material_override = tyre
				w.rotation_degrees = Vector3(0, 0, 90)
				w.position = Vector3(dx, 0.34, dz)
				car.add_child(w)
		add_child(car)
		cars.append({"node": car, "lane": float(defs[i][0]), "s0": float(defs[i][1]), "sp": float(defs[i][2])})
	print("GATE traffic_cars_moving=", cars.size())

func _find_skeleton(n: Node) -> Skeleton3D:
	if n is Skeleton3D:
		return n
	for ch in n.get_children():
		var r := _find_skeleton(ch)
		if r:
			return r
	return null

func _aabb(n: Node, acc: AABB, first: bool) -> Array:
	if n is MeshInstance3D:
		var mi := n as MeshInstance3D
		if mi.visible:
			var a: AABB = mi.global_transform * mi.get_aabb()
			acc = a if first else acc.merge(a)
			first = false
	for ch in n.get_children():
		var r := _aabb(ch, acc, first)
		acc = r[0]; first = r[1]
	return [acc, first]

func _build_crowd() -> void:
	var template: Node3D = load_gltf("res://assets/pond_lite.glb")
	for i in 12:
		var inst: Node3D = template.duplicate()
		add_child(inst)
		var sk := _find_skeleton(inst)
		var r := _aabb(inst, AABB(), true)
		var a: AABB = r[0]
		var height := 1.60 + 0.03 * (i % 6)
		var sc := height / maxf(a.size.y, 0.01)
		inst.scale = Vector3.ONE * sc
		if i == 0:
			print("POND aabb=", a, " scale=", sc, " bones=",
				sk.get_bone_count() if sk else -1)
		var off := (7.6 if i % 2 == 0 else -7.6) + (0.9 if i % 4 < 2 else -0.9)
		peds.append({"node": inst, "sk": sk, "off": off, "s0": -62.0 + 8.5 * i,
			"sgn": 1.0 if i % 3 else -1.0, "miny": a.position.y * sc, "idx": i})
	print("GATE crowd_rigged_walkers=", peds.size())

func _build_ship() -> void:
	ship = Node3D.new()
	add_child(ship)
	ship_inner = load_gltf("res://assets/ship_lite.gltf")
	ship.add_child(ship_inner)
	_hide_backdrop(ship_inner)
	var r := _aabb(ship_inner, AABB(), true)
	var a: AABB = r[0]
	var longest := maxf(a.size.x, maxf(a.size.y, a.size.z))
	var sc := 20.0 / maxf(longest, 0.01)
	ship_inner.scale = Vector3.ONE * sc
	ship_inner.position = -(a.position + a.size * 0.5) * sc
	print("SHIP aabb=", a, " scale=", sc)
	var glow_m := col_mat(Color(0.35, 0.85, 1.0), 0.2, 0.0, 4.0)
	for dy in [-1.6, 1.6]:
		var g := MeshInstance3D.new()
		var sm := SphereMesh.new()
		sm.radius = 0.30; sm.height = 0.6
		g.mesh = sm
		g.material_override = glow_m
		add_child(g)
		glows.append([g, dy])

func _hide_backdrop(n: Node) -> void:
	if n is Camera3D:
		(n as Camera3D).current = false
		n.queue_free()
		return
	if n is Node3D:
		for k in ["Backdrop", "07_Black", "diffuse_00"]:
			if k in n.name:
				(n as Node3D).visible = false
	for ch in n.get_children():
		_hide_backdrop(ch)

func _build_rain() -> void:
	var mm := MultiMesh.new()
	mm.transform_format = MultiMesh.TRANSFORM_3D
	var quad := QuadMesh.new()
	quad.size = Vector2(0.016, 0.8)
	mm.mesh = quad
	mm.instance_count = 1400
	for i in 1400:
		var p := road_pos(rng.randf_range(-85, 85), rng.randf_range(-48, 48))
		var basis := Basis.from_euler(Vector3(0, rng.randf_range(0, TAU), 0.16))
		mm.set_instance_transform(i, Transform3D(basis, Vector3(p.x, rng.randf_range(0, 42), p.y)))
	var mmi := MultiMeshInstance3D.new()
	mmi.multimesh = mm
	var sh := Shader.new()
	sh.code = "shader_type spatial; render_mode unshaded, cull_disabled, depth_draw_opaque;\n" \
		+ "void vertex(){ VERTEX.y = mod(VERTEX.y + INSTANCE_CUSTOM.y, 42.0); }\n" \
		+ "void fragment(){ ALBEDO = vec3(0.75,0.85,1.0); ALPHA = 0.55; }"
	# simpler: move whole rain node down in _update with wrap; plain material
	var m := StandardMaterial3D.new()
	m.shading_mode = BaseMaterial3D.SHADING_MODE_UNSHADED
	m.albedo_color = Color(0.75, 0.85, 1.0, 0.55)
	m.transparency = BaseMaterial3D.TRANSPARENCY_ALPHA
	m.cull_mode = BaseMaterial3D.CULL_DISABLED
	m.emission_enabled = true
	m.emission = Color(0.75, 0.85, 1.0)
	m.emission_energy_multiplier = 0.55
	mmi.material_override = m
	mmi.name = "Rain1400"
	add_child(mmi)
	set_meta("rain", mmi)
	print("GATE rain_streaks=1400")

func ship_pose(tt: float) -> Array:
	if tt < 6.0:
		var u := smooth(tt / 6.0)
		return [Vector3(-52 + 104 * u, 54 + 3 * sin(tt * 1.4), -30), -90.0]
	if tt < 9.0:
		var u := smooth((tt - 6) / 3.0)
		return [Vector3(-30 + 36 * u, 49 + 10 * u, -(8 + 56 * u)), -38.0]
	if tt < 12.0:
		var u := smooth((tt - 9) / 3.0)
		return [Vector3(6 - 3 * u, 55 + 13 * u, -(32 + 64 * u)), 0.0]
	var u := smooth((tt - 12) / 6.0)
	return [Vector3(54 - 74 * u, 42 + 2 * sin(tt * 1.6), -20), 90.0]

const CAMKEYS := [[0.0,-100.0,-48.0,72.0],[6.0,-80.0,-46.0,66.0],[9.0,-58.0,-44.0,58.0],
	[12.0,-36.0,-40.0,48.0],[18.0,6.0,-24.0,18.0]]

func _update(tt: float) -> void:
	var sp := ship_pose(tt)
	var spos: Vector3 = sp[0]
	var yaw_deg: float = sp[1]
	if ship: ship.position = spos
	if ship: ship.rotation = Vector3(deg_to_rad(4 * sin(tt * 1.3)), deg_to_rad(yaw_deg), deg_to_rad(6 * sin(tt * 0.9)))
	var back := Vector3(sin(deg_to_rad(yaw_deg)), 0, cos(deg_to_rad(yaw_deg)))
	var side := Vector3(cos(deg_to_rad(yaw_deg)), 0, -sin(deg_to_rad(yaw_deg)))
	for g in glows:
		(g[0] as Node3D).position = spos + back * 7.2 + side * g[1]
	# traversal camera
	var cs := 0.0; var co := 0.0; var cz := 0.0
	for k in range(CAMKEYS.size() - 1):
		var a: Array = CAMKEYS[k]; var b: Array = CAMKEYS[k + 1]
		if tt <= b[0] or k == CAMKEYS.size() - 2:
			var u := smooth((tt - a[0]) / (b[0] - a[0]))
			cs = lerpf(a[1], b[1], u); co = lerpf(a[2], b[2], u); cz = lerpf(a[3], b[3], u)
			break
	var cp := road_pos(cs, co)
	cam.position = Vector3(cp.x, cz, cp.y)
	var ap := road_pos(cs + 46, 0)
	var tgt := Vector3(spos.x * 0.38 + ap.x * 0.62, spos.y * 0.32 + (GZ + 4) * 0.68,
		spos.z * 0.38 + ap.y * 0.62)
	cam.look_at(tgt, Vector3.UP)
	if frame % 72 == 0:
		print("FIG t=", tt, " cam=", cam.position, " ship=", spos, " yaw=", yaw_deg,
			" shipscale=", ship_inner.scale, " dist=", cam.position.distance_to(spos))
	# traffic both lanes, facing == velocity
	for c in cars:
		var lane: float = c["lane"]
		var s := fposmod(c["s0"] + lane * c["sp"] * tt + 75.0, 150.0) - 75.0
		var p := road_pos(s, 2.6 * lane)
		var node: Node3D = c["node"]
		node.position = Vector3(p.x, GZ, p.y)
		var hd := DIR * lane
		node.rotation.y = atan2(-hd.x, -hd.y) # local -Z = heading (headlights at -Z)
	# crowd rigged walkers
	for pd in peds:
		var sgn: float = pd["sgn"]
		var s := fposmod(pd["s0"] + sgn * 1.35 * tt + 72.0, 144.0) - 72.0
		var p := road_pos(s, pd["off"])
		var node: Node3D = pd["node"]
		var phase: float = tt * 1.35 / 1.3 * TAU + pd["idx"] * 1.7
		node.position = Vector3(p.x, GZ - pd["miny"] + absf(sin(phase)) * 0.02, p.y)
		var hd := DIR * sgn
		node.rotation.y = atan2(hd.x, hd.y)
		var sk: Skeleton3D = pd["sk"]
		if sk:
			for side_name in ["L", "R"]:
				var ph: float = phase + (0.0 if side_name == "L" else PI)
				var swing := sin(ph) * 30.0
				var knee := maxf(0.0, -sin(ph - 0.6)) * 34.0 + 2.0
				_bone(sk, "thigh." + side_name, -swing)
				_bone(sk, "shin." + side_name, knee)
				_bone(sk, "foot." + side_name, swing - knee + 4.0)
				_bone(sk, "upper_arm." + side_name, -66.0 + sin(ph + PI) * 20.0)
				_bone(sk, "forearm." + side_name, -14.0)
	# rain fall wrap
	if has_meta("rain"):
		var rain: Node3D = get_meta("rain")
		rain.position = Vector3(-fposmod(tt * 3.2, 3.0), GZ - fposmod(tt * 17.0, 14.0), 0)
	# title only, exact timing
	var a := 0.0
	if tt >= 16.4 and tt <= 18.0:
		a = smooth((tt - 16.4) / 0.6)
		if tt > 17.5:
			a *= 1.0 - smooth((tt - 17.5) / 0.5)
	title_label.add_theme_color_override("font_color", Color(1, 0.94, 0.84, a))
	title_label.add_theme_color_override("font_shadow_color", Color(0, 0, 0, 0.86 * a))

func _bone(sk: Skeleton3D, bone_name: String, deg: float) -> void:
	var bi := sk.find_bone(bone_name)
	if bi >= 0:
		sk.set_bone_pose_rotation(bi, Quaternion(Vector3.RIGHT, deg_to_rad(deg)))

var max_frames := NF
func _process(delta: float) -> void:
	frame += 1
	t = frame / FPS
	if frame > max_frames:
		print("DONE frames=", max_frames)
		get_tree().quit()
		return
	_update(t)
